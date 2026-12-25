// AI proxy for M&A. Keeps the Anthropic key on the server and only answers signed-in users.
// Netlify env vars: ANTHROPIC_API_KEY + ANTHROPIC_BASE_URL (injected by Netlify AI Gateway; or set your own key), SUPABASE_SERVICE_ROLE_KEY (required: the daily limit fails closed without it),
// AI_GLOBAL_DAILY (optional, hard cap on AI calls per day across ALL users, default 3000),
// AI_MODEL_QUICK / AI_MODEL_DEFAULT / AI_MODEL_COMPLEX (optional overrides).
import { json, getUser, getBilling, tierOf, AI_LIMITS, isOwnerUser, isConfirmed, bump, unbump, hitLimit, tooMany, clientIp } from "./_lib/common.mjs";
// Netlify cuts synchronous functions off at ~10s, so a slow model writing a long JSON answer got killed mid-request
// (interview grading, coffee chat, resume review "never worked"). Everything now runs on the fast model by default;
// set AI_MODEL_DEFAULT / AI_MODEL_COMPLEX to override only if the function timeout has been raised.
const FAST = process.env.AI_MODEL_QUICK || "claude-haiku-5-5";
const MODELS = {
  quick: FAST,
  default: process.env.AI_MODEL_DEFAULT || FAST,
  complex: process.env.AI_MODEL_COMPLEX || FAST,
};
const BUDGET_MS = Number(process.env.AI_TIMEOUT_MS || 9000); // finish (or fail cleanly) before Netlify's limit
const GLOBAL_DAILY = Number(process.env.AI_GLOBAL_DAILY || 3000);
const hasSvc = () => !!(process.env.SUPABASE_SERVICE_ROLE_KEY_good || process.env.SUPABASE_SERVICE_ROLE_KEY);

function parseJSON(text) {
  const t = text.trim().replace(/^```(?:json)?\s*/i, "").replace(/```\s*$/, "");
  try { return JSON.parse(t); } catch (e) {}
  const a = t.search(/[\[{]/), b = Math.max(t.lastIndexOf("}"), t.lastIndexOf("]"));
  if (a >= 0 && b > a) return JSON.parse(t.slice(a, b + 1));
  throw new Error("bad json");
}

export default async (req, context) => {
  if (req.method !== "POST") return json(405, { error: "POST only" });
  if (!(process.env.ANTHROPIC_API_KEY || process.env.AnthropicAPIKeyMNA)) return json(503, { error: "AI isn't set up yet", code: "no_key" });
  if (!hasSvc()) return json(503, { error: "AI isn't set up yet", code: "no_key" }); // never run without the usage limit
  const user = await getUser(req);
  if (!user || !user.id) return json(401, { error: "Sign in to use AI features", code: "not_granted" });
  if (!isConfirmed(user)) return json(409, { error: "Confirm your email to use AI features.", code: "unconfirmed" });
  let body;
  try { body = await req.json(); } catch (e) { return json(400, { error: "Bad request" }); }
  const prompt = typeof body.prompt === "string" ? body.prompt.slice(0, 60000) : "";
  if (!prompt) return json(400, { error: "Empty prompt" });
  // burst limit (the daily allowance below is the real quota): 20 calls a minute per account, 60 a minute per IP
  if (!(await hitLimit("ai-u", user.id, 20, 60, false)) || !(await hitLimit("ai-ip", clientIp(req, context), 120, 60, false))) return tooMany();
  // pay tier decides the daily AI allowance
  const owner = await isOwnerUser(user);
  let plan = "free";
  try { plan = owner ? "owner" : tierOf(await getBilling(user.id)); } catch (e) {}
  const limit = AI_LIMITS[plan] ?? AI_LIMITS.free;
  const day = new Date().toLocaleDateString("en-CA", { timeZone: "America/New_York" }); // calendar day in Eastern time: AI allowance resets at midnight ET, not 7pm
  const mine = `${user.id}_${day}`;
  // A call that fails on our side doesn't use up the person's allowance (free accounts get 1 a day). At most 6 refunds a day
  // per account, and the site-wide counter is never given back: failed calls can still cost money.
  const failed = async (status, body) => {
    const back = (async () => { try { if (await hitLimit("ai-refund", user.id, 6, 86400, false)) await unbump("ai_usage", mine); } catch (e) { console.error("ai refund", String(e)); } })();
    if (status === 504 && context && context.waitUntil) context.waitUntil(back); // out of time already: reply first
    else await back;
    return json(status, body);
  };
  let left;
  try {
    // atomic daily counters: one per account, one for the whole site (a hard ceiling on the Anthropic bill)
    const used = await bump("ai_usage", mine, user.id, limit);
    if (used === null) return json(429, { error: plan === "free" ? `You've used today's ${limit} free AI use${limit === 1 ? "" : "s"}. Pro gives you ${AI_LIMITS.pro} a day.` : plan === "club" ? `You've used today's ${limit} AI uses on your club plan. They reset tomorrow.` : plan === "trial" ? `You've used today's ${limit} trial AI uses. Upgrade for more.` : plan === "pro" ? `You've used today's ${limit} Pro AI uses. Max gives ${AI_LIMITS.max} a day.` : "Daily AI limit reached. Try again tomorrow.", code: "limit", plan, limit });
    left = limit - used;
    if (!owner && (await bump("ai_usage", `global_${day}`, null, GLOBAL_DAILY)) === null) return failed(503, { error: "AI is at capacity for today. Try again tomorrow.", code: "capacity" });
  } catch (e) { console.error("ai limit", String(e)); return json(503, { error: "AI is unavailable right now. Try again in a minute.", code: "upstream" }); }

  const model = Object.hasOwn(MODELS, body.tier) ? MODELS[body.tier] : MODELS.default;
  const t0 = Date.now();
  // Netlify AI Gateway injects ANTHROPIC_API_KEY + ANTHROPIC_BASE_URL (billed in Netlify credits) when no own key is set.
  const base = (process.env.ANTHROPIC_BASE_URL || "https://api.anthropic.com").replace(/\/+$/, "");
  const call = (m, ms) => fetch(base + "/v1/messages", {
    method: "POST",
    headers: { "x-api-key": (process.env.ANTHROPIC_API_KEY || process.env.AnthropicAPIKeyMNA), "anthropic-version": "2023-06-01", "content-type": "application/json" },
    body: JSON.stringify({
      model: m,
      max_tokens: 1400, // shorter answers finish inside the ~10s function limit (4 of 6 calls timed out on Nov 24 at 2000)
      system: "Reply with valid JSON only. No markdown fences, no text before or after the JSON. Keep it concise.",
      messages: [{ role: "user", content: prompt }],
    }),
    signal: AbortSignal.timeout(ms),
  });
  let r;
  try { r = await call(model, BUDGET_MS); }
  catch (e) { console.error("Anthropic fetch", model, String(e)); r = null; }
  // slow/unavailable model or bad model id: retry once on the fast model if there's time left
  if ((!r || !r.ok) && model !== FAST && Date.now() - t0 < BUDGET_MS - 4000) {
    if (r) console.error("Anthropic error", model, r.status, (await r.text()).slice(0, 300));
    try { r = await call(FAST, BUDGET_MS - (Date.now() - t0)); } catch (e) { console.error("Anthropic fetch", FAST, String(e)); r = null; }
  }
  if (!r) return failed(504, { error: "AI took too long. Try again.", code: "upstream" });
  if (!r.ok) {
    const t = await r.text();
    console.error("Anthropic error", r.status, t.slice(0, 500));
    return failed(502, { error: r.status === 401 || r.status === 403 ? "AI isn't set up correctly (API key)." : r.status === 429 || r.status === 529 ? "AI is busy right now. Try again in a minute." : "AI service error", code: "upstream" });
  }
  let out;
  try { out = await r.json(); } catch (e) { console.error("Anthropic body", String(e)); return failed(502, { error: "AI service error", code: "upstream" }); }
  console.log("ai ok", String(body.tag || "-").slice(0, 40), Date.now() - t0, "ms", (out.usage && out.usage.output_tokens) || 0, "out tokens", out.stop_reason || "");
  const text = (out.content || []).filter((c) => c.type === "text").map((c) => c.text).join("");
  try { return json(200, { result: parseJSON(text), plan, left }); }
  catch (e) { return failed(502, { error: "AI returned an unreadable answer. Try again.", code: "parse" }); }
};

// AI proxy for M&A. Keeps the Anthropic key on the server and only answers signed-in users.
// Netlify env vars: ANTHROPIC_API_KEY + ANTHROPIC_BASE_URL (injected by Netlify AI Gateway; or set your own key), SUPABASE_SERVICE_ROLE_KEY (required: the daily limit fails closed without it),
// AI_GLOBAL_DAILY (optional, hard cap on AI calls per day across ALL users, default 3000),
// AI_MODEL_QUICK / AI_MODEL_DEFAULT / AI_MODEL_COMPLEX (optional overrides).
import { json, getUser, getBilling, tierOf, AI_LIMITS, isOwnerUser, isConfirmed, bump, unbump, hitLimit, tooMany, clientIp } from "./_lib/common.mjs";
// Everything runs on the fast model by default (AI_MODEL_DEFAULT / AI_MODEL_COMPLEX override it).
// Dec 25, 2026: this model thinks before it answers and thinking counts toward max_tokens, so the old 1,400 cap cut long answers
// in half and people saw "unreadable answer" (deck builder: 2 of 2 live tries failed). Netlify functions can now run 60s (was ~10s).
const FAST = process.env.AI_MODEL_QUICK || "claude-haiku-5-5";
const MODELS = {
  quick: FAST,
  default: process.env.AI_MODEL_DEFAULT || FAST,
  complex: process.env.AI_MODEL_COMPLEX || FAST,
  deck: process.env.AI_MODEL_DECK || process.env.AI_MODEL_DEFAULT || FAST, // deck builder only (server-side callers)
};
const BUDGET_MS = Math.max(30000, Number(process.env.AI_TIMEOUT_MS) || 0); // finish (or fail cleanly) before Netlify's 60s limit
const MAX_TOKENS = 5000; // thinking + answer. A ceiling, not a target: unused tokens cost nothing
const GLOBAL_DAILY = Number(process.env.AI_GLOBAL_DAILY || 3000);
const hasSvc = () => !!(process.env.SUPABASE_SERVICE_ROLE_KEY_good || process.env.SUPABASE_SERVICE_ROLE_KEY);

function parseJSON(text) {
  const t = text.trim().replace(/^```(?:json)?\s*/i, "").replace(/```\s*$/, "");
  try { return JSON.parse(t); } catch (e) {}
  const a = t.search(/[\[{]/), b = Math.max(t.lastIndexOf("}"), t.lastIndexOf("]"));
  if (a >= 0 && b > a) return JSON.parse(t.slice(a, b + 1));
  throw new Error("bad json");
}

// Which key to use. Netlify hands each request a fresh AI key as NETLIFY_AI_GATEWAY_KEY and copies it to ANTHROPIC_API_KEY, except when the
// two already differ: then the old copy stays. So the gateway's own pair goes first. A key we set ourselves (no ANTHROPIC_BASE_URL) still wins.
export function aiKeys(e = process.env) {
  const strip = (u) => String(u || "https://api.anthropic.com").replace(/\/+$/, "");
  const main = e.ANTHROPIC_API_KEY && { key: e.ANTHROPIC_API_KEY, base: strip(e.ANTHROPIC_BASE_URL), name: e.ANTHROPIC_BASE_URL ? "main-gateway" : "main-direct" };
  const gate = e.NETLIFY_AI_GATEWAY_KEY && e.NETLIFY_AI_GATEWAY_URL && { key: e.NETLIFY_AI_GATEWAY_KEY, base: strip(e.NETLIFY_AI_GATEWAY_URL), name: "fresh-gateway" };
  const spare = e.AnthropicAPIKeyMNA && { key: e.AnthropicAPIKeyMNA, base: strip(e.ANTHROPIC_BASE_URL), name: e.ANTHROPIC_BASE_URL ? "spare-gateway" : "spare-direct" };
  const list = main && !e.ANTHROPIC_BASE_URL ? [main] : [main && gate, main].filter(Boolean);
  if (!list.length && spare) list.push(spare);
  return list.filter((k, n) => list.findIndex((x) => x.key === k.key && x.base === k.base) === n);
}
// Dec 25, 2026: 58 calls were refused (401, empty reply) between 5:32 and 5:59 PM ET, during heavy testing (about 250 calls in an hour), none in the
// other 23 hours. Three running copies went bad one after another, each about 15 minutes after it started; a quiet copy was still fine at 20 minutes.
// Not credits (1,859 left). Why a copy keeps a dead key is not known: the "Anthropic error" line below logs the key's age and whether Netlify sent a new one.
// A copy that was refused is remembered (dead) and passes its requests on at once, without spending anyone's allowance, until its key changes.
const MAX_HOPS = 4, dead = new Map(), seenKeys = new Map(); // key -> when it was refused / first used. Memory of this copy only, never logged
const hopsOf = (req) => Math.floor(Math.abs(Number(req.headers.get("x-ma-hop"))) || 0);
const isDead = (k) => Date.now() - (dead.get(k.key) || 0) < 10 * 60000;
const REFUSED = { error: "AI is having trouble right now. Try again in a minute.", code: "auth" };

// This copy stays busy while it waits here, so a request to our own address is answered by a different copy.
// res = this copy's answer, t0 = when it started.
export async function elsewhere(req, res, name, body, t0) {
  const hops = hopsOf(req);
  if (res.status !== 502 || !body || hops >= MAX_HOPS || Date.now() - t0 > 8000) return res;
  if ((await res.clone().json().catch(() => ({}))).code !== "auth") return res;
  try {
    const r = await fetch(`${process.env.URL || "https://mnaprep.com"}/.netlify/functions/${name}`, { method: "POST", signal: AbortSignal.timeout(57000 - (Date.now() - t0)),
      headers: { "content-type": "application/json", authorization: req.headers.get("authorization") || "", "x-ma-hop": String(hops + 1) }, body: JSON.stringify(body) });
    const out = await r.json();
    console.log("ai refused here, asked another copy:", name, r.status);
    return r.ok ? json(200, out) : res;
  } catch (e) { console.error("ai other copy", name, String(e)); return res; }
}

export default async (req, context) => {
  if (req.method !== "POST") return json(405, { error: "POST only" });
  const t0 = Date.now(); let b;
  return elsewhere(req, await runAI(req, context, async () => { b = await req.json(); return { prompt: typeof b.prompt === "string" ? b.prompt.slice(0, 60000) : "", tier: b.tier === "deck" ? "default" : b.tier, tag: b.tag }; }), "ai", b, t0);
};

// Sign-in, daily allowance, model call, JSON answer. `input` = { prompt, tier, tag } or a function returning it (read after sign-in).
// Server-side callers (casedeck.mjs) may add: schema (JSON schema the answer must follow), maxTokens, budgetMs, and
// prepaid: { left } for the second half of one user action (counted once for the person, both times for the site);
// prepaid.extra = an optional retry: if it fails the person keeps what the first call made, so nothing is given back.
// Never pass those from the browser.
export async function runAI(req, context, input) {
  const keys = aiKeys();
  if (!keys.length) return json(503, { error: "AI isn't set up yet", code: "no_key" });
  if (!hasSvc()) return json(503, { error: "AI isn't set up yet", code: "no_key" }); // never run without the usage limit
  const user = await getUser(req);
  if (!user || !user.id) return json(401, { error: "Sign in to use AI features", code: "not_granted" });
  if (!isConfirmed(user)) return json(409, { error: "Confirm your email to use AI features.", code: "unconfirmed" });
  let body;
  try { body = typeof input === "function" ? await input() : input; } catch (e) { return json(400, { error: "Bad request" }); }
  const { prompt, schema, prepaid, maxTokens = MAX_TOKENS, budgetMs = BUDGET_MS } = body;
  if (!prompt) return json(400, { error: "Empty prompt" });
  if (hopsOf(req) < MAX_HOPS && keys.every(isDead)) return json(502, { ...REFUSED, via: "known" }); // nothing counted: elsewhere() asks another copy
  // burst limit (the daily allowance below is the real quota): 20 calls a minute per account, 60 a minute per IP
  if (!prepaid && (!(await hitLimit("ai-u", user.id, 20, 60, false)) || !(await hitLimit("ai-ip", clientIp(req, context), 120, 60, false)))) return tooMany();
  // pay tier decides the daily AI allowance
  const owner = await isOwnerUser(user);
  let plan = "free";
  try { plan = owner ? "owner" : tierOf(await getBilling(user.id)); } catch (e) {}
  const limit = AI_LIMITS[plan] ?? AI_LIMITS.free;
  const day = new Date().toLocaleDateString("en-CA", { timeZone: "America/New_York" }); // calendar day in Eastern time: AI allowance resets at midnight ET, not 7pm
  const mine = `${user.id}_${day}`;
  // A call that fails on our side doesn't use up the person's allowance (free accounts get 1 a day). At most 6 refunds a day
  // per account, and the site-wide counter is never given back: failed calls can still cost money.
  // A refused call (code "auth") never reached the AI and cost nothing, so it is always given back.
  const failed = async (status, body) => {
    if (prepaid && prepaid.extra) return json(status, body);
    const back = (async () => { try { if (body.code === "auth" || await hitLimit("ai-refund", user.id, 6, 86400, false)) await unbump("ai_usage", mine); } catch (e) { console.error("ai refund", String(e)); } })();
    if (status === 504 && context && context.waitUntil) context.waitUntil(back); // out of time already: reply first
    else await back;
    return json(status, body);
  };
  let left;
  try {
    // atomic daily counters: one per account, one for the whole site (a hard ceiling on the Anthropic bill)
    const used = prepaid ? limit - prepaid.left : await bump("ai_usage", mine, user.id, limit);
    if (used === null) return json(429, { error: plan === "free" ? `You've used today's ${limit} free AI use${limit === 1 ? "" : "s"}. Pro gives you ${AI_LIMITS.pro} a day.` : plan === "club" ? `You've used today's ${limit} AI uses on your club plan. They reset tomorrow.` : plan === "trial" ? `You've used today's ${limit} trial AI uses. Upgrade for more.` : plan === "pro" ? `You've used today's ${limit} Pro AI uses. Max gives ${AI_LIMITS.max} a day.` : "Daily AI limit reached. Try again tomorrow.", code: "limit", plan, limit });
    left = limit - used;
    if (!owner && (await bump("ai_usage", `global_${day}`, null, GLOBAL_DAILY)) === null) return failed(503, { error: "AI is at capacity for today. Try again tomorrow.", code: "capacity" });
  } catch (e) { console.error("ai limit", String(e)); return json(503, { error: "AI is unavailable right now. Try again in a minute.", code: "upstream" }); }

  const model = Object.hasOwn(MODELS, body.tier) ? MODELS[body.tier] : MODELS.default;
  const t0 = Date.now();
  let used = keys.find((k) => !isDead(k)) || keys[0];
  const ask = (k, m, ms, plain) => fetch(k.base + "/v1/messages", {
    method: "POST",
    headers: { "x-api-key": k.key, "anthropic-version": "2023-06-01", "content-type": "application/json" },
    body: JSON.stringify({
      model: m,
      max_tokens: maxTokens,
      ...(schema && !plain ? { output_config: { format: { type: "json_schema", schema } } } : {}),
      system: "Reply with valid JSON only. No markdown fences, no text before or after the JSON. Keep it concise.",
      messages: [{ role: "user", content: prompt }],
    }),
    signal: AbortSignal.timeout(ms),
  });
  const call = async (m, ms, plain) => {
    if (!seenKeys.has(used.key)) seenKeys.set(used.key, Date.now());
    let res = await ask(used, m, ms, plain);
    if (res.status === 401 || res.status === 403) {
      dead.set(used.key, Date.now());
      const other = keys.find((k) => !isDead(k));
      if (other) { console.error("ai key refused, trying the other one:", used.name, "->", other.name); used = other; res = await ask(used, m, Math.max(1000, ms - (Date.now() - t0)), plain); if (res.status === 401 || res.status === 403) dead.set(used.key, Date.now()); }
    }
    if (res.ok) dead.delete(used.key);
    return res;
  };
  let r;
  try { r = await call(model, budgetMs); }
  catch (e) { console.error("Anthropic fetch", model, String(e)); r = null; }
  if (r && r.status === 400 && schema) { // the gateway or model doesn't take a schema: the prompt describes the shape too
    console.error("Anthropic schema rejected", model, (await r.text()).slice(0, 300));
    try { r = await call(model, budgetMs - (Date.now() - t0), true); } catch (e) { console.error("Anthropic fetch", model, String(e)); r = null; }
  }
  // slow/unavailable model or bad model id: retry once on the fast model if there's time left
  const refused = () => !!r && (r.status === 401 || r.status === 403);
  if ((!r || !r.ok) && !refused() && model !== FAST && Date.now() - t0 < budgetMs - 4000) {
    if (r) console.error("Anthropic error", model, r.status, (await r.text()).slice(0, 300));
    try { r = await call(FAST, budgetMs - (Date.now() - t0), true); } catch (e) { console.error("Anthropic fetch", FAST, String(e)); r = null; }
  }
  if (!r) return failed(504, { error: "AI took too long. Try again.", code: "upstream" });
  if (!r.ok) {
    const t = await r.text();
    const via = `${used.name}-${r.status}`, sec = (at) => Math.round((Date.now() - (at || Date.now())) / 1000), e = process.env; // names and yes/no only, never a key
    console.error("Anthropic error", r.status, via, "| copy up", Math.round(process.uptime()), "s | key in use", sec(seenKeys.get(used.key)), "s | keys seen", seenKeys.size, "| fresh key given:", !!e.NETLIFY_AI_GATEWAY_KEY, "| same as main:", e.NETLIFY_AI_GATEWAY_KEY === e.ANTHROPIC_API_KEY, "|", t.slice(0, 500));
    if (refused()) return failed(502, { ...REFUSED, via });
    return failed(502, { error: r.status === 429 || r.status === 529 ? "AI is busy right now. Try again in a minute." : "AI service error", code: "upstream" });
  }
  let out;
  try { out = await r.json(); } catch (e) { console.error("Anthropic body", String(e)); return failed(502, { error: "AI service error", code: "upstream" }); }
  console.log("ai ok", String(body.tag || "-").slice(0, 40), Date.now() - t0, "ms", (out.usage && out.usage.output_tokens) || 0, "out tokens", out.stop_reason || "");
  const text = (out.content || []).filter((c) => c.type === "text").map((c) => c.text).join("");
  try { return json(200, { result: parseJSON(text), plan, left }); }
  catch (e) { console.error("ai unreadable", String(body.tag || "-").slice(0, 40), out.stop_reason, text.length, "chars"); return failed(502, { error: "AI returned an unreadable answer. Try again.", code: "parse" }); }
}

// Case comp deck builder: the prompts live here, and the Pro paywall is checked here (not only in the browser).
// Free accounts may run "storyline" only (1 AI use). "slides", "qa" need Pro (any paid, trial, granted or club tier).
// Each call is passed to ai.mjs, which does sign-in, the daily AI allowance, the global cap and the model call.
import aiHandler from "./ai.mjs";
import { json, getUser, getBilling, tierOf, isOwnerUser } from "./_lib/common.mjs";

const MAXC = 24000;
const RULES = `Rules: use ONLY facts and numbers that appear in the case text. Never invent a number, company fact, quote or source. If something needs a figure the case does not give, write it as an assumption and start that line with "Assumption:". Action titles are full sentences that state the takeaway (max 14 words), never topic labels.`;
const SHAPE = `{"n":number (slide number),"b":[string] (3-4 bullets, max 15 words each),"notes":string (what the presenter says, 2-3 sentences),"chart":{"label":string,"unit":string,"items":[{"k":string,"v":number}]}|null,"table":{"head":[string],"rows":[[string]]}|null,"phases":[{"t":string,"when":string,"d":string}]|null}`;
const LAYOUT = `Layout per type: exec = "b" holds exactly 3 supporting pillars (each "Pillar: one-line proof"); options = "table" comparing 2-4 options (head like ["Option","Pros","Cons","Verdict"]); risks = "table" with head ["Risk","Impact","Mitigation"] (Impact is High/Medium/Low); roadmap = "phases" with 3-4 phases; situation/analysis/financials = bullets plus "chart" ONLY when the case gives at least 3 comparable numbers; recommendation = bullets. Keep table cells under 12 words.`;
const TYPES = new Set(["title", "exec", "situation", "analysis", "options", "recommendation", "financials", "risks", "roadmap"]);
const clean = (v, n) => String(v == null ? "" : v).replace(/"""/g, "''").slice(0, n);

export const prompts = {
  storyline: ({ q, text, n }) => `You are a top-tier strategy consultant coaching a student team for a business case competition.
Case question: ${q || "(not given: infer the central question from the case)"}
CASE TEXT:
"""${text}"""
Write the deck storyline using the pyramid principle: answer first, then the support. ${n} slides total. Slide 1 is the title slide, slide 2 the executive summary, include at least one options slide, one risks slide, and end with a roadmap / next steps slide. ${RULES}
Return JSON {"title":string (deck title, max 10 words),"answer":string (the recommendation in one sentence),"slides":[{"h":string (action title),"type":"title"|"exec"|"situation"|"analysis"|"options"|"recommendation"|"financials"|"risks"|"roadmap"}]} with exactly ${n} slides.`,
  slides: ({ text, deck, idx }) => `You are building slides for a student business case competition deck titled "${deck.title}". Recommendation: ${deck.answer}
CASE TEXT:
"""${text}"""
Write these slides (keep each action title exactly as given):
${idx.map((i) => `${i + 1}. [${deck.slides[i].type}] ${deck.slides[i].h}`).join("\n")}
${LAYOUT} ${RULES}
Return JSON {"slides":[${SHAPE}]}.`,
  qa: ({ text, deck }) => `You are a demanding judge at a business case competition (a partner at a strategy consulting firm). The team recommends: ${deck.answer}
Their storyline: ${deck.slides.slice(1).map((s, i) => `${i + 2}. ${s.h}`).join(" | ")}
CASE TEXT:
"""${text.slice(0, 16000)}"""
Write the 6 toughest questions you would ask in Q&A, each with a strong 2-3 sentence answer the team can give, using only facts from the case. ${RULES}
Return JSON {"qa":[{"q":string,"a":string}]}.`,
};

// validates and trims what the browser sends, so a prompt can't be bent into something else
export function parseInput(body) {
  const action = String(body.action || "");
  if (!["storyline", "slides", "qa"].includes(action)) return { error: "Unknown action" };
  const text = clean(body.text, MAXC).trim();
  if (text.length < 300) return { error: "Add the case text first (at least a few paragraphs)." };
  const out = { action, text, q: clean(body.q, 300), n: Math.min(15, Math.max(6, Math.round(+body.n || 10))) };
  if (action !== "storyline") {
    const d = body.deck || {};
    const slides = (Array.isArray(d.slides) ? d.slides : []).slice(0, 15).map((s) => ({ h: clean(s && s.h, 160), type: TYPES.has(s && s.type) ? s.type : "analysis" }));
    if (slides.length < 2) return { error: "Missing storyline" };
    out.deck = { title: clean(d.title, 120), answer: clean(d.answer, 300), slides };
    if (action === "slides") {
      const idx = [...new Set((Array.isArray(body.idx) ? body.idx : []).map(Number))].filter((i) => Number.isInteger(i) && i > 0 && i < slides.length).slice(0, 3);
      if (!idx.length) return { error: "No slides to write" };
      out.idx = idx;
    }
  }
  return out;
}

export default async (req, context) => {
  if (req.method !== "POST") return json(405, { error: "POST only" });
  let body;
  try { body = await req.json(); } catch (e) { return json(400, { error: "Bad request" }); }
  const p = parseInput(body);
  if (p.error) return json(400, { error: p.error });
  if (p.action !== "storyline") {
    const user = await getUser(req);
    if (!user || !user.id) return json(401, { error: "Sign in to use AI features", code: "not_granted" });
    let plan = "free";
    try { plan = (await isOwnerUser(user)) ? "owner" : tierOf(await getBilling(user.id)); } catch (e) {}
    if (plan === "free") return json(402, { error: "The full deck is part of Pro.", code: "pro" });
  }
  const prompt = prompts[p.action](p);
  const headers = new Headers({ "content-type": "application/json" });
  for (const h of ["authorization", "x-forwarded-for", "x-nf-client-connection-ip", "user-agent"]) { const v = req.headers.get(h); if (v) headers.set(h, v); }
  return aiHandler(new Request(req.url, { method: "POST", headers, body: JSON.stringify({ prompt, tier: "default", tag: "casedeck-" + p.action }) }), context);
};

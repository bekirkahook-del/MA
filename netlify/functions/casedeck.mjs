// Track deck builder: the prompts live here, and the Pro paywall is checked here (not only in the browser).
// One deck type per career path (js/deckmath.js: TRACKS). The AI reads the case and writes; it never does the math:
// step 1 pulls inputs out of the case, code calculates (deckmath), step 2 writes the storyline around those results.
// Everything here needs Pro (any paid, trial, granted or club tier): Bekir, Dec 25, 2026, "make them all paywalled".
// Each call goes through ai.mjs, which does sign-in, the daily AI allowance, the global cap and the model call.
import { runAI, elsewhere } from "./ai.mjs";
import { json, getUser, getBilling, tierOf, isOwnerUser } from "./_lib/common.mjs";
import "../../js/deckmath.js";
const M = globalThis.MA_DECKMATH;

const MAXC = 60000;
const clean = (v, n) => String(v == null ? "" : v).replace(/"""/g, "''").slice(0, n);
const RULES = `Rules: use ONLY facts and numbers that appear in the case text or in the calculated results. Never invent a number, company fact, quote or source, and never do your own arithmetic: quote a calculated result exactly as given or leave the figure out. Keep every number tied to exactly what the case says it measures: if the case says EBITDA grew 9%, never say revenue did. Before you say a side, option or group wins, leads, covers or controls something, check that the case says so: never credit one side with what belongs to the other. If a point needs a figure nobody gave you, write it as an assumption and start that line with "Assumption:". Action titles are full sentences that state the takeaway (max 14 words), never topic labels. Write in plain, direct business English.`;

// who reads the deck and what a strong one does, per track
const GUIDE = {
  ib: "The reader is the client: a founder, CEO or board. Tell them what to do, what the company is worth and how to get the deal closed. Weigh headline value against certainty, name the terms you would push for, and lay out the process.",
  pe: "The reader is your fund's investment committee. Say bid or pass, at what price, and what has to be true to earn the target return. If the returns at this price miss the target, say so plainly and use the most the fund can pay. Every value creation lever must be something management could start in 100 days.",
  hf: "The reader is a portfolio manager with three minutes. Say long or short, the target and the edge: what the market believes, what you believe instead, and the dated event that closes the gap. Being honest about what would prove you wrong wins the room.",
  er: "The readers are investors and a review committee. Give the rating and 12-month target up front, tie estimates to business drivers, show what is priced in today, and list the risks that would make the call wrong: on a Buy only what pushes the stock down, on a Sell only what pushes it up. Good news for the call is never a risk to it.",
  rx: "The reader is the board (or a creditor group) of a company that cannot carry its debt. Be clear about how much debt the business can support, which claim is the fulcrum, how long the cash lasts, and which path (out-of-court exchange, amend and extend, prepackaged or full Chapter 11, sale) gets enough creditors to agree. Always give a fallback.",
  mc: "The reader is the client's CEO. Answer the question first, then prove it with three reasons that do not overlap. Compare real options on the same criteria, show the economics, and end with a plan that has owners and early results.",
};
// Rules of the trade the AI got wrong in real tests (Dec 25). Used when writing and again when checking.
// Dec 27: a bull case said older gyms "reach" 31% margins when the case says they already earn that and the newer gyms are the ones behind
const GROUPS = "When a case gives two groups different figures, the group that already has the better one can't be the one that reaches it: say the lagging group catches up. Keep each figure with the group the case gives it to, in risks and what-ifs too: never put one group's figure on the other.";
// Dec 29: the same case gave a $66.60 bull one run and $59.20 the next, because the AI picked its own multiple from a 14x to 18x range
const MULTS = "If the case gives a range of earnings multiples (what rivals trade at, say) and no multiple for a case, use the top of the range for Bull, the midpoint for Base and the bottom for Bear.";
const KNOW = {
  ib: "An all-cash bid is not a certain bid: if it needs an antitrust review, that review is its weakness, never its strength. An earnout is only paid if its target is met. A deal is accretive when the buyer's earnings per share go up.",
  pe: "Paying a lower price raises the return and paying more lowers it. A higher exit multiple than the entry multiple is a bet, not a plan. EBITDA margin and EBITDA growth are different things.",
  hf: "Upside and downside are measured from today's share price. A stock can fall even when earnings rise. Odds and cases are the team's own, not facts from the case. " + GROUPS,
  er: "Upside and downside are measured from today's share price. Consensus is the market's estimate, not the company's guidance. Odds and cases are the team's own, not facts from the case. " + GROUPS,
  rx: "In Chapter 11 a class accepts a plan with two-thirds of the dollars and more than half of the holders that vote. So a holder of more than one-third of a class can block it but can't carry the vote alone. An out-of-court exchange binds only the holders who agree. In a prepackaged Chapter 11 the votes are collected before filing. The fulcrum is the first claim that isn't paid in full.",
  mc: "Payback is upfront cost divided by yearly gain, so shorter is better. Profit can fall while sales rise. A survey shows what customers say, not what they will do.",
};
const HEADS = {
  options: { ib: ["Alternative", "Value to the client", "Certainty", "Verdict"], rx: ["Path", "Who gets what", "Speed and cost", "Holdout risk"], mc: ["Option", "For", "Against", "Verdict"] },
  risks: ["Risk", "Impact", "Mitigation"], plan: ["Lever", "What we do", "Effect on EBITDA"], diligence: ["Question", "How we check it", "Walk away if"],
  variant: ["The market thinks", "We think", "Why we're right"], wrong: ["What would prove us wrong", "How we'd see it", "What we'd do"], creditors: ["Group", "What they want", "Leverage they have"],
};
const head = (t, k) => (Array.isArray(HEADS[t]) ? HEADS[t] : (HEADS[t] || {})[k] || HEADS.options.mc);
function layout(t, k) {
  if (M.isCalc(t)) return `calculated slide: the numbers are already drawn for you. "b" = 1-2 short lines saying what the result means for the decision. Leave table, chart, kpis, phases and tree empty`;
  const kind = M.kind(t);
  if (kind === "pillars") return `"b" = exactly 3 supporting pillars, each "Pillar: one-line proof"`;
  if (kind === "table") return `"table" with head ${JSON.stringify(head(t, k))} and 3-5 rows${t === "risks" ? " (Impact is High, Medium or Low)" : ""}; cells under 14 words`;
  if (kind === "phases") return t === "catalysts" ? `"phases" with 3-4 catalysts in time order (t = the event, when = the date or window from the case in at most 5 words, d = why it moves the stock)` : `"phases" with 3-4 steps in time order (t = step, when = timing in at most 5 words, d = what happens and who owns it)`;
  if (kind === "tree") return `"tree": the case question split into 3 branches that do not overlap, each with 2-3 sub-questions, and "a" = what the case shows for that branch in under 12 words`;
  return `"b" = 3-4 bullets (max 16 words each); plus "kpis" with 2-4 big case figures, or "chart" when the case gives at least 3 comparable numbers (not both)`;
}
const shapes = {
  slide: `{"n":number (slide number),"h":string (action title),"b":[string],"kpis":[{"v":string (the figure with its unit),"l":string (what it is, max 6 words)}],"chart":{"label":string,"unit":string,"items":[{"k":string,"v":number}]},"table":{"head":[string],"rows":[[string]]},"phases":[{"t":string,"when":string,"d":string}],"tree":[{"t":string,"sub":[string],"a":string}],"notes":string (NOTES),"src":string (where the evidence is in the case, e.g. an exhibit or section the case itself names; otherwise "Case text")}`,
};
const caseBlock = (p) => `Question to answer: ${p.q || "(not given: infer the central question from the case)"}
CASE TEXT:
"""${p.text}"""`;
/* Dec 25: a real test wrote "12.0x exit" for a return calculated at 11.0x. Both figures exist, so no check could catch it. Now the AI is told the inputs. */
const used = (p) => { const D = M.INPUTS[p.track], u = (x) => x.replace("$", p.model.cur);
  return D.f.filter(([id]) => p.model.f[id] && p.model.f[id].v !== null && !(p.model.f[id].def && p.model.f[id].v === 0)).map(([id, label, un]) => `${label} ${p.model.f[id].v}${un === "dir" ? "" : " " + u(un)}`)
    .concat(D.t.flatMap((t) => p.model.t[t.id].map((r) => `${r.name} (${t.cols.slice(1).filter(([c]) => r[c] !== null && r[c] !== "").map(([c, l]) => `${u(l)}: ${r[c]}`).join(", ")})`))).join("; "); };
const mathBlock = (p) => { const L = p.model ? M.facts(p.track, p.model) : [];
  return L.length ? `CALCULATED RESULTS (done by code from the case inputs; treat as correct):\n${clean(L.join("\n"), 6000)}\nInputs behind these results (if you say what a result is based on, use exactly these): ${clean(used(p), 1800)}` : `CALCULATED RESULTS: none (the case doesn't give enough numbers). Do not state returns, valuations or paybacks of your own.`; };
const assumed = (p) => { const L = []; if (!p.model) return ""; const D = M.INPUTS[p.track];
  D.f.forEach(([id, label, u]) => { const x = p.model.f[id]; if (u !== "dir" && x && x.v !== null && !x.src && !(x.def && x.v === 0)) L.push(`${label} ${x.v}${u}`); });
  D.t.forEach((t) => p.model.t[t.id].forEach((r) => { if (!r.src) L.push(`${t.label}: ${r.name}`); }));
  return L.length ? `\nThese inputs are the team's assumptions, not case facts (say so if you mention them): ${clean(L.join("; "), 900)}` : ""; };

export const prompts = {
  facts: (p) => { const D = M.INPUTS[p.track];
    return `You are pulling the numbers out of a case so that a program can build the financial analysis for ${article(M.TRACKS[p.track].deck)} (${M.TRACKS[p.track].name}).
${caseBlock(p)}
${p.missed ? `A first reading of this case left these blank: ${p.missed}. Read the case again, line by line, and fill in everything it gives.\n` : ""}Fill in these inputs.
Single inputs ("f"):
${D.f.map(([id, l, u]) => `- ${id}: ${l}${u === "dir" ? " (Long or Short, whichever the case supports)" : u ? ` (${u})` : ""}`).join("\n")}${D.t.map((t) => `\nTable "${t.id}": ${t.label}, up to ${t.max} rows. Columns: ${t.cols.map(([c, l, ty]) => `${c} = ${l}${Array.isArray(ty) ? ` (${ty.join(" or ")})` : ty === "num" ? "" : " (text, max 8 words)"}`).join(", ")}`).join("")}
How to fill them:
- "src" comes first: find the exact words in the case that give the figure (max 15 words) and copy them. Then put the number from those words in "v".
- Fill in every input the case gives, even one mentioned once in passing (capital spending, tax, holding period, synergies). A blank is left out of the math, so leaving out a figure the case gives makes the answer wrong.
- Every "v" and every number column is a string holding a plain number in the unit shown, with no symbols: $1.35 billion in a $M field is "1350", 6% is "6".
- If a figure has to be worked out from case numbers, write the sum, never the answer: "=12*8%*3". The program does the arithmetic.
- Never assume a company's own figures (its EBITDA, profit, shares, share price, debt, cash, savings, or a bid). If the case doesn't give one, leave "v" as "": that analysis is simply skipped.
- Judgement calls the case leaves open (growth, tax rate, interest rate, exit multiple, holding period, odds) may be a sensible assumption: put it in "v" and leave "src" as "". The user will see it marked as an assumption.
- Use the asking price or the price being debated as the entry price. For a range, use the midpoint. ${EXTRA[p.track] || ""}
- "cur" is the case's currency symbol.
Return JSON {"cur":string,"f":{${D.f.map(([id]) => `"${id}":{"src":string,"v":string}`).join(",")}}${D.t.map((t) => `,"${t.id}":[{"src":string,${t.cols.map(([c]) => `"${c}":string`).join(",")}}]`).join("")}}.`; },

  storyline: (p) => { const T = M.TRACKS[p.track], calc = p.model ? M.ready(p.track, p.model) : [];
    return `You are ${T.judge}, helping a student build ${article(T.deck)} on this case. ${GUIDE[p.track]} ${KNOW[p.track]}
${caseBlock(p)}
${mathBlock(p)}${assumed(p)}
Write the storyline, answer first, then the support. Exactly ${p.n} slides. Slide 1 is type "title", slide 2 is type "exec". Read in order, the titles alone must tell the whole story, and each slide makes one point the others don't.
Slide types you may use: ${M.USE[p.track].map((t) => `${t} (${M.typeName(p.track, t)})`).join(", ")}.${calc.length ? `
Include exactly one slide of each of these calculated types, and make its title say what the result means: ${calc.map((t) => `${t} (${M.typeName(p.track, t)})`).join(", ")}.` : ""}
${RULES}
Return JSON {"title":string (deck title, max 10 words),"answer":string (the recommendation in one sentence, max 30 words),"slides":[{"h":string (action title),"type":string}]}.`; },

  slides: (p) => { const T = M.TRACKS[p.track], d = p.deck;
    return `You are writing slides for ${article(T.deck)} titled "${d.title}". ${GUIDE[p.track]} ${KNOW[p.track]}
Recommendation: ${d.answer}
Full storyline: ${d.slides.slice(1).map((s, i) => `${i + 2}. ${s.h || "(new slide)"}`).join(" | ")}
${caseBlock(p)}
${mathBlock(p)}${assumed(p)}
Write these slides:
${p.idx.map((i) => { const s = d.slides[i]; return `${i + 1}. [${s.type}] ${s.h ? s.h : "(write the action title: make a point the other slides don't)"}\n   Layout: ${layout(s.type, p.track)}.${p.how ? `\n   What it says now: ${s.body || "(empty)"}` : ""}`; }).join("\n")}
${p.how ? `The team wants this change: "${p.how}". Make it, and keep everything else that works. You may improve the title.` : `Return each given title in "h" unchanged.`}
Write all ${p.idx.length}: "slides" must have exactly ${p.idx.length} item${p.idx.length > 1 ? "s" : ""}, numbered ${p.idx.map((i) => i + 1).join(", ")}, and none of them blank. Every slide needs its "notes". Don't repeat evidence that belongs on another slide. ${RULES}
Return JSON {"slides":[${shapes.slide.replace("NOTES", T.out === "doc" ? "the paragraph that sits under this heading in the written " + T.deck.toLowerCase() + ": 2-4 plain sentences that make the argument and don't just repeat the bullets" : "what the presenter says, 2-3 spoken sentences")}]}. Leave a list empty when the layout doesn't use it.`; },

  // reads finished lines back against the case. p.lines = [text]
  proof: (p) => `You are the last fact check before a student presents this ${M.TRACKS[p.track].deck.toLowerCase()}. The numbers were calculated by code and are right. Your job is to find lines that say something FALSE.
${caseBlock(p)}
${mathBlock(p)}${assumed(p)}
Rules of the trade: ${KNOW[p.track]}
LINES (words in brackets at the start name the table column; don't repeat them):
${p.lines.map((l, i) => `[${i + 1}] ${l}`).join("\n")}
Check every line against the case and the results, one at a time:
- Wrong side: does it credit a bid, option, group or company with something the case says about another one, or call its weakness a strength?
- Wrong comparison: when it says inside, above, below, both, all, highest, fastest, covers or exceeds, do the numbers agree?
- Wrong subject: does it say something rose, fell, recovered or will improve when the case says that about something else, or says nothing of the kind?
- Made up: does it state a trend, cause, date, promise or party as fact that the case never gives?
- Against the rules of the trade above?
Lines marked (Could go wrong) are things that might happen, so never change one because it hasn't happened. Fix it only when it gives a figure to the wrong group, period or measure, and keep it a risk.
Leave a line alone when it is a recommendation, an opinion, a plan, a question, or starts with "Assumption:", when it is only a matter of style, or when you can't point to the words or result that prove it wrong. Most lines are fine.
Return JSON {"fixes":[{"line":number,"why":string (what the case or result really says, max 20 words),"text":string (the whole line rewritten so it is true: same format, same length or shorter, only figures from the case or results)}]}. If every line is true return {"fixes":[]}.`,

  qa: (p) => { const T = M.TRACKS[p.track], d = p.deck;
    return `You are ${T.judge}, judging ${article(T.deck)} presented by students. You are fair, specific and hard to impress: 5 is an average student deck, 8 wins most rooms, 10 is professional work.
They recommend: ${d.answer}
THE DECK:
${d.slides.map((s, i) => (i ? `${i + 1}. [${s.type}] ${s.h}\n${s.body || ""}` : "")).filter(Boolean).join("\n")}
${caseBlock(p)}
${mathBlock(p)}
1) Score each of these, 1 to 10, with one sentence on why: ${T.crit.map((c, i) => `${i + 1}. ${c}`).join("; ")}.
2) Name the 3 changes that would raise the score most. Each is about one slide (its number) and says what is wrong and exactly what to change, as an instruction the student can follow.
3) Ask the 6 hardest questions you would ask in the room, each with a strong 2-3 sentence answer the student can give.
${RULES}
Return JSON {"scores":[{"s":number,"why":string}] (same order as the criteria),"fixes":[{"n":number (slide number),"issue":string (max 18 words),"fix":string (max 35 words)}],"qa":[{"q":string,"a":string}]}.`; },
};
const EXTRA = {
  ib: "Put each valuation method the case gives in methods. A bid's value is its full headline value; cash is only what is paid at closing.",
  hf: "Give three cases named Bull, Base and Bear whose odds add up to 100. " + MULTS + " " + GROUPS, er: "Give three cases named Bull, Base and Bear whose odds add up to 100. " + MULTS + " " + GROUPS,
  rx: "List debt from first paid to last paid. Claims that rank equally get the same rank number. Leave spare cash and bankruptcy costs blank unless the case states them.",
  mc: "Use pl only when the case compares profit in two periods, and list every revenue and cost line so they add up to profit. Use size only when the case asks how big a market is. Use opts for choices the case puts a cost or yearly gain on.",
};
function article(w) { return (/^[aeiou]/i.test(w) ? "an " : "a ") + w.toLowerCase(); }

// JSON schemas for guaranteed-valid answers (every object closed, no optional keys)
const S = { type: "string" }, N = { type: "number" }, A = (items) => ({ type: "array", items }), O = (properties) => ({ type: "object", properties, required: Object.keys(properties), additionalProperties: false });
export const schemas = {
  facts: (p) => { const D = M.INPUTS[p.track]; return O({ cur: S, f: O(Object.fromEntries(D.f.map(([id]) => [id, O({ src: S, v: S })]))), ...Object.fromEntries(D.t.map((t) => [t.id, A(O({ src: S, ...Object.fromEntries(t.cols.map(([c]) => [c, S])) }))])) }); },
  storyline: () => O({ title: S, answer: S, slides: A(O({ h: S, type: S })) }),
  slides: () => O({ slides: A(O({ n: N, h: S, b: A(S), kpis: A(O({ v: S, l: S })), chart: O({ label: S, unit: S, items: A(O({ k: S, v: N })) }), table: O({ head: A(S), rows: A(A(S)) }), phases: A(O({ t: S, when: S, d: S })), tree: A(O({ t: S, sub: A(S), a: S })), notes: S, src: S })) }),
  proof: () => O({ fixes: A(O({ line: N, why: S, text: S })) }),
  qa: () => O({ scores: A(O({ s: N, why: S })), fixes: A(O({ n: N, issue: S, fix: S })), qa: A(O({ q: S, a: S })) }),
};
/* Numbers the way people write them -> plain numbers: "$7 million" or "7M" -> 7, "1.35 billion" -> 1350 (in a $M field), "12.0x EBITDA" -> 12.0,
   "10x to 12x" -> the midpoint. Sums ("=12*8%*3") and anything unclear pass through untouched. big = the field is in millions. */
const ONE = "[$€£¥₹]?\\s*([-−]?(?:\\d[\\d,]*(?:\\.\\d+)?|\\.\\d+))\\s*(%|percent|times|thousand|million|billion|mm|bn|bps|[xkmb])?(?![\\w.])";
const LEAD = "^\\s*(?:about|around|roughly|approx\\.?|approximately|nearly|over|up to|~)?\\s*";
const RANGE = new RegExp(`${LEAD}${ONE}\\s*(?:-|–|—|to)\\s*${ONE}\\D*$`, "i"), SINGLE = new RegExp(`${LEAD}${ONE}[^\\d+*/()]*$`, "i");
export function plain(v, big) {
  if (typeof v !== "string" || /^\s*=/.test(v) || !/\d/.test(v)) return v;
  const size = (u) => ({ billion: 1000, bn: 1000, b: 1000, million: 1, mm: 1, m: 1, thousand: 0.001, k: 0.001 })[String(u || "").toLowerCase()];
  const one = (n, u) => { const x = parseFloat(String(n).replace(/,/g, "").replace("−", "-")), s = size(u); return s === undefined ? (/bps/i.test(u || "") ? x / 100 : x) : big ? +(x * s).toFixed(6) : null; };
  let m = RANGE.exec(v);
  if (m) { const u2 = m[4], u1 = m[2] || u2, a = one(m[1], u1), b = one(m[3], u2); return a === null || b === null || a > b ? v : `=(${a}+${b})/2`; } // 500-120 is a subtraction, not a range
  m = SINGLE.exec(v); if (!m) return v;
  const x = one(m[1], m[2]); return x === null ? v : String(x);
}
// the AI's flat answer -> the model shape deckmath uses, with every number checked against the case text
export const toModel = (track, r, text) => { const D = M.INPUTS[track], x = r && typeof r === "object" ? r : {}, f = {}, F = x.f && typeof x.f === "object" ? x.f : {};
  D.f.forEach(([id, , u]) => { const y = F[id]; if (y && typeof y === "object") f[id] = u === "dir" ? y : { ...y, v: plain(y.v, /M$/.test(u)) }; });
  const rows = (t) => (Array.isArray(x[t.id]) ? x[t.id] : []).filter((q) => q && typeof q === "object").map((q) => ({ ...q, ...Object.fromEntries(t.cols.filter((c) => c[2] === "num").map(([c, l]) => [c, plain(q[c], /\$M/.test(l) || q.basis === "$M")])) }));
  return M.fill(track, M.ground(track, M.audit(track, { cur: x.cur, f, t: Object.fromEntries(D.t.map((t) => [t.id, rows(t)])) }, text), text), text); };

// validates and trims what the browser sends, so a prompt can't be bent into something else
export function parseInput(body) {
  const action = String(body.action || "");
  if (!["storyline", "slides", "qa"].includes(action)) return { error: "Unknown action" };
  const text = clean(body.text, MAXC).trim();
  if (text.length < 300) return { error: "Add the case text first (at least a few paragraphs)." };
  const track = M.track(body.track);
  const out = { action, track, text, q: clean(body.q, 300), n: Math.min(15, Math.max(6, Math.round(+body.n || 10))) };
  if (action !== "storyline") {
    out.model = body.model && typeof body.model === "object" ? M.tidy(track, body.model) : null;
    const d = body.deck || {};
    const slides = (Array.isArray(d.slides) ? d.slides : []).slice(0, 20).map((s, i) => ({ h: clean(s && s.h, 160), type: i ? M.okType(track, String((s && s.type) || ""), out.model) : "title", body: clean(s && s.body, 900) }));
    if (slides.length < 2) return { error: "Missing storyline" };
    out.deck = { title: clean(d.title, 120), answer: clean(d.answer, 300), slides };
    if (action === "slides") {
      const idx = [...new Set((Array.isArray(body.idx) ? body.idx : []).map(Number))].filter((i) => Number.isInteger(i) && i > 0 && i < slides.length).slice(0, 3);
      if (!idx.length) return { error: "No slides to write" };
      out.idx = idx; out.how = clean(body.how, 240).trim();
    }
  }
  return out;
}

/* The fact check (Dec 25: every number was right, but real decks still said "the larger retailer wins on antitrust" when it was the one under review).
   refs = [[object, key, true for a label that sits under a big number, column heading]], one per line of text. A fix is used only if it stays about the same length and brings in no figure that isn't in the case or the results. */
const CLAIMS = ["variant", "diligence"]; // first column = what the market believes, what we'd ask: not statements of fact
const RISKS = ["wrong", "risks"]; // first column = what could go wrong. Jan 1: one said "older gyms' 18% margin" (they earn 31%) and nothing had checked it
export const textRefs = (s, type) => { const R = [], add = (o, k) => { if (o && typeof o[k] === "string" && /[a-z]{3}/i.test(o[k])) R.push([o, k]); }, each = (l, f) => (Array.isArray(l) ? l : []).forEach(f);
  each(s.b, (_, i) => add(s.b, i)); each(s.kpis, (k) => { if (k && typeof k.l === "string" && k.l.trim()) R.push([k, "l", true]); }); each(s.table && s.table.rows, (r) => each(r, (_, i) => { if (typeof r[i] === "string" && /[a-z]{3}/i.test(r[i]) && (i || !CLAIMS.includes(type))) R.push([r, i, false, !i && RISKS.includes(type) ? "Could go wrong" : clean((s.table.head || [])[i], 40)]); })); each(s.phases, (x) => add(x, "d")); each(s.tree, (x) => add(x, "a")); add(s, "notes"); return R; };
export function useFixes(p, refs, r) {
  const is = M.known(`${p.text}\n${p.q}`, p.model ? M.facts(p.track, p.model) : []), figs = (t) => [...String(t).matchAll(M.FIG)].map((m) => m[2].replace(/[.,]+$/, ""));
  let n = 0;
  (r && Array.isArray(r.fixes) ? r.fixes : []).forEach((x) => { const ref = refs[Math.round(+(x && x.line)) - 1]; let t = clean(x && x.text, 900).replace(/^\s*\[\d+\]\s*/, "").trim(); if (!ref || !t) return; if (ref[3] && t.startsWith(`(${ref[3]})`)) t = t.slice(ref[3].length + 2).trim();
    const old = ref[0][ref[1]], had = figs(old); if (!/[.!?]$/.test(old)) t = t.replace(/\.$/, "");
    if (t === old || (ref[2] && figs(t).length) || /^assumption:/i.test(old) || t.length > Math.max(old.length * 1.5, old.length + 40) || figs(t).some((f) => !had.includes(f) && !is(parseFloat(f.replace(/,/g, ""))))) return;
    ref[0][ref[1]] = t; n++; });
  return n;
}

export default async (req, context) => {
  if (req.method !== "POST") return json(405, { error: "POST only" });
  let body;
  try { body = await req.json(); } catch (e) { return json(400, { error: "Bad request" }); }
  const t0 = Date.now();
  return elsewhere(req, await write(req, context, body), "casedeck", body, t0);
};

async function write(req, context, body) {
  const p = parseInput(body);
  if (p.error) return json(400, { error: p.error });
  const user = await getUser(req);
  if (!user || !user.id) return json(401, { error: "Sign in to use AI features", code: "not_granted" });
  let plan = "free";
  try { plan = (await isOwnerUser(user)) ? "owner" : tierOf(await getBilling(user.id)); } catch (e) {}
  if (plan === "free") return json(402, { error: "Track desks are part of Pro.", code: "pro" });
  const t0 = Date.now(), left = () => 55000 - (Date.now() - t0); // Netlify stops us at 60s
  const ask = (step, more, q = p) => runAI(req, context, { prompt: prompts[step](q), schema: schemas[step](q), tier: "deck", tag: `casedeck-${step}-${p.track}`, ...more });
  // never holds up or fails the deck: if there's no time or no answer, the text stays as written
  const check = async (refs, was) => { if (!refs.length || left() < 13000) return;
    try { const r = await ask("proof", { maxTokens: 6000, budgetMs: Math.min(20000, left() - 2000), prepaid: { left: was, extra: true } }, { ...p, lines: refs.map(([o, k, , head]) => (head ? `(${head}) ` : "") + o[k]) });
      if (r.ok) { const n = useFixes(p, refs, (await r.json()).result); if (n) console.log("casedeck fact check", p.track, p.action, n, "of", refs.length); } } catch (e) { console.error("casedeck fact check", String(e)); } };
  if (p.action === "qa") return ask("qa", { maxTokens: 9000, budgetMs: 45000 });
  if (p.action === "slides") { // the AI sometimes hands back a blank slide and calls it done (2 of 7 live tries on Dec 25): ask again for just those
    const r = await ask("slides", { maxTokens: 9000, budgetMs: 45000 });
    if (!r.ok) return r;
    const a = await r.json(), good = (x, idx) => ((x && Array.isArray(x.slides) && x.slides) || []).filter((s) => s && idx.includes(+s.n - 1) && M.wrote(p.deck.slides[+s.n - 1].type, s));
    let got = good(a.result, p.idx);
    const miss = p.idx.filter((i) => !got.some((s) => +s.n === i + 1));
    if (miss.length && left() > 12000) {
      console.log("casedeck blank slides", p.track, miss.length, "of", p.idx.length);
      const r2 = await ask("slides", { maxTokens: 9000, budgetMs: left(), prepaid: { left: a.left, extra: true } }, { ...p, idx: miss });
      if (r2.ok) got = got.concat(good((await r2.json()).result, miss));
    }
    await check(got.flatMap((s) => textRefs(s, p.deck.slides[+s.n - 1].type)), a.left);
    return json(200, { ...a, result: { ...a.result, slides: got } });
  }
  // storyline = read the numbers, calculate, then write. Counts as one AI use; both halves fit inside Netlify's 60s.
  const r1 = await ask("facts", { maxTokens: 6000, budgetMs: 22000 });
  if (!r1.ok) return r1;
  const a = await r1.json();
  p.model = toModel(p.track, a.result, p.text);
  // something the case gives is still blank, or nothing could be calculated: read it once more before building a story on it
  const miss = M.gaps(p.track, p.model, p.text), none = !M.ready(p.track, p.model).length;
  if ((miss.length || none) && left() > 39000) {
    const blank = M.INPUTS[p.track].f.filter(([id]) => p.model.f[id].v === null).map((x) => x[1]).concat(miss.filter((g) => g.row).map((g) => g.label));
    console.log("casedeck second reading", p.track, miss.map((g) => g.id).join(",") || "nothing to calculate");
    const again = await ask("facts", { maxTokens: 6000, budgetMs: left() - 27000, prepaid: { left: a.left, extra: true } }, { ...p, missed: clean(blank.join(", "), 400) || "the tables" });
    if (again.ok) p.model = M.merge(p.track, p.model, toModel(p.track, (await again.json()).result, p.text));
  }
  const r2 = await ask("storyline", { maxTokens: 6000, budgetMs: Math.min(28000, left()), prepaid: { left: a.left } });
  if (!r2.ok) return r2;
  const b = await r2.json(), z = b.result && typeof b.result === "object" ? b.result : {};
  await check([[z, "title"], [z, "answer"]].concat((Array.isArray(z.slides) ? z.slides : []).map((s) => [s, "h"])).filter(([o, k]) => o && typeof o[k] === "string" && o[k].trim()), a.left);
  return json(200, { ...b, result: { ...b.result, track: p.track, model: p.model } });
}

// Track desks: everything is Pro and that is enforced on the server, and the browser can't bend the prompts.
import test, { beforeEach } from "node:test";
import assert from "node:assert/strict";
import { installBackend, user, post, setEnv, UID } from "./helpers.mjs";
import handler, { parseInput, prompts, schemas, toModel, plain, textRefs, useFixes } from "../netlify/functions/casedeck.mjs";

const CASE = "Luma Coffee case. Revenue was $96 million in 2024, $81 million in 2023 and $70 million in 2022. ".repeat(6);
const DECK = { title: "Luma should franchise", answer: "Franchise new markets.", slides: [{ h: "t", type: "title" }, { h: "Franchising wins", type: "exec" }, { h: "Options compared", type: "options" }] };
const STORY = '{"title":"Luma should franchise","answer":"Franchise new markets.","slides":[{"h":"t","type":"title"}]}';
const future = Date.now() + 30 * 864e5;
let be;
beforeEach(() => { setEnv(); be = installBackend({ users: { free: user(1), pro: user(2), trial: user(3) }, anthropicText: STORY });
  be.put("billing", UID(2), UID(2), { paid: true, plan: "monthly", until: future });
  be.put("billing", UID(3), UID(3), { trialUntil: future }); });
const call = (body, tok) => handler(post("casedeck", body, tok), { ip: "1.2.3.4" });

test("everything is paywalled: a free account is refused before any AI call", async () => {
  for (const action of ["storyline", "slides", "qa"]) for (const track of ["ib", "pe", "hf", "er", "rx", "mc"]) {
    const r = await call({ action, track, text: CASE, deck: DECK, idx: [1] }, "free");
    assert.equal(r.status, 402, action); assert.equal((await r.json()).code, "pro");
  }
  assert.ok(!be.calls.some((c) => c.host === "api.anthropic.com"));
  assert.equal(be.get ? be.get("ai_usage", UID(1)) : undefined, undefined);
});

// a private equity case, and what the live AI sent back for it on Dec 25, 2026: capex blank although the case gives it
const PE = "Pinecrest Veterinary (made up) owns 84 animal clinics in 9 states. Revenue is $310 million and EBITDA is $48 million, up 9% a year for the last three years. Capex is $7 million a year. The tax rate is 25%. The founder is asking 12.0x EBITDA. Lenders have offered debt of 5.5x EBITDA at 9.5% interest. Your fund holds companies for 5 years and needs a 20% IRR. Similar clinic groups have been sold at 10x to 12x EBITDA.";
const read = (over = {}) => ({ cur: "$", f: Object.fromEntries(Object.entries({ ebitda: "48", growth: "9", entry: "12.0", leverage: "5.5", rate: "9.5", capex: "7", tax: "25", years: "5", exit: "=(10+12)/2", target: "20", ...over }).map(([k, v]) => [k, { src: "", v }])) });
const irr = (m) => globalThis.MA_DECKMATH.view("pe", "returns", m).kpis.map((k) => k.v);
// answers the AI gives, in order; a number = an HTTP error. Returns the requests it was sent.
const ai = (...replies) => { const inner = globalThis.fetch, sent = [];
  globalThis.fetch = async (u, o) => { if (!String(u).includes("api.anthropic.com")) return inner(u, o); sent.push(JSON.parse(o.body)); const r = replies.shift();
    return typeof r === "number" ? new Response("{}", { status: r }) : new Response(JSON.stringify({ content: [{ type: "text", text: typeof r === "string" ? r : JSON.stringify(r) }], stop_reason: "end_turn" }), { status: 200 }); };
  return sent; };

const NOFIX = { fixes: [] };

test("a number the case gives is never lost, however the AI writes it", () => {
  for (const v of ["7", "7M", "$7M", "$7 million", "$7 million a year", "about $7 million", "0.007 billion", "", "null"]) assert.equal(toModel("pe", read({ capex: v }), PE).f.capex.v, 7, v);
  const right = irr(toModel("pe", read(), PE)); assert.equal(right[0], "16.5%");
  assert.deepEqual(irr(toModel("pe", read({ capex: "" }), PE)), right, "the live failure: blank capex gave 17.8% and a price $15M too high");
  assert.deepEqual(irr(toModel("pe", read({ entry: "12.0x EBITDA", target: "20% IRR", years: "5 years", growth: "9% a year", exit: "10x to 12x" }), PE)), right);
  const m = toModel("pe", read({ capex: "" }), PE); assert.match(m.f.capex.src, /Capex is \$7 million/, "a number the code found shows its line too");
  assert.equal(plain("1.35 billion", true), "1350"); assert.equal(plain("$42.50 per share", false), "42.5"); assert.equal(plain("250 bps", false), "2.5"); assert.equal(plain("10-12", false), "=(10+12)/2");
  for (const v of ["=12*8%*3", "500-120", "(10+12)/2", "Q3 2024 and 7", "n/a", ""]) assert.equal(plain(v, true), v, "left alone: " + v);
});

test("a company's own figures are never assumed, judgement calls may be", () => {
  const T = "Harbor Lane (made up). EBITDA is $62 million and net debt is $40 million. Listed peers trade at 8.5x to 10.5x EBITDA. The DCF gives $590 million to $690 million. Bid 1 is $640 million, all cash. Bid 2 is $585 million in cash plus up to $80 million more.", v = (x, src = "") => ({ src, v: x });
  // what the live AI sent on Dec 25: a buyer the case never describes
  const m = toModel("ib", { cur: "$", f: { ebitda: v("62", "EBITDA is $62 million"), netDebt: v("40", "net debt is $40 million"), acqNI: v("300"), acqShares: v("100"), acqPrice: v("50"), tgtNI: v("37.2"), dealPrice: v("640", "$640 million"), debtRate: v("6"), tax: v("25"), synergies: v("10") },
    methods: [{ src: "8.5x to 10.5x", name: "Peers", low: "8.5", high: "10.5", basis: "x EBITDA" }, { src: "", name: "DCF", low: "590", high: "690", basis: "$M" }], offers: [{ src: "", name: "Bid 1", value: "640", cash: "640" }, { src: "", name: "Bid 2", value: "=585+80", cash: "585" }, { src: "", name: "Invented bid", value: "777", cash: "700" }] }, T);
  assert.deepEqual(globalThis.MA_DECKMATH.ready("ib", m), ["football", "bids"], "no accretion slide out of thin air");
  for (const id of ["acqNI", "acqShares", "acqPrice", "tgtNI", "synergies"]) assert.equal(m.f[id].v, null, id); assert.equal(m.f.debtRate.v, 6); assert.equal(m.f.ebitda.v, 62);
  assert.deepEqual(m.t.offers.map((o) => o.name), ["Bid 1", "Bid 2"]); assert.equal(m.t.offers[1].value, 665);
  const pe = toModel("pe", read({ exit: "13", growth: "8" }), PE.replace("up 9% a year for the last three years", "and growing")); assert.equal(pe.f.exit.v, 13); assert.equal(pe.f.growth.v, 8); assert.equal(pe.f.growth.src, "");
  const rx = toModel("rx", { cur: "$", f: { ebitda: v("95", "EBITDA is $95 million"), cash: v("45", "$45 million of cash"), burn: v("6", "burning $6 million a month"), spare: v("=45-6*3"), costs: v("20") }, debt: [] }, "EBITDA is $95 million. It has $45 million of cash and is burning $6 million a month. 3 plants lose money.");
  assert.equal(rx.f.spare.v, 0); assert.equal(rx.f.costs.v, 0); assert.equal(rx.f.cash.v, 45);
  assert.match(prompts.facts({ track: "ib", text: T, q: "", n: 10 }), /Never assume a company's own figures/);
});

test("a blank the code can't settle gets a second reading, still one AI use", async () => {
  const text = PE.replace("Capex is $7 million a year.", "Capex fell from $9 million to $7 million a year.");
  let sent = ai(read({ capex: "" }), read(), STORY, NOFIX), r = await call({ action: "storyline", track: "pe", text }, "pro"), j = await r.json();
  assert.equal(sent.length, 4); assert.match(sent[1].messages[0].content, /left these blank: Capex a year/); assert.match(sent[3].messages[0].content, /last fact check/); assert.equal(j.result.model.f.capex.v, 7); assert.equal(j.left, 99);
  sent = ai(read({ capex: "" }), 529, STORY, NOFIX); r = await call({ action: "storyline", track: "pe", text }, "pro"); j = await r.json();
  assert.equal(r.status, 200, "a failed second reading never loses the first"); assert.equal(j.result.model.f.ebitda.v, 48); assert.equal(j.result.model.f.capex.v, null); assert.equal(j.left, 98);
});

test("a blank slide is never passed off as written: only the missing ones are asked for again", async () => {
  const s = (n, o = {}) => ({ n, h: "T", b: [], kpis: [], table: { head: [], rows: [] }, phases: [], tree: [], notes: "", src: "", ...o }), T = { table: { head: ["A", "B"], rows: [["x", "y"]] } };
  let sent = ai({ slides: [s(2, { b: ["Fine"] }), s(3)] }, { slides: [s(3, T)] }, NOFIX), r = await call({ action: "slides", text: CASE, deck: DECK, idx: [1, 2] }, "pro"), j = await r.json();
  assert.equal(sent.length, 3); assert.match(sent[1].messages[0].content, /exactly 1 item, numbered 3,/); assert.deepEqual(j.result.slides.map((x) => x.n), [2, 3]); assert.equal(j.left, 99);
  sent = ai({ slides: [s(2, { b: ["Fine"] })] }, { slides: [s(3)] }, NOFIX); r = await call({ action: "slides", text: CASE, deck: DECK, idx: [1, 2] }, "pro"); j = await r.json();
  assert.equal(sent.length, 3, "one retry and one fact check, not a loop"); assert.deepEqual(j.result.slides.map((x) => x.n), [2]);
});

test("storyline reads the numbers, calculates, then writes, and counts as one AI use", async () => {
  const facts = JSON.stringify({ cur: "$", f: { ebitda: { v: "96", src: "EBITDA was $96 million" }, exit: { v: "9", src: "invented quote" } } });
  let n = 0; const inner = globalThis.fetch, sent = [];
  globalThis.fetch = async (u, o) => { if (!String(u).includes("api.anthropic.com")) return inner(u, o); sent.push(JSON.parse(o.body)); return new Response(JSON.stringify({ content: [{ type: "text", text: n++ > 1 ? STORY : facts }], stop_reason: "end_turn" }), { status: 200 }); };
  const r = await call({ action: "storyline", track: "pe", text: CASE, n: 10 }, "pro"), j = await r.json();
  assert.equal(r.status, 200); assert.equal(sent.length, 4, "nothing could be calculated, so it reads twice; then writes, then checks"); assert.equal(n, 4);
  assert.equal(j.result.title, "Luma should franchise"); assert.equal(j.result.track, "pe");
  assert.equal(j.result.model.f.ebitda.v, 96); assert.equal(j.result.model.f.ebitda.src, "EBITDA was $96 million");
  assert.equal(j.result.model.f.exit.src, "", "a number that isn't in the case is an assumption, whatever the AI claims");
  assert.equal(j.left, 99); // Pro gets 100 a day: one used, not two
  assert.ok(sent.every((b) => b.output_config.format.type === "json_schema"));
});

// real sentences from the Dec 25 run: every number was right, the words around them weren't
const IB = "Harbor Lane Outfitters (made up) is a family-owned retailer with 74 stores. EBITDA is $62 million and net debt is $40 million. Listed peers trade at 8.5x to 10.5x EBITDA. Recent deals were done at 9.5x to 12.0x EBITDA. The DCF gives $590 million to $690 million. Bid 1 is from a larger retailer: $640 million, all cash at closing. Its stores overlap in 11 markets and counsel expects an antitrust review of about 8 months. Bid 2 is from a private equity fund: $585 million in cash at closing plus up to $80 million more if EBITDA reaches $75 million within two years.";
const IBM = () => globalThis.MA_DECKMATH.tidy("ib", { cur: "$", f: { ebitda: { v: 62, src: "EBITDA is $62 million" } }, t: { methods: [{ name: "Peers", low: 8.5, high: 10.5, basis: "x EBITDA", src: "x" }, { name: "Deals", low: 9.5, high: 12, basis: "x EBITDA", src: "x" }, { name: "DCF", low: 590, high: 690, basis: "$M", src: "x" }], offers: [{ name: "Larger retailer", value: 640, cash: 640, src: "x" }, { name: "PE fund", value: 665, cash: 585, src: "x" }] } });

test("the comparisons are worked out in code, not left to the AI", () => {
  const L = globalThis.MA_DECKMATH.facts("ib", IBM()).join("\n");
  assert.match(L, /Larger retailer at \$640M is INSIDE the overlap/); assert.match(L, /PE fund at \$665M is \$14M ABOVE the overlap/); assert.match(L, /highest total value: PE fund/); assert.match(L, /most money paid at closing: Larger retailer/);
  assert.doesNotMatch(L, /[Cc]ertain/, "cash at closing is not the same as a certain deal");
  const p = { ...parseInput({ action: "storyline", track: "rx", text: IB }), model: globalThis.MA_DECKMATH.tidy("rx", { f: { ebitda: { v: 95, src: "x" }, low: { v: 5, src: "x" }, base: { v: 5.75, src: "" }, high: { v: 6.5, src: "x" } }, t: { debt: [{ name: "A", amt: 80, rate: 8, rank: 1, src: "x" }, { name: "B", amt: 600, rate: 9, rank: 2, src: "x" }] } }) };
  assert.doesNotMatch(prompts.storyline(p), /bankruptcy[^.;\n]* 0\$M/i, "a standard zero isn't an assumption to write about"); assert.match(prompts.storyline(p), /can't carry the vote alone/);
});

test("the fact check fixes false sentences, and nothing else gets through", async () => {
  const s = (n, o = {}) => ({ n, h: "T", b: [], kpis: [], table: { head: [], rows: [] }, phases: [], tree: [], notes: "", src: "", ...o }), deck = { title: "D", answer: "Take the PE bid", slides: [{ h: "D", type: "title" }, { h: "Both bids compared", type: "analysis" }] };
  const slide = s(2, { b: ["The overlap brackets both bids", "Larger retailer wins on antitrust", "Assumption: staff costs rise", "PE bid is the highest", "Ask for more cash"], kpis: [{ v: "$585M", l: "PE cash today" }, { v: "11", l: "markets" }], notes: "The bid is good." });
  let uses = 0; // the check itself is never charged
  const go = async (fix) => { uses++; const sent = ai({ slides: [JSON.parse(JSON.stringify(slide))] }, fix), r = await call({ action: "slides", track: "ib", text: IB, model: IBM(), deck, idx: [1] }, "pro"), j = await r.json(); return { sent, r, j, x: j.result.slides[0] }; };
  let a = await go({ fixes: [{ line: 1, why: "", text: "The overlap brackets the $640M bid only." }, { line: 2, why: "", text: "Larger retailer carries the antitrust risk" }, { line: 3, why: "", text: "Staff costs fall" }, { line: 4, why: "", text: "PE bid is the highest by $999M" }, { line: 5, why: "", text: "Ask for more cash " + "and more ".repeat(20) }, { line: 6, why: "", text: "PE cash: $585M" }, { line: 99, why: "", text: "x" }, null, { line: 8, why: "", text: "" }] });
  assert.deepEqual(a.x.b, ["The overlap brackets the $640M bid only", "Larger retailer carries the antitrust risk", "Assumption: staff costs rise", "PE bid is the highest", "Ask for more cash"], "false lines fixed; assumptions, new figures and rambling left out");
  assert.equal(a.x.kpis[0].l, "PE cash today"); assert.equal(a.x.notes, "The bid is good."); assert.equal(a.j.left, 99, "still one AI use"); assert.equal(a.sent.length, 2); assert.match(a.sent[1].messages[0].content, /\[2\] Larger retailer wins on antitrust/);
  for (const bad of [529, "not json", { fixes: "no" }, {}]) { a = await go(bad); assert.equal(a.r.status, 200); assert.deepEqual(a.x.b, slide.b, "a failed check never loses the slide"); assert.equal(a.j.left, 100 - uses); }
  const sent = ai(read(), { title: "T", answer: "Pass", slides: [{ h: "T", type: "title" }, { h: "A higher price lifts returns", type: "exec" }] }, { fixes: [{ line: 4, why: "", text: "A lower price lifts returns" }] }), r = await call({ action: "storyline", track: "pe", text: PE + " ".repeat(5) }, "pro"), j = await r.json();
  assert.equal(sent.length, 3); assert.equal(j.result.slides[1].h, "A lower price lifts returns"); assert.equal(j.left, 99 - uses);
});

test("what the market believes and what we'd ask are not 'corrected'", () => {
  const T = { table: { head: ["The market thinks", "We think"], rows: [["The churn spike is permanent", "Churn is back to 3.2%"]] }, b: [], notes: "" };
  for (const type of ["variant", "diligence"]) assert.deepEqual(textRefs(T, type).map(([o, k]) => o[k]), ["Churn is back to 3.2%"], type);
  assert.equal(textRefs(T, "options").length, 2); assert.equal(textRefs(T, "options")[1][3], "We think");
  const p = { text: IB, q: "", track: "ib", model: null }, refs = textRefs(T, "options"); assert.equal(useFixes(p, refs, { fixes: [{ line: 2, why: "", text: "(We think) Churn has eased" }] }), 1); assert.equal(T.table.rows[0][1], "Churn has eased", "the column name isn't copied into the cell");
});

test("a desk refused by the AI service gets its answer from another copy of the function", async () => {
  const inner = globalThis.fetch, seen = [];
  globalThis.fetch = async (url, o = {}) => { const u = String(url); if (u.includes("api.anthropic.com")) return new Response("{}", { status: 403 });
    if (u.startsWith("https://mnaprep.com/")) { seen.push([u, JSON.parse(o.body).action]); return new Response('{"result":{"slides":[{"n":2}]}}', { status: 200 }); } return inner(url, o); };
  const r = await call({ action: "slides", text: CASE, deck: DECK, idx: [1] }, "pro"); assert.equal(r.status, 200); assert.equal((await r.json()).result.slides[0].n, 2);
  assert.deepEqual(seen, [["https://mnaprep.com/.netlify/functions/casedeck", "slides"]]);
});

test("signed-out caller is refused", async () => {
  assert.equal((await call({ action: "slides", text: CASE, deck: DECK, idx: [1] })).status, 401);
  assert.equal((await call({ action: "storyline", text: CASE })).status, 401);
});

test("paid and trial accounts get full slides and Q&A", async () => {
  for (const tok of ["pro", "trial"]) {
    assert.equal((await call({ action: "slides", text: CASE, deck: DECK, idx: [1, 2] }, tok)).status, 200, tok);
    assert.equal((await call({ action: "qa", text: CASE, deck: DECK }, tok)).status, 200, tok);
  }
});

test("input is validated and trimmed", () => {
  assert.ok(parseInput({ action: "hack", text: CASE }).error);
  assert.ok(parseInput({ action: "storyline", text: "too short" }).error);
  assert.equal(parseInput({ action: "storyline", text: CASE, n: 99 }).n, 15);
  assert.equal(parseInput({ action: "storyline", text: "x".repeat(90000) }).text.length, 60000);
  const p = parseInput({ action: "slides", text: CASE, deck: DECK, idx: [0, 1, 2, 2, 9, -1, 1] });
  assert.deepEqual(p.idx, [1, 2]); // never the title slide, no repeats, only real slides
  assert.ok(parseInput({ action: "slides", text: CASE, deck: DECK, idx: [0] }).error);
  assert.equal(parseInput({ action: "storyline", text: CASE, track: "constructor" }).track, "mc");
  const s = parseInput({ action: "slides", text: CASE, model: { f: { disc: { v: 'x"""y', src: 'a"""b' } }, t: { opts: [{ name: 'Z"""', cost: 5, gain: 2 }] } }, deck: { ...DECK, slides: [{ h: "x", type: "evil" }, { h: 'a"""b', type: "exec" }] }, idx: [1] });
  assert.equal(s.deck.slides[0].type, "title"); assert.equal(s.deck.slides[1].type, "exec");
  assert.ok(!prompts.slides(s).includes('Z"""'));
  assert.ok(!prompts.slides(s).includes('a"""b'));
});

test("every track's prompts keep the honesty rules and name that track's job", () => {
  const job = { ib: /investment bank/, pe: /investment committee/, hf: /portfolio manager/, er: /director of research/, rx: /restructuring advisory/, mc: /strategy consulting/ };
  for (const track of Object.keys(job)) {
    const p = parseInput({ action: "storyline", track, text: CASE, n: 8 });
    for (const t of [prompts.storyline(p), prompts.slides({ ...p, deck: DECK, idx: [1, 2] }), prompts.qa({ ...p, deck: DECK })]) {
      assert.match(t, /ONLY facts and numbers that appear in the case text/); assert.match(t, /Assumption:/); assert.match(t, /never do your own arithmetic/); assert.doesNotMatch(t, /undefined|\[object|NOTES/);
    }
    assert.match(prompts.storyline(p), job[track]); assert.match(prompts.qa({ ...p, deck: DECK }), job[track]); assert.doesNotMatch(prompts.facts(p), /undefined|\[object/);
  }
});

test("stock desks are told which group still has to catch up, when reading, writing and checking", () => {
  for (const track of ["hf", "er"]) { const p = parseInput({ action: "storyline", track, text: CASE, n: 8 });
    for (const t of [prompts.facts(p), prompts.storyline(p), prompts.slides({ ...p, deck: DECK, idx: [1] }), prompts.proof({ ...p, lines: ["x"] })]) assert.match(t, /say the lagging group catches up/, track); }
});

test("stock desks take their multiples from the case's range the same way every time, and never call good news a risk", () => {
  for (const track of ["hf", "er"]) { const p = parseInput({ action: "storyline", track, text: CASE, n: 8 });
    assert.match(prompts.facts(p), /top of the range for Bull, the midpoint for Base and the bottom for Bear/, track); }
  const p = parseInput({ action: "storyline", track: "er", text: CASE, n: 8 });
  for (const t of [prompts.storyline(p), prompts.slides({ ...p, deck: DECK, idx: [1] })]) { assert.match(t, /Good news for the call is never a risk to it/); assert.doesNotMatch(t, /in both directions/); }
});

test("a risk that gives one group's figure to the other is read and fixed, but is marked as something that only might happen", () => {
  const text = "Larkspur Fitness (made up) runs 210 gyms. The 64 gyms under three years old earn an 18% margin and older gyms earn 31%. ".repeat(3);
  const bad = "Newer gyms keep trailing older gyms' 18% margin", good = "Newer gyms keep trailing older gyms' 31% margin";
  for (const type of ["wrong", "risks"]) {
    const T = { table: { head: ["What would prove us wrong", "How we'd see it"], rows: [[bad, "Quarterly margin update"]] }, b: [], notes: "" }, refs = textRefs(T, type);
    assert.equal(refs.length, 2); assert.equal(refs[0][3], "Could go wrong"); assert.equal(refs[1][3], "How we'd see it");
    assert.equal(useFixes({ text, q: "", track: "hf", model: null }, refs, { fixes: [{ line: 1, why: "", text: `(Could go wrong) ${good}` }] }), 1);
    assert.equal(T.table.rows[0][0], good, "the marker isn't copied into the cell");
  }
  for (const track of ["hf", "er"]) { const p = parseInput({ action: "storyline", track, text: CASE, n: 8 });
    assert.match(prompts.slides({ ...p, deck: DECK, idx: [1] }), /never put one group's figure on the other/, track);
    assert.match(prompts.proof({ ...p, lines: ["x"] }), /never change one because it hasn't happened/, track); }
});

test("calculated results reach the prompts, and assumptions are called assumptions", () => {
  const p = parseInput({ action: "slides", track: "pe", text: CASE, idx: [1], deck: { ...DECK, slides: [{}, { h: "Returns", type: "returns" }] },
    model: { f: { ebitda: { v: 135, src: "x" }, growth: { v: 6, src: "x" }, entry: { v: 11, src: "x" }, leverage: { v: 5.5, src: "x" }, rate: { v: 8, src: "x" }, exit: { v: 10, src: "" }, capex: { v: 45, src: "x" } } } });
  assert.equal(p.deck.slides[1].type, "returns");
  const t = prompts.slides(p); assert.match(t, /IRR over 5 years, in at 11\.0x, out at 10\.0x: 11\.2%/); assert.match(t, /team's assumptions[^\n]*Exit multiple 10x/); assert.match(t, /Inputs behind these results[^\n]*Entry multiple 11 x[^\n]*Exit multiple 10 x/);
  assert.equal(parseInput({ action: "slides", track: "pe", text: CASE, idx: [1], deck: { ...DECK, slides: [{}, { h: "Returns", type: "returns" }] } }).deck.slides[1].type, "analysis"); // no numbers, no calculated slide
});

test("JSON schemas are closed and complete, as the AI service requires", () => {
  const walk = (x, at) => { if (x.type === "object") { assert.equal(x.additionalProperties, false, at); assert.deepEqual(x.required, Object.keys(x.properties), at); Object.entries(x.properties).forEach(([k, v]) => walk(v, at + "." + k)); } else if (x.type === "array") walk(x.items, at + "[]"); else assert.ok(["string", "number"].includes(x.type), at); };
  for (const track of ["ib", "pe", "hf", "er", "rx", "mc"]) for (const k of Object.keys(schemas)) walk(schemas[k]({ track }), track + " " + k);
  assert.deepEqual(toModel("rx", null, "x").t.debt, []);
});

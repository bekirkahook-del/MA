// Track desks, browser side: every invented figure is flagged, a line the user cleared stays cleared, layouts fit, exports are valid.
// Run: node --test tests/casedeck-ui.test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import vm from "node:vm";
import path from "node:path";
import { fileURLToPath } from "node:url";
const root = path.join(path.dirname(fileURLToPath(import.meta.url)), "..");
const read = (n) => fs.readFileSync(path.join(root, `js/${n}.js`), "utf8"), code = read("casedeck"), base = ["deckmath", "deckdraw", "deckout"].map(read);
const SRC = "Luma Coffee had revenue of $96 million in 2024 and $1,250 thousand of debt. Churn is 7%. It has 40 stores.";

function load(replies = []) {
  const el = () => ({ style: {}, dataset: {}, appendChild() {}, setAttribute() {} }), sent = [], win = { addEventListener() {}, MA_AUTH: { session: { access_token: "t" } } };
  const c = vm.createContext({ window: win, document: { querySelector: () => null, createElement: el, head: el(), body: el(), readyState: "complete" }, location: { hash: "", search: "" }, URLSearchParams, console: { ...console, error() {} }, // app.js isn't loaded here
    setTimeout: (f) => f(), localStorage: { getItem: () => null, setItem() {} },
    fetch: async (_, o) => { sent.push(JSON.parse(o.body)); const [status, body] = replies.shift(); return { ok: status < 400, status, json: async () => body }; } });
  c.MA_AUTH = win.MA_AUTH; base.forEach((b) => vm.runInContext(b, c)); vm.runInContext(code, c);
  return { ...win.MA_CASEDECK, sent, M: c.MA_DECKMATH, D: c.MA_DECKDRAW, O: c.MA_DECKOUT };
}
const deck = (o = {}) => ({ track: "mc", title: "Luma should franchise", answer: "Franchise to grow past $96 million.", src: SRC, q: "", slides: [{ h: "t", type: "title" }, { h: "Franchising wins", type: "exec" }, { h: "Revenue climbs", type: "analysis" }], ...o });

test("title, recommendation and slide titles with a made-up figure are flagged", () => {
  const { flags } = load(), d = deck({ title: "Luma reaches $140 million", answer: "Franchise to hit 88 stores." });
  d.slides[2].h = "EBITDA climbs to 88 by 2031";
  flags.head(d);
  assert.equal(d.title, "Check: Luma reaches $140 million");
  assert.equal(d.answer, "Check: Franchise to hit 88 stores.");
  assert.equal(d.slides[2].h, "Check: EBITDA climbs to 88 by 2031");
  assert.equal(d.slides[1].h, "Franchising wins");
});

test("figures from the case or the question are never flagged, however they are written", () => {
  const { flags } = load(), d = deck({ q: "Should Luma spend $55 million?", title: "Revenue of $96M, 40 stores and $1250K debt", answer: "Spend $55.0 million; churn is 7%." });
  flags.head(d);
  assert.equal(d.title, "Revenue of $96M, 40 stores and $1250K debt");
  assert.equal(d.answer, "Spend $55.0 million; churn is 7%.");
});

test("one-digit figures count when they carry a unit, not when they just count things", () => {
  const { flags } = load();
  for (const [s, bad] of [["Three moves, 3 pillars, 2 options", false], ["In 3 months", false], ["Margin rises 5%", true], ["Costs $3 million", true], ["Pays back 4x", true], ["Churn is 7%", false]]) {
    const d = deck({ title: s }); flags.head(d);
    assert.equal(d.title.startsWith("Check:"), bad, s);
  }
});

test("notes, bullets, tables, roadmap steps, charts and Q&A are flagged", () => {
  const { flags } = load(), d = deck();
  Object.assign(d.slides[2], { b: ["Revenue was $96 million", "Margin hits 31%", "Assumption: 25% growth"], notes: "We reach 88 stores.", table: { head: ["A", "B"], rows: [["40 stores", "120 stores"]] },
    phases: [{ t: "Pilot 15 stores", when: "Months 1-12", d: "Open 22 stores" }], chart: { label: "Revenue", items: [{ k: "2024", v: 96 }, { k: "2031", v: 96 }] } });
  d.qa = [{ q: "Why 60 stores?", a: "Because 40 works." }, { q: "Why now?", a: "Growth of 33%." }];
  flags.body(d, [2]); flags.qa(d);
  const s = d.slides[2];
  assert.deepEqual([...s.b], ["Revenue was $96 million", "Check: Margin hits 31%", "Assumption: 25% growth"]);
  assert.equal(s.notes, "Check: We reach 88 stores.");
  assert.deepEqual([...s.table.rows[0]], ["40 stores", "Check: 120 stores"]);
  assert.equal(s.phases[0].t, "Check: Pilot 15 stores");
  assert.equal(s.phases[0].when, "Months 1-12"); // the plan's own timeline, not a case fact
  assert.equal(s.phases[0].d, "Check: Open 22 stores");
  assert.equal(s.chart.check, true);
  assert.equal(d.qa[0].q, "Check: Why 60 stores?"); assert.equal(d.qa[0].a, "Because 40 works.");
  assert.equal(d.qa[1].a, "Check: Growth of 33%.");
});

test("rewriting one slide leaves lines the user already cleared alone", async () => {
  const { fillSlides } = load([[200, { result: { slides: [{ n: 3, b: ["Margin hits 31%"], notes: "ok" }] } }]]), d = deck();
  d.slides[1].b = ["We verified 88 stores"]; d.slides[1].h = "Growth to 88 stores"; d.answer = "Reach 88 stores";
  await fillSlides(d, [2]);
  assert.deepEqual([...d.slides[1].b], ["We verified 88 stores"]);
  assert.equal(d.slides[1].h, "Growth to 88 stores"); assert.equal(d.answer, "Reach 88 stores");
  assert.deepEqual([...d.slides[2].b], ["Check: Margin hits 31%"]);
});

test("the Check mark is never sent back to the AI", async () => {
  const { fillSlides, sent } = load([[200, { result: { slides: [{ n: 3, b: ["Fine"] }] } }]]);
  const d = deck({ title: "Check: Luma hits 88", answer: "Check: Go to 88" }); d.slides[2].h = "Check: 88 stores by 2031";
  await fillSlides(d, [2]);
  assert.equal(sent[0].deck.title, "Luma hits 88"); assert.equal(sent[0].deck.answer, "Go to 88"); assert.equal(sent[0].deck.slides[2].h, "88 stores by 2031");
});

test("our failure is never reported as the user's limit", async () => {
  const limit = [429, { error: "You've used today's 1 free AI use.", code: "limit" }];
  const a = load([[502, { error: "AI service error", code: "upstream" }], limit]);
  await assert.rejects(a.fillSlides(deck(), [2]), (e) => e.code === "upstream");
  const b = load([limit]); // a real limit still says so, with no retry
  await assert.rejects(b.fillSlides(deck(), [2]), (e) => e.code === "limit");
  assert.equal(b.sent.length, 1);
});

const J = (x) => JSON.parse(JSON.stringify(x)); // values from the vm context have their own Array and Object
/* a deck that uses every slide type of a track, with long text */
const long = "Raise prices in the forty cafes that face no rival within two miles, then widen the test once churn holds for eight weeks";
function every(L, k) {
  const { M } = L, model = M.tidy(k, L.SAMPLES[k].m), row = (n) => Array.from({ length: n }, () => "Loses about eight weeks of trading in the overlap cities");
  return { track: k, model, title: "The family should take the all-cash bid and push for a break fee", answer: long + ".", q: L.SAMPLES[k].q, who: "Team Four, Example University", src: L.SAMPLES[k].t, slides: [{ type: "title", h: "t", b: [] }].concat(M.USE[k].concat(Array.from(M.ready(k, model))).map((type) => { const kd = M.kind(type);
    return { type, h: "This action title runs to fourteen words so that it wraps onto a second line", b: ["Price: " + long, "Certainty: " + long, "People: " + long], notes: long + ".", src: "Case text", table: kd === "table" ? { head: ["Option", "For", "Against", "Verdict"], rows: Array.from({ length: 5 }, () => row(4)) } : null,
      phases: kd === "phases" ? Array.from({ length: 4 }, () => ({ t: "Negotiate the reverse break fee", when: "Weeks 1 to 4", d: long })) : null, tree: kd === "tree" ? Array.from({ length: 3 }, () => ({ t: "Is demand falling in the core cafes?", sub: [long, "Prices", "Visits"], a: "Sales rose from $156 million to $158 million" })) : null }; })) };
}
const TRACKS = ["ib", "pe", "hf", "er", "rx", "mc"];

test("every slide type of every track stays on the page and text fits its box", () => {
  const L = load();
  for (const k of TRACKS) { const d = every(L, k);
    d.slides.forEach((s, i) => { const boxes = L.D.spec(d, s, i); assert.ok(boxes.length > 2, k + s.type);
      for (const b of boxes) { if (b.k === "line") continue; const h = b.h || 0; assert.ok(b.x >= 0 && b.y >= 0 && b.x + b.w <= 960.5 && b.y + h <= 540.5, `${k} ${s.type} ${b.k} off the page: ${JSON.stringify([b.x, b.y, b.w, h])}`); assert.ok(!Number.isNaN(b.x + b.y + b.w + h), k + s.type);
        if (b.k === "text") assert.ok(L.D.rows(b.t, b.w, b.z) * b.z * 1.22 <= h + b.z * 0.4, `${k} ${s.type} text overflows at ${b.z}pt: ${b.t.slice(0, 40)}`);
        if (b.k === "list") assert.ok(b.items.reduce((t, x) => t + L.D.rows(x.t, b.w - 18, b.z) * b.z * 1.22 + b.gap, 0) <= h + 20, `${k} ${s.type} list overflows`); }
      assert.doesNotMatch(L.D.slideHTML(d, s, i, true), /undefined|NaN|\[object/, k + s.type); });
    assert.doesNotMatch(L.D.docHTML(d, true), /undefined|NaN|\[object/, k); assert.doesNotMatch(L.O.outline(d), /undefined|NaN|\[object/, k); }
});

test("each sample fills every calculated slide its desk promises, except market size", () => {
  const L = load();
  for (const k of TRACKS) assert.deepEqual(J(L.M.VIEWS[k].map((v) => v[0]).filter((t) => !L.M.ready(k, L.SAMPLES[k].m).includes(t))), { ib: ["accretion"], mc: ["sizing"] }[k] || [], k);
  for (const k of TRACKS) assert.ok(L.SAMPLES[k].t.length > 600 && /made up/.test(L.SAMPLES[k].t), k);
});

test("the numbers in each sample really are in its text", () => {
  const L = load();
  for (const k of TRACKS) { const a = L.M.audit(k, L.SAMPLES[k].m, L.SAMPLES[k].t), bad = [];
    L.M.INPUTS[k].f.forEach(([id, , u]) => { const x = a.f[id]; if (u !== "dir" && x.v !== null && !x.src && !x.def) bad.push(id + " " + x.v); });
    L.M.INPUTS[k].t.forEach((t) => a.t[t.id].forEach((r) => { if (!r.src) bad.push(t.id + " " + r.name); }));
    assert.deepEqual(bad, { pe: ["exit 11"], hf: ["cases Bull", "cases Base", "cases Bear"], er: ["cases Bull", "cases Base", "cases Bear"], rx: ["base 5.75"] }[k] || [], k); } // scenarios and the midpoint multiple are the team's own calls
});

test("the storyline becomes a deck: unknown types are safe and calculated slides appear exactly once", () => {
  const L = load(), slides = ["title", "exec", "returns", "returns", "evil", "constructor", "football", "risks"].map((type, i) => ({ h: "Point " + i, type }));
  const d = L.start({ text: L.SAMPLES.pe.t, q: "", n: 8 }, "pe", { title: "T", answer: "A", slides, model: L.SAMPLES.pe.m }), t = J(d.slides.map((s) => s.type));
  assert.deepEqual(t, ["title", "exec", "returns", "analysis", "analysis", "analysis", "analysis", "sources", "bridge", "risks"]);
  assert.throws(() => L.start({ text: "x" }, "pe", { slides: [{ h: "a" }] }), /too short/);
});

test("changing an input marks only the lines that quote a result that no longer holds", () => {
  const L = load(), d = every(L, "pe"), irr = L.M.view("pe", "returns", d.model).kpis[0].v;
  d.slides = d.slides.slice(0, 3); d.slides[1].h = `At the asking price we earn ${irr}`; d.slides[1].b = ["EBITDA is $48 million", "Debt is 5.5x"]; d.slides[2].h = "Clinics are sticky"; d.slides[2].b = []; d.title = "T"; d.answer = "A";
  const old = { ...d, model: d.model }; d.model = L.M.tidy("pe", { ...d.model, f: { ...d.model.f, entry: { v: 10, src: "Your number" } } });
  assert.equal(L.flags.stale(d, old), 1); assert.equal(d.slides[1].h, `Check: At the asking price we earn ${irr}`); assert.deepEqual(J(d.slides[1].b), ["EBITDA is $48 million", "Debt is 5.5x"]);
});

test("a calculated result can be quoted without a flag, a made-up one can't", () => {
  const L = load(), d = every(L, "rx"); d.slides = [d.slides[0], { type: "analysis", h: "x", b: ["Debt is 11.1x EBITDA", "Debt is 9.4x EBITDA"], notes: "" }];
  L.flags.body(d, [1]); assert.deepEqual(J(d.slides[1].b), ["Debt is 11.1x EBITDA", "Check: Debt is 9.4x EBITDA"]);
});

test("if one part fails, everything already written is kept", async () => {
  const bad = [502, { error: "AI service error", code: "upstream" }], ok = (n) => [200, { result: { slides: [{ n, h: "", b: ["Fine"], notes: "ok" }] } }];
  const L = load([ok(2), bad, bad]), d = every(L, "mc"); d.slides = d.slides.slice(0, 5); d.slides.forEach((s) => { s.b = []; });
  await assert.rejects(L.fillSlides(d, [1, 2, 3, 4]), (e) => e.code === "upstream");
  assert.deepEqual(J(d.slides[1].b), ["Fine"]); assert.equal(d.slides[1].ok, true); assert.equal(d.slides[4].ok, undefined);
});

test("a number missing from the math is found or reported, and never guessed wrong", () => {
  const { M, SAMPLES } = load();
  for (const k of Object.keys(SAMPLES)) { const t = SAMPLES[k].t, m = M.tidy(k, SAMPLES[k].m); assert.equal(M.gaps(k, m, t).length, 0, k + ": no false alarm");
    M.INPUTS[k].f.forEach(([id, , u]) => { const v = m.f[id].v; if (v === null || u === "dir") return; const z = J(m); z.f[id] = { v: null, src: "" };
      const g = M.gaps(k, z, t).find((x) => x.id === id); if (g && g.found) assert.equal(g.found.v, v, k + " " + id); if (k === "pe" && id !== "exit") assert.ok(g && g.found, "recovered: " + id); }); }
  const pe = J(M.tidy("pe", SAMPLES.pe.m)); pe.f.capex = { v: null, src: "" }; const cap = (s) => { const g = M.gaps("pe", pe, s).find((x) => x.id === "capex"); return g ? g.found && g.found.v : "none"; };
  assert.equal(cap("Capex is $7 million."), 7); assert.equal(cap("A $7M capital spending plan is under way."), 7); assert.equal(cap("Capex is $7 million. Later it says capex is $7 million."), 7);
  assert.equal(cap("Capex fell from $9 million to $7 million."), null); assert.equal(cap("Capex is $7 million. Capex is $8 million."), null); assert.equal(cap("A rival spends $12 million on capex."), null, "someone else's number");
  for (const s of ["Capex a year ($M): 7.", "Capex ($M) 7", "Capex: 7", "Capex | 7", "Capital expenditures ($M) | 7"]) assert.equal(cap(s), 7, "exhibit line: " + s);
  assert.equal(cap("Capex ($M): 5 6 7"), null, "several years side by side: ask"); assert.equal(cap("Capex plans will be reviewed in 2 years."), "none");
  assert.equal(cap("Capex is not disclosed."), "none"); assert.equal(cap("Revenue is $310 million."), "none");
  assert.match(M.view("pe", "returns", pe).note, /no capex \(none was entered/); assert.doesNotMatch(M.view("pe", "returns", M.tidy("pe", SAMPLES.pe.m)).note, /none was entered/);
  const rx = J(M.tidy("rx", SAMPLES.rx.m)); rx.t.debt[1].amt = null; assert.ok(M.view("rx", "recovery", rx).note.includes(rx.t.debt[1].name)); assert.ok(M.gaps("rx", rx, SAMPLES.rx.t).some((g) => g.label === rx.t.debt[1].name), "a claim with no amount is named");
});

test("the judge sees the calculated tables and charts that are on the slide", () => {
  const { M, SAMPLES, brief } = load(), b = brief({ track: "pe", model: M.tidy("pe", SAMPLES.pe.m), title: "T", answer: "A", slides: [{ h: "t", type: "title" }, { h: "R", type: "returns", b: ["Too low"] }, { h: "B", type: "bridge", b: ["x"] }] }, true);
  assert.match(b.slides[1].body, /Table \(IRR by entry and exit multiple\)[\s\S]*12\.0x \| 13\.8% \| 16\.5% \| 18\.9%/); assert.match(b.slides[2].body, /Chart .*EBITDA growth \$310M/); assert.ok(b.slides[1].body.length <= 900);
});

test("a long timeline label is never cut mid-word", async () => {
  const L = load([[200, { result: { slides: [{ n: 2, h: "", b: [], notes: "ok", phases: [{ t: "A", when: "Decision before the 9-month unsecured maturity", d: "x" }, { t: "B", when: "Now", d: "y" }] }] } }]]), d = every(L, "rx"); d.slides = [d.slides[0], { h: "T", type: "roadmap", b: [], notes: "" }];
  await L.fillSlides(d, [1]); assert.deepEqual(J(d.slides[1].phases.map((p) => p.when)), ["Decision before the 9-month unsecured…", "Now"]);
});

test("a blank slide from the AI stays on the to-do list", async () => {
  const L = load([[200, { result: { slides: [{ n: 2, h: "", b: ["Fine"], notes: "ok" }, { n: 3, h: "", b: [], notes: "" }] } }]]), d = every(L, "mc"); d.full = true; d.slides = d.slides.slice(0, 3); d.slides.forEach((s) => { s.b = []; s.notes = ""; delete s.ok; ["table", "phases", "tree"].forEach((x) => delete s[x]); });
  await L.fillSlides(d, [1, 2]); assert.deepEqual(J(L.todo(d)), [2]);
});

test("Word and Excel files are well-formed for every track", async () => {
  const L = load(), balanced = (x, name) => { const st = []; for (const m of x.replace(/<\?[^>]*\?>/g, "").matchAll(/<(\/?)([\w:]+)([^<>]*?)(\/?)>/g)) { if (m[4]) continue; if (m[1]) assert.equal(st.pop(), m[2], name); else st.push(m[2]); } assert.equal(st.length, 0, name); };
  for (const k of TRACKS) { const d = every(L, k); d.title = 'Sam & Co <"best">'; d.qa = [{ q: "Why?", a: "Because." }];
    for (const files of [await L.O.docxFiles(d), L.O.xlsxFiles(k, d.model)]) for (const [n, x] of Object.entries(files)) { balanced(x, k + n); assert.doesNotMatch(x, /undefined|NaN|\[object/, k + n); } }
});

test("a finished deck from the old builder is not reported as unfinished", () => {
  const L = load(), d = { full: true, slides: [{ type: "title" }, { type: "exec", b: ["a"] }, { type: "roadmap", b: [], phases: [{ t: "a" }] }, { type: "options", b: [], table: { head: [], rows: [] } }] };
  assert.deepEqual(J(L.todo(d)), []); d.full = false; assert.deepEqual(J(L.todo(d)), [1, 2, 3]);
});

test("a refused AI call is asked again once before anyone sees an error", async () => {
  const no = [502, { error: "AI is having trouble right now. Try again in a minute.", code: "auth" }], ok = [200, { result: { slides: [{ n: 3, h: "", b: ["Fine"], notes: "ok" }] } }];
  const a = load([no, ok]), d = deck(); await a.fillSlides(d, [2]); assert.deepEqual([...d.slides[2].b], ["Fine"]);
  await assert.rejects(load([no, no, ok]).fillSlides(deck(), [2]), (e) => e.code === "auth");
});

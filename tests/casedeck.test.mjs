// Track desks: everything is Pro and that is enforced on the server, and the browser can't bend the prompts.
import test, { beforeEach } from "node:test";
import assert from "node:assert/strict";
import { installBackend, user, post, setEnv, UID } from "./helpers.mjs";
import handler, { parseInput, prompts, schemas, toModel } from "../netlify/functions/casedeck.mjs";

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

test("storyline reads the numbers, calculates, then writes, and counts as one AI use", async () => {
  const facts = JSON.stringify({ cur: "$", f: { ebitda: { v: "96", src: "EBITDA was $96 million" }, exit: { v: "9", src: "invented quote" } } });
  let n = 0; const inner = globalThis.fetch, sent = [];
  globalThis.fetch = async (u, o) => { if (!String(u).includes("api.anthropic.com")) return inner(u, o); sent.push(JSON.parse(o.body)); return new Response(JSON.stringify({ content: [{ type: "text", text: n++ ? STORY : facts }], stop_reason: "end_turn" }), { status: 200 }); };
  const r = await call({ action: "storyline", track: "pe", text: CASE, n: 10 }, "pro"), j = await r.json();
  assert.equal(r.status, 200); assert.equal(sent.length, 2);
  assert.equal(j.result.title, "Luma should franchise"); assert.equal(j.result.track, "pe");
  assert.equal(j.result.model.f.ebitda.v, 96); assert.equal(j.result.model.f.ebitda.src, "EBITDA was $96 million");
  assert.equal(j.result.model.f.exit.src, "", "a number that isn't in the case is an assumption, whatever the AI claims");
  assert.equal(j.left, 99); // Pro gets 100 a day: one used, not two
  assert.ok(sent.every((b) => b.output_config.format.type === "json_schema"));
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

// Case comp deck builder: the Pro paywall is enforced on the server, and the browser can't bend the prompts.
import test, { beforeEach } from "node:test";
import assert from "node:assert/strict";
import { installBackend, user, post, setEnv, UID } from "./helpers.mjs";
import handler, { parseInput, prompts } from "../netlify/functions/casedeck.mjs";

const CASE = "Luma Coffee case. Revenue was $96 million in 2024, $81 million in 2023 and $70 million in 2022. ".repeat(6);
const DECK = { title: "Luma should franchise", answer: "Franchise new markets.", slides: [{ h: "t", type: "title" }, { h: "Franchising wins", type: "exec" }, { h: "Options compared", type: "options" }] };
const STORY = '{"title":"Luma should franchise","answer":"Franchise new markets.","slides":[{"h":"t","type":"title"}]}';
const future = Date.now() + 30 * 864e5;
let be;
beforeEach(() => { setEnv(); be = installBackend({ users: { free: user(1), pro: user(2), trial: user(3) }, anthropicText: STORY });
  be.put("billing", UID(2), UID(2), { paid: true, plan: "monthly", until: future });
  be.put("billing", UID(3), UID(3), { trialUntil: future }); });
const call = (body, tok) => handler(post("casedeck", body, tok), { ip: "1.2.3.4" });

test("free account can build the storyline (uses the normal AI allowance)", async () => {
  const r = await call({ action: "storyline", text: CASE, n: 10 }, "free");
  assert.equal(r.status, 200);
  assert.equal((await r.json()).result.title, "Luma should franchise");
  assert.ok(be.calls.some((c) => c.host === "api.anthropic.com"));
});

test("free account is refused full slides and Q&A on the server, before any AI call", async () => {
  for (const action of ["slides", "qa"]) {
    const r = await call({ action, text: CASE, deck: DECK, idx: [1] }, "free");
    assert.equal(r.status, 402, action);
    assert.equal((await r.json()).code, "pro");
  }
  assert.ok(!be.calls.some((c) => c.host === "api.anthropic.com"));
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
  assert.equal(parseInput({ action: "storyline", text: "x".repeat(50000) }).text.length, 24000);
  const p = parseInput({ action: "slides", text: CASE, deck: DECK, idx: [0, 1, 2, 2, 9, -1, 1] });
  assert.deepEqual(p.idx, [1, 2]); // never the title slide, no repeats, only real slides
  assert.ok(parseInput({ action: "slides", text: CASE, deck: DECK, idx: [0] }).error);
  const s = parseInput({ action: "slides", text: CASE, deck: { ...DECK, slides: [{ h: "x", type: "evil" }, { h: 'a"""b', type: "exec" }] }, idx: [1] });
  assert.equal(s.deck.slides[0].type, "analysis");
  assert.ok(!prompts.slides(s).includes('a"""b'));
});

test("prompts keep the honesty rules", () => {
  const p = parseInput({ action: "storyline", text: CASE, n: 8 });
  for (const t of [prompts.storyline(p), prompts.slides({ ...p, deck: DECK, idx: [1] }), prompts.qa({ ...p, deck: DECK })]) {
    assert.match(t, /ONLY facts and numbers that appear in the case text/);
    assert.match(t, /Assumption:/);
  }
});

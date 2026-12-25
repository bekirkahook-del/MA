// Case comp deck builder, browser side: every invented figure is flagged, and a line the user cleared stays cleared.
// Run: node --test tests/casedeck-ui.test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import vm from "node:vm";
import path from "node:path";
import { fileURLToPath } from "node:url";
const root = path.join(path.dirname(fileURLToPath(import.meta.url)), "..");
const code = fs.readFileSync(path.join(root, "js/casedeck.js"), "utf8");
const SRC = "Luma Coffee had revenue of $96 million in 2024 and $1,250 thousand of debt. Churn is 7%. It has 40 stores.";

function load(replies = []) {
  const el = () => ({ style: {}, dataset: {}, appendChild() {}, setAttribute() {} }), sent = [], win = { addEventListener() {}, MA_AUTH: { session: { access_token: "t" } } };
  const c = vm.createContext({ window: win, document: { querySelector: () => null, createElement: el, head: el(), body: el(), readyState: "complete" }, location: { hash: "", search: "" }, URLSearchParams, console: { ...console, error() {} }, // app.js isn't loaded here
    setTimeout: (f) => f(), localStorage: { getItem: () => null, setItem() {} },
    fetch: async (_, o) => { sent.push(JSON.parse(o.body)); const [status, body] = replies.shift(); return { ok: status < 400, status, json: async () => body }; } });
  c.MA_AUTH = win.MA_AUTH; vm.runInContext(code, c);
  return { ...win.MA_CASEDECK, sent };
}
const deck = (o = {}) => ({ title: "Luma should franchise", answer: "Franchise to grow past $96 million.", src: SRC, q: "", slides: [{ h: "t", type: "title" }, { h: "Franchising wins", type: "exec" }, { h: "Revenue climbs", type: "analysis" }], ...o });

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
  const { fillSlides, sent } = load([[200, { result: { slides: [] } }]]);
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

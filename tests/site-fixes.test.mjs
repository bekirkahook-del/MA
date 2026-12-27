/* Bugs found in the Dec 25, 2026 full walk-through of the site. Each test runs the real code. Run: node --test tests/site-fixes.test.mjs */
import { test } from "node:test"; import assert from "node:assert/strict"; import fs from "node:fs"; import path from "node:path"; import vm from "node:vm"; import { fileURLToPath } from "node:url";
import { wireSchema } from "../tools/bots/wireschema.mjs";
const root = path.join(path.dirname(fileURLToPath(import.meta.url)), ".."), read = (f) => fs.readFileSync(path.join(root, f), "utf8");
const app = read("js/app.js"), cut = (src, a, b) => { const i = src.indexOf(a), j = src.indexOf(b, i); assert.ok(i >= 0 && j > i, "can't find " + a); return src.slice(i, j); };
const plain = (x) => JSON.parse(JSON.stringify(x));

const clean = vm.runInNewContext(cut(app, "const PL_NUM=", "function proFix(p){") + ";cleanPlayer");
test("one broken player record can't take the Compete page down for everyone", () => {
  const p = plain(clean({ id: "x", xp: "12", rank: null, school: { a: 1 }, grad: 2027, follows: "abc", tracks: null, events: [{ t: 5, at: 1 }, null, "x", { at: 9 }, { t: "Cleared a level", at: 10 }] }));
  assert.equal(p.xp, 12); assert.equal(p.rank, 0); assert.equal(p.school, ""); assert.equal(p.grad, "2027"); assert.deepEqual(p.follows, []); assert.deepEqual(p.tracks, {});
  assert.deepEqual(p.events, [{ t: "Cleared a level", at: 10 }]);
});
test("a normal player record is left as it was, and missing fields stay missing", () => {
  const good = { id: "y", xp: 40, school: "Ohio State", follows: ["a"], tracks: { f: 2 }, events: [{ t: "Hi", at: 5 }], path: null, pk: "ib" };
  assert.deepEqual(plain(clean(plain(good))), good);
  assert.deepEqual(plain(clean({ id: "z" })), { id: "z", events: [] });
});

const shape = vm.runInNewContext("window={};" + cut(read("js/backend.js"), "window.maAiShape=function", "return r};") + "return r};window.maAiShape");
test("an AI answer without a real score is an error, not a 0 or 1 out of 10", () => {
  for (const r of [null, [], {}, { score: null }, { score: "n/a" }]) assert.throws(() => shape(r, ["score"], []), /incomplete/);
  assert.equal(shape({ score: "8/10" }, ["score"], []).score, 8);
});
test("AI lists come back as lists even when the AI sends one string or nothing", () => {
  const r = plain(shape({ score: 7, good: "Clear", fix: null, more: ["a", "", null] }, ["score"], ["good", "fix", "more"]));
  assert.deepEqual([r.good, r.fix, r.more], [["Clear"], [], ["a"]]);
});

test("the wire check flags working notes in deal text students read", () => {
  const w = JSON.parse(read("data/wire.json")), flagged = (why) => JSON.stringify(wireSchema({ ...w, DEALS: [{ ...w.DEALS[0], why }] })).includes("wire-internal-note");
  assert.ok(flagged("No strategic rationale in the sources read this run.")); assert.ok(!flagged("The buyer gets a second home market and cuts costs."));
});

test("the deals page says how many deals it really lists", () => {
  const h = read("deals/index.html"), n = (h.match(/<tr data-s=/g) || []).length;
  assert.ok(n > 50); for (const m of h.matchAll(/(?:\((\d+) Deals\)|list of (\d+) of the most|<p>(\d+) of the most|Search (\d+) deals)/g)) assert.equal(+(m[1] || m[2] || m[3] || m[4]), n, m[0]);
});

test("Enter in a search box opens one thing (the same press must not also hit the × button)", () => {
  assert.match(cut(app, "One Enter press must do one thing", "function openPanel(html)"), /e\.preventDefault\(\)/);
  assert.equal((app.match(/\nfunction editProfile\(/g) || []).length, 1, "only one profile editor");
});

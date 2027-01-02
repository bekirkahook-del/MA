// The 3D "where majors make the most in each state" maps, finance and accounting (Bekir, Dec 29, 2026): every number on them must be the number in the federal file.
import test from "node:test"; import assert from "node:assert/strict"; import fs from "node:fs"; import { execFileSync } from "node:child_process";
const R = new URL("..", import.meta.url).pathname.replace(/\/$/, "").replace(/^\/([A-Za-z]:)/, "$1");
const PY = "import sys,json;sys.path.insert(0,'social/gen');import mklists as m;print(json.dumps({k:m.LISTS[k] for k in ('list-finmap','list-acctmap')}))";
const ALL = JSON.parse(execFileSync("python3", ["-c", PY], { cwd: R, encoding: "utf8", maxBuffer: 1 << 26 }));
const csvOf = f => { const [h, ...c] = fs.readFileSync(`${R}/social/rankings/data/${f}`, "utf8").trim().split(/\r?\n/).map(l => l.split(",")); return c.map(x => Object.fromEntries(h.map((k, i) => [k, x[i]]))); };
const K = v => `$${Math.floor(+v / 1000 + .5)}K`;
for (const [key, file, major, count] of [["list-finmap", "finstates.csv", "FINANCE", 48], ["list-acctmap", "acctstates.csv", "ACCOUNTING", 49]]) {
  const L = ALL[key], D = csvOf(file), by = Object.fromEntries(L.rows.map(r => [r.state, r]));
  test(`${key}: each state once, best paid first`, () => { assert.equal(L.rows.length, count); assert.equal(D.length, count); assert.equal(new Set(L.rows.map(r => r.state)).size, count); L.rows.reduce((a, b) => (assert.ok(a.v >= b.v), b)); });
  test(`${key}: pay on the map is the pay in the file`, () => { for (const d of D) { const r = by[d.state]; assert.equal(r.pay.replace("*", ""), K(d.pick_pay || d.pay_1yr), d.state); assert.equal(L.map.values[d.state], +(d.pick_pay || d.pay_1yr) / 1000); assert.ok(+d.grads_counted >= 30, d.state); } });
  test(`${key}: Ohio State is a starred home pick, and both slides say who really tops Ohio`, () => {
    const o = D.find(d => d.state === "OH"); assert.equal(by.OH.name, "Ohio State*"); assert.ok(by.OH.pay.endsWith("*")); assert.deepEqual(L.rows.filter(r => r.name.endsWith("*")).map(r => r.state), ["OH"]);
    for (const s of [L.sourceLine, L.why.sourceLine]) { assert.match(s, /\* Ohio State is our home pick; Miami \(Ohio\) tops Ohio at/); assert.ok(s.includes(K(o.pay_1yr))); }
    assert.match(L.caption, /home pick/); });
  test(`${key}: a logo or badge and a spot on the map for everyone`, () => { const lab = JSON.parse(fs.readFileSync(`${R}/${L.map.labels}`, "utf8")); for (const r of L.rows) { assert.ok(r.badge || fs.existsSync(`${R}/social/gen/logos/${r.logo}.png`), r.state); assert.ok(lab[r.state], r.state); } });
  test(`${key}: the hook slide says COLLEGE (Bekir, Dec 29: "Mention college in the title slide")`, () => { assert.equal(L.hook, `THE COLLEGE WHERE ${major} MAJORS MAKE THE MOST IN EACH STATE`); assert.equal(L.askedHook, true); });
}
test("accounting vs finance: the number of states we claim is the real count", () => {
  const f = Object.fromEntries(csvOf("finstates.csv").map(d => [d.state, +d.pay_1yr])), n = csvOf("acctstates.csv").filter(d => f[d.state] && +d.pay_1yr > f[d.state]).length, L = ALL["list-acctmap"];
  for (const s of [L.caption, L.why.subtitle]) assert.match(s, new RegExp(`In ${n} states`)); });
test("a branch campus never wins a state with the main campus's number", () => { for (const f of ["finstates.csv", "acctstates.csv"]) for (const d of csvOf(f)) assert.doesNotMatch(d.name, /University Institute of Technology|Stamford|Bothell|Tacoma|Cascades/, d.name); });

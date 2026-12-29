// The 3D "where finance majors make the most in each state" map (Bekir, Dec 29, 2026): every number on it must be the number in the federal file.
import test from "node:test"; import assert from "node:assert/strict"; import fs from "node:fs"; import { execFileSync } from "node:child_process";
const R = new URL("..", import.meta.url).pathname.replace(/\/$/, "").replace(/^\/([A-Za-z]:)/, "$1");
const L = JSON.parse(execFileSync("python3", ["-c", "import sys,json;sys.path.insert(0,'social/gen');import mklists as m;print(json.dumps(m.LISTS['list-finmap']))"], { cwd: R, encoding: "utf8" }));
const [head, ...csv] = fs.readFileSync(`${R}/social/rankings/data/finstates.csv`, "utf8").trim().split(/\r?\n/).map(l => l.split(",")), D = csv.map(c => Object.fromEntries(head.map((h, i) => [h, c[i]])));
const K = v => `$${Math.floor(+v / 1000 + .5)}K`, by = Object.fromEntries(L.rows.map(r => [r.state, r]));
test("48 places, each once, best paid first", () => { assert.equal(L.rows.length, 48); assert.equal(new Set(L.rows.map(r => r.state)).size, 48); L.rows.reduce((a, b) => (assert.ok(a.v >= b.v), b)); });
test("pay on the map is the pay in the file", () => { for (const d of D) { const r = by[d.state]; assert.equal(r.pay.replace("*", ""), K(d.pick_pay || d.pay_1yr), d.state); assert.equal(L.map.values[d.state], +(d.pick_pay || d.pay_1yr) / 1000); assert.ok(+d.grads_counted >= 30, d.state); } });
test("Ohio State is a starred home pick, and both slides say who really tops Ohio", () => { const o = D.find(d => d.state === "OH"); assert.equal(by.OH.name, "Ohio State*"); assert.ok(by.OH.pay.endsWith("*")); assert.deepEqual(L.rows.filter(r => r.name.endsWith("*")).map(r => r.state), ["OH"]);
  for (const s of [L.sourceLine, L.why.sourceLine]) { assert.match(s, /\* Ohio State is our home pick; Miami \(Ohio\) tops Ohio at/); assert.ok(s.includes(K(o.pay_1yr))); } assert.match(L.caption, /home pick/); });
test("a logo or badge and a spot on the map for everyone", () => { const lab = JSON.parse(fs.readFileSync(`${R}/${L.map.labels}`, "utf8")); for (const r of L.rows) { assert.ok(r.badge || fs.existsSync(`${R}/social/gen/logos/${r.logo}.png`), r.state); assert.ok(lab[r.state], r.state); } });
test("Bekir's own title, word for word", () => { assert.equal(L.hook, "WHERE FINANCE MAJORS MAKE THE MOST IN EACH STATE"); assert.equal(L.askedHook, true); });

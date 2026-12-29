// The eight lists built from "Expand on all of these ideas" (Bekir, Dec 29, 2026): the numbers on the slides must still agree with each other.
import test from "node:test"; import assert from "node:assert/strict"; import { spawnSync } from "node:child_process"; import path from "node:path"; import { fileURLToPath } from "node:url";
const R = path.join(path.dirname(fileURLToPath(import.meta.url)), ".."), py = ["python3", "python"].find(p => spawnSync(p, ["-c", "1"]).status === 0);
const run = c => { const r = spawnSync(py, ["-c", `import sys,json;sys.path[:0]=[r'${R}/social/gen',r'${R}/social/rankings']\n${c}`], { encoding: "utf8" }); assert.equal(r.status, 0, r.stderr); return JSON.parse(r.stdout); };
const L = run("import mklists as m;print(json.dumps({k:m.LISTS[k] for k in 'list-ceopay list-takehome list-biglbo list-lbopath list-superdayq list-superdayplan list-bystate list-openpay'.split()}))");
const n = s => +String(s).replace(/[^\d.]/g, "");
test("CEO pay divided by the typical worker is the ratio each bank filed", () => { for (const r of L["list-ceopay"].rows) assert.ok(Math.abs(n(r.cells[0]) * 1e6 / n(r.cells[1]) / n(r.cells[2]) - 1) < .006, r.name); });
test("CEOs and buyouts run from biggest to smallest", () => { for (const [k, i] of [["list-ceopay", 0], ["list-biglbo", 0], ["list-openpay", 1]]) { const v = L[k].rows.map(r => n(r.cells[i])); assert.deepEqual(v, [...v].sort((a, b) => b - a), k); assert.deepEqual(L[k].rows.map(r => r.rank), v.map((_, j) => j + 1)); } });
test("New York tax math: flat recapture, Social Security cap, taxes + keep = pay", () => { const k = run("from takehome import keep;print(json.dumps([keep(p) for p in (160e3,1.2e6)]))");
  assert.equal(Math.round(k[0].state), Math.round(152000 * .06)); assert.equal(Math.round(k[1].state), Math.round(1192000 * .0965)); assert.equal(Math.round(k[0].fica), 12240); for (const x of k) assert.ok(Math.abs(x.tax + x.keep - x.pay) < 1); });
test("every state and DC once, each with a logo", async () => { const fs = await import("node:fs"), r = L["list-bystate"].rows; assert.equal(new Set(r.map(x => x.rank)).size, 51); for (const x of [...r, ...L["list-openpay"].rows]) assert.ok(fs.existsSync(`${R}/social/gen/logos/${x.logo}.png`), x.logo); });
test("AES stays off the LBO list (bought with no new debt)", () => assert.ok(!L["list-biglbo"].rows.some(r => r.name === "AES")));

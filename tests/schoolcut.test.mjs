// Dec 29, 2026 (Bekir: "cut the weakest school pages now"): 840 near-copy school pages are gone and stay gone.
import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
const read = p => fs.readFileSync(new URL("../" + p, import.meta.url), "utf8");
const rules = read("_redirects").split("\n").filter(l => l.startsWith("/")).map(l => l.split(/\s+/));
const schools = read("guides/_src/scorecard_schools.txt").split("\n").filter(l => l && !l.startsWith("#")).map(l => l.split("|")[0].trim());
const CUT = ["private-equity", "hedge-funds", "consulting", "sales-and-trading"];

test("no school has a private equity, hedge fund, consulting or trading page, and every old address redirects", () => {
  const from = new Set(rules.map(r => r[0]));
  assert.equal(schools.length, 210);
  for (const s of schools) {
    for (const k of CUT) {
      assert.ok(!fs.existsSync(new URL(`../guides/${s}-${k}/`, import.meta.url)), `${s}-${k} is back`);
      assert.ok(from.has(`/guides/${s}-${k}/`), `${s}-${k} has no redirect`);
    }
    assert.ok(fs.existsSync(new URL(`../guides/${s}-investment-banking/index.html`, import.meta.url)), `${s}: banking page must stay`);
  }
  assert.equal(rules.length, 840);
});

test("every redirect is a plain 301 to a real, indexable guide, with no chains", () => {
  const from = new Set(rules.map(r => r[0]));
  for (const to of new Set(rules.map(r => r[1]))) {
    assert.ok(!from.has(to), `${to} redirects again`);
    assert.ok(!/content="noindex/.test(read(to.slice(1) + "index.html")), `${to} is noindex`);
  }
  assert.ok(rules.every(r => r.length === 3 && r[2] === "301"));
});

test("nothing on the site still points at a cut page, and the generator refuses to run", () => {
  const gone = new Set(rules.map(r => r[0].split("/")[2]));
  for (const f of ["guides/index.html", "js/guideidx.js", "sitemap.xml", "llms.txt", "llms-full.txt", "feed.xml", "index.html"])
    for (const m of read(f).matchAll(/[a-z0-9-]+-(?:private-equity|hedge-funds|consulting|sales-and-trading)\b/g)) assert.ok(!gone.has(m[0]) && !gone.has(m[0].slice(1)), `${f} mentions ${m[0]}`);
  assert.match(read("guides/_src/professions.py"), /raise SystemExit\("Retired Dec 29, 2026/);
});

test("the guides hub fits a phone (one-column grids must be able to shrink)", () => {
  const css = read("guides/index.html");
  for (const c of ["hot", "stages", "intro"]) assert.match(css, new RegExp(`\\.${c}\\{grid-template-columns:minmax\\(0,1fr\\)\\}`));
});

// Dec 29, 2026 (Bekir: "cut the weakest school pages now"): 840 near-copy school pages are off the site and stay off.
import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import { cutGuides } from "../tools/bots/scan.mjs";
const read = p => fs.readFileSync(new URL("../" + p, import.meta.url), "utf8");
const rules = read("_redirects").split("\n").filter(l => l.startsWith("/")).map(l => l.split(/\s+/));
const schools = read("guides/_src/scorecard_schools.txt").split("\n").filter(l => l && !l.startsWith("#")).map(l => l.split("|")[0].trim());
const CUT = ["private-equity", "hedge-funds", "consulting", "sales-and-trading"];
const gone = cutGuides();

test("every school's private equity, hedge fund, consulting and trading page is behind a forced redirect", () => {
  assert.equal(schools.length, 210);
  assert.equal(rules.length, 1680); // each page twice: /guides/x/ and /guides/x/index.html
  const to = Object.fromEntries(rules.map(r => [r[0], r[1]]));
  for (const g of gone) assert.equal(to[`/guides/${g}/index.html`], to[`/guides/${g}/`], g);
  assert.ok(rules.every(r => r[2] === "301!"));
  assert.equal(gone.size, 840); // "301!" on every line: without the "!" Netlify would serve the old file
  for (const s of schools) {
    for (const k of CUT) assert.ok(gone.has(`${s}-${k}`), `${s}-${k} is live again`);
    assert.ok(!gone.has(`${s}-investment-banking`) && fs.existsSync(new URL(`../guides/${s}-investment-banking/index.html`, import.meta.url)), `${s}: banking page must stay`);
  }
});

test("every redirect goes to a real, indexable guide, with no chains", () => {
  for (const to of new Set(rules.map(r => r[1]))) {
    assert.ok(!gone.has(to.split("/")[2]), `${to} redirects again`);
    assert.ok(!/content="noindex/.test(read(to.slice(1) + "index.html")), `${to} is noindex`);
  }
});

test("nothing on the site still points at a cut page, and the generator refuses to run", () => {
  const live = fs.readdirSync(new URL("../guides/", import.meta.url)).filter(d => d !== "_src" && !gone.has(d) && fs.existsSync(new URL(`../guides/${d}/index.html`, import.meta.url))).map(d => `guides/${d}/index.html`);
  for (const f of ["guides/index.html", "js/guideidx.js", "sitemap.xml", "llms.txt", "llms-full.txt", "feed.xml", "index.html", ...live])
    for (const m of read(f).matchAll(/[a-z0-9-]+-(?:private-equity|hedge-funds|consulting|sales-and-trading)\b/g)) assert.ok(!gone.has(m[0]) && !gone.has(m[0].slice(1)), `${f} mentions ${m[0]}`);
  assert.match(read("guides/_src/professions.py"), /raise SystemExit\("Retired Dec 29, 2026/);
});

test("the guides hub fits a phone (one-column grids must be able to shrink)", () => {
  const css = read("guides/index.html");
  for (const c of ["hot", "stages", "intro"]) assert.match(css, new RegExp(`\\.${c}\\{grid-template-columns:minmax\\(0,1fr\\)\\}`));
});

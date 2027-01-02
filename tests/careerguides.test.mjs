// Internship and search fund guides (built by guides/_src/career_build.py).
// A closed job in an "open now" table is the one thing that makes these pages worse than useless.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync, readdirSync, existsSync } from "node:fs";
const root = new URL("..", import.meta.url).pathname;
const rd = f => readFileSync(root + f, "utf8");
const MARK = "<!-- built by guides/_src/career_build.py -->";
const pages = readdirSync(root + "guides").filter(d => d !== "_src" && existsSync(root + `guides/${d}/index.html`))
  .map(d => [d, rd(`guides/${d}/index.html`)]).filter(([, h]) => h.includes(MARK));
const un = s => s.replace(/&amp;/g, "&").replace(/&#x27;/g, "'");

test("the first batch is on the site", () => assert.ok(pages.length >= 69, `only ${pages.length} pages`));
test("no page sends a reader to a job that closed or a page that died", () => {
  const gone = new Set(JSON.parse(rd("guides/_src/career_gone.json"))), bad = [];
  for (const [d, h] of pages) for (const m of h.matchAll(/href="(https?:\/\/[^"]+)"/g)) if (gone.has(un(m[1]))) bad.push(d + " -> " + m[1]);
  assert.deepEqual(bad, []);
});
test("every page has sources, an age section and a canonical link, and sits in the sitemap and the hub", () => {
  const map = rd("sitemap.xml"), hub = rd("guides/index.html"), bad = [];
  for (const [d, h] of pages) {
    const url = `https://mnaprep.com/guides/${d}/`;
    if (!/<h2[^>]*>Sources/.test(h)) bad.push(d + ": no sources");
    if (!(/\b17\b/.test(h) && /\b21\b/.test(h))) bad.push(d + ": ages 17 and 21 missing");
    if (!h.includes(`<link rel="canonical" href="${url}"`)) bad.push(d + ": canonical");
    if (!map.includes(url)) bad.push(d + ": sitemap");
    if (!hub.includes(`/guides/${d}/`)) bad.push(d + ": hub");
    if (!existsSync(root + `img/og/${d}.jpg`)) bad.push(d + ": share image");
  }
  assert.deepEqual(bad, []);
});
test("live openings tables only sit on pages that load the script", () => {
  for (const [d, h] of pages) if (h.includes("data-openings ")) assert.ok(h.includes('src="/js/openings.js"'), d);
});

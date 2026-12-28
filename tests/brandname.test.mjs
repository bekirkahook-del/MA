// Google "corrected" mnaprep to MiaPrep (Dec 28, 2026) because the word was on one page only.
// Keeps the brand word readable site-wide. Home is not checked: nothing is added there unless Bekir asks.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync, readdirSync, existsSync } from "node:fs";

const read = (f) => readFileSync(new URL("../" + f, import.meta.url), "utf8");
const text = (h) => h.replace(/<(script|style)[^>]*>[\s\S]*?<\/\1>/g, "").replace(/<[^>]+>/g, "");
const OLD = '<div class="wrap">M&amp;A Prep is a free, game-style way';

test("every guide says mnaprep in readable text", () => {
  const root = new URL("../guides/", import.meta.url);
  const miss = readdirSync(root).filter((d) => !d.startsWith("_") && existsSync(new URL(d + "/index.html", root)))
    .filter((d) => !/mnaprep/i.test(text(read(`guides/${d}/index.html`))));
  assert.deepEqual(miss, []);
});

test("page generators write the new footer", () => {
  for (const f of ["guides/_src/build.py", "guides/_src/tools.py", "guides/_src/cheatsheet.py", "guides/_src/topclusters.py", "tools/guides_hub.py", "tools/excel_hub_build.py"])
    assert.ok(!read(f).includes(OLD), f);
});

test("About answers mnaprep vs MiaPrep, in text and in valid schema", () => {
  const h = read("about/index.html");
  assert.match(h, /<title>What Is mnaprep\?/);
  assert.match(text(h), /Is mnaprep the same as MiaPrep\?/);
  const ld = [...h.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)].map((m) => JSON.parse(m[1]));
  const faq = ld.find((j) => j["@type"] === "FAQPage");
  assert.ok(faq.mainEntity.some((q) => /MiaPrep/.test(q.name)));
});

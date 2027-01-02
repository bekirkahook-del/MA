// Bekir, Jan 1, 2027: "don't advertise me at all on the site". His name, school story, personal profiles and
// founder badge stay off every public page. Only /privacy/ and /terms/ name him (who runs the site), hidden from search snippets.
import { test } from "node:test";
import assert from "node:assert/strict";
import { execSync } from "node:child_process";
import { readFileSync } from "node:fs";
const root = new URL("..", import.meta.url).pathname;
const rd = f => readFileSync(root + f, "utf8");
const files = execSync("git ls-files '*.html' '*.js' '*.txt' '*.xml' netlify.toml", { cwd: root, encoding: "utf8", maxBuffer: 1e8 })
  .trim().split("\n").filter(f => !/^(social|tools|tests|supabase|guides\/_src|vendor|node_modules)\//.test(f));
const LEGAL = new Set(["privacy/index.html", "terms/index.html"]), OWNER_ONLY = new Set(["js/admin.js"]);

test("no public page names or links to the owner", () => {
  const bad = files.filter(f => !LEGAL.has(f) && !OWNER_ONLY.has(f) && /Bekir[ -]Kahook|Ask me on Quora|Built by a finance student/i.test(rd(f)));
  assert.deepEqual(bad, []);
});
test("search data has no founder, and the founder badge is gone", () => {
  for (const f of ["index.html", "about/index.html"]) assert.doesNotMatch(rd(f), /"founder"\s*:/);
  assert.doesNotMatch(rd("js/app.js"), /founderBadge|decorateFounder/);
});
test("legal pages keep the name out of search snippets", () => {
  for (const f of LEGAL) assert.equal(rd(f).match(/Bekir Kahook/g).length, rd(f).match(/<span data-nosnippet>Bekir Kahook<\/span>/g).length);
});

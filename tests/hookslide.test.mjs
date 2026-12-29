// Bekir, Dec 29, 2026: "keep that first slide the hook slide ... for carousels that rank things". Every ranking carousel opens on the New York hook cover, on every network.
import test from "node:test"; import assert from "node:assert/strict"; import fs from "node:fs"; import path from "node:path";
const R = new URL("..", import.meta.url).pathname.replace(/\/$/, "").replace(/^\/([A-Za-z]:)/, "$1"), L = `${R}/social/list`;
const days = fs.readdirSync(L).filter(d => fs.statSync(`${L}/${d}`).isDirectory());
const all = new Set(days.flatMap(d => fs.readdirSync(`${L}/${d}`))); // a moved post keeps its file name, so look in every day folder
const first = s => (s.match(/`([^`]+)`/) || [])[1] || "";
test("every queued list names the hook cover as its first image", () => {
  let n = 0;
  for (const d of days.filter(d => fs.existsSync(`${L}/${d}/READY.md`))) {
    const lines = fs.readFileSync(`${L}/${d}/READY.md`, "utf8").split("\n").filter(l => /^TikTok: `social\/list\//.test(l));
    for (const line of lines) {
      const [tk, ig = ""] = line.split("IG/FB:"), f = path.basename(first(tk)); n++;
      assert.match(first(tk), /-tt1\.jpg$/, `${d}: TikTok must open on the hook cover`);
      assert.match(first(ig), /-ig1\.jpg$/, `${d}: IG/FB must open on the hook cover`);
      for (const x of [f, f.replace("-tt1", "-ig1")]) assert.ok(all.has(x), `${d}: cover ${x} is missing`);
    }
  }
  assert.ok(n >= 19, `only ${n} list posts found`);
});
test("the list maker always draws the hook cover first, on our own New York", () => {
  const s = fs.readFileSync(`${R}/social/gen/listpost.js`, "utf8");
  assert.match(s, /const jobs = \[\["tt1", cover\(/); assert.match(s, /city\/nyc\.jpg/);
});

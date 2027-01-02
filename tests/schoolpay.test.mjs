// Real pay on school pages (tools/school_pay.py) and the guide gate rule for search visitors. Dec 29, 2026.
import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import vm from "node:vm";

const root = new URL("..", import.meta.url);
const read = p => fs.readFileSync(new URL(p, root), "utf8");
const D = JSON.parse(read("guides/_src/scorecard.json"));
const slugs = Object.keys(D.schools);
const page = s => read(`guides/${s}-investment-banking/index.html`);
const HUB = "finance-major-salary-by-school";
const usd = n => "$" + n.toLocaleString("en-US");

test("every pay figure on a school page is that school's own federal number", () => {
  assert.equal(slugs.length, 210);
  for (const s of slugs) {
    const h = page(s), sec = h.match(/<!--pay-->([\s\S]*?)<!--\/pay-->/);
    assert.ok(sec, `${s}: no pay section`);
    const p = D.schools[s].prog;
    const table = sec[1].match(/US, 5 years out<\/th>[\s\S]*?<\/table>/);
    if (!Object.keys(p).length) { assert.ok(!table && !/median/.test(sec[1]), `${s}: shows pay the data does not have`); continue; }
    const rows = [...table[0].matchAll(/<tr><td>(.*?)<\/td><td>(.*?)<\/td><td>(.*?)<\/td><td>(.*?)<\/td><\/tr>/g)];
    assert.ok(rows.length >= 1, s);
    for (const [, m, y1, y5, us] of rows) {
      assert.equal(y1, p[m].y1 ? usd(p[m].y1) : "not published", `${s} ${m} 1y`);
      assert.equal(y5, p[m].y5 ? usd(p[m].y5) : "not published", `${s} ${m} 5y`);
      assert.equal(us, usd(D.nat[m].y5), `${s} ${m} US`);
    }
    const lead = rows[0][1], v = p[lead].y5 || p[lead].y1;
    assert.ok(h.includes(`<!--hl-->`) && h.match(/<!--hl-->(.*?)<!--\/hl-->/)[1].includes(usd(v)), `${s}: short answer`);
    assert.match(sec[1], new RegExp(`collegescorecard\\.ed\\.gov/school/\\?${D.schools[s].id}"`), `${s}: source link`);
  }
});

test("the copy-paste blocks that were on all 210 school pages stay gone", () => {
  for (const s of slugs) {
    const h = page(s);
    assert.ok(!h.includes("<td>Freshman fall</td><td>Join 1–2 finance clubs."), `${s}: generic timeline table`);
    assert.ok(!h.includes("A warm intro often decides who gets the first interview"), `${s}: generic tip`);
    assert.ok(!/noindex/.test(h), `${s}: must stay indexable`);
  }
});

test("school pages are mostly their own words (was 51% shared text on Dec 28, 36% on Dec 30)", () => {
  const sh = slugs.map(s => {
    const h = page(s), m = h.slice(h.indexOf("<main"), h.indexOf("</main>")).replace(/<nav class="toc"[\s\S]*?<\/nav>/, "");
    const w = m.replace(/<[^>]+>/g, " ").toLowerCase().split(/\s+/).filter(Boolean);
    return new Set(w.slice(4).map((_, i) => w.slice(i, i + 5).join(" ")));
  });
  const c = new Map();
  for (const v of sh) for (const x of v) c.set(x, (c.get(x) || 0) + 1);
  const rep = sh.map(v => [...v].filter(x => c.get(x) >= 20).length / v.size).sort((a, b) => a - b);
  assert.ok(rep[105] <= 0.3, `median shared text ${rep[105].toFixed(2)}`);
});

test("ranking page: every ranked school is in the table and the CSV, and the page is findable", () => {
  const F = D.rank.Finance, h = read(`guides/${HUB}/index.html`), csv = read(`guides/${HUB}/${HUB}.csv`).trim().split("\n");
  assert.equal(csv.length, F.length + 1);
  assert.equal((h.match(/<table id="ft"[\s\S]*?<\/table>/)[0].match(/<tr><td>/g) || []).length, F.length);
  assert.ok(F.every((r, i) => !i || F[i - 1].y5 >= r.y5), "sorted by pay");
  assert.ok(h.includes(`<link rel="canonical" href="https://mnaprep.com/guides/${HUB}/">`));
  assert.ok(!h.includes('where-business-grads-go/"}') && !h.includes("<time datetime=\"x"));
  for (const j of h.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)) JSON.parse(j[1]);
  assert.ok(read("sitemap.xml").includes(`/guides/${HUB}/</loc>`) && read("guides/index.html").includes(`/guides/${HUB}/`));
  assert.ok(fs.existsSync(new URL(`img/og/${HUB}.jpg`, root)));
});

test("Google, AI answers and their crawlers read whole guides; nothing tells Google a guide is paywalled", () => {
  const src = read("js/grow.js");
  assert.ok(!/isAccessibleForFree"?:\s*false/.test(src));
  assert.match(src, /const gate=fromSearch\(\)\?"c":"g"/);
  const fn = src.match(/const fromSearch=(\(\)=>\{[\s\S]*?catch\(e\)\{return false\}\});/)[1];
  const from = (referrer, ua = "Mozilla/5.0", search = "") => vm.runInNewContext(`(${fn})()`, {
    SS: { get: () => null, set() {} }, document: { referrer }, location: { search }, navigator: { userAgent: ua }, URLSearchParams });
  assert.ok(from("https://www.google.com/") && from("https://chatgpt.com/") && from("https://duckduckgo.com/"));
  assert.ok(from("android-app://com.google.android.googlequicksearchbox/"));
  assert.ok(from("", "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"));
  assert.ok(from("", "Mozilla/5.0 (compatible; Google-InspectionTool/1.0;)"));
  assert.ok(!from("") && !from("https://www.instagram.com/") && !from("https://mnaprep.com/guides/"));
});

test("the Google drop alarm would have caught November's fall a week later, and counts empty weeks as zero", async () => {
  const { googleDrop } = await import("../tools/bots/flywheel/growdefs.mjs");
  const g = { "2026-11-09": 27, "2026-11-16": 104, "2026-11-23": 29, "2026-11-30": 6 };
  assert.deepEqual(googleDrop(g, new Date("2026-12-08T12:00:00Z")), { week: "2026-11-30", last: 6, avg: 53, drop: true });
  assert.equal(googleDrop({ "2026-12-07": 6, "2026-12-14": 7, "2026-11-30": 6 }, new Date("2026-12-28T12:00:00Z")).drop, true); // no row for Dec 21
  assert.equal(googleDrop({ "2026-12-07": 9, "2026-12-14": 10, "2026-12-21": 11 }, new Date("2026-12-28T12:00:00Z")).drop, false);
  assert.equal(googleDrop({}, new Date("2026-12-28T12:00:00Z")).drop, false);
});

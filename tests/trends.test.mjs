import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fit, parseRssItems, parseYtFeed, ytOutliers, trafficNum, stripSource, hotNames, topicsOf, curve, analyze, render, inbox, run, EPS, pctDay } from "../social/godsquad/trends/radar.mjs";

test("fit: core, near, off topic, word boundaries", () => {
  assert.equal(fit("Goldman Sachs superday tips"), 1);
  assert.equal(fit("stock market today"), 0.5);
  assert.equal(fit("south park season 30"), 0);
  assert.equal(fit("ipod nano"), 0);                                          // 'ipo' inside a word
  assert.equal(fit("SpaceX IPO date"), 1);
  assert.equal(fit("nifty 50 today"), 0);                                     // not US
  assert.equal(fit("FSSAI Internship 2027"), 0);
  assert.equal(fit("bears playoff tickets"), 0);                              // playoff is not a layoff
  assert.equal(fit("Wall Street layoffs"), 1);
  assert.equal(fit("List of international cricket centuries"), 0);            // intern-ational
  assert.equal(fit("Day of Reconciliation"), 0);                              // r-econ-ciliation
  assert.equal(fit("List of United States cities by population"), 0);         // citi-es
  assert.equal(fit("Azealia Banks"), 0);                                      // surname
  assert.equal(fit("Stockard Channing"), 0);
});

test("parsers: rss, youtube feed, traffic, source strip, hot names", () => {
  const it = parseRssItems(`<item><title>Big Bank IPO</title><ht:approx_traffic>20K+</ht:approx_traffic></item><item><title><![CDATA[A &amp; B]]></title></item>`);
  assert.equal(it.length, 2); assert.equal(it[1].title, "A & B"); assert.equal(trafficNum(it[0].traffic), 20000);
  const yt = parseYtFeed(`<entry><yt:videoId>abc</yt:videoId><title>IB day</title><published>2026-12-16T10:00:00+00:00</published><media:statistics views="5000"/></entry>`);
  assert.deepEqual(yt[0], { id: "abc", title: "IB day", published: "2026-12-16T10:00:00+00:00", views: 5000 });
  assert.equal(stripSource("Barclays buys Investec unit - Reuters"), "Barclays buys Investec unit");
  const names = hotNames(["Barclays buys X - Reuters", "Barclays hires Y - FT", "Why Barclays wins - WSJ", "Citi hires Z - FT"]);
  assert.deepEqual(names[0], { name: "Barclays", count: 3 });
});

test("ytOutliers: only new uploads far above the channel's normal views/hour", () => {
  const now = Date.parse("2026-12-17T12:00:00Z"), d = h => new Date(now - h * 36e5).toISOString();
  const vids = [{ id: "hot", views: 50000, published: d(10) }, ...[1, 2, 3, 4, 5].map(i => ({ id: "n" + i, views: 2000, published: d(200 * i) })), { id: "old", views: 900000, published: d(500) }];
  const out = ytOutliers(vids, now);
  assert.deepEqual(out.map(v => v.id), ["hot"]);
  assert.ok(out[0].ratio > 3);
});

test("topicsOf: merges sources, keeps daily series, drops off-topic", () => {
  const t = topicsOf([
    { source: "news-name", topic: "Barclays", raw: 4, fitHint: 1 },
    { source: "google-trends", topic: "barclays", raw: 50000, note: "Barclays investment bank deal" },
    { source: "google-trends", topic: "south park", raw: 100000 },
    { source: "mastodon", topic: "#ipo", raw: 30, series: [5, 8, 30] },
  ]);
  assert.deepEqual(t.barclays.sources.sort(), ["google-trends", "news-name"]);
  assert.ok(!t["south park"]);
  assert.deepEqual(t.ipo.series, [5, 8, 30]);
});

test("curve: calls the spot on the S-curve", () => {
  const pts = vals => vals.map((v, i) => ({ t: i * 2, v: Math.log10(1 + v) }));
  assert.equal(curve(pts([100])).stage, "NEW");
  assert.equal(curve(pts([100, 150, 300, 700])).stage, "EARLY");            // growth speeding up
  const lc = curve(pts([100, 400, 700, 800]));                               // growing but slowing
  assert.equal(lc.stage, "LAST CALL"); assert.ok(lc.peakInH >= 0);
  assert.equal(curve(pts([100, 400, 800, 790])).stage, "PEAK");
  assert.equal(curve(pts([800, 600, 300, 150])).stage, "FADING");
  assert.equal(curve(pts([500, 505, 498, 502])).stage, "FLAT");
  assert.equal(curve(pts([100, 150, 300, 700]), { evergreen: true }).stage, "SPIKE");
  assert.equal(curve(pts([500, 505, 498, 502]), { evergreen: true }).stage, "BASELINE");
  assert.equal(pctDay(EPS), 15);
});

test("analyze + render: daily history works on day 1; early core topic ranks first", () => {
  const ranked = analyze([{ ts: "2026-12-17T08:00:00Z", signals: [
    { source: "wikipedia", topic: "Evercore", raw: 9000, series: [1000, 1200, 1600, 2500, 4500, 9000], fitHint: 1 },
    { source: "wikipedia", topic: "Lazard", raw: 2000, series: [9000, 7000, 5000, 3000, 2500, 2000], fitHint: 1 } ] }]);
  assert.equal(ranked[0].label, "Evercore"); assert.equal(ranked[0].stage, "EARLY"); assert.equal(ranked[0].basis, "daily history");
  assert.equal(ranked.find(t => t.label === "Lazard").stage, "FADING");
  const md = render("2026-12-17", ranked, { ok: ["wikipedia"], samples: 1 });
  assert.match(md, /ride now[\s\S]*Evercore/); assert.match(md, /Too late[\s\S]*Lazard/);
});

test("analyze: our own samples build a curve for sources without history", () => {
  const s = (h, raw) => ({ ts: new Date(Date.parse("2026-12-17T00:00:00Z") + h * 36e5).toISOString(), signals: [{ source: "news-name", topic: "Evercore", raw, fitHint: 1 }] });
  const r = analyze([s(0, 3), s(2, 5), s(4, 10), s(6, 30)]);
  assert.equal(r[0].stage, "EARLY"); assert.equal(r[0].basis, "4 samples");
});

test("inbox + report run writes RADAR.md from saved samples without network", async () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "trends-"));
  fs.mkdirSync(path.join(dir, "inbox")); fs.mkdirSync(path.join(dir, "samples"));
  fs.writeFileSync(path.join(dir, "inbox", "2026-12-17.json"), JSON.stringify([
    { source: "tiktok-sound", topic: "investment banker day in the life", score: 40, url: "https://tiktok.com/x" }, { topic: "bad", score: "nope" }]));
  assert.equal(inbox("2026-12-17", dir).length, 1);
  fs.writeFileSync(path.join(dir, "samples", "2026-12-17T14_00.json"), JSON.stringify({ ts: "2026-12-17T14:00:00Z", ok: ["google-news"], signals: [{ source: "news-name", topic: "Evercore", raw: 5, fitHint: 1 }] }));
  const r = await run({ report: true, now: new Date("2026-12-17T15:00:00Z"), dir, log: () => {} });
  assert.equal(r.samples, 1);
  const md = fs.readFileSync(path.join(dir, "RADAR.md"), "utf8");
  assert.match(md, /Evercore/); assert.match(md, /investment banker day in the life/);
});

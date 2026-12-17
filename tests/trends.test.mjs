import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fit, keyOf, parseRssItems, trafficNum, stripSource, hotNames, snapshot, stage, rank, render, inbox, run } from "../social/godsquad/trends/radar.mjs";

test("fit: core, near, off topic, word boundaries", () => {
  assert.equal(fit("Goldman Sachs superday tips"), 1);
  assert.equal(fit("stock market today"), 0.5);
  assert.equal(fit("south park season 30"), 0);
  assert.equal(fit("ipod nano"), 0);            // 'ipo' inside a word is not an IPO
  assert.equal(fit("SpaceX IPO date"), 1);
  assert.equal(fit("nifty 50 today"), 0);        // not US
  assert.equal(fit("bears playoff tickets"), 0); // playoff is not a layoff
  assert.equal(fit("Wall Street layoffs"), 1);
});

test("parsers: rss items, traffic, source strip, hot names", () => {
  const xml = `<item><title>Big Bank IPO</title><ht:approx_traffic>20K+</ht:approx_traffic><link>x</link></item><item><title><![CDATA[A &amp; B]]></title></item>`;
  const it = parseRssItems(xml);
  assert.equal(it.length, 2); assert.equal(it[1].title, "A & B"); assert.equal(trafficNum(it[0].traffic), 20000);
  assert.equal(stripSource("Barclays buys Investec unit - Reuters"), "Barclays buys Investec unit");
  const names = hotNames(["Barclays buys X - Reuters", "Barclays hires Y - FT", "Why Barclays wins - WSJ", "Citi hires Z - FT"]);
  assert.deepEqual(names[0], { name: "Barclays", count: 3 });
  assert.ok(!names.find(n => n.name === "Citi"));
});

test("snapshot: normalizes per source, merges sources, drops off-topic", () => {
  const s = snapshot([
    { source: "news-name", topic: "Barclays", score: 4, fitHint: 1 },
    { source: "google-trends", topic: "barclays", score: 50000, note: "Barclays investment bank deal" },
    { source: "google-trends", topic: "south park", score: 100000 },
  ], "2026-12-17");
  assert.ok(s.topics["barclays"]);
  assert.deepEqual(s.topics["barclays"].sources.sort(), ["google-trends", "news-name"]);
  assert.ok(!s.topics["south park"]);
  assert.ok(s.topics["barclays"].score > 100);   // 2 sources beat 1
});

test("stage: NEW, RISING, PEAKING, FADING, BASELINE", () => {
  const h = scores => scores.map((x, i) => ({ date: `2026-12-0${i + 1}`, topics: x == null ? {} : { t: { score: x } } }));
  assert.equal(stage("t", 50, h([null, null])).stage, "NEW");
  assert.equal(stage("t", 90, h([10, 20, 30])).stage, "RISING");
  assert.equal(stage("t", 60, h([50, 60, 55])).stage, "PEAKING");
  assert.equal(stage("t", 10, h([80, 60, 40])).stage, "FADING");
  assert.equal(stage(keyOf("investment banking"), 100, []).stage, "BASELINE");
  const spike = [{ date: "d1", topics: { [keyOf("IPO")]: { score: 20 } } }];
  assert.equal(stage(keyOf("IPO"), 80, spike).stage, "RISING");   // our own search word counts only when it spikes
});

test("rank + render: rising core topic beats a fading one", () => {
  const snap = { date: "2026-12-17", topics: {
    up: { key: "up", label: "Bank bonus cuts", fit: 1, score: 100, sources: ["news-name"], urls: ["https://news.google.com/x"], notes: [] },
    down: { key: "down", label: "Old IPO", fit: 1, score: 100, sources: ["news-name"], urls: [], notes: [] } } };
  const hist = [1, 2, 3].map(i => ({ date: `2026-12-1${i}`, topics: { up: { score: 20 }, down: { score: 300 } } }));
  const r = rank(snap, hist);
  assert.equal(r[0].key, "up"); assert.equal(r[0].useBy, "48h"); assert.equal(r[1].stage, "FADING");
  const md = render("2026-12-17", r, [], { "news-name": 2 }, 4);
  assert.match(md, /Bank bonus cuts/); assert.match(md, /Fading/);
});

test("inbox + offline run writes RADAR.md and history without network", async () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "trends-"));
  fs.mkdirSync(path.join(dir, "inbox"));
  fs.writeFileSync(path.join(dir, "inbox", "2026-12-17.json"), JSON.stringify([
    { source: "tiktok-sound", topic: "investment banker day in the life", score: 40, url: "https://tiktok.com/x" }, { topic: "bad", score: "nope" }]));
  assert.equal(inbox("2026-12-17", dir).length, 1);
  fs.writeFileSync(path.join(dir, "2026-12-17.signals.json"), JSON.stringify([{ source: "news-name", topic: "Evercore", score: 5, fitHint: 1 }]));
  const r = await run({ offline: true, today: "2026-12-17", dir, log: () => {} });
  assert.equal(r.signals >= 2, true);
  assert.ok(fs.existsSync(path.join(dir, "RADAR.md")));
  assert.ok(JSON.parse(fs.readFileSync(path.join(dir, "2026-12-17.json"), "utf8")).topics.evercore);
});

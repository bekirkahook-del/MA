/* Gap Finder. Run: node --test tests/gaps.test.mjs */
import test from "node:test";
import assert from "node:assert/strict";
import { extract, words, bag, idf, vec, cos, pageType, parseRobots, parseSitemap } from "../tools/gaps/lib.mjs";
import { pickSample } from "../tools/gaps/crawl.mjs";
import { analyze } from "../tools/gaps/analyze.mjs";
import { gapfinder } from "../tools/bots/gapfinder.mjs";

const page = (url, title, body = "", extra = "") => `<html><head><title>${title}</title><meta name="description" content="d">${extra}</head><body><nav>menu menu menu</nav><main><h1>${title}</h1>${body}</main><div id="comments"><p>${"spam ".repeat(500)}</p></div></body></html>`;

test("extract: counts article words, skips nav and comments, reads schema and features", () => {
  const p = extract(page("https://x.com/a/", "DCF Guide", "<h2>WACC</h2><h2>Cookie Consent</h2><p>" + "word ".repeat(300) + "</p><iframe src='https://www.youtube.com/embed/x'></iframe><a href='/m.xlsx'>m</a><input type=number><input type=number><input type=number>",
    `<script type="application/ld+json">{"@context":"https://schema.org","@graph":[{"@type":"FAQPage"},{"@type":"BreadcrumbList"}]}</script>`), "https://x.com/a/");
  assert.equal(p.title, "DCF Guide");
  assert.ok(p.words > 300 && p.words < 320, "words " + p.words);
  assert.deepEqual(p.h2, ["WACC"]);
  assert.ok(p.faq && p.breadcrumb && p.video && p.downloads === 1 && p.inputs === 3);
});

test("words: stopwords, brands and synonyms", () => {
  assert.deepEqual(words("The Complete Guide to LBO Models | Wall Street Prep"), ["lbo", "model"]);
  assert.deepEqual(words("IB vs PE"), ["investment", "bank", "private", "equity"]);
});

test("similarity: same topic beats different topic", () => {
  const a = { url: "https://a.com/dcf-model/", title: "How to build a DCF model", h1: "", h2: [], desc: "" };
  const b = { url: "https://b.com/guides/dcf-model-guide/", title: "DCF model guide", h1: "", h2: [], desc: "" };
  const c = { url: "https://b.com/guides/hedge-fund-resume/", title: "Hedge fund resume", h1: "", h2: [], desc: "" };
  const I = idf([a, b, c].map(bag)), [va, vb, vc] = [a, b, c].map(x => vec(bag(x), I));
  assert.ok(cos(va, vb) > 0.6 && cos(va, vc) < 0.1);
});

test("pageType", () => {
  assert.equal(pageType({ url: "https://a.com/tools/lbo-calculator/", title: "" }), "tool");
  assert.equal(pageType({ url: "https://a.com/investment-banking-interview-questions/", title: "" }), "interview");
  assert.equal(pageType({ url: "https://a.com/x/", title: "Investment banking salary 2026" }), "salary");
});

test("robots: longest match wins, allow beats disallow on tie, wildcards", () => {
  const r = parseRobots("User-agent: *\nDisallow: /wp-admin/\nAllow: /wp-admin/admin-ajax.php\nDisallow: /*?s=\nCrawl-delay: 2\nSitemap: https://a.com/sm.xml");
  assert.equal(r.allowed("https://a.com/wp-admin/x"), false);
  assert.equal(r.allowed("https://a.com/wp-admin/admin-ajax.php"), true);
  assert.equal(r.allowed("https://a.com/blog?s=dcf"), false);
  assert.equal(r.allowed("https://a.com/dcf/"), true);
  assert.equal(r.delay, 2); assert.deepEqual(r.sitemaps, ["https://a.com/sm.xml"]);
  assert.equal(parseRobots("User-agent: *\nDisallow: /").allowed("https://a.com/x"), false);
});

test("sitemap parse + sample skips junk and prefers on-topic", () => {
  const sm = parseSitemap(`<urlset><url><loc>https://a.com/dcf-model/</loc><lastmod>2026-10-01</lastmod></url><url><loc>https://a.com/tag/dcf/</loc></url><url><loc>https://a.com/recipes/</loc></url></urlset>`);
  assert.equal(sm.urls.length, 3);
  const { sample } = pickSample(sm.urls, { focus: "dcf", skip: "/(tag)(/|$)", maxPages: 1 });
  assert.equal(sample[0].loc, "https://a.com/dcf-model/");
  assert.equal(sample.length, 1);
});

test("analyze: finds a missing topic, a page to deepen, and the bot reports it", () => {
  const mk = (url, title, w, h2 = []) => ({ ...extract(page(url, title, h2.map(h => `<h2>${h}</h2>`).join("") + "<p>" + "alpha ".repeat(w) + "</p>"), url), lastmod: "2026-11-01" });
  const ours = { pages: [Object.assign(mk("https://us.com/guides/dcf-model/", "DCF model guide", 300), { terms: new Set(["dcf", "model"]) })], app: [], sitemapCount: 1 };
  const theirs = [mk("https://c.com/dcf-model/", "DCF model", 3000, ["Terminal value methods", "Mid-year convention explained"]), mk("https://c.com/hirevue-interview-tips/", "HireVue interview tips", 2000)];
  const comps = [{ site: { id: "c", name: "C", url: "https://c.com/" }, crawled: "2026-12-01", sitemapTotal: 2, sitemap: theirs.map(p => ({ loc: p.url, lastmod: "2026-11-01" })), pages: theirs, stats: {} }];
  const cfg = { focus: ".", match: { covered: 0.42, partial: 0.26, cluster: 0.5, app: 0.45 } };
  const r = analyze({ ours, comps, cfg, now: Date.parse("2026-12-07") });
  assert.ok(r.topics.some(t => /hirevue/i.test(t.label) && t.status === "missing"));
  assert.equal(r.deepen[0].ours, "https://us.com/guides/dcf-model/");
  assert.ok(r.deepen[0].missingSections.length === 2);
  const b = gapfinder(r, Date.parse("2026-12-07"));
  assert.ok(b.findings.some(f => /hirevue/i.test(f.detail)));
  assert.equal(gapfinder(null).findings[0].code, "no-report");
});

// Gap Finder analysis: our pages vs competitor pages. Pure: takes data, returns a report object.
// Every number in the report comes from the crawl cache or our repo. Nothing is estimated or invented.
import { bag, idf, vec, cos, top, words, slugWords, pageType, median, pctOf, UTILITY, BRANDS } from "./lib.mjs";

const TYPE_BONUS = { tool: 3, template: 3, interview: 2.5, quiz: 2, salary: 1.5, career: 1, guide: 1, glossary: 0.5, firm: 0.5, school: 0, course: 0, video: 0.5, pricing: 0 };
const days = (d, now) => d ? Math.round((now - Date.parse(d)) / 864e5) : null;

export function analyze({ ours, comps, facts = null, cfg, now = Date.now() }) {
  const T = cfg.match;
  const util = u => { try { return UTILITY.test(new URL(u).pathname); } catch (e) { return false; } };
  const live = ours.pages.filter(p => !p.noindex && !util(p.url));
  // 1. documents: our pages, fetched competitor pages, and sitemap-only competitor URLs (slug words only)
  const cdocs = [];
  for (const c of comps) {
    const fetched = new Set(c.pages.map(p => p.url.replace(/\/$/, "")));
    // headings that repeat on 3+ pages of one site are site chrome or sales blocks, not content
    const hc = new Map(); for (const p of c.pages) for (const hd of new Set(p.h2)) hc.set(hd, (hc.get(hd) || 0) + 1);
    for (const p of c.pages) if (!util(p.url)) cdocs.push({ ...p, h2: p.h2.filter(hd => (hc.get(hd) || 0) < 3), site: c.site.id, fetched: true, type: pageType(p) });
    const focus = new RegExp(cfg.focus, "i");
    const extra = c.sitemap.filter(u => !fetched.has(u.loc.replace(/\/$/, "")) && focus.test(u.loc) && !util(u.loc)).slice(0, 4000);
    for (const u of extra) { const d = { url: u.loc, title: "", h1: "", h2: [], desc: "", lastmod: u.lastmod, site: c.site.id, fetched: false }; d.type = pageType(d); cdocs.push(d); }
  }
  const obags = ours.pages.map(bag), cbags = cdocs.map(bag);
  const I = idf([...obags, ...cbags]);
  const ovec = obags.map(b => vec(b, I)), cvec = cbags.map(b => vec(b, I));
  const inv = new Map(); ovec.forEach((v, i) => { for (const k of v.keys()) { if (!inv.has(k)) inv.set(k, []); inv.get(k).push(i); } });
  // app chunks (lessons, drills) as pseudo-pages: covered in app != indexable page
  const avec = (ours.app || []).map(t => vec(bag({ url: "", title: "", h1: "", h2: [], desc: t }), I)).filter(v => v.size);
  const ainv = new Map(); avec.forEach((v, i) => { for (const k of v.keys()) { if (!ainv.has(k)) ainv.set(k, []); ainv.get(k).push(i); } });
  const appScore = v => { const c = new Set(); for (const k of v.keys()) for (const j of ainv.get(k) || []) c.add(j); let b = 0; for (const j of c) b = Math.max(b, cos(v, avec[j])); return b; };

  // 2. match each competitor doc to its closest page of ours
  cdocs.forEach((d, i) => {
    const v = cvec[i]; if (!v.size) { d.status = "empty"; return; }
    const cand = new Set(); for (const k of v.keys()) for (const j of inv.get(k) || []) cand.add(j);
    let best = -1, bs = 0, bestLive = -1, bls = 0;
    for (const j of cand) { const s = cos(v, ovec[j]); if (s > bs) { bs = s; best = j; } if (!ours.pages[j].noindex && s > bls) { bls = s; bestLive = j; } }
    d.match = bestLive >= 0 ? ours.pages[bestLive].url : null; d.score = +bls.toFixed(3);
    d.keys = top(v, 4);
    if (bls >= T.covered) d.status = "covered";
    else if (bs >= T.covered) { d.status = "noindex-only"; d.match = ours.pages[best].url; }
    else if (appScore(v) >= T.app) d.status = "app-only";
    else if (bls >= T.partial) d.status = "partial";
    else d.status = "gap";
  });

  // 3. cluster the gaps into topics
  const open = cdocs.map((d, i) => [d, i]).filter(([d]) => ["gap", "partial", "app-only", "noindex-only"].includes(d.status));
  open.sort((a, b) => (b[0].fetched - a[0].fetched) || (TYPE_BONUS[b[0].type] - TYPE_BONUS[a[0].type]));
  const clusters = [];
  for (const [d, i] of open) {
    let home = null, hs = 0;
    for (const c of clusters) { const s = cos(cvec[i], cvec[c.seed]); if (s > hs) { hs = s; home = c; } }
    if (home && hs >= T.cluster) home.members.push(d); else clusters.push({ seed: i, members: [d] });
  }
  const topics = clusters.map(c => {
    const m = c.members, sites = [...new Set(m.map(d => d.site))], fetched = m.filter(d => d.fetched);
    const types = Object.entries(m.reduce((o, d) => (o[d.type] = (o[d.type] || 0) + 1, o), {})).sort((a, b) => b[1] - a[1]);
    const statusCount = m.reduce((o, d) => (o[d.status] = (o[d.status] || 0) + 1, o), {});
    const main = types[0][0], avgWords = fetched.length ? Math.round(fetched.reduce((s, d) => s + d.words, 0) / fetched.length) : null;
    const kw = Object.entries(m.flatMap(d => d.keys).reduce((o, k) => (o[k] = (o[k] || 0) + 1, o), {})).sort((a, b) => b[1] - a[1]).slice(0, 5).map(x => x[0]);
    const label = (fetched.map(d => (d.h1 || d.title).replace(BRANDS, "").replace(/\s+([:|-]\s*)?$/, "").replace(/^\s*[:|-]\s*/, "").trim()).filter(Boolean).sort((a, b) => a.length - b.length)[0]) || slugWords(m[0].url).join(" ");
    const partialShare = (statusCount.partial || 0) / m.length;
    const score = +(4 * sites.length + 2 * Math.log2(1 + m.length) + (TYPE_BONUS[main] ?? 1) + (avgWords ? Math.min(3, avgWords / 1000) : 0) - 2 * partialShare - (statusCount["app-only"] ? 1.5 : 0)).toFixed(2);
    const status = statusCount.gap ? "missing" : statusCount["noindex-only"] ? "noindex-only" : statusCount["app-only"] ? "app-only" : "thin-match";
    const near = m.map(d => d.match).filter(Boolean);
    return { label, keywords: kw, type: main, sites, pages: m.length, status, score, avgWords, nearest: near.length ? near.sort((a, b) => near.filter(x => x === b).length - near.filter(x => x === a).length)[0] : null, examples: m.slice(0, 4).map(d => ({ site: d.site, url: d.url, title: d.title || "", words: d.words ?? null })) };
  }).filter(t => t.sites.length >= 1 && t.keywords.length).sort((a, b) => b.score - a.score);

  // 4. depth: pages we cover, where they go much deeper
  const ourBy = new Map(ours.pages.map(p => [p.url, p]));
  const depth = new Map();
  for (const d of cdocs.filter(d => d.fetched && d.status === "covered" && d.score >= 0.5 && d.words >= 300)) {
    const o = ourBy.get(d.match); if (!o) continue;
    const missing = d.h2.filter(hd => { const w = words(hd); return w.length >= 2 && w.filter(x => o.terms.has(x)).length / w.length < 0.5; });
    const deeper = d.words >= 1.6 * o.words && d.words - o.words >= 600;
    if (!deeper && missing.length < 3) continue;
    const e = depth.get(o.url) || { ours: o.url, ourWords: o.words, ourH2: o.h2.length, rivals: [], missing: new Map() };
    e.rivals.push({ site: d.site, url: d.url, words: d.words, h2: d.h2.length, faq: d.faq, video: d.video, downloads: d.downloads });
    for (const hd of missing) { const k = words(hd).sort().join(" "); if (!e.missing.has(k)) e.missing.set(k, { heading: hd, sites: new Set() }); e.missing.get(k).sites.add(d.site); }
    depth.set(o.url, e);
  }
  const deepen = [...depth.values()].map(e => {
    const maxW = Math.max(...e.rivals.map(r => r.words));
    const miss = [...e.missing.values()].map(x => ({ heading: x.heading, sites: [...x.sites] })).sort((a, b) => b.sites.length - a.sites.length).slice(0, 10);
    return { ours: e.ours, ourWords: e.ourWords, ourH2: e.ourH2, rivalMaxWords: maxW, rivals: e.rivals.sort((a, b) => b.words - a.words).slice(0, 4), missingSections: miss, score: +(Math.min(5, (maxW - e.ourWords) / 800) + new Set(e.rivals.map(r => r.site)).size * 1.5 + Math.min(4, miss.length / 2)).toFixed(2) };
  }).sort((a, b) => b.score - a.score);

  // 5. page types, features, freshness per site
  const sites = comps.map(c => {
    const P = c.pages, typesAll = {};
    for (const u of c.sitemap) { const t = pageType({ url: u.loc }); typesAll[t] = (typesAll[t] || 0) + 1; }
    return {
      id: c.site.id, name: c.site.name, crawled: c.crawled, sitemapUrls: c.sitemapTotal, onScope: c.sitemap.length, fetched: P.length,
      types: typesAll, medianWords: median(P.map(p => p.words)),
      features: feat(P), medianAgeDays: median(c.sitemap.map(u => days(u.lastmod, now)).filter(x => x != null)),
      coveredByUs: pctOf(cdocs.filter(d => d.site === c.site.id), d => d.status === "covered"),
    };
  });
  const oursTypes = {}; for (const p of live) { const t = pageType(p); oursTypes[t] = (oursTypes[t] || 0) + 1; }
  const us = { pages: ours.pages.length, indexable: live.length, noindex: ours.pages.length - live.length, sitemapUrls: ours.sitemapCount, types: oursTypes, medianWords: median(live.map(p => p.words)), features: feat(live), medianAgeDays: median(live.map(p => days(p.lastmod, now)).filter(x => x != null)) };

  const featGaps = [];
  for (const k of Object.keys(us.features)) {
    const theirs = sites.filter(s => s.fetched >= 10).map(s => s.features[k]); if (!theirs.length) continue;
    const avg = Math.round(theirs.reduce((a, b) => a + b, 0) / theirs.length), lead = sites.filter(s => s.fetched >= 10 && s.features[k] - us.features[k] >= 25).map(s => s.id);
    if (avg - us.features[k] >= 20) featGaps.push({ feature: k, ours: us.features[k], theirAvg: avg, leaders: lead, gap: avg - us.features[k] });
  }
  featGaps.sort((a, b) => b.gap - a.gap);

  const typeGaps = [];
  for (const t of Object.keys(TYPE_BONUS).filter(t => t !== "guide")) {
    const theirs = sites.map(s => [s.id, s.types[t] || 0]).filter(x => x[1] > 0).sort((a, b) => b[1] - a[1]);
    if (!theirs.length) continue;
    const mine = oursTypes[t] || 0, maxT = theirs[0][1];
    if (maxT >= Math.max(5, 2 * mine)) typeGaps.push({ type: t, ours: mine, leader: theirs[0][0], leaderCount: maxT, sitesWithMore: theirs.filter(x => x[1] > mine).map(x => x[0]) });
  }
  typeGaps.sort((a, b) => (b.leaderCount - b.ours) * (TYPE_BONUS[b.type] || 0.5) - (a.leaderCount - a.ours) * (TYPE_BONUS[a.type] || 0.5));

  // 6. offer gaps from the hand-checked competitor facts file (prices, free hooks, formats)
  const offer = facts ? facts.sites.map(s => ({ name: s.name, url: s.url, prices: s.prices, free: s.free, formats: s.formats })) : [];

  // 7. one ranked action list
  const actions = [];
  for (const t of topics.slice(0, 40)) actions.push({ kind: t.status === "noindex-only" ? "unlock" : t.status === "app-only" ? "surface" : t.status === "thin-match" ? "widen" : "build", score: t.score,
    what: t.status === "noindex-only" ? `Topic "${t.label}" only exists on a noindex page (${t.nearest}). Make one indexable page for it.` :
      t.status === "app-only" ? `"${t.label}" is taught in the app but has no public page. ${t.sites.length} rival site(s) rank a ${t.type} page for it.` :
      t.status === "thin-match" ? `"${t.label}": closest page of ours (${t.nearest}) is only a partial match. ${t.sites.length} rival site(s), ${t.pages} pages.` :
      `New ${t.type} page: "${t.label}". ${t.sites.length} rival site(s) cover it (${t.sites.join(", ")}), ${t.pages} pages${t.avgWords ? `, ~${t.avgWords} words avg` : ""}.`,
    keywords: t.keywords, examples: t.examples.slice(0, 2).map(e => e.url) });
  for (const d of deepen.slice(0, 25)) actions.push({ kind: "deepen", score: d.score, what: `Deepen ${d.ours}: ${d.ourWords} words vs up to ${d.rivalMaxWords} at ${d.rivals[0].site}.${d.missingSections.length ? ` Sections they have that you don't: ${d.missingSections.slice(0, 4).map(m => `"${m.heading}"`).join(", ")}.` : ""}`, examples: d.rivals.slice(0, 2).map(r => r.url) });
  for (const f of featGaps) actions.push({ kind: "feature", score: +(f.gap / 12).toFixed(2), what: `${FEAT_NAME[f.feature] || f.feature}: ${f.ours}% of your pages vs ${f.theirAvg}% avg at rivals (leaders: ${f.leaders.join(", ") || "-"}).` });
  for (const t of typeGaps.slice(0, 6)) actions.push({ kind: "format", score: +Math.min(8, ((t.leaderCount - t.ours) / 10) * (TYPE_BONUS[t.type] || 0.5)).toFixed(2), what: `${t.type} pages: you have ${t.ours}, ${t.leader} has ${t.leaderCount}. Also ahead: ${t.sitesWithMore.join(", ")}.` });
  // round-robin across kinds so feature and depth fixes are not buried under topic gaps
  const ORDER = ["build", "deepen", "feature", "build", "surface", "deepen", "format", "unlock", "widen"];
  const q = {}; for (const x of actions.sort((a, b) => b.score - a.score)) (q[x.kind] = q[x.kind] || []).push(x);
  const ranked = []; while (Object.values(q).some(l => l.length)) for (const k of ORDER) if (q[k]?.length) ranked.push(q[k].shift());
  actions.splice(0, actions.length, ...ranked);

  const stat = cdocs.reduce((o, d) => (o[d.status] = (o[d.status] || 0) + 1, o), {});
  return { generated: new Date(now).toISOString(), thresholds: T, us, sites, coverage: stat, actions: actions.slice(0, 60), topics: topics.slice(0, 120), deepen: deepen.slice(0, 60), featureGaps: featGaps, typeGaps, offer };
}

const FEAT_NAME = { faqSchema: "FAQ schema", articleSchema: "Article schema", breadcrumb: "Breadcrumbs", video: "Video on page", downloads: "Downloadable files", toc: "Table of contents", author: "Author byline", updated: "Visible updated date", tables: "Tables", emailCapture: "Email capture", calculator: "Interactive inputs", deep: "Pages over 1,500 words" };
function feat(P) {
  return {
    faqSchema: pctOf(P, p => p.schema.includes("FAQPage")), articleSchema: pctOf(P, p => p.schema.some(s => /Article|BlogPosting/.test(s))),
    breadcrumb: pctOf(P, p => p.breadcrumb), video: pctOf(P, p => p.video), downloads: pctOf(P, p => p.downloads > 0), toc: pctOf(P, p => p.toc),
    author: pctOf(P, p => p.author), updated: pctOf(P, p => !!p.updated), tables: pctOf(P, p => p.tables > 0), emailCapture: pctOf(P, p => p.emailCapture),
    calculator: pctOf(P, p => p.inputs >= 2), deep: pctOf(P, p => p.words >= 1500),
  };
}

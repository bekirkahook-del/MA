// Gap Finder crawler. Reads public competitor pages politely:
// robots.txt obeyed (incl. crawl-delay), one request per host at a time, cache on disk, no sign-ins, no forms.
// Two layers: (1) every sitemap URL (cheap, gives the whole topic map), (2) a focused sample of pages fetched for depth/features.
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { extract, parseRobots, parseSitemap } from "./lib.mjs";

const sleep = ms => new Promise(r => setTimeout(r, ms));
const h = s => crypto.createHash("sha1").update(s).digest("hex").slice(0, 16);

export class Crawler {
  constructor(cfg, cacheDir, log = () => {}) { this.cfg = cfg; this.cache = cacheDir; this.log = log; this.last = 0; this.robots = null; this.stats = { fetched: 0, cached: 0, blocked: 0, failed: 0 }; }

  async get(url, { maxAge = this.cfg.cacheDays * 864e5, raw = false } = {}) {
    const f = path.join(this.cache, h(url) + ".json");
    try { const c = JSON.parse(fs.readFileSync(f, "utf8")); if (Date.now() - c.at < maxAge) { this.stats.cached++; return c; } } catch (e) {}
    if (this.robots && !raw && !this.robots.allowed(url)) { this.stats.blocked++; return { url, status: 0, blocked: true, body: "" }; }
    const wait = Math.max(this.cfg.delayMs, (this.robots?.delay || 0) * 1000) - (Date.now() - this.last);
    if (wait > 0) await sleep(wait);
    this.last = Date.now();
    let out;
    try {
      const ac = new AbortController(), t = setTimeout(() => ac.abort(), 20000);
      const r = await fetch(url, { headers: { "user-agent": this.cfg.userAgent, accept: "text/html,application/xml;q=0.9,*/*;q=0.5" }, redirect: "follow", signal: ac.signal });
      const type = r.headers.get("content-type") || "";
      let body = /html|xml|text/.test(type) || raw ? await r.text() : "";
      clearTimeout(t);
      if (body.length > 3e6) body = body.slice(0, 3e6);
      out = { url, final: r.url, status: r.status, type, body, at: Date.now() };
      this.stats.fetched++;
      if (r.status === 429 || r.status >= 500) { this.log(`  ${r.status} on ${url}, backing off`); await sleep(10000); }
    } catch (e) { this.stats.failed++; return { url, status: -1, error: String(e.cause?.code || e.message), body: "" }; }
    fs.mkdirSync(this.cache, { recursive: true });
    fs.writeFileSync(f, JSON.stringify(out));
    return out;
  }

  async robotsFor(base) {
    const r = await this.get(new URL("/robots.txt", base).href, { raw: true });
    this.robots = parseRobots(r.status === 200 ? r.body : "", this.cfg.userAgent);
    return this.robots;
  }

  /* Walk sitemap index -> sitemaps -> URLs. */
  async sitemapUrls(base) {
    const seen = new Set(), urls = new Map();
    const queue = [...new Set([...(this.robots?.sitemaps || []), new URL("/sitemap.xml", base).href, new URL("/sitemap_index.xml", base).href])];
    let n = 0;
    while (queue.length && n < 60 && urls.size < this.cfg.maxSitemapUrls) {
      const sm = queue.shift(); if (seen.has(sm)) continue; seen.add(sm); n++;
      const r = await this.get(sm, { raw: true, maxAge: 3 * 864e5 });
      if (r.status !== 200) continue;
      const { kids, urls: us } = parseSitemap(r.body);
      for (const k of kids) if (!/image|video|attachment|author|tag|category|wp-sitemap-users|product_tag/i.test(k)) queue.push(k);
      for (const u of us) if (!urls.has(u.loc)) urls.set(u.loc, u.lastmod);
    }
    return [...urls].map(([loc, lastmod]) => ({ loc, lastmod }));
  }

  /* Home page links, used when a site has no sitemap. */
  async homeLinks(base) {
    const r = await this.get(base); if (r.status !== 200) return [];
    const host = new URL(base).host;
    const abs = [...r.body.matchAll(/href=["']([^"'#]+)["']/gi)].map(m => { try { const u = new URL(m[1], base); return u.host === host ? u.href.split("#")[0] : null; } catch (e) { return null; } }).filter(Boolean);
    return [...new Set(abs)].map(loc => ({ loc, lastmod: "" }));
  }
}

/* Pick which URLs get fetched: on-topic first, shallow paths first, newest first, spread across sections. */
export function pickSample(urls, cfg, max = cfg.maxPages) {
  const focus = new RegExp(cfg.focus, "i"), skip = new RegExp(cfg.skip, "i");
  const ok = urls.filter(u => { try { const p = new URL(u.loc).pathname; return !skip.test(p) && p.length > 1; } catch (e) { return false; } });
  const score = u => { const p = new URL(u.loc).pathname; return (focus.test(p) ? 10 : 0) - p.split("/").filter(Boolean).length + (u.lastmod ? Math.min(3, (Date.parse(u.lastmod) - Date.parse("2022-01-01")) / 3e10) : 0); };
  const ranked = ok.map(u => [score(u), u]).sort((a, b) => b[0] - a[0]).map(x => x[1]);
  const bySec = new Map(); for (const u of ranked) { const s = new URL(u.loc).pathname.split("/").filter(Boolean)[0] || "/"; if (!bySec.has(s)) bySec.set(s, []); bySec.get(s).push(u); }
  const out = [], lists = [...bySec.values()];
  while (out.length < max && lists.some(l => l.length)) for (const l of lists) { if (l.length && out.length < max) out.push(l.shift()); }
  return { sample: out, eligible: ok };
}

/* Crawl one competitor. Returns { site, sitemap:[{loc,lastmod}], pages:[facts] } */
export async function crawlSite(site, cfg, cacheRoot, log = console.error) {
  const c = new Crawler(cfg, path.join(cacheRoot, site.id), log);
  const robots = await c.robotsFor(site.url);
  let urls = await c.sitemapUrls(site.url);
  if (!urls.length) urls = await c.homeLinks(site.url);
  const allowed = urls.filter(u => robots.allowed(u.loc));
  const { sample, eligible } = pickSample(allowed, cfg, site.maxPages || cfg.maxPages);
  log(`${site.name}: ${urls.length} sitemap URLs, ${allowed.length} allowed, ${eligible.length} on-scope, fetching ${sample.length}`);
  const pages = [];
  for (const [i, u] of sample.entries()) {
    const r = await c.get(u.loc);
    if (r.status === 200 && /html/.test(r.type || "html") && r.body) { const p = extract(r.body, r.final || u.loc); p.lastmod = u.lastmod || (p.updated || "").slice(0, 10); pages.push(p); }
    if ((i + 1) % 25 === 0) log(`  ${site.id}: ${i + 1}/${sample.length} (${c.stats.fetched} new, ${c.stats.cached} cached)`);
  }
  return { site: { id: site.id, name: site.name, url: site.url }, crawled: new Date().toISOString().slice(0, 10), sitemap: eligible.map(u => ({ loc: u.loc, lastmod: u.lastmod })), sitemapTotal: urls.length, pages, stats: c.stats, robotsDelay: robots.delay };
}

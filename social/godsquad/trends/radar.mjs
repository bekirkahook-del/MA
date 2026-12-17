// PYTHIA trend radar v2: know a trend BEFORE it peaks (Bekir, Dec 17, 2026: "That knows a trend before it peaks. Scan all of social media").
//
// How it calls the peak: a trend grows like an S-curve. While growth speeds up (acceleration > 0) it is EARLY.
// When growth is still positive but slowing (acceleration < 0) it has passed the S-curve's middle: the peak is
// about as far ahead as the climb so far, so that is LAST CALL. Growth ~0 at the top = PEAK. Shrinking = FADING.
// To see that, the radar samples every source every 2 hours (GitHub Action) and also reads the daily history
// some sources give for free (Mastodon tags, Wikipedia top lists), so it can call a curve on day 1.
//
// Sources (free, no login): Google Trends US, Google News, Google autocomplete, Wikipedia top pageviews (7 days),
// Mastodon trending + watched finance tags (7-day uses), Bluesky trending topics, StockTwits trending symbols,
// Yahoo trending tickers, Hacker News, YouTube (RSS of ~75 finance channels: views/hour on new uploads),
// radar.py YouTube Shorts outliers, and the vidIQ inbox (TikTok sounds, TikTok/IG outliers, X posts) that the
// 3:17 AM PYTHIA run writes. Reddit, Threads, TikTok and IG block free reads; vidIQ covers TikTok, IG and X.
//
//   node social/godsquad/trends/radar.mjs              # sample all sources now + write RADAR.md
//   node social/godsquad/trends/radar.mjs --report     # no network: rebuild RADAR.md from saved samples + inbox
//   node social/godsquad/trends/radar.mjs --dry        # sample + score, print, write nothing
// Facts and structure only. Never copy anyone's text or footage.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

export const DIR = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.join(DIR, "..", "..", "..");
const UA = "Mozilla/5.0 (mnaprep-trendradar/2.0; +https://mnaprep.com)";
const H = 36e5;

/* ---------- relevance ---------- */
export const FIN = /financ|\bbank(ing|er|ers)?\b|wall st|\binvest(ing|or|ors|ment|ments)?\b|\bstocks?\b(?! ?(ard|ton|holm))|stock market|\bmarkets?\b|\bequity\b|hedge fund|\btrad(er|ers|ing)\b|\banalysts?\b|\bipos?\b|\bm&a\b|merger|acquisition|buyout|valuation|\bdcf\b|\blbo\b|venture capital|consult(ing|ant)|\bcareers?\b|\binterns?(hip|hips)?\b|\bsalar(y|ies)\b|\bbonus(es)?\b|\blayoffs?\b|\bhiring\b|recruit|superday|\becon(omy|omic|omics|omist)\b|\bfed\b|rate cut|interest rates?|inflation|\bearnings\b|nasdaq|s&p|\bdow\b|crypto|bitcoin|private credit|private equity|goldman|morgan stanley|jpmorgan|\bciti(group|bank)?\b(?! of)|blackstone|\bkkr\b|evercore|lazard|\bdeals?\b|\bceo\b|\bcfo\b|\bcolleges?\b|\buniversit(y|ies)\b|\bstudents?\b|\$[A-Z]{1,5}\b/i;
const CORE = /investment bank|private equity|hedge fund|\bm&a\b|merger|acquisition|\bipos?\b|buyout|wall st|superday|\b(finance|banking|ib|summer|analyst) interns?(hip|hips)?\b|\binvestment banking analyst|\b(ib|first.year|banking) analysts?\b|\bbonus(es)?\b|\bsalar(y|ies)\b|\blayoffs?\b|recruiting|valuation|\bdcf\b|\blbo\b|goldman sachs|morgan stanley|jpmorgan|evercore|lazard|blackstone|\bkkr\b|finance (major|student|career|job|jobs)|\bbankers?\b/i;
const NOT_US = /₹|rupee|\brbi\b|\bsbi\b|sensex|nifty|crore|lakh|aadhaar|\bupi\b|zerodha|\bindia(n)?\b|fssai|\bupsc\b|\bneet\b|\bjee\b|\bpakistan|[\u4e00-\u9fff\u3040-\u30ff\u0900-\u097f]/i;
/* 0 = off topic, 0.5 = finance-ish, 1 = our core audience (finance careers, deals, Wall St) */
export function fit(text) {
  const t = String(text || "");
  if (!t || NOT_US.test(t)) return 0;
  if (CORE.test(t)) return 1;
  return FIN.test(t) ? 0.5 : 0;
}

/* ---------- normalize ---------- */
const STOP = new Set("the a an and or of to in on for with at by from is are was were be as it its this that these those vs how why what who when new top best says said after over into amid will can not no".split(" "));
export function norm(s) {
  return String(s || "").toLowerCase().replace(/&amp;/g, "&").replace(/[_#]+/g, " ").replace(/[^a-z0-9&$%' ]+/g, " ").replace(/\s+/g, " ").trim();
}
export const keyOf = s => norm(s).split(" ").filter(w => w && !STOP.has(w)).slice(0, 6).join(" ");

/* ---------- parsers (pure, tested) ---------- */
const unx = s => String(s || "").replace(/<!\[CDATA\[|\]\]>/g, "").replace(/&amp;/g, "&").replace(/&#39;|&apos;/g, "'").replace(/&quot;/g, '"').replace(/&lt;/g, "<").replace(/&gt;/g, ">").trim();
export function parseRssItems(xml) {
  const out = [];
  for (const m of String(xml || "").matchAll(/<item>([\s\S]*?)<\/item>/g)) {
    const g = tag => { const r = m[1].match(new RegExp(`<${tag}[^>]*>([\\s\\S]*?)</${tag}>`)); return r ? unx(r[1]) : ""; };
    out.push({ title: g("title"), link: g("link"), pubDate: g("pubDate"), traffic: g("ht:approx_traffic"), news: g("ht:news_item_title") });
  }
  return out;
}
/* YouTube channel RSS: id, title, published, views */
export function parseYtFeed(xml) {
  return [...String(xml || "").matchAll(/<entry>([\s\S]*?)<\/entry>/g)].map(m => ({
    id: (m[1].match(/<yt:videoId>([^<]+)/) || [])[1],
    title: unx((m[1].match(/<title>([^<]*)/) || [])[1]),
    published: (m[1].match(/<published>([^<]+)/) || [])[1],
    views: +((m[1].match(/<media:statistics views="(\d+)"/) || [])[1] || 0),
  })).filter(v => v.id);
}
export const trafficNum = s => { const m = String(s || "").replace(/,/g, "").match(/(\d+)\s*([KkMm])?/); if (!m) return 0; return +m[1] * (m[2] ? (/k/i.test(m[2]) ? 1e3 : 1e6) : 1); };
export const stripSource = t => String(t || "").replace(/\s+-\s+[^-]{2,60}$/, "").trim();
const NAME_STOP = new Set("The A An And Of In On For To With At By From Is Are Was Its This That Why How What Who When New Top Best Says Said After Over Into Amid Will Can US U.S. CEO CFO IPO Inc Corp Co LLC Ltd Group Holdings Capital Partners Bank Banks Stock Stocks Market Markets Report Reports Year Week Day Today Monday Tuesday Wednesday Thursday Friday Saturday Sunday January February March April May June July August September October November December Dec Nov Jan Q1 Q2 Q3 Q4 Here Here's How Why Exclusive Update Live Analysis Opinion".split(" "));
/* Names that show up in 3+ different headlines = the story of the day. */
export function hotNames(titles, min = 3) {
  const seen = new Map();
  for (const t of titles) {
    const names = new Set();
    for (const m of stripSource(t).matchAll(/\b([A-Z][a-zA-Z&.'-]+(?:\s+[A-Z][a-zA-Z&.'-]+){0,2})\b/g)) {
      const n = m[1].split(/\s+/).filter(w => !NAME_STOP.has(w)).join(" ");
      if (n.length >= 3 && !NAME_STOP.has(n)) names.add(n);
    }
    for (const n of names) seen.set(n, (seen.get(n) || 0) + 1);
  }
  return [...seen].filter(([, c]) => c >= min).sort((a, b) => b[1] - a[1]).map(([name, count]) => ({ name, count }));
}
/* views per hour since upload, and how far above the channel's own normal (median) that is */
export function ytOutliers(videos, now = Date.now(), maxAgeH = 72, minRatio = 3) {
  const withVph = videos.map(v => ({ ...v, ageH: Math.max(1, (now - Date.parse(v.published)) / H) })).map(v => ({ ...v, vph: v.views / v.ageH }));
  const sorted = withVph.map(v => v.vph).sort((a, b) => a - b), med = sorted[Math.floor(sorted.length / 2)] || 0;
  return withVph.filter(v => v.ageH <= maxAgeH && med > 0 && v.vph / med >= minRatio).map(v => ({ ...v, ratio: +(v.vph / med).toFixed(1) }));
}

/* ---------- collectors (network) ---------- */
export const NEWS_Q = ["investment banking", "private equity", "IPO", "merger acquisition", "Wall Street bonus", "Wall Street layoffs", "finance internship", "hedge fund", "Goldman Sachs", "JPMorgan"];
export const SUGGEST_SEEDS = ["investment banking", "ib interview", "finance internship", "private equity", "wall street", "superday", "finance major", "ipo"];
export const MASTO_TAGS = ["finance", "investing", "stocks", "wallstreet", "ipo", "privateequity", "economy", "layoffs", "jobs", "banking", "careers", "internship"];
const sleep = ms => new Promise(r => setTimeout(r, ms));
async function get(url, ms = 15000) {
  const c = new AbortController(), t = setTimeout(() => c.abort(), ms);
  try { const r = await fetch(url, { headers: { "User-Agent": UA }, signal: c.signal }); if (!r.ok) throw new Error(`${r.status}`); return await r.text(); }
  finally { clearTimeout(t); }
}
const getJson = async (u, ms) => JSON.parse(await get(u, ms));
const ymd = (d, sep = "/") => [d.getUTCFullYear(), String(d.getUTCMonth() + 1).padStart(2, "0"), String(d.getUTCDate()).padStart(2, "0")].join(sep);

export async function collect(log = () => {}, now = new Date()) {
  const sig = [], errs = [], ok = [];
  const src = async (name, fn) => { try { await fn(); ok.push(name); } catch (e) { errs.push(`${name}: ${e.message}`); log(`skip ${name}: ${e.message}`); } };
  await Promise.all([
    src("google-trends", async () => {
      for (const it of parseRssItems(await get("https://trends.google.com/trending/rss?geo=US")))
        sig.push({ source: "google-trends", topic: it.title, raw: trafficNum(it.traffic) || 100, url: "https://trends.google.com/trending?geo=US", note: it.news });
    }),
    src("google-news", async () => {
      const all = [];
      for (const q of NEWS_Q) {   // one at a time: Google News answers 429 to bursts
        const items = parseRssItems(await get(`https://news.google.com/rss/search?q=${encodeURIComponent(q)}+when:1d&hl=en-US&gl=US&ceid=US:en`));
        all.push(...items.map(i => i.title));
        sig.push({ source: "news-volume", topic: q, raw: items.length, url: `https://news.google.com/search?q=${encodeURIComponent(q)}`, fitHint: 1 });
        await sleep(1200);
      }
      for (const h of hotNames([...new Set(all)]).slice(0, 15)) {
        const ex = all.find(t => t.includes(h.name)) || "";
        sig.push({ source: "news-name", topic: h.name, raw: h.count, url: `https://news.google.com/search?q=${encodeURIComponent(h.name)}`, note: stripSource(ex), fitHint: fit(ex) });
      }
    }),
    src("autocomplete", async () => {
      await Promise.all(SUGGEST_SEEDS.map(async s => {
        const j = await getJson(`https://suggestqueries.google.com/complete/search?client=firefox&q=${encodeURIComponent(s)}`);
        (j[1] || []).filter(q => norm(q) !== norm(s)).forEach((q, i) => sig.push({ source: "autocomplete", topic: q, raw: 10 - i, url: `https://www.google.com/search?q=${encodeURIComponent(q)}` }));
      }));
    }),
    src("wikipedia", async () => {   // 7 daily top-1000 lists -> a built-in daily series per finance article
      const days = [7, 6, 5, 4, 3, 2, 1].map(n => new Date(now - n * 864e5)), lists = [];
      for (const d of days) { lists.push(await getJson(`https://wikimedia.org/api/rest_v1/metrics/pageviews/top/en.wikipedia/all-access/${ymd(d)}`).catch(() => null)); await sleep(400); }
      const byArt = new Map();
      lists.forEach((l, i) => (l?.items?.[0]?.articles || []).forEach(a => {
        const title = a.article.replace(/_/g, " "); if (/^(Main Page|Special:|Wikipedia:|Portal:|File:|Help:)/.test(title) || !fit(title)) return;
        if (!byArt.has(title)) byArt.set(title, Array(lists.length).fill(0)); byArt.get(title)[i] = a.views;
      }));
      for (const [title, series] of byArt) sig.push({ source: "wikipedia", topic: title, raw: series.at(-1), series, url: `https://en.wikipedia.org/wiki/${encodeURIComponent(title.replace(/ /g, "_"))}` });
    }),
    src("mastodon", async () => {
      const trend = await getJson("https://mastodon.social/api/v1/trends/tags?limit=20");
      const watched = [];
      for (const t of MASTO_TAGS) { watched.push(await getJson(`https://mastodon.social/api/v1/tags/${t}`).catch(() => null)); await sleep(150); }
      for (const t of [...trend, ...watched.filter(Boolean)]) {
        const series = (t.history || []).map(h => +h.uses).reverse();   // API gives newest first
        const topic = `#${t.name}`; if (!fit(t.name.replace(/([a-z])([A-Z])/g, "$1 $2")) && !MASTO_TAGS.includes(t.name)) continue;
        sig.push({ source: "mastodon", topic, raw: series.at(-1) || 0, series, url: t.url, fitHint: MASTO_TAGS.includes(t.name) ? 0.5 : undefined });
      }
    }),
    src("bluesky", async () => {
      const j = await getJson("https://public.api.bsky.app/xrpc/app.bsky.unspecced.getTrendingTopics");
      const tps = j.topics || [];
      tps.forEach((t, i) => sig.push({ source: "bluesky", topic: t.displayName || t.topic, raw: (tps.length - i) * 10, note: t.description, url: `https://bsky.app${t.link || ""}` }));
    }),
    src("stocktwits", async () => {
      const j = await getJson("https://api.stocktwits.com/api/2/trending/symbols.json");
      (j.symbols || []).slice(0, 20).forEach((s, i) => sig.push({ source: "stocktwits", topic: `$${s.symbol}`, raw: 20 - i, note: s.title, url: `https://stocktwits.com/symbol/${s.symbol}`, fitHint: 0.5 }));
    }),
    src("yahoo-trending", async () => {
      const j = await getJson("https://query1.finance.yahoo.com/v1/finance/trending/US?count=15");
      (j?.finance?.result?.[0]?.quotes || []).forEach((q, i) => sig.push({ source: "ticker", topic: `$${q.symbol}`, raw: 15 - i, url: `https://finance.yahoo.com/quote/${q.symbol}`, fitHint: 0.5 }));
    }),
    src("hackernews", async () => {
      const since = Math.floor((now - 864e5) / 1000);
      const j = await getJson(`https://hn.algolia.com/api/v1/search?tags=story&numericFilters=created_at_i>${since},points>40&hitsPerPage=60`);
      for (const h of j.hits || []) if (fit(h.title)) sig.push({ source: "hackernews", topic: h.title, raw: h.points, url: `https://news.ycombinator.com/item?id=${h.objectID}` });
    }),
    src("youtube", async () => {   // ~75 finance channels: new uploads running 3x+ the channel's normal views/hour
      const acc = JSON.parse(fs.readFileSync(path.join(ROOT, "social", "scout-accounts.json"), "utf8"));
      const ids = [...new Set([...(acc.youtube || []), ...(acc.radar_pool || [])].map(c => c.id).filter(Boolean))];
      for (let i = 0; i < ids.length; i += 10) {
        await Promise.all(ids.slice(i, i + 10).map(async id => {
          const vids = parseYtFeed(await get(`https://www.youtube.com/feeds/videos.xml?channel_id=${id}`).catch(() => ""));
          for (const v of ytOutliers(vids, +now)) sig.push({ source: "youtube", topic: v.title, raw: Math.round(v.vph), note: `${v.ratio}x this channel's normal views/hour, ${Math.round(v.ageH)} h old`, url: `https://youtube.com/watch?v=${v.id}` });
        }));
      }
    }),
  ]);
  return { signals: sig, errors: errs, ok };
}

/* YouTube Shorts outliers from social/studio/radar.py scan (if it ran in the last 2 days). */
export function radarPy(today, root = ROOT) {
  const d = path.join(root, "social", "radar");
  const files = fs.existsSync(d) ? fs.readdirSync(d).filter(f => /^\d{4}-\d{2}-\d{2}\.json$/.test(f)).sort() : [];
  const f = files.at(-1); if (!f || (Date.parse(today) - Date.parse(f.slice(0, 10))) / 864e5 > 2) return [];
  const j = JSON.parse(fs.readFileSync(path.join(d, f), "utf8"));
  return (j.top || []).slice(0, 15).map(v => ({ source: "yt-shorts", topic: v.title, raw: Math.round(v.score || 0), url: `https://youtube.com/shorts/${v.id}` }));
}
/* vidIQ signals (TikTok, Instagram, X) written by the 3:17 AM run: inbox/<date>.json [{source, topic, score|raw, url}] */
export function inbox(today, dir = DIR) {
  try {
    const j = JSON.parse(fs.readFileSync(path.join(dir, "inbox", `${today}.json`), "utf8"));
    return (Array.isArray(j) ? j : []).map(s => ({ ...s, raw: +(s.raw ?? s.score) })).filter(s => s && s.topic && Number.isFinite(s.raw)).map(s => ({ ...s, source: s.source || "vidiq" }));
  } catch { return []; }
}

/* ---------- scoring (pure, tested) ---------- */
/* How much one source counts. Social video sources and search trends lead; autocomplete barely moves. Unknown (vidIQ) = 1.3. */
export const SOURCE_W = { "google-trends": 1.5, "news-name": 1.2, "news-volume": 1, autocomplete: 0.4, ticker: 0.5, stocktwits: 0.6, wikipedia: 1.2, mastodon: 0.8, bluesky: 1, hackernews: 0.7, youtube: 1.4, "yt-shorts": 1.3 };
export const EVERGREEN = new Set([...NEWS_Q, ...SUGGEST_SEEDS, ...MASTO_TAGS.map(t => "#" + t)].map(keyOf));
/* log scale, so growth = % change and big and small sources mix fairly */
export const val = (raw, source) => Math.log10(1 + Math.max(0, +raw || 0)) * (SOURCE_W[source] ?? 1.3);

/* one sample -> { key: {label, value, fit, sources, urls, notes, series} } */
export function topicsOf(signals) {
  const topics = {};
  for (const s of signals) {
    const f = s.fitHint ?? (fit(s.topic) || (fit(s.note) === 1 ? 0.5 : 0)); if (!f) continue;   // blurb-only match counts (as near) only when the blurb is core finance
    const k = keyOf(s.topic); if (!k) continue;
    const t = topics[k] ||= { key: k, label: s.topic, fit: 0, value: 0, sources: [], urls: [], notes: [], series: null };
    t.value += val(s.raw, s.source); t.fit = Math.max(t.fit, f);
    if (!t.sources.includes(s.source)) t.sources.push(s.source);
    if (s.url && t.urls.length < 3 && !t.urls.includes(s.url)) t.urls.push(s.url);
    if (s.note && t.notes.length < 2) t.notes.push(s.note);
    if (s.series?.length >= 3 && (!t.series || Math.max(...s.series) > Math.max(...t.series))) t.series = s.series.map(x => +x || 0);
  }
  for (const t of Object.values(topics)) t.value = +(t.value * (1 + 0.3 * (t.sources.length - 1))).toFixed(3);   // 2+ places = stronger
  return topics;
}
const slope = pts => {   // least squares, value per hour
  const n = pts.length, mx = pts.reduce((a, p) => a + p.t, 0) / n, my = pts.reduce((a, p) => a + p.v, 0) / n;
  const num = pts.reduce((a, p) => a + (p.t - mx) * (p.v - my), 0), den = pts.reduce((a, p) => a + (p.t - mx) ** 2, 0);
  return den ? num / den : 0;
};
export const EPS = Math.log10(1.15) / 24;   // values are log10, so this slope = +15% a day
export const pctDay = g => Math.round((10 ** (g * 24) - 1) * 100);
/* Where is this topic on its S-curve? pts = [{t: hours, v: value}] oldest first. */
export function curve(pts, { evergreen = false } = {}) {
  pts = pts.filter(p => Number.isFinite(p.v)).sort((a, b) => a.t - b.t);
  const last = pts.at(-1)?.v ?? 0, peak = Math.max(0, ...pts.map(p => p.v));
  if (pts.length < 2 || pts.at(-1).t - pts[0].t < 1) return { stage: evergreen ? "BASELINE" : "NEW", growth: 0, accel: 0, peakInH: null };
  const span = pts.at(-1).t - pts[0].t, eps = EPS;   // under ~15%/day real growth counts as flat
  if (pts.length === 2) { const g = slope(pts); return { stage: g > eps ? (evergreen ? "SPIKE" : "RISING") : g < -eps ? "FADING" : evergreen ? "BASELINE" : "FLAT", growth: +g.toFixed(4), accel: 0, peakInH: null }; }
  const n = pts.length, lateN = Math.max(2, Math.floor(n / 3)), late = pts.slice(-lateN), early = pts.slice(0, Math.max(2, n - lateN));   // latest slope vs the one before it
  const g1 = slope(early), g2 = slope(late), half = Math.max(1, (late.at(-1).t + late[0].t) / 2 - (early.at(-1).t + early[0].t) / 2), accel = (g2 - g1) / half;
  let stage;
  if (g2 > eps && accel >= 0) stage = "EARLY";                       // growth speeding up: before the S-curve's middle
  else if (g2 > eps && accel < 0) stage = "LAST CALL";               // still growing, but slowing: past the middle
  else if (g2 < -eps) stage = last < peak * 0.85 ? "FADING" : "PEAK";
  else stage = last >= peak * 0.9 && g1 > eps ? "PEAK" : "FLAT";
  if (evergreen && !(["EARLY", "LAST CALL"].includes(stage) && g2 > eps * 3)) stage = "BASELINE";   // our own search words only count on a real spike
  else if (evergreen) stage = "SPIKE";
  const peakInH = stage === "LAST CALL" ? Math.round(Math.min(g2 / -accel, span * 2)) : stage === "EARLY" ? null : 0;
  return { stage, growth: +g2.toFixed(4), accel: +accel.toFixed(5), peakInH };
}
export const W = { EARLY: 1.5, SPIKE: 1.3, RISING: 1.2, NEW: 1, "LAST CALL": 1.1, FLAT: 0.3, PEAK: 0.2, FADING: 0, BASELINE: 0 };
export const ACT = { EARLY: "ride now", SPIKE: "ride now", RISING: "ride now", NEW: "watch / ride", "LAST CALL": "today or never", FLAT: "skip", PEAK: "too late", FADING: "never", BASELINE: "skip" };

/* samples = [{ts, signals}], oldest first. Uses the longer of: our own 2-hourly samples, or the source's daily series. */
export function analyze(samples) {
  if (!samples.length) return [];
  const t0 = Date.parse(samples[0].ts), per = samples.map(s => ({ t: (Date.parse(s.ts) - t0) / H, topics: topicsOf(s.signals) }));
  const now = per.at(-1);
  return Object.values(now.topics).map(t => {
    const own = per.map(p => ({ t: p.t, v: p.topics[t.key]?.value ?? 0 })).filter((p, i, a) => p.v > 0 || a.slice(0, i).some(q => q.v > 0));
    const daily = t.series ? t.series.map((v, i, a) => ({ t: (i - a.length + 1) * 24, v: Math.log10(1 + v) })) : null;
    const evergreen = EVERGREEN.has(t.key);
    const pick = daily && (!own.length || daily.at(-1).t - daily[0].t > own.at(-1).t - own[0].t) ? { pts: daily, basis: "daily history" } : { pts: own, basis: own.length > 1 ? `${own.length} samples` : "1 sample" };
    const c = curve(pick.pts, { evergreen });
    const priority = Math.round(100 * t.value * t.fit * W[c.stage] * (1 + Math.max(0, c.growth) * 24));
    return { ...t, ...c, basis: pick.basis, act: ACT[c.stage], priority };
  }).sort((a, b) => b.priority - a.priority);
}

export function render(date, ranked, { errors = [], ok = [], samples = 1, counts = {} } = {}) {
  const pk = t => t.stage === "LAST CALL" ? `peak in ~${t.peakInH} h` : t.act;
  const row = t => `| ${t.stage} | ${t.label.replace(/\|/g, "/").slice(0, 70)} | ${pctDay(t.growth) >= 0 ? "+" : ""}${pctDay(t.growth)}%/day | ${pk(t)} | ${t.fit === 1 ? "core" : "near"} | ${t.sources.join(", ")} | ${t.basis} | ${t.urls[0] || ""} |`;
  const core = ranked.filter(t => t.fit === 1);
  const ride = core.filter(t => ["EARLY", "SPIKE", "RISING", "NEW"].includes(t.stage)).slice(0, 3);
  const last = core.filter(t => t.stage === "LAST CALL").slice(0, 3);
  const line = (t, i) => `${i + 1}. **${t.label}** (${t.stage}, ${t.sources.join(" + ")}, ${t.basis})${t.notes[0] ? ` - "${t.notes[0].slice(0, 110)}"` : ""} ${t.urls[0] || ""}`;
  return [
    `# Trend Radar ${date}`, "",
    "Calls each topic's spot on its S-curve. EARLY = growth speeding up, ride now. LAST CALL = still growing but slowing, the peak is close: make it today or skip. PEAK/FADING = too late.",
    "Growth = how fast the topic's buzz grows per day (+15%/day or more counts as growing). Built from 2-hourly samples + daily history where a source gives it.",
    "The radar says what's hot, never what's true: every number in a video still needs its own source URL in brief.md.",
    samples < 3 ? `Samples so far: ${samples}. Topics without daily history read NEW until there are 3+ samples (6 h).` : `Samples: ${samples}.`, "",
    "## ZEUS: ride now (core audience, before the peak)", ...(ride.length ? ride.map(line) : ["None yet."]), "",
    "## ZEUS: last call (peak is close)", ...(last.length ? last.map(line) : ["None."]), "",
    "## Board", "| Stage | Topic | Growth | Call | Fit | Sources | Based on | Source URL |", "|---|---|---|---|---|---|---|---|",
    ...(() => { const per = {}; return ranked.filter(t => W[t.stage] > 0.25 && (per[t.sources[0]] = (per[t.sources[0]] || 0) + 1) <= 5).slice(0, 18); })().map(row), "",   // max 5 per source so one feed can't fill the board
    "## Too late (peaked or fading: do not chase)", ...ranked.filter(t => ["PEAK", "FADING"].includes(t.stage)).slice(0, 6).map(t => `- ${t.label} (${t.stage}, ${t.sources.join(", ")})`), "",
    `Sources that answered: ${ok.join(", ") || "none"}. Signals: ${Object.entries(counts).map(([k, v]) => `${k} ${v}`).join(", ")}.`,
    errors.length ? `Skipped: ${errors.join("; ")}` : "", "",
  ].join("\n");
}

/* ---------- run ---------- */
export const etDate = (d = new Date()) => new Intl.DateTimeFormat("en-CA", { timeZone: "America/New_York" }).format(d);
const SAMPLES = dir => path.join(dir, "samples");
export function loadSamples(dir = DIR, keepDays = 7, now = Date.now()) {
  const d = SAMPLES(dir); if (!fs.existsSync(d)) return [];
  return fs.readdirSync(d).filter(f => f.endsWith(".json")).sort()
    .map(f => { try { return JSON.parse(fs.readFileSync(path.join(d, f), "utf8")); } catch { return null; } })
    .filter(s => s && now - Date.parse(s.ts) <= keepDays * 864e5);
}
export function prune(dir = DIR, keepDays = 7, now = Date.now()) {
  const d = SAMPLES(dir); if (!fs.existsSync(d)) return 0; let n = 0;
  for (const f of fs.readdirSync(d)) { const ts = Date.parse(f.replace(/\.json$/, "").replace(/_/g, ":")); if (ts && now - ts > keepDays * 864e5) { fs.unlinkSync(path.join(d, f)); n++; } }
  return n;
}
export async function run({ report = false, dry = false, now = new Date(), dir = DIR, log = m => console.error(m) } = {}) {
  const today = etDate(now);
  let fresh = null, errors = [], ok = [];
  if (!report) { const c = await collect(log, now); fresh = { ts: now.toISOString(), signals: c.signals, ok: c.ok }; errors = c.errors; ok = c.ok; }
  const samples = loadSamples(dir, 7, +now); if (fresh) samples.push(fresh);
  if (!samples.length) return { date: today, samples: 0, note: "no samples yet" };
  const extra = [...radarPy(today), ...inbox(today, dir)];
  const last = samples.at(-1); if (!fresh) ok = last.ok || [];
  const withExtra = [...samples.slice(0, -1), { ...last, signals: [...last.signals, ...extra] }];
  const counts = {}; for (const s of withExtra.at(-1).signals) counts[s.source] = (counts[s.source] || 0) + 1;
  const ranked = analyze(withExtra);
  const md = render(today, ranked, { errors, ok, samples: samples.length, counts });
  if (!dry) {
    fs.mkdirSync(SAMPLES(dir), { recursive: true }); fs.mkdirSync(path.join(dir, "inbox"), { recursive: true });
    if (fresh) fs.writeFileSync(path.join(SAMPLES(dir), `${fresh.ts.slice(0, 16).replace(/:/g, "_")}.json`), JSON.stringify(fresh));
    prune(dir, 7, +now);
    fs.writeFileSync(path.join(dir, "RADAR.md"), md);
  }
  return { date: today, samples: samples.length, counts, errors, top: ranked.filter(t => t.fit === 1).slice(0, 6).map(t => `${t.stage} | ${t.label} | ${t.basis} | p${t.priority}`), md: dry ? md : undefined };
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) {
  const a = process.argv.slice(2);
  run({ report: a.includes("--report"), dry: a.includes("--dry") })
    .then(r => { if (r.md) console.log(r.md); delete r.md; console.log(JSON.stringify(r, null, 2)); })
    .catch(e => { console.error(e.message); process.exit(1); });
}

// Trend Radar: catch trends while they are still climbing, before they peak (Bekir, Dec 17, 2026).
// Free sources (node fetch) + an inbox for signals a Claude run pulls from vidIQ (TikTok sounds, X posts, outliers).
// Each topic gets a daily score. Velocity (today vs the last 3 days) decides the stage: NEW, RISING, PEAKING, FADING.
// ZEUS reads social/godsquad/trends/RADAR.md before writing the day's 2 videos.
//
//   node social/godsquad/trends/radar.mjs              # collect + score + write RADAR.md
//   node social/godsquad/trends/radar.mjs --offline    # re-score from saved history + inbox, no network
//   node social/godsquad/trends/radar.mjs --dry        # collect + score, print, write nothing
//
// Inbox (written by the scheduled Claude run before this script): social/godsquad/trends/inbox/<date>.json
//   [{ "source": "tiktok-sound" | "x" | "yt-outlier" | "ig-outlier" | any, "topic": "text", "score": number, "url": "..." }]
// Facts and structure only. Never copy anyone's text or footage.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

export const DIR = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.join(DIR, "..", "..", "..");
const UA = "Mozilla/5.0 (mnaprep-trendradar/1.0)";

/* ---------- relevance ---------- */
export const FIN = /financ|bank|wall st|invest|stock|market|equity|hedge|trad(er|ing)|analyst|\bipos?\b|\bm&a\b|merger|acqui|buyout|valuation|dcf|lbo|venture|consult|career|intern|salary|bonus|\blayoffs?\b|hiring|recruit|superday|econ|fed\b|rate cut|interest rate|inflation|earnings|nasdaq|s&p|dow\b|crypto|bitcoin|private credit|private equity|goldman|morgan|jpmorgan|\bciti|blackstone|\bkkr\b|evercore|lazard|\bdeals?\b|\bceo\b|\bcfo\b|college|university|students?\b/i;
const CORE = /investment bank|private equity|hedge fund|\bm&a\b|merger|acquisition|\bipos?\b|buyout|wall st|superday|\binterns?(hip)?s?\b|analyst|\bbonus|salar(y|ies)|\blayoffs?\b|recruit|valuation|\bdcf\b|\blbo\b|goldman|morgan stanley|jpmorgan|evercore|lazard|blackstone|\bkkr\b/i;
const NOT_US = /₹|rupee|\brbi\b|\bsbi\b|sensex|nifty|crore|lakh|aadhaar|\bupi\b|zerodha/i;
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
  return String(s || "").toLowerCase().replace(/&amp;/g, "&").replace(/[^a-z0-9&$%' ]+/g, " ").replace(/\s+/g, " ").trim();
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
export const trafficNum = s => { const m = String(s || "").replace(/,/g, "").match(/(\d+)\s*([KkMm])?/); if (!m) return 0; return +m[1] * (m[2] ? (/k/i.test(m[2]) ? 1e3 : 1e6) : 1); };
/* Google News titles end with " - Source". Drop the source. */
export const stripSource = t => String(t || "").replace(/\s+-\s+[^-]{2,60}$/, "").trim();
/* Names that show up in 3+ different headlines = the story of the day (e.g. a company or bank). */
const NAME_STOP = new Set("The A An And Of In On For To With At By From Is Are Was Its This That Why How What Who When New Top Best Says Said After Over Into Amid Will Can US U.S. CEO CFO IPO Inc Corp Co LLC Ltd Group Holdings Capital Partners Bank Banks Stock Stocks Market Markets Report Reports Year Week Day Today Monday Tuesday Wednesday Thursday Friday Saturday Sunday January February March April May June July August September October November December Dec Nov Jan Q1 Q2 Q3 Q4 Here Here's How Why Exclusive Update Live Analysis Opinion".split(" "));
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

/* ---------- collectors (network) ---------- */
const NEWS_Q = ["investment banking", "private equity", "IPO", "merger acquisition", "Wall Street bonus", "Wall Street layoffs", "finance internship", "hedge fund", "Goldman Sachs", "JPMorgan"];
const SUGGEST_SEEDS = ["investment banking", "ib interview", "finance internship", "private equity", "wall street", "superday", "finance major", "ipo"];
async function get(url, ms = 15000) {
  const c = new AbortController(), t = setTimeout(() => c.abort(), ms);
  try { const r = await fetch(url, { headers: { "User-Agent": UA }, signal: c.signal }); if (!r.ok) throw new Error(`${r.status} ${url}`); return await r.text(); }
  finally { clearTimeout(t); }
}
export async function collect(log = () => {}) {
  const sig = [], errs = [];
  const tryIt = async (name, fn) => { try { await fn(); } catch (e) { errs.push(`${name}: ${e.message}`); log(`skip ${name}: ${e.message}`); } };

  await tryIt("google-trends", async () => {
    for (const it of parseRssItems(await get("https://trends.google.com/trending/rss?geo=US"))) {
      const text = `${it.title} ${it.news}`;
      if (fit(text)) sig.push({ source: "google-trends", topic: it.title, score: trafficNum(it.traffic) || 100, url: "https://trends.google.com/trending?geo=US", note: it.news });
    }
  });
  await tryIt("google-news", async () => {
    const all = [];
    await Promise.all(NEWS_Q.map(async q => {
      const items = parseRssItems(await get(`https://news.google.com/rss/search?q=${encodeURIComponent(q)}+when:1d&hl=en-US&gl=US&ceid=US:en`));
      all.push(...items.map(i => i.title));
      sig.push({ source: "news-volume", topic: q, score: items.length, url: `https://news.google.com/search?q=${encodeURIComponent(q)}` });
    }));
    for (const h of hotNames([...new Set(all)]).slice(0, 15)) {
      const example = all.find(t => t.includes(h.name)) || "";
      sig.push({ source: "news-name", topic: h.name, score: h.count, url: `https://news.google.com/search?q=${encodeURIComponent(h.name)}`, note: stripSource(example), fitHint: fit(example) });
    }
  });
  await tryIt("autocomplete", async () => {
    await Promise.all(SUGGEST_SEEDS.map(async s => {
      const j = JSON.parse(await get(`https://suggestqueries.google.com/complete/search?client=firefox&q=${encodeURIComponent(s)}`));
      (j[1] || []).filter(q => norm(q) !== norm(s)).forEach((q, i) => sig.push({ source: "autocomplete", topic: q, score: 10 - i, url: `https://www.google.com/search?q=${encodeURIComponent(q)}` }));
    }));
  });
  await tryIt("yahoo-trending", async () => {
    const j = JSON.parse(await get("https://query1.finance.yahoo.com/v1/finance/trending/US?count=15"));
    (j?.finance?.result?.[0]?.quotes || []).forEach((q, i) => sig.push({ source: "ticker", topic: `$${q.symbol}`, score: 15 - i, url: `https://finance.yahoo.com/quote/${q.symbol}`, fitHint: 0.5 }));
  });
  return { signals: sig, errors: errs };
}

/* YouTube outliers from social/studio/radar.py scan (if it ran in the last 2 days). */
export function radarPy(today, root = ROOT) {
  const d = path.join(root, "social", "radar");
  const files = fs.existsSync(d) ? fs.readdirSync(d).filter(f => /^\d{4}-\d{2}-\d{2}\.json$/.test(f)).sort() : [];
  const f = files.at(-1); if (!f || (Date.parse(today) - Date.parse(f.slice(0, 10))) / 864e5 > 2) return [];
  const j = JSON.parse(fs.readFileSync(path.join(d, f), "utf8"));
  return (j.top || []).slice(0, 15).map(v => ({ source: "yt-outlier", topic: v.title, score: Math.round(v.score || 0), url: `https://youtube.com/shorts/${v.id}` }));
}
export function inbox(today, dir = DIR) {
  const p = path.join(dir, "inbox", `${today}.json`);
  try { const j = JSON.parse(fs.readFileSync(p, "utf8")); return (Array.isArray(j) ? j : []).filter(s => s && s.topic && Number.isFinite(+s.score)).map(s => ({ ...s, score: +s.score, source: s.source || "inbox" })); }
  catch { return []; }
}

/* ---------- scoring (pure, tested) ---------- */
/* Our own search words are always "in the news". They only count when they spike (RISING), never as NEW. */
/* How much a source counts. Search trends and many headlines beat autocomplete, which barely moves day to day. Inbox sources (vidIQ) = 1.3. */
export const SOURCE_W = { "google-trends": 1.5, "news-name": 1.2, "news-volume": 1, "autocomplete": 0.5, "ticker": 0.6, "yt-outlier": 1.3 };
export const EVERGREEN = new Set([...NEWS_Q, ...SUGGEST_SEEDS].map(keyOf));
/* Each source is scored on its own scale, so normalize to 0-100 inside a source before mixing. */
export function snapshot(signals, date) {
  const max = {}; for (const s of signals) max[s.source] = Math.max(max[s.source] || 0, s.score);
  const topics = {};
  for (const s of signals) {
    const f = s.fitHint ?? (fit(s.topic) || (fit(s.note) === 1 ? 0.5 : 0)); if (!f) continue;   // blurb-only match counts (as near) only when the blurb is core finance
    const k = keyOf(s.topic); if (!k) continue;
    const n = max[s.source] ? (s.score / max[s.source]) * 100 * (SOURCE_W[s.source] ?? 1.3) : 0;
    const t = topics[k] ||= { key: k, label: s.topic, fit: 0, score: 0, sources: [], urls: [], notes: [] };
    t.score += n; t.fit = Math.max(t.fit, f);
    if (!t.sources.includes(s.source)) t.sources.push(s.source);
    if (s.url && t.urls.length < 3 && !t.urls.includes(s.url)) t.urls.push(s.url);
    if (s.note && t.notes.length < 2) t.notes.push(s.note);
  }
  for (const t of Object.values(topics)) t.score = Math.round(t.score * (1 + 0.5 * (t.sources.length - 1)));   // seen in 2+ places = stronger
  return { date, topics };
}
/* history = [{date, topics:{key:{score}}}], oldest first, today's snapshot not included */
export function stage(key, today, history) {
  const past = history.map(h => h.topics[key]?.score || 0);
  const last3 = past.slice(-3), avg3 = last3.length ? last3.reduce((a, b) => a + b, 0) / last3.length : 0;
  const daysSeen = past.filter(x => x > 0).length, peak = Math.max(0, ...past);
  if (!daysSeen) return EVERGREEN.has(key) ? { stage: "BASELINE", velocity: 1, daysSeen: 0 } : { stage: "NEW", velocity: today > 0 ? 3 : 0, daysSeen: 0 };
  if (EVERGREEN.has(key) && !(today >= Math.max(avg3, 1) * 1.5)) return { stage: "BASELINE", velocity: +(today / Math.max(avg3, 1)).toFixed(2), daysSeen };
  const velocity = +(today / Math.max(avg3, 1)).toFixed(2);
  if (today >= peak * 1.2 && velocity >= 1.5) return { stage: "RISING", velocity, daysSeen };
  if (today < peak * 0.6) return { stage: "FADING", velocity, daysSeen };
  return { stage: daysSeen >= 3 ? "PEAKING" : "RISING", velocity, daysSeen };
}
const W = { NEW: 1.0, RISING: 1.2, PEAKING: 0.5, FADING: 0.1, BASELINE: 0 };
export function rank(snap, history) {
  return Object.values(snap.topics).map(t => {
    const s = stage(t.key, t.score, history);
    const priority = Math.round(t.score * t.fit * W[s.stage] * Math.min(s.velocity, 4));
    return { ...t, ...s, priority, useBy: s.stage === "NEW" || s.stage === "RISING" ? "48h" : s.stage === "PEAKING" ? "today" : "skip" };
  }).sort((a, b) => b.priority - a.priority);
}
export function render(date, ranked, errors = [], counts = {}, days = 1) {
  const row = t => `| ${t.stage} | ${t.label.replace(/\|/g, "/").slice(0, 70)} | ${t.velocity}x | ${t.score} | ${t.fit === 1 ? "core" : "near"} | ${t.sources.join(", ")} | ${t.useBy} | ${t.urls[0] || ""} |`;
  const live = ranked.filter(t => t.useBy !== "skip"), top = live.slice(0, 12);
  const picks = live.filter(t => t.fit === 1).slice(0, 3);
  return [
    `# Trend Radar ${date}`, "",
    "Catch it while it climbs. NEW/RISING = make it within 48 h. PEAKING = today or skip. FADING = never.",
    "Score = that topic's size inside each source (0-100), summed, x1.5 per extra source. Velocity = today vs the last 3 days.",
    "Every number in a video still needs its own source URL in brief.md. The radar says what's hot, not what's true.",
    days < 3 ? `History: ${days - 1} day(s) so far. Until day 3 most topics read NEW; trust RISING more once history builds.` : `History: ${days - 1} days.`, "",
    "## ZEUS: top picks for today (core audience, still climbing)",
    ...(picks.length ? picks.map((t, i) => `${i + 1}. **${t.label}** (${t.stage}, ${t.velocity}x, ${t.sources.join(" + ")})${t.notes[0] ? ` - "${t.notes[0].slice(0, 110)}"` : ""}`) : ["None today. Use LESSONS.md winners."]), "",
    "## Live board",
    "| Stage | Topic | Velocity | Score | Fit | Sources | Use by | Source URL |", "|---|---|---|---|---|---|---|---|",
    ...top.map(row), "",
    "## Fading (do not chase)",
    ...ranked.filter(t => t.stage === "FADING").slice(0, 5).map(t => `- ${t.label} (${t.velocity}x)`), "",
    `Signals: ${Object.entries(counts).map(([k, v]) => `${k} ${v}`).join(", ") || "none"}.`,
    errors.length ? `Skipped sources: ${errors.join("; ")}` : "All sources answered.", "",
  ].join("\n");
}

/* ---------- run ---------- */
export const etDate = (d = new Date()) => new Intl.DateTimeFormat("en-CA", { timeZone: "America/New_York" }).format(d);
export function loadHistory(dir = DIR, before, keep = 14) {
  if (!fs.existsSync(dir)) return [];
  return fs.readdirSync(dir).filter(f => /^\d{4}-\d{2}-\d{2}\.json$/.test(f) && f.slice(0, 10) < before).sort().slice(-keep)
    .map(f => { try { return JSON.parse(fs.readFileSync(path.join(dir, f), "utf8")); } catch { return null; } }).filter(Boolean);
}
export async function run({ offline = false, dry = false, today = etDate(), dir = DIR, log = m => console.error(m) } = {}) {
  let signals = [], errors = [];
  const saved = path.join(dir, `${today}.signals.json`);
  if (offline) { try { signals = JSON.parse(fs.readFileSync(saved, "utf8")); } catch { signals = []; } }
  else ({ signals, errors } = await collect(log));
  const all = [...signals, ...radarPy(today), ...inbox(today, dir)];   // saved file holds network signals only
  const counts = {}; for (const s of all) counts[s.source] = (counts[s.source] || 0) + 1;
  const snap = snapshot(all, today), ranked = rank(snap, loadHistory(dir, today));
  const md = render(today, ranked, errors, counts, loadHistory(dir, today).length + 1);
  if (!dry) {
    fs.mkdirSync(path.join(dir, "inbox"), { recursive: true });
    if (!offline) fs.writeFileSync(saved, JSON.stringify(signals, null, 1));
    const slim = { date: today, topics: Object.fromEntries(Object.entries(snap.topics).map(([k, t]) => [k, { score: t.score, fit: t.fit, label: t.label }])) };
    fs.writeFileSync(path.join(dir, `${today}.json`), JSON.stringify(slim, null, 1));
    fs.writeFileSync(path.join(dir, "RADAR.md"), md);
  }
  return { date: today, signals: all.length, counts, errors, top: ranked.slice(0, 5).map(t => `${t.stage} ${t.label} ${t.velocity}x p${t.priority}`), md: dry ? md : undefined };
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) {
  const a = process.argv.slice(2);
  run({ offline: a.includes("--offline"), dry: a.includes("--dry") })
    .then(r => { if (r.md) console.log(r.md); delete r.md; console.log(JSON.stringify(r, null, 2)); })
    .catch(e => { console.error(e.message); process.exit(1); });
}

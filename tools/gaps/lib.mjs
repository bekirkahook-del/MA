// Gap Finder shared helpers: page parsing, topic words, page types, similarity.
// Pure functions. No network, no file writes.

const ENT = { amp: "&", lt: "<", gt: ">", quot: '"', apos: "'", nbsp: " ", rsquo: "'", lsquo: "'", ldquo: '"', rdquo: '"', ndash: "-", mdash: "-", hellip: "..." };
export const decode = s => String(s || "").replace(/&(#x?[0-9a-f]+|\w+);/gi, (m, e) => {
  if (e[0] === "#") { const n = e[1] === "x" || e[1] === "X" ? parseInt(e.slice(2), 16) : parseInt(e.slice(1), 10); return Number.isFinite(n) ? String.fromCodePoint(n) : m; }
  return ENT[e.toLowerCase()] ?? m;
});
export const clean = s => decode(String(s || "").replace(/<[^>]+>/g, " ")).replace(/\s+/g, " ").trim();
const all = (re, s) => [...String(s).matchAll(re)];
const attr = (tag, name) => { const m = tag.match(new RegExp(`\\b${name}\\s*=\\s*("([^"]*)"|'([^']*)'|([^\\s>]+))`, "i")); return m ? decode(m[2] ?? m[3] ?? m[4] ?? "") : ""; };
const meta = (html, key) => { for (const [t] of all(/<meta\b[^>]*>/gi, html)) { const n = (attr(t, "name") || attr(t, "property")).toLowerCase(); if (n === key) return attr(t, "content"); } return ""; };

/* Strip page chrome so word counts measure the article, not the menu. */
export function bodyText(html) {
  let b = String(html).replace(/<!--[\s\S]*?-->/g, " ");
  // reader comments are not the article: cut at the comment section
  const cut = b.search(/<[^>]+\b(id|class)=["'][^"']*\b(comments|comment-list|commentlist|respond|disqus_thread|wpdiscuz)\b/i);
  if (cut > 0) b = b.slice(0, cut);
  b = b.replace(/<(script|style|noscript|svg|template|iframe|form|nav|header|footer|aside|select)\b[\s\S]*?<\/\1>/gi, " ");
  const main = b.match(/<main\b[\s\S]*?<\/main>/i) || b.match(/<article\b[\s\S]*?<\/article>/i);
  const body = clean((b.match(/<body\b[\s\S]*<\/body>/i) || [b])[0]);
  const m = main ? clean(main[0]) : "";
  // a near-empty <main> (app shell, nested layout) means the article lives elsewhere: fall back to the body
  return m && m.split(" ").length >= 150 ? m : body;
}

function schemaTypes(html) {
  const out = new Set();
  for (const [, j] of all(/<script[^>]+application\/ld\+json[^>]*>([\s\S]*?)<\/script>/gi, html)) {
    const walk = o => { if (!o || typeof o !== "object") return; if (Array.isArray(o)) return o.forEach(walk); const t = o["@type"]; (Array.isArray(t) ? t : t ? [t] : []).forEach(x => out.add(String(x))); for (const k in o) if (typeof o[k] === "object") walk(o[k]); };
    try { walk(JSON.parse(j.trim())); } catch (e) { for (const [, t] of all(/"@type"\s*:\s*"([^"]+)"/g, j)) out.add(t); }
  }
  for (const [, t] of all(/itemtype=["']https?:\/\/schema\.org\/(\w+)/gi, html)) out.add(t);
  return [...out].sort();
}

const BOILER = /about (the )?author|about brian|files and resources|learner|cpe credit|sign(ing)? up|explore (our )?programs|registered provider|testimonial|what you.ll get|enroll|our courses?|free trial|join \d|hear directly|gain an advantage|immerse yourself|in minutes|get started|cookie|newsletter|subscribe|related (posts|articles)|further reading|leave a (reply|comment)|comments?$|share this|about the author|sign up|log ?in|you may also like|recent posts|categories|footer|menu|search/i;

/* Facts about one page. Keeps headings and counts only, never the body text. */
export function extract(html, url = "") {
  html = String(html || "");
  const host = (() => { try { return new URL(url).host.replace(/^www\./, ""); } catch (e) { return ""; } })();
  const text = bodyText(html), words = text ? text.split(/\s+/).length : 0;
  const links = all(/<a\b[^>]*href\s*=\s*["']([^"'#]+)["'][^>]*>/gi, html).map(m => m[1]);
  let internal = 0, external = 0;
  for (const l of links) { try { const u = new URL(l, url || "https://x.invalid/"); (u.host.replace(/^www\./, "") === host || !/^https?:/i.test(l)) ? internal++ : external++; } catch (e) {} }
  const robots = meta(html, "robots").toLowerCase();
  const canon = (all(/<link\b[^>]*rel=["']canonical["'][^>]*>/gi, html)[0] || [""])[0];
  const inputs = all(/<input\b[^>]*>/gi, html).map(m => (attr(m[0], "type") || "text").toLowerCase()).filter(t => !/hidden|submit|button|search|checkbox|radio/.test(t) || t === "range");
  const emailIn = inputs.filter(t => t === "email").length;
  const sch = schemaTypes(html);
  return {
    url, title: clean((html.match(/<title[^>]*>([\s\S]*?)<\/title>/i) || [])[1]).slice(0, 200),
    desc: meta(html, "description").slice(0, 300),
    h1: clean((html.match(/<h1\b[^>]*>([\s\S]*?)<\/h1>/i) || [])[1]).slice(0, 200),
    h2: all(/<h2\b[^>]*>([\s\S]*?)<\/h2>/gi, html).map(m => clean(m[1]).slice(0, 120)).filter(t => t && !BOILER.test(t)).slice(0, 40),
    h3n: all(/<h3\b/gi, html).length,
    words, schema: sch,
    faq: sch.includes("FAQPage") || /frequently asked questions|<details\b/i.test(html),
    video: /youtube(-nocookie)?\.com\/embed|player\.vimeo|wistia|<video\b|vidyard|loom\.com\/embed/i.test(html) || sch.includes("VideoObject"),
    downloads: all(/href=["'][^"']+\.(xlsx|xlsm|xls|pdf|pptx|docx|zip)(\?[^"']*)?["']/gi, html).length,
    inputs: inputs.length - emailIn, emailCapture: emailIn > 0,
    prices: [...new Set(all(/\$\s?\d{1,4}(?:[.,]\d{2})?(?=\s*(?:\/|per|usd|one[- ]time|\b))/gi, text).map(m => m[0].replace(/\s/g, "")))].slice(0, 8),
    tables: all(/<table\b/gi, html).length, images: all(/<img\b/gi, html).length,
    toc: /table of contents|class=["'][^"']*\btoc\b|id=["']toc/i.test(html),
    author: /rel=["']author|class=["'][^"']*(byline|author)|"author"\s*:/i.test(html),
    updated: meta(html, "article:modified_time") || meta(html, "og:updated_time") || ((html.match(/"dateModified"\s*:\s*"([^"]+)"/) || [])[1] || ""),
    breadcrumb: sch.includes("BreadcrumbList") || /class=["'][^"']*breadcrumb/i.test(html),
    noindex: /noindex/.test(robots), canonical: attr(canon, "href"),
    internalLinks: internal, externalLinks: external,
    quiz: /\bquiz\b|question \d+ of \d+/i.test(text.slice(0, 4000)) && inputs.length > 0,
  };
}

/* ---------- topic words ---------- */
const STOP = new Set(("a an and are as at be by for from how in into is it its of on or that the this to vs versus with what why when where which who your you our we us do does guide guides complete ultimate best top free new 2023 2024 2025 2026 2027 " +
  "learn tutorial overview explained definition example examples step steps simple easy beginner beginners full part article blog post page home course courses training online program certification certificate class " +
  "wall street prep breaking into wso oasis mergers inquisitions cfi corporate finance institute macabacus mnaprep m&a prep rareliquid schweser analystprep investopedia html php aspx index").split(/\s+/));
const SYN = { ib: "investment banking", pe: "private equity", hf: "hedge fund", vc: "venture capital", ev: "enterprise value", lbo: "lbo", dcf: "dcf", "m&a": "merger", ma: "merger", mergers: "merger", acquisitions: "acquisition", wacc: "wacc", ebitda: "ebitda", st: "sales trading", "s&t": "sales trading", er: "equity research" };
export function stem(w) {
  if (w.length <= 4) return w;
  return w.replace(/(ies)$/, "y").replace(/(sses)$/, "ss").replace(/([^s])s$/, "$1").replace(/(ing|ed)$/, "").replace(/(ation|ations)$/, "ate");
}
export function words(s) {
  const out = [];
  for (let w of String(s || "").toLowerCase().replace(/&amp;/g, "&").split(/[^a-z0-9&]+/)) {
    if (!w || w.length < 2 || /^\d+$/.test(w) && w.length !== 3 || STOP.has(w)) continue;
    const syn = SYN[w]; if (syn) { out.push(...syn.split(" ").map(stem)); continue; }
    out.push(stem(w));
  }
  return out;
}
export function slugWords(url) { try { const p = new URL(url).pathname; return words(decodeURIComponent(p).replace(/\.(html?|php|aspx)$/, "").replace(/[\/_-]+/g, " ")); } catch (e) { return []; } }

/* Weighted bag of words. Title and slug count most, H2s least. */
export function bag(p) {
  const b = new Map(), add = (arr, w) => { for (const t of arr) b.set(t, (b.get(t) || 0) + w); };
  add(words(p.title), 3); add(words(p.h1), 2); add(slugWords(p.url), 2.5); add(words((p.h2 || []).join(" ")), 0.4); add(words(p.desc), 0.6);
  return b;
}
export function idf(bags) { const df = new Map(); for (const b of bags) for (const k of b.keys()) df.set(k, (df.get(k) || 0) + 1); const n = bags.length || 1, m = new Map(); for (const [k, d] of df) m.set(k, Math.log(1 + n / d)); return m; }
export function vec(b, I) { const v = new Map(); let n = 0; for (const [k, w] of b) { const x = w * (I.get(k) || 1); v.set(k, x); n += x * x; } n = Math.sqrt(n) || 1; for (const [k, x] of v) v.set(k, x / n); return v; }
export function cos(a, b) { if (a.size > b.size) [a, b] = [b, a]; let s = 0; for (const [k, x] of a) { const y = b.get(k); if (y) s += x * y; } return s; }
export const top = (v, n = 4) => [...v].sort((a, b) => b[1] - a[1]).slice(0, n).map(x => x[0]);

/* ---------- page types ---------- */
const TYPES = [
  ["pricing", /\/(pricing|plans|checkout|cart|buy|enroll)\b/, /\bpricing\b|\bplans?\b.*\b(price|pricing)\b/],
  ["tool", /calculator|\/tools?\/|generator|simulator|estimator/, /calculator|generator|simulator|estimator|\btool\b/],
  ["template", /template|download|spreadsheet|excel-model|\.xlsx/, /\btemplates?\b|free download|spreadsheet/],
  ["interview", /interview|question|superday|technicals?/, /interview|questions|superday|technical question/],
  ["salary", /salar|compensation|bonus|\bpay\b/, /salary|salaries|compensation|bonus|pay\b/],
  ["firm", /\/(banks?|firms?|compan(y|ies)|funds?)\/|-review$/, /\b(firm|bank|fund) (profile|review|overview)\b|\breview\b/],
  ["school", /school|university|college|-mba|target/, /\buniversity\b|\bcollege\b|target school|\bmba\b|\b(get into|break into) [\w &]+ from\b/],
  ["glossary", /glossary|\/terms?\/|definition|what-is|what-are|\/resources\/[^/]+$/, /^what (is|are)\b|definition|glossary|meaning/],
  ["course", /\/(courses?|programs?|certificat\w*|bootcamp|training|self-study|packages?)\b/, /\bcourse\b|certification|bootcamp|program\b/],
  ["quiz", /quiz|practice-test|mock|exam/, /\bquiz\b|practice test|mock exam|\btest\b/],
  ["video", /\/(videos?|watch|webinars?)\b/, /\bvideo\b|webinar/],
  ["career", /career|recruit|resume|network|cover-letter|internship|job|exit-opp/, /career|recruit|resume|networking|cover letter|internship|exit opportunit/],
];
export function pageType(p) {
  let path = ""; try { path = new URL(p.url).pathname.toLowerCase(); } catch (e) {}
  const t = `${p.title || ""} ${p.h1 || ""}`.toLowerCase();
  if (p.inputs >= 3 && !p.emailCapture && p.words < 3500) return "tool";
  for (const [n, pr, tr] of TYPES) if (pr.test(path)) return n;
  for (const [n, , tr] of TYPES) if (tr.test(t)) return n;
  return "guide";
}

/* ---------- robots.txt ---------- */
export function parseRobots(txt, ua = "gapfinder") {
  const groups = [], sitemaps = []; let cur = null, lastUA = false;
  for (let line of String(txt || "").split(/\r?\n/)) {
    line = line.replace(/#.*/, "").trim(); if (!line) continue;
    const i = line.indexOf(":"); if (i < 0) continue;
    const k = line.slice(0, i).trim().toLowerCase(), v = line.slice(i + 1).trim();
    if (k === "sitemap") { sitemaps.push(v); continue; }
    if (k === "user-agent") { if (!lastUA) groups.push(cur = { ua: [], rules: [], delay: 0 }); cur.ua.push(v.toLowerCase()); lastUA = true; continue; }
    lastUA = false; if (!cur) continue;
    if (k === "allow" || k === "disallow") cur.rules.push([k === "allow", v]);
    if (k === "crawl-delay") cur.delay = +v || 0;
  }
  const mine = groups.find(g => g.ua.some(u => u !== "*" && ua.toLowerCase().includes(u))) || groups.find(g => g.ua.includes("*")) || { rules: [], delay: 0 };
  const rx = p => new RegExp("^" + p.replace(/[.+?^${}()|[\]\\]/g, "\\$&").replace(/\*/g, ".*").replace(/\\\$$/, "$"));
  const rules = mine.rules.filter(([, p]) => p !== "").map(([a, p]) => [a, p.length, rx(p)]);
  return {
    sitemaps, delay: mine.delay,
    allowed(url) { let path; try { const u = new URL(url); path = u.pathname + u.search; } catch (e) { return false; } let best = null; for (const r of rules) if (r[2].test(path) && (!best || r[1] > best[1] || r[1] === best[1] && r[0])) best = r; return !best || best[0]; },
  };
}

/* ---------- sitemaps ---------- */
export function parseSitemap(xml) {
  xml = String(xml || "");
  const kids = all(/<sitemap>([\s\S]*?)<\/sitemap>/gi, xml).map(m => decode((m[1].match(/<loc>\s*([\s\S]*?)\s*<\/loc>/i) || [])[1] || "")).filter(Boolean);
  const urls = all(/<url>([\s\S]*?)<\/url>/gi, xml).map(m => ({ loc: decode((m[1].match(/<loc>\s*([\s\S]*?)\s*<\/loc>/i) || [])[1] || ""), lastmod: ((m[1].match(/<lastmod>\s*([^<\s]+)/i) || [])[1] || "").slice(0, 10) })).filter(u => u.loc);
  return { kids, urls };
}

export const UTILITY = /\/(contact|about|about-us|events?|privacy|privacy-policy|terms|terms-of-service|legal|cookies?|press|affiliates?|partners?|careers|jobs|post-your-jobs|advertise|team|login|register|faq|help|support|disclaimer|refund|accessibility|sitemap|reviews?|testimonials?)(\/|$)/i;
export const BRANDS = /\b(with )?(CFI|BIWS|WSP|WSO|M&I|Macabacus|Rareliquid|Wall Street Prep|Breaking Into Wall Street|Wall Street Oasis|Corporate Finance Institute|Mergers & Inquisitions)\b[:|-]?/gi;
export const median = a => { const s = a.filter(x => Number.isFinite(x)).sort((x, y) => x - y); return s.length ? s[Math.floor(s.length / 2)] : null; };
export const pctOf = (a, f) => a.length ? Math.round(100 * a.filter(f).length / a.length) : 0;

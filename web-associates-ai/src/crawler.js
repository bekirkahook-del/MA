// Website crawler: reads a business's existing site so the chatbot can be
// trained on it and the outreach email can mention specific, real details.
// No headless browser: plain HTTP fetch + careful HTML-to-text extraction.

// We identify ourselves honestly. Sites that refuse automated readers are flagged
// in the dashboard for a manual look rather than worked around.
const UA = `Mozilla/5.0 (compatible; WebAssociatesBot/1.0${process.env.AGENCY_WEBSITE ? `; +${process.env.AGENCY_WEBSITE}` : ""})`;

const SKIP_EXT =
  /\.(jpg|jpeg|png|gif|webp|svg|ico|pdf|zip|mp4|mp3|mov|avi|doc|docx|xls|xlsx|ppt|pptx|css|js|json|xml|woff2?|ttf|eot)(\?|$)/i;
const SKIP_PATH =
  /(\/wp-admin|\/wp-login|\/cart|\/checkout|\/my-account|\/login|\/signin|\/register|\/feed|\/tag\/|\/author\/|\?replytocom|\/cdn-cgi\/|#)/i;

export function normalizeUrl(input) {
  let s = String(input || "").trim();
  if (!s) return null;
  if (!/^https?:\/\//i.test(s)) s = `https://${s}`;
  try {
    const u = new URL(s);
    if (!["http:", "https:"].includes(u.protocol)) return null;
    // Refuse internal addresses so the crawler can't be pointed at the server's own network.
    const h = u.hostname.toLowerCase();
    if (
      h === "localhost" ||
      h.endsWith(".local") ||
      h.endsWith(".internal") ||
      /^(127\.|10\.|192\.168\.|169\.254\.|0\.)/.test(h) ||
      /^172\.(1[6-9]|2\d|3[01])\./.test(h) ||
      h === "[::1]"
    ) {
      if (!process.env.ALLOW_LOCAL_CRAWL) return null;
    }
    u.hash = "";
    return u.toString();
  } catch {
    return null;
  }
}

async function fetchText(url, timeoutMs = 12000) {
  const started = Date.now();
  const ctrl = new AbortController();
  const t = setTimeout(() => ctrl.abort(), timeoutMs);
  try {
    const res = await fetch(url, {
      headers: {
        "user-agent": UA,
        accept: "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "accept-language": "en-US,en;q=0.9",
      },
      redirect: "follow",
      signal: ctrl.signal,
    });
    const type = res.headers.get("content-type") || "";
    const body =
      type.includes("html") || type.includes("xml") || type === "" ? await res.text() : "";
    return {
      ok: res.ok,
      status: res.status,
      url: res.url || url,
      type,
      body: body.slice(0, 2_000_000),
      ms: Date.now() - started,
    };
  } catch (err) {
    return { ok: false, status: 0, url, type: "", body: "", ms: Date.now() - started, error: err.message };
  } finally {
    clearTimeout(t);
  }
}

const ENTITIES = { amp: "&", lt: "<", gt: ">", quot: '"', apos: "'", nbsp: " ", ndash: "–", mdash: "—", rsquo: "’", lsquo: "‘", rdquo: "”", ldquo: "“", hellip: "…", copy: "©", reg: "®", trade: "™" };
export function decodeEntities(s) {
  return String(s)
    .replace(/&#(\d+);/g, (_, n) => String.fromCodePoint(Number(n)))
    .replace(/&#x([0-9a-f]+);/gi, (_, n) => String.fromCodePoint(parseInt(n, 16)))
    .replace(/&([a-z]+);/gi, (m, n) => ENTITIES[n.toLowerCase()] ?? m);
}

function attr(tag, name) {
  const m = tag.match(new RegExp(`${name}\\s*=\\s*("([^"]*)"|'([^']*)'|([^\\s>]+))`, "i"));
  return m ? decodeEntities(m[2] ?? m[3] ?? m[4] ?? "") : null;
}

function meta(html, key) {
  const re = new RegExp(`<meta[^>]+(?:name|property)\\s*=\\s*["']${key}["'][^>]*>`, "i");
  const tag = html.match(re)?.[0];
  return tag ? attr(tag, "content") : null;
}

function clean(s) {
  return decodeEntities(s).replace(/\s+/g, " ").trim();
}

// Turn an HTML page into readable text, keeping headings and list items as separate lines.
export function htmlToText(html) {
  let s = html
    .replace(/<!--[\s\S]*?-->/g, " ")
    .replace(/<(script|style|noscript|svg|iframe|template|canvas)[\s\S]*?<\/\1>/gi, " ")
    .replace(/<(header|nav)[^>]*>[\s\S]*?<\/\1>/gi, " ") // menus repeat on every page
    .replace(/<form[\s\S]*?<\/form>/gi, " ");
  s = s
    .replace(/<(h[1-6])[^>]*>([\s\S]*?)<\/\1>/gi, (_, h, t) => `\n\n## ${t.replace(/<[^>]+>/g, " ")}\n`)
    .replace(/<li[^>]*>/gi, "\n• ")
    .replace(/<(br|\/p|\/div|\/section|\/article|\/tr|\/li|\/h\d)[^>]*>/gi, "\n")
    .replace(/<\/t[dh]>/gi, " | ")
    .replace(/<[^>]+>/g, " ");
  return decodeEntities(s)
    .split("\n")
    .map((l) => l.replace(/[ \t ]+/g, " ").trim())
    .filter((l) => l && l !== "•" && l !== "|")
    .join("\n")
    .replace(/\n{3,}/g, "\n\n")
    .trim();
}

function extractLinks(html, baseUrl) {
  const out = new Set();
  for (const m of html.matchAll(/<a\b[^>]*href\s*=\s*("([^"]*)"|'([^']*)'|([^\s>]+))/gi)) {
    const href = decodeEntities(m[2] ?? m[3] ?? m[4] ?? "").trim();
    if (!href || href.startsWith("mailto:") || href.startsWith("tel:") || href.startsWith("javascript:")) continue;
    try {
      const u = new URL(href, baseUrl);
      u.hash = "";
      out.add(u.toString());
    } catch {}
  }
  return [...out];
}

function pageFacts(html, url) {
  const title = clean(html.match(/<title[^>]*>([\s\S]*?)<\/title>/i)?.[1] || "");
  const description = clean(meta(html, "description") || meta(html, "og:description") || "");
  const h1s = [...html.matchAll(/<h1[^>]*>([\s\S]*?)<\/h1>/gi)].map((m) => clean(m[1].replace(/<[^>]+>/g, " "))).filter(Boolean);
  const h2s = [...html.matchAll(/<h[23][^>]*>([\s\S]*?)<\/h[23]>/gi)].map((m) => clean(m[1].replace(/<[^>]+>/g, " "))).filter((t) => t && t.length < 90);
  const emails = [...new Set([...html.matchAll(/mailto:([^"'?>\s]+)/gi)].map((m) => decodeEntities(m[1]).toLowerCase()))];
  const phones = [...new Set([...html.matchAll(/tel:([+\d\s().-]{7,})/gi)].map((m) => m[1].trim()))];
  const images = [...html.matchAll(/<img\b[^>]*>/gi)].map((m) => m[0]);
  const imgsNoAlt = images.filter((t) => !attr(t, "alt")).length;
  let logo = null;
  for (const t of images) {
    const src = attr(t, "src") || attr(t, "data-src");
    const hint = `${src} ${attr(t, "class") || ""} ${attr(t, "alt") || ""} ${attr(t, "id") || ""}`.toLowerCase();
    if (src && hint.includes("logo")) {
      try { logo = new URL(src, url).toString(); } catch {}
      break;
    }
  }
  const ogImage = meta(html, "og:image");
  const socials = extractLinks(html, url).filter((l) =>
    /(facebook|instagram|linkedin|twitter|x\.com|tiktok|youtube|yelp|google\.com\/maps|g\.page)/i.test(l),
  );
  return {
    title,
    description,
    h1s,
    h2s,
    emails,
    phones,
    logo,
    ogImage: ogImage ? safeUrl(ogImage, url) : null,
    themeColor: meta(html, "theme-color"),
    hasViewport: /<meta[^>]+name\s*=\s*["']viewport["']/i.test(html),
    imageCount: images.length,
    imagesWithoutAlt: imgsNoAlt,
    socials: [...new Set(socials)].slice(0, 8),
    copyrightYear: Number(html.match(/(?:©|&copy;|copyright)\s*(?:\d{4}\s*[-–]\s*)?(\d{4})/i)?.[1]) || null,
    usesWordPress: /wp-content|wordpress/i.test(html),
    usesWix: /wix\.com|wixstatic/i.test(html),
    usesSquarespace: /squarespace/i.test(html),
    hasChatWidget: /(intercom|tidio|drift|crisp\.chat|livechatinc|tawk\.to|zendesk|hubspot.*conversations|chatbase)/i.test(html),
    hasBookingLink: /(calendly|acuityscheduling|booksy|vagaro|square\.site\/book|opentable|resy|mindbodyonline|setmore|schedulicity)/i.test(html),
  };
}

function safeUrl(u, base) {
  try { return new URL(u, base).toString(); } catch { return null; }
}

// Minimal robots.txt support: honors Disallow rules for "*" and for WebAssociatesBot.
async function robotsRules(origin) {
  const res = await fetchText(`${origin}/robots.txt`, 6000);
  if (!res.ok || !res.body) return () => true;
  const groups = [];
  let cur = null;
  for (const raw of res.body.split(/\r?\n/)) {
    const line = raw.replace(/#.*/, "").trim();
    const m = line.match(/^([a-z-]+)\s*:\s*(.*)$/i);
    if (!m) continue;
    const key = m[1].toLowerCase();
    const val = m[2].trim();
    if (key === "user-agent") {
      if (!cur || cur.rules.length) groups.push((cur = { agents: [], rules: [] }));
      cur.agents.push(val.toLowerCase());
    } else if (cur && (key === "disallow" || key === "allow")) {
      cur.rules.push({ allow: key === "allow", path: val });
    }
  }
  const mine = groups.filter((g) => g.agents.some((a) => a.includes("webassociatesbot")));
  const rules = (mine.length ? mine : groups.filter((g) => g.agents.includes("*"))).flatMap((g) => g.rules);
  return (url) => {
    const p = new URL(url).pathname + new URL(url).search;
    let best = null;
    for (const r of rules) {
      if (!r.path) continue; // "Disallow:" with nothing = allow all
      const re = new RegExp("^" + r.path.replace(/[.+?^${}()|[\]\\]/g, "\\$&").replace(/\*/g, ".*").replace(/\\\$$/, "$"));
      if (re.test(p) && (!best || r.path.length > best.path.length || (r.path.length === best.path.length && r.allow))) best = r;
    }
    return !best || best.allow;
  };
}

async function sitemapUrls(origin) {
  const res = await fetchText(`${origin}/sitemap.xml`, 8000);
  if (!res.ok || !res.body.includes("<loc>")) return [];
  const locs = [...res.body.matchAll(/<loc>\s*([^<\s]+)\s*<\/loc>/gi)].map((m) => decodeEntities(m[1]));
  // A sitemap index points at more sitemaps: read the first couple.
  const nested = locs.filter((l) => l.endsWith(".xml")).slice(0, 2);
  const pages = locs.filter((l) => !l.endsWith(".xml"));
  for (const n of nested) {
    const r = await fetchText(n, 8000);
    pages.push(...[...r.body.matchAll(/<loc>\s*([^<\s]+)\s*<\/loc>/gi)].map((m) => decodeEntities(m[1])));
  }
  return pages;
}

// Score URLs so the pages a customer actually asks about get crawled first.
function priority(u) {
  const p = new URL(u).pathname.toLowerCase();
  if (p === "/" || p === "") return 0;
  if (/(service|pricing|price|menu|about|contact|faq|hours|location|book|appointment|team|product|treatment|practice|work|portfolio|review|testimonial)/.test(p)) return 1;
  if (/(blog|news|post|article|\d{4}\/\d{2})/.test(p)) return 3;
  return 2 + p.split("/").length / 10;
}

/**
 * Crawl up to maxPages same-site pages.
 * Returns { ok, url, finalUrl, pages: [{url,title,description,text}], facts, audit } or { ok:false, reason }.
 */
export async function crawlSite(inputUrl, { maxPages = 25, onProgress } = {}) {
  const start = normalizeUrl(inputUrl);
  if (!start) return { ok: false, reason: "invalid-url" };

  const allowed = await robotsRules(new URL(start).origin);
  if (!allowed(start)) return { ok: false, reason: "robots-txt" };

  const first = await fetchText(start);
  if (!first.ok || !first.body) {
    // Try the http/https and www variants before giving up.
    const u = new URL(start);
    const alts = [
      `${u.protocol}//${u.hostname.startsWith("www.") ? u.hostname.slice(4) : `www.${u.hostname}`}${u.pathname}`,
      `${u.protocol === "https:" ? "http:" : "https:"}//${u.hostname}${u.pathname}`,
    ];
    for (const alt of alts) {
      const r = await fetchText(alt);
      if (r.ok && r.body) return crawlFrom(r, maxPages, onProgress, start, await robotsRules(new URL(r.url).origin));
    }
    return {
      ok: false,
      reason: first.status ? `http-${first.status}` : "unreachable",
      detail: first.error || null,
    };
  }
  return crawlFrom(first, maxPages, onProgress, start, allowed);
}

async function crawlFrom(first, maxPages, onProgress, requestedUrl, allowed = () => true) {
  const home = new URL(first.url);
  const host = home.hostname.replace(/^www\./, "");
  const sameSite = (u) => {
    try {
      const x = new URL(u);
      return x.hostname.replace(/^www\./, "") === host && !SKIP_EXT.test(x.pathname) && !SKIP_PATH.test(x.href) && allowed(x.href);
    } catch {
      return false;
    }
  };

  const facts = pageFacts(first.body, first.url);
  const pages = [];
  const seen = new Set();
  const queue = [];
  const addPage = (res) => {
    const f = pageFacts(res.body, res.url);
    const text = htmlToText(res.body);
    if (text.length < 40) return;
    pages.push({ url: res.url, title: f.title, description: f.description, text: text.slice(0, 40000) });
    for (const e of f.emails) if (!facts.emails.includes(e)) facts.emails.push(e);
    for (const p of f.phones) if (!facts.phones.includes(p)) facts.phones.push(p);
    if (!facts.hasBookingLink && f.hasBookingLink) facts.hasBookingLink = true;
    if (!facts.hasChatWidget && f.hasChatWidget) facts.hasChatWidget = true;
  };

  seen.add(first.url.replace(/\/$/, ""));
  addPage(first);
  const candidates = [...extractLinks(first.body, first.url), ...(await sitemapUrls(home.origin))];
  for (const c of candidates) {
    const key = c.replace(/\/$/, "");
    if (sameSite(c) && !seen.has(key)) {
      seen.add(key);
      queue.push(c);
    }
  }
  queue.sort((a, b) => priority(a) - priority(b));

  // Fetch a few pages at a time; each fetched page can add more links.
  while (queue.length && pages.length < maxPages) {
    const batch = queue.splice(0, 4);
    const results = await Promise.all(batch.map((u) => fetchText(u)));
    for (const r of results) {
      if (!r.ok || !r.type.includes("html") || pages.length >= maxPages) continue;
      addPage(r);
      for (const l of extractLinks(r.body, r.url)) {
        const key = l.replace(/\/$/, "");
        if (sameSite(l) && !seen.has(key)) {
          seen.add(key);
          queue.push(l);
        }
      }
    }
    queue.sort((a, b) => priority(a) - priority(b));
    onProgress?.(pages.length);
  }

  const audit = {
    https: home.protocol === "https:",
    homepageLoadMs: first.ms,
    homepageSizeKb: Math.round(first.body.length / 1024),
    mobileViewportTag: facts.hasViewport,
    metaDescription: Boolean(facts.description),
    titleTag: facts.title || null,
    h1Count: facts.h1s.length,
    imagesWithoutAlt: facts.imagesWithoutAlt,
    imageCount: facts.imageCount,
    copyrightYear: facts.copyrightYear,
    platform: facts.usesWix ? "Wix" : facts.usesSquarespace ? "Squarespace" : facts.usesWordPress ? "WordPress" : "unknown",
    hasLiveChat: facts.hasChatWidget,
    hasOnlineBooking: facts.hasBookingLink,
    pagesFound: pages.length,
  };

  return { ok: true, url: requestedUrl, finalUrl: first.url, pages, facts, audit };
}

// Website crawler: reads a business's existing site so the chatbot can be
// trained on it and the outreach email can mention specific, real details.
// No headless browser: plain HTTP fetch + careful HTML-to-text extraction.

import dns from "node:dns/promises";
import net from "node:net";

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

// ---- Network safety: every hop (including redirects) must resolve to a public address,
// so a prospect's URL can't be used to make this server read its own private network.
export function isPrivateIp(ip) {
  if (net.isIPv4(ip)) {
    const [a, b] = ip.split(".").map(Number);
    return (
      a === 0 || a === 10 || a === 127 || a >= 224 ||
      (a === 169 && b === 254) || (a === 172 && b >= 16 && b <= 31) ||
      (a === 192 && b === 168) || (a === 100 && b >= 64 && b <= 127) || (a === 198 && (b === 18 || b === 19))
    );
  }
  const v = ip.toLowerCase();
  if (v.startsWith("::ffff:")) return isPrivateIp(v.slice(7));
  return v === "::" || v === "::1" || v.startsWith("fc") || v.startsWith("fd") || /^fe[89ab]/.test(v);
}

async function hostIsPublic(hostname) {
  if (process.env.ALLOW_LOCAL_CRAWL) return true;
  const h = hostname.replace(/^\[|\]$/g, "");
  if (net.isIP(h)) return !isPrivateIp(h);
  try {
    const addrs = await dns.lookup(h, { all: true });
    return addrs.length > 0 && addrs.every((a) => !isPrivateIp(a.address));
  } catch {
    return false;
  }
}

// Read at most `max` bytes of a response body so a huge or endless page can't exhaust memory.
async function readCapped(res, max) {
  if (!res.body) return "";
  const reader = res.body.getReader();
  const dec = new TextDecoder();
  let out = "";
  let size = 0;
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    size += value.length;
    out += dec.decode(value, { stream: true });
    if (size >= max) {
      await reader.cancel().catch(() => {});
      break;
    }
  }
  return out + dec.decode();
}

const MAX_BODY = 2_000_000;

export async function fetchText(url, timeoutMs = 12000, { accept, maxBytes = MAX_BODY } = {}) {
  const started = Date.now();
  const ctrl = new AbortController();
  const t = setTimeout(() => ctrl.abort(), timeoutMs);
  let current = url;
  try {
    for (let hop = 0; hop < 6; hop++) {
      const target = new URL(current);
      if (!["http:", "https:"].includes(target.protocol) || !(await hostIsPublic(target.hostname))) {
        return { ok: false, status: 0, url: current, type: "", body: "", ms: Date.now() - started, error: "blocked-host" };
      }
      const res = await fetch(current, {
        headers: {
          "user-agent": UA,
          accept: accept || "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
          "accept-language": "en-US,en;q=0.9",
        },
        redirect: "manual",
        signal: ctrl.signal,
      });
      const loc = res.headers.get("location");
      if (res.status >= 300 && res.status < 400 && loc) {
        await res.body?.cancel().catch(() => {});
        current = new URL(loc, current).toString();
        continue;
      }
      const type = res.headers.get("content-type") || "";
      const readable = type === "" || /html|xml|json|text/i.test(type);
      const body = readable ? await readCapped(res, maxBytes) : "";
      if (!readable) await res.body?.cancel().catch(() => {});
      return { ok: res.ok, status: res.status, url: current, type, body, ms: Date.now() - started };
    }
    return { ok: false, status: 0, url: current, type: "", body: "", ms: Date.now() - started, error: "too-many-redirects" };
  } catch (err) {
    return { ok: false, status: 0, url: current, type: "", body: "", ms: Date.now() - started, error: err.message };
  } finally {
    clearTimeout(t);
  }
}

export async function fetchJson(url, timeoutMs = 15000) {
  const r = await fetchText(url, timeoutMs, { accept: "application/json", maxBytes: 8_000_000 });
  if (!r.ok || !r.body) return { ok: false, status: r.status, data: null };
  try {
    return { ok: true, status: r.status, data: JSON.parse(r.body) };
  } catch {
    return { ok: false, status: r.status, data: null };
  }
}

const ENTITIES = { amp: "&", lt: "<", gt: ">", quot: '"', apos: "'", nbsp: " ", ndash: "–", mdash: "—", rsquo: "’", lsquo: "‘", rdquo: "”", ldquo: "“", hellip: "…", copy: "©", reg: "®", trade: "™" };
// Out-of-range or surrogate code points (e.g. "&#99999999;") would throw; keep the entity text instead.
function codePoint(n, original) {
  return Number.isInteger(n) && n >= 0 && n <= 0x10ffff && !(n >= 0xd800 && n <= 0xdfff) ? String.fromCodePoint(n) : original;
}
export function decodeEntities(s) {
  return String(s)
    .replace(/&#(\d+);/g, (m, n) => codePoint(Number(n), m))
    .replace(/&#x([0-9a-f]+);/gi, (m, n) => codePoint(parseInt(n, 16), m))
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
  // SEO signals: canonical, robots meta, structured data types, social cards.
  const canonical = html.match(/<link\b[^>]*rel\s*=\s*["']?canonical["']?[^>]*>/i)?.[0];
  const robotsMeta = (meta(html, "robots") || "").toLowerCase();
  const schemaTypes = new Set();
  for (const m of html.matchAll(/<script[^>]+application\/ld\+json[^>]*>([\s\S]*?)<\/script>/gi)) {
    try {
      const walk = (o) => {
        if (!o || typeof o !== "object") return;
        if (Array.isArray(o)) return o.forEach(walk);
        for (const t of [].concat(o["@type"] || [])) schemaTypes.add(String(t));
        if (o["@graph"]) walk(o["@graph"]);
      };
      walk(JSON.parse(m[1].trim()));
    } catch {}
  }
  return {
    title,
    description,
    canonical: canonical ? safeUrl(attr(canonical, "href"), url) : null,
    noindex: /noindex/.test(robotsMeta),
    schemaTypes: [...schemaTypes],
    hasOgTags: Boolean(meta(html, "og:title") || meta(html, "og:image")),
    lang: html.match(/<html\b[^>]*\blang\s*=\s*["']?([\w-]+)/i)?.[1] || "",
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

// ---- Products described on the page itself (schema.org JSON-LD or Open Graph product tags).
// This is what Google Shopping reads, so almost every store platform publishes it.
const num = (v) => {
  if (v == null || v === "") return null;
  const n = Number(String(v).replace(/[^\d.,-]/g, "").replace(/,(?=\d{3}\b)/g, "").replace(",", "."));
  return Number.isFinite(n) ? n : null;
};
const types = (o) => [].concat(o?.["@type"] || []).map((t) => String(t).toLowerCase());
const stripTags = (s) => clean(String(s || "").replace(/<[^>]+>/g, " "));

function ldImage(img, base) {
  const first = [].concat(img || [])[0];
  const src = typeof first === "string" ? first : first?.url || first?.contentUrl;
  return src ? safeUrl(src, base) : null;
}

function availability(v) {
  const s = String(v || "").toLowerCase();
  if (!s) return null;
  if (/outofstock|soldout|discontinued/.test(s)) return false;
  if (/instock|limitedavailability|preorder|presale|onlineonly/.test(s)) return true;
  return null;
}

function ldOffer(p) {
  const offers = [].concat(p.offers || []).flatMap((o) =>
    types(o).includes("aggregateoffer") ? [o, ...[].concat(o.offers || [])] : [o],
  );
  return offers.find((o) => o && (o.price != null || o.lowPrice != null)) || offers[0] || {};
}

function productFromLd(p, pageUrl) {
  const name = stripTags(p.name);
  if (!name) return null;
  const o = ldOffer(p);
  const variants = [].concat(p.hasVariant || []).map((v) => {
    const vo = ldOffer(v);
    return { id: String(v.sku || v.productID || v["@id"] || ""), title: stripTags(v.name).replace(name, "").replace(/^[\s\-–:|]+/, "") || stripTags(v.name), price: num(vo.price ?? vo.lowPrice), inStock: availability(vo.availability) };
  }).filter((v) => v.title);
  const url = safeUrl(p.url || o.url || pageUrl, pageUrl) || pageUrl;
  return {
    source: "page",
    key: url.split("#")[0],
    name: name.slice(0, 200),
    url,
    image: ldImage(p.image, pageUrl),
    price: num(o.price ?? o.lowPrice ?? variants.find((v) => v.price != null)?.price),
    compareAt: null,
    currency: String(o.priceCurrency || "").toUpperCase().slice(0, 3),
    inStock: availability(o.availability) ?? (variants.length ? variants.some((v) => v.inStock !== false) : null),
    brand: stripTags(typeof p.brand === "string" ? p.brand : p.brand?.name || "").slice(0, 80),
    category: stripTags([].concat(p.category || [])[0] || "").slice(0, 120),
    tags: [],
    description: stripTags(p.description).slice(0, 600),
    sku: String(p.sku || "").slice(0, 60),
    variants: variants.slice(0, 60),
  };
}

export function productsFromHtml(html, pageUrl) {
  const out = [];
  const walk = (node, depth = 0) => {
    if (!node || typeof node !== "object" || depth > 6) return;
    if (Array.isArray(node)) return node.forEach((n) => walk(n, depth + 1));
    const t = types(node);
    if (t.includes("product") || t.includes("productgroup")) {
      const p = productFromLd(node, pageUrl);
      if (p) out.push(p);
      return;
    }
    if (node["@graph"]) walk(node["@graph"], depth + 1);
    if (t.includes("itemlist")) walk([].concat(node.itemListElement || []).map((e) => e.item || e), depth + 1);
    if (node.mainEntity) walk(node.mainEntity, depth + 1);
  };
  for (const m of html.matchAll(/<script[^>]+type\s*=\s*["']?application\/ld\+json["']?[^>]*>([\s\S]*?)<\/script>/gi)) {
    const raw = m[1].replace(/^\s*<!\[CDATA\[|\]\]>\s*$/g, "").trim();
    try {
      walk(JSON.parse(raw));
    } catch {
      // Some sites put several JSON objects or stray control characters in one tag; try once more cleaned.
      try { walk(JSON.parse(raw.replace(/[\u0000-\u001f]+/g, " "))); } catch {}
    }
  }
  // Open Graph product tags, used when there is no JSON-LD.
  if (!out.length && /og:type["']\s+content\s*=\s*["'](product|og:product)/i.test(html)) {
    const name = clean(meta(html, "og:title") || "");
    const price = num(meta(html, "product:price:amount") || meta(html, "og:price:amount"));
    if (name && price != null) {
      out.push({
        source: "page", key: pageUrl, name, url: pageUrl,
        image: meta(html, "og:image") ? safeUrl(meta(html, "og:image"), pageUrl) : null,
        price, compareAt: null,
        currency: String(meta(html, "product:price:currency") || meta(html, "og:price:currency") || "").toUpperCase(),
        inStock: availability(meta(html, "product:availability") || meta(html, "og:availability")),
        brand: clean(meta(html, "product:brand") || ""), category: "", tags: [],
        description: clean(meta(html, "og:description") || "").slice(0, 600), sku: "", variants: [],
      });
    }
  }
  return out;
}

// Minimal robots.txt support: honors Disallow rules for "*" and for WebAssociatesBot.
export async function robotsRules(origin) {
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
  // Malformed <loc> entries are dropped instead of throwing and failing the whole crawl.
  const locsOf = (xml) => [...String(xml || "").matchAll(/<loc>\s*([^<\s]+)\s*<\/loc>/gi)]
    .map((m) => safeUrl(decodeEntities(m[1]), origin)).filter(Boolean);
  const locs = locsOf(res.body);
  // A sitemap index points at more sitemaps (Shopify's look like sitemap_products_1.xml?from=1&to=99).
  // Read a few, product and page sitemaps first.
  const isMap = (l) => {
    const path = new URL(l).pathname;
    return /\.xml(\.gz)?$/i.test(path) || /sitemap/i.test(path);
  };
  const nested = locs.filter(isMap).sort((a, b) => (/product|page/i.test(b) ? 1 : 0) - (/product|page/i.test(a) ? 1 : 0)).slice(0, 4);
  const pages = locs.filter((l) => !isMap(l));
  for (const n of nested) {
    if (new URL(n).origin !== new URL(origin).origin) continue;
    const r = await fetchText(n, 8000);
    if (r.ok) pages.push(...locsOf(r.body).filter((l) => !isMap(l)));
  }
  return pages;
}

const PRODUCT_PATH = /\/(products?|shop|item|p)\/[^/]+/i;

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
export async function crawlSite(inputUrl, { maxPages = 30, maxProductPages = 150, onProgress } = {}) {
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
      if (r.ok && r.body) return crawlFrom(r, { maxPages, maxProductPages, onProgress }, start, await robotsRules(new URL(r.url).origin));
    }
    return {
      ok: false,
      reason: first.status ? `http-${first.status}` : "unreachable",
      detail: first.error || null,
    };
  }
  return crawlFrom(first, { maxPages, maxProductPages, onProgress }, start, allowed);
}

async function crawlFrom(first, { maxPages, maxProductPages, onProgress }, requestedUrl, allowed = () => true) {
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
  const products = [];
  const productUrls = new Set();
  const seen = new Set();
  const queue = [];
  const addPage = (res) => {
    products.push(...productsFromHtml(res.body, res.url));
    const f = pageFacts(res.body, res.url);
    const text = htmlToText(res.body);
    if (text.length < 40) return;
    pages.push({
      url: res.url, title: f.title, description: f.description, text: text.slice(0, 40000),
      seo: {
        h1Count: f.h1s.length, canonical: f.canonical, noindex: f.noindex, schemaTypes: f.schemaTypes,
        imageCount: f.imageCount, imagesWithoutAlt: f.imagesWithoutAlt, words: text.split(/\s+/).length,
        hasOgTags: f.hasOgTags, loadMs: res.ms || null,
      },
    });
    for (const e of f.emails) if (!facts.emails.includes(e)) facts.emails.push(e);
    for (const p of f.phones) if (!facts.phones.includes(p)) facts.phones.push(p);
    if (!facts.hasBookingLink && f.hasBookingLink) facts.hasBookingLink = true;
    if (!facts.hasChatWidget && f.hasChatWidget) facts.hasChatWidget = true;
  };

  seen.add(first.url.replace(/\/$/, ""));
  addPage(first);
  const candidates = [...extractLinks(first.body, first.url), ...(await sitemapUrls(home.origin))];
  const consider = (c) => {
    const key = c.replace(/\/$/, "");
    if (!sameSite(c) || seen.has(key)) return;
    seen.add(key);
    if (PRODUCT_PATH.test(new URL(c).pathname) && !/\/(collections?|categor)/i.test(new URL(c).pathname)) productUrls.add(c);
    else queue.push(c);
  };
  for (const c of candidates) consider(c);
  // A few product pages still belong in the knowledge base (shipping, sizing and care info often lives there).
  queue.push(...[...productUrls].slice(0, 5));
  queue.sort((a, b) => priority(a) - priority(b));

  // Fetch a few pages at a time; each fetched page can add more links.
  while (queue.length && pages.length < maxPages) {
    const batch = queue.splice(0, 4);
    const results = await Promise.all(batch.map((u) => fetchText(u)));
    for (const r of results) {
      if (!r.ok || !r.type.includes("html") || pages.length >= maxPages) continue;
      addPage(r);
      for (const l of extractLinks(r.body, r.url)) consider(l);
    }
    queue.sort((a, b) => priority(a) - priority(b));
    onProgress?.(pages.length);
  }

  // Stores without a product feed: read product pages just for their structured product data.
  const fetched = new Set(pages.map((p) => p.url.replace(/\/$/, "")));
  const extra = [...productUrls].filter((u) => !fetched.has(u.replace(/\/$/, ""))).slice(0, maxProductPages);
  if (extra.length && (products.length || extra.length >= 3)) {
    for (let i = 0; i < extra.length; i += 6) {
      const results = await Promise.all(extra.slice(i, i + 6).map((u) => fetchText(u)));
      for (const r of results) if (r.ok && r.type.includes("html")) products.push(...productsFromHtml(r.body, r.url));
      onProgress?.(pages.length, products.length);
    }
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

  return {
    ok: true,
    url: requestedUrl,
    finalUrl: first.url,
    pages,
    facts,
    audit,
    products,
    productUrlCount: productUrls.size,
    homeHtml: first.body.slice(0, 400_000),
    allowed,
  };
}

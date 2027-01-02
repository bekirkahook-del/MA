// Product catalog: what a client's online store sells, so the chatbot can find products,
// recommend them with real prices and stock, and let visitors add them to the cart.
//
// Sources, best first:
//   1. Shopify's public product feed (/products.json): every product, variant, price and stock flag.
//   2. WooCommerce's public Store API (/wp-json/wc/store/v1/products).
//   3. Product data published on the store's own pages (schema.org JSON-LD / Open Graph),
//      which works for Squarespace, Wix, BigCommerce and custom stores.
// Every request goes through the crawler's fetch (public hosts only) and honors robots.txt.
import crypto from "node:crypto";
import { fetchJson } from "./crawler.js";
import { tokenize } from "./search.js";

const MAX_PRODUCTS = 2000;

const shortId = (s) => "p" + crypto.createHash("sha1").update(String(s)).digest("hex").slice(0, 7);
const text = (html, n = 600) =>
  String(html || "")
    .replace(/<(script|style)[\s\S]*?<\/\1>/gi, " ")
    .replace(/<[^>]+>/g, " ")
    .replace(/&nbsp;/g, " ")
    .replace(/&amp;/g, "&")
    .replace(/&#39;|&rsquo;/g, "'")
    .replace(/&quot;/g, '"')
    .replace(/\s+/g, " ")
    .trim()
    .slice(0, n);
const money = (v) => {
  const n = Number(v);
  return Number.isFinite(n) && n >= 0 ? Math.round(n * 100) / 100 : null;
};

export function detectPlatform(html = "") {
  if (/cdn\.shopify\.com|Shopify\.shop\s*=|myshopify\.com|shopify-section/i.test(html)) return "shopify";
  if (/woocommerce|wc-block|wp-content\/plugins\/woocommerce/i.test(html)) return "woocommerce";
  if (/static\d*\.squarespace\.com/i.test(html)) return "squarespace";
  if (/wixstatic\.com|wix\.com/i.test(html)) return "wix";
  if (/bigcommerce\.com|cdn\d+\.bigcommerce/i.test(html)) return "bigcommerce";
  return null;
}

function shopifyCurrency(html) {
  return (
    html.match(/Shopify\.currency\s*=\s*\{[^}]*"active"\s*:\s*"([A-Z]{3})"/)?.[1] ||
    html.match(/["']?currency["']?\s*:\s*["']([A-Z]{3})["']/)?.[1] ||
    html.match(/og:price:currency["']\s+content\s*=\s*["']([A-Z]{3})/i)?.[1] ||
    ""
  );
}

async function shopifyProducts(origin, allowed) {
  const out = [];
  for (let page = 1; page <= Math.ceil(MAX_PRODUCTS / 250); page++) {
    const url = `${origin}/products.json?limit=250&page=${page}`;
    if (!allowed(url)) break;
    const r = await fetchJson(url);
    const list = r.data?.products;
    if (!r.ok || !Array.isArray(list) || !list.length) break;
    for (const p of list) {
      const variants = (p.variants || []).map((v) => ({
        id: String(v.id),
        title: v.title === "Default Title" ? "" : String(v.title || ""),
        price: money(v.price),
        compareAt: money(v.compare_at_price),
        inStock: v.available !== false,
        sku: String(v.sku || ""),
      }));
      const first = variants.find((v) => v.inStock) || variants[0] || {};
      const tags = Array.isArray(p.tags) ? p.tags : String(p.tags || "").split(",");
      out.push({
        id: shortId(`shopify:${p.id}`),
        source: "shopify",
        name: String(p.title || "").slice(0, 200),
        url: `${origin}/products/${p.handle}`,
        image: p.images?.[0]?.src || p.image?.src || null,
        price: first.price ?? null,
        compareAt: first.compareAt && first.compareAt > (first.price ?? 0) ? first.compareAt : null,
        currency: "",
        inStock: variants.some((v) => v.inStock),
        brand: String(p.vendor || "").slice(0, 80),
        category: String(p.product_type || "").slice(0, 120),
        tags: tags.map((t) => String(t).trim()).filter(Boolean).slice(0, 25),
        description: text(p.body_html),
        sku: first.sku || "",
        variants: variants.filter((v) => v.title).slice(0, 100),
        cart: first.id ? { platform: "shopify", variantId: first.id } : null,
      });
      if (out.length >= MAX_PRODUCTS) return out;
    }
    if (list.length < 250) break;
  }
  return out;
}

async function wooProducts(origin, allowed) {
  const out = [];
  for (let page = 1; page <= Math.ceil(MAX_PRODUCTS / 100); page++) {
    const url = `${origin}/wp-json/wc/store/v1/products?per_page=100&page=${page}`;
    if (!allowed(url)) break;
    const r = await fetchJson(url);
    if (!r.ok || !Array.isArray(r.data) || !r.data.length) break;
    for (const p of r.data) {
      const pr = p.prices || {};
      const unit = Number(pr.currency_minor_unit ?? 2);
      const amt = (v) => (v == null || v === "" ? null : money(Number(v) / 10 ** unit));
      const price = amt(pr.price);
      const regular = amt(pr.regular_price);
      const simple = p.type === "simple" && p.is_purchasable !== false;
      out.push({
        id: shortId(`woo:${p.id}`),
        source: "woocommerce",
        name: text(p.name, 200),
        url: p.permalink,
        image: p.images?.[0]?.src || null,
        price,
        compareAt: regular && price != null && regular > price ? regular : null,
        currency: String(pr.currency_code || "").toUpperCase(),
        inStock: p.is_in_stock !== false,
        brand: "",
        category: text((p.categories || []).map((c) => c.name).join(", "), 120),
        tags: (p.tags || []).map((t) => text(t.name, 40)).slice(0, 25),
        description: text(p.short_description || p.description),
        sku: String(p.sku || ""),
        variants: (p.attributes || []).filter((a) => a.has_variations).map((a) => ({
          id: "",
          title: `${a.name}: ${(a.terms || []).map((t) => t.name).join(", ")}`,
          price: null,
          inStock: null,
        })),
        // Variable products need options picked on the product page first.
        cart: simple ? { platform: "woocommerce", productId: String(p.id) } : null,
      });
      if (out.length >= MAX_PRODUCTS) return out;
    }
    if (r.data.length < 100) break;
  }
  return out;
}

function fromPages(pageProducts, currencyHint) {
  const byKey = new Map();
  for (const p of pageProducts) {
    const key = (p.url || p.key || p.name).replace(/[?#].*$/, "").replace(/\/$/, "").toLowerCase();
    const prev = byKey.get(key);
    // Keep the most complete record when the same product shows up on several pages.
    const score = (x) => (x.price != null) * 4 + Boolean(x.image) * 2 + Boolean(x.description) + x.variants.length / 100;
    if (!prev || score(p) > score(prev)) byKey.set(key, p);
  }
  return [...byKey.values()].slice(0, MAX_PRODUCTS).map((p) => ({
    id: shortId(`page:${p.url}:${p.name}`),
    source: "page",
    name: p.name,
    url: p.url,
    image: p.image,
    price: money(p.price),
    compareAt: null,
    currency: p.currency || currencyHint || "",
    inStock: p.inStock,
    brand: p.brand,
    category: p.category,
    tags: p.tags || [],
    description: p.description,
    sku: p.sku,
    variants: (p.variants || []).map((v) => ({ ...v, price: money(v.price) })),
    cart: null,
  }));
}

/**
 * Build the catalog for a crawled site.
 * Returns { platform, currency, products, source, updatedAt } (products may be empty for service businesses).
 */
function webUrl(u, base) {
  if (!u) return "";
  try {
    const x = new URL(String(u), base);
    return x.protocol === "https:" || x.protocol === "http:" ? x.toString() : "";
  } catch {
    return "";
  }
}

export async function buildCatalog(crawl) {
  const origin = new URL(crawl.finalUrl).origin;
  const allowed = crawl.allowed || (() => true);
  const platform = detectPlatform(crawl.homeHtml || "");
  const pageProducts = crawl.products || [];
  const pageCurrency = pageProducts.find((p) => p.currency)?.currency || "";
  let products = [];
  let source = "none";

  try {
    if (platform === "shopify") {
      products = await shopifyProducts(origin, allowed);
      const cur = shopifyCurrency(crawl.homeHtml || "") || pageCurrency;
      for (const p of products) p.currency = cur;
      if (products.length) source = "shopify-feed";
    } else if (platform === "woocommerce") {
      products = await wooProducts(origin, allowed);
      if (products.length) source = "woocommerce-api";
    }
  } catch (err) {
    console.error("[catalog] feed failed, falling back to page data:", err.message);
    products = [];
  }
  if (!products.length && pageProducts.length) {
    products = fromPages(pageProducts, pageCurrency);
    source = "page-data";
  }

  const currency = products.find((p) => p.currency)?.currency || pageCurrency || "";
  for (const p of products) if (!p.currency) p.currency = currency;
  // Store data is untrusted: only keep plain web links (no javascript:, data: and so on).
  products = products.filter((p) => {
    p.url = webUrl(p.url, origin);
    p.image = webUrl(p.image, origin) || null;
    return Boolean(p.url);
  });
  return { platform: platform || (products.length ? "custom" : null), currency, products, source, updatedAt: new Date().toISOString() };
}

// ---------------------------------------------------------------- search

const indexCache = new WeakMap();

function indexFor(products) {
  let idx = indexCache.get(products);
  if (idx) return idx;
  // Field weights: the name matters most, then brand/category/tags/variants, then the description.
  const docs = products.map((p) => {
    const toks = [
      ...Array(3).fill(tokenize(p.name)).flat(),
      ...Array(2).fill(tokenize(`${p.brand} ${p.category} ${(p.tags || []).join(" ")}`)).flat(),
      ...tokenize((p.variants || []).map((v) => v.title).join(" ")),
      ...tokenize(p.description).slice(0, 120),
      ...tokenize(p.sku),
    ];
    const tf = new Map();
    for (const t of toks) tf.set(t, (tf.get(t) || 0) + 1);
    return { tf, len: toks.length };
  });
  const df = new Map();
  for (const d of docs) for (const t of d.tf.keys()) df.set(t, (df.get(t) || 0) + 1);
  const avg = docs.reduce((s, d) => s + d.len, 0) / (docs.length || 1) || 1;
  idx = { docs, df, avg, byId: new Map(products.map((p) => [p.id, p])) };
  indexCache.set(products, idx);
  return idx;
}

export function getProduct(products, id) {
  if (!products?.length) return null;
  return indexFor(products).byId.get(String(id || "").trim()) || null;
}

/**
 * BM25 product search with filters. Prefix matching lets "jack" find "jackets".
 * Returns { total, results: [product] }.
 */
export function searchProducts(products, { query = "", maxPrice, minPrice, inStockOnly = true, onSaleOnly = false, limit = 8 } = {}) {
  if (!products?.length) return { total: 0, results: [] };
  const { docs, df, avg } = indexFor(products);
  const q = [...new Set(tokenize(query))];
  const N = docs.length;
  const vocab = q.length ? [...df.keys()] : [];
  // Expand each query word to indexed words that start with it (or that it starts with), e.g. "boot" → "boots".
  const expanded = q.map((w) => {
    const forms = new Set([w]);
    if (w.length >= 3) for (const v of vocab) if (v !== w && (v.startsWith(w) || (v.length >= 4 && w.startsWith(v)))) forms.add(v);
    return [...forms].slice(0, 12);
  });
  const pass = (p) =>
    (maxPrice == null || (p.price != null && p.price <= maxPrice)) &&
    (minPrice == null || (p.price != null && p.price >= minPrice)) &&
    (!inStockOnly || p.inStock !== false) &&
    (!onSaleOnly || (p.compareAt != null && p.price != null && p.compareAt > p.price));

  const scored = [];
  for (let i = 0; i < docs.length; i++) {
    if (!pass(products[i])) continue;
    let score = 0;
    let matched = 0;
    for (const forms of expanded) {
      let best = 0;
      for (const t of forms) {
        const f = docs[i].tf.get(t);
        if (!f) continue;
        const idf = Math.log(1 + (N - df.get(t) + 0.5) / (df.get(t) + 0.5));
        const s = idf * ((f * 2.4) / (f + 1.4 * (0.25 + (0.75 * docs[i].len) / avg))) * (t === forms[0] ? 1 : 0.85);
        if (s > best) best = s;
      }
      if (best > 0) matched++;
      score += best;
    }
    if (q.length && !matched) continue;
    // Products that match every word of the query rank above partial matches.
    if (q.length > 1) score *= 0.6 + (0.4 * matched) / q.length;
    if (products[i].inStock === false) score *= 0.7;
    const discount = products[i].compareAt && products[i].price != null ? 1 - products[i].price / products[i].compareAt : 0;
    scored.push({ i, score: q.length ? score : (products[i].inStock === false ? 0 : 1) + (onSaleOnly ? discount : 0) });
  }
  scored.sort((a, b) => b.score - a.score);
  // Drop weak tail matches once we have strong ones.
  const top = scored[0]?.score || 0;
  const good = q.length ? scored.filter((s) => s.score >= top * 0.18) : scored;
  return { total: good.length, results: good.slice(0, Math.max(1, Math.min(limit, 24))).map((s) => products[s.i]) };
}

/**
 * Products that go well with this one: things used for the same purpose (shared tags/name words)
 * from a *different* category, so boots suggest socks and a rain jacket, not other boots.
 */
export function relatedProducts(products, id, limit = 4) {
  const base = getProduct(products, id);
  if (!base) return [];
  const catOf = (p) => String(p.category || "").toLowerCase().trim();
  const catWords = (p) => new Set(tokenize(p.category));
  const theme = (p) => {
    const cw = catWords(p);
    return new Set(tokenize(`${(p.tags || []).join(" ")} ${p.name}`).filter((w) => !cw.has(w)));
  };
  const baseTheme = theme(base);
  const manyBrands = new Set(products.map((p) => p.brand).filter(Boolean)).size > 1;
  return products
    .filter((p) => p.id !== base.id && p.inStock !== false && !/gift ?card/i.test(`${p.name} ${p.category}`))
    .map((p) => {
      const shared = [...theme(p)].filter((w) => baseTheme.has(w)).length;
      let s = shared + (catOf(p) && catOf(p) === catOf(base) ? -1 : 1.5);
      if (manyBrands && p.brand && p.brand === base.brand) s += 0.5;
      return { p, s, shared };
    })
    .filter((x) => x.shared > 0 && x.s > 1)
    .sort((a, b) => b.s - a.s)
    .slice(0, limit)
    .map((x) => x.p);
}

/** The product a visitor is looking at, matched by page URL. */
export function productForPage(products, pageUrl) {
  if (!products?.length || !pageUrl) return null;
  let path;
  try {
    path = new URL(pageUrl).pathname.replace(/\/$/, "").toLowerCase();
  } catch {
    return null;
  }
  if (!path || path === "") return null;
  return (
    products.find((p) => {
      try {
        return new URL(p.url).pathname.replace(/\/$/, "").toLowerCase() === path;
      } catch {
        return false;
      }
    }) || null
  );
}

export function formatPrice(price, currency) {
  if (price == null) return "";
  try {
    return new Intl.NumberFormat("en-US", { style: "currency", currency: currency || "USD", maximumFractionDigits: price % 1 ? 2 : 0 }).format(price);
  } catch {
    return `${price}`;
  }
}

/** Short summary for the system prompt: what the store sells. */
export function catalogSummary(catalog) {
  const ps = catalog?.products || [];
  if (!ps.length) return "";
  const cats = new Map();
  for (const p of ps) {
    const c = (p.category || "").split(/[,>|/]/)[0].trim();
    if (c) cats.set(c, (cats.get(c) || 0) + 1);
  }
  const prices = ps.map((p) => p.price).filter((x) => x != null).sort((a, b) => a - b);
  const topCats = [...cats.entries()].sort((a, b) => b[1] - a[1]).slice(0, 15).map(([c, n]) => `${c} (${n})`);
  const brands = [...new Set(ps.map((p) => p.brand).filter(Boolean))].slice(0, 12);
  return [
    `${ps.length} products${ps.filter((p) => p.inStock === false).length ? `, ${ps.filter((p) => p.inStock === false).length} currently out of stock` : ""}.`,
    topCats.length ? `Main categories: ${topCats.join(", ")}.` : "",
    brands.length > 1 ? `Brands: ${brands.join(", ")}.` : "",
    prices.length ? `Prices from ${formatPrice(prices[0], catalog.currency)} to ${formatPrice(prices[prices.length - 1], catalog.currency)}.` : "",
  ].filter(Boolean).join(" ");
}

/** The fields the chat widget needs to draw a product card. */
export function productCard(p) {
  return {
    id: p.id,
    name: p.name,
    url: p.url,
    image: p.image,
    price: p.price,
    compareAt: p.compareAt,
    currency: p.currency,
    inStock: p.inStock,
    brand: p.brand,
    // Only Shopify variants can be put in the cart straight from the chat; other stores pick options on the product page.
    variants:
      p.cart?.platform === "shopify"
        ? (p.variants || []).filter((v) => v.title && v.id).slice(0, 40).map((v) => ({ id: v.id, title: v.title, price: v.price, inStock: v.inStock }))
        : [],
    hasOptions: (p.variants || []).length > 1,
    cart: p.cart || null,
  };
}

/** Compact product line for Claude (keeps tool results small). */
export function productBrief(p) {
  const variantTitles = (p.variants || []).map((v) => v.title).filter(Boolean);
  return {
    id: p.id,
    name: p.name,
    price: p.price == null ? "see site" : formatPrice(p.price, p.currency),
    ...(p.compareAt ? { was: formatPrice(p.compareAt, p.currency) } : {}),
    in_stock: p.inStock == null ? "unknown" : p.inStock,
    ...(p.brand ? { brand: p.brand } : {}),
    ...(p.category ? { category: p.category } : {}),
    ...(variantTitles.length ? { options: variantTitles.slice(0, 12).join(" | ") + (variantTitles.length > 12 ? " | …" : "") } : {}),
    summary: (p.description || "").slice(0, 160),
  };
}

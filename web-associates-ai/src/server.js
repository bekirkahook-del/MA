// Web Associates AI: HTTP server (no framework, Node 22+).
//   Public:  /widget.js, /api/bots/:id/config, /api/chat (SSE), /api/lead, /api/feedback
//   Pages:   /admin (dashboard), /demo/:botId (test page), /preview/:prospectId (free revamped site)
//   Admin:   /admin/api/*  (password protected)
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";
import { db, newId, flushAll, initStore, storeMode } from "./store.js";
import { crawlSite, normalizeUrl } from "./crawler.js";
import { buildChunks } from "./search.js";
import { buildCatalog, catalogSummary, productBrief, formatPrice } from "./catalog.js";
import { streamChat, analyzeBusiness, aiStatus } from "./ai.js";
import { renderSite, accessibleBrand } from "./sitebuilder.js";
import { OFFER, AGENCY, withEmailFooter, planById } from "./offer.js";
import { handleSample } from "./dev-samples.js";
import { checkDraft, unwrapLinks, DAILY_SEND_LIMIT } from "./deliverability.js";
import { auditSeo, applyLocation, buildSeoKit } from "./seo.js";
import { isDefaultPassword, adminAllowed, startupProblem, safeWebUrl } from "./security.js";
import { nextFollowup, followupDraft, monthlyReport, revenueSummary, planPrice } from "./sales.js";

const here = path.dirname(fileURLToPath(import.meta.url));
const PUBLIC_DIR = path.join(here, "..", "public");
const PORT = Number(process.env.PORT || 8787);
const PUBLIC_URL = (process.env.PUBLIC_URL || `http://localhost:${PORT}`).replace(/\/$/, "");
const ADMIN_PASSWORD = process.env.ADMIN_PASSWORD || "change-me";
{
  // Refuse to run on a public address with a default admin password.
  const problem = startupProblem({ password: ADMIN_PASSWORD, publicUrl: PUBLIC_URL });
  if (problem) {
    console.error(`\n  Not starting: ${problem}\n`);
    process.exit(1);
  }
}
const ADMIN_TOKEN = crypto.createHash("sha256").update(`wa-admin:${ADMIN_PASSWORD}`).digest("hex");

// ---------------------------------------------------------------- helpers
function send(res, status, body, headers = {}) {
  const isObj = typeof body === "object" && !Buffer.isBuffer(body);
  res.writeHead(status, {
    "content-type": isObj ? "application/json; charset=utf-8" : "text/plain; charset=utf-8",
    "x-content-type-options": "nosniff",
    ...headers,
  });
  res.end(isObj ? JSON.stringify(body) : body);
}

async function readJson(req, limit = 200_000) {
  let size = 0;
  const parts = [];
  for await (const c of req) {
    size += c.length;
    if (size > limit) throw Object.assign(new Error("Body too large"), { status: 413 });
    parts.push(c);
  }
  if (!parts.length) return {};
  try {
    return JSON.parse(Buffer.concat(parts).toString("utf8"));
  } catch {
    throw Object.assign(new Error("Invalid JSON"), { status: 400 });
  }
}

const MIME = { ".js": "application/javascript; charset=utf-8", ".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml", ".png": "image/png", ".ico": "image/x-icon" };
function serveFile(res, file, extraHeaders = {}) {
  const full = path.join(PUBLIC_DIR, file);
  if (!full.startsWith(PUBLIC_DIR) || !fs.existsSync(full)) return send(res, 404, "Not found");
  res.writeHead(200, { "content-type": MIME[path.extname(full)] || "application/octet-stream", ...extraHeaders });
  fs.createReadStream(full).pipe(res);
}

function cors(req, res) {
  const origin = req.headers.origin;
  res.setHeader("access-control-allow-origin", origin || "*");
  res.setHeader("vary", "origin");
  res.setHeader("access-control-allow-methods", "GET,POST,OPTIONS");
  res.setHeader("access-control-allow-headers", "content-type");
  res.setHeader("access-control-max-age", "86400");
}

// A bot can be locked to its client's domains; our own preview/demo pages are always allowed.
function originAllowed(bot, req) {
  const list = (bot.allowedOrigins || []).filter(Boolean);
  if (!list.length) return true;
  const origin = req.headers.origin;
  if (!origin) return true;
  let host;
  try {
    host = new URL(origin).hostname.replace(/^www\./, "");
  } catch {
    return false;
  }
  if (host === new URL(PUBLIC_URL).hostname) return true;
  return list.some((d) => {
    const dom = d.replace(/^https?:\/\//, "").replace(/^www\./, "").replace(/\/.*$/, "").toLowerCase();
    return host === dom || host.endsWith(`.${dom}`);
  });
}

// Simple sliding-window rate limit per key.
const hits = new Map();
function rateLimited(key, max, windowMs) {
  const now = Date.now();
  const arr = (hits.get(key) || []).filter((t) => now - t < windowMs);
  arr.push(now);
  hits.set(key, arr);
  return arr.length > max;
}
setInterval(() => hits.clear(), 10 * 60 * 1000).unref();

// Only trust X-Forwarded-For behind a reverse proxy you control (set TRUST_PROXY=1); otherwise anyone
// could fake the header to dodge rate limits.
const TRUST_PROXY = Boolean(process.env.TRUST_PROXY);
function clientIp(req) {
  if (TRUST_PROXY) {
    const fwd = String(req.headers["x-forwarded-for"] || "").split(",").map((x) => x.trim()).filter(Boolean);
    if (fwd.length) return fwd[fwd.length - 1];
  }
  return req.socket.remoteAddress || "?";
}

// Per-bot daily message budget (separate from the short-window limiter, which is cleared every 10 minutes).
const daily = new Map();
function overDailyLimit(botId, limit) {
  const key = `${botId}:${new Date().toISOString().slice(0, 10)}`;
  const n = (daily.get(key) || 0) + 1;
  daily.set(key, n);
  if (daily.size > 5000) for (const k of daily.keys()) if (!k.endsWith(new Date().toISOString().slice(0, 10))) daily.delete(k);
  return n > limit;
}

function isAdmin(req) {
  // With the default password the cookie value is guessable, so only this machine may use it.
  if (!adminAllowed({ password: ADMIN_PASSWORD, req })) return false;
  const cookie = req.headers.cookie || "";
  const m = cookie.match(/(?:^|;\s*)wa_admin=([a-f0-9]{64})/);
  if (!m) return false;
  return crypto.timingSafeEqual(Buffer.from(m[1]), Buffer.from(ADMIN_TOKEN));
}

// The parts of a bot that the public widget is allowed to see.
function publicConfig(bot) {
  return {
    id: bot.id,
    businessName: bot.businessName,
    botName: bot.botName,
    greeting: bot.greeting,
    quickReplies: bot.quickReplies || [],
    color: bot.color,
    position: bot.position || "right",
    avatar: bot.avatar || null,
    teaser: bot.teaser ?? true,
    contact: {
      phone: bot.contact?.phone || "",
      bookingUrl: bot.contact?.bookingUrl || "",
    },
    leadCapture: bot.leadCapture !== false,
    branding: bot.branding !== false,
    agency: AGENCY.name,
    shop: shopConfig(bot),
  };
}

// The visitor's current cart, as read by the widget from the store (Shopify /cart.js). Untrusted: trimmed hard.
function sanitizeCart(cart) {
  if (!Array.isArray(cart)) return [];
  return cart.slice(0, 20).map((i) => ({
    title: String(i?.title || "").slice(0, 120),
    quantity: Math.min(Math.max(parseInt(i?.quantity, 10) || 1, 1), 999),
    price: Number.isFinite(Number(i?.price)) ? Number(i.price) : null,
    currency: String(i?.currency || "").slice(0, 3),
  })).filter((i) => i.title);
}

function shopConfig(bot) {
  const cat = bot.catalog;
  if (!cat?.products?.length) return null;
  let origin = "";
  try { origin = new URL(bot.siteUrl).origin; } catch {}
  const platform = cat.source === "shopify-feed" ? "shopify" : cat.source === "woocommerce-api" ? "woocommerce" : "other";
  return {
    platform,
    origin,
    currency: cat.currency || "",
    cartUrl: origin ? `${origin}${platform === "woocommerce" ? "/cart/" : "/cart"}` : "",
    checkoutUrl: origin ? `${origin}${platform === "woocommerce" ? "/checkout/" : "/checkout"}` : "",
  };
}

// ---------------------------------------------------------------- bots
function makeBot({ name, url, analysis, crawl, catalog = null, kind = "client", prospectId = null }) {
  const host = crawl?.finalUrl ? new URL(crawl.finalUrl).hostname : "";
  const bot = {
    id: newId("bot"),
    kind, // "client" (paying, installed) or "prospect" (free preview)
    prospectId,
    businessName: analysis?.businessName || name || host || "Our business",
    siteUrl: crawl?.finalUrl || url || "",
    botName: analysis?.chatbot?.botName || "Assistant",
    greeting: analysis?.chatbot?.greeting || "Hi! How can I help you today?",
    quickReplies: (analysis?.chatbot?.quickReplies || []).slice(0, 4),
    summary: analysis?.summaryForChatbot || "",
    instructions: "",
    contact: { phone: "", email: "", address: "", hours: "", bookingUrl: "", ...(analysis?.contact || {}) },
    color: accessibleBrand(analysis?.revamp?.brandColorHex || "#2457ff"),
    position: "right",
    teaser: true,
    leadCapture: true,
    branding: true,
    notifyEmail: "",
    allowedOrigins: host ? [host.replace(/^www\./, "")] : [],
    chunks: crawl?.ok ? buildChunks(crawl.pages) : [],
    catalog: catalog?.products?.length ? catalog : null,
    pagesIndexed: crawl?.pages?.length || 0,
    lastCrawledAt: crawl?.ok ? new Date().toISOString() : null,
    dailyLimit: 1000,
    createdAt: new Date().toISOString(),
  };
  return db.insert("bots", bot);
}

async function createClientBot({ url, name }) {
  const crawl = url ? await crawlSite(url) : null;
  if (url && !crawl.ok) throw Object.assign(new Error(`Couldn't read that website (${crawl.reason}).`), { status: 422 });
  const catalog = crawl ? await buildCatalog(crawl) : null;
  if (crawl) crawl.seo = await safeSeoAudit(crawl);
  const analysis = crawl ? await analyzeBusiness(crawl, { businessName: name, previewUrl: PUBLIC_URL, catalog }) : null;
  const bot = makeBot({ name, url, analysis, crawl, catalog, kind: "client" });
  if (crawl && analysis) db.update("bots", bot.id, { seo: seoRecord(crawl, analysis) });
  return db.get("bots", bot.id);
}

async function safeSeoAudit(crawl) {
  try {
    return await auditSeo(crawl);
  } catch (err) {
    console.error("[seo] audit failed:", err.message);
    return null;
  }
}

// What the SEO tab needs later without re-running the AI analysis.
function seoRecord(crawl, analysis) {
  const A = analysis;
  return {
    audit: applyLocation(crawl.seo, crawl, A.location),
    analysis: {
      businessName: A.businessName, industry: A.industry, location: A.location, oneLiner: A.oneLiner,
      summaryForChatbot: A.summaryForChatbot, services: A.services, contact: A.contact, revamp: { faq: A.revamp?.faq || [] },
    },
    facts: { logo: crawl.facts.logo, ogImage: crawl.facts.ogImage, socials: crawl.facts.socials || [] },
  };
}

function siteRoot(u) {
  try {
    return `${new URL(u).origin}/`;
  } catch {
    return "";
  }
}

async function recrawlBot(bot) {
  const crawl = await crawlSite(bot.siteUrl);
  if (!crawl.ok) throw Object.assign(new Error(`Couldn't read the website (${crawl.reason}).`), { status: 422 });
  const catalog = await buildCatalog(crawl);
  db.update("bots", bot.id, {
    chunks: buildChunks(crawl.pages),
    pagesIndexed: crawl.pages.length,
    // Keep the old catalog if the store's feed was briefly unavailable.
    catalog: catalog.products.length ? catalog : bot.catalog || null,
    lastCrawledAt: new Date().toISOString(),
  });
  // Refresh the SEO audit too; the business facts behind the kit stay as analyzed.
  crawl.seo = await safeSeoAudit(crawl);
  if (!crawl.seo) return;
  if (bot.seo?.analysis) {
    db.update("bots", bot.id, { seo: { ...bot.seo, audit: applyLocation(crawl.seo, crawl, bot.seo.analysis.location), facts: { ...bot.seo.facts, socials: crawl.facts.socials || [] } } });
  } else {
    // Bots made before the SEO tab existed: build the kit from what the bot already knows.
    const summary = bot.summary || "";
    db.update("bots", bot.id, {
      seo: seoRecord(crawl, {
        businessName: bot.businessName, industry: "", location: "",
        oneLiner: summary.split(/(?<=\.)\s/)[0] || `${bot.businessName}.`,
        summaryForChatbot: summary, services: [], contact: bot.contact, revamp: { faq: [] },
      }),
    });
  }
}

// ---------------------------------------------------------------- leads
async function saveLead(bot, conv, lead, source) {
  const row = db.insert("leads", {
    id: newId("lead"),
    botId: bot.id,
    businessName: bot.businessName,
    conversationId: conv?.id || null,
    ...lead,
    page: conv?.page?.url || "",
    source,
    status: "new",
    createdAt: new Date().toISOString(),
  });
  if (conv) db.update("conversations", conv.id, { leadId: row.id });
  const hook = process.env.LEAD_WEBHOOK_URL;
  if (hook) {
    const transcript = (conv?.messages || []).map((m) => `${m.role === "user" ? "Visitor" : "Bot"}: ${m.text}`).join("\n");
    fetch(hook, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({
        text: `New lead for ${bot.businessName}: ${lead.name} · ${lead.phone || ""} ${lead.email || ""} · ${lead.need || ""}`,
        lead: row,
        transcript,
      }),
    }).catch((e) => console.error("[lead webhook]", e.message));
  }
  return row;
}

// ---------------------------------------------------------------- prospects
const EMAIL_STATUSES = ["draft", "sent", "replied", "claimed", "won", "lost"];

// A prospect said yes on their preview page: record it and ping the agency right away.
function notifyAgency(text, data) {
  const hook = process.env.AGENCY_WEBHOOK_URL || process.env.LEAD_WEBHOOK_URL;
  if (!hook) return;
  fetch(hook, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ text, ...data }) })
    .catch((e) => console.error("[agency webhook]", e.message));
}

const prospectQueue = [];
let activeJobs = 0;
const MAX_JOBS = 2;

function enqueueProspect(id) {
  prospectQueue.push(id);
  pumpQueue();
}
function pumpQueue() {
  while (activeJobs < MAX_JOBS && prospectQueue.length) {
    const id = prospectQueue.shift();
    activeJobs++;
    processProspect(id)
      .catch((err) => {
        console.error("[prospect]", id, err);
        db.update("prospects", id, { status: "error", error: err.message });
      })
      .finally(() => {
        activeJobs--;
        pumpQueue();
      });
  }
}

async function processProspect(id) {
  const p = db.get("prospects", id);
  if (!p) return;
  // Rule: no website → skip this business entirely.
  if (!p.url) return db.update("prospects", id, { status: "skipped", note: "No website: skipped." });
  db.update("prospects", id, { status: "crawling", note: "Reading their website…" });
  const crawl = await crawlSite(p.url, {
    onProgress: (n, nProducts) => db.update("prospects", id, { note: `Reading their website… ${n} pages${nProducts ? `, ${nProducts} products` : ""}` }),
  });
  if (!crawl.ok) {
    // Domain doesn't resolve / nothing answers → treat as "no website" and skip.
    // The site answered but refused us (403, 5xx…) → they DO have a site: flag it for a retry or a manual look.
    const dead = ["unreachable", "invalid-url", "http-404", "http-410"].includes(crawl.reason);
    return db.update("prospects", id, {
      status: dead ? "skipped" : "error",
      note: dead
        ? "No working website found: skipped."
        : `Their site turns away automated readers (${crawl.reason}). Open it yourself and decide whether to pitch them.`,
    });
  }
  db.update("prospects", id, { status: "analyzing", note: "Studying the business and writing the new site…" });
  const catalog = await buildCatalog(crawl);
  crawl.seo = await safeSeoAudit(crawl);
  const previewUrl = `${PUBLIC_URL}/preview/${id}`;
  const analysis = await analyzeBusiness(crawl, { businessName: p.businessName, previewUrl, contactName: p.contactName, catalog });
  const bot = makeBot({ name: p.businessName, url: p.url, analysis, crawl, catalog, kind: "prospect", prospectId: id });
  db.update("prospects", id, {
    status: "ready",
    note: analysis.source === "claude" ? "Ready to send." : "Ready (basic mode: connect Claude for a sharper pitch).",
    businessName: analysis.businessName,
    botId: bot.id,
    previewUrl,
    analysis,
    facts: { logo: crawl.facts.logo, ogImage: crawl.facts.ogImage, emails: crawl.facts.emails, phones: crawl.facts.phones, socials: crawl.facts.socials || [] },
    seo: applyLocation(crawl.seo, crawl, analysis.location),
    audit: { ...crawl.audit, products: catalog.products.length, storePlatform: catalog.products.length ? catalog.platform : null },
    email: {
      // On a retry p.email is the previous draft object; keep the address that was in it.
      to: previousAddress(p.email) || crawl.facts.emails[0] || "",
      subject: analysis.email.subject,
      body: withEmailFooter(analysis.email.body),
    },
    readyAt: new Date().toISOString(),
  });
}

function previousAddress(email) {
  let v = email;
  for (let i = 0; i < 5 && v && typeof v === "object"; i++) v = v.to;
  return typeof v === "string" ? v : "";
}

function parseProspectLines(text) {
  // One business per line: "Name, website, email, contact name" (website/email/contact optional).
  return String(text || "")
    .split(/\r?\n/)
    .map((l) => l.trim())
    .filter((l) => l && !/^name\s*,/i.test(l))
    .map((line) => {
      const cells = line.split(/\t|,(?=(?:[^"]*"[^"]*")*[^"]*$)/).map((c) => c.replace(/^"|"$/g, "").trim());
      const out = { businessName: "", url: "", email: "", contactName: "" };
      for (const c of cells) {
        if (!c) continue;
        if (!out.email && /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(c)) out.email = c;
        else if (!out.url && !c.includes(" ") && (/^https?:\/\/\S+$/i.test(c) || /^([a-z0-9-]+\.)+[a-z]{2,}(\/\S*)?$/i.test(c))) out.url = c;
        else if (!out.businessName) out.businessName = c;
        else if (!out.contactName) out.contactName = c;
      }
      return out;
    })
    .filter((r) => r.businessName || r.url);
}

// Resume prospects that were mid-flight when the server stopped. Runs once the data is loaded.
function resumeProspects() {
  for (const p of db.all("prospects")) {
    if (["queued", "crawling", "analyzing"].includes(p.status)) {
      db.update("prospects", p.id, { status: "queued", note: "Waiting in line…" });
      enqueueProspect(p.id);
    }
  }
}

// ---------------------------------------------------------------- stats
function stats(botId) {
  const since = Date.now() - 7 * 864e5;
  const convs = db.find("conversations", (c) => !botId || c.botId === botId);
  const leads = db.find("leads", (l) => !botId || l.botId === botId);
  const msgs = convs.reduce((s, c) => s + c.messages.filter((m) => m.role === "user").length, 0);
  const rated = convs.flatMap((c) => c.messages.filter((m) => m.rating));
  const events = convs.flatMap((c) => c.events || []);
  const adds = events.filter((e) => e.type === "add_to_cart");
  const cartValue = {};
  for (const e of adds) if (e.price != null) cartValue[e.currency || "USD"] = Math.round(((cartValue[e.currency || "USD"] || 0) + e.price * (e.quantity || 1)) * 100) / 100;
  const shopConvs = convs.filter((c) => c.messages.some((m) => m.products?.length));
  return {
    productsRecommended: convs.reduce((n, c) => n + c.messages.reduce((k, m) => k + (m.products?.length || 0), 0), 0),
    shoppingConversations: shopConvs.length,
    productClicks: events.filter((e) => e.type === "product_click").length,
    addToCarts: adds.length,
    checkoutClicks: events.filter((e) => e.type === "checkout_click").length,
    cartValue,
    cartValueText: Object.entries(cartValue).map(([c, v]) => formatPrice(v, c)).join(" + ") || formatPrice(0, "USD"),
    conversations: convs.length,
    conversations7d: convs.filter((c) => Date.parse(c.createdAt) > since).length,
    visitorMessages: msgs,
    leads: leads.length,
    leads7d: leads.filter((l) => Date.parse(l.createdAt) > since).length,
    conversionRate: convs.length ? Math.round((leads.length / convs.length) * 1000) / 10 : 0,
    helpfulRate: rated.length ? Math.round((rated.filter((m) => m.rating === "up").length / rated.length) * 100) : null,
    bots: db.find("bots", (b) => b.kind === "client").length,
    prospects: db.all("prospects").length,
    prospectsReady: db.find("prospects", (p) => p.status === "ready").length,
    sentToday: sentTodayCount(),
    dailySendLimit: DAILY_SEND_LIMIT,
  };
}

function topQuestions(botId, n = 10) {
  const counts = new Map();
  for (const c of db.find("conversations", (c) => !botId || c.botId === botId)) {
    for (const m of c.messages) {
      if (m.role !== "user") continue;
      const k = m.text.toLowerCase().replace(/[^\w\s]/g, "").trim().slice(0, 80);
      if (k.length < 4) continue;
      counts.set(k, (counts.get(k) || 0) + 1);
    }
  }
  return [...counts.entries()].sort((a, b) => b[1] - a[1]).slice(0, n).map(([q, count]) => ({ q, count }));
}

const botSummary = (b) => ({
  id: b.id,
  kind: b.kind,
  businessName: b.businessName,
  siteUrl: b.siteUrl,
  botName: b.botName,
  color: b.color,
  pagesIndexed: b.pagesIndexed,
  products: b.catalog?.products?.length || 0,
  lastCrawledAt: b.lastCrawledAt,
  createdAt: b.createdAt,
  conversations: db.find("conversations", (c) => c.botId === b.id).length,
  leads: db.find("leads", (l) => l.botId === b.id).length,
  plan: b.plan || "",
  planName: planById(b.plan)?.name || "",
  billing: b.billing || "",
  monthly: planPrice(b),
});

const EDITABLE = ["businessName", "botName", "greeting", "quickReplies", "summary", "instructions", "contact", "color", "position", "teaser", "leadCapture", "branding", "allowedOrigins", "siteUrl", "dailyLimit", "notifyEmail", "avatar", "plan", "monthly", "billing", "contactName", "clientSince"];

// ---------------------------------------------------------------- routes
async function handle(req, res) {
  const url = new URL(req.url, PUBLIC_URL);
  const p = url.pathname;
  const method = req.method;

  // Hosting health check: answers without touching data or the AI.
  if (p === "/healthz") return send(res, 200, { ok: true });

  // ---- public widget API
  if (p === "/widget.js") {
    cors(req, res);
    return serveFile(res, "widget.js", { "cache-control": "public, max-age=300" });
  }
  if (p.startsWith("/api/")) {
    cors(req, res);
    if (method === "OPTIONS") return send(res, 204, "");
  }

  let m;
  if ((m = p.match(/^\/api\/bots\/([\w]+)\/config$/)) && method === "GET") {
    const bot = db.get("bots", m[1]);
    if (!bot) return send(res, 404, { error: "Unknown bot" });
    if (!originAllowed(bot, req)) return send(res, 403, { error: "This site isn't allowed to use this chatbot." });
    return send(res, 200, publicConfig(bot), { "cache-control": "public, max-age=60" });
  }

  if (p === "/api/chat" && method === "POST") {
    const body = await readJson(req);
    const bot = db.get("bots", String(body.botId || ""));
    if (!bot) return send(res, 404, { error: "Unknown bot" });
    if (!originAllowed(bot, req)) return send(res, 403, { error: "Origin not allowed" });
    const message = String(body.message || "").trim().slice(0, 2000);
    const sessionId = String(body.sessionId || "").slice(0, 64);
    if (!message || !sessionId) return send(res, 400, { error: "message and sessionId are required" });
    const ip = clientIp(req);
    if (rateLimited(`ip:${ip}`, 20, 60_000)) return send(res, 429, { error: "You're sending messages too fast. Please wait a moment." });
    if (overDailyLimit(bot.id, Number(bot.dailyLimit) || 1000)) return send(res, 429, { error: "The assistant is busy right now. Please call or email us instead." });

    let conv = db.find("conversations", (c) => c.botId === bot.id && c.sessionId === sessionId)[0];
    if (!conv) {
      conv = db.insert("conversations", {
        id: newId("conv"),
        botId: bot.id,
        sessionId,
        page: { url: String(body.page?.url || "").slice(0, 500), title: String(body.page?.title || "").slice(0, 200) },
        messages: [],
        leadId: null,
        userAgent: String(req.headers["user-agent"] || "").slice(0, 200),
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString(),
      });
    }
    if (conv.messages.length >= 200) return send(res, 429, { error: "This conversation is very long. Please start a new one with the ↻ button." });
    // Earlier product cards are written into the history so "the second one" still makes sense later.
    const history = conv.messages
      .filter((x) => x.role === "user" || x.role === "assistant")
      .map((x) => ({
        role: x.role,
        text: x.products?.length ? `${x.text}\n[Product cards shown: ${x.products.map((p) => `${p.name} (id ${p.id})`).join("; ")}]` : x.text,
      }));
    // What the visitor did since their last message (clicked, added to cart…), for context.
    const actions = (conv.events || []).filter((e) => !e.seen).slice(-8).map((e) => e.text);
    for (const e of conv.events || []) e.seen = true;
    const cart = sanitizeCart(body.cart);
    const page = { url: String(body.page?.url || "").slice(0, 500), title: String(body.page?.title || "").slice(0, 200) };
    conv.messages.push({ role: "user", text: message, page: page.url, at: new Date().toISOString() });
    conv.updatedAt = new Date().toISOString();
    db.touch("conversations");

    res.writeHead(200, {
      "content-type": "text/event-stream; charset=utf-8",
      "cache-control": "no-cache, no-transform",
      connection: "keep-alive",
      "x-accel-buffering": "no",
    });
    // Stop paying for an answer nobody will read if the visitor closes the page.
    const abort = new AbortController();
    res.on("close", () => { if (!res.writableEnded) abort.abort(); });
    const emit = (ev) => { if (!res.destroyed) res.write(`data: ${JSON.stringify(ev)}\n\n`); };
    let reply = "";
    let sources = [];
    const shownProducts = [];
    const msgId = newId("msg");
    emit({ type: "start", id: msgId });
    try {
      for await (const ev of streamChat({
        bot,
        history,
        message,
        page,
        cart,
        actions,
        signal: abort.signal,
        saveLead: (lead) => saveLead(bot, conv, lead, "chat"),
      })) {
        if (ev.type === "text") reply += ev.text;
        if (ev.type === "sources") sources = ev.sources;
        if (ev.type === "products") shownProducts.push(...ev.products.map((p) => ({ id: p.id, name: p.name, price: p.price, currency: p.currency })));
        if (ev.type === "error") reply = reply || ev.message;
        emit(ev);
        if (res.destroyed) break;
      }
    } catch (err) {
      console.error("[chat]", err);
      emit({ type: "error", message: "Something went wrong. Please try again." });
    }
    if (reply || shownProducts.length) {
      conv.messages.push({ id: msgId, role: "assistant", text: reply, sources, ...(shownProducts.length ? { products: shownProducts } : {}), at: new Date().toISOString() });
      conv.updatedAt = new Date().toISOString();
      db.touch("conversations");
    }
    emit({ type: "done" });
    return res.end();
  }

  if (p === "/api/claim" && method === "POST") {
    const body = await readJson(req);
    const pr = db.get("prospects", String(body.prospectId || ""));
    if (!pr || pr.status !== "ready") return send(res, 404, { error: "This preview isn't available any more." });
    if (rateLimited(`claim:${clientIp(req)}`, 5, 600_000)) return send(res, 429, { error: "Too many submissions. Please try again later." });
    const s = (v, n = 300) => String(v || "").trim().slice(0, n);
    const plan = planById(s(body.plan, 40)) || planById("free");
    const claim = { plan: plan.id, planName: plan.name, name: s(body.name, 120), email: s(body.email, 200), phone: s(body.phone, 40), note: s(body.note, 1000), at: new Date().toISOString() };
    if (!claim.name || (!claim.email && !claim.phone)) return send(res, 400, { error: "Please add your name and an email or phone." });
    if (claim.email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(claim.email)) return send(res, 400, { error: "That email address doesn't look right." });
    db.update("prospects", pr.id, { claim, emailStatus: ["won", "lost"].includes(pr.emailStatus) ? pr.emailStatus : "claimed" });
    notifyAgency(`🎉 ${pr.businessName} claimed their site (${plan.name}): ${claim.name} · ${claim.phone} ${claim.email}${claim.note ? ` · "${claim.note}"` : ""}`, { type: "claim", prospectId: pr.id, businessName: pr.businessName, claim });
    const payLink = plan.payLink ? safeWebUrl(plan.payLink) : "";
    return send(res, 200, { ok: true, planName: plan.name, payLink: payLink || null });
  }

  if (p === "/api/lead" && method === "POST") {
    const body = await readJson(req);
    const bot = db.get("bots", String(body.botId || ""));
    if (!bot) return send(res, 404, { error: "Unknown bot" });
    if (!originAllowed(bot, req)) return send(res, 403, { error: "Origin not allowed" });
    if (rateLimited(`lead:${clientIp(req)}`, 5, 600_000)) return send(res, 429, { error: "Too many submissions." });
    const s = (v, n = 300) => String(v || "").trim().slice(0, n);
    const lead = { name: s(body.name, 120), email: s(body.email, 200), phone: s(body.phone, 40), need: s(body.need, 1000) };
    if (!lead.name || (!lead.email && !lead.phone)) return send(res, 400, { error: "Please add your name and a phone or email." });
    const conv = db.find("conversations", (c) => c.botId === bot.id && c.sessionId === String(body.sessionId || ""))[0];
    await saveLead(bot, conv, lead, "form");
    return send(res, 200, { ok: true });
  }

  // Shopping events from the widget: product clicks, add-to-cart, checkout clicks.
  if (p === "/api/event" && method === "POST") {
    const body = await readJson(req, 10_000);
    const bot = db.get("bots", String(body.botId || ""));
    if (!bot) return send(res, 404, { error: "Unknown bot" });
    if (!originAllowed(bot, req)) return send(res, 403, { error: "Origin not allowed" });
    if (rateLimited(`event:${clientIp(req)}`, 60, 60_000)) return send(res, 429, { error: "Too many events" });
    const type = String(body.type || "");
    if (!["product_click", "add_to_cart", "checkout_click"].includes(type)) return send(res, 400, { error: "Unknown event" });
    const conv = db.find("conversations", (c) => c.botId === bot.id && c.sessionId === String(body.sessionId || ""))[0];
    if (!conv) return send(res, 404, { error: "Unknown conversation" });
    const product = (bot.catalog?.products || []).find((x) => x.id === String(body.productId || ""));
    const variant = product?.variants?.find((v) => v.id && v.id === String(body.variantId || ""));
    const price = variant?.price ?? product?.price ?? null;
    const quantity = Math.min(Math.max(parseInt(body.quantity, 10) || 1, 1), 99);
    const name = product ? `${product.name}${variant?.title ? ` (${variant.title})` : ""}` : "a product";
    const text = { product_click: `Opened ${name}`, add_to_cart: `Added ${name} to the cart`, checkout_click: "Went to checkout" }[type];
    conv.events = (conv.events || []).slice(-99);
    conv.events.push({ type, productId: product?.id || null, variantId: variant?.id || null, price, currency: product?.currency || bot.catalog?.currency || "", quantity, text, at: new Date().toISOString() });
    conv.updatedAt = new Date().toISOString();
    db.touch("conversations");
    return send(res, 200, { ok: true });
  }

  if (p === "/api/feedback" && method === "POST") {
    const body = await readJson(req, 10_000);
    const conv = db.find("conversations", (c) => c.botId === body.botId && c.sessionId === body.sessionId)[0];
    const msg = conv?.messages.find((x) => x.id === body.messageId);
    if (!msg) return send(res, 404, { error: "Not found" });
    msg.rating = body.rating === "down" ? "down" : "up";
    db.touch("conversations");
    return send(res, 200, { ok: true });
  }

  // ---- pages
  if ((m = p.match(/^\/preview\/([\w]+)$/))) {
    const pr = db.get("prospects", m[1]);
    if (!pr || pr.status !== "ready") return send(res, 404, "Preview not found", { "content-type": "text/html" });
    db.update("prospects", pr.id, { views: (pr.views || 0) + 1, lastViewedAt: new Date().toISOString() });
    const bot = db.get("bots", pr.botId);
    const html = renderSite({ analysis: pr.analysis, facts: pr.facts, botId: pr.botId, baseUrl: PUBLIC_URL, prospectId: pr.id, products: bot?.catalog?.products || [], siteUrl: siteRoot(pr.url), preview: true });
    return send(res, 200, html, { "content-type": "text/html; charset=utf-8", "x-robots-tag": "noindex, nofollow" });
  }
  if ((m = p.match(/^\/demo\/([\w]+)$/))) {
    const bot = db.get("bots", m[1]);
    if (!bot) return send(res, 404, "Not found");
    return send(res, 200, demoPage(bot), { "content-type": "text/html; charset=utf-8", "x-robots-tag": "noindex, nofollow" });
  }
  // Dev only: a fictional old-style business site to test the crawler and pipeline against.
  if (process.env.ALLOW_LOCAL_CRAWL && (m = p.match(/^\/sample-business\/([\w-]+\.html)?$/))) {
    const file = path.join(here, "..", "test", "sample-business", m[1] || "index.html");
    if (!fs.existsSync(file)) return send(res, 404, "Not found");
    return send(res, 200, fs.readFileSync(file, "utf8"), { "content-type": "text/html; charset=utf-8" });
  }
  if (process.env.ALLOW_LOCAL_CRAWL && (await handleSample(req, res, url))) return;
  if (p === "/" || p === "/admin" || p === "/admin/") return serveFile(res, "admin.html", { "cache-control": "no-store" });
  if (p === "/admin.js" || p === "/admin.css") return serveFile(res, p.slice(1), { "cache-control": "no-store" });

  // ---- admin API
  if (p === "/admin/api/login" && method === "POST") {
    const body = await readJson(req);
    if (rateLimited(`login:${clientIp(req)}`, 10, 600_000)) return send(res, 429, { error: "Too many attempts" });
    if (!adminAllowed({ password: ADMIN_PASSWORD, req })) {
      return send(res, 403, { error: "The admin password is still the default. Set ADMIN_PASSWORD in .env; until then the dashboard only opens on the computer running the server." });
    }
    const given = crypto.createHash("sha256").update(`wa-admin:${String(body.password || "")}`).digest("hex");
    if (!crypto.timingSafeEqual(Buffer.from(given), Buffer.from(ADMIN_TOKEN))) return send(res, 401, { error: "Wrong password" });
    const secure = PUBLIC_URL.startsWith("https") ? "; Secure" : "";
    return send(res, 200, { ok: true }, { "set-cookie": `wa_admin=${ADMIN_TOKEN}; HttpOnly; SameSite=Strict; Path=/; Max-Age=2592000${secure}` });
  }
  if (p.startsWith("/admin/api/")) {
    if (!isAdmin(req)) return send(res, 401, { error: "Login required" });
    return adminApi(req, res, p.slice("/admin/api".length), method, url);
  }

  return send(res, 404, "Not found");
}

// Everything the SEO tab needs for a prospect (rebuilt site) or a client bot (their own site).
function seoSource(kind, id) {
  if (kind === "prospects") {
    const pr = db.get("prospects", id);
    if (!pr?.analysis) return null;
    const bot = pr.botId ? db.get("bots", pr.botId) : null;
    const products = bot?.catalog?.products || [];
    const siteUrl = siteRoot(pr.url);
    return {
      audit: pr.seo || null,
      analysis: pr.analysis,
      facts: pr.facts,
      products,
      siteUrl,
      updated: pr.readyAt,
      // The finished site, ready to put live on their domain: indexable, canonical to their domain.
      html: () => renderSite({ analysis: pr.analysis, facts: pr.facts, botId: pr.botId, baseUrl: PUBLIC_URL, prospectId: pr.id, products, siteUrl, preview: false }),
    };
  }
  const bot = db.get("bots", id);
  if (!bot?.seo?.analysis) return null;
  return { audit: bot.seo.audit, analysis: bot.seo.analysis, facts: bot.seo.facts, products: bot.catalog?.products || [], siteUrl: siteRoot(bot.siteUrl), updated: bot.lastCrawledAt };
}

// Times of emails marked sent, and the bodies sent in the last day (minus one prospect).
// Every email marked sent: pitches and follow-ups.
function allSendTimes() {
  return db.all("prospects").flatMap((x) => [x.sentAt, ...(x.followups || []).map((f) => f.sentAt)])
    .map((t) => Date.parse(t || "")).filter(Number.isFinite);
}

function sendHistory(excludeId) {
  const sent = db.find("prospects", (x) => x.sentAt);
  const day = Date.now() - 24 * 3600 * 1000;
  return {
    sentTimes: allSendTimes(),
    otherBodies: sent.filter((x) => x.id !== excludeId && Date.parse(x.sentAt) > day && x.email?.body).map((x) => x.email.body),
  };
}

function sentTodayCount() {
  const start = new Date();
  start.setHours(0, 0, 0, 0);
  return allSendTimes().filter((t) => t >= start.getTime()).length;
}

async function adminApi(req, res, p, method, url) {
  let m;
  if (p === "/logout" && method === "POST") return send(res, 200, { ok: true }, { "set-cookie": "wa_admin=; Path=/; Max-Age=0" });
  if (p === "/status") {
    return send(res, 200, {
      ai: aiStatus(),
      publicUrl: PUBLIC_URL,
      agency: AGENCY,
      offer: OFFER,
      passwordIsDefault: isDefaultPassword(ADMIN_PASSWORD),
      stats: stats(),
      revenue: revenueSummary(db.all("bots"), db.all("prospects")),
      topQuestions: topQuestions(null, 8),
    });
  }

  // Bots
  if (p === "/bots" && method === "GET") {
    const kind = url.searchParams.get("kind");
    return send(res, 200, db.find("bots", (b) => !kind || b.kind === kind).map(botSummary).reverse());
  }
  if (p === "/bots" && method === "POST") {
    const body = await readJson(req);
    const site = body.url ? normalizeUrl(body.url) : null;
    if (body.url && !site) return send(res, 400, { error: "That doesn't look like a valid public website address." });
    const bot = await createClientBot({ url: site, name: String(body.name || "").slice(0, 120) });
    return send(res, 201, botSummary(bot));
  }
  if ((m = p.match(/^\/bots\/([\w]+)$/))) {
    const bot = db.get("bots", m[1]);
    if (!bot) return send(res, 404, { error: "Not found" });
    if (method === "GET") {
      const { chunks, catalog, ...rest } = bot;
      const shownCount = new Map();
      const addedCount = new Map();
      for (const c of db.find("conversations", (c) => c.botId === bot.id)) {
        for (const m of c.messages) for (const x of m.products || []) shownCount.set(x.id, (shownCount.get(x.id) || 0) + 1);
        for (const e of c.events || []) if (e.type === "add_to_cart" && e.productId) addedCount.set(e.productId, (addedCount.get(e.productId) || 0) + 1);
      }
      const products = catalog?.products || [];
      return send(res, 200, {
        ...rest,
        catalog: catalog
          ? {
              platform: catalog.platform,
              source: catalog.source,
              currency: catalog.currency,
              count: products.length,
              summary: catalogSummary(catalog),
              updatedAt: catalog.updatedAt,
              topProducts: products
                .map((p) => ({ ...productBrief(p), image: p.image, url: p.url, shown: shownCount.get(p.id) || 0, added: addedCount.get(p.id) || 0 }))
                .sort((a, b) => b.added - a.added || b.shown - a.shown)
                .slice(0, 12),
            }
          : null,
        snippet: `<script src="${PUBLIC_URL}/widget.js" data-bot="${bot.id}" async></script>`,
        demoUrl: `${PUBLIC_URL}/demo/${bot.id}`,
        stats: stats(bot.id),
        topQuestions: topQuestions(bot.id),
        indexedPages: [...new Map(chunks.map((c) => [c.url, c.title])).entries()].map(([u, t]) => ({ url: u, title: t })),
      });
    }
    if (method === "PUT") {
      const body = await readJson(req);
      const patch = {};
      for (const k of EDITABLE) if (k in body) patch[k] = body[k];
      // Validate every field so a bad value can't break the widget or the AI prompt.
      const str = (v, n) => String(v ?? "").slice(0, n);
      for (const k of ["businessName", "botName", "avatar", "notifyEmail"]) if (k in patch) patch[k] = str(patch[k], 200);
      if ("greeting" in patch) patch.greeting = str(patch.greeting, 500);
      if ("summary" in patch) patch.summary = str(patch.summary, 6000);
      if ("instructions" in patch) patch.instructions = str(patch.instructions, 4000);
      if ("siteUrl" in patch) patch.siteUrl = patch.siteUrl ? normalizeUrl(patch.siteUrl) || bot.siteUrl : "";
      if ("contact" in patch) {
        const c = patch.contact && typeof patch.contact === "object" ? patch.contact : {};
        patch.contact = Object.fromEntries(["phone", "email", "address", "hours", "bookingUrl"].map((k) => [k, str(c[k], 300)]));
      }
      if ("position" in patch) patch.position = patch.position === "left" ? "left" : "right";
      for (const k of ["teaser", "leadCapture", "branding"]) if (k in patch) patch[k] = Boolean(patch[k]);
      if ("dailyLimit" in patch) patch.dailyLimit = Math.min(Math.max(parseInt(patch.dailyLimit, 10) || 1000, 1), 100000);
      if (patch.color) patch.color = /^#[0-9a-f]{6}$/i.test(patch.color) ? patch.color : bot.color;
      if (patch.quickReplies) patch.quickReplies = [].concat(patch.quickReplies).map(String).filter(Boolean).slice(0, 6);
      if (patch.allowedOrigins) patch.allowedOrigins = [].concat(patch.allowedOrigins).map(String).map((s) => s.trim()).filter(Boolean);
      if ("plan" in patch) patch.plan = planById(String(patch.plan)) ? String(patch.plan) : bot.plan || "receptionist";
      if ("monthly" in patch) patch.monthly = Math.min(Math.max(Number(patch.monthly) || 0, 0), 100000);
      if ("billing" in patch) patch.billing = ["active", "trial", "paused"].includes(patch.billing) ? patch.billing : "active";
      if ("contactName" in patch) patch.contactName = str(patch.contactName, 120);
      if ("clientSince" in patch) patch.clientSince = /^\d{4}-\d{2}-\d{2}$/.test(String(patch.clientSince)) ? patch.clientSince : bot.clientSince || "";
      if (patch.kind === undefined && body.kind === "client") patch.kind = "client"; // convert prospect → client
      db.update("bots", bot.id, patch);
      return send(res, 200, { ok: true });
    }
    if (method === "DELETE") {
      db.remove("bots", bot.id);
      db.removeWhere("conversations", (c) => c.botId === bot.id);
      return send(res, 200, { ok: true });
    }
  }
  if ((m = p.match(/^\/bots\/([\w]+)\/recrawl$/)) && method === "POST") {
    const bot = db.get("bots", m[1]);
    if (!bot) return send(res, 404, { error: "Not found" });
    await recrawlBot(bot);
    return send(res, 200, { ok: true, pagesIndexed: db.get("bots", bot.id).pagesIndexed });
  }
  if ((m = p.match(/^\/bots\/([\w]+)\/conversations$/))) {
    const convs = db.find("conversations", (c) => c.botId === m[1]).slice().reverse().slice(0, 200);
    return send(res, 200, convs);
  }
  if (p === "/conversations") {
    const convs = db.all("conversations").slice().reverse().slice(0, 200).map((c) => ({
      ...c,
      businessName: db.get("bots", c.botId)?.businessName || "(deleted)",
    }));
    return send(res, 200, convs);
  }

  // Leads
  if (p === "/leads" && method === "GET") {
    const rows = db.all("leads").slice().reverse();
    if (url.searchParams.get("format") === "csv") {
      const cols = ["createdAt", "businessName", "name", "phone", "email", "need", "page", "source", "status"];
      const csv = [cols.join(","), ...rows.map((r) => cols.map((c) => `"${String(r[c] ?? "").replace(/"/g, '""')}"`).join(","))].join("\n");
      return send(res, 200, csv, { "content-type": "text/csv; charset=utf-8", "content-disposition": "attachment; filename=leads.csv" });
    }
    return send(res, 200, rows);
  }
  if ((m = p.match(/^\/leads\/([\w]+)$/)) && method === "PUT") {
    const body = await readJson(req);
    db.update("leads", m[1], { status: ["new", "contacted", "won", "lost"].includes(body.status) ? body.status : "new" });
    return send(res, 200, { ok: true });
  }

  // Prospects
  if (p === "/prospects" && method === "GET") {
    return send(res, 200, db.all("prospects").slice().reverse().map(({ analysis, ...r }) => ({
      ...r,
      siteIssues: analysis?.siteIssues || [],
      industry: analysis?.industry || "",
      oneLiner: analysis?.oneLiner || "",
    })));
  }
  if (p === "/prospects" && method === "POST") {
    const body = await readJson(req, 1_000_000);
    const rows = body.lines ? parseProspectLines(body.lines) : [body];
    const created = [];
    for (const r of rows.slice(0, 500)) {
      const site = r.url ? normalizeUrl(r.url) : null;
      const row = db.insert("prospects", {
        id: newId("pr"),
        businessName: String(r.businessName || "").slice(0, 120),
        url: site,
        email: String(r.email || "").slice(0, 200),
        contactName: String(r.contactName || "").slice(0, 120),
        status: site ? "queued" : "skipped",
        note: site ? "Waiting in line…" : "No website: skipped.",
        emailStatus: "draft",
        createdAt: new Date().toISOString(),
      });
      if (site) enqueueProspect(row.id);
      created.push(row.id);
    }
    return send(res, 201, { created: created.length });
  }
  if ((m = p.match(/^\/prospects\/([\w]+)$/))) {
    const pr = db.get("prospects", m[1]);
    if (!pr) return send(res, 404, { error: "Not found" });
    if (method === "GET") return send(res, 200, pr);
    if (method === "PUT") {
      const body = await readJson(req);
      const patch = {};
      if (body.email) patch.email = { ...pr.email, ...body.email };
      if (body.emailStatus) patch.emailStatus = EMAIL_STATUSES.includes(body.emailStatus) ? body.emailStatus : pr.emailStatus;
      // Remember when it went out, for the daily-limit and burst checks.
      if (patch.emailStatus === "sent" && pr.emailStatus !== "sent") patch.sentAt = new Date().toISOString();
      if (patch.emailStatus === "draft") { patch.sentAt = null; patch.followups = []; }
      db.update("prospects", pr.id, patch);
      return send(res, 200, { ok: true });
    }
    if (method === "DELETE") {
      if (pr.botId) {
        db.remove("bots", pr.botId);
        db.removeWhere("conversations", (c) => c.botId === pr.botId);
      }
      db.remove("prospects", pr.id);
      return send(res, 200, { ok: true });
    }
  }
  // Pre-send check: runs on the draft as it is in the editor (saved or not). Sends nothing.
  if ((m = p.match(/^\/prospects\/([\w]+)\/check$/)) && method === "POST") {
    const pr = db.get("prospects", m[1]);
    if (!pr) return send(res, 404, { error: "Not found" });
    const body = await readJson(req);
    const draft = {
      to: String(body.to ?? pr.email?.to ?? "").slice(0, 300),
      subject: String(body.subject ?? pr.email?.subject ?? "").slice(0, 500),
      body: String(body.body ?? pr.email?.body ?? "").slice(0, 20_000),
    };
    const result = await checkDraft(draft, {
      publicUrl: PUBLIC_URL,
      sender: AGENCY.sender,
      ...sendHistory(pr.id),
    });
    const fixed = unwrapLinks(draft.body);
    return send(res, 200, { ...result, fixedBody: fixed !== draft.body ? fixed : null });
  }
  // Follow-up: the next short nudge for a prospect who got the pitch but hasn't answered. Draft only.
  if ((m = p.match(/^\/prospects\/([\w]+)\/followup$/))) {
    const pr = db.get("prospects", m[1]);
    if (!pr) return send(res, 404, { error: "Not found" });
    const next = nextFollowup(pr);
    if (method === "GET") {
      if (!next) return send(res, 200, { due: false, next: null, sent: pr.followups || [] });
      const draft = followupDraft(pr, next.n);
      return send(res, 200, { ...next, to: pr.email?.to || "", ...draft, body: withEmailFooter(draft.body), sent: pr.followups || [] });
    }
    if (method === "POST") {
      // The user sent it from their own email: record it so the next one is timed from now.
      if (!next?.due) return send(res, 409, { error: "No follow-up is due for this prospect yet." });
      const body = await readJson(req);
      const entry = { n: next.n, sentAt: new Date().toISOString(), subject: String(body.subject || "").slice(0, 300) };
      db.update("prospects", pr.id, { followups: [...(pr.followups || []), entry] });
      return send(res, 200, { ok: true, followup: entry, next: nextFollowup(db.get("prospects", pr.id)) });
    }
  }
  // Monthly value report for a client: the email that shows what they're paying for. Draft only.
  if ((m = p.match(/^\/bots\/([\w]+)\/report$/)) && method === "GET") {
    const bot = db.get("bots", m[1]);
    if (!bot) return send(res, 404, { error: "Not found" });
    const report = monthlyReport(bot, {
      conversations: db.find("conversations", (c) => c.botId === bot.id),
      leads: db.find("leads", (l) => l.botId === bot.id),
      month: url.searchParams.get("month") || "",
    });
    return send(res, 200, { ...report, to: bot.notifyEmail || bot.contact?.email || "" });
  }
  if (p === "/revenue" && method === "GET") {
    return send(res, 200, revenueSummary(db.all("bots"), db.all("prospects")));
  }
  // SEO: audit of their current site + the kit their new site ships with. Files download one by one.
  if ((m = p.match(/^\/(prospects|bots)\/([\w]+)\/seo(?:\/([\w.-]+))?$/)) && method === "GET") {
    const src = seoSource(m[1], m[2]);
    if (!src) return send(res, 404, { error: m[1] === "bots" ? "No SEO data yet: re-read the website first." : "Not ready yet" });
    const kit = buildSeoKit({ analysis: src.analysis, facts: src.facts, products: src.products, siteUrl: src.siteUrl, updated: src.updated });
    const file = m[3];
    if (!file) {
      return send(res, 200, {
        audit: src.audit,
        siteUrl: kit.url,
        title: kit.title,
        description: kit.description,
        schemaType: kit.schemaType,
        schemaTag: kit.schemaTag,
        headTags: kit.head,
        files: src.html ? ["index.html", "robots.txt", "sitemap.xml", "llms.txt"] : ["robots.txt", "sitemap.xml", "llms.txt", "schema.html"],
      });
    }
    const files = {
      "robots.txt": [kit.robotsTxt, "text/plain"],
      "sitemap.xml": [kit.sitemapXml, "application/xml"],
      "llms.txt": [kit.llmsTxt, "text/plain"],
      "schema.html": [`${kit.head}\n${kit.schemaTag}\n`, "text/plain"],
      ...(src.html ? { "index.html": [src.html(), "text/html"] } : {}),
    };
    const f = files[file];
    if (!f) return send(res, 404, { error: "Unknown file" });
    return send(res, 200, f[0], { "content-type": `${f[1]}; charset=utf-8`, "content-disposition": `attachment; filename="${file}"` });
  }
  if ((m = p.match(/^\/prospects\/([\w]+)\/retry$/)) && method === "POST") {
    const pr = db.get("prospects", m[1]);
    if (!pr?.url) return send(res, 400, { error: "No website to retry" });
    if (pr.botId) {
      db.remove("bots", pr.botId);
      db.removeWhere("conversations", (c) => c.botId === pr.botId);
    }
    db.update("prospects", pr.id, { status: "queued", note: "Waiting in line…", botId: null });
    enqueueProspect(pr.id);
    return send(res, 200, { ok: true });
  }
  // A prospect said yes: turn their preview bot into a real client bot.
  if ((m = p.match(/^\/prospects\/([\w]+)\/convert$/)) && method === "POST") {
    const pr = db.get("prospects", m[1]);
    if (!pr?.botId) return send(res, 400, { error: "Nothing to convert yet" });
    // Carry over what they picked on the claim form, so billing and reports are right from day one.
    const plan = planById(pr.claim?.plan)?.monthly ? pr.claim.plan : "receptionist";
    const bot = db.get("bots", pr.botId);
    db.update("bots", pr.botId, {
      kind: "client",
      plan: bot?.plan || plan,
      billing: bot?.billing || "active",
      contactName: bot?.contactName || pr.claim?.name || pr.contactName || "",
      notifyEmail: bot?.notifyEmail || pr.claim?.email || pr.email?.to || "",
      clientSince: bot?.clientSince || new Date(Date.now() - new Date().getTimezoneOffset() * 60000).toISOString().slice(0, 10), // local date
    });
    db.update("prospects", pr.id, { emailStatus: "won" });
    return send(res, 200, { ok: true, botId: pr.botId });
  }

  return send(res, 404, { error: "Not found" });
}

function demoPage(bot) {
  const e = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  return `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Test: ${e(bot.businessName)} assistant</title>
<style>body{font-family:system-ui,sans-serif;margin:0;background:#f5f7fb;color:#0d1321}main{max-width:720px;margin:0 auto;padding:64px 24px}h1{letter-spacing:-.02em}code{background:#fff;border:1px solid #e6e9f0;padding:2px 6px;border-radius:6px}.box{background:#fff;border:1px solid #e6e9f0;border-radius:16px;padding:24px;margin-top:24px}</style></head>
<body><main><p>Test page</p><h1>${e(bot.businessName)}</h1>
<p>This page has the <b>${e(bot.botName)}</b> chat installed in the corner, exactly as visitors on <code>${e(bot.siteUrl || "the client's site")}</code> will see it.</p>
<div class="box"><b>Try asking:</b><ul>${(bot.quickReplies || []).map((q) => `<li>${e(q)}</li>`).join("")}<li>Can someone call me back about a quote?</li></ul></div>
</main><script src="${PUBLIC_URL}/widget.js" data-bot="${e(bot.id)}" async></script></body></html>`;
}

// ---------------------------------------------------------------- start
const server = http.createServer((req, res) => {
  handle(req, res).catch((err) => {
    if (!res.headersSent) send(res, err.status || 500, { error: err.status ? err.message : "Server error" });
    else res.end();
    if (!err.status) console.error(err);
  });
});
server.requestTimeout = 0; // chat streams can run long

// Save pending data before exiting.
let stopping = false;
for (const sig of ["SIGINT", "SIGTERM"]) {
  process.on(sig, async () => {
    if (stopping) return;
    stopping = true;
    server.close();
    await flushAll();
    process.exit(0);
  });
}
process.on("exit", () => { if (storeMode() === "files") flushAll(); });

try {
  await initStore();
} catch (err) {
  console.error(`\n  Not starting: couldn't load data from the database (${err.message}). Check DATABASE_URL.\n`);
  process.exit(1);
}
resumeProspects();
server.listen(PORT, () => {
  const ai = aiStatus();
  console.log(`Web Associates AI running at ${PUBLIC_URL}`);
  console.log(`  Dashboard: ${PUBLIC_URL}/admin`);
  console.log(`  Claude:    ${ai.enabled ? `on (${ai.model})` : `OFF, demo mode (${ai.reason})`}`);
  console.log(`  Data:      ${storeMode() === "database" ? "Supabase database" : "local files in data/"}`);
  if (isDefaultPassword(ADMIN_PASSWORD)) console.log("  WARNING: default ADMIN_PASSWORD: the dashboard only opens from this computer until you set one in .env.");
});

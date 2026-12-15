// Web Associates AI: HTTP server (no framework, Node 22+).
//   Public:  /widget.js, /api/bots/:id/config, /api/chat (SSE), /api/lead, /api/feedback
//   Pages:   /admin (dashboard), /demo/:botId (test page), /preview/:prospectId (free revamped site)
//   Admin:   /admin/api/*  (password protected)
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";
import { db, newId } from "./store.js";
import { crawlSite, normalizeUrl } from "./crawler.js";
import { buildChunks } from "./search.js";
import { streamChat, analyzeBusiness, aiStatus } from "./ai.js";
import { renderSite, accessibleBrand } from "./sitebuilder.js";
import { OFFER, AGENCY } from "./offer.js";

const here = path.dirname(fileURLToPath(import.meta.url));
const PUBLIC_DIR = path.join(here, "..", "public");
const PORT = Number(process.env.PORT || 8787);
const PUBLIC_URL = (process.env.PUBLIC_URL || `http://localhost:${PORT}`).replace(/\/$/, "");
const ADMIN_PASSWORD = process.env.ADMIN_PASSWORD || "change-me";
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

function clientIp(req) {
  return (req.headers["x-forwarded-for"] || "").split(",")[0].trim() || req.socket.remoteAddress || "?";
}

function isAdmin(req) {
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
  };
}

// ---------------------------------------------------------------- bots
function makeBot({ name, url, analysis, crawl, kind = "client", prospectId = null }) {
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
  const analysis = crawl ? await analyzeBusiness(crawl, { businessName: name, previewUrl: PUBLIC_URL }) : null;
  return makeBot({ name, url, analysis, crawl, kind: "client" });
}

async function recrawlBot(bot) {
  const crawl = await crawlSite(bot.siteUrl);
  if (!crawl.ok) throw Object.assign(new Error(`Couldn't read the website (${crawl.reason}).`), { status: 422 });
  db.update("bots", bot.id, {
    chunks: buildChunks(crawl.pages),
    pagesIndexed: crawl.pages.length,
    lastCrawledAt: new Date().toISOString(),
  });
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
    onProgress: (n) => db.update("prospects", id, { note: `Reading their website… ${n} pages` }),
  });
  if (!crawl.ok) {
    // Domain doesn't resolve / nothing answers → treat as "no website" and skip.
    // The site answered but refused us (403, 5xx…) → they DO have a site: flag it for a retry or a manual look.
    const dead = crawl.reason === "unreachable" || crawl.reason === "invalid-url" || crawl.reason === "http-404";
    return db.update("prospects", id, {
      status: dead ? "skipped" : "error",
      note: dead
        ? "No working website found: skipped."
        : `Their site turns away automated readers (${crawl.reason}). Open it yourself and decide whether to pitch them.`,
    });
  }
  db.update("prospects", id, { status: "analyzing", note: "Studying the business and writing the new site…" });
  const previewUrl = `${PUBLIC_URL}/preview/${id}`;
  const analysis = await analyzeBusiness(crawl, { businessName: p.businessName, previewUrl, contactName: p.contactName });
  const bot = makeBot({ name: p.businessName, url: p.url, analysis, crawl, kind: "prospect", prospectId: id });
  db.update("prospects", id, {
    status: "ready",
    note: analysis.source === "claude" ? "Ready to send." : "Ready (basic mode: connect Claude for a sharper pitch).",
    businessName: analysis.businessName,
    botId: bot.id,
    previewUrl,
    analysis,
    facts: { logo: crawl.facts.logo, ogImage: crawl.facts.ogImage, emails: crawl.facts.emails, phones: crawl.facts.phones },
    audit: crawl.audit,
    email: {
      to: p.email || crawl.facts.emails[0] || "",
      subject: analysis.email.subject,
      body: analysis.email.body,
    },
    readyAt: new Date().toISOString(),
  });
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

// Resume prospects that were mid-flight when the server stopped.
for (const p of db.all("prospects")) {
  if (["queued", "crawling", "analyzing"].includes(p.status)) {
    p.status = "queued";
    enqueueProspect(p.id);
  }
}

// ---------------------------------------------------------------- stats
function stats(botId) {
  const since = Date.now() - 7 * 864e5;
  const convs = db.find("conversations", (c) => !botId || c.botId === botId);
  const leads = db.find("leads", (l) => !botId || l.botId === botId);
  const msgs = convs.reduce((s, c) => s + c.messages.filter((m) => m.role === "user").length, 0);
  const rated = convs.flatMap((c) => c.messages.filter((m) => m.rating));
  return {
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
  lastCrawledAt: b.lastCrawledAt,
  createdAt: b.createdAt,
  conversations: db.find("conversations", (c) => c.botId === b.id).length,
  leads: db.find("leads", (l) => l.botId === b.id).length,
});

const EDITABLE = ["businessName", "botName", "greeting", "quickReplies", "summary", "instructions", "contact", "color", "position", "teaser", "leadCapture", "branding", "allowedOrigins", "siteUrl", "dailyLimit", "notifyEmail", "avatar"];

// ---------------------------------------------------------------- routes
async function handle(req, res) {
  const url = new URL(req.url, PUBLIC_URL);
  const p = url.pathname;
  const method = req.method;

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
    const today = new Date().toISOString().slice(0, 10);
    if (rateLimited(`bot:${bot.id}:${today}`, bot.dailyLimit || 1000, 864e5)) return send(res, 429, { error: "The assistant is busy. Please call or email us instead." });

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
    const history = conv.messages.map((x) => ({ role: x.role, text: x.text }));
    conv.messages.push({ role: "user", text: message, at: new Date().toISOString() });
    conv.updatedAt = new Date().toISOString();
    db.touch("conversations");

    res.writeHead(200, {
      "content-type": "text/event-stream; charset=utf-8",
      "cache-control": "no-cache, no-transform",
      connection: "keep-alive",
      "x-accel-buffering": "no",
    });
    const emit = (ev) => res.write(`data: ${JSON.stringify(ev)}\n\n`);
    let reply = "";
    let sources = [];
    const msgId = newId("msg");
    emit({ type: "start", id: msgId });
    try {
      for await (const ev of streamChat({
        bot,
        history,
        message,
        page: body.page,
        saveLead: (lead) => saveLead(bot, conv, lead, "chat"),
      })) {
        if (ev.type === "text") reply += ev.text;
        if (ev.type === "sources") sources = ev.sources;
        if (ev.type === "error") reply = reply || ev.message;
        emit(ev);
        if (res.destroyed) break;
      }
    } catch (err) {
      console.error("[chat]", err);
      emit({ type: "error", message: "Something went wrong. Please try again." });
    }
    if (reply) {
      conv.messages.push({ id: msgId, role: "assistant", text: reply, sources, at: new Date().toISOString() });
      conv.updatedAt = new Date().toISOString();
      db.touch("conversations");
    }
    emit({ type: "done" });
    return res.end();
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

  if (p === "/api/feedback" && method === "POST") {
    const body = await readJson(req);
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
    const html = renderSite({ analysis: pr.analysis, facts: pr.facts, botId: pr.botId, baseUrl: PUBLIC_URL, prospectId: pr.id });
    return send(res, 200, html, { "content-type": "text/html; charset=utf-8" });
  }
  if ((m = p.match(/^\/demo\/([\w]+)$/))) {
    const bot = db.get("bots", m[1]);
    if (!bot) return send(res, 404, "Not found");
    return send(res, 200, demoPage(bot), { "content-type": "text/html; charset=utf-8" });
  }
  // Dev only: a fictional old-style business site to test the crawler and pipeline against.
  if (process.env.ALLOW_LOCAL_CRAWL && (m = p.match(/^\/sample-business\/([\w-]+\.html)?$/))) {
    const file = path.join(here, "..", "test", "sample-business", m[1] || "index.html");
    if (!fs.existsSync(file)) return send(res, 404, "Not found");
    return send(res, 200, fs.readFileSync(file, "utf8"), { "content-type": "text/html; charset=utf-8" });
  }
  if (p === "/" || p === "/admin" || p === "/admin/") return serveFile(res, "admin.html", { "cache-control": "no-store" });
  if (p === "/admin.js" || p === "/admin.css") return serveFile(res, p.slice(1), { "cache-control": "no-store" });

  // ---- admin API
  if (p === "/admin/api/login" && method === "POST") {
    const body = await readJson(req);
    if (rateLimited(`login:${clientIp(req)}`, 10, 600_000)) return send(res, 429, { error: "Too many attempts" });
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

async function adminApi(req, res, p, method, url) {
  let m;
  if (p === "/logout" && method === "POST") return send(res, 200, { ok: true }, { "set-cookie": "wa_admin=; Path=/; Max-Age=0" });
  if (p === "/status") {
    return send(res, 200, {
      ai: aiStatus(),
      publicUrl: PUBLIC_URL,
      agency: AGENCY,
      offer: OFFER,
      passwordIsDefault: ADMIN_PASSWORD === "change-me",
      stats: stats(),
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
      const { chunks, ...rest } = bot;
      return send(res, 200, {
        ...rest,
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
      if (patch.color) patch.color = /^#[0-9a-f]{6}$/i.test(patch.color) ? patch.color : bot.color;
      if (patch.quickReplies) patch.quickReplies = [].concat(patch.quickReplies).map(String).filter(Boolean).slice(0, 6);
      if (patch.allowedOrigins) patch.allowedOrigins = [].concat(patch.allowedOrigins).map(String).map((s) => s.trim()).filter(Boolean);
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
      if (body.emailStatus) patch.emailStatus = ["draft", "sent", "replied", "won", "lost"].includes(body.emailStatus) ? body.emailStatus : pr.emailStatus;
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
  if ((m = p.match(/^\/prospects\/([\w]+)\/retry$/)) && method === "POST") {
    const pr = db.get("prospects", m[1]);
    if (!pr?.url) return send(res, 400, { error: "No website to retry" });
    if (pr.botId) db.remove("bots", pr.botId);
    db.update("prospects", pr.id, { status: "queued", note: "Waiting in line…", botId: null });
    enqueueProspect(pr.id);
    return send(res, 200, { ok: true });
  }
  // A prospect said yes: turn their preview bot into a real client bot.
  if ((m = p.match(/^\/prospects\/([\w]+)\/convert$/)) && method === "POST") {
    const pr = db.get("prospects", m[1]);
    if (!pr?.botId) return send(res, 400, { error: "Nothing to convert yet" });
    db.update("bots", pr.botId, { kind: "client" });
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
server.listen(PORT, () => {
  const ai = aiStatus();
  console.log(`Web Associates AI running at ${PUBLIC_URL}`);
  console.log(`  Dashboard: ${PUBLIC_URL}/admin`);
  console.log(`  Claude:    ${ai.enabled ? `on (${ai.model})` : `OFF, demo mode (${ai.reason})`}`);
  if (ADMIN_PASSWORD === "change-me") console.log("  WARNING: set ADMIN_PASSWORD in .env before going live.");
});

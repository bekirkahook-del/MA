// Dealer text-back server.
//   POST /voice       Twilio "A call comes in" webhook: rings the sales line.
//   POST /voice/done  After the ring: if nobody picked up, text the caller.
//   POST /sms         Twilio "A message comes in" webhook: AI answers.
//   POST /lead        Website form (JSON or form): text the lead right away.
//   GET  /health
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { createStore } from "./store.mjs";
import { makeSender, validSignature, twiml } from "./twilio.mjs";
import { makeBrain } from "./brain.mjs";

const STOP_WORDS = new Set(["stop", "stopall", "unsubscribe", "cancel", "end", "quit"]);
const START_WORDS = new Set(["start", "unstop", "yes"]);
const MISSED_COOLDOWN_MS = 12 * 60 * 60 * 1000;

export function normalizePhone(raw) {
  const d = String(raw || "").replace(/\D/g, "");
  if (d.length === 10) return "+1" + d;
  if (d.length === 11 && d.startsWith("1")) return "+" + d;
  return d.length >= 8 ? "+" + d : null;
}

export function localHour(tz, now = new Date()) {
  return Number(new Intl.DateTimeFormat("en-US", { timeZone: tz, hour: "numeric", hourCycle: "h23" }).format(now));
}

export function inQuietHours(cfg, now = new Date()) {
  const h = localHour(cfg.timezone || "America/New_York", now);
  const start = cfg.quietStart ?? 21, end = cfg.quietEnd ?? 8;
  return start > end ? h >= start || h < end : h >= start && h < end;
}

export function createApp({ cfg, store, sendSms, think, authToken, publicUrl, now = () => new Date() }) {
  const missedText = (name) =>
    `Hi${name ? " " + name : ""}, sorry we missed your call at ${cfg.dealership}! I can help by text. ` +
    `Are you looking at a specific car, or want to set up a test drive? Reply STOP to opt out.`;

  async function notifyManager(phone, why) {
    if (!cfg.managerPhone) return;
    await sendSms(cfg.managerPhone, `[Text-back] ${phone}: ${why}`).catch((e) => console.error(e.message));
  }

  async function textFirst(phone, body, why) {
    const t = store.thread(phone);
    if (t.optOut) return "opted-out";
    if (inQuietHours(cfg, now())) {
      store.queue({ phone, body, why, at: Date.now() });
      return "queued";
    }
    await sendSms(phone, body);
    store.add(phone, "bot", body);
    await notifyManager(phone, why);
    return "sent";
  }

  async function flushPending() {
    if (inQuietHours(cfg, now())) return 0;
    const items = store.takePending();
    for (const it of items) {
      if (store.thread(it.phone).optOut) continue;
      await sendSms(it.phone, it.body);
      store.add(it.phone, "bot", it.body);
      await notifyManager(it.phone, it.why + " (sent after quiet hours)");
    }
    return items.length;
  }

  const routes = {
    "POST /voice": async () => twiml.dial(cfg.salesLine, cfg.ringSeconds || 20, "/voice/done"),

    "POST /voice/done": async (p) => {
      if (p.DialCallStatus === "completed") return twiml.hangup();
      const phone = normalizePhone(p.From);
      if (phone) {
        const t = store.thread(phone);
        // A caller who just rang us gets an answer right away, even late; only one text per 12h.
        if (!t.optOut && Date.now() - t.lastMissedText > MISSED_COOLDOWN_MS) {
          const body = missedText(t.info.name);
          await sendSms(phone, body);
          store.add(phone, "bot", body);
          store.markMissed(phone);
          await notifyManager(phone, "missed call, text sent");
        }
      }
      return twiml.sayHangup(`Sorry we missed you. We just sent you a text from ${cfg.dealership}. Talk soon.`);
    },

    "POST /sms": async (p) => {
      const phone = normalizePhone(p.From);
      const body = String(p.Body || "").trim();
      if (!phone || !body) return twiml.empty();
      const word = body.toLowerCase().replace(/[^a-z]/g, "");
      if (STOP_WORDS.has(word)) { store.optOut(phone, true); return twiml.empty(); } // Twilio sends its own STOP confirmation
      if (START_WORDS.has(word) && store.thread(phone).optOut) { store.optOut(phone, false); return twiml.empty(); }
      if (store.thread(phone).optOut) return twiml.empty();

      store.add(phone, "customer", body);
      const out = await think(store.thread(phone).messages);
      if (!out) return twiml.empty();
      store.add(phone, "bot", out.reply);
      if (out.appointment) store.setInfo(phone, { appointment: out.appointment });
      if (out.handoff || out.appointment) {
        const why = [out.appointment && `APPT: ${out.appointment}`, out.reason, `said: "${body.slice(0, 120)}"`].filter(Boolean).join(" | ");
        await notifyManager(phone, why);
      }
      return twiml.message(out.reply);
    },

    "POST /lead": async (p) => {
      const phone = normalizePhone(p.phone);
      if (!phone) return { status: 400, json: { error: "phone required" } };
      const name = String(p.name || "").trim().split(/\s+/)[0] || "";
      const car = String(p.car || p.vehicle || "").trim();
      store.setInfo(phone, { name, car, source: p.source || "web" });
      const body =
        `Hi${name ? " " + name : ""}, this is ${cfg.dealership}. Thanks for your interest${car ? " in the " + car : ""}! ` +
        `When would you like to come see it? Reply STOP to opt out.`;
      const result = await textFirst(phone, body, `new web lead${car ? " (" + car + ")" : ""}${p.message ? ': "' + String(p.message).slice(0, 120) + '"' : ""}`);
      return { status: 200, json: { result } };
    },

    "GET /health": async () => ({ status: 200, json: { ok: true } }),
  };

  async function handle(req, res) {
    const url = new URL(req.url, "http://x");
    const key = `${req.method} ${url.pathname}`;
    const route = routes[key];
    if (!route) { res.writeHead(404).end(); return; }

    let raw = "";
    for await (const chunk of req) { raw += chunk; if (raw.length > 100_000) { res.writeHead(413).end(); return; } }
    const isJson = (req.headers["content-type"] || "").includes("json");
    let params = {};
    try { params = isJson ? JSON.parse(raw || "{}") : Object.fromEntries(new URLSearchParams(raw)); }
    catch { res.writeHead(400).end(); return; }

    const fromTwilio = key === "POST /voice" || key === "POST /voice/done" || key === "POST /sms";
    if (fromTwilio && authToken && publicUrl) {
      if (!validSignature(authToken, publicUrl + url.pathname + url.search, params, req.headers["x-twilio-signature"])) {
        res.writeHead(403).end(); return;
      }
    }
    if (key === "POST /lead" && process.env.LEAD_KEY && req.headers["x-lead-key"] !== process.env.LEAD_KEY) {
      res.writeHead(403).end(); return;
    }

    try {
      const out = await route(params);
      if (typeof out === "string") { res.writeHead(200, { "Content-Type": "text/xml" }).end(out); return; }
      res.writeHead(out.status, { "Content-Type": "application/json" }).end(JSON.stringify(out.json));
    } catch (err) {
      console.error(key, err);
      res.writeHead(500).end(fromTwilio ? twiml.empty() : "");
    }
  }

  return { handle, flushPending, routes };
}

// Run directly: node src/server.mjs
if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
  const cfgFile = process.env.TEXTBACK_CONFIG || path.join(root, "config.json");
  if (!fs.existsSync(cfgFile)) { console.error(`Missing ${cfgFile}. Copy config.example.json to config.json and fill it in.`); process.exit(1); }
  const cfg = JSON.parse(fs.readFileSync(cfgFile, "utf8"));
  const store = createStore(process.env.TEXTBACK_DATA || path.join(root, "data", "threads.json"));
  const sendSms = makeSender({ accountSid: process.env.TWILIO_ACCOUNT_SID, authToken: process.env.TWILIO_AUTH_TOKEN, from: cfg.twilioNumber });
  const app = createApp({ cfg, store, sendSms, think: makeBrain(cfg), authToken: process.env.TWILIO_AUTH_TOKEN, publicUrl: process.env.PUBLIC_URL });
  const port = Number(process.env.PORT || 3000);
  http.createServer(app.handle).listen(port, () => console.log(`text-back listening on :${port}`));
  setInterval(() => app.flushPending().catch((e) => console.error("flush:", e.message)), 5 * 60 * 1000);
}

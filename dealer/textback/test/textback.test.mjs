import { test } from "node:test";
import assert from "node:assert/strict";
import http from "node:http";
import crypto from "node:crypto";
import { createApp, normalizePhone, inQuietHours } from "../src/server.mjs";
import { createStore } from "../src/store.mjs";
import { validSignature } from "../src/twilio.mjs";
import { makeBrain, fallbackReply } from "../src/brain.mjs";

const cfg = {
  dealership: "Test Motors", city: "Columbus, OH", address: "1 Main St", hours: "9-8",
  timezone: "America/New_York", salesLine: "+16145550100", managerPhone: "+16145550199",
  twilioNumber: "+16145550123", quietStart: 21, quietEnd: 8, facts: [],
};
const NOON = new Date("2026-12-15T17:00:00Z"); // 12pm ET
const LATE = new Date("2026-12-16T03:30:00Z"); // 10:30pm ET

async function setup({ now = NOON, think, authToken, publicUrl } = {}) {
  const sent = [];
  const store = createStore(null);
  const app = createApp({
    cfg, store, now: () => now, authToken, publicUrl,
    sendSms: async (to, body) => { sent.push({ to, body }); },
    think: think || (async () => ({ reply: "Sure! Want to come by Saturday?", handoff: false, reason: "", appointment: "" })),
  });
  const server = http.createServer(app.handle);
  await new Promise((r) => server.listen(0, r));
  const base = `http://127.0.0.1:${server.address().port}`;
  const post = (p, params, headers = {}) =>
    fetch(base + p, { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded", ...headers }, body: new URLSearchParams(params) });
  return { sent, store, app, post, base, close: () => server.close() };
}

test("normalizePhone", () => {
  assert.equal(normalizePhone("(614) 555-0100"), "+16145550100");
  assert.equal(normalizePhone("16145550100"), "+16145550100");
  assert.equal(normalizePhone("abc"), null);
});

test("quiet hours use dealership time zone", () => {
  assert.equal(inQuietHours(cfg, NOON), false);
  assert.equal(inQuietHours(cfg, LATE), true);
});

test("incoming call rings the sales line", async () => {
  const s = await setup();
  const xml = await (await s.post("/voice", { From: "+16145551111" })).text();
  assert.match(xml, /<Dial timeout="20" action="\/voice\/done">\+16145550100<\/Dial>/);
  s.close();
});

test("missed call texts the caller once and pings the manager", async () => {
  const s = await setup();
  const r = await s.post("/voice/done", { From: "+16145551111", DialCallStatus: "no-answer" });
  assert.match(await r.text(), /<Say>/);
  assert.equal(s.sent.length, 2);
  assert.equal(s.sent[0].to, "+16145551111");
  assert.match(s.sent[0].body, /sorry we missed your call at Test Motors/);
  assert.match(s.sent[0].body, /STOP/);
  assert.equal(s.sent[1].to, cfg.managerPhone);
  await s.post("/voice/done", { From: "+16145551111", DialCallStatus: "busy" });
  assert.equal(s.sent.length, 2, "no second text within 12h");
  s.close();
});

test("answered call sends nothing", async () => {
  const s = await setup();
  await s.post("/voice/done", { From: "+16145551111", DialCallStatus: "completed" });
  assert.equal(s.sent.length, 0);
  s.close();
});

test("SMS gets an AI reply as TwiML", async () => {
  const s = await setup();
  const xml = await (await s.post("/sms", { From: "+16145552222", Body: "Do you have a 2022 Civic?" })).text();
  assert.match(xml, /<Message>Sure! Want to come by Saturday\?<\/Message>/);
  assert.equal(s.store.thread("+16145552222").messages.length, 2);
  s.close();
});

test("handoff and appointment ping the manager", async () => {
  const s = await setup({ think: async () => ({ reply: "See you Sat 10am!", handoff: true, reason: "wants price", appointment: "Sat 10am" }) });
  await s.post("/sms", { From: "+16145552222", Body: "ok sat 10 works, whats the price" });
  assert.equal(s.sent.length, 1);
  assert.match(s.sent[0].body, /APPT: Sat 10am \| wants price/);
  assert.equal(s.store.thread("+16145552222").info.appointment, "Sat 10am");
  s.close();
});

test("STOP opts out, later texts are ignored, START opts back in", async () => {
  let calls = 0;
  const s = await setup({ think: async () => { calls++; return { reply: "hi", handoff: false, reason: "", appointment: "" }; } });
  await s.post("/sms", { From: "+16145553333", Body: "STOP" });
  assert.equal(s.store.thread("+16145553333").optOut, true);
  const xml = await (await s.post("/sms", { From: "+16145553333", Body: "hello?" })).text();
  assert.doesNotMatch(xml, /<Message>/);
  await s.post("/voice/done", { From: "+16145553333", DialCallStatus: "no-answer" });
  assert.equal(s.sent.length, 0, "opted-out caller is not texted");
  await s.post("/sms", { From: "+16145553333", Body: "START" });
  assert.equal(s.store.thread("+16145553333").optOut, false);
  assert.equal(calls, 0);
  s.close();
});

test("web lead is texted now in business hours", async () => {
  const s = await setup();
  const r = await fetch(s.base + "/lead", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ name: "Sam Lee", phone: "614-555-4444", car: "2021 RAV4" }) });
  assert.deepEqual(await r.json(), { result: "sent" });
  assert.match(s.sent[0].body, /^Hi Sam, this is Test Motors\. Thanks for your interest in the 2021 RAV4!/);
  s.close();
});

test("web lead at night is queued, then sent in the morning", async () => {
  const s = await setup({ now: LATE });
  const r = await fetch(s.base + "/lead", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ phone: "6145554444" }) });
  assert.deepEqual(await r.json(), { result: "queued" });
  assert.equal(s.sent.length, 0);
  s.close();
  // morning: same store, new clock
  const sent = [];
  const morning = createApp({ cfg, store: s.store, now: () => NOON, sendSms: async (to, body) => sent.push({ to, body }), think: async () => null });
  assert.equal(await morning.flushPending(), 1);
  assert.equal(sent[0].to, "+16145554444");
  assert.equal(sent[1].to, cfg.managerPhone);
});

test("bad lead phone is rejected", async () => {
  const s = await setup();
  const r = await fetch(s.base + "/lead", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ phone: "x" }) });
  assert.equal(r.status, 400);
  s.close();
});

test("Twilio signature is enforced when token is set", async () => {
  const token = "test_token", publicUrl = "https://bot.example.com";
  const s = await setup({ authToken: token, publicUrl });
  const params = { From: "+16145555555", Body: "hi" };
  const bad = await s.post("/sms", params, { "X-Twilio-Signature": "nope" });
  assert.equal(bad.status, 403);
  const data = publicUrl + "/sms" + Object.keys(params).sort().map((k) => k + params[k]).join("");
  const sig = crypto.createHmac("sha1", token).update(data).digest("base64");
  assert.equal(validSignature(token, publicUrl + "/sms", params, sig), true);
  const good = await s.post("/sms", params, { "X-Twilio-Signature": sig });
  assert.equal(good.status, 200);
  s.close();
});

test("brain without a key returns the safe canned reply", async () => {
  const think = makeBrain(cfg, null);
  assert.deepEqual(await think([{ role: "customer", text: "hi" }]), fallbackReply(cfg));
});

test("brain sends a well-formed request and parses JSON", async () => {
  let req;
  const fake = { beta: { messages: { create: async (r) => { req = r; return { stop_reason: "end_turn", content: [{ type: "text", text: JSON.stringify({ reply: "Yes! Come by today?", handoff: false, reason: "", appointment: "" }) }] }; } } } };
  const think = makeBrain(cfg, fake);
  const out = await think([
    { role: "bot", text: "Sorry we missed your call" },
    { role: "customer", text: "is the civic still there" },
  ]);
  assert.equal(out.reply, "Yes! Come by today?");
  assert.equal(req.messages.length, 1);
  assert.equal(req.messages[0].role, "user");
  assert.match(req.messages[0].content, /^\[We texted first: "Sorry we missed your call"\]\nis the civic still there$/);
  assert.equal(req.fallbacks, "default");
  assert.equal(req.output_config.format.type, "json_schema");
});

test("brain refusal falls back to canned reply with handoff", async () => {
  const fake = { beta: { messages: { create: async () => ({ stop_reason: "refusal", content: [] }) } } };
  const out = await makeBrain(cfg, fake)([{ role: "customer", text: "hi" }]);
  assert.equal(out.handoff, true);
});

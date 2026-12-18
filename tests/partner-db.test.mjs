// Database-backed partner and ambassador codes (Dec 18, 2026): codes approved on /partner/admin/ work with no deploy.
import test from "node:test";
import assert from "node:assert/strict";
process.env.SUPABASE_SERVICE_ROLE_KEY = "sb_secret_test";
delete process.env.ARJUN_EMAILS;
const { findPartner, partnerForUser, isPartnerSelf, allPartnerCodes, codeOk } = await import("../netlify/functions/_lib/partner.mjs");
const { welcomeHtml } = await import("../netlify/functions/partner-admin.mjs");

// ---- fake Supabase docs table (supports eq id, and cs filters on data->uids / data->emails) ----
let docs;
const ok = (b, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { "Content-Type": "application/json" } });
globalThis.fetch = async (url, init = {}) => {
  const u = new URL(url), method = (init.method || "GET").toUpperCase(), q = u.searchParams;
  if (!u.hostname.endsWith("supabase.co")) throw new Error("unexpected fetch " + url);
  const col = (q.get("col") || "").replace("eq.", ""), id = q.get("id") || "";
  if (method === "GET") {
    let rows = [...docs.entries()].map(([k, data]) => ({ col: k.split("/")[0], id: k.split("/").slice(1).join("/"), data })).filter((r) => r.col === col);
    if (id.startsWith("eq.")) rows = rows.filter((r) => r.id === id.slice(3));
    for (const f of ["uids", "emails"]) {
      const v = q.get(`data->${f}`);
      if (v) { const want = JSON.parse(v.slice(3)); rows = rows.filter((r) => want.every((w) => (r.data[f] || []).includes(w))); }
    }
    return ok(rows.map((r) => ({ id: r.id, data: r.data })));
  }
  if (method === "POST") { const b = JSON.parse(init.body); docs.set(`${b.col}/${b.id}`, b.data); return ok([], 201); }
  throw new Error("unexpected " + method);
};
const reset = () => {
  docs = new Map();
  docs.set("partner_owner/alex50", { active: true, name: "Alex Kim", kind: "ambassador", emails: ["alexkim@gmail.com", "alex.kim@gmail.com"], uids: [] });
  docs.set("partner_owner/oldcode", { active: false, name: "Old Partner", kind: "creator", emails: ["old@x.com"], uids: ["old-uid"] });
  docs.set("partner_owner/arjun50", { uids: ["arjun-uid"], acct: "acct_1" });
};

test("db codes: an active code gets the standard terms and its own coupon", async () => {
  reset();
  const p = await findPartner(" ALEX50 ");
  assert.equal(p.code, "alex50");
  assert.equal(p.percent, 50);
  assert.equal(p.payCents, 250);
  assert.equal(p.holdDays, 7);
  assert.deepEqual(p.plans, ["monthly"]);
  assert.equal(p.coupon, "MNA_ALEX50");
  assert.equal(p.kind, "ambassador");
});

test("db codes: unknown, malformed or switched-off codes are refused at checkout", async () => {
  reset();
  assert.equal(await findPartner("nobody99"), null);
  assert.equal(await findPartner("9bad"), null);
  assert.equal(await findPartner("x"), null);
  assert.equal(await findPartner("oldcode"), null);
  assert.equal((await findPartner("oldcode", true)).code, "oldcode"); // still settles payouts / late webhooks
});

test("db codes: built-in codes still win and still work", async () => {
  reset();
  const p = await findPartner("arjun50");
  assert.equal(p.coupon, "MNA_ARJUN50");
  assert.equal(p.ownerEnv, "ARJUN_EMAILS");
});

test("db codes: payouts cover built-in and every database code, on or off", async () => {
  reset();
  assert.deepEqual((await allPartnerCodes()).sort(), ["alex50", "arjun50", "kenzo50", "oldcode"]);
});

test("db codes: a confirmed account with the approved email is linked on first dashboard visit", async () => {
  reset();
  const user = { id: "u-alex", email: "Alex.Kim+x@gmail.com", email_confirmed_at: "2026-12-18" };
  const p = await partnerForUser(user);
  assert.equal(p.code, "alex50");
  assert.deepEqual(docs.get("partner_owner/alex50").uids, ["u-alex"]);
  // next visit: found by uid
  assert.equal((await partnerForUser(user)).code, "alex50");
});

test("db codes: an unconfirmed account, a stranger, or a switched-off code never gets a dashboard", async () => {
  reset();
  assert.equal(await partnerForUser({ id: "u2", email: "alexkim@gmail.com" }), null);
  assert.equal(docs.get("partner_owner/alex50").uids.length, 0);
  assert.equal(await partnerForUser({ id: "u3", email: "someone@else.com", email_confirmed_at: "x" }), null);
  assert.equal(await partnerForUser({ id: "old-uid", email: "old@x.com", email_confirmed_at: "x" }), null);
});

test("db codes: the partner's own emails earn nothing on their own purchase", async () => {
  reset();
  const p = await findPartner("alex50");
  assert.equal(await isPartnerSelf(p, { email: "alex.kim+promo@gmail.com" }), true);
  assert.equal(await isPartnerSelf(p, { email: "friend@school.edu" }), false);
});

test("db codes: code format", () => {
  assert.equal(codeOk("alex50"), true);
  assert.equal(codeOk("ab"), false);
  assert.equal(codeOk("1abc"), false);
  assert.equal(codeOk("abcdefghijklmno"), false);
});

test("welcome email: shows the code, terms and dashboard link, and escapes names", () => {
  const h = welcomeHtml({ name: "<b>Eve</b> Smith", code: "eve50", kind: "ambassador" });
  assert.match(h, /eve50/);
  assert.match(h, /50% off their first month/);
  assert.match(h, /\$2\.50/);
  assert.match(h, /\/partner\//);
  assert.match(h, /promo=eve50/);
  assert.ok(!h.includes("<b>Eve</b>"));
});

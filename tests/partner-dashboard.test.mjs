// Partner dashboard (Dec 22, 2026): sign-up attribution, masked contacts, dashboard numbers, owner overview.
import test from "node:test";
import assert from "node:assert/strict";
process.env.SUPABASE_SERVICE_ROLE_KEY = "sb_secret_test";
const P = await import("../netlify/functions/_lib/partner.mjs");

// ---- fake Supabase docs table behind global fetch ----
let docs;
const reset = () => { docs = new Map(); };
const ok = (b, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { "Content-Type": "application/json" } });
const rows = (col) => [...docs.entries()].filter(([k]) => k.startsWith(col + "/")).map(([k, data]) => ({ id: k.slice(col.length + 1), data }));
globalThis.fetch = async (url, init = {}) => {
  const u = new URL(url), q = u.searchParams, method = (init.method || "GET").toUpperCase();
  const col = (q.get("col") || "").replace("eq.", ""), id = (q.get("id") || "").replace("eq.", "");
  if (method === "GET") {
    let r = rows(col);
    if (id) r = r.filter((x) => x.id === id);
    const pf = q.get("data->>partner");
    if (pf) r = r.filter((x) => x.data.partner === pf.replace("eq.", ""));
    return ok(r);
  }
  if (method === "POST") {
    const b = JSON.parse(init.body), k = `${b.col}/${b.id}`, prefer = (init.headers && init.headers.Prefer) || "";
    if (docs.has(k) && prefer.includes("ignore-duplicates")) return ok([], 201);
    docs.set(k, b.data); return ok(prefer.includes("return=representation") ? [{ id: b.id }] : [], 201);
  }
  return ok({ error: "unmocked" }, 500);
};
const NOW = Date.parse("2026-12-22T17:00:00Z");
const fresh = (id, email, extra = {}) => ({ id, email, created_at: new Date(NOW - 3600e3).toISOString(), user_metadata: { full_name: "Taylor Quinn" }, ...extra });

test("mask: emails and names are partly hidden", () => {
  assert.equal(P.maskEmail("jamari.myers@gmail.com"), "ja***@g***.com");
  assert.equal(P.maskEmail("a@osu.edu"), "a***@o***.edu");
  assert.equal(P.maskEmail("nope"), "");
  assert.equal(P.maskName("Taylor Ann Quinn"), "Taylor Q.");
  assert.equal(P.maskName("taylor"), "taylor");
  assert.equal(P.maskName("  "), "");
});

test("attribute: a new account is credited to the code once, first partner wins, raw email never stored", async () => {
  reset();
  const r = await P.attributeSignup(fresh("u1", "taylor.q@gmail.com"), "JAMARI50", "ig", NOW);
  assert.deepEqual(r, { ok: true, code: "jamari50" });
  const row = docs.get("partner_refs/u1");
  assert.equal(row.partner, "jamari50");
  assert.equal(row.src, "ig");
  assert.equal(row.who, "ta***@g***.com");
  assert.equal(row.name, "Taylor Q.");
  assert.ok(!JSON.stringify(row).includes("taylor.q@gmail.com"));
  const again = await P.attributeSignup(fresh("u1", "taylor.q@gmail.com"), "arjun50", "tt", NOW);
  assert.equal(again.already, true);
  assert.equal(again.code, "jamari50");
  assert.equal(docs.get("partner_refs/u1").partner, "jamari50");
});

test("attribute: old accounts, bad codes, the partner's own account and partners never count", async () => {
  reset();
  assert.equal((await P.attributeSignup(fresh("u2", "x@y.com", { created_at: new Date(NOW - 8 * 864e5).toISOString() }), "jamari50", "", NOW)).why, "old");
  assert.equal((await P.attributeSignup(fresh("u3", "x@y.com", { created_at: "" }), "jamari50", "", NOW)).why, "old");
  assert.equal((await P.attributeSignup(fresh("u4", "x@y.com"), "nobody99", "", NOW)).why, "bad");
  assert.equal((await P.attributeSignup(null, "jamari50", "", NOW)).why, "signin");
  docs.set("partner_owner/jamari50", { uids: ["u5"] });
  assert.equal((await P.attributeSignup(fresh("u5", "j@x.com"), "jamari50", "", NOW)).why, "self");
  assert.equal((await P.attributeSignup(fresh("u5", "j@x.com"), "arjun50", "", NOW)).why, "self"); // a partner can't be someone else's sign-up
  assert.equal(rows("partner_refs").length, 0);
});

test("attribute: source tags are cleaned; checkout always credits the buyer", async () => {
  reset();
  await P.attributeSignup(fresh("u6", "a@b.com"), "jamari50", "<script>IG", NOW);
  assert.equal(docs.get("partner_refs/u6").src, "scriptig");
  await P.attributeSignup(fresh("u7", "a@b.com"), "jamari50", "", NOW);
  assert.equal(docs.get("partner_refs/u7").src, "link");
  assert.equal(await P.noteCheckoutRef(P.partnerOf("jamari50"), "u8", "buyer@school.edu", NOW), true);
  assert.equal(docs.get("partner_refs/u8").src, "checkout");
  assert.equal(docs.get("partner_refs/u8").who, "bu***@s***.edu");
  assert.equal(await P.noteCheckoutRef(P.partnerOf("arjun50"), "u8", "buyer@school.edu", NOW), false); // first partner kept
});

const ref = (id, at, src = "link", who = "ab***@g***.com") => ({ id, data: { partner: "jamari50", at, src, who, name: "" } });
const sale = (buyer, at, status, cents = 250, extra = {}) => ({ id: "jamari50:" + buyer, data: { partner: "jamari50", buyer, email: buyer + "@gmail.com", at, status, cents, payAfter: new Date(Date.parse(at) + 7 * 864e5).toISOString(), ...extra } });

test("dashboard: statuses, earnings, conversion, 30-day series and sources come only from real rows", () => {
  const d = P.buildDashboard({
    now: NOW,
    refs: [ref("a", "2026-12-20T15:00:00Z", "ig"), ref("b", "2026-12-21T15:00:00Z", "tt"), ref("c", "2026-12-21T16:00:00Z", "ig"), ref("d", "2026-12-22T15:00:00Z")],
    sales: [sale("a", "2026-12-21T15:00:00Z", "owed"), sale("e", "2026-12-01T15:00:00Z", "paid", 250, { paidAt: "2026-12-08T15:00:00Z" }), sale("f", "2026-12-02T15:00:00Z", "void", 0), sale("g", "2026-12-03T15:00:00Z", "self", 0)],
    bills: { b: { paid: true, status: "active", until: NOW + 864e5, plan: "yearly" }, c: { trialUntil: NOW + 864e5 } },
    visits: ["2026-12-20", "2026-12-20", "2026-12-21", "2026-11-01"],
  });
  const by = Object.fromEntries(d.signupsList.map((r) => [r.who === "ab***@g***.com" ? r.at.slice(0, 10) + r.src : r.who, r.status]));
  assert.equal(d.totals.signups, 6); // a b c d + e f (ledger only); g is the partner's own purchase
  assert.equal(d.totals.pro, 2); // a (owed) + e (paid); f refunded
  assert.equal(d.totals.proAny, 3); // + b upgraded without the code
  assert.equal(d.totals.conv, 33.3);
  assert.equal(d.totals.earnedCents, 500);
  assert.equal(d.totals.paidCents, 250);
  assert.equal(d.totals.holdCents, 250);
  assert.equal(d.signupsList.find((r) => r.status === "refunded").cents, 0);
  assert.equal(by["2026-12-21tt"], "pro");
  assert.equal(by["2026-12-21ig"], "trial");
  assert.equal(by["2026-12-22link"], "free");
  assert.equal(d.series.length, 30);
  assert.equal(d.series.at(-1).d, "2026-12-22");
  assert.equal(d.series.find((s) => s.d === "2026-12-20").visits, 2);
  assert.equal(d.series.find((s) => s.d === "2026-12-21").signups, 2);
  assert.equal(d.series.find((s) => s.d === "2026-12-21").pro, 1);
  assert.equal(d.totals.visitors30, 4);
  assert.deepEqual(d.sources, { ig: 2, tt: 1, link: 1, checkout: 2 });
  assert.ok(!JSON.stringify(d).includes("@gmail.com\""), "no raw buyer email");
  assert.ok(!JSON.stringify(d).includes("\"uid\""), "no account ids");
});

test("dashboard: empty partner shows zeros, never made-up numbers", () => {
  const d = P.buildDashboard({ now: NOW });
  assert.equal(d.totals.signups, 0);
  assert.equal(d.totals.conv, 0);
  assert.equal(d.totals.earnedCents, 0);
  assert.equal(d.signupsList.length, 0);
  assert.ok(d.series.every((s) => !s.visits && !s.signups && !s.pro));
});

test("owner overview: every code with sign-ups, Pro and money; ledger-only buyers count once", () => {
  const L = P.partnerOverview({
    now: NOW,
    partners: [{ code: "jamari50", name: "Jamari" }, { code: "arjun50", name: "Arjun" }, { code: "maya50", name: "Maya", claimed: false }],
    refs: [ref("a", "2026-12-20T15:00:00Z"), ref("b", "2026-10-01T15:00:00Z")],
    sales: [sale("a", "2026-12-21T15:00:00Z", "owed"), sale("e", "2026-12-01T15:00:00Z", "paid"), sale("g", "2026-12-03T15:00:00Z", "self", 0)],
    visits: ["jamari50", "jamari50", "arjun50"],
  });
  const j = L.find((r) => r.code === "jamari50");
  assert.equal(L[0].code, "jamari50");
  assert.equal(j.signups, 3); // a, b, e
  assert.equal(j.signups30, 2); // a, e
  assert.equal(j.pro, 2);
  assert.equal(j.earnedCents, 500);
  assert.equal(j.paidCents, 250);
  assert.equal(j.visitors30, 2);
  assert.equal(L.find((r) => r.code === "arjun50").visitors30, 1);
  assert.equal(L.find((r) => r.code === "maya50").claimed, false);
});

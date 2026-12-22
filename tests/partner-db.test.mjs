// Database partner codes (Dec 21, 2026): mint, lookup, one-time claim, payout list.
import test from "node:test";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
process.env.SUPABASE_SERVICE_ROLE_KEY = "sb_secret_test";
const { findPartner, mintPartner, claimPartner, partnerForUser, claimedDbPartners, codeBase, partnerCodeOk } = await import("../netlify/functions/_lib/partner.mjs");

// ---- fake Supabase docs table behind global fetch ----
let docs;
const reset = () => { docs = new Map(); };
const ok = (b, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { "Content-Type": "application/json" } });
const rows = (col) => [...docs.entries()].filter(([k]) => k.startsWith(col + "/")).map(([k, data]) => ({ id: k.slice(col.length + 1), data }));
const field = (q, name) => q.get("data->>" + name);
globalThis.fetch = async (url, init = {}) => {
  const u = new URL(url), q = u.searchParams, method = (init.method || "GET").toUpperCase();
  const col = (q.get("col") || "").replace("eq.", ""), id = (q.get("id") || "").replace("eq.", "");
  if (method === "GET") {
    let r = rows(col);
    if (id) r = r.filter((x) => x.id === id);
    if (field(q, "claimedAt") === "not.is.null") r = r.filter((x) => x.data.claimedAt);
    if (field(q, "handle")) r = r.filter((x) => x.data.handle === field(q, "handle").replace("eq.", ""));
    return ok(r);
  }
  if (method === "POST") {
    const b = JSON.parse(init.body), k = `${b.col}/${b.id}`, prefer = (init.headers && init.headers.Prefer) || "";
    if (docs.has(k) && prefer.includes("ignore-duplicates")) return ok([], 201);
    docs.set(k, b.data); return ok(prefer.includes("return=representation") ? [{ id: b.id }] : [], 201);
  }
  if (method === "PATCH") {
    const k = `${col}/${id}`, cur = docs.get(k);
    if (!cur) return ok([]);
    if (field(q, "claimedAt") === "is.null" && cur.claimedAt) return ok([]);
    docs.set(k, JSON.parse(init.body).data); return ok([{ id }]);
  }
  return ok({ error: "unmocked" }, 500);
};

test("codes: names become safe codes", () => {
  assert.equal(codeBase("Maya-Lee"), "mayalee");
  assert.equal(codeBase("José"), "jose");
  assert.equal(codeBase("😀"), "mna");
  assert.equal(codeBase("averyveryverylongname"), "averyveryver");
  assert.equal(partnerCodeOk("maya50"), true);
  assert.equal(partnerCodeOk("50maya"), false);
  assert.equal(partnerCodeOk("ma"), false);
  assert.equal(partnerCodeOk("maya50; drop"), false);
});

test("mint: first code is name50, a clash adds a letter, only the token's hash is stored", async () => {
  reset();
  const a = await mintPartner({ name: "Maya", handle: "@Maya.IB" });
  const b = await mintPartner({ name: "maya", handle: "maya2" });
  assert.equal(a.code, "maya50");
  assert.equal(b.code, "maya50b");
  const d = docs.get("partner_def/maya50");
  assert.equal(d.handle, "maya.ib");
  assert.equal(d.claimedAt, null);
  assert.equal(d.claimHash, createHash("sha256").update(a.token).digest("hex"));
  assert.ok(!JSON.stringify(d).includes(a.token));
  assert.ok(a.token.length >= 20);
});

test("mint: never takes a built-in code", async () => {
  reset();
  const a = await mintPartner({ name: "Arjun", handle: "someone" });
  assert.equal(a.code, "arjun50b");
});

test("lookup: database codes get the fixed terms whatever the row says; off codes and junk are null", async () => {
  reset();
  docs.set("partner_def/zed50", { name: "Zed", percent: 90, payCents: 99999, claimedAt: null });
  const p = await findPartner(" ZED50 ");
  assert.equal(p.code, "zed50");
  assert.equal(p.percent, 50);
  assert.equal(p.payCents, 250);
  assert.deepEqual(p.plans, ["monthly"]);
  assert.equal(p.coupon, "MNA_ZED50");
  assert.equal((await findPartner("arjun50")).code, "arjun50");
  assert.equal(await findPartner("nope50"), null);
  assert.equal(await findPartner("bad code"), null);
  docs.set("partner_def/off50", { name: "Off", off: true });
  assert.equal(await findPartner("off50"), null);
});

test("claim: wrong token fails, right token links the account once, nobody else can take it", async () => {
  reset();
  const { code, token } = await mintPartner({ name: "Maya", handle: "maya" });
  const u1 = { id: "u1", email: "maya@x.edu" }, u2 = { id: "u2", email: "other@x.edu" };
  assert.equal((await claimPartner(u1, code, "wrong-token")).why, "bad");
  assert.equal((await claimPartner(u1, code, "")).why, "bad");
  assert.equal((await claimPartner(null, code, token)).why, "signin");
  const r = await claimPartner(u1, code, token);
  assert.deepEqual(r, { ok: true, code: "maya50" });
  assert.deepEqual(docs.get("partner_owner/maya50").uids, ["u1"]);
  assert.equal(docs.get("partner_uid/u1").code, "maya50");
  assert.equal(docs.get("partner_def/maya50").claimHash, null);
  assert.equal((await claimPartner(u2, code, token)).why, "taken");
  assert.deepEqual(await claimPartner(u1, code, token), { ok: true, code: "maya50" }); // same person again = fine
  assert.equal((await partnerForUser(u1)).code, "maya50");
  assert.equal(await partnerForUser(u2), null);
});

test("claim: one code per account, and built-in codes can't be claimed", async () => {
  reset();
  const a = await mintPartner({ name: "Maya", handle: "maya" });
  const b = await mintPartner({ name: "Leo", handle: "leo" });
  const u = { id: "u1" };
  assert.equal((await claimPartner(u, a.code, a.token)).ok, true);
  assert.equal((await claimPartner(u, b.code, b.token)).why, "has_code");
  assert.equal(docs.get("partner_def/leo50").claimedAt, null);
  assert.equal((await claimPartner({ id: "u9" }, "arjun50", "x")).why, "bad");
});

test("payout list: only claimed database codes", async () => {
  reset();
  const a = await mintPartner({ name: "Maya", handle: "maya" });
  await mintPartner({ name: "Leo", handle: "leo" });
  await claimPartner({ id: "u1" }, a.code, a.token);
  const list = await claimedDbPartners();
  assert.deepEqual(list.map((p) => p.code), ["maya50"]);
  assert.equal(list[0].payCents, 250);
});

// Owner admin for partner codes + the public ambassador form: who may use it, what it writes, when it emails.
import test from "node:test";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
process.env.SUPABASE_SERVICE_ROLE_KEY = "sb_secret_test";
process.env.RESEND_API_KEY = "re_test";

// ---- fake Supabase (auth, docs, rate counter) and Resend behind global fetch ----
let docs, mails, mailOk, limited;
const reset = () => { docs = new Map(); mails = []; mailOk = true; limited = false; };
const ok = (b, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { "Content-Type": "application/json" } });
const USERS = { stranger: { id: "u1", email: "someone@else.com", email_confirmed_at: "x" }, unconfirmed: { id: "u2", email: "owner@test.dev" }, owner: { id: "u3", email: "owner@test.dev", email_confirmed_at: "x" } };
const match = (data, q) => [...q.entries()].every(([k, v]) => {
  if (!k.startsWith("data->>")) return true;
  const val = data[k.slice(7)] ?? null;
  return v === "is.null" ? val === null : v === "not.is.null" ? val !== null : v.startsWith("eq.") ? String(val) === v.slice(3) : true;
});
globalThis.fetch = async (url, init = {}) => {
  const u = new URL(url), q = u.searchParams, method = (init.method || "GET").toUpperCase();
  if (u.pathname === "/auth/v1/user") { const who = USERS[(init.headers.Authorization || "").replace("Bearer ", "")]; return who ? ok(who) : ok({}, 401); }
  if (u.pathname.endsWith("/rpc/bump_counter")) return ok(limited ? null : 1);
  if (u.hostname === "api.resend.com") { if (!mailOk) return ok({ error: "down" }, 500); mails.push(JSON.parse(init.body)); return ok({ id: "m" }); }
  const col = (q.get("col") || "").replace("eq.", ""), id = (q.get("id") || "").replace("eq.", "");
  if (method === "GET") return ok([...docs.entries()].filter(([k, d]) => k.startsWith(col + "/") && (!id || k === `${col}/${id}`) && match(d, q)).map(([k, data]) => ({ id: k.slice(col.length + 1), data })));
  if (method === "POST") {
    const b = JSON.parse(init.body), k = `${b.col}/${b.id}`, prefer = init.headers.Prefer || "";
    assert.equal(b.uid, null, "server-only rows never belong to a browser account");
    if (docs.has(k) && prefer.includes("ignore-duplicates")) return ok([], 201);
    docs.set(k, b.data); return ok([{ id: b.id }], 201);
  }
  if (method === "PATCH") { const k = `${col}/${id}`; if (!docs.has(k) || !match(docs.get(k), q)) return ok([]); docs.set(k, JSON.parse(init.body).data); return ok([{ id }]); }
  return ok({}, 500);
};
// The owner is recognised by the sha256 of a fixed address; stand in for it so no real address is written here.
const nodeCrypto = (await import("node:crypto")).default;
const OWNER_HASH = "13d8e795a85caa1b6668d51dd5c74b25aa7ed1c1a508336292a3078fcbe47fc6";
const realHash = nodeCrypto.createHash;
nodeCrypto.createHash = (alg) => { const h = realHash(alg); const up = h.update.bind(h); let own = false; h.update = (s) => { own = s === "owner@test.dev"; up(s); return h; }; const dg = h.digest.bind(h); h.digest = (e) => (own ? OWNER_HASH : dg(e)); return h; };
(await import("node:module")).default.syncBuiltinESMExports();

const admin = (await import("../netlify/functions/partner-admin.mjs")).default;
const { welcomeHtml } = await import("../netlify/functions/partner-admin.mjs");
const apply = (await import("../netlify/functions/ambassador-apply.mjs")).default;
const { findPartner, claimPartner, partnerForUser, claimedDbPartners } = await import("../netlify/functions/_lib/partner.mjs");
const call = async (fn, body, who) => { const r = await fn(new Request("https://x.test/", { method: "POST", headers: who ? { Authorization: "Bearer " + who } : {}, body: JSON.stringify(body) }), { ip: "1.2.3.4" }); return { status: r.status, j: await r.json() }; };
const FORM = { name: "Alex Kim", email: "alex@school.edu", school: "Ohio State", grad: "2028", plan: "I run our investment club GroupMe", code: "alex50" };
const appId = () => [...docs.keys()].find((k) => k.startsWith("ambassador_apps/")).split("/")[1];

test("admin: no sign-in, strangers and unconfirmed owner addresses are refused on every action", async () => {
  reset();
  for (const action of ["list", "approve", "add", "reject", "deactivate", "reactivate"]) {
    assert.equal((await call(admin, { action })).status, 401);
    assert.equal((await call(admin, { action }, "stranger")).status, 403);
    assert.equal((await call(admin, { action }, "unconfirmed")).status, 403);
  }
  assert.equal(docs.size, 0);
});

test("apply: saves one application, sends no email, and a repeat can't change it", async () => {
  reset();
  assert.equal((await call(apply, FORM)).status, 200);
  assert.equal((await call(apply, { ...FORM, name: "Someone Else", email: "ALEX@school.edu" })).status, 200);
  assert.equal(docs.size, 1);
  assert.equal(docs.get("ambassador_apps/" + appId()).name, "Alex Kim");
  assert.equal(mails.length, 0);
  assert.equal((await call(apply, { ...FORM, email: "bot@x.com", hp: "1" })).status, 200);
  assert.equal(docs.size, 1, "honeypot saves nothing");
  assert.equal((await call(apply, null)).status, 400);
  limited = true;
  assert.equal((await call(apply, { ...FORM, email: "b@school.edu" })).status, 429);
});

test("approve: live code, one claim link by email, and never twice", async () => {
  reset();
  await call(apply, FORM);
  const r = await call(admin, { action: "approve", app: appId(), code: "alex50" }, "owner");
  assert.equal(r.status, 200);
  assert.equal(r.j.mailed, true);
  assert.deepEqual(mails[0].to, ["alex@school.edu"]);
  assert.ok(mails[0].html.includes(r.j.claimUrl));
  assert.equal((await findPartner("alex50")).payCents, 250);
  const token = r.j.claimUrl.split("alex50.")[1];
  assert.equal(docs.get("partner_def/alex50").claimHash, createHash("sha256").update(token).digest("hex"));
  assert.ok(!JSON.stringify([...docs.values()]).includes(token), "the token itself is never stored");
  assert.equal((await call(admin, { action: "approve", app: appId(), code: "alex51" }, "owner")).status, 409);
  assert.equal((await call(admin, { action: "reject", app: appId() }, "owner")).status, 409);
  assert.equal(mails.length, 1);
  assert.equal((await claimPartner({ id: "u-alex" }, "alex50", token)).ok, true);
});

test("approve: a taken code leaves the application open; a failed email still returns the link", async () => {
  reset();
  await call(apply, FORM);
  assert.equal((await call(admin, { action: "approve", app: appId(), code: "arjun50" }, "owner")).status, 409);
  assert.equal(docs.get("ambassador_apps/" + appId()).status, "new");
  mailOk = false;
  const r = await call(admin, { action: "approve", app: appId(), code: "alex50" }, "owner");
  assert.equal(r.j.ok, true); assert.equal(r.j.mailed, false); assert.match(r.j.claimUrl, /claim=alex50\./);
});

test("add: emails only when asked", async () => {
  reset();
  assert.equal((await call(admin, { action: "add", name: "Maya", code: "maya50" }, "owner")).j.ok, true);
  assert.equal(mails.length, 0);
  assert.equal((await call(admin, { action: "add", name: "Maya", code: "maya51", send: true }, "owner")).status, 400);
  assert.equal((await call(admin, { action: "add", name: "Maya", code: "maya50" }, "owner")).status, 409);
});

test("turn off: no new checkouts, but owed money and the dashboard stay; turn on restores it", async () => {
  reset();
  const { j } = await call(admin, { action: "add", name: "Maya", code: "maya50" }, "owner");
  await claimPartner({ id: "u-maya" }, "maya50", j.claimUrl.split("maya50.")[1]);
  assert.equal((await call(admin, { action: "deactivate", code: "maya50" }, "owner")).status, 200);
  assert.equal(await findPartner("maya50"), null);
  assert.equal((await findPartner("maya50", true)).paused, true);
  assert.equal((await partnerForUser({ id: "u-maya" })).code, "maya50");
  assert.deepEqual((await claimedDbPartners()).map((p) => p.code), ["maya50"]);
  const row = (await call(admin, { action: "list" }, "owner")).j.partners.find((p) => p.code === "maya50");
  assert.equal(row.paused, true); assert.equal(row.claimed, true); assert.equal(row.db, true);
  await call(admin, { action: "reactivate", code: "maya50" }, "owner");
  assert.equal((await findPartner("maya50")).code, "maya50");
  assert.equal((await call(admin, { action: "deactivate", code: "arjun50" }, "owner")).status, 400);
});

test("welcome email: applicant text is escaped", () => {
  const h = welcomeHtml({ name: '<img/src=x> K', code: "alex50", kind: "ambassador", claimUrl: "https://mnaprep.com/partner/?claim=alex50.t" });
  assert.ok(!h.includes("<img"));
});

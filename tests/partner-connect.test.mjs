// Partner payout setup when Stripe Connect is off on our own Stripe account: honest answer, one alert, clean retry.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
process.env.SUPABASE_SERVICE_ROLE_KEY = "sb_secret_test";
process.env.STRIPE_SECRET_KEY = "sk_test_x";
process.env.RESEND_API_KEY = "re_test";

let docs, mails, idem, stripeErr;
const reset = () => { docs = new Map([["partner_owner/kenzo50", { uids: ["u1"] }]]); mails = []; idem = []; stripeErr = ""; };
const ok = (b, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { "Content-Type": "application/json" } });
globalThis.fetch = async (url, init = {}) => {
  const u = new URL(url), q = u.searchParams, method = (init.method || "GET").toUpperCase();
  if (u.pathname === "/auth/v1/user") return ok({ id: "u1", email: "partner@test.dev", email_confirmed_at: "x" });
  if (u.pathname.endsWith("/rpc/bump_counter")) return ok(1);
  if (u.hostname === "api.resend.com") { mails.push(JSON.parse(init.body)); return ok({ id: "m" }); }
  if (u.hostname === "api.stripe.com") {
    const p = u.pathname.replace("/v1/", "");
    if (method === "POST" && p === "accounts") { idem.push(init.headers["Idempotency-Key"]); return stripeErr ? ok({ error: { message: stripeErr } }, 400) : ok({ id: "acct_9" }); }
    if (p === "accounts/acct_9") return ok({ id: "acct_9", details_submitted: false });
    if (p === "account_links") return ok({ url: "https://connect.stripe.com/setup/x" });
  }
  const col = (q.get("col") || "").replace("eq.", ""), id = q.get("id") || "";
  if (method === "GET") return ok([...docs].filter(([k]) => k.startsWith(col + "/") && (!id.startsWith("eq.") || k === `${col}/${id.slice(3)}`)).map(([k, data]) => ({ id: k.slice(col.length + 1), data })));
  if (method === "POST") { const b = JSON.parse(init.body); docs.set(`${b.col}/${b.id}`, b.data); return ok([{ id: b.id }], 201); }
  return ok({}, 500);
};
const api = (await import("../netlify/functions/partner.mjs")).default;
const { connectIsOff, payoutPartner, partnerOf } = await import("../netlify/functions/_lib/partner.mjs");
const call = async (action) => { const r = await api(new Request("https://x.test/", { method: "POST", headers: { Authorization: "Bearer t" }, body: JSON.stringify({ action }) }), { ip: "1.2.3.4" }); return { status: r.status, j: await r.json() }; };
const OFF = "You can only create new accounts if you've signed up for Connect, which you can do at https://dashboard.stripe.com/connect.";

test("only Stripe's own Connect refusals count as off", () => {
  assert.ok(connectIsOff(new Error(OFF)));
  assert.ok(connectIsOff(new Error("Please review the responsibilities of managing losses for connected accounts at https://dashboard.stripe.com/settings/connect/platform-profile.")));
  assert.ok(!connectIsOff(new Error("fetch failed")));
  assert.ok(!connectIsOff(new Error("Invalid email address: x")));
});

test("Connect off: partner gets an honest answer, the inbox is told once, nothing is lost", async () => {
  reset(); stripeErr = OFF;
  const r = await call("onboard");
  assert.equal(r.status, 503); assert.equal(r.j.code, "payouts_off"); assert.ok(!/stripe/i.test(r.j.error));
  await call("onboard");
  assert.equal(mails.length, 1); assert.deepEqual(mails[0].to, ["hello@mnaprep.com"]);
  assert.deepEqual(docs.get("partner_owner/kenzo50").uids, ["u1"]);
  assert.equal((await call("status")).j.connect.off, true);
});

test("Connect switched on later: a fresh key is used, the account is saved once and the state flips", async () => {
  reset(); stripeErr = OFF; await call("onboard"); stripeErr = "";
  const r = await call("onboard");
  assert.equal(r.j.url, "https://connect.stripe.com/setup/x");
  assert.deepEqual(idem, ["ma-partner-acct-kenzo50", "ma-partner-acct-kenzo50-1"]);
  assert.equal(docs.get("partner_owner/kenzo50").acct, "acct_9");
  assert.equal(docs.get("partner_meta/connect").state, "on");
  await call("onboard"); assert.equal(idem.length, 2, "no second account");
});

test("a Stripe outage is not reported as Connect being off", async () => {
  reset(); stripeErr = "Something went wrong";
  const r = await call("onboard");
  assert.equal(r.status, 502); assert.equal(mails.length, 0); assert.ok(!docs.has("partner_meta/connect"));
});

test("sweep: a partner with earnings but no payout account shows up as waiting", async () => {
  reset(); docs.set("partner_sales/kenzo50:b1", { partner: "kenzo50", status: "owed", cents: 250, payAfter: "2026-12-01T00:00:00Z" });
  const r = await payoutPartner(partnerOf("kenzo50"));
  assert.equal(r.waiting, 1); assert.equal(r.paid, 0);
});

test("partner pages say a payout account has to be set up first", () => {
  assert.match(readFileSync("partner/index.html", "utf8"), /once you set up payouts below/);
  assert.match(readFileSync("ambassadors/index.html", "utf8"), /once you set up payouts on your dashboard/);
});

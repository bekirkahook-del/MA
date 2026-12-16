import test from "node:test";
import assert from "node:assert/strict";
process.env.SUPABASE_SERVICE_ROLE_KEY = "sb_secret_test";
process.env.STRIPE_SECRET_KEY = "sk_test_x";
delete process.env.ARJUN_EMAILS;
delete process.env.PARTNER_HOLD_DAYS;
const { partnerOf, recordSale, payoutPartner, voidSale, summarize, listSales } = await import("../netlify/functions/_lib/partner.mjs");

// ---- fake Supabase docs table + fake Stripe, behind global fetch ----
let docs, transfers, reversals, acct, charge, calls;
function reset() {
  docs = new Map(); transfers = []; reversals = []; calls = [];
  acct = { capabilities: { transfers: "active" }, payouts_enabled: true, details_submitted: true, requirements: { currently_due: [] } };
  charge = { refunded: false, disputed: false };
  docs.set("partner_owner/arjun50", { uids: ["partner-uid"], acct: "acct_1" });
}
const key = (c, i) => `${c}/${i}`;
const ok = (b, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { "Content-Type": "application/json" } });
globalThis.fetch = async (url, init = {}) => {
  const u = new URL(url), method = (init.method || "GET").toUpperCase();
  if (u.hostname.endsWith("supabase.co")) {
    const q = u.searchParams, col = (q.get("col") || "").replace("eq.", ""), id = q.get("id") || "";
    const all = [...docs.entries()].map(([k, data]) => { const [c, ...r] = k.split("/"); return { col: c, id: r.join("/"), data }; });
    if (method === "GET") {
      let rows = all.filter((r) => r.col === col);
      if (id.startsWith("eq.")) rows = rows.filter((r) => r.id === id.slice(3));
      else if (id.startsWith("like.")) { const re = new RegExp("^" + id.slice(5).replace(/[.+?^${}()|[\]\\]/g, "\\$&").replace(/\*/g, ".*") + "$"); rows = rows.filter((r) => re.test(r.id)); }
      return ok(rows.map((r) => ({ id: r.id, data: r.data })));
    }
    if (method === "POST") {
      const b = JSON.parse(init.body), k = key(b.col, b.id), prefer = (init.headers && init.headers.Prefer) || "";
      if (docs.has(k) && prefer.includes("ignore-duplicates")) return ok([], 201);
      docs.set(k, b.data); return ok([], 201);
    }
    if (method === "PATCH") {
      const k = key(col, id.slice(3)), want = (q.get("data->>status") || "").replace("eq.", "");
      const cur = docs.get(k);
      if (!cur || (want && cur.status !== want)) return ok([]);
      const b = JSON.parse(init.body); docs.set(k, b.data); return ok([{ id: id.slice(3) }]);
    }
  }
  if (u.hostname === "api.stripe.com") {
    const p = u.pathname.replace("/v1/", ""), body = new URLSearchParams(init.body || ""), idem = init.headers && init.headers["Idempotency-Key"];
    calls.push({ method, p, body: Object.fromEntries(body), idem });
    if (method === "GET" && p === "accounts/acct_1") return ok({ id: "acct_1", ...acct });
    if (method === "GET" && p.startsWith("checkout/sessions/")) return ok({ id: "cs_1", payment_intent: null, invoice: "in_1" });
    if (method === "GET" && p === "invoices/in_1") return ok({ id: "in_1", payment_intent: "pi_1" });
    if (method === "GET" && p === "payment_intents/pi_1") return ok({ latest_charge: "ch_1" });
    if (method === "GET" && p === "charges/ch_1") return ok({ id: "ch_1", ...charge });
    if (method === "GET" && p === "transfers") { const g = u.searchParams.get("transfer_group"); return ok({ data: transfers.filter((t) => t.transfer_group === g) }); }
    if (method === "POST" && p === "transfers") {
      const t = { id: "tr_" + (transfers.length + 1), amount: +body.get("amount"), destination: body.get("destination"), transfer_group: body.get("transfer_group"), source_transaction: body.get("source_transaction") };
      transfers.push(t); return ok(t);
    }
    if (method === "POST" && p.endsWith("/reversals")) { reversals.push({ p, amount: +body.get("amount") }); return ok({ id: "trr_1" }); }
  }
  return ok({ error: { message: "unmocked " + method + " " + url } }, 500);
};
const sale = { id: "cs_1", amount_total: 499, customer_details: { email: "buyer@school.edu" } };
const DAY = 864e5;

test("recordSale: owed row, $2.50, payable 7 days after the buyer pays; same buyer twice = one row", async () => {
  reset();
  const p = partnerOf("arjun50");
  const d = await recordSale(p, "buyer-1", sale);
  assert.equal(d.status, "owed"); assert.equal(d.cents, 250); assert.equal(d.paidCents, 499);
  assert.ok(Math.abs(Date.parse(d.payAfter) - Date.parse(d.at) - 7 * DAY) < 1000);
  await recordSale(p, "buyer-1", { ...sale, id: "cs_dup" });
  assert.equal((await listSales("arjun50")).length, 1);
  assert.equal(docs.get("partner_sales/arjun50:buyer-1").session, "cs_1");
});

test("recordSale: the partner's own account earns nothing", async () => {
  reset();
  const d = await recordSale(partnerOf("arjun50"), "partner-uid", sale);
  assert.equal(d.status, "self"); assert.equal(d.cents, 0);
  const r = await payoutPartner(partnerOf("arjun50"), Date.now() + 30 * DAY);
  assert.equal(r.paid, 0); assert.equal(transfers.length, 0);
});

test("payout: waits out the hold, then sends exactly one $2.50 transfer tied to the buyer's charge", async () => {
  reset();
  const p = partnerOf("arjun50");
  await recordSale(p, "buyer-1", sale);
  let r = await payoutPartner(p, Date.now() + 3 * DAY);
  assert.equal(r.paid, 0); assert.equal(r.waiting, 1); assert.equal(transfers.length, 0);
  r = await payoutPartner(p, Date.now() + 8 * DAY);
  assert.equal(r.paid, 1); assert.equal(transfers.length, 1);
  assert.deepEqual([transfers[0].amount, transfers[0].destination, transfers[0].source_transaction], [250, "acct_1", "ch_1"]);
  const post = calls.find((c) => c.method === "POST" && c.p === "transfers");
  assert.equal(post.idem, "ma-partner-pay-arjun50-buyer-1");
  const row = docs.get("partner_sales/arjun50:buyer-1");
  assert.equal(row.status, "paid"); assert.equal(row.transfer, "tr_1");
  r = await payoutPartner(p, Date.now() + 9 * DAY);
  assert.equal(r.paid, 0); assert.equal(transfers.length, 1);
});

test("payout: two sweeps at the same moment still pay once", async () => {
  reset();
  const p = partnerOf("arjun50");
  await recordSale(p, "buyer-1", sale);
  const later = Date.now() + 8 * DAY;
  await Promise.all([payoutPartner(p, later), payoutPartner(p, later)]);
  assert.equal(transfers.length, 1);
});

test("payout: nothing is sent until the partner's Stripe account can receive money, then it catches up", async () => {
  reset(); acct.capabilities.transfers = "inactive"; acct.details_submitted = false;
  const p = partnerOf("arjun50");
  await recordSale(p, "buyer-1", sale);
  const later = Date.now() + 8 * DAY;
  let r = await payoutPartner(p, later);
  assert.equal(r.paid, 0); assert.equal(r.state, "incomplete"); assert.equal(transfers.length, 0);
  assert.equal(docs.get("partner_sales/arjun50:buyer-1").status, "owed");
  acct.capabilities.transfers = "active"; acct.details_submitted = true;
  r = await payoutPartner(p, later);
  assert.equal(r.paid, 1); assert.equal(transfers.length, 1);
});

test("payout: a buyer who got a full refund inside the hold is voided, not paid", async () => {
  reset(); charge.refunded = true;
  const p = partnerOf("arjun50");
  await recordSale(p, "buyer-1", sale);
  const r = await payoutPartner(p, Date.now() + 8 * DAY);
  assert.equal(r.voided, 1); assert.equal(transfers.length, 0);
  const row = docs.get("partner_sales/arjun50:buyer-1");
  assert.equal(row.status, "void"); assert.equal(row.cents, 0);
});

test("voidSale: unpaid row is voided; paid row has its transfer reversed", async () => {
  reset();
  const p = partnerOf("arjun50");
  await recordSale(p, "buyer-1", sale);
  await voidSale("buyer-1");
  assert.equal(docs.get("partner_sales/arjun50:buyer-1").status, "void");
  await recordSale(p, "buyer-2", { ...sale, id: "cs_2" });
  await payoutPartner(p, Date.now() + 8 * DAY);
  assert.equal(docs.get("partner_sales/arjun50:buyer-2").status, "paid");
  await voidSale("buyer-2");
  assert.equal(reversals.length, 1); assert.equal(reversals[0].amount, 250);
  assert.equal(docs.get("partner_sales/arjun50:buyer-2").status, "reversed");
});

test("summarize: totals split paid / in the refund window / ready; buyers never exposed", () => {
  const now = Date.now(), iso = (n) => new Date(now + n * DAY).toISOString();
  const rows = [
    { data: { status: "paid", cents: 250, at: iso(-10), paidAt: iso(-2), buyer: "x", email: "x@y.z" } },
    { data: { status: "owed", cents: 250, at: iso(-1), payAfter: iso(6) } },
    { data: { status: "owed", cents: 250, at: iso(-9), payAfter: iso(-2) } },
    { data: { status: "void", cents: 0, at: iso(-3) } },
    { data: { status: "self", cents: 0, at: iso(-3) } },
  ];
  const s = summarize(rows, now);
  assert.deepEqual([s.signups, s.paidCents, s.holdCents, s.readyCents, s.voided], [4, 250, 250, 250, 1]);
  assert.ok(!JSON.stringify(s).includes("x@y.z"));
});

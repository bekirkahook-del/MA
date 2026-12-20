// Partner codes (Bekir, Dec 16, 2026). "arjun50" = 50% off the first month of Pro Monthly for a brand-new customer.
// The partner earns $2.50 (half of the $4.99 first payment) for each paid signup, paid out automatically with Stripe Connect.
//
// How the money moves:
//  1. checkout.session.completed (paid) -> recordSale() writes one ledger row, status "owed", payAfter = paid time + hold days.
//  2. Hourly sweeper (partner-payout.mjs) -> payoutPartner() sends a Stripe Transfer of payCents to the partner's connected
//     (Express) account once the hold has passed and the account can receive money. Stripe then pays it out to their bank.
//     The hold equals our refund window (7 days), so a refunded buyer never leaves Bekir paying the partner.
//  3. Full refund or dispute -> voidSale(): unpaid rows are voided; already-paid rows get the transfer reversed.
// The ledger is docs col "partner_sales" (server-only, uid null, so row-level security hides it from every browser).
// The partner's own record is docs col "partner_owner" (same protection): {uids:[...site accounts], acct:"acct_..."}.
import { SB_URL, getDoc, stripe } from "./common.mjs";
import { svc } from "./mail.mjs";
import { canon } from "./identity.mjs";

export const PARTNERS = {
  arjun50: { name: "Arjun", plans: ["monthly"], percent: 50, coupon: "MNA_ARJUN50", payCents: 250, holdDays: 7, ownerEnv: "ARJUN_EMAILS" },
  kenzo50: { name: "Kenzo", plans: ["monthly"], percent: 50, coupon: "MNA_KENZO50", payCents: 250, holdDays: 7, ownerEnv: "KENZO_EMAILS" },
  naram50: { name: "Naram", plans: ["monthly"], percent: 50, coupon: "MNA_NARAM50", payCents: 250, holdDays: 7, ownerEnv: "NARAM_EMAILS" },
  jamari50: { name: "Jamari", plans: ["monthly"], percent: 50, coupon: "MNA_JAMARI50", payCents: 250, holdDays: 7, ownerEnv: "JAMARI_EMAILS" },
};
export const partnerOf = (c) => {
  const k = String(c || "").trim().toLowerCase();
  return Object.hasOwn(PARTNERS, k) ? { code: k, ...PARTNERS[k] } : null;
};
// Days between the buyer's payment and the partner's transfer. PARTNER_HOLD_DAYS (env) overrides; 0 = pay on the next sweep.
export const holdDays = (p) => {
  const e = process.env.PARTNER_HOLD_DAYS;
  return e !== undefined && e !== "" && Number.isFinite(Number(e)) ? Math.max(0, Number(e)) : p.holdDays;
};
// Which partner (if any) does this site account belong to?
export async function partnerForUser(user) {
  if (!user || !user.id) return null;
  for (const code of Object.keys(PARTNERS)) {
    const rec = await getPartnerRec(code);
    if (rec && Array.isArray(rec.uids) && rec.uids.includes(user.id)) return partnerOf(code);
  }
  return null;
}

// ---- partner record (site accounts + Stripe connected account id) ----
export async function getPartnerRec(code) { return (await getDoc("partner_owner", code).catch(() => null)) || null; }
async function putDoc(col, id, data) {
  const r = await fetch(`${SB_URL}/rest/v1/docs?on_conflict=col,id`, { method: "POST", headers: { ...svc(), Prefer: "resolution=merge-duplicates,return=minimal" },
    body: JSON.stringify({ col, id, uid: null, data, updated_at: new Date().toISOString() }), signal: AbortSignal.timeout(8000) });
  if (!r.ok) throw new Error(`docs write ${col}/${id} failed: ${r.status}`);
}
export const savePartnerRec = (code, rec) => putDoc("partner_owner", code, rec);

// The partner's own accounts can never use their own code. Emails (env, Gmail dots and +tags folded) or site account ids (record).
const owners = (p) => String(process.env[p.ownerEnv] || "").split(",").map((s) => canon(s.trim())).filter(Boolean);
export async function isPartnerSelf(p, who) {
  if (!who) return false;
  if (who.email && owners(p).includes(canon(who.email))) return true;
  if (!who.id) return false;
  const rec = await getPartnerRec(p.code);
  return !!(rec && Array.isArray(rec.uids) && rec.uids.includes(who.id));
}
// New customer = never had a plan, a Stripe customer or a used deal.
export const newCustomer = (bill) => !(bill && (bill.sub || bill.paid || bill.customer || bill.offerUsed));

// ---- ledger ----
const rowUrl = (id) => `${SB_URL}/rest/v1/docs?col=eq.partner_sales&id=eq.${encodeURIComponent(id)}`;
export async function listSales(code) {
  const r = await fetch(`${SB_URL}/rest/v1/docs?col=eq.partner_sales&id=like.${encodeURIComponent(code)}:*&select=id,data&limit=1000`, { headers: svc(), signal: AbortSignal.timeout(8000) });
  if (!r.ok) throw new Error("ledger read failed: " + r.status);
  return r.json();
}
// One ledger row per partner + buyer (first writer wins, so a retried webhook can't pay twice).
export async function recordSale(p, uid, o) {
  const email = (o.customer_details && o.customer_details.email) || o.customer_email || "";
  const self = await isPartnerSelf(p, { id: uid, email });
  const now = Date.now();
  const data = {
    partner: p.code, buyer: uid, email, session: o.id || "", paidCents: Number(o.amount_total) || 0,
    cents: self ? 0 : p.payCents, status: self ? "self" : "owed",
    at: new Date(now).toISOString(), payAfter: new Date(now + holdDays(p) * 864e5).toISOString(),
  };
  const r = await fetch(`${SB_URL}/rest/v1/docs?on_conflict=col,id`, { method: "POST", headers: { ...svc(), Prefer: "resolution=ignore-duplicates,return=minimal" },
    body: JSON.stringify({ col: "partner_sales", id: `${p.code}:${uid}`, uid: null, data, updated_at: data.at }) });
  if (!r.ok) throw new Error("partner ledger write failed: " + (await r.text()));
  return data;
}
// Atomic status change: only succeeds if the row still has the status we expect (stops two sweeps paying the same row).
async function moveRow(id, from, data) {
  const r = await fetch(`${rowUrl(id)}&data->>status=eq.${from}`, { method: "PATCH", headers: { ...svc(), Prefer: "return=representation" },
    body: JSON.stringify({ data, updated_at: new Date().toISOString() }), signal: AbortSignal.timeout(8000) });
  if (!r.ok) throw new Error(`ledger move failed: ${r.status}`);
  return (await r.json()).length === 1;
}

// ---- Stripe Connect ----
export async function connectState(acct) {
  if (!acct) return { state: "none", ready: false, needs: [] };
  const a = await stripe("GET", `accounts/${encodeURIComponent(acct)}`);
  const transfersOn = a.capabilities && a.capabilities.transfers === "active";
  const ready = !!(transfersOn && a.payouts_enabled);
  const needs = (a.requirements && a.requirements.currently_due) || [];
  const state = ready ? "ready" : !a.details_submitted ? "incomplete" : "review";
  return { state, ready, needs, payoutsEnabled: !!a.payouts_enabled, detailsSubmitted: !!a.details_submitted };
}
// Creates the partner's Express account once (idempotent) and remembers its id.
export async function ensureAccount(p, user) {
  const rec = (await getPartnerRec(p.code)) || { uids: [user.id] };
  if (rec.acct) return rec.acct;
  const a = await stripe("POST", "accounts", {
    type: "express", country: "US", email: user.email, business_type: "individual",
    capabilities: { transfers: { requested: "true" } },
    business_profile: { product_description: "Referral partner for M&A Prep", url: "https://mnaprep.com" },
    metadata: { partner: p.code, uid: user.id },
  }, { "Idempotency-Key": `ma-partner-acct-${p.code}` });
  await savePartnerRec(p.code, { ...rec, acct: a.id });
  return a.id;
}
// Finds the Stripe charge behind a Checkout Session (subscription sessions reach it through the invoice).
export async function resolveCharge(sessionId) {
  try {
    const s = await stripe("GET", `checkout/sessions/${encodeURIComponent(sessionId)}`);
    let pi = typeof s.payment_intent === "string" ? s.payment_intent : s.payment_intent && s.payment_intent.id;
    if (!pi && s.invoice) {
      const inv = await stripe("GET", `invoices/${encodeURIComponent(typeof s.invoice === "string" ? s.invoice : s.invoice.id)}`);
      if (typeof inv.charge === "string") return inv.charge;
      pi = typeof inv.payment_intent === "string" ? inv.payment_intent : "";
      if (!pi) {
        const ip = await stripe("GET", `invoice_payments?invoice=${encodeURIComponent(inv.id)}&limit=1`);
        const pay = ip.data && ip.data[0] && ip.data[0].payment;
        pi = pay && (typeof pay.payment_intent === "string" ? pay.payment_intent : pay.payment_intent && pay.payment_intent.id);
      }
    }
    if (!pi) return null;
    const intent = await stripe("GET", `payment_intents/${encodeURIComponent(pi)}`);
    return typeof intent.latest_charge === "string" ? intent.latest_charge : (intent.latest_charge && intent.latest_charge.id) || null;
  } catch (e) { console.error("partner resolveCharge", String(e)); return null; }
}

// Pays one owed row. Returns "paid", "void" or "retry". Never throws.
async function payRow(p, rec, row) {
  const d = row.data, id = row.id;
  const group = `partner:${p.code}:${d.buyer}`;
  const claimed = await moveRow(id, "owed", { ...d, status: "paying", claimAt: Date.now() }).catch(() => false);
  if (!claimed) return "retry";
  const back = (extra, status = "owed") => moveRow(id, "paying", { ...d, ...extra, status, attempts: (d.attempts || 0) + 1 }).catch((e) => console.error("partner row restore", id, String(e)));
  try {
    const charge = d.charge || (await resolveCharge(d.session));
    if (charge) {
      const ch = await stripe("GET", `charges/${encodeURIComponent(charge)}`);
      if (ch.refunded === true || ch.disputed === true) { await back({ charge, cents: 0, voidedAt: new Date().toISOString() }, "void"); return "void"; }
    }
    // Already sent (an earlier run died after Stripe took the transfer)? Then just record it.
    const prior = await stripe("GET", `transfers?transfer_group=${encodeURIComponent(group)}&limit=1`);
    const t = (prior.data && prior.data[0]) || (await stripe("POST", "transfers", {
      amount: d.cents, currency: "usd", destination: rec.acct, transfer_group: group,
      ...(charge ? { source_transaction: charge } : {}),
      description: `M&A Prep partner ${p.code}: first-month signup`,
      metadata: { partner: p.code, buyer: d.buyer, session: d.session || "" },
    }, { "Idempotency-Key": `ma-partner-pay-${p.code}-${d.buyer}` }));
    await back({ charge: charge || d.charge || null, transfer: t.id, paidAt: new Date().toISOString(), lastError: null }, "paid");
    return "paid";
  } catch (e) {
    console.error("partner payout failed", id, String(e));
    await back({ lastError: String(e).slice(0, 200) });
    return "retry";
  }
}
// Sends every owed row whose hold has passed, if the partner's Stripe account can receive money. Safe to run any time, any number of times.
export async function payoutPartner(p, now = Date.now()) {
  const out = { paid: 0, voided: 0, waiting: 0, retry: 0, state: "none" };
  const rec = await getPartnerRec(p.code);
  if (!rec || !rec.acct) return out;
  const st = await connectState(rec.acct);
  out.state = st.state;
  const rows = await listSales(p.code);
  // A row stuck in "paying" (a run crashed mid-way) goes back to owed after 30 minutes; the transfer-group check stops a double pay.
  for (const row of rows) if (row.data && row.data.status === "paying" && now - (row.data.claimAt || 0) > 30 * 60 * 1000) {
    await moveRow(row.id, "paying", { ...row.data, status: "owed" }).catch(() => {});
    row.data.status = "owed";
  }
  for (const row of rows) {
    const d = row.data;
    if (!d || d.status !== "owed" || !(d.cents > 0)) continue;
    if (Date.parse(d.payAfter || d.at) > now || !st.ready) { out.waiting++; continue; }
    const res = await payRow(p, rec, row);
    if (res === "paid") out.paid++; else if (res === "void") out.voided++; else out.retry++;
  }
  return out;
}
// Full refund or dispute: unpaid rows are voided; rows already paid out get the transfer reversed.
export async function voidSale(uid) {
  const r = await fetch(`${SB_URL}/rest/v1/docs?col=eq.partner_sales&id=like.*:${encodeURIComponent(uid)}&select=id,data`, { headers: svc() });
  const rows = r.ok ? await r.json() : [];
  for (const row of rows) {
    const d = row.data;
    if (!d) continue;
    if (d.status === "owed") { await moveRow(row.id, "owed", { ...d, status: "void", cents: 0, voidedAt: new Date().toISOString() }).catch((e) => console.error("partner void", String(e))); continue; }
    if (d.status === "paid" && d.transfer) {
      try {
        await stripe("POST", `transfers/${encodeURIComponent(d.transfer)}/reversals`, { amount: d.cents, metadata: { reason: "buyer refund or dispute" } }, { "Idempotency-Key": `ma-partner-rev-${d.transfer}` });
        await moveRow(row.id, "paid", { ...d, status: "reversed", reversedAt: new Date().toISOString() });
      } catch (e) {
        console.error("partner clawback failed", row.id, String(e));
        await moveRow(row.id, "paid", { ...d, status: "clawback_failed", lastError: String(e).slice(0, 200) }).catch(() => {});
      }
    }
  }
}

// Totals for the partner dashboard. Buyers are never shown, only counts, dates and amounts.
export function summarize(rows, now = Date.now()) {
  const t = { signups: 0, paidCents: 0, holdCents: 0, readyCents: 0, voided: 0 };
  const sales = [];
  for (const { data: d } of rows) {
    if (!d || d.status === "self") continue;
    t.signups++;
    if (d.status === "paid") t.paidCents += d.cents;
    else if (d.status === "owed" || d.status === "paying") (Date.parse(d.payAfter || d.at) > now ? (t.holdCents += d.cents) : (t.readyCents += d.cents));
    else if (d.status === "void" || d.status === "reversed" || d.status === "clawback_failed") t.voided++;
    sales.push({ at: d.at, status: d.status, cents: d.status === "void" || d.status === "reversed" ? 0 : d.cents, payAfter: d.payAfter || null, paidAt: d.paidAt || null });
  }
  sales.sort((a, b) => (a.at < b.at ? 1 : -1));
  return { ...t, sales: sales.slice(0, 100) };
}

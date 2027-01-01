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
import { SB_URL, getDoc, stripe, tierOf } from "./common.mjs";
import { svc } from "./mail.mjs";
import { canon } from "./identity.mjs";

export const PARTNERS = {
  arjun50: { name: "Arjun", plans: ["monthly"], percent: 50, coupon: "MNA_ARJUN50", payCents: 250, holdDays: 7, ownerEnv: "ARJUN_EMAILS" },
  kenzo50: { name: "Kenzo", plans: ["monthly"], percent: 50, coupon: "MNA_KENZO50", payCents: 250, holdDays: 7, ownerEnv: "KENZO_EMAILS" },
  naram50: { name: "Naram", plans: ["monthly"], percent: 50, coupon: "MNA_NARAM50", payCents: 250, holdDays: 7, ownerEnv: "NARAM_EMAILS" },
  jamari50: { name: "Jamari", plans: ["monthly"], percent: 50, coupon: "MNA_JAMARI50", payCents: 250, holdDays: 7, ownerEnv: "JAMARI_EMAILS" },
  anna50: { name: "Anna", plans: ["monthly"], percent: 50, coupon: "MNA_ANNA50", payCents: 250, holdDays: 7, ownerEnv: "ANNA_EMAILS" },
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
// ---- database codes (Dec 21, 2026) ----
// Codes made for Instagram followers live in docs col "partner_def" (server-only): {name, handle, claimHash, claimedAt, createdAt}.
// Terms are NOT stored there: every database code gets the same fixed terms below, so a bad row can never change a price or a payout.
// A code is linked to its owner with a one-time claim link (/partner/?claim=<code>.<token>); only the token's sha256 is stored.
// "partner_uid" (id = site account id) points an account at its database code.
export const partnerCodeOk = (c) => /^[a-z][a-z0-9]{2,23}$/.test(String(c || ""));
const dbPartner = (code, d) => ({ code, name: String(d.name || "").slice(0, 40), plans: ["monthly"], percent: 50, coupon: `MNA_${code.toUpperCase()}`, payCents: 250, holdDays: 7, ownerEnv: "", db: true, ...(d.paused ? { paused: true } : {}) });
// Built-in code or an active database code. Use this anywhere a code comes from a buyer or a Stripe event.
// "paused" (switched off on /partner/admin/) stops new checkouts and sign-ups; any=true still finds it, so a sale that was already
// under way is recorded, money already owed still pays out and the partner keeps their dashboard. "off" is the hard stop: nothing pays.
export async function findPartner(c, any = false) {
  const s = partnerOf(c);
  if (s) return s;
  const k = String(c || "").trim().toLowerCase();
  if (!partnerCodeOk(k)) return null;
  const d = await getDoc("partner_def", k).catch(() => null);
  return d && !d.off && (any || !d.paused) ? dbPartner(k, d) : null;
}
// Database codes that have an owner (only those can ever be paid).
export async function claimedDbPartners() {
  const r = await fetch(`${SB_URL}/rest/v1/docs?col=eq.partner_def&data->>claimedAt=not.is.null&select=id,data&limit=5000`, { headers: svc(), signal: AbortSignal.timeout(8000) });
  if (!r.ok) throw new Error("partner_def read failed: " + r.status);
  return (await r.json()).filter((x) => x.data && x.data.claimedAt && !x.data.off).map((x) => dbPartner(x.id, x.data));
}
const sha = async (s) => (await import("node:crypto")).createHash("sha256").update(String(s)).digest("hex");
// "Maya-Lee" -> "mayalee50"; taken -> "mayalee50b", "mayalee50c", ... Letters a-z only, 2-12 of them.
export function codeBase(name) {
  const b = String(name || "").normalize("NFKD").toLowerCase().replace(/[^a-z]/g, "").slice(0, 12);
  return b.length >= 2 ? b : "mna";
}
async function insertDoc(col, id, data) {
  const r = await fetch(`${SB_URL}/rest/v1/docs?on_conflict=col,id`, { method: "POST", headers: { ...svc(), Prefer: "resolution=ignore-duplicates,return=representation" },
    body: JSON.stringify({ col, id, uid: null, data, updated_at: new Date().toISOString() }), signal: AbortSignal.timeout(8000) });
  if (!r.ok) throw new Error(`docs insert ${col}/${id} failed: ${r.status}`);
  return (await r.json().catch(() => [])).length === 1; // false = id already taken
}
// Makes one new database code for {name, handle}. Returns {code, token} (the token is shown once, never stored in plain text).
// {code} asks for that exact code (null if it is taken); {kind:"ambassador"} marks campus ambassadors.
export async function mintPartner({ name, handle, code: want, kind }, now = Date.now()) {
  const base = codeBase(name), h = String(handle || "").trim().replace(/^@/, "").toLowerCase().slice(0, 40);
  const { randomBytes } = await import("node:crypto");
  const token = randomBytes(18).toString("base64url");
  const data = { name: String(name || "").trim().slice(0, 40) || base, handle: h, claimHash: await sha(token), claimedAt: null, createdAt: new Date(now).toISOString(), ...(kind ? { kind } : {}) };
  if (want) return partnerCodeOk(want) && !partnerOf(want) && (await insertDoc("partner_def", want, data)) ? { code: want, token } : null;
  const tries = [base + "50", ..."bcdefghjkmnpqrstuvwxyz".split("").map((x) => base + "50" + x)];
  for (const code of tries) {
    if (partnerOf(code)) continue;
    if (await insertDoc("partner_def", code, data)) return { code, token };
  }
  throw new Error("no free code for " + base);
}
// Links a database code to the signed-in account, once. Returns {ok:true, code} or {error, why}.
export async function claimPartner(user, code, token) {
  const k = String(code || "").trim().toLowerCase();
  if (!user || !user.id) return { error: "Sign in first", why: "signin" };
  if (!partnerCodeOk(k) || partnerOf(k) || !token) return { error: "That claim link isn't valid.", why: "bad" };
  const d = await getDoc("partner_def", k);
  if (!d || d.off || d.paused) return { error: "That claim link isn't valid.", why: "bad" };
  const mine = await getDoc("partner_uid", user.id).catch(() => null);
  if (d.claimedAt) return mine && mine.code === k ? { ok: true, code: k } : { error: "This code was already claimed. If that wasn't you, DM @mnaprep on Instagram.", why: "taken" };
  const { timingSafeEqual } = await import("node:crypto");
  const a = Buffer.from(await sha(token), "hex"), b = Buffer.from(String(d.claimHash || ""), "hex");
  if (a.length !== b.length || !timingSafeEqual(a, b)) return { error: "That claim link isn't valid.", why: "bad" };
  if (mine || (await partnerForUser(user))) return { error: "This account already has a partner code.", why: "has_code" };
  // Claim first, atomically: only the request that flips claimedAt from null wins.
  const now = new Date().toISOString();
  const r = await fetch(`${SB_URL}/rest/v1/docs?col=eq.partner_def&id=eq.${encodeURIComponent(k)}&data->>claimedAt=is.null`, { method: "PATCH", headers: { ...svc(), Prefer: "return=representation" },
    body: JSON.stringify({ data: { ...d, claimHash: null, claimedAt: now, uid: user.id }, updated_at: now }), signal: AbortSignal.timeout(8000) });
  if (!r.ok) throw new Error("partner claim failed: " + r.status);
  if ((await r.json()).length !== 1) return { error: "This code was already claimed.", why: "taken" };
  await savePartnerRec(k, { ...((await getPartnerRec(k)) || {}), uids: [user.id] });
  await putDoc("partner_uid", user.id, { code: k });
  return { ok: true, code: k };
}

// Which partner (if any) does this site account belong to?
export async function partnerForUser(user) {
  if (!user || !user.id) return null;
  const link = await getDoc("partner_uid", user.id).catch(() => null);
  if (link && link.code) { const p = await findPartner(link.code, true); if (p) return p; }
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
// Stripe refuses to make partner accounts until the M&A Prep Stripe account itself has Connect switched on and its platform
// profile filled in (owner-only steps in the Stripe Dashboard). Only those two refusals count as "off"; an outage never does.
export const connectIsOff = (e) => /signed up for connect|dashboard\.stripe\.com\/(settings\/)?connect|platform.?profile/i.test(String((e && e.message) || e || ""));
// Last thing Stripe told us about Connect: docs "partner_meta/connect" {state:"on"|"off", at, error}. No row = no partner has tried yet.
export const connectHealth = async () => (await getDoc("partner_meta", "connect").catch(() => null)) || { state: "unproven" };
// Returns true only when the state changed, so the owner is told once, not on every try.
export async function noteConnect(state, error = "", now = Date.now()) {
  const was = await connectHealth();
  if (was.state === state) return false;
  await putDoc("partner_meta", "connect", { state, at: new Date(now).toISOString(), ...(error ? { error: String(error).slice(0, 200) } : {}) });
  return true;
}
// Creates the partner's Express account once (idempotent) and remembers its id.
export async function ensureAccount(p, user) {
  const rec = (await getPartnerRec(p.code)) || { uids: [user.id] };
  if (rec.acct) return rec.acct;
  // Stripe replays a failed answer for the same idempotency key for a day, so each Connect refusal moves on to a fresh key.
  const tries = Number(rec.acctTries) || 0;
  let a;
  try { a = await stripe("POST", "accounts", {
    type: "express", country: "US", email: user.email, business_type: "individual",
    capabilities: { transfers: { requested: "true" } },
    business_profile: { product_description: "Referral partner for M&A Prep", url: "https://mnaprep.com" },
    metadata: { partner: p.code, uid: user.id },
  }, { "Idempotency-Key": `ma-partner-acct-${p.code}${tries ? "-" + tries : ""}` }); }
  catch (e) { if (connectIsOff(e)) await savePartnerRec(p.code, { ...rec, acctTries: tries + 1 }); throw e; }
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
  if (!rec || !rec.acct) { // no payout account yet: nothing can be sent, but the sweep log still shows who is owed
    out.waiting = (await listSales(p.code)).filter(({ data: d }) => d && d.status === "owed" && d.cents > 0).length;
    return out;
  }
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

// ---- sign-up attribution + partner dashboard data (Dec 22, 2026) ----
// Free sign-ups are recorded too, not only paid ones: docs col "partner_refs", id = the new account's id (server-only, uid null).
// One partner per account, first touch wins and is locked (insert ignores duplicates). Only masked contact details are stored,
// so the partner page can show "ja***@g***.com" without the raw email ever leaving the server.
export const ATTR_MAX_AGE_MS = 7 * 864e5; // a sign-up counts only if the account is at most 7 days old when it reports the code
export function maskEmail(e) {
  const [u, d] = String(e || "").trim().toLowerCase().split("@");
  if (!u || !d) return "";
  const dot = d.indexOf(".");
  return u.slice(0, 2) + "***@" + (dot > 0 ? d[0] + "***" + d.slice(dot) : d[0] + "***");
}
export function maskName(n) {
  const parts = String(n || "").trim().split(/\s+/).filter((x) => /\p{L}/u.test(x));
  if (!parts.length) return "";
  const first = parts[0].slice(0, 20);
  return parts.length > 1 ? `${first} ${parts[parts.length - 1][0].toUpperCase()}.` : first;
}
const srcOk = (s) => { const x = String(s || "").toLowerCase().replace(/[^a-z0-9_-]/g, "").slice(0, 20); return x || "link"; };
const metaName = (u) => (u && u.user_metadata && (u.user_metadata.full_name || u.user_metadata.name)) || "";
const refRow = (p, who, src, now) => ({ partner: p.code, at: new Date(now).toISOString(), src: srcOk(src), who: maskEmail(who.email), name: maskName(who.name), created: who.created || null });

// Called by the signed-in new account (from the stored partner link). Returns {ok, code, already?} or {why}.
export async function attributeSignup(user, code, src, now = Date.now()) {
  if (!user || !user.id) return { why: "signin" };
  const p = await findPartner(code);
  if (!p) return { why: "bad" };
  const created = Date.parse(user.created_at || "");
  if (!created || now - created > ATTR_MAX_AGE_MS) return { why: "old" };
  if ((await isPartnerSelf(p, user)) || (await partnerForUser(user))) return { why: "self" };
  const fresh = await insertDoc("partner_refs", user.id, refRow(p, { email: user.email, name: metaName(user), created: user.created_at }, src, now));
  if (fresh) return { ok: true, code: p.code };
  const cur = await getDoc("partner_refs", user.id).catch(() => null);
  return { ok: true, code: (cur && cur.partner) || p.code, already: true };
}
// A paid checkout with the code always counts as that partner's sign-up (no age check: they paid with it).
export async function noteCheckoutRef(p, uid, email, now = Date.now()) {
  if (!uid) return false;
  return insertDoc("partner_refs", uid, refRow(p, { email }, "checkout", now));
}
async function readAll(url) {
  const r = await fetch(url, { headers: svc(), signal: AbortSignal.timeout(8000) });
  if (!r.ok) throw new Error("partner read failed: " + r.status);
  return r.json();
}
export const listRefs = (code) => readAll(`${SB_URL}/rest/v1/docs?col=eq.partner_refs&data->>partner=eq.${encodeURIComponent(code)}&select=id,data&limit=2000`);
export async function billsFor(uids) {
  const out = {};
  for (let i = 0; i < uids.length; i += 80) {
    const chunk = uids.slice(i, i + 80).filter((u) => /^[0-9a-f-]{8,40}$/i.test(u));
    if (!chunk.length) continue;
    for (const r of await readAll(`${SB_URL}/rest/v1/docs?col=eq.billing&id=in.(${chunk.join(",")})&select=id,data`)) out[r.id] = r.data;
  }
  return out;
}
// ET calendar day (same days the stats page uses).
export const etDay = (t) => new Intl.DateTimeFormat("en-CA", { timeZone: "America/New_York" }).format(new Date(t));
const visitSince = (now, days) => etDay(now - (days - 1) * 864e5);
// Link visitors: one row per visitor per ET day whose visit carried utm_campaign=<code> (the /join/ link adds it).
export async function visitDays(code, now = Date.now(), days = 30) {
  const rows = await readAll(`${SB_URL}/rest/v1/docs?col=eq.visits&id=gte.${visitSince(now, days)}&data->>cmp=eq.${encodeURIComponent(code)}&select=id&limit=5000`);
  return rows.map((r) => String(r.id).slice(0, 10));
}

// Pure: everything the partner page shows, from the raw rows. Nothing here can leak a buyer's raw email.
const PAID_TIERS = ["pro", "season", "max"];
export function buildDashboard({ refs = [], sales = [], bills = {}, visits = [], now = Date.now(), days = 30 }) {
  const byUid = new Map();
  for (const { id, data: d } of refs) if (d) byUid.set(id, { uid: id, at: d.at, who: d.who || "", name: d.name || "", src: d.src || "link" });
  const live = (s) => s && s.status !== "self";
  for (const { data: d } of sales) {
    if (!live(d)) continue;
    const r = byUid.get(d.buyer) || { uid: d.buyer, at: d.at, who: maskEmail(d.email), name: "", src: "checkout" };
    r.sale = d; byUid.set(d.buyer, r);
  }
  const list = [...byUid.values()].map((r) => {
    const s = r.sale, gone = s && ["void", "reversed", "clawback_failed"].includes(s.status);
    const tier = tierOf(bills[r.uid] || null, now);
    const status = s && !gone ? "pro_code" : PAID_TIERS.includes(tier) ? "pro" : tier === "trial" || tier === "club" ? "trial" : gone ? "refunded" : "free";
    return { at: r.at, who: r.who, name: r.name, src: r.src, status, cents: s && !gone ? s.cents : 0,
      pay: s ? { status: s.status, payAfter: s.payAfter || null, paidAt: s.paidAt || null } : null, convertedAt: s && !gone ? s.at : null };
  }).sort((a, b) => (a.at < b.at ? 1 : -1));
  const sum = summarize(sales, now);
  const series = [];
  for (let i = days - 1; i >= 0; i--) series.push({ d: etDay(now - i * 864e5), visits: 0, signups: 0, pro: 0 });
  const idx = new Map(series.map((s, i) => [s.d, i]));
  const add = (d, k) => { const i = idx.get(d); if (i !== undefined) series[i][k]++; };
  for (const d of visits) add(d, "visits");
  for (const r of list) { if (r.at) add(etDay(r.at), "signups"); if (r.convertedAt) add(etDay(r.convertedAt), "pro"); }
  const sources = {};
  for (const r of list) sources[r.src] = (sources[r.src] || 0) + 1;
  const signups = list.length, pro = list.filter((r) => r.status === "pro_code").length;
  return {
    totals: { visitors30: visits.length, signups, signups30: series.reduce((n, s) => n + s.signups, 0), pro, proAny: list.filter((r) => r.status === "pro_code" || r.status === "pro").length,
      conv: signups ? Math.round((pro / signups) * 1000) / 10 : 0, earnedCents: sum.paidCents + sum.holdCents + sum.readyCents, paidCents: sum.paidCents, holdCents: sum.holdCents, readyCents: sum.readyCents, voided: sum.voided },
    signupsList: list.slice(0, 200).map(({ convertedAt, ...r }) => r), series, sources, sales: sum.sales,
  };
}
export async function loadDashboard(p, now = Date.now()) {
  const [refs, sales, visits] = await Promise.all([listRefs(p.code), listSales(p.code), visitDays(p.code, now).catch(() => [])]);
  const uids = [...new Set([...refs.map((r) => r.id), ...sales.map((s) => s.data && s.data.buyer).filter(Boolean)])];
  const bills = await billsFor(uids).catch(() => ({}));
  return buildDashboard({ refs, sales, bills, visits, now });
}

// Owner overview: every partner code with its sign-ups, Pro conversions and money. Pure part first, then the loader.
export function partnerOverview({ partners = [], refs = [], sales = [], visits = [], now = Date.now() }) {
  const rows = new Map(partners.map((p) => [p.code, { code: p.code, name: p.name || "", claimed: p.claimed !== false, ...(p.db ? { db: true, paused: !!p.paused, kind: p.kind } : {}), visitors30: 0, signups: 0, signups30: 0, pro: 0, earnedCents: 0, paidCents: 0, holdCents: 0, readyCents: 0 }]));
  const get = (c) => { if (!rows.has(c)) rows.set(c, { code: c, name: "", claimed: false, visitors30: 0, signups: 0, signups30: 0, pro: 0, earnedCents: 0, paidCents: 0, holdCents: 0, readyCents: 0 }); return rows.get(c); };
  const since = etDay(now - 29 * 864e5), seen = new Set();
  for (const { id, data: d } of refs) { if (!d || !d.partner) continue; const r = get(d.partner); r.signups++; if (d.at && etDay(d.at) >= since) r.signups30++; seen.add(d.partner + ":" + id); }
  const byCode = {};
  for (const s of sales) { const d = s.data; if (!d || !d.partner) continue; (byCode[d.partner] = byCode[d.partner] || []).push(s); }
  for (const [code, list] of Object.entries(byCode)) {
    const r = get(code), sum = summarize(list, now);
    for (const { data: d } of list) if (d.status !== "self" && !seen.has(code + ":" + d.buyer)) { r.signups++; if (etDay(d.at) >= since) r.signups30++; }
    r.pro = list.filter(({ data: d }) => d.status !== "self" && !["void", "reversed", "clawback_failed"].includes(d.status)).length;
    Object.assign(r, { paidCents: sum.paidCents, holdCents: sum.holdCents, readyCents: sum.readyCents, earnedCents: sum.paidCents + sum.holdCents + sum.readyCents });
  }
  for (const c of visits) if (c) get(c).visitors30++;
  return [...rows.values()].sort((a, b) => b.signups - a.signups || b.visitors30 - a.visitors30 || a.code.localeCompare(b.code));
}
export async function loadOverview(now = Date.now()) {
  const defs = await readAll(`${SB_URL}/rest/v1/docs?col=eq.partner_def&select=id,data&limit=5000`).catch(() => []);
  const partners = [...Object.entries(PARTNERS).map(([code, p]) => ({ code, name: p.name, claimed: true })),
    ...defs.filter((x) => x.data && !x.data.off).map((x) => ({ code: x.id, name: String(x.data.name || ""), claimed: !!x.data.claimedAt, db: true, paused: !!x.data.paused, kind: x.data.kind || "creator" }))];
  const [refs, sales, vis] = await Promise.all([
    readAll(`${SB_URL}/rest/v1/docs?col=eq.partner_refs&select=id,data&limit=10000`),
    readAll(`${SB_URL}/rest/v1/docs?col=eq.partner_sales&select=id,data&limit=10000`),
    readAll(`${SB_URL}/rest/v1/docs?col=eq.visits&id=gte.${visitSince(now, 30)}&data->>src=eq.partner&select=cmp:data->>cmp&limit=20000`).catch(() => []),
  ]);
  const codes = new Set(partners.map((p) => p.code));
  return partnerOverview({ partners, refs, sales, visits: vis.map((v) => String(v.cmp || "").toLowerCase()).filter((c) => codes.has(c)), now });
}

// Starts a Stripe Checkout for a signed-in user. Prices live here, so no Stripe dashboard setup is needed.
import { json, getUser, stripe, getBilling, SITE, hitLimit, tooMany, getClub, clubActive, getClubRec, clubCodeOk } from "./_lib/common.mjs";
import { clubQuote } from "./_lib/clubprice.mjs";
import { codeOk } from "./_lib/deal.mjs";
import { partnerOf, findPartner, newCustomer } from "./_lib/partner.mjs";

const PLANS = {
  monthly:  { name: "M&A Pro (Monthly)",  amount: 999,  interval: "month" },
  max:      { name: "M&A Max (Monthly)",  amount: 1999, interval: "month" },
  maxyearly:{ name: "M&A Max (Yearly)",   amount: 12999, interval: "year" },
  yearly:   { name: "M&A Pro (Yearly)",   amount: 6999, interval: "year" },
  season:   { name: "M&A Pro Season Pass (4 months)", amount: 2900 }, // one-time
};

// New-member deal (Bekir, Dec 14, 2026): $4.49 first month (then $9.99) or $44.90 first year (then $69.99).
// Needs the account's own code (sent by newuser-offer-mail.mjs, see _lib/deal.mjs). Only for accounts under OFFER_DAYS old
// that never paid. Coupons are created on first use.
const OFFER_DAYS = 30;
const OFFER = {
  monthly: { id: "MNA_NEW_M449", amount_off: 999 - 449, name: "New member: $4.49 first month" },
  yearly:  { id: "MNA_NEW_Y4490", amount_off: 6999 - 4490, name: "New member: $44.90 first year" },
};
export function offerOk(user, bill, now = Date.now()) {
  const age = (now - Date.parse((user && user.created_at) || 0)) / 864e5;
  if (!(age >= 0 && age < OFFER_DAYS)) return false;
  return !(bill && (bill.sub || bill.paid || bill.customer || bill.offerUsed));
}
async function ensureCoupon(c) {
  try { await stripe("GET", `coupons/${c.id}`); return c.id; } catch (e) {}
  try { await stripe("POST", "coupons", { id: c.id, amount_off: c.amount_off, currency: "usd", duration: "once", name: c.name }); }
  catch (e) { if (!/already exists/i.test(String(e))) throw e; }
  return c.id;
}

// Partner percent-off coupon, first month only. Created on first use.
async function ensurePercentCoupon(p) {
  try { await stripe("GET", `coupons/${p.coupon}`); return p.coupon; } catch (e) {}
  try { await stripe("POST", "coupons", { id: p.coupon, percent_off: p.percent, duration: "once", name: `${p.code}: ${p.percent}% off first month` }); }
  catch (e) { if (!/already exists/i.test(String(e))) throw e; }
  return p.coupon;
}

export default async (req) => {
  if (req.method !== "POST") return json(405, { error: "POST only" });
  if (!(process.env.STRIPE_SECRET_KEY || process.env.STripeSecretKey) || !(process.env.SUPABASE_SERVICE_ROLE_KEY_good || process.env.SUPABASE_SERVICE_ROLE_KEY)) return json(503, { error: "Payments aren't set up yet", code: "no_key" });
  const user = await getUser(req);
  if (!user || !user.id) return json(401, { error: "Sign in first", code: "not_granted" });
  if (!(await hitLimit("checkout", user.id, 12, 3600))) return tooMany(); // 12 checkout starts per account per hour
  const reqBody = await req.json().catch(() => ({}));
  const { plan } = reqBody;
  let P = typeof plan === "string" && Object.hasOwn(PLANS, plan) ? PLANS[plan] : null, clubMeta = null;
  if (plan === "club") {
    // Club plan: the price is computed here from the member count, never trusted from the browser.
    const q = clubQuote(reqBody.members);
    if (!q.ok) return json(400, { error: q.error, contact: !!q.contact });
    const code = String(reqBody.code || "").toLowerCase();
    if (!clubCodeOk(code)) return json(400, { error: "Create your club in the app first, then come back to subscribe." });
    // The buyer must be the club's owner on the server's club record (not a flag in their own profile), and nobody else may already hold a plan on it.
    let rec; try { rec = await getClubRec(code); } catch (e) { console.error("checkout club read", String(e)); return json(503, { error: "Couldn't check your club. Try again in a minute." }); }
    if (!rec) return json(400, { error: "We can't find that club yet. Open your club in the app once, then try again." });
    if (rec.gone) return json(400, { error: "That club was disbanded." });
    if (rec.owner !== user.id) return json(403, { error: "Only the club's owner can subscribe. Open your club in the app and try again." });
    const existing = await getClub(code);
    if (existing && existing.officer !== user.id && clubActive(existing) && !existing.cancelAtEnd) return json(409, { error: "This club already has a plan, paid by a previous owner. You can start your own once it ends." });
    if (existing && existing.officer === user.id && clubActive(existing) && !existing.cancelAtEnd) return json(409, { error: "Your club already has an active plan. Use Manage billing to change it." });
    const name = String(rec.name || "Club").slice(0, 40);
    P = { name: `M&A Pro Club Plan (${q.seats} seats)${name ? " · " + name : ""}`, amount: q.totalCents, interval: "month" };
    clubMeta = { club: code, seats: String(q.seats) };
  }
  if (!P) return json(400, { error: "Unknown plan" });

  const bill = await getBilling(user.id);
  let coupon = null, partner = null;
  if (reqBody.promo) {
    // Partner code (Dec 16, 2026): e.g. arjun50 = 50% off the first month of Pro Monthly, new customers only, never for the partner's own account.
    const p = await findPartner(reqBody.promo);
    if (!p) return json(400, { error: "That promo code isn't valid.", code: "promo_bad" });
    if (!p.plans.includes(plan)) return json(400, { error: "This code works on Pro Monthly only.", code: "promo_plan" });
    // The partner may use their own code for the discount; recordSale() pays them nothing on their own purchase.
    if (!newCustomer(bill)) return json(409, { error: "This code is only for new members who haven't had a paid plan. Regular prices still apply.", code: "promo_ineligible" });
    try { coupon = await ensurePercentCoupon(p); } catch (e) { console.error("checkout partner coupon", String(e)); return json(502, { error: "Couldn't load the code. Try again in a minute." }); }
    partner = p;
  } else if (reqBody.code && OFFER[plan]) {
    if (!(await codeOk(user.id, String(reqBody.code)))) return json(400, { error: "That code doesn't match your account. Use the code from your own email.", code: "offer_badcode" });
    if (!offerOk(user, bill)) return json(409, { error: "This deal is only for new members who haven't had a paid plan. Regular prices still apply.", code: "offer_ineligible" });
    try { coupon = await ensureCoupon(OFFER[plan]); } catch (e) { console.error("checkout coupon", String(e)); return json(502, { error: "Couldn't load the deal. Try again in a minute." }); }
  }
  const price_data = { currency: "usd", unit_amount: P.amount, product_data: { name: P.name } };
  if (P.interval) price_data.recurring = { interval: P.interval };
  const params = {
    mode: P.interval ? "subscription" : "payment",
    line_items: { 0: { quantity: 1, price_data } },
    client_reference_id: user.id,
    success_url: `${SITE}/?checkout=success`,
    cancel_url: `${SITE}/?checkout=cancel`,
    ...(coupon ? { discounts: { 0: { coupon } } } : { allow_promotion_codes: "true" }),
    billing_address_collection: "auto",
    custom_text: { submit: { message: coupon
      ? `New-member price for your first ${P.interval}, then it renews at $${(P.amount / 100).toFixed(2)} every ${P.interval} until you cancel. Cancel anytime in Settings. By subscribing you agree to the Terms (${SITE}/terms/) and Refund Policy (${SITE}/refund/).`
      : P.interval
      ? `Renews automatically every ${P.interval} at the same price until you cancel. Cancel anytime in Settings. By subscribing you agree to the Terms (${SITE}/terms/) and Refund Policy (${SITE}/refund/).`
      : `One-time payment, no renewal. By paying you agree to the Terms (${SITE}/terms/) and Refund Policy (${SITE}/refund/).` } },
    metadata: { uid: user.id, plan, ...(clubMeta || {}), ...(coupon ? { offer: coupon } : {}), ...(partner ? { partner: partner.code } : {}) },
  };
  if (bill && bill.customer) params.customer = bill.customer;
  else { params.customer_email = user.email; if (!P.interval) params.customer_creation = "always"; }
  if (P.interval) params.subscription_data = { metadata: { uid: user.id, plan, ...(clubMeta || {}) } };
  try {
    const s = await stripe("POST", "checkout/sessions", params);
    return json(200, { url: s.url });
  } catch (e) { console.error("checkout", String(e)); return json(502, { error: "Couldn't start checkout. Try again in a minute." }); }
};

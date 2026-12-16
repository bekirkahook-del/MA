// Partner codes (Bekir, Dec 16, 2026). "arjun50" = 50% off the first month of Pro Monthly for a brand-new customer,
// and the partner earns $2.50 for each paid signup. Money is never moved here: every paid use is written to a ledger
// (docs col "partner_sales", server-only, uid null) so the payout can be checked and sent from that list.
import { SB_URL, getDoc } from "./common.mjs";
import { svc } from "./mail.mjs";
import { canon } from "./identity.mjs";

export const PARTNERS = {
  arjun50: { name: "Arjun", plans: ["monthly"], percent: 50, coupon: "MNA_ARJUN50", payCents: 250, ownerEnv: "ARJUN_EMAILS" },
};
export const partnerOf = (c) => {
  const k = String(c || "").trim().toLowerCase();
  return Object.hasOwn(PARTNERS, k) ? { code: k, ...PARTNERS[k] } : null;
};
// The partner's own accounts. Kept out of the public repo: a server-only docs row (col "partner_owner", id = code, uid null)
// holds {uids:[...]}, and an optional env var lists emails (comma list). Gmail dots and +tags are folded by canon().
const owners = (p) => String(process.env[p.ownerEnv] || "").split(",").map((s) => canon(s.trim())).filter(Boolean);
export async function isPartnerSelf(p, who) {
  if (!who) return false;
  if (who.email && owners(p).includes(canon(who.email))) return true;
  if (!who.id) return false;
  const d = await getDoc("partner_owner", p.code).catch(() => null);
  return !!(d && Array.isArray(d.uids) && who.id && d.uids.includes(who.id));
}
// New customer = never had a plan, a Stripe customer or a used deal.
export const newCustomer = (bill) => !(bill && (bill.sub || bill.paid || bill.customer || bill.offerUsed));

// One ledger row per partner + buyer (first writer wins, so a retried webhook can't pay twice).
export async function recordSale(p, uid, o) {
  const email = (o.customer_details && o.customer_details.email) || o.customer_email || "";
  const self = await isPartnerSelf(p, { id: uid, email });
  const data = { partner: p.code, buyer: uid, email, session: o.id || "", cents: self ? 0 : p.payCents, status: self ? "self" : "owed", at: new Date().toISOString() };
  const r = await fetch(`${SB_URL}/rest/v1/docs?on_conflict=col,id`, { method: "POST", headers: { ...svc(), Prefer: "resolution=ignore-duplicates,return=minimal" },
    body: JSON.stringify({ col: "partner_sales", id: `${p.code}:${uid}`, uid: null, data, updated_at: data.at }) });
  if (!r.ok) throw new Error("partner ledger write failed: " + (await r.text()));
  return data;
}
// Full refund or dispute: any still-unpaid ledger row for this buyer is voided.
export async function voidSale(uid) {
  const r = await fetch(`${SB_URL}/rest/v1/docs?col=eq.partner_sales&id=like.*:${encodeURIComponent(uid)}&select=id,data`, { headers: svc() });
  const rows = r.ok ? await r.json() : [];
  for (const row of rows) {
    if (!row.data || row.data.status !== "owed") continue;
    await fetch(`${SB_URL}/rest/v1/docs?on_conflict=col,id`, { method: "POST", headers: { ...svc(), Prefer: "resolution=merge-duplicates,return=minimal" },
      body: JSON.stringify({ col: "partner_sales", id: row.id, uid: null, data: { ...row.data, status: "void", cents: 0 }, updated_at: new Date().toISOString() }) });
  }
}

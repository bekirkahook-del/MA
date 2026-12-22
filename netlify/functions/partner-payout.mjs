// Hourly: pays every partner's owed signups whose refund-window hold has passed (see _lib/partner.mjs). Safe to run any time.
import { json } from "./_lib/common.mjs";
import { PARTNERS, partnerOf, payoutPartner, claimedDbPartners } from "./_lib/partner.mjs";

export default async () => {
  if (!(process.env.STRIPE_SECRET_KEY || process.env.STripeSecretKey)) return json(200, { skipped: "no stripe key" });
  const out = {};
  let db = [];
  try { db = await claimedDbPartners(); } catch (e) { console.error("partner-payout db list", String(e)); }
  for (const p of [...Object.keys(PARTNERS).map(partnerOf), ...db]) {
    try { out[p.code] = await payoutPartner(p); }
    catch (e) { console.error("partner-payout", p.code, String(e)); out[p.code] = { error: String(e).slice(0, 120) }; }
  }
  return json(200, out);
};
export const config = { schedule: "@hourly" };

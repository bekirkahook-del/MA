// Hourly: pays every partner's owed signups whose refund-window hold has passed (see _lib/partner.mjs). Safe to run any time.
import { json } from "./_lib/common.mjs";
import { PARTNERS, partnerOf, payoutPartner } from "./_lib/partner.mjs";

export default async () => {
  if (!(process.env.STRIPE_SECRET_KEY || process.env.STripeSecretKey)) return json(200, { skipped: "no stripe key" });
  const out = {};
  for (const code of Object.keys(PARTNERS)) {
    try { out[code] = await payoutPartner(partnerOf(code)); }
    catch (e) { console.error("partner-payout", code, String(e)); out[code] = { error: String(e).slice(0, 120) }; }
  }
  return json(200, out);
};
export const config = { schedule: "@hourly" };

// Hourly: pays every partner's owed signups whose refund-window hold has passed (see _lib/partner.mjs). Safe to run any time.
import { json } from "./_lib/common.mjs";
import { allPartnerCodes, findPartner, payoutPartner } from "./_lib/partner.mjs";

export default async () => {
  if (!(process.env.STRIPE_SECRET_KEY || process.env.STripeSecretKey)) return json(200, { skipped: "no stripe key" });
  const out = {};
  for (const code of await allPartnerCodes()) {
    try { const p = await findPartner(code, true); if (p) out[code] = await payoutPartner(p); }
    catch (e) { console.error("partner-payout", code, String(e)); out[code] = { error: String(e).slice(0, 120) }; }
  }
  return json(200, out);
};
export const config = { schedule: "@hourly" };

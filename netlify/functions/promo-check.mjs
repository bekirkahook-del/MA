// Is this a live partner/ambassador code? GET ?code=alex50 -> {ok:true, percent} or {ok:false}. Used by js/rewards.js
// before it saves a code, so database codes work without listing them in the site's JavaScript. Reveals nothing else.
import { json, hitLimit, tooMany, clientIp } from "./_lib/common.mjs";
import { findPartner } from "./_lib/partner.mjs";

export default async (req, context) => {
  if (!(await hitLimit("promo-check", clientIp(req, context), 60, 3600))) return tooMany();
  const code = new URL(req.url).searchParams.get("code") || "";
  const p = await findPartner(code).catch(() => null);
  return json(200, p ? { ok: true, code: p.code, percent: p.percent } : { ok: false });
};

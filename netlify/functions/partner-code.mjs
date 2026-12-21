// Public lookup for a partner code (Dec 21, 2026): GET ?c=maya50 -> {ok, code, name, percent}.
// Used by /join/<code> and the "code applied" bar, so codes made in the database work without a deploy.
// Returns only the partner's first name and the discount: never the handle, owner or anything else.
import { json, hitLimit, tooMany } from "./_lib/common.mjs";
import { clientIp } from "./_lib/security.mjs";
import { findPartner, partnerCodeOk } from "./_lib/partner.mjs";

export default async (req, context) => {
  if (req.method !== "GET") return json(405, { error: "GET only" });
  if (!(await hitLimit("partner-code", clientIp(req, context), 120, 3600))) return tooMany();
  const c = String(new URL(req.url).searchParams.get("c") || "").trim().toLowerCase();
  if (!partnerCodeOk(c)) return json(404, { ok: false });
  const p = await findPartner(c).catch(() => null);
  if (!p) return json(404, { ok: false });
  return json(200, { ok: true, code: p.code, name: p.name, percent: p.percent, plans: p.plans });
};

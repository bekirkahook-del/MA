// Owner-only: makes partner codes in the database, no deploy needed (Dec 21, 2026).
// POST {people:[{name:"Maya", handle:"maya.ib"}, ...]} (max 25) with the owner's Bearer token.
// Returns [{name, handle, code, joinUrl, claimUrl}] or {handle, skipped:"exists", code} when that handle already has a code.
// The claim link is shown once: only its sha256 is stored, so a lost link means minting a new code.
import { json, getUser, isOwnerUser, hitLimit, tooMany, SITE, SB_URL } from "./_lib/common.mjs";
import { svc } from "./_lib/mail.mjs";
import { mintPartner } from "./_lib/partner.mjs";

async function codeForHandle(h) {
  const r = await fetch(`${SB_URL}/rest/v1/docs?col=eq.partner_def&data->>handle=eq.${encodeURIComponent(h)}&select=id&limit=1`, { headers: svc(), signal: AbortSignal.timeout(8000) });
  if (!r.ok) throw new Error("handle lookup failed: " + r.status);
  const rows = await r.json();
  return rows[0] ? rows[0].id : null;
}

export default async (req) => {
  if (req.method !== "POST") return json(405, { error: "POST only" });
  const user = await getUser(req);
  if (!(await isOwnerUser(user))) return json(403, { error: "Owner only" });
  if (!(await hitLimit("partner-mint", user.id, 10, 3600))) return tooMany();
  const b = await req.json().catch(() => ({}));
  const people = Array.isArray(b.people) ? b.people.slice(0, 25) : [];
  if (!people.length) return json(400, { error: "Send people: [{name, handle}]" });
  const out = [];
  for (const x of people) {
    const name = String((x && x.name) || "").trim().slice(0, 40), handle = String((x && x.handle) || "").trim().replace(/^@/, "").toLowerCase().slice(0, 40);
    if (!handle) { out.push({ name, error: "handle required" }); continue; }
    try {
      const have = await codeForHandle(handle);
      if (have) { out.push({ name, handle, code: have, skipped: "exists" }); continue; }
      const { code, token } = await mintPartner({ name: name || handle, handle });
      out.push({ name, handle, code, joinUrl: `${SITE}/join/${code}`, claimUrl: `${SITE}/partner/?claim=${code}.${token}` });
    } catch (e) { console.error("partner-mint", handle, String(e)); out.push({ name, handle, error: "mint failed" }); }
  }
  return json(200, { ok: true, made: out.filter((o) => o.claimUrl).length, people: out });
};

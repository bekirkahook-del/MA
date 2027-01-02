// Owner-only admin for the creator and campus-ambassador programs. Used by /partner/admin/.
// POST {action, ...} with the owner's sign-in token (a confirmed owner account; see isOwnerUser).
//  list        -> ambassador applications + every partner code with its sign-ups, money and status
//  approve     {app, code}              -> makes the code from an application and emails the applicant their claim link
//  add         {code, name, email, kind, send} -> makes a code for a creator who said yes (email only if send:true)
//  reject      {app}                    -> marks an application rejected (no email)
//  deactivate  {code} / reactivate {code} -> stops or restarts new checkouts with the code; money already owed still pays out
// Codes are the database codes from _lib/partner.mjs (docs col "partner_def"): live at checkout at once, no deploy, and linked to
// their owner with a one-time claim link. The link is returned here once, so it can still be sent by hand if the email fails.
// Emails only go out when the owner clicks a button that says so.
import { json, getUser, getDoc, SB_URL, SITE, hitLimit, tooMany, isOwnerUser } from "./_lib/common.mjs";
import { svc, sendOne } from "./_lib/mail.mjs";
import { isEmail, cleanText } from "./_lib/security.mjs";
import { PARTNERS, partnerCodeOk, mintPartner, loadOverview, connectHealth } from "./_lib/partner.mjs";

const TERMS = { percent: 50, pay: "$2.50", hold: 7 };
const esc = (s) => String(s ?? "").replace(/[<>&"]/g, (c) => ({ "<": "&lt;", ">": "&gt;", "&": "&amp;", '"': "&quot;" }[c]));
const docUrl = (col, id) => `${SB_URL}/rest/v1/docs?col=eq.${col}&id=eq.${encodeURIComponent(id)}`;
// Writes only if the row still has the status we read, so a double click can't make two codes for one application.
async function patchDoc(col, id, data, where = "") {
  const r = await fetch(docUrl(col, id) + where, { method: "PATCH", headers: { ...svc(), Prefer: "return=representation" },
    body: JSON.stringify({ data, updated_at: new Date().toISOString() }), signal: AbortSignal.timeout(8000) });
  if (!r.ok) throw new Error(`write ${col} failed: ${r.status}`);
  return (await r.json()).length === 1;
}
async function listApps() {
  const r = await fetch(`${SB_URL}/rest/v1/docs?col=eq.ambassador_apps&select=id,data&order=updated_at.desc&limit=500`, { headers: svc(), signal: AbortSignal.timeout(8000) });
  if (!r.ok) throw new Error("applications read failed: " + r.status);
  return r.json();
}
const claimLink = (code, token) => `${SITE}/partner/?claim=${code}.${token}`;

export function welcomeHtml({ name, code, kind, claimUrl }) {
  const first = esc(String(name || "").split(" ")[0] || "there"), join = `${SITE}/join/${encodeURIComponent(code)}`;
  return `<div style="font:16px/1.55 Arial,sans-serif;color:#13203B;max-width:560px">
<p>Hi ${first},</p>
<p>${kind === "ambassador" ? "You're in as an M&amp;A Prep campus ambassador." : "Your M&amp;A Prep partner code is live."} Here's your code:</p>
<p style="font:700 22px ui-monospace,Menlo,monospace;background:#EEF1F5;border-radius:8px;padding:10px 14px;display:inline-block">${esc(code)}</p>
<p><b>First, claim it.</b> This button works once and links the code to your M&amp;A Prep account, so please don't forward it:</p>
<p><a href="${esc(claimUrl)}" style="display:inline-block;background:#2448D8;color:#fff;text-decoration:none;font-weight:bold;border-radius:10px;padding:12px 20px">Claim my code</a></p>
<ul style="padding-left:20px">
<li>Anyone new who uses it gets <b>${TERMS.percent}% off their first month</b> of Pro Monthly. The free version stays free.</li>
<li>You earn <b>${TERMS.pay}</b> for every new paying member, sent after a ${TERMS.hold}-day refund window.</li>
<li>Your dashboard shows sign-ups and earnings, and sets up payouts on Stripe's own page.</li>
<li>Share this link and the code fills itself in: <a href="${join}">${esc(join.replace(/^https?:\/\//, ""))}</a></li>
</ul>
<p>Questions? Just reply to this email.</p>
<p>Bekir<br>M&amp;A Prep</p></div>`;
}
async function welcome(to, info) {
  try {
    await sendOne({ to, subject: info.kind === "ambassador" ? `You're in: your M&A Prep code is ${info.code}` : `Your M&A Prep partner code: ${info.code}`, html: welcomeHtml(info) });
    return { mailed: true, mailError: null };
  } catch (e) { console.error("partner-admin welcome email", String(e)); return { mailed: false, mailError: String(e).slice(0, 120) }; }
}

export default async (req) => {
  if (req.method !== "POST") return json(405, { error: "POST only" });
  const user = await getUser(req);
  if (!user || !user.id) return json(401, { error: "Sign in first" });
  if (!(await isOwnerUser(user))) return json(403, { error: "Owner only" });
  if (!(await hitLimit("partner-admin", user.id, 300, 3600))) return tooMany();
  const b = (await req.json().catch(() => null)) || {};
  const code = String(b.code || "").trim().toLowerCase(), appId = String(b.app || "");
  const badCode = () => json(400, { error: "Codes are 3-24 letters and numbers, starting with a letter." });
  try {
    if (b.action === "list") {
      const [apps, partners, payouts] = await Promise.all([listApps(), loadOverview(), connectHealth()]);
      return json(200, { ok: true, apps: apps.map((a) => ({ ...a.data, id: a.id })), partners, payouts: payouts.state });
    }
    if (b.action === "approve") {
      const app = await getDoc("ambassador_apps", appId);
      if (!app) return json(404, { error: "Application not found" });
      if (app.status !== "new") return json(409, { error: `Already ${app.status}` });
      if (!partnerCodeOk(code)) return badCode();
      const approved = { ...app, status: "approved", code, approvedAt: new Date().toISOString() };
      if (!(await patchDoc("ambassador_apps", appId, approved, "&data->>status=eq.new"))) return json(409, { error: "Already handled" });
      let made = null;
      try { made = await mintPartner({ name: app.name, handle: "", code, kind: "ambassador" }); }
      finally { if (!made) await patchDoc("ambassador_apps", appId, app).catch((e) => console.error("partner-admin restore", String(e))); }
      if (!made) return json(409, { error: `${code} is taken. Pick another.` });
      const claimUrl = claimLink(code, made.token);
      const mail = await welcome(app.email, { name: app.name, code, kind: "ambassador", claimUrl });
      await patchDoc("ambassador_apps", appId, { ...approved, mailed: mail.mailed }).catch((e) => console.error("partner-admin mailed flag", String(e)));
      return json(200, { ok: true, code, claimUrl, ...mail });
    }
    if (b.action === "add") {
      const name = cleanText(b.name, 60), email = String(b.email || "").trim().toLowerCase(), kind = b.kind === "ambassador" ? "ambassador" : "creator";
      if (name.length < 2) return json(400, { error: "Add a name." });
      if (b.send && !isEmail(email)) return json(400, { error: "Add their email, or untick the email box and send the claim link yourself." });
      if (!partnerCodeOk(code)) return badCode();
      const made = await mintPartner({ name, handle: "", code, kind });
      if (!made) return json(409, { error: `${code} is taken. Pick another.` });
      const claimUrl = claimLink(code, made.token);
      return json(200, { ok: true, code, claimUrl, ...(b.send ? await welcome(email, { name, code, kind, claimUrl }) : { mailed: false, mailError: null }) });
    }
    if (b.action === "reject") {
      const app = await getDoc("ambassador_apps", appId);
      if (!app) return json(404, { error: "Application not found" });
      const done = app.status === "new" && (await patchDoc("ambassador_apps", appId, { ...app, status: "rejected", rejectedAt: new Date().toISOString() }, "&data->>status=eq.new"));
      return done ? json(200, { ok: true }) : json(409, { error: "Already handled" });
    }
    if (b.action === "deactivate" || b.action === "reactivate") {
      if (Object.hasOwn(PARTNERS, code)) return json(400, { error: "This code is built into the site; it can't be switched here." });
      const d = partnerCodeOk(code) ? await getDoc("partner_def", code) : null;
      if (!d || d.off) return json(404, { error: "No such code" });
      // Same claim state as when we read it, so switching a code can never undo a claim made in the same moment.
      const where = d.claimedAt ? "&data->>claimedAt=not.is.null" : "&data->>claimedAt=is.null";
      return (await patchDoc("partner_def", code, { ...d, paused: b.action === "deactivate" }, where)) ? json(200, { ok: true }) : json(409, { error: "That code just changed. Try again." });
    }
    return json(400, { error: "Unknown action" });
  } catch (e) {
    console.error("partner-admin", String(e));
    return json(502, { error: "Something failed. Try again." });
  }
};

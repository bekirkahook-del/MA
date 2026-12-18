// Owner-only admin for the creator and campus-ambassador programs (Dec 18, 2026). Used by /partner/admin/.
// POST {action, ...} with the owner's sign-in token (a confirmed owner account; see isOwnerUser).
//  list        -> ambassador applications + every database partner code with signup and earnings totals
//  approve     {app, code}             -> creates the code from an application and emails the applicant their welcome
//  add         {code, name, email, kind} -> creates a code for a creator who said yes by email (welcome email optional: send:true)
//  reject      {app}                   -> marks an application rejected (no email)
//  deactivate  {code} / reactivate {code} -> stops or restarts new checkouts with the code; owed payouts still settle
// Codes work at checkout the moment they're saved: no code edit or deploy. Emails only go out when the owner clicks a button here.
import { json, getUser, getDoc, SB_URL, SITE, hitLimit, tooMany, isOwnerUser } from "./_lib/common.mjs";
import { svc, sendOne } from "./_lib/mail.mjs";
import { isEmail, cleanText } from "./_lib/security.mjs";
import { canon } from "./_lib/identity.mjs";
import { PARTNERS, DB_TERMS, codeOk, getPartnerRec, savePartnerRec, listPartnerRecs, listSales, summarize } from "./_lib/partner.mjs";

const esc = (s) => String(s ?? "").replace(/[<>&"]/g, (c) => ({ "<": "&lt;", ">": "&gt;", "&": "&amp;", '"': "&quot;" }[c]));
async function putDoc(col, id, data) {
  const r = await fetch(`${SB_URL}/rest/v1/docs?on_conflict=col,id`, { method: "POST", headers: { ...svc(), Prefer: "resolution=merge-duplicates,return=minimal" },
    body: JSON.stringify({ col, id, uid: null, data, updated_at: new Date().toISOString() }) });
  if (!r.ok) throw new Error(`write ${col} failed: ${r.status}`);
}
async function listApps() {
  const r = await fetch(`${SB_URL}/rest/v1/docs?col=eq.ambassador_apps&select=id,data&order=updated_at.desc&limit=500`, { headers: svc() });
  return r.ok ? r.json() : [];
}
export async function codeTaken(code) { return Object.hasOwn(PARTNERS, code) || !!(await getPartnerRec(code)); }

export function welcomeHtml({ name, code, kind }) {
  const first = esc(String(name || "").split(" ")[0] || "there"), c = esc(code);
  const link = `${SITE}/?promo=${encodeURIComponent(code)}`;
  return `<div style="font:16px/1.55 Arial,sans-serif;color:#13203B;max-width:560px">
<p>Hi ${first},</p>
<p>${kind === "ambassador" ? "You're in as an M&amp;A Prep campus ambassador." : "Your M&amp;A Prep partner code is live."} Here's everything you need:</p>
<p style="font:700 22px ui-monospace,Menlo,monospace;background:#EEF1F5;border-radius:8px;padding:10px 14px;display:inline-block">${c}</p>
<ul style="padding-left:20px">
<li>Anyone new who uses it gets <b>${DB_TERMS.percent}% off their first month</b> of Pro Monthly. The free version stays free.</li>
<li>You earn <b>$${(DB_TERMS.payCents / 100).toFixed(2)}</b> for every new paying member, sent after a ${DB_TERMS.holdDays}-day refund window.</li>
<li>Share this link and the code fills itself in: <a href="${link}">${esc(link.replace(/^https?:\/\//, ""))}</a></li>
</ul>
<p><b>Next step:</b> sign in to M&amp;A Prep with this email address, then open your dashboard to set up payouts (about 3 minutes on Stripe's own page):</p>
<p><a href="${SITE}/partner/" style="display:inline-block;background:#2448D8;color:#fff;text-decoration:none;font-weight:bold;border-radius:10px;padding:12px 20px">Open my partner dashboard</a></p>
<p>Questions? Just reply to this email.</p>
<p>Bekir<br>M&amp;A Prep</p></div>`;
}
async function welcome(to, info) {
  await sendOne({ to, subject: info.kind === "ambassador" ? `You're in: your M&A Prep code is ${info.code}` : `Your M&A Prep partner code: ${info.code}`, html: welcomeHtml(info) });
}
async function create({ code, name, email, kind, from }) {
  const rec = { active: true, name, kind, emails: [...new Set([canon(email), email.toLowerCase()])].filter(Boolean), uids: [], createdAt: new Date().toISOString(), ...(from ? { app: from } : {}) };
  await savePartnerRec(code, rec);
  return rec;
}

export default async (req) => {
  if (req.method !== "POST") return json(405, { error: "POST only" });
  const user = await getUser(req);
  if (!user || !user.id) return json(401, { error: "Sign in first" });
  if (!(await isOwnerUser(user))) return json(403, { error: "Owner only" });
  if (!(await hitLimit("partner-admin", user.id, 300, 3600))) return tooMany();
  const b = await req.json().catch(() => ({}));
  const code = String(b.code || "").trim().toLowerCase();
  try {
    if (b.action === "list") {
      const [apps, recs] = await Promise.all([listApps(), listPartnerRecs()]);
      const partners = [];
      for (const r of recs) {
        if (!r.data || !r.data.name) continue;
        const s = summarize(await listSales(r.id).catch(() => []));
        partners.push({ code: r.id, name: r.data.name, kind: r.data.kind || "creator", active: !!r.data.active, linked: (r.data.uids || []).length > 0, payouts: !!r.data.acct,
          signups: s.signups, earnedCents: s.paidCents + s.holdCents + s.readyCents, createdAt: r.data.createdAt || null });
      }
      for (const k of Object.keys(PARTNERS)) if (!partners.some((p) => p.code === k)) partners.push({ code: k, name: PARTNERS[k].name, kind: "creator", active: true, static: true });
      return json(200, { ok: true, apps: apps.map((a) => ({ id: a.id, ...a.data })), partners });
    }
    if (b.action === "approve") {
      const app = await getDoc("ambassador_apps", String(b.app || "")).catch(() => null);
      if (!app) return json(404, { error: "Application not found" });
      if (app.status === "approved") return json(409, { error: "Already approved" });
      if (!codeOk(code)) return json(400, { error: "Codes are 3-14 letters and numbers, starting with a letter." });
      if (await codeTaken(code)) return json(409, { error: `${code} is taken. Pick another.` });
      await create({ code, name: app.name, email: app.email, kind: "ambassador", from: b.app });
      let mailed = false, mailError = null;
      try { await welcome(app.email, { name: app.name, code, kind: "ambassador" }); mailed = true; } catch (e) { mailError = String(e).slice(0, 120); }
      await putDoc("ambassador_apps", String(b.app), { ...app, status: "approved", code, approvedAt: new Date().toISOString(), mailed });
      return json(200, { ok: true, code, mailed, mailError });
    }
    if (b.action === "add") {
      const name = cleanText(b.name, 60), email = String(b.email || "").trim().toLowerCase(), kind = b.kind === "ambassador" ? "ambassador" : "creator";
      if (name.length < 2) return json(400, { error: "Add a name." });
      if (!isEmail(email)) return json(400, { error: "Add their email so their account links to the dashboard." });
      if (!codeOk(code)) return json(400, { error: "Codes are 3-14 letters and numbers, starting with a letter." });
      if (await codeTaken(code)) return json(409, { error: `${code} is taken. Pick another.` });
      await create({ code, name, email, kind });
      let mailed = false, mailError = null;
      if (b.send) { try { await welcome(email, { name, code, kind }); mailed = true; } catch (e) { mailError = String(e).slice(0, 120); } }
      return json(200, { ok: true, code, mailed, mailError });
    }
    if (b.action === "reject") {
      const app = await getDoc("ambassador_apps", String(b.app || "")).catch(() => null);
      if (!app) return json(404, { error: "Application not found" });
      await putDoc("ambassador_apps", String(b.app), { ...app, status: "rejected", rejectedAt: new Date().toISOString() });
      return json(200, { ok: true });
    }
    if (b.action === "deactivate" || b.action === "reactivate") {
      if (Object.hasOwn(PARTNERS, code)) return json(400, { error: "This code is built into the site; it can't be switched here." });
      const rec = await getPartnerRec(code);
      if (!rec || !rec.name) return json(404, { error: "No such code" });
      await savePartnerRec(code, { ...rec, active: b.action === "reactivate" });
      return json(200, { ok: true });
    }
    return json(400, { error: "Unknown action" });
  } catch (e) {
    console.error("partner-admin", String(e));
    return json(502, { error: "Something failed. Try again." });
  }
};

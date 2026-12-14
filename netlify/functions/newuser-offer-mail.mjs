// New-member Pro deal email (Bekir, Dec 14, 2026): $4.49 first month or $44.90 first year.
// Who: confirmed accounts 1-14 days old that never had a paid plan, once each (col "offer_sent").
// Never to anyone in docs col "mailoff" (opt-outs + the never-email list), test addresses or unconfirmed emails.
// Runs weekdays 12:00pm ET (17:00 UTC). Every email has a one-click opt-out and the mailing address.
// ON since Bekir said "send" (Dec 14, 2026). Kill switch: Netlify env var OFFER_SEND=off -> runs only log who WOULD get it.
// Owner preview: POST with the owner's token -> count + HTML, sends nothing. Price check lives in checkout.mjs (offerOk).
import { json, getUser, isOwnerUser, SB_URL, SITE } from "./_lib/common.mjs";
import { svc, sendOne, plainMail, btn, ADDRESS } from "./_lib/mail.mjs";
import { codeFor } from "./_lib/deal.mjs";

export const config = { schedule: "0 17 * * 1-5" };

const DAY = 864e5, MIN = 1, MAX = 14;
const link = code => `${SITE}/?code=${code}&utm_source=email&utm_campaign=newuser-offer#pro`;
const unsub = (uid, code) => `${SITE}/.netlify/functions/promo-unsub?u=${encodeURIComponent(uid)}&d=${code}`;
const foot = (uid, code) => `You're getting this because you made an M&amp;A Prep account. <a href="${unsub(uid, code)}" style="color:#4A5672">Unsubscribe</a> · ${ADDRESS()}`;
export const SUBJECT = "New-member deal: M&A Pro for $4.49";
export const html = (uid, code) => plainMail("Your new-member deal: Pro for $4.49",
  `<p style="margin:0 0 12px">Thanks for joining M&amp;A Prep. For your first two weeks you can get Pro at a new-member price:</p>
<p style="margin:0 0 6px"><b>$4.49 for your first month</b> (then $9.99 a month), or</p>
<p style="margin:0 0 14px"><b>$44.90 for your first year</b> (then $69.99 a year).</p>
<p style="margin:0 0 12px">Pro adds AI grading on every mock interview answer, full Superday rounds, the whole interview bank and a weekly plan built on your weak spots. Learning stays free either way.</p>
<p style="margin:0 0 12px">Your code: <b style="font-size:18px;letter-spacing:1px">${code}</b> (it only works on your account).</p>
<p style="margin:0 0 18px">${btn(link(code), "Use my code →")}</p>
<p style="margin:0;font-size:13px;color:#4A5672">Plans renew at the regular price until you cancel. Cancel anytime in Settings. The code works for 14 days from this email, on accounts that haven't had a paid plan.</p>`, foot(uid, code));

async function users() {
  const out = [];
  for (let page = 1; page <= 10; page++) {
    const r = await fetch(`${SB_URL}/auth/v1/admin/users?page=${page}&per_page=200`, { headers: svc() });
    if (!r.ok) break; const j = await r.json(); const list = j.users || [];
    out.push(...list); if (list.length < 200) break;
  }
  return out;
}
async function docs(col, select = "id") { const r = await fetch(`${SB_URL}/rest/v1/docs?col=eq.${col}&select=${select}`, { headers: svc() }); return r.ok ? await r.json() : []; }
async function mark(id) {
  const r = await fetch(`${SB_URL}/rest/v1/docs`, { method: "POST", headers: { ...svc(), Prefer: "return=minimal" },
    body: JSON.stringify({ col: "offer_sent", id, uid: null, data: { at: new Date().toISOString() }, updated_at: new Date().toISOString() }) });
  return r.ok; // unique (col,id): nobody gets it twice
}

export async function plan(now = Date.now()) {
  const [all, off, sent, bills] = await Promise.all([users(), docs("mailoff"), docs("offer_sent"), docs("billing", "id,data")]);
  const offS = new Set(off.map(x => x.id)), sentS = new Set(sent.map(x => x.id));
  const paid = new Set(bills.filter(b => b.data && (b.data.sub || b.data.paid || b.data.customer)).map(b => b.id));
  const jobs = [], skip = {}; const no = k => { skip[k] = (skip[k] || 0) + 1; };
  for (const u of all) {
    const email = u.email || "", age = (now - Date.parse(u.created_at || 0)) / DAY;
    if (age < MIN || age >= MAX) continue;
    if (!(u.email_confirmed_at || u.confirmed_at)) { no("unconfirmed"); continue; }
    if (/mailinator|example\.com/i.test(email)) { no("test address"); continue; }
    if (offS.has(u.id)) { no("unsubscribed / never email"); continue; }
    if (paid.has(u.id)) { no("already paid"); continue; }
    if (sentS.has(u.id)) { no("already sent"); continue; }
    jobs.push({ uid: u.id, email });
  }
  return { jobs, skip };
}

export default async (req) => {
  if (req && req.method === "POST") {
    const u = await getUser(req); if (!u || !(await isOwnerUser(u))) return json(403, { error: "owner only" });
    const { jobs, skip } = await plan();
    return json(200, { sendOn: process.env.OFFER_SEND !== "off", wouldSend: jobs.length, skip, subject: SUBJECT, html: html("preview", "NEW000000") });
  }
  const { jobs, skip } = await plan();
  if (process.env.OFFER_SEND === "off") { console.log("newuser-offer dry run (OFFER_SEND off):", jobs.length, "would send", JSON.stringify(skip)); return new Response("dry run"); }
  let n = 0;
  for (const j of jobs.slice(0, 50)) {
    if (!(await mark(j.uid))) continue;
    try { const code = await codeFor(j.uid); await sendOne({ to: j.email, subject: SUBJECT, html: html(j.uid, code) }); n++; } catch (e) { console.error("newuser-offer", String(e)); }
  }
  console.log("newuser-offer sent", n, JSON.stringify(skip));
  return new Response("ok");
};

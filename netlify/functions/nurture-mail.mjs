// Welcome series, part 2 (Nov 29, 2026). The day-0 email is welcome.mjs. This sends two follow-ups:
//   day 3: "your first win" (clear Level 1 + your recruiting timeline)
//   day 7: "one week in" (mock interview question + Superday test)
// Runs weekdays at 12:00pm ET (17:00 UTC). One email per person per step, never to anyone in docs col "mailoff",
// never to unconfirmed or test (mailinator) addresses. Every email has a one-click opt-out and the mailing address.
// SAFETY: nothing is sent unless the Netlify env var NURTURE_SEND is "on" (Bekir's "send"). Until then each run only
// logs who WOULD get which email. Owner preview: POST with the owner's token -> counts + both HTMLs, sends nothing.
import { json, getUser, isOwnerUser, SB_URL, SITE } from "./_lib/common.mjs";
import { svc, sendOne, plainMail, btn, ADDRESS } from "./_lib/mail.mjs";
import { unsubUrl } from "./_lib/reviewmail.mjs";

export const config = { schedule: "0 17 * * 1-5" };

const DAY = 864e5;
const link = (camp, hash = "") => `${SITE}/?utm_source=email&utm_campaign=${camp}${hash}`;
const foot = uid => `You're getting this because you made an M&amp;A Prep account. <a href="${unsubUrl(uid)}" style="color:#4A5672">Unsubscribe</a> · ${ADDRESS()}`;

const STEPS = [
  { key: "d3", min: 3, max: 4, subject: "Your first win on M&A Prep (5 minutes)",
    html: uid => plainMail("Your first win takes 5 minutes",
      `<p style="margin:0 0 12px">Most people who stick with finance prep start with one small win. Yours: <b>clear Level 1</b>, the three financial statements. Every technical interview builds on it.</p>
<p style="margin:0 0 12px">While you're there, open your roadmap. It shows what to do this semester based on your year.</p>
<p style="margin:0 0 18px">${btn(link("nurture-d3", "#learn"), "Clear Level 1 →")}</p>
<p style="margin:0;font-size:14px;color:#4A5672">Want to know when your recruiting window opens? <a href="${SITE}/tools/recruiting-timeline-calculator/?utm_source=email&utm_campaign=nurture-d3">Check your timeline</a>.</p>`, foot(uid)) },
  { key: "d7", min: 7, max: 8, subject: "One week in: try a real interview question",
    html: uid => plainMail("One week in: try a real interview question",
      `<p style="margin:0 0 12px">Reading about interviews only goes so far. The fastest way to get better is to answer real questions out loud and see how you did.</p>
<p style="margin:0 0 12px">Try one mock interview question today. Then take the 2-minute Superday readiness test to see where you stand.</p>
<p style="margin:0 0 18px">${btn(link("nurture-d7", "#interview"), "Answer one question →")}</p>
<p style="margin:0;font-size:14px;color:#4A5672"><a href="${SITE}/tools/superday-readiness-test/?utm_source=email&utm_campaign=nurture-d7">Take the Superday readiness test</a></p>`, foot(uid)) },
];

async function users() {
  const out = [];
  for (let page = 1; page <= 10; page++) {
    const r = await fetch(`${SB_URL}/auth/v1/admin/users?page=${page}&per_page=200`, { headers: svc() });
    if (!r.ok) break; const j = await r.json(); const list = j.users || [];
    out.push(...list); if (list.length < 200) break;
  }
  return out;
}
async function docIds(col) { const r = await fetch(`${SB_URL}/rest/v1/docs?col=eq.${col}&select=id`, { headers: svc() }); return new Set(r.ok ? (await r.json()).map(x => x.id) : []); }
async function mark(id) {
  const r = await fetch(`${SB_URL}/rest/v1/docs`, { method: "POST", headers: { ...svc(), Prefer: "return=minimal" },
    body: JSON.stringify({ col: "nurture_sent", id, uid: null, data: { at: new Date().toISOString() }, updated_at: new Date().toISOString() }) });
  return r.ok; // unique (col,id): a second attempt fails, so nobody gets the same step twice
}

async function plan() {
  const [all, off, sent] = await Promise.all([users(), docIds("mailoff"), docIds("nurture_sent")]);
  const now = Date.now(), jobs = [], skip = {};
  const no = k => { skip[k] = (skip[k] || 0) + 1; };
  for (const u of all) {
    const email = u.email || "", age = (now - Date.parse(u.created_at || 0)) / DAY;
    for (const s of STEPS) {
      if (age < s.min || age >= s.max) continue;
      if (!(u.email_confirmed_at || u.confirmed_at)) { no("unconfirmed"); continue; }
      if (/mailinator|example\.com/i.test(email)) { no("test address"); continue; }
      if (off.has(u.id)) { no("unsubscribed / never email"); continue; }
      if (sent.has(`${u.id}_${s.key}`)) { no("already sent"); continue; }
      jobs.push({ uid: u.id, email, step: s });
    }
  }
  return { jobs, skip };
}

export default async (req) => {
  // Owner preview (manual POST): counts + HTML, nothing sent.
  if (req && req.method === "POST") {
    const u = await getUser(req); if (!u || !(await isOwnerUser(u))) return json(403, { error: "owner only" });
    const { jobs, skip } = await plan();
    return json(200, { sendOn: process.env.NURTURE_SEND === "on", wouldSend: jobs.map(j => ({ step: j.step.key })).length, byStep: Object.fromEntries(STEPS.map(s => [s.key, jobs.filter(j => j.step.key === s.key).length])), skip, html: Object.fromEntries(STEPS.map(s => [s.key, s.html("preview")])) });
  }
  const { jobs, skip } = await plan();
  if (process.env.NURTURE_SEND !== "on") { console.log("nurture-mail dry run (NURTURE_SEND off):", jobs.length, "would send", JSON.stringify(skip)); return new Response("dry run"); }
  let n = 0;
  for (const j of jobs.slice(0, 50)) {
    if (!(await mark(`${j.uid}_${j.step.key}`))) continue;
    try { await sendOne({ to: j.email, subject: j.step.subject, html: j.step.html(j.uid) }); n++; } catch (e) { console.error("nurture-mail", String(e)); }
  }
  console.log("nurture-mail sent", n, JSON.stringify(skip));
  return new Response("ok");
};

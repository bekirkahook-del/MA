// Growth math + email gates for the God Squad GROWTH DIVISION (PROMETHEUS). Pure functions + a tiny CLI.
//   node social/godsquad/growth/growth.mjs status                 -> window, emails left today, queue, pace
//   node social/godsquad/growth/growth.mjs gate <draft.json>      -> PASS/FAIL for one email before it is sent
//   node social/godsquad/growth/growth.mjs html <text file>       -> the htmlBody for a reply that has a link in it
//   node social/godsquad/growth/growth.mjs next [n]               -> the next n targets that may be emailed today
//   node social/godsquad/growth/growth.mjs pace users=36 week=6 goal=1000 by=2027-03-01
// State lives next to this file in state/ (social/ never triggers a Netlify build). Nothing here sends, signs in or deploys.
import { readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { outreachWindow, etDay } from '../../../tools/bots/ops.mjs';
import { laneStats, mnaContacts, mnaLane, proofBlock, scoreLead } from '../leads/score.mjs';

const here = fileURLToPath(new URL('.', import.meta.url));
const root = here + '../../../';

// CLAUDE.md email safety rules. Autonomy never waives these.
export const RULES = {
  perDay: 9,            // new emails + bumps per ET day, all M&A Prep outreach together
  perOrg: 1,            // one first email per organization, ever
  perSchool: 2,         // two organizations per school, ever
  bumpAfterDays: 6,     // one bump, only if no reply, at least this many days after the first
  maxBumps: 1,
  minFirsts: 4,         // of the 9, always kept for new leads (Dec 27: 49 bumps due = 0 new emails could go)
  maxWords: 110,
  minGapMin: 4,         // minutes between any two sends (anti-burst)
  address: '80 W 11th Ave, Columbus, OH 43210',
};
// Bekir, Nov 29: never email these people (also in mailoff + outreach-suppressed.json).
export const NEVER = ['tazetrick@gmail.com', 'arthurlouisperon@gmail.com', 'nicea777@outlook.com'];
// Words that make a promise the site can't keep, or that the rules ban ("free to start", never "free"/"no paywall").
export const BANNED = [/no paywall/i, /fully free/i, /100% free/i, /completely free/i, /guarantee/i, /land (?:you )?(?:a|an|the) (?:job|offer|internship)/i, /get (?:you )?hired/i, /\bthousands of (?:students|users)\b/i, /\bmillions? of (?:students|users)\b/i];

export const key = s => String(s || '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
export const emailOk = e => /^[^@\s<>]+@[^@\s<>]+\.[a-z]{2,}$/i.test(String(e || ''));
const days = (a, b) => Math.round((Date.parse(b + 'T12:00:00Z') - Date.parse(a + 'T12:00:00Z')) / 864e5);

const readJson = (p, d) => { try { return existsSync(p) ? JSON.parse(readFileSync(p, 'utf8')) : d; } catch { return d; } };
export function loadState(dir = here + 'state/') {
  const sent = readJson(dir + 'sent.json', []);
  const targets = readJson(dir + 'targets.json', []);
  const own = readJson(dir + 'suppressed.json', []);
  const old = readJson(root + 'tools/bots/state/outreach-suppressed.json', []);
  const oldSent = readJson(root + 'tools/bots/state/outreach-sent.json', {});
  const suppressed = [...new Set([...NEVER, ...own, ...old].map(s => String(s).toLowerCase()))];
  return { sent, targets, suppressed, oldSent };
}

// How many emails may still go out today (first emails + bumps share the cap).
export function capLeft(sent, today) {
  const used = sent.filter(s => s.date === today).length;
  return { used, cap: RULES.perDay, left: Math.max(0, RULES.perDay - used) };
}

// Why a target may not get a FIRST email. null = OK.
export function blockReason(t, { sent = [], suppressed = [], oldSent = {} } = {}) {
  const to = String(t.email || '').toLowerCase();
  if (!t.org || !t.school) return 'missing org or school';
  if (!emailOk(to)) return 'no valid published email (never guess one)';
  if (!t.source || !/^https?:\/\//.test(t.source)) return 'no source URL showing the email is published';
  if (suppressed.includes(to)) return 'suppressed / opted out';
  if (t.minor || /student\b/i.test(t.role || '') && !/president|chair|director|officer|lead|vp|head/i.test(t.role || '')) return 'never email students who are not officers, and never minors';
  if (sent.some(s => s.to === to) || oldSent[to]) return 'already emailed';
  if (sent.some(s => key(s.org) === key(t.org)) || oldSent['org:' + key(t.org)]) return 'org already contacted (1 per org, ever)';
  const orgsAtSchool = new Set(sent.filter(s => key(s.school) === key(t.school)).map(s => key(s.org)));
  if (orgsAtSchool.size >= RULES.perSchool) return `school already has ${RULES.perSchool} orgs contacted`;
  return null;
}

// Targets that may get a first email today, best multiplier first, max 2 per school in the batch too.
export function nextTargets(state, today, n = RULES.perDay) {
  const room = Math.min(n, capLeft(state.sent, today).left - Math.min(bumpsDue(state.sent, today).length, RULES.perDay - RULES.minFirsts));
  const out = [], batchSchool = {}, batchOrg = new Set(), lanes = laneStats(mnaContacts(state.sent));
  const order = [...state.targets].filter(t => !t.done && lanes[mnaLane(t.kind)]?.open !== false && (!t.lead || (scoreLead(t.lead, { today, lanes }).verdict === 'SEND' && !proofBlock(t.lead, today))))
    .sort((a, b) => (b.lead?.score || 0) - (a.lead?.score || 0) || (b.reach || 0) - (a.reach || 0));
  for (const t of order) {
    if (out.length >= room) break;
    if (blockReason(t, state)) continue;
    const s = key(t.school), o = key(t.org);
    const already = new Set(state.sent.filter(x => key(x.school) === s).map(x => key(x.org))).size;
    if (batchOrg.has(o) || already + (batchSchool[s] || 0) >= RULES.perSchool) continue;
    batchOrg.add(o); batchSchool[s] = (batchSchool[s] || 0) + 1; out.push(t);
  }
  return out;
}

// First emails with no reply that are due one bump. A closed lane gets no bumps either: they only eat the daily cap.
export function bumpsDue(sent, today) {
  const lanes = laneStats(mnaContacts(sent));
  const firsts = sent.filter(s => s.type === 'first' && !s.replied && !s.bounced && lanes[mnaLane(s.kind)]?.open !== false);
  return firsts.filter(f => days(f.date, today) >= RULES.bumpAfterDays && sent.filter(s => s.type === 'bump' && s.to === f.to).length < RULES.maxBumps);
}

// No first emails or bumps on New Year's Day, any year. Answers to people who wrote to us are not gated.
export const holiday = today => String(today).endsWith('-01-01');

// Gate one email before it is sent. Every rule that protects other people.
export function gate(d, state = { sent: [], suppressed: [], oldSent: {} }, now = new Date()) {
  const fails = [], to = String(d.to || '').toLowerCase(), body = String(d.body || ''), today = etDay(now);
  if (holiday(today)) fails.push("no cold email on New Year's Day (replies still go)");
  const w = outreachWindow(now);
  if (!w.open) fails.push('outside Mon-Fri 9am-4pm ET (next ' + w.next + ')');
  if (capLeft(state.sent, today).left <= 0) fails.push('daily cap of ' + RULES.perDay + ' reached');
  if (d.type !== 'bump') {
    const r = blockReason({ ...d, email: to }, state); if (r) fails.push(r);
    // No lead, no email: the address must be in Orion's book with 70+ (state.targets is always there outside tests).
    if (state.targets) {
      const lead = state.targets.find(t => String(t.email || '').toLowerCase() === to)?.lead;
      const s = lead && scoreLead(lead, { today, lanes: laneStats(mnaContacts(state.sent)) });
      if (!s) fails.push('not in the lead book: score.mjs add mnaprep <file> first');
      else if (s.verdict !== 'SEND') fails.push(s.verdict === 'WAIT' ? 'wait until ' + lead.not_before : 'weak lead: ' + (s.blocks.join('; ') || 'score ' + s.score));
      else if (proofBlock(lead, today)) fails.push(proofBlock(lead, today));
    }
  }
  else {
    if (!state.sent.some(s => s.to === to && s.type === 'first')) fails.push('bump without a first email');
    if (state.sent.some(s => s.to === to && (s.replied || s.bounced))) fails.push('they replied or bounced: no bump');
    if (state.suppressed.includes(to)) fails.push('suppressed / opted out');
  }
  if (!/no thanks|unsubscribe|won't email again|not email again/i.test(body)) fails.push('missing opt-out line');
  if (!body.includes(RULES.address)) fails.push('missing mailing address');
  // Dec 14 money reset: 0 replies from 29 linked emails. First emails carry NO link or domain (spam filters);
  // the tracked link goes only in a bump or a reply to someone who answered.
  const hasLink = /https?:\/\/|www\.|\b[a-z0-9-]+\.(?:com|org|net|io|app|co)\b/i.test(body.replace(/[^\s@]+@[^\s@]+/g, ' ').replace(RULES.address, ''));
  if (d.type !== 'bump' && hasLink) fails.push('first email must have no link or domain: ask a yes/no question, send the link when they reply');
  if (d.type === 'bump' && !/mnaprep\.com\/?\?utm_source=email&utm_campaign=gso-[a-z0-9-]+/.test(body)) fails.push('missing tracked link mnaprep.com/?utm_source=email&utm_campaign=gso-<slug>');
  if (d.type !== 'bump' && !/\?/.test(body)) fails.push('first email must end on a yes/no question');
  // No bursts: Gmail flags 10 near-identical emails in 3 seconds. Log every send with "at" (ISO time).
  const last = Math.max(0, ...state.sent.map(s => Date.parse(s.at || '') || 0));
  if (last && now - last < RULES.minGapMin * 6e4) fails.push(`too soon: wait ${RULES.minGapMin} min between sends (log "at" on every send)`);
  const words = body.split(/\s+/).filter(Boolean).length;
  if (words > RULES.maxWords) fails.push(`too long (${words} words > ${RULES.maxWords})`);
  for (const b of BANNED) if (b.test(body) || b.test(d.subject || '')) fails.push('banned claim: ' + b.source);
  if (!d.subject || d.subject.length > 80) fails.push('subject missing or over 80 chars');
  if (/\{\{|\[[A-Z][a-z]+\]|TODO|XXX/.test(body + (d.subject || ''))) fails.push('unfilled placeholder');
  return { pass: fails.length === 0, fails };
}

// Dec 31: Gmail's connector swaps every link for a google.com/url one. In a plain text `body` the reader sees that
// long address (12 creator bumps, Dec 28-30). In `htmlBody` only the click target is swapped, so people still read "mnaprep.com".
const LINK = /(?<![\w@.\/-])(?:https?:\/\/)?(?:[a-z0-9-]+\.)+(?:com|org|net|io|app|co|edu)(?![\w@-]|\.\w)(?:[\/?#][^\s<>"]*)?/gi;
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
export function emailHtml(text) {
  const src = String(text || '').trim();
  let out = '', at = 0;
  for (const m of src.matchAll(LINK)) {
    const url = m[0].replace(/[.,;:!?)\]'*]+$/, ''); // the full stop after a link is not part of it
    const href = /^https?:/i.test(url) ? url : 'https://' + url;
    const label = url.replace(/^https?:\/\//i, '').replace(/[?#].*$/, '').replace(/\/$/, ''); // no tracking tail in view
    out += esc(src.slice(at, m.index)) + `<a href="${esc(href)}">${esc(label)}</a>`;
    at = m.index + url.length;
  }
  out += esc(src.slice(at));
  return out.split(/\r?\n\s*\r?\n/).map(p => '<p>' + p.replace(/\r?\n/g, '<br>') + '</p>').join('');
}

// Goal math: what weekly growth rate gets from today's users to the goal by the date.
export function pace({ users, week, goal, by, today = etDay(new Date()) }) {
  const weeks = Math.max(1, days(today, by) / 7);
  const need = goal - users;
  const flatWeeks = week > 0 ? Math.ceil(need / week) : Infinity; // at today's pace, no growth
  // weekly sign-ups grow by g each week: week*(1+g)^k summed over `weeks` >= need. Solve g by bisection.
  let lo = 0, hi = 5;
  const sum = g => { let s = 0, w = week || 0.5; for (let k = 0; k < Math.floor(weeks); k++) { s += w; w *= 1 + g; } return s; };
  if (sum(0) >= need) hi = 0; else { for (let i = 0; i < 60; i++) { const m = (lo + hi) / 2; sum(m) >= need ? hi = m : lo = m; } }
  return { users, week, goal, by, weeksLeft: Math.round(weeks * 10) / 10, weeksAtFlatPace: flatWeeks, needWeeklyGrowthPct: Math.round(hi * 1000) / 10 };
}

// CLI
const argv = process.argv.slice(2);
const kv = Object.fromEntries(argv.filter(a => a.includes('=')).map(a => { const [k, v] = a.split('='); return [k, isNaN(+v) ? v : +v]; }));
if (import.meta.url === `file://${process.argv[1]}`) {
  const cmd = argv[0] || 'status', now = new Date(), today = etDay(now), st = loadState();
  if (cmd === 'status') {
    const cap = capLeft(st.sent, today), due = bumpsDue(st.sent, today);
    console.log(JSON.stringify({ today, window: holiday(today) ? { open: false, next: null, label: "New Year's Day: no cold email" } : outreachWindow(now), emailsToday: cap, bumpsDue: due.map(b => b.to), queue: st.targets.filter(t => !t.done).length, sendableNow: nextTargets(st, today).map(t => `${t.org} (${t.school})`), sentAllTime: st.sent.length, replies: st.sent.filter(s => s.replied).length }, null, 1));
  } else if (cmd === 'gate') {
    const d = JSON.parse(readFileSync(argv[1], 'utf8'));
    const r = (Array.isArray(d) ? d : [d]).map(x => { const g = gate(x, st, now); return { to: x.to, ...g, ...(g.pass && { htmlBody: emailHtml(x.body) }) }; });
    console.log(JSON.stringify(r, null, 1)); if (r.some(x => !x.pass)) process.exit(1);
  } else if (cmd === 'html') {
    console.log(emailHtml(readFileSync(argv[1], 'utf8')));
  } else if (cmd === 'next') {
    console.log(JSON.stringify(nextTargets(st, today, +argv[1] || RULES.perDay), null, 1));
  } else if (cmd === 'pace') {
    console.log(JSON.stringify(pace({ users: kv.users, week: kv.week, goal: kv.goal, by: kv.by }), null, 1));
  } else { console.error('commands: status | gate <file> | html <file> | next [n] | pace users= week= goal= by='); process.exit(2); }
}

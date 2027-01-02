// Lead score + lane kill switch for every business (M&A Prep, Web Associates, DueBack). Owner: gs-orion. Pure functions + a small CLI.
//   node social/godsquad/leads/score.mjs check <leads.json>            -> score, reasons and SEND / OTHER CHANNEL / DROP per lead
//   node social/godsquad/leads/score.mjs add <mnaprep|webassociates> <leads.json>   -> merge the good ones into that business's book
//   node social/godsquad/leads/score.mjs next <mnaprep|webassociates> [n]           -> best leads not yet contacted
//   node social/godsquad/leads/prove.mjs <mnaprep|webassociates> [email]         -> open every page again and write `proof`; no fresh full proof = no email
//   node social/godsquad/leads/score.mjs lanes                         -> tries, replies and open/closed per lane
// DueBack keeps its book in its own repo; tools/godsquad/leads.ts there carries the same rules (same numbers, same test cases).
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const here = fileURLToPath(new URL('.', import.meta.url));
export const MIN_SCORE = 70;      // under this, nobody writes to them
export const KILL_AFTER = 40;     // a lane needs 1 win per this many first emails (after its first 40), or it closes
export const FRESH_DAYS = 7;      // an email or signal must have been seen this recently
export const SIGNAL_DAYS = 60;    // a dated signal older than this is old news
// Lanes sold to a person who gains something themselves, not to a shop whose tool we would replace.
export const PEOPLE_LANES = ['creator', 'partner', 'listing', 'program'];

const DAY = 864e5;
const ts = s => { const m = /(\d{4}-\d{2}-\d{2})/.exec(String(s || '')); return m ? Date.parse(m[1] + 'T12:00:00Z') : NaN; };
const age = (s, today) => Math.round((ts(today) - ts(s)) / DAY);
const url = s => /^https?:\/\//.test(String(s || ''));
const has = s => String(s || '').trim() !== '' && !/^(audience )?(size )?(not (published|found|shown|known)|unknown|n\/a)\b/i.test(String(s).trim()); // "Not published" is not a size

/** Per lane: people tried, human replies, wins (a yes, a call or a sale). "No thanks" is a reply, not a win.
 *  A closed lane needs a new offer or a new kind of lead, not more volume. */
export function laneStats(contacts) {
  const out = {};
  for (const c of contacts) { const l = (out[c.lane] ??= { tried: 0, replies: 0, wins: 0 }); l.tried++; if (c.replied) l.replies++; if (c.won) l.wins++; }
  for (const l of Object.values(out)) l.open = l.tried < KILL_AFTER || l.wins * KILL_AFTER >= l.tried;
  return out;
}

/** M&A Prep sent.json rows -> one contact per address (bounces never arrived, so they do not count). */
export const mnaLane = kind => (['creator', 'listing', 'partner', 'program'].includes(kind) ? kind : 'institution');
export function mnaContacts(sent) {
  const by = {};
  for (const s of sent) {
    const c = (by[String(s.to).toLowerCase()] ??= { email: String(s.to).toLowerCase(), lane: mnaLane(s.kind) });
    if (s.replied || s.type === 'reply') c.replied = true;
    if (s.won) c.won = true;
    if (s.bounced) c.bounced = true;
  }
  return Object.values(by).filter(c => !c.bounced);
}

/** 0-100. Signal 35, fit 20, reachable 20, named person 15, size 10. `blocks` = reasons it may never be emailed as it stands. */
export function scoreLead(l, { today, lanes = {} } = {}) {
  const blocks = [], parts = { signal: 0, fit: 0, reach: 0, person: 0, size: 0 };
  const live = /^live/i.test(l.signal_date || ''), a = age(l.signal_date, today), seen = age(l.seen_on, today);
  if (!has(l.signal) || !url(l.signal_url)) blocks.push('no reason to care now (signal + page it was seen on)');
  // A dated event beats a page that may have said the same thing for years. Exception: something broken on their site right now.
  else parts.signal = !(a >= -1 && a <= (live ? FRESH_DAYS : SIGNAL_DAYS)) ? 15 : live && l.lane !== 'fix-now' ? 25 : 35;
  // For a partner, yes = they already push a rival tool that does this.
  if (l.tool_covers_it === 'yes') blocks.push('their current tool already does this');
  else parts.fit = PEOPLE_LANES.includes(l.lane) ? (has(l.size) ? 20 : 8) : l.tool_covers_it === 'no' ? 20 : 8;
  const other = [l.contact_form, l.instagram, l.phone].some(has);
  if (has(l.email) && !url(l.email_url)) blocks.push('email with no page showing it (never guess)');
  if (has(l.email) && url(l.email_url)) parts.reach += 12;
  if (other) parts.reach += 8;
  if (!has(l.email) && !other) blocks.push('no way to reach them');
  // -1: a hunt late in the ET evening stamps tomorrow's UTC date.
  if (!(seen >= -1 && seen <= FRESH_DAYS)) blocks.push(`not checked in the last ${FRESH_DAYS} days`);
  parts.person = has(l.person) ? 15 : 5;
  if (has(l.size)) parts.size = 10;
  if (lanes[l.lane] && !lanes[l.lane].open) blocks.push(`lane "${l.lane}" is closed: ${lanes[l.lane].tried} tried, ${lanes[l.lane].wins} wins`);
  const score = Object.values(parts).reduce((x, y) => x + y, 0);
  const verdict = blocks.length || score < MIN_SCORE ? 'DROP' : l.not_before > today ? 'WAIT' : has(l.email) ? 'SEND' : 'OTHER CHANNEL';
  return { score, parts, blocks, verdict };
}

const json = (p, d) => (existsSync(p) ? JSON.parse(readFileSync(p, 'utf8')) : d);
const csv = p => { const [h, ...r] = readFileSync(p, 'utf8').trim().split('\n'); const k = h.split(','); return r.map(l => { const c = l.split(','); return Object.fromEntries(k.map((x, i) => [x, c[i] || ''])); }); };
const key = s => String(s || '').toLowerCase().replace(/[^a-z0-9]+/g, '');

export const BOOKS = {
  mnaprep: {
    file: here + '../growth/state/targets.json',
    firsts: () => mnaContacts(json(here + '../growth/state/sent.json', [])),
    never: () => json(here + '../growth/state/suppressed.json', []),
    // growth.mjs reads org/school/kind/source/reach/note; the lead fields ride along, minus phone and notes (public repo).
    toRow: ({ phone, notes, ...l }) => ({ org: l.business, school: `${l.lane}:${key(l.business)}`, kind: l.lane, name: l.person, role: l.role, email: l.email, source: l.email_url, reach: 50, note: l.opener, schoolPage: '', added: l.seen_on, done: false, lead: l }),
    toLead: r => r.lead,
    done: r => r.done,
  },
  webassociates: {
    // This repo is public and these leads name shops with broken sites, so the book lives in the private dueback-app checkout next door.
    file: process.env.WA_BOOK || here + '../../../../dueback-app/tools/godsquad/data/webassociates-leads.json',
    firsts: () => csv(here + '../webassociates/sent.csv').filter(r => !/blocked|bounced|resend/i.test(r.status))
      .map(r => ({ email: r.email, lane: r.lane || 'store-pitch', replied: /replied|won/i.test(r.status), won: /won/i.test(r.status) })),
    never: () => csv(here + '../webassociates/sent.csv').map(r => r.email),
    toRow: l => l, toLead: r => r, done: r => !!r.lost,
  },
};

export function mergeLeads(book, leads, { today, lanes, contacted = [], toRow = l => l, toLead = r => r }) {
  const seen = new Set(contacted.map(e => String(e).toLowerCase()));
  const names = new Set(book.map(r => key((toLead(r) || r).business || r.org)));
  const mails = new Set(book.map(r => String(r.email || '').toLowerCase()).filter(Boolean));
  const out = [...book], added = [], dropped = [];
  for (const l of leads) {
    const s = scoreLead(l, { today, lanes }), e = String(l.email || '').toLowerCase();
    const why = e && seen.has(e) ? 'already contacted' : names.has(key(l.business)) || (e && mails.has(e)) ? 'already in the book' : s.verdict === 'DROP' ? s.blocks.join('; ') || `score ${s.score} < ${MIN_SCORE}` : '';
    if (why) { dropped.push({ business: l.business, why }); continue; }
    names.add(key(l.business)); if (e) mails.add(e);
    out.push(toRow({ ...l, score: s.score })); added.push({ business: l.business, score: s.score, verdict: s.verdict });
  }
  return { book: out, added, dropped };
}

export const readBook = name => json(BOOKS[name].file, []);
export const etToday = () => new Intl.DateTimeFormat('en-CA', { timeZone: 'America/New_York' }).format(new Date());
export const PROOF_DAYS = 3;
/** Why this lead may not be emailed yet: '' only when prove.mjs saw the mail server, the address and the reason in the last 3 days. */
export function proofBlock(l, today) {
  const m = /^(\d{4}-\d{2}-\d{2}) mail\+email\+reason$/.exec(l?.proof || ''), a = m ? Math.round((Date.parse(today) - Date.parse(m[1])) / 864e5) : NaN;
  if (!m) return l?.proof ? `not proven: ${l.proof}` : 'not proven: run prove.mjs';
  return a >= -1 && a <= PROOF_DAYS ? '' : `proof is ${a} days old: run prove.mjs again`;
}
/** For the send gates: (email) -> '' when it is a sendable lead in that book, else the reason it is not. */
export function checkBook(name, today = etToday()) {
  const k = BOOKS[name], book = json(k.file, []), lanes = laneStats(k.firsts());
  return email => {
    const row = book.find(r => String(r.email || '').toLowerCase() === String(email).toLowerCase()), lead = row && k.toLead(row);
    if (!lead) return `not in the lead book: score.mjs add ${name} <file> first`;
    const s = scoreLead(lead, { today, lanes });
    return s.verdict === 'SEND' ? proofBlock(lead, today) : s.verdict === 'WAIT' ? `wait until ${lead.not_before}` : 'weak lead: ' + (s.blocks.join('; ') || `score ${s.score} < ${MIN_SCORE}`);
  };
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const [cmd, a, b] = process.argv.slice(2), today = etToday();
  if (cmd === 'lanes') {
    for (const [p, k] of Object.entries(BOOKS)) for (const [lane, s] of Object.entries(laneStats(k.firsts()))) console.log(`${p}  ${lane}  tried ${s.tried}  replies ${s.replies}  wins ${s.wins}  ${s.open ? 'OPEN' : 'CLOSED'}`);
  } else if (cmd === 'check') {
    for (const l of json(a, [])) { const r = scoreLead(l, { today, lanes: BOOKS[l.project] ? laneStats(BOOKS[l.project].firsts()) : {} }); console.log(`${r.verdict.padEnd(13)} ${String(r.score).padStart(3)}  ${l.business}${r.blocks.length ? '  <- ' + r.blocks.join('; ') : ''}`); }
  } else if ((cmd === 'add' || cmd === 'next') && BOOKS[a]) {
    const k = BOOKS[a], book = json(k.file, []), firsts = k.firsts(), lanes = laneStats(firsts), contacted = [...firsts.map(f => f.email), ...k.never()];
    if (cmd === 'add') {
      const r = mergeLeads(book, json(b, []), { today, lanes, contacted, toRow: k.toRow, toLead: k.toLead });
      writeFileSync(k.file, JSON.stringify(r.book, null, 1) + '\n');
      for (const x of r.added) console.log(`added    ${x.score}  ${x.business} (${x.verdict})`);
      for (const x of r.dropped) console.log(`dropped  ${x.business}: ${x.why}`);
    } else {
      const seen = new Set(contacted.map(e => String(e).toLowerCase()));
      book.filter(r => k.toLead(r) && !k.done(r) && !seen.has(String(r.email || '').toLowerCase())).map(r => ({ l: k.toLead(r), s: scoreLead(k.toLead(r), { today, lanes }) }))
        .filter(x => x.s.verdict !== 'DROP').sort((x, y) => y.s.score - x.s.score).slice(0, +b || 10)
        .forEach(({ l, s }) => console.log(`${s.score}  ${s.verdict === 'SEND' && proofBlock(l, today) ? 'UNPROVEN' : s.verdict}  ${l.business} | ${l.person || '-'} | ${l.email || l.contact_form || l.instagram || l.phone} | ${l.signal} | ${l.offer}`));
    }
  } else { console.error('usage: score.mjs check <file> | add <mnaprep|webassociates> <file> | next <mnaprep|webassociates> [n] | lanes'); process.exit(2); }
}

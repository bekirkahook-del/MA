import { test } from 'node:test';
import assert from 'node:assert/strict';
import { scoreLead, laneStats, mergeLeads, mnaContacts, MIN_SCORE } from '../social/godsquad/leads/score.mjs';
import { nextTargets, bumpsDue, gate, RULES } from '../social/godsquad/growth/growth.mjs';
import { gate as waGate } from '../social/godsquad/webassociates/gate.mjs';

const today = '2026-12-28';
// DueBack's tests/godsquad.test.ts runs these same cases. Change a rule in both repos or in neither.
const L = (o = {}) => ({ business: 'Fade Shop', lane: 'shop-signal', person: 'Sam', email: 'sam@fade.com', email_url: 'https://fade.com/contact', signal: 'opened a second chair', signal_url: 'https://fade.com/news', signal_date: '2026-12-10', tool_covers_it: 'no', size: '2 chairs', phone: '', contact_form: 'https://fade.com/contact', seen_on: today, ...o });
const S = (o, lanes) => scoreLead(L(o), { today, lanes });

test('a full lead scores 100 and may be emailed', () => assert.deepEqual([S().score, S().verdict], [100, 'SEND']));
test('no visible reason to care now = never emailed, whatever else is there', () => {
  assert.equal(S({ signal: '' }).verdict, 'DROP');
  assert.equal(S({ signal_url: '' }).verdict, 'DROP');
});
test('old news scores low: a 90-day-old signal drops a nameless lead', () => {
  assert.equal(S({ signal_date: '2026-09-29' }).parts.signal, 15);
  assert.equal(S({ signal_date: '2026-09-29', person: '', size: '' }).verdict, 'DROP');
});
test('their tool already does it = blocked', () => assert.match(S({ tool_covers_it: 'yes' }).blocks[0], /already does this/));
test('a partner who pushes a rival tool is blocked; a late-evening UTC date is fine', () => {
  assert.equal(S({ lane: 'partner', tool_covers_it: 'yes' }).verdict, 'DROP');
  assert.equal(S({ lane: 'partner', tool_covers_it: 'unknown' }).score, 100);
  assert.equal(S({ seen_on: '2026-12-29', signal_date: '2026-12-29' }).score, 100);
  assert.equal(S({ lane: 'partner', seen_on: '2026-12-29', signal_date: 'live 2026-12-29' }).score, 90); // undated page: weaker reason
  assert.equal(S({ lane: 'fix-now', signal_date: 'live 2026-12-28' }).score, 100);        // broken today: full reason
});
test('an unknown size earns nothing; a lead can wait for a better day', () => {
  assert.equal(S({ lane: 'listing', size: 'Not published' }).score, 78);
  assert.equal(S({ not_before: '2027-01-04' }).verdict, 'WAIT');
  assert.equal(S({ not_before: '2026-12-01' }).verdict, 'SEND');
});
test('an email with no page showing it is a guess = blocked', () => assert.match(S({ email_url: '' }).blocks[0], /never guess/));
test('not checked this week = blocked', () => assert.equal(S({ seen_on: '2026-12-20' }).verdict, 'DROP'));
test('no email but a form or phone = other channel, not email', () => assert.equal(S({ email: '', email_url: '' }).verdict, 'OTHER CHANNEL'));

test('a lane closes at 40 tries without a win; a no is not a win', () => {
  const c = (n, o = {}) => Array.from({ length: n }, () => ({ lane: 'x', ...o }));
  assert.equal(laneStats(c(39)).x.open, true);
  assert.equal(laneStats(c(40)).x.open, false);
  assert.equal(laneStats([...c(39), { lane: 'x', replied: true }]).x.open, false);
  assert.equal(laneStats([...c(39), { lane: 'x', won: true }]).x.open, true);
  assert.equal(laneStats([...c(80), { lane: 'x', won: true }]).x.open, false);
  assert.match(S({ lane: 'x' }, laneStats(c(40))).blocks[0], /closed/);
});
test('bounces do not count as tries', () => assert.equal(mnaContacts([{ to: 'a@b.co', kind: 'club', bounced: true }]).length, 0));
test('merge drops people already contacted, doubles and weak leads', () => {
  const r = mergeLeads([], [L(), L({ email: 'two@fade.com' }), L({ business: 'Old Pal', email: 'pal@x.com' }), L({ business: 'Weak', email: 'w@w.com', signal: '' })], { today, lanes: {}, contacted: ['PAL@x.com'] });
  assert.deepEqual(r.added.map(a => a.business), ['Fade Shop']);
  assert.equal(r.dropped.length, 3);
});

// Dec 27: 49 bumps due (34 of them to clubs and schools that never said yes) left 0 room for new emails.
const clubs = Array.from({ length: 45 }, (_, i) => ({ to: `c${i}@x.edu`, org: 'C' + i, school: 'S' + i, kind: 'club', type: 'first', date: '2026-12-01' }));
const creators = Array.from({ length: 12 }, (_, i) => ({ to: `k${i}@g.co`, org: 'K' + i, school: 'creator:k' + i, kind: 'creator', type: 'first', date: '2026-12-01', won: i === 0, replied: i === 0 }));
const lead = L({ lane: 'creator', business: 'New Creator', email: 'new@creator.com' });
const target = { org: 'New Creator', school: 'creator:new', kind: 'creator', email: 'new@creator.com', source: 'https://fade.com/contact', lead };
test('a closed lane gets no bumps and no new emails; new leads keep their slots', () => {
  assert.ok(bumpsDue([...clubs, ...creators], today).every(b => b.kind === 'creator'));
  const st = { sent: [...clubs, ...creators], suppressed: [], oldSent: {}, targets: [{ org: 'Club Z', school: 'Z', kind: 'club', email: 'z@z.edu', source: 'https://z.edu', reach: 900 }, target] };
  assert.deepEqual(nextTargets(st, today).map(t => t.org), ['New Creator']);
});
test('send gates refuse anyone not in the lead book', () => {
  const now = new Date('2026-12-28T17:10:00Z');
  const d = { to: 'new@creator.com', org: 'New Creator', school: 'creator:new', source: 'https://fade.com', type: 'first', subject: 'quick idea', body: `Want in?\n${RULES.address}\nReply "no thanks" and I won't email again.` };
  assert.equal(gate(d, { sent: [], suppressed: [], oldSent: {}, targets: [target] }, now).pass, true);
  assert.match(gate(d, { sent: [], suppressed: [], oldSent: {}, targets: [] }, now).fails.join(), /not in the lead book/);
  assert.match(gate(d, { sent: [], suppressed: [], oldSent: {}, targets: [{ ...target, lead: { ...lead, signal: '' } }] }, now).fails.join(), /weak lead/);
  assert.match(waGate({ to: 'a@b.co' }, { now, sent: [], book: () => 'not in the lead book' }).fails.join(), /lead book/);
});
test('the pass mark is 70', () => assert.equal(MIN_SCORE, 70));

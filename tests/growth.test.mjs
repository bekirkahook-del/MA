import { test } from 'node:test';
import assert from 'node:assert/strict';
import { gate, blockReason, nextTargets, bumpsDue, capLeft, emailHtml, pace, RULES } from '../social/godsquad/growth/growth.mjs';

// Wed Dec 9 2026, 12:10 PM ET = inside the outreach window.
const open = new Date('2026-12-09T17:10:00Z');
const closed = new Date('2026-12-09T23:10:00Z');
const link = 'mnaprep.com/?utm_source=email&utm_campaign=gso-osu-fin-club';
const good = {
  to: 'club@osu.edu', org: 'OSU Finance Club', school: 'Ohio State', source: 'https://club.osu.edu/contact', type: 'first',
  subject: 'Free finance recruiting prep for OSU Finance Club',
  body: `Hi team,\n\nI'm Bekir, a finance student at Ohio State. I built M&A Prep, free to start: 5-minute levels for IB and PE technicals. Want a free code for your members?\n\nBekir Kahook\n${RULES.address}\n\nReply "no thanks" and I won't email again.`,
};
const empty = () => ({ sent: [], suppressed: [], oldSent: {} });

test('a clean email passes inside the window', () => {
  assert.deepEqual(gate(good, empty(), open), { pass: true, fails: [] });
});
test('outside Mon-Fri 9-4 ET fails', () => {
  assert.equal(gate(good, empty(), closed).pass, false);
});
test('opt-out line and address are required; first emails carry no link', () => {
  const r = gate({ ...good, body: 'Hi, check mnaprep.com' }, empty(), open);
  assert.ok(r.fails.includes('missing opt-out line'));
  assert.ok(r.fails.includes('missing mailing address'));
  assert.ok(r.fails.some(f => f.startsWith('first email must have no link')));
});
test('bumps need the tracked link', () => {
  const st = { sent: [{ to: 'club@osu.edu', type: 'first', date: '2026-12-01' }], suppressed: [], oldSent: {} };
  const r = gate({ ...good, type: 'bump' }, st, open);
  assert.ok(r.fails.some(f => f.startsWith('missing tracked link')));
});
test('no bursts: a send under 4 minutes after the last one fails', () => {
  const st = { sent: [{ to: 'x@y.edu', type: 'first', date: '2026-12-01', at: new Date(open - 60e3).toISOString() }], suppressed: [], oldSent: {} };
  assert.ok(gate(good, st, open).fails.some(f => f.startsWith('too soon')));
});
test('banned promises fail', () => {
  const r = gate({ ...good, body: good.body + ' No paywall and we guarantee an offer.' }, empty(), open);
  assert.ok(r.fails.some(f => f.includes('no paywall')));
  assert.ok(r.fails.some(f => f.includes('guarantee')));
});
test('never-email list and suppression block', () => {
  assert.match(blockReason({ ...good, email: 'tazetrick@gmail.com' }, { sent: [], suppressed: ['tazetrick@gmail.com'] }), /suppressed/);
});
test('one email per org, two orgs per school', () => {
  const sent = [{ to: 'a@osu.edu', org: 'OSU Finance Club', school: 'Ohio State', date: '2026-12-01', type: 'first' }];
  assert.match(blockReason({ ...good, email: 'b@osu.edu' }, { sent, suppressed: [] }), /org already/);
  sent.push({ to: 'c@osu.edu', org: 'Buckeye Capital', school: 'Ohio State', date: '2026-12-01', type: 'first' });
  assert.match(blockReason({ ...good, email: 'd@osu.edu', org: 'OSU Investment Club' }, { sent, suppressed: [] }), /school already has 2/);
});
test('no guessed emails and no source = no send', () => {
  assert.match(blockReason({ ...good, email: 'not-an-email' }, empty()), /valid published email/);
  assert.match(blockReason({ ...good, email: good.to, source: '' }, empty()), /source URL/);
});
test('never students who are not officers, never minors', () => {
  assert.match(blockReason({ ...good, email: good.to, role: 'student member' }, empty()), /never email students/);
  assert.equal(blockReason({ ...good, email: good.to, role: 'student, club president' }, empty()), null);
  assert.match(blockReason({ ...good, email: good.to, minor: true }, empty()), /minors/);
});
test('daily cap of 9 counts firsts and bumps', () => {
  const sent = Array.from({ length: 9 }, (_, i) => ({ to: `x${i}@a.edu`, org: 'O' + i, school: 'S' + i, date: '2026-12-09', type: 'first' }));
  assert.equal(capLeft(sent, '2026-12-09').left, 0);
  assert.ok(gate({ ...good, to: 'new@osu.edu' }, { sent, suppressed: [], oldSent: {} }, open).fails.some(f => f.includes('daily cap')));
});
test('bump due after 6 days, once, only without reply', () => {
  const sent = [{ to: 'a@x.edu', org: 'A', school: 'X', date: '2026-12-01', type: 'first' }, { to: 'b@y.edu', org: 'B', school: 'Y', date: '2026-12-01', type: 'first', replied: true }];
  assert.deepEqual(bumpsDue(sent, '2026-12-09').map(b => b.to), ['a@x.edu']);
  sent.push({ to: 'a@x.edu', org: 'A', school: 'X', date: '2026-12-09', type: 'bump' });
  assert.equal(bumpsDue(sent, '2026-12-10').length, 0);
});
test('nextTargets picks biggest reach first and respects per-school limit in the batch', () => {
  const T = (o, s, r) => ({ org: o, school: s, email: `${o.replace(/\W/g, '')}@x.edu`, source: 'https://x.edu', reach: r });
  const st = { sent: [], suppressed: [], oldSent: {}, targets: [T('A', 'S1', 50), T('B', 'S1', 400), T('C', 'S1', 300), T('D', 'S2', 10)] };
  assert.deepEqual(nextTargets(st, '2026-12-09').map(t => t.org), ['B', 'C', 'D']);
});
test('pace math: flat pace vs needed weekly growth', () => {
  const p = pace({ users: 36, week: 6, goal: 1000, by: '2027-03-01', today: '2026-12-09' });
  assert.equal(p.weeksAtFlatPace, 161);
  assert.ok(p.needWeeklyGrowthPct > 40 && p.needWeeklyGrowthPct < 60);
});

test("no first email or bump on New Year's Day, normal on the next work day", () => {
  const jan1 = new Date('2027-01-01T17:00:00Z'), jan4 = new Date('2027-01-04T17:00:00Z'); // Fri and Mon, noon ET
  const why = "no cold email on New Year's Day (replies still go)";
  assert.deepEqual(gate(good, empty(), jan1).fails, [why]);
  assert.ok(gate({ ...good, type: 'bump' }, empty(), jan1).fails.includes(why));
  assert.deepEqual(gate(good, empty(), jan4), { pass: true, fails: [] });
});
test('emailHtml: readers see the plain site name, never the tracking tail', () => {
  const h = emailHtml(`Hi Emily,\n\nTry it: ${link}.\nBekir\nM&A Prep`);
  assert.equal(h, '<p>Hi Emily,</p><p>Try it: <a href="https://mnaprep.com/?utm_source=email&amp;utm_campaign=gso-osu-fin-club">mnaprep.com</a>.<br>Bekir<br>M&amp;A Prep</p>');
});
test('emailHtml: keeps the page path, leaves email addresses alone, escapes html', () => {
  const h = emailHtml('Share https://mnaprep.com/join/anna50 (or mnaprep.com/partner/), write club.lead@mail.osu.edu <now>');
  assert.ok(h.includes('<a href="https://mnaprep.com/join/anna50">mnaprep.com/join/anna50</a>'));
  assert.ok(h.includes('(or <a href="https://mnaprep.com/partner/">mnaprep.com/partner</a>)'));
  assert.ok(h.includes('write club.lead@mail.osu.edu &lt;now&gt;'));
  assert.equal(h.match(/<a /g).length, 2);
});

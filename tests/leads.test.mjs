import { test } from 'node:test';
import assert from 'node:assert/strict';
import { scoreLead, laneStats, mergeLeads, mnaContacts, proofBlock, MIN_SCORE } from '../social/godsquad/leads/score.mjs';
import { judge, keep, readable, whatToCheck } from '../social/godsquad/leads/prove.mjs';
import { whyNot } from '../social/godsquad/leads/find-creators.mjs';
import { readFeed, whyNotShow } from '../social/godsquad/leads/find-podcasts.mjs';
import { execFileSync } from 'node:child_process';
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
const lead = L({ lane: 'creator', business: 'New Creator', email: 'new@creator.com', proof: '2026-12-27 mail+email+reason' });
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
  for (const proof of ['', '2026-12-24 mail+email+reason', '2026-12-28 mail+reason NO email is not on email_url']) {
    const st = { sent: [], suppressed: [], oldSent: {}, targets: [{ ...target, lead: { ...lead, proof } }] };
    assert.match(gate(d, st, now).fails.join(), /prove/);
    assert.deepEqual(nextTargets(st, today), []);
  }
  assert.match(waGate({ to: 'a@b.co' }, { now, sent: [], book: () => 'not in the lead book' }).fails.join(), /lead book/);
});
// DueBack's tests/godsquad.test.ts runs these same cases for tools/godsquad/prove.ts.
const P = { email: 'sam@fade.com', email_url: 'https://fade.com/contact', signal: 'Post says "we have 3 open spots this week" on the news page', signal_url: 'https://fade.com/news' };
const pages = { 'https://fade.com/contact': { status: 200, html: '<a href="mailto:Sam%40fade.com">mail</a>' }, 'https://fade.com/news': { status: 200, html: '<p>We have <b>3 open</b>&nbsp;spots this week</p>' } };
const J = (l = {}, pg = {}, mx = 'ok') => judge({ ...P, ...l }, { pages: { ...pages, ...pg }, mx, today });
test('a proof needs all three: mail server, address on the page, reason on the page', () => {
  assert.deepEqual(J(), { ok: true, proof: '2026-12-28 mail+email+reason' });
  assert.match(J({}, {}, 'domain fade.com does not exist').proof, /NO domain fade.com does not exist/);
  assert.match(J({ email: 'other@fade.com' }).proof, /email is not on email_url/);
  assert.match(J({}, { 'https://fade.com/news': { status: 200, html: 'fully booked' } }).proof, /is not on signal_url/);
  assert.match(J({ signal: 'they look busy' }).proof, /quotes nothing/);
  assert.match(J({}, { 'https://fade.com/news': { status: 0, html: '' } }).proof, /did not open/);
});
test('a broken page is proven by its status, a bad call button by its link', () => {
  assert.equal(J({ signal: 'Home answers HTTP 503' }, { 'https://fade.com/news': { status: 503, html: '' } }).ok, true);
  assert.match(J({ signal: 'Home answers HTTP 503' }).proof, /now answers 200, not 503/);   // fixed since: no email
  assert.equal(whatToCheck({ signal: 'The call button is tel:123, says "tap to call us now".' }), 'tel:123');
  assert.equal(whatToCheck({ signal: 'x "long quoted words"', signal_check: 'open chairs 5' }), 'open chairs 5');
});
test('addresses hidden by Cloudflare or written as entities still count', () => {
  assert.match(readable('<a data-cfemail="' + [0x42, ...Buffer.from('a@b.co').map(c => c ^ 0x42)].map(x => x.toString(16).padStart(2, '0')).join('') + '">'), /a@b\.co/);
  assert.match(readable('sam&#64;fade.com'), /sam@fade\.com/);
});
test('a proof is good for 3 days; a site that will not open today does not undo it, a changed page does', () => {
  assert.equal(proofBlock({ proof: '2026-12-25 mail+email+reason' }, today), '');
  assert.match(proofBlock({ proof: '2026-12-24 mail+email+reason' }, today), /4 days old/);
  assert.match(proofBlock({}, today), /not proven/);
  const old = '2026-12-26 mail+email+reason', down = '2026-12-28 mail NO email_url did not open (502); signal_url did not open (0)', gone = '2026-12-28 mail+email NO signal_url did not open (404)';
  assert.equal(keep(old, { ok: false, proof: down }, today), old);
  assert.equal(keep('2026-12-20 mail+email+reason', { ok: false, proof: down }, today), down);
  assert.equal(keep(old, { ok: false, proof: gone }, today), gone);
});
test('creator finder drops rival partners, quiet pages, strangers to finance and people we already wrote to', () => {
  const c = { handle: 'x', bio: 'finance girl in NYC', email: 'x@x.com', followers: 5000, last_post: '2026-12-26', top_saved: [], rivals: [] }, o = { today, contacted: () => false };
  assert.equal(whyNot(c, o), '');
  assert.match(whyNot({ ...c, rivals: [{ date: 'link page', text: '15% off Wall Street Prep' }] }, o), /rival/);
  assert.match(whyNot({ ...c, last_post: '2026-12-01' }, o), /last post/);
  assert.match(whyNot({ ...c, bio: 'baking' }, o), /not a finance/);
  assert.match(whyNot({ ...c, email: '' }, o), /no email/);
  assert.match(whyNot(c, { today, contacted: () => true }), /already/);
  assert.match(whyNot({ ...c, bio: 'investment banking, London' }, o), /UK/);
  assert.match(whyNot({ ...c, top_saved: [{ text: 'spring weeks at a bank' }] }, o), /UK/);
});
test('podcast finder reads the feed and drops old, rival, strange and hidden-email shows', () => {
  const xml = (o = {}) => `<rss><channel><title>${o.title || 'Break Into Banking'}</title><language>${o.lang || 'en-us'}</language><description>Investment banking careers for college students</description><itunes:owner><itunes:name>Jo</itunes:name><itunes:email>${o.email ?? 'jo@show.com'}</itunes:email></itunes:owner><item><title>EP 2</title><pubDate>${o.date || 'Mon, 21 Dec 2026 10:00:00 GMT'}</pubDate><description>${o.text || 'An analyst talks'}</description></item></channel></rss>`;
  const why = o => whyNotShow(readFeed(xml(o)), { today, known: 'old@show.com' });
  assert.equal(readFeed(xml()).email, 'jo@show.com');
  assert.equal(why(), '');
  assert.match(why({ email: '' }), /no email/);
  assert.match(why({ email: 'old@show.com' }), /already/);
  assert.match(why({ email: 'x@anchor.fm' }), /host company/);
  assert.match(why({ date: 'Mon, 01 Jun 2026 10:00:00 GMT' }), /last episode/);
  assert.match(why({ text: 'sponsored by Wall Street Prep' }), /rival/);
  assert.match(why({ lang: 'de' }), /language/);
});
test("an email on a creator's link page counts, a placeholder does not", () => {
  const read = html => execFileSync('python3', ['-c', 'import sys; sys.path.insert(0, "social/studio"); import radar; print(radar.page_email(sys.argv[1]))', html], { encoding: 'utf8' }).trim();
  assert.equal(read('<a href="mailto:jo@x.com">write</a>'), 'jo@x.com');
  assert.equal(read('{"text":"Hi\\u0040gmail.com"}'), 'Hi@gmail.com');
  assert.equal(read('support@linktr.ee you@school.edu name@email.com'), '');
});
test('the pass mark is 70', () => assert.equal(MIN_SCORE, 70));

test('find-creators: --fit points the same finder at shop owners, and finance stays the default', () => {
  const c = { bio: 'Mobile dog groomer in Tulsa', email: 'megan@pups.com', followers: 3000, last_post: '2026-12-20', top_saved: [{ text: 'openings this week #doggroomer' }] };
  const opts = { today: '2026-12-29', contacted: () => false };
  assert.match(whyNot(c, opts), /not a finance/);
  assert.equal(whyNot(c, { ...opts, fit: /groom/i }), '');
  assert.match(whyNot(c, { ...opts, fit: /barber/i }), /not this trade/);
});

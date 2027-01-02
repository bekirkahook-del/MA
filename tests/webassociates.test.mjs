import { test } from 'node:test';
import assert from 'node:assert/strict';
import { gate } from '../social/godsquad/webassociates/gate.mjs';

const open = new Date('2026-12-14T17:10:00Z');   // Mon 12:10pm ET
const sunday = new Date('2026-12-14T00:25:00Z'); // Sun 7:25pm ET (the real Dec 13 batch)
const good = { to: 'owner@newshop.com', subject: 'idea for new shop', body: "Hi Sam,\n\nYour shop page loads blank. I mocked up a fix, screenshots attached. Want the packages? Just reply.\n\nBekir Kahook\nWeb Associates · 80 W 11th Ave, Columbus, OH 43210\nNot interested? Reply \"no thanks\" and I won't email again." };
const sent = [{ date: '2026-12-11T18:47:56Z', email: 'info@fate-cakes.com', status: 'sent' }];

test('clean draft passes in window', () => assert.deepEqual(gate(good, { now: open, sent }), { pass: true, fails: [] }));
test('Sunday evening send is blocked', () => assert.ok(gate(good, { now: sunday, sent }).fails.includes('outside Mon-Fri 9am-4pm ET')));
test('link in Gmail body is blocked', () => assert.ok(!gate({ ...good, body: good.body + ' https://web-associates.vercel.app' }, { now: open, sent }).pass));
test('same business domain twice is blocked', () => assert.ok(!gate({ ...good, to: 'hello@fate-cakes.com' }, { now: open, sent }).pass));
test('shared free-mail domain is not a duplicate', () => assert.ok(gate({ ...good, to: 'a@gmail.com' }, { now: open, sent: [{ date: '2026-12-11T18:00:00Z', email: 'b@gmail.com', status: 'sent' }] }).pass));
test('missing opt-out fails', () => assert.ok(!gate({ ...good, body: good.body.replace(/no thanks/, '') }, { now: open, sent }).pass));
test('a long email fails', () => assert.ok(gate({ ...good, body: 'word '.repeat(110) + good.body }, { now: open, sent }).fails.includes('over 120 words with the footer')));

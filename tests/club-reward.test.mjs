// Club Pro reward: owner + one real joiner who clears Level 1 each get 7 days of Pro, once per person. Mostly the ways to cheat it.
import test, { beforeEach } from "node:test";
import assert from "node:assert/strict";
import { installBackend, user, post, setEnv, UID } from "./helpers.mjs";

setEnv();
const rw = await import("../netlify/functions/club-reward.mjs").then((m) => m.default);
const DAY = 864e5, OLD = "2026-10-01T00:00:00Z", MINS = (n) => new Date(Date.now() - n * 60e3).toISOString();
let users, be;
const mk = (n, over = {}) => { users["tok" + n] = user(n, { email: `member${n}@school.edu`, created_at: MINS(20), ...over }); };
const dev = (n) => ({ device: `device-number-${n}-aaaaaaaa`, fp: `fingerprint-${n}-xxxx`, fp2: `gpu-${n}-yyyyyyyy` });
const call = (n, action, ip) => rw(post("club-reward", { action, code: "abc123", ...dev(n) }, "tok" + n, { "x-nf-client-connection-ip": ip || `10.0.${n}.1` }));
const levels = (n, l = 1) => be.put("players", UID(n), UID(n), { levels: l });
const pass = (n) => (be.get("billing", UID(n)) || {}).passUntil || 0;
const club = (extra = {}) => be.put("clubs", "abc123", null, { code: "abc123", name: "Test Club", owner: UID(1), members: { [UID(1)]: 1 }, ban: [], pending: [], ...extra });
beforeEach(() => { users = {}; mk(1, { email: "alice@gmail.com", created_at: OLD }); be = installBackend({ users }); setEnv(); club(); });
const join = (n) => { mk(n); levels(n); const c = be.get("clubs", "abc123"); c.members[UID(n)] = 2; };

test("owner and joiner each get 7 days when the joiner clears Level 1", async () => {
  join(2); await call(1, "mine");
  const r = await (await call(2, "settle")).json();
  assert.equal(r.paid, true); assert.equal(r.days, 7);
  assert.ok(pass(1) > Date.now() + 6 * DAY); assert.ok(pass(2) > Date.now() + 6 * DAY);
});
test("works in either order: joiner settles first, pays when the owner shows up", async () => {
  join(2); const a = await (await call(2, "settle")).json(); assert.equal(a.paid, false); assert.equal(pass(2), 0);
  const o = await (await call(1, "mine")).json(); assert.equal(o.paid, true);
  assert.ok(pass(1) > 0 && pass(2) > 0);
});
test("joiner who hasn't cleared Level 1 gets nothing", async () => {
  join(2); be.put("players", UID(2), UID(2), { levels: 0 }); await call(1, "mine");
  const r = await call(2, "settle"); assert.equal(r.status, 409); assert.equal(pass(1) + pass(2), 0);
});
test("same device as the owner never counts", async () => {
  join(2); await call(1, "mine");
  const r = await rw(post("club-reward", { action: "settle", code: "abc123", ...dev(1) }, "tok2", { "x-nf-client-connection-ip": "10.0.1.1" }));
  assert.equal((await r.json()).paid, false); assert.equal(pass(1) + pass(2), 0);
});
test("the owner's own alias (Gmail dots/+tags) never counts", async () => {
  join(2); users.tok2.email = "a.lice+club@gmail.com"; await call(1, "mine");
  assert.equal((await (await call(2, "settle")).json()).paid, false); assert.equal(pass(1) + pass(2), 0);
});
test("throwaway inboxes never count", async () => {
  join(2); users.tok2.email = "x@mailinator.com"; await call(1, "mine"); await call(2, "settle");
  assert.equal(pass(1) + pass(2), 0);
});
test("a pending or banned member never counts", async () => {
  join(2); const c = be.get("clubs", "abc123"); c.pending = [UID(2)]; await call(1, "mine"); await call(2, "settle");
  assert.equal(pass(1) + pass(2), 0);
});
test("a person can only collect once: a second joiner pays the joiner, never the owner twice", async () => {
  join(2); await call(1, "mine"); await call(2, "settle");
  const first = pass(1); join(3); await call(3, "settle");
  assert.equal(pass(1), first); assert.ok(pass(3) > 0);
});
test("one account per device: a second account on the same device can't collect", async () => {
  join(2); join(3); await call(1, "mine"); await call(2, "settle");
  const r = await rw(post("club-reward", { action: "settle", code: "abc123", ...dev(2) }, "tok3", { "x-nf-client-connection-ip": "10.0.2.1" }));
  assert.equal((await r.json()).paid, false); assert.equal(pass(3), 0);
});
test("only the owner can send 'mine'; strangers get the same blank answer", async () => {
  mk(5); const r = await (await call(5, "mine")).json(); assert.equal(r.paid, false);
  assert.equal((be.get("clubkeys", UID(5)) || null), null);
});

// A failed AI answer must not use up someone's daily allowance (free accounts get 1 a day).
// Run: node --test tests/ai-refund.test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import { installBackend, user, post, setEnv, UID, J } from "./helpers.mjs";
import ai from "../netlify/functions/ai.mjs";

const ok = () => J(200, { content: [{ type: "text", text: '{"a":1}' }] });
const junk = () => J(200, { content: [{ type: "text", text: "sorry, no" }] });
const day = () => new Date().toLocaleDateString("en-CA", { timeZone: "America/New_York" });
const setup = (replies) => { setEnv(); let i = 0; const be = installBackend({ users: { free: user(1), pro: user(2) }, anthropic: () => replies[Math.min(i++, replies.length - 1)]() });
  be.put("billing", UID(2), UID(2), { paid: true, plan: "monthly", until: Date.now() + 864e5 });
  be.used = (n) => be.get("ai_usage", `${UID(n)}_${day()}`)?.n || 0; be.global = () => be.get("ai_usage", `global_${day()}`)?.n || 0; return be; };
const call = (tok = "free", ctx = { ip: "1.2.3.4" }) => ai(post("ai", { prompt: "hi" }, tok), ctx);

test("unreadable answer: the free use comes back and the retry works", async () => {
  const be = setup([junk, ok]);
  assert.equal((await call()).status, 502);
  assert.equal(be.used(1), 0);
  assert.equal((await call()).status, 200);
  assert.equal(be.used(1), 1);
  const r = await call(); // a real answer still counts
  assert.equal(r.status, 429);
  assert.match((await r.json()).error, /today's 1 free AI use\./);
});

test("service errors and timeouts give the use back too", async () => {
  for (const bad of [() => J(529, {}), () => J(500, {}), () => { throw new DOMException("timed out", "TimeoutError"); }, () => new Response("not json", { status: 200 })]) {
    const be = setup([bad]);
    assert.ok((await call()).status >= 500);
    assert.equal(be.used(1), 0);
  }
});

test("after a timeout the refund runs behind the reply when Netlify allows it", async () => {
  const be = setup([() => { throw new DOMException("timed out", "TimeoutError"); }]), later = [];
  assert.equal((await call("free", { ip: "1.2.3.4", waitUntil: (p) => later.push(p) })).status, 504);
  assert.equal(later.length, 1);
  await Promise.all(later);
  assert.equal(be.used(1), 0);
});

test("the site-wide counter is never given back (it is the ceiling on the bill)", async () => {
  const be = setup([junk]);
  await call();
  assert.equal(be.global(), 1);
});

test("refunds are capped per account per day, so failures can't be farmed", async () => {
  const be = setup([junk]);
  const codes = [];
  for (let i = 0; i < 9; i++) codes.push((await call()).status);
  assert.deepEqual(codes, [502, 502, 502, 502, 502, 502, 502, 429, 429]); // 6 refunds, then the 7th failure counts
  assert.equal(be.used(1), 1);
});

test("parallel failures (a deck writes slides in parallel) all come back", async () => {
  const be = setup([junk]);
  await Promise.all([1, 2, 3, 4, 5].map(() => call("pro")));
  assert.equal(be.used(2), 0);
});

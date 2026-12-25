// The model thinks before it answers and that counts toward max_tokens: with the old 1,400 cap, long answers came back cut in
// half ("unreadable answer"). Run: node --test tests/ai-engine.test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import { installBackend, user, post, setEnv, J } from "./helpers.mjs";
import ai, { runAI } from "../netlify/functions/ai.mjs";

const setup = (reply) => { setEnv(); const sent = []; const be = installBackend({ users: { free: user(1) } }); const inner = globalThis.fetch;
  globalThis.fetch = async (url, o = {}) => { if (!String(url).includes("api.anthropic.com")) return inner(url, o); const b = JSON.parse(o.body); sent.push(b); return reply(b, sent.length); };
  return { be, sent }; };
const good = (text = '{"a":1}', extra = {}) => J(200, { content: [{ type: "thinking", thinking: "", signature: "x" }, { type: "text", text }], stop_reason: "end_turn", ...extra });
const ctx = { ip: "1.2.3.4" }, req = () => post("ai", { prompt: "hi" }, "free");

test("there is room for thinking plus a long answer", async () => {
  const { sent } = setup(() => good());
  assert.equal((await ai(req(), ctx)).status, 200);
  assert.ok(sent[0].max_tokens >= 4000, String(sent[0].max_tokens));
  assert.equal(sent[0].output_config, undefined);
});

test("the browser can't pick the model settings: only prompt, tier and tag are read from it", async () => {
  const { sent } = setup(() => good());
  await ai(post("ai", { prompt: "hi", maxTokens: 99999, schema: { type: "object" }, prepaid: { left: 5 } }, "free"), ctx);
  assert.ok(sent[0].max_tokens < 99999); assert.equal(sent[0].output_config, undefined); assert.equal(sent[0].messages[0].content, "hi");
  assert.equal((await ai(post("ai", { prompt: "hi", prepaid: { left: 5 } }, "free"), ctx)).status, 429); // the free use is spent: no free second call
});

test("server callers can ask for guaranteed JSON", async () => {
  const { sent } = setup(() => good()), schema = { type: "object", properties: {}, required: [], additionalProperties: false };
  assert.equal((await runAI(req(), ctx, { prompt: "write", schema, maxTokens: 8000 })).status, 200);
  assert.deepEqual(sent[0].output_config, { format: { type: "json_schema", schema } });
  assert.equal(sent[0].max_tokens, 8000);
});

// A running copy of the function can have its AI access refused while the other copies are fine (live, Dec 25, 2026).
const hop = (answer) => { const seen = [], inner = globalThis.fetch; globalThis.fetch = async (url, o = {}) => { if (!String(url).startsWith("https://mnaprep.com/")) return inner(url, o); seen.push({ url: String(url), h: new Headers(o.headers), body: JSON.parse(o.body) }); return answer(); }; return seen; };
const refused = () => J(401, { error: { message: "no" } });

test("refused by the AI service: another copy of the function answers instead", async () => {
  const { sent } = setup(refused), seen = hop(() => J(200, { result: { a: 1 }, plan: "free", left: 0 }));
  const r = await ai(req(), ctx); assert.equal(r.status, 200); assert.deepEqual((await r.json()).result, { a: 1 });
  assert.equal(sent.length, 1, "the refused copy doesn't ask again itself"); assert.equal(seen.length, 1);
  assert.equal(seen[0].url, "https://mnaprep.com/.netlify/functions/ai"); assert.equal(seen[0].body.prompt, "hi");
  assert.equal(seen[0].h.get("x-ma-hop"), "1"); assert.match(seen[0].h.get("authorization"), /^Bearer .+/);
});

test("two bad copies in a row still end in an answer", async () => {
  let n = 0; setup(() => (++n < 3 ? refused() : good()));
  const inner = globalThis.fetch; globalThis.fetch = (url, o = {}) => (String(url).startsWith("https://mnaprep.com/") ? ai(new Request(url, o), ctx) : inner(url, o));
  const r = await ai(req(), ctx); assert.equal(r.status, 200); assert.deepEqual((await r.json()).result, { a: 1 }); assert.equal(n, 3);
  setup(refused); n = 0; const again = globalThis.fetch; globalThis.fetch = (url, o = {}) => { if (!String(url).startsWith("https://mnaprep.com/")) return again(url, o); n++; return ai(new Request(url, o), ctx); };
  assert.equal((await ai(req(), ctx)).status, 502); assert.equal(n, 2, "all copies bad: it stops after 2");
});

test("it is never passed on forever, and a lasting refusal reads like a hiccup and costs nobody a use", async () => {
  setup(refused); let seen = hop(refused);
  const p = post("ai", { prompt: "hi" }, "free"), h = new Headers(p.headers); h.set("x-ma-hop", "2");
  let r = await ai(new Request(p.url, { method: "POST", headers: h, body: JSON.stringify({ prompt: "hi" }) }), ctx);
  assert.equal(r.status, 502); assert.equal(seen.length, 0, "the second hand-off is the last");
  for (let k = 0; k < 9; k++) { r = await ai(req(), ctx); assert.equal(r.status, 502, "try " + k + ": still not out of uses"); }
  const j = await r.json(); assert.equal(j.code, "auth"); assert.doesNotMatch(j.error, /API key/i); assert.match(j.via, /^(main|spare)-(gateway|direct)-401$/);
});

test("other failures are not passed on", async () => {
  setup(() => J(500, {})); const seen = hop(refused); assert.equal((await ai(req(), ctx)).status, 502); assert.equal(seen.length, 0);
});

test("if the AI service rejects the JSON option, it asks again without it", async () => {
  const { sent } = setup((b) => (b.output_config ? J(400, { error: { message: "unsupported" } }) : good()));
  assert.equal((await runAI(req(), ctx, { prompt: "write", schema: { type: "object" } })).status, 200);
  assert.equal(sent.length, 2); assert.equal(sent[1].output_config, undefined); assert.equal(sent[1].messages[0].content, "write");
});

test("a cut-off answer is an error, not half a result", async () => {
  setup(() => good('{"a":[1,2', { stop_reason: "max_tokens" }));
  const r = await ai(req(), ctx);
  assert.equal(r.status, 502); assert.equal((await r.json()).code, "parse");
});

test("signed-out callers never reach the AI", async () => {
  const { sent } = setup(() => good());
  assert.equal((await ai(post("ai", { prompt: "hi" }), ctx)).status, 401);
  assert.equal(sent.length, 0);
});

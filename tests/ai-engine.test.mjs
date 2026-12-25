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

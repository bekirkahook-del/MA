/* tools/usage/audit.mjs on a made-up session log. Run: node --test tests/usage.test.mjs */
import { test } from "node:test"; import assert from "node:assert/strict"; import fs from "node:fs"; import os from "node:os"; import path from "node:path"; import { execFileSync } from "node:child_process"; import { fileURLToPath } from "node:url";
const root = path.join(path.dirname(fileURLToPath(import.meta.url)), "..");
test("one reply logged in two blocks counts once, and a picture is not counted as text", () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "usage-")), p = path.join(dir, "proj"); fs.mkdirSync(p);
  const say = (c) => ({ type: "assistant", message: { id: "m1", usage: { input_tokens: 10, cache_read_input_tokens: 90, output_tokens: 5 }, content: [c] } });
  fs.writeFileSync(path.join(p, "a.jsonl"), [say({ type: "text", text: "hi" }), say({ type: "tool_use", id: "t1", name: "Read", input: { file_path: "x.jpg" } }),
    { type: "user", message: { content: [{ type: "tool_result", tool_use_id: "t1", content: [{ type: "image", source: { data: "A".repeat(400000) } }] }] } }].map((x) => JSON.stringify(x)).join("\n"));
  const r = JSON.parse(execFileSync("node", [path.join(root, "tools/usage/audit.mjs"), "--json"], { env: { ...process.env, CLAUDE_PROJECTS: dir }, encoding: "utf8" }));
  fs.rmSync(dir, { recursive: true });
  assert.equal(r.sessions, 1); assert.equal(r.totals.calls, 1); assert.equal(r.totals.out, 5); assert.equal(r.avgStartContext, 100);
  assert.deepEqual(r.topTools, [["Read", 1600]]); assert.equal(r.bigReads.length, 0);
});

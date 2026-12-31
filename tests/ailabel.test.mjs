// Every video post says AI yes or no, and the label matches (Bekir, Dec 31, 2026). copygate A4.
import { test } from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import path from "node:path";
import { fileURLToPath } from "node:url";
const R = path.join(path.dirname(fileURLToPath(import.meta.url)), "..");
const PY = process.platform === "win32" ? "python" : "python3";
const a4 = p => {
  const r = spawnSync(PY, ["-c", "import sys,json\nsys.path.insert(0,'social/studio')\nfrom copygate import ai_label\nprint(json.dumps(ai_label(json.loads(sys.argv[1]))))", JSON.stringify(p)], { cwd: R, encoding: "utf8" });
  assert.equal(r.status, 0, r.stderr);
  return JSON.parse(r.stdout).length;
};
test("a video that does not say AI yes or no fails", () => assert.equal(a4({ platform: "tiktok" }), 1));
test("AI video: label on passes, label off or missing fails", () => {
  assert.equal(a4({ platform: "tiktok", ai: true, aiLabel: true }), 0);
  assert.equal(a4({ platform: "facebook", ai: true, aiLabel: false }), 1);
  assert.equal(a4({ platform: "instagram", ai: true }), 1);
});
test("not AI: label off passes, label on or an AI voice fails", () => {
  assert.equal(a4({ platform: "tiktok", ai: false, aiLabel: false }), 0);
  assert.equal(a4({ platform: "tiktok", ai: false, aiLabel: true }), 1);
  assert.equal(a4({ platform: "tiktok", ai: false, aiVoice: true }), 1);
});
test("photo posts do not have to say it", () => assert.equal(a4({ platform: "tiktok", format: "carousel" }), 0));

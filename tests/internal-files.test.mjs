// Netlify publishes the whole repo, so every internal script needs a forced 404 rule in netlify.toml.
import { test } from "node:test"; import assert from "node:assert/strict"; import fs from "node:fs"; import path from "node:path"; import { fileURLToPath } from "node:url";
const root = path.join(path.dirname(fileURLToPath(import.meta.url)), ".."), toml = fs.readFileSync(path.join(root, "netlify.toml"), "utf8");
const rules = toml.split("[[redirects]]").slice(1).map((b) => ({ from: (b.match(/from\s*=\s*"([^"]+)"/) || [])[1] || "", hide: /status\s*=\s*404/.test(b) && /force\s*=\s*true/.test(b) })).filter((r) => r.hide);
const hidden = (p) => rules.some((r) => r.from === p || (r.from.endsWith("/*") && p.startsWith(r.from.slice(0, -1))));

test("scripts in tools/ can't be downloaded from the live site", () => {
  const files = fs.readdirSync(path.join(root, "tools")).filter((f) => /\.(py|sh|mjs|cjs|sql|json|md)$/.test(f)).map((f) => "/tools/" + f);
  assert.ok(files.length > 5, "found the scripts");
  assert.deepEqual(files.filter((f) => !hidden(f)), [], "add a 404 rule to netlify.toml for these");
});
test("project files and server code are hidden", () => {
  for (const p of ["/package.json", "/package-lock.json", "/CLAUDE.md", "/README.md", "/node_modules/x", "/tests/x", "/supabase/x", "/netlify/functions/ai.mjs", "/guides/_src/deals.py", "/tools/bots/x", "/tools/lesson-video/x", "/social/x"]) assert.ok(hidden(p), p + " should be hidden");
});
test("public pages and data stay reachable", () => {
  for (const p of ["/", "/tools/lbo-calculator/", "/data/wire.json", "/js/app.js", "/guides/wacc-explained/"]) assert.ok(!hidden(p), p + " should be public");
});

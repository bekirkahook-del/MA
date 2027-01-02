// Jan 1, 2027: a node_modules symlink from a scratch worktree was committed and shipped. ".gitignore: node_modules/" only
// matches a folder, so `git add -A` took the link, and every checkout of main then lost its installed packages.
import { test } from "node:test";
import assert from "node:assert/strict";
import { execSync } from "node:child_process";
const root = new URL("..", import.meta.url).pathname;
test("node_modules is never in the repo, as a folder or as a link", () => {
  assert.equal(execSync("git ls-files node_modules", { cwd: root, encoding: "utf8" }).trim(), "");
  assert.equal(execSync("git check-ignore --no-index node_modules", { cwd: root, encoding: "utf8" }).trim(), "node_modules");
});

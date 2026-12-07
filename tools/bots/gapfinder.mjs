// Gap Finder Bot: what competitors have that the site does not. Reads the last report from tools/gaps/run.mjs.
// Read-only: never crawls, posts, sends, deploys or signs in. Refresh the data with: node tools/gaps/run.mjs
// Usage: node tools/bots/gapfinder.mjs
import fs from "node:fs";
import path from "node:path";
import { ROOT, cli } from "./lib.mjs";
import { report } from "./scan.mjs";

export function gapfinder(rep, now = Date.now()) {
  const f = [];
  if (!rep) return report("gapfinder", [{ code: "no-report", severity: "warn", where: "tools/bots/state/gaps", detail: "No gap report yet. Run: node tools/gaps/run.mjs" }], {});
  const age = Math.floor((now - Date.parse(rep.generated)) / 864e5);
  if (age > 14) f.push({ code: "stale", severity: "warn", where: "state/gaps/report.json", detail: `Gap report is ${age} days old. Re-run node tools/gaps/run.mjs.` });
  for (const a of rep.actions.slice(0, 15)) f.push({ code: a.kind, severity: a.score >= 10 ? "warn" : "info", where: (a.examples || [])[0] || "site", detail: `[${a.score}] ${a.what}` });
  return report("gapfinder", f, { actions: rep.actions.length, topics: rep.topics.length, deepen: rep.deepen.length, ageDays: age });
}
export const scan = (root = ROOT) => { let r = null; try { r = JSON.parse(fs.readFileSync(path.join(root, "tools/bots/state/gaps/report.json"), "utf8")); } catch (e) {} return gapfinder(r); };
cli(import.meta.url, () => scan(ROOT));

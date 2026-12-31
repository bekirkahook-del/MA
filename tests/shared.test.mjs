// Bekir, Dec 29, 2026: BlueChip, MA and TikTok share one calendar and one set of limits. The page must match the code, stay linked and stay clean (public repo).
import test from "node:test"; import assert from "node:assert/strict"; import fs from "node:fs"; import { spawnSync } from "node:child_process";
import { deployCap } from "../tools/bots/ops.mjs"; import { RULES } from "../social/godsquad/growth/growth.mjs";
const read = f => fs.readFileSync(new URL("../" + f, import.meta.url), "utf8"), page = read("social/godsquad/SHARED.md");
test("limits on the page match the code", () => {
  assert.ok(page.includes(`| MA | ${RULES.perDay} a day`)); assert.ok(page.includes(`${RULES.minFirsts} of them kept for new leads`));
  assert.ok(page.includes(`LIVE: ${deployCap("").cap} a day at most`));
});
test("MA slots on the page match the day table in VIRAL.md", () => {
  const day = read("social/godsquad/VIRAL.md").split("## THE DAY")[1].split("\n## ")[0];
  const slots = [...day.matchAll(/^\| (\d+:\d\d [AP]M)/gm)].map(m => m[1]);
  assert.ok(slots.length >= 4); for (const s of slots) assert.ok(page.includes(`| ${s} | MA |`), `${s} is missing`);
});
test("every rule file the bots open points to the page", () => {
  for (const f of ["CLAUDE.md", "social/DAILY.md", ...["GROUNDRULES", "VIRAL", "growth/LAW", "store/LAW"].map(x => `social/godsquad/${x}.md`)]) assert.ok(read(f).includes("social/godsquad/SHARED.md"), f);
});
test("no email address or dollar amount (public repo)", () => { assert.doesNotMatch(page, /[\w.+-]+@[\w-]+\.\w+|\$\d/); });
test("one post cap everywhere: 8 a day on TikTok (Bekir, Dec 29: MAKE THE CAP 8)", () => {
  assert.ok(page.includes("LIVE: 8 a day at most on TikTok @bluechipfinancial")); assert.ok(read("social/godsquad/VIRAL.md").includes("8 a day at most on TikTok @bluechipfinancial"));
  assert.match(read("social/studio/slots.py"), /'tiktok': 8/);
  for (const f of ["social/DAILY.md", "social/QUALITY-NOTES.md", "social/winners.md", "social/godsquad/VIRAL.md", ".claude/agents/socials.md"]) assert.doesNotMatch(read(f), /exactly 6 (a day|posts|per)|4-5 posts|still gets 6 posts|Max 4\/day/i, f);
});
test("11 AM emails and affiliate posts on every account (Bekir, Dec 29)", () => {
  assert.ok(page.includes("LIVE: emails go out at 11:00 AM ET")); assert.ok(page.includes("LIVE: every account we have")); assert.doesNotMatch(page, /@shopthedeal only/);
  assert.ok(read("CLAUDE.md").includes("starting at 11:00am ET")); assert.ok(read("social/godsquad/growth/LAW.md").includes("sends start at 11:00 AM ET"));
});
test("Instagram = M&A Prep only, Facebook = everything (Bekir, Dec 31)", () => {
  for (const f of ["social/godsquad/SHARED.md", "social/godsquad/VIRAL.md", "social/godsquad/README.md", "social/DAILY.md", ".claude/agents/socials.md", "CLAUDE.md"]) assert.match(read(f), /Instagram[^\n]*M&A Prep[\s\S]*Facebook/i, f);
  const py = `import sys, json; sys.path.insert(0, 'social/studio'); from copygate import networks as n, check
ig = lambda *a: 'instagram' in n(*a)
post = lambda h: {'platform': 'instagram', 'text': h + chr(10) + 'mnaprep.com', 'hook': h, 'firstComment': 'mnaprep.com'}
print(json.dumps([ig('TOP 5 STOCK CHART TERMS TO KNOW'), ig('TOP 5 EXCEL SHORTCUTS FOR FINANCE'), ig('BANK CEOS RANKED BY PAY'), ig('Nvidia fell 9%', False), ig('stock chart terms for interviews'), 'facebook' in n('crypto'), any('N1' in x for x in check(post('Top 5 stock chart terms'))[1]), any('N1' in x for x in check(post('Top 5 Excel shortcuts'))[1])]))`;
  const out = spawnSync("python3", ["-c", py], { cwd: new URL("..", import.meta.url), encoding: "utf8" });
  assert.deepEqual(JSON.parse(out.stdout), [false, true, true, false, true, true, true, false], out.stderr);
});

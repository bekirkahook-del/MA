// Bekir, Dec 29, 2026: BlueChip, MA and TikTok share one calendar and one set of limits. The page must match the code, stay linked and stay clean (public repo).
import test from "node:test"; import assert from "node:assert/strict"; import fs from "node:fs";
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

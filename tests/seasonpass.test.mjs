// Season Pass first on Pro prompts through Mar 31, 2027 (Dec 31, 2026), and the 8-a-day TikTok cap.
// Date window, price and limits are read from the shipped files.
import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
const src = fs.readFileSync(new URL("../js/rewards.js", import.meta.url), "utf8");
const seasonOn = new Function("return " + src.match(/const seasonOn=(.+?);\n/)[1].replace("SEASON_ENDS", `Date.parse("${src.match(/SEASON_ENDS=Date\.parse\("([^"]+)"\)/)[1]}")`))();
test("on through Mar 31 ET, off from Apr 1 ET", () => {
  assert.equal(seasonOn(Date.parse("2026-12-31T12:00:00-05:00")), true);
  assert.equal(seasonOn(Date.parse("2027-03-31T23:59:59-04:00")), true);
  assert.equal(seasonOn(Date.parse("2027-04-01T00:00:00-04:00")), false);
});
test("the price and AI limit on the card match the server", async () => {
  const { AI_LIMITS } = await import("../netlify/functions/_lib/common.mjs");
  const co = fs.readFileSync(new URL("../netlify/functions/checkout.mjs", import.meta.url), "utf8");
  assert.match(co, /season:\s+\{ name: "M&A Pro Season Pass \(4 months\)", amount: 2900 \}/);
  assert.equal(AI_LIMITS.season, 40);
  assert.ok(src.includes("4 months of Pro, 40 AI uses a day. One payment, never renews."));
});
test("a deal code keeps its own prices first", () => {
  assert.match(src, /lead=!deal&&seasonOn\(\)/);
  assert.match(src, /const sp=seasonOn\(\)&&!offerOn\(\)&&!isPro\(\)/);
});
test("TikTok cap gate: 8 a day is fine, 9 warns", async () => {
  const { capgate } = await import("../tools/bots/capgate.mjs");
  const day = n => ({ posted: Array.from({ length: n }, () => ({ date: "2026-12-31" })) });
  const list = r => r.findings || r.f || [];
  assert.equal(list(capgate(day(8))).length, 0);
  assert.equal(list(capgate(day(9))).length, 1);
});

import test from "node:test";
import assert from "node:assert/strict";
const { tierOf, AI_LIMITS } = await import("../netlify/functions/_lib/common.mjs");
const future = Date.now() + 864e5 * 10;
test("max and maxyearly plans are the max tier", () => {
  assert.equal(tierOf({ plan: "max", status: "active", until: future }), "max");
  assert.equal(tierOf({ plan: "maxyearly", status: "active", until: future }), "max");
});
test("pro, yearly, season keep their tiers", () => {
  assert.equal(tierOf({ plan: "monthly", status: "active", until: future }), "pro");
  assert.equal(tierOf({ plan: "yearly", status: "active", until: future }), "pro");
  assert.equal(tierOf({ plan: "season", status: "active", until: future }), "season");
});
test("expired max is free", () => {
  assert.equal(tierOf({ plan: "max", status: "active", until: Date.now() - 1000 }), "free");
});
test("limits climb with each paid tier", () => {
  assert.ok(AI_LIMITS.free < AI_LIMITS.trial && AI_LIMITS.trial < AI_LIMITS.season && AI_LIMITS.season < AI_LIMITS.pro && AI_LIMITS.pro < AI_LIMITS.max);
});

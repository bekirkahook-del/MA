import { test } from "node:test"; import assert from "node:assert/strict";
await import("../js/nyse.js");
const { maNyse: day, maNyseClock: clock } = globalThis;
const closed = (y, list) => { for (const [m, d] of list) assert.equal(day(y, m, d).open, false, `${y}-${m}-${d} should be closed`); };

test("NYSE: full holiday lists match the exchange's published calendars", () => {
  closed(2025, [[1, 1], [1, 20], [2, 17], [4, 18], [5, 26], [6, 19], [7, 4], [9, 1], [11, 27], [12, 25]]);
  closed(2026, [[1, 1], [1, 19], [2, 16], [4, 3], [5, 25], [6, 19], [7, 3], [9, 7], [11, 26], [12, 25]]);
  closed(2027, [[1, 1], [1, 18], [2, 15], [3, 26], [5, 31], [6, 18], [7, 5], [9, 6], [11, 25], [12, 24]]);
});
test("NYSE: 2026 has exactly 251 trading days, so no ordinary day is closed by mistake", () => {
  let c = 0; for (let t = Date.UTC(2026, 0, 1); t < Date.UTC(2027, 0, 1); t += 864e5) { const d = new Date(t); if (day(2026, d.getUTCMonth() + 1, d.getUTCDate()).open) c++; }
  assert.equal(c, 251);
});
test("NYSE: 1 PM closes on Jul 3, the day after Thanksgiving and Christmas Eve", () => {
  assert.equal(day(2025, 7, 3).close, 13); assert.equal(day(2025, 11, 28).close, 13); assert.equal(day(2026, 12, 24).close, 13);
  assert.equal(day(2026, 12, 23).close, 16); assert.equal(day(2027, 7, 2).close, 16);
});
test("NYSE: New Year's Day on a Saturday is not moved to Friday, December 31", () => {
  assert.equal(day(2027, 12, 31).open, true); assert.equal(day(2028, 1, 3).open, true);
});
test("clock: Christmas Eve night counts down to Monday, not to Christmas morning", () => {
  const c = clock(2026, 12, 24, 23 * 3600); assert.equal(c.open, false);
  assert.equal(c.left, 4 * 86400 - 23 * 3600 + 9.5 * 3600); assert.match(c.why, /Christmas/);
});
test("clock: open, about to open, and the early close", () => {
  assert.deepEqual(clock(2026, 12, 23, 10 * 3600), { open: true, left: 6 * 3600, why: "" });
  assert.deepEqual(clock(2026, 12, 23, 9 * 3600), { open: false, left: 1800, why: "" });
  assert.equal(clock(2026, 12, 24, 12 * 3600).left, 3600); assert.equal(clock(2026, 12, 24, 13 * 3600).open, false);
  assert.equal(clock(2026, 12, 18, 17 * 3600).left, 3 * 86400 - 17 * 3600 + 9.5 * 3600); // Friday evening to Monday
});

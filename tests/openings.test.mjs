// Sunday email openings list: only fresh, still-open rows go out.
import test from "node:test";
import assert from "node:assert/strict";
import { openingsHtml } from "../netlify/functions/_lib/weekly.mjs";
const NOW = new Date("2027-01-03T15:00:00Z");
const row = (firm, opened, closes, status = "open", ver = "confirmed") => [firm, "2028 Summer Analyst", "IB", status, opened, "", closes, "", ver];
const wire = (asOf, rows) => { globalThis.fetch = async () => new Response(JSON.stringify({ APP_OPEN_DATE: asOf, APP_OPEN: rows })); };

test("openings: new and closing-soon rows show, closed, expected and unconfirmed ones don't", async () => {
  wire("Dec 30, 2026", [row("NewCo", "2026-12-28", ""), row("SoonCo", "2026-10-01", "2027-01-08"), row("ShutCo", "2026-12-28", "2027-01-02"), row("TodayCo", "2026-10-01", "2027-01-03"),
    row("GuessCo", "2026-12-28", "", "exp"), row("MaybeCo", "2026-12-28", "", "open", "unconfirmed"), row("SaidCo", "2026-12-29", "", "open", "reported"), row("<b>X", "2026-12-28", "")]);
  const h = await openingsHtml(NOW);
  for (const x of ["NewCo", "SoonCo", "reported, not confirmed", "&lt;b&gt;X", "List last checked Dec 30"]) assert.ok(h.includes(x), x);
  for (const x of ["ShutCo", "TodayCo", "GuessCo", "MaybeCo"]) assert.ok(!h.includes(x), x);
});

test("openings: a list nobody re-checked in 14 days, a missing date or a dead feed sends nothing", async () => {
  wire("Nov 28, 2026", [row("OldCo", "2026-12-28", "")]);
  assert.equal(await openingsHtml(NOW), "");
  wire("", [row("OldCo", "2026-12-28", "")]);
  assert.equal(await openingsHtml(NOW), "");
  globalThis.fetch = async () => { throw new Error("down"); };
  assert.equal(await openingsHtml(NOW), "");
});

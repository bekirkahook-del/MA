import { test } from "node:test"; import assert from "node:assert/strict";
import ticker from "../netlify/functions/ticker.mjs";
const meta = (p, prev) => ({ chart: { result: [{ meta: { regularMarketPrice: p, chartPreviousClose: prev, regularMarketTime: 1766602800 } }] } });
const bars = (...c) => ({ chart: { result: [{ indicators: { quote: [{ close: c }] } }] } });
async function run(prices, daily) {
  const seen = [];
  globalThis.fetch = async (url) => { const u = new URL(String(url)); if (u.hostname.endsWith("supabase.co")) return new Response("[]", { status: 200 });
    const sym = decodeURIComponent(u.pathname.split("/").pop()), d = u.searchParams.get("range") === "5d"; seen.push([sym, d]);
    if (d) return daily[sym] ? new Response(JSON.stringify(daily[sym])) : new Response("", { status: 500 });
    return new Response(JSON.stringify(meta(...(prices[sym] || [100, 99])))); };
  const j = await (await ticker(new Request("https://mnaprep.com/.netlify/functions/ticker"))).json();
  return { row: (n) => j.tape.find((t) => t[0] === n), seen };
}
test("ticker: after futures close, the change is measured from the day before, not from itself", async () => {
  const { row } = await run({ "CL=F": [80.93, 80.93], "GC=F": [3646.7, 3646.7] }, { "CL=F": bars(84.34, 81.29, 80.93), "GC=F": bars(3607.3, 3618.6) });
  assert.equal(row("WTI")[2], -0.44); assert.equal(row("GOLD")[2], 0.78); // gold: today's bar isn't listed yet
});
test("ticker: normal symbols never trigger the extra Yahoo call", async () => {
  const { row, seen } = await run({}, {}); assert.equal(row("AAPL")[2], 1.01); assert.equal(seen.filter((s) => s[1]).length, 0);
});
test("ticker: if the daily bars fail, it stays flat instead of dropping the symbol", async () => {
  const { row } = await run({ "SI=F": [42.75, 42.75] }, {}); assert.equal(row("SILVER")[2], 0);
});

// Track decks: the math is checked against worked answers written before this code (the answer keys of the site's own
// practice cases in js/app.js) and against sums done by hand. Run: node --test tests/deckmath.test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import "../js/deckmath.js";
const M = globalThis.MA_DECKMATH;
const F = (o) => Object.fromEntries(Object.entries(o).map(([k, v]) => [k, { v, src: "case" }]));
const near = (a, b, tol) => assert.ok(Math.abs(a - b) <= tol, `${a} is not within ${tol} of ${b}`);

test("IB: Helio buys Brightline matches the worked answer", () => {
  const r = M.merger({ acqNI: 400, acqShares: 200, acqPrice: 50, tgtNI: 60, dealPrice: 1200, debtRate: 6, tax: 25, synergies: 40 });
  near(r.newShares, 24, 1e-9); near(r.stock.eps, 2.05, 0.005); near(r.stock.acc, 2.7, 0.05); near(r.int, 54, 1e-9);
  near(r.cash.eps, 2.03, 0.005); near(r.cash.acc, 1.5, 0.05); near(r.stockS.acc, 9.4, 0.05); near(r.cashS.acc, 9, 0.05);
  near(r.pePaid, 20, 1e-9); near(r.peBuyer, 25, 1e-9);
});

test("IB: Granite Ridge football field and bids match the worked answer", () => {
  const m = { f: F({ ebitda: 50 }), t: { methods: [{ name: "Comps", low: 9, high: 12, basis: "x EBITDA" }, { name: "Precedents", low: 10, high: 13, basis: "x EBITDA" }, { name: "DCF", low: 560, high: 640, basis: "$M" }],
    offers: [{ name: "Bid A", value: 600, cash: 600 }, { name: "Bid B", value: 640, cash: 560 }] } };
  const v = M.view("ib", "football", m);
  assert.deepEqual(v.chart.items.map((x) => [x.lo, x.hi]), [[450, 600], [500, 650], [560, 640]]);
  assert.equal(v.kpis[0].v, "$560M to $600M"); assert.equal(v.kpis[1].v, "$600M (12.0x)");
  const b = M.view("ib", "bids", m).table;
  assert.deepEqual(b.rows[0], ["Bid A", "$600M", "12.0x", "$600M", "100%", "-6.3%"]);
  assert.deepEqual(b.rows[1], ["Bid B", "$640M", "12.8x", "$560M", "88%", "Top"]);
});

test("PE: Northwind lands on the worked answer (about 10% IRR, 1.6x, exit value about $1.8B)", () => {
  const i = { ebitda: 135, growth: 6, entry: 11, leverage: 5.5, rate: 8, capex: 45, tax: 25, years: 5, exit: 10, target: 20 }, r = M.lbo(i);
  near(r.ev, 1485, 1e-9); near(r.debt0, 742.5, 1e-9); near(r.exitEbitda, 180, 1); near(r.xev, 1800, 10); near(r.moic, 1.65, 0.07); near(r.irr, 10.5, 0.9);
  const max = M.maxEntry(i); near(M.lbo({ ...i, entry: max }).irr, 20, 0.001); assert.ok(max < 9.5);
  near(r.bridge.growth + r.bridge.multiple + r.bridge.paydown, r.xeq - r.eq, 1e-6); // the bridge adds up
});

test("PE: simple LBO by hand: no growth, no debt cost, flat multiple", () => {
  // buy at 5x 100 = 500 with 200 debt, 300 equity. Tax 0, capex 0, rate 0: 100 cash a year clears the debt in 2 years, 300 cash left by year 5.
  const r = M.lbo({ ebitda: 100, growth: 0, entry: 5, leverage: 2, rate: 0, capex: 0, tax: 0, years: 5, exit: 5 });
  near(r.debtEnd, 0, 1e-9); near(r.cash, 300, 1e-9); near(r.xeq, 800, 1e-9); near(r.moic, 800 / 300, 1e-9); near(r.irr, (Math.pow(8 / 3, 0.2) - 1) * 100, 1e-9);
});

test("PE: a deal that burns cash says so and never shows a fake paydown", () => {
  const r = M.lbo({ ebitda: 100, growth: 0, entry: 10, leverage: 7, rate: 14, capex: 30, tax: 25, years: 5, exit: 10 });
  assert.equal(r.neg, true); assert.ok(r.debtEnd > r.debt0);
  assert.match(M.view("pe", "returns", { f: F({ ebitda: 100, growth: 0, entry: 10, leverage: 7, rate: 14, capex: 30, exit: 10 }) }).note, /negative/);
});

const DEBT = [{ name: "First lien", amt: 500, rate: null, rank: 1 }, { name: "Second lien", amt: 400, rank: 2 }, { name: "Unsecured bonds", amt: 300, rank: 3 }];
test("RX: Meridian matches the worked answer (first lien 100%, second lien about 70% and fulcrum, bonds 0%)", () => {
  const m = { f: F({ ebitda: 120, cash: 60, low: 6, base: 6.5, high: 7 }), t: { debt: DEBT } }, v = M.view("rx", "recovery", m);
  assert.deepEqual(v.table.rows.map((r) => r[3]), ["100%", "70%", "0%"]);
  assert.equal(v.kpis[1].v, "Second lien"); assert.equal(v.kpis[2].v, "$0M"); assert.equal(v.table.hiRow, 1);
  const c = M.view("rx", "capstack", m);
  assert.equal(c.kpis[0].v, "$1.2B"); assert.equal(c.kpis[1].v, "10.0x");
});

test("RX: equal-ranking claims share by size, and value left over goes to shareholders", () => {
  const D = [{ amt: 100, rank: 1 }, { amt: 300, rank: 2 }, { amt: 100, rank: 2 }];
  assert.deepEqual(M.waterfall(300, D), { pay: [100, 150, 50], left: 0 });
  assert.deepEqual(M.waterfall(650, D), { pay: [100, 300, 100], left: 150 });
  assert.deepEqual(M.waterfall(-5, D).pay, [0, 0, 0]);
});

test("Consulting: Voltway market size and yearly loss match the worked answer, in euros", () => {
  const m = { cur: "€", t: { size: [{ name: "People", v: 12, unit: "M" }, { name: "Use scooters", v: 8, unit: "%" }, { name: "Rides a month", v: 3 }, { name: "Months", v: 12 }, { name: "Price", v: 3, unit: "€" }],
    opts: [{ name: "Full launch", cost: 15, gain: "12*8%*3*12*10%*0.90-6" }] } };
  assert.equal(M.view("mc", "sizing", m).kpis[0].v, "104");
  const e = M.view("mc", "economics", m).table.rows[0];
  assert.equal(e[2], "-€2.9M"); assert.equal(e[3], "Never");
});

test("Consulting: Brewline profit bridge matches the worked answer", () => {
  const m = { t: { pl: [{ name: "Sales", was: 200, now: 200, kind: "Revenue" }, { name: "Ingredients", was: 60, now: 66, kind: "Cost" }, { name: "Labor", was: 70, now: 76, kind: "Cost" }, { name: "Rent", was: 24, now: 24, kind: "Cost" }, { name: "Other", was: 16, now: 14, kind: "Cost" }] } };
  const v = M.view("mc", "profit", m);
  assert.equal(v.kpis[0].v, "$30M to $20M"); assert.equal(v.kpis[1].v, "-33.3%");
  assert.deepEqual(v.chart.items.map((x) => [x.k, x.v]), [["Before", 30], ["Ingredients", -6], ["Labor", -6], ["Other", 2], ["After", 20]]);
});

test("Consulting: payback and NPV by hand", () => {
  near(M.npv(100, 40, 10, 3), -100 + 40 / 1.1 + 40 / 1.21 + 40 / 1.331, 1e-9);
  const v = M.view("mc", "economics", { f: F({ disc: 10, years: 3 }), t: { opts: [{ name: "A", cost: 100, gain: 40 }, { name: "B", cost: 20, gain: 15 }] } });
  assert.equal(v.kpis[0].v, "B"); assert.equal(v.table.rows[0][3], "2.5 years"); assert.equal(v.table.rows[0][4], "-$0.5M");
});

test("Stock pitch: targets, upside, odds-weighted value and risk/reward by hand, long and short", () => {
  const t = { cases: [{ name: "Bull", eps: 5, mult: 16, prob: 25 }, { name: "Base", eps: 4, mult: 15, prob: 50 }, { name: "Bear", eps: 3, mult: 10, prob: 25 }] };
  const v = M.view("hf", "scenarios", { f: { ...F({ price: 50, eps: 3.5 }), dir: { v: "Long" } }, t }); // values 80, 60, 30
  assert.equal(v.kpis[0].v, "$60.00"); assert.match(v.kpis[0].l, /\+20\.0%/); assert.equal(v.kpis[1].v, "$57.50"); assert.equal(v.kpis[2].v, "1.5x"); // +30 / -20
  assert.equal(M.view("hf", "scenarios", { f: { ...F({ price: 50 }), dir: { v: "Short" } }, t }).kpis[2].v, "0.7x"); // +20 / -30
  t.cases[0].prob = 40; const bad = M.view("er", "scenarios", { f: F({ price: 50 }), t });
  assert.ok(!bad.kpis.some((k) => /odds/.test(k.l))); assert.match(bad.note, /don't add to 100%/);
});

test("too few numbers means no slide, never a guess", () => {
  for (const k of Object.keys(M.TRACKS)) { assert.deepEqual(M.ready(k, null), [], k); assert.deepEqual(M.facts(k, { f: { ebitda: { v: "lots" } }, t: { debt: "x", cases: [null, 5] } }), [], k); }
  assert.equal(M.view("ib", "returns", { f: F({ ebitda: 100, growth: 5, entry: 8, leverage: 4, rate: 8, exit: 8 }) }), null); // not an IB slide
  assert.equal(M.lbo({ ebitda: 0, growth: 5, entry: 8, leverage: 4, rate: 8, exit: 8, years: 5 }), null);
});

test("the small calculator only does sums", () => {
  assert.equal(M.calc("=12*8%*3"), 2.88); assert.equal(M.calc("(10-4)/2"), 3); assert.equal(M.calc("$1,200 × 2"), 2400); assert.equal(M.calc("-3+5"), 2);
  for (const bad of ["alert(1)", "2**3", "1/0", "", "3+", "(2", "a+1", "constructor"]) assert.equal(M.calc(bad), null, bad);
});

test("an input is 'from the case' only if its number really is in the case", () => {
  const text = "EBITDA is $1.35B on revenue of $9,000 million. Debt is 5.5x at 8%. Capex 45.";
  const a = M.audit("pe", { f: { ebitda: { v: 1350, src: "EBITDA is $1.35B" }, leverage: { v: 5.5, src: "5.5x" }, exit: { v: 10, src: "made-up quote" }, growth: { v: 4, src: "" } } }, text);
  assert.equal(a.f.ebitda.src, "EBITDA is $1.35B"); assert.equal(a.f.leverage.src, "5.5x"); assert.equal(a.f.exit.src, ""); assert.equal(a.f.growth.src, ""); assert.equal(a.f.tax.def, true);
  const b = M.audit("mc", { t: { opts: [{ name: "A", cost: 45, gain: "9000*8%", src: "x" }, { name: "B", cost: 45, gain: "9000*7%", src: "x" }] } }, text);
  assert.equal(b.t.opts[0].gain, 720); assert.equal(b.t.opts[0].src, "= 9000*8%"); assert.equal(b.t.opts[1].src, "");
});

test("the figure checker understands units and calculated results", () => {
  const is = M.known("Revenue $1.35B, 40 stores, table ($M): 310", ["IRR: 11.2%"]);
  assert.ok(is("1,350", "M")); assert.ok(is("0.31", "billion")); assert.ok(is("40")); assert.ok(is("11.2", "%")); assert.ok(is("11", "%"));
  assert.ok(!is("41")); assert.ok(!is("1.35", "M") === false); assert.ok(!is("12", "%")); assert.ok(!is("400", "M"));
});

test("every track has a deck, inputs, slide types and at least one calculated slide", () => {
  for (const [k, t] of Object.entries(M.TRACKS)) { assert.equal(t.crit.length, 5, k); assert.ok(M.VIEWS[k].length && M.USE[k].includes("exec") && M.INPUTS[k].f.length, k);
    for (const u of M.USE[k]) assert.ok(M.TYPES[u], `${k} ${u}`); assert.equal(M.okType(k, "evil"), "analysis"); assert.equal(M.okType(k, "constructor"), "analysis"); }
});

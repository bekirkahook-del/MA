import { test } from 'node:test';
import assert from 'node:assert/strict';
import { unitProfit, breakeven, verdict, room } from '../social/godsquad/store/plutus.mjs';

const fees = { pct: 0.029, fixed: 0.30 };

test('digital profit = price minus card fee', () => {
  assert.equal(unitProfit({ price: 29, cost: 0, digital: true }, fees), 27.86);
});
test('physical item with unknown cost is blocked', () => {
  assert.equal(unitProfit({ price: 20, cost: null, digital: false }, fees), null);
  assert.equal(verdict({ beCPA: null, beROAS: null, spend: 1 }).call, 'BLOCK');
});
test('tee breakeven', () => {
  assert.deepEqual(breakeven({ price: 26.99, cost: 9.44 }, fees), { cpa: 16.47, roas: 1.64 });
});
test('kill: 1x CPA with zero add-to-carts', () => {
  assert.equal(verdict({ beCPA: 10, beROAS: 1.1, spend: 10, atc: 0 }).call, 'KILL');
});
test('kill: 2x CPA with zero purchases', () => {
  assert.equal(verdict({ beCPA: 10, beROAS: 1.1, spend: 20, atc: 3 }).call, 'KILL');
  assert.equal(verdict({ beCPA: 10, beROAS: 1.1, spend: 15, atc: 3 }).call, 'HOLD');
});
test('kill: unprofitable after 3 buys; scale only on a streak', () => {
  assert.equal(verdict({ beCPA: 10, beROAS: 1.5, spend: 100, buys: 3, rev: 120 }).call, 'KILL');
  assert.equal(verdict({ beCPA: 10, beROAS: 1.5, spend: 100, buys: 5, rev: 200, streak: 2 }).call, 'HOLD');
  assert.equal(verdict({ beCPA: 10, beROAS: 1.5, spend: 100, buys: 5, rev: 200, streak: 3 }).call, 'SCALE');
});
test('caps never break', () => {
  const b = { daily_cap_usd: 10, monthly_cap_usd: 150, hard_max_daily_usd: 50 };
  assert.equal(room({ today: 6, month: 90, want: 8 }, b), 4);
  assert.equal(room({ today: 0, month: 148, want: 8 }, b), 2);
  assert.equal(room({ today: 12, month: 0, want: 8 }, b), 0);
});

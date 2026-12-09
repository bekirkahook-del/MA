// Plutus: the God Squad's money math. Pure functions + a tiny CLI.
//   node social/godsquad/store/plutus.mjs math                       -> breakeven table for every offer
//   node social/godsquad/store/plutus.mjs verdict price=29 cost=0 spend=40 atc=1 buys=0 rev=0 streak=0
//   node social/godsquad/store/plutus.mjs cap today=6 month=90 want=8 -> how much more may be spent
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const here = fileURLToPath(new URL('.', import.meta.url));
export const loadBudget = () => JSON.parse(readFileSync(here + 'budget.json', 'utf8'));
const r2 = n => Math.round(n * 100) / 100;

// Profit left per order before ads. null = unknown cost on a physical item (no spend allowed).
export function unitProfit({ price, cost, digital }, fees) {
  const c = cost == null ? (digital ? 0 : null) : cost;
  if (c == null) return null;
  return r2(price - c - (price * fees.pct + fees.fixed));
}

export function breakeven(offer, fees) {
  const cpa = unitProfit(offer, fees);
  if (cpa == null || cpa <= 0) return { cpa, roas: null };
  return { cpa, roas: r2(offer.price / cpa) };
}

// Ruthless verdict for one test. KILL / HOLD / SCALE / BLOCK.
export function verdict({ beCPA, beROAS, spend = 0, atc = 0, buys = 0, rev = 0, streak = 0 }, scale = { roas_mult: 1.3, streak_days: 3 }) {
  if (beCPA == null || beCPA <= 0 || beROAS == null) return { call: 'BLOCK', why: 'unknown or negative margin: no spend' };
  if (buys === 0) {
    if (atc === 0 && spend >= beCPA) return { call: 'KILL', why: `spent ${spend} >= 1x breakeven CPA ${beCPA} with 0 add-to-carts` };
    if (spend >= 2 * beCPA) return { call: 'KILL', why: `spent ${spend} >= 2x breakeven CPA ${beCPA} with 0 purchases` };
    return { call: 'HOLD', why: 'still inside the test window' };
  }
  const roas = spend > 0 ? r2(rev / spend) : Infinity;
  if (buys < 3) {
    if (roas < beROAS && spend >= 3 * beCPA) return { call: 'KILL', why: `ROAS ${roas} < breakeven ${beROAS} after 3x CPA` };
    return { call: 'HOLD', why: `ROAS ${roas}, need 3 purchases to judge` };
  }
  if (roas < beROAS) return { call: 'KILL', why: `ROAS ${roas} < breakeven ${beROAS}` };
  if (roas >= scale.roas_mult * beROAS && streak >= scale.streak_days) return { call: 'SCALE', why: `ROAS ${roas} >= ${scale.roas_mult}x breakeven for ${streak} days` };
  return { call: 'HOLD', why: `ROAS ${roas} profitable, not yet scale-grade` };
}

// How much more may go out today without breaking a cap.
export function room({ today = 0, month = 0, want = 0 }, b) {
  const daily = Math.min(b.daily_cap_usd, b.hard_max_daily_usd);
  const left = Math.max(0, Math.min(daily - today, b.monthly_cap_usd - month));
  return r2(Math.min(want, left));
}

const args = Object.fromEntries(process.argv.slice(3).map(a => a.split('=')).map(([k, v]) => [k, Number(v)]));
if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  const b = loadBudget();
  const cmd = process.argv[2];
  if (cmd === 'math') {
    console.log('offer | price | profit/order | breakeven CPA | breakeven ROAS');
    for (const o of b.offers) {
      const be = breakeven(o, b.fees);
      console.log(`${o.name} | ${o.price} | ${be.cpa ?? 'UNKNOWN'} | ${be.cpa ?? '-'} | ${be.roas ?? 'BLOCK'}`);
    }
  } else if (cmd === 'verdict') {
    const be = breakeven({ price: args.price, cost: args.cost, digital: args.cost === 0 }, b.fees);
    console.log(JSON.stringify({ ...be, ...verdict({ beCPA: be.cpa, beROAS: be.roas, ...args }, b.scale) }));
  } else if (cmd === 'cap') {
    console.log(room(args, b));
  } else {
    console.log('usage: plutus.mjs math | verdict price= cost= spend= atc= buys= rev= streak= | cap today= month= want=');
  }
}

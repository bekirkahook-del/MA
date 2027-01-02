// Product pictures 2 and 3 for the Blue Chip store. Run: node social/godsquad/store/assets/gallery/_cards.cjs
// Every word comes from the store's own listing (tools/bots/state/shop/products.json) or from FILES below.
// FILES = file types as the live covers and listing titles state them. Do not guess one: a wrong type is a refund.
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const root = path.join(__dirname, '../../../../..');
const all = JSON.parse(fs.readFileSync(path.join(root, 'tools/bots/state/shop/products.json'))).products;
const X = 'Excel', P = 'PDF';
const FILES = {
  'personal-finance-starter-kit': [['Playbook', P]],
  'paycheck-budget-savings-challenge': [['Planner', X]],
  'debt-payoff-planner': [['Payoff engine', X]],
  'first-1-000-emergency-fund-guide': [['Guide', P]],
  'small-business-money-toolkit': [['9-tool workbook', X]],
  'one-hour-budget-workshop-workbook': [['Printable workbook', P]],
  'stock-pitch-template-excel': [['Valuation model', X]],
  'finance-student-starter-bundle-all-5-files': [['Stock Pitch Pro Model', X], ['Internship Tracker', X], ['Internship Playbook', P], ['Beginner Investing Playbook', P], ['Budget + Net Worth System', X], ['Stock Pitch Lite', X]],
  'finance-internship-kit-tracker-resume-guide': [['Tracker', X], ['15-page playbook', P]],
  'budget-net-worth-tracker-excel': [['Budget system', X]],
  'beginner-investing-cheat-sheet-pdf': [['Playbook', P]],
};
const BUNDLE = 'finance-student-starter-bundle-all-5-files';
const PARTS = ['stock-pitch-template-excel', 'finance-internship-kit-tracker-resume-guide', 'beginner-investing-cheat-sheet-pdf', 'budget-net-worth-tracker-excel', 'stock-pitch-lite-free-excel-worksheet'];
const by = Object.fromEntries(all.map(p => [p.handle, p]));
const price = h => +by[h].variants[0].price;
const short = t => t.replace(/\s*\(.*\)$/, '');
const text = s => s.replace(/<[^>]+>/g, '').replace(/&nbsp;/g, ' ').replace(/\s+/g, ' ').trim();
function parts(p) {
  const b = p.body_html, bullets = [...b.matchAll(/<li>([\s\S]*?)<\/li>/g)].map(m => text(m[1]));
  const lead = text(b.split('<ul')[0]).replace(/^[^:]*:\s*/, ''), note = text(b.split('</ul>').pop());
  return { bullets, lead: lead[0].toUpperCase() + lead.slice(1), note };
}
const css = `*{margin:0;box-sizing:border-box}body{width:1600px;height:1600px;font-family:'DejaVu Sans';background:#fff;border:20px solid #1d4ed8;border-top:36px solid #0b2a6f;padding:80px 100px;display:flex;flex-direction:column;color:#0b2a6f}
.b{font-weight:700;letter-spacing:3px;color:#1d4ed8;font-size:32px}h1{font-size:92px;line-height:1.08;text-transform:uppercase;margin:44px 0 22px}.t{font-size:42px;line-height:1.35;color:#1d4ed8;padding-bottom:40px;border-bottom:3px solid #dbe4f7}
.m{flex:1;display:flex;flex-direction:column;justify-content:space-evenly;padding:20px 0}.li{font-size:46px;line-height:1.35;display:flex;gap:32px}.li i{flex:none;width:26px;height:26px;background:#1d4ed8;margin-top:18px}
.f{font-size:28px;line-height:1.4;color:#56658a}.r{display:flex;justify-content:space-between;align-items:center;font-size:48px;gap:40px}.x,.p{font-weight:700;color:#fff;font-size:38px;padding:16px 34px;border-radius:12px;background:#15803d}.p{background:#b91c1c}
.solo .r{flex-direction:column;gap:56px;font-size:60px;font-weight:700}.solo .x,.solo .p{font-size:150px;padding:50px 90px;border-radius:28px}.tot{font-weight:700;border-top:4px solid #0b2a6f;padding-top:30px}.win{color:#1d4ed8;font-weight:700;font-size:60px}`;
const page = (h, t, m, f, c = '') => `<html><head><style>${css}</style></head><body><div class=b>BLUECHIP FINANCIAL</div><h1>${h}</h1><div class=t>${t}</div><div class="m ${c}">${m}</div><div class=f>${f}</div></body></html>`;
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1600, height: 1600 } }); let n = 0;
  const shot = async (html, name) => {
    await p.setContent(html);
    const over = await p.evaluate(() => document.documentElement.scrollHeight > 1600 || document.querySelector('.m').scrollHeight > document.querySelector('.m').clientHeight + 1);
    if (over) throw new Error('text does not fit: ' + name);
    await p.screenshot({ path: path.join(__dirname, name + '.png') }); n++;
  };
  for (const [h, files] of Object.entries(FILES)) {
    const it = by[h], d = parts(it);
    await shot(page("What's inside", `${short(it.title)}. ${d.lead}`, d.bullets.map(x => `<div class=li><i></i><span>${x}</span></div>`).join(''), d.note), h + '-inside');
    const kinds = new Set(files.map(f => f[1]));
    const how = kinds.size > 1 ? 'Excel files and PDFs. Nothing ships in the mail.' : kinds.has(X) ? 'A Microsoft Excel file. Nothing ships in the mail.' : 'A PDF. Nothing ships in the mail.';
    await shot(page('What you get', `${short(it.title)}. ${how}`, files.map(([a, k]) => `<div class=r><span>${a}</span><span class=${k === X ? 'x' : 'p'}>${k.toUpperCase()}</span></div>`).join(''), h === BUNDLE ? 'Plus the START HERE guide. ' + d.note : d.note, files.length === 1 ? 'solo' : ''), h + '-how');
  }
  const sum = PARTS.reduce((a, h) => a + price(h), 0), usd = v => v ? '$' + v.toFixed(2) : 'Free';
  await shot(page('Bundle math', 'The same files, bought one by one', PARTS.map(h => `<div class=r><span>${short(by[h].title)}</span><span>${usd(price(h))}</span></div>`).join('') + `<div class="r tot"><span>One by one</span><span>${usd(sum)}</span></div><div class="r win"><span>Starter Bundle</span><span>${usd(price(BUNDLE))}</span></div>`, 'Educational only, not financial advice.'), BUNDLE + '-math');
  console.log(n, 'pictures; one by one', sum, 'bundle', price(BUNDLE)); await b.close();
})().catch(e => { console.error(e.message); process.exit(1); });

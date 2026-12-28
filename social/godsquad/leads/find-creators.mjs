// Find TikTok creators worth an email, for free (no vidIQ, no Exa). Topic pages in a normal browser -> handles -> our own radar.py reads each one.
// node social/godsquad/leads/find-creators.mjs "superday interview" "finance major" ...   [--all shows who was dropped and why]
// Keeps: email in their own bio, 1K-150K followers, posted in the last 14 days, 1 finance word in bio or top clips, no rival deal, never emailed by us.
// It finds names. Orion still reads the profile and picks the reason (the clip) before `score.mjs add`.
import { execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';

const root = fileURLToPath(new URL('../../../', import.meta.url));
const FIT = /financ|bank|wall st|private equity|\bpe\b|\bib\b|m&a|valuation|\blbo\b|\bdcf\b|excel|superday|intern|recruit|analyst|consult|interview|career/i;

/** Pure: '' = keep, else why not. c = one row of `radar.py creator --json`. */
export function whyNot(c, { today, contacted }) {
  const days = (Date.parse(today) - Date.parse(c.last_post || '2000-01-01')) / 864e5, words = [c.bio, ...(c.top_saved || []).map(r => r.text)].join(' ');
  if (!c.email) return 'no email in bio';
  if (contacted(c)) return 'already emailed or in the book';
  if (c.rivals?.length) return `rival deal, ${c.rivals[0].date}: ${c.rivals[0].text.slice(0, 80)}`;
  if (days > 14) return `last post ${c.last_post || 'none'}`;
  if (c.followers < 1000 || c.followers > 150000) return `${c.followers} followers`;
  return FIT.test(words) ? '' : 'not a finance or career page';
}

async function handles(topics) {
  const { chromium } = createRequire(import.meta.url)('playwright'), b = await chromium.launch(), q = [...topics], found = new Map();
  await Promise.all([0, 1, 2, 3].map(async () => {
    while (q.length) {
      const t = q.shift(), p = await b.newPage();
      try {
        await p.goto('https://www.tiktok.com/discover/' + t.toLowerCase().replace(/[^a-z0-9]+/g, '-'), { timeout: 45000, waitUntil: 'domcontentloaded' });
        await p.waitForTimeout(6000);
        for (let i = 0; i < 3; i++) { await p.mouse.wheel(0, 3000); await p.waitForTimeout(1200); }
        for (const h of await p.evaluate(() => [...document.querySelectorAll('a[href*="/@"]')].map(a => (a.href.match(/\/@([\w.]+)/) || [])[1]).filter(Boolean))) found.set(h.toLowerCase(), t);
      } catch (e) { console.error(`${t}: ${e.message.split('\n')[0]}`); } finally { await p.close(); }
    }
  }));
  await b.close();
  return [...found.keys()];
}

if (import.meta.url === pathToFileURL(process.argv[1] || '').href) {
  const all = process.argv.includes('--all'), topics = process.argv.slice(2).filter(a => !a.startsWith('--')), today = new Date().toISOString().slice(0, 10);
  if (!topics.length) { console.error('usage: find-creators.mjs "topic" ["topic" ...] [--all]'); process.exit(2); }
  const known = ['growth/state/sent.json', 'growth/state/targets.json', 'growth/state/suppressed.json', 'growth/creator-partners.md'].map(f => readFileSync(root + 'social/godsquad/' + f, 'utf8').toLowerCase()).join('\n');
  const inBook = h => new RegExp('@' + h.replace(/\./g, '\\.') + '(?![\\w.]*\\w)').test(known);
  const hs = (await handles(topics)), fresh = hs.filter(h => !inBook(h));
  console.error(`${hs.length} creators on ${topics.length} topics, ${fresh.length} new to us`);
  const rows = fresh.length ? JSON.parse(execFileSync('python3', [root + 'social/studio/radar.py', 'creator', ...fresh, '--json'], { encoding: 'utf8', maxBuffer: 5e7 })) : [];
  for (const c of rows.sort((a, b) => b.median_views - a.median_views)) {
    const no = whyNot(c, { today, contacted: c => known.includes(c.email.toLowerCase()) });
    if (no) { if (all) console.log(`-- @${c.handle}: ${no}`); continue; }
    console.log(`\n@${c.handle}  ${c.followers} followers  median ${c.median_views} views  last ${c.last_post}  ${c.email}\n   ${c.bio.replace(/\n/g, ' / ')}\n   link page: ${c.link || 'none'}${c.link && !c.link_read ? '  (would not open: read it by hand)' : ''}`);
    for (const r of c.top_saved) console.log(`   saved ${r.saves}  views ${r.views}  ${r.date}  ${r.text.slice(0, 180)}  ${r.url}`);
    for (const r of c.paid.slice(0, 2)) console.log(`   paid ${r.date}  ${r.text.slice(0, 120)}`);
  }
}

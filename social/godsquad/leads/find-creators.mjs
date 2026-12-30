// Find TikTok creators worth an email, for free (no vidIQ, no Exa). Topic pages in a normal browser -> handles -> our own radar.py reads each one.
// node social/godsquad/leads/find-creators.mjs "superday interview" "finance major" ...   [--all shows who was dropped and why] [--wide=60 follows up to 60 related finance topics] [--skip=file: handles already read, any text with @handle in it]
// DueBack shop owners: --fit="groom|barber|detail" (words for bio, clips and related topics) --known=../dueback-app/tools/godsquad/data/leads.csv
// Keeps: email in their own bio or on their own link page, 1K-150K followers, posted in the last 14 days, 1 finance word in bio or top clips, not a UK audience, no rival deal, never emailed by us.
// It finds names. Orion still reads the profile and picks the reason (the clip) before `score.mjs add`.
import { execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';

const root = fileURLToPath(new URL('../../../', import.meta.url));
const FIT = /financ|bank|wall st|private equity|\bpe\b|\bib\b|m&a|valuation|\blbo\b|\bdcf\b|excel|superday|intern|recruit|analyst|consult|interview|career/i;
// Our recruiting content is US. UK pages were held before (Yaw, Luca Chigbo), so the finder holds them too.
const UK_BIO = /\buk\b|united kingdom|london|bristol|manchester|🇬🇧/i, UK_CLIP = /spring ?week|sixth ?form|a-?levels?\b|degree ?apprentice|£/i;

/** Pure: '' = keep, else why not. c = one row of `radar.py creator --json`. */
export function whyNot(c, { today, contacted, fit = FIT }) {
  const days = (Date.parse(today) - Date.parse(c.last_post || '2000-01-01')) / 864e5, clips = (c.top_saved || []).map(r => r.text).join(' '), words = c.bio + ' ' + clips;
  if (!c.email) return 'no email shown';
  if (contacted(c)) return 'already emailed or in the book';
  if (c.rivals?.length) return `rival deal, ${c.rivals[0].date}: ${c.rivals[0].text.slice(0, 80)}`;
  if (days > 14) return `last post ${c.last_post || 'none'}`;
  if (c.followers < 1000 || c.followers > 150000) return `${c.followers} followers`;
  if (UK_BIO.test(c.bio) || UK_CLIP.test(clips)) return 'UK audience: hold';
  return fit.test(words) ? '' : fit === FIT ? 'not a finance or career page' : 'not this trade';
}

const NEAR = /financ|bank|private-equity|wall-street|superday|analyst|consult|hedge-fund|trading-intern|cfa|recruiting|case-interview|business-(major|school)|equity-research|stock-pitch|modeling/;
const OFF = /mobile-bank|bank-(account|card|teller|statement|robber)|car-|house|loan|snack|food-bank|piggy|blood|memory|power-bank|meme|song|costume|makeup|outfit|tarkov|sims|gta|roblox|dance/;

async function handles(topics, extra, near = NEAR) {
  const slug = t => t.toLowerCase().replace(/[^a-z0-9]+/g, '-'), seen = new Set(topics.map(slug)); let left = extra;
  const { chromium } = createRequire(import.meta.url)('playwright'), b = await chromium.launch(), q = [...topics], found = new Map();
  await Promise.all([0, 1, 2, 3].map(async () => {
    while (q.length) {
      const t = q.shift(), p = await b.newPage();
      try {
        await p.goto('https://www.tiktok.com/discover/' + slug(t), { timeout: 45000, waitUntil: 'domcontentloaded' });
        await p.waitForTimeout(6000);
        for (let i = 0; i < 3; i++) { await p.mouse.wheel(0, 3000); await p.waitForTimeout(1200); }
        for (const h of await p.evaluate(() => [...document.querySelectorAll('a[href*="/@"]')].map(a => (a.href.match(/\/@([\w.]+)/) || [])[1]).filter(Boolean))) found.set(h.toLowerCase(), t);
        // TikTok lists related topics on every topic page: follow the finance ones
        for (const r of await p.evaluate(() => [...document.querySelectorAll('a[href*="/discover/"]')].map(a => decodeURIComponent(a.href.split('/discover/')[1] || '').split('?')[0].toLowerCase()))) {
          if (left > 0 && !seen.has(r) && near.test(r) && !OFF.test(r)) { seen.add(r); q.push(r); left--; }
        }
      } catch (e) { console.error(`${t}: ${e.message.split('\n')[0]}`); } finally { await p.close(); }
    }
  }));
  await b.close();
  console.error(`${seen.size} topics read`);
  return [...found.keys()].filter(h => h !== 'bluechipfinancial');
}

if (import.meta.url === pathToFileURL(process.argv[1] || '').href) {
  const all = process.argv.includes('--all'), topics = process.argv.slice(2).filter(a => !a.startsWith('--')), today = new Date().toISOString().slice(0, 10), opt = k => process.argv.find(a => a.startsWith(`--${k}=`))?.slice(k.length + 3) || '', extra = +opt('wide'), fit = opt('fit') ? new RegExp(opt('fit'), 'i') : undefined;
  if (!topics.length) { console.error('usage: find-creators.mjs "topic" ["topic" ...] [--all]'); process.exit(2); }
  const known = ['growth/state/sent.json', 'growth/state/targets.json', 'growth/state/suppressed.json', 'growth/creator-partners.md'].map(f => readFileSync(root + 'social/godsquad/' + f, 'utf8').toLowerCase()).join('\n');
  const theirs = opt('known') ? opt('known').split(',').map(f => readFileSync(f, 'utf8').toLowerCase()).join('\n') : '';
  const readBefore = new Set(opt('skip') ? [...readFileSync(opt('skip'), 'utf8').matchAll(/@([\w.]+\w)/g)].map(m => m[1].toLowerCase()) : []);
  const inBook = h => new RegExp('@' + h.replace(/\./g, '\\.') + '(?![\\w.]*\\w)').test(known);
  const hs = (await handles(topics, extra, fit)), fresh = hs.filter(h => !inBook(h) && !readBefore.has(h));
  console.error(`${hs.length} creators on ${topics.length} topics, ${fresh.length} new to us`);
  // 80 at a time, printed as we go: 1,000 creators take 20 minutes, and a stop halfway must not lose them
  for (let i = 0; i < fresh.length; i += 80) for (const c of JSON.parse(execFileSync('python3', [root + 'social/studio/radar.py', 'creator', ...fresh.slice(i, i + 80), '--json', '--need-email'], { encoding: 'utf8', maxBuffer: 5e7 })).sort((a, b) => b.median_views - a.median_views)) {
    const no = whyNot(c, { today, fit, contacted: c => (known + theirs).includes(c.email.toLowerCase()) });
    if (no) { if (all) console.log(`-- @${c.handle}: ${no}`); continue; }
    console.log(`\n@${c.handle}  ${c.followers} followers  median ${c.median_views} views  last ${c.last_post}  ${c.email}  (email on ${c.email_url})\n   ${c.bio.replace(/\n/g, ' / ')}\n   link page: ${c.link || 'none'}${c.link && !c.link_read ? '  (would not open: read it by hand)' : ''}`);
    for (const r of c.top_saved) console.log(`   saved ${r.saves}  views ${r.views}  ${r.date}  ${r.text.slice(0, 180)}  ${r.url}`);
    for (const r of c.paid.slice(0, 2)) console.log(`   paid ${r.date}  ${r.text.slice(0, 120)}`);
  }
}

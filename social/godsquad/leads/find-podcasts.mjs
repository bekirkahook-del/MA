// Find finance career podcasts worth an email, for free: Apple's public search -> each show's own RSS feed -> owner email, last episodes.
// node social/godsquad/leads/find-podcasts.mjs "investment banking careers" "finance students" ...   [--all shows who was dropped and why]
// Keeps: email published in the feed, an episode in the last 60 days, a career or student word in the show or its last episodes, no rival prep brand, never emailed by us.
// The feed is both email_url and signal_url (prove.mjs reads it as plain text). Orion still picks the episode and finds the host's name.
import { readFileSync } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';

const root = fileURLToPath(new URL('../../../', import.meta.url));
export const RIVALS = /wall ?street ?oasis|\bwso\b|wall ?street ?prep|breaking ?into ?wall ?street|\bbiws\b|rareliquid|peak ?frameworks|10x ?ebitda|overheard ?on ?wall ?street|leland|ib ?vine|training ?the ?street|corporate finance institute|\bcfi\b/i;
// Both must be in what the show says about itself (one episode title is not enough): Dec 29, a loose rule kept 50 shows, 45 of them about personal finance.
const MONEY = /investment bank|private equity|wall street|careers? in finance|finance (career|job|student|major|profession|industry|leader)|financial (analyst|services|modeling)|hedge fund|\bm&a\b|mergers|corporate finance|asset management|investment (management|profession|industry)|capital markets|\bcfa\b|management consult/i;
const CAREER = /career|student|\bintern(s|ship)|recruit|undergrad|college|break(ing)? in|graduate|\bmba\b|next generation|aspiring|young professional|early[- ]career/i;
const un = s => String(s || '').replace(/<!\[CDATA\[|\]\]>/g, '').replace(/&amp;/g, '&').replace(/&#39;|&apos;|&#8217;/g, "'").replace(/&quot;/g, '"').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();
const tag = (x, t) => un((x.match(new RegExp(`<${t}(?:\\s[^>]*)?>([\\s\\S]*?)</${t}>`, 'i')) || [])[1]);

/** Pure: one RSS feed -> {title, author, email, site, about, episodes: [{title, date, text}]}. */
export function readFeed(xml) {
  const cut = xml.search(/<item[\s>]/i), head = cut < 0 ? xml : xml.slice(0, cut);
  const owner = (head.match(/<itunes:owner>([\s\S]*?)<\/itunes:owner>/i) || [])[1] || '';
  const mail = [tag(owner, 'itunes:email'), tag(head, 'itunes:email'), tag(head, 'managingEditor'), tag(head, 'podcast:locked')].join(' ').match(/[\w.+-]+@[\w-]+(\.[\w-]+)+/);
  const episodes = [...xml.matchAll(/<item[\s>][\s\S]*?<\/item>/gi)].slice(0, 40).map(m => {
    const d = new Date(tag(m[0], 'pubDate'));
    return { title: tag(m[0], 'title'), date: isNaN(d) ? '' : d.toISOString().slice(0, 10), text: tag(m[0], 'description').slice(0, 600) };
  }).filter(e => e.date).sort((a, b) => b.date.localeCompare(a.date));
  return { title: tag(head, 'title'), author: tag(head, 'itunes:author'), owner: tag(owner, 'itunes:name'), email: mail ? mail[0] : '', site: tag(head, 'link'), lang: tag(head, 'language'), about: tag(head, 'description').slice(0, 900), episodes };
}

/** Pure: '' = keep, else why not. */
export function whyNotShow(f, { today, known }) {
  const last = f.episodes[0]?.date || '', about = [f.title, f.about].join(' '), words = [about, ...f.episodes.slice(0, 8).map(e => e.title)].join(' ');
  if (!f.email) return 'no email in feed';
  if (/\+[0-9a-f]{20,}@|@(anchor\.fm|howstuffworks\.com|iheart|buzzsprout|podbean|libsyn|spreaker|megaphone|simplecast|transistor|rss\.com|podcasters\.spotify)/i.test(f.email)) return 'host company email';
  if (known.includes(f.email.toLowerCase())) return 'already emailed or in the book';
  if (!last || (Date.parse(today) - Date.parse(last)) / 864e5 > 60) return `last episode ${last || 'none'}`;
  const rival = [words, ...f.episodes.slice(0, 15).map(e => e.text), f.email, f.site].join(' ').match(RIVALS);
  if (rival) return `rival: ${rival[0]}`;
  if (f.lang && !/^en/i.test(f.lang)) return `language ${f.lang}`;
  return MONEY.test(about) && CAREER.test(about) ? '' : 'not a finance career show';
}

const get = async (u, ms = 25000) => { const r = await fetch(u, { signal: AbortSignal.timeout(ms), headers: { 'user-agent': 'Mozilla/5.0' } }); if (!r.ok) throw new Error('HTTP ' + r.status); return r.text(); };

if (import.meta.url === pathToFileURL(process.argv[1] || '').href) {
  const all = process.argv.includes('--all'), topics = process.argv.slice(2).filter(a => !a.startsWith('--')), today = new Date().toISOString().slice(0, 10);
  if (!topics.length) { console.error('usage: find-podcasts.mjs "topic" ["topic" ...] [--all]'); process.exit(2); }
  const known = ['growth/state/sent.json', 'growth/state/targets.json', 'growth/state/suppressed.json', 'growth/creator-partners.md'].map(f => readFileSync(root + 'social/godsquad/' + f, 'utf8').toLowerCase()).join('\n');
  const feeds = new Map();
  for (const t of topics) {
    try { for (const r of JSON.parse(await get(`https://itunes.apple.com/search?media=podcast&country=US&limit=60&term=${encodeURIComponent(t)}`)).results) if (r.feedUrl) feeds.set(r.feedUrl, r); }
    catch (e) { console.error(`${t}: ${e.message}`); }
    await new Promise(r => setTimeout(r, 3200)); // Apple allows about 20 searches a minute
  }
  console.error(`${feeds.size} shows on ${topics.length} topics`);
  const q = [...feeds], keep = [];
  await Promise.all(Array.from({ length: 12 }, async () => {
    while (q.length) {
      const [url, r] = q.shift();
      try {
        const f = readFeed(await get(url)), no = whyNotShow(f, { today, known });
        if (no) { if (all) console.log(`-- ${f.title || r.collectionName}: ${no}`); } else keep.push({ url, apple: r.collectionViewUrl, count: r.trackCount, ...f });
      } catch (e) { if (all) console.log(`-- ${r.collectionName}: ${e.message}`); }
    }
  }));
  for (const f of keep.sort((a, b) => b.episodes[0].date.localeCompare(a.episodes[0].date))) {
    console.log(`\n${f.title}  | ${f.author} | ${f.owner}  | ${f.count} episodes | ${f.email}\n   feed ${f.url}\n   site ${f.site}   apple ${f.apple}\n   ${f.about.slice(0, 420)}`);
    for (const e of f.episodes.slice(0, 5)) console.log(`   ${e.date}  ${e.title}`);
  }
}

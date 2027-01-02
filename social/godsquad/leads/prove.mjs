// The proof step. A lead is not "verified" because someone wrote it down: this opens the pages again and checks three things.
//   mail    the address's domain exists and takes mail (MX record). Dec 27: one 70+ lead sat on a domain that no longer exists.
//   email   the address is on email_url right now
//   reason  the reason to care is on signal_url right now: the quoted words, the wrong tel: link, or the error page
// node social/godsquad/leads/prove.mjs mnaprep|webassociates [email]     writes "proof" on every unsent lead, exit 1 if one fails
// The send gates refuse a first email without a full proof from the last 3 days. Same rules in dueback-app tools/godsquad/prove.ts: change both.
import { execFile } from 'node:child_process';
import { createRequire } from 'node:module';
import { writeFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';

const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36';
const isUrl = u => /^https?:\/\//.test(u || '');

/** Page source as one searchable string: entities and Cloudflare-hidden emails decoded, tags also stripped, quotes and spaces evened out. */
export function readable(html) {
  const hidden = [...String(html).matchAll(/(?:data-cfemail="|email-protection#)([0-9a-f]{6,})/gi)].map(([, h]) => {
    const b = h.match(/../g).map(x => parseInt(x, 16)); return b.slice(1).map(c => String.fromCharCode(c ^ b[0])).join('');
  }).join(' ');
  const ent = s => s.replace(/&#x([0-9a-f]+);/gi, (_, n) => String.fromCodePoint(parseInt(n, 16))).replace(/&#(\d+);/g, (_, n) => String.fromCodePoint(+n))
    .replace(/&amp;/g, '&').replace(/&quot;/g, '"').replace(/&apos;|&rsquo;|&lsquo;/g, "'").replace(/&nbsp;/g, ' ').replace(/%40/g, '@').replace(/\\u0040/gi, '@').replace(/\\u002F/gi, '/');
  const raw = ent(String(html)), text = ent(String(html).replace(/<(script|style)[^>]*>[\s\S]*?<\/\1>/gi, ' ').replace(/<[^>]+>/g, ' '));
  return flat(raw + ' ' + text + ' ' + hidden);
}
export const flat = s => String(s).replace(/[\u2018\u2019]/g, "'").replace(/[\u201c\u201d]/g, '"').replace(/[\s\u00a0\u200b]+/g, ' ').toLowerCase();

/** What must be true on signal_url. `signal_check` wins (exact words, or "STATUS 404 <url>"); else a tel:/mailto: link, an HTTP error, or the longest quote in the signal. */
export function whatToCheck(l) {
  if (l.signal_check) return l.signal_check;
  const s = l.signal || '';
  const link = /\b(?:tel|mailto):[^\s,"')]+/.exec(s)?.[0].replace(/\.$/, ''); if (link) return link;
  const err = /\bHTTP (\d{3})\b/.exec(s)?.[1]; if (err) return `STATUS ${err} ${l.signal_url}`;
  return (s.match(/["\u201c][^"\u201c\u201d]{8,}["\u201d]/g) || []).flatMap(q => q.slice(1, -1).split(/\.\.\.|\u2026/)).map(q => q.trim()).sort((a, b) => b.length - a.length)[0] || '';
}

/** Pure: turn what was fetched into the proof line. pages = {url: {status, html}}, mx = 'ok' | reason. */
export function judge(l, { pages, mx, today }) {
  const no = [], yes = [];
  const at = u => pages[u] || { status: 0, html: '' };
  if (l.email) {
    mx === 'ok' ? yes.push('mail') : no.push(mx);
    const p = at(l.email_url);
    readable(p.html).includes(l.email.toLowerCase()) ? yes.push('email') : no.push(p.status === 200 && p.html ? 'email is not on email_url' : `email_url did not open (${p.status})`);
  }
  const want = whatToCheck(l), st = /^STATUS (\d{3}) (\S+)$/.exec(want);
  if (!want) no.push('the signal quotes nothing: put exact words from the page in signal_check');
  else if (st) at(st[2]).status === +st[1] ? yes.push('reason') : no.push(`${st[2]} now answers ${at(st[2]).status}, not ${st[1]}`);
  else {
    const p = at(l.signal_url);
    readable(p.html).includes(flat(want).trim()) ? yes.push('reason') : no.push(p.status >= 200 && p.status < 400 && p.html ? `"${want.slice(0, 60)}" is not on signal_url` : `signal_url did not open (${p.status})`);
  }
  return { ok: !no.length, proof: `${today} ${yes.join('+')}${no.length ? ' NO ' + no.join('; ') : ''}`.replace(/\s+/g, ' ') };
}

const busy = n => !n || n === 403 || n === 429 || n >= 500; // the site did not answer us: says nothing about the lead
/** A site that would not open today does not undo a full proof that is still in date (the gate ages it out after 3 days). Anything it did show us does. */
export function keep(old, r, today) {
  const [d, seen] = (old ?? '').split(' '), only = r.proof.split(' NO ')[1]?.split('; ') ?? [];
  return !r.ok && seen === 'mail+email+reason' && Date.parse(today) - Date.parse(d) <= 3 * 864e5 && only.every(x => /did not open \((0|403|429|5\d\d)\)$/.test(x)) ? old : r.proof;
}
const run = (cmd, args) => new Promise(r => execFile(cmd, args, { maxBuffer: 3e7, encoding: 'utf8' }, (e, out) => r(out || '')));
async function curl(url) {
  const out = await run('curl', ['-sL', '-m', '30', '-A', UA, '-w', '\n%{http_code}', '--', url]), i = out.lastIndexOf('\n');
  return { status: +out.slice(i + 1) || 0, html: out.slice(0, i) };
}
export async function takesMail(domain) {
  try {
    const j = JSON.parse(await run('curl', ['-s', '-m', '15', '--', `https://dns.google/resolve?name=${encodeURIComponent(domain)}&type=MX`]));
    if (j.Status === 3) return `domain ${domain} does not exist`;
    const mx = (j.Answer || []).filter(a => a.type === 15 && !/^\d+ \.$/.test(a.data));
    return j.Status === 0 && mx.length ? 'ok' : `domain ${domain} has no mail server`;
  } catch { return `could not look up ${domain}`; }
}
/** curl first; a normal browser for pages curl does not open or that draw themselves with script. A page that still refuses stays unproven. */
export async function openAll(urls) {
  const pages = {}, list = [...new Set(urls.filter(isUrl))];
  const each = async (xs, n, f) => { const q = [...xs]; await Promise.all(Array.from({ length: n }, async () => { while (q.length) await f(q.shift()); })); };
  await each(list, 8, async u => {
    pages[u] = await curl(u);
    if (busy(pages[u].status)) { await new Promise(r => setTimeout(r, 6000)); const p = await curl(u); if (p.status) pages[u] = p; }
  });
  return { pages, async browser(again) {
    let pw; try { pw = createRequire(import.meta.url)('playwright'); } catch { return; }
    const b = await pw.chromium.launch(); 
    try {
      await each([...new Set(again.filter(isUrl))], 4, async u => {
        const p = await b.newPage();
        try { const r = await p.goto(u, { timeout: 40000, waitUntil: 'domcontentloaded' }); await p.waitForTimeout(4000); pages[u] = { status: r?.status() || 0, html: await p.content() }; } catch {} finally { await p.close(); }
      });
    } finally { await b.close(); }
  } };
}
const urlsOf = l => [l.email && l.email_url, l.signal_url, /^STATUS \d{3} (\S+)$/.exec(whatToCheck(l))?.[1]].filter(Boolean);
/** leads in -> [{lead, ok, proof}] */
export async function proveAll(leads, today) {
  const { pages, browser } = await openAll(leads.flatMap(urlsOf));
  const mx = {}; await Promise.all([...new Set(leads.filter(l => l.email).map(l => l.email.split('@')[1].toLowerCase()))].map(async d => { mx[d] = await takesMail(d); }));
  const go = () => leads.map(l => ({ lead: l, ...judge(l, { pages, mx: l.email ? mx[l.email.split('@')[1].toLowerCase()] : 'ok', today }) }));
  const miss = go().filter(r => !r.ok && !/does not exist/.test(r.proof)); if (miss.length) await browser(miss.flatMap(r => urlsOf(r.lead)));
  return go();
}

if (import.meta.url === pathToFileURL(process.argv[1] || '').href) {
  const { BOOKS, etToday, readBook } = await import('./score.mjs');
  const [name, only] = process.argv.slice(2), k = BOOKS[name];
  if (!k) { console.error('usage: prove.mjs mnaprep|webassociates [email]'); process.exit(2); }
  const book = readBook(name), gone = new Set([...k.firsts().map(f => f.email), ...k.never()].map(e => String(e).toLowerCase()));
  const rows = book.filter(r => k.toLead(r) && !k.done(r) && !gone.has(String(r.email || '').toLowerCase()) && (!only || String(r.email).toLowerCase() === only.toLowerCase()));
  const res = await proveAll(rows.map(k.toLead), etToday());
  for (const r of res) { r.lead.proof = keep(r.lead.proof, r, etToday()); console.log(`${r.ok ? 'PROVEN ' : r.lead.proof !== r.proof ? 'KEPT   ' : 'FAILED '} ${r.lead.business}: ${r.proof}`); }
  writeFileSync(k.file, JSON.stringify(book, null, 1) + '\n');
  const bad = res.filter(r => !r.ok).length; console.log(`\n${res.length - bad}/${res.length} proven`); process.exit(bad ? 1 : 0);
}

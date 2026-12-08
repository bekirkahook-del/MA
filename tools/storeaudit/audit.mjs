// Store Auditor: checks public Shopify stores for real, visible problems.
// Usage: node tools/storeaudit/audit.mjs stores.txt   (one store URL per line)
// Output: tools/storeaudit/out/audit.csv + audit.json. Reads public pages only. Sends nothing.
import fs from 'node:fs';
import path from 'node:path';

const UA = 'Mozilla/5.0 (StoreAudit; public pages only)';
const OUT = path.join(path.dirname(new URL(import.meta.url).pathname), 'out');

async function get(url, ms = 15000) {
  const t0 = Date.now();
  try {
    const r = await fetch(url, { headers: { 'user-agent': UA }, redirect: 'follow', signal: AbortSignal.timeout(ms) });
    const body = await r.text();
    return { ok: r.ok, status: r.status, ms: Date.now() - t0, body, url: r.url };
  } catch (e) {
    return { ok: false, status: 0, ms: Date.now() - t0, body: '', err: String(e.message || e) };
  }
}

const has = (s, re) => re.test(s);

async function audit(raw) {
  const base = raw.trim().replace(/\/+$/, '').replace(/^(?!https?:)/, 'https://');
  const home = await get(base);
  const issues = [];
  const r = { store: base, status: home.status, loadMs: home.ms };
  if (!home.ok) { r.issues = [`site did not load (HTTP ${home.status || home.err})`]; r.score = 99; return r; }
  const h = home.body;

  if (has(h, /password-page|template-password|Opening soon|Enter store using password/i)) issues.push('store is behind a password page (visitors cannot buy)');
  if (home.ms > 3000) issues.push(`homepage took ${(home.ms / 1000).toFixed(1)}s to load (aim under 3s)`);
  if (!has(h, /<meta[^>]+name=["']description["'][^>]+content=["'][^"']{20,}/i)) issues.push('no meta description (Google shows random text)');
  const title = (h.match(/<title>([^<]*)<\/title>/i) || [])[1]?.trim() || '';
  r.title = title;
  if (!title || /^home$|^my store$/i.test(title)) issues.push(`weak page title ("${title || 'none'}")`);
  if (!has(h, /judge\.me|yotpo|stamped|loox|okendo|reviews\.io|junip|trustpilot|spr-badge|shopify-product-reviews/i)) issues.push('no product reviews app found');
  if (!has(h, /og:image/i)) issues.push('no social share image (links look blank when shared)');
  const imgs = [...h.matchAll(/<img\b[^>]*>/gi)].map(m => m[0]);
  const noAlt = imgs.filter(i => !/\balt=["'][^"']+["']/i.test(i)).length;
  if (imgs.length >= 5 && noAlt / imgs.length > 0.5) issues.push(`${noAlt} of ${imgs.length} homepage images have no alt text`);
  if (!has(h, /instagram\.com|tiktok\.com|facebook\.com/i)) issues.push('no social links on homepage');
  if (has(h, /Powered by Shopify/i) && !has(h, /copyright|©/i)) issues.push('default "Powered by Shopify" footer');

  const pj = await get(base + '/products.json?limit=250');
  if (pj.ok) {
    try {
      const prods = JSON.parse(pj.body).products || [];
      r.products = prods.length;
      const vars = prods.flatMap(p => p.variants || []);
      const oos = vars.filter(v => v.available === false).length;
      if (vars.length && oos / vars.length > 0.4) issues.push(`${oos} of ${vars.length} variants sold out`);
      const thinDesc = prods.filter(p => (p.body_html || '').replace(/<[^>]+>/g, '').trim().length < 80).length;
      if (prods.length && thinDesc / prods.length > 0.5) issues.push(`${thinDesc} of ${prods.length} products have almost no description`);
      const noImg = prods.filter(p => !(p.images || []).length).length;
      if (noImg) issues.push(`${noImg} products have no photo`);
      if (prods.length === 0) issues.push('no products listed');
      const newest = prods.map(p => p.updated_at).sort().pop();
      r.lastProductUpdate = newest || '';
    } catch { /* not JSON */ }
  }
  // public contact email (homepage + contact page), skip platform/vendor addresses
  const contact = await get(base + '/pages/contact');
  const pool = h + ' ' + (contact.ok ? contact.body : '');
  const bad = /@\d+x|shopify|sentry|klaviyo|judge\.me|yotpo|privacy@|abuse@|noreply|no-reply|example|wixpress|domain\.com|email\.com|\.(png|jpg|webp|gif|svg)$/i;
  r.email = [...new Set((pool.match(/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/g) || []).map(e => e.toLowerCase().replace(/^(u003e|u0022|x22|3e)+/, '')))].filter(e => !bad.test(e))[0] || '';
  r.issues = issues;
  r.score = issues.length; // more issues = better lead
  return r;
}

const file = process.argv[2];
if (!file) { console.error('usage: node tools/storeaudit/audit.mjs stores.txt'); process.exit(1); }
const stores = [...new Set(fs.readFileSync(file, 'utf8').split('\n').map(s => s.trim()).filter(s => s && !s.startsWith('#')))];
const results = [];
for (const s of stores) { // one at a time, polite
  const r = await audit(s);
  results.push(r);
  console.log(`${r.score}\t${r.store}\t${(r.issues || []).join(' | ')}`);
  await new Promise(res => setTimeout(res, 1500));
}
results.sort((a, b) => b.score - a.score);
fs.mkdirSync(OUT, { recursive: true });
fs.writeFileSync(path.join(OUT, 'audit.json'), JSON.stringify(results, null, 2));
const esc = v => `"${String(v ?? '').replace(/"/g, '""')}"`;
const csv = ['store,email,score,load_ms,products,title,issue_1,issue_2,issue_3,all_issues',
  ...results.map(r => [r.store, r.email ?? '', r.score, r.loadMs, r.products ?? '', r.title ?? '', r.issues?.[0], r.issues?.[1], r.issues?.[2], (r.issues || []).join(' | ')].map(esc).join(','))].join('\n');
fs.writeFileSync(path.join(OUT, 'audit.csv'), csv);
console.log(`\nwrote ${results.length} stores -> ${OUT}/audit.csv`);

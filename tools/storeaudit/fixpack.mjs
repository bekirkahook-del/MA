// Fix Pack data builder: pulls the facts a Fix Pack needs from a store's public pages.
// Usage: node tools/storeaudit/fixpack.mjs https://store.com  -> out/fixpack-<host>.md (data + checklist).
// Claude then writes the final copy (meta, alt text, rewrites) from ONLY these facts and emails it.
import fs from 'node:fs';
import path from 'node:path';
const UA = 'Mozilla/5.0 (StoreAudit; public pages only)';
const get = async u => { try { const r = await fetch(u, { headers: { 'user-agent': UA }, signal: AbortSignal.timeout(15000) }); return r.ok ? await r.text() : ''; } catch { return ''; } };
const strip = s => (s || '').replace(/<[^>]+>/g, ' ').replace(/&nbsp;|&amp;/g, ' ').replace(/\s+/g, ' ').trim();

const base = (process.argv[2] || '').replace(/\/+$/, '').replace(/^(?!https?:)/, 'https://');
if (!base) { console.error('usage: node fixpack.mjs <store url>'); process.exit(1); }
const host = new URL(base).host;
const h = await get(base);
const title = strip((h.match(/<title>([\s\S]*?)<\/title>/i) || [])[1]);
const metaDesc = (h.match(/<meta[^>]+name=["']description["'][^>]+content=["']([^"']*)/i) || [])[1] || '';
const ogImage = /og:image/i.test(h);
const imgs = [...h.matchAll(/<img\b[^>]*>/gi)].map(m => m[0]);
const noAlt = imgs.filter(i => !/\balt=["'][^"']+["']/i.test(i)).map(i => (i.match(/src=["']([^"']+)/i) || [])[1]).filter(Boolean).slice(0, 15);
let prods = [];
try { prods = JSON.parse(await get(base + '/products.json?limit=250')).products || []; } catch {}
const thin = prods.map(p => ({ title: p.title, url: `${base}/products/${p.handle}`, type: p.product_type, tags: (p.tags || []).slice(0, 6), len: strip(p.body_html).length, desc: strip(p.body_html).slice(0, 200), price: p.variants?.[0]?.price }))
  .sort((a, b) => a.len - b.len).slice(0, 5);
const vars = prods.flatMap(p => (p.variants || []).map(v => ({ p: p.title, v: v.title, a: v.available })));
const soldOut = prods.filter(p => (p.variants || []).length && p.variants.every(v => v.available === false)).map(p => p.title);
const noPhoto = prods.filter(p => !(p.images || []).length).map(p => p.title);
const types = [...new Set(prods.map(p => p.product_type).filter(Boolean))].slice(0, 8);

const md = `# Fix Pack data: ${host}
Generated ${new Date().toISOString().slice(0, 10)}. Facts only, from public pages.

## Homepage
- Current title: "${title}"
- Current meta description: ${metaDesc ? `"${metaDesc}"` : 'NONE'}
- Share image (og:image): ${ogImage ? 'yes' : 'NONE'}
- Product types: ${types.join(', ') || 'n/a'} | products: ${prods.length}

## Images missing alt text (${noAlt.length})
${noAlt.map(s => '- ' + s).join('\n') || '- none'}

## 5 weakest product descriptions
${thin.map(t => `- **${t.title}** ($${t.price}, ${t.type || 'no type'}, tags: ${t.tags.join(', ') || 'none'}) ${t.len} chars: "${t.desc}"\n  ${t.url}`).join('\n')}

## Fully sold-out products (${soldOut.length}): ${soldOut.slice(0, 15).join('; ') || 'none'}
## Products with no photo (${noPhoto.length}): ${noPhoto.slice(0, 15).join('; ') || 'none'}

---
## Fix Pack checklist (what the final email must contain)
1. Homepage meta title (<=60 chars) + meta description (<=155) + where to paste: Online Store > Preferences.
2. Alt text line for each image above, + where: Products > image > Add alt text (or theme editor for banners).
3. Rewrites of the 5 weakest descriptions using ONLY the facts above (title, type, tags, price). No invented materials, sizes or claims.
4. Share image: 1200x630, where to upload (Online Store > Preferences > Social sharing image).
5. Reviews: install Judge.me (free plan) steps.
6. Sold-out: hide or mark "Back soon" (Products > filter Out of stock).
7. Speed tips only if the audit flagged load > 3s: compress images, remove unused apps.
Sign: Bekir Kahook, 80 W 11th Ave, Columbus, OH 43085.
`;
const out = path.join(path.dirname(new URL(import.meta.url).pathname), 'out');
fs.mkdirSync(out, { recursive: true });
const f = path.join(out, `fixpack-${host}.md`);
fs.writeFileSync(f, md);
console.log(md.slice(0, 1800)); console.log('\nwrote', f);

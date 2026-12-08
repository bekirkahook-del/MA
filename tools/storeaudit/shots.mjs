// Before/after screenshots of a client's store.
// Usage: node tools/storeaudit/shots.mjs <store url> before|after
// Saves state/shots/<host>/<before|after>-{desktop,mobile}-{home,product}.png + meta.json
// (homepage title/meta/og:image as Google and link previews see them).
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
const { chromium, devices } = createRequire(import.meta.url)('playwright');

const [raw, phase] = process.argv.slice(2);
if (!raw || !['before', 'after'].includes(phase)) { console.error('usage: node shots.mjs <store> before|after'); process.exit(1); }
const base = raw.replace(/\/+$/, '').replace(/^(?!https?:)/, 'https://');
const host = new URL(base).host;
const dir = path.join(path.dirname(new URL(import.meta.url).pathname), 'state', 'shots', host);
fs.mkdirSync(dir, { recursive: true });

let product = '';
try {
  const j = await (await fetch(base + '/products.json?limit=1')).json();
  if (j.products?.[0]) product = `${base}/products/${j.products[0].handle}`;
} catch {}

const browser = await chromium.launch();
const views = { desktop: { viewport: { width: 1440, height: 900 } }, mobile: devices['iPhone 13'] };
const meta = {};
for (const [name, opts] of Object.entries(views)) {
  const ctx = await browser.newContext(opts);
  const page = await ctx.newPage();
  for (const [label, url] of [['home', base], ['product', product]]) {
    if (!url) continue;
    const t0 = Date.now();
    await page.goto(url, { waitUntil: 'networkidle', timeout: 45000 }).catch(() => {});
    const ms = Date.now() - t0;
    await page.waitForTimeout(1500);
    // close common popups so the shot shows the store
    for (const sel of ['button[aria-label*="lose" i]', '.needsclick button', '[class*="popup"] [class*="close"]']) {
      await page.locator(sel).first().click({ timeout: 800 }).catch(() => {});
    }
    await page.screenshot({ path: path.join(dir, `${phase}-${name}-${label}.png`) });
    if (name === 'desktop' && label === 'home') {
      meta.title = await page.title();
      meta.description = await page.locator('meta[name="description"]').getAttribute('content').catch(() => null);
      meta.ogImage = await page.locator('meta[property="og:image"]').getAttribute('content').catch(() => null);
    }
  }
  await ctx.close();
}
await browser.close();
meta.taken = new Date().toISOString();
fs.writeFileSync(path.join(dir, `${phase}-meta.json`), JSON.stringify(meta, null, 2));
console.log(`saved ${phase} shots -> ${dir}`, meta);

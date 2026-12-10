#!/usr/bin/env node
// sitecap: real screens of mnaprep.com for "what we do" videos (Dec 10, Bekir: "we need videos about mna and what we do").
// Phone viewport, 1080 px wide full-page PNGs; vstudio/ffmpeg pans them. Honest by construction: it is the live site.
//   node social/studio/sitecap.mjs <outdir> [base=https://mnaprep.com]
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');   // global install: require() finds it, ESM import does not
import fs from 'fs';

const out = process.argv[2] || 'caps';
const base = process.argv[3] || 'https://mnaprep.com';
fs.mkdirSync(out, { recursive: true });
const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: 432, height: 768 }, deviceScaleFactor: 2.5, isMobile: true, hasTouch: true });
const page = await ctx.newPage();
// Hide the cookie banner and the free-account wall overlay so the tool itself is visible. The tools ARE free with an
// account; the video's copy says "free to start", never "no sign-up".
const clean = () => page.addStyleTag({ content: '.ma-cn,.tw-ov{display:none!important} body.tw-on main,body.tw-on .wrap{filter:none!important;pointer-events:auto!important}' });
const shot = async (name, full = true) => {
  await page.waitForTimeout(2500);
  await clean(); await page.waitForTimeout(300);
  await page.screenshot({ path: `${out}/${name}.png`, fullPage: full });
  console.log('saved', name);
};

// the app: skip the plan wall the same way a visitor can ("Skip for now, just look around")
await page.goto(base + '/', { waitUntil: 'domcontentloaded', timeout: 60000 });
for (const sel of ['#mpSkip', '#mpSkip2']) {
  const b = page.locator(sel);
  if (await b.count() && await b.first().isVisible()) { await b.first().click(); break; }
}
await shot('app-home', false);
for (const tab of ['learn', 'practice', 'career', 'compete']) {
  const t = page.locator(`[data-tab="${tab}"]`).first();
  if (await t.count()) { await t.click(); await shot(`app-${tab}`); }
}
for (const p of ['mental-math-test', 'lbo-calculator', 'recruiting-timeline-calculator', 'superday-readiness-test']) {
  await page.goto(`${base}/tools/${p}/`, { waitUntil: 'domcontentloaded', timeout: 60000 });
  await shot(`tool-${p}`);
}
await browser.close();

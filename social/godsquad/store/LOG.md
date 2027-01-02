# God Squad STORE DIVISION log (newest on top). The division's only report.

## BLOCKERS (need a human login; squad cannot clear these)
- STORE IS OFFLINE (found Dec 15 18:17Z): bluechipfinancial.myshopify.com returns HTTP 402 'This store is currently unavailable' on /, /products.json and /collections/all (it served 17 products on Dec 14). Shopify shows this for a paused/frozen/closed store, usually plan or billing. Needs the owner's Shopify login to reactivate. Nothing can sell until then.
- Shopify connector now points at the DueBack store (p07x-evnsb7-xu), not bluechipfinancial. Store writes paused until it is reconnected to Blue Chip; switching would revoke DueBack's token, so the squad does not switch. Found Dec 10.
- TikTok ad account "BKSupplied": balance $0 and 0 pixels. Paid stays at $0 until it is funded and a pixel is connected to the Shopify store (TikTok channel app > Data sharing). Found Dec 9.
- AfterShip Feed: no active subscription, so TikTok Shop performance reads fail. Found Dec 9.

## 2026-12-31 - Relaunch prep (Bekir: "WE PAY BLUCHIP SOON NEXT WEEK"), store still HTTP 402
No store writes: the Shopify connector is still DueBack. No spend.
- Gallery: old 23 pictures -> 23 new ones. Old ones called 4 Excel products and the bundle "Printable PDF" and left the PDF out of the Internship Kit. Generator `_cards.js` -> `_cards.cjs`, reads the product snapshot; `_source-listings.txt` removed (same text is in `tools/bots/state/shop/products.json`).
- New `relaunch.mjs` (check, query, plan) + `tests/relaunch.test.mjs`: refuses any store but BlueChip, skips pictures already up, flags shirts not on Printful.
- Shirts: 193 of 193 variants match Printful's public catalog (size, color, US stock). Confirm the link in admin.
- Still unproven: that a buyer gets the file after checkout. Free Stock Pitch Lite order first, traffic after.
- Next: follow `RELAUNCH.md` when the store answers 200. It replaces the last line of the Dec 22 wake rule.

## 2026-12-22 - DORMANT (daily loop, 18:20 UTC)
Recon: storefront still HTTP 402 "store unavailable", 8 straight days (Dec 15-22). Per the PROBE-ONLY rule's Dec 22 test, the division is now DORMANT.
- Daily loop (trig_017ySUR35ELc8M5BkkK4nDWK) and PLUTUS CHECK (trig_01VxSNQ8dECRLFrQ6LiKUGKg) turned off with enabled=false (not deleted; history kept).
- MASTERPLAN.md marks the store DORMANT. No spend ever made (ledger $0).
- Handoff to growth division (Helios): the mnaprep /shop/ page, the /links/ Shop block and the store boxes on 6 guides point at a store that returns 402. Hide or remove them on staging while the store is down.
- Wake rule: when bluechipfinancial.myshopify.com returns 200, re-enable both tasks; the first run resumes the full loop and uploads the 23 gallery images (assets/gallery/).

## 2026-12-14 - Manual run (Bekir: "we need sales"), 00:20 ET
Scoreboard: Blue Chip still unreadable (Shopify connector = DueBack, trydueback.com; DueBack itself: $0, 0 orders, 134 sessions last 30 d). Public storefront: 17 products; the 3 slogan tees are now $26.99 with 7-8 images each (were $20, 1 image). mnaprep.com: 1,438 visits in 14 d (IG 260, FB 100), about 25x the store's traffic, and 0 links to the store.
- IRIS (traffic bridge, staging `16b93e8b`): new `/shop/` page (12 products, noindex, live prices from the store's public products.json via `tools/shop_build.py`), "Shop" block on `/links/` (free Stock Pitch Lite + /shop/), store box above "More free guides" on 6 guides (stock pitch x2 -> Lite; recruiting timeline, freshman internships, cold email, coffee chat -> Internship Kit). Every link: utm_source=mnaprep, utm_medium=shop|links|guide, utm_campaign=<product>. Clicks fire funnel events `shop_click` + `shop_<product>` (Supabase visits.ev). `/links/` now loads hit.js (its visits were never counted). Ships in the 4 AM ET batch deploy.
- Copy rule: card text = first sentence of the live listing; no new claims. Rerun `python3 tools/shop_build.py` after any price or product change (then stage + deploy).
- Re-check Dec 21: `shop_click` count (Supabase visits data.ev), store sessions with utm_source=mnaprep once Shopify access is back. Keep if clicks > 0; if 0 clicks in 7 d, move the box higher in the guides.
- Fix path for blocker 1: add a SECOND Shopify connector for bluechipfinancial (the way bekirkahook@ got its own Gmail connector), so DueBack keeps its token.
- DEPLOYED 2026-12-14 04:06 ET (deploy 1 of 2, `1dfc5268`, 7 changes, 15 credits). First try stopped on a merge conflict in `social/godsquad/growth/growth.mjs` (staging had an older copy); staging took main's file (`4d75eaa4`), merge clean, 0 deletions. Live check 04:08 ET: /shop/ 200 with 12 cards, /links/ Shop block, store box on all 6 guides, store links 200.

## 2026-12-15 - Run #7 (daily loop, 18:17 UTC, BLOCKED MODE)
Recon: storefront DOWN, HTTP 402 "store unavailable" on every page (Dec 14: 17 products live). Shopify connector still on DueBack. TikTok BKSupplied: balance $0, 0 pixels.
- No post script written: a TikTok post pointing at a dead store wastes the slot. BLOCKED MODE action replaced by this finding + reevaluation.
- PLUTUS: nothing live, no spend.

## 2026-12-14 - Run #6 (daily loop, 18:17 UTC)
Recon: Shopify connector still on DueBack (blocker stands). Public storefront: 17 products. TikTok BKSupplied: balance $0, 0 pixels. No spend, no store writes. 5th straight blocked run.

## 2026-12-13 - Run #5 (daily loop, 18:17 UTC)
Recon: Shopify connector still on DueBack (blocker stands). Public storefront: 17 products. TikTok BKSupplied: balance $0, 0 pixels. No spend, no store writes. 4th straight blocked run.

## 2026-12-12 - Run #4 (daily loop, 18:17 UTC)
Recon: Shopify connector still on DueBack (blocker stands). Public storefront: 17 products. TikTok BKSupplied: balance $0, 0 pixels. No spend, no store writes possible; gallery upload still queued. 3rd straight blocked run.

## 2026-12-11 - Run #3 (daily loop, 18:17 UTC)
Recon: Shopify connector still on DueBack (blocker stands; Blue Chip sales/sessions unreadable). Public storefront: 17 products. TikTok BKSupplied: balance $0, 0 pixels.
- PLUTUS: nothing live, no spend. HESTIA: no write path; 23 gallery images still queued. METIS: BRIEFS.md unchanged (no new data). IRIS: nothing executable. ARES: not dispatched.

## 2026-12-10 - Run #2 (daily loop, 18:17 UTC)
Recon: Shopify connector still on DueBack store (sales/sessions for Blue Chip unreadable; blocker stands). Public storefront: 17 products live. TikTok BKSupplied: balance $0, 0 pixels.
- PLUTUS: nothing live, no spend (G2, G5 fail). No ledger change.
- HESTIA: no write possible (connector). Gallery upload (23 images) stays queued.
- METIS: BRIEFS.md Dec 9 still current (hero = Starter Bundle); no new data to change it.
- IRIS: nothing new executable without store/AfterShip access.
- ARES: not dispatched.

## 2026-12-10 - Store upgrade push (Bekir: "our store needs to be amazing")
Storefront audit (public pages, mobile 390px): hero + nav clean, bundle page shows $29 vs $38 (compare-at = live part prices, honest). 17 public products. Gap: every digital product has ONE image (a text card); best-in-class digital stores show what is inside.
(Replaced Dec 31, wrong file types.) Built 23 gallery images in `assets/gallery/` (1600x1600, brand blue): a "What's inside" card + a "format" card for all 11 paid digital products, plus a bundle-math card ($38.00 separately vs $29.00, from live store prices). Text taken only from each live listing (`_source-listings.txt`); no new claims, no "instant" claim (delivery unverified, leak #7). Generator: `_cards.js`.
Pending: upload to each product as images 2-3 once the Shopify connector is back on Blue Chip (productCreateMedia). Leak #6 check: public descriptions no longer start with @bluechipfinancial (closed).
Minor: bundle handle says "all-5-files" while title says 6 tools; leave handle (URL change breaks links), fine.

## 2026-12-09 - Run #1 (POSEIDON full loop)
Scoreboard (ShopifyQL, store tz America/New_York): last 30d sales $0, orders 0. Sessions Dec 3-9: 3/16/0/1/5/2/1 (28), conversion 0%. TikTok ad acct BKSupplied: balance $0, status enabled, 0 pixels, 0 campaigns.
- PLUTUS: no live tests. No spend: G2 fail (0 pixels), G5 fail ($0 balance, cap 0). Ledger row added.
- HESTIA: leak #5 FIXED. Sales channels Online Store -> Online Store + Shop + TikTok on 6 digital products (IDs 15547379253558, 15547379417398, 15547379515702, 15547379614006, 15547379777846, 15547379876150). Undo: publishableUnpublish Shop gid://shopify/Publication/315830042934 + TikTok gid://shopify/Publication/315830436150. TikTok Shop acceptance of digital goods unverified (AfterShip reads blocked).
- IRIS: AfterShip shows 1 TikTok Shop "Blue Chip Financial" (US); Feed enabled, Affiliates NOT enabled; listing reads fail (no Feed subscription). Also ran the same Shop publish as Hestia (parallel overlap, idempotent, no extra change). Noted: Free Finance Recruiting Training not on TikTok; Finance Bro Tee not on Shop.
- METIS: hero = Finance Student Starter Bundle ($29, parts $38 at live prices). 3 angles in BRIEFS.md (stock pitch in 3 numbers / recruiting pipeline / Fed SHED $400 test, sourced). Test = one variable (headline angle), utm sessions + ATC read 72h after post.
- ARES: not dispatched (gates fail).
Next run: leak #6 (@bluechipfinancial first line); put Free Training on TikTok + Finance Bro Tee on Shop; measure Shop-channel sessions vs Dec 1-9 baseline 80.
Lesson: Hestia and Iris both took leak #5. Next run, give Iris a task that does not touch store channels.

## 2026-12-09 - Store division formed, run #0 (recon + first fixes)
Recon (Shopify, all-time): 25 products (19 active), 0 orders, 0 customers, $0 sales. Sessions: Oct 6, Nov 61, Dec 1-9 80; conversion 0%. Storefront live (no password). Active discount: WELCOME10 + one automatic buy-X-get-Y.
Fixes applied (old -> new, undo = set old value back):
- requiresShipping true -> false on 6 digital products (they were asking buyers for a shipping address on a PDF/Excel file): 30-Day Money Setup Playbook, Paycheck Planner, Debt Payoff Engine, Emergency Fund Blueprint, Small Business Money Toolkit, Budget Workshop Workbook.
- compareAtPrice removed on 4 products created Dec 1 that never sold at the "was" price (fake-discount risk): Stock Pitch Pro 19.00 -> none, Finance Internship Kit 18.00 -> none, Beginner Investing Playbook 9.00 -> none, Budget + Net Worth System 15.00 -> none.
- Kept Starter Bundle compare-at 38.00: it equals the current prices of the items inside sold on their own (12+12+5+9+0).
Open leaks for next runs: see `RECON-2026-12-09.md`.

# God Squad STORE DIVISION log (newest on top). The division's only report.

## BLOCKERS (need a human login; squad cannot clear these)
- TikTok ad account "BKSupplied": balance $0 and 0 pixels. Paid stays at $0 until it is funded and a pixel is connected to the Shopify store (TikTok channel app > Data sharing). Found Dec 9.
- AfterShip Feed: no active subscription, so TikTok Shop performance reads fail. Found Dec 9.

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

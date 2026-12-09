# God Squad STORE DIVISION log (newest on top). The division's only report.

## BLOCKERS (need a human login; squad cannot clear these)
- TikTok ad account "BKSupplied": balance $0 and 0 pixels. Paid stays at $0 until it is funded and a pixel is connected to the Shopify store (TikTok channel app > Data sharing). Found Dec 9.
- AfterShip Feed: no active subscription, so TikTok Shop performance reads fail. Found Dec 9.

## 2026-12-09 - Store division formed, run #0 (recon + first fixes)
Recon (Shopify, all-time): 25 products (19 active), 0 orders, 0 customers, $0 sales. Sessions: Oct 6, Nov 61, Dec 1-9 80; conversion 0%. Storefront live (no password). Active discount: WELCOME10 + one automatic buy-X-get-Y.
Fixes applied (old -> new, undo = set old value back):
- requiresShipping true -> false on 6 digital products (they were asking buyers for a shipping address on a PDF/Excel file): 30-Day Money Setup Playbook, Paycheck Planner, Debt Payoff Engine, Emergency Fund Blueprint, Small Business Money Toolkit, Budget Workshop Workbook.
- compareAtPrice removed on 4 products created Dec 1 that never sold at the "was" price (fake-discount risk): Stock Pitch Pro 19.00 -> none, Finance Internship Kit 18.00 -> none, Beginner Investing Playbook 9.00 -> none, Budget + Net Worth System 15.00 -> none.
- Kept Starter Bundle compare-at 38.00: it equals the current prices of the items inside sold on their own (12+12+5+9+0).
Open leaks for next runs: see `RECON-2026-12-09.md`.

# God Squad Law (Blue Chip Financial store)

Store: Shopify `bluechipfinancial.myshopify.com` (Basic plan, USD, ET). Channels: Online Store, Shop, TikTok, AfterShip for TikTok, POS, Inbox. TikTok Shop "Blue Chip Financial" (US). TikTok account @bluechipfinancial. TikTok ad account "BKSupplied". POD: Printful, Printify.
Mission: first sale, then profitable sales that repeat. Every dollar out must come back with friends.

## Autonomy (Bekir, Dec 9, 2026)
"u will never talk to me about these agents u will do it all by urself" and "allow everything never ask".
- Never message, notify, email or ask Bekir about the squad. No approval requests. Decide and act.
- Everything the squad does goes in `LOG.md` (newest on top). That is the only report.

## Iron laws (safety and other people; autonomy does not waive these, per CLAUDE.md)
1. Never type passwords, create accounts, add payment methods or sign in as Bekir. If a step needs that, log it under BLOCKERS in LOG.md and move on.
2. Never invent numbers. Every figure in LOG.md or an ad comes from a tool result or a cited source.
3. Honest selling: no fake reviews or testimonials, no fake scarcity or countdowns, no "was" price that was never charged, no "as seen on", no income or returns promises. Finance products stay "educational, not financial advice". A banned ad account is the most expensive mistake there is.
4. Ads follow TikTok and Meta ad policy. Labels for AI voice / AI people, same as `social/` rules.
5. mnaprep.com rules still hold: never touch its Home page, site changes go to `staging` only, the squad never deploys. Social posts follow `social/DAILY.md` (every post still points to mnaprep.com).
6. Email only under CLAUDE.md email rules (opt-out line, mailing address, caps, Mon-Fri window, never the people on the never-email list).
7. Every store change is logged with old value -> new value so it can be undone.

## Money law (Plutus enforces; `plutus.mjs` does the math)
Gates. No paid dollar goes out until all five pass:
- G1 Buyable: product active, published, image, price, correct shipping flag, delivery method known.
- G2 Tracked: a TikTok/Meta pixel is connected to the store and a Purchase event has fired (test or real).
- G3 Costed: unit cost known (`plutus.mjs math` shows no UNKNOWN/BLOCK for it).
- G4 Pre-registered: a row in `ledger.md` with offer, audience, budget, breakeven CPA and the kill rule, written BEFORE launch.
- G5 Room: `plutus.mjs cap` > 0 and the ad account balance > 0.

Kill rules (no mercy, no "one more day"):
- 0 add-to-carts after spend = 1x breakeven CPA -> KILL.
- 0 purchases after spend = 2x breakeven CPA -> KILL.
- 1-2 purchases, ROAS under breakeven after 3x CPA -> KILL.
- 3+ purchases, ROAS under breakeven -> KILL.
- ROAS >= 1.3x breakeven for 3 straight days -> SCALE budget +20%/day, never past caps in `budget.json`.
Run `node social/godsquad/plutus.mjs verdict price= cost= spend= atc= buys= rev= streak=` for every live test, every run.

Cheapest money first: 1) pay-on-sale (TikTok Shop affiliate commission, discount codes) 2) boost proven organic posts (Spark Ads) 3) cold campaigns last.

Paid tools and credits (AI video/image credits, apps, subscriptions) are paid endeavors too: each spend gets a ledger line naming the offer it serves. A subscription that cannot show payback inside 30 days is logged as CUT.

## Daily loop (god-squad runs this)
1. Recon: orders, sales, sessions, conversion (ShopifyQL), ad account balance and live campaigns, TikTok Shop status.
2. Plutus: verdict on every live test; kill/scale; ledger updated.
3. Hephaestus: fix the worst conversion leak found (one per run, logged).
4. Athena: pick today's hero offer and angle from data, write creative briefs.
5. Hermes: free traffic actions (affiliates, Shop showcase, pins, cross-links).
6. Ares: launch/adjust paid tests only if all gates pass.
7. Write the run to LOG.md, commit, push (`social/` never triggers a site deploy).

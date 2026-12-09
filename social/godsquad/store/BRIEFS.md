# METIS briefs (store division). Newest dated section on top.

Rules for every brief: real numbers only (each one has a source line), no fake scarcity or countdowns, no "was" prices, no income or returns promises, "Educational, not financial advice" on screen or in caption. Organic posts follow `social/DAILY.md` (caption link to mnaprep.com with utm tags). AI voice / AI people get the AI label.

---

## 2026-12-09 (run #1): organic TikTok, free traffic only

### Data used
- Recon (`RECON-2026-12-09.md`): 0 orders all time, 28 sessions last 7d, 0% conversion, paid blocked (no pixel, $0 ad balance). No add-to-cart data yet, so the pick is by profit room per order.
- `node social/godsquad/store/plutus.mjs math`: Starter Bundle $29, profit/order $27.86, breakeven ROAS 1.04 (most room of any offer). Finance Bro Tee $29.99, profit $16.90.
- Live listing (Shopify Admin API, Dec 9): Starter Bundle = Stock Pitch Pro Model ($12) + Finance Internship Kit ($12) + Beginner Investing Playbook ($5) + Budget + Net Worth System ($9) + Stock Pitch Lite (free) + START HERE guide. Sum of the items sold separately at today's live prices = $38. Bundle = $29, so $9 less than buying the parts. (Both prices are real current prices, so this is not a fake discount. Recheck both before each post; if any part price changes, redo the math.)

### Hero offer
**Finance Student Starter Bundle ($29)**, entered through **Stock Pitch Lite (free)**.
- Why: biggest profit room per order, and it maps 1:1 to the @bluechipfinancial audience (finance students, recruiting, first-job money). With 28 sessions/week and 0 trust signals, cold viewers get the free Lite file first; the Lite file's own description already points to the Pro Model upgrade, and the bundle is the next step.
- Merch side-slot (not today's hero): Finance Bro Tee ("the tee Jake wears in every video", per its listing). Only mention when Jake is on screen.
- Do NOT push the three $20 tees (no unit cost, BLOCK in plutus).

### Test (one lever: headline/angle)
- Hypothesis: the stock-pitch angle (A) gets more store clicks per 1,000 views than the recruiting (B) or money (C) angles, because it hands over a free file.
- Metric: store sessions with utm_campaign per angle (Shopify sessions by referrer/landing page) and add-to-carts on Lite and Bundle, 72 h after each post.
- Result: TBD (logged by POSEIDON in LOG.md; Metis does not edit LOG.md).

### Angle A: "Pitch a stock in 3 numbers" (free Stock Pitch Lite -> bundle)
- Audience: finance students prepping stock pitches for interviews or investment clubs.
- Hooks (pick one, run `radar.py score` >= 70 first):
  1. "Type 3 numbers. Get a bear, base and bull price target."
  2. "Your stock pitch needs a downside case. Here's a free sheet that forces one."
  3. "Every stock pitch interview asks 'what's your bear case?' Build it in one sheet."
- Proof points (source: live product listings, Dec 9):
  - Stock Pitch Lite: type 3 numbers, get bear / base / bull price targets, probability-weighted value, thesis / risks / sell-rule boxes. Price: free.
  - Full version (Stock Pitch Pro, $12, inside the bundle): 5-year DCF with live WACC and terminal value, WACC x terminal-growth sensitivity grid, peer comps, football field chart, 40-question checklist.
- CTA: "Free sheet: link in bio. Full model is in the Starter Bundle."
- Format: 20-30 s screen capture of the Lite sheet filling in (real file, real cells), big on-screen numbers, caption "Sample numbers are made up" (the listing says so). Jake Pixar cold open optional.
- Compliance: sample company/numbers labeled fictional; no "this stock will go up"; "Educational, not financial advice".

### Angle B: "Run recruiting like a pipeline" (Finance Internship Kit -> bundle)
- Audience: sophomores/juniors recruiting for finance internships.
- Hooks:
  1. "Stop tracking 40 firms in your Notes app." (only if shown as a joke setup, no claim about how many firms anyone applies to)
  2. "8 email scripts, 60+ technical questions with answers, one tracker. Here's what's inside."
  3. "The spreadsheet that tells you who to follow up with today."
- Proof points (source: Finance Internship Kit listing, Dec 9): Excel tracker with auto follow-up dates, flags and a funnel dashboard; networking log; 78-topic interview prep checklist; offer comparison; 15-page playbook with resume bullet bank, 8 email scripts, 60+ technical Q&As with answers.
- CTA: "In the $29 Starter Bundle with the stock pitch model and 3 more tools. Link in bio."
- Format: 15-25 s, Jake (Pixar) gets the "quick question" from a VP, cut to the tracker's follow-up flag lighting up. 2 joke beats per DAILY.md.
- Compliance: no offer/interview success promises ("General career guidance for students" per listing). No firm names or logos implied as partners.

### Angle C: "First-job money: the $400 test" (Budget + Net Worth System / Investing Playbook -> bundle)
- Audience: students about to get a first paycheck or internship pay.
- Hooks:
  1. "63% of US adults said they'd cover a surprise $400 bill with cash. Would you?"
  2. "The Fed asked: could you pay a $400 surprise with cash? 63% said yes. Here's how to be in that group."
  3. "First paycheck? Do this before you buy anything."
- Proof points:
  - 63% of adults said they would cover a hypothetical $400 emergency expense exclusively using cash or its equivalent (2024 data; unchanged from 2022 and 2023, down from 68% in 2021). Source: Federal Reserve, Economic Well-Being of U.S. Households in 2024 (published 2025), executive summary: https://www.federalreserve.gov/publications/2025-economic-well-being-of-us-households-in-2024-executive-summary.htm
  - 73% of adults doing okay or living comfortably financially in 2024 (72% in 2023, 78% high in 2021). Same source.
  - Product facts (listings, Dec 9): Budget + Net Worth System has a 1,000-row transaction log, planned vs actual by month, net worth tracker with chart; Beginner Investing Playbook covers order of operations (match, debt, emergency fund, IRA, taxable).
- CTA: "Budget + net worth sheet and the investing playbook are both in the $29 Starter Bundle. Link in bio."
- Format: 20-30 s, hero number "63%" on screen >= 140 px with the source line ("Federal Reserve SHED, 2024 data"), then the dashboard filling in.
- Compliance: say "adults" not "students" (the survey is all US adults); no "get rich", no returns; "Educational, not financial advice".

### Blockers / notes for other gods
- Caption link: DAILY.md says every post points to mnaprep.com; store link lives in bio / TikTok Shop showcase (IRIS to confirm the bundle and Lite are on the TikTok Shop channel; RECON leak #5 says 6 newer digital products are Online-Store-only).
- HESTIA: every listing still opens with "@bluechipfinancial" (leak #6); fix before traffic lands.
- Recheck the $38 vs $29 math the day it is used.

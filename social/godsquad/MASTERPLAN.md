# MASTER PLAN (Bekir, Dec 14, 2026: "make money", "make a master plan")
Every God Squad bot, in every division and in dueback-app, reads this before its own law. Numbers from tools only.

## Every failure -> reevaluate (Bekir, Dec 14)
Any failure (missed daily objective, missed target, kill rule, 0 results from 20+ tries, a bot run that errored, a broken rule, money with no return) runs the protocol in `social/godsquad/REEVALUATIONS.md` the same run: stop, facts, root cause, one change (in code if possible), a 7-day test, update the plan, log it. Same failure twice = rethink the endeavor, not the tactic.

## The year, day by day: `social/godsquad/YEARPLAN.csv` (built by `python3 tools/yearplan.py`)
Every bot reads TODAY's row (America/New_York date) right after this page: its endeavor's column is today's objective, `review` says if today is a weekly/month/quarter review. Targets are goals, not facts; a month-end review rewrites the next month when the numbers say so.
| Phase | Dates | mnaprep target | DueBack target |
|---|---|---|---|
| P1 Prove the email | Dec 14-27 | 1% visit->account | first reply |
| P2 First money | Dec 28-Jan 10 | 5 Pro | 1 trial |
| P3 Recruiting push | Jan 11-31 | 10 Pro | 3 paid shops |
| P4 Peak season | Feb 1-Mar 31 | 25 Pro | 10 paid shops |
| P5 Spring offers | Apr 1-May 14 | 30 Pro (Jun 30) | 25 paid (Jun 30) |
| P6 Summer build | May 15-Jul 31 | fall SEO pages ready | 2nd Ohio city |
| P7 Back to school | Aug 1-Sep 30 | 60 Pro | 50 paid shops |
| P8 Scale | Oct 1-Dec 13 2027 | 100 Pro | 80 paid shops |
Store: DORMANT since Dec 22 (storefront offline, HTTP 402 since Dec 15; store scheduled tasks off). Videos: 2 a day, every one ends on a mnaprep CTA.

## DEC 28 REPLAN (from CLIO's market research; beats the week tables below where they differ)
**What the numbers say.** M&A Prep sign-ups per week since mid-November: 12, 15, 7, 4, 2, 1. Visits since Dec 14: about 150 a week. DueBack: 195 shops reached, 0 replies, $0. Email volume was never the lever; who we write to, and why, is.

**M&A Prep: win this recruiting season (now to Mar 31).**
| When | Buyer | What they need that week | Our move |
|---|---|---|---|
| Dec 28-Jan 31 | Sophomores, Class of 2029 | First rounds in weeks. Goldman opens select businesses Jan 1, Citi closes Feb 1 | Season Pass ($29, never renews) as the lead offer; every page, video and email says "practice for the interview you have in two weeks" |
| Feb | Same | Superdays | Superday readiness test, AI-graded final rounds |
| Late Mar on | Freshmen, Class of 2030 | Insight programs, first technicals | Learn-the-basics path, freshman pages |
- People we write to: creators first, then resource pages that already list outside prep. Program leads are a test, not a proven lane (4 tried, 1 reply, 0 wins): 6 emails Jan 11-22 with the resource ask, no Zoom ask; decide Feb 5. Clubs and career offices stay closed.
- Price is not the problem: $9.99 is the lowest monthly price among the paid rivals checked. Reach and proof are.
- Checkpoint Jan 11 (changed Jan 1, CLIO): 1+ partner has our link up, in a clip or on their link page, and its sign-ups show in `partner_refs`. So far 0 partner links seen live and 0 partner sign-ups, so the lane is untested, not failed. No link up = fix the handover, do not add names. Link up, 500+ views, 0 sign-ups after 7 days = stop creator email and put the hours into search pages and videos.
- A creator's yes is not the finish. Same day: code live, Pro on, dashboard checked, every question answered. Partners' open questions come before new first emails.

**DueBack: stop selling to shops whose app already does it.**
- Booksy, Vagaro, Fresha, Schedulicity, StyleSeat, MoeGo, Mangomint and Squire already send win-back messages. We used to score most of those shops higher.
- Hunt dog groomers who book by phone or text (60% of 610 US groomer sites had no online booking), then barbers on theCut or Setmore, in lane `shop-signal`.
- Second lane, `partner`: teachers and podcasts that already talk about empty chairs and overdue clients. One yes reaches many shops.
- What we may claim: we start with the people already lost, on each client's own rhythm. Never "the only one".
- Checkpoint Jan 18: 40 scored emails out, 3+ replies, 1 trial. Miss = cold email is over for DueBack; partners, search pages and in-person near campus only.

**Web Associates: fix what is broken today, then sell.**
- Old list was home bakers, vintage and gift shops. A one-person Ohio bakery sells about $21,900 a year (Census), so a $499 store was never a fair ask. New list: remodelers, roofers, HVAC, plumbing, landscaping, fence. Ohio firms with staff average $0.9M to $3.2M.
- Reason to write: one fault on their own site we can show (call button dials the wrong number, site down, template address). The email says what is wrong, how to fix it, and offers to do it free (first 20 projects). A fault alone is not enough: 9% of 1,009 professionals said it makes them reply, 26% said something useful does.
- Offer order: website repair ($249, up to five faults), trades lead page ($399), care plan ($79/month) only after a fix. Stop pitching review replies, menus, flyers, newsletters.
- Partners: local trade groups and designers who do not build sites.
- First batch: week of Jan 4 (December is the weakest reply month). Checkpoint Jan 18: 14 fault emails out, 1+ yes. Miss = change the channel to phone and in person, not the offer.

**Briefs with every source:** private repo `dueback-app/tools/godsquad/data/research/`. Leads: ORION, Mon/Wed/Fri. Research: CLIO, Fri.

## Starting line (Dec 14)
| Venture | Paying | Revenue | Cold emails -> real replies |
|---|---|---|---|
| mnaprep.com Pro | 2 monthly | only recurring money | 29 -> 0 |
| DueBack ($49/$99/$199) | 0 shops | $0 | 84 -> 0 |
| Store audits ($49 Fix Pack) | 0 | $0 | 25 -> 0 |
| Blue Chip store | 0 orders | $0 | ads blocked (no pixel, $0 balance) |
| eBay memorabilia (Bekir) | live buyers | real sales | n/a |

## The call: FOCUS. Two bets, everything else feeds them or stops.
1. **BET 1: mnaprep Pro, recruiting season (now to Mar 31).** Real traffic (~1,490 visits / 14 days), product already sells. Leak = ~0.3% of visits make an account.
2. **BET 2: DueBack, first 3 paying shops by Jan 31.** Product built and checkout passes 29/29. Leak = nobody answers.
- **Store audits: STOPPED Dec 14** (0/25 replies, sends from Bekir's Gmail, same buyer as DueBack's would-be customers). Scheduled task paused, not deleted.
- **Blue Chip store: DORMANT (Dec 22).** Storefront has returned HTTP 402 "store unavailable" every day Dec 15-22, so nothing can sell. Daily loop + PLUTUS CHECK scheduled tasks turned off (not deleted). Wakes only when the store is reactivated and returns 200; then re-enable both tasks and resume the normal loop. No paid ads until a sale proves the offer.
- **Videos: serve BET 1.** Every video ends on one mnaprep CTA with a gs- UTM. A video's score = sign-ups it brings, not views. Views floor (HERMES, Dec 22, from real numbers): 4,000/day on posts 24-72 h old; 1M-views goal dropped (best day so far ~3,900).

## BET 1 plan: mnaprep (owner: PROMETHEUS + HELIOS + NIKE)
| Week | Goal | Move |
|---|---|---|
| Dec 14-20 | visit -> account 0.3% -> 1% | HELIOS: the sign-up wall only. One measured fix per night, revert losers. |
| Dec 21-Jan 3 | account -> Pro | Pro page says what Pro unlocks for THIS cycle (real feature names). Upgrade prompt at the moment a free user hits the AI limit (3/day). |
| Jan 4-Mar 31 | peak season | Club codes: one club officer = 20-200 students (NIKE). PEITHO emails pitch the free club code, not the site. |
- Scorecard every Sunday in growth/LOG.md: visits, accounts, Pro members, Pro MRR.
- Kill rule: if visit -> account is still under 0.6% on Jan 3, swap the wall for a soft wall (use 3 tools free, then sign up).

## BET 2 plan: DueBack (owner: ZEUS + HERMES)
| Week | Goal | Move |
|---|---|---|
| Dec 14-20 | first reply | No-link, under-90-word emails, one yes/no question, "I'll set it up for you free for 14 days". |
| Dec 21-Jan 10 | first trial | Every reply gets a same-day human answer and a done-for-you setup (Athena). |
| Jan 11-31 | 3 paying shops | Trial shops get the first approved reminder in week 1; day-10 check-in. |
- Kill rule: 0 replies after 40 more first emails -> switch vertical to groomers + detailers. Still 0 after another 40 -> cold email is dead for DueBack; move the effort to search pages (Apollo) and local shops near Ohio State.
- Texting turns on the day A2P is approved (SMS_LIVE). It's the upsell, not the pitch.

## Money rules that don't change
Max 2 deploys/day (4 AM batch), outreach Mon-Fri 9am-4pm ET, email caps (10 DueBack / 9 mnaprep), CAN-SPAM, no invented numbers, never email the "Never email" list, no paid spend without a Plutus PASS.

## Verdicts
| Date | mnaprep | DueBack | Verdict | What changed |
|---|---|---|---|---|
| 2026-12-20 | 41 accounts (+2 since Dec 14, prev week +4); real visits fell to ~10-40/day (Dec 12's 816 was a bot burst); ~124 visits Dec 14-19 -> 2 accounts (~1.6%, tiny sample); 2 paying Pro (flat). Club emails: 36 sent, 0 replies, 2 bounces. Creator emails (Dec 18, ~10): **1 yes** (Jamari Myers, 3.7K TikTok) | 0 real shops, $0. 14 gate-passed no-link firsts + 15 bumps, 0 replies (test closes Dec 22 at 40). A rogue laptop task blasted ~200 off-rule emails Dec 14-16 (now off). Twilio A2P approved Dec 17, SMS not live | **mnaprep: clubs -> creators.** Same failure twice on clubs (0/36) = stop club cold email; creators answered on the first batch. **DueBack: hold to Dec 22**, then groomers + detailers only if still 0 | jamari50 code staged (`effef833`); OUTREACH run re-enabled as creator-first (replies, then creator partners, clubs paused); nightly 4:03 AM batch deploy task added (staging had 4 commits stuck since Dec 18) |

## Review dates
Dec 20, Jan 3, Jan 31: bots compare against this page and log the verdict in growth/LOG.md and dueback tools/godsquad/data/board.csv.

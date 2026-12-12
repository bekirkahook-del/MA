# ZEUS brief, Sat 2026-12-12 (America/New_York)

## Inputs read
- README VIDEO MIX; LESSONS (HERMES Dec 11: 4/4 squad videos held at 81-85, 0 views; IG is the main stage; Jake doc series holds on IG 1,878 / 1,367).
- Dec 11 reports (V1 83, V2 85). **Every miss below is written into today's scripts/specs:**
  1. 2+ real jokes inside the script itself (critic docks 15 for one joke). Today: 3 per video, each on a cut + reaction close-up + SFX.
  2. ONE set per video. V1 = dorm-night hoodie set (buffering-stare-4am, dozing-phone-glow, closing-laptop-friday, eye-twitch-fake-smile, panic-closeup-phone). V2 = same dorm-night set. No suit/office stills today.
  3. Max 1.5 s per still: long lines get 2 stills.
  4. Use the UI's real verbs (V1: "Pick a mode", "Hit start", "type the answer, press Enter").
  5. Demo = real Playwright screen recording (pick mode, click Start, type answers, right answer flashes), capture fills 55-60% of frame.
  6. No SFX on a voice onset: SFX land on punchline ends only.
  7. Every voiced line = HeyGen talking shot OR a non-facing Jake shot. No facing-camera stills while VO plays.
  8. Payoff lines must not contradict earlier lines; end card ~2 s for rankings, 3 s CTA for the ad (README).
- Metricool Dec 12: TikTok 1:00, 4:00, **6:00 (KUBRICK ep 4)**, 7:15 PM; IG 1:35, 4:35, **6:00 (KUBRICK)**, 7:50 PM; FB **6:00 (KUBRICK)**. KUBRICK now owns 6 PM, and DAILY.md wants 2 h between posts per network.
  - **V1 slot: 11:00 AM** (2 h before TT 1:00, 2 h 35 before IG 1:35).
  - **V2 slot: 9:20 PM** (TT 7:15 +2 h 05, FB 6:00 +3 h 20, IG 7:50 +1 h 30 = the best spacing available inside the 11:00 AM-9:20 PM window; README's 45-min rule passes).

## Budget (account_get_usage 08:5x UTC)
left 90,896; 18.4 days to reset -> allowance (90,896 - 15,000) / 18.4 = **4,115/day: V1 2,881, V2 1,235**.
- V1: voice ~200 + HeyGen hook <=4 s (~454-908) + 0 new stills = ~650-1,110.
- V2: voice ~200 (+~200 if a fix-round re-voice) = <=400.

---
## VIDEO 1 (11:00 AM) - DIRECT AD: 60-second mental math test
Service: https://mnaprep.com/tools/mental-math-test/ (rotated: Dec 10 Superday test, Dec 11 timeline). Page facts: 60-second drill; modes Mixed / Multiply / Percent of / Growth % / Divide; "Start the 60-second test"; type the answer and press Enter; wrong answers show the right one; shortcut "15% = 10% + half of 10%. 15% of 360 = 36 + 18 = 54" (all on the page). Nothing else on screen.
Title (radar **86**): **Jake got asked one math question and his brain quit**
Slug: `gs-mental-math`

### 10 hooks (copygate)
1. My mind went blank on 15% of 360. Never again? **5/5 WINNER** (VO opens "My mind went blank on fifteen percent of three sixty.")
2. 15% of 360 in your head? Never freeze again? (5)
3. I froze on 15% of 360. Can you beat 60 seconds? (4)
4. Can you do 15% of 360 in 3 seconds? I failed. (3)
5. Interview math, no calculator. Can you? (3)
6. 60 seconds, no calculator, how many can you get? (3)
7. My brain buffered on a percent question. (2)
8. Mental math is the real Superday boss. (2)
9. "Quick math" they said. (2)
10. Calculator in my backpack. Brain in airplane mode. (1)

### 10 jokes (keep 3 = *)
1. * "My calculator was in my backpack. My brain was in airplane mode." (scratch, eye-twitch close-up)
2. * "I said, 'around... a lot?'" (rimshot, deadpan close-up)
3. * "Who's faster, you or Jake? ... Don't answer that, Jake." (ooh on loop line)
4. "I tried to Venmo-request the answer."
5. "My face did long division. My mouth did nothing."
6. "I carried the one. Then I lost the one."
7. "Fifteen percent? I don't even tip that fast."
8. "My interviewer had more patience than my calculator app."
9. "I'm great at math. Just not math with people watching."
10. "Sixty seconds felt like a full semester."

### Script (Liam, 1 take; ~31 s, ~76 words)
> My mind went blank on fifteen percent of three sixty. My calculator was in my backpack. My brain was in airplane mode. I said, "around... a lot?" So now I warm up on the sixty-second mental math test on M and A Prep. Pick a mode. Hit start. Type the answer, press Enter. Miss one, and it shows you the right one. The trick? Ten percent, plus half of that. Fifty-four. Who's faster, you or Jake?
Loop: "Who's faster, you or Jake?" -> "My mind went blank on fifteen percent..." End card 3 s: "mnaprep.com - free to start - link in bio".
Truth: every line is on the tool page. Jake is fictional/AI. No promise of results.

### Shot list (dorm-night set only; <=1.5 s per still)
| # | Words | Shot | Source |
|---|---|---|---|
| 1 | "My mind went blank on fifteen percent of three sixty." | HeyGen talking hook <=4 s, panic face frame 1, hoodie/dorm look (source still: `lib/jake/panic-closeup-phone.jpg` cropped to face, or the hoodie face still ATHENA used Dec 11) | HeyGen ~454-908 |
| 2 | "My calculator was in my backpack." | Jake looking down at bag/phone (non-facing) | `lib/jake/dozing-phone-glow.jpg` |
| 3 | "My brain was in airplane mode." | punch + scratch at line END, reaction close-up | `lib/jake/buffering-stare-4am.jpg` |
| 4 | "I said, around... a lot?" | deadpan close-up, rimshot at line END | `lib/jake/eye-twitch-fake-smile.jpg` |
| 5 | "So now I warm up on..." | **screen recording** https://mnaprep.com/tools/mental-math-test/ via `social/studio/sitecap.py` (55-60% frame) | 0 |
| 6 | "Pick a mode. Hit start." | recording: click "Percent of", click "Start the 60-second test", clock starts at 60 | 0 |
| 7 | "Type the answer, press Enter. Miss one..." | recording: type 2 right answers, 1 wrong answer, right answer appears | 0 |
| 8 | "Ten percent, plus half of that. Fifty-four." | our graphic: 36 + 18 = 54 (typed, hero >= 140 px), from the page's shortcut | 0 |
| 9 | "Who's faster, you or Jake?" | Jake closing laptop smug (non-facing), ooh | `lib/jake/closing-laptop-friday.jpg` |
| 10 | last 3 s | CTA card | 0 |
SFX only at line ends (rule 6). Music: pizzicato, ducked.

### Caption
My mind went blank on 15% of 360. 🫠
M&A Prep's 60-second mental math test: pick a mode, hit start, type the answer, press Enter. Miss one and it shows the right one. (Trick: 10% + half = 54.)
How many can you get in 60 seconds? 👇
mnaprep.com/?utm_source=<tiktok|facebook>&utm_campaign=gs-mental-math (IG: mnaprep.com, link in bio)
bluechipfinancial / M&A Prep
AI-generated characters. Educational only, not financial advice.
#investmentbanking #mentalmath #financeinterview #finance #mnaprep
TikTok commercialContentOwnBrand + isAigc true; IG REEL isAiGenerated true; FB REEL.

---
## VIDEO 2 (9:20 PM) - COLLEGE RANKINGS: SEC business schools, 3-way tie
Title (radar 72): **Jake got told 3 SEC schools are tied at 24**
Slug: `gs-sec-tie`
How we ranked (on-screen line): "U.S. News 2027 undergrad business rank, SEC schools. Ties share a rank."
Winner echo: our best post ever was "5 schools tied at #6" (TT 6,845). Same shape.

### Facts (verified by ATHENA Dec 10 against the P&Q U.S. News 2027 table pages 1 + 3; re-check again before render)
| Claim | Source |
|---|---|
| Texas (McCombs) T-6 = SEC's top school | https://poetsandquants.com/2026/09/23/u-s-news-2027-best-undergrad-business-schools-ranking-wharton-reclaims-the-solo-crown/ ; https://www.usnews.com/best-colleges/rankings/business-overall ; repo `social/tbl/2026-11-14/tbl-usnews.json` |
| Georgia (Terry), Florida (Warrington), Texas A&M (Mays) all T-24 | same P&Q table (`social/godsquad/2026-12-10/v2/report.md` facts line) |
| Texas and Texas A&M are SEC members | https://en.wikipedia.org/wiki/Southeastern_Conference |
| Rank = peer reputation survey | https://www.bbadegree.org/articles/u-s-news-undergraduate-business-rankings-2026-10-06/ |
ATHENA: if the table shows a 4th SEC school at T-24, change "three" to the real count (hook + title + VO). No other SEC ranks on screen unless read from the table today with the URL in report.md.

### 10 hooks (copygate)
1. 3 SEC schools tied at #24. Guess which? **5/5 WINNER** (first frame card; VO opens "Three SEC schools are tied at twenty-four.")
2. 3 SEC schools, 1 rank, 0 winners. Guess which? (5)
3. Which 3 SEC schools are tied at #24? Never guess. (5)
4. SEC business schools ranked: 3-way tie at #24? (4)
5. The SEC can't break a tie. Guess who? (3)
6. Same score, same rank, 3 SEC rivals? (3)
7. The SEC's best business school isn't from the South? (2)
8. SEC football has overtime. Rankings don't. (2)
9. Who really runs the SEC in business? (2)
10. SEC RANKED: business school edition. (1)

### 10 jokes (keep 3 = *)
1. * "Same score. Same rank. Same group chat drama." (ooh, eye-twitch close-up)
2. * "SEC football has overtime. Rankings don't." (rimshot)
3. * "And number one in the SEC? Texas. Yes, Texas is in the SEC now. Keep up." (scratch)
4. "Georgia, Florida and A&M sharing a rank is the only thing they'll ever share."
5. "Three schools, one podium, zero chill."
6. "Somewhere a tailgate just got quiet."
7. "Tied at twenty-four. Like three roommates splitting one couch."
8. "A&M fans are already demanding a recount."
9. "The SEC can win a national title but can't break a tie."
10. "Texas left the Big 12 and immediately became the SEC's honor student."

### Script (Liam, 1 take; ~30 s, ~72 words)
> Three SEC schools are tied at twenty-four. Same score. Same rank. Same group chat drama. U.S. News 2027, undergrad business. Georgia, twenty-four. Florida, twenty-four. Texas A&M, twenty-four. SEC football has overtime. Rankings don't. So who's number one in the SEC? Texas. Tied for sixth in the whole country. Yes, Texas is in the SEC now. Keep up. Which SEC school is underrated? Find yours at M and A Prep dot com.
Loop: "Which SEC school is underrated?" -> card "3 SEC schools tied at #24. Guess which?"

### Shot list (dorm-night set; every rank card has a Jake reaction behind it; <=1.5 s per framing)
| # | Words | Shot | Source |
|---|---|---|---|
| 1 | "Three SEC schools are tied at twenty-four." | Jake at phone, shocked (non-facing) + hook card | `lib/jake/panic-closeup-phone.jpg` |
| 2 | "Same score. Same rank." | push | `lib/jake/dozing-phone-glow.jpg` |
| 3 | "Same group chat drama." | punch + ooh at END | `lib/jake/eye-twitch-fake-smile.jpg` |
| 4 | "U.S. News 2027, undergrad business." | title card <=1.5 s over Jake still, method line | `lib/jake/buffering-stare-4am.jpg` |
| 5-7 | Georgia / Florida / Texas A&M | 3 rank cards "T-24" (opaque, school colors, typed names), stacked so all 3 end on screen together | reaction stills rotate |
| 8 | "SEC football has overtime. Rankings don't." | deadpan, rimshot at END | `lib/jake/closing-laptop-friday.jpg` |
| 9 | "Texas. Tied for sixth in the whole country." | center rank card "T-6 Texas" | 0 |
| 10 | "Yes, Texas is in the SEC now. Keep up." | deadpan, scratch at END | `lib/jake/buffering-stare-4am.jpg` |
| 11 | CTA ~2 s | "Which SEC school is underrated? mnaprep.com" (school pages /<school>-investment-banking/) | 0 |

### Caption
3 SEC schools tied at #24. Guess which? 👀
U.S. News 2027 undergrad business: Texas T-6 (the SEC's best), then Georgia, Florida and Texas A&M all tied at #24. Ties share a rank.
Which SEC school is underrated? 👇
Source: U.S. News 2027 via Poets&Quants (Sept 2026)
mnaprep.com/?utm_source=<tiktok|facebook>&utm_campaign=gs-sec-tie (IG: link in bio)
bluechipfinancial / M&A Prep
AI-generated characters. Educational only, not financial advice.
#collegerankings #sec #businessschool #finance #mnaprep

## Repeat check
posted.md: "SEC: only 6 in top 100" (Nov 21, older data and angle) and the held/unposted Dec 10 conference list. Today's angle (3-way tie at #24) is new; README lists "SEC v2" as next in the RANKED series. Mental math ad: the Dec 9 PS2 "mind goes blank on mental math" ad was dropped and never posted, so this is not a repeat.

## vstudio plan (ZEUS dry run, estimated word timings; directors record the real vo.mp3 + words.json)
- V1: plan OK, ~27.8 s, 9 shots (anchor fix: graphic starts at "trick?"). Directors: shot 2 (buffering, ~2.9 s) and shot 3 (~2 s) run past 1.5 s, so split each into 2 dorm-set stills (rule 3). The graphic stretch (36 + 18 = 54) needs the numbers to animate in on the words.
- V2: plan OK, ~29.1 s, 11 shots (anchor fix: SEC#2 = "SEC football"). Directors: shots 0, 3, 7, 8, 9 and 10 run past 1.5 s, so split them (stills or a push -> punch change). Rank cards stack so all three T-24s are on screen together by "Texas A&M".
- Credits planned: V1 ~650-1,110 (<= 2,881), V2 ~200-400 (<= 1,235).

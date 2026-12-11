# ZEUS brief, Fri 2026-12-11 (America/New_York)

## Inputs read
- README VIDEO MIX (V1 = direct ad, V2 = college rankings), LESSONS.md (HERMES Dec 10: IG reel is the main stage; Jake Pixar reels own IG: nyc-deal-week 1,709 views / 13.8 s, Big East RANKED 1,239; TikTok gives ~1/10 of IG), yesterday's reports: V1 held at critic 81, V2 held at 85.
- **Yesterday's critic misses are written into today's specs:** (a) Jake never faces camera with a still mouth while VO plays: narrator shots use turned-away/eyes-on-screen stills, only the HeyGen/`talk` hook faces camera; (b) the hook card matches the first spoken words; (c) one highlight word per caption; (d) give punchlines air (pause before the reveal word); (e) opaque cards, no see-through panels; (f) no title card longer than 1.5 s; (g) every joke lands on a cut to a reaction close-up + SFX; (h) the bottom 37% under a framed site capture gets chips or a Jake reaction; (i) say "every major conference"-style accurate wording; (j) one Jake model (office Jake stills from Dec 10) across the whole video.
- Metricool getScheduledPosts Dec 11-12: TikTok carousels 1:00, 4:00, 7:15 PM; IG posts 1:35, 4:35, 7:50 PM. **12:00 PM and 6:00 PM are both clear (>=45 min on every network).**

## Budget (account_get_usage 08:5x UTC)
left 93,302 (242,266 - 148,964); 19.4 days to reset -> allowance (93,302 - 15,000) / 19.4 = **4,028/day: V1 2,819, V2 1,208**.
- V1: voice ~450 + HeyGen hook <=4 s (~454-910) + 0-1 new still (229-458) = ~1,350-1,800. No money shot.
- V2: voice ~300, all stills reused = ~300.

---
## VIDEO 1 (12:00 PM) - DIRECT AD: Recruiting timeline calculator
Service (SERVICES.md, rotated from yesterday's Superday test): https://mnaprep.com/tools/recruiting-timeline-calculator/ . Page facts used: enter graduation year + target (IB, PE, S&T, AM/ER, consulting) -> month-by-month plan + countdown to your main application window. Page itself says firms set their own dates. **No other claim on screen.** (The page's "1.5-2 years ahead" line stays off-screen: it is our page's estimate, not a sourced stat.)
Title (radar 72): **Jake got told IB recruiting already started**
Slug: `gs-recruiting-timeline`

### 10 hooks (copygate)
1. Did I miss IB recruiting at 19? Never again? **5/5 WINNER** (VO opens with "Did I miss IB recruiting at nineteen?")
2. Missed IB recruiting at 19? Never again. Which year? (5)
3. Year 2 and I missed IB recruiting? Never again? (5)
4. My IB recruiting started 2 years early? Never knew. (5, cut: "2 years" is not sourced)
5. Recruiting starts 18 months early? Which year are you? (4, cut: unsourced)
6. Did I miss IB recruiting at 19? Guess when it starts. (4)
7. Banking recruiting starts in sophomore year? Never knew. (4)
8. 2 years early? Which year do you start IB recruiting? (4, cut)
9. Sophomore and never heard of IB recruiting? Which year? (4)
10. I'm a sophomore. Did I already miss banking recruiting? (3)

### 10 jokes (keep 3 = *)
1. * Jake: "Recruiting for summer 2028? It's 2026. I don't even know what I'm eating tonight." (cut to energy-drink-dinner + rimshot)
2. * "My friend already has a coffee chat. With a VP. He's nineteen." (record scratch, Jake eye-twitch close-up)
3. * "I thought 'superday' was a sale at Target." (ooh)
4. "Networking? I have 3 LinkedIn connections. One is my mom."
5. "I asked when recruiting starts. They said 'yesterday'."
6. "My calendar has two dates: finals and panic."
7. "Recruiting season is like a group project. Everyone started without you."
8. "I set an alarm for recruiting. It went off last year."
9. "Sophomore summer internship? I thought it was sophomore summer vacation."
10. "I'm early for everything except my whole career."
(1 is safe: "summer 2028" is the example a 2029 grad types in, no claim about real dates.)

### Script (Liam TX3LPaxmHKxFdv7VOQHJ, eleven_multilingual_v2, 1 take; ~30 s, ~74 words)
> Did I miss IB recruiting at nineteen? My friend already has a coffee chat. With a VP. He's nineteen. ... I thought "superday" was a sale at Target. So I opened the recruiting timeline calculator on M and A Prep. Type your graduation year. Pick investment banking. It gives you a month-by-month plan... and a countdown to your main application window. Now I know my dates. Do you know yours?
Loop: "Do you know yours?" -> "Did I miss IB recruiting at nineteen?" End card 3 s: "mnaprep.com - free to start - link in bio".
Truth: describes only what the page does. Jake is fictional, AI-generated. No dates, no promises.

### Shot list (reuse first; office-Jake model only)
| # | Words | Shot | Source |
|---|---|---|---|
| 1 | "Did I miss IB recruiting at nineteen?" | HeyGen talking hook <=4 s, sweaty panic face from the first frame (source `lib/jake/interview-suit-facecam.jpg`) | HeyGen ~454-910 |
| 2 | "My friend already has a coffee chat. With a VP." | still push, Jake looking at phone (not at camera) | `lib/jake/panic-closeup-phone.jpg` |
| 3 | "He's nineteen." | punch + record scratch, reaction close-up | `lib/jake/office-fake-smile-twitch.jpg` |
| 4 | "superday was a sale at Target" | still pan, Jake turned toward laptop, ooh SFX on "Target" | `lib/jake/office-blank-stare-sweat.jpg` |
| 5 | "So I opened the recruiting timeline calculator..." | **real capture** `python3 social/studio/sitecap.py` of https://mnaprep.com/tools/recruiting-timeline-calculator/ (`--framed`); bottom area: Jake reaction cutout | 0 |
| 6 | "Type your graduation year. Pick investment banking." | capture: typing grad year + selecting IB (Playwright fills the form) | 0 |
| 7 | "month-by-month plan... countdown" | capture: the result timeline + countdown; opaque chips "MONTH BY MONTH" / "COUNTDOWN" in the empty bottom band | 0 |
| 8 | "Now I know my dates. Do you know yours?" | still push, Jake at laptop in the evening (eyes on screen) | `lib/jake/practice-laptop-evening.jpg` |
| 9 | last 3 s | CTA card, full 3 s | 0 |
No new still needed (0 nano-banana). If APOLLO wants one: "Pixar-style 3D Jake (ref jake-ref.png, office model: navy suit, same face as interview-suit-facecam.jpg), in a bright campus library, staring at a phone with a shocked open mouth, friend's blurred back in foreground, subject fills 50%, 9:16, no text, no logos."
SFX: scratch after "nineteen." (2nd), ooh after "Target", enter on site capture, whoosh every cut, rimshot after "Do you know yours?" skipped (loop instead). Music: `lib/sfx/music-sitcom-pizzicato-110bpm.mp3` ducked.

### Caption
Did I miss IB recruiting at 19? 😳
M&A Prep's recruiting timeline calculator: type your grad year, pick IB (or PE, S&T, consulting) and get a month-by-month plan + a countdown to your main application window.
What year are you? 👇
mnaprep.com/?utm_source=<tiktok|facebook>&utm_campaign=gs-recruiting-timeline (IG: mnaprep.com, link in bio)
bluechipfinancial / M&A Prep
AI-generated characters. Educational only, not financial advice.
#investmentbanking #recruiting #finance #college #mnaprep
TikTok commercialContentOwnBrand true + isAigc true; IG REEL isAiGenerated true; FB REEL.

---
## VIDEO 2 (6:00 PM) - COLLEGE RANKINGS: U.S. News 2027's biggest movers
Title (radar 72): **Jake said his school dropped 20 spots. Then he checked**
Slug: `gs-biggest-movers`
How we ranked (on-screen line): "Biggest one-year moves, U.S. News 2027 undergrad business (school + P&Q reports)."

### Facts (only these on screen; ATHENA re-checks each against the URL before render, cut any mismatch)
| Claim | Source |
|---|---|
| UTSA rose 45 places, "the largest position increase of any of the ranked undergraduate business programs" (UTSA's own count) | https://business.utsa.edu/news/2026/09/us-news-rankings.html |
| Rutgers Business School-New Brunswick rose 38 places (P&Q: "by far the biggest jump") | https://poetsandquantsforundergrads.com/admissions/u-s-news-2027-best-business-schools-ranking-wharton-reclaims-the-solo-crown/ |
| RIT Saunders +19, No. 77 -> No. 58 | https://www.rit.edu/news/saunders-college-business-surges-58-latest-us-news-ranking |
| St. John's fell 20 spots to No. 129 | P&Q U.S. News 2027 table (same P&Q article, verified for the Dec 8 Big East video) |
| Arizona State fell from No. 24 to No. 31 | same P&Q table (verified for the Nov 26 Big 12 video) |
| U.S. News undergrad business rank = peer reputation survey | https://www.bbadegree.org/articles/u-s-news-undergraduate-business-rankings-2026-10-06/ ; https://poetsandquants.com/2026/09/23/u-s-news-2027-best-undergrad-business-schools-ranking-wharton-reclaims-the-solo-crown/ |
On-screen footnote: "UTSA +45 = school's count; P&Q names Rutgers +38 the biggest jump". New ranks for UTSA and Rutgers: ATHENA adds them only if the source page states them; otherwise show only the +number.

### 10 hooks (copygate)
1. +45 vs -20: which business school moved most? **5/5 WINNER** (hook card; VO opens "Jake said his school dropped twenty spots.")
2. Up 45, down 20: guess which business schools? (5)
3. One business school jumped 45 spots in a year. Guess which? (4)
4. Which school fell 20 spots in U.S. News 2027? (4)
5. Your business school moved in U.S. News 2027. Which way? (3)
6. The ranking where a school jumps 45 spots? (3)
7. 2027's biggest business school glow-up? (3)
8. Biggest losers in the 2027 business school ranking? (3)
9. Rankings changed. Did your school survive? (2)
10. Business school stock market: who's up, who's down? (2)
Rule (b): the first-frame card matches the first VO words ("Jake's school dropped 20 spots?"). The winning hook goes on the title card (beat 3) and the caption's first line.

### 10 jokes (keep 3 = *)
1. * "Jake said his school dropped twenty spots. Then he checked. Wrong school." (scratch + deadpan close-up)
2. * "Plus forty-five. That's not a ranking, that's a glow-up." (ooh)
3. * "Arizona State, down seven. Still number one at tailgates." (rimshot) -- keep only if it reads as friendly; tailgate line is opinion, no number.
4. "Rankings move faster than my GPA."
5. "St. John's fell twenty. Jake fell off his chair."
6. "Rutgers plus thirty-eight. New Jersey is undefeated." (cut: mean to rivals)
7. "RIT jumped nineteen. Engineers finally did a group project."
8. "It's all a reputation survey. So, basically, a group chat."
9. "Jake's school stayed the same. Which is honestly worse."
10. "Up 45 spots? I can't even move up a waitlist."

### Script (Liam, 1 take, ~32 s, ~78 words)
> Jake said his school dropped twenty spots. Then he checked. ... Wrong school. Biggest movers, U.S. News 2027. UTSA, up forty-five. That's not a ranking, that's a glow-up. Rutgers New Brunswick, up thirty-eight. RIT, up nineteen, to fifty-eight. And the drops? Arizona State, twenty-four to thirty-one. St. John's, down twenty. That's the one. Is yours up or down? M and A Prep dot com.
Loop: "Is yours up or down?" -> "Jake said his school dropped twenty spots."

### Shot list
| # | Words | Shot | Source |
|---|---|---|---|
| 1 | "Jake said his school dropped twenty spots." | Jake shocked at phone (eyes on phone) + card "Jake's school dropped 20 spots?" | `lib/jake/office-blank-stare-sweat.jpg` |
| 2 | "Then he checked. ... Wrong school." | push, then punch + scratch on "Wrong" | `lib/jake/panic-closeup-phone.jpg` -> `lib/jake/floor-deadpan-topdown.jpg` |
| 3 | "Biggest movers, U.S. News 2027." | title card max 1.5 s: "BIGGEST MOVERS / U.S. NEWS 2027 / UP 45 vs DOWN 20" + method line | 0 |
| 4 | UTSA +45 | rank card green, opaque panel, "+45" hero >=140 px | 0 |
| 5 | "glow-up" | reaction close-up + ooh | `lib/jake/hopeful-phone-sunrise.jpg` |
| 6 | Rutgers +38 | rank card green | 0 |
| 7 | RIT +19 to #58 | rank card green | 0 |
| 8 | "And the drops?" | reaction | `lib/jake/eye-twitch-fake-smile.jpg` |
| 9 | ASU #24 -> #31 | rank card red | 0 |
| 10 | St. John's -20 | rank card red + "That's the one." Jake deadpan | `lib/jake/buffering-stare-4am.jpg` |
| 11 | CTA (<=2 s) | "Is your school up or down? mnaprep.com" | 0 |
School names typed in our own graphics, school colors only, no logos. Every rank card has a Jake reaction still behind it (no static color field > 1.5 s).

### Caption
+45 vs -20: which business school moved most? 👀
Biggest one-year moves in U.S. News 2027 undergrad business: UTSA +45 (school's count), Rutgers-New Brunswick +38, RIT +19 to #58. Drops: Arizona State #24 -> #31, St. John's -20.
Is your school up or down? 👇
Sources: UTSA, RIT, Poets&Quants (Sept 2026)
mnaprep.com/?utm_source=<tiktok|facebook>&utm_campaign=gs-biggest-movers (IG: link in bio)
bluechipfinancial / M&A Prep
AI-generated characters. Educational only, not financial advice.
#collegerankings #businessschool #usnews #finance #mnaprep

## Repeat check
posted.md + last 14 days of briefs: no "biggest movers" list, no recruiting-timeline ad. St. John's/ASU numbers appeared inside conference lists (Dec 8, Nov 26) but the topic here is movers. OK.

## vstudio plan (ZEUS dry run, estimated word timings; directors make the real vo.mp3 + words.json)
- V1: plan OK, ~29.4 s, 8 shots (anchor fix: "I#2" = "I thought"). Needs HeyGen hook clip + 3 site captures in `v1/cap/`.
- V2: plan OK, ~31 s, 12 shots, Jake reaction still behind every rank card. Title card estimates at 2.7 s: if the real voice keeps it over 1.5 s, start the UTSA card at "U.S." and put the title text in the hook band instead. CTA stretch ~4.9 s includes "Is yours up or down?"; CTA card itself <= 2 s.
- Credits planned: V1 ~1,360-1,800 (<= 2,819), V2 ~300 (<= 1,208).

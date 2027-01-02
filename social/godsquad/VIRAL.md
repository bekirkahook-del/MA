# VIRAL: what we post, decided by our own numbers

**Bekir, Dec 27, 2026:** "You need to be always looking at what's viral, what makes us viral, what we can do to be more viral, and do that based off of the performance of other videos that you've made. And you make all the decisions."
**This file BEATS every older format, mix, slot, hook and post-count line** in README.md, DAILY.md, LESSONS.md, CLAUDE.md and the task prompts. Truth rules, the AI label, the 15,000 credit floor and the 80-point judge bar still stand.
**Slots are shared:** BlueChip also posts on @bluechipfinancial. Who owns which slot and account: `social/godsquad/SHARED.md`.

## WHICH NETWORK (Bekir, Dec 31, 2026; BEATS every "TikTok + IG + FB" line here, in README.md, DAILY.md and the task prompts)
- **Instagram (@mnaprep) = only posts that tie to M&A Prep:** interviews, finance careers, pay, schools, recruiting, deals, Excel for finance. Tag M&A Prep. Bekir: "these top 5 stock chart terms to know don't need to be added to Instagram because that's just M&A prep. But the 5 Excel shortcuts can, because then you can tag M&A prep."
- **General finance or trading posts** (chart terms, market news, money tips) = TikTok + Facebook, never Instagram. Not sure? Leave it off Instagram.
- **Facebook = everything.** Bekir: "just literally post everything."
- **In the spec:** write `"mna_prep": false` on every general post, list or video. `vstudio schedule` then makes no Instagram call, and `copygate.py` fails an Instagram copy. For lists, `copygate.py --list` prints the networks: use only those as `providers`.

## STANDING ORDER (Bekir, Dec 28, 2026: "Do one of these a day from now on" + "Similar ideas")
- **Never a day without a LIST photo post.** At least 1 a day, every day, on TikTok + IG + FB, in the same look as the 57-school top-50 list: our own New York cover (`social/gen/city/nyc.jpg`) with the green ALL CAPS label, then one dense ranked table with logos, 8+ rows. Same kind of idea: school or career rankings people search their own name in (conferences, states, tuition, SAT, pay ladders, firm rankings). Sound on (`autoAddMusic: true`).
- The ORDERS block below can raise this (it is 2 a day now) but never drop it under 1. If APOLLO misses, ATHENA posts one; if both miss, any bot that sees an empty day posts the next ready list from `social/list/`.

## THE COVER (Bekir, Dec 28, 2026: "same backdrop for every single video", "insanely cool, but realistic, like a real city like New York", "Don't make it a real pic", "Made by u")
- One backdrop for everything: `social/gen/city/nyc.jpg`. A 3D New York we built in code (Blender, `city/nyc.py`, then `city/grade.py`). Not a photo, no AI credits. Every maker in `social/gen/` already points at it. Never go back to `jpm.png`, never swap in a stock photo.
- **HOOK SLIDE FIRST, ALWAYS (Bekir, Dec 29, 2026: "keep that first slide the hook slide, as we have done for all of our carousels from now on ... for carousels that rank things like this").** Slide 1 of every ranking carousel is this cover with the green ALL CAPS title. A great chart or map is slide 2, never slide 1. `tests/hookslide.test.mjs` fails without it.
- Title sits in the open sky above the Empire State Building, `listpost.js` does it.
- **Videos open on it too** (Bekir, Dec 28: "put the new cover on the queued videos too"): `node social/gen/citycover.js video in.mp4 out.mp4 "TITLE"` draws the city and the title over the first 1.4 s. Same length, sound untouched. Schedule with `videoCoverMilliseconds: 500` so it is the thumbnail. Skip it when the video already opens on the city (`rankvid.js`).
- **Ads with one image:** `node social/gen/citycover.js ad ads.json OUTDIR` (example: `social/2026-12-29/city/ads.json`). The purple drawn skyline is retired.
- The Empire State crown is plain white light. Bekir, Dec 28: "Fix the weird green top". No colored crowns.
- What is in it (v3): camera at 235 m over Fifth Avenue looking south, Empire State in the middle, Chrysler left, glass spire tower right, One World Trade far back, sun on the horizon, red and white light trails, blue light on the walls against the gold sky. Bekir called v1 "ass": it looked like boxes seen from above. What fixed it: a lower camera (towers cut the sky), blue against gold, one strong line of light.
- Redraw: `python nyc.py full.exr 1440 64` (~4 min, needs `pip install bpy numpy scipy pillow OpenEXR`), then `python grade.py full.exr nyc.jpg`. Test look first: `python nyc.py t.exr 720 20` (20 s).

## THE COUNTDOWN (Bekir, Dec 28, 2026: "1 by 1, 25 to 1, post for each school")
- One school a night, 10:35 PM TikTok, 10:45 PM IG + FB: #25 on Jan 2 to #1 on Jan 26. Already queued, files in `social/list/top25/`. This slot is taken: other lists use 4:55 and 7:05 PM.
- Jan 27 = the full top 25 list. Jan 28 = all 25 octagons in one deck. They wait so nobody sees #1 early. Never post the whole top 25 before Jan 27.
- If one school does 3x normal: next day, 4:55 PM, a part 2 on that school.

## ORDERS (HERMES rewrites this block every night from the scoreboard; every other bot obeys it)
<!-- ORDERS:START -->
_Set 2026-12-31 by HERMES from the scoreboard (pulled 2027-01-01 03Z). Next: HERMES, Jan 1._
1. **Lists passed the 8-post check:** 8 on TikTok in 30 days, median 4,088 (28x a typical post, bar was 300). Keep 2 a day plus the 10:35 PM countdown. Nothing to change in the "one thing at a time" ladder.
2. **Make more of the winners:** U.S. News school lists with 15+ rows (top 50 53,887, Big Ten 17,279, SEC 6,340, ACC 1,244 at 1 day) and the state pay map (3,339 at 1 day, 48 rows). **Part 2 within 24 h:** finance map did 23x -> the accounting map is already on Jan 1 4:55 PM; next part 2 = "Every Big East business school".
3. **Fewer rows, fewer views:** lists with 5-8 rows lost (prep sites 26, Harvard 1,210). New lists need 15+ rows; career lists only with 15+ rows.
4. **Videos:** school RANKED (IG reels 3.2x, 17 posts) and pay (IG 1.9x, 6) stay, IG only matters; TikTok videos 0.5-0.9x. Jan 1 + Jan 2 noon and 6 PM are empty: fill from the bank (0 voice credits; ElevenLabs ~378/day allowance).
5. **Stop:** ❌/✅ ad carousels (LBO ad 131 TT / 4 IG Dec 30), tool pitches, quiz videos. This week's one test: the 10:35 PM countdown (#25 GW on Jan 2) vs the 4:55 PM school lists.
<!-- ORDERS:END -->

## THE DAY (America/New_York)
| Slot | What | Who |
|---|---|---|
| 12:00 PM (IG + FB 12:10) | School RANKED video. Next unused script in `social/rankings/jan/` (voice already paid) | ZEUS writes the spec, APOLLO builds |
| 2:10 PM | Skyline image ad, only the ones already queued (through Dec 31, Bekir approved them) | done |
| 4:55 PM (IG + FB 5:05) | **LIST photo post** | APOLLO (keeps 3 days queued; ATHENA is the backup) |
| 6:00 PM (IG + FB 6:10) | Money video: pay, career or company ranking. A real market story only when it is news today | ZEUS writes, ATHENA builds |
| 7:05 PM (IG + FB 7:15) | **LIST photo post** | APOLLO (keeps 3 days queued; ATHENA is the backup) |
**Post cap (Bekir, Dec 29, 2026: "MAKE THE CAP 8"):** 8 a day at most on TikTok @bluechipfinancial, BlueChip and MA posts counted together. This table plus ORDERS is the plan; 8 is the ceiling, not a target. There is no daily minimum beyond the list post in the STANDING ORDER. Affiliate posts are allowed on every account and count toward the cap (rules: `social/godsquad/SHARED.md`).

**READY.md BEFORE EVERY SCHEDULE CALL (HERMES, Dec 28; beats the "schedule first" lines in the task prompts).** createScheduledPost can stop on a permission prompt nobody answers and freeze the session for the day (Dec 21, 22, 23, 28: APOLLO and ATHENA both sat on it all of Dec 28, no READY.md left behind). So the moment a post is built, hosted and passed: write `READY.md` next to it (hosted/pinned URLs, full caption, network data, ET time per post), commit + push, THEN call createScheduledPost. Add the post ids to READY.md afterwards. Any later run that sees a READY.md without ids and an empty slot posts it. A slot stays empty rather than being filled with something the scoreboard says nobody watches.

## THE LIST RECIPE (what the 112K, 92K, 48K and 42K posts share)
1. **Two slides.** Slide 1: our own New York skyline, green label, ALL CAPS name of the list, 8 words max. Slide 2: one dense ranked table with logos.
2. **8 or more rows.** People stop to look for their own school or firm. The comments prove it: "where's Villanova", "Alabama? No shot".
3. **Plain caption**, one or two lines, 3-5 hashtags. No link, no pitch, no "comment PREP", no emoji wall. The link goes in the IG/FB first comment only. **School posts (lists, maps, countdown), from Jan 2, 2027:** IG/FB first comment = "Look up your school: mnaprep.com/schools" (the page matches the post; never /play on these). **TikTok line test, Jan 2 to Jan 9:** school posts on EVEN dates end the caption with exactly "Look up your school: mnaprep.com/schools" (spec flag `"siteLine": true`), odd dates stay plain. ARGUS and HERMES: this line is allowed, never hold a post for it. Winner by Jan 10: compare median views and visits to /schools/ from TikTok. If even dates get under half the median of odd dates, drop the line. Why: 111,655 TikTok views (Dec 18 to Jan 1) brought about 0 people to the site, and no caption named it.
4. **Sound on:** `autoAddMusic: true`. `commercialContentOwnBrand: false` (a list sells nothing; the ad label is only for posts that pitch).
5. **Late afternoon or evening.** The winners went out 4:46-7:00 PM and 10:30-10:43 PM ET.
6. **Real numbers only.** The September lists were AI estimates and people asked "where did you get this list from?". Never reuse those numbers. Every number has a published source, linked in the spec and named on the slide. No "elite", no "est.", no guesses. A firm or school with no published number gets a dash or is left out.
7. The question-hook rule for carousels does NOT apply to lists. The list gate does: the cover title needs 5/5 (ALL CAPS, 8 words max, no slow opener, says what is ranked, no pitch) or `mklists.py` and `listpost.js` stop.

**Make one:** `python3 social/gen/mklists.py` shows what is ready. `python3 social/gen/mklists.py <key> <date>` writes the spec, `node social/gen/listpost.js <spec> <folder>` draws it (refuses on a failed gate or cut-off text). Look at slide 2 before posting. New topic = a new builder in `mklists.py`.

## 3D pay map (Bekir, Dec 29, 2026: "I value the graphics sake idc if it's a repeat idea")
- **Graphics come first. A repeat topic is fine if the picture is better.** The map: `social/gen/usmap/` (every state is a block as tall as its number, logos and pay on top). Use it for any number that has one winner per state. Made so far: finance (blue, Dec 30), accounting (money green, Jan 1). The hook slide says THE COLLEGE WHERE ... (Bekir: "Mention college in the title slide"). Give each new one its own color so it never looks like the same post twice. Steps are in the note above `list-finmap` in `social/gen/mklists.py`.
- Lines from small states never cross; if they do, move the chips in `map.side`. Look at the Northeast zoomed in before it ships.

## TOPIC QUEUE (next first; mix schools and careers, never the same kind twice in a day)
Made and waiting: `social/list/2027-01-01/` (public = Jan 1 7:05 PM, SAT = Jan 13 4:55 PM; Jan 1 4:55 PM is TAKEN by the accounting pay map), `social/list/2027-01-02/` (private).
**Taken (Bekir, Dec 29: "career walk throughs ... everything", "make more lists like these"):** every list slot from Jan 2 7:05 PM to Jan 18 7:05 PM is filled, except 4:55 PM on Jan 13 (SAT list), Jan 14 (most finance majors, `social/list/2027-01-14/READY.md`) and Jan 15 to Jan 18 (open for school lists). Career paths and pay lists: `social/list/2027-01-03/READY.md` (18 posts: private credit, asset, wealth, PE, consulting, Big 4, trading, corporate finance, commercial banking, starting pay, hedge funds, five conferences by pay, two majors lists). CEO pay, best paid school in every state and high paying schools that accept over half stay on Jan 2, 3 and 5 (`social/list/2027-01-02/READY.md`); take-home pay, biggest LBOs, superday questions, LBO step by step and superday in 3 days moved to Jan 14 to 18. Next free list slot: Jan 15 4:55 PM.
**Ads become lists.** The ✅/❌ ad format loses (ORDERS 4). When an ad idea is good, make the list version.
0. **PART 2 (jumps the queue):** every Big East business school (`usnews2027.csv`). (#51-100 done, Dec 31 10:35 PM.) The Dec 28 top 50 did 22,241 on TikTok.
1. Best paying entry-level finance jobs (published salary surveys or BLS, named and linked)
2. Biggest private equity firms (assets, from the firms' own latest reports or PEI 300)
3. Biggest hedge funds (assets, one published ranking)
4. Top investment banks by fees this year (one published league table)
5. Consulting career path, ranked by pay (one published survey). The Sept path posts did 28,802 and 8,496
6. (done, runs Jan 2) Bank CEO pay
7. MBA salary by school (each school's own employment report). The Nov 13 one did 1,536
8. Big East, Ivy League, California, Texas, New York business schools (`usnews2027.csv`; add the missing schools to `schools.json` with a real logo)
9. Internships that open next, by deadline (each firm's own careers page, checked that day)
Part 2 of anything that takes off jumps the queue.

## HOW WE DECIDE (code, not taste)
`python3 social/godsquad/viral.py report` scores every post we ever made by format, against the typical post on that network in the last 30 days.
- **1.5x or more, 4+ posts: MAKE MORE.** It gets the next free slots.
- **0.75x or less, 4+ posts: STOP.** No new ones for 14 days, then one test at most.
- **A post at 3x normal and 500+ views:** part 2 within 24 hours (same format, next conference / firm / year).
- **One slot a week is a test** of something PYTHIA saw working outside. Everything else is proven formats.
- **The lists get judged too.** After 8 list posts, if the TikTok median is under 300 views, change ONE thing at a time, 4 posts each, in this order: time of day, cover photo, topic, sound. Write what changed and what happened in LESSONS.md.
- TikTok decides for lists, Instagram reels decide for videos. Facebook is too small to decide anything.
- Views are the score. Saves and comments break ties.

## DROPPED, never bring back
- **Jake analyst series and any Jake story** (Bekir, Dec 27). No office, no job, no episodes, no skits, no ad where he "lives the pain". No number brings it back. Jake may only stand next to a ranking and present it.
- Quiz and brain-teaser videos, 3-slide study-tip carousels: our numbers killed them.
- PS2 look, Pinterest, Quora, YouTube, vidIQ (Bekir, earlier).
- Bought views or followers, engagement bait that lies, reposting other people's clips.

## SCOREBOARD (written by viral.py, do not edit by hand)
<!-- SCOREBOARD:START -->
_Numbers pulled 2027-01-01T02:54Z. 773 posts since 20260804. Views only, straight from Metricool. "x" = against the typical post on that network._

**Our 10 biggest posts ever: remix these first**

| Views | Network | Date | Format | Caption |
|---|---|---|---|---|
| 112,258 | TikTok | 2026-10-17 | LIST photo post | Check out the top 50 business schools in the United States! #BusinessS |
| 91,729 | TikTok | 2026-09-30 | LIST photo post | Staring at this picture, consulting recruiting just makes me feel exac |
| 53,887 | TikTok | 2026-12-28 | LIST photo post | The top 50 undergrad business schools in the U.S. Did yours make it? # |
| 48,360 | TikTok | 2026-10-03 | LIST photo post | Discover the top Big 10 universities for finance. Which schools stand  |
| 42,464 | TikTok | 2026-10-03 | LIST photo post | When it comes to finance, these are the best schools in the SEC: #TopS |
| 31,748 | TikTok | 2026-09-30 | LIST photo post | Auditing internships are known to be challenging, but these seem to be |
| 28,802 | TikTok | 2026-09-30 | LIST photo post | Who says you can't have it all? Juggling wealth management with coachi |
| 20,214 | TikTok | 2026-09-30 | LIST photo post | These are the hardest asset management internships to land in 2027. #A |
| 17,279 | TikTok | 2026-12-29 | LIST photo post | Every Big Ten business school, ranked. Northwestern and UCLA aren't on |
| 9,410 | TikTok | 2026-11-14 | LIST photo post | New U.S. News list just dropped. Five schools tied at #6 😭 Did your sc |

**TikTok** (typical post: 145 views in the last 30 days, 167 all time)

| Format | Posts 30 d | Median 30 d | x | Best 30 d | All-time median (posts) | Call |
|---|---|---|---|---|---|---|
| LIST photo post | 8 | 4,088 | 28.2x | 53,887 | 4,544 (33) | MAKE MORE |
| money / company carousel | 12 | 195 | 1.3x | 400 | 287 (32) | keep testing |
| study-tip carousel | 65 | 187 | 1.3x | 555 | 191 (81) | keep testing |
| ranking carousel with a pitch | 4 | 176 | 1.2x | 270 | 92 (6) | keep testing |
| market news video | 4 | 163 | 1.1x | 182 | 182 (29) | keep testing |
| school RANKED video | 17 | 137 | 0.9x | 338 | 136 (32) | keep testing |
| quiz (photo) | 5 | 132 | 0.9x | 149 | 282 (32) | keep testing |
| ad / site pitch | 10 | 126 | 0.9x | 262 | 155 (13) | keep testing |
| jake story video | 8 | 100 | 0.7x | 177 | 116 (15) | SCRAPPED by Bekir, never again |
| jake analyst series | 7 | 100 | 0.7x | 254 | 100 (7) | SCRAPPED by Bekir, never again |
| other video | 8 | 94 | 0.6x | 229 | 106 (24) | STOP |
| quiz video | 4 | 84 | 0.6x | 88 | 28 (24) | STOP |
| pay video | 6 | 78 | 0.5x | 177 | 74 (15) | STOP |
| store post (BlueChip, not ours) | 4 | 4 | 0.0x | 60 | 4 (4) | STOP |
| other photo | 0 | - | - | - | 766 (15), best 5,010 | BRING BACK |

**IG reels** (typical post: 413 views in the last 30 days, 181 all time)

| Format | Posts 30 d | Median 30 d | x | Best 30 d | All-time median (posts) | Call |
|---|---|---|---|---|---|---|
| school RANKED video | 17 | 1,301 | 3.2x | 1,934 | 760 (34) | MAKE MORE |
| pay video | 6 | 792 | 1.9x | 1,526 | 146 (15) | MAKE MORE |
| ad / site pitch | 6 | 638 | 1.5x | 1,338 | 638 (6) | MAKE MORE |
| jake analyst series | 9 | 364 | 0.9x | 1,940 | 364 (9) | SCRAPPED by Bekir, never again |
| quiz video | 3 | 357 | 0.9x | 410 | 132 (22) | too few posts to call |
| market news video | 5 | 350 | 0.8x | 1,152 | 235 (29) | keep testing |
| jake story video | 11 | 285 | 0.7x | 1,314 | 332 (19) | SCRAPPED by Bekir, never again |
| other video | 12 | 176 | 0.4x | 1,239 | 156 (24) | STOP |

**IG feed posts** (typical post: 13 views in the last 30 days, 15 all time)

| Format | Posts 30 d | Median 30 d | x | Best 30 d | All-time median (posts) | Call |
|---|---|---|---|---|---|---|
| LIST photo post | 8 | 52 | 4.0x | 247 | 45 (9) | MAKE MORE |
| ranking carousel with a pitch | 4 | 16 | 1.3x | 28 | 18 (11) | keep testing |
| quiz (photo) | 6 | 14 | 1.1x | 33 | 18 (28) | keep testing |
| money / company carousel | 13 | 13 | 1.0x | 35 | 17 (22) | keep testing |
| study-tip carousel | 68 | 13 | 1.0x | 45 | 13 (81) | keep testing |
| ad / site pitch | 4 | 9 | 0.7x | 54 | 11 (5) | STOP |

**FB reels** (typical post: 16 views in the last 30 days, 16 all time)

| Format | Posts 30 d | Median 30 d | x | Best 30 d | All-time median (posts) | Call |
|---|---|---|---|---|---|---|
| jake analyst series | 18 | 70 | 4.3x | 203 | 70 (18) | SCRAPPED by Bekir, never again |
| other video | 9 | 48 | 3.0x | 185 | 48 (9) | MAKE MORE |
| quiz video | 2 | 20 | 1.3x | 41 | 20 (2) | too few posts to call |
| school RANKED video | 34 | 16 | 1.0x | 149 | 16 (34) | keep testing |
| market news video | 2 | 12 | 0.8x | 20 | 12 (2) | too few posts to call |
| ad / site pitch | 10 | 10 | 0.6x | 83 | 10 (10) | STOP |
| jake story video | 10 | 6 | 0.4x | 89 | 6 (10) | SCRAPPED by Bekir, never again |
| pay video | 12 | 2 | 0.1x | 45 | 2 (12) | STOP |

**Took off in the last 3 days (make a part 2 within 24 h)**

- 6,340 views, 44x normal on TikTok: LIST photo post: The best business schools in the SEC, ranked. Vanderbilt isn't on U.S. News' undergrad bus
- 4,836 views, 33x normal on TikTok: LIST photo post: Our top 50 business schools, ranked by what grads earn, SAT, who gets in and who finishes.
- 3,339 views, 23x normal on TikTok: LIST photo post: The best paying finance program in every state, 1 year out (Ohio is our home pick). Only 5
- 1,244 views, 9x normal on TikTok: LIST photo post: The best business schools in the ACC, ranked. Duke and Stanford aren't on U.S. News' under
- 1,210 views, 8x normal on TikTok: LIST photo post: Seven finance programs that take a smaller share of applicants than Harvard. Which one are
<!-- SCOREBOARD:END -->

# VIRAL: what we post, decided by our own numbers

**Bekir, Dec 27, 2026:** "You need to be always looking at what's viral, what makes us viral, what we can do to be more viral, and do that based off of the performance of other videos that you've made. And you make all the decisions."
**This file BEATS every older format, mix, slot, hook and post-count line** in README.md, DAILY.md, LESSONS.md, CLAUDE.md and the task prompts. Truth rules, the AI label, the 15,000 credit floor and the 80-point judge bar still stand.

## STANDING ORDER (Bekir, Dec 28, 2026: "Do one of these a day from now on" + "Similar ideas")
- **Never a day without a LIST photo post.** At least 1 a day, every day, on TikTok + IG + FB, in the same look as the 57-school top-50 list: our own New York cover (`social/gen/city/nyc.jpg`) with the green ALL CAPS label, then one dense ranked table with logos, 8+ rows. Same kind of idea: school or career rankings people search their own name in (conferences, states, tuition, SAT, pay ladders, firm rankings). Sound on (`autoAddMusic: true`).
- The ORDERS block below can raise this (it is 2 a day now) but never drop it under 1. If APOLLO misses, ATHENA posts one; if both miss, any bot that sees an empty day posts the next ready list from `social/list/`.

## THE COVER (Bekir, Dec 28, 2026: "same backdrop for every single video", "insanely cool, but realistic, like a real city like New York", "Don't make it a real pic", "Made by u")
- One backdrop for everything: `social/gen/city/nyc.jpg`. A 3D New York we built in code (Blender, `city/nyc.py`, then `city/grade.py`). Not a photo, no AI credits. Every maker in `social/gen/` already points at it. Never go back to `jpm.png`, never swap in a stock photo.
- Title sits in the open sky above the Empire State Building, `listpost.js` does it.
- The Empire State crown is plain white light. Bekir, Dec 28: "Fix the weird green top". No colored crowns.
- What is in it (v3): camera at 235 m over Fifth Avenue looking south, Empire State in the middle, Chrysler left, glass spire tower right, One World Trade far back, sun on the horizon, red and white light trails, blue light on the walls against the gold sky. Bekir called v1 "ass": it looked like boxes seen from above. What fixed it: a lower camera (towers cut the sky), blue against gold, one strong line of light.
- Redraw: `python nyc.py full.exr 1440 64` (~4 min, needs `pip install bpy numpy scipy pillow OpenEXR`), then `python grade.py full.exr nyc.jpg`. Test look first: `python nyc.py t.exr 720 20` (20 s).

## THE COUNTDOWN (Bekir, Dec 28, 2026: "1 by 1, 25 to 1, post for each school")
- One school a night, 10:35 PM TikTok, 10:45 PM IG + FB: #25 on Jan 2 to #1 on Jan 26. Already queued, files in `social/list/top25/`. This slot is taken: other lists use 4:55 and 7:05 PM.
- Jan 27 = the full top 25 list. Jan 28 = all 25 octagons in one deck. They wait so nobody sees #1 early. Never post the whole top 25 before Jan 27.
- If one school does 3x normal: next day, 4:55 PM, a part 2 on that school.

## ORDERS (HERMES rewrites this block every night from the scoreboard; every other bot obeys it)
<!-- ORDERS:START -->
_Set Dec 27 by hand from the first scoreboard. Next: HERMES, Dec 28._
1. **Make more:** 2-slide LIST photo posts (every post of ours over 8,000 views was one). 2 a day on TikTok, IG, FB.
2. **Make more:** school RANKED videos (IG reels: 4.2x our normal post). Noon video, from `social/rankings/jan/`.
3. **Keep:** pay videos (IG reels: 1.9x normal). 6 PM video.
4. **Stop:** quiz videos (0.6x on TikTok, 0.7x on IG), study-tip carousels, anything about Jake's job.
5. **This week's one test:** the Harvard list (Dec 29). If it beats the school lists, make more career lists.
<!-- ORDERS:END -->

## THE DAY (America/New_York)
| Slot | What | Who |
|---|---|---|
| 12:00 PM (IG + FB 12:10) | School RANKED video. Next unused script in `social/rankings/jan/` (voice already paid) | ZEUS writes the spec, APOLLO builds |
| 2:10 PM | Skyline image ad, only the ones already queued (through Dec 31, Bekir approved them) | done |
| 4:55 PM (IG + FB 5:05) | **LIST photo post** | APOLLO (keeps 3 days queued; ATHENA is the backup) |
| 6:00 PM (IG + FB 6:10) | Money video: pay, career or company ranking. A real market story only when it is news today | ZEUS writes, ATHENA builds |
| 7:05 PM (IG + FB 7:15) | **LIST photo post** | APOLLO (keeps 3 days queued; ATHENA is the backup) |
That is 4-5 posts a day per network, not 6. A slot stays empty rather than being filled with something the scoreboard says nobody watches.

## THE LIST RECIPE (what the 112K, 92K, 48K and 42K posts share)
1. **Two slides.** Slide 1: our own New York skyline, green label, ALL CAPS name of the list, 8 words max. Slide 2: one dense ranked table with logos.
2. **8 or more rows.** People stop to look for their own school or firm. The comments prove it: "where's Villanova", "Alabama? No shot".
3. **Plain caption**, one or two lines, 3-5 hashtags. No link, no pitch, no "comment PREP", no emoji wall. The link goes in the IG/FB first comment only.
4. **Sound on:** `autoAddMusic: true`. `commercialContentOwnBrand: false` (a list sells nothing; the ad label is only for posts that pitch).
5. **Late afternoon or evening.** The winners went out 4:46-7:00 PM and 10:30-10:43 PM ET.
6. **Real numbers only.** The September lists were AI estimates and people asked "where did you get this list from?". Never reuse those numbers. Every number has a published source, linked in the spec and named on the slide. No "elite", no "est.", no guesses. A firm or school with no published number gets a dash or is left out.
7. The question-hook rule for carousels does NOT apply to lists. The list gate does.

**Make one:** `python3 social/gen/mklists.py` shows what is ready. `python3 social/gen/mklists.py <key> <date>` writes the spec, `node social/gen/listpost.js <spec> <folder>` draws it (refuses on a failed gate or cut-off text). Look at slide 2 before posting. New topic = a new builder in `mklists.py`.

## TOPIC QUEUE (next first; mix schools and careers, never the same kind twice in a day)
Made and waiting: `social/list/2027-01-01/` (public, SAT), `social/list/2027-01-02/` (private).
1. Best paying entry-level finance jobs (published salary surveys or BLS, named and linked)
2. Biggest private equity firms (assets, from the firms' own latest reports or PEI 300)
3. Biggest hedge funds (assets, one published ranking)
4. Top investment banks by fees this year (one published league table)
5. Consulting career path, ranked by pay (one published survey). The Sept path posts did 28,802 and 8,496
6. Bank CEO pay (proxy filings). The Nov 5 one did 2,485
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
_Numbers pulled 2026-12-28T03:31Z. 706 posts since 20260804. Views only, straight from Metricool. "x" = against the typical post on that network._

**Our 10 biggest posts ever: remix these first**

| Views | Network | Date | Format | Caption |
|---|---|---|---|---|
| 112,258 | TikTok | 2026-10-17 | LIST photo post | Check out the top 50 business schools in the United States! #BusinessS |
| 91,729 | TikTok | 2026-09-30 | LIST photo post | Staring at this picture, consulting recruiting just makes me feel exac |
| 48,360 | TikTok | 2026-10-03 | LIST photo post | Discover the top Big 10 universities for finance. Which schools stand  |
| 42,464 | TikTok | 2026-10-03 | LIST photo post | When it comes to finance, these are the best schools in the SEC: #TopS |
| 31,748 | TikTok | 2026-09-30 | LIST photo post | Auditing internships are known to be challenging, but these seem to be |
| 28,802 | TikTok | 2026-09-30 | LIST photo post | Who says you can't have it all? Juggling wealth management with coachi |
| 20,214 | TikTok | 2026-09-30 | LIST photo post | These are the hardest asset management internships to land in 2027. #A |
| 9,410 | TikTok | 2026-11-14 | LIST photo post | New U.S. News list just dropped. Five schools tied at #6 😭 Did your sc |
| 9,410 | TikTok | 2026-10-03 | LIST photo post | These are the best of the best when it comes to finance, excelling in  |
| 8,496 | TikTok | 2026-09-28 | LIST photo post | Not everyone has to be an investment banker. The consulting path is an |

**TikTok** (typical post: 152 views in the last 30 days, 173 all time)

| Format | Posts 30 d | Median 30 d | x | Best 30 d | All-time median (posts) | Call |
|---|---|---|---|---|---|---|
| study-tip carousel | 7 | 196 | 1.3x | 301 | 199 (23) | keep testing |
| money / company carousel | 67 | 187 | 1.2x | 555 | 193 (89) | keep testing |
| ranking carousel with a pitch | 4 | 173 | 1.1x | 270 | 96 (5) | keep testing |
| pay video | 6 | 158 | 1.0x | 287 | 70 (14) | keep testing |
| market news video | 36 | 156 | 1.0x | 330 | 161 (55) | keep testing |
| school RANKED video | 15 | 136 | 0.9x | 337 | 135 (29) | keep testing |
| quiz (photo) | 6 | 133 | 0.9x | 401 | 260 (33) | keep testing |
| ad / site pitch | 1 | 101 | 0.7x | 101 | 334 (4) | too few posts to call |
| jake analyst series | 6 | 91 | 0.6x | 253 | 91 (6) | SCRAPPED by Bekir, never again |
| quiz video | 7 | 88 | 0.6x | 269 | 28 (24) | STOP |
| other video | 3 | 69 | 0.5x | 78 | 64 (10) | too few posts to call |
| jake story video | 1 | 54 | 0.4x | 54 | 54 (5) | SCRAPPED by Bekir, never again |
| LIST photo post | 0 | - | - | - | 7,144 (22), best 112,258 | BRING BACK |
| other photo | 0 | - | - | - | 881 (16), best 5,010 | BRING BACK |

**IG reels** (typical post: 357 views in the last 30 days, 164 all time)

| Format | Posts 30 d | Median 30 d | x | Best 30 d | All-time median (posts) | Call |
|---|---|---|---|---|---|---|
| school RANKED video | 15 | 1,483 | 4.2x | 2,456 | 982 (30) | MAKE MORE |
| pay video | 6 | 663 | 1.9x | 1,526 | 134 (14) | MAKE MORE |
| market news video | 38 | 288 | 0.8x | 1,370 | 247 (55) | keep testing |
| jake analyst series | 8 | 282 | 0.8x | 1,940 | 282 (8) | SCRAPPED by Bekir, never again |
| quiz video | 6 | 258 | 0.7x | 429 | 132 (22) | STOP |
| jake story video | 4 | 204 | 0.6x | 467 | 272 (9) | SCRAPPED by Bekir, never again |
| other video | 3 | 182 | 0.5x | 254 | 129 (11) | too few posts to call |
| ad / site pitch | 1 | 133 | 0.4x | 133 | 133 (1) | too few posts to call |

**IG feed posts** (typical post: 13 views in the last 30 days, 14 all time)

| Format | Posts 30 d | Median 30 d | x | Best 30 d | All-time median (posts) | Call |
|---|---|---|---|---|---|---|
| study-tip carousel | 9 | 17 | 1.3x | 45 | 16 (25) | keep testing |
| ranking carousel with a pitch | 4 | 14 | 1.1x | 16 | 15 (7) | keep testing |
| quiz (photo) | 7 | 14 | 1.1x | 37 | 17 (28) | keep testing |
| money / company carousel | 69 | 12 | 0.9x | 66 | 13 (78) | keep testing |

**FB reels** (typical post: 19 views in the last 30 days, 19 all time)

| Format | Posts 30 d | Median 30 d | x | Best 30 d | All-time median (posts) | Call |
|---|---|---|---|---|---|---|
| other video | 6 | 130 | 6.9x | 185 | 130 (6) | MAKE MORE |
| jake analyst series | 16 | 106 | 5.6x | 200 | 106 (16) | SCRAPPED by Bekir, never again |
| jake story video | 2 | 38 | 2.0x | 61 | 38 (2) | SCRAPPED by Bekir, never again |
| quiz video | 2 | 20 | 1.1x | 41 | 20 (2) | too few posts to call |
| school RANKED video | 28 | 16 | 0.9x | 146 | 16 (28) | keep testing |
| pay video | 10 | 6 | 0.3x | 83 | 6 (10) | STOP |
| market news video | 17 | 6 | 0.3x | 89 | 6 (17) | STOP |

**Took off in the last 3 days (make a part 2 within 24 h)**

- 1,503 views, 4x normal on IG reels: school RANKED video: No Midwest school in the top 10 for business? Jake was wrong 👇 U.S. News 2027 undergrad bu
- 1,221 views, 3x normal on IG reels: school RANKED video: 5 business schools, 1 rank. Guess which? 👇 U.S. News 2027 undergrad business, tied at #6: 
<!-- SCOREBOARD:END -->

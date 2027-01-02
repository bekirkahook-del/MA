# ZEUS brief 2026-12-31 (Thu, New Year's Eve), written Dec 30 03:5x ET as a D-1 buffer (VIRAL ORDERS 3)

Metricool (live): 2:10 non-target image ad · 4:55 IB pay by level LIST · 7:05 most-expensive LIST (10:35 = #51-100 LIST per ORDERS 2, APOLLO). **Noon and 6 PM are empty.**

## V1 (12:00 TT / 12:10 IG + FB): school RANKED, jan `gs-massachusetts` (ORDERS 3) — folder `2026-12-31/v1/`
Skipped `gs-best-value` and `gs-priciest`: the Dec 30 4:55 (cheapest in-state) and Dec 31 7:05 (most expensive) LISTs are the same tuition angle. Voice paid: **take 1** (whisper hears the full site line). 0 voice credits.
Title (radar 72): **Jake said Harvard is #1 in Massachusetts. It's not on the list.** Cover/hook (copygate 5/5): "8 Massachusetts schools ranked. Guess why Harvard is missing?" Slug **gs-massachusetts**.
Voiced script: Massachusetts has eight ranked business schools. Harvard isn't one of them. Brandeis, one oh one. Bentley, eighty-three. U Mass Amherst, fifty-eight. Northeastern, fifty. Babson, thirty-nine. Boston University, thirty-three. Boston College, twenty-four. And number one? M I T. Number two in America. Try Level 1 free: M and A Prep dot com slash play.
Facts: `social/rankings/jan/scripts.py` checks every rank against `social/rankings/data/usnews2027.csv` (U.S. News 2027 via Poets&Quants: https://poetsandquants.com/2026/09/23/u-s-news-2027-best-undergrad-business-schools-ranking-wharton-reclaims-the-solo-crown/). "Not on the list" = absent from this table. End card "free to start".
Shots: smug-typing-again opens (not the Dec 30 opener), jaw-drop on "them.", one rank card per school (T-101 Brandeis ... #1 MIT), cheer-dorm-fistpump on "America.", send-proud end card. SFX: scratch end "them.", ooh end "America.". Tighten max_gap 0.8 keeps it 26 s. Preflight on the real take: **100**.

## V2 (6:00 TT / 6:10 IG + FB): money ranking, finance-major pay 5 years out (ORDERS 3) — folder `2026-12-31/v2/`
Not the 4:55 IB-pay LIST (bankers by level); this is pay by school for one major. Part 2 of the Dec 30 4:55 "best paying finance program in every state" LIST (same data, national top 5, 5 years out).
Title (radar 74): **Jake said every finance degree pays the same. Penn: $228K.** Cover/hook (copygate 5/5): "Finance majors: $90K vs $228K. Guess the top school?" Slug **gs-finance-pay-top5**.
Script (71 words, ~31 s; one Liam take ~300 cr):
> Finance majors, five years after graduating. Which school pays the most? Number five: Georgetown, one seventy-four K. Number four: Notre Dame, one seventy-five. Number three: Wake Forest, one eighty-two. Number two: WashU in St. Louis, two oh seven. And number one: Penn. Two twenty-eight K. The national median for finance majors? About ninety K. Same degree. Where does yours land? Try Level 1, free to start: mnaprep dot com slash play.

10 hooks: 1 **Finance majors: $90K vs $228K. Guess the top school?** (5/5) · 2 Jake said every finance degree pays the same (title) · 3 Same major, 2.5x the pay · 4 Which finance major makes $228K? · 5 Top 5 finance programs by pay · 6 Not Harvard. Guess #2 · 7 WashU beat Notre Dame? · 8 Your finance degree vs Penn's · 9 5 years out: who earns most? · 10 The $90K question.
Jokes kept: "Same degree." (eye-twitch + rimshot). No Jake job/boss lines.
Facts (US Dept. of Education College Scorecard, https://collegescorecard.ed.gov/data/ , October 2026 release; bachelor's in finance, median earnings of graduates 5 years after completing (cohorts 2017 and 2018), 2024 dollars; every US finance program with a published 5-year median, 411 programs; extracted by `tools/scorecard_extract.py` into `guides/_src/scorecard.json` -> `rank.Finance`):
| # | School | Median 5 yrs out |
|---|---|---|
| 1 | University of Pennsylvania | $228,201 |
| 2 | Washington University in St Louis | $206,525 |
| 3 | Wake Forest University | $182,268 |
| 4 | University of Notre Dame | $175,480 |
| 5 | Georgetown University | $174,282 |
| - | National median, finance majors | $89,719 |
Spoken values are rounded to the nearest $1K ("about ninety K"). Never retype these by hand; re-read scorecard.json if anything changes.
Shots: frozen-finger-raised opens (hook card below) · color podium cards #5 -> #1 on their words · jaw-drop on "median" · ~$90K vs $228K bars · eye-twitch on "degree." · cheer + send-proud end card. SFX: ooh end of the 2nd "K." ($228K), rimshot end "degree.". Preflight (dry run): **100**.

Both: caption.txt in each folder (copygate ALL PASS). isAigc true; commercialContentOwnBrand false for V1; IG/FB firstCommentText mnaprep.com/play; one FB copy. Mark gs-massachusetts USED in `social/rankings/jan/README.md` with post ids.

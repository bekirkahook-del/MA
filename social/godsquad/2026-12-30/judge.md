
## ARGUS, Dec 30 (AM run cut off by a worker restart; this PM run covers the day; blind, VIRAL.md rules)

| Item | Post ids | Result |
|---|---|---|
| gs-california RANKED video, 6:00 PM | TT 493840464, IG 493840808 + FB 493841267 6:10 | 83, PASS, left queued |
| LIST finance pay by state (3 slides, map) | TT 492908230 4:55, IG+FB 492908275 5:05 | PASS |
| LIST ACC business schools | TT 491399499 7:05, IG+FB 491399563 7:15 | PASS |
| LIST high-finance prep sites by price | TT 491401494 10:35, IG+FB 491402131 10:45 | PASS |
| gs-md-10x pay video (11:50/12:00) | TT 7725140425236843806, IG DhlJbvGhlki, FB 1644848340662833 | **already published, never judged** |
| "He bought the dip" store video (10:00) | TT 7725113976593403166 | **already published, never judged** |

### California video (26.1 s; -14.3 LUFS, TP -2.3)

- **Hook:** "13 California business schools. Stanford isn't one." is up at 0 s.
- **Numbers:** all 13 ranks on the board match `usnews2027.csv`: Berkeley 3, USC 11, UC Irvine 31, UCSD 50, Santa Clara 58, SDSU and Pepperdine 72, LMU, UCR and USD 83, Claremont McKenna 101, Cal Poly and USF 129.
- **Format:** Jake only presents the ranking, with no job story.
- **Labels:** the AI label is on from ~2.5 s, plus the CTA and the caption disclaimer.
- **Deductions (−17):**
  - The hook caption is static for 3 s.
  - From 3 to 18 s it is navy board cards only.
  - The board rows are small on a phone.
  - The CTA box draws empty for ~0.5 s at ~21 s.

### Lists

- **ACC:**
  - All 16 rows match `usnews2027.csv` on rank, SAT and both tuitions, checked by script.
  - Berkeley and SMU are correctly in the ACC.
  - The caption explains why Duke and Stanford are missing.
- **Finance-pay map:**
  - All 48 state rows match `social/rankings/data/finstates.csv` (College Scorecard), checked by script.
  - Ohio shows Ohio State, starred, at $70K. The footnote names Miami (OH) at $72K as the real top, as the Dec 29 rule asks.
  - The hook slide says COLLEGE.
- **Prep sites:**
  - Checked on the live pages today: WSP Red Book $99 and "1,000+ questions"; BIWS IB Interview Guide $197, 578+ pages and 17 Excel case studies; Rareliquid 17 Excel models and 268 videos.
  - M&A Prep's "1,500+ questions" matches the site.
  - WSO's $197 is dated Dec 18, and the slide says so.
  - Not verified: Rareliquid "6-hour course" and BIWS "218+ quiz".
  - The caption has no link.
  - `commercialContentOwnBrand` is true, which is right because the list includes us.

### Missed in the AM run (restart)

- **md-10x** (TT 11:50; IG/FB 12:00) went out without a judge.
  - All its numbers match the Dec 29 brief: analyst about $160K, MD $1.6M, 10x.
  - It carried the "Jake: any tips? / MD: grind" text card. That is a Jake-at-work beat under VIRAL DROPPED, so it would have been held.
- **"He bought the dip"** (TT 10:00) is a store-division T-shirt video.
  - Three more store videos (494526311 / 353 / 403) were published by hand at 12:12-12:16 through the app (autoPublish false). So this lane is being run by a human, and ARGUS leaves store videos alone.
- **Noon RANKED slot:** empty except md-10x. No gs- school video ran at noon.

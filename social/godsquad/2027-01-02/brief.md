# ZEUS brief 2027-01-02 (Sat), written Jan 1 03:5x ET as a D-1 buffer (VIRAL ORDERS 4: fill noon + 6 PM from the bank, 0 voice credits)

Jan 1 check: noon (gs-tied-83) + 6 PM (gs-illinois) specs in `2027-01-01/` are ready and unchanged; nothing was queued yet at 3:50 AM.
Jan 2 noon and 6 PM are empty (ORDERS 4). The bank has no count-rule-safe slugs left, so both below are **bank takes with the banned first line cut out locally** (ffmpeg on `vo-take1.mp3` -> `vo.mp3`; the untouched takes stay in the folder). No re-voice, **0 voice credits**. The cut line moves to the hook card, worded "in the top 129" (COUNT RULE).

## V1 (12:00 TT / 12:10 IG + FB): school RANKED, jan `gs-texas` (ORDERS 4) — folder `2027-01-02/v1/`
Cut: "Nine Texas schools made the business ranking." (take 1, first 2.70 s). Voice now opens "Guess the best?". 28.6 s (tighten max_gap 3.0).
Title (radar 86): **Jake said Texas A&M is #1 in Texas. UT Austin is #6.** Cover/hook (copygate 5/5): "9 Texas schools ranked. Guess which one is #1?" Hook card: "9 Texas schools in the top 129. / Guess the best?" Slug **gs-texas**.
Cards: T-101 Texas Tech · T-83 Houston/TCU · T-72 Baylor · T-39 SMU/UT Dallas · T-24 Texas A&M · T-20 Rice · T-6 UT Austin (#1 in Texas). Opener jaw-drop-phone-dorm (not used as an opener Jan 1). Preflight on the real audio: **100**.

## V2 (6:00 TT / 6:10 IG + FB): school RANKED, jan `gs-pennsylvania` (ORDERS 4) — folder `2027-01-02/v2/`
Cut: "Pennsylvania has nine ranked business schools, and one of them is number one in America." ("and one" runs together, so the cut is at the silence before "Bucknell", 4.95 s) + 1.5 s lead-in silence for the hook card. Tighten off (`null`) so the lead-in stays. 30.6 s.
Title (radar 72): **Jake said Penn State beats Wharton. Wharton is #1 in America.** Cover/hook (copygate 5/5): "9 PA schools ranked. Guess which one is #1?" Hook card: "9 Pennsylvania schools in the top 129. / One is #1 in America." Slug **gs-pennsylvania**.
Cards: T-129 Bucknell · T-101 Lehigh · T-83 Drexel/Temple · T-58 Villanova · T-39 Pitt · T-24 Penn State · T-6 Carnegie Mellon · #1 Wharton alone. Jaw-drop on "And number one." Opener frozen-finger-raised. Preflight on the real audio: **100**.

Facts (both): ranks checked by `social/rankings/jan/scripts.py` against `social/rankings/data/usnews2027.csv` (U.S. News 2027 undergrad business top 129 via Poets&Quants: https://poetsandquants.com/2026/09/23/u-s-news-2027-best-undergrad-business-schools-ranking-wharton-reclaims-the-solo-crown/). Counts "9 in the top 129" = rows in that table for the state.
Pay slot note: ORDERS 4 keeps voice to the bank and the bank holds only school scripts, so 6 PM is a school video again; a pay video needs a new take (~300 cr) once HERMES lifts the bank-only line.
Captions: v1/caption.txt, v2/caption.txt (copygate ALL PASS). isAigc true; commercialContentOwnBrand false; IG/FB firstCommentText mnaprep.com/play; one FB copy. Mark both slugs USED in the jan README with post ids.

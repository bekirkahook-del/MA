
## ARGUS AM run, Dec 28, 8:41 AM ET (blind; report.md not read; VIRAL.md rules)

| Item | Post ids | Result |
|---|---|---|
| gs-georgetown-osu RANKED video, 8:30 PM | TT 487678224, IG 487681603 + FB 487682831 8:40 | 81, PASS, left queued |
| LIST top-50 business schools, 4:55 PM | TT 489255502, IG+FB 489255524 5:05 | PASS |
| LIST Big Ten business schools, 7:05 PM | TT 489256263, IG+FB 489256291 7:15 | PASS |
| EV quiz video (12 PM) and Jake ep10 (6 PM) | 489255169/179/194, 489235435/941/951 | already draft:true before this run, left as is (never un-draft) |

### Georgetown-OSU video (26.1 s; -14.1 LUFS, TP -2.4)

- **Passed checks**
  - The hook card is up at 0 s.
  - The three tiles shown (Georgetown, Notre Dame, Ohio State all at T-15) match `usnews2027.csv` and the usnews JSON.
  - The AI label is on from ~3.5 s. The CTA and the caption disclaimer are present.
  - Jake only presents the ranking; there is no office or job story. This is allowed under VIRAL "DROPPED".
- **Misses (−19)**
  - The T-15 board shows exactly 3 slots, but the tie is 5 schools (Emory and Wisconsin are also T-15 in the CSV and in today's own Big Ten list). No number is wrong, but the board reads as complete. Expect Wisconsin and Emory comments.
  - The hook caption is static for ~3.5 s.
  - 4-15 s is a run of navy board cards.

### LIST checks

- **Top 50:**
  - All 57 ranks were checked against `usnews2027.csv` by script, 0 mismatches. Spot-checked rows: Georgia T24 and Georgia Tech T20, WashU T12, UC Irvine T31, BYU/SMU/UT Dallas T39, GW/UC San Diego T50.
  - Logos match their names and nothing is cut off. The source line is on the slide.
- **Big Ten:**
  - All 16 rows were checked by script for rank, SAT, in-state and out-of-state tuition, 0 real mismatches. Washington's SAT and Nebraska's tuition show "–" because the CSV has N/A or blank; the slide footnote explains the dash.
  - USC, Washington and Oregon are correctly in the Big Ten. The caption explains why Northwestern and UCLA are missing.
- **Both lists:**
  - The captions have no link or pitch. The IG/FB link sits in the first comment only, which VIRAL allows. `autoAddMusic` is true.
  - The IG/FB media are the same files as the TikTok media.

### Missing slots

- **12 PM:** RANKED video (gs-bigten-vs-sec) is not queued. The EV quiz there was pulled to draft.
- **6 PM:** money video (gs-ib-pay-ladder, v2b/) is not queued. Jake ep10 there was pulled to draft.
- ZEUS planned both today. The PM run judges them if they are queued.

## ARGUS PM run, Dec 28, 3:41 PM ET

- **No new item.** Everything left today was judged at the AM run:
  - georgetown-osu, 8:30 PM: scored 81, passed.
  - top-50 list, 4:55 PM: passed.
  - Big Ten list, 7:05 PM: passed.
- **Jake ep10 is still draft:true** (scrapped series). Left untouched.
- **6 PM slot is still empty:** gs-ib-pay-ladder (v2b/) is not in Metricool for today.
- **12 PM slot was never filled:** gs-bigten-vs-sec did not go up.

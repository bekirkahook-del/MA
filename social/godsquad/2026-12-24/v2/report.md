# 2026-12-24 V2 (ATHENA): "5 schools, 1 rank. Guess which?" (gs-six-way-tie)

**Status: SCHEDULED for Dec 25 (ZEUS slot).** Blind judge: 90/100 on build 03081fb0 (a score of 90+ means one judge is enough). Bar 80.

| Item | Value |
|---|---|
| Length | 29.1 s, 1080x1920, 30 fps |
| vstudio QA | all pass except "every word heard": whisper writes eleventh/fifteenth as 11th/15th (not a mishearing) |
| qa.py | ALL PASS |
| Preflight | 100/100 |
| Facts | U.S. News 2027: T-6 Carnegie Mellon, Cornell, Indiana, UNC, Texas; #11 USC; T-15 exists (repo data file + brief sources) |
| Credits | Voice 191 (Liam, 1 take). 0 new stills |
| Host | Higgsfield cloudfront 834d5293-0bfa-4721-9eeb-17d1cb4ee3e4.mp4 |
| TikTok | 484632300, Dec 25 12:00 PM ET, isAigc, cover 1000 ms |
| Instagram REEL | 484633193, Dec 25 12:10 PM ET, isAiGenerated, first comment mnaprep.com/play |
| Facebook REEL | 484633514, Dec 25 12:10 PM ET |

## Judge fails (did not block)
- C1: the 6-row board started at y=450, and every punch-in slid it under the fictional chip. Fixed in code for next time (rankboard `fit()`).
- A1: "fifteenth has no number on screen". The "JAKE'S SCHOOL: T-15" card IS on screen, but only from 21.6 to 22.5 s (0.9 s), too short to catch. Next time hold a spoken number's card for at least 1.5 s.

## Schedule
The judge passed at ~5:16 AM and the TikTok was created at once. A worker restart delayed the IG and FB calls about 8 h, but the slot is tomorrow, so nothing slipped. posted.json was saved after the TikTok call, so the restarted run picked up only what was missing.

## Code change
`rankboard.fit()` / `render(safe=True)`: every board stays between y=470 and y=1190 (under the chip, above the captions, with room for a punch-in) by shrinking the row height. Test `RankboardFit` (tests 21/21).

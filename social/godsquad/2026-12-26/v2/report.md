# 2026-12-26 V2 (ATHENA, built Dec 25 as the D-1 buffer): "No Midwest school in the top 10? Jake was wrong." (gs-midwest-top10)

**Status: SCHEDULED for Dec 26.** Blind judge: 95/100 on build 345aed3b (a score of 90+ means one judge is enough). Bar 80.

Dec 25 was a backlog day (ZEUS: all slots filled), so per the Dec 25 brief this run built the Dec 26 V2 a day early.

| Item | Value |
|---|---|
| Length | 25.6 s, 1080x1920, 30 fps |
| vstudio QA | ALL PASS |
| qa.py | ALL PASS (-14.1 LUFS, -2.4 dBTP) |
| Preflight | 100/100 |
| Facts | U.S. News 2027 top 10 by state; Midwest (Census) = only Michigan (T-4) and Indiana (T-6, same rank as Cornell). Repo data file + brief sources |
| Credits | Voice 190 (Liam, 1 take). 0 new stills (typed tile maps) |
| Host | Higgsfield cloudfront 6aa0f859-6c11-4e3b-88d0-801141372f07.mp4 |
| TikTok | 485835218, Dec 26 8:30 PM ET, isAigc, cover 1000 ms |
| Instagram REEL | 485963478, Dec 26 8:40 PM ET, isAiGenerated, first comment mnaprep.com/play |
| Facebook REEL | 485969739, Dec 26 8:40 PM ET |

## Judge note (C1, did not block)
The lower rank card covers the map's bottom tile row (HI/TX/FL) from 7 to 16 s. Next map video: render the map at top 430 with the text card at y 1080, or use a compact card.

## Fixes this run
- The opener was professor-bold-dorm (a cringing face) under a confident "no Midwest school" line. Swapped to smug-typing-again plus send-proud-dorm.
- tilemap.py: new `--top` option, and the default moved 400 -> 450 so the AK/ME row stays clear of the fictional chip on a push-in.
- Schedule: posted.json was saved after each network call. Three worker restarts hit between calls, and every restarted run picked up only the missing network. No slot was lost (the D-1 buffer gave 36 h of room).

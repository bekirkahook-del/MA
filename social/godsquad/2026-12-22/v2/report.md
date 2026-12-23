# 2026-12-22 V2 (ATHENA): "NYU is #1? Jake was wrong."

**Status: POSTED (late).** Best build 53c0bce1: blind judges 100 and 100 (judge 1 on the first build: 85, then one free fix round). Bar 80.

| Item | Value |
|---|---|
| Length | 25.5 s, 1080x1920, 30 fps |
| vstudio QA | ALL PASS except "every word heard right": whisper hears "Ann" as "and" and "mnaprep" as "miniprep" (the brand word is said the same way in every video; not re-bought, credit saver) |
| qa.py | ALL PASS (-14.1 LUFS, peak -1.9 dBFS, no dead air) |
| Preflight | 100/100 |
| Facts | U.S. News 2027 undergrad business: #1 Wharton, #2 MIT Sloan, #3 Berkeley Haas, T-4 NYU Stern and Michigan Ross (brief sources + social/data/usnews-2027-ug-business.json) |
| Credits | Voice 190 (Liam, 1 take). 0 new stills |
| Host | Higgsfield cloudfront 46e67374-b700-47d8-bda0-930f2eb0b66b.mp4 |
| TikTok | 481584178, Dec 22 8:45 PM ET, isAigc, cover 1000 ms |
| Instagram REEL | 481591410, 8:55 PM ET, isAiGenerated, first comment mnaprep.com/play |
| Facebook REEL | 481592012, 8:55 PM ET |

## Why late
The run built, judged and hosted the video by 10:25 UTC (5:25 AM ET). The worker then restarted and the session sat idle for about 15 h, so the 6 PM create call was refused as being in the past. Per the README "Missed the slot?" rule, it moved to the next free window tonight (before 9:20 PM).

## What changed (code)
- New `social/studio/vstudio/rankboard.py`: a typed ranked-list board (hidden "?" rows, reveal, gold #1, red tie rows) used as `still` shots. ZEUS's flat `color` placeholder shots failed the "picture band moves" gate and showed no ranks. With 120 px side margins and 100 px rows, five rows fit between the fictional chip and the 1250 px caption line, even on a punch-in.

## What to improve
1. ZEUS specs should stop leaving `color` + `todo` shots for rank reveals. Use rankboard boards (one per reveal word).
2. The spoken CTA ("Practice the interview") differs from the card ("Comment PREP"). Align them in the next script.
3. Post IMMEDIATELY once the judges pass, even hours before the slot, to survive worker restarts. Schedule right away for the slot time instead of waiting.

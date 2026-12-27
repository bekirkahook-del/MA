# 2026-12-27 V2 (ATHENA, built Dec 26 as the D-1 buffer): "MIT only for engineers? It's #2. Jake was wrong." (gs-mit-wrong)

**Status: SCHEDULED for Dec 27.** Blind judge: 100/100 on build f5d0ebaa (a score of 90+ means one judge is enough). Bar 80.

| Item | Value |
|---|---|
| Length | 28.3 s, 1080x1920, 30 fps |
| vstudio QA | pass except "every word heard": whisper spells the made-up word "unhearted" as "unharted" |
| qa.py | ALL PASS (-14.2 LUFS, -2.0 dBTP) |
| Preflight | 100/100 |
| Facts | U.S. News 2027: #1 Wharton, #2 MIT Sloan, #3 Berkeley, T-4 NYU + Michigan (repo data file + brief sources). Group chat and hearts are labeled fiction |
| Credits | Voice 188 (Liam, 1 take). 0 new stills |
| Host | Higgsfield cloudfront f928fe7f-f0f0-4222-b2fe-e6b00f51a51f.mp4 (first PUT got HTTP 520; one retry got 200) |
| TikTok | 487665428, Dec 27 8:30 PM ET, isAigc, cover 1000 ms |
| Instagram REEL | 487666735, Dec 27 8:40 PM ET, isAiGenerated, first comment mnaprep.com/play |
| Facebook REEL | 487666847, Dec 27 8:40 PM ET |

## New code
`social/studio/vstudio/chatboard.py`: a typed group-chat graphic (header, Jake's blue bubbles, heart reaction count, "Jake left the chat", a note line), kept inside the rankboard safe band. It replaced 3 of ZEUS's `color` placeholder shots.

## Fixes before the judge
- The hook card covered the chat board at 5 s, so the hook now ends at "Business?".
- The "#2 MIT" text card hid the T-4 rows as they revealed, so it was removed (the board carries it).
- Orphan caption "it." (C4): added the phrase pair "hearted it".
- B3: the opener was the same as Dec 26, so it switched to send-proud-dorm.

## What to improve
- Judge worst: the setting jumps desk -> bed -> desk around 19-23 s. Keep Jake stills from one set in the last third.
- A worker restart (~17 h) hit between the Higgsfield confirm and the IG call again. The slot was 22 h away and nothing was lost. The D-1 buffer is what makes these restarts harmless.

# 2026-12-23 V2 (ATHENA): "No public school in the top 5? Jake was wrong."

**Status: POSTED.** TikTok went out on time (8:30 PM, published). IG + FB moved to Dec 24, 3:00 PM. Blind judge: 100/100 on build 757912a7 (one judge, at least 90 = enough). Bar 80.

| Item | Value |
|---|---|
| Length | 27.6 s, 1080x1920, 30 fps |
| vstudio QA | ALL PASS (incl. every word heard right) |
| qa.py | ALL PASS (-14.1 LUFS, true peak -2.4 dBTP) |
| Preflight | 100/100 (opener swapped to smug-typing-again: same cover as Dec 22 otherwise) |
| Facts | U.S. News 2027: #1 Wharton (private), #2 MIT (private), #3 Berkeley (public), T-4 NYU Stern (private) + Michigan Ross (public) = 2 public in the top 5 |
| Credits | Voice 187 (Liam, 1 take). 0 new stills |
| Host | Higgsfield cloudfront 7a0b1e8b-7ac6-46ec-b0bd-98eb1988ce59.mp4 |
| TikTok | 483386853, Dec 23 8:30 PM ET, PUBLISHED (tiktok.com/@bluechipfinancial/video/7722677110002748703) |
| Instagram REEL | 483575175, Dec 24 3:00 PM ET, isAiGenerated, first comment mnaprep.com/play |
| Facebook REEL | 483578634, Dec 24 3:00 PM ET |

## Why IG/FB slipped
The TikTok was scheduled right after the judge passed (the new rule). The IG call was the next one. The worker restarted between the two calls, and the session came back 13 h later, after 8:40 PM. The 9:20 PM window had passed too, so IG and FB moved to the next free window, Dec 24 3 PM.

## Fixes in this run
- The ZEUS spec had 9 `color` placeholder shots. I replaced them with 7 rankboard boards (hidden rows, then each rank revealed on its word, public rows in red).
- Anchor bug: `w:Public.` matched the first "public" in the hook (1.2 s) and flashed the answer board in second 1. Fixed with `w:Public.#2` / `w:public.#3`.

## What to improve
1. Schedule all 3 networks in ONE window of calls, right after the judge (done in order, but a restart between calls still splits them). Next: a `vstudio schedule` helper that writes posted.json after each network, so a restarted run resumes the missing ones first.
2. Preflight should flag an anchor whose word also appears earlier without `#n` (today's `Public.` bug).
3. End still: the cheer pose right after "He's quiet now" clashes with the beat (judge note). Use a calm or hopeful still for "quiet" endings.

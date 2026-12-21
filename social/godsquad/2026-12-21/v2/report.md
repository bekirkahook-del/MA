# 2026-12-21 V2 (ATHENA): "Jake said his state wins and got roasted"

**Status: POSTED.** Critic: round 1 = 76, then one free fix round, round 2 = 92/100 (bar is 80).

| Item | Value |
|---|---|
| Length | 26.1 s, 1080x1920, 30 fps |
| vstudio QA | ALL PASS |
| qa.py | ALL PASS (-14.0 LUFS, peak -2.9 dBFS, no dead air) |
| Facts checked | 8 states with a top-10 school (PA x2, NY x2, MA, CA, MI, IN, NC, TX); Ohio State T-15; 42 of 50 states have none. Source: U.S. News 2027 via Poets&Quants (Sept 2026), Ohio State Fisher |
| Credits | Voice 177 (Liam, 1 take). 0 new stills (library + typed tilemap maps) |
| Host | Higgsfield cloudfront cef710aa-3ea9-4972-ae11-87690c00bbbd.mp4 |
| TikTok | 479431247, Dec 21 6:00 PM ET, isAigc |
| Instagram REEL | 479431693, 6:10 PM ET, isAiGenerated, first comment mnaprep.com/play |
| Facebook REEL | 479431840, 6:10 PM ET |

## Round-1 fixes (free)
- New `social/studio/vstudio/tilemap.py`: a typed US tile-grid map. The map now builds up one state at a time instead of showing all 8 and then resetting. Ohio gets a red fill.
- A counter card for each state ("3 of 8 states" and so on), so the lower half is never empty.
- Hook captions hidden under the hook card, with an on-screen "Jake is fictional · AI-generated" note.
- The 42 card reworded. The CTA now starts at "Comment".
- End shot swapped to hopeful-phone-sunrise (same hoodie Jake). The T-15 chip was dropped from the map because it blurred during the punch-in; the card already carries it.

## What to improve (critic round 2)
1. The VO never says mnaprep.com/play (it only shows on the end card). Next script ends: "Comment PREP, or try Level 1 free: mnaprep dot com slash play."
2. Jake's face and room drift across library stills (smug, frozen-finger, eye-twitch, facepalm). Pick stills from one set per video (tag the library by set in faces.json).
3. The six-state roll call is the slackest stretch. 4-7 s holds one map. Pulse tiles in one at a time.

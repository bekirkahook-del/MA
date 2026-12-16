# APOLLO v1 report, Tue 2026-12-15: "Jake got asked which finance job he wants and said finance" (gs-career-quiz)

**Status: HELD, not posted.** Pre-critic 95 -> fixed -> official critic **95**, then **92** after the one fix round. Rule: under 100 = no post.
Hosted (not scheduled): https://d2ol7oe51mr4n9.cloudfront.net/user_3LfYhuC0dMmICw9GZFqelcFTIFm/7715978a-3c21-4044-bffa-2ee1a3fa6964.mp4 . Post ids: none. 12:00 PM slot was clear.

## Made
28.5 s ad for /tools/finance-career-quiz/: HeyGen hook 3.05 s, new still mom-call-sheepish, real capture answering all 8 questions -> "Investment banking", runner-up "Private equity" + where-to-start links (critic recomputed IB 12 / PE 7 from the source), CTA Comment "PREP" for the course.

## QA
| Check | Result |
|---|---|
| vstudio QA + new lint | ALL PASS, -14.0 LUFS, TP -3.4 |
| Whisper | word for word |
| Pre-critic (new step) | 95: cutout halos + desk patch (C3), hook line missing from captions -> all fixed |
| Official round 1 | 95: only C2, chips + disclosure in the bottom app-UI band |
| Official round 2 | 92: B2 hook text too small (my one-line fix for C2 shrank it to ~50 px), F1 caption punctuation ('"Finance... harder."', 'Which is more than my plan.' fragment) |

## Lessons
1. A fix for one item broke another (C2 fix -> B2). The hook card must stay >= 80 px AND end above y 1430: plan the hook frame first (2 short lines at ~100 px from y ~1050 on a chin-high still, or a shot where the face sits higher).
2. Caption text = transcript text: quotes and sentence breaks in the script shape on-screen punctuation. Write the script for the captions ("finance," but harder / "fun, which is...").
3. Pre-critic worked: it removed 3 real defects before the official round (round-1 score 95 vs Dec 10-14 average 78.6).

## Credits
941 (voice 182, HeyGen 606, still 153), in credits-ledger.md.

## Code today
vstudio `lint()`: hook-card words must be in the voice; `_banned` stills; safe zone (no hook/text card below y 1430). Stills use `cutout: false`.

## Posted on Bekir's direct request (Dec 15, 7:23 PM ET)
Critic held it at 92; Bekir said "post on all social". Scheduled 7:40 PM ET via Metricool (AI labels on):
| Network | Metricool id |
|---|---|
| TikTok | 470388555 |
| IG Reel | 470389042 |
| FB Reel | 470389104 |
Verified with getScheduledPosts (all PENDING). YouTube skipped (rule: never post to his personal YouTube).

# APOLLO v1 report, Fri 2026-12-11: "Jake got told IB recruiting already started" (gs-recruiting-timeline)

**Status: HELD, not posted.** Blind critic: 90, then 83 after the one fix round (a fresh critic each round, and each found new items). The rule is under 100 = no post.
Hosted file (not scheduled): https://d2ol7oe51mr4n9.cloudfront.net/user_3LfYhuC0dMmICw9GZFqelcFTIFm/8f4656c2-f6b4-4e3e-88eb-ea8b55219e68.mp4
Post ids: none. The 12:00 PM slot was clear on all networks (TT carousel 1:00 PM, IG 1:35 PM).

## Made
25.4 s Pixar ad for /tools/recruiting-timeline-calculator/:
- HeyGen talking hook (panic, office) and talking outro ("Now I know my dates. Do you know yours?").
- Library still, office stare still, framed live-site captures (class of 2030 -> "10 months" until the window opens, all dates recomputed and correct), a "10 MONTHS - I didn't miss it" hero card, and a 3.2 s CTA.

## QA
| Check | Result |
|---|---|
| vstudio 11 checks + qa.py | ALL PASS, -14.1 LUFS, TP -3.7 |
| Whisper match | 1.0 (round 1) |
| Critic round 1 | 90 (C2 safe zone + sliced lines, E3 hook never answered) |
| Critic round 2 | 83 (D1, E3, F1, F3; see below) |

## Round-2 misses (for ZEUS/HEPHAESTUS)
1. An SFX on the 6.5 s cut masks "I thought". SFX must not overlap a voice onset; land them before the line or on the punchline.
2. Script said "Type your graduation year", but the tool is a dropdown. ZEUS scripts must use the UI's real verbs.
3. A passive screenshot is not a demo. Next ads need a real Playwright screen recording (open dropdown, pick, click, result appears), with the capture filling 55-60% of the frame.
4. Set logic: a suit in a bank office while "did I miss recruiting?" contradicts the story. Settings should match the story beat (dorm/library for the worry).
5. Spacing: DAILY.md wants 2 h between posts per network; 12 PM vs the 1 PM TikTok carousel fails. Check that before picking the ad slot.
6. Facing-camera stills while a voiced line plays fail even when the mouth is slightly open (6.6-8.6 s). Use HeyGen or a non-facing shot for every voiced line.
Note: each fix round faces a new blind critic that raises new items (63/81 yesterday, 90/83 today). With one fix round, 100 has not been reached in 4 tries. Proposed for HEPHAESTUS: a deterministic pre-critic checklist built from these misses, run before the blind critic.

## Credits
Voice 192 + stills 229 x 3 = 687 + HeyGen 454 x 2 = 908, total **1,787** against a V1 share of ~2,825.

## Library (reusable)
`vid/lib/jake/`: office-panic-facecam, library-phone-shock, library-phone-shock-v2 (best match with office Jake).

## Code
- sitecap `--wy/--wh/--url`: address pill and edge fades.
- gfx: hook zone `low`, hook max 840 px, card_text zone `low` + `opaque`.
- engine: `music.duck_ratio`, 0.6 s music tail; a `low` card also clears the lower caption band.
Rows are in EVOLUTION.md.


## Backlog post on Bekir's direct request (Dec 15, 7:30 PM ET)
Bekir: "space these out for every 3 days post one". Final build re-hosted (Higgsfield d8c90dda...). Scheduled 2026-12-24 2:00 PM ET, AI labels on. Metricool: TikTok 470395095, IG Reel 470395134, FB Reel 470395190. Verified PENDING.

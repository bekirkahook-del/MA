# APOLLO v1 report, Thu 2026-12-10: "Jake got asked for a DCF and froze at his Superday" (gs-superday-test)

**Status: HELD, not posted.** Blind critic gave 63, then 81 after the one fix round. The rule is under 100 = no post.
Hosted file (not scheduled): https://d2ol7oe51mr4n9.cloudfront.net/user_3LfYhuC0dMmICw9GZFqelcFTIFm/a0387e1b-422b-4814-96fd-6dadd6c2a3ed.mp4
Post ids: none.

## What happened
- The run fired at 04:37 ET. The worker process stalled for about 11 h right after the voice was generated, and work resumed at 15:40 ET, so the 12:00 PM slot was missed. The fallback slot was 8:30 PM, the first time clear of the TikTok 6:00/7:30 and IG 7:00 posts.
- Built: 32.8 s, 12 shots, real Playwright captures of /tools/superday-readiness-test/ (live page, 11/12 demo run), HeyGen talking hook.
- Container lacked rembg, opencv and faster-whisper (installed). faster-whisper needs a numpy audio array because the av version clashes with the mp4 path.

## QA
| Check | Result |
|---|---|
| vstudio 11 checks | ALL PASS |
| qa.py | ALL PASS (-14.7 LUFS, peak -3.6 dBFS) |
| Whisper match | 0.961 (round 1) |
| Hook motion (motion_score) | frozen 16.9% -> 0.0% after the engine fix; head speed 4.37 (HeyGen gestures) |
| sync_score | not run: LatentSync not installed (only needed for free `talk` shots; the hook is HeyGen) |
| Blind critic | round 1: 63, round 2: 81 -> HOLD |

## Critic round 2 misses (fix list for the next ad)
1. Jake faces the camera with his mouth still while the voice plays (6.5-14.2 s, 25-26.7 s, end card). Rule: talking shots need lip motion (free `talk` engine or HeyGen); otherwise turn Jake away or show his eyes on the laptop.
2. "The interviewer" is squeezed to 0.4 s after "flowers?" and whisper hears "no viewer". Write it with more air, e.g. "flowers?" [pause] "My interviewer..."
3. The "12" text card is see-through over the screenshot. Make it opaque or place it in the empty navy area below the frame.
4. The framed screenshot leaves the bottom ~37% empty. Put topic chips or a Jake reaction there.
5. Hook: open on the frozen sweating close-up, not calm gesturing; highlight one word only.
6. The CTA must read "mnaprep.com - free to start - link in bio" and run a full 3 s.
7. The interview shot (interview-flowers-grin) is a different room and suit from the other office stills.

## Credits (ElevenLabs)
Voice 443 + stills 229 x 5 = 1,145 + HeyGen 454 x 2 = 908, total **2,496** against a V1 share of 2,785. One HeyGen take (arena set) was discarded as the wrong setting.

## Library additions (reusable, 0 credits next time)
`vid/lib/jake/`: interview-flowers-grin, interview-suit-facecam (HeyGen source, office), office-blank-stare-sweat, office-fake-smile-twitch, practice-laptop-evening. All match the office-Jake model.

## Code improvements
- New `social/studio/sitecap.py`: live site capture with the wall removed, eased scroll clips, `--framed` layout, feedback-color finder.
- `vstudio/engine.py`: 25 fps clip sources (HeyGen) are motion-interpolated (frozen 16.9% -> 0%).
- `vstudio/gfx.py`: caption safe zone (max 820 px, nudged left, thinner stroke).
Rows are in EVOLUTION.md.

## Next
The video is fixable for a later slot. Tomorrow's APOLLO must rotate to a different service (rule: never the same service 2 days running). Reuse these stills and fixes.


## Backlog post on Bekir's direct request (Dec 15, 7:30 PM ET)
Bekir: "space these out for every 3 days post one". Final build re-hosted (Higgsfield 8ef21a96...). Scheduled 2026-12-30 2:00 PM ET, AI labels on. Metricool: TikTok 470396443, IG Reel 470396488, FB Reel 470396518. Verified PENDING.

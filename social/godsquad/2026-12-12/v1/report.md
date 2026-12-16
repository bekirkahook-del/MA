# APOLLO v1 report, Sat 2026-12-12: "Jake got asked one math question and his brain quit" (gs-mental-math)

**Status: HELD, not posted.** Blind critic: 71, then 90 after the one fix round. The rule is under 100 = no post.
Hosted file (round-1 build only, not scheduled): the 0c6fb846... upload. The rebuilt mp4 was not hosted.
Post ids: none. Planned slot was 12:00 PM ET (TT carousel 1:00 PM, IG 1:35 PM; both more than 45 min away).

## Made
34.6 s Pixar ad for /tools/mental-math-test/:
- HeyGen talking hook ("My mind went blank on 15% of 360") and HeyGen "around... a lot?" beat.
- Stills: dorm-panic-facecam, backpack-dig-dorm (new, non-facing).
- A real interactive screen recording (sitecap `rec`) in framed chrome: pick a mode, Start, 2 right answers + 1 deliberate miss with the correction shown.
- 4 stepped trick cards (10% of 360 = 36 / half = 18 / 36 + 18 = 54) and a 3 s CTA card ("Beat the 60 seconds.", free to start).

## QA
| Check | Result |
|---|---|
| vstudio 11 checks + qa.py | ALL PASS, -14.0 LUFS, TP -2.5 |
| Whisper match | 1.0, word for word |
| Critic round 1 | 71 (nudge pop-up, facing-silent shot, small hook, sliced lines, chips under rail, static capture, no SFX, loud music, "Jake's score" never shown) |
| Critic round 2 | 90 (C1 + E1 fail) |

## Round-2 misses (for ZEUS/HEPHAESTUS)
1. **E1 / 5x 4:** the capture is static 11.2-15.8 s (4.6 s) while "So now I warm up on the 60-second mental math test" plays; only the captions move. Start the recording earlier, tap the chip on that line, or add a slow push-in plus a tap ripple about every 1.2 s.
2. **5x 4:** static 22.4-24.1 s after the miss. Punch in on "✗ 75% of 80 = 60" (only about 32 px tall now).
3. **C1 / 5x 5:** the 2-line low hook box (top about y=1200) covers Jake's chin on 0-3.2 s, which is also the cover frame. Low hook boxes must clear the face: check the face bbox, or drop y0 60-80 px.
4. Polish: the bottom third under the capture is empty navy (scale the capture 10-15%); "you or Jake?" after first-person narration should be "you or me?"; "around" has a weak Whisper confidence (0.15-0.22).

## Lesson
Two days running, round 2 scored 83-90 on items the vstudio QA cannot see: static stretches hidden by moving captions, and text over faces. Next code upgrade: a freeze check that masks the caption band, and a face-vs-card overlap check.

## Credits
1,715 ElevenLabs credits (list), logged in credits-ledger.md.


## Backlog post on Bekir's direct request (Dec 15, 7:30 PM ET)
Bekir: "space these out for every 3 days post one". Final build re-hosted (Higgsfield 680b309e...). Scheduled 2026-12-21 2:00 PM ET, AI labels on. Metricool: TikTok 470394595, IG Reel 470394654, FB Reel 470394899. Verified PENDING.

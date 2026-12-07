# vstudio: M&A Prep's own video production service

One JSON spec in, a finished, QA-checked 1080x1920 mp4 out. Everything except the voice (and optional
talking-head clips) is made locally for 0 credits.

```
python3 social/studio/vstudio plan  <spec.json>     # timeline, shot list, captions (no render)
python3 social/studio/vstudio build <spec.json>     # render (parallel, cached) + mix + QA + report
python3 social/studio/vstudio check <video.mp4>     # QA only
```
Example spec: `social/vid/2026-12-07/bigeast/liam/spec.json` (34 s, 12 shots, 11 cards, 4 SFX).

## What it does
| Stage | How |
|---|---|
| Voice | ElevenLabs file + its word timings (or local whisper). Pauses > 0.3 s are tightened to 0.18 s, timings re-mapped. |
| Timeline | Every time is a word anchor: `w:Georgetown`, `w:Is#2-0.05`, `w:129.end`, `w:@12`, `end-1.5`. Change the script, everything re-times itself. |
| Shots | `puppet` (Jake rig, `lipsync: false` = narrator mode), `still` (2.5D parallax, push/pan/punch/shake), `clip` (any video, incl. paid talking-head renders), `color`. Frame-exact, cached by content hash, run in parallel (memory-safe). |
| Cards | `hook`, `title`, `rank` (lower third or center), `text`, `suspense`, `cta`. Captions move out of whatever zone a card uses; numbers are typed, never AI-drawn. |
| Captions | Auto-chunked from the words (no orphan "the", numbers stay with their noun, abbreviations kept whole), replace map, phrase merge ("M and A Prep dot com" -> mnaprep.com), smart yellow highlight. |
| Energy | Cut punch on every cut, whoosh on every cut, SFX on word anchors. |
| Audio | Music ducked under voice (sidechain), loudnorm -14 LUFS, limiter (true peak < -1). |
| QA | 11 checks: size, fps, codec, audio, length, timeline match, loudness, true peak, black frames, frozen frames, file size. |
| Report | `<out>.report.json` (timings, QA, credits), `<out>.words.json`. |

## Measured (Big East, Dec 7)
- Cold build 207 s; rebuild with every shot cached 67 s; one shot changed: that shot only.
- Credits: 497 (voice). Puppet set 618 once, reused by every desk video.
- All-ElevenLabs equivalent (6 animated clips x 2,181 + voice): ~13,600 credits. HeyGen talking head for ~20 s of talking: ~6,000.

## Limits (honest)
- Talking faces: one still can't make real mouth shapes. Use `lipsync: false` (narrator mode) or a paid talking-head clip (`clip` shot; HeyGen avatar6 turbo ~300 credits/s, `social/vid/lib/talk/`).
- The free local talking-face engine (JoyVASA + LivePortrait, CPU) is downloaded but not run: running third-party model code needs Bekir's OK.

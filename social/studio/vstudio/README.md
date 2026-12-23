# vstudio: M&A Prep's own video production service

One JSON spec in, a finished, QA-checked 1080x1920 mp4 out. Everything except the voice (and optional
talking-head clips) is made locally for 0 credits.

```
bash social/studio/vstudio/setup.sh                            # once per container, about a minute
python3 social/studio/vstudio next      <DATE/v1 folder>       # the one next step for this video; repeat until DONE
python3 social/studio/vstudio pick      v1|v2                  # which format to make, from our own view counts
python3 social/studio/vstudio stills    [set or mood]          # stills that belong together, least used first
python3 social/studio/vstudio preflight <spec.json> [--fix]    # score the spec against the rubric before paying for anything
python3 social/studio/vstudio plan      <spec.json>            # timeline, shot list, layout changes, captions (no render)
python3 social/studio/vstudio build     <spec.json>            # render (parallel, cached) + mix + QA + contact sheet + report
python3 social/studio/vstudio hear      <spec.json> [--save]   # is every word of the voice heard right? --save writes words.json
python3 social/studio/vstudio brief|judge|posted <folder>      # blind judge prompt | save its answer | mark scheduled
python3 social/studio/vstudio faces     <still.jpg>            # draw a still's face box on a grid
python3 social/studio/vstudio check     <video.mp4>            # QA only
python3 social/studio/vstudio/test_vstudio.py                  # tests (~12 s); living Jake: jakerig/test_rig.py (~25 s)
```
The same commands work from ONE file with all the code in it: `python3 social/studio/videom8.py build <spec.json>`. Edit the code in the folders,
then run `python3 social/studio/videom8.py pack` and commit both (a test fails when they differ).

| File | Job |
|---|---|
| `engine.py` | timeline, lint, render, composite (segment by segment, cached), mix + `clear_mix()`, contact sheet |
| `layout.py` | face boxes, moves cards out of the app UI, re-crops stills so no card covers a face |
| `preflight.py` | the rubric as code: every miss that can be known from the spec, with its fix |
| `pipeline.py` | `next` state machine, judge brief, verdict math, keeps every build so the best one posts |
| `acting.py` | the director: words, cards and captions of a shot -> mood, reaction word, looks, accents (`"act"` in the spec steers it, `"act": false` = camera only) |
| `../jakerig/` | living Jake: rigs of every still, the acting, the drawing, its own frame-by-frame check |
| `picker.py` | format choice from SCOREBOARD.md + `godsquad/formats.json` |
| `voice.py` | voice timing, whisper check |
| `gfx.py`, `tilemap.py`, `body.py`, `montage.py`, `vqa.py` | cards and captions, US map, talking body, montage, QA |

Spec switches added Dec 21: `"auto_layout": false` (whole spec) or `"layout": "off"` (one shot) keep your own framing; `"face": [x0, y0, x1, y1]`
or `"still": "x.jpg"` gives a clip a face box. Cut-outs of library stills live in `vid/lib/jake/mattes/`.
Example spec: `social/vid/2026-12-07/bigeast/liam/spec.json` (34 s, 12 shots, 11 cards, 4 SFX).

## What it does
| Stage | How |
|---|---|
| Voice | ElevenLabs file + its word timings (or local whisper). Pauses > 0.3 s are tightened to 0.18 s, timings re-mapped. |
| Timeline | Every time is a word anchor: `w:Georgetown`, `w:Is#2-0.05`, `w:129.end`, `w:@12`, `end-1.5`. Change the script, everything re-times itself. |
| Shots | `talk` (free local talking face: real mouth shapes, head and brow motion from the voice; ~90 s CPU per 1 s of video), `puppet` (Jake rig, `lipsync: false` = narrator mode), `still` (living Jake: he thinks, reacts on the stressed word, looks at the card, blinks, settles, + push/pan/punch/shake camera; see `../jakerig/README.md`), `clip` (any video, incl. paid talking-head renders), `color`. Frame-exact, cached by content hash, run in parallel (memory-safe). |
| Cards | `hook`, `title`, `rank` (lower third or center), `text`, `suspense`, `cta`. Captions move out of whatever zone a card uses; numbers are typed, never AI-drawn. |
| Captions | Auto-chunked from the words (no orphan "the", numbers stay with their noun, abbreviations kept whole), replace map, phrase merge ("M and A Prep dot com" -> mnaprep.com), smart yellow highlight. |
| Energy | Cut punch on every cut, whoosh on every cut, SFX on word anchors. |
| Audio | Music ducked under voice (sidechain), one fixed gain to -14 LUFS, limiter (true peak < -1). The build then listens to its own mix: a word lost under the music gets the music dipped there, up to 3 rounds. |
| QA | 12 checks: every word heard right in the final mix, size, fps, codec, audio, length, timeline match, loudness, true peak, black frames, frozen frames, file size. |
| Report | `<out>.report.json` (timings, QA, credits), `<out>.words.json`. |

## Measured (Big East, Dec 7)
- Cold build 207 s; rebuild with every shot cached 67 s; one shot changed: that shot only.
- Credits: 497 (voice). Puppet set 618 once, reused by every desk video.
- All-ElevenLabs equivalent (6 animated clips x 2,181 + voice): ~13,600 credits. HeyGen talking head for ~20 s of talking: ~6,000.

## Talking Jake, 3 ways
| Shot | Quality | Credits | Speed |
|---|---|---|---|
| `talk` engine `lips` (default; `social/studio/talk/lips.py`) | Word-accurate visemes learned from Jake's own footage, dominance coarticulation, 0 sync lag, head/brows from JoyVASA, + `body.py` (lean/sway/breath from the voice, desk stays still) | **0** | ~45 s CPU per 1 s (bf16) |
| `talk` engine `joyvasa` | Sound-guessed mouth, 120 ms late, small openings | 0 | ~85 s CPU per 1 s |
| `clip` from HeyGen avatar6-turbo | Best: lips, head, hands | ~300/s (5 s blocks) | ~2 min |
| `puppet` | 2D warp, no real mouth shapes | 0 | ~6 s per 1 s |
Setup on a fresh container: `bash social/studio/talk/setup.sh` (pins JoyVASA commit 916a90f, applies the CPU + safe-loading patch, downloads ~1.4 GB of weights).
Source still for `talk`: closed-mouth smile works best (`lib/puppet/b1/closed_aligned.png`).

## Limits (honest)
- `talk` is slow on CPU (a 30 s talking video is ~45 min). Shots are cached, so only new lines render.
- A `still` acts but does not talk: voice over his face = narrator.
- `talk` animates face + head only (no hands). The hook can still use HeyGen when gestures matter.

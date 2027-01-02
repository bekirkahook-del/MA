# Video playbook: how we make Jake videos (built Dec 7-8, 2026)

Bekir: "save the methods u used to code this out save the code for future videos" and "u need to be constantly
evolving that code with each video to make the vids better over time". This file is the method. `EVOLUTION.md`
is the running log of what got better with each video. Read both before every build.

## 0. Rules that came from Bekir's feedback (never break)
| Rule | Why (his words) |
|---|---|
| **Zero credits: every new asset from our own code** (stills.py, ltx_i2v.py, animate.py, polish.py, montage.py; reuse owned music/HeyGen hook) | "use no money or outside credits build out the code urself" (Dec 8) |
| Our free animation over paid Veo | "i like ours use ours" (Dec 8) |
| Jake never sits facing camera, silent, while his voice plays | "His mouth movement is gone after the first clip" |
| No 2D puppet mouth (warping a still to fake speech) | "Puppet still horrible" |
| Head motion calm: about HeyGen's level (~2.6 px/frame on the desk shot) | "u move the head around too much" |
| Motion must be smooth after the hook (true 30 fps, no repeated frames) | "make v8s motion smoother after the heygen hook" |
| Talking: free engine everywhere, no paid HeyGen hooks (Dec 25; the "best and cheapest" call, updated with view data) | "While minimizing costs", "Ok I like it" |
| Free over paid where quality allows; measure before claiming "better" | "better than heygen ... and free" / "ur certian" |
| Voice = ElevenLabs Liam (TX3LPaxmHKxFdv7VOQHJ, eleven_multilingual_v2), 1 take | picked Dec 7 |
| Never vidIQ | "no fuck vid iq" |

## 1. The pipeline (one command)
```
python3 social/studio/vstudio build <spec.json>      # spec -> finished mp4 + 11 QA checks + report
python3 social/studio/vstudio plan  <spec.json>      # timeline, shots, captions, no render
```
Example spec: `social/vid/2026-12-07/bigeast/liam/spec.json`. Spec reference: `social/studio/vstudio/README.md`.

| Stage | Code | Notes |
|---|---|---|
| Voice | `vstudio/voice.py` | ElevenLabs file + its word timings (copy `words` from the run status). Pauses > 0.3 s cut to 0.18 s. |
| Timeline | `vstudio/engine.py` Clock | every time is a word anchor: `w:Georgetown`, `w:Is#2-0.05`, `w:129.end`, `end-1.5` |
| Hook talking shot (RETIRED Dec 25, kept for reference) | `clip` shot of a HeyGen render | ElevenLabs flow: still node + audio node (upload the hook slice via raw.githubusercontent URL) -> `heygen-avatar6-turbo`. ~1,500 cr for up to 5 s (billed in ~5 s blocks). Keep the hook line under 5 s. |
| Other talking shots | `talk` shot | `talk/lips.py` (HeyGen-learned mouth shapes + HeyGen motion bank for eyes/brows/head at 45%) -> `vstudio/body.py` (lean/sway/breath at 40%, desk never moves) -> `talk/latentsync_cpu.py` (LatentSync 1.5 redraws the mouth; SyncNet 2.2 -> 6.1) -> motion-interpolated to 30 fps. ~3 min CPU per talking second. |
| Reaction / B-roll | `still` shot | `jakerig/`: living Jake (eyes, blink, brows, head, body, hair, hands; the reaction lands on the stressed word) + push/pan/punch/shake camera. 0 credits, ~10-20 s per shot. He reacts, he does not talk. Stills without a rig fall back to `still2motion.py`. |
| Graphics | `vstudio/gfx.py` | hook, title, rank (lower third or center), text, suspense, cta. Captions dodge busy zones. Numbers typed, never AI-drawn. |
| Audio | `engine.mix_audio` | music ducked under voice, whoosh on cuts, SFX on word anchors, -14 LUFS, limiter |
| QA | `vstudio/vqa.py` + `social/studio/qa.py` + `copygate.py` | 11 auto checks; hook must score 4/5+ in copygate (number + "Guess which?" curiosity works) |

## 2. Measure every video (the scoreboard)
| Tool | What | Pass line |
|---|---|---|
| `~/.venvs/jv/bin/python social/studio/talk/sync_score.py v.mp4` | SyncNet LSE-C / LSE-D / offset (research standard) | LSE-C >= 6.0 on free talk shots; offset 0 (HeyGen 7.59) |
| `python3 social/studio/talk/motion_score.py shot.mp4` | head speed, jerk, stutter | speed <= 3, frozen_pct <= 6 |
| `vstudio build` report | 11 checks | ALL PASS |
| `copygate.py posts.json` | captions + hook | ALL PASS, hook 4/5+ |
| 48 h later: views / likes / watch time | does it work | log in `social/winners.md` |

Lesson: my first homemade lip score (mouth opening vs loudness) said "beats HeyGen" while SyncNet said 2.18 vs 7.59.
Only trust the standard judge.

## 3. Setup on a fresh container (caches don't survive)
```
bash social/studio/talk/setup.sh             # talk venv, JoyVASA/LivePortrait (pinned + CPU/safe-load patch), ~1.4 GB
bash social/studio/talk/setup_latentsync.sh  # LatentSync 1.5 (pinned + 3 CPU patches), ~5.6 GB
~/.venvs/jv/bin/python social/studio/talk/lips.py learn --video <jake_talking.mp4>[,more] --out <lib.npz>   # only for a new character/set
```
Puppet/still sets: `social/vid/lib/puppet/<set>/` (`heygen_rest.png` = HeyGen frame, mouth closed + eyes open: the best source still).
Viseme + motion bank library: `social/studio/talk/train/jake-b1.visemes.npz`.

## 4. Things that failed (don't repeat)
- Puppet mouth flap (open/closed stills): reads as a cutout. Rejected.
- JoyVASA alone: mouth 120 ms late, barely opens (SyncNet 5.1).
- Our viseme engine alone: wrong mouth shapes for the sounds (SyncNet 2.2).
- LatentSync with a frozen-mouth base or 2 passes: worse (5.4 / 5.2).
- LatentSync 1.6 (512 px) on CPU: ~20 min per 16 frames. Too slow.
- Uploading Jake/voice to public Hugging Face demos: blocked (data leak) unless Bekir OKs it.
- Forced settings in engine.py overriding lips.py defaults (pose 1.6 bug): set defaults in ONE place (lips.py).
- 25 fps renders dropped into a 30 fps video by repeating frames: stutter. Always motion-interpolate.
- Hook "Only 1 Big East school is top 50" scored 3/5; adding "Guess which?" -> 5/5.

## 5. Evolve the code with every video (standing order)
After each video, before the next one:
1. Run the scoreboard (section 2) and note the weakest number.
2. Make at least ONE code change that improves that number or fixes something Bekir flagged. Change defaults in the
   module that owns them (`lips.py`, `body.py`, `latentsync_cpu.py`, `gfx.py`, `engine.py`), not per-video hacks.
3. Re-measure on the same test line (`social/studio/talk/train/hook.wav` + `heygen-hook.words.json`) so numbers compare.
4. Log it in `social/studio/EVOLUTION.md`: date, video, change, before -> after, file.
5. Bump `talk_cmd_rev` in `engine.py` when the talk command line changes (cache keys).
Next ideas, best first: (a) more HeyGen Jake footage -> richer viseme + motion bank; (b) LatentSync seams (overlap chunks
by 8 frames + crossfade); (c) per-shot SyncNet gate: re-render a shot with another seed if LSE-C < 5.5;
(d) Colab/Kaggle GPU notebook to fine-tune LatentSync on Jake (needs Bekir to press Run).

## 6. Animation without lip-sync (built Dec 8: "figure out animation", "beat any other video producer")
Same method as the mouth: take the paid tool as the benchmark, build free, judge both with standard metrics.

| Tool | What | Cost |
|---|---|---|
| `studio/motion/` | **First choice for real action** (Dec 26, section 10). FastWan 2.2 5B (Apache 2.0), 3 steps at 544x960, own CPU decoder, holds the still's light and colour. People run, hand things over, eat, react to each other. | 0 cr, ~9 min CPU per 2 s take |
| `studio/ltx_i2v.py` | Second choice (Dec 26); the only one that lands on an `"end"` picture. Free generative image-to-video: LTX-Video 2B 0.9.8 distilled (open weights), 8 steps at 512x896, then the official latent x2 upscaler + 4 refine steps -> 1024x1792, 49 frames @24. Real action (sips coffee, crowd moves). T5 encodes alone then is freed (fits 15 GB). | 0 cr, ~10 min CPU per 2 s clip |
| `studio/polish.py` | Any clip -> Real-ESRGAN animevideov3 x4 (own 30-line net + official weights), area-down to 1080x1920, optional 30 fps interpolation, optional detail transfer from the source still (`--ref`). | 0 cr, ~10-15 min per 49 frames at 1024 input |
| `studio/animate.py` | Rig mode (no generative model): every face alive via LivePortrait + HeyGen motion bank, Depth-Anything 3D camera (push/pan/walk/rumble), breathing, light flicker/twinkle/steam/Zs. Use when a shot only needs life, not action. | 0 cr, ~2 min per face (cached) |
| `studio/jakerig/` | **First choice for any Jake reaction** (Dec 22). Moves the still's own full-size pixels, so he stays sharp and on model; acting timed to the words. `jakerig/README.md`. | 0 cr, ~10-20 s per shot |
| `studio/vjudge.py` | Judge: pyiqa MUSIQ + TOPIQ-NR (look), optical-flow own-motion + alive% (action), warp error (flicker/morphing). | free |
| `studio/vstudio/montage.py` | Voice-less reels: beat-cut clips, typed caption top, music, loop back to shot 1. | free |

Scoreboard (subway shot, Dec 8, all judged at 1080x1920):
| Clip | MUSIQ | TOPIQ | own motion | alive% | warp err (lower better) | credits |
|---|---|---|---|---|---|---|
| Veo 3.1 Lite raw (what a paid producer hands you) | 72.4 | 0.465 | 1.23 | 64 | 2.17 | 727 |
| Veo 3.1 Lite + our polish @24 | 75.8 | 0.571 | 1.25 | 65 | 2.32 | 727 |
| Our rig (animate.py, faces + depth camera) | 73.0 | 0.476 | 0.46 | 44 | 1.81 | 0 |
| **Ours: LTX free + refine + polish @24** | **75.4** | **0.571** | **1.29** | **72** | **1.90** | **0** |
Rules learned: 24 fps end to end for these reels (30-fps interpolation cost -1.5 MUSIQ); no grain/vignette (grain -6 MUSIQ);
SR must run on the full 1024 frames (pre-shrinking to 540 lost 0.09 TOPIQ); LivePortrait faces are soft (-0.06 TOPIQ), so the rig
is for life, LTX for action.

Zero-credit pipeline (Dec 8): `stills.py` (scene stills, Jake via IP-Adapter) -> `ltx_i2v.py` -> `polish.py --fps 24` -> `montage.py`.
Example: `social/vid/2026-12-09/recruiting/run.sh`. Weights: ~/.cache/sdxl (SDXL base, LCM-LoRA, IP-Adapter plus + plus-face, ViT-H),
~/.cache/ltx (LTX 2B 0.9.8 distilled + T5 bf16). Disk is tight (~70 GB allowance): clean scratch renders after each video.
Still missing for zero-credit TALKING videos: a local voice (next build: Kokoro-82M, Apache-2.0).

## 7. Film-quality zero-credit pipeline (Dec 9-10, after "god awful" / "not on extra effort")
1. Story first: the video must be about a guy in NYC doing finance (Bekir). Write 7 beats, each one action.
2. Stills: `flux_stills.py --init <owned paid NYC still> --strength 0.6-0.95` (FLUX.1-schnell, Apache-2.0). Keeps the paid look.
3. `bestof.sh <dir> <shots.tsv>`: 3 stills per shot (different strengths/seeds) -> `jake_face.py` (only Jake's face is
   redrawn, light matched) -> `shotscore.py` picks the best; 2 LTX takes per shot -> picks the best; polish.
4. Look at every winner anyway (scores miss gibberish signs; tesseract OCR was tried and cannot read FLUX's fake letters).
5. `montage.py` (24 fps, film grade on), music we own, caption passes copygate.
Never: daytime-for-night, Jake's face on other people, glasses on Jake, fake readable signage, off-topic stories.

## 8. director.py (Dec 10: "no flaws, pixar style, voiceover")
- One command per project: `python3 social/studio/director.py <proj>/shots.json [--only s05]`. Writes shots/<id>/{still,take,final,report,sheet}.
- Owned still that already fits the beat? Use `"direct": <path>` (+ `"init_crop": [x0,y0,x1,y1]` for a close-up). Beats a FLUX redraw.
- Jake waist-up beats full body (his trousers turned into jeans on every full-body walk take).
- Gates: no text, <=30% photoreal faces, Jake id >= 0.78 still, take: same >= 0.885 + keeps >= 0.80 (section 10), warp <= 4.0 or 1.2x its own motion, blob <= 0.07. Fail -> next seed -> next animator -> rig.
- Still look at every sheet.jpg. The gates miss things (s13 giant paper sheet passed warp; the blob gate was built from it).
- One heavy process at a time (15 GB box). Never `pkill -f` a pattern that is also in the waiter's own command line.
- Restart the director between shots after editing it (a running director keeps the old code).
- LTX (not tested on `motion/` yet) cannot do airborne paper (giant sheets, bursts, crumpled blobs in every seed) or keep a quiet bedroom still (lamp vanished, Jake turned into a kid). Inserts and holds = rig.
- A killed director can leave a picked take.mp4 behind; delete take.mp4 + final.mp4 before a rerun or it silently reuses the old take.
- Check the clock in every still: a 4 AM beat got a sunset sky (gates can't see story).

## 9. One Jake, no lag, faster (Dec 10, after Ep 1 "60/100", "two different jakes", "face always lagging")
- Jake is only ever an OWNED still: `lib/jake-nyc/0*.png` (analyst) or `lib/jake/*.jpg` (student/hoodie). Direct, crop,
  or img2img <= 0.6. Never regenerate him (regenerated Jakes scored 0.78-0.84 = the "other Jake"; owned 0.96+).
- Identity refs = the 8 NYC stills only (`jake_face.PICK`); stills gate 0.86, takes 0.84.
- LTX only: every Jake take is pinned: the same owned still is the FIRST and LAST keyframe (`ltx_i2v.py --end same`). The face
  can't drift inside the model, so no face paste (idlock) and no LivePortrait faces = no lag. Ep 2 s01: id 0.879,
  warp 0.34, camera steady (unpinned take of the same shot: camera wandered, face changed mid-shot).
- Plan an episode in one file: `episode.py <proj>/plan.json` -> shots.json + spec.json, frames from the voice.
  `"kind": "screen"` shots = real mnaprep.com screens from `sitecap.mjs` (eased scroll), no AI render, ~10 s each.
- Max take 97 frames (113 restarted the box twice); longer shots get a smooth <= 20% stretch.
- ElevenLabs: ~1 credit/char on every model here; keep scripts <= 300 chars, 1 take, estimate first.

## 10. The motion engine (Dec 26, "full uproot of code needs to be best code ever")
`director.py` picks the animator per shot: `motion/` (FastWan) -> LTX -> rig. A real `"end"` picture goes to LTX. Force one
with `"engine": "wan" | "ltx"`. Setup: `bash social/studio/setup_film.sh` (add `ltx` or `stills` only when the episode needs them).
- **Write motion as beats, in order, with who does what**: "Chloe taps the chart twice, then turns to him and raises one
  eyebrow. He leans back and gulps. The camera holds still." It did all of it. LTX-style "gentle, slow push in" wastes it.
- **Never ask the model for a camera move** (Ep 10, Dec 27: "the camera slowly pushes in" left a see-through copy of his
  hair on the wall). `director.py` now takes camera sentences out, tells the model "The camera holds still" and does the
  push itself on the finished frames (`hold_camera`). Want him bigger at the end? Let HIM move: "he leans in closer" gave
  Ep 10 a clean dolly-in on the speakerphone shot.
- **The first 7 frames are made and thrown away** (`--settle`): a still's soft background turns crisp there, which looked
  like a light flicking on at every cut. Takes from before Dec 27 still have them: use `"start": 0.292` in the spec.
- **Tones are matched for you** (`tone_match` in `director.py`): the model darkens shadows, so a cut from a still to its own
  take looked like a lamp going out (0.38 against 0.44). One fixed curve per take brings the still's light back. So leave
  `"grade": "film"` OUT of a spec made of engine takes: it was a second dose of the same contrast.
- **Tears, water, slime: draw them.** Up close the model's tears were yellow slime. Cut before they start and paint them:
  `vid/2026-12-28/ep10-signing/tears.py` (tracks the face, wells up, rolls, 5 s).
- **Punch in on the best second.** Crop the RAW take (270x480 of 544x960), then sharpen that crop (`polish.py --pre 270`):
  a free sharp close-up. Ep 10 got its two biggest laughs that way (the party hug, the elevator tears).
- **Zoom on eyes, glasses and hands in the frames the cut keeps**, not only the strip: a blink can smear 6 frames (cut
  there, the edit slows the rest), a glasses arm can come out pale (repaint it).
- **It animates everybody.** Someone who must stay asleep or frozen will not (Dev flung an arm, then opened an eye). Put
  them on their own side of a straight edge (couch top, desk, door frame) and hold that side from one frame with a slow
  breath: `vid/2026-12-28/ep10-signing/hold-dev.py` (60 lines, 10 s).
- **What it is best at** (9 shots in Ep 10, 7 first takes kept): one big burst after a hold (jump up, burst into tears),
  one slow awkward gesture, sleeping and snuggling, three people at once. Give a gag 1 s of calm before the burst.
- **Every person needs a look in `prompt`** (hair, skin, clothes). Jake's own look is added for you (`JAKE_LOOK`): without
  words he turned into a stranger by frame 4. Never write "big red nose": it gives a clown.
- `"jake": false` when he is not in the shot, or his face lands on somebody else.
- `"light": "live"` when the light IS the story (sunrise, a shadow falls, lamps go off). Everything else holds the still's light.
- One seed is ~9 min + 1.5 min scoring + 2 min finishing. A clean first take stops the search.
- Never run two takes, or a take + the judge, at once on a 15 GB box: the decoder peaks at 9.4 GB.
How the judge got fair (each one threw away good takes or kept bad ones):
| Old rule | What went wrong | Now |
|---|---|---|
| `jake` score on takes | a stranger 0.746, true Jake 0.700: it read size and blur | `same`: his face in frames 3-9 vs the shot's own still (strangers 0.85-0.87, Jake 0.89-0.97) |
| face vs still in every frame | a turn to profile fell to 0.78 and lost a great take | `keeps`: later frames vs the faces seen so far in the take |
| warp <= 4.0 | a real run always failed, a still picture always won | `mess` = warp per unit of real motion |
| eye colour, both eyes added up | a green folder on the wall counted as his iris | the less wrong eye counts |
| first 33 frames | the end was never looked at | exactly the frames the cut keeps |
Known flaws: a fast hand can smear for a few frames (clapping), small far signs turn to scribble, 2 s per take.

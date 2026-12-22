# jakerig: living Jake (built Dec 21-22, 2026)

Every owned still of Jake is a rig. A `still` shot in vstudio is now a performance: he thinks, blinks, reacts on the word, looks at the
card that pops, and settles. 0 credits, CPU only, no torch at video time, and he stays the owned still (his own pixels are moved, never redrawn).

## How it works
| Step | When | What | File |
|---|---|---|---|
| Measure | once per still | LivePortrait (MIT) poses him 15 ways at 512 px. Only the MOTION is kept (optical flow), never its pixels | `neural.py`, `lp.py` |
| Bake | once per still | smooth motion fields, brows drawn by rule (the eye never rides along), eyes taken apart (opening, eyeball, iris, glint, lid), the room behind him rebuilt | `bake.py`, `eyefit.py` -> `vid/lib/jake/rigs/<key>.npz` |
| Direct | every build | words + cards + captions of the shot -> mood, the word the reaction lands on, looks, accents | `vstudio/acting.py` |
| Act | every build | springs at 240 Hz: eyes, blink, brows, head ~80 ms later, body, hair; wind-up, hit, overshoot, settle; a second thought later | `act.py` |
| Draw | every build | the still's full-size pixels moved in ONE resample, eyes repainted, real shutter blur on head and body | `rig.py`, `live.py` |

## In a spec
Nothing to add: a `still` shot acts by itself. To steer it, on a shot (or `"act": false` for the whole spec):

| Spec | Does |
|---|---|
| `"act": "smug"` | mood: shock panic tired sad smug deadpan happy cringe awkward focus sleep, or plain words ("jaw drop") |
| `"act": {"mood": "shock", "hit": 0.6}` | the reaction lands 0.6 s into the shot (default: the stressed word) |
| `"act": {"size": 0.7}` | calmer (1 = normal) |
| `"act": {"beats": [{"t": 0.9, "kind": "look", "gaze": [0.2, 0]}]}` | your own looks and accents |
| `"act": false` | only the camera moves, like before |

`preflight` warns (`ACT`) on a mood he can't play and on a still without a rig. If acting ever fails, the build says so and uses `still2motion.py`.

## New still
```
bash social/studio/jakerig/add.sh new-still.jpg      # measure, bake, sheet, check (1-2 min each)
```
First: a row in `faces.json` `_faces` and a cut-out (`still2motion.py --mattes`). Then look at the sheet (12 poses + eyes). Wrong eye?
Give `iris`, `open` or `"eyes": false` in `vid/lib/jake/rigs.json` and bake again. Commit `rigs/` and `rigs.json`.

`rigs.json` per still: `mood` (default mood), `hands` (pump, shrug, wag, wave, rub, typing), `anchor`, `iris` / `open` / `off` (eyes by hand), `eyes: false`, `rig: false`.
`hands`, `mood` and `anchor` are read at build time, no bake needed.

## Checks
```
python3 social/studio/jakerig/test_rig.py                          # 20 tests, ~15 s (also in tests/vstudio.test.mjs)
python3 social/studio/jakerig/check.py --moods own|all|list        # EVERY frame of every still: folds, stretch, pops, freezes, tremble, head speed
python3 social/studio/jakerig/sheet.py out.jpg smug-typing-again.jpg   # look at the poses
```
`check.py` limits: pixels never squeezed under 0.30 or stretched over 2.4, no part jumps over 26 px in a frame, head under 3.4 px a frame on average, no frozen frame,
eyes never shut on the first or last frame.

## Proof (Dec 22, same stills, same camera, old `still2motion` move vs now)
| Measure (8 stills, 2 s each) | Old | Now |
|---|---|---|
| Face that moves on its own (share of face pixels, head move removed) | 0.2% | 17% |
| Strongest expression move, px a frame | 0.20 | 1.42 |
| Own motion of the picture, px a frame | 0.33 | 0.53 |
| Living part of the picture | 37% | 53% |
| Face sharpness against the still | 0.70 | 0.91 |
| Blind judges, 4 rounds x 5 shots | 0 wins | 20 wins (last round: 2 huge, 3 clear) |

What the judges still see: closed lids (2 to 3 frames) and hands that do little. Their scores for the winner: acting 5 to 8, cleanness 5 to 7 of 10
(the old move is cleaner, 7 to 8, because nothing happens). That is not feature film yet; beat it with the next change.

## Limits (honest)
- He does not talk. Voice over his face = narrator. A talking mouth is still `talk` or a HeyGen hook (section 1 of `VIDEO-PLAYBOOK.md`).
- He acts inside the drawn pose: head turns a few degrees, hands sway or pump. He won't stand up or pick something up; that needs another still.
- The far eye of a near-profile still is a few pixels wide. It is fine open, less crisp in the 2-3 frames it is shut.
- `neural.py` needs the talk stack (`talk/setup.sh`) and scipy. Its cache (`~/.cache/jakerig`) dies with the container; the baked rigs are in the repo, so a build never needs it.

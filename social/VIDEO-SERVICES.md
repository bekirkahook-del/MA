# Video tools map (first drawn Dec 7, 2026; corrected Dec 31, 2026)

What we already built to make video and photo posts. Look here before building anything new. What to post is decided in `social/godsquad/VIRAL.md`, not here.

## Use these
| Job | Path | Notes |
|---|---|---|
| Any new video | `social/studio/vstudio/` (`next`, `preflight`, `plan`, `build`, `check`) | One spec in, checked mp4 out. Docs: `vstudio/README.md`, method: `studio/VIDEO-PLAYBOOK.md` |
| Same code in one file | `social/studio/videom8.py` | Run `pack` after every edit in the folders |
| Move a still | `social/studio/jakerig/` (acting), `studio/motion/` (real action), `studio/still2motion.py` (camera only) | 0 credits |
| Free lip-sync | `social/studio/talk/lips.py` | 0 credits |
| List photo post | `social/gen/listpost.js` + `mklists.py` | Every ranking carousel opens on the New York cover |
| Cover on a video or ad | `social/gen/citycover.js`, art `social/gen/city/nyc.jpg` | Same backdrop everywhere |
| State maps | `social/gen/usmap/` | Our 3D US map |
| Resume carousels | `social/gen/resumedeck.py` | Fictional person, labeled |
| Real site captures | `social/studio/sitecap.py`, `social/gen/sitevid/rec.js` | For ad videos |

## Checks before posting
| Check | Path |
|---|---|
| Video tech checks | `social/studio/vstudio/vqa.py` |
| Rubric, auto-fix | `social/studio/qa.py`, `fix.py` |
| Hook and post text | `social/studio/copygate.py` |
| Blind judge, score vs last video | `social/studio/vjudge.py`, `ratchet.py` |
| Posting times | `social/studio/slots.py`, `social/gen/check.py` |

## Voice
ElevenLabs (timings in `vstudio/voice.py`, budget in `studio/CREDITS.md`). Free: `studio/voice/kokoro_say.py`, `narrator.py`, `bluechip_voice.py`. Helpers: `speakable.py` (finance text to spoken words), `voicecheck.py` (did every word come out right).

## Older one-format engines (kept, not extended)
| Format | Path |
|---|---|
| Beat-cut ranking, hour-by-hour, typewriter | `social/gen/punch/` |
| Ranking countdown, brain teaser | `social/gen/rankvid.js`, `teaservid.js` |
| RANKED schools template | `social/studio/ranked/` |
| News reel, animated presenter | `social/gen/reel/ipo_reel.py`, `social/gen/presenter/` |
| Long YouTube, school video | `social/gen/longform/` (rules: `social/LONGFORM.md`), `social/gen/schoolvid/make.py` |

## Retired: never use
- **PS2 look:** `social/studio/ps2/`, `social/gen/jake/` (Dec 9).
- **Jake analyst series** (Dec 27): no episodes. `studio/episode.py` was its planner.
- **2D puppet mouth** (`studio/puppet.py`) and **paid HeyGen hooks** (Dec 25).

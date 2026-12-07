# Video services map (Dec 7, 2026)

Everything we built to make video, in one place. Start here before building anything new.
Rule of thumb: **new videos go through vstudio (group 1).** Groups 2-3 are older one-format engines; keep them for their format, don't add new ones.

## 1. Main service: vstudio (one spec in, QA'd mp4 out)
| Part | Path | What |
|---|---|---|
| CLI | `social/studio/vstudio/` (`plan` / `build` / `check`) | Spec -> timeline -> shots -> mix -> QA -> report |
| Engine | `vstudio/engine.py` | Parallel, cached shots; word-anchored timing |
| Graphics | `vstudio/gfx.py` | Captions + cards (hook, title, rank, text, suspense, cta) |
| Voice track | `vstudio/voice.py` | ElevenLabs alignment or whisper; pause tightening |
| QA | `vstudio/vqa.py` | 11 checks (size, fps, loudness, peak, black/frozen frames...) |
| Shot: talk | `social/studio/talk/lips.py` (+ `setup.sh`, `bench/`) | Free word-accurate lip-sync, 0 credits |
| Shot: puppet | `social/studio/puppet.py` | 2-3 stills -> talking/blinking Jake, 0 credits |
| Shot: still | `social/studio/still2motion.py` | 2.5D parallax from one still, 0 credits |
| Docs | `vstudio/README.md`, `studio/CREDITS.md`, `studio/VISUALS.md` | Prices, budget, prompt rules |

## 2. Short-form format engines (vertical 1080x1920)
| Format | Path | Voice | Notes |
|---|---|---|---|
| Punch ranking (no voice) | `social/gen/punch/punch.js` + `beat*.py` | none | Beat-synced cuts, huge type |
| Hour-by-hour story | `social/gen/punch/story.js` | none | Same beat engine |
| Typewriter list / timeline | `social/gen/punch/type.js`, `type2.js` | none | One-page lists |
| Ranking countdown | `social/gen/rankvid.js` | Piper (`gen/vo.py`) | Beat from `gen/sfx.py` |
| Quiz / brain-teaser | `social/gen/teaservid.js` | Piper | Countdown timer |
| RANKED schools | `social/studio/ranked/` | `ranked/vo.py` | HTML template + beat |
| PS2 Jake stories (3D) | `social/gen/jake/` (= `social/studio/ps2/`) | Kokoro (`studio/voice/voice.py`) | Day-in-life, brawls, Superday, Jensen |
| News reel | `social/gen/reel/ipo_reel.py` | external VO | Anthropic IPO style |
| Animated presenter | `social/gen/presenter/` (+ `nke/`, `stocks/`) | Chatterbox | 13-check `qa.py`, floor 78/100 |
| Site screen-record | `social/gen/sitevid/` (`rec.js`, `build.py`, `voiceover.py`) | `voices.json` | Phone recording of mnaprep.com |

## 3. Long-form YouTube (horizontal)
| Format | Path | Notes |
|---|---|---|
| Daily market video (3-5 min) | `social/gen/longform/render.js`, `thumb.js` | Rules: `social/LONGFORM.md` |
| School IB video (~3 min) | `social/gen/schoolvid/make.py` | Kokoro narration, lo-fi bed |

## 4. Voice (pick one, don't build another)
| Voice | Path | Cost |
|---|---|---|
| ElevenLabs (Tyler, Liam) | via MCP; timings in `vstudio/voice.py` | credits (see CREDITS.md) |
| Owner-clone narrator | `social/studio/voice/narrator.py`, `narrator2.py`, `styled.py` | free (Chatterbox) |
| Kokoro voices | `studio/voice/kokoro_say.py`, `say.py`, `voice.py` | free |
| BlueChip brand voices | `studio/voice/bluechip_voice.py`, `humanize.py` | free |
| Piper (old) | `social/gen/vo.py`, `vo.js` | free |
| Helpers | `studio/voice/speakable.py` (finance text -> spoken), `voicecheck.py` (whisper check) | free |

## 5. Paid outside services (credits)
| Service | Used for | Rule |
|---|---|---|
| ElevenLabs | Voice, stills (nano-banana), clips (minimax-h3) | Budget in `studio/CREDITS.md` |
| HeyGen avatar | Talking Jake **hook only** (first 3-5 s) | ~300 credits/s |
| vidIQ | Backup voiceover, Pexels b-roll | small plan |
| Metricool | Scheduling/posting | `social/DAILY.md` |

## 6. QA + fix gates (run before posting)
| Gate | Path | Checks |
|---|---|---|
| vstudio QA | `vstudio/vqa.py` | Video tech checks |
| Rubric robot | `social/studio/qa.py` | RUBRIC.md robot items |
| Fix Bot | `social/studio/fix.py` | Auto-fix loudness etc. |
| Copy Gate | `social/studio/copygate.py` | Post text rules |
| Slot Bot | `social/studio/slots.py`, `social/gen/check.py` | Posting times, 6/day |
| Presenter QA | `social/gen/presenter/qa.py` | 13 checks |

## 7. Ideas, scripts, tracking (bots)
| Job | Path |
|---|---|
| Trend radar (free, yt-dlp) | `social/studio/radar.py` -> `social/radar/` |
| Competitor outliers | `social/studio/scout.py` |
| Script outlines (5 families) | `tools/bots/mk{ranked,league,market,character,tiered}script.mjs` |
| Style rotation / streak / log | `tools/bots/stylerotation.mjs`, `videoperday.mjs`, `videolog.mjs`, `dailymix.mjs` |
| Hook winners / stats | `tools/bots/hookstats.mjs`, `social/gen/stats.py` |
| TikTok cap | `tools/bots/capgate.mjs` |

## 8. Asset library (reuse = 0 credits)
- `social/vid/lib/jake/` 15 stills + melt clip · `lib/puppet/b1/` puppet set · `lib/talk/` HeyGen hooks · `lib/sfx/` music + 7 SFX
- Per-day builds: `social/vid/<date>/`

## Not video (stills / carousels)
`social/gen/render.js`, `tabledeck.js`, `bluechip.js`, `hookslide.js`, `oddq.js`, `aesthetic.js`, `ig.py`, `pinfit.py`.

## Known overlaps (cleanup list)
- `social/gen/jake/` and `social/studio/ps2/` are the same engine twice. Synced Dec 7 (studio copy was missing the finance-bro tee rule). Keep `gen/jake` as source; copy to `studio/ps2`.
- 6 voice paths and 6 QA scripts. New work: vstudio voice + `vqa.py` + `studio/qa.py`.
- Older format engines (group 2) could become vstudio card types over time.

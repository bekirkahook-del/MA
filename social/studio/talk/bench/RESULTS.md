# Lip-sync benchmark (Dec 7, 2026): JoyVASA vs ours (`lips.py`) vs HeyGen

Same voice line, same still (`lib/puppet/b1/closed_aligned.png`), scored by `lips.py eval`
(lip opening measured from face landmarks on every frame, scored against the ElevenLabs word timings).
Side-by-side: `hook-compare.mp4`.

## Test 2: Big East hook, 4.1 s ("The Big East is a basketball conference. But how good are its business schools?")
| Engine | Follows loudness (corr) | Sync lag | Vowel opening | Mouth motion | Jitter | B/M/P contrast | Cost |
|---|---|---|---|---|---|---|---|
| JoyVASA | 0.34 | +3 frames (120 ms late) | 0.09 | 0.072 | 0.029 | 0.91 | 0 |
| Ours v1 (frame labels) | 0.53 | 0 | 0.24 | 0.109 | 0.069 | 0.57 | 0 |
| **Ours v2 (dominance coarticulation)** | **0.58** | **0** | **0.25** | 0.120 | **0.049** | **0.85 (90% of B/M/P frames sealed)** | **0** |
| HeyGen avatar6-turbo | 0.55 | 0 | 0.16 | 0.126 | 0.048 | -0.18 | 1,515 credits |

## Test 1: "Big East business schools. Ranked. Let's go!", 3 s (first version of ours)
| Engine | Follows loudness | Vowel opening | Mouth motion |
|---|---|---|---|
| JoyVASA | -0.17 | 0.19 | 0.094 |
| Ours (v1, lip 1.0) | 0.57 | 0.18 | 0.065 |
| HeyGen | 0.53 | 0.22 | 0.132 |

## Speed (CPU, 4 cores, Xeon with AMX)
| | per 1 s of video |
|---|---|
| JoyVASA (stock) | ~85 s |
| Ours, bf16 on AMX | **44 s** |

## Reading it
- v2 (Dec 7 evening): ties HeyGen on smoothness (0.049 vs 0.048) and beats it on every lip number: follows the voice 0.58 vs 0.55, seals 90% of B/M/P frames vs HeyGen's 30%, opens vowels wider.
- Ours matches HeyGen on sync (0 lag) and on following the voice, opens wider on vowels, and is free.
- JoyVASA's mouth runs 120 ms late and barely opens (0.09).
- Still behind HeyGen: jitter (0.069 vs 0.048) and no hand gestures. B/M/P numbers rest on 2-4 frames per test, so they are noisy.

## v3 (Dec 7, late): copy HeyGen (Bekir: "the mouth and eyes are still off", "compare to heygen to copy")
- Source still = a HeyGen frame of Jake with mouth closed and eyes open (`lib/puppet/b1/heygen_rest.png`), not the startled-smile still.
- Mouth = HeyGen's measured shapes as-is (absolute), not layered on a smile; vowels emphasised (open x1.35, round x1.2).
- Eyes, brows, head = motion bank recorded from HeyGen's footage (real glances, brow raises, blinks), not JoyVASA.
| | Ours v3 | HeyGen |
|---|---|---|
| Follows voice | 0.55 | 0.55 |
| Sync lag | 0 | 0 |
| Vowel opening | 0.36 | 0.16 |
| B/M/P sealed | 80% | 30% |
| Smoothness (jitter) | 0.056 | 0.048 |
Face-only side by side: `hook-compare-face.mp4`.

## SyncNet verdict (Dec 8): the research-standard lip-sync judge (LSE-C higher = better, LSE-D lower = better)
Same 4.1 s Big East hook, same voice. Measured with `sync_score.py` (SyncNet v2 + S3FD, as in the Wav2Lip/LatentSync papers).
| Engine | LSE-C | LSE-D | offset | Cost | CPU time |
|---|---|---|---|---|---|
| **HeyGen avatar6-turbo** | **7.59** | **8.86** | -1 | 1,515 credits | n/a |
| Ours v3 + LatentSync 1.5 (1 pass) | 5.98 | 9.50 | 0 after 3-frame fix | 0 | ~11 min |
| Ours v3 + LatentSync 1.5, frozen-mouth base, guidance 2 | 5.37 | 10.30 | 3 | 0 | ~11 min |
| Ours v3 + LatentSync 1.5, 2 passes | 5.23 | 10.12 | 2 | 0 | ~22 min |
| JoyVASA | 5.14 | 10.37 | 2 | 0 | ~6 min |
| Ours v3 (lips.py alone) | 2.18 | 14.32 | 1 | 0 | ~3 min |
| LatentSync 1.6 (512 px) | not finished: ~20 min per 16 frames on this CPU, too slow to use |

Reading it: the earlier homemade metrics (mouth opening vs loudness) were misleading. SyncNet judges whether the mouth SHAPE
matches the sound: our viseme engine scores 2.18. Best free result is 5.98 (our engine + LatentSync), still 1.6 below HeyGen.

# ZERO-CREDIT RULE (Bekir, Dec 8, 2026: "use no money or outside credits build out the code urself")
**Supersedes every tier/budget line below.** No ElevenLabs, HeyGen, Veo, Higgsfield, vidIQ or any other paid generation.
Every new video is made by our own code on our own CPU: stills (local open-weight image model), animation (`ltx_i2v.py`,
`animate.py`), finishing (`polish.py`), music (reuse what we already own, or local generation), judging (`vjudge.py`).
Already-paid assets (Jake stills, HeyGen hook, music beds) may be reused; nothing new is bought.
**Exception (Bekir, Dec 10: "no use eleven labs for voice"): voiceovers ARE made with ElevenLabs TTS, 1 take.**
**Minimize it (Bekir, Dec 10: "minimize credits on eleven labs"):** cost is ~1 credit per character on EVERY
model in our flow (measured Dec 10: multilingual v2 383/348, flash v2.5 291/347 for 291/347 chars; flash is NOT cheaper
here). So the levers are: script <= ~300 characters (20-25 s), `generations_count: 1`, `estimate_only` first, never
regenerate to fix timing (tighten pauses locally with vstudio), reuse lines instead of re-voicing.
(it's a subscription, not per-use credits).

# ElevenLabs credit plan (Dec 7 – Dec 30, 2026)

Start: **108,746 credits left** (Creator plan, 242,266/month, resets Dec 30). Target: 2 videos a day = ~46 videos.
108,746 ÷ 46 = **~2,360 credits per video on average.** Full animation (~26K a video) can't fit, so the plan has to run on reuse.

## Prices (measured Dec 7)
| Item | Credits |
|---|---|
| Animated clip, minimax-h3 768p 6 s, from a still | 2,181 |
| Talking head, HeyGen avatar6-turbo (still + voice) | ~300/s, billed in ~5 s blocks: 3 s = 909, 4.1 s = 1,515 |
| Still, nano-banana 9:16 2K, with Jake reference | 458 |
| Voiceover, multilingual v2, ~550 characters, 1 take | ~530 |
| Sound effect | 2–10 |
| Music bed, 45 s | 675 (have one, reuse) |
| Animated clip, text only, 2K | 3,939 (never) |
| Seedance clip | ~16,800 (never) |

## Free assets already owned (reuse first, cost 0)
- 13 animated Jake clips: close laptop, dozing + buzz, panic, eye twitch, tower of slides, window, energy-drink dinner, 4am buffering, send slam, hopeful phone, melt off chair, floor deadpan, paper snow. (`social/vid/2026-12-07/quickq/ai/`, melt in `social/vid/lib/jake/`)
- 21 Jake stills + 5 sports-desk stills (`social/vid/lib/jake/`, `social/vid/2026-12-07/bigeast/stills/`)
- Music bed + 9 sound effects (`social/vid/lib/sfx/`)

## The budget
| Period | Budget | What it buys |
|---|---|---|
| Dec 7 (today) | 3,000 | Big East: Liam VO + 1 animated clip for the #1 reveal (stills already made) |
| Dec 8–14 | 28,000 | 14 videos: 2 hero + 12 light |
| Dec 15–21 | 28,000 | 14 videos: 2 hero + 12 light |
| Dec 22–28 | 28,000 | 14 videos: 2 hero + 12 light |
| Dec 29–30 | 9,000 | 4 videos: 1 hero + 3 light |
| **Reserve** | **12,700** | Fixes and retakes only. Never spent on new videos. |
| **Total** | **108,700** | |

- **Hero video (~6,500):** Jake story. 2–3 new animated clips (hook + punchline + 1) + reused library clips + 1 voice take + up to 2 new stills.
- **Light video (~1,000–1,500):** RANKED / news / explainer. Our own graphics + reused animated clips + local motion on stills + 1 voice take. At most 1 new still. No new animated clips.

## Talking Jake (Dec 7, Bekir: "HeyGen looks good")
- HeyGen talking head goes on the **hook only** (first 3-5 s, where people decide to swipe). Keep the hook line under 5 s, ~1,500.
- Everything after the hook: vstudio `talk` shots = free engine (lips.py calm motion + body 0.4 + LatentSync mouth, SyncNet ~6.1 vs HeyGen 7.6, ~3 min CPU per talking second) or voiceover over graphics. Never a silent on-camera Jake while his voice plays.
- Bekir Dec 8: "pick best and cheapest option" -> this hybrid, ~2,000 credits a video (voice ~500 + hook ~1,500).
- Full talking-head videos (~300/s) only if the plan is upgraded; that's Bekir's call.

## Safety rules (every build)
1. **Check the balance first** (`account_get_usage`). If the balance is below what's left in the plan for the rest of the month, switch that day's videos down a tier.
2. **Estimate before every paid call** (`estimate_only`). Anything over 3,000 in one call needs a reason in the ledger.
3. **Daily cap 4,000** (a hero day can borrow from the week, never past the weekly total).
4. **Hard floor: stop at 15,000 left.** Below that, only voice for already-planned videos; nothing new.
5. **1 take, not 2.** Voice and images: `generations_count: 1`. Retake only a line or clip that fails the check, max 1 retake.
6. **Storyboard with stills first** (cheap), check them, *then* animate only the 2–3 shots that matter most.
7. **Never** text-to-video, 2K/4K video, Seedance, or 16:9 then crop.
8. **Reuse beats new:** search the library before generating any shot.
9. **Log every spend** in `social/studio/credits-ledger.md` (date, item, credits, balance after).

## If more credits are needed
- ElevenLabs Pro or Scale would let every Jake video be fully animated (~26K each). This is a purchase, so it's Bekir's call.

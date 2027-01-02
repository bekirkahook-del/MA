# 3D visuals on a budget (Dec 7, 2026)

Goal: Pixar-level 3D characters, 2 videos a day, inside the ElevenLabs Creator plan (~242K credits/month).

## Prices measured Dec 7 (ElevenLabs credits)
| Asset | Credits | Use |
|---|---|---|
| Still, nano-banana-2.1, 9:16 2K, with Jake reference | **458** | most shots |
| Still, nano-banana-2.1, 16:9 1K | 305 | not for vertical |
| Video, minimax-h3, 480p 5 s | 1,515 | drafts only (too soft) |
| Video, minimax-h3, 768p 5 s, from a still (start frame) | **1,818** | 1 "money shot" per video, max; full-body action only (Dec 25) |
| Video, minimax-h3, 768p 6 s, from a still (start frame) | **2,181** | same rule; 5 s is enough |
| Video, minimax-h3, 2K 5 s, text only | 3,939 | never (pricey, wrong aspect, garbled text) |
| Video, seedance-2.5 | ~16,800 | never |

## The pipeline (5x cheaper than all-video, sharper too)
1. **Character lock:** every still is generated with `social/vid/2026-12-07/jake-ref.png` wired in as the reference image. Same face every shot, no rerolls.
2. **Stills, not clips:** 6-8 stills per video at 9:16 2K (458 each). A 2K still is sharper than any 768p clip.
3. **Motion locally, 0 credits:** `python3 social/studio/still2motion.py still.png shot.mp4 --dur 3 --move push|pull|pan-left|pan-right --punch-at 1.2 --shake 0.3`
   - cuts the character out (rembg), inpaints him out of the set (OpenCV), moves the 2 layers at different speeds = 2.5D parallax
   - camera push/pull/pan, comedy punch-in on a beat, shake, and a breathing character so nothing looks frozen
4. **One money shot:** the punchline only, as a 768p image-to-video from its still (2,181). Skip it on days the budget is tight.
5. **Reuse library:** keep every good still in `social/vid/lib/jake/` (shocked, facepalm, melting, celebrating, coffee, suit, phone). Reused reactions cost 0. After ~2 weeks most episodes need only 3-4 new stills.

## Budget per day
| Video | New credits |
|---|---|
| Jake episode: 7 stills + voice | ~3.7K |
| Jake episode + money shot | ~5.9K |
| RANKED / news (our graphics + 1-2 stills + voice) | ~1.3K |
| **Day (2 videos)** | **~5-7K → ~120-170K a month** |

## Prompt rules (stills)
- Always: "Same character as the reference (same face, hair, navy hoodie, Pixar-style 3D). Vertical 9:16."
- Always: "No readable text anywhere; posters are abstract art; book spines blank." AI text comes out garbled (Dec 7 tests showed "MOPJ GPERE", "The Cradetiamn"). Real text goes on top as our own graphics.
- Bright, colorful, one clear action, comedic acting. Subject fills 40-60% of frame.
- Check every still at full size before animating: hands (5 fingers), no stray limbs, no text.

## Talking puppet (Dec 7): `social/studio/puppet.py`
- One shot = 3 stills: mouth open (base), mouth closed, eyes closed. Make the 2 variants as edits of the base ("identical image, only change X"), nano-banana-2 lite = 309 each. Reuse the set for every video at that location.
- `python3 social/studio/puppet.py out.mp4 --open a.png --closed b.jpg --blink c.jpg --audio vo.mp3 [--dur 3] [--punch-at 1.4]`
- Lip flap follows voice loudness, hard-cut blinks every 2-4.5 s, breathing + nod on speech, inpainted background parallax, camera push. Any length, 0 credits.
- Edits can come back reframed (16:9, zoomed); the program re-aligns on the character's body, so that's fine. Sets live in `social/vid/lib/puppet/<name>/`.

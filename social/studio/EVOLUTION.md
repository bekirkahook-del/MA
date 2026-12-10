# Evolution log: what got better with each video

Standing order (Bekir, Dec 8): "u need to be constantly evolving that code with each video to make the vids better
over time". One row per change. Measure before and after on the same test line (see VIDEO-PLAYBOOK.md section 5).

| Date | Video | Change | Before -> after | File |
|---|---|---|---|---|
| Dec 7 | quickq | Liam voice, animated clips instead of meshed stills | Bekir: "make the video actually animated" | quickq/build.py |
| Dec 7 | puppet test | 2D puppet rig (mouth flap, blinks, breathing) | rejected: "horrible" | studio/puppet.py |
| Dec 7 | Big East v1 | vstudio: spec -> finished video, word anchors, cached parallel shots, 11 QA checks | 207 s cold build, 67 s cached | studio/vstudio/ |
| Dec 7 | Big East v3 | no silent on-camera Jake: voiceover over broadcast cards | fixes "mouth movement is gone" | bigeast/liam/spec.json |
| Dec 7 | Big East v4 | free local talking engine (JoyVASA + LivePortrait, safe-load patch) | 0 credits talking shots | talk/setup.sh |
| Dec 7 | Big East v5 | lips.py: word-accurate visemes learned from HeyGen Jake, bf16 AMX | 85 -> 44 s CPU per video second | talk/lips.py |
| Dec 7 | Big East v6 | dominance coarticulation, body.py layer | jitter 0.069 -> 0.049 | talk/lips.py, vstudio/body.py |
| Dec 7 | Big East v7 | copy HeyGen: HeyGen rest frame source, absolute mouth shapes, HeyGen motion bank | fixes "mouth and eyes still off" | talk/lips.py |
| Dec 8 | Big East v8 | LatentSync 1.5 on CPU (bf16, 48-frame chunks, <10 GB) redraws mouth; SyncNet scorer | SyncNet LSE-C 2.18 -> 6.10 (HeyGen 7.59) | talk/latentsync_cpu.py, talk/sync_score.py |
| Dec 8 | Big East v8 | calmer head 1.0 -> 0.45, body 1.0 -> 0.4, camera drift 6 -> 2 px | LSE-C 5.98 -> 6.10 | talk/lips.py, vstudio/engine.py |
| Dec 8 | Big East v8.1 | motion-interpolated 30 fps instead of repeating frames | frozen frames ~20% -> ~4% | vstudio/engine.py |
| Dec 8 | Big East v8.2 | eased head-motion turnarounds (no snap at bank bounce) | smoother turns | talk/lips.py |
| Dec 8 | Big East v8.3 | bug: engine forced pose 1.6 over lips.py default | head speed 9.5 -> 2.4 px/frame (HeyGen 2.6) | vstudio/engine.py |
| Dec 8 | Big East v8.3 | hook "Guess which?" | copygate hook 3/5 -> 5/5 | bigeast/liam/spec.json |
| Dec 8 | NYC reel | vjudge.py: standard judges for any clip (MUSIQ, TOPIQ, own-motion, warp error) | can now prove "better" for animation like SyncNet does for lips | studio/vjudge.py |
| Dec 8 | NYC reel | animate.py rig: all faces alive (LivePortrait + HeyGen bank), depth 3D camera, breathing, fx | still -> living shot, 0 cr; own-motion 0.46 (Veo 1.23) | studio/animate.py |
| Dec 8 | NYC reel | ltx_i2v.py: free generative image-to-video on CPU (LTX 2B distilled + latent upscaler) | own-motion 1.29 vs Veo Lite 1.23, 0 vs 727 cr | studio/ltx_i2v.py |
| Dec 8 | NYC reel | polish.py: Real-ESRGAN x4 + 24 fps | Veo raw TOPIQ 0.465 -> 0.571; ours 0.477 -> 0.571 | studio/polish.py |
| Dec 8 | NYC reel | montage.py: voice-less beat-cut reels with typed caption + loop | new format, no voice clock needed | studio/vstudio/montage.py |
| Dec 8 | zero-credit rule | stills.py: our own Jake stills (SDXL + LCM 8 steps + IP-Adapter scene + face refs from lib/jake-face) + Real-ESRGAN | 0 cr vs 458/still; ~2 min CPU; TOPIQ 0.53 (nano-banana 0.60); hires img2img pass measured worse (0.49), left off | studio/stills.py |
| Dec 9 | recruiting (film rework) | flux_stills.py: FLUX.1-schnell (Apache-2.0) GGUF Q5 on CPU, 4 steps, ~5 min/still | Bekir: v2 "looks very bad"; real night lighting, composition, no duplicates vs SDXL | studio/flux_stills.py |
| Dec 9 | recruiting (film rework) | jake_face.py: id score (CLIP ViT-H vs Jake refs), redraw ONLY Jake's face (SDXL inpaint + IP face), match scene light, dupe check | Jake id 0.78 -> 0.83; banker no longer gets Jake's face | studio/jake_face.py |
| Dec 9 | recruiting film v1 | vjudge: + LAION aesthetic (MUSIQ/TOPIQ reward bright daytime, Bekir doesn't) | aesthetic v2 5.45 -> film 5.67 (NYC paid stills 5.72) | studio/vjudge.py |
| Dec 9 | recruiting film v1 | story/text review per still before animating; gibberish neon letters inpainted out with SDXL | 3 of 6 stills redone (glasses leak, wrong story beat, fake letters) | recruiting-film/ |
| Dec 10 | NYC deal week | bestof.sh + shotscore.py: 3 stills and 2 animated takes per shot, auto-ranked (LAION aesthetic + CLIP scene match + Jake id min-over-frames + dupes + fake-text + flicker); losers never reach Bekir | Bekir: "u are not on extra effort for this"; e.g. off-script still scored 8.2 vs on-script 10.1 | studio/bestof.sh, studio/shotscore.py |
| Dec 10 | NYC deal week | FLUX img2img from the paid NYC stills (owned, reuse = 0 cr): keeps that look + Jake | Jake id 0.86 (vs 0.79-0.83 from scratch) | studio/flux_stills.py --init |
| Dec 10 | NYC deal week | montage film grade (contrast curve, +8% sat, soft vignette) | LAION aesthetic 5.72 -> 5.82 on NYC v3 | studio/vstudio/montage.py |
| Dec 10 | NYC deal week film | flawcheck.py: Florence-2-large OCR finds FLUX's fake signage (tesseract could not), SDXL inpaints it out; CLIP flags photoreal faces next to cartoon Jake | stills with gibberish letters / real-looking crowds rejected before animation | studio/flawcheck.py |
| Dec 10 | NYC deal week film | idlock.py: Jake's face from the still re-rendered with the take's head pose + expression (LivePortrait), fades out on big head turns, light shift only | LTX takes that lost his face kept (s02 0.869, s05 0.848); raw vs locked both scored, best kept | studio/idlock.py |
| Dec 10 | NYC deal week film | director.py: shot list in, finished shots out (stills -> gates -> rank -> LTX takes -> idlock -> score -> rig fallback -> polish -> review sheet) | Bekir: "code out an algorithm ... no flaws ... pixar style"; 15 shots, 0 cr | studio/director.py |
| Dec 10 | NYC deal week film | shotscore blob gate: share of frame that had detail in frame 0 and turns flat + recoloured (morph blob) | s13 paper sheet 0.107 vs clean shots 0.00-0.05; warp missed it (3.2) | studio/shotscore.py |
| Dec 10 | NYC deal week film | vstudio 24 fps + film grade on clip shots + card_doc (nature-doc title card) + ElevenLabs VO | voiceover back in (Bekir: "no use eleven labs for voice") | studio/vstudio/ |
| Dec 10 | NYC deal week film | vstudio loudness: one-pass loudnorm + alimiter (auto-level!) landed -15.1 LUFS; now measured and trimmed, limiter level=0 | -15.1 -> -14.0 LUFS, TP -2.6 dB | studio/vstudio/engine.py |
| Dec 10 | NYC deal week film | review by eye overruled the gates 4x: s13 airborne paper (3 LTX seeds), s14 sunset sky at 4 AM, s15 lamp vanished, s13 page became a block -> rig / hand pick | final footage LAION 6.05 vs NYC v3 5.66 / paid v1 5.84; flicker 2.64 vs 3.77; frozen 0.5% vs 12.3% | film/ |
| Dec 10 | Ep 2/3 rework (Bekir: Ep 1 "60/100", "u use two different jakes", "his face is always lagging") | One Jake: canonical refs = the 8 paid NYC stills; every Jake shot from an owned still (direct/crop or img2img <= 0.6); gate 0.86 (owned 0.96+, regenerated s12/s14 0.78-0.84 = the "other Jake") | Ep 1 regenerated shots scored 0.78-0.84; Ep 2/3 plans: 0 regenerated Jakes | studio/jake_face.py, studio/director.py |
| Dec 10 | same | Face lag: idlock face paste and LivePortrait faces off by default; acting comes only from LTX (whole-frame coherent), 3 seeds per Jake shot, raw takes gated >= 0.84 | lag source removed, not patched | studio/director.py |
| Dec 10 | same ("make them faster to produce") | polish SR from 540 px (--pre 540) | 13.3 -> 2.8 min/shot, LAION 6.64 -> 6.73 | studio/director.py |
| Dec 10 | same | episode.py: plan.json -> shots.json + spec.json; frames from the tightened voice; rejects Jake shots without an owned still and out-of-order anchors | episode setup ~40 min by hand -> 1 command | studio/episode.py |
| Dec 10 | Ep 2-5 | LTX keyframe pinning: owned Jake still = first + last frame (`--end same`) | Ep 2 s01: id 0.879, warp 0.34, steady camera vs unpinned take that drifted | studio/ltx_i2v.py, studio/director.py |
| Dec 10 | Ep 4 (what we do) | sitecap.mjs: real phone screens of mnaprep.com (app tabs + tools) + episode.py screen shots | 6 product shots in ~1 min, 0 renders, nothing invented | studio/sitecap.mjs, studio/episode.py |
| Dec 10 | Ep 2-5 ("make them faster") | refine pass (1024 px) only on Jake shots; other shots base 512 px -> polish | ~20 -> ~7 min per supporting take; after polish only slightly softer (A/B on Ep 2 s01, same seed) | studio/director.py |
| Dec 10 | same | early-stop: pinned Jake takes stop at the first clean pass (id >= 0.86) | saves one ~20 min take per Jake shot | studio/director.py |
| Dec 10 | Ep 2 review | pin-by-default for EVERY shot (still = first + last keyframe); action shots opt out ("end": "") or get a custom end keyframe (s04: same still with a shadow painted on = shadow falls and stays) | unpinned: MD's folder vanished, crowd hands morphed, shadow lifted again | studio/director.py |
| Dec 10 | Ep 2 s10 (Bekir: "lagged eyes??") | (1) pinned takes snap back to the end keyframe in their last ~10 frames: render 35% longer, keep the first frames; (2) LTX turned Jake's hazel-green eyes blue: "hazel-green eyes" in every Jake prompt, "blue eyes" in the negative; per-shot jake_gate for squint/wink acting | eye pop + colour change removed at the source; a still-side iris recolour was tried and dropped (it stained the eye whites) | studio/director.py, studio/ltx_i2v.py |
| Dec 10 | Ep 2 | camera_push(): eased 7% push-in on takes that sit > 30% still (pinned takes can be near-frozen: s07 94%) | longest still run 0.46 s (house rule: motion every 1.5 s) | studio/director.py |
| Dec 10 | Ep 2 | card_doc fits long names to the frame width; captions "phrases" for multi-word swaps ("six fifty-eight p.m." -> "6:58 PM.") | title no longer clipped; no "6:58 fifty-eight" | studio/vstudio/gfx.py |
| Dec 10 | eyes (Bekir: "lagged eyes??", "no mistakes") | eyefix.py: Hough iris circles; moves only green/blue pixels inside both irises to Jake's amber (both irises or nothing; eye whites, pupils, skin, blue-lit faces untouched). Used on owned STILLS only (lib/jake-amber/), each checked by eye; eye-twitch left untouched (left iris not detectable) | student stills olive -> amber, 0 px changed outside the eyes; a disc/blob method was tried first and rejected (stained eye whites, grabbed eyelids) | studio/eyefix.py |
| Dec 10 | same | shotscore `eyes` gate: worst share of green/blue iris pixels; takes over 0.25 are rejected and re-rolled, never painted over | s01 green drift 0.46 fail, s10 blue 0.64 fail, s02 0.22 / s07 0.04 pass | studio/shotscore.py, studio/director.py |
| Dec 10 | same | eye prompt: "Jake has warm amber-brown eyes"; negative "blue eyes, green eyes, changing eye color" | prevents the drift at the source | studio/director.py |

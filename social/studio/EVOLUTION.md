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
| Dec 10 | GS v2 conference champs | flat `color` shots froze under long card runs (QA fail at 9.0 s, 31.2 s); CTA ignored spec lines + default said "Get the job first"; title source overflowed | frozen 2 -> 0, CTA from spec, source fits | vstudio/engine.py, vstudio/gfx.py |
| Dec 10 | APOLLO v1 Superday ad | new `sitecap.py`: live mnaprep.com captures (wall overlay + blur + floating nudges removed, JS clicks, eased 1080x1920 scroll clips, feedback-color finder) | capture 3 tries/~20 min by hand -> 1 command, 4.6 s per page; text sharpness 2.85 (blurred wall capture was unreadable) | sitecap.py |
| Dec 10 | APOLLO v1 Superday ad | bug: `clip` shots from 25 fps sources (HeyGen) were frame-repeated to 30 fps; now motion-interpolated like `talk` (auto when source fps != 30, `interp` overrides) | hook frozen frames 16.9% -> 0.0%, head jerk 11.6 -> 5.9 | vstudio/engine.py |
| Dec 10 | APOLLO v1 fix round | `sitecap.py pan --framed`: page scrolls in a window on a navy backdrop, captions sit below it; gfx captions max 820 px + 20 px left + thinner stroke (safe zone) | critic C1/C2/C4 fails (captions over page text, 93% width) -> layout clear | sitecap.py, vstudio/gfx.py |

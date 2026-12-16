# APOLLO v1 report, Sun 2026-12-13: "Jake sent a cold email to a banker and got ghosted" (gs-cold-email)

**Status: HELD, not posted.** Blind critic: 87, then 82 after the one fix round (a fresh critic each round). The rule is under 100 = no post.
Hosted file: none (not uploaded). Post ids: none. Planned slot was 12:00 PM ET (TT carousel 1:00 PM, IG 1:35 PM, both more than 45 min away).

## Made
33.6 s Pixar ad for /tools/networking-email-generator/:
- HeyGen talking hook (dorm-panic-facecam, 4.2 s; reframed 1.2x tighter, bottom darkened), hero "0 replies." at 170 px.
- 6 new nano-banana stills: cringe-laptop-email, send-proud-dorm, facepalm-dorm-night, empty-inbox-slump (+ `-lit` brightened copies), ghosted-stare-dorm (tumbleweed), smug-typing-again (+ blurred CTA copy).
- Real screen recording (sitecap `rec`): types Jake, Kevin, Ohio State, Goldman Sachs, picks "They went to my school", scrolls the 4 live messages ("My name is Jake... Hi Kevin"), types a detail.
- Hero "4 / ready-to-edit messages" card, 3.2 s CTA "Don't Dear-Sir-or-Madam Kevin. / mnaprep.com / free to start".

## QA
| Check | Result |
|---|---|
| vstudio QA (incl. new picture-band freeze check) | ALL PASS, -14.0 LUFS, TP -3.3 |
| Whisper match | 1.0 |
| Critic round 1 | 87: page intro claim "most students get their first interview" on screen (A2), cut-out halo + garbled poster + smeared hand (C3), form name "Alex" vs Jake (F1), small hero numbers, hook line shown before spoken, dark shots, empty navy band |
| Critic round 2 | 82: "4" card slices capture text (C1), capture clips lines at its bottom edge (C2), orphan caption "To" (C4), typed detail "your club talk" is generic (F1), no music bed |

## Round-2 misses (for ZEUS/HEPHAESTUS)
1. **Music bed is not audible between lines.** Measured: -41 dB at 1.0 s, -51 dB at 16.9 s, -44 dB at 30.0 s, but -17 dB on the end card. The engine's sidechain duck (threshold 0.03, release 350 ms) holds the music down through short gaps. Fix in engine.mix_audio: a floor (mix an unducked copy at about -24 dB) or a higher threshold/faster release. This hit Dec 11-13.
2. Center cards over a capture slice the page text: put hero cards over blank space (a `color` shot) or in the band under the window.
3. Captions must not end a chunk on a sentence-start word ("or Madam." To): chunk at sentence ends.
4. Typed demo details must be concrete and fit the story (use the page placeholder pattern: "the deal your group worked on").
5. Capture window must not clip a line at its edge where the action is (firm field, the live "I was especially interested in..." line).

## Credits
1,869 ElevenLabs (voice 196, HeyGen 757, 6 stills 916 at 50% MCP price), in credits-ledger.md.

## Code improvements today
vqa picture-band freeze check; sitecap `frame --push` + typing `delay`; JS-stepped scrolls; gfx hook `y`/`sizes`, `under` chip zone; engine `music.skip`.


## Backlog post on Bekir's direct request (Dec 15, 7:30 PM ET)
Bekir: "space these out for every 3 days post one". Final build re-hosted (Higgsfield 11b6ba8a...). Scheduled 2026-12-27 2:00 PM ET, AI labels on. Metricool: TikTok 470395231, IG Reel 470395375, FB Reel 470396393. Verified PENDING.

# APOLLO v1 report, Mon 2026-12-14: "Jake got asked where LBO returns come from and said vibes" (gs-lbo-drivers)

**Status: HELD, not posted.** Blind critic: 82, then **95** after the one fix round. The rule is under 100 = no post.
Hosted file: none. Post ids: none. Planned slot 12:00 PM ET was clear (TT carousel 1:00 PM, IG 1:35 PM).

## Made
33.9 s Pixar ad for /tools/lbo-calculator/:
- HeyGen talking hook 2.3 s (dorm-panic-facecam, 1.2x tight, bottom darkened), hook card under the chin matching the voice word for word.
- New still lbo-vibes-shrug; reused ghosted-stare-dorm, smug-typing-again, send-proud-dorm-lit, blurred smug CTA plate.
- Real screen recording: inputs, exit multiple typed 10 -> 12, live IRR 24.8% / MOIC 3.03x, gain breakdown bars tapped on each driver word. Chips: "IRR 19.6% -> 24.8%", "$469M / $294M / $253M" per driver (all recomputed by the critic from calc()).
- CTA: Comment "PREP" for the course / mnaprep.com / free to start.

## QA
| Check | Result |
|---|---|
| vstudio QA incl. picture-band freeze | ALL PASS, -14.1 LUFS, TP -3.7 |
| Whisper | 1.0 (word for word) |
| Music bed in gaps | about -28 to -33 dB (Dec 13 was -41 to -51) |
| Critic round 1 | 82: hook card wording != voice, caption over the URL pill at 8.0 s, ghost outline on the blurred CTA plate (cutout), Jake facing camera frozen during "Comment PREP", chip over hands |
| Critic round 2 | 95: C3 only, a hard-edged blur patch on send-proud-dorm-lit (my Dec 13 poster blur) slices the back of Jake's head at 26.4-30.8 s |

## Lessons (for ZEUS/HEPHAESTUS)
1. **Never box-blur a region of a still to hide text.** It leaves a hard rectangle the critic calls a glitch. Regenerate or crop instead. `send-proud-dorm-lit.jpg` has this defect: do not reuse it (use `send-proud-dorm.jpg` brightened whole-frame).
2. 5x-bar misses still open: payoff after 1.5 s (put the punchline shot or text in second 1), hero numbers under 140 px in the 'under' chip band, a short bed dip at 11.6-12.3 s (raise `music.floor` to ~0.3).
3. Script polish: introduce "the interviewer" before "He nodded"; avoid "on ... on".

## Credits
805 ElevenLabs (voice 198, HeyGen 454, 1 still 153 at 50% MCP price), in credits-ledger.md.

## Code improvements today
engine: music `floor`; caption chunker ends a sentence on a closing quote; card guard (to must follow from).


## Backlog post on Bekir's direct request (Dec 15, 7:30 PM ET)
Bekir: "space these out for every 3 days post one". Final build re-hosted (Higgsfield 82af32c2...). Scheduled 2026-12-18 2:00 PM ET, AI labels on. Metricool: TikTok 470393664, IG Reel 470393713, FB Reel 470393761. Verified PENDING.

# APOLLO V1 (built Dec 25 as the D-1 buffer for Dec 26): "11% to 28%. One change. Guess what?" (critic 82, posts Dec 26 12 PM)

- Dec 25 was a backlog day (ZEUS: all 4 slots full), so APOLLO built the Dec 26 V1 a day early, per the brief.
- Facts: re-ran the page's own calc() (tools/lbo-calculator) at default inputs: debt 0x -> MOIC 1.72x / IRR 11.5%; 5x -> 2.45x / 19.6%; 7x -> 3.41x / 27.8%. Capture (cap/lbo.json) shows the live readout flip from 11.5% / 1.72x to 27.8% / 3.41x.
- Built with videom8 (Living Jake), 26.4 s, QA ALL PASS except an OCR false positive under the end card ("Level one," is hidden by design).
- Blind critic: **82 PASS** (2 over the bar). Fails: A1 "eleven percent" spoken/shown vs the 11.5% the capture shows; C4 highlight word ate the following space ("smallercheck"), "3.4x Less equity" chunk; D1 "mnaprep" heard as "Miniprep"; F1. Caption copy uses 11.5% -> 27.8% so the post text is exact.
- Posted: TikTok 485835219 Dec 26 12:00 PM, IG REEL 485963238 + FB REEL 485968236 12:10 PM (AI labels, utm gs-lbo-debt, bluechipfinancial line added). Higgsfield 7d90d023. Two worker restarts during scheduling (8.5 h, 2 h); slot never at risk because the build was a day early.
- Credits: Liam voice 191. 0 stills.
- Code: gfx.caption word gap = space + 8 px, so the 7 px stroke no longer swallows the space when long captions shrink. voice.SYMBOL_WORDS += "point" (Whisper writes "1.7"). videom8 repacked.
- Next time: spoken numbers must match the capture to the decimal ("eleven and a half"); end the caption chunk at a sentence stop.

## Dec 26 APOLLO run (04:5x ET)
Nothing to build: this V1 (built Dec 25) and Dec 27's V1 both verified PENDING on TT/IG/FB via getScheduledPosts. 0 credits. Code: `vstudio ahead` (shows which days still need a V1/V2). Next V1 gap: Dec 28 (no brief yet).

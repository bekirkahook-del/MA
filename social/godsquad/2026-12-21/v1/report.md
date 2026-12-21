# APOLLO V1 Dec 21: IB pay by level ad: HELD (critic 72, 72)

- Built: out/v1-ib-pay.mp4, 26.3 s, vstudio QA ALL PASS (mp4 not committed).
- Run started 4:37 AM; the worker stalled ~12 h 46 m before vo.mp3/words.json were saved, so the 12 PM slot was missed.
- Blind critic r0: **72**. Fails: A5 no fictional label on screen, C1 the $160K card and the end card over Jake's chin, C3 latte still off-model and facing camera silent, D1 "elite" heard as "the lead", E3 long dry site tour, F2 no spoken mnaprep.com/play.
- Fix round (free, spec-r0.json -> spec.json): face reframed above the cards (zoom fy 1.0), latte shot swapped for lbo-vibes-shrug, Jake reaction cut (library-phone-shock-v2 + ooh) on "managing director", "Jake is fictional · AI-generated" chip, end card "Level 1 · 5 min · free to start", hook card cut to the first sentence.
- Blind critic r1 (new critic): **72**. Fails: A1 source not named on screen (the spec's `source` field never rendered), B2 no number or big text in second 1, C2 capture window slices rows, D1 "elite" still misheard, E3 dry middle with no latte payoff, F2 no spoken site hook.
- Rule: one fix round, still under 80 = **do not post**. Not scheduled. The Higgsfield upload was never confirmed.
- Spend: Liam voice 190 + latte-apron-deadpan still 153 (305 listed) = **343 credits**, no post.
- Facts checked vs tools/investment-banking-pay/index.html: $160K median first-year analyst, 2025 survey of 866 bankers, "Real offers vary". All numbers matched in both critic passes.
- Code: hook cards hide captions by default; latte-apron-deadpan.jpg banned (off-model); text cards now render `source` as a line.
- Next time: put the number in the hook text in second 1, write the site hook into the voice line, spell "elite" phonetically, scale captures to whole rows, end on a joke callback.

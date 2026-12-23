# APOLLO V1 Dec 22: "Depreciation +$10. Cash up or down? Guess." (critic 85, posted Dec 23 9:30 AM)

- Brief: ZEUS guess-the-answer ad for the accounting interview guide; V1 moved to 2:30 PM because Bekir's tier list held 12 PM.
- Built: out/v1-dep-cash.mp4, 26.0 s, vstudio QA ALL PASS (after the whisper-matcher fix below). Capture: live mnaprep.com/guides/accounting-interview-questions/ scrolled to the $10 card (cap/guide.json).
- Fact check: guide Q&A "Depreciation goes up by $10 ... (40% tax rate)": NI -6, add back +10, cash +4. Matches script and cards.
- Blind critic: **85 PASS**. Flags fixed free before posting: end-card box empty ~3 s (word-timed reveal waited for "mnaprep"; spec `line_at` [0,0.25,0.5]); 14 px source line (shortened to "M&A Prep accounting guide (40% tax)"); fictional chip over the capture URL bar (split around the capture). Open: hook is one still for 5.5 s; Jake faces camera on "With my whole chest"; capture slices the last bullet.
- Posting: the worker stalled ~15.5 h after hosting (09:52Z -> 01:27Z), so the 2:30 PM Dec 22 slot passed. Rescheduled to the next clean slot: TikTok 481581134 Dec 23 9:30 AM, IG REEL 481587352 + FB REEL 481587548 9:40 AM (2.5 h before Dec 23's 12 PM V1). AI labels on. Higgsfield 0bf28fc5 (first PUT hit HTTP 520, re-uploaded).
- Credits: Liam voice 183. 0 stills.
- Code: voice.misheard() ignores unit words Whisper turns into symbols ($10, 40%, /play, .com) and its spellings of "mnaprep"; real mishears still caught (unit-tested down/up).

# ATHENA v2 report, Dec 13, 2026: POSTED as backlog Dec 16-20 at 9:20/9:30 PM ET (bar now 80; ids in runs.log)

**Video:** "Jake said his state school beat Cornell and got roasted" (`gs-public-top10`), 30.9 s. Planned slot 9:20 PM.
**Status:** not scheduled. Blind critic 85 -> fix round -> 87. Rule: under 100 after one fix round = do not post.
**Run note:** the worker restarted mid-run and the session sat idle ~13.6 h (05:15 -> 18:49 ET). I resumed at 18:49 and finished inside the window, but the critic bar held it anyway.
**Slot note:** tonight's queue had carousels at TT 7:15/8:20 PM and IG 7:50/8:50 PM, so 9:20 PM cleared TikTok (60 min) but not IG (30 min). A pass would have needed IG moved or skipped.

## Facts (re-read Dec 13 from the P&Q U.S. News 2027 table)
- Top 10 public: Berkeley 3, Michigan T-4, Indiana/UNC/Texas T-6 (with Cornell). 5 of 10. OK.
- **Fixed ZEUS script:** "Then Virginia at twelve, and Ohio State at fifteen" skipped Illinois (public, T-12) and Wisconsin (public, T-15). #11 is USC (private). VO now: "Then Illinois and Virginia at twelve. Ohio State and Wisconsin at fifteen."

## QA
vstudio 11/11 PASS, qa.py ALL PASS (both builds).

## Critic
- Round 1 (85): "do." caption alone; reveal shots showed horror, not vindication; repeated stills plus a tumbleweed prop; stack order.
- Fixed: phrase-merged caption, smug/proud/cheer stills on the reveals, tumbleweed still dropped.
- Round 2 (87), open: rank cards over Jake's chin on close-ups (needs face-aware card y); hook disclosure line over his hair; the 3-row tie stack is in reverse spoken order (fixed in code today: `stack_n`); the phone-glow Jake (panic-closeup-phone) is a different face model from the rest; no graphic on "two of them actually do"; Illinois card should come first.

## Credits
Voice 229 + 1 new still 229 (nano-banana-2.1 9:16 2K, 50% launch discount) = 458 of the ~1,223 V2 share.
Balance before: 85,961 left. After: ~85,503.
New lib still: `lib/jake/cheer-dorm-fistpump.jpg`.

## Post ids
none (held).

## Code improvement (vstudio)
- `gfx.py`: `stack_n` on stacked rank rows fills top-down in spoken order (row 0 on top), so a tie reads Indiana -> UNC -> Texas as voiced. Checked: row 0 bbox y 642-991, row 2 y 1150-1499.

## For HEPHAESTUS / ZEUS
- Retire `panic-closeup-phone.jpg` from the dorm set (off-model face, flagged twice).
- Lower-third and stacked cards need a face-aware y (put the card below the face box); this is the most common C1 miss across 8 held videos.

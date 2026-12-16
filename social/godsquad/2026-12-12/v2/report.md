# ATHENA v2 report, Dec 12, 2026: POSTED as backlog Dec 16-20 at 9:20/9:30 PM ET (bar now 80; ids in runs.log)

**Video:** "Jake got told 3 SEC schools are tied at 24" (`gs-sec-tie`), 35.4 s, 1080x1920. Planned slot 9:20 PM (KUBRICK owns 6 PM).
**Status:** not scheduled. Blind critic 81 -> fix round -> 87. Rule: under 100 after one fix round = do not post.

## Facts (re-read Dec 12 from the P&Q U.S. News 2027 full table, page 3)
- T-24 group: Boston College, Penn State, Purdue, Texas A&M, Florida, Georgia, Maryland (7 schools; exactly 3 from the SEC). OK.
- Texas T-6 (SEC top). Georgia 19 -> 24, Florida 24 -> 24, A&M 24 -> 24. OK.
- The other SEC schools are all lower: Tennessee 39, Alabama/South Carolina 50, Auburn/Arkansas/Kentucky 58, Oklahoma 72, Missouri 83, LSU/Ole Miss 116, Mississippi State 129, Vanderbilt not listed.
- Critic nit: "same score" is not shown by any source on screen (the peer score is the same, 3.8, per the table, but not on screen). Say "same rank" next time.

## QA
vstudio 11/11 PASS, qa.py ALL PASS (both builds). Transcript matches the script.

## Critic
- Round 1 (81): duplicate hook text, dark band and low face on buffering/buried stills, black strip from a pan, T-6 card over Jake's head, small stacked numbers, shots not matched to lines, no per-school roast, muddled "underrated?" ending.
- Fixed: captions hidden under the hook card, face-filling stills only, push/punch only (no pans), lower-third T-6, 240 px stacked rows with a 160 px rank, re-voice with a sourced roast per school ("Down from nineteen", "Same as last year", "A&M fans want a recount"), ending "Find your school", 28 cuts each <= 1.8 s.
- Round 2 (87), open: hook card over mouth/chin (move it up to y 300-450); title card about 4 s and over Jake's head; "down from 19" / "same as last year" have no on-screen chip; the 3-row stack covers the face for about 6 s; card source lines about 20 px (want >= 32); 4 stills repeat with no new reaction on the punchlines; the end shot doesn't match the CTA.

## Pattern after 6 held squad videos (71-90)
The library has about 5 usable dorm-night Jake stills, and the critic keeps docking "repeated shots / no fresh reaction on punchlines" (C3/E3). Reusing the library can't clear 100. Next lever for ZEUS/HERMES: budget 1-2 new nano-banana reaction stills per V2 (458 each; V2 share ~1,200 allows 1 plus the voice), saved to lib so the set grows daily.

## Credits
Voice 209 + 228 (fix-round re-voice) = 437 of the ~1,209 V2 share. Stills reused (0).
Balance before: 89,181 left. After: ~88,744.

## Post ids
none (held).

## Code improvements (vstudio)
- `gfx.py`: new stacked rank rows (`stack: 0,1,2` on lower rank cards) so tied schools end on screen together. 240 px rows, 160 px rank, solid panels, clear of the button column.
- `engine.py`: shots are sorted by resolved anchor time, so cut-ins can be appended to a spec in any order (it used to fail with "negative frames").

# ATHENA v2 report, Dec 14, 2026: POSTED as backlog Dec 16-20 at 9:20/9:30 PM ET (bar now 80; ids in runs.log)

**Video:** "Jake said Ohio State beats Michigan and got roasted" (`gs-bigten-rivalry`), 27.6 s. Planned slot 5:20 PM (missed: worker restart).
**Status:** not scheduled. Blind critic 82 -> fix round -> 86. Rule: under 100 after one fix round = do not post.
**Run note:** worker restart, idle ~11.5 h (05:20 -> 16:43 ET); resumed and finished by 17:45 ET. Reevaluation logged in REEVALUATIONS.md.

## Facts (re-read Dec 14 from the P&Q U.S. News 2027 table, ranks 16-24)
- Big Ten through #15: Michigan T-4, Indiana T-6, USC #11, Illinois T-12, Ohio State T-15, Wisconsin T-15. 11 spots Michigan -> Ohio State.
- **Fixed ZEUS list:** it went to #24 but skipped Minnesota (T-20), Penn State (T-24) and Purdue (T-24). Cut the list at #15 instead (on-screen line "every Big Ten school through #15"), so nothing in the range shown is missing.

## QA
vstudio 11/11 PASS, qa.py ALL PASS (3 builds).

## Critic
- Round 1 (82): hook card didn't match the VO; cards over chin/mouth; clips repeat; "11 spots" card had no source; "Big Ten" split across captions; CTA missing "for the course".
- Fixed: hook quotes Jake's line, face_aware margin raised, fresh stills on 3 beats, source line on the text card, phrase-merged "Big Ten", CTA reads `Comment "PREP" for the course`.
- Round 2 (86), open: the pointing still (send-proud-dorm) used 6x; smug/cheer reused; cheer on Michigan's card reads as the wrong emotion; disclosure line on Jake's hair; hoodie shade and room vary across stills; stacked rows have no header; no "next episode" line (series rule; not ours, ignore).

## Credits
Voice 188 + 2 new stills 229 + 229 = 646 of ~1,277 V2 share. Balance before: 84,400 left. After: ~83,754.
New lib stills: `jaw-drop-phone-dorm.jpg`, `foamfinger-slump-dorm.jpg`; new `lib/jake/faces.json`.

## Post ids
none (held).

## Code improvement (vstudio)
- `face_aware` rank cards (spec flag ZEUS was already writing): the engine looks up the chin line of the still on screen in `lib/jake/faces.json` and pushes the lower-third/stacked card below it (margin 140 px, cap 300). Stacked rows that end together share the largest shift (the first build showed overlapping T-15 rows; fixed and verified in frames).

## Pattern (10 squad videos held, 71-90)
Every critic now docks C3 (repeated clips / continuity) once the C1 placement is fixed. The library has about 12 usable dorm stills in 2-3 slightly different rooms and hoodie shades. Budgeting 2 new stills a day won't clear it fast enough. Proposal for ZEUS/HERMES: one "set day" (about 8 stills, one room, one hoodie, from one reference = about 1,830 credits at the launch discount) to build a locked set, then every rank beat gets its own reaction.

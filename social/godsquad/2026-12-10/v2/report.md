# ATHENA v2 report, Dec 10, 2026: POSTED as backlog Dec 16-20 at 9:20/9:30 PM ET (bar now 80; ids in runs.log)

**Video:** "Jake said the ACC's #1 college is in California and got roasted" (`gs-conference-champs`), 35.8 s, 1080x1920.
**Status:** not scheduled. Blind critic 71 -> fix round -> 85. README rule: under 100 after one fix round = do not post.

## Facts (re-checked Dec 10 against the P&Q U.S. News 2027 table, pages 1 + 3)
Berkeley #3 (sole, ACC) · Michigan T-4 (Big Ten) · Texas T-6 (SEC) · Georgetown T-15 (Big East) · Arizona State T-31 (Big 12). Each is its conference's top school (UNC T-6 / UVA T-12 < Berkeley; Indiana T-6 < Michigan; Georgia/Florida/A&M T-24 < Texas; Villanova/UConn T-58 < Georgetown; Colorado/Arizona T-33, BYU T-39 < ASU). All matched; nothing cut.

## QA
- vstudio 11/11 PASS (-14.7 LUFS, TP -3.6, no frozen, no black), qa.py ALL PASS, Whisper match 1.00 (after number normalization).
- No talking shots (no LSE-C/motion_score needed).

## Critic round 1 (71) -> fixed
CTA ran 6.8 s and hid captions on the joke beat; 16 s of plain navy behind rank cards; VO "number 31" vs card "T-31"; no fictional label; CTA printed "Get the job first" (gfx default ignored spec lines).
Fixes: Jake reaction stills behind every rank card, CTA starts on "Find your school", cards #31/#15 (U.S. News prints ties that way, footnote "ties share a rank"), "Jake is fictional · AI-generated" under the hook, CTA reads the spec.

## Critic round 2 (85), still open
1. Hook: VO says "number one" while the card says "#3"; 3 s on one close-up. Open on the Berkeley #3 / "in California?!" payoff.
2. Title card static ~4.5 s (6.2-10.7). Cut to 1.5 s.
3. "Geography teachers are crying" needs a cut to a reaction close-up with SFX (currently ~1.8 s on buffering still, then card).
4. Caption y jumps between top (stills) and mid (graphics).
5. Lower-third rank card's left rank panel is semi-transparent: scene shows through (arm, knife). Make it solid.
6. energy-drink-dinner still (can on plate + knife) reads odd under Georgetown.
7. "power conference" + Big East: say "every major conference".
8. End card ~3 s (rule 1.5 s).

## Credits
Voice 244 (Liam, multilingual_v2, 1 take). Stills reused (0). Total 244 of V2 share 1,188.
Balance before: 95,747 left. After: ~95,503.

## Post ids
none (held).

## Code improvements (vstudio)
- `engine.py`: `color` shots are a slow drifting gradient by default (`static: true` for the old flat fill, `drift` sets speed, `color_rev` in the cache key). Fixed 2 frozen-frame QA fails (9.0 s, 31.2 s) at 0 credits.
- `gfx.py`: `card_cta` honors spec `lines` and its default no longer says "Get the job first" (job promise). `card_title` source line now fits its box (was overflowing). `card_hook` takes `note` for a disclosure line.

## Re-use tomorrow (0 credits)
vo.mp3 + words.json are committed. Items 2-6 and 8 are spec/gfx fixes, no new voice. Items 1 and 7 need a new voice line (~250).

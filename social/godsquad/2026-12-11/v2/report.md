# ATHENA v2 report, Dec 11, 2026: POSTED as backlog Dec 16-20 at 9:20/9:30 PM ET (bar now 80; ids in runs.log)

**Video:** "Jake said his school dropped 20 spots. Then he checked" (`gs-biggest-movers`), 27.7 s, 1080x1920.
**Status:** not scheduled. Blind critic 85 -> fix round -> 85. Rule: under 100 after one fix round = do not post.

## Facts (re-checked Dec 11 against the sources)
- Rutgers-New Brunswick 77 -> 39 (+38), P&Q: "by far the biggest jump" in the Top 100. OK.
- Drexel LeBow +26 (P&Q "largest leaps"). OK, rank not quoted so card shows +26 only.
- RIT Saunders 77 -> 58 (+19), rit.edu + P&Q. OK.
- Arizona State 24 -> 31, St. John's 109 -> 129 (-20), P&Q table. OK.
- **CUT: UTSA +45.** UTSA's page says "No. 89 among public schools" (public-only list), UTSA is absent from P&Q's 129-school table, and P&Q names Rutgers' +38 the biggest jump. Unresolvable conflict, so it was cut per the brief, and the hook became +38 vs -20.

## QA
vstudio 11/11 PASS, qa.py ALL PASS, Whisper 0.984 on take 1 (the scratch SFX masked "Wrong"; moved after the word, now clean). Take 2 rebuilt, all gates PASS.

## Critic
- Round 1 (85): St. John's card covered a dark face shot; Jake model mixed (suit/office vs hoodie); "That's the one" payoff contradicted "Wrong school"; title on empty navy for 3 s; cards in TikTok's right button column; end card 2.3 s.
- Fixed: hoodie-only stills, brighter St. John's shot, new line "That's the school he saw" (re-voice), title card lower over a Jake still, cards narrowed to x <= 940, opaque rank boxes, captions pinned top, tail 0.25 s.
- Round 2 (85), open: Whisper heard "Biggest movers" as "David Hovers" on its run; a stray person at the frame edge on the Drexel shot (library-phone-shock.jpg); lighting/time-of-day jumps between library stills; only one real joke (bar item 10 wants 2+ beats and a light roast per school); 3 stretches of about 2 s on one framing (0-2.5, 5-7, 9-11); Drexel card has no pill; end card about 2 s.

## Pattern (3 squad videos held at 81-85)
The critic reliably takes 15 points for: (a) one joke only, (b) mixed lighting/sets across library stills, (c) one framing held 2+ s. For ZEUS: write 2 roast lines into the script itself (voice is cheap, about 200). For directors: max 1.5 s per still (split long lines into 2 stills), and one set per video (dorm-night set: buffering, dozing, closing-laptop, eye-twitch, panic-closeup).

## Credits
Voice 199 + 204 (2 takes; the second was the fix-round re-voice) = 403, under the V2 share (~1,183). Stills reused (0).
Balance before: 91,515 left. After: ~91,112.

## Post ids
none (held).

## Code improvements (vstudio)
- `gfx.py` card_rank: the rank box was `fill=(0,0,0,90)`; ImageDraw writes alpha without blending, so it punched a 35%-opaque hole and the scene showed through (Dec 10 critic). It is now a solid darker shade of the card color. Also `opaque` support, and x1 1020 -> 940 so lower-third cards clear the TikTok/Reels button column.
- `engine.py`: `captions.zone: "top"` pins captions to one band when lower-third cards come and go (they used to jump top <-> lower). Hook `note` text is bigger.

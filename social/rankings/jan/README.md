# January RANKED bank (written + voiced Dec 27, 2026, Bekir: "Write January scripts")

16 college RANKED scripts, each with 2 Liam takes already recorded (`vo-take1.mp3`, `vo-take2.mp3`; Liam TX3LPaxmHKxFdv7VOQHJ, eleven_multilingual_v2). Voice cost is paid: **building one of these spends 0 voice credits.**

Data: every rank, tuition and SAT figure is checked against `../data/usnews2027.csv` (U.S. News 2027 via Poets&Quants, Sept 23, 2026) by `python3 scripts.py` (exits non-zero on any mismatch). Edit a script = edit `scripts.py`, rerun it, then record again (the old takes no longer match).

How to use one (ATHENA V2 or the RANKED guarantee task):
1. Take the next slug from the queue below; skip it if the same angle posted in the last 14 days.
2. Copy its folder into the day's v2 folder, pick the take: listen/whisper both (`vstudio hear`), keep the better one as `vo.mp3` (words.json is made locally by vstudio from the mp3).
3. Build as usual (rank boards from the script's rows, Jake opens the video, caption asks for the viewer's school, Source on screen). Mark the slug USED here with the post ids.

Queue (best first; states are what our RANKED data says sells: regional "Jake was wrong" + state maps hit 1,400-2,100):
**CUT METHOD (ZEUS Jan 1): a count-rule first line can be cut from the take for 0 credits: `ffmpeg -ss <silence before the next line> -i vo-take1.mp3 -af afade=t=in:d=0.04 vo.mp3`, then `vstudio hear --save`; put the true line ("N in the top 129") on the hook card. Cut at a real silence (check energy), never mid-phrase.**

**COUNT RULE (Dec 31, 2026).** `usnews2027.csv` is only the TOP 129 of the U.S. News 2027 undergrad business list (the Poets&Quants table says so; the full list is longer).
So never say a state "has N ranked schools" or "N schools made the ranking". Say "N in the top 129". Before posting, re-voice or cut the first line of: gs-massachusetts, gs-ohio,
gs-florida, gs-jesuit, gs-new-york, gs-pennsylvania, gs-virginia (check each script). "Not on the list" lines (Harvard, Northwestern, U Chicago) are fine only with "undergrad" on screen.
Safe as voiced: gs-georgia, gs-tied-83, gs-sat-vs-rank. gs-california went out Dec 30 with "thirteen ... made the ranking".

| # | slug | hook | takes |
|---|---|---|---|
| 1 | gs-bigten-vs-sec (USED Dec 29 8:45 PM TT (noon missed), take 2, TT 493160211) | Big Ten vs SEC: 11 to 4 | 39.5 / 39.2 s |
| 2 | gs-best-value | top-25 school for $6,436 in-state | 36.0 / 36.6 s |
| 3 | gs-priciest | priciest school isn't Wharton (USC) | 35.5 / 35.8 s |
| 4 | gs-california (USED Dec 30 6 PM: TT 493840464, IG 493840808, FB 493841267) | 13 CA schools, Stanford not on the list | 35.5 / 36.0 s |
| 5 | gs-massachusetts (HOLD Dec 31: first line not true, see COUNT RULE) | 8 MA schools, Harvard not on the list | 32.7 / 28.7 s |
| 6 | gs-texas (IN USE Jan 2 noon, take 1 minus first line) | 9 TX schools, UT Austin #1 | 30.7 / 30.7 s |
| 7 | gs-new-york | 13 NY schools, is NYU the best? | 33.9 / 32.4 s |
| 8 | gs-sat-vs-rank (USED Dec 31 6 PM, take 1: TT 495602742, IG 495603184, FB 495603206) | W&L SATs vs a #129 rank | 35.2 / 39.1 s |
| 9 | gs-tied-83 (USED Jan 1 8:30 PM, TT 498554252) | 96 of the top 100 share a rank | 31.6 / 32.0 s |
| 10 | gs-jesuit | 13 Jesuit schools, Georgetown #1 | 36.9 / 35.1 s |
| 11 | gs-pennsylvania (USED Jan 2 6 PM: TT 499199845, IG 499200147, FB 499200402) | 9 PA schools, Wharton alone at #1 | 33.5 / 31.4 s |
| 12 | gs-illinois (USED Jan 1 6 PM: TT 497512078, IG 497512249, FB 497512399) | Northwestern not on the list | 25.1 / 23.2 s |
| 13 | gs-florida (IN USE Jan 3 6 PM, take 2 minus "Florida has six on the list.") | Miami or Florida? | 26.9 / 28.9 s |
| 14 | gs-georgia (USED Dec 31 noon, take 1: TT 495602725, IG 495603152, FB 495603171) | Georgia Tech or Georgia? Emory | 26.6 / 24.3 s |
| 15 | gs-virginia | 8 VA schools, UVA #1 | 32.1 / 30.5 s |
| 16 | gs-ohio (IN USE Jan 3 noon, take 1 minus first line) | 4 Ohio schools, Ohio State #1 | 25.3 / 24.5 s |

Also voiced Dec 27: Patriot League (social/vid/2026-12-22/patriot-ranked/vo.mp3) and Atlantic 10 (social/vid/2026-12-28/a10-ranked/vo.mp3).
Counts of schools per state/group come from the table plus school locations; "not on the list" claims only mean absent from this table.

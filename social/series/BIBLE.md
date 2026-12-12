# Jake series bible: "The First-Year Analyst" (nature documentary)

Bekir, Dec 11, 2026: "1 of these vids a day keep the series going and make a storyline out of it".

## Format (every episode)
- **BANKING FIRST (Bekir, Dec 12, 2026: Ep 3 "sucked ... not about banking at all").** The audience follows for investment banking. Every episode's A-plot is the JOB: a deal, a model, a comment, a staffer, a pitch book, the MD, bonus, recruiting. The first 2 seconds show the job (desk, screen, phone with an email, the office). Family/love/holidays only appear as the COST of the job (the missed dinner because of the turn), never as the story on its own. Every episode carries at least 2 real IB terms or inside jokes from RESEARCH-IB.md on screen or in the narration. Zero episodes set only at home.
- ONE episode a day, every day, 6:00 PM ET, TikTok + IG Reel + FB Reel (Metricool brand 7259200). It is one of the 2 daily videos.
- 25-40 s, narrator = ElevenLabs Magellan (CJlEMfhTiz6ruIfdcWB8), script <= 300 chars, 1 take. Pipeline: VIDEO-PLAYBOOK.md 7-9.
- Title card "EP. N: <TITLE>" + fake Latin name + habitat line. Caption/post title starts "Part N".
- Every episode ends on a hook into the next one; the end card (vstudio "cta") says "Next episode: <next title>" + mnaprep.com + "free to start · AI-animated".
- One Jake still family per episode (ARGUS). Office/NYC episodes: jake-nyc analyst set; home/student episodes: jake-amber student set.
- Comedy = moments analysts really live (2 joke beats per episode). No invented numbers, quotes or real people.

## Running gags (keep them coming back)
- The managing director's "one small favor" (Ep 2) - he only ever appears as a shadow or a hand.
- The phone buzz = the bank calling (Ep 3 onward, same buzz SFX every time).
- The narrator treats bankers as wildlife: habitats, migrations, herds, nests.

## Season 1 arc: Jake's first deal
| Ep | Air (ET 6 PM) | Title | Beat | Hook into next | Status |
|---|---|---|---|---|---|
| 1 | Dec 9 | Deal week | Jake's first deal week in Manhattan | - | posted |
| 2 | Dec 10 | Weekend migration | The MD's "one small favor" eats the weekend | - | IG/FB posted, TikTok held |
| 3 | Dec 11 | The holiday return | Home for the holidays; family asks what he does; the phone buzzes | a senior banker calls | scheduled 6 PM (TT/IG/FB) |
| 4 | Dec 12 | The number (STORYLINE.md Ep 4; the M&A explainer moved to a special) | The call was a deal: what an acquisition, premium, synergies, diligence are | Jake is put on the pitch book | planned (folder ep5-mna-wild) |
| 5 | Dec 13 | The all-nighter | Pitch book due at 7 AM; the model breaks at 2 AM | the MD reads it | to write |
| 6 | Dec 14 | The comments | The MD's page of red pen; "turn the comments" | the client meeting | to write |
| 7 | Dec 15 | The pitch | Jake in the room (silent, flips pages); the client says maybe | the deal goes live | to write |
| 8 | Dec 16 | Due diligence | The data room, a thousand files, one missing number | the number is found | to write |
| 9 | Dec 17 | Signing | The deal signs at midnight; the herd celebrates with cold pizza | closing day | to write |
| 10 | Dec 18 | The tombstone | The deal closes; Jake gets his first lucite deal toy | season finale tease | to write |
| Special | when ready | Prequel: recruiting season | How Jake got the job (folder ep4-whatwedo, M&A Prep features) | back to Ep 5 | old session rendering; relabel its card "PREQUEL" before build |

Before planning a shot: `python3 social/studio/shotlib.py find <words>`; reuse any library shot that fits (0 render). After review, add every approved shot: `shotlib.py add <shotdir> <name> --tags ...`.

Write the next 2 scripts ahead so one is always ready; plan.json goes in social/vid/<air date>/epN-<slug>/.

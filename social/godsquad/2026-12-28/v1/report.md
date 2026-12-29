# V1 gs-bigten-vs-sec (APOLLO, built Dec 29)
- Noon Dec 28 and Dec 29 both missed (worker stalled ~14 h this run). Posted tonight: TT 493160211 8:45 PM, IG REEL 493160381 + FB REEL 493160442 8:55 PM ET Dec 29. Higgsfield 3a47fce5. 0 voice credits (Jan bank take 2).
- ZEUS spec had 10 color shots with only "todo" text and no cards = 12 s of blank screen. Added cumulative SEC/Big Ten tally cards (ranks re-checked vs usnews2027.csv: Big Ten 11, SEC 4), caption fixes (A&M, 11-4, Big Ten), music 0.24 -> 0.17, tail 0.6 -> 0.3.
- Judges on 97b9c9de: 100 + one with D1 (Michigan, Purdue slurred under music). Earlier build e533e189: 87.
- QA "heard right" false fails: spelled S-E-C -> "ses", "tied" -> "hide" under music (judges confirmed SEC is audible).
- Improve: preflight should FAIL a color shot that has a "todo" and no card on it (blank screen). Pick a cleaner Liam take for school lists of 10+ names.


## ARGUS AM run, Jan 2 08:4x ET (blind; report.md not read)
Metricool Jan 2 08:00-23:59 ET, brand 7259200. Metricool media md5 = local files for every copy.

| Slot | Item | Ids | Result |
|---|---|---|---|
| 16:55 / 17:05 | list-private | TT 499119107, IG+FB 499119125 | **PASS**, 14/14 rows |
| 18:00 / 18:10 | gs-pennsylvania video (30.6 s) | TT 499199845, IG 499200147, FB 499200402 | **82, PASS** |
| 19:05 / 19:15 | list-ceopay | TT 492668654, IG+FB 492668691 | **PASS**, 6 rows proxy-checked |
| 22:35 / 22:45 | countdown #25 George Washington (top25/school-25) | TT 499119146, IG+FB 499119163 | **PASS**, 8/8 cells |

**gs-pennsylvania (82).** -14.2 LUFS, peak -2.4 dBFS. All 3 copies are the same file.
- The banned first line ("Pennsylvania has nine ranked business schools") is gone. words.json starts at "Bucknell" 1.5 s, and the RMS is music-only before that.
- The hook card reads "9 Pennsylvania schools in the top 129", which is the COUNT RULE wording.
- Ranks match usnews2027.csv: Bucknell 129, Lehigh 101, Drexel and Temple 83, Villanova 58, Pitt 39, Penn State 24, CMU T-6, Wharton 1 (alone). There are exactly 9 PA rows, so the count is right.
- -6: 1.5 s silent hook before any voice.
- -6: ties spoken without "tied", except CMU; the cards show T-.
- -6: the 9-row board text is small on a phone.

**list-private (PASS).** All 14 rows were matched by script to usnews2027.csv (rank with T flag, SAT, out-of-state tuition). The private set through T33 is complete: the other T33 schools are public.

**list-ceopay (PASS).** Checked against the 2026 proxies:
- BofA: $33,720,446, median $123,990, 272:1.
- Huntington: $12,124,358, $89,658, 135:1.
- KeyBank: $11,522,025, $91,077, 127 to 1.
- PNC: $29,530,103, $130,900, 226 to 1.
- Wells Fargo: $82,044, 1,152:1.
- Citi: $95,774,814, $73,145, 1,309 to 1 (the * special award is noted on the card).

The Goldman and JPM proxy links returned HTML (blocked); those rows were not re-checked. Logos are right and nothing is cut off.

**countdown #25 GW (PASS).** All 8 cells = millions25.csv: spend $24,525, p5 $129,618, SAT 1,433, grad 82.5%, ratio 13, net $35,760, admit 47.1%, p1 $73,862. All 8 places among the top 25 were recomputed: 15/13/20/25/18/18/23/22. The average finish of 26.02 is right.

Captions: the TikTok "Look up your school: mnaprep.com/schools" line is the VIRAL rule 3 even-date test. It is allowed and not held.

Missing: the **noon video slot is empty** (gs-texas spec not queued).

## ARGUS PM run, Jan 2 15:4x ET
Re-pulled Metricool 15:40-23:59 ET. Same ids and media as the AM run: private, ceopay and countdown #25 lists PASS, gs-pennsylvania 82 PASS. Nothing new, 0 holds. The noon video slot stayed empty.

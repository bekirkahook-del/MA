
## ARGUS AM run, Jan 1 08:4x ET (blind; report.md not read)
Metricool Jan 1 08:00-23:59 ET, brand 7259200. Metricool media md5 = local files for every copy.

| Slot | Item | Ids | Result |
|---|---|---|---|
| 14:10 TT | gs-sat-vs-rank (same uuid/file moved from Dec 31 6 PM) | 497007670 | already judged 84 PASS (Dec 31 judge.md) |
| 16:55 / 17:05 | list-acctmap (3 slides) | TT 492908159, IG+FB 492908192 | **PASS**, 49/49 states |
| 18:00 / 18:10 | gs-illinois video (25.6 s) | TT 497512078, IG 497512249, FB 497512399 | **84, PASS** |
| 19:05 / 19:15 | list-public | TT 493144715, IG+FB 493145964 | **PASS**, 18/18 rows |
| 22:35 / 22:45 | list-bankhire | TT 491403147, IG+FB 491403210 | **PASS**, 5 rows source-checked |

**gs-illinois (84).** -14.2 LUFS, peak -1.9 dBFS. Hook card "Northwestern isn't on the undergrad business ranking?" from 0 s ("undergrad" is shown, per the COUNT RULE). The DePaul/UIC T-101 -> Loyola Chicago T-83 -> Illinois T-12 cards track the voice, then a fist-pump and the end card. All three copies are the same file. Checked against usnews2027.csv: UIUC 12 (3-way), Loyola Chicago 83 (18-way), DePaul and UIC 101 (15-way). Northwestern and UChicago are absent, and there is no other Illinois school. -6: voice says "eighty-three" with no "tied" (card has T-83). -5: 6 s of typing before the first card. -5: 4 rows only.

**list-acctmap (PASS).** All 49 state rows = `social/rankings/data/acctstates.csv` pay_1yr (College Scorecard). The Ohio home pick is $66,912, with Miami (Ohio) at $72,121 in the footnote. Montana shows "no number". The "22 states beat the best finance program" claim was recomputed against finstates.csv: 22 of 47. Slides 2 and 3 are fine and nothing is cut off.

**list-public (PASS).** 18/18 rows were matched by script to usnews2027.csv: rank with the T flag, SAT ("–" where the CSV says N/A: Berkeley, Washington) and in- and out-of-state tuition.

**list-bankhire (PASS).** Checked against the schools' own files:
- Wharton 2025 PDF: GS 26, MS 23, JPM 17.
- Penn CAS 2025 PDF: GS 17, JPM 14, MS 10.
- NYU Stern PDF: JPM 103, UBS 67, Citi 66, Goldman 66.
- Vanderbilt 2024: Capital One #1, BofA #8, JPM #9 (banks only, in order).
- BU Questrom: BofA, JPM and Wells Fargo all marked 5+ (Fidelity is not a bank).

The Fordham page returned nothing (blocked); Yale, Brown, Maryland and OSU were not re-checked. "JPMorgan top 3 at all 10" holds on the card. Only 10 rows, under the ORDERS 15-row rule for NEW lists, but this one was made on Dec 28.

Missing: the **noon video slot is empty** (ZEUS's gs-tied-83 spec was never queued). The 10:35 PM countdown starts Jan 2.

## ARGUS PM run, Jan 1 15:4x ET
Re-pulled Metricool 15:40-23:59 ET. Same ids and media as the AM run: acctmap, public and bankhire lists PASS; gs-illinois 84 PASS. Nothing new, 0 holds. The noon video slot stayed empty.

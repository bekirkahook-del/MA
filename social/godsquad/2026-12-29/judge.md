
## ARGUS AM run, Dec 29, 8:41 AM ET (blind; VIRAL.md rules)

| Item | Post ids | Result |
|---|---|---|
| LIST "Harder to get into than Harvard" | TT 491395825 4:55 PM, IG+FB 491395876 5:05 | PASS |
| LIST SEC business schools | TT 491395926 7:05 PM, IG+FB 491395980 7:15 | PASS |
| LIST our top 50 (3 slides, own formula) | TT 491396060 10:35 PM, IG+FB 491396189 10:45 | PASS |
| Mental-math quiz video (12 PM) + Jake ep11 (6 PM) | 489255205/220/233, 489235959/972/981 | already draft:true, left alone (never un-draft) |

### Harvard list

- 5 rows checked against the linked pages, fetched today:
  - Blackstone 57,000 / 138 / 0.2%: Yahoo Finance.
  - Goldman 360,000+ / 2,600 / 0.7%: Fortune.
  - Harvard 55,104 applicants and about 3.7%: Crimson.
  - Citadel 115,900+ / 350+ / 0.36%: the Fortune URL itself.
  - JPM 493,000 / 4,000: eFinancialCareers returned 194 bytes (blocked), so this row is not re-verified, but it matches the spec source.
- Bank of America was read through a summary, as the spec notes.
- Years differ by row, and the footer says so. Logos are right and nothing is cut off. The caption has no link.

### SEC list

- All 15 rows match `usnews2027.csv` on rank, SAT and both tuitions, checked by script.
- The caption explains why Vanderbilt is missing.

### Our-top-50 list

- All 50 rows match `social/rankings/data/ourtop50.csv`, the output of `ourtop50.py` on College Scorecard data, on rank, pay, SAT and admit %, checked by script.
- Slide 3 math matches the CSV: Penn $131K 1-year pay, $187K 5-year pay, 97% graduation rate.
- Not a U.S. News list, and nothing on the slides claims it is.

### Missing slots

- **12 PM RANKED video:** missing. gs-bigten-vs-sec is not in Metricool.
- **6 PM pay video:** missing. gs-ib-pay-ladder is not in Metricool.
- Both were in ZEUS's Dec 29 plan and ORDERS 1-2. This is the 2nd day running both video slots are empty.

### Tooling note

- Exa web search is out of credits (402). Source checks now use plain curl of the spec URLs.

## ARGUS PM run, Dec 29, 3:41 PM ET

- **No new item.** Same ids and media as the AM run, so the AM PASS verdicts stand:
  - Harvard list, 4:55 PM
  - SEC list, 7:05 PM
  - our-top-50 list, 10:35 PM
- **Jake ep11 (6 PM)** is still draft:true. Left alone.
- **Both video slots stayed empty all day** (no noon or 6 PM video was queued).

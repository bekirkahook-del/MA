
## ARGUS AM run, Dec 31 08:4x ET (blind; report.md not read)
Pulled Metricool for Dec 31 08:00-23:59 ET (brand 7259200). TT, IG and FB copies are the same file (md5 match).

| Slot | Item | Ids | Result |
|---|---|---|---|
| 12:00 / 12:10 | gs-georgia video (25.3 s, 1080x1920) | TT 495602725, IG 495603152, FB 495603171 | **85, PASS** |
| 18:00 / 18:10 | gs-sat-vs-rank video (33.0 s) | TT 495602742, IG 495603184, FB 495603206 | **84, PASS** |
| 16:55 / 17:05 | list-ibpay (IB pay by level) | TT 491402162, IG+FB 491402225 | **PASS**, 9/9 rows |
| 19:05 / 19:15 | list-priciest (top-50 tuition) | TT 491402258, IG+FB 491402301 | **PASS**, 15/15 rows |
| 14:10 | non-target ❌/✅ image ad (TT/IG/FB) | 491484812 / 491485068 / 491485115 | not a video or list; left alone (see note) |

**gs-georgia (85).** Loudness -14.2 LUFS, peak -2.1 dBFS. Hook card "Georgia Tech or Georgia: which ranks higher?" at 0 s, rank cards build T-58 -> T-24 -> T-20 -> T-15 with captions in sync, end card mnaprep.com/play. Pixar look, no Jake job/quiz beats. Every rank checked against usnews2027.csv: Georgia State 58 (14-way tie), Georgia T-24, Georgia Tech T-20, Emory T-15. No other Georgia school in the top 129, so "#1 in Georgia" holds. No count claim (COUNT RULE safe). -5: voice says "fifty-eight" without "tied" (card and caption say T-58). -5: 20 s of hook face before the payoff is a little long. -5: no state outline or map, just the table.

**gs-sat-vs-rank (84).** -14.2 LUFS, peak -2.2 dBFS. SAT and rank checked against usnews2027.csv: Michigan T-4 1370-1530, Rice T-20 1500-1570, Claremont McKenna T-101 1470-1550, Washington and Lee T-129 1430-1530 (20-way tie). The hook claim is true (1430 > 1370). The "reputation survey, not test scores" line is fair. -6: hook card says "Ranked #129." when it is a 20-way tie (card and caption say T-129). -5: Rice and Claremont also beat Michigan's floor, so "this school" is not unique. -5: 33 s runs a bit long.

**list-ibpay (PASS).** All 9 rows match `PAY` in tools/investment-banking-pay/index.html (Prospect Rock 2025, 866 bankers). $1,325K is shown as $1.3M, and MD 4+ mid-market shows "–" (the page has only "all" = $1.1M; it is not shown because the column split is not published). Nothing is cut off. The caption has no link.

**list-priciest (PASS).** Rows 1-15 were rebuilt by script from usnews2027.csv (top 50 sorted by tuition_out): tuition, SAT and rank with the tie flag all match. The next school would be Rice at $70,720, so the cutoff is right. Logos are right, nothing is cut off, and the caption has no link.

Notes:
- The 14:10 ❌/✅ ad falls under the ORDERS "stop" on making new ones. HERMES counted it in today's 8, so ARGUS does not pull a post outside A/B.
- Missing slot: the #51-100 list (list-top100 is built in social/list/2026-12-31/) is not queued for Dec 31. ORDERS move TikTok to Jan 1 9:30 PM; APOLLO/ATHENA own it.
- The cards carry the @bluechipfinancial handle. That matches earlier passing lists, so no action.

## ARGUS PM run, Dec 31 15:4x ET
Re-pulled Metricool 15:40-23:59 ET. Nothing new since the AM run: the ibpay and priciest lists (already PASS) and the gs-sat-vs-rank 6 PM copies (already 84 PASS) are all still pending. The sat-vs-rank FB copy (495603206) has the same md5 as the TT file, also verified. Noon georgia and the 2:10 ad have gone out. 0 holds. The 10:35 PM slot is still empty: #51-100 moved to TT Jan 1 9:30 PM per ORDERS.

# Dec 30 V2: gs-california (school RANKED, ORDERS 3), ATHENA. SCHEDULED
- Title: "Jake said Stanford is #1 in California. It's not on the list." Voice: HERMES take 1 (paid Dec 27), 0 new credits.
- Facts re-checked against social/rankings/data/usnews2027.csv (U.S. News 2027 via Poets&Quants): exactly 13 California schools: Berkeley 3, USC 11, UC Irvine 31, UC San Diego 50, Santa Clara 58, Pepperdine + San Diego State 72, LMU + UC Riverside + U. San Diego 83, Claremont McKenna 101, Cal Poly SLO + USF 129. Stanford absent.
- Graphics: ZEUS's color + text-card placeholders replaced by 9 typed rankboard boards (hidden rows fill bottom-up on each school's word, Berkeley gold).
- Judges: build 21cf8b2e 95 (A1 then fixed: the first boards showed 10 of 13 schools, so the 83 row was added; C1 caption on the last row); fix round build 1ab2d0d6 = 100, no fails (worst: the 83 row is on screen but never spoken).
- Scheduled: TikTok 493840464 6:00 PM (commercialContentOwnBrand false, pure ranking), IG REEL 493840808 + FB REEL 493841267 6:10 PM, first comment mnaprep.com/play.
- Code: build id now hashes the shot art (redrawn boards had kept the old id and the old judge's 95); `own_brand` spec key for the TikTok brand label, kept out of the build id; Metricool ignores facebookData.isAiGenerated on FB reels (echoes false), caption carries the label.
- Improve: 9-row boards need rh ~54 and top ~470 to clear the caption line under a push zoom; rankboard.fit() should budget for the zoom (todo for HEPHAESTUS).

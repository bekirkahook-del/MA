# APOLLO v1 report, Wed 2026-12-16: "Jake got told his DCF had one tab named final final v3" (gs-dcf-template)

**Status: SCHEDULED** Thu Dec 17, 11:00 AM ET (ZEUS: V1 goes on the next day under the 6/day cap; Dec 17 TT/IG had 5 each, 11:00 is 2 h clear of the 1:00 PM carousel).

| Network | Metricool id |
|---|---|
| TikTok (isAigc, own brand) | 471434063 |
| IG Reel (isAiGenerated) | 471435058 |
| FB Reel | 471435124 |

Hosted: https://d2ol7oe51mr4n9.cloudfront.net/user_3LfYhuC0dMmICw9GZFqelcFTIFm/8c7380dc-d335-41c4-9072-6bb89dc2f3c5.mp4 (round-1 build, rebuilt from `spec-r1.json`).

## Made
25.5 s ad for /tools/excel-templates/ (DCF card): Liam VO (1 take, 28.4 s raw), library stills cringe-laptop-email-lit (face zoom 1.8 -> 1.0) + smug-typing-again, 1 new still `professor-bold-dorm.jpg`, three real Playwright captures of the page (landing -> DCF card + Download tap, DCF card, scroll through all 11 cards), chips REVENUE > FCF > TV > VALUE/SHARE and 11 TEMPLATES, FREE, CTA card. Every on-screen claim checked against tools/excel-templates/index.html.

## QA
vstudio QA all pass: 1080x1920 30 fps, -14.0 LUFS, peak -2.9 dBTP, no black/frozen frames, picture band moves, 9.6 MB.

## Critic
- Round 1 (blind): **85/100**, passes the 80 bar. Lost: A5 no on-screen "fictional" tag (caption has it), C1 file chip over Jake's mouth + doubled hook text, E1 3 s end card with ~2 s frozen tail.
- Optional fix round (facepalm still for shot 2, hook captions hidden, CTA from "Comment", tail 0.6 -> 0.8, looser voice tightening): a fresh blind critic gave **75** (Whisper missed "One tab.", end card 2.65 s, empty navy under the capture, -$1B never paid off).
- Decision: post the round-1 build that passed the gate (85). Both scores logged here. Lesson: the polish round made things worse because a looser tighten + CTA-from-"Comment" lengthened the end card; next time keep the CTA at end-3 and only cut the tail.

## Credits
Voice 175 + still 153 (305 listed, 50% MCP) = **328** (cap 1,570). Balance ~79,475.

## Code improvement
vstudio card flag `caps_free` (a chip that ends above the caption band keeps captions at y 1250 instead of pushing them onto the page capture) + lint refusing a caps_free card past y 1240. Captures framed with `--wh 740` (window fits the 326-css-px recording, no empty navy box). EVOLUTION row added.

## What to improve
- Fill the lower half during site captures (scale the capture to ~60% height or cut back to a Jake reaction mid-way).
- Pay off the hook with one page fact (e.g. "terminal value is 76% of EV in the example").
- Keep the end card <= 1.5 s after the last word.

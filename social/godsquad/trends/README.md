# Trend Radar = PYTHIA, God Squad trend scout (Bekir, Dec 17, 2026)

Catch trends while they still climb. Feeds ZEUS (God Squad showrunner, 3:47 AM ET).

- `node social/godsquad/trends/radar.mjs` — collect, score, write `social/godsquad/trends/RADAR.md` + `<date>.json` (history) + `<date>.signals.json` (raw).
- `--offline` re-scores from saved signals + inbox. `--dry` prints only.
- Inbox: `social/godsquad/trends/inbox/<date>.json` = `[{source, topic, score, url}]`, written by the 3:17 AM scheduled run from vidIQ (TikTok trending sounds, X trending posts, IG/TikTok outliers). Max 5 vidIQ calls a day.
- Score = topic size inside each source (0-100) x source weight, x1.5 per extra source. Velocity = today / avg of last 3 days.
- Stages: NEW, RISING (48 h), PEAKING (today), FADING (never), BASELINE (our own seed words, only count on a spike).
- Fit: core = finance careers/deals/Wall St names; near = general markets; off = dropped. A match only in a news blurb = near.
- Tests: `node --test tests/trends.test.mjs`. Facts only; never copy anyone's text.

# Trend Radar = PYTHIA, God Squad trend scout (Bekir, Dec 17, 2026: "that knows a trend before it peaks, scan all of social media")

**What it does:** calls each finance topic's spot on its S-curve so ZEUS rides it before the peak.
- **EARLY** = growth speeding up -> ride now. **LAST CALL** = still growing but slowing (past the middle of the S-curve, peak is about as far ahead as the climb so far) -> today or never. **PEAK / FADING** = too late. **NEW** = first sighting. **SPIKE / BASELINE** = our own search words (only count on a real spike).
- Growth is measured on a log scale, shown as real %/day; under +15%/day = flat.

**Sources (10 free + vidIQ):** Google Trends US, Google News (10 searches + names in 3+ headlines), Google autocomplete, Wikipedia top-1000 pageviews (7-day history), Mastodon trending + 12 watched finance tags (7-day history), Bluesky trending topics, StockTwits + Yahoo trending tickers, Hacker News, YouTube (RSS of ~75 finance channels in social/scout-accounts.json: new uploads at 3x+ their channel's normal views/hour), radar.py Shorts outliers, and `inbox/<date>.json` from vidIQ (TikTok sounds, TikTok/IG outliers, X posts) written by the 3:17 AM PYTHIA run.
Blocked for free reads (covered by vidIQ where possible): Reddit, Threads, Instagram, X, Bluesky search. TikTok opened up Dec 27: `radar.py creator @handle` reads views and saves per clip, `leads/find-creators.mjs "topic"` reads topic pages. Use those when vidIQ credits run out.

**Cadence:** GitHub Action `.github/workflows/trend-radar.yml` samples every 2 h (from main) -> `samples/<ts>.json` (kept 7 days). PYTHIA scheduled task 3:17 AM ET adds vidIQ and rebuilds. Sources with daily history get a curve on day 1; the rest need 3+ samples (6 h).

**Commands:** `node social/godsquad/trends/radar.mjs` (sample + RADAR.md), `--report` (no network, rebuild from samples + inbox), `--dry` (print only). Tests: `node --test tests/trends.test.mjs`.
Facts and structure only; never copy anyone's text. The radar says what's hot, never what's true.

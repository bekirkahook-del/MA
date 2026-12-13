# Instagram auto-DM (comment a word, get a link)

Code: `netlify/functions/ig-autodm.mjs` · Keywords + links: `data/autodm.json` · URL: `https://mnaprep.com/api/ig-autodm`

## Keywords
DCF, LBO, IB, ACCOUNTING, MERGER, BEHAVIORAL, TIMELINE, SUPERDAY, PAY, MATH. The comment must be just the word (any case, emoji ok).

## Turn it on (Bekir, ~15 min, needs your Meta login)
1. developers.facebook.com → My Apps → Create app → type **Business**.
2. Add product **Instagram** → "API setup with Instagram login" → connect the M&A Prep IG (must be a Professional account).
3. Generate a token. Copy the token and the IG user id shown next to it.
4. App settings → Basic → copy **App secret**.
5. Netlify → Site settings → Environment variables, add:
   `IG_VERIFY_TOKEN` (make up any word), `IG_APP_SECRET`, `IG_ACCESS_TOKEN`, `IG_USER_ID`.
6. Back in the app → Instagram → Webhooks: callback URL `https://mnaprep.com/api/ig-autodm`, verify token = same word, then subscribe to **comments**.
7. Test: comment `DCF` on a reel from another account. A DM should land in seconds.

If DMs only reach accounts that have a role on the app, Meta wants App Review for `instagram_business_manage_messages`. Fallback with no review: ManyChat free plan, same keywords + links from `data/autodm.json`.

# Store Fix Bot: daily playbook (Bekir, Dec 8, 2026: "I don't want to touch any of this")

Runs Mon-Fri at 12:17pm ET as a scheduled task. Fully hands-off. Branch: `claude/new-session-lmhkjg`.

## Fixed facts
- Sender: the connected Gmail. Signature: Bekir Kahook / 80 W 11th Ave, Columbus, OH 43085.
- Product: **Store Fix Pack, $49**. Pay link: https://buy.stripe.com/bJefZj0tk4OT87tfpI0RG01
  (Stripe product prod_Vm4onFxRlVPZGf, metadata line=storefix; the mnaprep webhook ignores it, no uid).
- Fix Pack = a written, ready-to-paste pack the owner applies: homepage meta title + description,
  alt text for their images, rewrites of their 5 weakest product descriptions, and plain steps for every
  other audit issue (reviews app, share image, sold-out cleanup, speed). We never log into their store.
- **Free lookover promo: the first 3 stores that reply interested get the full Fix Pack free.**
  Count lives in `state/customers.json` (`free_lookovers_used`). After 3, everyone gets the $49 link.

## Autonomy (Bekir, Dec 8, 2026: "do this all by yourself, never consult with me, problem solve to max extent")
- Never ask Bekir anything about this bot. Decide, act, log the decision in `state/runs.log`.
- When something breaks, work around it and keep going:
  - Exa fails -> WebSearch, then known store directories; still nothing -> email pending/unsent leads only.
  - Gmail send fails -> retry once, else carry the lead to tomorrow (`state/pending.json`).
  - Bounce ("Delivery Status Notification", "Address not found") -> add address to `suppressed.txt`.
  - audit.mjs/fixpack.mjs/shots.mjs error -> read the error, fix the script, commit the fix, rerun.
  - Customer asks for something outside the Fix Pack -> do it if it is text/advice we can deliver by email;
    otherwise politely say it's not included. Refund request -> refund it in Stripe, no argument.
  - Reply in a language other than English -> answer in that language.
- Improve the bot when you see a better way (better niches, better subject line by reply rate), and log why.
- Spam brake: if any day brings 2+ spam complaints, angry replies or "stop emailing me" replies, pause ALL cold
  emails (replies to customers keep going), log `PAUSED` in `state/runs.log`, and report it in the daily summary.
  Resume after 3 business days at half volume (5/day).
- The only limits are the Hard rules below. Those never bend.

## Sending account (Dec 10, 2026)
- Dec 9 batch went from bekirkahook@gmail.com; from Dec 10 the Gmail connector is bkwealthinc@gmail.com. `sent.json` has a `from` field per lead.
  Replies to a lead only show in its `from` inbox. Bumps must go from the same account (reply in thread) or skip.

## Hard rules
- Send only Mon-Fri 9am-4pm ET. Max **10 new emails/day**. One email + at most one bump (after 4 business
  days, no reply) per store. Never email anyone in `state/suppressed.txt` or in CLAUDE.md "Never email".
- Every email: real name, mailing address, opt-out line. Only issues the audit actually found. No fake titles,
  no claims of past clients or results. Not "Shopify Expert", not "agency".
- Never ask for a store password. Never invent numbers.

## Each run, in order
1. `git fetch origin claude/new-session-lmhkjg && git checkout claude/new-session-lmhkjg && git pull`.
2. **Replies.** Gmail search `subject:"quick fixes I noticed" newer_than:14d -from:me`. For each new reply:
   - "no thanks"/stop/unsubscribe/angry -> add email to `state/suppressed.txt`, reply nothing.
   - Interested -> if `free_lookovers_used` < 3: build their Fix Pack (step 4) and send it free, increment count.
     Else: reply with a short 1-page write-up of their issues + the $49 pay link.
   - Question -> answer it honestly and briefly.
3. **Payments.** Stripe: list checkout sessions for the payment link (paid, last 14 days). For each paid
   session not in `customers.json` orders: take `customer_details.email` + custom field `store_url`.
4. **Build Fix Pack** for each order/free pick: run `node tools/storeaudit/fixpack.mjs <store>` (writes the facts +
   checklist to out/), then write the pack from ONLY those facts (meta title <=60 chars, description <=155, alt text per image, 5 product
   description rewrites using only facts on their page, step list). Email it. Log in `customers.json`.
5. **Find new stores.** Exa search for ~120 small storefronts, rotating niches daily
   (clothing boutique, streetwear, candles, jewelry, soap/skincare, pet, home decor, kids, fitness, Wix/Squarespace
   local shops). Skip anything in `state/seen.txt`; append new URLs.
6. **Audit** them: `node audit.mjs <file>`. Leads = `state/pending.json` first (then clear it), then score 3-98 with an email, not already in `sent.json`.
7. **Send** up to 10 (minus bumps sent today) using the template below. Log to `state/sent.json`
   ({store,email,date,score,bumped:false}). Due bumps: one short line, "Just bumping this: happy to send the
   free write-up." Mark bumped.
8. Commit `state/` + push. Append one line to `state/runs.log`: date, found, leads, sent, replies, paid.

## Before/after screenshots (Bekir, Dec 8, 2026)
- The moment a store accepts (free pick or paid): `node tools/storeaudit/shots.mjs <store> before` and
  `node tools/storeaudit/audit.mjs` on it (save its score). Do this BEFORE sending the Fix Pack.
- After: when they reply that they applied the fixes, or 7 days after delivery (whichever first), run
  `shots.mjs <store> after` + re-audit. Log both scores in customers.json.
- Email them a short "before vs after" with the issue count drop (real numbers only).
- Shots stay private in `state/shots/`. Ask their permission before using any shot or their name as a
  public example; record the yes/no in customers.json (`showcase_ok`).

## Template
Subject: {Store}: {N} quick fixes I noticed

Hi {Store} team,

I took a look at {domain} and noticed a few things that are probably costing you sales:

- {issue 1}
- {issue 2}
- {issue 3}

I put together fix packs for small online stores: exact, ready-to-paste fixes for every issue, done in 48 hours, $49.
The first 3 stores that reply get theirs free. Want me to send yours?

Bekir Kahook
80 W 11th Ave, Columbus, OH 43085

Reply "no thanks" and I won't email again.

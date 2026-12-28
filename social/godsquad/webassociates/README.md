# Web Associates (Shopify store mockups for local Columbus shops)

Site: web-associates.vercel.app (Vercel project `web-associates`, no git repo; deployed by CLI). Sender: bkwealthinc@gmail.com.
Log every send in `sent.csv`. Run the gate before every send: `node social/godsquad/webassociates/gate.mjs draft.json` (tests: `tests/webassociates.test.mjs`).

## Rules the gate enforces
- Mon-Fri 9am-4pm ET only (`outreachWindow()` in `tools/bots/ops.mjs`). Max 10 a day.
- One first email per address and per business domain. Bounces and "no thanks" are forever.
- **No links in the Gmail body.** Gmail rewrites every URL into a google.com/url "Redirect Notice" page (same problem DueBack hit Dec 6-10). Ask them to reply for the packages instead.
- Postal address + "no thanks" opt-out line. No fake Re:/Fwd:. No em dashes. Never-email list from CLAUDE.md.

## Status Dec 13, 2026 (from Gmail)
- 23 first emails (15 on Dec 11, 1 resend Dec 12, 7 on Dec 13). 0 human replies. 1 bounce (Joy Lane, 550 no mailbox). 1 auto-reply (leFlair, resent to the new address).
- The Dec 13 batch went out Sunday ~7:25pm ET and the Dec 12 resend at ~12:15am ET: both outside the outreach window. Every one of the 23 carries the wrapped link.
- Bump rule: one bump per business, 5+ business days after the first, in-window, no link. First bumps due Fri Dec 18 (Dec 11 batch).

## Dec 27, 2026: read of the mailbox, and new lead rules
- Sent and delivered: 28 (5 sends from Dec 14 were missing from `sent.csv`, now added). 0 human replies.
- 5 more on Dec 15 (7:26 PM ET, "review replies" to restaurants) hit Gmail's sending limit and never arrived. They are not in `sent.csv`, so those 5 may still be written to if they score.
- The pitch was "here is a store idea" to shops that had not asked. New lanes: `fix-now` (something on their site is broken today and we can show it) and `partner`. No more `store-pitch`.
- The gate now refuses anyone not in the lead book: `node social/godsquad/leads/score.mjs add webassociates <file>` first. The book is in the private dueback-app repo (this repo is public). Rules: `social/godsquad/leads/README.md`.

## Dec 28, 2026: who, what and how now
- Who: trades and remodelers with a fault on their own site, plus partners. Not home bakers, vintage or gift shops (too small to pay). Brief: private repo `dueback-app/tools/godsquad/data/research/2026-12-28-webassociates.md`.
- Email shape: the fault in one line -> how to fix it themselves -> we do it free (first 20 projects) -> one question. Max 120 words with the footer (gate). Never claim lost calls or how long it has been broken.
- Re-open the page on a phone the morning of the send. Fixed already = mark the lead lost, no email.
- Max 3 a day: this inbox also sends DueBack's 10.
- Log each send in `sent.csv` with the new last column `lane` (`fix-now` or `partner`), subject "site fix": this file is public, so it never says what was wrong with whose site.
- Drafts wait in the private repo, `tools/godsquad/data/webassociates-drafts.json`. No bot sends them; they go out only after Bekir says send.

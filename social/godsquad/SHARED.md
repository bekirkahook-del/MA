# SHARED: one calendar and one set of limits for BlueChip, MA and TikTok

Bekir, Dec 29, 2026: "get them working together but keep them respectively separate."
Read this before you post, email or queue a site update for any of the three. Last checked Dec 29, 2026.

- **LIVE** = already a rule in this repo. Follow it. The file in brackets is the source: if the two differ, the source wins, and you fix this page.
- **PROPOSED** = Bekir has not said yes. Do not act on it and do not build on it.
- This repo is public. No email addresses, customer details or money amounts on this page.

## Who owns what
| | BlueChip | MA (mnaprep.com) | TikTok deals |
|---|---|---|---|
| Sells | its own shirts and templates | Pro and the Season Pass | other brands' products, for commission |
| Social accounts | the TikTok Shop on @bluechipfinancial | @bluechipfinancial on TikTok (daily posts), @mnaprep on Instagram, the connected Facebook page | **PROPOSED:** @shopthedeal only. Bekir has not picked the account |
| People it may contact | store buyers only | site sign-ups and its own lead book | nobody |
| State | asleep: the store returns 402, so nothing can be bought on it [store/LOG.md] | live | no affiliate posts queued |

Never mix brands, accounts, contact lists, content or money. No business emails another one's list. Lessons and numbers are free to share.
No affiliate video goes on any account until Bekir picks one.

## Posting slots (America/New_York)
@bluechipfinancial does two jobs, so MA and BlueChip share one queue there. Instagram and Facebook run 10 minutes after TikTok.

| TikTok time | Owner | What | Status |
|---|---|---|---|
| 10:00 AM | BlueChip | one shirt video a day | **PROPOSED.** Only the Dec 31 one is queued |
| 12:00 PM | MA | school RANKED video | LIVE [VIRAL.md] |
| 2:10 PM | MA | skyline image ad, ends Dec 31 | LIVE [VIRAL.md] |
| 4:55 PM | MA | list photo post | LIVE [VIRAL.md] |
| 6:00 PM | MA | pay or career video | LIVE [VIRAL.md] |
| 7:05 PM | MA | list photo post | LIVE [VIRAL.md] |
| 8:30 PM | MA | college RANKED video, every 3 days, only if none ran in the last 3 days | LIVE [scheduled task] |
| 10:35 PM | MA | school countdown, Jan 2 to Jan 26. Before that, an extra "part 2" list | LIVE [VIRAL.md] |

- **Before you schedule:** open the queue for that account and day. A taken slot is not yours, whichever business took it.
- **Late MA video:** next free time up to 9:20 PM, else the next day [README.md].
- **Posts a day:** LIVE is 4 to 5 per network, and ORDERS can add a list [VIRAL.md]. **PROPOSED:** 6 a day at most on @bluechipfinancial, all businesses counted together.
- **Shirt posts** need a shirt that can be bought. Check the product link first. While the store is closed, send nobody to it [store/LAW.md].

## Emails
| Business | Limit | Status |
|---|---|---|
| MA | 9 a day, first emails and bumps together, 4 of them kept for new leads. Mon-Fri 9 AM to 4 PM ET, 4+ minutes apart. `growth.mjs gate` must PASS | LIVE [growth/LAW.md] |
| BlueChip | none | LIVE [store/LAW.md] |
| TikTok deals | none. It has no contact list | no rule written yet, so send nothing |

- **PROPOSED:** no emails on Jan 1. The code does not know holidays, so the gate would pass that day. Dec 25 was held by hand.
- **PROPOSED:** one Gmail per business. Until Bekir confirms it, MA keeps the inbox it uses now and the other two send nothing.
- DueBack has its own inbox and its own rules. None of these three send from it.
- The never-email list in CLAUDE.md covers every business.

## Site updates (mnaprep.com)
- LIVE: 2 a day at most (ET), all sessions counted together. `tools/deploy.sh` refuses a third [CLAUDE.md].
- LIVE: queue on `staging`; one batch ships at 4:00 AM ET. Scheduled bots never ship unless their own task says to.
- LIVE: nothing is added to the Home page unless Bekir asks.
- BlueChip and TikTok changes to mnaprep.com (shop page, shop links) use the same queue and the same 2.

## Where the Dec 29 plan and the repo differ (repo kept)
| Topic | Plan | Repo rule in force |
|---|---|---|
| Posts a day on @bluechipfinancial | 6 at most | 4 to 5, plus any list ORDERS adds |
| 10:00 AM slot | daily shirt video | no such slot |
| BlueChip email | gets its own Gmail | the store sends no email |
| Jan 1 email | none | allowed, it is a Friday |

When Bekir says yes to a PROPOSED line: change it to LIVE with his words and the date, and update the source file in the same commit.

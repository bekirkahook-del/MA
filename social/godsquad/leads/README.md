# Lead desk: ORION (leads) + CLIO (market research), all businesses

Bekir, Dec 27, 2026: the emailing and the market research were bad, so build a lead specialist and a market research specialist that get "emails that can actually gain traction", for every project.

## What the numbers said (Dec 27, from Gmail and the logs)
| Who we wrote to | People reached | Human replies | Wins (yes, call, sale) |
|---|---|---|---|
| DueBack: shops picked because an email existed | 195 | 0 | 0 |
| M&A Prep: clubs, career centers, funds, schools | 80 logged (Gmail shows more) | 5 | 1 (Rutgers) |
| M&A Prep: people who run a finance program | 4 | 1 | 0 (corrected Dec 28: Rutgers wrote to us first, after an email to its career office, so it counts there) |
| M&A Prep: creators | 17 | 4 | 2 |
| Web Associates: "store idea" to shops | 26 | 0 | 0 |

The sorting was wrong, not the volume: a lead scored high for having an email and a booking app. Nobody checked for a reason to care this week.

## The rules (in code: `score.mjs`, and `tools/godsquad/leads.ts` in dueback-app, same numbers, same test cases)
1. **No visible reason to care now = no email.** Every lead carries `signal` + `signal_url` + `signal_date`: open slots, a broken page, a new location, hiring, a post from the last 60 days.
2. **Their tool already does it = no email.** `tool_covers_it: yes` blocks (DueBack leads on apps that send win-back messages).
3. **Never guess an address.** `email_url` is the page that shows it. Checked in the last 7 days or it goes back to Orion.
4. **70 or more out of 100 to be written to.** Signal 35 (25 when it is only a live page with no date, 35 again for something broken on their site today), fit 20, reachable 20, named person 15, size 10.
5. **A lane needs 1 win per 40 people after its first 40, or it closes.** "No thanks" is not a win. A win belongs to the lane of the email that caused it; someone who wrote to us first is not a win for a cold lane. A closed lane gets no first emails and no bumps. It reopens only with a new offer or a new kind of lead, written in REEVALUATIONS.md.
6. **No email but a form, Instagram or phone = OTHER CHANNEL.** It stays in the book for that channel; never build an address.
7. The send gates of all three businesses refuse a first email to anyone not in the book.

## Lanes
| Business | Open | Closed |
|---|---|---|
| M&A Prep | `creator`, `listing` (pages that list prep tools), `program` (the named person who runs a Wall Street / IB program at a school) | `institution` (generic club, career center, fund, high school inboxes) |
| DueBack | `shop-signal` (a live reason), `partner` (people who serve many shops) | `shop-cold` (everything before Dec 27) |
| Web Associates | `fix-now` (something on their site is broken today), `partner` | `store-pitch` is at 26 of 40: no new ones |

## Commands
```
node social/godsquad/leads/score.mjs lanes
node social/godsquad/leads/score.mjs check <leads.json>
node social/godsquad/leads/score.mjs add  mnaprep|webassociates <leads.json>
node social/godsquad/leads/score.mjs next mnaprep|webassociates [n]
```
DueBack: `npm run squad -- leads check|add|next|lanes` in dueback-app.
After a win, set `"won": true` on that row in `growth/state/sent.json` (or `won` in the status column of `webassociates/sent.csv`). In DueBack, `log ... reply` or `won` counts by itself.

## Lead record
`{project, lane, business, type, city, website, person, role, email, email_url, contact_form, instagram, phone, current_tool, tool_covers_it: yes|no|unknown, signal, signal_type, signal_url, signal_date: "YYYY-MM-DD" or "live YYYY-MM-DD", size, offer, opener, seen_on, not_before: "YYYY-MM-DD" (optional: right lead, wrong week, e.g. a school on break), notes}`

## Where things live
This repo is **public**. Market briefs, the Web Associates book and the DueBack book are in the private `dueback-app` repo (`tools/godsquad/data/`). The M&A Prep book stays in `growth/state/targets.json` because the noon run only has this repo: business contacts people publish themselves, nothing else (no phone numbers, no private notes).

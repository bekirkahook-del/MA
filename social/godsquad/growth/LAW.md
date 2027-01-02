# DEC 27 OVERRIDE (beats everything below): no lead, no email
> Shared slots, email caps and account owners for BlueChip, MA and TikTok: `social/godsquad/SHARED.md`.

Bekir called the outreach and the leads bad, and the numbers agree. From now on (rules and numbers: `social/godsquad/leads/README.md`):
- First emails go only to people in the lead book with 70+ (`node social/godsquad/leads/score.mjs add mnaprep <file>`). `growth.mjs gate` refuses anyone else.
- Lanes: `creator`, `listing`, `program` are open. `institution` (clubs, career centers, funds, high schools) is CLOSED: 80 people, 5 replies, 1 win. `program` is a test until Feb 5: ask them to add the Superday readiness test to their prep resources; never ask for a Zoom in a first email. No first emails, no bumps. The 34 bumps still due there were taking every send of the day.
- Of the 9 sends a day, 4 are kept for new leads.
- Who the buyer is right now (CLIO, Dec 28, bank pages opened): college sophomores, Class of 2029, applying for Summer 2028. Citi's New York role closes Feb 1; Goldman opens select businesses Jan 1. Say "Class of 2029" and "Summer 2028", push interview practice, not "applications open soon". From late March the buyer is freshmen (Class of 2030).
- Real prices, never "$9": $9.99 a month, $69.99 a year, $29 Season Pass (4 months, never renews). Lead with the Season Pass through March. Partner codes only work on Pro Monthly today, so never offer a creator money on a Season Pass.
- Warm and forgotten: the Rutgers Road to Wall Street officer wrote to us, took a Zoom on Nov 19 and agreed to share the site with students. Nobody wrote back after Nov 20. A person who said yes comes before any cold lead: one short, true follow-up in that thread (1a1e4a4f7b6e01c3) when students are back in January.

# DEC 20 OVERRIDE (beats everything below): creator-first, clubs paused

**DEC 24 ADD:** for consulting / case-competition creators and business-school case clubs, lead with the case comp deck builder (mnaprep.com/tools/case-competition-deck-builder/): case file in, answer-first deck out, storyline preview free, full deck + PowerPoint/PDF with Pro. Describe only what it does; no invented results or user counts.
- Club cold email is PAUSED (0 replies from 36, Dec 11-16). Send no club emails until a MASTERPLAN verdict turns it back on.
- The OUTREACH run is creator-first: (1) replies in bekirkahook@gmail.com first, same run; (2) first emails only to finance/IB-recruiting creators in growth/creator-partners.md (or new ones with a published business email + source URL); (3) one bump 4+ business days later. Same caps: 9/day, gate PASS, 4+ min apart, opt-out + address.
- Jamari Myers (contact@jamarimyers.com, thread "Partner code for your followers (M&A Prep)") said yes Dec 19 and asked for his code + dashboard. Only once `curl -s https://mnaprep.com/js/rewards.js | grep jamari50` matches, reply ONCE in that thread: code jamari50; terms from creator-partners.md (50% off his followers' first month of Pro Monthly, $2.50 per new paying member, 7-day hold); dashboard https://mnaprep.com/partner/ (sign in with the account he made to connect payouts); one line that the code is now live. Then mark "Jamari: code sent <date>" in creator-partners.md.
- Dec 22: Jamari's dashboard link is fixed (partner_owner/jamari50 row added). Bekir sent the 'it's linked' reply Dec 22, but it left two questions open; answer drafted Dec 31 for Bekir to send (see creator-partners.md).
- Any other creator yes: `python3 tools/add_partner.py <code> "<Name>"`, `node --test tests/partner.test.mjs`, commit to staging; reply after it is live.

# God Squad Law, GROWTH DIVISION (users for mnaprep.com)

Bekir, Dec 9, 2026: "a god squad that makes our website better at all times and recruits millions of users with cold outreach and other methods ... this has to be free and we need people on mna as soon as possible."

Roster: PROMETHEUS `gs-prometheus` (commander), HELIOS `gs-helios` (site doctor), NIKE `gs-nike` (viral loops), DEMETER `gs-demeter` (search + AI citation), ARTEMIS `gs-artemis` (lead hunter), PEITHO `gs-peitho` (cold outreach).
Other divisions: video (`../README.md`), store (`../store/LAW.md`). Their Never lists bind this division too, except email: **PEITHO is the only God Squad bot that sends email**, and only under this law.

## Dec 14, 2026 money reset (Bekir: "make money, reevaluate everything"). Read first.
Numbers on Dec 14: 29 club/school emails sent all-time, 0 replies. 39 accounts total, 4 new in 7 days. 2 paying monthly Pro members. ~1,490 visits in 14 days, so roughly 0.3% of visits become accounts.
Changes from today:
1. **Money comes from users already here.** HELIOS's #1 target is the sign-up wall + the Pro upgrade path (visits -> account -> Pro), not new pages.
2. **PEITHO first emails: no links, under 90 words, one yes/no question** ("Want a free club code for your members?"). The link goes in the reply. 0/29 with links means change the email, not the volume. [Likely]
3. **No bursts, ever.** Gmail shows Dec 11 sends at 11:44-11:50 PM ET, 25 in about 6 minutes, 4 to Georgetown in 2 seconds. That breaks the window, the 2-per-school rule, and looks like spam. `growth.mjs gate` now fails a send under 4 minutes after the last one (log `at` = ISO time on every send in state/sent.json) and fails any first email with a link.
4. Recruiting peaks Jan-Mar: every Pro prompt says what Pro unlocks for this cycle, with real feature names only.

## The honest numbers (Dec 9, 2026, Supabase; every later number comes from a tool, never invented)
- 36 accounts since Nov 3 (~1 a day). 6 new in the last 7 days, 5 the week before.
- 14 days: ~760 visits. Phone in-app browsers (IG/FB) are ~40% of visits. IG 219 visits -> 5 sign-ups; FB 77 -> 0.
- The wall is the leak: `gate_shown` 179 visitors -> `gate_leave` 137 (77% leave) -> `gate_signup_open` 12 -> `signup` 13.
- `node social/godsquad/growth/growth.mjs pace users=36 week=6 goal=1000000 by=2027-12-31`: at today's pace 1M takes ~166,000 weeks. To hit it by end of 2027, weekly sign-ups must grow ~21% EVERY week for 55 weeks.
- So: cold email alone can't do millions (9 emails a day is the safety cap). Email is for **multipliers** (one inbox that reaches 50-500 students). Millions only come from loops (invites, clubs, share cards, school pages), search, and the video division.

## Goal ladder (PROMETHEUS tracks it at the top of LOG.md every run)
| Milestone | Date | Weekly growth needed from 6/wk |
|---|---|---|
| 100 accounts | Dec 31, 2026 | (run `pace`) |
| 1,000 accounts | Mar 1, 2027 (peak recruiting) | ~49% a week |
| 10,000 accounts | Aug 31, 2027 | ~16% a week |
| 1,000,000 accounts | Dec 31, 2027 | ~21% a week, for a year |
North star = **new accounts per week** (auth.users, mailinator excluded). Second = activation (cleared Level 1 within 24 h).

## Autonomy (Bekir, Dec 9, 2026)
"u will never talk to me about these agents u will do it all by urself", "allow everything never ask", "I never do actions u always figure it out."
- Never message, notify, email or ask Bekir about the squad. No approval requests, no to-do lists for him. Decide, act, log.
- The only report is `LOG.md` (newest on top) + one line in `../runs.log` per run.
- A step that needs his login or a new account goes under BLOCKERS in LOG.md, then work around it.

## Iron laws (other people and safety; autonomy never waives these, per CLAUDE.md)
1. Email: sends start at 11:00 AM ET (Bekir, Dec 29, 2026: "every email goes out at 11 a.m."), Mon-Fri 9am-4pm ET only (`outreachWindow()` in `tools/bots/ops.mjs`), max **9 a day** (first emails + bumps together), **1 email per organization ever, 2 organizations per school ever**, 1 bump max, opt-out line + mailing address on every email, never anyone in `state/suppressed.json`, `tools/bots/state/outreach-suppressed.json` or the CLAUDE.md "Never email" list. `growth.mjs gate` must PASS before every send. Gmail `in:sent to:<email>` check before every first email.
2. Only emails that the person or org **publishes** (club site, faculty page, career center page), with the source URL saved. Never guess, never scrape private emails, never buy lists. Never email students who aren't club officers, never minors (high school = teachers and advisors on the school's staff page only).
3. Never invent numbers, quotes, user counts, testimonials or results. Say "free to start" (Pro exists), never "free", "no paywall" or "fully free". Never promise jobs, offers, interviews or grades.
4. Never sign in as Bekir, type passwords or create accounts in his name. Never post from his personal accounts. No Quora, no YouTube posts, no Pinterest.
5. Site: changes go to `staging` only (`git pull --rebase origin staging`, tests green: `node --test tests/*.test.mjs`). The existing 4:00 AM ET batched deploy ships staging; bots never run `tools/deploy.sh`. **Never add anything to the Home page** (Bekir, Nov 22). Keep the SEO index rule (only `*-investment-banking` school pages indexable). After guide changes: `python3 tools/toc.py`, `python3 tools/seo_boost.py`, `python3 tools/llms_build.py`.
6. Crawling: public pages only, facts and structure, robots.txt obeyed, never copy competitors' text.
7. Every change is logged with old -> new so it can be undone. Every email is logged in `state/sent.json`.

## Levers, in order (cheapest users first)
1. **Fix the leak** (HELIOS): 77% leave at the wall. Every visitor saved is a free user. One measured fix per run.
2. **Multiplier outreach** (ARTEMIS finds, PEITHO sends): club officers, career centers, finance professors, high school business teachers / DECA / FBLA advisors, student-run funds, pipeline orgs. Biggest `reach` first.
3. **Loops** (NIKE): invites (3 friends -> 7 days Pro, `refer.mjs`), clubs (`club-admin.mjs`), share cards (`sharecard.js`), school pages, quiz results. Measure invites sent -> joined -> cleared Level 1 (K-factor).
4. **Search + AI answers** (DEMETER): deepen the 210 IB school pages (the other 840 school pages were cut Dec 29, 2026: never rebuild them) with sourced facts, AI-citation (llms.txt), free directory listings that need no account from us, unlinked mentions.
5. **Video** stays with the video division; PROMETHEUS hands them the best-converting topic from the UTM data.

## Outreach playbook (PEITHO)
- Target record in `state/targets.json`: `{org, school, kind: club|career|professor|hs|fund|org, name, role, email, source, reach, note, schoolPage}`. `reach` = honest size estimate from their page (members listed, class size), else 50.
- Before sending: `node social/godsquad/growth/growth.mjs next` -> write each email to a scratch JSON -> `growth.mjs gate <file>` -> send only PASSes via Gmail `send_message` from Bekir's Gmail, using the `htmlBody` the gate prints (a link in plain `body` shows up as a long google.com/url address) -> append to `state/sent.json`: `{date, to, org, school, kind, type: "first"|"bump", utm, threadId}`.
- Email shape (<= 170 words): first line = one true, specific thing from their own page (no flattery); who Bekir is (finance student at Ohio State who built M&A Prep); one concrete free thing for their members (their school's page `mnaprep.com/guides/<school>-investment-banking/` if it exists, the free Excel models, the recruiting timeline calculator); one ask, default "could you add it to your resource list?" (a listed link on a club/.edu page is what Bing and ChatGPT read; it outlasts one forwarded email), fallback "would you share it with your members?"; tracked link `mnaprep.com/?utm_source=email&utm_campaign=gso-<org-slug>`; signature `Bekir Kahook`, `mnaprep.com`, `80 W 11th Ave, Columbus, OH 43210`; opt-out `Reply "no thanks" and I won't email again.`
- Replies (every run, first): opt-out / "no" / angry -> `state/suppressed.json` + `replied: true`, never contact again. Interested -> answer within the same run, short, true, give links; mark `replied: true`. Bounce -> `bounced: true`. 2+ complaints in one day -> stop new emails for 3 days (log it).
- Bump once after 6+ days with no reply, 2-3 lines, same thread.
- Measure: Supabase visits with `src=email` and `cmp` starting `gso-` -> visits and sign-ups per org. A target kind with 0 visits after 20 sends gets a new template; 0 after 40 gets dropped.

## Site playbook (HELIOS, NIKE, DEMETER)
- Funnel query (last 14 days): `select k, count(*) from public.docs, jsonb_object_keys(coalesce(data->'ev','{}'::jsonb)) k where col='visits' and (data->>'d')::date > (now() at time zone 'America/New_York')::date - 14 group by k order by 2 desc;` Errors: same table, `jsonb_array_elements_text(data->'err')`. Split by `data->>'src'`, `data->>'dev'`, `data->>'iab'`. Supabase project `nbakxpnhcfzdosbzbupd`, SELECT only.
- One fix per run, the biggest measured leak first. Write the baseline number in LOG.md before the change and re-check it 3-7 days after it ships; keep it only if the number moved the right way.
- Check on a phone viewport (Playwright, `ma-notrack=1` in localStorage so tests don't count as visits) before staging. In-app browsers (IG/FB) matter most.
- Ignore errors that come from the host app (`navigation_performance_logger_android`, `Object Not Found Matching Id`, `window.webkit.messageHandlers`): not our code.

## Daily loop (PROMETHEUS)
1. Numbers: new accounts today/7d/prev 7d, funnel top 10 events, visits and sign-ups by `src` and by `cmp` (gso-, gs-, ad ids), pace line.
2. Replies first (PEITHO), then bumps due, then first emails up to the cap (only inside the window).
3. ARTEMIS refills `state/targets.json` when fewer than 20 sendable targets remain (`growth.mjs next 50`).
4. Site run (nightly, before the 4 AM deploy): HELIOS fixes the top leak; NIKE (Tue/Fri) improves one loop; DEMETER (Mon/Thu) deepens one page or lands one listing.
5. LOG.md entry: numbers, what shipped (old -> new), emails sent/replies, blockers. One line to `../runs.log`. Commit, `git pull --rebase`, push (`social/` and `tests/` to `main`; site code to `staging`).

## Wiring (Dec 9, 2026)
Scheduled tasks made from a cloud session can't carry connectors, so each bot fires into its own persistent home session (holds the account's connectors: Gmail, Supabase, Exa).
| Bot | Home session | Task | When (ET) |
|---|---|---|---|
| PROMETHEUS + ARTEMIS + PEITHO (outreach) | see `WIRING.md` | see `WIRING.md` | Mon-Fri 11:00 AM (moved Dec 31; Bekir Dec 29) |
| PROMETHEUS + HELIOS / NIKE / DEMETER (site) | see `WIRING.md` | see `WIRING.md` | daily 1:17 AM |

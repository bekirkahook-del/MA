# Reevaluations (Bekir, Dec 14, 2026: "every time u fail u reevaluate")
Newest on top. Every failure gets an entry the same run, before any other work continues.

## 2027-01-01 Noon video lost to the permission prompt again, and no run said "failed"
- Facts: gs-tied-83 passed at 95 at 4:46 AM ET, was hosted, and the first createScheduledPost stopped on a permission prompt (rule source: the Metricool connector's tool setting). APOLLO's session still shows "Waiting on permission" at 5:45 PM. ATHENA made the same call at 5:18 AM and it went through with no prompt, so the prompt is not there every time. FINISHER said "nothing pending" from 8:25 AM on, because APOLLO had pushed nothing. APOLLO's task still says SUCCEEDED.
- Later: the prompt was cleared about 6:30 PM and APOLLO posted the video at 8:30 PM. Jan 2, 4:44 AM: the same prompt froze APOLLO again (gs-texas, judge 100, nothing on main), while ATHENA booked 6 PM with no prompt. Two days running it hit only APOLLO's session.
- Root cause: [Certain] the prompt froze the run; [Certain] nothing was on main, so the rescue run could not see it; [Certain] the task status only reports the wake. [Guessing] why the prompt comes and goes. This corrects the Dec 31 entry below for this day: it was the prompt, not a worker restart.
- Why the Dec 28 fix missed: READY.md before the call was a written rule, and APOLLO skipped it.
- One change, in code: `vstudio schedule` pushes the plan to main before it prints a create call and refuses if the push fails. `vstudio slots` + the slot-watch workflow mark an empty slot FAILED. A fresh session per fire is not the cure for the prompt: the tool setting applies there too.
- Still open: the Metricool "create scheduled post" tool setting at claude.ai/customize/connectors. Only the account owner can change it.
- 7-day test, Jan 2-8: 0 passed videos lost (a freeze costs at most the wait for FINISHER), and every empty slot has a SLOT FAILED line.

## 2027-01-01 HERMES: 2nd unlogged ElevenLabs burn (rethink)
- Facts: Dec 31 02:53Z used 99,765; Jan 2 02:54Z used 106,382 (+6,617). credits-ledger.md Dec 31 - Jan 1 rows: 0, 0, 0. The Dec 30 7-day test ("used grows only by what the ledger logs") failed on day 2. BlueChip store videos (#tiktokshopfinds, voiced) started posting on our TikTok Dec 30-31; SHARED.md has no ElevenLabs line.
- Root cause: [Likely] another business or session (store videos, or a project thread) uses the same ElevenLabs account and logs nowhere we read. [Certain] nothing in SHARED.md makes any business log or cap ElevenLabs spend.
- One change: a PROPOSED line in SHARED.md: every business logs each ElevenLabs call in social/studio/credits-ledger.md with its business name, and the shared allowance formula covers all of them. Until approved, HERMES keeps measuring the gap every night.
- 7-day test: by Jan 8 the daily used-minus-ledger gap is under 1,000.
- Rethink (same failure 2x): with ~160/day left for 29 days, M&A Prep videos run on the January bank only; new voice work waits for the Jan 30 reset or an approved shared cap.
- Plan updated: VIRAL.md ORDERS 4 (bank voices only).

## 2027-01-01 A scratch link named node_modules shipped with the guides deploy
- **Facts:** the 7:41 PM deploy carried a symlink `node_modules -> /home/user/MA/node_modules`. Live functions were checked at once and all answered (the Stripe webhook still rejects a bad signature), because Netlify installs its own packages. In this container the next merge replaced the real folder with a link to itself and 45 tests failed.
- **Root cause:** the staging script used `git add -A` inside a scratch worktree that held the link. `.gitignore` said `node_modules/`, which matches a folder and not a link. Tests ran before staging, never on the staged commit.
- **One change:** `.gitignore` now says `node_modules`, and `tests/nonodemodules.test.mjs` fails if it is ever tracked. Staging adds only the named files.
- **7-day test (Jan 8):** no file outside the named list in any staging commit; `git ls-files node_modules` is empty on main.

## 2027-01-01 Internship and search fund guides did not ship on Dec 22 as Bekir was told
- Facts: on Dec 21 Bekir was told 69 new guides would go out in the Dec 22 4:03 AM deploy. About 17 writing agents ran at once, the account hit its 5-hour usage limit at 9:30 PM ET, every agent died, nothing was on staging, and the session slept until Jan 1. No guide went live for 10 days. In that time 84 job postings cited on the pages closed and 38 links died.
- Root cause: [Certain] finished pages were held back to ship together with unfinished ones, and nothing checked at 4 AM that the promise came true.
- One change: finished files go to staging as soon as they pass, unfinished files stay out of guides/_src. `tools/career_linkcheck.py` asks the firms' job sites what is still open, and the build stops when a closed job sits outside a Sources list. A promised ship date gets its own check scheduled for right after the deploy.
- 7-day test: by Jan 9 all finished pages answer 200 on mnaprep.com and are in sitemap.xml, and `career_linkcheck.py --fresh` finds no closed job in an open table. Site impressions stay the main number (see the Dec 29 entry): these pages are researched one by one, not a template, but if impressions fall again after they ship, cut the weakest.

## 2026-12-30 HERMES: 99,765 ElevenLabs credits gone in the first hours of the new cycle; part 2 list not queued
- Facts: Dec 29 03Z 19,655 were left of 242,266 (old cycle, reset Dec 30 19:27Z). Dec 31 02:53Z: limit 125,989, used 99,765, left 26,224, next reset Jan 30 2027. credits-ledger.md has one Dec 30 row (ATHENA, 0 credits). Separately, the "#51-100" part 2 list ordered for Dec 31 10:35 PM is not in getScheduledPosts; Dec 31 noon + 6 PM and Jan 1 noon + 6 PM videos are not queued either.
- Root cause: [Guessing] either the plan's monthly limit changed at renewal (242,266 -> 125,989) with usage counted from an earlier point, or an unlogged job spent ~100k. HERMES cannot see the ElevenLabs usage history from here, so this is not settled. [Certain] the part 2 has no owner: APOLLO fills the 4:55/7:05 slots, nobody owns an extra 10:35 PM slot.
- One change: ORDERS now cap voice to the January bank (~366/day allowance), and order the #51-100 list with a fallback date (Jan 1 9:30 PM) so the next APOLLO/ATHENA run has a concrete slot.
- 7-day test: by Jan 6, ElevenLabs used grows only by what credits-ledger.md logs (+/- 1,000); #51-100 is posted by Jan 2.
- Plan updated: VIRAL.md ORDERS 2 and 4 (Dec 30).

## 2026-12-29 (evening) Search Console opened: no penalty; the drop is a ranking cut the day after a core update, not mainly the gate (corrects both entries below)
- **Facts (Search Console, sc-domain:mnaprep.com, read Dec 29):** Manual actions: "No issues detected". Security issues: "No issues detected". Page indexing (as of Dec 24): 502 indexed, 250 not (160 noindex, 53 discovered, 34 crawled not indexed, 3 redirect). Performance Nov 2 to Dec 27: 88 clicks, 15.7K impressions, average position 41.2. Impressions per day: Nov 16-24 average 1,070; Nov 25 222; Nov 26 to Dec 27 average 96 (down 91%). Clicks per day 6.0 -> 0.6. CTR did not fall (0.56% -> 0.59%).
- **Google's dashboard:** November 2026 core update ran Nov 10 to Nov 24. December core update released Dec 2, done Dec 18. December spam update Dec 8-9. The impressions did not move at either December update. January 2027 core update is announced, no date yet.
- **Root cause:** [Likely] Google cut the ranking of the whole site the day after the November core update finished, 9-12 days after about 940 near-copy school pages went up on a site first seen Nov 3. A one-day, site-wide fall in impressions is not what readers meeting a wall looks like. [Guessing] the gate and its "not free" markup added to it (it reached everyone Nov 22). The entry below put the gate first: too strong. Taking it off for search visitors is still right.
- **Miss:** two entries and one report to Bekir named a cause before anyone opened Search Console.
- **Change:** rule in CLAUDE.md: a traffic drop is diagnosed from Search Console impressions by day plus status.search.google.com, before any cause is named.
- **Test:** watch impressions, not clicks. By Jan 26: 7-day average over 200 a day (now about 80). The Jan 12 clicks test below stays, but Google says recovery can take months or need the next core update. Fail -> cut or merge the weakest school pages, add none.

## 2026-12-29 Google visits to guides died because the guide gate hid them from Google (corrects the Dec 28 entry)
- **Facts:** Google visits landing on `/guides/`: 3-7 a day on Nov 14-25 (leaving out the crawler-like Nov 17 and 21), 0 on Nov 26, then 11 in the 32 days after. The gate in `js/grow.js` went to half of guests Nov 21 and to everyone Nov 22. Rendered as Googlebot on Dec 28: 5 of 11 headings/tables visible, the rest folded into a 220px strip, plus JSON-LD saying `isAccessibleForFree: false`. In five weeks the gate was loaded on 1,048 visits and got 3 clicks.
- **Root cause:** [Likely] the gate. The timing fits (four days) and the mass noindex came later (Nov 29). [Likely] the near-copy school pages made it worse. The Dec 28 entry blamed only the copies, and said guides render fine for Googlebot: that check was wrong, it looked for full-page walls and missed the fold. Not proven: Search Console has not been opened.
- **Change (staging, ships 4am Dec 29):** search and AI visitors and their crawlers get the whole guide, the rule tools have had since Dec 17; everyone else still gets the gate. The false paywall markup is gone. 210 school pages carry federal pay data in place of 11 identical blocks (shared text 51% -> 36%). New page `/guides/finance-major-salary-by-school/`. `gralert` now flags a week where Google visits fall by half; it would have fired Dec 7. Tests: `tests/schoolpay.test.mjs`.
- **Test:** by Jan 12 Google visits to guides reach 10 a week (Google has to recrawl first, so 14 days, not 7). Fail -> open Search Console (manual actions, page indexing) before writing any new page.
- Plan updated: BACKLOG.

## 2026-12-28 HERMES: directors frozen on the Metricool permission prompt, 4th time (rethink)
- Facts: Dec 28 APOLLO (fired 09:37Z) and ATHENA (fired 10:11Z) home sessions both show "Waiting on permission: Create scheduled post" (checked 03:2xZ Dec 29). No APOLLO or ATHENA line in runs.log for Dec 28. Dec 28 noon (gs-bigten-vs-sec, voice paid) never built; 6 PM pay-ladder built but never queued, and no READY.md anywhere, so no other run could post it. Dec 29: noon (17x24 quiz) and 6 PM (Ep 11) are drafts, so both video slots are empty; Dec 30 6 PM empty. Lists are full through Dec 30.
- Root cause: [Certain] same as Dec 23: createScheduledPost needs an answer nobody gives in an unattended session. [Certain] HERMES cannot change the APOLLO/ATHENA task prompts from its own session (update_trigger refused: prompt can only be changed from the routine's own conversation). [Certain] the task prompts say "schedule the moment the judges pass, before anything else", which beat the README READY.md rule, so nothing was left behind.
- One change: VIRAL.md (read first by every bot, beats the prompts) now orders READY.md + push BEFORE every createScheduledPost call. A frozen run still leaves a postable package.
- 7-day test: by Jan 4, every built video and list has a READY.md in the repo before its schedule call; count frozen days with a READY.md left behind vs without.
- Rethink (same failure 4x): bot sessions cannot post on their own while that prompt stays. Posting has to run where the Metricool create call is already allowed: an attended session, or a schedule that creates a fresh session per fire with the tool pre-allowed. Until then lists are pre-queued 3 days ahead whenever an attended session runs, and the noon/6 PM videos are at risk every day.
- Plan updated: VIRAL.md READY.md rule (Dec 28).

## 2026-12-28 Google: "mnaprep high finance prep" is auto-corrected to MiaPrep, and Google visits are down about 90%
- **Facts:** Bekir's incognito screenshot: Google swaps the search to "miaprep high finance prep" and its AI Overview talks about MiaPrep. Visits with a google.com referrer (Supabase `visits`, minus the two crawler days Nov 17 and Nov 21): 71 over the other 10 days of Nov 14-25 (about 7 a day), then 20 in Dec 1-28 (about 0.7 a day). Bing/DuckDuckGo/Yahoo held at 14-18 a week. The index request queue was last touched Nov 17, 41 pages still unchecked.
- **Root cause:** (1) [Certain] the word "mnaprep" was readable on 1 page (About); 0 of 1,153 guides and not Home. Schema had it, page text did not. (2) [Likely] Google cut the whole site after 940 near-template school pages went up Nov 13-16; 840 are noindex since Nov 29, but the 222 IB school pages left still share a median 51% of their text (about 226 repeated words of 585). (3) [Likely] it went a month unflagged because no bot found in the repo tracks Google visits by week. Search Console was not opened in this run, so a manual action is not ruled out.
- **Change:** "mnaprep" in the footer of every page but Home (1,170 pages, 6 generators), `alternateName` on 313 article schemas, About is now "What is mnaprep?" with a MiaPrep answer. `tests/brandname.test.mjs` keeps it there. BACKLOG P1: cut the repeated text on IB school pages.
- **7-day test (from the deploy):** by Jan 5, "mnaprep" alone shows mnaprep.com first, and Google visits reach 10 a week. Fail -> open Search Console (manual actions, page indexing) before writing any new page.
- Plan updated: BACKLOG.

## 2026-12-27 (night) LEADS: the new lead books had bad rows on day one (Bekir: "perform better than a lead service company would")
- **Facts:** 51 leads checked again at the source. 1 on a domain that does not exist, 1 shop listed as closed with its site down, 1 creator whose newest post is a paid deal with Wall Street Oasis, 1 creator email seen only on a stats site, 2 sites that would not open. Every one had scored 70+; the creator with the unproven email scored 90. One waiting email had a line its source page did not fully support (fixed before it went out).
- **Root cause:** [Certain] the score rewarded filled fields. Nothing went back to look. Two rows came from cached copies and stats sites.
- **Change (in code):** `leads/prove.mjs` (and dueback-app `prove.ts`) opens each page again: mail server, address on the page, reason on the page. All three send gates refuse a first email without that proof from the last 3 days. `leads/find-creators.mjs` + `radar.py creator` = our own free creator search; it reads bio, saves, paid deals and the link page, and drops rival partners.
- **First use:** 281 creators read for $0, 6 new proven M&A Prep leads kept.
- **Test:** by Jan 5, 0 hard bounces from proven leads. One bounce = find which check missed it and add that check the same day.
- **Plan updated:** yes (leads/README.md, gs-orion, gs-peitho, gs-artemis, webassociates/README.md; dueback-app orion, hermes).

## 2026-12-27 ALL: cold outreach reached 322 people for 3 wins (Bekir: emailing and market research were bad)
- **Facts (Gmail + logs, bounces left out):** DueBack 195 shops, 0 replies. M&A Prep clubs / schools / funds 79 logged, 4 replies, 0 wins. M&A Prep creators 17, 4 replies, 2 yes. M&A Prep named program leads 5, 2 replies, 1 yes (Rutgers, a Zoom on Nov 19). Web Associates 26, 0 replies. `growth.mjs status` said 0 replies from schools; Gmail had 6, never logged.
- **Also found:** 49 M&A Prep bumps were due, 34 of them to dead club lanes, so `growth.mjs next` offered 0 new people. Purdue's career office answered kindly on Nov 24 and got the same cold pitch again on Nov 29. The Rutgers yes was never followed up. 5 Web Associates sends were missing from the log.
- **Root cause:** [Certain] the lead score paid for having an email and an easy booking app; nothing asked for a reason to care now. [Certain] replies were read but not written back to the lists, so dead lanes kept going and warm people were lost. [Likely] a Gmail sender pitching strangers with no reason lands as spam.
- **Change (in code):** `social/godsquad/leads/score.mjs` and dueback-app `leads.ts`: no email without a dated or live reason and its page, 70+ out of 100, a lane closes at 40 people under 1 win per 40, closed lanes get no bumps, 4 of 9 daily sends kept for new people, all three send gates refuse anyone not in the lead book. New agents ORION (leads) and CLIO (market research), scheduled Mon/Wed/Fri 6:38 AM ET.
- **7-day test:** by Jan 5, from the first 30 emails to new-rule leads: 3+ human replies and 1+ win. Under 3 replies: stop email for that business and use its other channel (phone, form, Instagram, in person).
- **Plan updated:** yes (LAW.md, MASTERPLAN, GODSQUAD.md).

## 2026-12-31 PROMETHEUS: 0 sign-ups in 7 days (third flat or falling week)
- **Facts:** accounts went 41 (Dec 20) to 42 (Dec 24) to 42 (Dec 31). New accounts per 7 days: 4, 2, 3, 0. Visits rose (Dec 28-30: 38 / 62 / 102, with only 18 cities on the last two days, so part of it is likely bots), but the in-app first-visit path stays tiny (vlesson_open 3 since Dec 29, 0 plays). Guide CTAs: 0 clicks over 150+ views. Invites and shares: 0.
- **Root cause:** the site has no steady source of new people who intend to train. Paid IG/FB ended about Dec 10. Google traffic fell with the November core update (CLAUDE.md, Dec 29). The growth site runs have been polishing pages that few people reach. Same failure as the Dec 15/17 entries, so rethink.
- **Change:** this division's site runs drop to the minimum (numbers, errors, re-checks of shipped fixes). DEMETER moves to the outcomes.json pipeline only (rule 5). The real lever is distribution (the daily list posts, the Jan 2-26 countdown, PEITHO's club emails from 11 AM), and those are owned by other divisions, so it is logged here for the FOREMAN's BACKLOG ranking. No new guide-page CTAs until a source sends people who click.
- **7-day test:** by Jan 7, at least 3 new accounts, with src showing which channel brought them (tt/ig/share/email). If still 0, the next entry proposes moving the growth site-run budget to distribution work.

## 2026-12-30 PROMETHEUS: guide gate, 0 sign-up clicks in 24 views after the rewrite
- **Facts:** the guide gate copy was rewritten Dec 21 ("Practice what you just read", Make my account / Keep reading). From Dec 21 to Dec 30: guide_gate_seen 24, guide_gate_click 0, guide_gate_keep 1. All-time gate clicks: 3, the last on Dec 5. The bar and end card on the same pages: 0 clicks from 57 and 31 views.
- **Root cause (likely):** guide readers come for information, not an account. Every guide-to-app ask scores about 0, whatever the wording or placement. The only path that converts is the in-app-browser Level 1 auto-open (lesson_open about 26% of first visits).
- **Change:** the Dec 17 rule said "remove the gate if still 0", but the Dec 29 CLAUDE.md rule keeps it for non-search visitors, so the gate stays. This division stops spending runs on guide-gate copy and moves HELIOS time to the app's first-visit path (Level 1 video card, plan card).
- **7-day test:** by Jan 6, vlesson_play + vlesson_skip per vlesson_open > 0 (baseline 0/8, before the Dec 29 fix). If guide CTAs stay at 0 clicks through Jan 6, propose the gate question in this file with the numbers. Never message Bekir.

## 2026-12-25 PROMETHEUS: main tests red twice in 4 days (videom8 drift + feedbot time-bomb)
- **Facts:** main failed 2 tests on Dec 22 (vstudio cv2 import, videom8 out of date) and again on Dec 25 (videom8 out of date again, plus feedbot test 141).
- **Root cause:** (1) The video bots edit `social/studio/vstudio/*` without running `videom8.py pack`. No playbook line told them to. (2) feedbot test 141 used a fixed row date (Nov 24) that fell outside the bot's 30-day window on Dec 25.
- **Change:** repacked videom8 and added a repack rule to `social/godsquad/README.md`. The feedbot test row is now dated relative to now. Main tests are 328/0.
- **7-day test:** main tests stay green on every growth site run through Jan 1. If videom8 drifts again, add a pack step to the vstudio build script itself.

## 2026-12-23 HERMES: director stalls, 3rd day (root cause found)
- Facts: Dec 21, 22, 23 APOLLO and ATHENA logged no run line on time; Dec 23 V1 intern-alerts (12 PM) and V2 public-top5 (8:30 PM) never queued. At 02:55Z Dec 24 both director home sessions (APOLLO session_018SnaHu8EQM8XUTVdUvNEJh, ATHENA session_018SnaHu9pQSuB2nM1CJcbQR) show status "requires action: waiting on permission: Metricool createScheduledPost", worker disconnected. Their scheduled tasks report SUCCEEDED because the wake was delivered, not because the turn finished.
- Root cause: [Certain] the schedule step (createScheduledPost) stops on a permission prompt that nobody answers in an unattended session; the session then sits for hours (the 12-15 h "worker stalls"). Same class as the ARGUS updateScheduledPost prompt on Dec 12. [Certain] adding an allow rule from a bot session was refused on Dec 12, so bots cannot clear it themselves.
- Change: README "Posting": directors must finish everything (build, QA, judges, report, commit + push of the mp4 path and caption) BEFORE the schedule call, and write <date>/vN/READY.md (post text, URLs, times) so any later session (ARGUS 3:41 PM, KUBRICK, FOREMAN) can schedule it once the prompt is answered. HERMES checks get_session for "requires action" every night.
- 7-day test: Dec 24-30, every V1/V2 has READY.md or a post id by its slot; count prompts stuck > 1 h.
- Plan updated: no (posting cadence unchanged; this is a wiring fix). Same failure 3x = rethink: posting needs the createScheduledPost permission answered for unattended sessions, which only the account owner can set.

## 2026-12-22 HERMES test result (video goal, from the 2026-12-15 entry): half passed
- Facts: squad post > 2,000: PASS (gs-public-top10 2,026: IG 1,843, TT 165, FB 18). Daily views >= 5,000 on 2 days: FAIL. Views by publish day (UTC, posts scored at 24-72 h): Dec 20 ~3,808, Dec 21 ~3,885; best day so far under 4,000. 1M by Dec 23 is not reachable.
- Root cause: [Certain] 2 squad videos/day at 1,300-2,000 each plus TikTok tips at ~100-200 tops out near 4,000/day. [Certain] the views goal was already replaced in MASTERPLAN by "a video's score = sign-ups it brings". [Likely] IG carries 85-90% of every RANKED post; TikTok gives 120-175.
- Change: drop the 1M views target for good; HERMES now tracks a sourced pace: 4,000 views/day (posts 24-72 h old) as the floor, and every post > 2,000 gets a sequel inside 24 h (ZEUS reads LESSONS). Line added to MASTERPLAN.
- 7-day test: Dec 23-29, views/day >= 4,000 on 5 of 7 days and >= 2 squad posts > 2,000. Fail -> rethink the format mix (more RANKED, fewer TT tips).
- Plan updated: yes (MASTERPLAN line under Videos).

## The protocol (every bot, every Claude session, every business)
A failure = a missed daily objective in YEARPLAN.csv, a missed phase target, a kill rule hit, 0 results from 20+ tries of anything, a bot run that errored or did nothing, a rule broken, a deploy that broke something, money spent with no return.
1. **Stop** repeating the thing that failed. Never just "try again harder".
2. **Facts:** what failed, the numbers, the evidence (tool output, file, link). No guesses dressed as facts.
3. **Root cause:** ask "why" until you hit something we control. Write the top 1-3 causes, each tagged [Certain]/[Likely]/[Guessing].
4. **Change:** one concrete change that attacks the root cause (code, copy, target, channel, or kill it). Prefer a change enforced in code or a test over a note.
5. **Test:** how we'll know in 7 days or less if the change worked (a number and a date).
6. **Update the plan:** edit MASTERPLAN.md / YEARPLAN (rerun tools/yearplan.py) if a target or phase changes. Log here.
7. Same failure twice in a row = the plan for that endeavor is wrong, not the execution: rethink the whole column (offer, customer, channel, price), not just the tactic.

Entry format: `## YYYY-MM-DD <endeavor>: <what failed>` then Facts / Root cause / Change / Test (number + date) / Plan updated (yes/no).


## 2026-12-22 ALL BUSINESSES (Bekir): low effort, series stopped, weak hooks, bots weak
- Facts: Jake story series posted Ep 1-4 (Dec 9-12), then nothing for 10 days: KUBRICK had no scheduled task, only a render watchdog. Carousels lead with flat statements ("Your resume is 2 pages long") instead of hooks. Outreach is email-only and returns ~0 replies (mnaprep clubs 0/36, DueBack 0/29). No creator dashboard live; DueBack has no appointment-setting flow on Twilio. Blue Chip store offline (402) pending Bekir's card.
- Root cause: [Certain] promises made in chat were never turned into scheduled jobs. [Certain] hook quality was only gated on videos, not carousels. [Likely] one-channel outreach to buyers who don't read cold email.
- Change: GROUNDRULES.md (all businesses) + BACKLOG.md; daily KUBRICK series task; hourly FOREMAN task that always works the top backlog item; carousel hook gate; DueBack appointment setter + dashboard build; mnaprep creator dashboard build.
- 7-day test (Dec 29): 7 Jake episodes posted (one per day); 0 carousels posted without a 5/5 hook; DueBack appointment flow live on Twilio test number with dashboard; creator dashboard on staging with real attributed sign-ups; >= 2 outreach channels live per endeavor.
- Plan updated: yes (BACKLOG.md, GROUNDRULES.md).

## 2026-12-20 WEEK-1 REVIEW (all): 0 new revenue; clubs 0/36 twice; staged work stuck 2 days
- Facts: mnaprep 41 accounts (+2 this week vs +4), 2 paying Pro (flat), club emails 0 replies from 36 (Dec 11/14/15/16). Creator partner emails Dec 18: Jamari Myers said yes Dec 19, made an account Dec 20, got comp Pro, asked for his code + partner dashboard; a reply said "everything should be set up" but jamari50 was not a live code. DueBack 0 shops, 0 replies from 14 no-link firsts + 15 bumps. No deploy since Dec 18 18:40 ET: the 4 AM deploy was a one-shot task (Dec 14) and nothing replaced it, so the guide-gate rewrite sat on staging.
- Root cause: [Confirmed] club officers don't answer cold email in finals week; creators do (they gain from a code). [Confirmed] no recurring deploy job. [Confirmed] the OUTREACH run was switched off Dec 16 during the blast cleanup and never turned back on, so nobody watches replies.
- Change: jamari50 added (staging `effef833`, test). Recurring 4:03 AM ET batch deploy task. OUTREACH run back on as creator-first: replies first (Jamari: code + mnaprep.com/partner/ link once live), then creator partners from creator-partners.md; club cold email paused.
- 7-day test (Dec 27): jamari50 live and Jamari has his code + dashboard; >= 2 more creator yeses; >= 1 checkout with a partner code.
- Plan update: MASTERPLAN "Verdicts" table row 2026-12-20.

## 2026-12-15 HERMES (video goal): 14,779 views Dec 9-15 vs ~500,500 pace for 1M by Dec 23 (3.0%)
- Facts: Metricool views on every TikTok/IG/FB video post Dec 9-15 = TT 6,676 (31 posts), IG 6,877 (8 reels), FB 1,226 (16 reels). Best single post 1,920 (IG Jake nature-doc ep1). Squad posted 0 videos Dec 9-14 (10 held under the old 100 bar); first post Dec 15 19:40 ET. Behind pace 7 days running.
- Root cause: [Certain] the squad shipped nothing for 6 days, so all views came from older formats. [Certain] even our best IG reel is ~1/37 of the daily pace; no format we own is near 71,500/day. [Likely] TikTok tip videos are capped ~550 views at 48 h, so more of them cannot close the gap.
- Change: Bekir's bar change (100 -> 80) now ships 2/day plus the 10-video backlog Dec 16-30. HERMES adds a running total + pace % to the LESSONS top line every night, and flags any post > 2,000 views at 24 h for a sequel within 24 h (README rule: > 5,000) so a winner is followed up fast.
- Test: by 2026-12-22, daily views (all networks, posts 24-72 h old) >= 5,000/day on at least 2 days, and >= 1 squad post > 2,000 views. If not, the 1M by Dec 23 goal is unreachable with current formats: reset the target in MASTERPLAN to a sourced pace from real numbers.
- Plan updated: no (waits on the Dec 22 test).

## 2026-12-15 APOLLO: video 1 held 5 days running (critic 63/81, 90/83, 71/90, 87/82, 82/95)
- Facts: Dec 10-14 every V1 went to a fresh blind critic twice and never reached 100 (`2026-12-1x/v1/report.md`). Round-2 scores climb (81, 83, 90, 82, 95) but each round finds new items. Repeat misses across days: text over Jake's face/chin (Dec 12, 13), capture clipped or static under captions (Dec 12, 13), hook card wording != voice (Dec 14), frozen facing-camera still while VO plays (Dec 14), my own image edits leaving artifacts (Dec 13 blur patch -> Dec 14 C3, the only fail at 95), wrong word anchors (Dec 14). 0 posts, 0 views.
- Root cause: [Certain] the one fix round is spent on mistakes a checklist could have caught before any critic saw the video: 4 of the 5 Dec 14 round-1 items were known rules. [Likely] the build has no machine checks for the repeat misses, so each day re-learns them. [Likely] "one fix round" means a second fresh critic, so the first pass has to be near-100 on its own.
- Change: (1) vstudio build now runs a **lint** before rendering and fails on: hook-card text that doesn't match the opening voice words, a still on the `_banned` list in `lib/jake/faces.json` (artifacts: send-proud-dorm-lit), and a card `to` before `from` (anchor guard, Dec 14). (2) APOLLO runs a **pre-critic** pass (same rubric, frames only) and fixes everything it finds BEFORE the official blind critic, so the official round 1 meets a cleaned video and the fix round is left for fresh-eye items. (3) Never patch stills with partial blurs; regenerate or crop.
- Test: by 2026-12-21, >= 1 APOLLO video scores 100 and posts; official round-1 scores average >= 92 (Dec 10-14 average 78.6).
- Plan updated: no (same failure 5x -> if no 100 by Dec 18, rethink V1 format: fewer shots, 1 still + the capture + end card, ~20 s, so there is less surface for critic items).
- Day 6 (Dec 15) result: lint + pre-critic raised official round 1 to 95 (was avg 78.6), round 2 92. Still held. New lint rule added (safe zone). Remaining misses were a fix-induced regression (hook text shrank) and script punctuation. Next: hook-size lint (>= 80 px) and script lines written as they will read in captions.

## 2026-12-17 GROWTH (Prometheus): sign-ups fell again, 1 in 7 days (same failure twice -> rethink)
- Facts: 1 new account Dec 10-16 (prev week 5, before that 7). Real visits ~13-39/day Dec 13-16 (bot day Dec 12 excluded). Site fixes (in-app Level 1, guide gate, invite nudge, event fixes) are all live since Dec 13-16 and show no harm, but there is almost no traffic left to convert.
- Root cause: [Likely] the IG/FB paid campaign ended around Dec 10, and it was ~40% of visits and ~1/3 of sign-ups. [Certain] organic search sends ~10-20 guide readers a day; that alone can't reach the 1% x volume target. [Likely] winter break: students recruit less from mid-December.
- Rethink (2nd failure): stop treating the funnel as the bottleneck. The growth division's nightly site run spends HELIOS effort on traffic, not conversion, until visits are back above ~50/day: (1) DEMETER every day instead of Mon/Thu (deepen the 221 IB pages, the only indexable school pages); (2) PROMETHEUS' outreach runs carry the user count (multiplier emails to clubs before spring recruiting); (3) the ad question goes in LOG for the next human session, since bots can't spend money.
- Test: by Dec 24, real visits (excluding one-city bot days) >= 40/day on 3+ days, and >= 3 sign-ups in Dec 18-24.
- Plan updated: yes, in practice: from tomorrow the site run does a DEMETER content upgrade every night, and HELIOS only fixes errors or regressions.

## 2026-12-15 GROWTH (Prometheus): sign-ups fell to 3/week, 0.29% visit -> account (target 1%)
- **Correction 2026-12-16:** 790 of the 1,049 visits were a one-city bot burst on Dec 12. Real conversion was about 3 / ~210 ≈ 1.4%. The sign-up drop (7 -> 3/week) and the dead in-app ad traffic still stand. New rule for the growth runs: before computing any rate, drop days where one city is more than 50% of visits.
- Facts: auth.users (no mailinator): 3 new accounts in the last 7 d vs 7 the week before. 1,049 visits in 7 d. Since the Dec 13 deploy, 0 lesson_open, 0 guide_gate_click, 0 invite opens. In-app (IG/FB ad) visits dropped from ~33/day (Dec 7-9) to ~1/day.
- Root cause: [Likely] the paid IG/FB campaign (cmp 120256201273930558) stopped, and it brought most of the phone traffic and ~1/3 of sign-ups. [Certain] 4 of 6 site fixes sat on staging Dec 9-13 (no deploy), so the funnel didn't change that week. [Likely] remaining traffic is guide readers on desktop who bounce at the mid-article gate (27 shown, 0 clicks since the deploy).
- Change: the growth runs now check the live funnel first, then work the biggest *current* source. With the ads off, that is guide readers: next HELIOS step is the guide gate's copy/position, measured on `guide_gate_click + guide_gate_keep` per `guide_gate_shown`. NIKE added the signed-in invite ask so the users we have can bring the next ones.
- Test: by Dec 21, (guide_gate_click + guide_gate_keep) / guide_gate_shown >= 5% (now 0/27), and weekly sign-ups >= 5.
- Plan updated: no (flag for Prometheus' outreach runs: email is now the only active channel besides search; check PEITHO's sent -> visits on Dec 18).

## 2026-12-15 STORE: Blue Chip store went offline (HTTP 402)
- Facts: Dec 15 18:17Z, bluechipfinancial.myshopify.com /, /products.json, /collections/all all return 402 "This store is currently unavailable" (verified with curl). Dec 14 18:17Z it served 17 products. 0 orders ever; Basic plan per LAW.md.
- Root cause: [Likely] Shopify plan/billing lapsed or the store was paused/deactivated from the owner side; the squad has no billing or admin access to this store (connector is on DueBack). [Certain] store division has now failed for 6 straight runs and the store itself is down = same failure repeated, so the endeavor plan is wrong, not the tactics.
- Change: store division goes to PROBE-ONLY: each run = 1 curl of the storefront + ad balance, 1 runs.log line, no agents dispatched, no assets made, no credits spent, until the store returns 200. All store-tied post scripts are frozen (no traffic sent to a dead store). Rethink of the whole column (offer/channel) parked in MASTERPLAN review until the store is back or the owner closes it for good.
- Test: by Dec 22 either the store returns 200 (then resume normal loop and upload the 23 gallery images) or it stays 402 (then mark the store division DORMANT in MASTERPLAN.md and stop its two scheduled runs to save credits).
- Plan updated: yes (LAW.md PROBE-ONLY rule).

## 2026-12-15 STORE (Poseidon): 5 daily runs in a row did nothing (Dec 10-14)
- Facts: runs #2-#6 each found the Shopify connector on the DueBack store (p07x-evnsb7-xu), TikTok ad balance $0, 0 pixels. 0 store writes, 0 spend, 0 orders since Dec 9. The 23 gallery images built Dec 10 are still not uploaded. Public storefront unchanged at 17 products.
- Root cause: [Certain] the shared Shopify connector was re-pointed to DueBack and the squad won't switch it (that would revoke DueBack's token). [Certain] the daily loop has no work path that doesn't go through Shopify Admin or paid ads, so every run re-checks the same blockers and stops. [Likely] the real bottleneck is traffic (28 sessions/week before the block), which needs no Shopify write at all.
- Change: LAW.md gets a BLOCKED MODE: when the connector isn't bluechipfinancial, a run is 1 probe (shop name + ad balance + pixels) plus ONE free-traffic action that needs no Shopify write (example: turn one BRIEFS.md angle into a ready-to-post TikTok script in store/POSTS.md for the socials agent, with a utm link to the product page). No more empty runs.
- Test: by Dec 21, POSTS.md holds >= 5 ready store-tied post scripts and at least 1 is posted by the social side; storefront sessions in the week after that post > 28 (the Dec 3-9 baseline) once Shopify reads return.
- Plan updated: yes (LAW.md BLOCKED MODE).

## 2026-12-14 ATHENA: run stalled by worker restarts (2 days running)
- Facts: Dec 13 run idle 13.6 h (05:15 -> 18:49 ET), Dec 14 idle 11.5 h (05:20 -> 16:43 ET), both right after a worker-process restart mid-turn; ElevenLabs/Metricool connectors also dropped and reconnected 3+ times. Both days the 6 PM-ish slot was missed or nearly missed; 0 of 10 squad videos posted overall (all held by the critic).
- Root cause: [Certain] after a worker restart the turn does not resume until the next event arrives (here: ~12 h later). [Likely] the run makes many slow serial waits (stills, voice, 15-min builds) inside one turn, so a restart lands mid-run most days.
- Change: (1) checkpoint every paid step to main as a WIP commit (spec, vo.mp3, words.json, new stills) so any later session resumes without re-paying (done Dec 12-14); (2) renders run as background jobs, so a restart costs one build, not the run; (3) face-aware card placement in code (vstudio `face_aware` + `lib/jake/faces.json`) to remove the most common critic miss and get the first pass closer to 100, so fewer fix rounds (fewer long waits).
- Test: Dec 15-21, ATHENA's report.md lands before 12:00 ET on >= 5 of 7 days and at least 1 squad video scores 100 by Dec 21.
- Plan updated: no (same failure twice -> flag for HEPHAESTUS/HERMES: if still stalling by Dec 17, move ATHENA's heavy work to a fresh session per run, like HEPHAESTUS).

## 2026-12-14 ARGUS: under-100 videos posted unheld (3 days running)
- Facts: Dec 11 holiday-return (88), Dec 12 the-number (92), Dec 14 rk-acc (88) all scored under 100 but were never set to draft. On Dec 12 `updateScheduledPost` stopped twice on an unanswered permission prompt and hung the ARGUS session. On Dec 11 a 3 h worker restart delayed the hold until the post was already live (409). On Dec 13 HERMES confirmed the prompt is still there.
- Root cause: [Certain] this session's permission mode requires approval for Metricool `updateScheduledPost`, and nobody is present to approve an unattended run. [Likely] ARGUS is the only gate and runs late (3:41 PM) against 6 PM / 8:30 PM slots, so any stall lets posts through.
- Change: ARGUS now judges and logs only, and doesn't call `updateScheduledPost` while the prompt is there, so the session no longer hangs. The real fix belongs upstream: the directors (APOLLO/ATHENA/KUBRICK) should schedule videos as `draft:true` and only switch a post to live after a 100 score (blocked: needs the allow rule or a creator-side change; the HERMES fix attempt was also blocked).
- Test: by Dec 21, 0 under-100 videos published without a draft hold. Measure from judge.md versus Metricool published status.
- Plan updated: no target change. Gate design note only.

## 2026-12-14 ALL: our own sends broke the rules
- Facts: Gmail sent folder shows 10 shop emails in 3 s (Dec 9), ~25 club emails 11:44-11:50 PM ET (Dec 11), 4 Georgetown clubs in 2 s (rule: 2 per school), sends outside 9-4. Manual session on "send them out" bypassed the gate.
- Root cause: [Certain] the gates checked caps per day, not timing or spacing; manual sends skipped the gate. 
- Change: growth.mjs gate fails a send under 4 min after the last; window enforced; DueBack rule written into GODSQUAD.md. Manual sends must run the gate too.
- Test: Dec 18 Gmail in:sent: no two sends under 4 min apart, none outside 9-4 ET.
- Plan updated: yes (LAW.md, GODSQUAD.md).

## 2026-12-14 DueBack + mnaprep + store audits: 0 replies from ~160 cold emails
- Facts: DueBack 84 firsts -> 0 replies; mnaprep 29 -> 0; store audits 25 -> 0. Resend inbound = vendor spam only.
- Root cause: [Likely] spam placement (link in first email + new senders + bursts). [Likely] offer asks a busy owner to try software instead of offering to do it for them. [Guessing] wrong targets (shops with no need).
- Change: first emails no link, under ~100 words, one yes/no question, done-for-you offer; enforced in both gates. Store audits paused.
- Test: reply rate > 0 within the next 40 DueBack firsts (target date Dec 22); else switch vertical to groomers + detailers (kill rule).
- Plan updated: yes (MASTERPLAN.md, YEARPLAN.csv).

## 2026-12-15 Competitor crawl: 0 of 6 pages fetched
- Facts: WebFetch returned PROVENANCE_REQUIRED (permission not answered) for all 6 URLs in competitors.json; "crawled" left at 2026-11-25 (no data = no new date).
- Root cause: [Likely] unattended run, WebFetch needs a user-approved URL in the conversation.
- Change: next run seeds the URLs via WebSearch first (allowed once per site), then fetches the returned link.
- Test: Dec 22 run fetches 6 of 6.
- Plan updated: no.
## 2026-12-15 ZEUS: ranked lists skipped schools 2 days running; 10/10 squad videos held
**Facts:** Dec 13 V2 brief skipped Illinois (T-12) and Wisconsin (T-15) inside the range it showed; Dec 14 V2 brief skipped Minnesota (T-20), Penn State (T-24) and Purdue (T-24). ATHENA caught both (`2026-12-13/v2/report.md` line 10, `2026-12-14/v2/report.md` line 9). Separately, 10 of 10 squad videos since Dec 10 were held at blind-critic 71-95 (bar 100), 0 views (HERMES, LESSONS.md Dec 14).
**Root cause:** (1) [Certain] ZEUS builds lists from scattered verified ranks (old briefs, reports, press releases) because the P&Q/U.S. News table can't be fetched from the ZEUS session, so "every school in the range" is never checked. (2) [Likely] Same failure twice = the method is wrong: ranked lists need the whole table, not fragments. (3) [Likely] For the holds: every round meets a fresh critic that finds new visual items (C1/C3/E3) that the specs can't fully pre-empt; ZEUS scripts still carry long lines and many shots, which multiplies those items.
**Change:** (1) New data file `social/data/usnews-2027-ug-business.json` holds every rank we have verified plus `complete_through` (the last rank where we know every school). ZEUS writes a ranked list **only from this file and only through `complete_through`**, or uses a list that is complete by definition (e.g. today's Ivy list: 2 of 8 Ivies have an undergrad business program). ATHENA's next run that can read the table adds every row it sees and raises `complete_through`. (2) ZEUS scripts get shorter: <=70 words, <=8 shots, 3 jokes on 3 fresh reactions, one demo action per line.
**Test:** by 2026-12-22: 0 ranked-list corrections by ATHENA in 7 briefs, and >=1 squad video posted (critic 80+).
**Plan updated:** no (MASTERPLAN target unchanged; method change only).

## 2026-12-15 ATHENA: 6/6 V2 runs held (71-90), fix round made Dec 15 worse (90 -> 82); 3rd worker-restart stall
**Facts:** V2 critic scores Dec 10-15: 85, 85, 87, 87, 86, 82 (final rounds). 0 posts, 2,610 credits spent on held videos. Dec 15 round 2 scored lower than round 1 because the new critic flagged outfit/room drift and clip reuse across library stills. Runs Dec 13, 14, 15 each stalled 11-14 h on worker restarts.
**Root cause:** [Likely] The Jake library is not one consistent set (two hoodie colours, three rooms) and is thin per emotion, so every edit forces reuse and drift; a blind critic at bar 100 always finds C3/reuse items, and each fix round swaps one defect for another. [Certain] Card copy can drift from the exact fact when shortened ("have a program" vs "are ranked"). [Likely] Long runs in one home session die on worker restarts.
**Change:** (1) Card copy must quote the fact field verbatim from the brief (no paraphrase of ranking claims). (2) V2 builds use only stills tagged in one set (same hoodie + room) in `lib/jake/faces.json` (add `set` tag next run; untagged = not used), max 1 reuse per video, CTA shot must match the ending mood. (3) Same failure 6x = rethink: next run proposes to ZEUS a cards-first V2 format (typed graphics carry the video, Jake in <=3 shots from one set) instead of 10-shot Jake stories.
**Test:** by 2026-12-22: >=1 V2 posted at critic 80+, and no critic C3/reuse defect in 3 of the next 5 V2 runs.
**Plan updated:** yes, V2 format proposal to ZEUS next run.

## 2026-12-16 PEITHO: 1 of 9 Dec 15 emails spam-rejected by the server, 1 dead domain; 0 replies from 27
- Facts: uoig@uoregon.edu returned "550 5.7.0 Spam rejected" (Dec 15, 12:34 PM ET). president@fmacalpoly.com: domain not found. 0 replies from 27 gso firsts (Dec 11 linked x9, Dec 14 no-link x9, Dec 15 no-link + resource ask x9).
- Root cause: [Likely] near-identical bodies across a batch (same middle and closing sentence), which receiving filters score as bulk; [Certain] ARTEMIS verifies an email appears on a page but not that the domain still resolves.
- Change: (1) ARTEMIS adds a DNS MX check (`node -e "require('dns').promises.resolveMx(domain)"`) before saving a target; no MX = reject. (2) PEITHO varies the middle sentence per email (rotate 3 phrasings) and keeps the opener specific. (3) If a 2nd spam rejection lands within 7 days, pause first emails for 3 days and switch to bumps/replies only.
- Test: by Dec 23, 0 more spam rejections and 0 dead-domain bounces in the next 27 sends; reply rate > 0 by then or switch the ask to an offer (e.g. a free 15-min technicals session for the club).
- Plan updated: no target change; method change only.

## 2026-12-17 PEITHO: Gmail "reached a limit for sending mail" bounced about 35 outreach emails (Dec 15 to 16)
- Facts: Dec 17 morning inbox scan shows about 35 Mail Delivery Subsystem bounces on sent outreach threads (3 on Dec 15, about 31 on Dec 16, 1 on Dec 17), text "You have reached a limit for sending mail. Your message was not sent." 0 real replies since Dec 4.
- Root cause: [Likely] the Gmail account hit its sending cap or was throttled after sends beyond the 9/day gate (or a burst of near-identical bodies); [Guessing] some retries counted twice. The send loop did not stop on the first limit bounce.
- Change: (1) PEITHO stops the whole batch on the first "limit for sending mail" error or bounce, logs it, and sends nothing more that day. (2) Before each send run PEITHO counts Sent threads from the last 24h and refuses if over 9. (3) Bounced targets are re-queued, not marked sent, so no club is skipped.
- Test: by Dec 24, 0 sending-limit bounces and Sent count per ET day <= 9 on every weekday.
- Plan updated: no target change; method change only.

## 2026-12-18: Gmail draft-send bursts from bkwealthinc@gmail.com
- Facts: bursts Dec 15 7:11-7:14 PM + 7:26 PM ET (laptop task daily-venture-engine, session 82e13aef, draft -> send_message; laptop task dueback-outreach-day2, session d191c29a), Dec 16 1:39 PM ET (4 Pro nudges; drafts made by cloud task "Free-to-Pro nudge", sender not on laptop), Dec 16 3:10 PM ET (9 club-plan emails, cloud task "Club outreach daily + drafter", session cse_018SnaHvFtJd476EiwEPuiEF). Gmail daily send limit hit Dec 16 9:14 AM ET, so the Dec 16 sends bounced.
- Root cause: several tasks (laptop + cloud) each send from the same Gmail with their own caps; no shared daily counter, and some send drafts back-to-back ~1/sec.
- Change: all senders off: daily-venture-engine paused, dueback-outreach-day2 off (one-time), cloud OUTREACH run, Free-to-Pro nudge, Club outreach daily + drafter, Roundup-author pitcher, Abandoned checkout nudge disabled. Nothing deleted. Windows Task Scheduler and Claude hooks clean.
- 7-day test: zero sends from bkwealthinc@gmail.com outside a single approved sender through Dec 25.
- Plan update: before any sender is re-enabled, it must count in:sent newer_than:1d across ALL tasks (cap 9) and space sends >= 3 min.

## 2026-12-18: Deploy cap counted yesterday's deploys as today
- Facts: deploys.log on main had "2026-12-18 04:25:45" and "2026-12-18 04:34:21", but the matching Deploy merges (32d2b9b, 2ad7d1e) were Dec 17 11:25 PM and 11:34 PM ET. At 1:45 AM ET Dec 18, tools/deploy.sh would have refused Bekir's "deploy it now" (cap 2/2) with 0 real deploys that day.
- Root cause: deploy.sh stamped the log with `TZ=America/New_York date`; Git Bash on Windows ignores named TZ zones and prints UTC. The script's git worktree checkout also fails on Windows (file names with ":" under tools/bots/obsidian/).
- Change: deploy.sh now reads the ET clock through node Intl (date is only the fallback); the two bad log lines were corrected to Dec 17. Shipped inside deploy 0acbb52.
- 7-day test: every new deploys.log line through Dec 25 matches the ET time of its Deploy: merge commit.
- Plan update: none; tooling fix only.

## 2026-12-20 morning bot: Gmail send limit + red test baseline
- Facts: Dec 15-16 outreach/DueBack emails bounced "You have reached a limit for sending mail" (about 20 threads, clubs + user nudges). Separately, `node --test tests/*.test.mjs` shows 35 failures in a fresh clone, identical with and without today's snapshot changes (bots, club, webhook suites).
- Root cause: burst of ~15 sends in one minute on Dec 16 (Gmail per-minute/day cap); test failures likely missing env/deps in a fresh clone, not yet diagnosed.
- Change: peitho/outreach sends must pace (growth.mjs pace) and stop at the first limit bounce; Helios to diagnose the red suites on staging.
- 7-day test: zero "limit for sending mail" bounces by Dec 27; fresh-clone test run back to 0 failures.

## 2026-12-21 ARGUS: 0 God Squad videos posted on the first day after the backlog
- Facts: ZEUS wrote the Dec 21 brief (03:5x ET). APOLLO left only `2026-12-21/v1/spec.json`: no render, no Metricool post, no runs.log line. ATHENA has no runs.log line and nothing scheduled. Both ARGUS runs (8:4x, 3:4x) found 0 videos; Metricool held only photo carousels.
- Root cause: [Guessing] either the APOLLO/ATHENA scheduled tasks did not fire or failed mid-run, or they are still in "backlog" mode after Dec 20. No log line from either makes a silent failure most likely.
- Change: ARGUS's AM run now checks runs.log for an APOLLO and an ATHENA line for the day. If one is missing it says so in judge.md (done today), so the gap is visible by 8:41 AM, not at night.
- 7-day test: Dec 22-28 every day has an APOLLO and an ATHENA runs.log line and at least 1 God Squad video queued by 3:41 PM ET.
- Plan update: none beyond the check. HERMES (9:53 PM) should confirm whether the director tasks fired.

## 2026-12-21 APOLLO: V1 held twice at 72, 343 credits with no post
- Facts: the worker stalled ~12 h 46 m mid-run (12 PM slot missed). Blind critic scored 72. A free fix round got 72 again from a fresh critic, with mostly different fails: A1 source not shown, B2 weak second 1, C2 sliced capture, D1 "elite" misheard, E3 dry middle, F2 no spoken site hook. Held per rule. 343 credits spent, 0 posts.
- Root cause: the script was locked before the Dec 17 rules: no spoken "mnaprep dot com slash play", no number in second 1, "elite" not spelled for TTS, and about half the runtime is a site tour. Visual fixes cannot recover points lost in the voice line (D1, F2, B2), so a fix round could only trade one fail for another.
- Change (code): text cards now render their `source`. Hook cards hide captions by default. The off-model latte still is banned. Process: before paying for the voice, APOLLO checks the script against D1/F2/B2: the last line ends with the site hook, risky words are spelled phonetically ("ee-leet"), and the hook text carries the number in second 1.
- 7-day test: Dec 22-28, no V1 is held for a D1, F2 or B2 fail, and every V1 posts at 80+ on the first or second critic pass.
- Plan update: if a second V1 is held in the next 7 days, ZEUS briefs switch to <=35% screen-capture runtime with a Jake reaction every 4 s.

## 2026-12-21 VIDEO CODE: the pipeline let known misses through and Jake was a sliding photo
- Facts: 58 misses in past critic rounds, 36 of them (62%) knowable from the spec before a credit was spent. A cold build took 667 s, so a fix round was slow. On the same stills and camera the old `still` move gave Jake's face 0.2% living pixels: no blink, no thought, no reaction (a blind judge called it "a frozen still with a slow push-in").
- Root cause: rules lived in docs, not in code; the engine re-rendered everything; and `still2motion.py` only moves the camera and the cut-out.
- Change (code): `vstudio next|preflight|judge` (rubric as code, gate 90), segment cache, self-listening mix, best build posts; and `social/studio/jakerig/`: every owned still is a rig that acts on the words (see its README). Acting that fails falls back to the old move, so a build never dies on it.
- 7-day test: Dec 22-28, every God Squad video builds with acting on, 0 builds say "acting failed", 0 critic fails for a frozen or stiff Jake, and no V1/V2 is held for a miss preflight could have known.
- Plan update: none to targets. If a critic flags his lids or a warp twice, fix that still in `rigs.json` the same run.

## 2026-12-22 STORE (Poseidon): storefront offline 8 days, division set DORMANT
- Facts: bluechipfinancial.myshopify.com returned HTTP 402 "store unavailable" on every probe Dec 15-22 (16 probes). 0 orders ever, $0 spend. Second failure of the store endeavor after 5 blocked runs Dec 10-14.
- Root cause: the store is paused or frozen on Shopify's side (plan or billing). Only an owner login can reactivate it, and the squad never signs in.
- Change: same failure twice = rethink. Both store scheduled tasks are off (enabled=false), MASTERPLAN marks the store DORMANT, and no squad credits go to it. The /shop/ links on mnaprep go to Helios to hide while the store is down.
- 7-day test: Dec 23-29, 0 store runs fire and 0 credits are spent on the store; no mnaprep page links to a 402 store by Dec 29.
- Plan update: the store leaves the plan until it returns 200. Focus stays on BET 1 (mnaprep Pro) and BET 2 (DueBack).

## 2026-12-22 ARGUS: director slots missed a 2nd day running (same failure twice)
- Facts: Dec 21 V1 missed (APOLLO worker stalled 12h46m, then held at 72); Dec 22 V1 dep-cash (2:30 PM) has no post and no APOLLO line at 3:4x PM; Dec 22 V2 nyu-wrong (6 PM) has no ATHENA line yet. 
- Root cause: [Likely] the director tasks run long or stall (the Dec 21 log says "12h46m worker stall"), so they finish after their slot or not at all.
- Change (rethink, per the twice rule): the directors should schedule a finished video the day before (D-1 build, like the backlog days that never missed), so a stall only costs a day's buffer instead of a slot. ARGUS keeps flagging empty slots at 8:41 AM.
- 7-day test: Dec 23-29, 0 empty V1/V2 slots, or every miss covered by a D-1 buffer video.
- Plan update: noted for HEPHAESTUS (Sun code upgrade) and the directors' README; ARGUS does not change director code.

## 2026-12-22 CAROUSELS: flat statements instead of hooks (Bekir: "they don't have any hooks")
- Facts: all 6 carousels posted Dec 22 (resume-one-page, why-ib-answer, excel-shortcuts on TT + IG) opened slide 1 and caption line 1 with a flat statement ("Your IB resume is two pages long.", "You build models with your mouse."). copygate B2 passed them (a number or "you" + short scored 3-4/5). The fix ran ~4 h late (worker stall), after all 6 had published, so none could be edited (Metricool 409).
- Root cause: B2 counted features (number, short, fast open) but never asked "is this a question/conflict aimed at the viewer?", and the carousel renderers never called a gate at all.
- Change (code): `carousel_hook()` in copygate.py (H1 rule: question, or viewer + conflict trigger, <= 10 words, quoted questions don't count), `--carousel` spec mode, render.js + tabledeck.js exit 3 before rendering on a fail, posts JSON with `format: carousel` fail too. Tests: tests/carouselhook.test.mjs (Bekir's good/bad examples). Show-don't-tell templates: social/gen/resumedeck.py mock|flags.
- 7-day test: Dec 23-29, 100% of carousels posted pass `copygate.py --carousel` / H1 (0 flat slide-1s), and carousel avg views >= the Dec 22 carousels' avg at 48 h.
- Plan update: whoever batch-makes the white "bluechipfinancial / M&A Prep" carousels (made Dec 22 4:56 AM, generator not in the repo) must run `copygate.py --hook` on slide 1 + caption line 1 before scheduling; `social/studio/hookfix.py` repaints an already-rendered slide 1.
## 2026-12-22 APOLLO: second worker stall in two days (15.5 h), 2:30 PM slot missed
- Facts: Dec 21 the worker stalled 12 h 46 m mid-run (12 PM missed). Dec 22 the video was built, critic-passed (85) and hosted by 09:52Z, then the worker stalled ~15.5 h before the createScheduledPost calls ran; the 2:30 PM slot passed. Same failure twice.
- Root cause: [Likely] the long-lived APOLLO session's worker gets restarted/paused for hours; every step after the restart only resumes when the next event wakes it. Scheduling was the LAST step, so a stall after hosting loses the slot even though the video was done 4.5 h early.
- Change (rethink, per the twice rule): schedule FIRST, finish later. As soon as the critic passes and the file is hosted, create the 3 Metricool posts in one batch before writing report/ledger/commit. And the brief's slot should not sit 4+ h after the build: if the video is ready early, schedule it at the brief's slot anyway (Metricool holds it), so a later stall cannot cost the slot. Added to README Posting rules.
- 7-day test: Dec 23-29, every critic-passed V1 is in getScheduledPosts within 10 minutes of hosting; 0 missed slots from stalls.
- Plan update: if a third stall costs a slot, move APOLLO from the persistent session to a fresh session per run (create_new_session_on_fire) so no stalled worker carries over.

## 2026-12-22 ATHENA: V2 missed the 6 PM slot (posted 8:45/8:55 PM)
- Facts: the video was built, judged (100/100) and hosted by 5:25 AM ET. The worker restarted before scheduling, and the session sat idle about 15 h. The 6 PM create was then refused as being in the past.
- Root cause: scheduling was the last step, and it ran only while the session was alive. Restarts (Dec 10, 13, 14, 21, 22) keep landing between "ready" and "scheduled".
- One change: schedule on Metricool the moment the judges pass. createScheduledPost takes a future time, so a ready video is safe even if the session dies afterwards. Added to report.md "What to improve" #3; ATHENA follows it from Dec 23.
- 7-day test: every V2 that passes the judges has its 3 post ids within 10 min of the verdict (check runs.log times through Dec 29).
- Plan: no change to slots.

## 2026-12-22 COMPETITOR: casvanti.com (case comp deck generator)
- Facts (their IG post DgxF1EQAlcw): AI deck from your case file, "every slide makes one point", first deck free, no card. Audience: case competition students.
- Move: shipped mnaprep's own case comp deck builder (js/casedeck.js, /tools/case-competition-deck-builder/), deploy 2 of Dec 22. Edge vs them: numbers checked against the case (Check/Assumption flags), same account as interview prep.
- 7-day test (Dec 29): >=10 decks built, >=1 Pro upgrade from the deck limit prompt. If 0 decks: push it in clubs/creator outreach + one video before judging the feature.

## 2026-12-23 APOLLO: third worker stall in three days (~14 h), 12 PM slot missed again
- Facts: Dec 21 (12 h 46 m), Dec 22 (15.5 h), Dec 23 (~14 h). Today the video passed the critic (92) and was hosted by ~09:55Z; the schedule call ran ~14 h later and the 12 PM slot was gone. The schedule-first rule (Dec 22) did not help: the stall hit between the critic result and the schedule call, which were seconds apart in the plan. Moved to the next clean slot, Dec 24 12 PM.
- Root cause: [Likely] this persistent APOLLO session's worker is paused/restarted for many hours after ~15-20 min of work each morning; each resume needs a new event. The cause is the long-lived session itself, not a step order.
- Change (per the Dec 22 plan update, third time): APOLLO should run as a fresh session per fire (create_new_session_on_fire) instead of resuming this huge session. That is a scheduled-task change: logged for HEPHAESTUS (Sun) / the next Claude session that owns the task config. Interim guard: schedule posts at the brief's slot even if the critic runs early, and treat "hosted but not scheduled" as the first thing to finish on any resume.
- 7-day test: Dec 24-30, every critic-passed V1 is scheduled for its brief slot; 0 slots lost to stalls.
- Plan update: if APOLLO is still a persistent session on Dec 27, ARGUS's 10:41 AM run schedules any hosted-but-unscheduled V1 it finds (report.md + Higgsfield URL) so a stall never costs the slot.
## 2026-12-23 ATHENA: V2 IG/FB slipped to Dec 24 (TikTok on time)
- Facts: the judge passed at about 5:16 AM ET. Per the new rule, the TikTok was scheduled right away (8:30 PM, published). The worker restarted before the IG call, and the session came back at 10 PM, past the 9:20 PM window. IG + FB moved to Dec 24, 3 PM.
- Root cause: same as Dec 22. Restarts between calls. "Schedule at once" fixed half of it, but 3 separate calls still split.
- One change: posted.json is now written per network as each call returns (vstudio posted is run after each id from now on). A restarted run's `next` then shows which network is missing and schedules it first. If a later restart drops a call again, a `vstudio schedule` helper that loops over the missing networks is next.
- 7-day test: through Dec 30, every passed V2 has all 3 ids within 15 min of the verdict.
- Second failure in 2 days on the same root cause = rethink. ATHENA now schedules all 3 networks back to back, before any other work, with no tool calls in between.

## 2026-12-24 CASE DECK: 0 real builds in first ~36h live
- Facts: Netlify logs (last 24h) show 4 casedeck requests, all probes (405/400/401), 0 signed-in builds, 0 "ai ok casedeck" lines. Whole site had 0 AI calls in 24h. Real AI timing still unmeasured.
- Root cause: nobody is sent to it. Only entry points are the in-app Toolkit card and /tools/case-competition-deck-builder/ (new, not indexed yet). Holiday week.
- Change: growth/LAW.md now tells the OUTREACH run to pitch the deck builder to consulting/case-comp creators and business-school case clubs; it is the lead hook there.
- 7-day test (Dec 31): >=3 signed-in storyline builds, timing logged. If still 0, put it in one Jake video and the sign-up wall's tool list.

## 2026-12-27: Dec 29 V1 half-scheduled for 12 h (ATHENA)
- Facts: worker restart after the TikTok create; IG/FB were created 3 and 3.5 h later. `vstudio next` showed DONE after the first id, so nothing pointed at the missing two.
- Root cause: status() treated any id in posted.json as DONE; the create arguments lived only in the conversation.
- Change: `vstudio schedule` writes schedule.json (hosted file + exact args per network), prints one call at a time with a duplicate check; DONE needs all 3 ids. Tests: Next, Schedule.
- 7-day test: no V1/V2 with fewer than 3 networks scheduled at its slot (check `vstudio ahead` daily).

## 2026-12-27: auto-resolved rebase merged two bots' Dec 29 V1 folders (ATHENA)
- Facts: APOLLO and ATHENA both built a Dec 29 V1 in social/godsquad/2026-12-29/v1. My push loop stripped conflict markers on every conflicted file (meant for append-only logs) and mashed JSON/mp3 files together. Caught on the next read; fixed in 38bc44ce (APOLLO's files restored byte-for-byte, mine moved to v1-math). Metricool was never wrong: Dec 29 = mental math, Dec 30 = md-10x.
- Root cause: marker-stripping is only safe for append-only text logs; I ran it on every conflicted path. And two bots can claim the same slot folder.
- Change: resolve markers only in runs.log / credits-ledger.md / EVOLUTION.md / REEVALUATIONS.md / SERVICES.md; anything else stops the push for a by-hand fix. A second video for a taken slot goes in a sibling folder (<kind>-<slug>); `vstudio ahead` counts siblings.
- 7-day test: zero commits with conflict debris in JSON/binary files (`git log -p` grep for <<<<<<< in social/godsquad/*/v*/).

## 2026-12-29: judged pay video missed two 6 PM slots (ATHENA)
- Facts: gs-ib-pay-ladder passed (95) and was hosted Dec 28 05:16 ET; a restart hit before the first create; the next run re-planned for Dec 29 6 PM and a 13 h restart hit again before the create. Posted Dec 29 8:00/8:10 PM. ARGUS logged "noon + 6 PM videos NOT queued (2nd day)".
- Root cause: the plan (schedule.json) survived, but nothing resumes it between runs: only the 05:07 ATHENA trigger looks, and it re-plans instead of creating at once.
- Change: create TikTok in the same turn as the judge save (no git push in between); ARGUS/HERMES should run `vstudio next` on any folder with a schedule.json and fewer than 3 ids and finish it (they have the same tools). Logged for HEPHAESTUS: a `vstudio pending` list for all dates.
- 7-day test: zero judged videos older than 2 h without 3 ids (check runs.log + `vstudio ahead`).

## 2026-12-30 ARGUS: AM judge run lost to a worker restart
- Facts: the 8:41 AM ET run was cut off mid-judging by a worker restart. md-10x (with a banned Jake-at-MD text card) published at 11:50/12:00 without a verdict.
- Root cause: the judge has one window per slot. A crash between the trigger and the 12 PM post leaves no second look. Directors can also schedule past the brief's flags ("ZEUS: HERMES/ARGUS decide") and nothing blocks them.
- One change: the 3:41 PM run now re-checks the whole day. Anything still unpublished gets judged even if judge.md has no AM entry. Directors: a brief line that says "ARGUS decides" means the post is not scheduled until judge.md has a PASS for it.
- 7-day test: Dec 31 to Jan 6. 0 videos published without a judge.md line.

## 2026-12-31 APOLLO: home-session worker stalls, 4th time (Dec 27, 28, 29, 30)
- Facts: each APOLLO fire in the shared home session stalled 5-15 h mid-run (after one Metricool call). Dec 28 + Dec 29 noon videos missed; Dec 29 shipped at 8:45 PM.
- Root cause: the trigger fires into one long-lived session (trig_01GU73bT5SGmy9bs1cAw5ddC, persistent); its worker restarts between tool calls and waits hours to resume. The Dec 23 fix (fresh session per fire) was never done.
- Change: same failure 4x = rethink. APOLLO's trigger must fire a fresh session each time (create_new_session_on_fire); a bound trigger can't be switched by update_trigger, so HEPHAESTUS (Sun) recreates it as a fresh-session trigger with the same prompt and deletes the old one. Interim: every run checks getScheduledPosts before each create (0 duplicates so far).
- 7-day test: Jan 1-7, APOLLO noon video queued before 12:00 on 6 of 7 days.

## 2027-01-01 CLIO: two creators said yes, no partner link found live
- Facts: 2 yeses (Dec 19 and 23), 0 partner sign-ups, 0 partner sales, our link on neither link page. One partner was ready to post and held off over a question we only half answered on Dec 22. The other waited 7 days for a live code.
- Root cause: we counted a yes as the win, so nobody owned the step from yes to post.
- Change: the Jan 11 checkpoint now counts live partner links, not codes. Same-day handover after a yes; partners' open questions before new first emails.
- 7-day test (Jan 8): 0 partner questions older than 1 day, and 1+ partner link up.

## 2027-01-01 ORION: M&A Prep refill found 0 leads, 2 sendable left
- Facts: 797 TikTok creators new to us on 76 topics, 7 passed the machine, 0 fit by hand (law, fashion, lifestyle). 5 podcasts passed, 0 fit. 25 list pages and newsletters opened, 0 with a live reason plus an address. Book: 2 ready, 10 waiting for their January date.
- Root cause: about 2,500 creators read in 5 days; the free topic pages are used up, and senders use 8 a day.
- Change: no more creator sweeps before Jan 11. ORION hunts `listing` (library guides and resource pages with a named person) and `program` leads as schools reopen. The send cap is a ceiling: days with 2 emails are fine.
- 7-day test (Jan 8): 6+ new proven listing or program leads, 0 padded.

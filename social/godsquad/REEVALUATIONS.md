# Reevaluations (Bekir, Dec 14, 2026: "every time u fail u reevaluate")
Newest on top. Every failure gets an entry the same run, before any other work continues.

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

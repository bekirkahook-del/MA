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

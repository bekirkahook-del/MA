# Growth division log (newest on top)

Every run adds one dated entry here: scoreboard, actions (old -> new), emails, blockers. Numbers only from tool results.

## BLOCKERS (things that need a login or account the bots can't make; work around them)
- None yet.

---

## 2026-12-09 (Wed) PROMETHEUS run #0: division founded, baseline
**Scoreboard** (Supabase, project nbakxpnhcfzdosbzbupd, mailinator excluded)
- Accounts total: 36 (since Nov 3). Last 7 d: 6. Prev 7 d: 5. Last 30 d: 34.
- Visits last 7 d: 419 docs, 7 with a sign-up.
- Pace: 1M by 2027-12-31 at 6/wk flat = ~166,661 weeks. Needs ~20.9%/wk growth for 55 weeks. 1,000 by 2027-03-01 needs ~48.9%/wk. 10,000 by 2027-08-31 needs ~16.4%/wk.

**14-day visits by source** (visits -> sign-ups)
| src | visits | sign-ups |
|---|---|---|
| (none) | 452 | 7 |
| ig | 219 | 5 |
| fb | 77 | 0 |
| chatgpt.com | 8 | 1 |
| facebook | 2 | 0 |
| perplexity | 1 | 0 |
| email | 1 | 0 |
| connect | 1 | 0 |

**14-day devices**: Phone in-app (iab true) 299 -> 5 sign-ups; Phone iab unknown 230 -> 2; Computer 132 -> 3; Computer unknown 68 -> 2; Phone normal browser 32 -> 1.

**14-day funnel**: gate_shown 179, gate_auto_guest 170, gate_leave 137 (77%), gate_matched_head 122, guide_gate_shown 90, guide_bar_shown 57, p_any_shown 46, p_lb_shown 33, p_school_shown 33, js_error 29, auth_open 25, lesson_open 16, gate_plan_saved 14, level_clear 13, signup 13, auth_submit 12, gate_signup_open 12.

**Errors (14 d)**: mostly host-app noise (navigation_performance_logger_android 17, "Script error" 4, "Object Not Found Matching Id" 4, webkit.messageHandlers 1). Ours: `js/app.js` lines 3630/3632/3653 "Cannot read properties of undefined (reading 'length')" (1 each), `js/smartfill.js:176` invalid regex group (old Safari) 1.

**Built today**
- `growth.mjs` (caps, gate, target queue, bumps, pace) + `tests/growth.test.mjs` (12 pass).
- `LAW.md`, agents `gs-prometheus/helios/nike/demeter/artemis/peitho`.
- State: `state/sent.json`, `state/targets.json`, `state/suppressed.json` (all empty).

**Email**: 0 sent (window closed at founding, 6:12 PM ET). Old outreach on file: 15 club emails Nov 18, 8 career-center emails Nov 16 (`tools/bots/state/outreach-log.json`); those orgs count as already contacted.

**Watch-outs**
- Other bots also send from the same Gmail (Store Fix Bot, DueBack). PEITHO's 9/day cap is its own; keep emails personal and low-volume so the inbox's reputation holds.
- `cmp=120256201273930558` on ig/fb visits looks like a Meta ad campaign id: that traffic is paid, not organic. Count it separately.

**Next**
- Site run (1:17 AM ET): HELIOS takes the wall leak (77%).
- Outreach run (Thu 12:03 PM ET): ARTEMIS builds the first target list, PEITHO sends first gated batch.

# M&A Prep

**[mnaprep.com](https://mnaprep.com)** is free, game-style interview training for investment banking, private equity, hedge fund, restructuring and consulting careers. It has 5-minute levels, 1,000+ interview questions, live M&A deals and internship deadlines.

- [Free interview guides](https://mnaprep.com/guides/): DCF, LBO, accounting, behavioral and more
- [How to get into investment banking from your school](https://mnaprep.com/guides/#schools)
- [Superday readiness test](https://mnaprep.com/tools/superday-readiness-test/)
- [50 IB interview questions (free PDF)](https://mnaprep.com/cheat-sheet/)
- [All links and socials](https://mnaprep.com/links/)


## Code map (how the parts connect)

| Part | Files | Talks to |
|---|---|---|
| App shell | `index.html`, `js/app.js` (globals `S`, `isPro()`, `questEvt()`) | every `js/*.js` module, `js/backend.js` |
| Login + data sync | `js/auth.js`, `js/backend.js` | Supabase table `docs` (`supabase/schema.sql`) |
| Pro, billing | `js/rewards.js`, `js/pro-plus.js` | `netlify/functions/checkout.mjs`, `stripe-webhook.mjs`, `pro-sync.mjs`, `portal.mjs` |
| Tiers + AI limits | `netlify/functions/_lib/common.mjs` (`tierOf()`, `AI_LIMITS`, `rebuildProList()`, `isOwner()`) | `ai.mjs`, `trial.mjs`, `grant.mjs`, `reward.mjs` |
| Track desks (Pro only): one per career path | `js/casedeck.js` (screens, editor, judge; loads the next three when opened), `js/deckmath.js` (all the math, shared with the server), `js/deckdraw.js` (slide and document layout), `js/deckout.js` (PowerPoint, Word, Excel, PDF) | `netlify/functions/casedeck.mjs` (prompts, Pro check) → `runAI()` in `ai.mjs` |
| Sign-up wall + nudges | `js/gate.js`, `js/grow.js`, `js/firstrun.js` | `netlify/functions/welcome.mjs`, `nurture-mail.mjs`, `hit.mjs` |
| Questions + lessons | `js/easyq*.js`, `js/hardq*.js`, `js/lessons*.js`, `js/lv-*.js`, `js/reps*.js` | `js/app.js` level engine |
| How Learn teaches (warm-ups, first guess, sure or guessing, fix misses, say it out loud) + the research behind it | `js/teach.js` | hooks in `quiz` (`js/app.js`) and `flow` (`js/lessons.js`) |
| Lesson videos | `video/`, `data/lesson-videos.json` (all but Investment Banking, Private Equity and Public Markets are made by `tools/lesson-video/`) | `js/vlesson.js` |
| Look of each track (colors, art, node shapes) | `js/trackstyle.js` | `showTrack` / `lvChrome` in `js/app.js` |
| Market + deals | `js/companies.js`, `js/marketplus.js`, `js/montecarlo.js`, `js/dealsdb.js`, `js/wire.js` | `netlify/functions/ticker.mjs`, `history.mjs`, `logo.mjs`, `data/wire.json` |
| Clubs + invites | `js/clubinv.js`, `js/clubmod.js`, `js/clubreward.js`, `js/invite.js`, `js/sharecard.js` | `netlify/functions/club.mjs`, `club-admin.mjs`, `club-reward.mjs`, `refer.mjs` |
| Email | `netlify/functions/weekly-email.mjs`, `engage-mail.mjs`, `review-email.mjs`, `unsubscribe.mjs` | `_lib/` mail helpers |
| Owner stats | `js/admin.js` (`#stats`) + `js/statspro.js` (alerts, pace, Core Web Vitals, retention, source quality) | `netlify/functions/stats.mjs`, `owner-accounts.mjs` |
| Search | `js/search.js`, `js/guideidx.js` | built by `tools/guideidx.py` |
| Guides (SEO) | `guides/`, `guides/_src/*.py` | `tools/toc.py`, `tools/seo_boost.py`, `tools/llms_build.py`, `tools/calcs_inject.py` + `js/calc.js` |
| Internship + search fund guides | `guides/_src/career_build.py` (runs `searchfunds.py`, `int_front.py`, `int_corp.py`, `int_age.py`, `int_offer.py`, `firms_banks.py`, `firms_buyside.py`, `firms_consulting.py`), helpers `guides/_src/careerkit.py`, links from older guides `guides/_src/career_links.py` | live openings tables `js/openings.js` read `data/wire.json` |
| School pay data | `guides/_src/scorecard.json`, `guides/_src/scorecard_schools.txt` | `tools/scorecard_extract.py` -> `tools/school_pay.py` (210 school pages, `/guides/finance-major-salary-by-school/`), test `tests/schoolpay.test.mjs` |
| School hiring, nearby banks, class size | `guides/_src/outcomes.json`, `guides/_src/bankoffices.json`, `guides/_src/degrees.json` | `tools/school_deep_data.py` -> `tools/school_deep.py` (210 `*-investment-banking` pages), test `tests/schooldeep.test.mjs` |
| Excel templates | `tools/templates_build.py`, `tools/excel_hub_build.py` | `templates/*.xlsx` |
| Bots (checks) | `tools/bots/run.mjs`, `tools/bots/ops.mjs` (`outreachWindow()`, `deployCap()`) | `tools/bots/*.mjs`, state in `tools/bots/state/` |
| Gap finder | `tools/gaps/run.mjs` | `tools/bots/state/gaps/GAPS.md` |
| Trend radar PYTHIA (S-curve peak call, 10 sources + vidIQ, 2-hourly) | `social/godsquad/trends/radar.mjs` | `social/godsquad/trends/RADAR.md` |
| God Squad (agents) | `social/godsquad/README.md`, `growth/growth.mjs`, `store/plutus.mjs` | `tests/godsquad.test.mjs`, `tests/growth.test.mjs` |
| Video maker (spec -> finished short) | `social/studio/vstudio/` (`engine.py`, `pipeline.py` = `next` step machine, `preflight.py`, `layout.py`, `acting.py` = director) | `social/studio/jakerig/`, `social/godsquad/<date>/v1/spec.json`, `social/studio/vstudio/test_vstudio.py` |
| Map of every video and photo-post tool | `social/VIDEO-SERVICES.md` | `social/godsquad/VIRAL.md` decides what to post |
| All video code in one file (Bekir, Dec 21) | `social/studio/videom8.py` (packed copy of `vstudio/`, `jakerig/` and the single tools; `pack` after every edit, `unpack`, `check`) | `tests/vstudio.test.mjs` |
| Motion engine (still + words -> real action, 0 credits) | `social/studio/motion/` (`wan.py` = generate, `sampler.py`, `pixels.py` decoder, `echo.py` likeness, `color.py` light hold), chosen by `social/studio/director.py`, judged by `shotscore.py` | `motion/test_motion.py`, `test_director.py`, `test_shotscore.py` |
| Living Jake (animation of every still) | `social/studio/jakerig/` (`act.py` acting, `rig.py` drawing, `bake.py` + `neural.py` once per still, `check.py` every frame) | `vstudio/engine.py`, `social/vid/lib/jake/rigs/` + `rigs.json`, `social/studio/jakerig/test_rig.py` |
| Deploy | `tools/deploy.sh`, `tools/queue.sh`, `netlify.toml` | `staging` branch -> `main` |
| Tests | `tests/*.test.mjs` (`tests/helpers.mjs`) | the modules above |

## Sibling repo

`bekirkahook-del/dueback-app` (DueBack, win-back texts for repeat-visit shops) is a separate product by the same owner. No code calls cross between the two. What they share:

- God Squad agent pattern: here `social/godsquad/`, there `GODSQUAD.md` + `.claude/agents/`.
- Outreach rules: Mon-Fri 9am-4pm ET, gate before send. Here `tools/bots/ops.mjs` + `social/godsquad/growth/growth.mjs`; there `tools/godsquad/gate.ts`.
- Lead rules (who may be emailed at all): `social/godsquad/leads/score.mjs` (`scoreLead`, `laneStats`, `checkBook`; tests `tests/leads.test.mjs`), used by the gates in `growth/growth.mjs` and `webassociates/gate.mjs`. dueback-app carries the same rules in `tools/godsquad/leads.ts`: change both or neither. Agents: `gs-orion` (leads), `gs-clio` (market research).
- Never-email list: here `tools/bots/state/outreach-suppressed.json` + the `mailoff` list; there `tools/godsquad/data/suppressed.txt`.

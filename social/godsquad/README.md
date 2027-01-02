# THE GOD SQUAD: M&A Prep's video production team (Bekir, Dec 9, 2026)

> # READ `social/godsquad/VIRAL.md` FIRST (Bekir, Dec 27, 2026). It BEATS every format, mix, slot and post-count line below.
> V1 (noon) = school RANKED video from `social/rankings/jan/`. V2 (6 PM) = pay / career / money ranking. LIST photo posts at 4:55 and 7:05 PM. No Jake stories, no quizzes. Every "Jake story", "Jake lives the pain" or "direct ad" line below is history.

**CAROUSEL HOOK GATE (Bekir, Dec 22, 2026; not for LIST photo posts, they have their own gate `copygate.py --list`):** every carousel's slide 1 + caption line 1 must pass `copygate.py --carousel` (question/conflict/curiosity aimed at the viewer, <= 10 words, no flat statements); render.js/tabledeck.js refuse to render otherwise. Show-don't-tell templates: `social/gen/resumedeck.py mock|flags`.

## THE LINE (Dec 21, 2026: "make our video production algorithm perfect"; BEATS every older build, critic and fix-round line here and in the task prompts)
One command knows what every video needs next. It reads only the video's folder, so a restarted or stalled bot picks up exactly where the last one stopped:
```
python3 social/studio/vstudio next social/godsquad/<date>/<v1|v2>      # do the one step it prints, run it again, until DONE
```
Setup first: `bash social/studio/vstudio/setup.sh` (1 min). `talk/setup.sh` only if the spec has a `talk` shot.

| Stage | Who | What | Gate |
|---|---|---|---|
| Format | ZEUS | The ORDERS block in VIRAL.md (`vstudio pick v1` is retired: it only knows the old Jake formats). `pick v2` still ranks the RANKED styles. A core EARLY trend or a news peg may beat it, say why in brief.md | - |
| Spec | ZEUS | script + spec.json. Stills from ONE set: `vstudio stills dorm-night`. Then `vstudio preflight <spec> --fix` and fix every FAIL | preflight 90+ **before the brief is pushed** |
| Voice | director | one Liam take, only after preflight passes. Commit vo.mp3 + words.json at once | - |
| Build | director | `vstudio build`: refuses under 90, moves cards off faces and out of the app UI, listens to the mix and clears words the music hides | QA all pass |
| Judge | fresh subagent | `vstudio brief <folder>` prints its whole prompt. Save the JSON with `vstudio judge <folder> '<json>'` | see verdict |
| Verdict | code | under 68 or 90+: one judge is enough. 68-89: a second blind judge, then the average. A truth item (A1-A5) either judge flags always costs its points | average 80+ posts |
| Fix | director | one round, only the listed items | best build posts, not the last one |
| Post | director | **Schedule the moment the judges pass** (Bekir, Dec 22), before the report or anything else: host, createScheduledPost for the slot time, then `vstudio posted <folder> tiktok=<id> instagram=<id> facebook=<id>` | DONE |

- **Commit and push after every stage** (spec, voice, judge JSON, posted.json). What isn't pushed is lost when the container restarts.
- **Schedule as soon as the judges pass (Bekir, Dec 22):** a passed video goes onto Metricool in the same minute, at its slot time, even when the slot is 12 h away. Never wait for the slot. Restarts between "ready" and "scheduled" lost the Dec 22 6 PM slot.
- **Restart-proof posting (Dec 27):** after hosting, run `python3 social/studio/vstudio schedule <folder> --media <url>`. It writes `schedule.json` once (the file + every network's exact createScheduledPost args) and prints ONE call at a time, with a getScheduledPosts duplicate check first. Record each id with `vstudio posted` right after its create. After a restart, `vstudio next` (or `vstudio schedule <folder>`) prints exactly what is still missing. A video is DONE only when all its networks have an id.
- **Restarts auto-finish (Bekir, Dec 29: "make restarts auto-finish half-scheduled posts"):** `python3 social/studio/vstudio pending` lists every judged or half-scheduled video from the last 3 days that still lacks a network, with the exact next step (missed time = `vstudio schedule <folder> --date D --at HH:MM` re-plans only the missing networks). It runs (1) as a SessionStart hook in `.claude/settings.json`, so every session that starts or resumes in this repo sees unfinished posts first, and (2) as the scheduled task "God Squad: FINISHER" at :25 past every hour 8 AM-9 PM ET in the ATHENA session (it has Metricool + Higgsfield), which finishes them and stops at once when nothing is pending. Any bot that sees a pending line finishes it before its own job.
- **Missed the slot?** `next` says so. Use the next free minute up to 9:20 PM ET, else tomorrow's. A good video is never thrown away for being late.
- **A run that restarted half way** (11-14 hour stalls on Dec 10, 13, 14, 21) starts again with `next`, not from step 1: no second voice take, no rebuild of cached shots. Check getScheduledPosts before scheduling so nothing posts twice.
- **New still?** `vstudio faces <still>`, add its row to `vid/lib/jake/faces.json` `_faces`, cut it out with `still2motion.py --mattes <still>`, then `bash social/studio/jakerig/add.sh <still>` so he can act. Look at the sheet, commit all of it (`rigs/` too).
- **Jake acts by himself now** (Dec 22, `social/studio/jakerig/README.md`): every `still` shot reacts on the stressed word and looks at the card. Set `"act": "<mood>"` when the line needs another mood than the still's own; `"act": false` only for a frozen gag. Voice over his face = narrator, he does not talk.
- **HERMES:** tag each new gs- video in `formats.json` the first night it has numbers (`vstudio pick v1` lists the untagged ones). That is the whole learning loop.
- **ARGUS:** judge with `vstudio brief` too. Hold a queued video only when your score AND the director's average it under 80, or you find a wrong number.

## EVERY VIDEO SENDS PEOPLE TO mnaprep.com/play (Bekir, Dec 17, 2026: "do both"; BEATS older CTA lines, keeps Comment PREP)
Why: videos pull ~1,000+ TikTok views a day but almost no trackable site visits, while the bio link converts ~25% of its visitors (Supabase, last 30 d). mnaprep.com/play opens the normal first visit since Jan 1, 2027 (sign-up wall, one tap to skip as guest, home, then a pop-up to Learn; never say it opens Level 1 by itself) and tags the visit `utm_source=video&utm_campaign=play`.
- **Spoken line:** the last spoken line of every video (Jake or narrator) ends with the site hook, short and natural, e.g. "Try Level 1 free, five minutes: mnaprep dot com slash play." Count it in the script length; no extra voice take.
- **End card:** `mnaprep.com/play` big, with "Level 1 · 5 min · free to start" under it. Keep `Comment "PREP" for the course` above it. No QR on TikTok.
- **Caption:** the site line becomes "Play Level 1 free: mnaprep.com/play (link in bio)" instead of the old utm link line. IG/FB firstCommentText = `mnaprep.com/play`.
- **Profile bios** (TikTok, IG, FB): link = `mnaprep.com/play` when the bio is next edited (bios can't be changed through Metricool).
- Truth rules unchanged: "free to start", never "free" alone. HERMES: report `utm_campaign=play` visits and sign-ups nightly in LESSONS.md.

> **Dec 17, 2026 (ZEUS, step 0 of every run):** read `social/godsquad/trends/RADAR.md` first (PYTHIA writes it at 3:17 AM, samples every 2 h; if it is over 6 h old, run `node social/godsquad/trends/radar.mjs`). A core EARLY (or LAST CALL, if it posts before the called peak) pick that fits a proven format gets one of the 2 videos; say which in brief.md and add "trend used: <topic>" (or "none") to your runs.log line. Section "Trend radar" below.

> **LIVING JAKE (Bekir, Dec 22): use the new video code on every video.** `social/studio/jakerig/` (packed in `social/studio/videom8.py`) makes every owned Jake still act: blinks, brows, eyes, head, hands, fingers, reactions on the stressed word, 0 credits. Build with vstudio/videom8 (`python3 social/studio/videom8.py build <spec>`); a Jake `still` shot acts by itself, steer with `"act"` (see jakerig/README.md). Prefer rigged Jake stills (social/vid/lib/jake/rigs.json) over LTX takes for Jake close-ups. New still: `bash social/studio/jakerig/add.sh`.

> **Dec 16, 2026:** conference RANKED videos (one conference/list per video) belong to the every-3-days job in social/rankings/SERIES.md. ZEUS/ATHENA: read SERIES.md first and never make a topic listed there as Done or In progress; when you do post a ranking video, add it to SERIES.md Done with post ids so the two never duplicate (Dec 15-16 both built the Ivy League).
> **Bekir, Dec 14, 2026 (beats everything below):** every video opens on Jake's face (frame 1, big and clear; vstudio first-shot `zoom: [1.8, 1.0, <face_y>, 1.3]`), and every video asks viewers to comment: end card `Comment "PREP" for the course` + mnaprep.com, caption line "Comment PREP for the IB interview course details (free to start).", IG/FB firstCommentText answers it with the utm link. No emoji on video cards.

Bekir: "we go all in on pixar style and make the best production team of bots that has ever been assembled call them the god squad."
**Bekir, Dec 9: "u will never talk to me about these agents u will do it all by urself."** Bots never message, notify or ask Bekir. Problems get fixed by the squad and logged here, nothing goes to him.
Six scheduled bots. They make the 2 daily videos (12 PM + 6 PM ET) in the **Pixar-style 3D look only**. PS2 is dead (see top of `social/DAILY.md`).

> **Dec 27, 2026 only:** V1 is already made and scheduled (Recruiting timeline ad, `2026-12-27/v1`, posted.json, 12:00 PM TT / 12:10 PM IG + FB). ZEUS: write V2 only and append it under "## V2: ZEUS writes below this line." in `2026-12-27/brief.md`; do not touch `v1/`. APOLLO: `vstudio next` says DONE. Delete this line on Dec 28.

## (OLD, replaced Dec 27 by VIRAL.md) VIDEO MIX (Bekir, Dec 9 evening: "college rankings vids and vids about mnaprep services ... make them direct advertisements"; BEATS every other line in this file and in the task prompts)
- **Video 1 = DIRECT AD for one M&A Prep service, starring Pixar Jake** (12 PM). Wherever a task prompt says "Jake Pixar story", it means this ad.
  - 0-1 s: a real student pain in their words ("I bombed my first technical", "I don't know where to start with IB"). Middle: Jake lives the pain (funny, Pixar look), then opens M&A Prep and the **exact feature that fixes it, shown as a real capture of mnaprep.com** (Playwright screenshot or screen recording, 0 credits; if the sign-up wall blocks, capture public tool and guide pages). Last 3 s: hard CTA card "mnaprep.com - free to start - link in bio".
  - One service per ad, rotate, never the same service 2 days running. Only services listed in `social/godsquad/SERVICES.md` may appear. ZEUS builds that file on its first run from the live site + repo (`index.html`, `js/`, `tools/`, `guides/`, `templates/`), one line per feature with its URL as evidence, and refreshes it weekly.
  - Truth rules (FTC + Bekir's no-invention rule): problem framing yes ("stuck on DCFs?"), cure promises no. Never promise jobs, offers, interviews, grades or results. Never invent testimonials, user counts, ratings, before/after stories. Say "free to start" (Pro exists), never "free" or "no paywall".
  - TikTok: `commercialContentOwnBrand` true plus `isAigc` true. Caption names M&A Prep plainly.
- **Video 2 = COLLEGE RANKINGS** (6 PM): target/feeder school lists for IB, PE, consulting, conference RANKED (Big Ten, Big East, SEC...). Every number sourced (school career reports, US News, published firm data) with URLs in brief.md; one on-screen line saying how we ranked; school names in our own typed graphics, never AI-drawn logos. End card points to mnaprep.com school pages (`/<school>-investment-banking/`).
- Rankings is our best format (6,845 TikTok views). If a rankings video beats 5,000 views, the next day's ad can be a ranking + ad hybrid ("Ranked #3? Here's how their students prep") as long as the truth rules hold.

## GOAL: 1,000,000 views by Dec 23, 2026 (Bekir, Dec 9)
- Count = all views on TikTok + Instagram + Facebook posts published Dec 9-23. Pace needed: ~71,500 views a day. Best post so far: 6,845 (TikTok, US News school list), so this needs a 10x jump. Every bot works for it.
- ZEUS: only build formats with proven numbers (SCOREBOARD/LESSONS, DAILY.md top-6). Any post that beats 5,000 views gets a sequel or part 2 within 24 h. Lean video 2 into school RANKED lists (our best format). Hook must stop the scroll in 1 s.
- Directors: first frame = the hook visual, not a title card. Loop-friendly ending (last line sets up the first). Comment bait question in every caption.
- HERMES: track the running total vs pace in LESSONS.md top line every night; if behind pace 3 days running, change the format mix, not the quality bar.
- Never buy views, never fake engagement, never follow/unfollow tricks, never repost other creators' clips.

## Roster (all times America/New_York)
| Bot | When | Job | Writes |
|---|---|---|---|
| **PYTHIA** (trend scout) | daily 3:17 AM | Free trend sources + up to 5 web searches (no vidIQ) -> rising topics and list formats that work outside, scored by speed not size | `trends/RADAR.md`, `trends/<date>.json` |
| **ZEUS** (showrunner) | daily 3:47 AM | Numbers + trends -> picks the 2 stories, 10 hooks + 10 jokes each, scripts, sourced facts, shot lists, budget | `<date>/brief.md`, `<date>/v1/spec.json`, `<date>/v2/spec.json` |
| **APOLLO** (director, video 1) | daily 4:37 AM | First the 2 LIST photo posts a day (keeps 3 days queued, see VIRAL.md), then the school RANKED video from `social/rankings/jan/` (voice already recorded): stills, talking shots, vstudio build, QA, blind critic, schedules ~12 PM | `<date>/v1/report.md` |
| **ATHENA** (director, video 2) | daily 5:07 AM | Pay / career / money ranking: same pipeline, graphics-heavy, schedules ~6 PM | `<date>/v2/report.md` |
| **ARGUS** (judge) | daily 10:41 AM | Blind second review of both queued videos from Metricool. Under 80 = hold (draft) | `<date>/judge.md` |
| **HERMES** (analyst) | daily 9:53 PM | Every post, every format: `viral.py` scoreboard, tomorrow's ORDERS in VIRAL.md, credits left | `SCOREBOARD.md`, `LESSONS.md` |
| **HEPHAESTUS** (engineer) | Sun 1:23 PM | One real code upgrade to vstudio per week from the week's QA misses | `social/studio/EVOLUTION.md` row |

Handoff folder: `social/godsquad/<YYYY-MM-DD>/`. Every bot pulls first (`git pull --rebase`), commits only its own files, pushes to `main` (social/ never triggers a Netlify build).
If a bot finds its input missing (ZEUS failed), it does the missing step itself (APOLLO/ATHENA write their own brief from section "Story rules").

## Read before working (in this order, only the parts you need)
1. Top of `social/DAILY.md`: "PS2 SKITS DROPPED" and "2 VIDEOS A DAY, 5X QUALITY" (the bar).
2. `social/studio/VIDEO-PLAYBOOK.md` (Bekir's video rules, pipeline, failures list).
3. `social/studio/CREDITS.md` + this file's Budget section.
4. `social/godsquad/LESSONS.md` (newest first) and `social/winners.md` banner.
5. `social/studio/vstudio/README.md` + example spec `social/vid/2026-12-07/bigeast/liam/spec.json`.

## Trend radar (Bekir, Dec 17, 2026: "a trend bot that knows a trend before it peaks, scan all of social media")
- `social/godsquad/trends/RADAR.md` calls each finance topic's spot on its S-curve: **EARLY** (growth speeding up: ride now), **LAST CALL** (growing but slowing, peak close: today or never), **PEAK/FADING** (too late). Full docs: `social/godsquad/trends/README.md`.
- 10 free sources (Google Trends/News/autocomplete, Wikipedia, Mastodon, Bluesky, StockTwits, Yahoo, Hacker News, ~75 YouTube finance channels) sampled every 2 h by a GitHub Action, plus vidIQ (TikTok, IG, X) at 3:17 AM (vidIQ calls dropped Dec 27, Bekir never wants vidIQ).
- **ZEUS:** use a core EARLY pick first, a LAST CALL pick only if the video posts within its "peak in ~X h". The radar says what's hot, never what's true: every number still needs its own source URL.

## Story rules (ZEUS writes, directors check)
- **VOICE (Bekir, Dec 25: "appeal to people my age, humor and relatability up a notch"):** every brief and script follows `social/godsquad/VOICE.md` (college-student voice, laugh by 3 s, deadpan, real college-life details, comment bait people answer; hook stays a question/POV, never a joke setup). ARGUS scores its checklist as part of the 80 bar.
- **Video 1 = school RANKED**, next unused script in `social/rankings/jan/`. Jake opens and presents it. No story about his job.
- **Video 2 = pay, career or money ranking** (comp by level, biggest firms, deals); a market story only when it is news that day. Our own graphics carry the numbers; 1-2 Pixar stills for the host or reactions.
- 25-40 s. 10 hooks per video; `python3 social/studio/copygate.py` must give the hook 5/5. Title scores >= 70 on `python3 social/studio/radar.py score "<title>"`.
- Every number has a source URL in brief.md. No source = cut it. Never invent quotes, stats, users, results or testimonials. Never promise a job. Say "free to start", never "free" or "no paywall".
- No real public figures, no real bank or school logos drawn by AI, no other brands' characters.
- Never repeat a hook or topic already in `social/posted.md` or the last 14 days of `social/godsquad/*/brief.md`.

## Production rules (APOLLO + ATHENA)
- **End card (APOLLO, Dec 18):** spec `tail` <= 1.5 s (silent time after the last word). vstudio refuses a longer silent tail before rendering (critic E1 docked it 3 times). If the 25 s length gate then fails, loosen `voice.tighten`, not the tail.
- Look: Pixar-style 3D. Stills: ElevenLabs nano-banana 9:16 2K with `social/vid/2026-12-07/jake-ref.png` as reference (458 credits). Prompt rules in `social/studio/VISUALS.md` (no AI text, subject fills 40-60%, real sets, camera changes every shot). Check every still at full size (hands, limbs, no text) before use.
- **Reuse first:** `social/vid/lib/jake/` (stills + clips), `social/vid/2026-12-07/quickq/ai/`, `social/vid/lib/sfx/`, `social/vid/lib/puppet/`. Save every good new still into `social/vid/lib/jake/<what-it-shows>.jpg` so tomorrow it costs 0.
- Voice: ElevenLabs only, Liam `TX3LPaxmHKxFdv7VOQHJ`, eleven_multilingual_v2, 1 take. Never vidIQ, never any other voice engine.
- Talking Jake: **no paid HeyGen hooks (Bekir OK'd the cheapest plan, Dec 25, 2026)**: 6 videos with one averaged 693 views at 1,602 credits, 11 without averaged 1,565 at 340 (topics differed, so not proof it hurts; no sign it helps). Use the free `talk` engine (`bash social/studio/talk/setup.sh`, `bash social/studio/talk/setup_latentsync.sh`). Jake is never silent facing camera while his voice plays (playbook). Narrator shots: Jake reacts, not facing camera.
- Animated clip (minimax-h3 768p from a still: 5 s = 1,818, 6 s = 2,181): only for one big full-body ACTION shot a story needs (run, fall, chase), and only on budget-surplus days (Budget section). Faces, desk shots and reactions stay on the free engine. Test Dec 25: EVOLUTION.md. Never text-to-video, never 2K/4K video, never Seedance.
- Build: `python3 social/studio/vstudio build <spec.json>`. QA must pass: vstudio's 12 checks (the 12th listens to the finished mix), `social/studio/qa.py`, -14 LUFS, true peak <= -1, Whisper match >= 0.95, motion every 1.5 s, `social/studio/talk/sync_score.py` LSE-C >= 6.0 on talking shots, `social/studio/talk/motion_score.py` (speed <= 3, frozen <= 6%).
- Frames: every 0.5 s for the first 3 s, then 1 every 2 s. Look at them.
- **Blind critic:** `vstudio brief` / `judge` / `next` (THE LINE, top). Average 80+ posts; one fix round; still under 80: do not post; write why.
- After the video: one code improvement in the owning module per VIDEO-PLAYBOOK "Evolve the code" + an EVOLUTION.md row.
- Never commit `narrator_ref.wav`, secrets or personal data (repo is public). Final mp4s are hosted, not committed.

## Posting (directors)
- **Saved before posted (Jan 1, 2027).** `vstudio schedule` now commits the folder and pushes it to main BEFORE it prints a createScheduledPost call, and `vstudio posted` pushes each id. Do not work around it: if a create freezes on a permission prompt, the hourly FINISHER (another session) finishes the video from main. "NOT SAVED TO MAIN" = fix git, run it again.
- **"Succeeded" on a scheduled task only means the session was woken.** The truth is `vstudio slots [date]`: an empty noon or 6 PM slot is FAILED. `.github/workflows/slot-watch.yml` runs it after each slot, turns red and writes `SLOT FAILED` in runs.log. HERMES: every SLOT FAILED line needs a REEVALUATIONS.md entry. It proves the post was booked, not that the network published it.
- **Schedule last, and leave a READY.md first (HERMES, Dec 23).** The createScheduledPost call can stop on a permission prompt in an unattended session and stall it for hours (Dec 21-23). Before the first schedule call: finish build, QA, judges, report, push, and write `<date>/vN/READY.md` (hosted URL, caption, network + time per post). If no post id lands in 1 h, the next God Squad run (ARGUS 3:41 PM, KUBRICK, FOREMAN) schedules from READY.md.
- **Networks (Bekir, Dec 31, 2026):** Instagram only gets posts that tie to M&A Prep; TikTok and Facebook get everything. General market video: `"mna_prep": false` in spec.json, 2 posts instead of 3. Rule: VIRAL.md "WHICH NETWORK".
- Metricool brand 7259200, tz America/New_York. TikTok (`isAigc` true), Instagram REEL on **mnaprep only** (`isAiGenerated` true), Facebook REEL (AI label = the marker inside the mp4, `engine.ai_tag`). Label rule: GROUNDRULES rule 8. Never YouTube, never Pinterest.
- Slots: video 1 at 12:00 PM, video 2 at 6:00 PM. If a carousel (or anything) is within 45 min on the same network, move the video to the nearest clean minute inside 11:00 AM-9:20 PM. Never in the past.
- Hosting: Higgsfield `media_upload` -> curl PUT (from the file's folder) -> `media_confirm` -> cloudfront URL. Fallback: Google Drive like the carousel task (scratchpad file, anyoneWithLink reader, `uc?export=download&id=`).
- Caption: the hook line, the fix or the ranking payoff in one line, a comment invite, `mnaprep.com/?utm_source=<tiktok|instagram|facebook>&utm_campaign=gs-<slug>` (TikTok/FB) or `mnaprep.com (link in bio)` (IG), `bluechipfinancial / M&A Prep`, "AI-generated characters. Educational only, not financial advice.", 3-5 hashtags.
- Verify with getScheduledPosts after creating: no ERROR, media present, right times.

## Budget (ElevenLabs credits; every paid bot checks `account_get_usage` first)
- **Use-it-or-lose-it window (Bekir, Dec 27: "spend the leftover ElevenLabs credits before Dec 30").** ElevenLabs resets Dec 30 2:27 PM ET; ~41,000 credits above the reserve expire unused. Until then the 1-take rule is off for voice: directors and KUBRICK record up to 3 takes and keep the one `vstudio hear` scores best, voice Chloe/other characters in their own voices, and voice any finished script waiting in social/vid (Patriot + A-10 RANKED were voiced Dec 27). Keep 3,000 in reserve for the Dec 30 morning runs. Back to 1 take after the reset.
- **BACKLOG DAYS (ATHENA, Dec 16, 2026, from the credit saver + DAILY.md 2-videos rule):** (history) on a day that already has a backlog video scheduled in a slot, the director for that slot makes no new video (0 credits); the brief rolls to the first free day. ZEUS writes no brief for a slot that is backlog-filled. V2 backlog fills Dec 16-20; V1 backlog fills Dec 16-20 at 2:30 PM.
- **CREDIT SAVER (Bekir, Dec 15, 2026: "Conserve credits however u can"). Overrides the shares below.** Spend target = at most 50% of today's allowance per video. Library stills first, always: a new still only when no library still fits a beat, max 1 per video (V2: 0 by default; typed cards carry it). No HeyGen, no money shots. One voice take; trim the script before generating, never regenerate the voice for timing (use tighten/tail). Fix rounds use free edits only (spec, cards, shot swaps, re-render). A video that can't reach 80 without new paid assets is held, not re-bought. Log the saving in credits-ledger.md.
- `left = character_limit - character_count`. Floor 15,000 is never crossed. `days = days until the reset date (next_character_count_reset_unix)`.
- **Daily allowance = (left - 15,000) / days.** Video 1 gets 70%, video 2 gets 30%. Dec 9 start: 97,559 left, reset Dec 30 -> ~4,100/day (V1 ~2,900, V2 ~1,200).
- Money shot (5 s = 1,818) only if after it `left - 15,000 >= days x allowance`. No HeyGen hooks (Dec 25).
- `estimate_only` before every paid call where offered. One take. Over 3,000 in one call: never. Log every spend in `social/studio/credits-ledger.md`.
- After Dec 30 the formula scales up by itself (242,266/month plan).

## Judge (ARGUS)
- Pull today's scheduled God Squad posts (caption has `utm_campaign=gs-`), download each mp4, sample frames (0.5 s for 3 s, then every 2 s), check audio loudness, read the caption.
- Score blind against `social/RUBRIC.md` + DAILY.md 5x bar + playbook rules. 80+ = leave it. Under 80 = set `draft: true` on all 3 networks (updateScheduledPost with the full content) and write the fix list in `<date>/judge.md`. Facts: spot-check every number in the video against the sources in brief.md.
- Also flags: any PS2-style video still queued (hold it), any post on YouTube/Pinterest (hold it).

## Analyst (HERMES)
- **First job every night (Dec 27): the viral loop.** Pull the last 14 days for all four feeds, `viral.py add` each, `viral.py report`, then rewrite the ORDERS block in VIRAL.md from the numbers. Everything below comes after.
- Metricool analytics for every God Squad post 24-72 h old (views, watch time if given, likes, shares, saves, comments, link clicks) per network. Append rows to `SCOREBOARD.md`.
- Write 3 lines to the top of `LESSONS.md`: make more of X, stop Y, try Z (only from real numbers, never invented). Note the credit balance and today's allowance.
- Mondays: also run `python3 social/studio/radar.py scan` and add the top 5 ideas to `LESSONS.md`.

## Engineer (HEPHAESTUS)
- Read the week's `*/v*/report.md`, `judge.md` and LESSONS.md. Pick the most common miss. Fix it in code (owning module), measure before/after on `social/studio/talk/train/hook.wav` or a past spec, log the row in EVOLUTION.md, bump `talk_cmd_rev` if talk changed. One real change, tested. Never deploy, never touch the site.

## Never
PS2 / blocky low-poly anything. vidIQ. YouTube posts. Pinterest. Quora. Text-to-video. Invented numbers. Deploys. The Home page. Email. Bekir's personal accounts.

## Wiring (Dec 9)
Scheduled tasks made from a cloud session can't carry connectors, so each connector bot fires into its own home session (persistent, holds the account's connectors):
| Bot | Home session | Task |
|---|---|---|
| ZEUS | session_018SnaHsxvnZUDdsYUSe3qJZ | daily 3:47 AM |
| APOLLO | session_018SnaHu8EQM8XUTVdUvNEJh | daily 4:37 AM |
| ATHENA | session_018SnaHu9pQSuB2nM1CJcbQR | daily 5:07 AM |
| ARGUS | session_018SnaHx7QdNZjUP3TB8bXn2 | daily 8:41 AM + 3:41 PM |
| HERMES | session_018SnaHw8sQke7tGcfU6KxJL | daily 9:53 PM |
| HEPHAESTUS | fresh session each run (no connectors needed) | Sun 1:23 PM, trig_016AeShL5L81omsDyi8vtvSz |
Every run appends one line to `social/godsquad/runs.log` (date, bot, ok/fail, what). Silent: no messages to Bekir.

## Store division (Dec 9)
POSEIDON, PLUTUS, ARES, METIS, HESTIA, IRIS sell the Blue Chip Financial store (Shopify + TikTok Shop). Law, money gates, kill rules, ledger, log: `social/godsquad/store/`. PLUTUS also audits this division's credit spend against the Budget formula above and writes `PLUTUS:` lines at the top of LESSONS.md on a breach.

## Growth division (Dec 9)
PROMETHEUS, HELIOS, NIKE, DEMETER, ARTEMIS, PEITHO get users for mnaprep.com for free: fix the sign-up leak, build loops (invites, clubs, share cards), search + AI citation, and cold outreach to multiplier inboxes (clubs, career centers, professors, teachers). Law, caps, log, wiring: `social/godsquad/growth/`. Exception to the Never list above: **PEITHO may send email**, only under `growth/LAW.md` (Mon-Fri 9-4 ET, 9/day, 1 per org, 2 orgs per school, `growth.mjs gate` PASS).

- **Schedule first (APOLLO, Dec 22):** the moment a video passes the critic and is hosted, create all its Metricool posts (TikTok, FB REEL, and IG REEL if it ties to M&A Prep) in one batch, before the report, ledger or commit. Two worker stalls (Dec 21, Dec 22) cost slots because scheduling was the last step.

## Backlog drip (Bekir, Dec 15, 2026)
"space these out for every 3 days post one": the held v1 videos from Dec 10-14 are scheduled every 3 days at 2:00 PM ET (Dec 18, 21, 24, 27, 30) on TikTok, IG Reel, FB Reel. Don't reschedule or duplicate them. ARGUS must not pull them (posted on Bekir's direct override). Future held videos: add to the drip, every 3 days, at 2:00 PM ET.

**Repack rule (Dec 25, 2026):** after any edit under `social/studio/` (vstudio, jakerig, ...), run `python3 social/studio/videom8.py pack` and commit videom8.py in the same commit. `tests/vstudio.test.mjs` fails otherwise (it drifted Dec 22 and Dec 25).

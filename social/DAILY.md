# Daily TikTok run (@bluechipfinancial, via Metricool brand 7259200)

> Shared slots, email caps and account owners for BlueChip, MA and TikTok: `social/godsquad/SHARED.md`.
> **Networks (Bekir, Dec 31, 2026, BEATS EVERYTHING BELOW):** Instagram (@mnaprep) only gets posts that tie to M&A Prep. General finance or trading posts go to TikTok and Facebook only. Facebook gets everything. Details: `social/godsquad/VIRAL.md` "WHICH NETWORK".

## JAKE ANALYST SERIES SCRAPPED (Bekir, Dec 27, 2026; BEATS EVERYTHING BELOW)
- "Completely scrap that whole series." No Jake-the-analyst episodes, skits or stories, on any network. Never un-draft Ep 10 or Ep 11, never build Ep 12+.
- What we make instead, and how we pick it from our own numbers: `social/godsquad/VIRAL.md`. **It beats every count, mix, slot and format line in this file:** 2 LIST photo posts + 2 ranking videos a day (plus what ORDERS adds; at most 8 a day on TikTok @bluechipfinancial, all businesses together, no minimum (Bekir, Dec 29, 2026: "MAKE THE CAP 8")), and no study-tip carousels or quizzes.
- LIST photo posts are the one exception to "always link the website": no link or pitch in the caption, link in the IG/FB first comment.

## VOICE (Bekir, Dec 25, 2026: "appeal to people my age and take our humor and relatability up a notch"; BEATS older tone lines)
- Every post follows `social/godsquad/VOICE.md`: written like a funny 20-year-old in a finance club, hook = the viewer's pain as a question/POV, first laugh by 3 s, real college-life details, comment bait people answer, zero cringe slang. Run its checklist.

## CAROUSEL HOOK GATE (Bekir, Dec 22, 2026: "they don't have any hooks. They just say your resume is 2 pages long"; BEATS older slide-1 lines; LIST photo posts are exempt, their gate is `copygate.py --list`)
- Slide 1 AND caption line 1 of every carousel/slide post = a question, conflict or curiosity aimed at the viewer, <= 10 words, never a flat statement ("Is your resume too long?", not "Your resume is 2 pages long"). Code: `python3 social/studio/copygate.py --carousel <spec>` (render.js and tabledeck.js run it first and refuse to render on a fail, exit 3); posts JSON with `"format":"carousel","slide1":...` fail copygate too. Show, don't tell: `python3 social/gen/resumedeck.py mock|flags <date>` (fictional mock resume / red vs green flag lines). Already-rendered white slides: `python3 social/studio/hookfix.py IN OUT "Hook *blue*"` repaints slide 1. Tests: `tests/carouselhook.test.mjs`.

## EVERY VIDEO SENDS PEOPLE TO mnaprep.com/play (Bekir, Dec 17, 2026: "do both"; BEATS older CTA lines, keeps Comment PREP)
Why: videos pull ~1,000+ TikTok views a day but almost no trackable site visits, while the bio link converts ~25% of its visitors (Supabase, last 30 d). mnaprep.com/play opens the normal first visit since Jan 1, 2027 (sign-up wall, one tap to skip as guest, home, then a pop-up to Learn; never say it opens Level 1 by itself) and tags the visit `utm_source=video&utm_campaign=play`.
- **Spoken line:** the last spoken line of every video (Jake or narrator) ends with the site hook, short and natural, e.g. "Try Level 1 free, five minutes: mnaprep dot com slash play." Count it in the script length; no extra voice take.
- **End card:** `mnaprep.com/play` big, with "Level 1 · 5 min · free to start" under it. Keep `Comment "PREP" for the course` above it. No QR on TikTok.
- **Caption:** the site line becomes "Play Level 1 free: mnaprep.com/play (link in bio)" instead of the old utm link line. IG/FB firstCommentText = `mnaprep.com/play`.
- **Profile bios** (TikTok, IG, FB): link = `mnaprep.com/play` when the bio is next edited (bios can't be changed through Metricool).
- Truth rules unchanged: "free to start", never "free" alone. HERMES: report `utm_campaign=play` visits and sign-ups nightly in LESSONS.md.

## THRESHOLD = 80/100 (Bekir, Dec 15, 2026: "Threshold is now 80/100")
Every bar below that says 100/100 (RUBRIC, 5x bar, blind critic, ARGUS judge) is now 80/100. A post or video scoring 80+ publishes; under 80 gets one fix round, then holds.

## CONSERVE CREDITS (Bekir, Dec 15, 2026: "Conserve credits however u can")
Library assets first, max 1 new AI still per video, no HeyGen/money shots, one voice take, fix rounds with free edits only. Details: social/godsquad/README.md "CREDIT SAVER".


## (SCRAPPED Dec 27, 2026, history only) JAKE SERIES = 1 EPISODE A DAY (Bekir, 2026-12-11: "1 of these vids a day keep the series going and make a storyline out of it"; BEATS THE VIDEO MIX BELOW)
- **OPEN ON JAKE + COMMENT "PREP" (Bekir, Dec 14, 2026).** "people like to see the video start with a view of jake": frame 1 of every video is Jake's face, big and clear (vstudio shot `zoom: [1.8, 1.0, <face_y>, 1.3]` on the first talk/still shot, or a Jake close-up first shot); never open on scenery. "prompt people to interact, like comment prep for the course details": the end card says `Comment "PREP" for the course` + mnaprep.com, the caption has "Comment PREP for the IB interview course details (free to start).", and IG/FB firstCommentText answers it ("Commented PREP? Here are the course details: mnaprep.com/?utm_... (free to start)"). TikTok has no first comment via Metricool, so its caption carries the link. No emoji on video cards (the font draws them as boxes).
- One nature-doc Jake episode every day, 6:00 PM ET, TikTok + IG Reel + FB Reel. It is one of the 2 daily videos; the other slot stays as the mix below says.
- Episodes follow ONE storyline: `social/series/BIBLE.md` (season arc, running gags, status). Read it before writing an episode; update its status column after posting.
- Each episode ends on a hook into the next (end card "Next episode: ..."), post text starts "Part N".

## PS2 SKITS DROPPED (Bekir, 2026-12-09: "forget the ps2 style skits from now on they are horrible"; BEATS EVERYTHING BELOW)
- **Never make, schedule, repost or un-draft a PS2-style video again.** That means the blocky low-poly engine (`social/studio/ps2/`, `social/gen/jake/*.js`, the claude.ai "PS2 skit bot"): skits, day-in-the-life, Brawls, PS2 ads and PS2 news hosts. Old numbers that say PS2 won do not count.
- The "PS2 skit bot (daily, floor 100)" scheduled task is turned OFF (Dec 9). Do not turn it back on.
- Character stories (Jake etc.) are still OK **only** in the Pixar-style 3D look of the 5x bar below (ElevenLabs / HeyGen / vstudio). RANKED and market videos: graphics, broadcast cards or the Pixar look, never PS2.
- **Dec 9 evening mix (Bekir):** video 1 = direct M&A Prep ad (Pixar Jake, real site captures, true features only), video 2 = college rankings. Rules: `social/godsquad/README.md` "VIDEO MIX".
- **The God Squad makes the 2 daily videos now** (6 bots, playbook `social/godsquad/README.md`).
- Any "PS2" line further down this file (or in `winners.md`, `QUALITY-NOTES.md`, the agent file) is history only.

Goal: each day has **10 posts total, from 12:00pm to 11:00pm ET: 4 Blue Chip rankings + 3 "unexpected interview question" brain teasers + 3 quick quiz/tip posts** (Bekir set this on 2026-11-09; before that it was 3/day). Short and quick to digest. Only make what's missing.


## 2 VIDEOS A DAY, 5X QUALITY (Bekir, 2026-12-07: "lets do 2 vids from now on but double the video quality" / "or quintuple"; BEATS EVERY COUNT AND QUALITY RULE BELOW)
- **Videos = exactly 2 a day, held to the 5x bar below.** (Bekir, 2026-12-07: "keep the slides and quizzes".) Slides and quizzes stay: they can fill open slots (no daily minimum), at the normal 80/100 RUBRIC bar. Route quizzes and tiered interview Qs mainly to TikTok, where they win; on IG/FB prefer RANKED/explainer carousels. Replaces the 3-4/day, 10/day and 5/day rules below; the count rule is POST COUNT below.
- **Formats: winners only** (see `winners.md`): video 1 = Jake character story (a moment students live through), video 2 = RANKED schools or a big live market/deal story. Max 1 test format a week.
- **Video slots: 12:00 PM and 6:00 PM ET.** Routing from the platform scoreboard: Jake + RANKED -> TikTok, IG Reel, FB Reel; market news -> also YouTube Short.
- **The 5x bar** (on top of RUBRIC.md 80/100; every item pass/fail):
  1. Hook: write 5 hooks, keep the best; copygate hook score 5/5 (was 4/5). Cold open with the payoff shot in under 1.5 s.
  2. Script: read aloud at length; cut every line that doesn't move the story. Target 25-40 s.
  3. Voice: 2 takes per line, keep the best; Whisper match >= 0.95 (was 0.85); no line chopped mid-phrase.
  4. Visuals: something moves or changes at least every 1.5 s; a graphic on every number; no static frame > 1.5 s.
  5. Captions: word-timed to the voice, safe zone, one highlight word, zero overlaps.
  6. Sound: SFX on every cut and reveal; music ducked under voice; -14 LUFS, true peak <= -1 dBTP.
  7. Check: frames every 0.5 s through the first 3 s, every 1 s after (was every 2 s). Fix and recheck until clean.
  8. Blind second review: a fresh reviewer agent scores the final file on RUBRIC.md without seeing the build notes. Both scores must be 80 or more (Bekir, Dec 15, 2026: "80").
  9. Truth: every number sourced on screen, checked twice against the source.
  10. Humor (Bekir, 2026-12-07: "we need to use humor too"): every video has at least 2 real joke beats (setup, then punchline on a cut or SFX). Jake: comedy of moments students live through (the 2am model crash, the "quick question" from the VP, the coffee chat that goes sideways). RANKED: one light roast line per school (rivalries, campus clichés), never about real people, race, religion, looks or money troubles. Jokes never change a number or invent a quote. Test: would a finance student send it to a friend?
  11. Voice: ElevenLabs only (Bekir, 2026-12-07: "we use eleven labs"). Default voice "Tyler – Clear US YouTube Creator Voice" (voice_id rPMkKgdwgIwqv4fXgR6N, in our workspace). Voice is NOT the problem; visuals and humor are.
- **Visual fixes from the Dec 7 audit** (Ivy Brawl + Disney bull frames; Bekir: "visually and humor our content is not up to par"):
  - Subject fills 40-60% of the frame. Ivy Brawl characters filled ~10-15% with dark empty stage above and below: never again.
  - Real sets, not a black void: trading floor, dorm at 2am, bank lobby, interview room, campus quad. Bright key light; no dark area bigger than ~25% of the frame.
  - Camera changes every shot: wide, medium, close-up, reaction close-up on the punchline. No locked-off camera for 40 s (Disney: same presenter framing in every frame).
  - Numbers huge (hero number >= 140 px tall) and charts never sit empty: bars animate in on the word, not after a blank panel.
  - No stray props (the grey blocks at the edges of Ivy Brawl), no repeated sticker that sits in every shot doing nothing.
- **Humor craft**: write 10 joke candidates per video, keep the best 2-3. Jokes land on a cut + SFX (record scratch, rimshot, crowd "ooh"), with a reaction close-up. Premise = a pain every finance student knows. Bad jokes get cut, not kept for count.
  12. Tools (Bekir, 2026-12-07): **never use vidIQ** ("no fuck vid iq"). 3D characters (Bekir: "3 d characters"): Pixar-style 3D characters made with ElevenLabs video (minimax-h3, ~3.9K credits a 6 s clip) for the key shots (hook + punchline); our own graphics for numbers and captions. Check ElevenLabs credits (account_get_usage) before every build.
  13. Play to the most viral posts (Bekir, 2026-12-07: "if we dont go viral soon we will be out of business"). Video 1 every day is a sequel or remix of a top-6 post: US News school list (TT 6,845), "Jake knew nothing about finance" (TT 1,494 / IG 1,316), IB day in the life (IG 1,302), Big Ten RANKED (IG 1,259), Anthropic IPO (IG 1,249), coffee chat (IG 1,216). Same premise, new angle, better execution.
  14. Research = `python3 social/studio/radar.py scan` (our own vidIQ replacement, Dec 7): outliers across 70+ finance Shorts channels, age-adjusted, hook-type lift, winning openers. Before writing a title/hook: `radar.py score "title"` must be >= 70/100. Topic demand: `radar.py keywords "seed"`. Run scan Mondays (YouTube rate-limits big bursts: use --no-discover between Mondays).
  15. Credits (Bekir, Dec 7: "make a plan to use them safely"): follow `social/studio/CREDITS.md`. ~2,360 credits a video on average until Dec 30; 1 hero (animated) Jake video every ~3-4 days, the rest "light" (reused animated clips + graphics + 1 voice take). Hard floor 15,000. Log every spend in `social/studio/credits-ledger.md`. Voice = ElevenLabs Liam (TX3LPaxmHKxFdv7VOQHJ, eleven_multilingual_v2), picked by Bekir Dec 7.
  16. Build every video with vstudio (Dec 7): `python3 social/studio/vstudio build spec.json` (spec -> finished mp4 + 11 QA checks). Talking Jake: hook = HeyGen (~1,500, Bekir: "Heygen looks good"), every other talking line = free local `talk` shots: lips.py + body + LatentSync (run `bash social/studio/talk/setup.sh` and `bash social/studio/talk/setup_latentsync.sh` once per new container). Keep head motion calm (Bekir Dec 8: "u move the head around too much"). **Never show Jake facing camera, silent, while his voice plays** (Bekir: "His mouth movement is gone"). No coded puppet mouth (Bekir: "Puppet still horrible").
  17. Before every video read `social/studio/VIDEO-PLAYBOOK.md` (the method) and `social/studio/EVOLUTION.md`. After every video improve the code at least once and log it there (Bekir Dec 8: "u need to be constantly evolving that code with each video to make the vids better over time").
  18. ZERO CREDITS (Bekir Dec 8: "use no money or outside credits build out the code urself"). No ElevenLabs/HeyGen/Veo/Higgsfield/vidIQ generation. Stills: `studio/stills.py`; animation: `studio/ltx_i2v.py` (Bekir: "i like ours use ours"); finish: `studio/polish.py`; voice-less reels: `studio/vstudio/montage.py`; music: reuse what we own (`vid/2026-12-08/nyc/music.mp3`, `vid/lib/sfx/`). Voiced videos wait for the local TTS build.
- Anything that misses one item gets fixed or doesn't post. A day with 1 great video beats a day with 2 okay ones: report the miss, never post filler.
- Log both videos in `posted.md`, `qa-log.md` and `winners.md` (48 h views).

## PINTEREST DROPPED + LINK TAGS (Bekir, 2026-11-29; beats everything below)
- **Pinterest is dropped completely.** Never post, schedule or un-draft anything on Pinterest. Ignore every Pinterest line in this file. TikTok stays.
- **Every caption link carries tags** so sign-ups can be traced to posts: `mnaprep.com/?utm_source=tiktok|instagram|facebook&utm_campaign=<topic-slug>` (1-3 lowercase words joined by hyphens, e.g. `dcf`, `superday-mistakes`). The sign-up wall reads the topic and shows "From the video: <topic>". Full policy: Project doc `claude/policy-ps2-only-nov28.md`.

## POST COUNT: 8 A DAY AT MOST ON TIKTOK (Bekir, Dec 29, 2026: "MAKE THE CAP 8")
TikTok @bluechipfinancial gets 8 posts a day at most, BlueChip and MA counted together. Other platforms keep their cap of 6. There is no minimum: what to post is the day table in `social/godsquad/VIRAL.md`. This replaces the Nov 28 "exactly 6" rule and overrides every other count in this file, the daily run prompts ("max 4 TikToks", "3-4 posts"), QUALITY-NOTES.md and the socials playbook. Never go over the cap, and never fill a day just to reach it. The 80/100 gate still applies: if a post fails and can't be fixed, replace it with another 80+ post or leave the slot empty.

## PRE-FLIGHT BOTS: run BEFORE scheduling (Nov 28, fix the gate's top fails up front)
Most Nov 27-28 gate fails were the same 5 things: no mnaprep.com/first comment (F2), posts < 2 h apart (F3), quiet audio (D2), dark first frame (B1), unsourced "most people" claims (A2). Run these on every post before it goes to Metricool:
1. `python3 social/studio/fix.py <video.mp4> --kind punch|story`: auto-fixes loudness (-14 LUFS, -1.5 dBTP) and dark lead-ins, flags wrong size (rebuild, never upscale) and slow pacing, then runs qa.py. Post the `.fixed.mp4`.
2. `python3 social/studio/copygate.py posts.json`: post text gate (CTA in last 3 lines, first comment on IG/FB/YT, pin link, crowd claims, AI label) + hook score. Hook must be 4/5+.
3. `python3 social/studio/slots.py plan.txt`: 8 at most on TikTok, 6 on the rest, 2 h apart, video near 6 PM. Default slots: 12, 14, 16, 18 (video), 20, 22.
4. Mondays only: `social/SCOUT.md` (trends + outlier hooks, free web sources only, no vidIQ; log in `social/trends.md`).
Then score the human items on RUBRIC.md as usual. Safe zone (C2) stays a contact-sheet check.

## EVERY DAY: 3-4 A+ POSTS TO ALL SOCIALS (Bekir, 2026-11-21: "EVERY DAY 3-4 slides or videos to all socials from now on all A+ content with visuals and interesting financial ideas")
This overrides the 10/day target and the 50/50 picture/video split below. Every day, 3-4 new posts, each one going to **every connected network**: Instagram, TikTok, Facebook, YouTube Shorts (videos only; brand channel UCecz_zgUGiksG2HpJEt0cTg) and Pinterest (pictures/covers).
- **Format:** a carousel ("slides") or a short video. Mix them; at least 1 video a day.
- **A+ only:** every post must have strong visuals (no plain text cards) and one genuinely interesting financial idea: a surprising number, a deal or market story that just happened, a ranking with a twist, a "most people get this wrong" concept. Real current numbers, source on screen. No filler, no recycled topics.
- **Proven winners to lean on:** RANKED conference series with original mascots (Big Ten 923 IG views; ACC next, then Big 12, Ivy, Pac/others), school rankings (US News list 6.8K TikTok), live market/deal stories (Anthropic IPO 1.2K IG), interview questions with a twist.
- **Timing:** spread from 12pm to 10pm ET, never two within 2 hours. Check getScheduledPosts first; old queued posts marked draft stay drafts (they don't count).
- **AI voice = label it (every video says AI yes or no: GROUNDRULES rule 8):** TikTok isAigc, IG isAiGenerated, YouTube isAiGeneratedContent true.
- **Clicks:** every caption ends with a reason to visit mnaprep.com (link in bio); add a first comment with mnaprep.com where the network allows.
- Log each post in punch-log.md / posted.md and score it 48h later.
- **DOUBLE DOWN ON WINNERS (Bekir, 2026-11-21):** read `social/winners.md` before picking topics. At least 2 of the 3-4 daily posts come from the top 3 winning idea types; max 1 test slot. Log every post there 48h later; 3 flops in a row = the idea goes to LOSERS and stops.

## QUALITY FLOOR: NOTHING BELOW 78/100 (Bekir, 2026-11-17: "THIS IS THE LOWEST QUALITY VIDEO WE WILL EVER POST FROM NOW ON" / "never create something below that score again")
The reference is `social/vid/2026-11-20/resume-mistakes-a.mp4` ("4 resume mistakes", animated male presenter), scored **78/100**. Every new video must score at least 78 on this rubric, or it doesn't get made or posted. If a video can't reach it, fix it or drop it and tell Bekir.
| Part (weight) | What 78 looks like |
|---|---|
| Script (20) | Full grammatical sentences, no fragments; strong hook in the first second; original wording (never copy a creator's lines or footage, never fake first-person stories) |
| Voice (20) | Expressive, not flat: Chatterbox (exaggeration ~0.65, hook ~0.85) guided by a synthetic reference voice that matches the presenter's gender; every sentence checked with Whisper (match ≥ 0.85); natural pauses between sentences, no phrase-chopping, no speed-up past ~1.1x |
| Visuals (20) | Presenter faces the camera with eye contact, blinks, brows, nods and hand gestures on word beats; mouth shapes follow the letters; a graphic for every point, revealed on the exact word; punch-in zooms every ~3s |
| Captions (15) | Built from the script text (never raw ASR), break at punctuation, max 3 words, exactly one highlighted word |
| Sound (10) | Original music bed ducked under the voice, whoosh on scene changes, pop/ding/thud on reveals; −14 LUFS, true peak ≤ −1 dBTP |
| Technical (15) | Must pass all 13 checks in `social/gen/presenter/qa.py` (1080x1920, 30fps, exact length, A/V sync 0 ms, captions = script, no clipped text or graphics, mouth shut in pauses, no dead air >1s) |
Pipeline: `social/gen/presenter/` (README.md has the steps). Score every new video against this table before scheduling and note the score in posted.md.


## NO POSTS ANYWHERE on Thu Nov 12, 2026 (Bekir, 2026-11-11 11:28pm: "tomorrow dont post, move the posts throughout the month")
- Nothing gets scheduled or published on Nov 12 on any platform: TikTok, Instagram, Pinterest or YouTube. Normal posting starts again Fri Nov 13.
- **TikTok: max 5 posts a day from Nov 13 through Nov 30** (Bekir, 2026-11-11 11:28pm). This overrides the 10+ a day target, and the 2 already-queued TikToks count toward their days. Instagram, Pinterest and YouTube keep their normal rules.
- Spread posts across the rest of the month: when you make content, schedule it over the coming days, not all on one day.
- The 2 queued TikToks were moved: EV question video to Wed Nov 18 7:13pm, Superday deck to Tue Nov 24 6:37pm.

## NO M&A PREP MENTIONS until Nov 14, 2026 (Bekir, 2026-11-11 10:25pm: "dont tag m&a in any post for 2 days")
Through the end of Fri Nov 13, 2026 (ET), no post on any platform can mention M&A Prep. That means:
- No "mnaprep.com", "M&A Prep", "mnaprep", #mnaprep, "link in bio" or "free practice" lines in captions
- No site watermark or end card in videos (punch.js `"wm": false`)
- No site mention on carousel slides
This overrides "Always promote M&A Prep" and the cross-promo rules. From Sat Nov 14, go back to normal.
**Exception: Quora.** Quora answers can still mention M&A Prep / mnaprep.com (Bekir, 2026-11-11 10:27pm). The pause only covers TikTok, Instagram, Pinterest and YouTube.

## NEW VIDEO STYLE (Bekir, 2026-11-11: old videos and voices were "horrible")
- All ranking videos use `social/gen/punch/punch.js` (run with `NODE_PATH=$(npm root -g) node punch.js spec.json out.mp4`, see hardbiz.json). The style is full-screen, one stat per cut, huge type, the number counting up, a background color per school or firm, an original 124bpm beat with whooshes, a drumroll and an impact on #1, and 10–15 seconds total.
- **AI voiceover is allowed again (Bekir, 2026-11-14: removed the Nov 11 no-AI-voice rule).** Videos can have an AI voice or just the beat. Use an upbeat, natural voice (ElevenLabs "Tyler" worked for the comeback ad) and keep it clearly louder than the music. Any post with an AI voice must be marked AI-generated: TikTok isAigc true, Instagram isAiGenerated true, YouTube isAiGeneratedContent true.
- The old rankvid.js / vo.js / sitevid voice pipeline is retired. Check every number on screen against the spec before posting.

## Video upgrades (2026-11-13)
- punch.js now takes `"photo":"jpm.png"` (any image path relative to gen/) for a full-bleed photo background with a slow Ken Burns zoom, plus `"scrim"` (0–1 darkness, default .6), `"photoFilter"` (CSS filter) and `"bigPx"` (hook number size; lower it if the hook number is wide like "$687.6B"). Rotate photo vs no-photo.
- Site-demo videos: captions + an original music bed, with or without an AI voice (voice allowed again 2026-11-14) (build.py runs punch/beat_up.py automatically). New scenarios in sitevid/rec.js: `osu` (Ohio State guide) and `tl` (recruiting timeline calculator). Build only what you need: `python3 build.py osu tl`. TikTok isAigc false if there's no AI voice, true if there is. No Pinterest.
- Checking frames: this sandbox's ffmpeg glitches when seeking (-ss) into these videos; the files are fine. Decode in order instead: `ffmpeg -i v.mp4 -vf scale=270:-1 fr/%04d.jpg` and look at the frames you need.

## Daily ranking videos: new prompt every post, new style every post, keep what wins (Bekir, 2026-11-11)
- **Topics:** come up with fresh ones every day, only on **finance, business school or internships**. Every video is a **Top 5, Top 7 or Top 10** (rotate). Examples: hardest business schools to get into, highest starting salaries by school, banks that hire the most interns, best-paying internships, biggest PE firms, highest-paid jobs out of undergrad, most-recruited majors, biggest bank bonuses, hardest finance internships to land, best cities for finance jobs, largest IPOs, biggest deals this year. Every number needs a real, current source (WebSearch). Name the source on screen.
- **Never repeat a topic** that's in `social/punch-log.md` from the last 30 days, unless it was a top-3 performer. In that case make a sequel (e.g. "Top 10 hardest business schools, part 2: MBA").
- **Make it entertaining:** hook = the most shocking number plus "guess which one". Hide #1 until the drumroll. End with a comment question (your school, your pick, your score).
- **Change the style every post.** punch.js `style` = glow | paper | neon | terminal. Never use the same style twice in a row. Also rotate the speed: `pace` = beats per item (2 = fast, 3 = normal, 4 = slow) and `bpm` 100–140. Make some videos fast (pace 2, bpm 130+, ~8–12s) and some slow (pace 4, bpm ~105, ~20–30s), and log which wins. Also rotate the hook wording type (number-first, question-first, "nobody believes #1"), and the list length.
- **Track and keep the winners.** Add one row per video to `social/punch-log.md` (date | topic | top N | style | bpm | hook | views after 48h | likes | comments | shares). Each run, fill in the 48h numbers from Metricool (TKPO07–TKPO10, IGRE23/21). Once 8+ videos are logged, at least half of each day's videos use the top 2 styles and top 3 topic types by views. The rest keep testing new ones.

## Mix: 50% pictures, 50% videos (Bekir, 2026-11-11: "dont post all videos")
- Every day, on every platform, split posts **half picture posts, half videos**. Picture posts = TikTok photo-mode carousels / Instagram carousels (`instagramData type "POST"`) / Pinterest pins. Videos = reels/TikTok videos/Shorts.
- Alternate them through the day (picture, video, picture, video…), never 2 videos back to back.
- With an odd count, the extra post is a picture post. Voiced site-demo videos count toward the video half (still max 3 a day).
- Pinterest stays image pins and doesn't count toward the split.
- Before scheduling, check the day's queue with getScheduledPosts. If videos are more than half, set the extras to draft (draft:true) or swap them for a carousel.

## The 5-step growth system (Bekir, 2026-11-11, from a creator who went 0 → 38K followers in 4 months)
Run these 5 steps for every video, in order. They sit on top of everything else in this file.
1. **Connect (real numbers first).** Step 2b plus Instagram reels: `getAnalyticsDataByMetrics` with IGRE01, IGRE03, IGRE23 (views), IGRE12 (saves), IGRE21 (shares), IGRE27 (retention %), IGRE30 (skip rate %). Skip rate over ~60% means the hook failed; retention under ~50% means the middle dragged. Write the winners and losers to insights.md before picking topics.
   - Proven winners so far: TikTok "top 50 business schools" (51.8K views, Oct 17), mental-math trick (1.4K), bank CEO pay "$217 million for 5 people" (1.4K), Bekir's own talking "path to investment banking" post (1.1K), EV question (851). Instagram: mental math 18 × 35 (157 views, best reel).
2. **Research (what's viral this week).** Before writing, run 2–3 WebSearches for what's trending in the niche this week (business school rankings, internship season, salary data, big IPOs or deals, viral interview questions). Pick topics where something real just happened, and note the 1–2 trends you used in insights.md.
3. **Hooks (10, ranked).** For each video, write 10 different first-3-second hooks (on-screen text + first spoken line). Score them on: a number in it, curiosity gap, would a 17-year-old stop scrolling, under 8 words. Use #1 as version A and #2 as version B. Keep the 10 in the run log.
4. **Humanizer (sound like Bekir, not AI).** Before posting, rewrite every caption and voice line: short, casual, specific. Cut these on sight: "Let's dive in", "essential", "crucial", "navigate", "journey", "unlock", "In today's world", "Here's the thing", "game-changer", em dashes, three-adjective lists, "Excited to share". Read it out loud: if a college student wouldn't text it to a friend, rewrite it.
5. **Trial reels (Instagram).** Post every new Instagram reel as `instagramData {"type":"TRIAL_REEL", ...}` in two versions: A and B, with different opening hook text (render both). Trial reels only go to non-followers. Two days later, compare the two on views, skip rate and shares (IGRE23/IGRE30/IGRE21). Re-post only the winner as a normal `REEL` on the main feed, with a fresh caption. TikTok has no trial reels, so post version A there and put version B in the next day's queue only if A beats the 7-day median.

## Audience (read first)
Everything is for **people aged 15–30**: high schoolers, college students, new grads. Pick topics they care about and will **comment on**: money, salaries, getting into college, landing internships and first jobs, famous companies and people, "is it worth it?", school rivalries, and things they can rate themselves against. Every post should give people a reason to comment: ask for their score, their pick, their school, their opinion, or a guess before they swipe. Skip dry topics that only bankers care about.

## Video rankings (Bekir, 2026-11-09: carousels felt "low effort", make it more entertaining)
The 4 daily Blue Chip rankings are now **animated videos**, not 2-slide carousels:
- Spec like the Blue Chip spec but for `gen/rankvid.js`: `{key, kicker, hook, sub, title, rows:[[label, value, display, emoji]] (#1 first, 4–6 rows), ask, source}`. Pick a fitting emoji per row (never a logo). Hook = the surprising number/claim; `ask` = a specific comment prompt.
- Render: `node gen/rankvid.js <spec> ../vid/<date>` → `<key>.mp4` (~14s: hook → countdown from last place → mystery #1 → drumroll → reveal with money rain → end card) + `<key>-cover.jpg`. Soundtrack is synthesized by `gen/sfx.py` (original, no licensing). Needs `pip install qrcode numpy --break-system-packages` only for ig.py.
- Check 3 frames (ffmpeg -ss 1 / mid / reveal+1) before posting: nothing cut off, #1 hidden until the reveal.
- TikTok: media = [the mp4 URL], same tiktokData but `autoAddMusic:false`. Instagram: same mp4 as `instagramData {"type":"REEL","showReelOnFeed":true,"isAiGenerated":false}`. Pinterest: `ig.py --pin` on the `-cover.jpg`.
- **Brain teasers and quizzes are videos too** (Bekir: "more like that, videos and pictures"): `node gen/teaservid.js <spec> ../vid/<date>` → `<key>.mp4` (~15s: question pops → 5-second ticking timer ring → TIME'S UP → answer slam → steps one by one → comment prompt → end card) + `<key>-cover.jpg` + `<key>-answer.jpg`. Spec: `{key, label, question (<b>=red), emoji, seconds, options?:[4], correct?:index, answer, steps:[3], ask}`. Open questions use an emoji; multiple-choice uses 4 options (vary the correct letter). Keep the answer under ~22 characters.
- Daily mix: 4 ranking videos + 3 teaser videos (open mental math / estimate / logic) + 3 quiz posts, of which at least 2 are teaservid multiple-choice videos and at most 1 is a carousel (use a "Get creative" format for it). Pinterest pins for teaser videos use `-answer.jpg`.

## Voiced site-demo videos: 3 a day, no more (Bekir, 2026-11-10)
Short screen recordings of the real mnaprep.com on a phone, with hook captions and an AI voiceover. **Exactly 3 per day, never more**, on top of the posts above. They are the only posts with a voice.
- Voices: rotate through all 9 in `gen/sitevid/voices.json` (one per video, then bump `next`). Kokoro TTS: `pip install kokoro-onnx soundfile --break-system-packages`; model files from https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/ (`kokoro-v1.0.onnx`, `voices-v1.0.bin`) saved next to `gen/sitevid/voiceover.py`.
- Make: add a scenario to `gen/sitevid/rec.js` (scripted taps/scrolls with `mark()` times; hides the Netlify badge) → `node rec.js <scen> r_<scen>`, encode `r_<scen>/list.txt` to raw.mp4 (see build.py), add captions to `V` in `build.py` and run it → write a spoken script `[[start, line]]` (casual college-guy voice, numbers spelled the way you say them, "M and A prep dot com") → `python3 voiceover.py <video> <script.json> <voice> <out.mp4>`. Check 3 frames + that the last line ends before the video ends.
- Rotate pages: home/level game, IB pay, Superday test, deals database, recruiting timeline calculator, a school guide ("Going to Ohio State and want IB?"), Rapid Fire/compete, a guide page. Never reuse a scenario two days in a row; every number on screen must be what the site shows.
- Files go in `social/vid/<date>/sitevid-<name>.mp4`. TikTok: autoAddMusic false, isAigc **true** (the voice is AI-generated), commercialContentOwnBrand true. Instagram: same mp4 as REEL with isAiGenerated true. No Pinterest.
- Times: spread them (e.g. ~1pm, ~5pm, ~8:30pm), 45+ min from every other post. Log each as `- <date> <time> sitevid-<name> — [Site voice] <voice>` in posted.md, and **don't count these 3 toward the 10 + 2 targets** in step 2 (match them by those posted.md lines).

## YouTube Shorts: every video goes there too (Bekir connected YouTube, 2026-11-10)
**Only post to the YouTube channel on tiktokshopbk29@gmail.com (the one connected in Metricool, confirmed by Bekir 2026-11-10). Never post to his personal channel (bekirkahook@gmail.com / "Bekir Kahook").**
Every **video** post (ranking videos, teaser/quiz videos, voiced site-demo videos) is also scheduled as a separate Metricool post to YouTube at the same time. Image carousels/decks don't go to YouTube.
- providers [{"network":"youtube"}], media = the same mp4 URL, `youtubeData: {"title": <hook, ≤90 chars, plain words, end with " #shorts">, "type":"short", "privacy":"public", "tags":[3–5 search phrases like "investment banking salary"], "category":"EDUCATION", "madeForKids":false, "isAiGeneratedContent": true only for voiced site-demo videos (AI voice), else false}`.
- `text` = 1–2 plain sentences describing the video for search + "Free at mnaprep.com" + 2–3 hashtags including #shorts. Write it fresh (not the TikTok caption).
- YouTube doesn't need the 45-minute spacing from TikTok posts; it's a different app.

## Always a lead-up slide before a chart (Bekir, 2026-11-10)
Never post a raw chart or table as the first thing people see. Every chart/table post starts with a lead-up "swipe" slide in the style of the viral Big Ten post: skyscraper photo, big uppercase white text in a dark-green rounded box, and a green "—>" box under it. Make it with `node gen/hookslide.js OUT.jpg "CAPTION" [W H]` (1000x1500 for pins, 1080 1920 for TikTok). The caption names the ranking but never gives away #1.
- TikTok/Instagram: table decks (tabledeck.js slide 1) and Blue Chip carousels already open with it; ranking videos open with an animated hook over the photo.
- Pinterest: chart pins are 2-image pins (`pinNewFormat: true`): media = [hook slide, chart pin]. This applies to ranking-video chart pins, table-deck pins and backfill chart pins (bc-*). Brain teaser/quiz answer pins stay single images.

## Table infographic decks (Bekir, 2026-11-10: "2 slide decks like this should be added in")
Modeled on a viral "Big Ten Schools Most Frequently Hired for Finance" post. **2 every day**, on top of the 10 above (12 TikToks a day).
- Format: slide 1 = skyscraper photo + big green rounded caption box ("BEST BIG 10 FINANCE SCHOOLS") + "—>" box; slide 2 = white newspaper-style ranked table (serif title, subtitle, black header row, rank · logo + name · 3 data columns, #1 row highlighted, sources line, mnaprep.com footer bar); slide 3 = mnaprep.com CTA.
- Render: `node gen/tabledeck.js <spec> ../tbl/<date>` (spec example: tbl/2026-11-10/tbl-bschoolpay.json). Exit code 2 = table runs into the sources line: cut rows (8–10 is right) or shorten cells.
- **Logos are allowed in these decks (Bekir, 2026-11-10).** Put them in gen/logos/<domain>.png, fetched with `curl -sL "https://www.google.com/s2/favicons?domain=<domain>&sz=128"`; check the size is at least 48px and it looks right (try the school/company's main domain or a subdomain like stern.nyu.edu); otherwise omit `logo` and the renderer draws an initials badge. Reuse files already in gen/logos.
- Topics: rankings with 3 real numeric/text columns from ONE source read that run: schools (salary, acceptance, placement), companies (market cap, revenue, profit), banks (fees, profit, headcount), CEO/athlete/creator pay, cities (rent vs pay). Mix one school/career table and one company/money table per day. Never invent filler like "strong placement"; every cell must be sourced or plainly factual.
- Instagram: 4:5 carousel copies with ig.py. Pinterest: slide 2 via `ig.py --pin`, board "Wall Street Salaries & Rankings" (schools/pay) or "Banks, Deals & IPOs" (companies/markets). TikTok autoAddMusic true, commercialContentOwnBrand false.
- Spacing: with 12 TikToks, keep them at least 45 minutes apart (Bekir chose tighter spacing over dropping posts).
- Done: tbl-bschoolpay (top b-schools by grad salary, P&Q), tbl-mktcap (most valuable companies, Nov 9 2026), tbl-gradpay (College Scorecard earnings), tbl-banks (biggest US banks by assets).

## Get creative (Bekir, 2026-11-09: "use all the skills you have, don't be lackluster")
Rotate formats every day so the feed never looks the same. Each day, at least 4 different formats across the 10 posts. Ideas (all must stay accurate, sourced where numbers are real):
- **Guess the salary:** 3 jobs, swipe to reveal which pays most (Blue Chip chart reveal).
- **This or that / Would you rather (money edition):** "$100K in NYC or $70K in Columbus?" with the cost-of-living math on the next slide.
- **Rank these:** show 5 logos/names unranked on slide 1, ranked chart on slide 2. "Comment your ranking first."
- **Myth vs fact:** "You need a 4.0 to get into IB" → fact slide. Keep claims verifiable.
- **Red flag / green flag:** interview answers, resume lines, first-job offers.
- **Day in the life (timeline):** analyst / PE associate / trader typical day using the `.tl` timeline block; label as typical, not a specific person.
- **Starter pack / POV:** "POV: you just got your first bonus" with the real average-bonus number; "IB analyst starter pack" as a text list (no logos or real people's images).
- **Countdown hooks:** "5 numbers every finance student should know", revealed one per slide.
- **What $X buys:** what $1,000 invested 10 years ago in a well-known stock is worth now (source every price).
- **Speed rounds:** 3 brain teasers in one post, 5 seconds each.
- **Aesthetic series:** finance-aesthetic cards in a matching set (e.g. a 5-card "money rules" series across the day) so profiles look curated.
Hooks: lead with a number, a dare ("Only 1 slide. Can you solve it?"), or a surprise. Always end with a specific comment prompt (score, pick, school, guess).

## What works (update this as you learn)
- **Bekir, 2026-11-11: business school and finance topics ONLY, and not just money.** No celebrities, actors, musicians, athletes, sports teams or random billionaires. Good topics: hardest business schools to get into (acceptance rates), highest-paying business schools (MBA and undergrad), where MBA grads go (industry share, top employers), pay by job after the MBA, target schools for banks, bank/PE/hedge fund rankings, deals, IPOs, markets, interview questions, finance concepts. This replaces the old "famous names + how much money" recipe below: rankings should still be punchy and surprising, but about schools, firms, careers and markets.
- Bekir's favorite so far: the **bank CEO pay** post. People love **rankings and stats about money and exclusivity**: who gets paid the most, what's hardest to get into, the 1%, record bonuses, elite schools and firms.
- **Less text, quick to digest (Bekir, 2026-11-09):** people want interesting things they get instantly: quantifiable rankings, fast brain teasers, quick tips. Quiz decks 5–6 slides max, one short line per slide, short captions. Cut anything that needs explaining.
- **Copy the winner (Bekir, 2026-11-09: "make posts similar to my most viewed/liked"):** Metricool returns no per-post TikTok stats and TikTok blocks reading the profile, so the best known winner is the bank CEO pay ranking. At least 3 of the 4 daily Blue Chip posts should follow its recipe: famous names + how much money they make/have/earned, a one-number hook ("$9.3 million a day"), "Guess #1 before you swipe", and a surprise at #1 (e.g. 2026-11-09 bc-hfpay). Ideas: highest-paid athletes vs CEOs, richest people under 30, biggest Wall Street bonuses by bank, highest-paid CEOs overall, YouTubers/creators earnings, top PE founders net worth. If Bekir names other top posts, add them here.
- Keep it simple: one clear number per hook, plain words, no jargon. Think "would a 17-year-old get it in 2 seconds?"
- Keep evolving: lean into the formats and topics that get the most views, likes and comments (see step 2b), and try one new angle each day.

## Voiceover on every video (Bekir, 2026-11-10)
rankvid.js and teaservid.js now narrate automatically (Piper TTS, voice en_US-joe-medium, CC0 dataset, so it's safe to use commercially) and the timeline stretches to fit the voice: rankings ~25–28s, teasers ~20–23s. The voice reads the hook, each row ("Number 5, Snowflake's CEO: 101 million"), "And number one is...", the reveal, and the comment question; teasers read the question, "Time's up!", the answer, each step and the question at the end. Music ducks under the voice.
- Setup each run: `pip install piper-tts numpy --break-system-packages`, then download the voice once: `mkdir -p ~/.piper && cd ~/.piper && for f in en_US-joe-medium.onnx en_US-joe-medium.onnx.json; do curl -sL -o $f https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/joe/medium/$f; done`. Never use voices with NC licenses (ryan, lessac, hfc_*).
- Text is auto-converted for speech by gen/vo.js (`$280.8M` -> "280.8 million dollars", `×` -> "times", emoji removed). If a line would read badly, override it with `"vo": {...}` in the spec (rankvid: hook, rows[#1 first], roll, reveal, ask; teaservid: question, up, answer, steps[], ask). Keep hooks short so the video stays under ~30s.

## Videos are not promotional for now (Bekir, 2026-11-10: "don't make them promotional pieces anymore, that will come later")
Applies to every VIDEO post (rankvid/teaservid on TikTok and Instagram) and the pins made from their frames, until Bekir says otherwise:
- No mnaprep.com end card (the generators no longer add one), no "link in bio", "free practice" or site mention in the caption. Just the hook, a comment question and hashtags.
- TikTok `commercialContentOwnBrand: false`.
- Pins from video frames: make them with `python3 gen/pinfit.py pin/<date> <frame>` (no mnaprep.com footer/QR) instead of `ig.py --pin`.
Carousels, table decks, aesthetic pins and college guides keep the rules below.

## Always promote M&A Prep (videos excepted, see above)
Every post must show **mnaprep.com** on its last slide (automatic in all 3 renderers: big "mnaprep.com" card + "🔗 Link in bio"). **Never put a QR code on a TikTok slide**: TikTok's Community Guidelines make content with QR codes ineligible for the For You feed (checked 2026-11-05). The CTA headline rotates automatically by deck key; set `cta`/`ctaHead` in the spec for a custom one.

## Stay out of shadowban territory (read every run)
TikTok pushes down accounts that look automated or repetitive. Every run, make sure:
- **No QR codes** anywhere in the images.
- **Every caption is written fresh.** Never reuse a caption or the same closing line two posts in a row. Rotate the site mention between styles, and skip it entirely on about 1 in 3 posts (the last slide already shows it): "Free practice: link in bio 🔗" · "More like this on mnaprep.com" · "Full guide in bio" · "Train free: mnaprep.com" · none.
- **Rotate hashtags from this pool, 3–5 per post**, never the same set twice in a row: #finance #financetok #wallstreet #investmentbanking #privateequity #moneytok #careertok #collegelife #college #businessschool #stocks #investing #learnontiktok #interviewtips #mentalmath #brainteaser #money #salary #jobs #internship #highschool #studytok #economics #financialliteracy #mergersandacquisitions. Add 1 topic tag (e.g. #goldmansachs) when it fits. Never use a tag you're unsure about.
- **Vary the look and format.** Don't run the same Blue Chip topic type (e.g. two pay rankings) on back-to-back days; mix rankings, records, "vs." comparisons and "what X makes" posts. Quiz posts rotate formats (3-question challenge, single question, "5 mistakes", "explained in 60 seconds"). Vary hooks: number-led, question-led, surprise-led.
- **Vary slide counts** (quiz/tip decks 5–6 slides) and **posting minutes** (never the same minutes two days running; keep 60+ minutes between posts).
- **Never repost** an old deck or reuse old images, even partly.
- **Stay accurate and calm**: no misleading claims, no "guaranteed job/money" promises, no fake numbers, no engagement bait like "like if…/share or…". Comment questions are fine.
- **Keep the AI-content setting accurate**: slides are designed graphics, not AI-generated video, so isAigc stays false; if a run ever uses AI-generated imagery, set it to true.
- If insights.md shows views collapsing (most posts under ~200 views for 3+ days in a row), **pause for 48 hours**, then post just 1 strong original post a day for a week, and note it in insights.md.

## 1. Repo
`git clone --depth 1 https://github.com/bekirkahook-del/MA.git` (if that fails, use the add_repo tool for owner `bekirkahook-del`, repo `MA`, access `push`). Then `cd MA/social/gen && npm ci --no-audit --no-fund`.

## 2. What's already scheduled today
Call Metricool `getScheduledPosts` (brandId 7259200, today 00:00–23:59, timezone America/New_York).
- Blue Chip post = media URLs contain `/social/bc/`. Interview-question post = media URLs contain `/social/oddq/`. Quiz post = everything else.
- Need = target − existing for each type (Blue Chip 4, interview-question 3, quiz/tip 3). Media URLs are rewritten to static.metricool.com once scheduled, so classify existing posts by caption/title. If all are 0, stop: "Nothing needed today."

## 2b. Check engagement (keep it quick)
**First run `python3 gen/stats.py --top`** (added 2026-11-19). It pulls TikTok stats straight from the Metricool API (token is a network secret on this environment), fills the blank 48h columns in punch-log.md, and prints the top/bottom 3 posts by (likes + 3×comments + 2×shares) per view. If it errors (e.g. 401), call the MCP tool below with metrics TKPO01–TKPO10, save its `rows` to a JSON file and run `python3 gen/stats.py --from-json <file> --top`: same matching and filling, still code. It only fills a row when one post is the clear match (hook numbers count most) and leaves unclear rows blank, so never hand-fill them with guesses.
Call Metricool `getAnalyticsDataByMetrics` (brandId 7259200, last 7 days, metrics TKPO02, TKPO05, TKPO07, TKPO08, TKPO09, TKPO10) to get each recent post's views, likes, comments and shares. Rank them by (likes + 3×comments + 2×shares) per view. Note the top 2 and bottom 2 topics/formats, then pick today's topics and hooks to be more like the winners. Add one dated line to `social/insights.md` (e.g. "2026-11-08: CEO pay 4.1k views, best; quiz formats lag"). If Metricool returns no rows (stats sync can lag), skip this and go by the "What works" notes above.

## 3. Pick topics
Read `social/posted.md` (never repeat a topic or deck key) and `social/topics.md` (quiz backlog).

### Quiz posts (M&A Prep style, 7–9 slides)
- Build a spec like `social/2026-11-04/quiz3.spec.json` (follow `gen/README.md`). Strongly prefer the **3-question challenge** format: hook ("3 questions. Can you get all 3 right?") → Q1 Intern → A1 → Q2 Analyst → A2 → Q3 MD 🔥 → A3 → score table (MD/VP/Analyst/Intern) + "Comment your score 👇". Other good formats: single quiz, "5 mistakes", "explained in 60 seconds".
- Topics: DCF, LBO, valuation, M&A math, accounting, IRR. Run every calculation in `node -e` first. The correct answer must not always be the same letter.
- Render: `node render.js <spec> ` → `social/<YYYY-MM-DD>/<key>-NN.jpg`. Exit code 2 = overflow: shorten and re-render.

### "Unexpected interview question" posts (3 every day, keeps things light)
- Inspired by a WSO meme post (1,050 likes): one weird, quick question + a reaction emoji, then the answer. Make 3 per day, each a different kind (mental math, estimate, clock/logic, sneaky finance).
- Good questions: quick mental math (13% of 87, 17 × 24, 15% of 360), clock angles, "how many golf balls fit in a bus" style estimates, sneaky finance ones ("a company has negative EV, what does that mean?"). Run the math in `node -e` first. Never claim a specific bank asked it; the label is generic ("IB SUPERDAY").
- Spec: see `social/oddq/sample.json` (key must start with `oddq-`). Render: `node oddq.js <spec> ../oddq/<YYYY-MM-DD>` → 3 slides, slide 3 is the mnaprep.com CTA automatically (no QR).
- Caption: "No calculator. Comment your answer before you swipe 👇" + hashtags. Follow the caption-variety rules below. Title like "Real interview question 😳". commercialContentOwnBrand true. Its own type: media URLs contain `/social/oddq/` (don't count it as a quiz post). Schedule it in the evening (7–10pm) when people are scrolling.

### Blue Chip posts (2 content slides: building photo + title, then ranked bar chart; plus the auto CTA slide 3)
- TOP 5/6 rankings 15–30 year-olds care about: highest-paying entry-level jobs, highest-paying internships, hardest internships/jobs to get, best business schools, colleges that send the most grads to Wall Street, starting salary by major, what bankers make by age/level, richest people under 35, most valuable brands Gen Z uses (Apple, Nike, Netflix…), biggest IPOs, cities where your salary goes furthest, rent vs pay in big cities, how long to save for a house by city, top stocks over the last 10 years, etc. Comment-bait in the caption: "Which would you pick?", "Did your school make it?", "Guess #1 before you swipe".
- Research with WebSearch, then WebFetch only URLs that came back in search results (typed URLs are blocked). **Every number needs a source you read this run.** Prefer one source per chart. Never guess; skip a topic if data is weak.
- Slide 1 hook: short, surprising, specific (e.g. "Internships that are harder to get than Harvard", "JPMorgan made $15.3 billion in 3 months"). Add a teaser `sub` and a `swipe` line ("Swipe to see #1 →").
- Spec format: see `social/bc/2026-11-05/spec.json` (rows = [label, number, display, highlight?]; negative numbers show red). Render: `node bluechip.js <spec> ../bc/<YYYY-MM-DD>`.

## 4. Publish images
Commit only files under `social/` (including insights.md), then `git push origin HEAD:main` (`git pull --rebase` and retry if rejected). Deploys are skipped for social-only commits. Check one image returns 200 at `https://raw.githubusercontent.com/bekirkahook-del/MA/main/social/...`.

## 4b. Code checks: run before every scheduling call (added 2026-11-19)
- **Pick times with code, not by hand:** `python3 gen/check.py slots <N> --date YYYY-MM-DD --taken <times already scheduled, comma-separated> --yesterday <yesterday's times>`. It returns N times between 12:00 and 23:00 ET, 60+ min apart, no round minutes, none on yesterday's minutes. Weight best-time hours by nudging within those if you like, but keep the gaps.
- **Then check the whole day:** write `day.json` (format at the top of `gen/check.py`: every post for the day, already-scheduled ones with `"existing": true`) and run `python3 gen/check.py day.json`. It enforces daily caps, blackout dates, no-mention windows, the 50/50 picture/video mix, no back-to-back videos, 60-min gaps, 3–5 TikTok / 5–8 IG hashtags from the pool, no repeated caption, closing line or hashtag set, JPG for TikTok photos, no repeated keys (posted.md), near-duplicate topics (last 30 days), ranking style ≠ last one (punch-log.md), video score ≥ 78, banned phrases, and that every number in a caption appears in the post's spec.
- **Any FAIL = fix it before scheduling.** WARNs are judgment calls. When Bekir adds or changes a hard rule here, update `gen/rules.json` in the same commit.

## 5. Schedule (Metricool createScheduledPost, blogId 7259200)
- Times: first call Metricool `getBestTimeToPostByNetwork` (brandId 7259200, socialNetwork "tiktok", today 00:00–23:59, timezone America/New_York). Post every day between **12:00pm and 11:00pm ET** (Bekir's choice, 2026-11-09; this replaces the old after-school-only windows). Spread the 10 posts across that window, still in the future, weighting the highest-scoring best-time hours. Evening slots (7–9:30pm ET) also catch Central and Pacific students after school, so put the strongest post there. Use random-looking minutes (never :00 or :30), keep each post at least 60 minutes from any other post that day, and never put two of the same type back to back. If the run starts late and fewer slots remain, fit what you can 60+ min apart before 11pm and skip the rest. Put the strongest hook in the single best hour.
- info: `autoPublish true, draft false, providers [{"network":"tiktok"}], media = the raw.githubusercontent URLs in slide order, publicationDate {dateTime, timezone:"America/New_York"}, tiktokData {privacyOption:"PUBLIC_TO_EVERYONE", title:<hook, ≤60 chars + 1 emoji>, autoAddMusic:true, photoCoverIndex:0, commercialContentOwnBrand: true for quiz posts / false for Blue Chip, disableComment/Duet/Stitch false, commercialContentThirdParty false, isAigc false}`, plus the other default fields.
- Caption (`text`): 1–2 punchy lines + a question that invites comments (👇) + 3–5 hashtags. Follow the caption-variety rules below.

## 5b. Instagram (@mnaprep, same Metricool brand)
Every TikTok also goes to Instagram as a carousel at the same time (Bekir, 2026-11-09).
- Make 4:5 copies: `python3 gen/ig.py ig/<YYYY-MM-DD> <the post's slide jpgs in order>` (run from social/). It trims the empty bottom and fits each slide into 1080x1350. Commit them with the TikTok images.
- Schedule a separate Metricool post per carousel: providers [{"network":"instagram"}], media = the SHA-pinned raw URLs of the ig/ copies in slide order, `instagramData: {"type":"POST","isAiGenerated":false}`, same publication time as the TikTok version.
- Caption: rewrite for Instagram (don't paste the TikTok caption): 1–2 short lines + a comment question + "Free practice at mnaprep.com (link in bio)" + 5–8 hashtags from the pool.

## Always link the website (Bekir, 2026-11-09; videos excepted since 2026-11-10)
Every post on every platform must point to mnaprep.com: the site's QR code or URL on the image (quiz/Blue Chip/oddq CTA slides, the pin footer) **and/or** the link itself (Pinterest `pinLink`, "mnaprep.com (link in bio)" in TikTok/Instagram captions). No exceptions, including finance-aesthetic pins and stories.

## 5c. Pinterest (account tiktokshopbk29, board "M&A Prep")
One pin per post, same time as the TikTok (Bekir, 2026-11-09).
- Pick the single best slide: the ranking chart (slide 2), the brain teaser's answer slide (slide 2), or the quiz/tip's clearest answer slide. Make it 2:3 with `python3 gen/ig.py --pin pin/<YYYY-MM-DD> <slide.jpg>` (from social/; needs `pip install qrcode --break-system-packages`) and commit it. `--pin` adds a mnaprep.com + QR footer to every pin.
- Metricool post: providers [{"network":"pinterest"}], media = the one SHA-pinned pin URL, `pinterestData: {"boardId":"M&A Prep","pinTitle":<searchable title, ≤100 chars, no emoji>,"pinLink":"https://mnaprep.com/","pinNewFormat":false,"isAiGenerated":false}`, text = 1–2 plain, keyword-rich sentences (Pinterest is search: "starting salary by major", "rule of 72", "investment banking interview questions"). No hashtags needed.
- If the board can't be resolved, skip Pinterest for the run (don't fail the run) and mention it in the summary.

## 5c-2. Pinterest boards, backfill queue and "finance aesthetic" pins
Boards (Bekir creates them on Pinterest; names must match exactly): Wall Street Salaries & Rankings · Banks, Deals & IPOs · Finance Brain Teasers · Investment Banking Interview Questions · DCF, LBO & Valuation Explained · Money Tips for Students · Finance Aesthetic · M&A Prep (catch-all).
- Route each day's pins: Blue Chip pay/school/job rankings → Wall Street Salaries & Rankings; bank/deal/market rankings → Banks, Deals & IPOs; brain teasers → Finance Brain Teasers; interview quizzes → Investment Banking Interview Questions; DCF/LBO/valuation explainers → DCF, LBO & Valuation Explained; money tips → Money Tips for Students. If a board can't be resolved, fall back to "M&A Prep"; if that fails too, skip Pinterest.
- **Backfill:** `social/pin/queue.json` lists ready-made pins (image, board, title, text, link). Every run, schedule up to 8 not-yet-posted items spread 12pm–11pm, set their `"posted": true`, commit.
- **Finance aesthetic (Bekir, 2026-11-09: "doesn't even have to be about the website, just finance vibes with aesthetic pics"):** every day make 5 new cards with `node gen/aesthetic.js <spec> ../pin/aesthetic/<date>` (styles navy, cream, marble, skyline, chart; see pin/aesthetic/2026-11-09.json). Short original lines about money mindset, investing, compounding, Wall Street ambition. Never attribute a quote to a real person; any number must be checked in node. Pin them to "Finance Aesthetic" with `pinLink` https://mnaprep.com/ and "mnaprep.com" at the end of the text. (No Instagram stories: stopped 2026-11-10.)
- Daily Pinterest total: 10 post pins + 5 aesthetic pins + backfill until the queue is empty (that's 10+ a day on every platform).

## 5c-3. "How to get into ___" college guide pins (Bekir, 2026-11-09)
Board: "How to Get Into Business School" (fall back to "M&A Prep" until Bekir creates it). Style reference: Pinterest "How to get into Georgetown" carousels.
- 2 per day: a 7-slide multi-image pin (`pinNewFormat: true`, all 7 images in media) made with `gen/aesthetic.js` from a spec like `pin/college/wharton.json`: cover "How to get into <school>" → the numbers (acceptance rate, average SAT if sourced) → 4–5 concrete steps → recruiting/mnaprep.com slide.
- Pick schools students search for: top undergrad business schools (Wharton, Stern, Ross, McIntire, Dyson, Marshall, Kenan-Flagler, Mendoza, Goizueta, Haas, McCombs, Kelley, Fisher…), plus target schools for Wall Street (Georgetown, Harvard, Columbia, Duke…) and later MBA programs.
- **Bekir, 2026-11-09: the first version "doesn't even explain how to get in."** Each guide must teach the actual process for THAT school, 8 slides: cover → numbers → how you apply there (which app, which school to pick, direct admit or not) → testing policy → the school's real essay prompt(s) quoted with word limits → what that school says it looks for → deadlines/ED options → recruiting/mnaprep.com. Research the school's own admissions pages/blog first (then Common Data Set, student paper, Poets&Quants). See pin/college/wharton.json, ross.json, stern.json.
- Every number must come from a source read that run (school class profile, Common Data Set, or Poets&Quants); name the source on the numbers slide. Never claim to be a certified counselor or admissions officer, never promise admission, and never use school logos, crests or mascots. Steps must be honest, general-but-specific advice (how you apply to that school, course rigor, real business projects, school-specific essay, plan recruiting early).
- Done so far: Wharton, NYU Stern, Michigan Ross (2026-11-10), Georgetown McDonough, UVA McIntire (2026-11-11).

## 5d. Instagram stories: STOPPED
Bekir, 2026-11-10: "Don't post any more stories on insta." Never schedule Instagram stories (type STORY). TikTok stories can't be scheduled through Metricool either.

## 6. Log
Append one line per post to `social/posted.md` (`- YYYY-MM-DD key — [Blue Chip] topic`), commit, push.

## If anything fails
Send ONE SendUserMessage: "TikTok daily run failed: <step> — <exact error>". Don't retry endlessly.

## Cross-promo: every platform points to the others (added 2026-11-11)
One hub: **mnaprep.com/links** (every profile + the site + Discord). Short links: mnaprep.com/youtube, /tiktok, /instagram, /pinterest, /quora, /producthunt, /discord.
| Where | Rule |
|---|---|
| Every profile bio (TikTok, IG, Pinterest, YouTube, Product Hunt, Quora, Discord) | Link = mnaprep.com/links |
| TikTok / IG captions | About 1 in 3 ends with a soft cross-link that rotates: "full breakdown on YouTube (link in bio)", "daily question in our Discord (link in bio)", "free 50-question PDF (link in bio)" |
| YouTube Shorts + long videos | Description footer: "🎮 Train free: mnaprep.com · 💬 Discord: mnaprep.com/discord · 🎵 TikTok: mnaprep.com/tiktok · 📸 IG: mnaprep.com/instagram". Pin a comment pointing to the matching guide page. |
| Weekly long YouTube video | Same week: cut 2–3 Shorts/TikToks from it ("full video on YouTube"), 1 Pinterest pin to the matching guide, and Discord announces it automatically (discord-youtube function) |
| Pinterest pins | Link to the matching guide or tool page, never just the homepage |
| Quora answers | Mention mnaprep.com only when it fits; profile credential links to mnaprep.com/links |
| Emails and site footer | Already link Discord + YouTube + TikTok + IG (done in code) |

## TikTok photo posts must be JPG (2026-11-11)
TikTok rejects PNG carousels ("image/png type is not allowed"). Always convert slides to .jpg (quality 90+) before scheduling TikTok photo posts.

## January 2027 theme
From Jan 1 to Jan 31, pick topics from social/godsquad/growth/january-2027.md and follow its fact rules.

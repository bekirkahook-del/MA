# ZEUS brief, Sun 2026-12-13 (America/New_York)

## Inputs read
- LESSONS (HERMES Dec 12): 6/6 squad videos held (71-90), 0 views. TikTok one-concept fix videos are rising: **cold-email-fix 352**, ebitda-explain 369. KUBRICK owns 6 PM.
- Dec 12 reports. **New rules written into today's specs:**
  1. **1-2 NEW nano-banana reaction stills per video** (ATHENA: a 5-still library can't clear 100; the critic docks repeats on punchlines). Budgeted below and saved to `lib/jake/` so the set grows. Each punchline gets a fresh reaction.
  2. No static stretch: screen recordings start ON the line that names the tool, and a tap ripple or push-in runs every <=1.2 s. Captions moving over a frozen capture still count as static.
  3. Hook/text boxes never over the face: hook box y 300-450 (top band), cards in the lower third only when the face sits in the top half.
  4. Say only what's on screen: "same rank", not "same score".
  5. First-person narration -> "you or me?", not "you or Jake?".
  6. Cuts <= 1.5-1.8 s, push/punch only (no pans that expose edges), source line on cards >= 32 px.
  7. Carry over: 2-3 jokes in the script, one set per video, UI's real verbs, SFX at line ends only, no facing-camera still while VO plays.
- Metricool Dec 13: TikTok 1:00, 4:00, 7:15 PM; IG 1:35, 4:35, 7:50 PM (+ KUBRICK 6 PM when it schedules). **V1 11:00 AM** (2 h clear of TT 1:00 and IG 1:35). **V2 9:20 PM** (TT +2 h 05, IG +1 h 30, best inside the window).

## Budget (account_get_usage 08:5x UTC)
left 88,744; 17.4 days -> (88,744 - 15,000) / 17.4 = **4,228/day: V1 2,960, V2 1,268**. Image gens are at the 50% MCP discount (~229 each; 39 discounted slots left).
- V1: voice ~200 + HeyGen hook <=4 s (~908) + 2 new stills (~458) = ~1,570.
- V2: voice ~220 + 2 new stills (~458) = ~680.

---
## VIDEO 1 (11:00 AM) - DIRECT AD: Networking email generator
Service: https://mnaprep.com/tools/networking-email-generator/ (rotation: Superday test, timeline, mental math -> today networking). Page facts: "Fill this in and get four ready-to-edit messages"; fields: your first name, your school, your year, their first name, their firm, their group or role, how you're connected (They went to my school / Same club or org / Same hometown / No connection), what you're interested in, one specific thing about them; page tip: "Always add one real, specific detail." Only these on screen. No reply-rate claims.
Why this one today: HERMES says the cold-email-fix TikTok is our rising one-concept topic (352 views).
Title (radar 72): **Jake sent a cold email to a banker and got ghosted**
Slug: `gs-cold-email`

### 10 hooks (copygate)
1. 0 replies? I wrote Dear Sir or Madam. Never again? **5/5 WINNER** (VO: "Zero replies. I wrote 'Dear Sir or Madam.'")
2. Cold email, 0 replies. Never again? (5)
3. 0 replies. My cold email was the mistake? (5)
4. My cold email said 'Dear Sir or Madam.' 0 replies? (4)
5. My cold email got 0 replies. Which line killed it? (4)
6. I sent a cold email. Never got a reply. Why? (4)
7. Cold emailing a banker? Read this first. (3)
8. My cold email was 900 words. (2, cut: fake number)
9. Ghosted by a VP. (2)
10. "Hope this finds you well." It didn't. (1)

### 10 jokes (keep 3 = *)
1. * "Dear Sir or Madam. To a guy named Kevin." (scratch, NEW still: Jake cringing at laptop)
2. * "I attached my resume. And my high school transcript. And a selfie." (rimshot, NEW still: Jake facepalm)
3. * "Hope this finds you well. It did not find him at all." (ooh)
4. "My subject line was 'Quick question (urgent!!!)'."
5. "I wrote 'To whom it may concern.' Nobody was concerned."
6. "I cc'd his boss. And his boss's boss."
7. "I signed it 'Best, Jake (future MD)'."
8. "I sent it at 3 AM. With 4 exclamation points."
9. "He opened it. Read receipts are a crime."
10. "My email was so long he needed a table of contents."

### Script (Liam, 1 take, first person; ~31 s, ~76 words)
> Zero replies. I wrote "Dear Sir or Madam." To a guy named Kevin. I attached my resume. And a selfie. Hope this finds you well... it did not find him at all. So now I use the networking email generator on M and A Prep. Fill in your school and his firm. Pick how you're connected. It writes four ready-to-edit messages. Then add one real detail about him. Who are you emailing first? Me? Kevin.
Loop: ends on "Kevin." -> opens "Zero replies."
Truth: only page facts. Jake/Kevin fictional. No reply promises.

### Shot list (dorm-night set; <=1.5-1.8 s per shot; 2 NEW stills)
| # | Words | Shot | Source |
|---|---|---|---|
| 1 | "Zero replies. I wrote Dear Sir or Madam." | HeyGen talking hook <=4 s, dorm hoodie Jake, deadpan-to-wince; hook box y 300-450 | HeyGen ~908 |
| 2 | "To a guy named Kevin." | **NEW** cringe still, scratch at END | nano-banana -> `lib/jake/cringe-laptop-email.jpg` |
| 3 | "I attached my resume." | push | `lib/jake/dozing-phone-glow.jpg` |
| 4 | "And a selfie." | **NEW** facepalm still, rimshot at END | nano-banana -> `lib/jake/facepalm-dorm-night.jpg` |
| 5 | "Hope this finds you well... it did not find him at all." | punch, ooh at END | `lib/jake/buffering-stare-4am.jpg` |
| 6 | "So now I use the networking email generator..." | **screen recording starts on this line** (sitecap.py, 55-60% of frame, tap ripple every <=1.2 s) | 0 |
| 7 | "Fill in your school and his firm. Pick how you're connected." | recording: type school + firm, open "How you're connected" dropdown, pick "They went to my school" | 0 |
| 8 | "It writes four ready-to-edit messages." | recording: click generate, 4 messages appear, push-in | 0 |
| 9 | "Then add one real detail about him." | recording: type into "One specific thing about them"; chip "ADD 1 REAL DETAIL" (page tip) | 0 |
| 10 | "Who are you emailing first? Me? Kevin." | Jake smug at laptop (non-facing) | `lib/jake/closing-laptop-friday.jpg` |
| 11 | last 3 s | CTA card | 0 |
Nano-banana prompts (VISUALS.md; ref `social/vid/2026-12-07/jake-ref.png`, dorm hoodie model as in `lib/jake/buffering-stare-4am.jpg`; 9:16, no text on screen, laptop screen blurred glow only, subject fills 50%, warm desk lamp + cool screen light, dorm room at night):
- `cringe-laptop-email`: "Pixar-style 3D Jake in grey hoodie at a dorm desk at night, leaning back from his laptop, teeth clenched in a full-face cringe, one eye shut, hands half-raised, camera at desk level 3/4 angle."
- `facepalm-dorm-night`: "Pixar-style 3D Jake in grey hoodie, dorm desk at night, slow facepalm with one hand covering eyes, shoulders slumped, laptop glow on his face, close medium shot, slightly high angle."

### Caption
0 replies? I wrote "Dear Sir or Madam." 🫠
M&A Prep's networking email generator: fill in your school and their firm, pick how you're connected, and get 4 ready-to-edit messages. Then add one real detail.
Worst cold email line you've ever sent? 👇
mnaprep.com/?utm_source=<tiktok|facebook>&utm_campaign=gs-cold-email (IG: mnaprep.com, link in bio)
bluechipfinancial / M&A Prep
AI-generated characters. Educational only, not financial advice.
#investmentbanking #networking #coldemail #finance #mnaprep
TikTok commercialContentOwnBrand + isAigc true; IG REEL isAiGenerated true; FB REEL.

---
## VIDEO 2 (9:20 PM) - COLLEGE RANKINGS: the public schools in the top 10
Title (radar 72): **Jake said his state school beat Cornell and got roasted**
Slug: `gs-public-top10`
How we ranked (on-screen): "U.S. News 2027 undergrad business rank. Public universities only. Ties share a rank."
Winner echo: the TikTok 6,845 post was this same U.S. News top-10 list ("5 schools tied at #6"). This is the public-school cut of it.

### Facts (only these on screen)
| Claim | Source |
|---|---|
| Top 10: Wharton 1, MIT 2, Berkeley 3, NYU T-4, Michigan T-4, CMU T-6, Cornell T-6, Indiana T-6, UNC T-6, Texas T-6 | repo `social/tbl/2026-11-14/tbl-usnews.json` (U.S. News 2027 via P&Q); https://poetsandquants.com/2026/09/23/u-s-news-2027-best-undergrad-business-schools-ranking-wharton-reclaims-the-solo-crown/ ; https://www.usnews.com/best-colleges/rankings/business-overall |
| 5 of the top 10 are public universities (Berkeley, Michigan, Indiana, UNC, Texas) | same table; https://e.vnexpress.net/news/news/education/half-of-america-s-10-best-undergraduate-business-schools-are-public-universities-5124461.html |
| Berkeley #3 and Michigan T-4 rank above Cornell (T-6); Indiana, UNC and Texas tie Cornell at T-6 | same table |
| UVA T-12 | P&Q table, re-checked by ATHENA Dec 10 (`2026-12-10/v2/report.md`) |
| Ohio State (Fisher) No. 15 overall, 8th among public universities | https://fisher.osu.edu/about/rankings-statistics |
ATHENA: re-read each against the source before render. Cornell is counted private (the table lists it as a private university); keep "public universities" wording exactly.

### 10 hooks (copygate)
1. 5 public schools beat Ivies? Guess which? **5/5** (not used: "beat Ivies" overstates; Penn is #1)
2. Half the top 10 business schools are public. Never guessed? **5/5 WINNER** (first-frame card; VO opens "Half the top ten business schools are public.")
3. 5 of the top 10 business schools are public. Guess which? (4)
4. Your state school vs Cornell? Guess who wins. (3)
5. State school, top 10? Which ones? (3)
6. Public school, Ivy-level rank? (3)
7. The top 10 has 5 state schools. (2)
8. Tuition says private. Rankings say public. (2, cut: no tuition source)
9. In-state and top 10? (2)
10. Which public business school is #1? (2)

### 10 jokes (keep 3 = *)
1. * "Jake said his state school beat Cornell. Everyone laughed. Two of them actually do." (scratch, NEW still: Jake smug pointing at phone)
2. * "Michigan, tied for fourth. Michigan fans will now say 'first'." (rimshot)
3. * "Indiana, UNC and Texas, all tied with Cornell. Same rank. Way more tailgates." (ooh, NEW still: Jake cheering in dorm)
4. "Public school prices. Private school flex."
5. "Berkeley at three. The Ivies are drafting a strongly worded email."
6. "Ohio State, fifteenth. The rivalry with Michigan continues off the field." (cut: mean-ish, but Ohio State line stays factual)
7. "Five state schools in the top ten. Your guidance counselor owes you an apology."
8. "Cornell tied with three state schools. Ithaca is fine. Ithaca is fine."
9. "Wharton is still number one. Some things never change."
10. "The real ranking: who has the best dining hall." (cut: no source)

### Script (Liam, 1 take; ~32 s, ~78 words)
> Half the top ten business schools are public. Jake said his state school beat Cornell. Everyone laughed. Two of them actually do. U.S. News 2027. Berkeley, number three. Michigan, tied for fourth. Michigan fans will now say "first." Indiana, UNC and Texas, all tied with Cornell at sixth. Same rank. Way more tailgates. Then Virginia at twelve, and Ohio State at fifteen. Is your state school on the list? Find it at M and A Prep dot com.
Loop: "Is your state school on the list?" -> card "Half the top 10 business schools are public."

### Shot list (dorm-night set; every punchline on a fresh reaction; 2 NEW stills)
| # | Words | Shot | Source |
|---|---|---|---|
| 1 | "Half the top ten business schools are public." | Jake at phone, eyes wide (non-facing) + hook card y 300-450 | `lib/jake/panic-closeup-phone.jpg` |
| 2 | "Jake said his state school beat Cornell." | **NEW** smug still: Jake pointing at phone screen, grinning (non-facing) | nano-banana -> `lib/jake/smug-point-phone.jpg` |
| 3 | "Everyone laughed. Two of them actually do." | punch, scratch at END of "do." | `lib/jake/eye-twitch-fake-smile.jpg` |
| 4 | "U.S. News 2027." | title card <=1.5 s in lower third, face clear | `lib/jake/dozing-phone-glow.jpg` |
| 5 | Berkeley #3 | rank card (opaque, typed name, school colors, source >= 32 px) | reaction behind: `lib/jake/buffering-stare-4am.jpg` |
| 6 | Michigan T-4 + "say first" | rank card, rimshot at END | `lib/jake/closing-laptop-friday.jpg` |
| 7 | Indiana, UNC, Texas = Cornell T-6 | stacked 3-row card + "CORNELL T-6" chip | **NEW** cheer still: Jake fist-pump in dorm -> `lib/jake/cheer-dorm-fistpump.jpg`; ooh at END of "tailgates." |
| 8 | Virginia T-12, Ohio State #15 | 2 rank rows | `lib/jake/panic-closeup-phone.jpg` (push) |
| 9 | CTA (~2 s) | "Is your state school on the list? mnaprep.com" -> school pages /<school>-investment-banking/ | 0 |
Nano-banana prompts (same dorm-night hoodie model, ref jake-ref.png, 9:16, no text, phone screen blurred glow only):
- `smug-point-phone`: "Pixar-style 3D Jake in grey hoodie on a dorm bed at night, holding phone out and pointing at it with a smug grin, eyebrows raised, medium close-up, warm lamp light."
- `cheer-dorm-fistpump`: "Pixar-style 3D Jake in grey hoodie standing in a dorm room at night, big two-arm fist pump, mouth open in a cheer, string lights behind, medium shot, low angle."

### Caption
Half the top 10 business schools are public. Guess which? 👀
U.S. News 2027 undergrad business: Berkeley #3, Michigan T-4, Indiana, UNC and Texas T-6 (tied with Cornell). Then UVA T-12, Ohio State #15. Ties share a rank.
Is your state school on the list? 👇
Sources: U.S. News 2027 via Poets&Quants (Sept 2026); Ohio State Fisher
mnaprep.com/?utm_source=<tiktok|facebook>&utm_campaign=gs-public-top10 (IG: link in bio)
bluechipfinancial / M&A Prep
AI-generated characters. Educational only, not financial advice.
#collegerankings #businessschool #stateschool #finance #mnaprep

## Repeat check
posted.md: Nov 14 table deck (full top 10) and the TT "5 tied at #6" winner use this list; today is the public-only cut with a new hook (sequel of our best format, allowed by README "GOAL"). The networking ad is new (a Dec 11+ cold-email carousel is a different format).

## vstudio plan (ZEUS dry run, estimated word timings; directors record the real vo.mp3 + words.json)
- V1: plan OK, ~27 s, 10 shots (anchor fix: "writes" so "it did not find him" isn't taken for "It writes"). Directors: shot 4 (Hope this finds you well..., ~3.8 s) and the last still (~3.9 s incl. CTA) need a second framing each (punch -> push or a 2nd dorm still). Recordings run 10.6-23 s: keep a visible action every <=1.2 s.
- V2: plan OK, ~30 s, 9 shots. Directors: shots 0, 1, 2, 5, 6, 7, 8 run past 1.8 s at the estimated pace, so alternate push/punch framings or split with the other new still so no framing holds > 1.5-1.8 s.
- Credits planned: V1 ~1,570 (<= 2,960), V2 ~680 (<= 1,268). The 4 new stills go into `lib/jake/` for tomorrow.

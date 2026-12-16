# College RANKED series (every 3 days, Bekir Dec 14, 2026: "every 3 days post a college rating video like u did a while ago")

Format (Bekir, Dec 14: "with jake as the presentator", "like before", "animated") = the Big East one: animated Pixar Jake presents, talking on screen, with broadcast rank cards. Model: social/vid/2026-12-07/bigeast/liam/spec.json (vstudio). Jake talk shots = free `type: talk` shots (lips.py + LatentSync) on an owned Jake still; NO HeyGen (1,515 credits). Voice = ElevenLabs Liam, 1 take, script <= 300 chars, spoken numbers ("number twelve"). Every rank on a typed vstudio card (never AI-drawn). AI labels on (isAigc / isAiGenerated).
Graphics-only punch.js versions (social/gen/punch/punch.js) are a fallback only if the Jake build fails QA twice. Log each in social/posted.md.

Rules
- **OPEN ON JAKE + COMMENT "PREP" (Bekir, Dec 14, 2026).** "people like to see the video start with a view of jake": frame 1 of every video is Jake's face, big and clear (vstudio shot `zoom: [1.8, 1.0, <face_y>, 1.3]` on the first talk/still shot, or a Jake close-up first shot); never open on scenery. "prompt people to interact, like comment prep for the course details": the end card says `Comment "PREP" for the course` + mnaprep.com, the caption has "Comment PREP for the IB interview course details (free to start).", and IG/FB firstCommentText answers it ("Commented PREP? Here are the course details: mnaprep.com/?utm_... (free to start)"). TikTok has no first comment via Metricool, so its caption carries the link. No emoji on video cards (the font draws them as boxes).
- Data: U.S. News 2027 Best Undergraduate Business Programs (via Poets&Quants, Sept 2026) unless the episode says otherwise. Every rank re-checked against a source URL saved in the spec's `source`. No source = cut the row. Ties say "T-".
- 5 rows (#1 last = biggest reveal), hook = conflict or number-first, copygate 5/5, one light roast line per school max (DAILY.md humor rule), ask for the viewer's school in the caption.
- Rotate style (neon / terminal / paper / glow), never the same as last time.
- Post 8:30 PM ET (9:20 PM if 8:30 is taken) on TikTok + Instagram REEL + Facebook REEL (Metricool brand 7259200), video hosted at a commit-pinned raw.githubusercontent.com URL. Keep "Source:" on screen.
- Skip if a RANKED video for the same conference already posted.

Done: Big Ten (Nov), Big 12 (Nov 26), old Pac-12 (Nov 28), Big East (Dec 8), ACC (Dec 14 8:30 PM ET, Jake presenter: TikTok 467020363, IG Reel 467020519, FB Reel 467021579; graphics draft 466893133 stays held), Ivy League (Dec 15 9:20/9:30 PM ET by ATHENA v2, Wharton #1 + Cornell T-6, 6 Ivies not on the list: TikTok 470452615, IG Reel 470454769, FB Reel 470454796; KUBRICK's Dec 16 Ivy build skipped as a duplicate)
In progress: SEC (script drafted + data pulled Dec 16: social/vid/2026-12-19/sec-ranked/; due Dec 19, 8:30 PM ET)
Queue (next first): SEC, Big Ten 2.0 (biggest movers), Mountain West, Patriot League, Atlantic 10, American, Big Ten vs SEC head-to-head, Top 5 public schools, Top 5 private, Best value (in-state tuition vs rank)

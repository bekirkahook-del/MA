# Student creator partner codes (Dec 18, 2026)

## The offer (same terms as arjun50 / kenzo50)
- Each creator gets their own code, e.g. `jamari50`.
- Their followers get 50% off the first month of Pro Monthly. The free tier stays free.
- The creator earns $2.50 for each new paying member who uses the code. Payouts are held 7 days to cover refunds.
- They get their own partner dashboard at mnaprep.com/partner/.
- A code is only created once the creator says yes: add it to `netlify/functions/_lib/partner.mjs`, `js/rewards.js`, and a test.

## Who to contact first (public business email on their profile)
| # | Creator | Platform | Followers (Dec 18) | Why | Contact |
|---|---|---|---|---|---|
| 1 | Jamari Myers | TikTok @jamari.myers | 3.7K | Brown '27, JPM summer analyst; IB recruiting tips | contact@jamarimyers.com |
| 2 | Bryan | TikTok @quantbryan | 23.0K | IB recruiting guides | info.quantbryan@gmail.com |
| 3 | Maddox Oliver | TikTok @maddox.oliver14 | 8.2K | "Road to Internship" series | maddoxoliver20@gmail.com |
| 4 | No Cap Finance | TikTok @nocap.finance | 52.3K | Interviews student IB interns | info@nocapfinance.com |
| 5 | Steph | TikTok @buysidesteph | 15.1K | Summer analyst and finance-career life | contact.steph.tiktok@gmail.com |
| 6 | Cameron Galbraith | YouTube + TikTok @galbra1th | 20.1K YT | Ex-JPM; student career videos | passionfroot.me/galbra1th (booking page) |

## DM only (no public email)
Ellie Glantz @young_invested (5.5K), Bryanna Samuels @bryannasamuels (6.5K), Mike @theregomxke2 (12.8K), Sofia Donnelly @careerwithsofia (7.5K).

## Left out
- @tyfinancial: promotes a paid modeling-course affiliate.
- @julietmackayy: graduated 2020, represented by an agency, left IB in 2025.
- @mattshi1: mostly comedy.
- @financeguide111: may no longer be active.
- @fitfinancebro: couldn't confirm the contact email.

## Email template (Dec 28: their reason first, no link, one yes/no question)
Open with the lead's own `opener` from state/targets.json. If the first line would fit any other creator, it is not ready. Example of the shape:

Subject: your followers' IB questions

Hi Emily,

On November 4 you told people to send you their investment banking questions. I built something that lets them practice the answers.

I'm Bekir, a finance student at Ohio State. M&A Prep is a game-style way to practice technicals, mental math and Superdays, free to start. Sophomores start interviewing for Summer 2028 in January.

Want your own code? Your followers get 50% off their first month of Pro, and you earn $2.50 for each new paying member. No contract, no posting schedule.

Bekir
M&A Prep
(+ the opt-out line and mailing address the gate asks for)

## Sent Dec 18 (batch 1, from bekirkahook@gmail.com)
jamari50, quantbryan50, maddox50, nocap50, steph50. Replies: none yet.

## Batch 2 sent Dec 18
| Who | Contact | Code offered |
|---|---|---|
| @financeforidiots (Will) | willrushing05@gmail.com | ffi50 |
| Angie @angies_listt | angie@undercurrent.net | angie50 |
| Becca Foggia @becca_foggia | rebeccafoggia@gmail.com | becca50 |
| Rutgers LIBOR (club) | rulibor@gmail.com | libor50 + free club leaderboard |
| UMass IB Club | IsenbergIBClub@gmail.com | umassib50 + club leaderboard |
| Fordham IB Society | fordhamibs@gmail.com | fordhamibs50 + club leaderboard |
| UChicago UIBG | uibguchicago@gmail.com | uibg50 + club leaderboard |
| Triton IB (UCSD) | tib@ucsd.edu | tritonib50 + club leaderboard |

Not emailed: personal student emails found only on LinkedIn (Owen Yin, Tabera Fall, Ananya Taggarse), inactive or management-run channels (Aaron Yao, maggy), DM-only (@arramalek, @thebizbish).
On a yes: python tools/add_partner.py <code> "<Name>", run tests, deploy, and point them to mnaprep.com/partner/.

## Replies
- 2026-12-19 Jamari Myers: yes. Account made Dec 20, comp Pro granted. `jamari50` staged Dec 20 (`effef833`), LIVE Dec 21 4:04 AM ET deploy (verified in rewards.js). Code + dashboard link NOT sent yet: OUTREACH run sends it Mon 12:03 PM.
- Jamari: code sent 2026-12-21 (jamari50 + terms + dashboard link, same thread).

## Batch 3 candidates (ARTEMIS Dec 21)
Not emailed. Each email was seen word for word on the source URL. Followers are only listed where the source page shows them. Ranked best fit first.

| Creator | Platform | Followers | Specific detail | Contact | Source URL |
|---|---|---|---|---|---|
| Oba Ajayi @obatried | Instagram + TikTok | 30K (Instagram, per his site) | Career/money videos for 18-26 year olds; site links his "Blackstone interview question" reel and "three projects that replace finance experience"; ex-Goldman intern, Stanford GSB deferred admit | partnerships@obatried.com | https://obatried.com/ |
| Pete's Life @peteslife4 | TikTok | 22.5K | 22yo analyst (Australia) posting IB technicals: "Term loan (TLA) vs bond?" and a series on how NWC affects a deal at completion (Oct-Nov 2026) | auroxandco@gmail.com (his Aurox&Co inquiries email) | https://tokgauge.com/@peteslife4 |
| The Pulse (Pete) | Newsletter (beehiiv) + LinkedIn | 8,705 (LinkedIn) | Weekly app tracker; issue #184 (Dec 6, 2026) "Biggest SA 2028 Banking Update": 14 banks + 5 buyside firms opened SA 2028 apps that week. Note: promotes paid buy-side LBO case pack | pete@thepulseprep.com | https://linkedin.com/company/thepulserecruiting |
| Avery Duong @avery.duong | TikTok | 8.6K | USC junior, bio "Making Finance less scary"; video telling USC students to take FBE 499 (finance class with guest speakers + alumni network). Some videos are Vietnamese student-life | ngocanhduong1104@gmail.com | https://www.optell.com/en/tiktok-kol/avery%20duong-v2_3e6a20fab82836f0d038946f/ |
| Thomas Higadere @finance.thomas | TikTok | 115,328 | HEC Paris, Sales & Trading; bio "Follow to break into finance". Likely French-language audience | Thomas.financee@gmail.com | https://gondola.cc/finance.thomas |
| The Career Blueprint (Luis Chavez) | YouTube @The.Career.Blueprint + LinkedIn | 15 (LinkedIn page) | First-gen finance student at Catholic U (Busch School); weekly interviews, Ep 1 "From The Busch School to Barclays". Season finale Ep 14 was Sep 2, 2026, so may be on break | chavezl@cua.edu | https://linkedin.com/company/thecareerblueprint-series |
| Trinity SMF Podcast (Matthew Barnes) | Podcast + YouTube | unknown (fund says 2,000+ student members) | Host is an incoming J.P. Morgan IB summer analyst; recent episode with Conor Hillery, J.P. Morgan Co-CEO EMEA. Ireland, student-fund podcast (club-adjacent) | mabarnes@tcd.ie | https://podcasts.apple.com/ie/podcast/trinity-smf-podcast/id1534318333 |
| LevFin Lab | Newsletter (beehiiv) + LinkedIn | unknown | London credit banker writing for students/juniors; issue #9 "High Yield Bond Primer" and #10 "Debt Docs Decoded". Last issue around summer 2026 | levfinlab@gmail.com | https://levfin-lab.beehiiv.com/authors |
| getCAREERcurious (Marita McCahill; student host Nolan Hollis) | YouTube + podcast | unknown | Video "I Asked a $56 Billion Banker How to Break Into Investment Banking" (Apr 2026), hosted by a Miami U junior finance major. Weak fit: general careers, audience includes high schoolers, Marita also coaches | marita@getcareercurious.com | https://linkedin.com/in/maritamccahill |

Left out this batch: IB Mason (paid IB coaching), CareerXL (paid coaching), rareliquid / Peter Su / Afzal Hussein / Financeable (paid courses or programs, or too big), Prep St. Insider (no issue since Feb 2026, and sells a paid community), Investment Banking Insights podcast (last episode Jul 2025), Dawgs Talking Deals (last episode Aug 2024), Finance Focused (last episode Mar 2026), Sarah Sivan (inactive), simplytk (a competing free prep tool), @emmieedit and @julietmackayy (agency-managed), PE FunCast (PE firm podcast, not for students), The Sapphire Letter (no email published).

## Batch 3 sent Dec 21 (no-link, gate PASS, ~4 min apart)
oba50 (Oba Ajayi), pete50 (Pete's Life), thomas50 (Thomas Higadere), avery50 (Avery Duong). Held: The Pulse (sells a paid case pack), Career Blueprint + LevFin Lab (possibly inactive), Trinity SMF (club, paused), getCAREERcurious (weak fit). Bumps due Dec 28+ (batch 1/2 bumps due Thu Dec 24).
- 2026-12-22 Pete (@peteslife4): declined ("I only do fixed fee"). No bump.
- 2026-12-22 Jamari: /partner/ says his account (jamarim03@gmail.com, LinkedIn sign-in, uid d7e9af49…) isn't linked to a code. Fix = docs row partner_owner/jamari50 {"uids":["d7e9af49-6fc5-46ec-9aa1-1cb8351c9c6e"]} (same shape as arjun50/kenzo50). The insert was held for Bekir's OK; reply to Jamari once the row exists.

## Batch 4 candidates (ARTEMIS Dec 22)
Not emailed. Each email was seen word for word on the source URL (fetched Dec 22). Followers only where a fetched page or TikTok's own profile data shows them. Checked against sent.json, outreach-sent.json and outreach-suppressed.json: no matches. Ranked best fit first.

| Creator | Platform | Followers | Specific detail | Contact | Source URL |
|---|---|---|---|---|---|
| Jack Bretthauer @jack.talks.finance | TikTok (+ newsletter jacktalksfinance.com) | 24.3K (TikTok profile, Dec 22); 20.6K on source page (Nov 16) | Iona University student, NYC; daily finance-student videos this week: "5 ways to stand out in interviews", "5 things to do over winter break as a finance student", "Finance jobs with the best exit opportunities" (Dec 21-22). Also posts stock-market news (Nvidia earnings) | jmbretthauer34@gmail.com | https://tokgauge.com/@jack.talks.finance |
| Anna @realtalkwithanna | TikTok | 7.3K (TikTok profile, Dec 22); 6.0K on source page | Seattle finance grad; "Summer 2027 Internships" video (Amazon Operations Finance Rotational Program, Jun 2026, 88K views), HireVue/interview tips (Dec 5), Excel tips (Dec 10). Linktree is discount/referral links, no paid course | annas.inbusiness@gmail.com | https://overshot.io/creators/realtalkwithanna |
| Jay Singh @jayscollegeadvice | TikTok | 12.6K (TikTok profile, Dec 22) | NJ college senior; "Ranking college majors on ROI" (3.8M views, Sep 2026); Dec 18 "Sophomore business majors: 3 things to do over winter break... resume done before January". Broader careers audience (also ranks trades); does paid UGC for career apps | Jaystedtalk@gmail.com | https://ninefolio.com/jaystedtalk |
| Yaw @tradewith_yaw (Desk Ready) | TikTok + newsletter | 3,145 (his media kit, Nov 24) | UK: breaking into trading/hedge funds/AM; runs Desk Ready, a free community (200+ members) + The Desk Ready Weekly. UK audience, and his media kit quotes paid rates (not "paid only") | Yawbis98@gmail.com | https://staydeskready.com/media-kit |
| Jack Valor @jackxvalor | TikTok | 8.3K (TikTok profile, Dec 22); 5.8K on source page | Passed all 4 CPA exams in under a year; "Ranking college business majors" (2.5M views, Jul 2026); Dec 16 "starting your career in audit is one of the most underrated ways". Weak fit: accounting/CPA + fitness, Linktree has a 1:1 coaching application | jackvalorofficial@gmail.com | https://overshot.io/creators/jackxvalor |

Left out this batch: Chase Enloe (sells finance placement coaching), Wall Street Edge, Nico Schwarz @bankwithnico, Tim @tim.cookd, Korean Consultant / CaseBuddy, Pietro Conte ($499 coaching calls) (all coaching sellers); IB Mason (already left out); Yeah.Finance (audience 15-19, own community); SuperdayReps (competing prep tool); High School to Wall Street podcast (minor hosts); Trojan Investing Playbook (club podcast, clubs paused); The Diasti Podcast (not finance-careers); Timmy Bronaugh, Gawvestor, Hana Elster, lucerum (lifestyle/investing, not careers); Iyanu @kingkukuu (no email found).

## Batch 4 sent Dec 22 (no-link, gate PASS, ~4 min apart)
jack50 (Jack Bretthauer), anna50 (Anna @realtalkwithanna), jay50 (Jay Singh). Held: Yaw (UK audience), Jack Valor (accounting/fitness, sells coaching).
- 2026-12-22 8:28 PM ET: partner_owner/jamari50 row ADDED (uids: Jamari's account). NEXT OUTREACH RUN (in window): reply ONCE in his thread that his account is now linked, so /partner/ should open his dashboard after he signs in with LinkedIn (jamarim03@gmail.com). Then mark "Jamari: link fixed + told <date>".
- Jamari: link fixed + told 2026-12-22 8:30 PM ET (Bekir said send). CORRECTED Dec 31: that reply skipped two of the questions asked (is Pro on the account, is every sign-up tracked), and posting is on hold until they are answered. Checked in the database Dec 31: one account, linked, Pro active to Jan 19, 0 sign-ups through any partner link so far. Reply drafted for Bekir to send; don't send a second one.
- 2026-12-22 Jay Singh: "No thanks" -> suppressed.
- 2026-12-23 Anna Burns (@realtalkwithanna): YES ("open to partnering"; "the code you sent before works"). Bekir is replying in the thread himself (sent her the site, said premium access comes on sign-up). `anna50` added on staging `ccd6dc03` (partner tests 6/6). Still to do: once it's deployed and she signs up (annas.inbusiness@gmail.com, no account yet as of Dec 23), add a partner_owner/anna50 row with her uid, grant comp Pro, then reply once with the code + dashboard.

## Batch 5 candidates (ARTEMIS Dec 23)
Not emailed. Each email was seen word for word on the source URL (fetched Dec 23). Followers only where a fetched page shows them. Checked against creator-partners.md, state/sent.json, state/suppressed.json, tools/bots/state/outreach-sent.json and outreach-suppressed.json: no matches. All four are general early-career creators (internships, networking) rather than IB-only; no strong IB-specific student creator with a published email turned up this run. Ranked best fit first.

| Creator | Platform | Followers | Specific detail | Contact | Source URL |
|---|---|---|---|---|---|
| Emily Krupicka @emilyekru | TikTok + Instagram (+ LinkedIn) | 19.2K TikTok (source page); LinkedIn says 60K+ across platforms | Dallas "Gen Z Careers" creator, bio "Students, Career, Finance, Lifestyle". Videos: "Capital One Internships" (170.5K views), Instagram reel "Summer 2027 Internships OPEN NOW! Fully Remote + Paid" (1.3M views), LinkedIn business-cards tutorial (Dec 1, 2026). Going to CES Jan 2027 on a media pass. Does brand deals (Jobright, AWS, Sallie Mae); no course | emilyekru@gmail.com | https://overshot.io/creators/emilyekru |
| Taylor Falls @tipswithtaylorf | LinkedIn + TikTok | 66,447 (LinkedIn) | "Your big sister for anything professional development related"; Alabama business grad, Program Manager at Adobe, MLT MBA Prep Fellow applying to business school. Posts internship tips, e.g. Nov 9, 2026 post on companies that don't pay interns; Nov 4 AFROTECH networking tips. Not finance-specific | tipswithtaylorf@gmail.com | https://linkedin.com/in/taylor-falls- |
| workafterclass (twins) @workafterclass | TikTok | 6.3K (source page) | "Land the internship. Get paid. Build the life." STEM twin + finance twin, DMV. Video on Bank of America's Student Leaders program (apps Dec 14 - Feb 15) and "12 paid internships, one every semester" tips. Note: sells $9-$25 Notion templates (not coaching) | workafterclass@gmail.com | https://www.optell.com/en/tiktok-kol/workafterclass%20%7C%20early%20career-v2_e25b1238d639c888ecc62048/ |
| Kelechi Nwaozuzu @thekelechinwaozuzu | TikTok + Instagram + LinkedIn | 8.4K TikTok (source page) | Georgia Tech senior (IT Mgmt + CS), MLT fellow, ex-Accenture consulting intern; "Landing Your First Internship" series and an 11-part AFROTECH interview series posting Dec 2026. Weakest fit: tech/consulting, not finance; sold a $10 Google Sheets tracker | knwaozuzu@gmail.com | https://www.optell.com/en/tiktok-kol/kelechi%20%7C%20college%20%26%20career-v2_f865c8f8c1a38a6c6ac04f84/ |

Left out this batch: Matt Huang (214K YouTube subs, runs a LinkedIn ghostwriting agency), Hannah Zhang @itshannahzhang (300K Instagram; pivoted to creator-business content), Eileen Yang (132.7K, tech/marketing/UGC, mostly lifestyle), Avalon Fenster @internshipgirl (159.7K, over cap), Elise Monsanto @emliseee (no post since Mar 2026), @dylanfinancetalks (no post since Sep 2025), @financewjosh (personal finance/credit cards, not careers), @imellagonzales (tech, agency email), Will Harper (email only on LinkedIn, no content seen), The Side Door / Morgan Lipman (LinkedIn DM only), Dollars and Degrees podcast (no episode since Nov 2025), Investment Banking Insights (still inactive), Luca Chigbo + Seun Winde (UK), Vaana Dune (Germany), Lindsie Williams (accounting/fashion, no email found), Pretus (competing IB prep tool), Chase Enloe / CareerXL / rareliquid / IB Mason / Banking Accelerator (coaching sellers), @tyfinancial and @bryannasamuels (already left out / DM only).

## Batch 5 sent Dec 23 (hook-first per GROUNDRULES #3, gate PASS)
emily50 (Emily Krupicka), wac50 (workafterclass). Held: Taylor Falls (not finance), Kelechi (tech/consulting).

## Batch 6 candidates (ORION Dec 28, not emailed)
In the book, proven: Gary Guo @thegaryguo (US-side fit is weaker: the show is about interns in China), Annette @annettewrk, Cole Jones @realcolejones (agency email, may ask for a fixed fee), Debby @debbydarez.
Held: realpvo @realpvo (2K) pushed AskStanley, a rival AI interview prep, on Sep 22; look again after Jan 20, 2027 (120 days). Vinny Hale stays out: Wall Street Prep discount on his link page.
DM only (no email seen): @centsbyanand, Mason Goodwyn @MasonGoodwyn (10.3K YouTube, Wake Forest grad), @aary480 (Summer 2028 timeline clips), @ab_finance_, @chief.analyst.
Left out: @groundfloorrealestate (sells a $10/month student prep tool), @ib.mason (coaching), @thepulseprep (paid prep), @deaz_nunoo (own major-picking site), @jack_boudreau_ and @chrxjohns (no finance interview content), @joannaleachen (now law school content), @alexisliketexas (no finance posts lately), @therealcalebkawano (sells his own quant prep app), @financefriendhq ($149 course), @juniormarkets, @chase_enloe, @elitecareersstrategy (coaching), @your_finance_brother (531K, talent agency).
Podcast feeds and YouTube About pages gave 1 fit from hundreds of shows and channels: skip them, use `find-creators.mjs`.
- 2026-12-28 workafterclass (Ashleigh & Kristine): no codes/commission; open to a PAID sponsored video (media kit workafterclass.com/media-kit). Held: no paid slot without a Plutus PASS.

## Batch 7 candidates (lead desk Dec 29, proven, not emailed yet)
In the book, ready: The Pulse, Chari Career Hub @charicareerhub, Zawadi @iiamzawadi, Summer @lifewithsummeranisa (all three post internships for college students), Babette @itsbabette, Paulina Ferrari @paulinarari, Gavin @btygavin, Bryan @bryansjtalk, Emeka @meeksdaily, Dana Grace @danagrace718. Wait until Jan 5: Rock The Street, Wall Street; Greenwood Project (nonprofits, holiday week).
The Pulse was held twice (sells a case pack, coaching). Reversed: its Dec 27 issue tells readers to use AI for basic technicals and people for the last stretch, and it has run no rival ad since Aug 11. If they say no because we compete, coaching sellers stay out for good.
Held, UK audience: @rafalatief_, @koreanliger, @michelleafua, @girlsgocorporate, @james.corporate (our recruiting content is US).
Held, link page would not open: Kelly @kellycareermode (ex BCG and Goldman interviewer), Sab @thesabway (banking to Columbia MBA). Left out: @allthingshammy (Wharton MBA, leaving tech), @baileystokk (personal finance). Held, not finance enough: @shonathann (product management), @jamie.scottt (Big 4, Ottawa).

## Campus ambassadors (self-serve)
- Students apply at mnaprep.com/ambassadors/ (linked from the School league card). Same terms as creator codes.
- Applications land in Supabase `docs` with `col='ambassador_apps'` (status "new"). Nothing is created and nothing is emailed until the owner clicks.
- To approve: mnaprep.com/partner/admin/ (owner sign-in). The code is a normal database code (`partner_def`), live at checkout at once, and the applicant is emailed a one-time claim link. The link is also shown on the page once, in case the email fails.
- The same page adds a code for a creator who said yes, and turns database codes off and on. "Off" there = `paused:true`: no new checkouts, money already owed still pays out. (`off:true` is the hard stop: nothing pays.)
- Events: amb_view, amb_apply.

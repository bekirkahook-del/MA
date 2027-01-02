#!/usr/bin/env python3
"""Firm pages: McKinsey, BCG, Bain and the Big 4 (Dec 22, 2026; refreshed January 2, 2027). Built by career_build.py.

Every date and pay figure comes from the page named in that guide's Sources. Case and drill
numbers are invented examples; they are computed below so the worked answers cannot drift.
"""
from careerkit import a, card, mail, ol, openings, p, problem, qa, script_block, sources, tbl, ul

# ---------------------------------------------------------------- sources used on more than one page
HARV = ("Harvard career services, consulting deadlines for 2026", "https://careerservices.fas.harvard.edu/blog/2026/06/11/consulting-application-deadlines/")
BLOOM = ("Bloomberg, McKinsey and Bain rush to hire interns before big banks (Feb 2026)", "https://news.bgov.com/banking-law/mckinsey-bain-rush-to-hire-college-interns-before-big-banks-do")
NASBA = ("NASBA, new CPA licensure pathways", "https://nasba.org/blog/2025/12/23/new-cpa-licensure-pathways-and-cpa-mobility/")
PQ = ("Poets&Quants, MBB is recruiting earlier (Dec 14, 2026)", "https://poetsandquants.com/2026/12/14/mbb-is-recruiting-earlier-what-does-that-mean-for-the-mba/", "last two years of deadlines")
NASMAP = ("NASBA, state by state pathway list", "https://nasba.org/licensure/pathways/")

# ---------------------------------------------------------------- arithmetic
wk = lambda annual: f"${annual / 52:,.0f}"          # annualized pay to a week, before tax
hr = lambda rate: f"${rate * 40:,.0f}"              # hourly pay to a 40-hour week, before tax
MCK_WEEK, BAIN_WEEK = wk(108_000), wk(9_000 * 12)
assert MCK_WEEK == BAIN_WEEK == "$2,077"
assert (wk(74_000), wk(100_000)) == ("$1,423", "$1,923")
assert (hr(29.25), hr(48)) == ("$1,170", "$1,920")
assert (hr(25), hr(28), hr(32)) == ("$1,000", "$1,120", "$1,280")
assert (hr(40), hr(53)) == ("$1,600", "$2,120")
assert (wk(78_000), wk(95_000)) == ("$1,500", "$1,827") and round(2_200 / 42_000 * 100) == 5
assert (hr(45), hr(36), hr(48.08), hr(50.48)) == ("$1,800", "$1,440", "$1,923", "$2,019")

# McKinsey example: 40 gyms, members pay $45 a month, $6 a month to serve, $1.0M fixed cost per gym a year
gym = lambda members, price, gyms: members * (price - 6) * 12 / 1e6 - gyms * 1.0
G0, G1 = gym(100_000, 45, 40), gym(90_000, 45, 40)
G2, G3 = gym(86_400, 48, 40), gym(87_000, 45, 36)
assert [round(x, 2) for x in (G0, G1, G2, G3)] == [6.8, 2.12, 3.55, 4.72]
assert round((G0 - G1) / G0 * 100) == 69

# BCG example: EV charger, $12,000 installed, 20 kWh a session, 30 cents margin per kWh, 360 days
charger = lambda sessions: sessions * 20 * 0.30 * 360
assert (round(charger(3)), round(charger(1))) == (6480, 2160)
assert (round(12_000 / charger(3), 2), round(12_000 / charger(1), 1)) == (1.85, 5.6)
assert round(12_000 / 3 / 360 / 6, 2) == 1.85
# BCG table drill: revenue and cost by region ($M)
REG = {"North": (120, 102), "South": (80, 60), "West": (50, 45)}
assert {k: round((r - c) / r * 100) for k, (r, c) in REG.items()} == {"North": 15, "South": 25, "West": 10}
assert sum(r - c for r, c in REG.values()) == 43 and round(43 / 250 * 100, 1) == 17.2

# Bain example: 400,000 bags a year, $30 price, $18 cost, subscription 10% off, 25% more bags
assert (400_000 * 12, 500_000 * (27 - 18)) == (4_800_000, 4_500_000)
assert round((12 / 9 - 1) * 100) == 33
assert (240 * .15, 36 / .45, 1250 * 48, round(7 / 8 * 100, 1), round(1.1 * .9, 2)) == (36, 80, 60000, 87.5, .99)
assert 60_000_000 * .02 * 25 == 30_000_000

# PwC example: quality of earnings
QOE = 10.0 + 0.8 - 0.5 - 0.6 - 0.7
assert round(QOE, 1) == 9.0 and round((10 - QOE) * 8, 1) == 8.0
# EY example: working capital peg; KPMG example: goodwill test
assert round(12.0 - 10.5, 1) == 1.5
assert 40 * 11.5 == 460 and 500 - 460 == 40

GUIDES = [
    # ------------------------------------------------------------------ 1. McKinsey
    dict(
        slug="mckinsey-internship", parent="consulting-internship",
        h1="McKinsey internship: deadlines, pay, Solve and the interview",
        title="McKinsey Internship: Deadlines, Pay, Interview | M&A Prep",
        desc="The McKinsey internship deadline moved from July to March of sophomore year. Real dates, pay, the Solve test, a worked case and what to do from age 17 to 21.",
        short="McKinsey's undergraduate internship is the Business Analyst Intern role: 8 to 10 weeks on a client team. The deadline for summer 2027 was March 29, 2026, so it has passed. We have no confirmed summer 2028 dates, but last year's window opened January 1, so check now. A job-board copy lists pay of $108,000 a year, about $2,077 a week.",
        lede=["For summer 2026, the McKinsey internship deadline was July 17. For summer 2027 it was March 29. Anyone who planned to start after spring finals had already missed it.",
              "So if you are a sophomore reading this in January, this page is mostly for you. Juniors and freshmen have something to do this week too, and it takes ten minutes."],
        sections=[
            ("The date that moved",
             p("Each McKinsey deadline belongs to one summer. These are the last published dates for US undergraduates.")
             + tbl(["Role", "For students graduating", "Window", "Status"], [
                 ["Business Analyst Intern, <b>summer 2027</b>", "December 2027 to August 2028", "January 1 to March 29, 2026", "Closed"],
                 ["Business Analyst, full-time", "December 2026 to August 2027", "June 1 to August 11, 2026", "Closed"],
                 ["Business Analyst Intern, <b>summer 2028</b>", "Should be the class of 2029", "Not confirmed. McKinsey's job page would not load for us on January 2, 2027", "Last year it opened January 1. Check the page yourself today"]])
             + p("The first two rows come from McKinsey's own page for Notre Dame students, and Harvard's list shows the same closing dates. Check the page for your school.",
                 f"Bloomberg tied the move to the race with big banks. Bain went to March too. BCG closed on June 2. The {a('consulting-internship', 'consulting internship guide')} puts the firms side by side.")),
            ("Open now: Connect with McKinsey",
             card("Connect with McKinsey, for roles starting in 2028", [
                 "<b>Who:</b> undergraduates in North America graduating between December 2027 and August 2030. That is this year's juniors, sophomores and freshmen.",
                 "<b>What you get:</b> early notice when applications open, event invites, practice cases and an early invitation to Solve.",
                 "<b>What it is not:</b> an application. McKinsey says so on the form.",
                 "<b>Until when:</b> McKinsey's school pages say June 30, 2027. The form page says August 31. Sign up now, since the intern window may already be opening."], tag="Open")),
            ("McKinsey internship facts",
             tbl(["Question", "Answer"], [
                 ["Length", "8 to 10 weeks on a client service team"],
                 ["Degree", "Undergraduate degree in progress. McKinsey says it looks across disciplines, from engineering to law"],
                 ["GPA", "The pages we checked give no minimum"],
                 ["Pay", f"$108,000 a year in the US, which is about {MCK_WEEK} a week before tax. This figure is from a job-board repost of the Business Analyst Intern listing (October 2026), not from a McKinsey page"],
                 ["Acceptance rate", "Not published for interns. More below"],
                 ["Online test", "Solve, a 70-minute game. PC or Mac only, no phone or iPad"]])
             + p("The $108,000 is a yearly rate. You are paid only for the weeks you work.")),
            ("What the acceptance rate really is",
             p("McKinsey does not publish a McKinsey internship acceptance rate. The closest real number: Business Insider reports the firm gets about 1 million resumes a year, and that in 2024 it said it planned to hire about 1% of applicants. That is the whole firm and all roles, not interns.",
               "Any page with a precise intern percentage is guessing. Apply to several firms.")),
            ("Solve, then two kinds of interview",
             p("<b>Solve.</b> McKinsey says no preparation is needed and that each candidate gets different data. Every task starts with an untimed tutorial. Read it slowly, because the clock is not running yet.",
               "<b>The Personal Experience Interview (PEI).</b> McKinsey asks you to arrive with two examples for each of the four areas on its interviewing page. That is eight stories. It also asks you to lead with your reasoning, not a list of actions.",
               f"<b>The Problem Solving Interview.</b> This is the case. McKinsey posts five practice cases with suggested answers: Beautify, Diconsa, Electro-Light, Transforming a national education system and Talbot Trucks. Do all five, then learn the general method in our {a('consulting-case-interview', 'case interview guide')}.")
             + script_block("Example of leading with reasoning", "\"Our club was about to cancel its conference because sign-ups were at 40 with ten days left. I thought the problem was the price, not the topic, because people opened the email and then dropped off at the payment page. So I argued for a free student tier, and I had to convince a treasurer who disagreed with me.\"")
             + p("The order is what I saw, what I concluded, why, and only then what I did. Write yours from things that happened to you.")),
            ("A short original case: the gym chain",
             p("The numbers are invented for practice. Use paper, no calculator.")
             + problem("Example: profit at a gym chain fell off a cliff",
                       "A chain has 40 gyms and 100,000 members paying $45 a month. Each member costs $6 a month to serve. Each gym has $1.0M of fixed cost a year. Membership drops 10%. How far does profit fall, and which fix is better: (A) raise the price to $48 and lose 4% of the remaining members, or (B) close the 4 emptiest gyms and lose 3,000 members?",
                       [("Yearly margin per member", "($45 - $6) x 12", "$468"),
                        ("Profit before", "100,000 x $468 - $40M", "$6.8M"),
                        ("Profit after the drop", "90,000 x $468 - $40M", "$2.1M, down 69%"),
                        ("Fix A", "86,400 x ($42 x 12) - $40M", "$3.5M"),
                        ("Fix B", "87,000 x $468 - $36M", "$4.7M")],
                       "<b>Say this:</b> \"A 10% drop in members cut profit by about 69% because most costs are fixed. Closing four gyms beats the price rise by about $1.2M. My worry is whether only 3,000 members leave, so I would check how close the next gym is before closing any.\" That last line turns a sum into a judgment.")),
            ("What to do at 17, 18, 19, 20 and 21",
             tbl(["You are", "McKinsey's calendar for you", "Your next step"], [
                 ["<b>19, sophomore</b> (class of 2029)", "Summer 2028 intern window. If it copies last year, it was due to open January 1 and closes in late March 2027", "Join Connect today. Resume finished before classes restart. One practice case a week. Check the careers page now, then every Monday"],
                 ["<b>20, junior</b> (class of 2028)", "Summer 2027 is closed. McKinsey's page says late applications are reviewed on a rolling basis, but nine months late is a very long shot", "Aim at full-time and join Connect, which covers 2028 starts. Last year's window ran June 1 to August 11 before senior year, so yours would be summer 2027. Get any job with numbers this summer"],
                 ["<b>21, senior</b> (class of 2027)", "Full-time for your class closed August 11, 2026", f"Do not wait for it. Look at smaller consulting firms, Big 4 advisory and {a('finance-jobs-without-internship', 'finance jobs that do not need an internship')}, then reapply with experience"],
                 ["<b>18, freshman</b> (class of 2030)", "Your intern summer is 2029. If the calendar holds, you apply in early 2028. The old Sophomore Summer Business Analyst page no longer loads, and Extern found only a Canadian posting in October", "Join Connect, which takes people graduating through August 2030. Ignore lists that still send you to the US sophomore program"],
                 ["<b>17, high school senior</b>", "Nothing to apply for. We found no McKinsey internship for high school students", f"Get fast at percentages with our {a('mental-math-finance-interviews', 'mental math guide')}"]])
             + p("Banks now recruit the same sophomores in the same months. If you want both, build one resume and two sets of interview prep.")),
            ("McKinsey dates in our tracker",
             openings(firm="mckinsey")
             + p("That row is an estimate from past cycles. McKinsey has not confirmed a 2027 date.")),
            ("Sources",
             sources(("McKinsey, University of Notre Dame student page", "https://www.mckinsey.com/careers/students/undergraduate-degree-candidates/university-of-notre-dame", "intern and full-time windows, graduation dates"),
                     ("McKinsey, Connect with McKinsey form page", "https://jobs.mckinsey.com/events/EventDetails?folderId=111756", "who can join, what you get, August 31 end date"),
                     ("McKinsey, University of Minnesota student page", "https://www.mckinsey.com/Careers/Students/University-of-Minnesota", "Connect dates to June 30, 2027"),
                     HARV, PQ, BLOOM,
                     ("McKinsey, Business Analyst Intern job page", "https://www.mckinsey.com/careers/search-jobs/jobs/businessanalystintern-15275", "length and degree"),
                     ("Lensa job-board repost of the Business Analyst Intern listing", "https://lensa.com/job-v1/mckinsey-company/austin-tx/business-analyst-intern/53c361ceb39ece9cde6bbc9f3bea2a07", "pay (a repost, not a McKinsey page)"),
                     ("McKinsey, interviewing", "https://www.mckinsey.com/careers/interviewing", "PEI, practice cases, AI rules"),
                     ("McKinsey, Solve FAQs (PDF)", "https://www.mckinsey.com/~/media/mckinsey/careers%20redesign/interviewing/main/solve%20faqs.pdf", "70 minutes, devices"),
                     ("Extern, McKinsey internship guide", "https://www.extern.com/post/mckinsey-internship-guide", "status of the sophomore program (third party)"),
                     ("Business Insider, how McKinsey hires (Jan 2026)", "https://www.businessinsider.com/mckinsey-job-candidate-criteria-hiring-ai-2026-1", "resumes a year and the 1% figure"))),
        ],
        faqs=[("What is the McKinsey internship acceptance rate?", "McKinsey does not publish one for interns. The firm gets about 1 million resumes a year and said in 2024 it planned to hire about 1% of applicants, but that covers all roles worldwide."),
              ("When is the McKinsey summer 2028 internship deadline?", "We had not seen one confirmed as of January 2, 2027. The summer 2027 window ran January 1 to March 29, 2026, so a sophomore should check McKinsey's careers page now and every Monday after. Connect with McKinsey members get notice when it opens."),
              ("How much do McKinsey interns get paid?", f"A job-board copy of the US Business Analyst Intern listing shows $108,000 a year. That is about {MCK_WEEK} a week before tax for the 8 to 10 weeks you work. We did not find the number on a McKinsey page."),
              ("Can freshmen or sophomores intern at McKinsey?", "Not in the US that we could find. The Sophomore Summer Business Analyst page no longer loads, and a third-party guide found only a Canadian posting in October 2026. Sophomores apply in spring for the internship a year later."),
              ("Can I use AI in the McKinsey application?", "McKinsey encourages it for polishing a resume or practicing questions. It does not allow made-up achievements or live answers during an interview.")],
        related=["consulting-internship", "bcg-internship", "bain-internship", "consulting-case-interview", "profitability-case-interview", "market-sizing-questions", "why-consulting-answer"],
        cta=("Consulting windows open with little warning. See every tracked deadline in one place, free.", "Open the tracker", "#recruit"),
    ),

    # ------------------------------------------------------------------ 2. BCG
    dict(
        slug="bcg-internship", parent="consulting-internship",
        h1="BCG internship: what is open now, deadlines and the online tests",
        title="BCG Internship: Deadline, BCG Launch, Online Case | M&A Prep",
        desc="BCG internship applications for summer 2027 are closed, but BCG Launch is open to any US or Canada undergrad until March 29, 2027. Dates, tests and drills.",
        short="BCG's internship for summer 2027 closed on June 2, 2026, and its US page says so plainly. What is open today is BCG Launch, a virtual training series any US or Canada undergraduate can join until March 29, 2027. BCG has not posted summer 2028 dates and does not publish intern pay on the pages we checked.",
        lede=["Most BCG internship pages tell you to apply. You can't right now. BCG's US page says applications for the 2027 summer internship and for full-time roles have closed.",
              "The useful news is smaller: BCG is running a virtual training series this winter, and any undergraduate at a US or Canadian school can join. You do not need to be at a target school."],
        sections=[
            ("Open today: BCG Launch",
             card("BCG Launch, winter 2026 to 2027", [
                 "<b>Who:</b> undergraduates and non-MBA master's students at US and Canadian schools. Any major, any year.",
                 "<b>Live sessions:</b> November 9, 2026 to February 17, 2027, all virtual.",
                 "<b>Last day to register:</b> March 29, 2027. The portal closes April 6, 2027.",
                 "<b>Joined late?</b> Recordings go up within 24 hours, so you can catch up on what you missed.",
                 "<b>Worth your time first:</b> the Case Prep Workshop, the Math Workshop and the resume session."], tag="Open")
             + p("Two things BCG is clear about. Launch is not a job application, and skipping a session does not hurt you later. Treat it as lessons from the firm that sets the test.",
                 "Registering also matters for sophomores because it has been the door to <b>Embark</b>, BCG's one-day virtual conference. The last one was May 14, 2026. BCG picked people from Launch registrants who had signed up by April 15 and ticked an interest in its Black, Latin or Indigenous networks, and it said all backgrounds could apply. Dates for 2027 are not posted.")),
            ("BCG internship facts at a glance",
             tbl(["", "What BCG or a named source says"], [
                 ["Summer 2027 intern deadline", "June 2, 2026 (Harvard's list). Closed"],
                 ["Full-time deadline, starting 2027", "July 7, 2026 (Harvard's list). Closed"],
                 ["Summer 2028 deadline", "Not posted. The last two were June 23 and June 2, so the date is creeping earlier. McKinsey and Bain have already moved to March"],
                 ["Majors", "All fields of study"],
                 ["Cover letter", "Not required"],
                 ["Offices", "You choose your top two"],
                 ["Pay", "BCG does not publish this on the pages we checked. Figures on salary sites are self-reported"],
                 ["Acceptance rate", "Under 1% join, out of 1.7 million applicants in a year. That is the whole firm and all roles, not interns"]])),
            ("After you press submit, the clock starts",
             p("BCG's process moves quickly. Apply on your way out the door and a timer is already running.")
             + ol("<b>30 to 90 minutes later:</b> an email invites you to the CCA, an online assessment that takes 30 to 35 minutes.",
                  "<b>48 hours:</b> how long you have to finish it. Do not apply the night before a midterm.",
                  "<b>About two weeks after the deadline:</b> selected candidates get an online case of roughly 35 minutes.",
                  "<b>If you took the online case before:</b> BCG says you will not take it again, so the first try is the one that counts.",
                  "<b>Then live interviews</b> built around business cases. BCG's own advice is to clarify your assumptions, think out loud and avoid rushing.")
             + p("AI is fine for preparing, BCG says, but not as a stand-in for your own thinking.")),
            ("A 10-minute drill for the online case",
             p("Online cases reward reading a table quickly and getting the one number that matters. Set a timer for five minutes each. Both are made-up examples.")
             + problem("Example 1: should the hotel buy EV chargers?",
                       "A charger costs $12,000 installed. Each session uses 20 kWh. The hotel pays $0.15 per kWh and charges guests $0.45. It is open 360 days. How long is the payback at 3 sessions a day? At 1? How many sessions a day give a 3-year payback?",
                       [("Margin per session", "20 x ($0.45 - $0.15)", "$6"),
                        ("3 sessions a day", "3 x $6 x 360 = $6,480 a year", "1.9 years"),
                        ("1 session a day", "1 x $6 x 360 = $2,160 a year", "5.6 years"),
                        ("3-year payback", "$4,000 a year / 360 / $6", "about 1.9 sessions a day")],
                       "The price is not the question. Usage is. A strong answer says: \"I would install two, measure sessions for 90 days, and only roll out where we pass two a day.\"")
             + problem("Example 2: read the table",
                       "Revenue and cost by region, in millions. North: 120 and 102. South: 80 and 60. West: 50 and 45. Which region has the best margin, which makes the most profit, and what is the total margin?",
                       [("North", "18 / 120", "15%"), ("South", "20 / 80", "25%"), ("West", "5 / 50", "10%"), ("Total", "43 / 250", "17.2%")],
                       "South wins on both margin and profit, even though North is 50% bigger. If you answered North, you read revenue. That is the most common slip.")
             + p(f"More of these are in our {a('market-sizing-questions', 'market sizing')} and {a('profitability-case-interview', 'profitability case')} guides.")),
            ("How to use this winter, by class year",
             p("<b>If you are 19 and a sophomore,</b> you are the person this page is for. Register for Launch this week, take the math and case workshops, and have an application ready by February. Last cycle BCG closed about two months after McKinsey's date and Bain's first one, which is extra practice time you should not waste.",
               "<b>If you are 20 and a junior,</b> the internship has gone. Launch is still open to you, and the full-time round is your target: last year it closed on July 7, right after junior year. Work backward. Case practice in spring, resume done by May, application in June.",
               f"<b>If you are 21 and a senior,</b> full-time roles for 2027 are closed too. A one-year master's would keep you in Launch's audience, but do not pay for a degree to get into a webinar. Read {a('finance-internship-after-graduation', 'internships after graduation')} and look at Big 4 advisory roles first.",
               "<b>If you are 18,</b> register anyway. Any year can join, and hearing a case solved out loud teaches you what the job sounds like.",
               f"<b>If you are 17,</b> Launch is for college students, so it can wait a year. {a('high-school-finance-internships', 'What high schoolers can do instead')} is a better use of your weekend.")),
            ("Is BCG cutting junior jobs because of AI?",
             p("BCG's chief executive said in 2026 that the firm has not reduced its junior intake. That is the firm speaking about itself, so weigh it that way, but it is on the record.",
               f"The safer reading: the seats still exist and the bar for plain number work has gone up. Practice explaining what a result means, not only getting it. Our {a('why-consulting-answer', 'why consulting answer')} helps with the other question you will certainly get.")),
            ("BCG programs we track",
             openings(firm="bcg|boston consulting")
             + p("Rows marked expected are our estimates from last cycle, not dates from BCG.")),
            ("Sources",
             sources(("BCG, US Associate opportunities", "https://careers.bcg.com/global/en/on-campus/united-states-associate-job-opportunities", "closed status, assessments, offices, cover letter, AI"),
                     ("BCG Launch", "https://careers.bcg.com/global/en/on-campus/programs/bcg-launch", "sessions and registration dates"),
                     ("BCG Embark", "https://careers.bcg.com/global/en/on-campus/programs/embark", "last cycle and eligibility"),
                     ("BCG, case interview preparation", "https://careers.bcg.com/global/en/case-interview-preparation", "what interviewers look for"),
                     HARV, PQ,
                     ("BCG, CEO interview on AI and consulting (2026)", "https://www.bcg.com/about/expertise/ai-changing-consulting-and-pricing-models", "1.7 million applicants, junior intake"))),
        ],
        faqs=[("Is the BCG summer 2027 internship still open?", "No. BCG's US page says applications for the 2027 summer internship and full-time roles have closed. Harvard's list gives the intern deadline as June 2, 2026."),
              ("Does BCG Launch help you get an internship?", "It is training, not an application, and BCG says missing sessions does not count against you. It does teach the case and math skills the process tests, and in 2026 the Embark conference picked from people who had registered."),
              ("What is the BCG acceptance rate?", "BCG says 1.7 million people applied in a year and less than 1% join. That is the whole firm across all roles. An intern-only rate is not published."),
              ("Does BCG require a cover letter?", "No. BCG's US Associate page says a cover letter is not required."),
              ("How long do I have to finish the BCG online assessment?", "48 hours from the invite, which arrives 30 to 90 minutes after you apply. The CCA itself takes 30 to 35 minutes.")],
        related=["consulting-internship", "mckinsey-internship", "bain-internship", "market-sizing-questions", "consulting-case-interview", "sophomore-finance-internships", "why-consulting-answer"],
        cta=("The online case is timed math under pressure. Practice on short rounds with instant feedback, free.", "Start a round", "#train"),
    ),

    # ------------------------------------------------------------------ 3. Bain
    dict(
        slug="bain-internship", parent="consulting-internship",
        h1="Bain internship: two deadlines, published pay and the no-calculator interview",
        title="Bain Internship: Salary, Deadlines, Interview | M&A Prep",
        desc="The Bain internship pays $9,000 a month and had two deadlines for summer 2027. How to pick a round, pass the digital assessment and practice case math.",
        short="The Bain internship is called the Associate Consultant Intern (ACI) role. Bain publishes the US pay itself: $9,000 a month, about $2,077 a week. Summer 2027 had two deadlines, March 29 and August 31, 2026, and both have passed. Bain has not posted summer 2028 dates or any acceptance rate.",
        lede=["Bain does two things we did not find at McKinsey or BCG. It prints the Bain internship salary on its own careers page, and last year it let students choose between a spring deadline and a late summer one.",
              "It also hides a small trap. You may use a calculator in the first test and not in the interviews after it. Below is how each piece works, plus math to practice without one."],
        sections=[
            ("Two doors into the same summer",
             p("When it opened summer 2027, Bain told students to take the March deadline if they were sure about consulting and the August one if they wanted more time. Bentley's career office announced the dates on March 6, 2026, so the spring round gave people about three weeks.")
             + tbl(["", "Spring round", "Late summer round"], [
                 ["Summer 2027 deadline", "March 29, 2026", "August 31, 2026"],
                 ["Good for", "Sophomores who have already practiced cases", "People who need the summer to prepare or to finish a first internship"],
                 ["The risk", "You interview before you are ready", "You wait while friends sign bank offers"],
                 ["Status", "Closed", "Closed"]])
             + p("Bain had not posted <b>summer 2028</b> dates when we checked on January 2, 2027. Its school pages do say intern applications \"typically open in the spring\". Plan for March. If you get August, you lose nothing.",
                 "Full-time for 2027 starters closed on July 19, 2026.")),
            ("What the ACI role involves",
             ul("<b>Training first.</b> One week, then you join a real case team.",
                f"<b>Pay.</b> $9,000 a month in the US. That is $108,000 at a yearly rate, or about {BAIN_WEEK} a week before tax. McKinsey's reported figure works out to the same number.",
                "<b>Who can apply.</b> Students with one full summer left before graduating. The current page says on track to graduate by June 2028. All majors, and no consulting experience needed.",
                "<b>Where you sit.</b> In person most days, with regular travel. Interns use generative AI tools as part of the job.",
                "<b>What comes after.</b> Bain says strong interns may be offered the full-time Associate Consultant job. It does not publish how many are.",
                "<b>Acceptance rate.</b> Not published. Ignore any page that gives you a figure.")),
            ("The digital assessment: calculator yes, AI no",
             p("You may be sent an online test before anyone reads you a case.")
             + tbl(["Rule", "Detail"], [
                 ["Format", "A Sova or TestGorilla test, roughly 30 to 40 minutes"],
                 ["When", "It can arrive within a week of applying. You may wait up to 60 days to hear back"],
                 ["Calculator", "Allowed here. <b>Not</b> allowed in later interviews"],
                 ["AI tools", "Prohibited"],
                 ["Second try", "You do not retake it"]])
             + p("So if your only practice is with a calculator, you will pass the test and freeze in the interview. Do the next section by hand.")),
            ("Five sums to do on paper",
             p("Say each step out loud, because your interviewer will hear your method before your answer. Aim for 20 seconds each.")
             + qa([("15% of 240", "10% is 24 and 5% is 12, so <b>36</b>."),
                   ("36 is 45% of what?", "36 / 0.45. Divide 36 by 9 to get 4, which is 5%. Times 20 is <b>80</b>."),
                   ("1,250 units at $48", "1,250 x 50 is 62,500. Take off 1,250 x 2, which is 2,500. <b>$60,000</b>."),
                   ("Price up 10%, volume down 10%. What happens to revenue?", "1.1 x 0.9 = 0.99, so revenue falls <b>1%</b>. It does not stay flat, which is a common slip."),
                   ("60 million homes, 2% buy one a year at $25. How big is the market?", "2% of 60 million is 1.2 million. Times $25 is <b>$30 million</b>.")])
             + p(f"When these feel easy, try the {a('mental-math-finance-interviews', 'mental math drills')} or the timed <a href=\"/tools/mental-math-test/\">mental math test</a>.")),
            ("Mini case: the subscription that loses money",
             problem("Example (invented numbers)",
                     "A pet food brand sells bags for $30 that cost $18. One group of customers buys 400,000 bags a year. The brand wants to move them to a subscription: 10% off, and it expects them to buy 25% more. Should it?",
                     [("Profit per bag now", "$30 - $18", "$12"),
                      ("Profit now", "400,000 x $12", "$4.8M"),
                      ("Profit per bag, subscription", "$27 - $18", "$9"),
                      ("Profit, subscription", "500,000 x $9", "$4.5M"),
                      ("Extra volume to break even", "$12 / $9 - 1", "33%")],
                     "<b>No, not at 10% off.</b> A 10% price cut is a 25% cut in profit per bag, so volume has to rise 33% just to stand still. Offer a smaller discount or free delivery, and test it on one city first. That turn, from \"no\" to \"here is what would work\", is what separates a good case from a correct one.")
             + p(f"Bain posts two practice cases of its own, Coffee Shop Co. and FashionCo. Do both, then work through our {a('profitability-case-interview', 'profitability case guide')}.")),
            ("Your graduation date decides, not your birthday",
             p("Bain sorts people by when they finish, so start there.")
             + qa([("Class of 2029, usually 19", "Your intern summer is 2028. Bain's three sophomore summits (First Forward on January 28 and 29, BEL on February 4 and 5, CREW on February 18 and 19, 2027) shared one application, and it closed on November 30, 2026. If you missed it, you are not behind on the thing that counts. Prepare for a March deadline and be happy if it is later."),
                   ("Class of 2028, usually 20", "Both rounds for summer 2027 are gone. Your next Bain date is full-time. Bain says those applications, for people graduating December 2027 to June 2028, typically open in the spring. Last cycle they closed on July 19. Take a summer job where you own a number, such as sales, pricing or operations, and practice two cases a week from May. A small company where you got a result gives you more to say than a famous one where you watched."),
                   ("Class of 2027, usually 21", f"The full-time round is over. Apply to boutique consulting, corporate strategy and Big 4 deals teams now, and see {a('finance-jobs-without-internship', 'jobs that do not need an internship')}. You can apply to Bain again later with experience."),
                   ("Class of 2030, usually 18", "Mark October 2027. This year's sophomore summits took applications in the fall and closed at the end of November. First Forward is for second-year students who are first in their family at college or from a lower-income home. The spots are for sophomores, so your turn is next year."),
                   ("Still in high school, 17", "Bain has nothing to apply for yet that we could find. Learn percentages cold and join a debate team or run something with a budget. Both give you stories to use later.")])),
            ("Bain in our deadline tracker",
             openings(firm="^bain$")
             + p("An expected date here is our estimate. Bain has not announced one.")),
            ("Sources",
             sources(("Bain, Associate Consultant Internship", "https://www.bain.com/careers/work-with-us/internships-programs/associate-consultant-internship/", "pay, eligibility, training"),
                     ("Bain on LinkedIn, March 2026", "https://www.linkedin.com/feed/update/urn:li:activity:7437865493774077952", "both deadlines and who each one suits"),
                     ("Bentley career office, March 6, 2026", "https://careeredge.bentley.edu/blog/2026/03/06/another-application-date-moved-up-bain-announces-2027-recruitment-deadlines-in-march/", "when the dates were announced"),
                     ("Bain, Harvard student page", "https://www.bain.com/careers/work-with-us/students/harvard-university/", "\"typically open in the spring\", full-time graduation dates"),
                     HARV,
                     ("Bain, digital assessment", "https://www.bain.com/careers/hiring-process/digital-assessment/", "test rules"),
                     ("Bain, case interview preparation", "https://www.bain.com/careers/hiring-process/case-interview/", "practice cases"),
                     ("University of Chicago, Bain recruiting page", "https://careeradvancement.uchicago.edu/careers-in/consulting/consulting-bain/", "sophomore summit dates"),
                     ("Bain, First Forward", "https://www.bain.com/careers/work-with-us/internships-programs/first-forward/", "eligibility and closing date"))),
        ],
        faqs=[("How much does a Bain internship pay?", f"Bain's US page lists $9,000 a month for Associate Consultant Interns. That is about {BAIN_WEEK} a week before tax."),
              ("What is the Bain internship acceptance rate?", "Bain does not publish one. We found no official figure for interns or for the firm."),
              ("When does the Bain summer 2028 internship open?", "Not announced as of January 2, 2027. For summer 2027 the deadlines were March 29 and August 31, 2026."),
              ("Can sophomores do a Bain internship?", "The ACI role is for students with one full summer left, so most people do it after junior year and apply as sophomores. Bain also runs short sophomore summits. Applications for the 2027 ones closed on November 30, 2026."),
              ("Can I use a calculator in Bain interviews?", "Only in the digital assessment. Bain says calculators are not allowed in the interviews that follow.")],
        related=["consulting-internship", "mckinsey-internship", "bcg-internship", "profitability-case-interview", "mental-math-finance-interviews", "behavioral-interview-questions-finance", "exploding-offer-finance"],
        cta=("Say your case answers out loud before Bain hears them. Run a mock interview with feedback, free.", "Start a mock interview", "#interview"),
    ),

    # ------------------------------------------------------------------ 4. Deloitte
    dict(
        slug="deloitte-internship", parent="accounting-internship",
        h1="Deloitte internship: the banking seat closing January 31 and every other door",
        title="Deloitte Internship: Pay, Deadlines, IB Seat | M&A Prep",
        desc="A Deloitte internship can be audit, tax, consulting or real investment banking. The banking posting closes January 31, 2027. Pay, GPA rules and who qualifies.",
        short="Deloitte internship recruiting has one live date worth acting on: its Corporate Finance team is hiring Investment Banking Summer Analysts until January 31, 2027. You must graduate by spring or summer 2029 and have a 3.0 GPA. Listed pay is $25 an hour. The main audit postings closed on October 25, 2026, a third-party guide says.",
        lede=["When people say Deloitte internship they usually mean audit. But Deloitte owns an investment bank, and that bank has a summer analyst posting open right now.",
              "It is a direct M&A seat at a firm most finance majors never check. It suits sophomores, it closes in about four weeks, and the pay is lower than you would guess. All three facts matter."],
        sections=[
            ("The posting to act on before January 31",
             card("Investment Banking Summer Analyst, Corporate Finance", [
                 "<b>Closes:</b> January 31, 2027, according to the posting.",
                 "<b>Which summer:</b> the posting does not say. The graduation rule points to summer 2028. Ask the recruiter.",
                 "<b>Who:</b> finance, accounting or economics students graduating by spring or summer 2029.",
                 "<b>GPA:</b> 3.0 required, 3.2 preferred.",
                 f"<b>Pay:</b> listed as $25 an hour, or about {hr(25)} for a 40-hour week before tax.",
                 "<b>Where:</b> Charlotte, Chicago and Dallas, in person at least 80% of the time.",
                 "<b>Work:</b> financial models, valuation and buyer materials on live M&amp;A deals.",
                 "<b>Limits:</b> no visa sponsorship, and you must be 18 when you start."], tag="Closes January 31, 2027")
             + p("Deloitte says many of these interns return full-time. It does not give a number. Read the pay honestly: large banks pay their summer analysts far more. You are trading money for deal work.")),
            ("What each Deloitte internship pays",
             tbl(["Seat", "Listed pay", "Rules and status"], [
                 ["Investment banking, Corporate Finance", "$25 an hour", "3.0 GPA. Open to January 31, 2027"],
                 ["Audit, <b>summer 2027 and 2028</b>", "$28.23 to $56.67 an hour", "3.0 GPA and a CPA plan. Last day was October 25, 2026, says Extern"],
                 ["Discovery, Audit, <b>summer 2027</b>", f"$28 to $32 an hour ({hr(28)} to {hr(32)} a week)", "Seven weeks, for accounting students graduating in 2028. Closed May 1, 2026"],
                 ["Consulting Summer Scholar, <b>summer 2027</b>", f"$40 to $53 an hour ({hr(40)} to {hr(53)} a week), says Extern", "3.0 to 3.3 GPA. Taken down by October 30, 2026"]])
             + p("Extern is a third party that read Deloitte's postings in October. We could not open the consulting ones ourselves. Deloitte notes that it rarely hires near the top of a range, and it does not publish an acceptance rate.",
                 "Discovery is the entry point for students about two years from graduating. The last posting is closed and no new one was up in December. Extern expects one for summer 2028 by spring, and consulting for summer 2028 in August or September 2027. Both are its estimates.")),
            ("Audit, tax, consulting, deals: what you would do on a Tuesday",
             p("The name on the badge is the same. The jobs are not.")
             + ul("<b>Audit.</b> You check that a company's numbers are real. Picture matching a sample of invoices to the bank statement and writing down what does not match. You learn how accounts are built.",
                  "<b>Tax.</b> You help work out what a client owes and defend it. Rules, research and careful spreadsheets. Winters are heavy.",
                  "<b>Consulting.</b> You help a client change something: a system, a process, a cost base. Slides, interviews, project plans.",
                  "<b>Deals.</b> Two different things share this word. Due diligence teams test a target company's numbers for a buyer. The Corporate Finance team runs the sale itself, which is banking.")
             + p("The banking work sits in its own company, Deloitte Corporate Finance LLC, which is a registered broker-dealer. Audit firms also face limits on what else they can sell to companies they audit.")),
            ("Which door is open to you this winter",
             tbl(["Age and year", "Open", "Shut", "Best move before February"], [
                 ["19, sophomore", "The banking posting above", "The main audit window for summer 2028", "Apply. You are who it is for. Then set an alert for Discovery"],
                 ["20, junior", "Very little. Extern found two summer 2027 postings left on December 7, and one closed that day", "The banking posting. It wants 2029 graduates", f"Email two offices about late openings, and read {a('no-internship-junior-year-finance', 'what to do with no junior internship')}"],
                 ["21, senior", "Full-time and winter roles as they appear", "All internships, unless you stay in school", "If you need 150 credits for a CPA, a one-year master's can give you a second internship season. It costs real tuition, so price it first"],
                 ["18, freshman", "Nothing we could find", "Discovery. The last one wanted 2028 graduates", "Take accounting early. Audit recruiting for your class could start next fall"],
                 ["17, high school", "Nothing. Deloitte requires interns to be 18", "Everything", "Pick a school whose accounting department hosts the Big 4. Ask on the campus tour"]])),
            ("The CPA question, in plain words",
             p("Audit seats usually ask for a plan to meet the education rules for a CPA license. For decades that meant 150 credit hours, about one year more than the 120 in a normal degree.",
               "That is changing. NASBA, the group of state boards, now lists a third path: a 120-hour accounting degree, two years of work and the CPA exam. Each state has to adopt it on its own date, so look up the state where you will work.",
               "The banking seat does not mention the CPA at all. If you are a finance major with no plan to sit the exam, that tells you which form to fill in first.")),
            ("A Saturday plan and the email that goes with it",
             ol("Morning: one-page resume, with the deal or club project at the top. Finance majors should add their accounting grade if it is good.",
                "Noon: read the posting twice, write down its verbs and match a resume line to each.",
                f"Afternoon: practice walking through a DCF and three valuation methods out loud with our {a('valuation-methods-explained', 'valuation guide')}.",
                "Evening: apply, then send the note below to one analyst who went to your school.")
             + mail("Sophomore applying to Deloitte Corporate Finance",
                    "Hi Maya,\nI'm a sophomore finance major and I'm applying this week for the Investment Banking Summer Analyst role in Chicago. I saw you joined the team from our school.\nCould I ask you two questions by email: what did your first month look like, and what do interns get wrong? A few lines would help a lot.\nThank you,\nSam")
             + p("Names are made up. Swap in your own details. If you are under 18, use a school or alumni network, keep it to email and tell a parent or counselor who you are writing to.",
                 "Deloitte says it never asks candidates for money. If a \"recruiter\" does, it is a scam.")),
            ("From Deloitte to a bank",
             p("From the Corporate Finance team the move is short. You already build models and write buyer materials, so a bank is hiring you for work you have done. From due diligence it takes one more step: show that you can value a company, not only check it. From audit it is a longer road, usually through a deals team inside the firm first.",
               f"No firm publishes how many people make each move, so distrust anyone quoting odds. Start with the {a('investment-banking-internship', 'investment banking internship guide')} to see what banks test, then prepare the {a('why-investment-banking-answer', 'why banking answer')} using something you did in accounting.",
               "After you apply, Deloitte says selected students usually hear in one to two weeks, do two or three rounds, and get a written offer about a week after the last one.")),
            ("Deloitte openings in our tracker",
             openings(firm="deloitte").replace("\u2013", " to ")
             + p("An expected row is our estimate. The January 31 date above comes from Deloitte's posting.")),
            ("Sources",
             sources(("Deloitte, Investment Banking Summer Analyst, Corporate Finance (job 364072)", "https://apply.deloitte.com/en_US/careers/JobDetail/Consultative-Offerings-Investment-Banking-Summer-Analyst-Corporate-Finance/364072", "January 31, 2027 close, pay, GPA, cities"),
                     ("Deloitte, Audit Intern, Japanese Services Group, summer 2027", "https://jobsus.deloitte.com/el-segundo-ca/audit-assurance-intern-financial-statement-audit-japanese-services-group-summer-2027/6CE0008DF8D64311ABF464C260699882/job/", "audit pay (a specialist audit team)"),
                     ("Extern, Deloitte internship guide (updated December 2026)", "https://www.extern.com/post/deloitte-internship-guide", "October 25 audit close, consulting pay, what was still listed (third party)"),
                     ("Tech:NYC job board copy of the Deloitte Discovery posting", "https://jobs.technyc.org/companies/deloitte-2-548ffef4-5e36-4ac1-9d45-edef2fdcac69/jobs/56576607-audit-assurance-discovery-intern-sophomore-junior-accounting-profile-summer-2027", "length, pay, closed status (a copy)"),
                     ("Deloitte, recruiting tips", "https://www.deloitte.com/us/en/careers/join-deloitte/recruiting-tips.html", "interview timing"),
                     ("Deloitte Corporate Finance LLC, disclosures", "https://www.investmentbanking.deloitte.com/en/legal/business-continuity-plan.html", "separate investment banking company"),
                     NASBA, NASMAP)),
        ],
        faqs=[("What is the Deloitte internship acceptance rate?", "Deloitte does not publish one. Percentages you see online are estimates with no official source."),
              ("How much do Deloitte interns make?", "It depends on the seat. Postings we checked list $25 an hour for investment banking, $28 to $32 for the closed Discovery internship, and $28.23 to $56.67 for audit. A third-party guide lists consulting at $40 to $53."),
              ("When is the Deloitte summer 2028 internship deadline?", "There is no single date. Each posting has its own. The Corporate Finance banking role closes January 31, 2027 and is for students graduating by 2029, which points to summer 2028."),
              ("What GPA do you need for a Deloitte internship?", "The banking role requires 3.0 and prefers 3.2. The audit posting we read also sets 3.0 as the minimum."),
              ("Can freshmen intern at Deloitte?", "Discovery was the usual route, but the posting we found closed May 1, 2026 and was for students graduating in 2028. We found nothing open for freshmen in December 2026.")],
        related=["accounting-internship", "investment-banking-internship", "kpmg-internship", "pwc-internship", "ey-internship", "sophomore-finance-internships", "valuation-methods-explained", "investment-banking-resume"],
        cta=("January 31 comes fast. Track this deadline and everything else that opens this month, free.", "See the tracker", "#recruit"),
    ),

    # ------------------------------------------------------------------ 5. PwC
    dict(
        slug="pwc-internship", parent="accounting-internship",
        h1="PwC internship: why September is the real deadline, and the seat for finance majors",
        title="PwC Internship: Deadlines, Pay, Interview Process | M&A Prep",
        desc="PwC internship deadlines fall in September and October, over a year ahead. Dates, pay from $29.25 an hour, the scenario interview and a deals math example.",
        short="PwC internship deadlines come early. Undergraduate roles for 2027 closed on September 25, 2026, and 2028 roles tied to its Destination CPA event closed on October 2, 2026. Recent audit and deals postings list $29.25 to $48.00 an hour. PwC says select openings remain, and it does not publish an acceptance rate.",
        lede=["If you think of a PwC internship as something to sort out in spring, you have already missed it. The firm fills seats in the fall, by location, and stops when each office is full.",
              "Here is how early it gets. A posting for the summer 2028 deals internship was up and gone by September 18, 2026, about 21 months before the job starts. The seat written for finance majors runs on a later schedule, covered below."],
        sections=[
            ("PwC dates, and which summer each one is for",
             tbl(["Deadline", "What it covered", "Today"], [
                 ["September 25, 2026, 5pm ET", "Undergraduate intern and associate roles for <b>2027</b>", "Passed"],
                 ["October 2, 2026, 5pm ET", "<b>2028</b> roles linked to Destination CPA", "Passed"],
                 ["April 16 to 18, 2027", "Destination CPA, a paid trip for students who already hold a 2028 offer", "Not open"],
                 ["September 2027", "Likely next round, if PwC repeats this year", "Not posted"]])
             + p("PwC's process page still says select opportunities remain, because it hires on a rolling basis and offices close one at a time. Filter by your city, not by job title.",
                 "<b>PwC Start</b>, the old program for freshmen and sophomores, is not currently listed. Pages that tell you to apply to it are out of date.")),
            ("How PwC interns split up",
             card("Assurance (audit)", ["Test whether a client's accounts can be trusted.", "Summer 2027 posting: $29.25 to $48.00 an hour, 3.0 GPA minimum, 3.3 preferred, accounting degree."], tag="Accounting majors")
             + card("Corporate Finance", ["Mergers, valuation, DCFs and financial models. The closest thing to a bank internship here.", "Summer 2027 posting: Rosemont, Illinois, near Chicago. $29.25 to $48.00 an hour, 3.3 GPA preferred, and finance, economics or math majors preferred. Up around September 1, 2026 and gone by September 21."], tag="Finance majors")
             + card("Deals: Financial Due Diligence", ["Work for buyers of companies. You test profit, cash and working capital before the money moves.", "Summer 2028 posting: $29.25 to $48.00 an hour, 3.3 GPA preferred, accounting-type majors preferred. Closed September 2026."], tag="Accounting majors who like deals")
             + ul("<b>Tax:</b> returns, planning and research. PwC interviews for it the same way as audit.",
                  "<b>Consulting and other advisory:</b> projects that fix how a client runs. Most advisory roles add a case interview.")
             + p(f"At those rates a 40-hour week is about {hr(29.25)} to {hr(48)} before tax. PwC says where you land depends on skills, experience and location.")),
            ("The scenario interview, with a sample answer",
             p("For audit and tax, expect two live virtual interviews back to back. One is behavioral. PwC calls the other Innovation Scenario-Based: they describe a situation and ask what you would do. Prompts start with phrases like \"What would you do if\" or \"Imagine you are\".",
               "First comes an online assessment, emailed within a few hours. Your application is not complete until you finish it. PwC does not allow AI in either.")
             + script_block("Sample answer: \"Imagine a client sends you the wrong file the night before a deadline. What do you do?\"", "\"First I'd check that it's really wrong and not just named badly. Then I'd tell my senior straight away, because the deadline is hers too. I'd message the client with exactly which file and which columns we need, so they can fix it in one step. While waiting I'd finish the parts that don't depend on it. And next time I'd ask for a test file two days earlier.\"")
             + p(f"The shape is check, tell, fix, prevent. Practice it on your own stories with our {a('behavioral-interview-questions-finance', 'behavioral question guide')}.")),
            ("Deals math you can bring to the interview",
             p("Due diligence teams produce a quality of earnings report. It asks one thing: is this profit going to repeat? Try one.")
             + problem("Example: what is the real EBITDA?",
                       "A seller reports $10.0M of EBITDA. You find a one-time lawsuit cost of $0.8M. The owner pays himself $0.5M less than a hired CEO would cost. There is a $0.6M insurance payout in income. And $0.7M of January sales were booked in December. The buyer is paying 8x EBITDA. What changes?",
                       [("Reported", "", "$10.0M"), ("Add back the lawsuit", "+ $0.8M", "$10.8M"), ("Pay a real CEO", "- $0.5M", "$10.3M"),
                        ("Remove the insurance gain", "- $0.6M", "$9.7M"), ("Move January sales back", "- $0.7M", "$9.0M"), ("Effect on price", "$1.0M x 8", "$8.0M less")],
                       "One million of profit that will not repeat costs the seller $8 million. The numbers are invented, but that sentence explains why this job exists. Say it in your own words if an interviewer asks why diligence matters.")
             + p(f"If EBITDA is new to you, start with {a('what-is-ebitda', 'what EBITDA is')} and then {a('net-working-capital-explained', 'working capital')}.")),
            ("150 credit hours: the arithmetic",
             p("PwC's audit posting asks you to meet your state's CPA education rules before starting full-time. A usual bachelor's is 120 credits. The classic rule is 150. The missing 30 can come from a one-year master's, a double major or cheaper summer classes, if your state board accepts them.",
               "Some states now also accept 120 credits in accounting plus two years of work instead of one, then the exam. Check NASBA's list before you pay for a fifth year.",
               "The Corporate Finance posting does not mention the CPA. Due diligence prefers accounting-type majors, so a finance major needs two or three upper-level accounting classes to make a case there.")),
            ("Work backward from next September",
             ul("<b>Junior, 20.</b> PwC does add late seats. One Deals valuation role for summer 2027 stayed open until November 23, 2026. But a third-party check on December 12 found no undergraduate summer 2027 role listed. Set an alert, look once a week, and build your summer somewhere else.",
                  "<b>Senior, 21.</b> PwC will not hire an intern who has already graduated. If you are adding 30 credits through a master's, you can still recruit as an intern. If you are finishing in May, apply for associate roles and expect small offices to answer first.",
                  "<b>Sophomore, 19.</b> The 2028 seats tied to Destination CPA are gone, and so is due diligence. We found no Corporate Finance posting for summer 2028 yet. If PwC repeats this year, it goes up around September 1, 2027. Have your resume and transcript ready by August 15 and apply in the first week.",
                  "<b>Freshman, 18.</b> Your internship summer is 2029. Accounting majors may recruit as early as fall 2027, since this year's Destination CPA round took students two summers ahead. Finance majors likely have until fall 2028.",
                  "<b>High school senior, 17.</b> Skip the applications. On campus visits, ask how many accounting students intern at the Big 4 and in which cities.")),
            ("Using PwC deals as a road to banking",
             p("When banks are full, finance students can still get next to transactions here. After a year or two you can talk about real companies, real adjustments and real prices.",
               "Corporate Finance is the shorter road. PwC owns an investment bank, PricewaterhouseCoopers Corporate Finance LLC, which advises on sales, acquisitions and raising money. The intern posting does not say whether its interns sit there, so ask.",
               f"From due diligence, your weak spot will be modeling, because diligence looks backward and banking looks forward. Fix that yourself with {a('dcf-interview-questions', 'DCF questions')}, then see {a('full-time-investment-banking-recruiting', 'full-time banking recruiting')}.")),
            ("PwC rows in our tracker",
             openings(firm="pwc|pricewaterhouse")
             + p("A row marked expected is our estimate. PwC has not posted its next dates.")),
            ("Sources",
             sources(("PwC, US application deadlines", "https://pwc.to/us-application-deadlines", "September 25 and October 2, 2026"),
                     ("PwC, entry-level recruiting process", "https://www.pwc.com/us/en/careers/entry-level/recruiting.html", "assessment, interviews, seasons, AI rule"),
                     ("PwC, Destination CPA", "https://jobs-us.pwc.com/us/en/destination-cpa", "April 2027 event and who qualifies"),
                     ("PwC, Audit Intern, summer 2027", "https://jobs.us.pwc.com/job/san-francisco/audit-intern-summer-2027-destination-cpa/932/85153914320", "pay, GPA, CPA rule"),
                     ("Built In Boston copy of PwC Deals Financial Due Diligence Intern, summer 2028", "https://www.builtinboston.com/job/deals-financial-due-diligence-intern-summer-2028/11033018", "pay, removal date (a job-board copy)"),
                     ("Built In Chicago copy of PwC Corporate Finance Intern, summer 2027", "https://www.builtinchicago.org/job/corporate-finance-intern-summer-2027/10947623", "majors, GPA, pay, removal date (a job-board copy)"),
                     ("PwC, Corporate Finance Intern, summer 2027 (job 757229WD)", "https://jobs-us.pwc.com/us/en/job/757229WD/Corporate-Finance-Intern-Summer-2027", "PwC's own page, now marked closed"),
                     ("Internships.com copy of PwC Deals Valuation Intern, summer 2027", "https://www.internships.com/posting/deals-valuation-financial-analytics-and-derivatives-intern-summer-2027-pwc-1151334781", "closed November 23, 2026 (a job-board copy)"),
                     ("Extern, PwC internship guide", "https://www.extern.com/post/pwc-internship-guide", "what was listed on December 12, 2026 (third party)"),
                     ("PricewaterhouseCoopers Corporate Finance LLC, about", "https://www.pwc.com/us/en/services/consulting/deals/corporate-finance/about-pwc-corporate-finance-llc.html", "the in-house investment bank"),
                     NASBA)),
        ],
        faqs=[("When is the PwC internship deadline?", "For 2027 undergraduate roles it was September 25, 2026 at 5pm ET. For 2028 roles tied to Destination CPA it was October 2, 2026. The next dates are not posted."),
              ("How much does a PwC internship pay?", "Audit and corporate finance for summer 2027 and due diligence for summer 2028 all list $29.25 to $48.00 an hour. Two of those three are job-board copies."),
              ("Can finance majors intern at PwC?", "Yes. The Corporate Finance Intern posting for summer 2027 preferred finance, economics and math majors with a 3.3 GPA. It went up around September 1, 2026 and was gone by September 21."),
              ("What is the PwC internship acceptance rate?", "PwC does not publish one."),
              ("Is PwC Start still running?", "It is not currently listed on PwC's site. Freshmen and sophomores should watch the main internship search instead."),
              ("What GPA does PwC want?", "The summer 2027 audit posting sets a 3.0 minimum and prefers 3.3.")],
        related=["accounting-internship", "deloitte-internship", "ey-internship", "kpmg-internship", "net-working-capital-explained", "accounting-interview-questions", "junior-year-finance-internships", "off-cycle-finance-internships"],
        cta=("PwC asks what you would do, live. Practice answering out loud and get scored, free.", "Try a mock interview", "#interview"),
    ),

    # ------------------------------------------------------------------ 6. EY
    dict(
        slug="ey-internship", parent="accounting-internship",
        h1="EY internship: a ten-day window in February and a new year-long program",
        title="EY Internship: February Window, Pay, Residency | M&A Prep",
        desc="EY internship applications for consulting and EY-Parthenon open February 8 and close February 17. Pay, the new Career Residency and which team to choose.",
        short="EY internship applications for Consulting and EY-Parthenon open February 8 and close February 17, a ten-day window. EY's page prints no year and does not say which summer it covers. Summer 2027 postings list $36.00 to $50.48 an hour. Accounting tracks are told to check back in January 2027.",
        lede=["Two things make the EY internship different this year. First, the window for its consulting and deals teams is ten days long. Second, for audit and tax students the eight-week summer is being stretched into something at least four times as long.",
              "That means your first job is to work out which EY you are applying to. The dates, pay and even the length depend on it."],
        sections=[
            ("The EY calendar",
             tbl(["Team", "Opens", "Closes"], [
                 ["Consulting, and EY-Parthenon (strategy and deals)", "<b>February 8</b>", "<b>February 17</b>"],
                 ["Consulting, Process and Controls practice", "January 19", "February 17"],
                 ["Tax, for business and technology majors", "January 19", "February 17"],
                 ["Accounting: 360 Careers, Assurance Advisory, EY-Parthenon Transaction Diligence", "\"Check back in January 2027\"", "Not posted"]])
             + p("These come from EY's early careers page, read again on January 2, 2027. The page leaves out the year. Because the accounting row mentions January 2027, we read the February dates as February 2027.",
                 "<b>Which summer?</b> EY does not say. A fall round for consulting and EY-Parthenon already closed on September 22, 2026, according to Extern, a third-party guide. It filled summer 2027. So February is more likely to be about summer 2028. Check the title and graduation date on the job itself before you apply.",
                 "<b>You get two applications every six months.</b> Spend both in January and you have nothing left on February 8. Decide first.")),
            ("What the Career Residency changes",
             p("In August 2026 EY announced the EY Career Residency. It is paid and runs 8 to 12 months instead of about eight weeks. The first group starts in January 2028. People who finish can join as analysts, a step above the usual starting title. Business Insider describes it as the normal internship plus part-time, remote work during senior year.",
               "It is for the audit and tax side, the part EY calls 360 Careers. Consulting, EY-Parthenon and specialist tax still use a normal client-serving internship.",
               "Is it a good deal? It is more paid months and a higher first title. It also fills your senior year with audit or tax work. If banking is still your plan, pick a team with a normal summer.",
               "EY Launch, the older program for younger students, is not on the current list.")),
            ("Pay, from EY's own postings",
             tbl(["Summer 2027 role", "Listed pay an hour", "40-hour week, before tax"], [
                 ["EY-Parthenon Deals, Transaction Analytics", "$48.08 to $50.48", f"{hr(48.08)} to {hr(50.48)}"],
                 ["EY-Parthenon Strategy and Execution", "$45.00", hr(45)],
                 ["Technology Consulting", "$37.45 to $43.39", "$1,498 to $1,736"],
                 ["Audit, 360 Careers (closed)", "$36.00 to $48.08", f"{hr(36)} to {hr(48.08)}"]])
             + p("The consulting posting does not state a unit, but the number only makes sense by the hour. The EY-Parthenon roles prefer a 3.2 GPA. EY's acceptance rate is not published.")),
            ("Pick your team in four questions",
             ul(f"<b>Do you want the CPA?</b> Look at audit, tax or Transaction Diligence. Compare the jobs in our {a('accounting-internship', 'accounting internship guide')}.",
                "<b>Do you like deals more than audits?</b> EY-Parthenon groups its work into private equity, strategy, operations, transactions and technology. Transaction Diligence checks a target's numbers. Transaction Analytics does it with large data sets.",
                "<b>Do you enjoy slides, clients and open questions?</b> Consulting or Strategy and Execution. Expect a case study.",
                "<b>Do you need sponsorship?</b> Most EY early careers roles do not offer it. Read the list on the timeline page first and save yourself a slot.")),
            ("A one-minute video answer that works",
             p("EY says interviews can include prerecorded video, live video and a case. A skills assessment may come first, with its own deadline. In a recording there is no face to react to, so structure has to do the work. A sample for a finance major choosing the deals side:")
             + script_block("Sample, about 45 seconds", "\"I want to work on transactions because that's where accounting has consequences. In my intermediate class we looked at a retailer that seemed profitable until you noticed it was paying suppliers later every quarter. I kept thinking about whoever bought it. That's the question diligence answers. I'm a finance major, so I've also taken two accounting courses on purpose. I'd like to spend a summer finding out what's behind the numbers before I try to value them.\"")
             + p("The order is reason, one concrete thing, why this team, what you did about it. Record yours twice, then stop before it sounds memorized.")
             + problem("Example to have ready: the working capital peg",
                       "A buyer and seller agree the company should arrive with $12.0M of working capital, its normal level. On closing day it has $10.5M. What happens to the price, and why does the buyer care?",
                       [("Agreed level (the peg)", "average of past months", "$12.0M"), ("Delivered", "", "$10.5M"), ("Shortfall", "$12.0M - $10.5M", "$1.5M")],
                       "The price usually drops by $1.5M. Otherwise a seller could collect every bill early, stop paying suppliers, take the cash and hand over an empty tank. These are practice numbers. The idea shows up in most deals.")),
            ("Who should use the February window",
             p("<b>Sophomores, 19.</b> Probably you. If the window is for summer 2028, you are the class it wants. Finance majors: resume done by February 1, application in on February 8, video practiced before any invite. Accounting majors: look in January, since a residency starting in January 2028 falls in the middle of your junior year.",
               "<b>Juniors, 20.</b> Look, but do not count on it. If a February posting says summer 2027, apply on day one, because big bank seats for that summer are mostly gone. If it says summer 2028, it wants people graduating after you. Ask a recruiter in January and keep other plans moving.",
               f"<b>Seniors, 21.</b> The same page covers full-time jobs, so check it too. No offer yet? A transactions job is a better start for banking than waiting a year. See {a('no-return-offer-finance', 'what to do with no return offer')}.",
               "<b>Freshmen, 18.</b> Watch for Expedition EY, a virtual program for first and second years. Dates for 2027 are not announced.",
               "<b>High school, 17.</b> Nothing to apply for yet. Take an accounting class if your school has one.")),
            ("CPA rules and the $10,000 bonus",
             p("EY pays a $10,000 bonus to early career hires who joined from June 1, 2026 and pass all four parts of the CPA exam within their first year. So it pays to plan the credits early.",
               "Most states have asked for 150 credit hours and one year of experience. NASBA now describes three paths: a graduate accounting degree with one year of work, a bachelor's plus 30 credits with one year, or a 120-credit accounting degree with two years. Not every state has adopted the third.",
               "EY says CPA requirements can vary by role and start date. The consulting and strategy postings we read do not mention it. Transaction Diligence sits with the accounting group on EY's calendar, which is a hint about what they want.")),
            ("From EY deals to a bank or fund",
             p("EY-Parthenon lists private equity as one of its groups, so interns can see how funds check a company before buying. That is the skill to talk about later. Keep a list of what each project taught you, with no client names.",
               f"The usual gap is a full model. Learn it on your own from {a('what-is-ebitda', 'EBITDA basics')} up to {a('valuation-multiples', 'valuation multiples')}, then look at {a('off-cycle-finance-internships', 'off-cycle roles')}.")),
            ("EY programs we are tracking",
             openings(firm="^EY")
             + p("Our expected dates are older estimates. Where EY's page gives a date, use EY's.")),
            ("Sources",
             sources(("EY, early careers application timelines", "https://www.ey.com/en_us/careers/early-careers-application-timelines-and-guidance", "all windows, two-job limit, interviews, sponsorship"),
                     ("EY, Career Residency announcement (Aug 17, 2026)", "https://www.ey.com/en_us/newsroom/2026/08/from-intern-to-leader-ey-us-introduces-career-residency-program", "length, start date, analyst title"),
                     ("Business Insider on the residency (Aug 17, 2026)", "https://www.businessinsider.com/ey-internship-residency-career-ai-skills-2026-8", "part-time and remote during senior year"),
                     ("Extern, EY internship guide", "https://www.extern.com/post/ey-internship-guide", "fall 2026 closing dates, skills assessment (third party)"),
                     ("EY, internships and student programs", "https://www.ey.com/en_us/careers/internships-student-programs", "which teams use which program"),
                     ("EY-Parthenon Deals Transaction Analytics, summer 2027", "https://eyglobal.yello.co/jobs/os6PjvRXE64CjFU87aT3hw?locale=en", "pay and GPA"),
                     ("EY-Parthenon Strategy and Execution, summer 2027", "https://eyglobal.yello.co/jobs/O_x9q8HQoGeaeGgbXszQvQ?job_board_id=c1riT--B2O-KySgYWsZO1Q", "pay, GPA and groups"),
                     ("EY Technology Consulting Intern, summer 2027", "https://eyglobal.yello.co/jobs/XBJYDExoxs_p7518vJD-zA?locale=en", "pay"),
                     ("EY Audit 360 Careers Intern, summer 2027", "https://eyglobal.yello.co/jobs/nX-4sKd1Sxb5NkR6umkZeQ?locale=en", "pay, closed"),
                     ("EY, 360 Careers", "https://www.ey.com/en_us/careers/360-careers-send-your-career-to-new-heights", "$10,000 CPA bonus"),
                     NASBA)),
        ],
        faqs=[("When do EY internship applications open?", "Consulting and EY-Parthenon open February 8 and close February 17. Process and Controls and business or technology tax roles open January 19. Accounting tracks say to check back in January 2027."),
              ("Is the February EY window for summer 2027 or summer 2028?", "EY's page does not say, and it prints no year. The fall round that filled summer 2027 closed on September 22, 2026, according to Extern, so summer 2028 is more likely. Check the job title before you use one of your two applications."),
              ("How much do EY interns get paid?", "Summer 2027 postings list $45 an hour for EY-Parthenon strategy, $48.08 to $50.48 for deals analytics, and $36.00 to $48.08 for audit."),
              ("What is the EY Career Residency?", "A paid program of 8 to 12 months that extends the usual eight-week internship for audit and tax students. The first group starts in January 2028."),
              ("What is the EY internship acceptance rate?", "EY does not publish one.")],
        related=["accounting-internship", "pwc-internship", "kpmg-internship", "deloitte-internship", "consulting-internship", "restructuring-internship", "tell-me-about-yourself-finance", "net-working-capital-explained"],
        cta=("A ten-day window is easy to miss. Watch it with every other finance deadline, free.", "Open the tracker", "#recruit"),
    ),

    # ------------------------------------------------------------------ 7. KPMG
    dict(
        slug="kpmg-internship", parent="accounting-internship",
        h1="KPMG internship: opens January 20, and you only get two applications",
        title="KPMG Internship: Opens Jan 20, 2027, Pay, Majors | M&A Prep",
        desc="KPMG internship applications open January 20, 2027, most likely for 2028. You can hold only two at once. Which teams take finance majors, pay and interviews.",
        short="KPMG internship applications open January 20, 2027. You can have only two active applications at a time, and offers are made on a rolling basis, usually within two weeks of interviews. KPMG's page does not name the summer, but its note to schools points to 2028 internships. No acceptance rate is published.",
        lede=["The KPMG internship has a start date you can put on a calendar: January 20, 2027. It also has a limit: two active applications, and you cannot interview for several roles at once.",
              "So the work this month is choosing. KPMG publishes a tool showing which teams take which majors, and one answer for finance majors may surprise you."],
        sections=[
            ("Which summer is January 20 for?",
             p("Most likely 2028. KPMG's page gives the date and not the summer, so here is the evidence.",
               "In June 2026 Villanova's career center posted a note from KPMG's campus hiring heads. It said accounting intern hiring would move later:")
             + tbl(["Internship", "When KPMG said it would recruit"], [
                 ["Winter and summer <b>2028</b>", "A very limited number in fall 2026. <b>Most of the class in spring 2027</b>"],
                 ["Winter 2029", "From January 2028"],
                 ["Summer 2029", "From fall 2028"]])
             + p("The note covers accounting interns. Advisory roles for summer 2028 were not posted on December 7, according to Extern, a third-party guide. Check each posting for the year.")),
            ("Which KPMG teams take your major",
             p("This is part of what KPMG's own degree tool returns for three common majors.")
             + tbl(["Team", "Accounting", "Finance", "Economics"], [
                 ["Audit", "Yes", "Not listed", "Not listed"],
                 ["Transaction Services, Financial Due Diligence", "Yes, CPA eligible only", "<b>Not listed</b>", "Not listed"],
                 ["Corporate Finance (the investment bank)", "Not listed", "<b>Yes</b>", "Not listed"],
                 ["Strategy, Finance", "Not listed", "Yes", "Yes"],
                 ["Economic and Valuation Services", "Yes", "Yes", "Yes"],
                 ["Structured Finance", "Yes", "Yes", "Yes"],
                 ["Corporate Services, Finance and Technology", "Yes", "Yes", "Yes"]])
             + p("Read the second row again. At KPMG, due diligence goes to accounting majors who can sit for the CPA. Finance majors are pointed to Corporate Finance, valuation, strategy and structured finance.",
                 "Being listed does not mean a seat is open in your city. It means you will not waste one of your two slots.")),
            ("How the process runs from January 20",
             ol("<b>Apply.</b> About ten minutes, with a resume and an unofficial transcript.",
                "<b>Wait up to two weeks.</b> KPMG says it usually picks people to interview within that time.",
                "<b>Two live video interviews</b> with business leaders. No recorded round is mentioned.",
                "<b>Offer or no.</b> Usually within two weeks of interviewing.")
             + p("Rolling means early matters. Apply on January 21 and most seats should be open. Apply on February 25 and you compete for what is left. Until then, KPMG's Virtual Career Series has recruiter sessions and playbacks about the teams.")),
            ("KPMG internship facts",
             tbl(["Topic", "What KPMG publishes"], [
                 ["Training", "A week at KPMG Lakehouse in Lake Nona, Florida, with audit, tax and advisory interns from across the country"],
                 ["Location", "Internships are meant to turn into full-time jobs <b>in the same city</b>"],
                 ["Pay, audit", f"$74,000 to $100,000 a year in California, on a <b>summer 2028</b> posting for its Japanese practice. That is about {wk(74_000)} to {wk(100_000)} a week before tax"],
                 ["Pay, advisory", f"$78,000 to $95,000 a year outside California ({wk(78_000)} to {wk(95_000)} a week), according to Road to Offer, which read KPMG's pay pages on November 3, 2026"],
                 ["GPA", "The audit posting prefers 3.0"],
                 ["CPA help", "Review course covered and exam fees paid back for eligible hires"],
                 ["Sponsorship", "Mostly not offered"],
                 ["Acceptance rate", "KPMG does not publish one. Business Insider reported 2,200 summer interns from more than 42,000 applicants in 2025, about 5%"]])
             + p("Do not skip the location line. Pick the city where you want to live at 23, not the one nearest campus.")),
            ("How to spend two applications, by age",
             card("19, sophomore: January 20 is your day", [
                 "Finance major: slot one on Corporate Finance or valuation, if a summer 2028 role is up. Slot two on Structured Finance or Strategy, Finance.",
                 "Accounting major: slot one on audit or tax, slot two on due diligence. The 2028 audit posting we read wants graduation between November 2028 and September 2029 and at least one college accounting class.",
                 "The limit counts active applications, so a rejection should free that slot. Use it again."], tag="Class of 2029")
             + card("20, junior: check for leftovers, plan for full-time", [
                 "Summer 2027 is nearly gone. On December 7 Extern found one summer 2027 intern role on KPMG's board, a Japanese-practice tax seat in Chicago.",
                 "Look on January 20 anyway and apply that day if a 2027 role fits. If not, save the two slots for full-time roles."], tag="Class of 2028")
             + card("21, senior: full-time first", [
                 "Interning after graduation is unlikely. Look at associate roles from the same teams.",
                 "Short of 150 credits? KPMG offers eligible students a tax scholarship of up to $40,000 toward a master's, which could also mean another recruiting season."], tag="Class of 2027")
             + card("18, freshman: use the practice programs", [
                 "Some start freshman year. Branding U covers resumes, networking and interviews. Ace the Case covers case analysis and presenting.",
                 "Embark Scholars, a paid rotation for first-generation or community college students, was last posted for summer 2026."], tag="Class of 2030")
             + p("<b>17, high school senior:</b> KPMG recruits from college, so no slot is needed yet. Learn what a balance sheet is and get a first job where you handle money.")),
            ("Audit, tax, deals, consulting: a money example",
             p("Take one event: a company bought a rival for too much. <b>Deals</b> asked, before the purchase, whether the profit was real. <b>Tax</b> asks what can be deducted. <b>Consulting</b> merges the two payroll systems. <b>Audit</b> asks whether the balance sheet still tells the truth, and <b>valuation</b> supplies the number.")
             + problem("Example: does the company have to write down goodwill?",
                       "A business unit sits on the books at $500M. It earns $40M of EBITDA. Similar companies now trade at 11.5x. Is there a write-down, and how big?",
                       [("Fair value today", "$40M x 11.5", "$460M"), ("Value on the books", "", "$500M"), ("Write-down (impairment)", "$500M - $460M", "$40M")],
                       f"The books are $40M too high, so goodwill is cut by $40M. No cash leaves, but profit takes the hit. The numbers are for practice. If the 11.5x step was unclear, read {a('valuation-multiples', 'valuation multiples')}, a skill banks test too.")),
            ("Do you need 150 credits?",
             p("Only for some teams. KPMG marks due diligence as CPA eligible only. Corporate Finance, strategy and valuation carry no such mark for finance majors.",
               "CPA eligible has long meant 150 college credits, 30 more than a standard degree. NASBA's newer model lets a 120-credit accounting graduate qualify with two years of work, state by state. For banking, those credits are nice and not needed.")),
            ("A short note to a recruiter before January 20",
             mail("Question before January 20: valuation or Corporate Finance?",
                  "Hi Mr. Ortiz,\nI'm a sophomore finance major graduating in May 2029, and I plan to apply when KPMG opens on January 20. I know I can hold two applications, so I'd like to choose well.\nDoes the Dallas office expect to take summer 2028 interns in Economic and Valuation Services or Corporate Finance? If only one is likely, I'll put my effort there.\nThank you for your time,\nPriya Shah")
             + p("One question, answerable in one line. The names are invented. Use the contact on the posting or your career center. If you are under 18, go through a teacher or counselor and never share your address or ID by email.")),
            ("Is this a real route into banking?",
             p("Yes, with the right team. KPMG Corporate Finance LLC is an investment bank. KPMG's global network reports advising on 11,340 completed deals under $500 million from 2001 to 2025, first in the Refinitiv ranking it cites, ahead of PwC, Houlihan Lokey and Deloitte. These are smaller deals than the ones in the news.",
               f"Valuation works too, because you build similar models. The path is slower than a bank internship, and it can be open when that is not. If you want both, see {a('investment-banking-internship', 'banking internships')} and {a('corporate-finance-internship', 'corporate finance internships')}, and prepare {a('why-investment-banking-answer', 'your reason for banking')} before someone asks.")),
            ("KPMG in our tracker",
             openings(firm="kpmg")
             + p("Rows here can lag. The 2027 valuation role was last seen in October and may be gone, and the expected dates are our estimates. January 20 comes from KPMG's own page, so trust that one.")),
            ("Sources",
             sources(("KPMG US, early career", "https://www.kpmguscareers.com/early-career/", "January 20, 2027, two-application limit, process, degree tool, Lakehouse, CPA support, scholarship"),
                     ("Villanova career center, KPMG is shifting its recruiting timeline (June 2026)", "https://connections.villanova.edu/blog/2026/06/16/kpmg-is-shifting-their-recruiting-timeline/", "which internships are hired when (KPMG's note, posted by a school)"),
                     ("Extern, KPMG internship guide", "https://www.extern.com/post/kpmg-internship-guide", "what was listed on December 7, 2026 (third party)"),
                     ("Road to Offer, KPMG internships guide", "https://www.roadtooffer.com/blog/kpmg-internships-guide", "advisory pay (third party)"),
                     ("Business Insider, KPMG interns (July 2025)", "https://www.businessinsider.com/summer-internship-kpmg-big-four-job-offer-2025-7", "interns and applicants"),
                     ("KPMG US, early career programs", "https://www.kpmguscareers.com/early-career/program/", "Branding U, Ace the Case"),
                     ("KPMG, Audit Intern, Japanese Practice, summer 2028", "https://www.kpmguscareers.com/jobdetail/?jobId=137240", "pay, GPA, graduation dates"),
                     ("KPMG, Embark Scholars", "https://view.ceros.com/kpmg-design/embark-scholars-program", "eligibility"),
                     ("KPMG Corporate Finance LLC", "https://corporatefinance.kpmg.com/", "deal ranking, 2001 to 2025"),
                     NASBA)),
        ],
        faqs=[("When do KPMG internship applications open?", "January 20, 2027, according to KPMG's early career page. It does not say which summer. KPMG told schools that most of its 2028 accounting interns would be hired in spring 2027, so 2028 is the likely answer."),
              ("How many KPMG internships can I apply to?", "Two active applications at a time, and you cannot interview for more than one role at once."),
              ("How much does a KPMG internship pay?", f"There is no single figure. A California audit posting for summer 2028 lists $74,000 to $100,000 a year, about {wk(74_000)} to {wk(100_000)} a week."),
              ("Can finance majors intern at KPMG?", "Yes. KPMG's degree tool lists finance for Corporate Finance, Strategy, Structured Finance and Economic and Valuation Services. It lists due diligence for accounting majors who are CPA eligible."),
              ("What is the KPMG internship acceptance rate?", "KPMG does not publish one. Business Insider reported 2,200 summer interns from more than 42,000 applicants in 2025, which is about 5%.")],
        related=["accounting-internship", "deloitte-internship", "pwc-internship", "ey-internship", "valuation-multiples", "corporate-finance-internship", "finance-internship-resume", "accounting-interview-questions"],
        cta=("Two applications, one start date. Get January 20 and every other opening in one tracker, free.", "See what is open", "#recruit"),
    ),
]
assert (hr(37.45), hr(43.39)) == ("$1,498", "$1,736")

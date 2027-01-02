#!/usr/bin/env python3
"""Firm pages: card companies, regional banks, Schwab, Northern Trust, Bloomberg and the Fed
(Dec 22, 2026). Built by career_build.py.

Every date and pay figure comes from the page named in that guide's Sources. Practice cases are
invented examples; their numbers are computed below so the worked answers cannot drift.
"""
from careerkit import a, card, mail, ol, openings, p, problem, qa, script_block, sources, tbl, ul

# ---------------------------------------------------------------- arithmetic
wk = lambda annual: f"${annual / 52:,.0f}"          # annualized pay to a week, before tax
hr = lambda rate: f"${rate * 40:,.0f}"              # hourly pay to a 40-hour week, before tax
assert (wk(99_000), wk(109_000), wk(119_000), wk(89_000)) == ("$1,904", "$2,096", "$2,288", "$1,712")
assert (hr(24.05), hr(63), hr(18), hr(35), hr(25.24), hr(42.07)) == ("$962", "$2,520", "$720", "$1,400", "$1,010", "$1,683")
assert (hr(41), hr(45), hr(21.25), hr(28.32), hr(30), hr(26)) == ("$1,640", "$1,800", "$850", "$1,133", "$1,200", "$1,040")
assert (hr(26.01), hr(40.70), hr(30.80), wk(84_000), wk(72_100)) == ("$1,040", "$1,628", "$1,232", "$1,615", "$1,387")
assert round(26.01 * 40 * 52, -2) == 54_100

# Capital One case: starter card. Monthly profit per account = spend margin + interest - service - losses
card_m = lambda default: 400 * .015 + .30 * 1000 * .02 - 3 - default * 900 / 12
life = lambda default, cost: card_m(default) * 36 - cost
assert (round(card_m(.04), 2), round(card_m(.08), 2)) == (6, 3)
assert round(120 / card_m(.04)) == 20 and round(life(.04, 120)) == 96
assert round(100_000 * life(.04, 120) / 1e6, 1) == 9.6
assert (round(life(.04, 170)), round(life(.08, 170)), round(life(.08, 120))) == (46, -62, -12)
assert (round(100_000 * life(.04, 170) / 1e6, 2), round(40_000 * life(.08, 170) / 1e6, 2)) == (4.6, -2.48)
assert round((100_000 * life(.04, 170) + 40_000 * life(.08, 170)) / 1e6, 2) == 2.12

# Amex example: a supplier asks for a bigger limit
assert (45_000 / 30_000, 45_000 / 60_000) == (1.5, .75) and round(96_000 / 12) == 8_000
assert round((60_000 - 45_000) / 8_000, 1) == 1.9
# PNC example: debt service coverage
assert (round(300 / 220, 2), round(225 / 220, 2)) == (1.36, 1.02) and 300 * .75 == 225
# U.S. Bank example: how a branch bank earns money ($M)
nii = lambda rate: 40 * .065 + 10 * .04 - 50 * rate
assert (round(nii(.02), 2), round(nii(.03), 2)) == (2.0, 1.5)
assert (round(nii(.02) - .2 - 1.1, 2), round(nii(.03) - .2 - 1.1, 2)) == (.7, .2) and round(.5 / .7 * 100) == 71
# Fed example: capital ratio after bond losses ($M)
assert (80 / 1000, round(60 / 980 * 100, 1)) == (.08, 6.1)
# Bloomberg example: one-year bond paying $1,050
assert (round(1050 / 1.05), round(1050 / 1.06, 2)) == (1000, 990.57)

GUIDES = [
    # ------------------------------------------------------------------ 1. Capital One
    dict(
        slug="capital-one-internship", parent="corporate-finance-internship",
        h1="Capital One internship: dates, pay and the case interview",
        title="Capital One Internship: Cases, Pay, Dates | M&A Prep",
        desc="The Capital One internship for summer 2027 closed between August and September. See each window, posted pay, a solved practice case and what to do next.",
        short="The Capital One internship is 10 weeks, paid, and tested with case interviews. Undergraduate roles for summer 2027 are closed: Business Analyst came down on September 18, 2026, and Strategy Consulting took applications for five days. Posted Business Analyst pay was $99,000 to $119,000 annualized, about $1,904 to $2,288 a week.",
        lede=["People call Capital One a bank that hires late. It is not. The Capital One internship for summer 2027 opened in mid-August 2026, and full-time programs for the class of 2027 were opening and closing in June and July.",
              "It also interviews like a consulting firm. If you are good at quick math and cases, the pay is well above the regional bank postings we track. If you have never done a case, you have about six months to fix that before the next window."],
        sections=[
            ("Every 2027 window, and how fast it shut",
             tbl(["Program", "For", "Opened", "Closed"], [
                 ["Strategy Consulting, full-time", "Class of 2027", "June 15, 2026", "June 19, 2026"],
                 ["Data Analysis, full-time and intern", "Seniors and juniors", "Announced open July 7", "Soon after. The recruiter's post now says closed \"due to high volume\""],
                 ["Finance Rotation Program", "Class of 2027", "Not recorded", "Job-board copy removed July 15"],
                 ["Analyst Early Internship Program", "Sophomores", "August 13", "August 26"],
                 ["Strategy Consulting Intern", "Juniors", "August 17", "August 21"],
                 ["Business Analyst Intern", "Juniors", "August 12 or 13", "September 18"]])
             + p("The Strategy Consulting dates are Capital One's own. The rest come from job-board records and a recruiter's post, so treat them as close, not exact.",
                 "On December 22 we searched \"2027\" on the official job site. The only US student roles were data science and research internships for master's and PhD students. Four-month summer 2027 roles in Toronto were still posted, but those are for people who can work in Canada.")),
            ("Capital One internship facts",
             tbl(["Question", "Answer"], [
                 ["Length", "10 weeks, June to August"],
                 ["Undergraduate tracks", "Business Analytics, Data Analytics, Strategy Consulting, Finance, Commercial Banking, Investment Banking, Management, Technology, Product, Cyber Security"],
                 ["Who could apply for summer 2027", "Students finishing a bachelor's degree by August 2028"],
                 ["Business Analyst Intern pay", f"$99,000 annualized in Chicago, Plano and Richmond (about {wk(99_000)} a week), $109,000 in McLean (about {wk(109_000)}), $119,000 in New York (about {wk(119_000)}), from the summer 2027 posting"],
                 ["Sophomore program pay", f"$89,000 annualized in McLean, about {wk(89_000)} a week"],
                 ["GPA", "We found no minimum in the postings"],
                 ["Visa sponsorship", "Not offered for the Business Analyst Intern role"],
                 ["Acceptance rate", "Capital One does not publish one"]])
             + p("Annualized means the yearly rate. You are paid for the 10 weeks you work.")),
            ("If you are a junior or a senior",
             card("20, junior: your real target is the full-time window", [
                 "Summer 2027 is gone, so get any job with numbers in it this summer.",
                 "Full-time roles for your class are not posted. If they copy last year, they open in mid-June 2027 and some shut within a week.",
                 "Block June 1 to July 15 on your calendar now. Have your resume and 20 practice cases done before June 1.",
                 f"Compare other {a('finance-rotational-programs', 'finance rotational programs')} so one five-day window is not your whole plan."], tag="Class of 2028")
             + card("21, senior: the programs are closed, the company is not", [
                 "Rotational and analyst programs for 2027 grads closed over the summer. Do not wait for them to come back.",
                 "Did a Business Analyst Power Day already? Capital One asks you to wait at least 6 months from that date before you reapply.",
                 "Search the job site for regular analyst openings, which do not follow the campus calendar, and turn on alerts.",
                 f"Start with {a('no-return-offer-finance', 'what to do without a return offer')} and {a('finance-internship-after-graduation', 'internships after graduation')}."], tag="Class of 2027")),
            ("If you are 17, 18 or 19",
             tbl(["Age and year", "What Capital One has for you", "Do this"], [
                 ["<b>19, sophomore</b>", "The Analyst Early Internship Program for summer 2027 closed in August. Your next shot is the summer 2028 Business Analyst or Strategy internship, likely in August 2027", "One case a week from January. Take a statistics class if you can"],
                 ["<b>18, freshman</b>", "The early program is 10 weeks with housing. Capital One describes it as for second-year students, though another of its pages says first or second year. Expect the summer 2028 version in August 2027, right as you start sophomore year", "Set an alert for August 1, 2027. It was open about two weeks last time"],
                 ["<b>17, high school senior</b>", "Nothing we could find", f"Learn break-even math and see our {a('high-school-finance-internships', 'high school finance guide')}"]])),
            ("How the interview works",
             ol("<b>Online test, for some roles.</b> The Virtual Job Tryout takes about 20 to 45 minutes. Some candidates get an hour-long virtual test.",
                "<b>Mini case.</b> About 30 minutes with one interviewer.",
                "<b>Power Day.</b> For business analysts: two to three more cases and a product strategy conversation, all virtual. Other roles mix job fit, behavioral and case interviews.")
             + p(f"The cases are led by the interviewer, so you answer a chain of questions instead of building a big framework. Break-even math shows up a lot. Capital One says calculators are allowed when it makes sense. Do the practice case on its site, then ours below. For the general method, use our {a('consulting-case-interview', 'case interview guide')}.")),
            ("Practice case: the starter card",
             p("We made up this case and its numbers. Give yourself 15 minutes.")
             + problem("Example: should the bank pay a $50 sign-up bonus?",
                       "A bank sells a no-fee card to students. Finding each customer costs $120. The average customer spends $400 a month, and the bank keeps 1.5% of that. 30% of customers carry a $1,000 balance and pay 2% a month in interest. Service costs $3 a month. 4% of accounts default each year, and each default loses $900. (1) How long until a customer pays back the $120? (2) A $50 bonus would raise sign-ups from 100,000 to 140,000, but the extra 40,000 people would default at 8%. Judge it over 36 months.",
                       [("Spending income", "$400 x 1.5%", "$6 a month"),
                        ("Interest income", "30% x $1,000 x 2%", "$6 a month"),
                        ("Default cost", "4% x $900 / 12", "$3 a month"),
                        ("Profit per account", "$6 + $6 - $3 - $3", "$6 a month"),
                        ("Payback", "$120 / $6", "20 months"),
                        ("No bonus, 36 months", "100,000 x ($216 - $120)", "$9.6M"),
                        ("Bonus, original customers", "100,000 x ($216 - $170)", "$4.6M"),
                        ("Bonus, extra customers", "8% default makes profit $3 a month: 40,000 x ($108 - $170)", "a loss of $2.5M"),
                        ("Bonus, total", "$4.6M - $2.5M", "$2.1M")],
                       "<b>Say this:</b> \"I would not launch it. Profit falls from $9.6M to about $2.1M. Two things go wrong. We hand $50 to 100,000 people who were coming anyway, and the new customers lose money. Even with no bonus the new group makes $108 against a $120 cost, so the problem is who we attract, not the size of the gift. I would test a bonus paid only after six on-time payments.\" The numbers skip income lost when an account closes. Say that out loud too.")),
            ("Case-style roles open or expected elsewhere",
             openings(text=r"^(capital one|accenture|alvarez|bain(?! cap)|fti|kpmg|kroll) ", limit=9)),
            ("Sources",
             sources(("Capital One, internship programs", "https://www.capitalonecareers.com/internship-programs", "10 weeks, tracks, graduation date, steps"),
                     ("Capital One, full-time programs", "https://www.capitalonecareers.com/full-time-programs", "bachelor's by August 2027"),
                     ("Capital One, Strategy Connect", "https://www.capitalonecareers.com/strategy-connect", "June and August 2026 windows"),
                     ("Capital One job search for \"2027\"", "https://www.capitalonecareers.com/search-jobs/2027", "what was listed on December 22, 2026"),
                     ("Capital One, early internships program", "https://www.capitalonecareers.com/early-internships-program", "second-year students, 10 weeks, housing"),
                     ("Capital One, early career programs for students", "https://www.capitalonecareers.com/get-ahead-with-early-career-programs-for-students", "first or second year wording"),
                     ("Built In copy, Business Analyst Intern summer 2027", "https://builtin.com/job/business-analyst-intern-summer-2027/10667117", "pay, 6-month rule, removal date"),
                     ("Built In copy, Analyst Early Internship Program", "https://builtin.com/job/analyst-early-internship-program-summer-2027/10667110", "pay, dates"),
                     ("Built In copy, Finance Rotation Program 2027", "https://builtin.com/job/finance-rotation-program-associate-2027/10085116", "removal date"),
                     ("Recruiter post, July 7, 2026", "https://www.linkedin.com/feed/update/urn:li:activity:7480308895870251008", "data programs closed for high volume"),
                     ("Capital One, what to expect in your interview", "https://www.capitalonecareers.com/what-to-expect-during-your-capital-one-interview-students-101", "mini case, test, interview types"),
                     ("Capital One, cracking the Business Analyst interview", "https://www.capitalonecareers.com/cracking-the-business-analyst-interview-students-101-cdev", "Power Day"),
                     ("Capital One, strategy interviewing", "https://www.capitalonecareers.com/strategy-interviewing", "interviewer-led cases, calculators, practice case"),
                     ("Capital One, FAQ", "https://www.capitalonecareers.com/faq", "Virtual Job Tryout length"),
                     ("Capital One, Toronto Financial Analyst intern", "https://capitalone.wd12.myworkdayjobs.com/en-US/Capital_One/job/Toronto-ON/Intern--Financial-Analyst---Summer-2027--4-Month-_R1006509", "Canada role"))),
        ],
        faqs=[
            ("Is the Capital One internship for summer 2027 still open?", "Not for US undergraduates, as far as we can see. A search of the official job site on December 22, 2026 showed only master's and PhD roles in the US."),
            ("How much does a Capital One internship pay?", "The summer 2027 Business Analyst Intern posting listed $99,000 to $119,000 annualized depending on the city, about $1,904 to $2,288 a week before tax. Other tracks have their own rates."),
            ("What is the Capital One internship acceptance rate?", "Capital One does not publish it. The useful number is the window: some programs were open five days."),
            ("Does Capital One give case interviews to interns?", "Yes for business analyst and strategy roles. Expect a mini case first, then more cases on Power Day. Finance and other tracks can lean more on job fit and behavioral questions."),
            ("Are Capital One cases as math-heavy as Reddit says?", "Capital One says so itself. Its Business Analyst interview page tells candidates to be ready for a good deal of math, and its practice case is built on a break-even question."),
        ],
        related=["corporate-finance-internship", "american-express-internship", "consulting-case-interview", "finance-rotational-programs", "mental-math-finance-interviews", "junior-year-finance-internships", "no-return-offer-finance", "wells-fargo-internship"],
        cta=("Case math gets easier when you do a little every day. Practice free.", "Start training", "#train"),
    ),
    # ------------------------------------------------------------------ 2. American Express
    dict(
        slug="american-express-internship", parent="corporate-finance-internship",
        h1="American Express internship: pay, dates and full-time roles for seniors",
        title="American Express Internship 2027: Pay and Dates | M&A Prep",
        desc="American Express internship guide for summer 2027: 10 weeks, $24.05 to $63 an hour, August to September deadlines, the sophomore program and jobs for seniors.",
        short="The American Express internship is a paid 10-week summer program for juniors, with applications in August and September. The main 2027 finance postings asked for applications by October 1, 2026. Posted pay was $24.05 to $63 an hour plus a sign-on bonus. A few late roles may still be up, and full-time roles for 2027 grads kept appearing into December.",
        lede=["An American Express internship is not one program. You pick a function (finance, credit risk, pricing, marketing, technology) and apply to that posting. The title is the same on all of them, so read the second half of the job name before you click.",
              "Two things here are worth knowing. Sophomores get their own finance internship. And seniors can still find full-time campus roles after banks have finished."],
        sections=[
            ("What is left right now",
             tbl(["For", "Role", "Last seen", "What to do"], [
                 ["<b>Seniors</b>", "Full-Time Analyst, Commercial Rating and Underwriting (credit risk), Sandy, Utah", "New on a job board November 30, 2026", "Search \"Campus Undergraduate Full-Time Analyst\" on the Amex site today"],
                 ["<b>Seniors</b>", "Full-Time Analyst, Data and Analytics, Enterprise Technology Services, New York", "First posting said apply before November 1. Listed again on December 12", "Same search. Pay below"],
                 ["<b>Juniors</b>", "Internship, Pricing Strategy, Global Merchant and Network Services, New York", "Posted August 6. A job board still marked it live in December", "Check the Amex site. If it is there, apply the same day"],
                 ["<b>Juniors</b>", "Finance, Strategy and Analytics, Credit and Fraud Risk", "Asked for applications by September 30 or October 1", "Treat as closed"]])
             + p("Simplify, a job board, counted 11 active US internship postings on November 25: nine in New York and two in Sunrise, Florida. Another site that checked in October found that most of what was left was for graduate students. We could not confirm the official list on December 22, so check it yourself before you spend an evening on a cover letter.")),
            ("American Express internship facts",
             tbl(["Question", "Undergraduate internship", "Sophomore Finance internship"], [
                 ["Length", "10 weeks, June to August", "9 weeks"],
                 ["Who", "Juniors, applying in the fall", "Sophomores, applying in the fall"],
                 ["When to apply", "August to September", "August to September"],
                 ["2027 posting dates", "Opened August 3. Finance: apply by October 1, 2026", "Opened August 3, closing October 1, 2026"],
                 ["Pay", f"$24.05 to $63 an hour on the 2027 finance posting (about {hr(24.05)} to {hr(63)} for 40 hours), plus a sign-on bonus", "See the posting. We did not find a separate figure"],
                 ["Graduation", "December 2027 to June 2028", "Not confirmed"]])
             + p("That pay range is wide because one range covers many roles. The company does not publish which jobs sit at the top, so do not plan your summer around $63.",
                 "Offices with student roles: New York, Phoenix, Sunrise, Salt Lake City, Atlanta, Palo Alto and Washington, D.C., on a hybrid schedule. The 2027 finance posting did not offer visa sponsorship.")),
            ("Two rounds, both on HireVue",
             p("<b>Round 1</b> is a recorded video. You answer behavioral questions alone, with no one on the other side. <b>Round 2</b> is two 30-minute interviews on the same platform. Technology roles add a technical assessment.",
               f"Recorded answers go wrong in one way: people ramble. Keep each under 90 seconds and end on a result. Our {a('hirevue-investment-banking', 'HireVue guide')} covers setup and timing.")
             + script_block("Example answer: \"Tell us about a time you used data to change a decision\"", "\"I run the snack table for our club's Friday events. We kept running out of drinks and throwing away food. I wrote down what sold for four weeks and saw that drinks sold two to one. I moved a third of the budget to drinks and dropped the two slowest snacks. We stopped running out, and we threw away one tray instead of five. The lesson I took is to count before I argue.\"")
             + p("Small and true beats big and vague. Swap in your own story.")),
            ("Mini case: would you raise this limit?",
             p("Credit roles at Amex decide how much a business can put on its card. Try the thinking. The company and numbers are invented.")
             + problem("Example: a cafe supplier wants a $60,000 limit",
                       "A supplier spends $30,000 a month on its card and pays in full. It wants the limit raised to $60,000. It has $45,000 in cash and makes $96,000 profit a year. What do you do?",
                       [("Cash against a bill today", "$45,000 / $30,000", "covers it 1.5 times"),
                        ("Cash against a full new limit", "$45,000 / $60,000", "covers 75%"),
                        ("Gap if a customer pays late", "$60,000 - $45,000", "$15,000"),
                        ("Months of profit to fill the gap", "$15,000 / $8,000", "about 1.9 months")],
                       "<b>Say this:</b> \"I would offer $45,000 now, the amount its cash can cover, and review in three months. If it uses the room and still pays in full, go higher. First I would ask what the extra $30,000 buys. Stock for a signed order is very different from covering a bad month.\"")),
            ("Year by year, starting with the people running out of time",
             ul(f"<b>21, senior.</b> Your best odds on this page. Campus full-time roles for people graduating December 2026 to June 2027 have opened one at a time since September. Posted pay for the New York data role was $78,000 to $124,750 plus bonus. Enterprise Strategy, the in-house consulting team, listed $65,500 to $102,500 and asked for applications by September 25. Look every Monday, and read {a('finance-jobs-without-internship', 'finance jobs without an internship')} for more places like this.",
                f"<b>20, junior.</b> Check for late postings this week. If nothing fits, apply to corporate finance teams that recruit into spring ({a('off-cycle-finance-internships', 'off-cycle list')}), then try the full-time campus roles from August 2027.",
                "<b>19, sophomore.</b> The Sophomore Finance internship for 2027 closed October 1. Your next window is the junior internship: August 2027. Put August 1 in your calendar and have a resume ready before you go back to school.",
                "<b>18, freshman.</b> You are nine months early for something good. The Sophomore Finance internship for summer 2028 should open around August 2027, when you are a sophomore. Take accounting before then.",
                f"<b>17, high school senior.</b> Amex lists nothing for high school students. Build the habit of tracking real numbers for a club or a job, and see {a('high-school-finance-internships', 'what high schoolers can do')}.")),
            ("Corporate finance openings we track",
             openings(text=r"^american express|(corporate finance|corporate development|risk management|institutional client)", limit=8)),
            ("Sources",
             sources(("American Express, student programs", "https://www.americanexpress.com/en-us/careers/student-programs/global-students-page.html", "lengths, who can apply, months, interview rounds, offices"),
                     ("Simplify copy, Finance Intern 2027", "https://simplify.jobs/p/7fd8ac56-9d13-4747-b221-6bbabcc73122/Finance-Intern", "pay, dates, graduation range, sponsorship"),
                     ("Hiring.camp copy, Sophomore Finance 2027", "https://hiring.camp/job/campus-undergraduate-summer-internship-program-2027-at-american-express-POVBZQ", "opening and closing dates"),
                     ("USNLX copy, Strategy and Analytics, Credit and Fraud Risk", "https://veterans.usnlx.com/new-york-ny/campus-undergraduate-summer-internship-program-2027-strategy-analytics-credit-fraud-risk-new-york-ny/87BCD03ED11D498FA837FA756C6D24E0/job/", "September 30 date"),
                     ("Simplify, Pricing Strategy intern", "https://simplify.jobs/p/aa3ed585-8c56-48fa-8e63-25207e850bac/Campus-Undergraduate-Summer-Internship-Program-Intern", "listed in December"),
                     ("Simplify, American Express internship FAQ", "https://simplify.jobs/blog/american-express-internship-faq", "11 active postings on November 25"),
                     ("Intern Insider, American Express", "https://interninsider.me/blog/american-express-internships", "October check"),
                     ("Runway copy, Commercial Rating and Underwriting", "https://app.joinrunway.io/job/cmx3n4j0w000cah38irqsc4z9", "full-time role, Utah"),
                     ("Bandana copy, Data and Analytics full-time", "https://bandana.com/jobs/16ed33cc-dec9-421e-b152-08f50de30144", "listed December 12"),
                     ("Spectrum Careers copy, Data and Analytics full-time", "https://thespectrumcareers.com/LandingPage/GetJobDescription?rid=yKJPXVj5uB0e7ixvcgo%252fAA%253d%253d", "pay, November 1 date"),
                     ("University of Florida copy, Enterprise Strategy full-time", "https://careerhub.ufl.edu/jobs/american-express-campus-undergraduate-full-time-analyst-2027-ny-new-york/", "pay, September 25 date"))),
        ],
        faqs=[
            ("When do American Express internships open for summer 2027?", "They opened August 3, 2026. The finance postings asked for applications by October 1. The company's own page says August to September for undergraduates."),
            ("How much do American Express interns make?", "The 2027 finance posting listed $24.05 to $63 an hour plus a sign-on bonus. Where you land depends on the role and your year, and the company does not explain the split."),
            ("Does American Express take sophomores?", "Yes. The Sophomore Finance internship is nine weeks and recruits in August and September of sophomore year."),
            ("What is the American Express interview process?", "A recorded video interview, then two 30-minute interviews on HireVue. Technology roles also get a technical assessment."),
            ("What is the acceptance rate?", "American Express does not publish it. Any exact figure you see online is a guess."),
        ],
        related=["corporate-finance-internship", "capital-one-internship", "hirevue-investment-banking", "finance-jobs-without-internship", "sophomore-finance-internships", "finance-internships-nyc", "risk-management-internship", "off-cycle-finance-internships"],
        cta=("Recorded interviews are easier the tenth time. Practice answering out loud, free.", "Try a mock interview", "#interview"),
    ),
    # ------------------------------------------------------------------ 3. PNC
    dict(
        slug="pnc-internship", parent="corporate-banking-internship",
        h1="PNC internship: why the posting may last two days, and what is open now",
        title="PNC Internship: Summer 2027 Roles, Pay, Dates | M&A Prep",
        desc="PNC internship guide for summer 2027: roles still listed in late December, $18 to $42.07 an hour, the 3.0 and 3.2 GPA lines, and full-time programs for seniors.",
        short="The PNC internship is a 10-week paid summer program, and PNC posts new ones into winter. On December 22, 2026 its student page still listed two summer internships and two full-time programs. Pay on summer 2027 postings runs from $18 to $42.07 an hour. Many postings say to expect only two business days online, so check often.",
        lede=["PNC does something most banks do not say out loud. It tells you how long a job will stay up, and the answer is often two business days. Miss a Tuesday and Wednesday and you miss the PNC internship you wanted.",
              "The good half of that story: PNC says it re-posts openings through the winter. If you missed the fall rush, you are not late here. You just have to look more often than other people."],
        sections=[
            ("On PNC's student page on December 22, 2026",
             tbl(["Role", "Where", "Posted", "Who it takes"], [
                 ["Wealth Management Development Program Associate (full-time, R244904)", "Pittsburgh", "December 21", "New grads with a bachelor's. You must pass the Series 7 and 66 and insurance licenses within 180 days"],
                 ["Product Innovation Undergraduate Intern (R243716)", "Pittsburgh, Philadelphia", "December 7", "Juniors, 3.2 GPA"],
                 ["Retail Banking Summer Intern (R243713)", "Cleveland, Cincinnati, San Francisco, Little Falls and more", "December 7", "Sophomores or juniors, 3.0 GPA"],
                 ["Retail Banking Development Program (full-time, R243365)", "San Francisco, San Diego", "December 1", "New grads, 3.0 GPA, your own car"]])
             + p("Search the R number on PNC's career site. If it is gone, it is closed.",
                 "Look at the retail intern job. Its text says to expect two business days from December 7. It was still up two weeks later. So two days is a warning, not a promise, and it cuts both ways.")),
            ("What PNC pays and asks for",
             tbl(["Summer 2027 posting", "Pay an hour", "40-hour week, before tax", "GPA", "Year"], [
                 ["Commercial and Corporate Banking", "$25.24 to $42.07", f"{hr(25.24)} to {hr(42.07)}", "3.2", "Sophomore or junior"],
                 ["Asset Management Group, Philadelphia", "$18 to $35", f"{hr(18)} to {hr(35)}", "3.2", "Junior"],
                 ["Data, Modeling and Analytics", "$18 to $35", f"{hr(18)} to {hr(35)}", "3.2", "Junior"],
                 ["Retail Banking", "$18 to $35", f"{hr(18)} to {hr(35)}", "3.0", "Sophomore or junior"]])
             + p("All run 10 weeks. The first three were posted between November 25 and December 7 and were not on the student page when we checked on December 22. PNC works in the office, and the postings we read offer no visa sponsorship and no STEM OPT.",
                 "PNC says applications open each August, there is no single deadline, and it is best to apply by September 16. It does not publish an acceptance rate.")),
            ("A five-minute routine that fits this bank",
             ol("Open PNC's Students and Graduates job page every Monday, Wednesday and Friday.",
                "Sort by newest. Read only the title, city and R number.",
                "Keep one resume ready for each type: credit, wealth, data. Do not write a new one that night.",
                "Apply the same day. Save the job text as a PDF, because it may be gone before your interview.",
                f"Log it with the date. Use our {a('finance-internship-deadlines', 'deadline guide')} for the other banks.")),
            ("The question a credit interviewer cares about",
             p("Interviews for the internship are behavioral, says PNC. In a commercial banking group you should still be able to answer one thing: can this borrower pay us back? This is made up, but it is the same math.")
             + problem("Example: can the bakery take a second loan?",
                       "A bakery makes $300,000 a year before interest, taxes and depreciation. It pays $80,000 a year on an old loan. The new loan would add $140,000 a year. How safe is it, and what if profit drops by a quarter?",
                       [("Total loan payments", "$80,000 + $140,000", "$220,000"),
                        ("Coverage today", "$300,000 / $220,000", "1.36x"),
                        ("Profit after a 25% drop", "$300,000 x 75%", "$225,000"),
                        ("Coverage then", "$225,000 / $220,000", "1.02x")],
                       "<b>Say this:</b> \"Today it earns $1.36 for every dollar it owes in a year. After a bad year it has almost nothing spare. I would want a longer loan so the yearly payment is smaller, or more collateral, before I say yes.\"")
             + p(f"More of this is in our {a('corporate-banking-internship', 'corporate banking internship guide')}.")),
            ("Which PNC door is yours",
             card("21, graduating in 2027", [
                 "Development programs are the main door: Asset Management 12 to 24 months, Corporate and Institutional Banking 12 to 36, Corporate Functions 12 to 24, Retail 12 to 24, Technology 12 to 18.",
                 "The wealth role above was one day old when we checked. It leads to financial advisor jobs, so expect sales and exams.",
                 "The retail program lists $39,100 to $126,500. That is one very wide range for many levels. Ask the recruiter for the starting number.",
                 f"No internship behind you? Read {a('finance-jobs-without-internship', 'finance jobs without an internship')} first."], tag="Senior")
             + card("20, summer 2027 is your internship", [
                 "Apply to Product Innovation or Retail this week if they are still up.",
                 "Then keep the routine going through March. PNC says to check back over the winter.",
                 "Below a 3.2? The retail internship asks for 3.0."], tag="Junior")
             + card("19, and yes, you can apply now", [
                 "The commercial banking and retail postings both took sophomores.",
                 f"A retail summer at 19 is a real bank name for junior recruiting. See {a('sophomore-finance-internships', 'sophomore internships')}."], tag="Sophomore")
             + card("17 or 18", [
                 "None of the internships we read take freshmen or high school students.",
                 "A part-time teller or store job teaches you to talk about money with strangers, which is most of retail banking.",
                 "Freshmen: get your GPA above 3.2 now. It is the line on most of these jobs."], tag="Not yet")),
            ("Other commercial banking openings",
             openings(text=r"^pnc |^(keybank|fifth third|citi|scotiabank) .*(commercial|corporate banking|real estate)", limit=8)),
            ("Sources",
             sources(("PNC, Students and Graduates jobs", "https://careers.pnc.com/global/en/c/students-graduates-jobs", "what was listed on December 22, 2026"),
                     ("PNC, internships", "https://careers.pnc.com/global/en/pnc-internships", "August opening, September 16, winter re-posts, interview style"),
                     ("PNC, development programs", "https://careers.pnc.com/global/en/pnc-development-programs", "program lengths"),
                     ("PNC, Wealth Management Development Program R244904", "https://careers.pnc.com/global/en/job/R244904/PNC-Wealth-Management-Development-Program-Associate", "licenses, sponsorship, office rule"),
                     ("PNC, Product Innovation Intern R243716", "https://careers.pnc.com/global/en/job/R243716/Product-Innovation-Undergraduate-Intern", "junior status, 3.2 GPA"),
                     ("PNC, Retail Banking Summer Intern R243713", "https://careers.pnc.com/global/en/job/R243713/Retail-Banking-Summer-Intern-Program-Financial-Wellness-Solutions", "pay, GPA, two business days"),
                     ("PNC, Retail Banking Development Program R243365", "https://careers.pnc.com/global/en/job/R243365/Retail-Banking-Development-Program-Financial-Wellness-Solutions", "pay range, car, GPA"),
                     ("PNC, Commercial and Corporate Banking Intern R243321", "https://pnc.wd5.myworkdayjobs.com/en-US/External/job/Corporate---Institutional-Banking-Undergraduate-Intern---Commercial---Corporate-Banking_R243321", "pay, GPA, years"),
                     ("PNC, Data, Modeling and Analytics Intern R243877", "https://careers.pnc.com/global/en/job/R243877/Data-Modeling-and-Analytics-Undergraduate-Intern", "pay, GPA"),
                     ("Internships.com copy, Asset Management Group Intern", "https://www.internships.com/posting/asset-management-group-undergraduate-intern-pnc-680010192", "pay, 10 weeks"))),
        ],
        faqs=[
            ("Is PNC still hiring interns for summer 2027?", "Two summer internships were on its student page on December 22, 2026: Product Innovation and Retail Banking. PNC also says roles may be re-posted through the winter."),
            ("How much does a PNC internship pay?", "Summer 2027 postings list $18 to $35 an hour for most groups and $25.24 to $42.07 for Commercial and Corporate Banking."),
            ("What GPA do you need for a PNC internship?", "3.2 for most of the internships we read, and 3.0 for Retail Banking."),
            ("How long does a PNC job posting stay open?", "Many postings say to expect two business days, though PNC may leave them up longer. Apply the day you see one."),
            ("What is the PNC internship interview like?", "PNC describes behavioral interviews. Bring two or three short stories with a clear result, and know why you picked that line of business."),
        ],
        related=["corporate-banking-internship", "us-bank-internship", "truist-internship", "finance-jobs-without-internship", "finance-internships-philadelphia", "wealth-management-internship", "junior-year-finance-internships", "gpa-for-investment-banking"],
        cta=("Keep every posting date in one place, so a two-day window does not pass you by.", "Track your applications", "#recruit"),
    ),
    # ------------------------------------------------------------------ 4. Truist
    dict(
        slug="truist-internship", parent="corporate-banking-internship",
        h1="Truist internship: the 2028 window opens January 1 and shuts January 15",
        title="Truist Internship: 2028 Opens January 1, 2027 | M&A Prep",
        desc="The Truist internship for summer 2028 takes applications January 1 to 15, 2027. A day-by-day plan, posted 2027 pay, what juniors can still try and senior roles.",
        short="The Truist internship calendar has one date to act on now. Applications for 2028 Summer Analyst roles open January 1, 2027 and close January 15. That is for sophomores. Most summer 2027 roles have closed; the wholesale banking one paid $41 to $45 an hour. Seniors had a two-year credit program posted from November 30.",
        lede=["Almost every bank is vague about dates. Truist is not. The company says 2028 Summer Analyst applications open on January 1, 2027 and close on January 15. That gives sophomores 15 days, and most of them fall in winter break.",
              "If you want a Truist internship and you are reading this in December, you have time to do it properly. Here is how to use the two weeks, and what is left for juniors and seniors."],
        sections=[
            ("Your 15 days, one step at a time",
             tbl(["Date", "Do this", "Done when"], [
                 ["Before January 1", "Pick one group from the list below. Finish a one-page resume. Ask one person to read it", "You can say in one line why that group"],
                 ["January 1 to 3", "Read each posting. Note the city, GPA and graduation dates", "You have one or two roles, not six"],
                 ["January 4 to 6", "Submit. Do not wait for the info session", "You have the confirmation email"],
                 ["January 7 to 11", "Practice a recorded answer to \"Why Truist?\" and \"Tell me about yourself\"", "Both are under 90 seconds"],
                 ["January 12, 4 to 5 PM Eastern", "Join the online information session", "You wrote down two names and one fact"],
                 ["January 13 to 15", "Send one short thank-you. Fix anything the portal still marks as missing", "Closed on January 15"]])
             + p("Groups in this wave: Investment Banking industry teams, Capital Markets, Sales, Trading and Research, Commercial and Corporate Banking, and Wholesale Credit Delivery. Truist says its other wholesale programs recruit later in the year.")
             + mail("Thank you from the January 12 session", "Hi [Name],\nThank you for speaking at the 2028 Summer Analyst session today. Your point about [one real thing they said] helped me choose between Commercial Banking and Credit Delivery.\nI applied on January 5 for [role]. If you have ten minutes in the next few weeks, I would like to ask what a good first month looks like on your team.\nThank you,\n[Your name], [School], Class of 2029")
             + p("Under 18? Use a school email, keep any call online or by phone, and tell a parent or teacher who you are talking to.")),
            ("What the 2027 season looked like",
             tbl(["Summer 2027 role", "Pay", "Posted", "Closed"], [
                 ["Wholesale Client Coverage and Credit", f"$41 to $45 an hour (about {hr(41)} to {hr(45)} a week)", "November 5", "November 16"],
                 ["Enterprise Payments", f"$41 an hour (about {hr(41)} a week)", "November 5", "November 17"],
                 ["Real Estate Investment Banking, Atlanta", "$38 to $48 an hour", "Not confirmed", "Asked for applications by December 16"],
                 ["Investment Banking Summer Analyst", "$48 an hour, says Extern", "August", "Mid-September"]])
             + p("Use it to set expectations. The wholesale role ran 10 weeks: one of training and nine on the desk. It asked for a 3.2 GPA and a graduation date from December 2027 to June 2028. Neither job stayed up two weeks.",
                 f"Truist does not publish an acceptance rate or a return-offer rate. For how to read those anyway, see {a('how-to-get-a-return-offer', 'how to get a return offer')}.")),
            ("Junior: three things still worth trying",
             ul("<b>The Fiduciary Internship in Atlanta.</b> Posted October 26 with no close date shown, and a tracker still listed it as open in December. It runs 8 to 12 weeks from late May 2027, in trusts, estates and private holdings. Check the Truist site before you write anything.",
                "<b>A second wave.</b> On December 2 Truist opened a wholesale posting only for its own 2026 interns. The text says roles open to other candidates will be posted later if places are left. That is not a promise. It is worth an alert.",
                f"<b>Another regional bank.</b> The {a('pnc-internship', 'PNC internship')} page had live summer roles on December 22.")
             + p("If you graduate in spring 2028, do not apply to the January window. It is for the class after you.")),
            ("Senior: the job that is actually posted",
             card("2027 Wholesale Analyst Program, Client Coverage and Credit", [
                 "Two years, full-time. Four to six weeks of training, a year on a credit team, then a second credit team or a banking role.",
                 "Pay: $85,000 to $93,500 a year.",
                 "Cities: Atlanta, Charlotte, Washington, New York, Dallas.",
                 "3.2 GPA. No visa sponsorship.",
                 "Posted November 30, 2026. No closing date in the posting we read, so check today."], tag="Full-time")
             + p("Two others are gone or doubtful. The Corporate Finance Analyst program paid $100,000 and closed November 2. The Finance Program in Charlotte took grads from May 2026 to June 2027 and asked for a 3.0, but we could not confirm it is still up.",
                 "Credit is a good trade for a missed banking offer. You read company financials all day, and you can explain it in any later interview.")
             + script_block("Example answer: \"Why credit and not investment banking?\"", "\"I like deciding whether a company can pay, more than selling the idea. In my accounting class I compared two restaurant chains with the same sales. One had twice the debt and half the cash. I kept thinking about which one I would lend to and why. A credit rotation is that question every day, and I would learn it across different industries.\"")),
            ("Every other age, in one minute",
             p("<b>19, sophomore.</b> January 1 is your date. Class of 2029 grads are who a summer 2028 program is built for. Read each posting for the exact months.",
               "<b>18, freshman.</b> Not this January. Watch how it runs, because the same window next year would be yours if Truist repeats it. Join the January 12 session if registration lets you.",
               f"<b>17, high school senior.</b> Truist's student page lists nothing for you that we could find. Your move is a bank or credit union job in town, plus {a('high-school-finance-internships', 'the high school list')}.")),
            ("Other 2028 programs with dates near January",
             openings(text=r"^truist|^(rbc|lazard|perella|baird|jefferies|stephens|raymond james|harris williams) .*2028", limit=8)),
            ("Sources",
             sources(("Truist, 2028 Summer Analyst information session", "https://careers.truist.com/us/en/event/6b215cb4cc8a7af20c90d5eb/Discover-Your-Future-at-Truist-2028-Summer-Analyst-Information-Session", "January 1 and 15 dates, groups, session time"),
                     ("Truist, student programs", "https://careers.truist.com/us/en/urstudent", "program list"),
                     ("Truist, Wholesale Client Coverage and Credit Intern", "https://truist.wd1.myworkdayjobs.com/en-US/Careers/job/XMLNAME-2027-Wholesale-Client-Coverage---Credit-Summer-Intern--Internship-_R0121545", "pay, GPA, weeks"),
                     ("Truist, Enterprise Payments Intern", "https://truist.wd1.myworkdayjobs.com/en-US/Careers/job/XMLNAME-2027-Enterprise-Payments-Summer-Intern_R0121539", "pay"),
                     ("Truist, return-intern posting", "https://truist.wd1.myworkdayjobs.com/en-US/Careers/job/XMLNAME-2027-Wholesale-Summer-Analyst-Program--Client-Coverage---Credit-and-Enterprise-Payments--Return-Intern-_R0122239", "possible later wave"),
                     ("Truist, Wholesale Analyst Programs", "https://truist.wd1.myworkdayjobs.com/en-US/Careers/job/XMLNAME-2027-Wholesale-Analyst-Programs--Client-Coverage---Credit_R0122263", "full-time pay, cities, training"),
                     ("Truist, Real Estate Investment Banking Summer Analyst", "https://truist.wd1.myworkdayjobs.com/en-US/Careers/job/XMLNAME-2027-Truist-Asset-Finance---Real-Estate-Investment-Banking---Summer-Analyst-Program_R0110081", "pay"),
                     ("The Inroad, Truist summer 2027", "https://www.the-inroad.com/companies/truist/summer-internship/2027", "fiduciary listing, December 16 dates"),
                     ("newgrad.ai copy, Fiduciary Internship", "https://newgrad.ai/jobs/2027-fiduciary-internship-program-7c6fe18c", "length, start, teams"),
                     ("Extern, Truist guide", "https://www.extern.com/post/truist-internship-guide", "closing dates, investment banking pay"),
                     ("Yabot copy, Corporate Finance Analyst", "https://yabot.jobs/jobs/us/finance-accounting/2026-10-27/2027-corporate-finance-analyst-program-full-time-atlanta-ga-c43f635a-5ab1-4706-9aff-b93bed595cb6", "pay, closing date"),
                     ("LinkedIn copy, 2027 Finance Program", "https://www.linkedin.com/jobs/view/2027-finance-program-at-truist-4456101633", "GPA, graduation dates"))),
        ],
        faqs=[
            ("When does the Truist internship for summer 2028 open?", "January 1, 2027, says Truist, with applications closing January 15. An online information session is set for January 12 from 4 to 5 PM Eastern."),
            ("Is the Truist internship for summer 2027 still open?", "Mostly no. The wholesale and payments roles closed in mid-November. A fiduciary internship in Atlanta was still listed by a tracker in December, so check the Truist site."),
            ("How much do Truist interns make?", "Summer 2027 postings listed $41 to $45 an hour for wholesale banking and $38 to $48 for real estate investment banking."),
            ("What is the Truist interview process?", "The Inroad, a tracker, lists a video interview and then an in-person round. Truist does not publish the steps in detail."),
            ("What GPA does Truist want?", "3.2 on the wholesale and payments postings. The real estate banking role and the Finance Program asked for 3.0."),
        ],
        related=["corporate-banking-internship", "pnc-internship", "finance-internships-charlotte", "finance-internships-atlanta", "sophomore-finance-internships", "us-bank-internship", "finance-internship-resume", "how-to-get-a-return-offer"],
        cta=("Put January 1 and January 15 in your tracker before you close this tab.", "Open the tracker", "#recruit"),
    ),
    # ------------------------------------------------------------------ 5. U.S. Bank
    dict(
        slug="us-bank-internship", parent="corporate-banking-internship",
        h1="US Bank internship: the January wave, pay and full-time programs",
        title="US Bank Internship: Dates, Pay, Programs | M&A Prep",
        desc="The US Bank internship's main wave closed in October 2026. A smaller one is expected in early January. Pay, GPA rules, a sophomore fellowship and senior programs.",
        short="The US Bank internship runs about 10 weeks from June 7, 2027 and has two hiring waves. The main one opened September 8, 2026 and closed by early October. A smaller second wave usually comes in early January. Pay across the summer 2027 roles was $20 to $37.69 an hour, and most ask for, but do not require, a 3.0.",
        lede=["If you missed the fall, the next few weeks matter. Extern, a job site that tracks the bank, quotes U.S. Bank's own FAQ as saying a smaller wave of early careers roles arrives in early January. We could not open the FAQ page ourselves, so treat it as likely, not promised.",
              "A US Bank internship also covers more jobs than people expect. Extern counted 15 undergraduate tracks this cycle, from commercial real estate to portfolio management."],
        sections=[
            ("What happens in January?",
             p("Nobody outside the bank knows which roles will return. Here is how we would use the wait.")
             + ol("By January 2, have a resume for a credit role and one for a finance or accounting role.",
                  "Search \"2027 intern\" on careers.usbank.com on January 4, then every two days for three weeks. The bank says an application takes about 10 minutes.",
                  "Apply the first day. The roles in the fall wave were gone by October 8 or 9, about a month after they opened.",
                  f"Run the {a('corporate-banking-internship', 'other corporate banking programs')} next to it. One uncertain wave is not a plan.")
             + p("A Denver commercial real estate internship at $22.69 to $30.24 an hour was still shown on Internships.com when we checked. A copy of the national posting had expired on October 15. If the U.S. Bank site does not show it, it is closed.")),
            ("What does it pay, and what do they ask for?",
             tbl(["Fact", "Detail"], [
                 ["Range across summer 2027 internships", "$20.00 to $37.69 an hour (Extern's count)"],
                 ["Portfolio and Relationship Management", f"$21.25 to $28.32 an hour, about {hr(21.25)} to {hr(28.32)} for 40 hours"],
                 ["Dates", "Starts June 7, 2027, 10 weeks"],
                 ["GPA", "3.0 preferred, 3.3 preferred in Capital Markets. Extern found no hard minimum"],
                 ["Schedule", "Hybrid, three days in the office, on the portfolio role"],
                 ["Capital Markets internships", "Opened May 17, 2026 and closed June 4. Far earlier than the rest"],
                 ["Return offers and acceptance rate", "Not published"]])),
            ("I am a junior. What should I do first?",
             p("You are 20, you want summer 2027, and the big wave is over. Get ready for January, and apply to two other banks this week. If you wanted Capital Markets, that door closed in June, so look at credit or treasury instead. Those teams still read company numbers all day.",
               f"Then plan for the other half: the development programs below hire people in their last year. A summer at any bank, credit union or company finance team is enough to apply. Our {a('junior-year-finance-internships', 'junior year guide')} has the full order of moves.")),
            ("I am a senior. Is there anything left?",
             p("Yes, more than for most banks. U.S. Bank tells students to apply during the final year of school. It runs a rotation path of about two and a half years and a direct path of two to three years.")
             + tbl(["2027 full-time program", "Pay", "What we know"], [
                 ["Portfolio and Relationship Management, Cincinnati", "Not shown in the copy we read", "Grads December 2026 to June 2027, 3.0 GPA, starts July 12, 2027. Posting date unknown. Check first"],
                 ["Commercial Real Estate, Los Angeles and Newport Beach", "$75,905 to $89,300", "Three years, starts July 12, 2027. Asked for applications by October 23"],
                 ["Fixed Income, Macro and Commodities, New York", "$81,345 to $95,700", "Starts July 12, 2027, 3.3 preferred. No date shown"],
                 ["Finance, Treasury and Accounting rotation", "$71,400 to $84,000", "Two 13-month rotations. Closed around October 9"]])
             + p(f"The January wave may bring some of these back. If not, {a('finance-rotational-programs', 'finance rotational programs')} lists companies that hire later.")),
            ("I am a sophomore. Did I miss the good one?",
             p(f"For this year, yes. The Discover Us Finance and Banking Fellowship is four weeks, June 14 to July 9, 2027. It is remote, with a trip to Minneapolis in the first week. It pays $21.25 to $28.32 an hour and includes an interview for a summer 2028 internship. It targeted May 2029 grads, and it was open for only about 11 days: October 19 or 20 to October 30.",
               "At 19 your next step is the summer 2028 internship. Capital Markets could open as early as May 2027. The rest should follow in September.")),
            ("I am 17 or 18. Is it too early?",
             p("At 18, mostly. If the fellowship repeats, a freshman today would apply in October 2027. Write that down. Until then, take accounting and get one job where you handle money.",
               f"At 17 there is nothing at U.S. Bank that we could find. Many branches hire tellers after graduation, and that is a fair first line on a resume. More ideas are in {a('high-school-finance-internships', 'our high school guide')}.")),
            ("Can you explain how a bank makes money?",
             p("People freeze on this one, and it is the most basic question a bank can ask. Practice it with a small example bank. The numbers are ours.")
             + problem("Example: a one-branch bank",
                       "It holds $50M of deposits and pays 2% on them. It lends $40M at 6.5% and keeps $10M in cash at 4%. Bad loans cost 0.5% of lending. Running the branch costs $1.1M. What is the profit? What if deposits cost 3%?",
                       [("Interest earned", "$40M x 6.5% + $10M x 4%", "$3.0M"),
                        ("Interest paid", "$50M x 2%", "$1.0M"),
                        ("Net interest income", "$3.0M - $1.0M", "$2.0M"),
                        ("Profit before tax", "$2.0M - $0.2M - $1.1M", "$0.7M"),
                        ("If deposits cost 3%", "$3.0M - $1.5M - $0.2M - $1.1M", "$0.2M")],
                       "<b>Say this:</b> \"A bank earns the gap between what it lends at and what it pays savers, minus bad loans and costs. Here one extra point on deposits cuts profit from $0.7M to $0.2M, about 71%. That is why banks fight to keep cheap checking accounts.\"")),
            ("Similar roles in our tracker",
             openings(text=r"^u\.?s\.? bank|^(jll|keybank|bny|fifth third|bbva) .*2027", limit=8)),
            ("Sources",
             sources(("U.S. Bank, students", "https://careers.usbank.com/students", "early insight, internship and full-time paths"),
                     ("U.S. Bank, career development programs", "https://careers.usbank.com/global/en/student/career-development-programs/", "program lengths, final year"),
                     ("U.S. Bank, recruitment process", "https://careers.usbank.com/global/en/recruitment-process", "10-minute application"),
                     ("U.S. Bank, early insights", "https://careers.usbank.com/global/en/early_insights_program", "Discover Us"),
                     ("Extern, U.S. Bank guide", "https://www.extern.com/post/us-bank-internship-guide", "waves, pay range, GPA, Capital Markets dates"),
                     ("newgrad.ai copy, Portfolio and Relationship Management Intern", "https://newgrad.ai/jobs/2027-portfolio-and-relationship-management-summer-internship-36bc6b4d", "pay, start date, schedule"),
                     ("Nexxt copy, Discover Us Fellowship", "https://bridgingthegap.nexxt.com/jobs/2027-discover-us-finance-banking-fellowship-minneapolis-mn-3462149413-job.html", "dates, pay"),
                     ("Open Opportunities copy, Discover Us Fellowship", "https://openopportunities.org/opportunities/2027-discover-us-finance-banking-fellowship-at-u-s-bank/", "opening and closing dates"),
                     ("Prosple copy, Commercial Real Estate Intern", "https://prosple.com/graduate-employers/us-bank/jobs-internships/2027-commercial-real-estate-summer-intern", "expired October 15"),
                     ("Internships.com, U.S. Bank", "https://www.internships.com/c/u-s-bank", "Denver listing"),
                     ("Hiro copy, Portfolio and Relationship Management Program", "https://hirocareers.com/jobs/11ab9db8-ec17-4f80-8d65-cad133694ac6", "full-time, Cincinnati"),
                     ("Simplify copy, Commercial Real Estate Program", "https://simplify.jobs/p/1a416d37-8259-48de-8d63-cc41617b537b/Commercial-Real-Estate-Development-Program", "pay, dates"),
                     ("Bandana copy, Fixed Income program", "https://bandana.com/jobs/cd3e5d4a-9dd5-44a7-a7a3-c31bb2374e06", "pay, start"),
                     ("newgrad.ai copy, Finance, Treasury and Accounting rotation", "https://newgrad.ai/jobs/2027-finance-treasury-accounting-full-time-rotational-progra-5d9acb69", "pay, rotations"))),
        ],
        faqs=[
            ("When do US Bank internships open for summer 2027?", "The main wave opened September 8, 2026 and closed by about October 9. A smaller wave usually arrives in early January, based on the bank's FAQ as quoted by Extern."),
            ("How much does a US Bank internship pay?", "$20 to $37.69 an hour across the summer 2027 roles Extern reviewed. The portfolio management role listed $21.25 to $28.32."),
            ("Does US Bank require a 3.0 GPA?", "It is preferred on most internship postings, not required, by Extern's reading. Some full-time programs do ask for a 3.0."),
            ("What is the US Bank interview process?", "Search, apply, interview, decision. The bank does not publish the exact rounds, so prepare behavioral stories and be ready to explain how a bank earns money."),
            ("Does US Bank publish its acceptance rate?", "No. It also does not publish how many interns get a return offer."),
        ],
        related=["corporate-banking-internship", "pnc-internship", "truist-internship", "finance-internships-chicago", "finance-rotational-programs", "junior-year-finance-internships", "sophomore-finance-internships", "no-internship-junior-year-finance"],
        cta=("Get a heads-up when banks open their next wave.", "See live deadlines", "#recruit"),
    ),

#!/usr/bin/env python3
"""Firm pages: card companies, regional banks, Schwab, Northern Trust, Bloomberg and the Fed
(written Dec 22, 2026, brought up to date Jan 2, 2027). Built by career_build.py.

Every date and pay figure comes from the page named in that guide's Sources. Practice cases are
invented examples; their numbers are computed below so the worked answers cannot drift.
"""
from careerkit import a, card, mail, ol, openings, p, problem, qa, script_block, sources, tbl, ul


def x(url, text):
    """Outside link inside a table or paragraph."""
    return f'<a href="{url}" rel="noopener">{text}</a>'


TRU = "https://truist.wd1.myworkdayjobs.com/en-US/Careers/job/"
FRS = "https://rb.wd5.myworkdayjobs.com/en-US/FRS/job/"

# ---------------------------------------------------------------- arithmetic
wk = lambda annual: f"${annual / 52:,.0f}"          # annualized pay to a week, before tax
hr = lambda rate: f"${rate * 40:,.0f}"              # hourly pay to a 40-hour week, before tax
assert (wk(99_000), wk(109_000), wk(119_000), wk(89_000)) == ("$1,904", "$2,096", "$2,288", "$1,712")
assert (hr(24.05), hr(63), hr(18), hr(35), hr(25.24), hr(42.07)) == ("$962", "$2,520", "$720", "$1,400", "$1,010", "$1,683")
assert (hr(41), hr(45), hr(21.25), hr(28.32), hr(30), hr(26)) == ("$1,640", "$1,800", "$850", "$1,133", "$1,200", "$1,040")
assert (hr(26.01), hr(40.70), hr(30.80), wk(84_000), wk(72_100)) == ("$1,040", "$1,628", "$1,232", "$1,615", "$1,387")
assert round(26.01 * 40 * 52, -2) == 54_100
assert (wk(110_000), hr(48), wk(68_680), wk(80_800), wk(54_100)) == ("$2,115", "$1,920", "$1,321", "$1,554", "$1,040")
assert (hr(23), hr(23.5), hr(21), hr(20), hr(33)) == ("$920", "$940", "$840", "$800", "$1,320")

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
assert (round(1050 / 1.05), round(1050 / 1.06, 2)) == (1000, 990.57) and round(9.43 / 1000 * 100, 1) == .9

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
                 ["Business Analyst Intern", "Juniors", "August 12 or 13", "September 18"],
                 ["Investment Banking Summer Analyst, for summer <b>2028</b>", "Sophomores", "December 7", "One team at a time, December 12 to 17"]])
             + p("The Strategy Consulting dates are Capital One's own. The rest come from job-board records and a recruiter's post, so treat them as close, not exact.",
                 "On January 2, 2027 we searched \"2027\" and \"2028\" on the official job site. The only US student roles were data science and research internships for master's and PhD students. Three summer 2027 roles were posted in Toronto (finance, data science, data engineering), for people who can work in Canada.")),
            ("Capital One internship facts",
             tbl(["Question", "Answer"], [
                 ["Length", "10 weeks, June to August"],
                 ["Undergraduate tracks", "Business Analytics, Data Analytics, Strategy Consulting, Finance, Commercial Banking, Investment Banking, Management, Technology, Product, Cyber Security"],
                 ["Who could apply for summer 2027", "Students finishing a bachelor's degree by August 2028"],
                 ["Business Analyst Intern pay", f"$99,000 annualized in Chicago, Plano and Richmond (about {wk(99_000)} a week), $109,000 in McLean (about {wk(109_000)}), $119,000 in New York (about {wk(119_000)}), from the summer 2027 posting"],
                 ["Sophomore program pay", f"$89,000 annualized in McLean, about {wk(89_000)} a week"],
                 ["Investment banking pay, summer 2028", f"$110,000 annualized, about {wk(110_000)} a week"],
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
                 ["<b>19, sophomore</b>", "Two doors have shut: the early program in August, and summer 2028 investment banking in mid-December. Your next shot is the summer 2028 Business Analyst or Strategy internship, likely in August 2027", "One case a week from January. Take a statistics class if you can"],
                 ["<b>18, freshman</b>", "The early program is 10 weeks with housing. Capital One describes it as for second-year students, though another of its pages says first or second year. Expect the summer 2028 version in August 2027, right as you start sophomore year", "Set an alert for August 1, 2027. It was open about two weeks last time. If you want banking, set a second one for December 1, 2027"],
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
                     ("Capital One job search for \"2027\"", "https://www.capitalonecareers.com/search-jobs/2027", "what was listed on January 2, 2027"),
                     ("Sifter, Capital One posting record", "https://sifter.finance/jobs/firm/capital-one", "December dates for investment banking, Toronto roles"),
                     ("WayUp copy, Investment Banking Summer Analyst 2028", "https://www.wayup.com/i-Financial-Services-j-Investment-Banking-Summer-Internship-Analyst-KippsDeSanto-Summer-2028-Capital-One-401539450231978/", "pay, graduation by July 2029"),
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
            ("Is the Capital One internship for summer 2027 still open?", "Not for US undergraduates, as far as we can see. A search of the official job site on January 2, 2027 showed only master's and PhD roles in the US."),
            ("How much does a Capital One internship pay?", "The summer 2027 Business Analyst Intern posting listed $99,000 to $119,000 annualized depending on the city, about $1,904 to $2,288 a week before tax. Other tracks have their own rates."),
            ("What is the Capital One internship acceptance rate?", "Capital One does not publish it. The useful number is the window: some programs were open five days."),
            ("Does Capital One give case interviews to interns?", "Yes for business analyst and strategy roles. Expect a mini case first, then more cases on Power Day. Finance and other tracks can lean more on job fit and behavioral questions."),
            ("Is Capital One hiring summer 2028 interns?", "Investment banking already did: the postings went up December 7, 2026 and came down between December 12 and 17. Business Analyst and Strategy roles for summer 2028 have not been posted. Last cycle they opened in August."),
            ("Are Capital One cases as math-heavy as Reddit says?", "Capital One says so itself. Its Business Analyst interview page tells candidates to be ready for a good deal of math, and its practice case is built on a break-even question."),
        ],
        related=["corporate-finance-internship", "american-express-internship", "consulting-case-interview", "finance-rotational-programs", "mental-math-finance-interviews", "junior-year-finance-internships", "no-return-offer-finance", "wells-fargo-internship"],
        cta=("Case math gets easier when you do a little every day. Practice free.", "Start training", "#train"),
    ),
    # ------------------------------------------------------------------ 2. American Express
    dict(
        slug="american-express-internship", parent="corporate-finance-internship",
        h1="American Express internship: pay, dates and how fast jobs close",
        title="American Express Internship 2027: Pay and Dates | M&A Prep",
        desc="American Express internship guide: 10 weeks, $24.05 to $63 an hour, how long each posting stayed up, the sophomore program, and what is left for summer 2027.",
        short="The American Express internship is a paid 10-week summer program for juniors, with applications in August and September. The 2027 finance postings asked for applications by October 1, 2026. Pay was $24.05 to $63 an hour plus a sign-on bonus. On January 2, 2027 the US job board showed no campus roles, though single analyst jobs kept appearing in December.",
        lede=["An American Express internship is not one program. You pick a function (finance, credit risk, pricing, marketing, technology) and apply to that posting. The title is the same on all of them, so read the second half of the job name before you click.",
              "Two things here are worth knowing. Sophomores get their own finance internship. And Amex keeps adding single analyst jobs for months after the banks finish, each one open for about a week."],
        sections=[
            ("Nothing was posted on January 2. Here is why to keep looking",
             tbl(["Role", "Went up", "Came down", "Days"], [
                 ["Analyst, Strategic Planning, New York", "December 15", "December 29", "14"],
                 ["Financial Analyst, New York", "December 7", "December 21", "14"],
                 ["Analyst, Transaction Monitoring (risk), New York", "December 1", "December 22", "21"],
                 ["Full-Time Analyst, Commercial Rating and Underwriting, Utah", "November 30", "December 4", "4"],
                 ["Financial Analyst, New York", "November 23", "November 25", "2"]])
             + p("All five are closed. They are here to show the rhythm. Sifter, a job tracker, recorded those dates and says the last nine student-level postings at Amex stayed up a median of 8 days.",
                 "On January 2, 2027 we searched \"Campus Undergraduate\" on the company's own job board and got zero results. Most analyst jobs listed in the US that day asked for two to four years of experience. The closest to entry level was a compliance analyst job in Charlotte that wants one to three years, listed until about January 10. Check the years before you write a cover letter. Summer 2027 finance, strategy and credit internships closed around October 1.",
                 "The fix is dull and it works. Set an alert for \"analyst\" in New York, Phoenix and Salt Lake City, look twice a week, and apply the same day.")),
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
             ul(f"<b>21, senior.</b> You still have a chance here, one posting at a time. Campus full-time roles for people graduating December 2026 to June 2027 have opened since September. Posted pay for the New York data role was $78,000 to $124,750 plus bonus. Enterprise Strategy, the in-house consulting team, listed $65,500 to $102,500 and asked for applications by September 25. Those are closed now, but they tell you the pay. Look twice a week, and read {a('finance-jobs-without-internship', 'finance jobs without an internship')} for more places like this.",
                f"<b>20, junior.</b> Summer 2027 has closed here. Apply to corporate finance teams that recruit into spring ({a('off-cycle-finance-internships', 'off-cycle list')}), then try the full-time campus roles from August 2027.",
                "<b>19, sophomore.</b> The Sophomore Finance internship for 2027 closed October 1. Your next window is the junior internship: August 2027. Put August 1 in your calendar and have a resume ready before you go back to school.",
                "<b>18, freshman.</b> You are seven months early for something good. The Sophomore Finance internship for summer 2028 should open around August 2027, when you are a sophomore. Take accounting before then.",
                f"<b>17, high school senior.</b> Amex lists nothing for high school students. Build the habit of tracking real numbers for a club or a job, and see {a('high-school-finance-internships', 'what high schoolers can do')}.")),
            ("Corporate finance internships that are still taking people",
             openings(text=r"^american express|(corporate finance|corporate development|risk management|institutional client)", limit=8)),
            ("Sources",
             sources(("American Express, student programs", "https://www.americanexpress.com/en-us/careers/student-programs/global-students-page.html", "lengths, who can apply, months, interview rounds, offices"),
                     ("Simplify copy, Finance Intern 2027", "https://simplify.jobs/p/7fd8ac56-9d13-4747-b221-6bbabcc73122/Finance-Intern", "pay, dates, graduation range, sponsorship"),
                     ("Hiring.camp copy, Sophomore Finance 2027", "https://hiring.camp/job/campus-undergraduate-summer-internship-program-2027-at-american-express-POVBZQ", "opening and closing dates"),
                     ("USNLX copy, Strategy and Analytics, Credit and Fraud Risk", "https://veterans.usnlx.com/new-york-ny/campus-undergraduate-summer-internship-program-2027-strategy-analytics-credit-fraud-risk-new-york-ny/87BCD03ED11D498FA837FA756C6D24E0/job/", "September 30 date"),
                     ("American Express job board", "https://egug.fa.us2.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1/jobs?keyword=campus", "searched January 2, 2027"),
                     ("Sifter, American Express posting record", "https://sifter.finance/jobs/firm/american-express", "dates each role went up and came down, 8-day median"),
                     ("Spectrum Careers copy, Data and Analytics full-time", "https://thespectrumcareers.com/LandingPage/GetJobDescription?rid=yKJPXVj5uB0e7ixvcgo%252fAA%253d%253d", "pay, November 1 date"),
                     ("University of Florida copy, Enterprise Strategy full-time", "https://careerhub.ufl.edu/jobs/american-express-campus-undergraduate-full-time-analyst-2027-ny-new-york/", "pay, September 25 date"))),
        ],
        faqs=[
            ("When do American Express internships open for summer 2027?", "They opened August 3, 2026. The finance postings asked for applications by October 1. The company's own page says August to September for undergraduates."),
            ("Are American Express internships for summer 2027 still open?", "Not that we could find. A search for campus roles on the company's job board on January 2, 2027 returned nothing in the US. Single analyst jobs still appear, usually for about a week."),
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
        h1="PNC internship: postings vanish fast, and some come back",
        title="PNC Internship: Summer 2027 Roles, Pay, Dates | M&A Prep",
        desc="PNC internship guide for summer 2027: the role listed on January 2, $18 to $42.07 an hour, the 3.0 and 3.2 GPA lines, and how long each posting really stays up.",
        short="The PNC internship is a 10-week paid summer program, and PNC posts new ones into winter. On January 2, 2027 its student page listed one: Commercial and Corporate Banking in Cincinnati, put back up on December 29. Pay on summer 2027 postings runs from $18 to $42.07 an hour. Many postings say to expect only two business days online.",
        lede=["PNC does something most banks do not say out loud. It tells you how long a job will stay up, and the answer is often two business days. Miss a Tuesday and Wednesday and you miss the PNC internship you wanted.",
              "The good half of that story: PNC says it may re-post openings through the winter, and it just did. A job that closed on December 9 came back on December 29. If you missed the fall rush, you have to look more often than other people."],
        sections=[
            ("What was up on January 2, 2027",
             card("Corporate and Institutional Banking Intern, Commercial and Corporate Banking", [
                 "Cincinnati, summer 2027, 10 weeks. Search for R243321 on PNC's career site.",
                 f"$25.24 to $42.07 an hour, about {hr(25.24)} to {hr(42.07)} for a 40-hour week before tax.",
                 "Sophomores and juniors, 3.2 GPA.",
                 "The text says to expect two business days. It was on day four when we looked, so it can go at any time. If the number finds nothing, it is closed."], tag="Re-posted December 29")
             + p("No development program for 2027 grads was on the student page that day. Two that were up on December 22 had gone.")),
            ("How long do PNC jobs really stay up?",
             tbl(["Posting, now closed", "Up", "Down", "Days"], [
                 ["Business Credit Intern", "November 13", "November 17", "4"],
                 ["Asset Management Group Intern", "November 25", "December 1", "6"],
                 ["Treasury Management Intern", "November 30", "December 11", "11"],
                 ["Commercial and Corporate Banking Intern, Cincinnati", "December 1", "December 9", "8, then back on December 29"],
                 ["Retail Banking Development Program, full-time", "December 1", "December 23", "22"],
                 ["Data, Modeling and Analytics Intern", "December 7", "December 21", "14"],
                 ["Product Innovation Intern", "December 7", "December 24", "17"]])
             + p("Sifter, a job tracker, recorded these. Across 19 PNC student postings the middle one lasted 11 days. So two days is a warning, not a promise. Plan for four.")),
            ("What PNC pays and asks for",
             tbl(["Summer 2027 posting", "Pay an hour", "40-hour week, before tax", "GPA", "Year"], [
                 ["Commercial and Corporate Banking", "$25.24 to $42.07", f"{hr(25.24)} to {hr(42.07)}", "3.2", "Sophomore or junior"],
                 ["Asset Management Group, Philadelphia", "$18 to $35", f"{hr(18)} to {hr(35)}", "3.2", "Junior"],
                 ["Data, Modeling and Analytics", "$18 to $35", f"{hr(18)} to {hr(35)}", "3.2", "Junior"],
                 ["Retail Banking", "$18 to $35", f"{hr(18)} to {hr(35)}", "3.0", "Sophomore or junior"]])
             + p("All run 10 weeks. Only the first was listed on January 2. The other three are closed and show you the usual pay. PNC works in the office, and the postings we read offer no visa sponsorship and no STEM OPT.",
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
                 "None were listed on January 2. PNC re-posts some jobs, so a search twice a week through March is worth five minutes.",
                 "The retail program, closed December 23, listed $39,100 to $126,500. That is one very wide range for many levels. Ask the recruiter for the starting number.",
                 f"No internship behind you? Read {a('finance-jobs-without-internship', 'finance jobs without an internship')} first."], tag="Senior")
             + card("20, summer 2027 is your internship", [
                 "Look up R243321 first if you could live in Cincinnati for a summer.",
                 "Then keep the routine going through March. PNC says to check back over the winter.",
                 "Below a 3.2? The retail internship asks for 3.0."], tag="Junior")
             + card("19, and yes, you can apply now", [
                 "R243321 takes sophomores. So did the retail internship before it closed.",
                 f"A retail summer at 19 is a real bank name for junior recruiting. See {a('sophomore-finance-internships', 'sophomore internships')}."], tag="Sophomore")
             + card("17 or 18", [
                 "None of the internships we read take freshmen or high school students.",
                 "A part-time teller or store job teaches you to talk about money with strangers, which is most of retail banking.",
                 "Freshmen: get your GPA above 3.2 now. It is the line on most of these jobs."], tag="Not yet")),
            ("Other commercial banking openings",
             openings(text=r"^pnc |^(keybank|fifth third|citi|scotiabank) .*(commercial|corporate banking|real estate)", limit=8)),
            ("Sources",
             sources(("PNC, Students and Graduates jobs", "https://careers.pnc.com/global/en/c/students-graduates-jobs", "what was listed on January 2, 2027"),
                     ("Sifter, PNC posting record", "https://sifter.finance/jobs/firm/pnc", "dates each role went up and came down, 11-day median"),
                     ("PNC, internships", "https://careers.pnc.com/global/en/pnc-internships", "August opening, September 16, winter re-posts, interview style"),
                     ("PNC, development programs", "https://careers.pnc.com/global/en/pnc-development-programs", "program lengths"),
                     ("PNC, Product Innovation Intern R243716", "https://careers.pnc.com/global/en/job/R243716/Product-Innovation-Undergraduate-Intern", "junior status, 3.2 GPA"),
                     ("PNC, Retail Banking Summer Intern R243713", "https://careers.pnc.com/global/en/job/R243713/Retail-Banking-Summer-Intern-Program-Financial-Wellness-Solutions", "pay, GPA, two business days"),
                     ("PNC, Retail Banking Development Program R243365", "https://careers.pnc.com/global/en/job/R243365/Retail-Banking-Development-Program-Financial-Wellness-Solutions", "pay range, car, GPA"),
                     ("PNC, Commercial and Corporate Banking Intern R243321", "https://pnc.wd5.myworkdayjobs.com/en-US/External/job/Corporate---Institutional-Banking-Undergraduate-Intern---Commercial---Corporate-Banking_R243321", "pay, GPA, years"),
                     ("PNC, Data, Modeling and Analytics Intern R243877", "https://careers.pnc.com/global/en/job/R243877/Data-Modeling-and-Analytics-Undergraduate-Intern", "pay, GPA"),
                     ("Internships.com copy, Asset Management Group Intern", "https://www.internships.com/posting/asset-management-group-undergraduate-intern-pnc-680010192", "pay, 10 weeks"))),
        ],
        faqs=[
            ("Is PNC still hiring interns for summer 2027?", "One summer role was on its student page on January 2, 2027: Commercial and Corporate Banking in Cincinnati. It can close any day. PNC also says roles may be re-posted through the winter."),
            ("How much does a PNC internship pay?", "Summer 2027 postings list $18 to $35 an hour for most groups and $25.24 to $42.07 for Commercial and Corporate Banking."),
            ("What GPA do you need for a PNC internship?", "3.2 for most of the internships we read, and 3.0 for Retail Banking."),
            ("How long does a PNC job posting stay open?", "Many postings say to expect two business days. Sifter, a job tracker, measured a middle value of 11 days across 19 PNC student postings. Apply the day you see one."),
            ("What is the PNC internship interview like?", "PNC describes behavioral interviews. Bring two or three short stories with a clear result, and know why you picked that line of business."),
        ],
        related=["corporate-banking-internship", "us-bank-internship", "truist-internship", "finance-jobs-without-internship", "finance-internships-philadelphia", "wealth-management-internship", "junior-year-finance-internships", "gpa-for-investment-banking"],
        cta=("Keep every posting date in one place, so a two-day window does not pass you by.", "Track your applications", "#recruit"),
    ),
    # ------------------------------------------------------------------ 4. Truist
    dict(
        slug="truist-internship", parent="corporate-banking-internship",
        h1="Truist internship: 17 summer 2028 jobs are open until January 15",
        title="Truist Internship 2028: Open Until January 15 | M&A Prep",
        desc="The Truist internship for summer 2028 is open until January 15, 2027: 17 postings at $48 an hour. Every group and city, a day-by-day plan, and news for juniors.",
        short="The Truist internship for summer 2028 is open now and closes January 15, 2027. Seventeen Summer Analyst postings went up on January 1. Each pays $48 an hour, about $1,920 for a 40-hour week before tax, and takes students graduating in December 2028 or spring 2029. On January 2 we found no summer 2027 roles left.",
        lede=["Almost every bank is vague about dates. Truist is not. It said its summer 2028 window would run January 1 to 15, 2027, and on January 1 the jobs went up.",
              "If you are a sophomore who wants a Truist internship, you have less than two weeks and the whole list in front of you. Juniors and seniors: your honest answer is further down, and it is shorter."],
        sections=[
            ("All 17 postings, by group",
             tbl(["Group", "Cities"], [
                 [x(TRU + "Atlanta-GA/XMLNAME-2028-Investment-Banking-Summer-Analyst---Industry-Coverage---Real-Estate-Investment-Banking--Internship-_R0123139-1", "Investment Banking, industry teams and real estate"), "Atlanta, New York, Charlotte"],
                 [x(TRU + "Chicago-IL/XMLNAME-2028-Investment-Banking-Summer-Analyst---Industrials---Services---Chicago--IL--Internship-_R0123154", "Investment Banking, Industrials and Services"), "Chicago"],
                 [x(TRU + "Atlanta-GA/XMLNAME-2028-Leveraged-Finance-Summer-Analyst--Internship-_R0123166-1", "Leveraged Finance"), "Atlanta"],
                 [x(TRU + "New-York-NY/XMLNAME-2028-Equity-Capital-Markets-Summer-Analyst--Internship-_R0123167-1", "Equity Capital Markets"), "New York"],
                 [x(TRU + "New-York-NY/XMLNAME-2028-Investment-Grade-Debt-Capital-Markets-Summer-Analyst--Internship-_R0123163-1", "Investment Grade Debt Capital Markets"), "New York, Atlanta"],
                 [x(TRU + "New-York-NY/XMLNAME-2028-Sales---Trading-Summer-Analyst--Internship-_R0123156-1", "Sales and Trading"), "New York, Atlanta, Charlotte"],
                 [x(TRU + "New-York-NY/XMLNAME-2028-Equity-Research-Summer-Analyst--Internship-_R0123158-1", "Equity Research"), "New York, Atlanta"],
                 [x(TRU + "Charlotte-NC/XMLNAME-2028-Corporate-Banking-Summer-Analyst_R0123233", "Corporate Banking"), "Charlotte, Atlanta, New York"],
                 [x(TRU + "Houston-TX/XMLNAME-2028-Energy-Corporate-Banking-Summer-Analyst_R0123234", "Energy Corporate Banking"), "Houston"],
                 [x(TRU + "Atlanta-GA/XMLNAME-2028-Middle-Market-Sponsors---Corporate-Finance-Summer-Analyst_R0123236", "Middle Market Sponsors and Corporate Finance"), "Atlanta"],
                 [x(TRU + "Atlanta-GA/XMLNAME-2028-Wholesale-Credit-Delivery-Summer-Analyst_R0123237", "Wholesale Credit Delivery"), "Atlanta"],
                 ["Structured Credit, Project Finance", "Atlanta"],
                 ["Derivatives Solutions, FX Solutions", "Charlotte, Atlanta"],
                 ["Public Finance, Securitized Products", "New York"]])
             + p("All 17 share the same terms: about 10 weeks, $48 an hour and a graduation date of December 2028 or May or June 2029. Sixteen of them say no visa sponsorship, and the Corporate Banking one does not mention it. They ask for strong grades but print no GPA number. Interns who do well can be offered a full-time job.",
                 "Checked January 2, 2027. Some postings show an end date of January 16, but the company says January 15. Use the earlier one.")),
            ("Which one should you pick?",
             p("The pay is the same everywhere, so pick by the work. If you like reading a company's numbers but not pitching, look at Corporate Banking or Wholesale Credit Delivery. If you check markets every morning for fun, Sales and Trading or Equity Research. Houston's energy job suits someone with a real reason to live in Houston.",
               f"New to these names? Start with the {a('corporate-banking-internship', 'corporate banking guide')} and the {a('equity-research-internship', 'equity research guide')}.")
             + tbl(["Date", "Do this", "Done when"], [
                 ["Sat Jan 2 to Sun Jan 3", "Read four postings. Choose two at most. Get your resume to one page", "You can say in one line why that group"],
                 ["Mon Jan 4 to Wed Jan 6", "Ask one person to read the resume. Submit. Do not wait for the info session", "You have the confirmation email"],
                 ["Thu Jan 7 to Mon Jan 11", "Practice \"Why Truist?\" and \"Tell me about yourself\" on camera", "Both are under 90 seconds"],
                 ["Tue Jan 12, 4 to 5 PM Eastern", "Join the online information session", "You wrote down two names and one fact"],
                 ["Wed Jan 13 to Fri Jan 15", "Send one short thank-you. Fix anything the portal marks as missing", "Closed on January 15"]])
             + mail("Thank you from the January 12 session", "Hi [Name],\nThank you for speaking at the 2028 Summer Analyst session today. Your point about [one real thing they said] helped me choose between Corporate Banking and Credit Delivery.\nI applied on January 5 for [role]. If you have ten minutes in the next few weeks, I would like to ask what a good first month looks like on your team.\nThank you,\n[Your name], [School], Class of 2029")
             + p("Under 18? Use a school email, keep any call online or by phone, and tell a parent or teacher who you are talking to.")),
            ("What the 2027 season looked like",
             tbl(["Summer 2027 role", "Pay", "Posted", "Closed"], [
                 ["Wholesale Client Coverage and Credit", f"$41 to $45 an hour (about {hr(41)} to {hr(45)} a week)", "November 5", "November 16"],
                 ["Enterprise Payments", f"$41 an hour (about {hr(41)} a week)", "November 5", "November 17"],
                 ["Real Estate Investment Banking, Atlanta", "$38 to $48 an hour", "December 8", "December 16"],
                 ["Investment Banking Summer Analyst", "$48 an hour, says Extern", "August", "Mid-September"]])
             + p("All four are closed. The wholesale role ran 10 weeks: one of training and nine on the desk. It asked for a 3.2 GPA and a graduation date from December 2027 to June 2028. The first two jobs did not stay up two weeks.",
                 f"Truist does not publish an acceptance rate or a return-offer rate. For how to read those anyway, see {a('how-to-get-a-return-offer', 'how to get a return offer')}.")),
            ("Junior or senior? Here is the honest part",
             p("On January 2 a search for \"2027\" on Truist's job site returned nothing. That means no summer 2027 internship and no 2027 full-time program was posted that day.")
             + ul("<b>20, junior.</b> There is one thread left. On December 2 Truist opened a wholesale posting only for its own 2026 interns. The text said roles open to other candidates would be posted later if places were left. Set an alert, but do not count on it. If you graduate in spring 2028, the January window is not for you. It is for the class after you.",
                  f"<b>20, and you want something real today.</b> {a('us-bank-internship', 'U.S. Bank')} expects a small January wave, and our {a('junior-year-finance-internships', 'junior year page')} lists jobs that are open now.",
                  "<b>21, senior.</b> The two-year Wholesale Analyst Program went up November 30 and came down around December 10. It paid $85,000 to $93,500, asked for a 3.2 and started with four to six weeks of training. The Corporate Finance Analyst program paid $100,000 and closed November 2. Use those numbers to judge other offers.",
                  f"<b>21, next step.</b> Search regular job pages for \"credit analyst\" too, not just the campus section. Start with {a('finance-jobs-without-internship', 'jobs that do not need an internship')}.")
             + script_block("Example answer: \"Why credit and not investment banking?\"", "\"I like deciding whether a company can pay, more than selling the idea. In my accounting class I compared two restaurant chains with the same sales. One had twice the debt and half the cash. I kept thinking about which one I would lend to and why. A credit team asks that question every day, and I would learn it across different industries.\"")),
            ("Younger readers, in one minute",
             p("<b>19, sophomore.</b> This is your window. If you graduate in spring 2029, or a semester early, you fit every posting above.",
               "<b>18, freshman.</b> Not this January. If Truist repeats the window, yours opens January 2028. Save one posting now as a PDF, so you know a year ahead what they ask for.",
               f"<b>17, high school senior.</b> Truist's student page lists nothing for you that we could find. Your move is a bank or credit union job in town, plus {a('high-school-finance-internships', 'the high school list')}.")),
            ("Other 2028 programs with dates near January",
             openings(text=r"^truist|^(rbc|lazard|perella|baird|jefferies|stephens|raymond james|harris williams) .*2028", limit=8)),
            ("Sources",
             sources(("Truist, 2028 Summer Analyst information session", "https://careers.truist.com/us/en/event/6b215cb4cc8a7af20c90d5eb/Discover-Your-Future-at-Truist-2028-Summer-Analyst-Information-Session", "January 1 and 15 dates, groups, session time"),
                     ("Truist, 2028 Corporate Banking Summer Analyst", TRU + "Charlotte-NC/XMLNAME-2028-Corporate-Banking-Summer-Analyst_R0123233", "pay, graduation dates, length"),
                     ("Truist, 2028 Sales and Trading Summer Analyst", TRU + "New-York-NY/XMLNAME-2028-Sales---Trading-Summer-Analyst--Internship-_R0123156-1", "pay, cities, end date"),
                     ("Sifter, Truist posting record", "https://sifter.finance/jobs/firm/truist", "dates the 2027 roles went up and came down"),
                     ("Truist, student programs", "https://careers.truist.com/us/en/urstudent", "program list"),
                     ("Truist, Wholesale Client Coverage and Credit Intern", "https://truist.wd1.myworkdayjobs.com/en-US/Careers/job/XMLNAME-2027-Wholesale-Client-Coverage---Credit-Summer-Intern--Internship-_R0121545", "pay, GPA, weeks"),
                     ("Truist, Enterprise Payments Intern", "https://truist.wd1.myworkdayjobs.com/en-US/Careers/job/XMLNAME-2027-Enterprise-Payments-Summer-Intern_R0121539", "pay"),
                     ("Truist, return-intern posting", "https://truist.wd1.myworkdayjobs.com/en-US/Careers/job/XMLNAME-2027-Wholesale-Summer-Analyst-Program--Client-Coverage---Credit-and-Enterprise-Payments--Return-Intern-_R0122239", "possible later wave"),
                     ("Truist, Wholesale Analyst Programs", "https://truist.wd1.myworkdayjobs.com/en-US/Careers/job/XMLNAME-2027-Wholesale-Analyst-Programs--Client-Coverage---Credit_R0122263", "full-time pay, cities, training"),
                     ("Truist, Real Estate Investment Banking Summer Analyst", "https://truist.wd1.myworkdayjobs.com/en-US/Careers/job/XMLNAME-2027-Truist-Asset-Finance---Real-Estate-Investment-Banking---Summer-Analyst-Program_R0110081", "pay"),
                     ("The Inroad, Truist summer 2027", "https://www.the-inroad.com/companies/truist/summer-internship/2027", "interview rounds"),
                     ("Extern, Truist guide", "https://www.extern.com/post/truist-internship-guide", "closing dates, investment banking pay"),
                     ("Yabot copy, Corporate Finance Analyst", "https://yabot.jobs/jobs/us/finance-accounting/2026-10-27/2027-corporate-finance-analyst-program-full-time-atlanta-ga-c43f635a-5ab1-4706-9aff-b93bed595cb6", "pay, closing date"))),
        ],
        faqs=[
            ("When does the Truist internship for summer 2028 open?", "It opened January 1, 2027 and closes January 15. An online information session is set for January 12 from 4 to 5 PM Eastern."),
            ("Is the Truist internship for summer 2027 still open?", "No. A search of the Truist job site on January 2, 2027 found no 2027 roles. The wholesale and payments internships closed in mid-November."),
            ("How much do Truist interns make?", "Summer 2028 postings list $48 an hour. Summer 2027 postings listed $41 to $45 for wholesale banking and $38 to $48 for real estate investment banking."),
            ("What is the Truist interview process?", "The Inroad, a tracker, lists a video interview and then an in-person round. Truist does not publish the steps in detail."),
            ("What GPA does Truist want?", "The summer 2028 postings ask for strong academic performance and give no number. The 2027 wholesale and payments postings asked for a 3.2."),
        ],
        related=["corporate-banking-internship", "pnc-internship", "finance-internships-charlotte", "finance-internships-atlanta", "sophomore-finance-internships", "us-bank-internship", "finance-internship-resume", "how-to-get-a-return-offer"],
        cta=("Put January 12 and January 15 in your tracker before you close this tab.", "Open the tracker", "#recruit"),
    ),
    # ------------------------------------------------------------------ 5. U.S. Bank
    dict(
        slug="us-bank-internship", parent="corporate-banking-internship",
        h1="US Bank internship: the January wave, and one program open for seniors",
        title="US Bank Internship: Dates, Pay, Programs | M&A Prep",
        desc="The US Bank internship's main wave closed in October 2026 and a smaller one is expected in January. Pay, GPA rules, and a 2027 program open until January 18.",
        short="The US Bank internship runs about 10 weeks from June 7, 2027 and has two hiring waves. The main one closed by early October. A smaller one usually comes in early January, but nothing was posted on January 2. Pay is $20 to $37.69 an hour. One full-time program for 2027 grads is open until January 18.",
        lede=["If you missed the fall, the next few weeks matter. Extern, a job site that tracks the bank, quotes U.S. Bank's own FAQ as saying a smaller wave of early careers roles arrives in early January. We could not open the FAQ page ourselves, so treat it as likely, not promised.",
              "A US Bank internship also covers more jobs than people expect. Extern counted 15 undergraduate tracks this cycle, from commercial real estate to portfolio management."],
        sections=[
            ("Seniors: this one is open until January 18",
             card(x("https://careers.usbank.com/global/en/job/UBNAGLOBAL20260039027EXTERNALENGLOBAL/2027-Business-Banking-Rotational-Development-Program", "2027 Business Banking Rotational Development Program"), [
                 "Gresham, Oregon or Englewood, Colorado. Starts July 12, 2027.",
                 f"$68,680 to $80,800 a year, about {wk(68_680)} to {wk(80_800)} a week before tax.",
                 "Three ten-month rotations, learning to sell to small businesses and judge their loans.",
                 "For people graduating December 2026 or spring 2027. A 3.0 GPA is preferred, not required.",
                 "You need a way to reach clients within 30 miles, and three or more days a week in the office.",
                 "Posted December 28. The bank can close it early, so apply by Friday, January 8."], tag="Full-time, class of 2027")
             + p("Be honest with yourself about the job. You will call on business owners. If that sounds fun, this is a good first job in lending. If it sounds awful, keep looking.")),
            ("What happens in January for interns?",
             p("Nobody outside the bank knows which internships will return. On January 2, 2027 a search for \"intern\" on the official site found none. Here is how we would use the wait.")
             + ol("This weekend, finish one resume for a credit role and one for a finance or accounting role.",
                  "Search \"2027 intern\" on careers.usbank.com on Monday, January 4, then every two days for three weeks. The bank says an application takes about 10 minutes.",
                  "Apply the first day. The roles in the fall wave were gone by October 8 or 9, about a month after they opened.",
                  f"Run the {a('corporate-banking-internship', 'other corporate banking programs')} next to it. One uncertain wave is not a plan.")
             + p("Job boards still show old U.S. Bank internships, including one in Denver. If the bank's own site does not show a job, it is closed.")),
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
             p("You are 20, you want summer 2027, and the big wave is over. Get ready for the January wave, and apply to two other banks by Friday, January 8. If you wanted Capital Markets, that door closed in June, so look at credit or treasury instead. Those teams still read company numbers all day.",
               f"Then plan for the other half: the development programs below hire people in their last year. A summer at any bank, credit union or company finance team is enough to apply. Our {a('junior-year-finance-internships', 'junior year guide')} has the full order of moves.")),
            ("What did the other senior programs pay?",
             p("U.S. Bank tells students to apply during the final year of school. It runs a rotation path of about two and a half years and a direct path of two to three years. These 2027 programs are closed. They show you the going rate.")
             + tbl(["2027 full-time program, now closed", "Pay", "What we know"], [
                 ["Commercial Real Estate, Los Angeles and Newport Beach", "$75,905 to $89,300", "Three years, starts July 12, 2027. Asked for applications by October 23"],
                 ["Fixed Income, Macro and Commodities, New York", "$81,345 to $95,700", "Starts July 12, 2027, 3.3 preferred"],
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
                     ("Internships.com, U.S. Bank", "https://www.internships.com/c/u-s-bank", "an old listing that is still shown"),
                     ("U.S. Bank, 2027 Business Banking Rotational Development Program", "https://usbank.wd1.myworkdayjobs.com/US_Bank_Careers/job/Gresham-OR/XMLNAME-2027-Business-Banking-Rotational-Development-Program_2026-0039027", "pay, dates, graduation range, January 18 end date"),
                     ("Simplify copy, Commercial Real Estate Program", "https://simplify.jobs/p/1a416d37-8259-48de-8d63-cc41617b537b/Commercial-Real-Estate-Development-Program", "pay, dates"),
                     ("Bandana copy, Fixed Income program", "https://bandana.com/jobs/cd3e5d4a-9dd5-44a7-a7a3-c31bb2374e06", "pay, start"),
                     ("newgrad.ai copy, Finance, Treasury and Accounting rotation", "https://newgrad.ai/jobs/2027-finance-treasury-accounting-full-time-rotational-progra-5d9acb69", "pay, rotations"))),
        ],
        faqs=[
            ("When do US Bank internships open for summer 2027?", "The main wave opened September 8, 2026 and closed by about October 9. A smaller wave usually arrives in early January, based on the bank's FAQ as quoted by Extern. None were posted on January 2, 2027."),
            ("How much does a US Bank internship pay?", "$20 to $37.69 an hour across the summer 2027 roles Extern reviewed. The portfolio management role listed $21.25 to $28.32."),
            ("Does US Bank have jobs for 2027 graduates?", "Yes. The 2027 Business Banking Rotational Development Program in Oregon and Colorado is open until January 18, 2027 and pays $68,680 to $80,800."),
            ("Does US Bank require a 3.0 GPA?", "It is preferred on most internship postings, not required, by Extern's reading. Some full-time programs do ask for a 3.0."),
            ("What is the US Bank interview process?", "Search, apply, interview, decision. The bank does not publish the exact rounds, so prepare behavioral stories and be ready to explain how a bank earns money."),
            ("Does US Bank publish its acceptance rate?", "No. It also does not publish how many interns get a return offer."),
        ],
        related=["corporate-banking-internship", "pnc-internship", "truist-internship", "finance-internships-chicago", "finance-rotational-programs", "junior-year-finance-internships", "sophomore-finance-internships", "no-internship-junior-year-finance"],
        cta=("Get a heads-up when banks open their next wave.", "See live deadlines", "#recruit"),
    ),
    # ------------------------------------------------------------------ 6. Charles Schwab
    dict(
        slug="charles-schwab-internship", parent="wealth-management-internship",
        h1="Charles Schwab internship: short windows, pay and jobs open for seniors",
        title="Charles Schwab Internship 2027: Dates and Pay | M&A Prep",
        desc="The Charles Schwab internship posts roles for 5 to 16 days at a time. Dates, $30.80 to $41 pay, the RIA program for sophomores and jobs open until January 5.",
        short="The Charles Schwab internship is a nine-week paid program from June 7 to August 6, 2027. Roles go up one at a time, often for a week or less. The last two closed December 18 and 21. Posted pay ran from $30.80 to $41 an hour. Full-time representative jobs in Phoenix and Austin take applications until January 5.",
        lede=["The Charles Schwab internship does not have one deadline. It has many small ones. Schwab opened recruiting on August 28 and has added and closed single roles ever since.",
              "So most people who say they missed it only missed one role. For seniors there is a job with a January 5 deadline, and it does not require a finance background."],
        sections=[
            ("Open now, if you graduate in 2027 or already have",
             tbl(["Financial Services Representative", "Deadline", "On January 2, 2027"], [
                 [x("https://www.schwabjobs.com/job/phoenix/financial-services-representative/33727/98803698544", "Phoenix") + ", Austin", "Tuesday, January 5, 2027", "Open"],
                 ["Orlando, Westlake, Lone Tree, Omaha, Indianapolis", "December 29, 2026", "Deadline passed. Watch for a new one"]])
             + p(f"This is a phone job. You answer client calls. Training pay is $26.01 an hour, about {hr(26.01)} a week or $54,100 a year, plus a bonus target of 10%. Schwab says total pay can reach $61,700 in the first year once you pass your exams. It pays for training for the SIE, Series 7 and Series 63.",
                 "The catch is hours. After training you may be put on evening, overnight or weekend shifts. A bachelor's degree is preferred, not required.",
                 "Graduating in May? Schwab suggests applying to service jobs three to four months before you finish, which means January or February. It hires for them all year, so a passed deadline in your city is not the end.")),
            ("How long Schwab leaves an internship up",
             tbl(["Summer 2027 role", "Window", "Days open"], [
                 ["SOX Compliance", "November 19 to 24", "5"],
                 ["Corporate Development and Products", "November 12 to 19", "7"],
                 ["RIA Intern Program", "November 4 to 11", "7"],
                 ["Retail Investor Services", "November 5 to 13", "8"],
                 ["Finance Rotation Program (full-time)", "December 2 to 18", "16"],
                 ["Treasury Modeling", "Closed December 1, back up December 11, due December 18", "Reposted"]])
             + p("Sifter, a job tracker, recorded most of these dates. The last row is the useful one: a role can close and return ten days later.",
                 "Schwab's own advice is to check its job site every three to five days. Tuesday and Friday works. You can be in interviews for only one role at a time, so pick the one you want most.")),
            ("Charles Schwab internship facts",
             tbl(["Question", "Answer"], [
                 ["Dates", "June 7 to August 6, 2027, nine weeks"],
                 ["Who", "Students graduating between August 2027 and June 2028"],
                 ["Where", "On site. Finance roles we saw were in Westlake and Southlake, Texas, Austin, and Lone Tree, Colorado"],
                 ["Pay, Retail Investor Services", f"$30.80 an hour, about {hr(30.80)} a week"],
                 ["Pay, modeling roles", f"$40.70 to $41 an hour, from about {hr(40.70)} a week"],
                 ["Tracks", "Finance, human resources, internal audit, branches, investor services, technology"],
                 ["Acceptance rate", "Not published"]])),
            ("The best program here takes sophomores",
             p("The RIA Intern Program places you with an independent advice firm that uses Schwab, called a registered investment adviser. It runs eight weeks, June 7 to July 30, 2027, in Westlake. You get 250 hours toward the experience you need for the CFP, plus an exam for the FPQP, a starter credential.",
               f"You need two years of college done and a graduation date from December 2027 to May 2029. So sophomores and juniors both fit. This year's posting closed on November 11 or 12. If you want to advise families for a living, set an alert for November 1, 2027 and read our {a('wealth-management-internship', 'wealth management internship guide')}.")),
            ("By year: what to click on",
             tbl(["You are", "Best move at Schwab", "When"], [
                 ["<b>21, senior</b>", "Representative jobs above. Or the Financial Consultant Academy: 15 months, any major, four start dates a year. Applications open three to six months ahead, so the July 2027 group should open between January and April", "Now to April"],
                 ["<b>21, near the end of CFP coursework</b>", "Wealth Management Academy, also 15 months", "Check monthly"],
                 ["<b>20, junior</b>", "Check the internship page twice a week through spring. Also look at the Aspiring Talent Academy: 20 paid hours a week during school, on site in six metro areas, once you have junior-year credits", "Now"],
                 ["<b>19, sophomore</b>", "The RIA program for summer 2028", "November 2027"],
                 ["<b>18, freshman</b>", "Nothing takes you yet. Work a job where you calm down upset customers. Phone work here is exactly that", "This summer"],
                 ["<b>17, high school</b>", f"Nothing yet. Learn how a brokerage account works, using {a('high-school-finance-internships', 'free options for high schoolers')}", "Any time"]])),
            ("The interview question that decides phone jobs",
             script_block("Example answer: \"Tell me about a time you dealt with an upset customer\"", "\"I worked the front desk at a gym. A man was charged after he had canceled, and he started loud. I let him finish. Then I said back what he told me, so he knew I had it: canceled on the 3rd, charged on the 5th. I found his email, sent the refund request while he watched, and gave him my name and the day the money should land. I called him that day to check. He stayed a member. Now I always repeat the problem before I try to fix it.\"")
             + p("Count the steps: listen, repeat, fix, follow up. Use your own story in that order.")),
            ("Other wealth openings right now",
             openings(text=r"^(charles )?schwab|wealth|^fisher|^rockefeller", limit=8)),
            ("Sources",
             sources(("Schwab, Internship Academy", "https://www.schwabjobs.com/internship-academy", "dates, graduation range, one role at a time, how often to check"),
                     ("Schwab, internship job list", "https://www.schwabjobs.com/category/internship-jobs/33727/8230432/1", "what was listed on January 2, 2027"),
                     ("Schwab, Financial Services Representative, Phoenix", "https://www.schwabjobs.com/job/phoenix/financial-services-representative/33727/98803698544", "pay, shifts, exams, January 5 deadline"),
                     ("Schwab, representative jobs by city", "https://www.schwabjobs.com/search-jobs/academy/33727/1", "deadlines by city"),
                     ("Schwab, early careers overview", "https://www.schwabjobs.com/early-careers-overview", "when to apply, tracks"),
                     ("Schwab, Financial Consultant Academy", "https://www.schwabjobs.com/financial-consultant-academy", "15 months, start dates"),
                     ("Schwab, Wealth Management Academy", "https://www.schwabjobs.com/wealth-management-academy", "CFP coursework"),
                     ("Schwab, Aspiring Talent Academy", "https://www.schwabjobs.com/aspiring-talent-academy", "20 hours a week, cities"),
                     ("Schwab, RIA Intern Program", "https://advisorservices.schwab.com/managing-your-business/talent/schwab-ria-internship/internship", "dates, CFP hours, who can apply"),
                     ("Schwab, Retail Investor Services Intern", "https://www.schwabjobs.com/job/austin/2027-retail-investor-services-intern/33727/102909807392", "pay"),
                     ("Schwab, Treasury Modeling Intern", "https://career-schwab.icims.com/jobs/126255/2027-treasury-modeling-intern/job", "pay, repost dates"),
                     ("Schwab, Model Risk Software Engineering Intern", "https://www.schwabjobs.com/job/southlake/2027-model-risk-software-engineering-intern-southlake-only/33727/101137965680", "pay, December 21 deadline"),
                     ("Sifter, Charles Schwab windows", "https://sifter.finance/jobs/firm/charles-schwab", "opening and closing dates"))),
        ],
        faqs=[
            ("Is the Charles Schwab internship for summer 2027 still open?", "On January 2, 2027 the only two roles on its internship page had deadlines of December 18 and 21, so treat both as closed. Schwab adds roles one at a time, so check its job site twice a week."),
            ("How much do Charles Schwab interns get paid?", "$30.80 an hour for Retail Investor Services and $40.70 to $41 for modeling roles, based on summer 2027 postings."),
            ("Can sophomores intern at Charles Schwab?", "Yes, through the RIA Intern Program, which takes students with two years of college done. The summer 2027 posting closed in November."),
            ("Do you need a finance degree to work at Schwab?", "Not for the Financial Services Representative job. A bachelor's degree is preferred, and Schwab trains you for the licensing exams."),
            ("What is the Schwab interview process like?", "Schwab lets you interview for only one role at a time. Expect questions about clients and service. It does not publish an acceptance rate."),
        ],
        related=["wealth-management-internship", "fidelity-internship", "vanguard-internship", "northern-trust-internship", "finance-certifications-for-college-students", "finance-internships-dallas", "finance-jobs-without-internship", "no-return-offer-finance"],
        cta=("Practice the upset-customer question out loud before you apply.", "Try a mock interview", "#interview"),
    ),
    # ------------------------------------------------------------------ 7. Northern Trust
    dict(
        slug="northern-trust-internship", parent="wealth-management-internship",
        h1="Northern Trust internship: choose your three applications well",
        title="Northern Trust Internship: Pay, Dates, Tracks | M&A Prep",
        desc="The Northern Trust internship lets you apply to three roles a season. Which to pick, $30 to $35 an hour pay, the week-by-week summer and jobs for 2027 grads.",
        short="The Northern Trust internship is a paid summer of about ten weeks, mostly in Chicago, at $30 to $35 an hour. You can apply to only three postings per season in North America. Summer 2027 applications closed October 9, 2026, after opening around September 1. Two analyst jobs in Tempe that fit new grads were open on January 2, 2027.",
        lede=["Most firms let you spray applications. Northern Trust counts them. You get three per recruiting season in North America, and it tells you not to make a second email address to get around it.",
              "That makes the Northern Trust internship a choosing problem. Fifteen tracks, three picks, and names that do not explain themselves. This page is mainly about picking right next September."],
        sections=[
            ("The tracks in plain words",
             tbl(["Track", "What you would really do", "Pay an hour", "Pick it if"], [
                 ["Wealth Management", "Market research, investment reviews for wealthy families, help with sales material", "$30", "You like people and markets"],
                 ["Asset Management, client side", "Support the people who sell and explain funds", "$30", "You write clearly"],
                 ["Asset Management, investments", "Research and portfolio work. Prefers a 3.5 GPA", "$30", "You follow markets every day"],
                 ["Credit", "Read financial statements and help decide on loans", "$30", "You want a skill that moves to any bank"],
                 ["Asset Servicing", "Look after pension funds and other large clients", "$30", "You are organized and calm"],
                 ["Operations", "Check fund values and answer questions about them. Chicago, Tempe or Boston", "$30", "You like accuracy and small puzzles"],
                 ["Risk and Compliance", "Find what could go wrong, and check rules are kept", "$30 to $35", "You ask a lot of questions"],
                 ["Wealth Management Digital", "Tools and technology for wealth clients", "$35", "You can code or work with data"]])
             + p("Pay is close to flat, so choose by the work. The title you start with matters less than whether you can explain why you want it.")),
            ("How to spend three applications",
             ol("<b>One you want most.</b> For many readers that is Wealth Management or Investments.",
                "<b>One that uses a skill you can prove.</b> Took accounting? Credit. Know Python? Digital.",
                "<b>One in a different city or a less famous team.</b> Wealth Management also had a separate posting for New York, Los Angeles, Miami, Houston and Phoenix.")
             + p("Do not use all three on the same week-one impulse. But do not wait for the deadline either. Northern Trust reviews as applications arrive, and five tracks, including audit and information security, closed before October 3.",
                 "A recruiter also helps decide which team fits you, so your resume should make your first choice obvious.")),
            ("Key facts for the summer 2027 cycle",
             tbl(["Item", "Detail"], [
                 ["Opened and closed", "Around September 1 to October 9, 2026, at 11:59 PM Central. The year before closed on October 10"],
                 ["Length", "About ten weeks, early June to mid-August"],
                 ["Pay", f"$30 an hour for most tracks, about {hr(30)} for 40 hours. $35 for technology and some risk roles"],
                 ["Who", "Graduating December 2027 to summer 2028, 3.0 GPA. No finance experience needed"],
                 ["Visa sponsorship", "Not offered on the postings we read"],
                 ["Interview", "Application, then a formal virtual interview. Northern Trust suggests logging in 10 minutes early"],
                 ["Acceptance and return offers", "Neither rate is published. Extern found that 82% of 94 campus analysts hired in 2025 were former interns"]])
             + p("That last figure is not a return-offer rate. It tells you who fills the analyst class, not how many interns were turned away. It still says the summer is the main way in.")),
            ("What the ten weeks look like",
             tbl(["Weeks", "What happens"], [
                 ["1", "Start, meet your team"],
                 ["2 to 3", "Lunch and learn sessions"],
                 ["4 to 6", "Case challenge begins. Midpoint review with your manager"],
                 ["7", "National Intern Day and volunteering"],
                 ["8 to 10", "Present your case. Final review"]])
             + p("The midpoint review is the one to prepare for. Go in with two questions: \"What should I do more of?\" and \"What would make this summer a clear yes?\" Then you still have four weeks to fix it.")),
            ("A story that works in this interview",
             p("Northern Trust tells candidates to use STAR: situation, task, action, result. Here is one at the right length.")
             + script_block("Example answer: \"Tell us about a time you caught a mistake\"", "\"I was treasurer of a service club with a $2,400 budget. Before a report went to the school, I matched every receipt to the bank list, and $180 did not match. Nobody had stolen anything. A deposit had been entered twice. I fixed the entry, told our adviser that day, and set a rule that a second person checks each month. The next two reports had no errors.\"")
             + p(f"Quiet, exact and honest is the tone here. The firm looks after other people's money. {a('finance-internship-interview-questions', 'More practice questions')}.")),
            ("What to do at your age",
             ul("<b>21.</b> Skip the campus page, which listed nothing in the US on January 2. Search the regular job list for two analyst roles in Tempe: Institutional Fund Accounting (R154983), which calls itself entry level, and Alternative Investments (R165189), which asks for a college degree and starts at 6:30 or 7:30 AM to match Chicago. Both were open that day. Neither shows pay or a deadline, and neither sponsors visas. For a yardstick, closed postings listed $48,000 to $72,000 for operations analysts and $52,800 to $79,200 for the Asset Management analyst class.",
                "<b>20.</b> Summer 2027 has closed. A few regional wealth roles were posted late, in Atlanta and Chicago in October, but Jorb, a tracker, has seen no new ones since November 11. Put your real effort into "
                + a("asset-management-internship", "other asset managers") + " and " + a("off-cycle-finance-internships", "off-cycle roles") + ".",
                "<b>19.</b> You are the target for next September. The firm ran a Fall Learning Series of seven events from September 21 to October 2, 2026. Watch for the 2027 version and pick your three tracks before Labor Day.",
                "<b>18.</b> Nothing is open to freshmen that we found. Do the treasurer job. It gives you the story above for real.",
                "<b>17.</b> No high school program that we found. Get good at being exact with numbers: a club budget, a store till, your own bank account.")),
            ("Other asset management roles",
             openings(text=r"^northern trust|asset management|^bny |^commonfund", limit=8)),
            ("Sources",
             sources(("Internships.com copy, Wealth Management Intern Chicago", "https://www.internships.com/posting/wealth-management-intern-chicago-northern-trust-507935894", "three-posting limit, pay, October 9 close"),
                     ("Indiana University copy, Wealth Management Intern", "https://careers.kelley.iu.edu/jobs/northern-trust-wealth-management-intern-chicago-2/", "duties, GPA, graduation dates"),
                     ("Notify copy, Asset Management Intern, Investments", "https://notify.careers/postings/b3a481a8-1dc6-4d5a-8a4e-d89bae387f9e", "pay, 3.5 preferred"),
                     ("Internships.com copy, Asset Management Intern, Client", "https://www.internships.com/posting/asset-management-intern-client-northern-trust-1015226844", "pay"),
                     ("Extern, Northern Trust guide", "https://www.extern.com/post/northern-trust-internship-guide", "tracks, pay, early closings, 82% figure"),
                     ("Northern Trust, internship flyer", "https://www.northerntrust.com/content/dam/northerntrust/pws/nt/images/careers/student-and-graduates/new-north-america-internship-flyer-evp.pdf", "week-by-week plan"),
                     ("Northern Trust, hiring process", "https://www.northerntrust.com/united-states/about-us/careers/students-and-graduates-navigating-nt-hiring-process", "virtual interview, STAR"),
                     ("Northern Trust, campus events", "https://www.northerntrust.com/united-states/about-us/careers/campus-events-north-america", "Fall Learning Series"),
                     ("Northern Trust, Analyst, Institutional Fund Accounting, Tempe", "https://ntrs.wd1.myworkdayjobs.com/en-US/northerntrust/job/Tempe-AZ/Analyst--Fund-Accounting_R154983", "entry level, degree, sponsorship"),
                     ("Northern Trust, Analyst, Alternative Investments, Tempe", "https://ntrs.wd1.myworkdayjobs.com/en-US/northerntrust/job/Tempe-AZ/Analyst--Alt-Investments_R165189", "degree, hours, sponsorship"),
                     ("Northern Trust, Asset Management Analyst", "https://ntrs.wd1.myworkdayjobs.com/en-GB/northerntrust/job/Asset-Management-Analyst---Investments_R159185-1", "pay, graduation dates"),
                     ("Northern Trust, Analyst, Client Implementation", "https://ntrs.wd1.myworkdayjobs.com/en-US/northerntrust/job/Analyst--Client-Implementation---IPS_R163893", "pay, experience"),
                     ("The Inroad, Northern Trust summer 2027", "https://www.the-inroad.com/companies/northern-trust/summer-internship/2027", "late regional roles"),
                     ("Jorb, Northern Trust", "https://www.jorb.ai/firms/northern-trust", "no new internships since November 11"))),
        ],
        faqs=[
            ("How many Northern Trust internships can I apply to?", "Three postings per recruitment season in North America. Extra applications from a second email address break the rules."),
            ("How much does a Northern Trust internship pay?", "$30 an hour for most business tracks in the summer 2027 cycle, and $35 for technology and some risk roles."),
            ("When do Northern Trust internships open for summer 2028?", "Not announced. The last two cycles closed on October 9 and October 10, and the 2027 roles appeared around September 1."),
            ("What GPA does Northern Trust want?", "3.0 on the wealth postings. The investments role in Asset Management prefers a 3.5."),
        ],
        related=["wealth-management-internship", "asset-management-internship", "finance-internships-chicago", "state-street-internship", "charles-schwab-internship", "vanguard-internship", "finance-internship-interview-questions", "how-to-get-a-return-offer"],
        cta=("Save your three picks with an August reminder.", "Plan your applications", "#recruit"),
    ),
    # ------------------------------------------------------------------ 8. Federal Reserve
    dict(
        slug="federal-reserve-internship", parent="corporate-finance-internship",
        h1="Federal Reserve internship: which of the 13 employers is still hiring",
        title="Federal Reserve Internship 2027: All 12 Banks | M&A Prep",
        desc="Federal Reserve internship guide for summer 2027: all 12 banks and the Board, roles open on January 2, pay, citizenship rules and high school programs.",
        short="A Federal Reserve internship comes from one of 13 employers: 12 regional banks and the Board in Washington. Each sets its own dates, pay and citizenship rules. On January 2, 2027, Atlanta, Chicago, Dallas, Kansas City and Richmond still had summer 2027 roles for undergraduates. Pay we confirmed runs from about $20 to $36 an hour.",
        lede=["People apply to \"the Fed\" as if it were one company. It is 13. New York closed its summer program in the fall. Philadelphia says it recruits from January to March. So a Federal Reserve internship can be over in one city and not started in another.",
              "That helps you. If you missed the banks on Wall Street, several Fed banks are still taking people, and some want accounting and business majors, not just economists."],
        sections=[
            ("Open on January 2, 2027",
             tbl(["Internship", "Deadline shown", "Pay an hour", "Who can apply"], [
                 [x(FRS + "Atlanta-GA/XMLNAME-2027-Summer-Internship-Program---Strategy-and-Risk-Intern_R-0000034090", "Atlanta, Strategy and Risk"), "January 9, 2027", "Paid, rate not shown", "Business, economics or policy majors preferred. No sponsorship, no housing"],
                 [x(FRS + "Richmond-VA/Federal-Reserve-Summer-Business-2027-Internship_R-0000033190", "Richmond, Summer Business"), "None", f"$23.50, about {hr(23.5)} a week", "US citizens"],
                 [x(FRS + "Richmond-VA/Assistant-Examiner-Intern_R-0000033236", "Richmond, Assistant Examiner"), "None", "$23.50", "Rising seniors, 3.3 GPA. Citizens, or green card holders who plan to become citizens"],
                 [x(FRS + "Richmond-VA/Federal-Reserve-Summer-2027-Research-Outreach-Intern_R-0000033219", "Richmond, Community Development"), "None", "$23.50", "US citizens, 3.0 GPA, a good amount of economics coursework"],
                 [x(FRS + "Chicago-IL/Summer-2027-Intern-Data-Science-and-Business-Analytics_R-0000033609", "Chicago, Data Science and Business Analytics"), "None live. It first asked for fall applications", f"$20 to $33, about {hr(20)} to {hr(33)} a week", "Citizens or permanent residents, 2.75 GPA, graduating December 2027 or later"],
                 [x(FRS + "Kansas-City-MO/Economic-Research--Internship---Summer-2027_R-0000034027", "Kansas City, Economic Research"), "None", f"$21, about {hr(21)} a week", "Graduating May 2027 to May 2028. No sponsorship"],
                 [x("https://rb.wd5.myworkdayjobs.com/en-US/PICFRS/job/Dallas-TX/XMLNAME-2027-Intern---Technology-Risk_R-0000033765-2", "Dallas, Technology Risk"), "None", "Not shown", "Going into junior or senior year. Citizenship or a path to it"]])
             + p("Most of these have been up since fall. Apply by Friday, January 8 and do not test your luck. Minneapolis had five more undergraduate roles at $23 an hour, and those close at midnight on January 3.")),
            ("All 13, side by side",
             tbl(["Employer", "Summer 2027 status", "Pay we could confirm", "Citizenship"], [
                 ["Boston", "<b>Watch now.</b> Says it usually posts from mid-December. None listed January 2", "$18 to $36 an hour on one HR role, from a job-board copy", "Check the posting"],
                 ["New York", "Closed. Next look: September 2027", f"$72,100 a year rate, about {wk(72_100)} a week", "Check the posting"],
                 ["Philadelphia", "<b>Watch now.</b> Says it recruits January to March. None listed January 2", "$22 to $23 an hour for recent undergraduates, says Extern", "Check the posting"],
                 ["Cleveland", "Closed October 31", "$20.50 to $26 an hour", "Citizen or permanent resident"],
                 ["Richmond", "Open, see above", "$23.50 an hour", "Citizens for most roles"],
                 ["Atlanta", "Open to January 9", "$18.75 an hour, from a page last updated in 2023", "Citizen or green card for most roles"],
                 ["Chicago", "Open, see above", "$20 to $33 an hour", "Citizen or permanent resident"],
                 ["St. Louis", "Research closed October 25", "$20 to $22 an hour", "Check the posting"],
                 ["Minneapolis", "Closes January 3", "$23 an hour", "Some roles need citizenship"],
                 ["Kansas City", "Economic research open", "$21 an hour", "No sponsorship"],
                 ["Dallas", "One role open. First group closed in October", "Not shown", "Path to citizenship for bank supervision"],
                 ["San Francisco", "Closed October 15", "$21 to $36 an hour, plus housing and travel money", "Citizen or permanent resident"],
                 ["Board of Governors, Washington", "Closed. Posts each September, about 100 interns a summer", "Not shown", "US citizens only"]])
             + p("Two rules surprise people. Jobs in bank supervision use confidential data, so they limit who can apply even when other jobs at the same bank do not. And Fed banks generally bar you, your spouse and minor children from owning bank stock. Look through your brokerage app before you accept.",
                 f"Need a visa? Read {a('finance-internships-for-international-students', 'our guide for international students')} first. Most Fed postings we read offer no sponsorship.")),
            ("Graduating this spring? The Fed hires two-year research jobs",
             tbl(["Full-time role", "Pay", "Apply", "Limits"], [
                 [x(FRS + "Minneapolis-MN/Research-Assistant_R-0000034398-1", "Minneapolis, Research Assistant"), "Starts at $59,300 to $67,000", "By January 10, 2027 for full consideration", "US citizens"],
                 [x(FRS + "Richmond-VA/Research-Associate-2027_R-0000033485", "Richmond, Research Associate"), "$67,000", "Open until filled", "3.5 GPA. Citizen, or green card for three years"],
                 [x(FRS + "Board-of-Governors-BOG/Research-Associate-2027---Washington--DC_R-0000033212", "Richmond Fed, based in Washington"), "$67,000", "Open until filled", "Same. Uses census data"],
                 [x(FRS + "Philadelphia-PA/Research-Assistant-Sr-Research-Assistant_R-0000033792", "Philadelphia, Research Assistant"), "Not shown", "No date shown", "Citizens and some permanent residents"]])
             + p("These suit economics and math majors who can code a little and may want a PhD later. The Fed's research job site says the system hires more than 150 a year and that about half go on to a PhD.",
                 f"Want banking, not research? Look for \"examiner\" in the title. That work is close to credit analysis, and it fits our {a('risk-management-internship', 'risk management guide')}.")),
            ("What an examiner checks, in one problem",
             p("Here is the kind of thinking a bank supervision interview can reach. We made up the bank.")
             + problem("Example: is this bank still safe?",
                       "A bank has $1,000M of assets and $80M of equity. It holds $200M of bonds. Rates rise and the bonds lose 10% of their value. What happens to its cushion?",
                       [("Equity to assets before", "$80M / $1,000M", "8.0%"),
                        ("Loss on the bonds", "$200M x 10%", "$20M"),
                        ("New equity", "$80M - $20M", "$60M"),
                        ("New assets", "$1,000M - $20M", "$980M"),
                        ("Equity to assets after", "$60M / $980M", "about 6.1%")],
                       "<b>Say this:</b> \"A 10% fall on one fifth of the assets took away a quarter of the equity. I would ask two things next. Does the bank have to sell those bonds soon? And could depositors leave quickly? A loss on paper becomes a real one when you need the cash.\"")),
            ("In high school? These are real, and rare",
             tbl(["Program", "Who", "What you get", "Last deadline"], [
                 ["Minneapolis, High School Research Intern", "Current high school students who like economics", "$17 an hour, 6 to 10 hours a week, September to May", "June 28, 2026"],
                 ["Boston, Today's Interns, Tomorrow's Professionals", "Students in Greater Boston who meet an income limit", "Paid summer work at the bank", "Apply through the Boston Private Industry Council in late winter"],
                 ["St. Louis, Student Board of Directors", "Juniors who will be seniors next year, St. Louis area", "Meetings, money skills and a look at careers", "April 3, 2026"],
                 ["Oklahoma City, Student Board of Directors", "High school juniors and seniors", "A program, not a paid job", "See its page"]])
             + p("If you are 17 and a senior, be realistic: the Minneapolis and St. Louis programs need you to be in high school next year. Boston is the one to ask about this winter. If you are 17 and a junior, any of them can fit if you live close by. Put March 1 and June 1 in your calendar.")),
            ("The same advice, sorted by year",
             ul("<b>Junior, 20.</b> Apply to two open banks from the first table by January 8. Then check Boston and Philadelphia every Monday until March.",
                "<b>Senior, 21.</b> Research jobs above, with Minneapolis first because it has a date. Kansas City's internship also takes May 2027 grads.",
                f"<b>Sophomore, 19.</b> Dallas takes people going into junior year, and Richmond's business role names no class year. Next fall New York has a sophomore program. See {a('sophomore-finance-internships', 'sophomore internships')}.",
                "<b>Freshman, 18.</b> Take economics and statistics. New York runs a webinar for first-year students, and San Francisco takes community college students.")),
            ("Related openings we track",
             openings(text=r"^federal reserve|economic|risk management|^inroads|^seo ", limit=8)),
            ("Sources",
             sources(("Federal Reserve System careers", "https://rb.wd5.myworkdayjobs.com/en-US/FRS", "list of openings on January 2, 2027"),
                     ("Atlanta Fed, Strategy and Risk Intern", FRS + "Atlanta-GA/XMLNAME-2027-Summer-Internship-Program---Strategy-and-Risk-Intern_R-0000034090", "deadline, majors, stock rule"),
                     ("Atlanta Fed, internships", "https://www.atlantafed.org/who-we-are/careers/internships", "2023 pay, citizenship"),
                     ("Richmond Fed, Summer Business Internship", FRS + "Richmond-VA/Federal-Reserve-Summer-Business-2027-Internship_R-0000033190", "pay, citizenship"),
                     ("Richmond Fed, Assistant Examiner Intern", FRS + "Richmond-VA/Assistant-Examiner-Intern_R-0000033236", "pay, GPA, citizenship"),
                     ("Chicago Fed, Data Science and Business Analytics Intern", FRS + "Chicago-IL/Summer-2027-Intern-Data-Science-and-Business-Analytics_R-0000033609", "pay, GPA, stock rule"),
                     ("Kansas City Fed, Economic Research Intern", FRS + "Kansas-City-MO/Economic-Research--Internship---Summer-2027_R-0000034027", "pay, graduation dates"),
                     ("Dallas Fed, Technology Risk Intern", "https://rb.wd5.myworkdayjobs.com/en-US/PICFRS/job/Dallas-TX/XMLNAME-2027-Intern---Technology-Risk_R-0000033765-2", "who can apply"),
                     ("Dallas Fed, interns", "https://www.dallasfed.org/careers/intern", "fall postings"),
                     ("Extern, Dallas Fed guide", "https://www.extern.com/post/federal-reserve-bank-of-dallas-internship-guide", "October closing"),
                     ("Minneapolis Fed, undergraduate intern", FRS + "Minneapolis-MN/Undergraduate-Intern---Business-Analysis-Focus_R-0000033976", "pay, January 3 close"),
                     ("Minneapolis Fed, Research Assistant", FRS + "Minneapolis-MN/Research-Assistant_R-0000034398-1", "pay, January 10, citizens"),
                     ("Minneapolis Fed, High School Research Intern", "https://builtin.com/job/high-school-research-intern/9243365", "pay, hours, deadline (Built In copy)"),
                     ("Boston Fed, early career internships", "https://www.bostonfed.org/careers/early-career-internships", "mid-December postings, high school program"),
                     ("SummerIntern copy, Boston Fed HR intern", "https://summerintern.link/internships/rb-summer-intern-people-and-culture-hr-boston-2027-09b016", "pay"),
                     ("New York Fed, Junior Summer Analyst Program", "https://www.newyorkfed.org/careers/student-programs-and-internships/junior-summer-analyst-program", "closed, next dates"),
                     ("New York Fed, student programs", "https://www.newyorkfed.org/careers/student-programs-and-internships", "freshman webinar, sophomore program"),
                     ("New York Fed, Executive Office intern", "https://rb.wd5.myworkdayjobs.com/en-US/PICFRS/job/New-York-NY/XMLNAME-2027-Summer-Intern---Executive-Office----Process-Simplification---Automation---Junior_R-0000034286", "pay rate, September 28 deadline"),
                     ("Philadelphia Fed, internship brochure", "https://www.philadelphiafed.org/-/media/FRBP/Assets/Institutional/Careers/FRBP-internship-program.pdf", "January to March recruiting"),
                     ("Extern, Philadelphia Fed guide", "https://www.extern.com/post/federal-reserve-bank-of-philadelphia-internship-guide", "recent pay"),
                     ("Philadelphia Fed, Research Assistant", FRS + "Philadelphia-PA/Research-Assistant-Sr-Research-Assistant_R-0000033792", "two years, who can apply"),
                     ("Richmond Fed, Research Associate 2027", FRS + "Richmond-VA/Research-Associate-2027_R-0000033485", "pay, GPA, citizenship"),
                     ("Cleveland Fed, internships", "https://www.clevelandfed.org/careers/internships", "dates, citizenship"),
                     ("eQuest copy, Cleveland Fed intern", "https://jobs.equest.com/jobs/OH/federal-reserve-bank-frb/scs-statistics-and-analysis-intern-2027-487673336.html", "pay"),
                     ("newgrad.ai copy, St. Louis Fed research intern", "https://newgrad.ai/jobs/2027-summer-internship-research-77b621b1", "pay, closing date"),
                     ("St. Louis Fed, Student Board of Directors", "https://www.stlouisfed.org/news-releases/2026/03/st-louis-fed-accepting-applications-for-sbod", "who, 2026 dates"),
                     ("Kansas City Fed, Oklahoma City Student Board", "https://www.kansascityfed.org/education/student-board-of-directors/oklahoma-city-student-board-of-directors/", "who can apply"),
                     ("San Francisco Fed, internship program", "https://www.frbsf.org/work-with-us/careers/sf-fed-internship-program/", "dates, housing money, community college"),
                     ("Bandana copy, San Francisco Fed intern", "https://bandana.com/jobs/6d7105e9-079f-4a3e-aca5-d4a058b275b5", "pay"),
                     ("Federal Reserve Board, internships", "https://www.federalreserve.gov/careers-internships.htm", "100 interns, September posting, citizens only"),
                     ("Fed Econ Jobs", "https://fedeconjobs.org/", "research assistant hiring"))),
        ],
        faqs=[
            ("Is the Federal Reserve still hiring interns for summer 2027?", "Yes, at some banks. Atlanta, Chicago, Dallas, Kansas City and Richmond had undergraduate roles open on January 2, 2027. New York, Cleveland, San Francisco and the Board in Washington have closed."),
            ("Do you have to be a US citizen to intern at the Federal Reserve?", "It depends on the employer. The Board takes only US citizens. Chicago and San Francisco also take permanent residents. Jobs in bank supervision have tighter rules than others at the same bank."),
            ("How much do Federal Reserve interns get paid?", "Most undergraduate postings we confirmed fall between $20 and $26 an hour. New York used a $72,100 annual rate, about $1,387 a week before tax. San Francisco listed $21 to $36."),
            ("Do you need to be an economics major?", "No. Richmond's examiner internship prefers accounting, finance, business or math majors too, and Atlanta's role lists business and public policy. Research jobs do want economics."),
            ("What is the acceptance rate for a Federal Reserve internship?", "We found no official rate for any of the 13. The Board says it has roughly 100 interns each summer."),
            ("Are Fed job postings on other sites real?", "Some are fake. The Atlanta Fed warns about it. Apply only through the Federal Reserve System careers site."),
        ],
        related=["corporate-finance-internship", "risk-management-internship", "high-school-finance-internships", "junior-year-finance-internships", "finance-internship-after-graduation", "finance-internships-chicago", "finance-internships-atlanta", "off-cycle-finance-internships"],
        cta=("Thirteen employers, thirteen calendars. Track the ones you picked.", "Track your applications", "#recruit"),
    ),
    # ------------------------------------------------------------------ 9. Bloomberg
    dict(
        slug="bloomberg-internship", parent="corporate-finance-internship",
        h1="Bloomberg internship: what the job is, what it pays and who can still apply",
        title="Bloomberg Internship 2027: Pay, Dates, Sales | M&A Prep",
        desc="The Bloomberg internship in Analytics and Sales pays $26 an hour for ten weeks. What the work is, a sample client chat, and what seniors can still apply for.",
        short="The main Bloomberg internship for finance students is Analytics and Sales: ten weeks in New York at $26 an hour, about $1,040 for a 40-hour week before tax. Bloomberg's own job site showed no US internships on January 2, 2027. Seniors had one open door, an $84,000 client support job that starts by March.",
        lede=["Most students think a Bloomberg internship means news or coding. For finance students it usually means neither. You help traders and portfolio managers use the Terminal, mostly by chat, all day.",
              "That makes it a good fit for people who know markets and explain things well. It makes it a bad fit if you want to build models alone. Find out which one you are before you apply."],
        sections=[
            ("Could you do this job? Try one client chat",
             p("Bloomberg says its Analytics teams answer client questions over Instant Bloomberg, its chat tool, and handle tens of thousands a day in more than 15 languages. This client and this bond are invented.")
             + problem("Example: a client writes, \"My one-year bond fell and nothing happened to the company. Why?\"",
                       "The bond pays $1,050 one year from now and nothing before that. Market rates for this risk just moved from 5% to 6%. What was it worth, what is it worth now, and how do you explain it in a chat?",
                       [("Value at 5%", "$1,050 / 1.05", "$1,000.00"),
                        ("Value at 6%", "$1,050 / 1.06", "$990.57"),
                        ("Change", "$990.57 - $1,000.00", "down $9.43, about 0.9%")],
                       "<b>Type this:</b> \"Hi, the company is fine. Rates moved. Your bond still pays $1,050 next year, but new bonds like it now pay 6% instead of 5%, so a buyer pays a bit less for yours: about $990.57, down from $1,000. If you hold it to the end you still get the $1,050. Want me to show you how the price changes if rates move again?\"")
             + p("Look at the order. Answer first, then the reason, then a number, then an offer. Five short sentences, no jargon.")),
            ("What is open and what is not",
             tbl(["Role", "For", "Status on January 2, 2027"], [
                 ["Enterprise Services Technical Program Analyst, New York", "December 2026 grads and recent grads", "<b>Open.</b> $84,000 a year"],
                 ["2027 Analytics and Sales, New York, full-time", "Class of 2027", "Gone from Bloomberg's site. It paid $84,000 plus a bonus"],
                 ["2027 Analytics and Sales Internship", "Graduating December 2027 to September 2028", "Not on Bloomberg's site. University job boards carried it until January 2"],
                 ["Bloomberg Intelligence research intern, Princeton", "Graduating December 2027 or May 2028", "Closed December 5"],
                 ["Analytics and Sales Externship", "Sophomores", "Too late for this year. It runs January 5 to 7"]])
             + p("A university board can show a job for weeks after the company takes it down. If you see one of these on your school's site, search the title on Bloomberg's own careers page before you write anything.")),
            ("Bloomberg internship facts",
             tbl(["Question", "Analytics and Sales Internship"], [
                 ["Length", "Ten weeks, June to August"],
                 ["Pay", f"$26 an hour, about {hr(26)} for 40 hours before tax"],
                 ["Opened for summer 2027", "Around September 17, 2026"],
                 ["What it leads to", "Bloomberg says the goal is a full-time Analytics and Sales job the next year"],
                 ["Sponsorship", "None on this posting"],
                 ["AI in interviews", "Not allowed"],
                 ["Software engineering, for comparison", "$52 an hour plus housing, says Extern"],
                 ["Acceptance rate", "Not published"]])),
            ("How the interview works",
             p("Extern describes three steps: a behavioral assessment from a company called Plum, a video interview, then a final round. An older page on Bloomberg's site, from 2019, mentions an online assessment of about 25 minutes, so ask the recruiter what to expect this year.",
               f"Prepare one market story, one story about teaching someone something hard, and a real answer to \"why not banking?\" Our {a('sales-and-trading-internship', 'sales and trading guide')} has market questions to practice.")
             + script_block("Example answer: \"Why Analytics and Sales?\"", "\"I tutor accounting, and the part I like is the moment someone stops being lost. I also follow rates every morning. This job is both. I would learn what bond traders and portfolio managers really do by solving their problems, and I would hear forty different questions a day instead of working on one deck for a month.\"")),
            ("The senior's plan, if you are 21 and graduating",
             card("Enterprise Services Technical Program Analyst", [
                 "$84,000 a year plus benefits, about " + wk(84_000) + " a week before tax.",
                 "You must be able to start full-time by March 2027. That fits December grads. May grads, it does not fit you.",
                 "Twelve weeks of training, then supporting clients who connect their own systems to Bloomberg.",
                 "A bachelor's degree and some technical client service experience are wanted, not required. No visa sponsorship.",
                 "Search reference 10055124 on Bloomberg's careers page."], tag="Open on January 2")
             + p("May grads: check the careers page every Monday for a new Analytics and Sales start date. Bloomberg Industry Group is a separate company in Arlington, Virginia. Its 18-month finance rotation starts in July 2027 and was listed at $70,000 to $80,000 on a job board in September. We could not confirm it is still open, so look on its own site first.",
                 f"Not sure what else fits? See {a('finance-jobs-without-internship', 'finance jobs without an internship')}.")),
            ("If you have more time than a senior",
             tbl(["Year", "What is real for you", "Date to save"], [
                 ["<b>Junior, 20</b>", f"Summer 2027 looks done here. Use the same skills at brokers, data firms and banks: {a('junior-year-finance-internships', 'what is open for juniors')}. Then apply for full-time in the fall", "September 2027"],
                 ["<b>Sophomore, 19</b>", "The externship. Three days at the New York office, and Bloomberg aims to move at least 8 externs into the summer internship. Listed October 23 last time", "October 1, 2027"],
                 ["<b>Freshman, 18</b>", "First Year Insights and Bloomberg Launch, short programs for early students. Joining one can get you early access to applications", "Check in September 2027"],
                 ["<b>High school senior, 17</b>", "No internship. But the Global Trading Challenge is open to high school teams with a teacher if you are 16 or older, says one guide to student contests", "Registration ran August 31 to October 5, 2026"]])
             + p("Any year: do Bloomberg Market Concepts. It takes about 8 hours, has four required modules, and is free on a school Terminal. It will not get you hired alone. It will stop you from sounding lost when someone says \"yield curve\".")),
            ("Sales roles on our tracker",
             openings(text=r"^bloomberg|sales", limit=8)),
            ("Sources",
             sources(("Bloomberg careers site", "https://bloomberg.avature.net/careers/SearchJobs", "searched January 2, 2027"),
                     ("Bloomberg, Enterprise Services Technical Program Analyst", "https://bloomberg.avature.net/careers/JobDetail/Enterprise-Services-Technical-Program-Analyst/46235", "pay, start date, training"),
                     ("Binghamton University copy, Analytics and Sales Internship", "https://careertools.binghamton.edu/jobs/bloomberg-2027-analytics-sales-internship/", "pay, dates, graduation range, AI rule"),
                     ("Binghamton University copy, Analytics and Sales full-time", "https://careertools.binghamton.edu/jobs/bloomberg-2027-analytics-sales-program/", "client chat work, pay"),
                     ("Binghamton University, Analytics and Sales Externship", "https://careertools.binghamton.edu/events/2027/01/05/2027-analytics-and-sales-externship/", "January 5 to 7, sophomores, target of 8"),
                     ("Villanova University copy, Bloomberg Intelligence intern", "https://connections.villanova.edu/jobs/bloomberg-2027-summer-internship-bloomberg-intelligence-research-associate-analyst-princeton/", "dates, graduation range"),
                     ("Bloomberg, student programs", "https://www.bloomberg.com/company/early-careers/student-programs/", "Bloomberg Launch, First Year Insights"),
                     ("Bloomberg, early careers", "https://www.bloomberg.com/company/early-careers/", "early access through programs"),
                     ("Bloomberg, application process", "https://www.bloomberg.com/company/careers/application-process/finance-data-and-support/", "2019 page on the online assessment"),
                     ("Extern, Bloomberg guide", "https://www.extern.com/post/bloomberg-internship-guide", "interview steps, engineering pay"),
                     ("JobLeads copy, Bloomberg Industry Group rotation", "https://www.jobleads.com/us/job/finance-rotational-associate-analytics-growth--arlington--ec1727cff2f6528de3e38c1bcf397d0a7", "pay, start"),
                     ("Yale Library, Bloomberg training", "https://guides.library.yale.edu/Bloomberg/training", "Bloomberg Market Concepts"),
                     ("Bloomberg for Education, trading challenge", "https://portal.bloombergforeducation.com/trading_challenges", "registration dates"),
                     ("Ladder Internships, finance competitions", "https://www.ladderinternships.com/ladder-internships-blog/finance-competitions-for-high-school-students", "age 16 rule"))),
        ],
        faqs=[
            ("How much does a Bloomberg internship pay?", "The summer 2027 Analytics and Sales internship listed $26 an hour. Extern reports $52 an hour plus housing for software engineering interns in New York."),
            ("Are Bloomberg internships for summer 2027 still open?", "We found none in the US on Bloomberg's own careers site on January 2, 2027. Some university boards still showed old copies."),
            ("Does Bloomberg take sophomores?", "For a three-day Analytics and Sales Externship in January, yes. It was listed on October 23, 2026 and is the early route into the next summer's internship."),
            ("What is the Bloomberg interview process?", "Extern lists a Plum behavioral assessment, a video interview and a final round. The Analytics and Sales posting says you may not use AI tools in interviews."),
            ("Is Bloomberg Market Concepts worth doing?", "Yes, as background. It takes about 8 hours and teaches the words clients use. Nobody is hired because of the certificate."),
        ],
        related=["corporate-finance-internship", "sales-and-trading-internship", "finance-internships-nyc", "finance-jobs-without-internship", "finance-certifications-for-college-students", "sophomore-finance-internships", "capital-one-internship", "off-cycle-finance-internships"],
        cta=("Explaining a market move in five short sentences takes practice. Start free.", "Practice out loud", "#interview"),
    ),
]

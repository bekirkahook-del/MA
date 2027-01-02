#!/usr/bin/env python3
"""Buy-side firm internship guides (Dec 22, 2026): Blackstone, KKR, Apollo, BlackRock, Citadel,
Jane Street, Fidelity. Facts come from each firm's own pages or a named outlet, listed under Sources.
Worked problems and sample answers are made up and labeled that way. Built by career_build.py.
"""
from careerkit import a, card, mail, ol, p, problem, qa, script_block, sources, tbl, ul
from careerkit import openings as _openings


def openings(*args, **kw):
    """Tracker rows with date ranges written as "to" (the tracker data uses en dashes)."""
    return _openings(*args, **kw).replace("\u2013", " to ")


def ext(src, text):
    """Link to a firm's own job posting from a source tuple or a URL."""
    return f'<a href="{src if isinstance(src, str) else src[1]}" rel="noopener">{text}</a>'


# ---------------------------------------------------------------- sources
BX = ("Blackstone, Students", "https://www.blackstone.com/careers/students/", "timing, interviews, cover letters, multiple groups")
BXPW = ("Blackstone, 2027 Private Wealth Summer Analyst posting", "https://blackstone.wd1.myworkdayjobs.com/en-US/BX_External_Site/job/XMLNAME-2027-Blackstone-Private-Wealth-Summer-Analyst_46747", "pay, resume rules, AI screening (now closed)")
BXC = "https://blackstone.wd1.myworkdayjobs.com/en-US/Blackstone_Campus_Careers/job/"
BXNY = BXC + "New-York/XMLNAME-2028-Blackstone-"
BX28 = ("Blackstone, 2028 Private Equity (BCP) Summer Analyst posting", BXNY + "Private-Equity--BCP---Summer-Analyst---New-York--San-Francisco_46931", "posting date, pay, graduation window, rolling review, AI screening")
BXCI = ("Blackstone, 2028 Credit and Insurance Summer Analyst posting", BXNY + "Credit---Insurance-Summer-Analyst_46835", "pay, cities, teams")
BXRP = ("Blackstone, 2028 Real Estate Partners Summer Analyst posting", BXNY + "Real-Estate-Partners-Summer-Analyst_46937", "pay, acquisitions and asset management teams")
BXDS = ("Blackstone, 2027 Investment Data Science Summer Analyst posting", BXC + "New-York/XMLNAME-2027-Data-Science-Summer-Analyst_44862", "the one summer 2027 New York role still listed, pay, Python requirement")
BXFI = ("Blackstone, 2027 Future Innovators Program posting", BXC + "Miami/XMLNAME-2027-Blackstone-Future-Innovators-Program--Session-1--March-18-_47037", "dates, deadline, who can apply")
BXBI = ("Business Insider, Blackstone's summer interns (June 2025)", "https://www.businessinsider.com/blackstone-summer-analysts-associates-interns-steve-schwarzman-advice-2025-6", "intern headcount")
BXYF = ("Business Insider via Yahoo Finance, entry-level roles at Blackstone (November 2025)", "https://finance.yahoo.com/news/harder-ever-entry-level-role-180301522.html", "full-time analyst applications, schools, associate hiring")
BXFL = ("UNC Career Hub, 2026 Blackstone US Future Leaders Program", "https://careerhub.unc.edu/event/2026-blackstone-us-future-leaders-program/", "2026 dates and eligibility")
BXFL25 = ("Out for Undergrad job board copy, 2025 Blackstone US Future Leaders Program", "https://careers.outforundergrad.org/companies/blackstone-2/jobs/57281216-2025-blackstone-us-future-leaders-program", "the October 3, 2025 deadline")

KFAQ = ("KKR, U.S. 2028 Summer Analyst Program FAQ (PDF)", "https://www.kkr.com/content/dam/kkr/careers/student-careers/resources/kkr-2028-summer-analyst-program-faq.pdf", "every summer 2028 date and rule on this page")
KSTU = ("KKR, Student Careers", "https://www.kkr.com/careers/student-careers", "where the full list of teams goes live")
KJ = "https://www.kkr.com/careers/student-careers/student-career-opportunities/post?gh_jid="
KTE = ("KKR, 2027 Summer Analyst Program, Technology posting", KJ + "6149021004", "dates, pay, graduation window")
KSA = ("KKR, 2027 Summer Analyst Program, Individual Markets Sales posting", KJ + "6173367004", "pay, graduation window, SIE exam")
KOC = ("KKR, 2027 Finance Off-Cycle Intern posting", KJ + "6306110004", "pay, hours, accounting major, graduation window")
KHC = ("KKR, 2027 Summer Analyst Program, Human Capital posting", "https://www.kkr.com/careers/student-careers/student-career-opportunities/post?gh_jid=6149022004", "2027 hourly pay")
KFOR = ("Fortune, how to get hired at KKR (September 2024)", "https://fortune.com/2024/09/05/kkr-summer-interns-analysts-getting-hired-blackstone-pay-private-equity/", "applications, class size, interviews, a former intern's pay")

ASOPH = ("Apollo, 2027 Sophomore Summer Analyst posting", "https://athene.wd5.myworkdayjobs.com/en-US/nonpubapollocareersite/job/XMLNAME-2026-Sophomore-Summer-Analyst_R253747", "class year, teams, duties, pay (now closed)")
AENG = ("Apollo, 2027 Summer Analyst, Engineering posting", "https://athene.wd5.myworkdayjobs.com/en-US/nonpubapollocareersite/job/XMLNAME-2027-Summer-Analyst--Engineering_R255266", "offices, graduation date, pay (now closed)")
AKLE = ("University of Pennsylvania, Kleinman Apollo Fellowship", "https://kleinmanenergy.upenn.edu/education/kleinman-apollo-fellowship/", "Penn-only role and its deadline")
AQ3 = ("Apollo, third quarter 2026 results", "https://www.apollo.com/insights-news/pressreleases/2026/11/apollo-reports-third-quarter-2026-results-3394015", "total assets")
ACRED = ("Alternative Credit Investor, Apollo's third quarter (November 2026)", "https://alternativecreditinvestor.com/2026/11/03/apollo-posts-record-q3-origination-and-strong-inflows/", "credit assets")

BKJOB = ("BlackRock, 2027 Summer Internship Program, Americas posting", "https://careers.blackrock.com/job/new-york/2027-summer-internship-program-amers/45831/90628276544", "pay by function and state, eligibility, five-day rule (taken down by January 2, 2027)")
BKFAQ = ("BlackRock, FAQs for students and grads in the Americas", "https://careers.blackrock.com/candidate-faqs-americas", "opening months, review windows, application limits, assessments")
BKPRG = ("BlackRock, Students and graduates, Americas", "https://careers.blackrock.com/students-and-graduates-americas", "program list and Founders Scholarship")
BKBI = ("Business Insider, BlackRock's head of talent (January 2026)", "https://www.businessinsider.com/blackrock-head-of-talent-interview-advice-college-students-2026-1", "acceptance rate")

CAP28 = ("Citadel, Associate Program Summer Internship 2028", "https://www.citadel.com/careers/details/equities-citadel-associate-program-summer-internship-2028/", "eligibility and pay")
CAPG = ("Citadel, The Citadel Associate Program", "https://www.citadel.com/careers/investing/citadel-associate-program/", "length and format")
CAPFT = ("Citadel, Associate Program Full-Time 2027", "https://www.citadel.com/careers/details/equities-citadel-associate-program-full-time-program-2027-us/", "full-time eligibility and base pay")
CQ = ("Citadel, Quantitative Trader intern posting", "https://www.citadel.com/careers/details/quantitative-trader-equity-quantitative-research-intern-us/", "hedge fund quant pay")
CSDS = ("Citadel, Sector Data Scientist 2027 Intern posting", "https://www.citadel.com/careers/details/sector-data-scientist-2027-intern-us/", "pay")
CDISC = ("Citadel, Discover Citadel", "https://www.citadel.com/careers/programs-and-events/discover-citadel/", "dates and deadline")
CDUS = ("Citadel, Discover Citadel US application page", "https://www.citadel.com/careers/programs-and-events/discover-citadel/apply-for-discover-citadel-us-cap/", "the narrower graduation window")
CSEF = ("Citadel, Software Engineering Forum", "https://www.citadel.com/careers/programs-and-events/the-software-engineering-forum/", "dates and deadline")
CSSP = ("Citadel Securities, Spark", "https://www.citadelsecurities.com/careers/programs-and-events/citadel-securities-spark/", "sophomore program and fast track")
CSSPA = ("Citadel Securities, Spark application page", "https://www.citadelsecurities.com/careers/programs-and-events/citadel-securities-spark/apply/", "US dates and deadline")
CSDT = ("Citadel Securities, The Women's Datathon", "https://www.citadelsecurities.com/careers/programs-and-events/datathons/apply-womens-datathon/", "dates and deadline")
CSSW = ("Citadel Securities, Software Engineer intern posting", "https://www.citadelsecurities.com/careers/details/software-engineer-intern-us/", "market maker pay")
CSTF = ("Citadel Securities, Trading Fundamental Analyst intern posting", "https://www.citadelsecurities.com/careers/details/trading-fundamental-analyst-intern-us/", "pay")
CSIV = ("Citadel Securities, Quantitative trading interview process", "https://www.citadelsecurities.com/careers/career-perspectives/quantitative-trading-interview-process/", "interview stages")
CFOR = ("Fortune, 115,900 applications (June 2026)", "https://fortune.com/2026/06/11/115k-young-people-applied-citadel-internships-350-made-cut-acceptance-rate-0-36/", "combined acceptance rate, housing")
CSFOR = ("Fortune commentary by Citadel Securities' people chief (August 2026)", "https://fortune.com/2026/08/18/citadel-internships-get-hired-people/", "the 0.18% figure")

JSI = ("Jane Street, Internships", "https://www.janestreet.com/join-jane-street/internships/", "length, offices, 2025 intern class")
JSH = ("Jane Street, Interviewing", "https://www.janestreet.com/join-jane-street/interviewing/", "deadlines, GPA, reapplying, cover letters")
JSQT = ("Jane Street, Quantitative Trader Internship", "https://www.janestreet.com/join-jane-street/position/8617344002/", "pay and requirements")
JSQR = ("Jane Street, Quantitative Researcher Internship", "https://www.janestreet.com/join-jane-street/position/8498547002/", "pay and requirements")
JSFR = ("Jane Street, Fundamental Research Analyst Internship", "https://www.janestreet.com/join-jane-street/position/8347286002/", "pay and requirements")
JSPDF = ("Jane Street, Probability and Markets (PDF)", "https://www.janestreet.com/static/pdfs/trading-interview.pdf", "the firm's own interview guide")
JSAMP = ("Jane Street, AMP", "https://www.janestreet.com/join-jane-street/programs-and-events/amp/", "program for 2027 high school graduates, March 11 deadline")
JSFT = ("Jane Street, FTTP New York application", "https://www.janestreet.com/apply-fttp-nyc/", "March 2027 dates")
JSFTP = ("Jane Street, FTTP", "https://www.janestreet.com/join-jane-street/programs-and-events/fttp/", "who it is for and what is paid")
JSPRG = ("Jane Street, Programs and events", "https://www.janestreet.com/join-jane-street/programs-and-events/", "Bridge, FOCUS and other programs")

FDI = ("Fidelity, Internships", "https://jobs.fidelity.com/en/students/internships/", "timing, steps, branch and athlete programs")
FDAM = ("Fidelity, Asset management opportunities", "https://jobs.fidelity.com/en/students/asset-management/", "summer 2028 timing by role")
FDCD = ("Fidelity, Career discovery programs", "https://jobs.fidelity.com/en/students/career-discovery-programs/", "high school and first-year programs")
FDW = "https://fmr.wd1.myworkdayjobs.com/en-US/targeted/job/"
FDIB = ("Fidelity, Investor Center internship, Boston", FDW + "Boston-MA/Intern--Investor-Center---Boston--MA_2135876", "dates, class year, pay")
FDIW = ("Fidelity, Investor Center internship, Winter Park", FDW + "900-North-Orlando-Ave-Winter-Park-FL/Intern--Investor-Center---Winter-Park--FL_2135952-1", "dates, class year")
FDCF = ("Fidelity, 2027 full-time Corporate Finance", FDW + "Westlake-TX/XMLNAME-2027-Undergraduate-Full-Time---Corporate-Finance_2133637", "pay")
FDFY = ("Fidelity, 2027 full-time FidYOU Program", FDW + "Westlake-TX/XMLNAME-2027-Undergraduate-Full-Time--Analyst-----FidYOU-Program_2135271", "pay")
FDIS = ("Fidelity, 2027 Investment Sales Development Program", FDW + "Smithfield-RI/XMLNAME-2027-Undergraduate---Investment-Sales-Development-Program_2133499", "licenses, length")
FDHS = ("Handshake copy, Fidelity Equity Research Associate Internship, Summer 2027", "https://app.joinhandshake.com/jobs/10607358/share_preview", "pay, GPA, duties")
FDFI = ("Wikipedia, Fidelity International", "https://en.wikipedia.org/wiki/Fidelity_International", "separate company since 1980")

GUIDES = [
    # ------------------------------------------------------------------ Blackstone
    dict(
        slug="blackstone-internship", parent="private-equity-internship",
        h1="Blackstone internship: summer 2028 is open, and seats are few",
        title="Blackstone Internship 2028: Open Now, Pay, Odds | M&A Prep",
        desc="Blackstone's summer 2028 internship is open. See the 13 New York groups, the $110,000 posted base, the interview steps and what the 0.2% figure measures.",
        short="The Blackstone internship for summer 2028 is open. Thirteen New York postings, dated December 28, 2026, were live on January 2, 2027. They take students graduating from fall 2028 to spring 2029, run 10 weeks and list a $110,000 yearly base, about $2,115 a week. Applications are read as they arrive. No intern acceptance rate is published.",
        lede=["The Blackstone internship is not a warm-up for the real hiring. It is the real hiring. Business Insider reported in November 2025 that a large majority of Blackstone's full-time analysts come through the summer program. Miss it, and the next door is the associate one, which wants about two years of experience.",
              f"So timing matters. If you are a sophomore, your window is open now. If the words fund, buyout or carry are still fuzzy, read {a('what-is-private-equity', 'what private equity is')} first."],
        sections=[
            ("Blackstone internship facts",
             tbl(["Question", "Answer"], [
                 ["Length", "About 10 weeks"],
                 ["Who it is for", "The summer after junior year. For 2028, students graduating from fall 2028 to spring 2029. First-year business school students apply for the associate version"],
                 ["When jobs go up", "Summer 2028 postings are dated December 28, 2026. The student page says January through March, so more groups may follow"],
                 ["Closing date", "None printed. Applications are read on a rolling basis"],
                 ["US interviews", "Start in February for programs the following year, and run through December"],
                 ["How many groups can you apply to?", "More than one. No limit is stated"],
                 ["Cover letter", "Not needed"],
                 ["Interns", "More than 170 in summer 2025, up from more than 150 the year before"],
                 ["Acceptance rate for interns", "Not published"]])),
            ("You apply to a group, not to Blackstone",
             p("Each posting is its own job. These 13 were live for summer 2028 on January 2, 2027. All are in New York, and two also hire in San Francisco.")
             + tbl(["Group", "What the work is", "What to study first"], [
                 [f"Private equity: {ext(BX28, 'BCP')} (also San Francisco), {ext(BXNY + 'Tactical-Opportunities--Summer-Analyst_46756', 'Tactical Opportunities')}, {ext(BXNY + 'Private-Equity-Infrastructure--Summer-Analyst_46763', 'Infrastructure')}, {ext(BXNY + 'BXPE-Summer-Analyst_46780', 'BXPE')}", "Buying companies, or parts of them. BXPE does it for a fund sold to individuals", "LBO basics, valuation, one industry you know well"],
                 [f"{ext(BXCI, 'Credit and Insurance')} (also San Francisco)", "Lending to companies, and investing for insurers", "Interest coverage, leverage, downside cases"],
                 [f"Real estate: {ext(BXRP, 'Partners')}, {ext(BXNY + 'Real-Estate-Core--Summer-Analyst_46952', 'Core+')}", "Partners buys and runs buildings. The Core+ job helps manage the fund itself: cash, financing, reporting", "Rent, operating income, cap rates"],
                 [f"{ext(BXNY + 'Real-Estate-Debt-Strategies-Summer-Analyst_46886', 'Real Estate Debt Strategies')}", "Lending against property", "Loan size against value, interest coverage"],
                 [f"{ext(BXNY + 'Strategic-Partners--Investment-Summer-Analyst_46894', 'Strategic Partners, Investment')}", "Buying stakes in other private funds", "How a fund pays its investors back over time"],
                 [f"{ext(BXNY + 'BXMA-Absolute-Return-Summer-Analyst_46752', 'BXMA Absolute Return')}", "Picking hedge funds and some direct investments", "The main hedge fund strategies"],
                 [f"{ext(BXNY + 'Investment-Data-Science-Summer-Analyst_46788', 'Investment Data Science')}", "Using data to help deal teams", "Statistics, Python, one project you can explain"],
                 [f"Client solutions: {ext(BXNY + 'Real-Estate-ICS-Summer-Analyst_46770', 'Real Estate')}, {ext(BXNY + 'Strategic-Partners--Institutional-Client-Solutions-Summer-Analyst_46797', 'Strategic Partners')}", "Raising money and reporting to big investors", "Explaining returns in plain words"]])
             + p("All 13 list the same $110,000 yearly base. That is about $2,115 a week, or roughly $21,150 for 10 weeks before tax. Private Wealth, which listed $100,000 for summer 2027, was not up for 2028 yet. The last column is our reading of each job, not a list Blackstone publishes.",
                 "Notice that only some of these jobs pick investments. Blackstone does not say how many interns sit in each group.")),
            ("The 0.2% figure is not about interns",
             p("You will see 0.2% quoted as the internship acceptance rate. It is not. That number is 57,000 applications for 138 <b>full-time analyst</b> jobs in the 2025 class. Blackstone has not said how many people applied for its 170 or so internships.",
                 "One useful detail from the same report: the 2025 analyst class came from more than 65 universities. You do not need one of ten famous names on your resume.")),
            ("From resume to final round",
             ol("<b>Resume.</b> The 2028 postings require a PDF with your graduation month, year and GPA. They also say an AI tool scores resumes and that the score is one factor. Use the posting's own words for skills you truly have.",
                "<b>First round.</b> A video interview with someone from the team.",
                "<b>Later rounds.</b> A series of face-to-face meetings.")
             + p(f"Drill {a('private-equity-interview-questions', 'private equity interview questions')} and one {a('paper-lbo-practice-problems', 'paper LBO')} a week.")),
            ("A real estate question you can do in your head",
             problem("The warehouse that lost $20 million by standing still",
                     "Example, made up. A warehouse earns $6.0M a year after operating costs. That is net operating income, or NOI. A fund buys it at a 5% cap rate, where value = NOI / cap rate. Interest rates climb and buyers now want 6%. What is it worth? How much must NOI grow to get back to even?",
                     [["Price paid", "$6.0M / 5%", "$120M"],
                      ["Value now", "$6.0M / 6%", "$100M"],
                      ["NOI needed at 6%", "$120M x 6%", "$7.2M"],
                      ["Growth needed", "$7.2M / $6.0M - 1", "20%"]],
                     "Nothing happened to the building and it still lost $20M, about 17%. Getting back takes 20% more income. Say that in an interview, then ask how long the leases run, because that decides how fast rent can catch up.")),
            ("Who should do what this winter",
             tbl(["You are", "Your honest position", "Do this"], [
                 ["19, sophomore (Class of 2029)", "This is your year. Summer 2028 is open", f"Pick two groups you can defend and apply in the first two weeks of January. If you lean tech, also apply by February 12, 2027 for the {ext(BXFI, 'Future Innovators Program')}, one day in Miami on March 18 or 19"],
                 ["20, junior (Class of 2028)", "Interviews for summer 2027 began in early 2026. By Blackstone's own calendar that cycle is ending. One New York role was still listed on January 2", f"If you know Python and statistics, apply to {ext(BXDS, 'Investment Data Science, summer 2027')}. If not, take a 2027 seat where you build models: a mid-size bank, a private credit fund, a real estate shop. Then aim at full-time banking"],
                 ["21, senior (Class of 2027)", "Most full-time analyst jobs go to former interns", "Start in banking or valuation. Blackstone runs its own associate process for people with about two years of experience"],
                 ["18, freshman (Class of 2030)", "The US Future Leaders Program is for sophomores. The 2026 one ran December 1 to 3 in New York", "Put September 2027 in your calendar. The 2025 edition closed on October 3. The 2026 one asked for online games and a recorded interview"],
                 ["17, high school senior", "Nothing here is open to you yet", "Learn accounting basics and join an investment club in your first month of college"]])
             + p(f"Juniors: two years in banking first is a normal road into this industry. See {a('private-equity-recruiting-timeline', 'how private equity recruiting works after banking')}.")),
            ("An email that asks for one thing",
             mail("Penn State sophomore, one question about private credit",
                  "Hi Maya,\nI am a sophomore at Penn State applying to Blackstone's 2028 summer analyst roles, and I saw you moved from our finance club to the credit team.\nI have read two of your group's recent loans. My question: when you were an intern, what did you get wrong in your first downside case?\nIf you have ten minutes in the next two weeks I would be grateful. If not, a one-line answer would still help.\nThank you,\nSam")
             + p("This is a made-up example. Ask about something only that person can answer, and do not ask for a referral in the first message. If you are under 18, have a parent or counselor look over any message to an adult you do not know, and keep meetings on video or at school.")),
            ("Blackstone and similar openings", openings(firm="blackstone|general atlantic|bain capital|ares|charlesbank|riverside", limit=7)
             + p("If the tracker still shows an estimated date for Blackstone, go by the postings linked above.")),
            ("Sources", sources(BX, BX28, BXCI, BXRP, BXDS, BXFI, BXPW, BXYF, BXBI, BXFL, BXFL25)),
        ],
        faqs=[
            ("What is the Blackstone internship acceptance rate?", "Blackstone does not publish one. The 0.2% figure online is for full-time analysts in the 2025 class: 57,000 applications for 138 jobs. Blackstone hosted more than 170 interns in summer 2025."),
            ("How much do Blackstone interns get paid?", "All 13 summer 2028 New York postings list $110,000. For summer 2027, Private Wealth listed $100,000. Those are yearly rates. Ten weeks at $110,000 is about $21,150 before tax."),
            ("When do Blackstone summer 2028 applications open?", "They are open. The first postings are dated December 28, 2026, and 13 in New York were live on January 2, 2027. No closing date is printed. The student page says positions appear through March and US interviews start in February."),
            ("Can sophomores intern at Blackstone?", "The summer analyst program is for juniors, but sophomores apply for it more than a year ahead, starting in the winter of sophomore year. Sophomores can also apply in the fall for the US Future Leaders Program, a short event in New York in December."),
            ("What GPA do you need for Blackstone?", "Blackstone does not state a minimum. Its 2028 postings do require your GPA on the resume, so leaving it off is not an option."),
        ],
        related=["private-equity-internship", "kkr-internship", "apollo-internship", "private-equity-recruiting-timeline", "private-equity-interview-questions", "paper-lbo-practice-problems", "sophomore-finance-internships", "real-estate-private-equity-internship"],
        cta=("Blackstone interviews move from your resume to deal math fast. Practice both, free.", "Start practicing", "#train"),
    ),
    # ------------------------------------------------------------------ KKR
    dict(
        slug="kkr-internship", parent="private-equity-internship",
        h1="KKR internship: the summer 2028 round starts January 2, 2027",
        title="KKR Internship 2028: January 2 Start, Rules, Pay | M&A Prep",
        desc="KKR set January 2, 2027 as the start of its summer 2028 internship round. The three-application limit, teams, interview steps, pay, and 2027 jobs still open.",
        short="KKR set January 2, 2027 as opening day for its US 2028 summer analyst internship. The postings were not up yet when we last looked, on the evening of January 1 in New York, so check its student page. The program runs 10 weeks, June 5 to August 11, 2028, in New York and San Francisco, for students graduating December 2028 to June 2029. You get three applications at most. Interviews are rolling, so apply in the first few days.",
        lede=["Many investment firms make you guess when they open. KKR printed the date. Its FAQ for the summer 2028 KKR internship says January 2, 2027, tells you to apply as soon as possible, and says offers go out on a rolling basis.",
              "Rolling means early applicants compete for all the seats and late ones compete for what is left. If you are a sophomore, do this before classes start."],
        sections=[
            ("What KKR has confirmed for summer 2028",
             tbl(["Item", "KKR's answer"], [
                 ["Applications open", "<b>January 2, 2027</b>"],
                 ["Closing date", "None given. Interviews and offers are rolling"],
                 ["Internship dates", "June 5 to August 11, 2028 (10 weeks)"],
                 ["Who can apply", "Undergraduates finishing between December 2028 and June 2029"],
                 ["Offices", "New York and San Francisco"],
                 ["Maximum applications", "Three, counting business and office location"],
                 ["Full-time offers", "2029 analyst offers may follow, based on performance and headcount"]])),
            ("Look at what is missing: private equity",
             p("KKR is a private equity name. Yet its FAQ lists eight businesses that are hiring, and private equity is not one of them. KKR said the complete list would go up on January 2, so look there before you choose. Do not build your plan around private equity unless you see it.")
             + tbl(["On the list", "What the job is, in plain words", "Prep that pays off"], [
                 ["Leveraged Credit, Private Credit", "Lend to companies and get paid back", "Interest coverage, and what lenders recover when things go wrong"],
                 ["Infrastructure, Real Estate", "Own things people keep using: pipes, towers, buildings", "Contract length, steady cash flow, cap rates"],
                 ["Capital Markets", "Arrange the debt and equity for deals", "How a buyout is paid for, layer by layer"],
                 ["Insurance", "Invest money that backs insurance policies", "Matching long promises with long assets"],
                 ["Global Client Solutions", "Raise money from pensions and other investors", "Explaining a fund clearly"],
                 ["Global Macro and Asset Allocation", "Form views on growth, rates and markets", "One view you can defend with data"]])
             + p(f"Start with {a('what-is-an-lbo', 'what an LBO is')}. It explains why the credit and capital markets teams exist.")),
            ("How to spend three applications",
             p("The FAQ says the limit counts business <b>and</b> office location. We read that as: Infrastructure in New York plus Infrastructure in San Francisco uses two of your three.")
             + card("A sensible set", ["Two teams that share the same prep, such as Private Credit and Leveraged Credit", "One you have a real reason for: a class, a job, a family trade", "Cities you would really move to"], tag="Do")
             + card("A wasted set", ["Three unrelated teams, so each answer to 'why this group' sounds borrowed", "The same team in both cities plus nothing else", "Any team whose job you cannot explain in two sentences"], tag="Avoid")),
            ("Your list for the first three days",
             ul("Finish a one-page resume with your graduation month and year.",
                "Write three sentences on why each team. If one takes you an hour, drop that team.",
                "Read about one KKR deal per team. Write down what KKR bought or lent, and one thing that could go wrong.",
                "Record yourself answering 'tell me about yourself' in 90 seconds. The first step can be a pre-recorded video.",
                "Open the student page, check the full list, then send your applications within three days of the jobs going up.")
             + p(f"Need the 90-second answer? Use {a('tell-me-about-yourself-finance', 'this structure')}.")),
            ("Interviews: what KKR says and what an intern said",
             p("KKR says the steps vary by team and can include recorded video, live behavioral and technical interviews, and case studies or modeling tests where they fit. In 2024 Fortune reported that candidates meet six to eight executives, and one former intern described an online test of nearly an hour.",
                 "KKR's FAQ also answers a newer question: how good do you need to be with AI? You need not be an expert, but you should be comfortable using it. Have an answer ready.")
             + qa([
                 ("How have you used AI in your work?", "<b>Example answer.</b> \"I use it to get to a first draft faster, then I check it. For a class project on a water company I asked it to pull debt figures from the annual report. It mixed up total debt and net debt. I caught it because debt to EBITDA came out lower than the number in the company's own presentation. So my rule is that any figure I present, I trace back to the filing.\""),
                 ("Why infrastructure and not private equity?", "<b>Example answer.</b> \"I like businesses where the hard question is the contract, not the fashion. A cell tower can have years of signed leases. The work becomes: what happens to our return if one tenant leaves or rates go up a point? I enjoy that kind of question.\""),
                 ("A company has 6x debt to EBITDA. Is that too much?", "It depends on how steady the cash flow is and what the debt costs. At 10% interest, 6x debt means interest eats 60% of EBITDA (6 x 10%). A regulated utility might live with that. A clothing brand probably would not.")])),
            ("Pay and odds",
             tbl(["Data point", "What we know"], [
                 ["Summer 2028 pay", "Not known yet. Read the pay line on each posting"],
                 ["Summer 2027, Human Capital, Boston", "$35 an hour, about $14,000 for 10 weeks at 40 hours. This is an HR role, not investing"],
                 ["Investment roles, 2024", "A former intern told Fortune analysts earned about $110,000 a year, prorated for interns"],
                 ["Acceptance", "Fortune, 2024: about 7,000 campus applications a year, fewer than 1% get an offer"],
                 ["Class size", "50 summer analysts, according to the same former intern"]])
             + p("Fifty seats across every team in two cities. You can do everything right and still hear no, so apply to banks at the same time.")),
            ("Juniors: what KKR still has for 2027",
             tbl(["Job, listed January 2, 2027", "Where", "Pay", "Who it asks for"], [
                 [f"{ext(KTE, 'Technology Summer Analyst')}", "New York", "$90,000 to $100,000 a year", "Graduating December 2027 to June 2028, computer science or a technical field"],
                 [f"{ext(KHC, 'Human Capital Summer Analyst')}", "Boston", "$35 an hour", "Graduating December 2027 to June 2028"],
                 [f"{ext(KSA, 'Insurance sales Summer Analyst')}", "Wayne, PA", "$27.88 an hour", "Graduating December 2027 to June 2028. You study for the SIE exam"],
                 [f"{ext(KOC, 'Finance Off-Cycle Intern')}", "Boston", "$30 an hour", "Accounting majors graduating December 2027 to June 2028. February to August 2027, at least 20 hours a week"]])
             + p("None of these is an investing seat, and none prints a closing date. The off-cycle job is accounting and reporting for KKR's credit and markets business. It starts in February, so send that one first.")),
            ("Where you stand, by year",
             card("Sophomore, 19: this is for you", ["Class of 2029 fits the graduation window exactly.", f"Apply in January, then keep going with banks. Most of {a('sophomore-finance-internships', 'sophomore recruiting')} happens at the same time."], tag="Apply in January")
             + card("Junior, 20: look sideways", ["Students apply in the second semester of sophomore year, per Fortune. For you that was last spring.", "Support roles run later. The table above shows four that were still listed.", "Also email small local funds and lenders that do not post jobs. One real question is enough."], tag="Summer 2027")
             + card("Senior, 21: come back in two years", ["KKR's FAQ describes analyst offers as following the internship.", "A bank or valuation analyst job is the standard bridge."], tag="Class of 2027")
             + card("Freshman or high school senior, 17 to 18", ["No KKR program for you is listed. Get one analytical job, even at a local lender or an accounting office. Freshmen: your turn is likely January 2028.", "Under 18? Have a parent or counselor read any email to an adult you do not know."], tag="Later")),
            ("KKR and firms on the same calendar", openings(firm="kkr|general atlantic|ares|bain capital|audax|silversmith|alpine", limit=8)
             + p("If the tracker still shows an estimated date for KKR, trust KKR's own FAQ: January 2.")),
            ("Sources", sources(KFAQ, KSTU, KTE, KHC, KSA, KOC, KFOR)),
        ],
        faqs=[
            ("When does the KKR summer 2028 internship open?", "KKR's own FAQ gives January 2, 2027. Interviews and offers are rolling and no closing date is given, so apply within the first few days."),
            ("What is the KKR internship acceptance rate?", "Fortune reported in September 2024 that KKR gets about 7,000 campus applications a year and that fewer than 1% of applicants receive an offer. KKR has not published a newer figure."),
            ("How many KKR roles can I apply to?", "Three at most for the summer 2028 program. KKR says the count includes both business and office location."),
            ("Does KKR take sophomores as interns?", "Not for a sophomore summer that we could find. But sophomores apply in January for the internship they do after junior year, so sophomore winter is when it counts."),
        ],
        related=["private-equity-internship", "blackstone-internship", "apollo-internship", "private-credit-internship", "lbo-interview-questions", "why-private-equity-answer", "sophomore-finance-internships", "private-equity-recruiting-timeline"],
        cta=("KKR's first step can be a recorded video. Practice one before you apply, free.", "Try a mock interview", "#interview"),
    ),
    # ------------------------------------------------------------------ Apollo
    dict(
        slug="apollo-internship", parent="private-equity-internship",
        h1="Apollo internship: the sophomore role, pay and how to prepare",
        title="Apollo Internship: Sophomore Role, Pay, Dates | M&A Prep",
        desc="Apollo internship guide: the paid sophomore summer analyst role, posted pay, which teams take interns, application timing and a lender's case to practice.",
        short="The Apollo internship that stands out is for sophomores, and it is paid. The summer 2027 role runs 10 weeks for the Class of 2029, at $70,000 to $100,000 annualized, about $1,350 to $1,920 a week. Apollo has not published a summer 2028 opening date or an acceptance rate.",
        lede=["People apply for an Apollo internship thinking of leveraged buyouts. Follow the money instead. At the end of September 2026 Apollo managed about $1.07 trillion, and about $870 billion of that was credit. That is roughly 81%. Apollo is mostly a lender.",
              "That changes how you prepare. A buyout investor asks how good it can get. A lender asks what happens if it goes badly, and whether we still get paid."],
        sections=[
            ("What Apollo has posted",
             tbl(["Role", "Who", "Pay, annualized", "Status"], [
                 ["2027 Sophomore Summer Analyst, 10 weeks", "Class of 2029", "$70,000 to $100,000", "Closed by December 21, 2026"],
                 ["2027 Summer Analyst, Engineering, 10 weeks. New York, Austin, El Segundo", "Graduating May or June 2028", "$120,000, about $2,310 a week", "Closed by December 21, 2026"],
                 ["Kleinman Apollo Fellowship, 10 weeks", "University of Pennsylvania, Class of 2029 only", "$70,000 to $100,000", "Closed October 23, 2026"],
                 ["Summer 2028 roles", "Not announced", "Not announced", "No date published. Nothing listed on January 2, 2027"]])
             + p("Two practical notes. The engineers are paid more than anyone in the sophomore range. And Apollo's job links run through a site with Athene in the address. Athene is its retirement and insurance business, so you are in the right place.")),
            ("The sophomore posting, read closely",
             p("The posting says roles for rising juniors may be available on these teams: Client and Product Solutions, Credit, Hybrid Value, Private Equity, Sustainability and Infrastructure, Financial Institutions Group, Engineering and Human Capital. A rising junior in summer 2027 is a sophomore today. So yes, a 19-year-old could land on a private equity team. The word doing the work is <b>may</b>. Apollo does not say how many seats exist on any team.")
             + ul("<b>It asks for</b> a strong academic record, comfort in Excel, and interest in finance shown through earlier internships and coursework. No GPA cutoff is stated.",
                  "<b>Interns do</b> company research, financial models with stress tests, and drafts for the investment committee, the group that approves deals.",
                  "<b>The hint</b> is the phrase stress testing. They want someone who tries to break their own model.")),
            ("Think like a lender: a five-minute case",
             problem("Would you make this loan?",
                     "Example, made up. A packaging company earns $50M of EBITDA. A buyer pays 8x, using a $250M loan at 10% interest. Then a recession cuts EBITDA by 30% and similar companies sell for 7x. Is the lender safe? What about the owner?",
                     [["Price and equity", "8 x $50M = $400M, less $250M debt", "$150M equity"],
                      ["Debt load at the start", "$250M / $50M", "5.0x EBITDA"],
                      ["Interest coverage at the start", "$50M / $25M", "2.0x"],
                      ["EBITDA in the recession", "$50M x 70%", "$35M"],
                      ["Coverage in the recession", "$35M / $25M", "1.4x"],
                      ["Company value in the recession", "7 x $35M", "$245M"],
                      ["Lender recovery if sold then", "$245M / $250M", "98%"]],
                     "The company can still pay its interest at 1.4x, before taxes and equipment spending. Even in a sale at the bottom, the lender gets back 98 cents on the dollar. The owner's $150M is gone. Same company, same recession, two very different jobs. For the credit seat, end with the question a lender would ask: what do our loan documents let us do when coverage falls below 1.5x?")
             + p(f"For the owner's side of the same math, use {a('lbo-interview-questions', 'LBO interview questions')}. For what happens when the loan does fail, see {a('bankruptcy-recovery-waterfall', 'who gets paid in a bankruptcy')}.")),
            ("Turn a normal job into a credit line on your resume",
             tbl(["Before", "After (example, only if true)"], [
                 ["Treasurer of student club", "Collected $9,200 in dues from 115 members; cut late payers from 31 to 6 by moving the deadline before the first event"],
                 ["Worked at a landscaping company", "Tracked 40 customer accounts, flagged 5 that paid over 60 days late, and set up deposits for new ones"],
                 ["Took corporate finance", "Built a model of a listed trucking firm; found interest coverage fell below 2x if revenue dropped 15%"]])
             + p("Every line shows who owed money, what could go wrong and what you did. That is credit work at any size.")),
            ("What Apollo offers at 21, 20, 19, 18 and 17",
             tbl(["Age", "What is realistic at Apollo", "What to do instead or as well"], [
                 ["21, senior", "Apollo does not describe a route for seniors without an internship on the postings we read. Assume it is closed until experienced hiring", f"Look at bank leveraged finance and {a('private-credit-internship', 'private credit')} analyst jobs. That is the most direct training for this firm"],
                 ["20, junior", "Engineering was the 2027 role we could find for your year, and it is closed. On January 2 the site showed 2027 jobs only at the summer associate level, above yours", "Try regional banks' credit programs and smaller direct lenders, which hire late"],
                 ["19, sophomore", "A rare paid summer built for your year. Penn's version closed in October, so treat the fall as the season", "If it is gone, get any 2027 job that involves a balance sheet. Then watch for summer 2028 posts through spring and fall"],
                 ["18, freshman", "Your turn is fall 2027, if Apollo repeats the program for the Class of 2030. It has not said so", "The posting wants earlier internships. So a small finance job this coming summer helps most"],
                 ["17, high school senior", "Nothing", "Learn to read a balance sheet. Give it a weekend. Every job on this page starts there"]])),
            ("How few investing seats there are",
             p("Apollo publishes no intern count and no application count. Any acceptance rate you see is a guess. What we can say is that the sophomore posting names eight teams, and several of them do not pick investments. If only a private equity seat would make you happy, you are aiming at a handful of chairs.",
                 f"The wider target is better anyway. Credit teams at banks, insurers and direct lenders teach the same habits, and they can lead back to firms like this one. Compare the options in {a('investment-banking-exit-opportunities', 'where banking analysts go next')}.")),
            ("Apollo and other credit-heavy firms", openings(firm="apollo|ares|atlas sp|sculptor|oaktree|barings|waterfall", limit=8)),
            ("Sources", sources(ASOPH, AENG, AKLE, AQ3, ACRED)),
        ],
        faqs=[
            ("Does Apollo have a sophomore internship?", "Yes. Apollo posted a 2027 Sophomore Summer Analyst role for the Class of 2029: 10 weeks, $70,000 to $100,000 annualized. It had closed by December 21, 2026 and was still closed on January 2, 2027."),
            ("What is the Apollo internship acceptance rate?", "Apollo does not publish one, and it does not share how many people apply. Treat any percentage you find online as an estimate."),
            ("How much do Apollo interns make?", "Summer 2027 postings listed $70,000 to $100,000 for sophomores and $120,000 for engineering. Over 10 weeks that is about $13,460 to $19,230, and about $23,080 for engineering, before tax."),
            ("When do Apollo summer 2028 applications open?", "Apollo has not said. Our tracker carries an estimate based on past cycles. Set an alert and check the job site monthly."),
        ],
        related=["private-equity-internship", "private-credit-internship", "blackstone-internship", "kkr-internship", "sophomore-finance-internships", "lbo-interview-questions", "bankruptcy-recovery-waterfall", "what-is-an-lbo"],
        cta=("Credit interviews are coverage, leverage and recovery. Drill them five minutes a day, free.", "Start training", "#train"),
    ),
    # ------------------------------------------------------------------ BlackRock
    dict(
        slug="blackrock-internship", parent="asset-management-internship",
        h1="BlackRock internship: four functions, three opening dates",
        title="BlackRock Internship: Dates, Pay, Odds | M&A Prep",
        desc="BlackRock internship dates by function, hourly pay by state, the two-application limit, the five-day video assessment, and the under 3% acceptance rate.",
        short="BlackRock's summer internship is nine weeks, June through August. Investments applications open in January, Client and Product and Corporate roles in March, and Technology in July. Summer 2027 pay is $38.46 to $60.10 an hour, depending on function and state. BlackRock accepted under 3% of early-career applicants in 2025.",
        lede=["There is no single BlackRock internship deadline. The firm hires for four functions, and they open at three different times. Students who wait for one big date in the fall miss the investing seats, which are picked in February and March.",
              "The good news: BlackRock publishes the calendar, the rules and the pay. You can plan the whole thing tonight."],
        sections=[
            ("The calendar and the pay, by function",
             tbl(["Function", "Opens", "Reviewed", "Pay per hour in NYC, CA, WA, DC", "Pay per hour in FL, GA, IL, MA, NJ, DE"], [
                 ["Investments", "January", "February to March", "$45.67 to $59.13", "$40.87 to $53.85"],
                 ["Client and Product", "March", "April to May", "$40.87 to $59.13", "$38.46 to $53.37"],
                 ["Corporate and Strategic", "March", "April to May", "$43.26 to $59.13", "$38.46 to $53.37"],
                 ["Technology", "July", "September to December", "$50.48 to $60.10", "$40.87 to $53.85"]])
             + p("Pay is from the summer 2027 posting. Nine weeks of 40 hours in a New York investments seat is about $16,440 to $21,290 before tax.",
                 "All of these months fall in the year <b>before</b> the internship. By that calendar, Investments for summer 2028 should open in January 2027. BlackRock has not posted the day, and nothing for summer 2028 in the US was on its job site on January 2.")),
            ("The 2027 posting is gone. What can a junior still do?",
             p("The summer 2027 posting for the Americas was still up on December 22, 2026. By January 2 the page was gone. That fits the calendar above. Technology was the last function in line, and its review window ended in December.")
             + ul("<b>If you applied before it came down,</b> check your inbox and spam folder for the video link. The five-day clock below is real.",
                  "<b>Do not be fooled by the other 2027 listings.</b> The US internships our search of BlackRock's job site turned up on January 2 were Quantitative Masters programs, for graduate students.",
                  f"<b>Go where the seats are.</b> T. Rowe Price, PIMCO and Vanguard all had summer 2027 jobs up on January 2. {a('asset-management-internship', 'Our asset management guide')} covers the rest.")),
            ("One program, three picks, no do-overs",
             ul("You choose <b>one program</b> for the year.",
                "One application names up to two functions. A second application can add a third. That is the ceiling.",
                "Withdrawing does not give you the slot back.",
                "If you are turned down, you can try again next year if your graduation date still fits.")
             + p(f"Rank before you click. If you want to pick investments, put that first and in January. {a('equity-research-interview-questions', 'Equity research questions')} are close to what you should be able to answer.")),
            ("The five-day video",
             p("After you apply, you get a link to a recorded video assessment. You have five days. Miss it and your application is withdrawn automatically. You have up to three minutes per question, one sitting, under 15 minutes in total, no retakes. Software engineering and analytics and modeling roles add a coding test of about an hour.",
                 "Do not submit an application on the night before a trip or an exam week. The clock starts when you do.")
             + script_block("Example answer: why this function? (about 60 seconds)", "\"I want to work in fixed income because of a mistake. Last year I ran a mock portfolio for our club and put a fifth of it in a long-term bond fund, thinking bonds were the safe part. Rates went up and it was our worst position. I went back and learned duration, which tells you roughly how much a bond's price falls when rates rise. Now I run a small spreadsheet that shows the club what a one-point move would do to us. I would like to do that at a scale where it protects someone's retirement, and I would like to learn it from people who have been through more than one rate cycle.\"")
             + p("Why it works: one mistake, one skill, one tool, one reason to care. Swap in your own. If you invent the story, the follow-up question will find you.")),
            ("What BlackRock means for you, year by year",
             tbl(["Year", "Eligible for", "Best use of this winter"], [
                 ["Junior (20)", "Nothing new for summer 2027. The posting is down", "Work the open list below. An asset manager with a smaller name teaches the same job"],
                 ["Senior (21)", "The two-year full-time analyst program, for people graduating September 2026 to July 2027. It opened in July and was reviewed September through December", "Apply now only if it is still listed. If not, look at fund analyst, middle office and wealth management roles"],
                 ["Sophomore (19)", "Summer 2028, if BlackRock moves its graduation window forward one year as usual", "Be ready now: resume done, two functions chosen, video practiced. Investments opens in January, so check the job site twice a week"],
                 ["Freshman (18)", "None. BlackRock's Americas page lists no first-year program", "Run a real or paper portfolio and write one page a month on what you got wrong"],
                 ["High school senior (17)", "None", "Learn what an index fund is and who runs it. Then read one fund's annual letter"]])
             + p("One extra for interns: BlackRock says its 2027 US summer interns are eligible for its Founders Scholarship, a $20,000 merit award.")),
            ("How hard is it to get in?",
             p("Business Insider reported in January 2026 that BlackRock took less than 3% of more than 60,000 applicants to its early-career programs in 2025. That covers all of them, not only the summer internship. BlackRock does not break out the intern rate.",
                 f"That is hard, but kinder than the 0.36% reported for {a('citadel-internship', 'Citadel and Citadel Securities')}. Also look at what {a('fidelity-internship', 'Fidelity')} offers on a different calendar.")),
            ("Asset management openings to watch", openings(firm=r"blackrock|t\. rowe|pimco|bny|dodge|harris assoc|lazard|wellington", text="blackrock|t. rowe|pimco|investment management|asset management|dodge|harris|wellington", limit=9)),
            ("Sources", sources(BKFAQ, BKJOB, BKPRG, BKBI)),
        ],
        faqs=[
            ("When do BlackRock summer 2028 internships open?", "BlackRock has not posted a day. Its Americas FAQ says Investments opens in January, Client and Product and Corporate roles in March, and Technology in July of the year before the internship."),
            ("How much does a BlackRock intern make?", "The summer 2027 posting lists $38.46 to $60.10 an hour across functions and states. Investments interns in New York City, California, Washington state and D.C. are listed at $45.67 to $59.13."),
            ("What is BlackRock's acceptance rate?", "Under 3% across all early-career programs in 2025, from more than 60,000 applicants, according to Business Insider. The internship alone is not reported."),
            ("Does BlackRock require a certain GPA?", "The 2027 posting and the student FAQ do not state one."),
            ("Can freshmen intern at BlackRock?", "Not through the summer program. The 2027 posting was for students graduating between September 2027 and July 2028, which is mostly current juniors."),
        ],
        related=["asset-management-internship", "fidelity-internship", "equity-research-internship", "bond-math-interview-questions", "how-to-pitch-a-stock-interview", "quant-internship", "finance-internship-resume", "junior-year-finance-internships"],
        cta=("Five days, one take. Practice recorded answers before BlackRock's clock starts, free.", "Practice an interview", "#interview"),
    ),
    # ------------------------------------------------------------------ Citadel
    dict(
        slug="citadel-internship", parent="hedge-fund-internship",
        h1="Citadel internship: two firms, two applications",
        title="Citadel Internship: Pay, Acceptance Rate, Dates | M&A Prep",
        desc="Citadel and Citadel Securities are two firms with separate internships. Posted pay, acceptance rates, 2027 deadlines for sophomores, and interview steps.",
        short="Citadel is a hedge fund. Citadel Securities is a market maker. A Citadel internship at one does not count toward the other. In 2026 the two together accepted 0.36% of more than 115,900 applications. Sophomores have deadlines ahead: Citadel Securities Spark closes February 9, 2027, and the Discover event closes March 5, 2027.",
        lede=["A Citadel internship can mean two different companies, and it is easy to apply to the wrong one. The two firms share a founder and a name. They do different work, interview differently and post pay separately. Applying to one does not put you in line at the other.",
              f"Pick your firm first. If the terms are new, {a('what-is-a-hedge-fund', 'what a hedge fund does')} takes five minutes."],
        sections=[
            ("Which Citadel do you want?",
             tbl(["", "Citadel", "Citadel Securities"], [
                 ["What it is", "Hedge fund. Invests money for clients", "Market maker. Buys and sells all day so others can trade"],
                 ["You would enjoy it if", "You like being right about a company or a pattern over weeks or months", "You like fast decisions, games and code"],
                 ["Way in without heavy coding", "Citadel Associate Program: stock research, New York, 11 weeks", "Trading Fundamental Analyst, New York"],
                 ["Where to apply", "citadel.com", "citadelsecurities.com"],
                 ["Acceptance rate on its own", "Not published", "0.18%, according to its people chief"]])),
            ("Deadlines still ahead",
             tbl(["Apply by", "What", "Whose program", "Who"], [
                 ["January 11, 2027", "Women's Datathon, Miami, February 5 to 7", "Citadel Securities", "Undergraduates 18 or older, graduating December 2028 to June 2030"],
                 ["<b>February 9, 2027</b>", "Spark, three days in March, New York or Miami", "Citadel Securities", "Second-years in math, statistics, physics, computer science or similar, graduating December 2028 to June 2029"],
                 ["March 5, 2027", "Discover, New York, early April", "Both firms, on separate application pages", "First- and second-years. See the note below"],
                 ["March 5, 2027", "Software Engineering Forum, New York, mid April", "Both firms", "Second-years, graduating December 2028 to June 2029"],
                 ["No date given", "Citadel Associate Program, summer 2028", "Citadel", "Graduating December 2028 to May 2029. Taking applications now"]])
             + p("Spark is the one to circle. Citadel Securities calls it a direct path to its 2028 quant trading internship, with a chance at a fast-tracked offer. Applications are read as they arrive and technical interviews start in January, so do not wait for February 9. A London version closes February 19.",
                 "Note for freshmen: the main Discover page accepts graduation dates through June 2030. One US application page says June 2029. If you are Class of 2030, ask the recruiting team before you rule yourself out. Each person gets one application per program.")),
            ("Posted intern pay, kept apart",
             tbl(["Firm", "Role", "Per week", "Over 11 weeks"], [
                 ["Citadel", "Associate Program, summer 2028", "$2,500 to $3,000", "$27,500 to $33,000"],
                 ["Citadel", "Sector Data Scientist, summer 2027", "$2,800", "$30,800"],
                 ["Citadel", "Quant research and quant trading", "$4,500 to $5,800", "$49,500 to $63,800"],
                 ["Citadel Securities", "Trading Fundamental Analyst", "$3,800 to $4,300", "$41,800 to $47,300"],
                 ["Citadel Securities", "Software engineer", "$4,500 to $5,800", "$49,500 to $63,800"]])
             + p("Base pay only, before tax, and the last column is our multiplication. Fortune reported in June 2026 that interns also get a signing bonus and either a $15,000 housing stipend or company housing.")),
            ("0.36% and 0.18% are not the same measurement",
             p("Fortune reported 0.36% for <b>both firms combined</b> in 2026: more than 115,900 applications, more than 350 interns. In August, Citadel Securities' chief people officer wrote about 210 interns, 115,000 applicants and 0.18% at <b>his firm</b>. The applicant counts are nearly identical, which suggests one shared pool counted two ways. So do not say one firm is twice as hard. Say both are very hard and prepare anyway.",
                 "Fortune also reported that nearly all recruits studied computer science, physics or statistics, and about a tenth studied economics or finance.")),
            ("Interviews",
             p("Citadel Securities describes its quant trading process in public. Expect two phone screens of about 45 minutes, heavy on probability and statistics, then an in-person day with a group trading game and three individual interviews. It says it cares about your reasoning more than the final answer. Citadel does not lay out the steps for its Associate Program the same way.",
                 f"For Citadel Securities, start with the worked problems in our {a('jane-street-internship', 'Jane Street guide')} and {a('brain-teasers-finance-interviews', 'brain teasers')}. For the Associate Program, learn {a('how-to-pitch-a-stock-interview', 'how to pitch a stock')}. The posting wants people who can explain the reasoning behind a view, like this.")
             + script_block("Example pitch, made-up company, about 45 seconds", "\"I would bet against FitCo, a gym chain. Investors like its 12% member growth. I looked at where it came from, and half was one-dollar January trials. If half of those people quit when the trial ends, growth is 9%, not 12%, and sales land about 3% below what the market expects. The stock costs 22 times earnings and slower gyms trade near 14, so a small miss could hurt twice. I am wrong if they keep the trial members. The number that would change my mind is cancellations in the next report.\"")
             + p("It has a view, a reason the market is wrong, a size, and a way to be proven wrong. Check yours for all four.")),
            ("Start here, by class year",
             ul("<b>Second-year, 19.</b> The best-served year at both firms. Quant major: Spark now, Discover as backup. Business major: the Associate Program for 2028 now, then Discover.",
                "<b>Third-year, 20.</b> Quant, software and data science intern postings were listed in December 2026. Apply where you could pass the interview, not everywhere. If you freeze on probability, spend two weeks on it first.",
                "<b>Fourth-year, 21.</b> The Citadel Associate Program has a 2027 full-time version for people graduating December 2026 to July 2027, with base pay of $125,000 to $135,000. It said it was taking applications. If you are graduating this spring, open that link first.",
                "<b>First-year, 18.</b> Discover is the realistic shot. The resume must show your GPA.",
                "<b>High school senior, 17.</b> The student programs we checked require you to be 18 and in college. Learn Python and try a math or programming contest. It is good practice for the probability questions these firms ask.")),
            ("Hedge fund and trading openings", openings(firm=r"citadel|point72|millennium|two sigma|d\.e\. shaw|bridgewater|weiss", limit=9)),
            ("Sources", sources(CAP28, CAPG, CAPFT, CQ, CSDS, CDISC, CDUS, CSEF, CSSP, CSSPA, CSDT, CSSW, CSTF, CSIV, CFOR, CSFOR)),
        ],
        faqs=[
            ("What is the Citadel internship acceptance rate?", "0.36% in 2026 for Citadel and Citadel Securities combined, from more than 115,900 applications, according to Fortune. Citadel does not publish a rate for the hedge fund alone."),
            ("Are Citadel and Citadel Securities the same company?", "No. Citadel is a hedge fund and Citadel Securities is a market maker. They hire separately, though they run some student events together."),
            ("How much do Citadel interns make?", "At Citadel, the 2028 Associate Program lists $2,500 to $3,000 a week and quant roles list $4,500 to $5,800. At Citadel Securities, software interns are listed at $4,500 to $5,800 a week."),
            ("Can freshmen or sophomores apply to Citadel?", "Yes, to events. Discover takes first- and second-years and closes March 5, 2027. Spark is for second-years at Citadel Securities and closes February 9, 2027. Full internships are mostly for the summer before senior year."),
        ],
        related=["hedge-fund-internship", "jane-street-internship", "quant-internship", "hedge-fund-interview-questions-stock-pitch", "why-hedge-funds-answer", "long-short-equity-explained", "mental-math-finance-interviews", "sophomore-finance-internships"],
        cta=("Track Citadel, Point72 and every other deadline in one list, free.", "Open the tracker", "#recruit"),
    ),
    # ------------------------------------------------------------------ Jane Street
    dict(
        slug="jane-street-internship", parent="quant-internship",
        h1="Jane Street internship: what it tests and how to prepare",
        title="Jane Street Internship: Pay, Interview, Dates | M&A Prep",
        desc="Jane Street internship guide: $300,000 annualized pay explained, no deadline, no GPA rule, worked probability problems and programs for ages 17 to 21.",
        short="A Jane Street internship runs 10 to 12 weeks between May and September. New York quant trading and research interns are posted at a $300,000 base salary, a yearly rate that works out to about $5,770 a week. There is usually no deadline, no GPA rule and no finance test. Interviews are about probability and reasoning.",
        lede=["Jane Street is a trading firm that hires people who like puzzles. A Jane Street internship asks for very little paperwork, then asks hard questions in the room.",
              "It also gives away the study guide. The firm publishes a free 13-page PDF on probability and markets that covers what its trading interviews use. Read it first. Below is the short version, plus two problems we wrote ourselves."],
        sections=[
            ("What Jane Street does not ask for",
             tbl(["Usual requirement", "Jane Street's position"], [
                 ["Deadline", "Usually none. Applications are read on a rolling basis"],
                 ["GPA or degree", "No requirement"],
                 ["Finance knowledge", "Not tested in trading interviews"],
                 ["Coding", "A plus for traders, not required. Researchers must be strong in Python"],
                 ["Cover letter", "Not needed"],
                 ["Separate application per job", "One application is considered for all open roles worldwide"]])
             + p("Fewer rules does not mean easier. It means the interview does all the sorting.")),
            ("What $300,000 means for a summer",
             tbl(["New York internship, May to August", "Posted base", "About, per week", "About, for 10 to 12 weeks"], [
                 ["Quantitative Trader", "$300,000", "$5,770", "$57,700 to $69,200"],
                 ["Quantitative Researcher", "$300,000", "$5,770", "$57,700 to $69,200"],
                 ["Fundamental Research Analyst", "$250,000", "$4,810", "$48,100 to $57,700"]])
             + p("Before tax. The posted number is a yearly rate, so nobody earns $300,000 in a summer. The fundamental research role suits business and economics majors best. It asks for people who can start full time in August 2028, which means current juniors.")),
            ("What the interview is checking",
             p("The firm's guide spends a page on myths. In our words:")
             + ul("Fast mental math is helpful, not decisive. Knowing whether an answer is the right size matters more.",
                  "A simple argument beats a fancy theorem.",
                  "A wrong answer is not the end. How you take a hint is part of the test.",
                  "A right answer with no explanation is not enough.")
             + p(f"Study the topics in this order: counting outcomes, expected value, conditional probability, confidence ranges, then making a market. Warm up with {a('mental-math-finance-interviews', 'mental math drills')} and {a('brain-teasers-finance-interviews', 'brain teasers')}.")),
            ("Practice problem 1: price a game",
             problem("The ten-sided ticket",
                     "We made this one up. A ticket lets you roll a fair ten-sided die, numbered 1 to 10, and collect that many dollars. After the first roll you may pay $1 to roll again, but then you must keep the second roll. What is the ticket worth?",
                     [["Average of one roll", "(1 + 10) / 2", "$5.50"],
                      ["Value of rolling again", "$5.50 - $1", "$4.50"],
                      ["When to roll again", "First roll below $4.50", "Roll again on 1 to 4, keep 5 to 10"],
                      ["Average when you keep", "(5 + 10) / 2", "$7.50, happens 60% of the time"],
                      ["Average when you roll again", "From step 2", "$4.50, happens 40% of the time"],
                      ["Ticket value", "0.6 x $7.50 + 0.4 x $4.50", "<b>$6.30</b>"]],
                     "The habit to copy: work out the last decision first, then step back. A choice is worth money. Without the second roll the ticket is worth $5.50, so the right to try again adds $0.80 even after its cost.")),
            ("Practice problem 2: now someone trades with you",
             problem("Your friend saw the die",
                     "Same ticket, worth $6.30. You offer to buy it at $6.00 or sell it at $6.60. A friend secretly sees the first roll before deciding whether to trade. What happens to you?",
                     [["Ticket value once the roll is known", "The larger of the roll or $4.50", "$4.50 for 1 to 4, else the roll"],
                      ["Friend buys at $6.60", "Only if the roll is 7, 8, 9 or 10", "Worth $8.50 on average. You lose $1.90"],
                      ["Friend sells at $6.00", "Only if the roll is 1 to 5", "Worth $4.60 on average. You lose $1.40"],
                      ["No trade", "Roll of 6", "$0"],
                      ["Your average result", "0.4 x -$1.90 + 0.5 x -$1.40", "<b>-$1.46 per game</b>"]],
                     "Your price was fair and you still lose every time you trade. That is adverse selection: people who know more choose when to deal with you. In an interview, say it out loud: \"If you want to buy from me, that makes me think it is worth more. I would raise my price, widen the gap, or trade smaller.\"")
             + p("Then change one number and solve it again: a $2 reroll, or a six-sided die. If you can do that without notes, you have the idea.")),
            ("Programs by age, starting at 17",
             tbl(["You are", "Program", "What to know"], [
                 ["17, finishing high school in 2027", "AMP, New York, June 28 to July 30, 2027", "Five weeks of math, coding and game theory. Free, with housing, meals and travel paid, plus a $5,000 scholarship at the end. Apply by March 11, 2027, at 11:59 pm Eastern. You need US work authorization and a four-year college plan. It is a program, not an internship"],
                 ["18, first-year", "FTTP, New York, March 21 to 25, 2027", "For STEM-minded first-years. Travel, meals and housing are paid. The form shows no closing date. Our tracker has January 31, so apply well before that"],
                 ["18, first-year", "FOCUS", "For first-years who faced barriers to advanced STEM classes. No dates listed"],
                 ["18 or 19", "Bridge", "One day for first- and second-years. The New York track covers strategy and product"],
                 ["19 to 21", "Internships", "Mostly undergraduates and graduate students. Final-year students and recent graduates can apply too"]])),
            ("Juniors and seniors: apply now or wait?",
             card("Apply now if", ["You can solve both problems above and explain them to a friend.", "You are a junior aiming at summer 2027. Seats fill as people pass, and there is no later deadline to save you.", "You are a senior. Final-year students are welcome, and the firm also runs off-cycle internships."], tag="Now")
             + card("Take four weeks first if", ["Conditional probability still feels like a trick.", "You have never practiced out loud with someone interrupting you.", "Remember the cost of rushing: the firm suggests students wait at least a year before applying again."], tag="Prepare")
             + p(f"Sophomores: use this year to practice, and look at Bridge. More on the field in {a('quant-internship', 'quant internships')}.")),
            ("Jane Street and other quant openings", openings(firm=r"jane street|two sigma|cubist|d\.e\. shaw|citadel", limit=8)),
            ("Sources", sources(JSH, JSI, JSQT, JSQR, JSFR, JSPDF, JSAMP, JSFT, JSFTP, JSPRG)),
        ],
        faqs=[
            ("What is the Jane Street internship acceptance rate?", "Jane Street does not publish one, and the numbers we found online had no source and did not agree. The firm does say its 2025 interns came from more than 103 colleges and 24 countries."),
            ("How much does a Jane Street intern make?", "New York quant trading and research internships post a $300,000 base salary. That is annualized: about $5,770 a week, or $57,700 to $69,200 for 10 to 12 weeks before tax."),
            ("When is the Jane Street internship deadline?", "There usually is not one. Applications are reviewed on a rolling basis and the firm recommends applying as soon as you can."),
            ("Does Jane Street hire interns without finance or coding?", "For trading, yes. No finance background is needed and programming is a plus. Research internships expect strong Python."),
            ("Can high school students intern at Jane Street?", "Not as interns. AMP is a free five-week summer program for people finishing high school that year. The 2027 session runs June 28 to July 30."),
        ],
        related=["quant-internship", "citadel-internship", "brain-teasers-finance-interviews", "mental-math-finance-interviews", "sales-and-trading-interview-questions", "sales-and-trading-internship", "high-school-finance-internships", "finance-internships-for-freshmen"],
        cta=("Probability gets easier with reps. Do five questions a day, free.", "Start drilling", "#train"),
    ),
    # ------------------------------------------------------------------ Fidelity
    dict(
        slug="fidelity-internship", parent="asset-management-internship",
        h1="Fidelity internship: three ways in, on three calendars",
        title="Fidelity Internship: Dates, Pay, Requirements | M&A Prep",
        desc="Fidelity's corporate internship is closed for summer 2027, but summer 2028 research roles open in winter 2027. Dates, pay, requirements and who can apply.",
        short="Fidelity's main 10-week internship takes applications from mid-September to mid-October, and summer 2027 is closed. Two branch internships, in Boston and Winter Park, Florida, were still open for juniors on January 2, 2027. Investing roles run on a different calendar: Boston equity research and Chicago direct lending for summer 2028 take applications in winter 2027. The summer 2027 equity research posting in Boston listed $30 to $42 an hour.",
        lede=["Search for a Fidelity internship and you find a page that says closed. That is one program out of three. The investing internships open later, when many students think Fidelity is done.",
              "Fidelity also has programs for high school students, for first-years and for athletes who cannot give up a whole summer."],
        sections=[
            ("Three doors, three calendars",
             tbl(["", "Corporate program", "Asset management", "Branch internship"], [
                 ["Work", "Eight areas: actuary, audit and risk, client relations, corporate services, finance, HR, operations, technology", "Stock, bond and private credit research", "Helping clients in a local office"],
                 ["Apply", "Mid-September to mid-October", "By role, winter or spring of the year before", "Branch by branch. The open ones were posted October 12, 2026"],
                 ["Who", "Any major. Apply in the fall of sophomore or junior year", "Undergraduates, by role", "Undergraduates interested in earning a Series 7 license"],
                 ["Where", "Includes Boston, Durham, Westlake and Merrimack", "Boston, Merrimack, Chicago", "More than 200 branches in 38 states and D.C."],
                 ["Right now", "<b>Summer 2027 closed</b>", "<b>Summer 2028 opening next</b>", f"<b>{ext(FDIB, 'Boston')} and {ext(FDIW, 'Winter Park, Florida')} open</b> on January 2"]])
             + p("One corporate application covers all eight areas, so there is no reason to agonize over which to pick.")),
            ("Investing internships for summer 2028",
             tbl(["Internship", "City", "Apply", "Fidelity says it is for"], [
                 ["Equity Research Associate", "Boston", "Winter 2027", "Sophomores who want a summer after junior year"],
                 ["Direct Lending Associate", "Chicago", "Winter 2027", "Juniors"],
                 ["Strategic Advisers Research Associate", "Boston", "Spring 2027", "Sophomores"],
                 ["Fixed Income Research Associate", "Merrimack, NH", "Spring 2027", "Juniors"]])
             + p("No exact opening days are given. We read winter 2027 as January to March. A search for 2028 on Fidelity's job site came up empty on January 2, 2027. Check it every week, since no closing dates are given either.",
                 "The page is also loose with class years. Two roles say juniors but start in summer 2028, after today's juniors graduate. Most likely it means students who will be juniors by then. If you are unsure, ask the recruiter in one line.",
                 "Fidelity International is a separate company with its own applications, and its name appears in many of the same searches.")),
            ("What it pays and what it asks",
             p("The summer 2027 equity research posting in Boston, as copied on Handshake, listed $30 to $42 an hour. At 40 hours for 10 weeks, that is $12,000 to $16,800 before tax. It preferred a GPA of 3.2 or higher, wanted the Class of 2028 and did not offer visas. Fidelity's student pages do not list pay for the corporate program.",
                 "That is less than BlackRock pays investments interns in New York. In return you get real work. The posting has each intern cover three stocks from different sub-sectors, build the models and pitch to portfolio managers.")),
            ("Do the intern's job this weekend",
             p("Pick three companies in one sector that make money in different ways. For each, write half a page and a table like this. The company here is made up. It earns $3.00 a share and trades at $48, or 16 times earnings.")
             + tbl(["Case", "Earnings next year", "Multiple", "Value", "Versus $48", "Your odds"], [
                 ["Good", "$3.60", "18x", "$64.80", "+35%", "30%"],
                 ["Middle", "$3.30", "16x", "$52.80", "+10%", "45%"],
                 ["Bad", "$2.70", "13x", "$35.10", "-27%", "25%"],
                 ["<b>Weighted</b>", "", "", "<b>$51.98</b>", "<b>+8%</b>", "100%"]])
             + p("Now make the call. An 8% expected gain with a one in four chance of losing 27% is not exciting. The right answer is \"hold, and here is the price where I would buy.\" Saying no with numbers is more impressive than a third straight buy.",
                 f"Bring all three to the interview. Use {a('how-to-pitch-a-stock-interview', 'this pitch format')} and check yourself against {a('valuation-multiples', 'how multiples work')}.")),
            ("After you apply to the corporate program",
             ol("Fidelity reviews your resume.", "Selected students get a phone call with a recruiter.", "If there is a match, you interview.", "Offers go out on a rolling basis. Fidelity aims to finish intern hiring by January.")
             + p("That last line tells juniors where things stand: if you applied in the fall and have heard nothing by mid January, assume no and move.")),
            ("Under 20? Read this part",
             card("High school, 17", ["Boundless Summits are career days for female high school students. Listed for 2027: Westlake, Texas on March 16 and Durham, North Carolina on June 15. Registration opens in spring 2027.", "There is a five-week high school internship in Boston and Merrimack. It is aimed at older students from partner community groups and the Boundless network. The 2026 round is closed, so ask your school counselor whether a local group is a partner."], tag="Age 17")
             + card("First-year, 18", ["FidHacks is a hackathon for full-time first-year college students, built to support women in technology. People accepted for the last round could be fast-tracked for a summer 2027 technology internship.", "The 10-week program starts taking applications in the fall of sophomore year. For you that is September 2027."], tag="Age 18")
             + card("Athletes, any year", ["A six-week corporate internship exists for students whose practice schedule rules out 10 weeks. Timing varies, so join the talent community to hear about it."], tag="Six weeks")),
            ("Sophomores, juniors and seniors",
             ul("<b>Sophomore, 19:</b> equity research this winter, Strategic Advisers in spring, the corporate program in September. That is three separate chances in one year.",
                "<b>Junior, 20:</b> the corporate door is shut, but the branch door is not. The Boston and Winter Park internships ask for students in their junior year and run June 7 to August 13, 2027. Boston lists $20 to $32 an hour. In parallel, apply to other asset managers below. A summer spent covering stocks at a small fund beats waiting for a famous name.",
                f"<b>Senior, 21:</b> jobs for 2027 graduates were up on January 2. {ext(FDCF, 'Corporate Finance')} lists $55,000 to $105,000 a year and {ext(FDFY, 'FidYOU')}, an analyst program, lists $44,000 to $87,000. An {ext(FDIS, 'investment sales program')} trains you for the Series 7 and 63 licenses over 12 to 18 months. None is research, but you are in the building. Weigh them against {a('finance-rotational-programs', 'rotational programs')} and {a('equity-research-internship', 'research')} jobs at banks.")),
            ("Other asset managers to watch", openings(firm=r"t\. rowe|pimco|blackrock|bny|dodge|harris assoc|lazard|wellington", text="t. rowe|pimco|blackrock|investment management|asset management|dodge|harris|wellington", limit=9)),
            ("Sources", sources(FDI, FDAM, FDIB, FDIW, FDCF, FDFY, FDIS, FDHS, FDCD, FDFI)),
        ],
        faqs=[
            ("Is the Fidelity internship open for summer 2027?", "The corporate program is closed. It takes applications from mid-September to mid-October. Branch internships are posted separately by city on Fidelity's job site."),
            ("When can I apply for a Fidelity summer 2028 internship?", "Boston equity research and Chicago direct lending: winter 2027. Fixed income and Strategic Advisers: spring 2027. The corporate program: mid-September to mid-October 2027, if it keeps its usual window."),
            ("How much do Fidelity interns get paid?", "The summer 2027 Boston equity research posting, as copied on Handshake, listed $30 to $42 an hour. Fidelity's student pages do not list pay for other programs."),
            ("What is the Fidelity internship acceptance rate?", "Fidelity does not publish one, and we found no reliable outlet reporting it."),
            ("Do you need a finance major?", "No. Fidelity says the 10-week program is open to students from all areas of study. The research roles want an interest in investing you can show."),
        ],
        related=["asset-management-internship", "blackrock-internship", "equity-research-internship", "wealth-management-internship", "how-to-pitch-a-stock-interview", "equity-research-interview-questions", "finance-internships-for-freshmen", "high-school-finance-internships"],
        cta=("Get an email when Fidelity-style research roles open, free.", "See open roles", "#recruit"),
    ),
]

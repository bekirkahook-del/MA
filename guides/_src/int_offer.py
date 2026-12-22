#!/usr/bin/env python3
"""Offer, full-time and interview guides for juniors and seniors (Dec 22, 2026): return offers, no return
offer, full-time banking recruiting, jobs without an internship, rotational programs, internships after
graduation, exploding offers, interview questions, resume. Every number is from a page listed under Sources.
Sample answers, emails and worked problems are made up and labeled that way. Built by career_build.py.
"""
from careerkit import a, card, mail, ol, p, problem, qa, script_block, sources, tbl, ul
from careerkit import openings as _openings


def openings(*args, **kw):
    """Tracker rows with date ranges written as "to" (the tracker data uses en dashes)."""
    return _openings(*args, **kw).replace("\u2013", " to ")


# ---------------------------------------------------------------- sources
NACE26 = ("NACE, 2026 Internship and Co-op Report", "https://www.naceweb.org/research/reports/2026/2026-nace-internship-and-co-op-report-and-dashboard")
NACEUP = ("NACE, Intern conversion rate hits highest mark in five years (April 2026)", "https://naceweb.org/talent-acquisition/internships/intern-conversion-rate-hits-highest-mark-in-five-years")
NACEIN = ("NACE, What is an internship", "https://www.naceweb.org/internships")
NACEDL = ("NACE, Advisory opinion: setting reasonable deadlines for job offers", "https://www.naceweb.org/career-development/organizational-structure/advisory-opinion-setting-reasonable-deadlines-for-job-offers")
BINO = ("Business Insider via AOL, What to do if you don't get a return offer (August 2025)", "https://www.aol.com/wall-street-internship-season-ending-090001430.html")
RICE = ("Rice Business, Mid-summer check-in advice (July 2026)", "https://cdo.business.rice.edu/blog/2026/07/09/maximizing-your-internship-mid-summer-check-in-and-second-year-recruiting-prep/")
PJTS = ("PJT Partners, Students page", "https://www.pjtpartners.com/careers/students")
BXBI = ("Business Insider, Blackstone's 2025 analyst class (November 2025)", "https://www.businessinsider.com/blackstone-analyst-class-entry-level-recruiting-2025-11")

CITIH = ("Citi, 2027 Investment Banking Full Time Analyst, Houston", "https://citi.wd5.myworkdayjobs.com/en-US/2/job/Houston-Texas-United-States/Banking---Investment-Banking--Full-Time-Analyst--Houston---US-2027_26978694")
CITIC = ("Citi, 2027 U.S. Consumer Cards Full-Time Analyst, Wilmington", "https://citi.wd5.myworkdayjobs.com/en-US/2/job/Wilmington-Delaware-United-States/US-Consumer-Cards---Full-Time-Analyst--Wilmington--DE---USA--2027_261005759")
CITICH = ("Citi, 2027 Full Time Analyst, Chicago (closed)", "https://jobs.citi.com/job/chicago/banking-investment-banking-full-time-analyst-chicago-usa-2027/287/97845637328")
HLLA = ("Houlihan Lokey, 2027 Financial Analyst, Portfolio Valuation, Los Angeles", "https://hl.wd1.myworkdayjobs.com/en-US/Campus/job/Los-Angeles-CA-USA/XMLNAME-2027-Financial-Analyst--Class-of-2027---Portfolio-Valuation-and-Fund-Advisory-Services---Los-Angeles_R3715")
HLAT = ("Houlihan Lokey, same role, Atlanta", "https://hl.wd1.myworkdayjobs.com/en-US/Campus/job/Atlanta-GA-USA/XMLNAME-2027-Financial-Analyst--Class-of-2027---Portfolio-Valuation-and-Fund-Advisory-Services---Atlanta_R3780")
HLNY = ("Houlihan Lokey, 2027 Financial Analyst, Complex Securities, New York and Los Angeles", "https://hl.wd1.myworkdayjobs.com/en-US/Campus/job/New-York-NY-USA/XMLNAME-2027-Financial-Analyst--Corporate-Valuation-Advisory-Services--Complex-Securities---Multiple-Locations_R3792")
PJTNY = ("PJT Camberview, 2027 Full Time Analyst, New York", "https://pjtpartners.wd1.myworkdayjobs.com/en-US/Students/job/New-York/XMLNAME-2027-Full-Time-Analyst---PJT-Camberview--Strategic-Investor-Relations-_R0003476")
PJTSF = ("PJT Camberview, 2027 Full Time Analyst, San Francisco", "https://pjtpartners.wd1.myworkdayjobs.com/en-US/Students/job/San-Francisco/XMLNAME-2027-Full-Time-Analyst---PJT-Camberview--Governance---San-Francisco-_R0003478")
FTP = ("FT Partners, 2027 July Strategic Insights Full Time Analyst", "https://job-boards.greenhouse.io/financialtechnologypartners/jobs/8687854002")
HUNTCB = ("Huntington, July 2027 Corporate Banking Analyst", "https://huntington.wd12.myworkdayjobs.com/en-US/HNBcareers/job/Cincinnati-OH/July-2027-Corporate-Banking-Analyst_R0074820")
JPMFT = ("Simplify copy, JPMorgan 2027 Global Investment Banking Full Time Analyst Program (inactive)", "https://simplify.jobs/p/5900a8b1-87ee-4793-ad65-eface998e46c/2027-Global-Investment-Banking-Full-Time-Analyst-Program")
BOFAFT = ("AnitaB.org job board copy, Bank of America Global Investment Banking Analyst Program (closed)", "https://jobs.anitab.org/companies/bank-of-america/jobs/91872443-global-investment-banking-analyst-program")
MSFT = ("AnitaB.org job board copy, Morgan Stanley 2027 Full-Time Analyst, Shareholder Activism (closed)", "https://jobs.anitab.org/companies/morgan-stanley/jobs/89239051-2027-investment-banking-full-time-analyst-program-shareholder-activism-corporate-defense-new-york")
WFFT = ("Built In Chicago copy, Wells Fargo 2027 Investment Banking Analyst Program (removed August 9, 2026)", "https://www.builtinchicago.org/job/2027-cib-investment-banking-analyst-program-early-careers/9967902")

MSVEA = ("Morgan Stanley, 2027 Virtual Engagement Associate Program", "https://ms.wd5.myworkdayjobs.com/en-US/External/job/Dallas-TX-1445/XMLNAME-2027-Wealth-Management-Virtual-Engagement-Associate--VEA--Program---Dallas--TX_JR042825")
MSFSR = ("Morgan Stanley, 2027 Financial Services Representative, Gilbert", "https://ms.wd5.myworkdayjobs.com/en-US/External/job/Gilbert-AZ-400-Call-Ctr/XMLNAME-2027-Financial-Services-Representative---Gilbert--AZ_JR043189")
FIDYOU = ("Fidelity, 2027 Undergraduate Full-Time, FidYOU Program", "https://fmr.wd1.myworkdayjobs.com/en-US/targeted/job/Westlake-TX/XMLNAME-2027-Undergraduate-Full-Time--Analyst-----FidYOU-Program_2135271")
FIDCF = ("Fidelity, 2027 Undergraduate Full-Time, Corporate Finance", "https://fmr.wd1.myworkdayjobs.com/en-US/targeted/job/Westlake-TX/XMLNAME-2027-Undergraduate-Full-Time---Corporate-Finance_2133637")
FIDIS = ("Fidelity, 2027 Investment Sales Development Program", "https://fmr.wd1.myworkdayjobs.com/en-US/targeted/job/Smithfield-RI/XMLNAME-2027-Undergraduate---Investment-Sales-Development-Program_2133499")
FIDCS = ("Fidelity, Entry Level Customer Service, Albuquerque", "https://fmr.wd1.myworkdayjobs.com/en-US/targeted/job/Albuquerque-NM/Entry-Level-Customer-Service---Albuquerque_2131724")
FEDR = ("Federal Reserve Bank of Richmond, Research Associate 2027", "https://rb.wd5.myworkdayjobs.com/en-US/FRS/job/Richmond-VA/Research-Associate-2027_R-0000033485")
KPMG = ("KPMG US, Early career", "https://www.kpmguscareers.com/early-career/")
EYT = ("EY, Early career application timelines", "https://www.ey.com/en_us/careers/early-careers-application-timelines-and-guidance")
SIE = ("FINRA, Securities Industry Essentials exam", "https://www.finra.org/registration-exams-ce/qualification-exams/securities-industry-essentials-exam")

KEYR = ("KeyBank, 2027 Commercial Bank Rotational Analyst Program", "https://keybank.wd5.myworkdayjobs.com/en-US/External_Career_Site/job/Cleveland-OH/XMLNAME-2027-Commercial-Bank-Rotational-Analyst-Program---Product--Risk---Operations-Track_R-41401")
KEYF = ("KeyBank, Finance Rotational Analyst Program", "https://www.key.com/about/careers/students-and-graduates/analysts/finance-analyst.jsp")
HUNTR = ("Huntington, 2027 Finance Rotation Analyst", "https://huntington.wd12.myworkdayjobs.com/en-US/HNBcareers/job/Columbus-OH/Finance-Rotation-Analyst_R0074952")
ZOE = ("Zoetis, Finance Analyst Rotational Program 2027", "https://zoetis.wd5.myworkdayjobs.com/en-US/zoetis/job/Parsippany/Finance-Analyst--Rotational-Program---Full-Time-2027_JR00021984-1")
JCI = ("Johnson Controls, Accounting and Finance Rotational I", "https://jci.wd5.myworkdayjobs.com/en-US/JCI/job/Milwaukee-Wisconsin-United-States-of-America/Accounting---Finance-Rotational-I_WD30278087")
AMZ = ("Amazon, Finance Rotational Program, Accounting", "https://www.amazon.jobs/en/jobs/10507283/amazon-finance-rotational-program-afrp-accounting-early-career-2026")
BLUE = ("Blue Origin, New Graduate Business Rotation Program 2027", "https://blueorigin.wd5.myworkdayjobs.com/en-US/BlueOrigin/job/Greater-Seattle-Area/New-Graduate---Business-Rotation-Program----Spring---Summer---Fall-2027-Start-Date-_R72538")
GEA = ("GE Aerospace, Financial Management Program", "https://careers.geaerospace.com/global/en/fmp")
GEAB = ("Built In copy, GE Aerospace Financial Management Program, 2027 start", "https://builtin.com/job/financial-management-program-fmp-us-2027-start/9732010")
GEV = ("GE Vernova, Financial Management Program", "https://careers.gevernova.com/financial-management-program")
LMT = ("Lockheed Martin, Leadership development programs", "https://www.lockheedmartin.com/en-us/careers/why-lm/leadership-development.html")
RTX = ("RTX, Leadership development programs", "https://careers.rtx.com/global/en/leadership-development-programs")
JNJ = ("Johnson & Johnson, Finance Leadership Development Program", "https://www.careers.jnj.com/en/early-career-programs/leadership-development-programs/finance-leadership-development-program/")
CAT = ("Caterpillar, Professional development programs", "https://careers.caterpillar.com/en/students-graduates/professional-development-programs/")
IBX = ("Independence Blue Cross, Finance Rotation Program", "https://www.ibx.com/careers/early-career-talent-programs/finance-rotation-program")
ROCHE = ("Roche, US Diagnostics Finance Rotation Development Program", "https://careers.roche.com/global/en/roche-us-finance-dia-rotation-program-usfrdp")
ABBV = ("AbbVie, 2027 Accounting and Finance Development Program (expired)", "https://careers.abbvie.com/en/job/2027-accounting-and-finance-development-program-in-north-chicago-il-jid-32419")
BSX = ("Boston Scientific, 2027 Finance Leadership Development Program (no longer posted)", "https://jobs.bostonscientific.com/job/Marlborough-Finance-Leadership-Development-Program-%28FLDP%29-2027-MA-01230/1416902700/")

CAPRI = ("Capri Holdings, 2027 Summer Corporate Internship, Finance", "https://capri.wd1.myworkdayjobs.com/en-US/Michael_Kors/job/NY-Metro-Area/XMLNAME-2027-Capri-Holdings-Summer-Corporate-Internship-Program---Finance_R_787646")
JSQT = ("Jane Street, Quantitative Trader Internship", "https://www.janestreet.com/join-jane-street/position/8617344002/")
HLLON = ("Houlihan Lokey, Off-Cycle Intern, London", "https://hl.wd1.myworkdayjobs.com/en-US/Campus/job/London-UK/Off-Cycle-Intern--Financial-and-Valuation-Advisory---London_R3577")
HLPAR = ("Houlihan Lokey, 6-Month Off-Cycle M&A Internship, Paris", "https://hl.wd1.myworkdayjobs.com/en-US/Campus/job/Paris-France/XMLNAME-6-Month-Off-Cycle-Internship---Corporate-Finance--M-A-_R3827")
OPM = ("US Office of Personnel Management, Pathways for students and recent graduates", "https://www.opm.gov/policy-data-oversight/hiring-information/students-recent-graduates/")
TMO = ("T-Mobile, Summer 2027 Finance Internship", "https://tmobile.wd1.myworkdayjobs.com/en-US/External/job/Bellevue-Washington/Summer-2027-Finance-Internship_REQ385055")
REGN = ("Regeneron, 2027 Summer Intern, Finance", "https://regeneron.wd1.myworkdayjobs.com/en-US/US_Only_University_Relations_Career/job/XMLNAME-2027-Summer-Intern-Finance--Accounting--Tax---Treasury_R52575")
P72 = ("Point72 Academy, 2027 summer internship", "https://careers.point72.com/CSJobDetail?jobCode=CPA-0014081&jobName=2027-point72-academy-investment-analyst-summer-internship-program-us&locale=English&location=New+York+%7C+San+Francisco+%7C+Chicago+%7C+West+Palm+Beach+%2F+Miami&retURL=%2FCSCareerSearch")
ARES = ("Ares, Early careers", "https://www.ares.com/us/careers/early-careers")
BKJOB = ("BlackRock, 2027 Summer Internship Program, Americas", "https://blackrock.tal.net/candidate/so/pm/1/pl/1/opp/11986-2027-Summer-Internship-Program-AMERS/")
BLUEC = ("Blue Origin, 2026 Intern Conversion, Financial Analyst I", "https://blueorigin.wd5.myworkdayjobs.com/en-US/BlueOrigin/job/Greater-Seattle-Area/XMLNAME-2026-Intern-Conversion---Financial-Analyst-I_R72228")
GREEN = ("Greenberg Advisors, Investment banking internship (PDF)", "https://greenberg-advisors.com/wp-content/uploads/2026/10/GA-Investment-Banking-Internship_10-19-26.pdf")
OLSEN = ("Internships.com, Olsen Palmer student analyst", "https://www.internships.com/posting/investment-banking-student-analyst-spring-semester-internship-olsen-palmer-llc-1105693735")
DOL = ("US Department of Labor, Fact Sheet 71", "https://www.dol.gov/agencies/whd/fact-sheets/71-flsa-internships")

DUKE = ("Duke, Recruiting guidelines for employers, 2026-27", "https://careerhub.students.duke.edu/resources/recruiting-guidelines-employers/")
GTOWN = ("Georgetown, On-campus interview policies", "https://careercenter.georgetown.edu/for-employers/on-campus-interview-policies/")
CMU = ("Carnegie Mellon, Hiring and offer policy", "https://www.cmu.edu/career/employers/hiring-and-offer-policy.html")
UDEL = ("University of Delaware, Applicant conduct policy", "https://www.udel.edu/students/career-center/applicant-conduct-policy/")
UNC = ("UNC Chapel Hill, Career services policy", "https://policies.unc.edu/TDClient/2833/Portal/KB/ArticleDet?ID=135374")
LEEDS = ("CU Boulder Leeds School of Business, Renege policy", "https://www.colorado.edu/business/node/15613")
RBS = ("Rutgers Business School, Recruiting policy", "https://myrbs.business.rutgers.edu/node/4254")
WASHU = ("WashU, Recruiting expectations and guidelines", "https://careers.washu.edu/recruiting-expectations-and-guidelines/")

GSP = ("Goldman Sachs, Prepare", "https://www.goldmansachs.com/careers/students/prepare")
JPMLA = ("USA.jobs copy, JPMorgan 2028 Investment Banking Summer Analyst, Los Angeles", "https://www.usa.jobs/jobs/846529038-2028-global-investment-banking-summer-analyst-program-los-angeles")
BXS = ("Blackstone, Students", "https://www.blackstone.com/careers/students/")
KKRF = ("KKR, 2028 Summer Analyst Program FAQ (PDF)", "https://www.kkr.com/content/dam/kkr/careers/student-careers/resources/kkr-2028-summer-analyst-program-faq.pdf")
BKFAQ = ("BlackRock, FAQs for students in the Americas", "https://careers.blackrock.com/candidate-faqs-americas")
FIDIN = ("Fidelity, Internships", "https://jobs.fidelity.com/en/students/internships/")
PWCR = ("PwC, Entry level recruiting process", "https://www.pwc.com/us/en/careers/entry-level/recruiting.html")
DELR = ("Deloitte, Recruiting tips", "https://www.deloitte.com/us/en/careers/join-deloitte/recruiting-tips.html")
BAIND = ("Bain, Digital assessment", "https://www.bain.com/careers/hiring-process/digital-assessment/")

FORB = ("Forage, 5 ways to use Forage (resume advice)", "https://theforage.com/blog/?p=267")
ARIZ = ("University of Arizona, How to add a Forage job simulation to your resume", "https://career.arizona.edu/blog/2025/04/28/how-to-add-a-forage-job-simulation-to-your-resume-linkedin/")
MIAMI = ("Miami University, Resumes", "https://miamioh.edu/emss/offices/career-center/prepare/resumes/index.html")
MS27 = ("AnitaB.org job board copy, Morgan Stanley 2027 Investment Banking Summer Analyst", "https://jobs.anitab.org/companies/morgan-stanley/jobs/64372993-2027-investment-banking-summer-analyst-program-united-states")
CITI28 = ("Citi, 2028 Investment Banking Summer Analyst, New York", "https://jobs.citi.com/job/new-york/banking-investment-banking-summer-analyst-new-york-us-2028/287/104042601824")
KEYC = ("KeyBank, 2027 Commercial Bank Internship, Denver", "https://keybank.wd5.myworkdayjobs.com/External_Career_Site/job/Denver-CO/XMLNAME-2027-Summer-Commercial-Bank-Internship---Denver--Credit-_R-41397")
WTFC = ("Wintrust, 2027 Summer Internship, Wealth Management", "https://wintrust.wd1.myworkdayjobs.com/en-US/Search/job/Wintrust-2027-Summer-Internship--Wealth-Management_261937")
BXPW = ("Blackstone, 2027 Private Wealth Summer Analyst", "https://blackstone.wd1.myworkdayjobs.com/en-US/BX_External_Site/job/XMLNAME-2027-Blackstone-Private-Wealth-Summer-Analyst_46747")
EVRF = ("Evercore, FAQs", "https://www.evercore.com/careers/faqs/")
JPMFOR = ("JPMorganChase, Investment Banking Summer Analyst", "https://www.jpmorganchase.com/careers/explore-opportunities/programs/investment-banking-summer-analyst")
BOFSIM = ("Forage, Bank of America investment banking simulation", "https://www.theforage.com/simulations/bank-of-america/investment-banking-bwp7")

CLOSED_NOTE = "Checked December 22, 2026. Postings close without notice, so open the link before you plan around a date."

GUIDES = [

    # ------------------------------------------------------------ 1. return offer
    dict(
        slug="how-to-get-a-return-offer", parent="finance-internships",
        h1="How to get a return offer from a finance internship",
        title="How to Get a Return Offer: Week by Week Plan | M&A Prep",
        desc="How to get a return offer from a finance internship: a week by week plan, what reviewers look for, the mistakes that cost offers, and what to say at the end.",
        short="To get a return offer, be reliable before you are impressive: clean work, on time, with questions asked early. Ask for feedback by week three, fix what you hear, and tell your group plainly that you want to come back. Across US employers, 71.8% of interns got an offer in NACE's 2026 report.",
        lede=["Most interns think a return offer goes to the smartest person in the room. It usually goes to the person nobody has to check twice. This is how to get a return offer from a finance internship, week by week, including the talk most interns are too nervous to have."],
        sections=[
            ("The odds, in numbers", tbl(["Measure (2024-25 interns, all US industries)", "Rate"], [
                ["Interns who were offered a job", "71.8%"],
                ["Offers that were accepted", "88.3%, up from 82.8% the year before"],
                ["Interns who became full-time hires", "63.1%, the highest in five years"],
                ["Interns hired who were still there a year later", "76.1%"]])
             + p("These cover 284 employers of every kind, not just banks. Most finance firms do not publish their own rate, so treat any exact \"return rate at Bank X\" you see online as a rumor.",
                 "One firm does explain its thinking. PJT Partners says it sizes its summer class to its expected full-time headcount, so every intern is eligible for an offer based on performance. Ask your recruiter if your firm works the same way. The answer tells you whether you are competing with the bar or with the person next to you.")),
            ("What reviewers actually write down", p("Your reviewers answer one question: would I want this person on my next deal, close or project? Everything below feeds that.")
             + tbl(["They look for", "What it looks like", "What kills it"], [
                 ["Accuracy", "Numbers tie, footnotes match, names are spelled right", "The same error twice"],
                 ["Honest capacity", "\"I can have it by 4, or by noon if I drop the comps. Which one?\"", "Saying yes to everything, then being late"],
                 ["Learning speed", "A fix on Tuesday shows up in Wednesday's draft", "Asking a question you were already answered"],
                 ["Judgment", "You flag the odd number before you send the page", "Sending it and hoping"],
                 ["Being easy to sit next to", "Polite to assistants, calm at 11pm, off your phone", "Gossip, sulking, or too much at the firm party"]])
             + p("A university recruiting director told Business Insider in 2025 that missed offers tend to come down to three things: weak work product, often from interns who overextend themselves, a poor fit with the group, or a bank that needs fewer analysts than it planned. You control the first, part of the second, and none of the third.")),
            ("The week by week plan", tbl(["Weeks", "Do this", "Proof you did it"], [
                ["Before day 1", "Excel shortcuts, the three statements, your group's last few deals or reports", "You can explain one recent deal in a minute"],
                ["1", "Write down names, file paths, formats and who likes email versus walking over", "A one-page notes file you keep all summer"],
                ["2", "Start an error log: every correction you get, and the check that catches it next time", "No repeat mistakes"],
                ["3", "Ask your closest reviewer for ten minutes of feedback", "Two things to fix, in writing"],
                ["4 to 5", "Show the fixes. Meet two people outside your own team", "Someone else can vouch for you"],
                ["Mid-summer review", "Listen, write it down, ask what a strong second half looks like", "A list you can act on"],
                ["6 to 8", "Own one piece of work from start to finish", "Your name is tied to something finished"],
                ["Last two weeks", "Say you want to return. Hand over clean files. Thank people by name", "Nobody has to guess what you want"]])
             + p("Program lengths vary. JPMorgan's summer 2028 investment banking posting is nine weeks, and Morgan Stanley's 2027 wealth management program was ten. If yours is shorter, move the feedback talk to week two.")),
            ("Two scripts to steal", script_block("Example: asking for feedback in week three",
                "\"Do you have ten minutes this week? I want to know how I'm doing while there is still time to fix it. What is one thing I should keep doing, and one thing I should change?\"")
             + script_block("Example: the end-of-summer talk",
                "\"I have really liked working with this group, mostly because of the hospital deal and how much I was trusted with. I'd like to come back full time. Is there anything you would want to see from me in the last two weeks?\"")
             + p("Career advisers at Rice give the same steer: you do not have to ask \"am I getting an offer?\" You can ask how you are doing and say you are interested in staying. That is normal. Silence is what confuses people.")),
            ("Mistakes that cost offers", ul(
                "<b>Hiding a mistake.</b> Say it in one line with the fix: \"The Q3 figure on page 6 was wrong. Corrected version attached. I checked the rest of the page.\"",
                "<b>Working only for the most senior person.</b> The analyst you ignored is often the first one asked about you.",
                "<b>Putting confidential files or client names in outside apps or group chats.</b> This one can end your summer in a day.",
                "<b>Recruiting for other firms out loud.</b> Do it quietly or wait.",
                "<b>Going invisible.</b> If you have nothing to do by 11am, ask. Twice.")),
            ("Your year changes what the offer is", card("Age 20, junior: this is the one that counts", [
                "A summer 2027 internship can turn into your full-time job for 2028. Treat week one like the interview it is.",
                "Offers often arrive near the end of the program or soon after. Read " + a("exploding-offer-finance", "how offer deadlines work") + " before July, not after the call."], tag="2028 graduates")
             + card("Age 21, senior: use the short version", [
                 "If you are in a spring or part-time role before graduation, there may be no formal review. Book the feedback talk in week two and ask about openings a month before you finish.",
                 "Already told no? Go to " + a("no-return-offer-finance", "what to do with no return offer") + "."], tag="2027 graduates")
             + card("Ages 17 to 19: practice on smaller stakes", [
                 "19: a sophomore internship can lead to an invitation back for junior summer. Ask about it in the last two weeks.",
                 "17 and 18: at a campus or local job, the \"return offer\" is being asked back next summer and a manager who will vouch for you. Same habits, lower risk."], tag="Younger")),
            ("Still looking for a 2027 seat to convert", openings(("IB",), text="2027", limit=8)),
            ("Sources", sources((*NACE26, "offer, acceptance, conversion and one-year retention rates"), (*NACEUP, "change from the prior year"),
                                (*PJTS, "every intern is eligible for an offer"), (*BINO, "three common reasons for no offer"),
                                (*RICE, "how to frame the mid-summer talk"), (*JPMLA, "nine-week program"),
                                ("Zing job board copy, Morgan Stanley 2027 Wealth Management Summer Analyst", "https://www.zing.com/jobdetails?jobIdHash=08a53b2fddb41b263572bf2b6b1a1b8e", "ten-week program"))),
        ],
        faqs=[("What percentage of interns get a return offer?", "Across all US industries, 71.8% of 2024-25 interns were offered a job and 63.1% became full-time hires, according to NACE's 2026 report. Finance firms rarely publish their own numbers."),
              ("When do banks give return offers?", "Often in the last days of the program or within a few weeks after it. Some firms wait longer while they set headcount. Ask HR for the date in your mid-summer review."),
              ("Should I tell my manager I want a return offer?", "Yes. Say it once, plainly, in the last two or three weeks. Managers do not like spending an offer on someone who might not want it."),
              ("Can I get a return offer after a bad mid-summer review?", "Yes, if the change is visible. Ask for two specific fixes, show them within a week, then ask that same reviewer if they have seen the difference."),
              ("Can I negotiate a return offer?", "Start dates, office and group are fair to ask about. Pay for analyst classes is usually set for the whole class, so do not expect much movement there.")],
        related=["no-return-offer-finance", "exploding-offer-finance", "investment-banking-internship", "junior-year-finance-internships", "investment-banking-hours", "investment-banking-internship-salary", "are-you-ok-with-long-hours-answer", "full-time-investment-banking-recruiting"],
        cta=("The best week one is the one you prepared for. Practice the technical side free.", "Start training", "#train")),

    # ------------------------------------------------------------ 2. no return offer
    dict(
        slug="no-return-offer-finance", parent="how-to-get-a-return-offer",
        h1="No return offer in finance: what to do next",
        title="No Return Offer in Banking or Big 4? Do This | M&A Prep",
        desc="No return offer from your finance internship? What to do in 48 hours, how to explain it honestly in interviews, who is still hiring, and a plan to graduation.",
        short="No return offer is common: about 28% of US interns do not get one, by NACE's 2026 numbers. In the first 48 hours, ask why, ask for a reference and start applying. In interviews, say it in two honest sentences and move on. As of December 22, 2026, class of 2027 finance roles are still open.",
        lede=["No return offer feels like a verdict. It is closer to a scheduling problem with a bad mood attached. In investment banking, Big 4 or anywhere else in finance, what you do in the next two weeks matters more than the reason you were given."],
        sections=[
            ("Where you stand", tbl(["Question", "Answer"], [
                ["How common is it?", "71.8% of US interns got an offer (2024-25 interns, all industries). So more than one in four did not"],
                ["Do interviewers ask?", "Assume yes. Many applications ask it too"],
                ["Can you leave the internship off your resume?", "You can, but a missing junior summer raises the same question with less trust"],
                ["Do seats open late?", "Yes. Interns turn offers down and groups hire short. Those seats often fill without a public posting"],
                ["Is it too late in December?", "For the biggest bank classes, mostly. For the rest of finance, no. See the open roles below"]])),
            ("The first 48 hours", ol(
                "<b>Say thank you and stay calm on the call.</b> The person telling you may be your reference next month.",
                "<b>Ask two questions:</b> \"Was this about my work, the fit, or headcount?\" and \"Would you be comfortable being a reference?\"",
                "<b>Write down the exact words.</b> You will soften them in your memory by Friday.",
                "<b>List five people there who liked your work.</b> Message them this week, while they remember you.",
                "<b>Tell your career center.</b> They hear about late openings that never reach a job board.",
                "<b>Apply to three roles before the weekend.</b> Not thirty. Three good ones, to break the freeze.")
             + mail("Thank you, and one question", "Hi Dana,\nThank you for letting me know, and for the summer. I learned more on the retail project than in two years of classes.\nCould I have ten minutes this week for honest feedback? I would like to know what to work on, and whether you would be open to serving as a reference for other roles.\nEither way, thank you for the time you put into me.\nMaya")
             + p("<b>Example.</b> Change the names and the project. Do not argue the decision in writing.")),
            ("How to say it in interviews", p("They will ask, \"Did you get a return offer?\" The answer is \"No,\" then the reason, then what changed. Two or three sentences, under 30 seconds. Blaming other people is what does the damage: recruiters told Business Insider to own it and show what you took from it.")
             + script_block("Example: it was performance", "\"No, I didn't. My feedback was that my first drafts had too many small errors. Since then I've built a check I run on every page, and in my fall project course I was the person who tied out the model. I'd rather you hear that from me.\"")
             + script_block("Example: it was headcount", "\"No. The group told us in the last week it was making two offers for six interns. My reviews were good, and my associate, Sam Lee, has offered to speak with you.\"")
             + script_block("Example: it was group fit", "\"No. It was a sales role and I kept drifting to the analysis. My manager said so, and she was right. That is why I am applying for credit roles now and not sales.\"")
             + p("Use the version that is true. Firms call each other, and a headcount story that turns out to be a performance story ends the process. If you do not know the reason, say that you asked and what you were told.")),
            ("Who still hires in December and spring", tbl(["Where", "Example open on December 22, 2026", "Note"], [
                ["Bank offices outside New York", "Citi investment banking analyst, Houston", "$110,000 a year, about $2,115 a week before tax. 3.5 GPA or above"],
                ["Valuation groups", "Houlihan Lokey portfolio valuation, Atlanta and Los Angeles", "Posted December 18 and 21. $80,000 to $95,000. Atlanta takes finance and accounting majors, Los Angeles wants math or data"],
                ["Regional bank programs", "KeyBank commercial bank rotational analyst, Cleveland", "Closes January 8, 2027. $75,000 plus $5,000 sign-on"],
                ["Corporate finance", "Zoetis finance rotational program, New Jersey", "Closes February 5, 2027. $61,000 to $85,000"],
                ["Asset managers", "Fidelity corporate finance, four cities", "$55,000 to $105,000 range. No visa sponsorship"],
                ["Big 4", "EY tax (business majors) opens January 19", "Listed to close February 17. KPMG takes graduates from the past 12 months on a rolling basis"]])
             + p("Look one step down in size from where you interned. Middle market banks, bank valuation groups, " + a("corporate-banking-internship", "corporate banking") + " and company finance teams all want someone who has already survived a summer. More in " + a("full-time-investment-banking-recruiting", "full-time banking recruiting") + " and " + a("finance-rotational-programs", "rotational programs") + ".")),
            ("From now to graduation", card("December to January (you are 21 and it is break)", ["Apply to everything dated: KeyBank and Huntington close January 8.", "Message people from the summer before they go back to work in January.", "Fix the one weakness you were told about, and get proof."])
             + card("February to March", ["Move toward smaller firms. Many hire when a person leaves, not on a calendar.", "Ask about spring and summer internships that accept graduates. " + a("finance-internship-after-graduation", "Some do.")])
             + card("April to June", ["Widen the job titles: credit analyst, treasury analyst, financial analyst, fund accounting.", "A paid finance job in July beats a perfect one you are still waiting for in October. You can move after a year."])),
            ("If you are not a senior yet", ul(
                "<b>Age 20, junior:</b> your summer has not happened, so prevent this instead. Ask for feedback in week three and use the " + a("how-to-get-a-return-offer", "return offer plan") + ".",
                "<b>Age 19, sophomore:</b> not being asked back from a sophomore program is minor. Summer 2028 junior roles are opening now, and nobody expects a sophomore return offer.",
                "<b>Ages 17 and 18:</b> one summer job that did not ask you back will not follow you. Ask why, thank them, and keep the reference.")),
            ("Sources", sources((*NACE26, "offer rate"), (*BINO, "reasons, late seats, owning it in interviews"), (*CITIH, "pay, GPA, open since November 27, 2026"),
                                (*HLLA, "posting date, majors, pay"), (*HLAT, "posting date, majors, pay"), (*KEYR, "pay and January 8 close"), (*ZOE, "pay range and February 5 close"),
                                (*FIDCF, "pay range and cities"), (*EYT, "tax dates"), (*KPMG, "12-month rule"), (*HUNTR, "January 8 close"), note=CLOSED_NOTE)),
        ],
        faqs=[("Is no return offer a red flag?", "It is a question, not a red flag, if you answer it directly. It becomes one when you dodge, blame the group, or give a reason that a reference would contradict."),
              ("Should I put the internship on my resume if I got no return offer?", "Yes. It is real experience. Do not add a line about the offer; wait to be asked."),
              ("Can I lie and say I got an offer?", "No. It can be checked in one phone call, some applications ask you to certify it, and an offer can be withdrawn over it. The honest version is easier to defend."),
              ("I got no return offer from a Big 4 firm. Can I apply to another one?", "Yes. They are separate firms with separate processes. Lead with your busy season or project work, and check each firm's January windows."),
              ("Can I reapply to the same bank later?", "Often, yes, as an experienced hire or for a different group. Leaving politely is what keeps that open.")],
        related=["full-time-investment-banking-recruiting", "finance-rotational-programs", "finance-jobs-without-internship", "finance-internship-after-graduation", "how-to-get-a-return-offer", "tell-me-about-yourself-finance", "off-cycle-finance-internships", "coffee-chat-questions"],
        cta=("Say the no-offer answer out loud before someone asks it. Practice it free.", "Try a mock interview", "#interview")),

    # ------------------------------------------------------------ 3. full-time IB
    dict(
        slug="full-time-investment-banking-recruiting", parent="investment-banking-recruiting-timeline",
        h1="Full-time investment banking recruiting: how seniors still get in",
        title="Full-Time Investment Banking Recruiting 2027 | M&A Prep",
        desc="Full-time investment banking recruiting for the class of 2027: when postings opened and closed, which analyst roles are still open, and how to find hidden seats.",
        short="Full-time investment banking recruiting is small because interns fill most seats. For the class of 2027, big bank postings appeared from July to September 2026 and most have closed. As of December 22, 2026, Citi's Houston analyst role and several Houlihan Lokey valuation roles are still open. After that, seats come from networking.",
        lede=["Full-time investment banking recruiting is real, but it is the leftovers table, not the main buffet. Banks hire interns first, then post whatever is left. If you are a senior who wants a 2027 full-time investment banking analyst seat, you need to know what is still open, what closed, and how unposted seats get filled."],
        sections=[
            ("How it works now", tbl(["Fact", "What the firms say"], [
                ["Who fills the class", "PJT Partners: a majority of its full-time class usually comes from its interns, and it occasionally adds others"],
                ["At the extreme", "Blackstone's campus head says a large majority of analysts come from the summer program. Its 2025 class drew 57,000 applications for 138 roles"],
                ["When posts go up", "July to September for the biggest banks"],
                ["Who runs it", "Campus recruiting while a class is open. After that, usually the group with the empty seat"],
                ["Base pay", "$110,000 on the JPMorgan and Citi 2027 postings, about $2,115 a week before tax. Bonus is separate"]])),
            ("Class of 2027 roles still open", tbl(["Firm and role", "Where", "Posted", "What it asks for"], [
                ["<b>Citi</b>, investment banking analyst", "Houston", "Nov 27, 2026", "Bachelor's December 2026 to June 2027, 3.5 GPA or above. Two years, starts July with six weeks of training. $110,000"],
                ["<b>Houlihan Lokey</b>, portfolio valuation", "Atlanta, Los Angeles", "Dec 18 and Dec 21", "Atlanta lists finance and accounting majors. Los Angeles lists data, math and financial engineering. Start July 2027. No sponsorship. $80,000 to $95,000"],
                ["<b>Houlihan Lokey</b>, complex securities valuation", "New York, Los Angeles", "Dec 1", "Quantitative degree. Asks you not to contact the team directly. Respect that"],
                ["<b>PJT Camberview</b>, investor relations and governance", "New York, San Francisco", "Aug 13", "Still enrolled, graduating fall 2026 to spring 2027. Resume and a written prompt in one PDF. $120,000 expected base"],
                ["<b>FT Partners</b>, strategic insights", "San Francisco", "Aug 25", "3.40 GPA. $100,000. Research and writing, not the deal team"],
                ["<b>Huntington</b>, corporate banking analyst", "Cincinnati, Pittsburgh", "Dec 17", "Bachelor's, 0 to 2 years in underwriting or commercial banking. No sponsorship"]])
             + p("Be clear about what these are. Only the Citi role is classic investment banking. Valuation, governance advice and corporate banking sit next to it. They teach real skills and people do move from them, but do not tell an interviewer the job is M&amp;A when it is not.")),
            ("What already closed, and when", tbl(["Posting", "Went up", "Status now"], [
                ["JPMorgan global investment banking analyst (3.6 GPA minimum)", "July 15, 2026", "Inactive (job board copy)"],
                ["Morgan Stanley, activism defense, New York (3.4 GPA)", "August 8, 2026", "Closed (job board copy)"],
                ["Bank of America global investment banking analyst", "September 2, 2026", "Closed (job board copy)"],
                ["Wells Fargo investment banking analyst", "Before August 9, 2026", "Removed August 9 (job board copy)"],
                ["Citi, New York, Chicago and San Francisco", "Not shown", "No longer open"]])
             + p("Read that table as next year's calendar. JPMorgan said it filled classes as applications came in. If you are a junior, have your resume ready by July 1, 2027.")),
            ("How to find the unposted seat", ol(
                "<b>Build a list of 40 firms</b>, not 10. Include regional and industry-focused banks. Our " + a("bulge-bracket-vs-elite-boutique", "bank types guide") + " explains the tiers.",
                "<b>Check who left.</b> An analyst who moved to private equity last month left a chair behind.",
                "<b>Write to analysts and associates first</b>, alumni before strangers. Five good emails a day beats fifty pasted ones.",
                "<b>Ask about spring starts.</b> If you finish in December or can work part-time, you solve a problem a July graduate cannot.",
                "<b>Follow up once after a week.</b> Then move on.")
             + mail("Finance senior looking for a July 2027 analyst seat", "Hi Priya,\nI'm a senior in finance graduating in May, and I saw your group advised on the Lakeside Dental sale. I interned in valuation last summer and I'm looking for an analyst seat starting July 2027 or sooner.\nIs your team planning to add anyone, or is there someone better to ask? My resume is attached. I'm free any afternoon for ten minutes.\nThank you,\nJordan")
             + p("<b>Example.</b> The deal and names are made up. Use a real, recent deal you can talk about. If you are under 18, have an adult look over emails to people you do not know, and never meet a stranger alone.")),
            ("What they test a full-time candidate on", p("Interns are judged on promise. You are judged on whether you can work on day one. Expect the usual accounting and valuation questions, plus one that decides it: \"Why are you still looking?\"")
             + problem("Mini case: quick value check (illustrative)", "A company has EBITDA of $40 million, debt of $90 million and cash of $10 million. Similar companies trade at 9.0x EBITDA. It has 20 million shares. What is the value per share?",
                       [("Enterprise value", "$40m x 9.0", "$360m"), ("Net debt", "$90m - $10m", "$80m"), ("Equity value", "$360m - $80m", "$280m"), ("Per share", "$280m / 20m", "$14.00")],
                       "$14.00 a share. Then say what you would check: whether the EBITDA is normal, and whether the peers really are peers.")
             + p("Drill more in " + a("investment-banking-interview-questions", "banking interview questions") + " and prepare for a " + a("superday-guide", "Superday") + ".")),
            ("Which door is yours, by class year", ul(
                "<b>21, senior (2027):</b> apply to the open list this week. Then split your time: half on small banks by email, half on " + a("finance-rotational-programs", "programs with dates") + ". Set a stop date, such as March 1, after which you accept a good job next to banking.",
                "<b>20, junior (2028):</b> full-time recruiting is your backup, not your plan. A summer 2027 internship at any bank puts you ahead of a senior with none. Full-time posts for your class should appear from about July 2027, if the pattern holds.",
                "<b>19, sophomore (2029):</b> the real door is the summer 2028 internship, and it is opening now. See the " + a("investment-banking-recruiting-timeline", "recruiting timeline") + ".",
                "<b>17 and 18:</b> nothing to apply for here. Know that the intern seat matters most, and plan for sophomore year.")),
            ("Sources", sources((*PJTS, "share of the class from interns"), (*BXBI, "large majority from interns, 57,000 applications, 138 roles"), (*CITIH, "open role"), (*HLLA, "open role"), (*HLAT, "open role"), (*HLNY, "open role and no-contact request"),
                                (*PJTNY, "open role and base pay"), (*PJTSF, "open role"), (*FTP, "open role"), (*HUNTCB, "open role"), (*JPMFT, "dates, GPA, pay, rolling classes"), (*MSFT, "dates and GPA"), (*BOFAFT, "dates"), (*WFFT, "removal date"), (*CITICH, "closed"), note=CLOSED_NOTE)),
        ],
        faqs=[("When does full-time investment banking recruiting start?", "For the class of 2027, JPMorgan's posting went up July 15, 2026, and others followed in August and early September. Expect a similar window in 2027 for 2028 graduates, though no bank has promised dates."),
              ("Can you get into investment banking full time without an internship at a bank?", "Yes, but it is harder. You need related experience such as valuation, audit or corporate banking, solid technicals, and people who will pass your name along."),
              ("Is it too late for 2027 full-time investment banking analyst roles?", "For most large bank classes, yes. Citi's Houston role and several valuation roles were still open on December 22, 2026, and small banks hire when they need someone."),
              ("Do banks hire full-time analysts who start in the spring?", "Some do, when an analyst leaves. These jobs are rarely labeled as campus roles, so ask directly.")],
        related=["investment-banking-recruiting-timeline", "no-return-offer-finance", "investment-banking-interview-questions", "bulge-bracket-vs-elite-boutique", "superday-guide", "cold-email-investment-banking", "finance-rotational-programs", "investment-banking-hours"],
        cta=("See which banks have something open today, with dates. Free.", "Open the tracker", "#recruit")),

    # ------------------------------------------------------------ 4. jobs without an internship
    dict(
        slug="finance-jobs-without-internship", parent="finance-internships",
        h1="Finance jobs without an internship: who hires you anyway",
        title="Finance Jobs Without an Internship: Who Hires | M&A Prep",
        desc="Getting a finance job without an internship: real 2027 entry-level roles that do not require one, what they pay, and a 30-day plan for college seniors.",
        short="You can get a finance job without an internship. Wealth management, brokerage operations, bank rotational programs and Federal Reserve research roles for 2027 are open now, and their postings do not require one. In NACE's 2025 survey, students with no internship still averaged 77 job offers per 100 students, against 85 with a paid one.",
        lede=["Getting a finance job without an internship is normal outside of banking and private equity. The gap between students with and without one is smaller than your group chat thinks. What matters is picking employers whose postings do not ask for it, and having one piece of proof that you can do the work."],
        sections=[
            ("Roles open now that do not require an internship", p("We read the requirements line on each posting on December 22, 2026.")
             + tbl(["Role", "What it asks for", "Pay", "Status"], [
                 ["<b>Morgan Stanley</b> Virtual Engagement Associate, wealth management (six cities, in the office)", "Bachelor's. Experience helps but is not required. You must pass the SIE exam before interviewing", "Not on our copy", "Open, 2027 starts"],
                 ["<b>Fidelity</b> FidYOU analyst, operations (several cities)", "A bachelor's degree by the June 2027 start. No sponsorship", "$44,000 to $87,000", "Open since Oct 12"],
                 ["<b>Fidelity</b> Investment Sales Development Program (Rhode Island, Texas)", "Bachelor's, plus comfort on the phone. Fidelity helps you pass the Series 7 and 63", "Not listed", "Open since Dec 15"],
                 ["<b>KeyBank</b> commercial bank rotational analyst (Cleveland)", "Degree by May 2027. 3.3 GPA and prior experience preferred, not required", "$75,000 plus $5,000 sign-on", "Closes Jan 8, 2027"],
                 ["<b>Zoetis</b> finance rotational program (New Jersey)", "Degree December 2026 to June 2027, 0 to 2 years of experience, 3.0 GPA preferred", "$61,000 to $85,000", "Closes Feb 5, 2027"],
                 ["<b>Richmond Fed</b> research associate", "3.5 GPA, econometrics, calculus. Citizenship or three years as a permanent resident", "$67,000", "Open until filled, June start"]])
             + p("No bachelor's degree yet? Fidelity's entry level customer service job in Albuquerque asks for a high school diploma and one year of customer service, and says you need no finance background.")),
            ("The one line that decides it", p("Every posting has two lists. Learn to tell them apart, and you stop wasting applications.")
             + tbl(["The wording", "What it means for you", "Real example"], [
                 ["\"Required\" or \"basic qualifications\"", "Software or a recruiter can reject you for missing it", "Huntington's 2027 finance rotation role lists an internship or other relevant experience in corporate finance as a basic qualification"],
                 ["\"Preferred\" or \"a plus\"", "Apply anyway", "Johnson Controls' rotational role lists relevant internship experience under preferred"],
                 ["\"Or equivalent experience\"", "Your job counts. Say how", "Morgan Stanley's 2027 Financial Services Representative role accepts work in place of school, but wants two years in a customer-facing role"]])
             + p("That last one is good news for anyone who worked retail or restaurants through college. Two years at a register is two years in a customer-facing role.")),
            ("Jobs that rarely close the door", ul(
                "<b>Bank operations and fund accounting.</b> Less glamorous, steady hiring, and you learn how money actually moves.",
                "<b>Brokerage and wealth management support.</b> Firms pay for your licenses. See " + a("wealth-management-internship", "wealth management") + ".",
                "<b>Credit analyst at a community bank.</b> You read financial statements all day, which is the skill later jobs want. See " + a("corporate-banking-internship", "corporate banking") + ".",
                "<b>Staff accountant or accounts payable.</b> A side door into " + a("corporate-finance-internship", "corporate finance") + ".",
                "<b>Audit and tax at accounting firms.</b> KPMG takes students and people who finished a bachelor's within the past 12 months.")
             + p("The hard truth: investment banking, private equity and trading rarely hire a senior with no finance experience at all. Take a job next to them, get good, and move in a year or two.")),
            ("What to show instead of an internship", tbl(["You have", "Write it like this (examples)"], [
                ["A restaurant job", "Closed the register four nights a week and explained every mismatch over $5"],
                ["A class project", "Built a three-statement model of a public retailer from its annual report, and forecast two years"],
                ["A club role", "Ran a $6,000 event budget, collected dues from 70 members, finished $400 under"],
                ["Nothing", "Start with the 30-day plan. In four weeks you will have two honest lines"]])
             + p("The numbers are made up. Use yours. More on the page itself in our " + a("finance-internship-resume", "resume by age") + " guide.")),
            ("The 30-day plan for a senior", ol(
                "<b>Days 1 to 3.</b> Apply to everything with a January date. Fix your resume while you do it, not before.",
                "<b>Days 4 to 10.</b> Start studying for the SIE. It is FINRA's entry exam: 75 multiple choice questions in 1 hour 45 minutes, $100, open to anyone 18 or older, and no firm has to sponsor you.",
                "<b>Days 11 to 15.</b> Build one thing. Take a public company, enter three years of its statements in Excel, and write one page on what changed.",
                "<b>Days 16 to 20.</b> Message ten alumni in operations, credit or corporate finance. Ask how they got hired, not for a job.",
                "<b>Days 21 to 25.</b> Apply to 15 roles where the posting says preferred, not required.",
                "<b>Days 26 to 30.</b> Practice the internship question below until it is boring. Book the SIE.")
             + script_block("Example: \"Why don't you have an internship?\"", "\"I worked 25 hours a week at a pharmacy to pay for school, including summers. I ran the cash count and trained four people. This fall I built a model of a drugstore chain from its filings and passed the SIE, because I wanted to be sure about finance before I asked someone to hire me.\"")
             + p("Never claim the SIE until you pass it. \"Registered for the SIE, March 2027\" is fine if you are.")),
            ("What to do about it at 17, 18, 19, 20 and 21", tbl(["Age", "The fix that takes the least time"], [
                ["21, senior", "The plan above. Aim for signed by June, not signed by Friday"],
                ["20, junior", "You have one summer left. A local bank, a small company's accounting office or a " + a("search-fund-internship", "search fund") + " all count. See " + a("no-internship-junior-year-finance", "junior year with no internship")],
                ["19, sophomore", "Take any job this summer that touches money or customers, and keep the numbers"],
                ["18, freshman", "Old enough for the SIE, but results last four years, so waiting until sophomore or junior year makes more sense"],
                ["17, high school senior", "A real part-time job beats any paid \"finance camp\". Reliability is the first thing employers check"]])),
            ("Sources", sources((*NACEIN, "offers per 100 students, 2025 survey"), (*MSVEA, "requirements and SIE rule"), (*MSFSR, "equivalent experience, two years customer-facing"), (*FIDYOU, "pay range and program"), (*FIDIS, "requirements and licenses"), (*FIDCS, "no degree or finance background needed"),
                                (*KEYR, "requirements, pay, close date"), (*ZOE, "requirements, pay, close date"), (*FEDR, "requirements and pay"), (*HUNTR, "internship in basic qualifications"), (*JCI, "internship preferred"), (*KPMG, "12-month rule"), (*SIE, "format, cost, age, validity"), note=CLOSED_NOTE)),
        ],
        faqs=[("Can I get a finance job with no internship and no experience?", "Yes, in operations, brokerage, community banking, accounting and some rotational programs. Investment banking and private equity are very unlikely without related experience first."),
              ("How much does an internship help?", "Less than people think on job count. NACE's 2025 survey found 85 offers per 100 students with a paid internship and 77 per 100 with none. It matters much more for the most competitive firms."),
              ("Is the SIE worth it without a job?", "It is worth it for brokerage and wealth management, where some postings ask for it. It does little for corporate finance or accounting. It costs $100, and passing it alone does not license you."),
              ("Do Forage simulations count as experience?", "They count as practice. List them under certifications or projects, never under experience, and never call one an internship.")],
        related=["no-internship-junior-year-finance", "finance-rotational-programs", "finance-internship-after-graduation", "finance-internship-resume", "wealth-management-internship", "corporate-finance-vs-corporate-banking", "where-business-grads-go", "tell-me-about-yourself-finance"],
        cta=("No internship means your interview has to carry more. Practice it free.", "Try a mock interview", "#interview")),

    # ------------------------------------------------------------ 5. rotational programs
    dict(
        slug="finance-rotational-programs", parent="corporate-finance-internship",
        h1="Finance rotational programs for 2027 graduates",
        title="Finance Rotational Programs 2027: Open and Dated | M&A Prep",
        desc="Finance rotational programs for 2027 graduates: length, rotations, pay, GPA and deadlines at 16 employers, including which leadership programs are open now.",
        short="Finance rotational programs hire new graduates into two or three years of planned moves across teams. For 2027 graduates, Huntington and KeyBank close January 8, 2027 and Zoetis closes February 5. Posted base pay on most open ones falls between $61,000 and $90,000. A 3.0 GPA is the usual floor.",
        lede=["Finance rotational programs, also called financial leadership development programs, are the most overlooked good job for seniors who missed banking. You get a salary, a training plan and three or four different desks before you have to pick one. We checked each program on December 22, 2026 and kept only what we could confirm."],
        sections=[
            ("Open now for 2027 graduates", tbl(["Program", "Length and rotations", "Asks for", "Pay", "Closes"], [
                ["<b>Huntington</b> Finance Rotation Analyst, Columbus", "2 years, three 8-month rotations", "Bachelor's, plus an internship or other relevant corporate finance experience. No sponsorship", "Not on our copy", "<b>Jan 8, 2027</b>"],
                ["<b>KeyBank</b> Commercial Bank Rotational Analyst, Cleveland", "2 years, starts July 12, 2027", "Degree by May 2027, 3.3 GPA preferred. No sponsorship", "$75,000 plus $5,000 sign-on", "<b>Jan 8, 2027</b>"],
                ["<b>Zoetis</b> Finance Rotational Program, Parsippany NJ", "3 years, four 9-month rotations", "Degree December 2026 to June 2027, 3.0 GPA preferred", "$61,000 to $85,000", "<b>Feb 5, 2027</b>"],
                ["<b>Citi</b> U.S. Consumer Cards Analyst, Wilmington DE", "2 years, two 12-month rotations", "Graduating December 2026 to June 2027, 3.3 GPA and above", "$90,000 (posted range runs to $155,000)", "No date listed"],
                ["<b>Amazon</b> Finance Rotational Program, Accounting", "2 years, starts August 9, 2027", "Bachelor's in an accounting field, willing to move anywhere in the US. No sponsorship. Internship preferred, not required", "Not on our copy", "No date listed"],
                ["<b>Johnson Controls</b> Accounting and Finance Rotational, Milwaukee", "2.5 years, new role every 6 months", "Degree finished by the January 2027 start, so December 2026 graduates only", "$68,000 to $72,000", "No date listed"]])
             + p("Two of these close January 8, during winter break. Do those first.",
                 "Read past the title, too. Blue Origin has a posting called New Graduate Business Rotation Program with four 6-month rotations. Its requirements ask for an MBA or equivalent and three to five years of work. That is not for a college senior, whatever the name says.")),
            ("Well-known programs, and what we could confirm", tbl(["Program", "Structure", "Good to know"], [
                ["GE Aerospace FMP", "2 years, four 6-month rotations", "A job board copy of the 2027 posting lists 3.0 GPA overall and in major, $76,000 plus a 5% target bonus. We could not confirm it is still open"],
                ["GE Vernova FMP", "2 years, four 6-month rotations", "Separate company from GE Aerospace, separate application"],
                ["Lockheed Martin FLDP", "3 years, three rotations", "Check citizenship rules on each posting"],
                ["RTX finance program", "Three one-year rotations", "Relevant internship desired"],
                ["Johnson &amp; Johnson FLDP", "Two rotations: 18 months, then 12", "Says application windows vary"],
                ["Caterpillar FLDP", "Three rotations of 9 to 24 months", "3.0 GPA and at least 18 hours of finance courses. Peoria, Irving, Nashville"],
                ["KeyBank Finance Rotational", "2 years, four 6-month rotations", "Different from the commercial bank program above"],
                ["Roche US Diagnostics", "2 years, starts July or August", "3.0 GPA, one to two years of experience, internships count"],
                ["Independence Blue Cross", "3 years, two 18-month rotations", "Last window closed November 16, 2026 for a January start"]])
             + p("Already gone for this cycle: AbbVie's 2027 program in North Chicago has expired, and Boston Scientific's 2027 posting is no longer up. That tells you the season. Many of these run from August to December, with a second wave in January.")),
            ("What you actually do", ul(
                "<b>FP&amp;A:</b> build the budget, then explain why reality ignored it.",
                "<b>Controllership:</b> close the books each month and defend the numbers.",
                "<b>Treasury:</b> cash, debt and currency.",
                "<b>Plant or business unit finance:</b> sit with operators and find out what a unit really costs.",
                "<b>Internal audit or corporate development:</b> offered at some companies, never promised. Ask which rotations the last class got.")
             + p("Hours are usually far better than banking. The trade is pay and speed. If you want deals, compare it with " + a("corporate-finance-vs-m-and-a", "corporate finance versus M&amp;A") + " first.")),
            ("Compare two offers properly", problem("Worked example (assumptions are ours)", "Offer A: $75,000 in Cleveland, rent $1,200 a month. Offer B: $85,000 in northern New Jersey, rent $2,300 a month. Assume 24% goes to all taxes in both places. Which leaves more after rent?",
                [("A after tax", "$75,000 x 0.76", "$57,000"), ("A after rent", "$57,000 - $14,400", "$42,600"), ("B after tax", "$85,000 x 0.76", "$64,600"), ("B after rent", "$64,600 - $27,600", "$37,000")],
                "Offer A leaves about $5,600 more in year one, before its sign-on bonus. Redo this with real rents and your own state's taxes.")),
            ("The interview question they all ask", script_block("Example: \"Why a rotational program and not one role?\"", "\"I know I like finance inside a company. I don't yet know if I'm better at planning or at running the close, and I'd rather find out with six months of real work than by guessing. I also want to see a plant. My favorite project last year was working out why one store's labor cost was 4 points higher than the rest.\"")
             + p("Then ask them two things: where did the last class land, and is a job at the end guaranteed or do you compete for it? For more, see " + a("questions-to-ask-interviewer-finance", "questions to ask an interviewer") + ".")),
            ("When it is your turn, by graduation year", tbl(["You graduate", "Age now", "Your move"], [
                ["December 2026", "21", "Johnson Controls starts in January. Zoetis and Citi also accept December degrees"],
                ["Spring 2027", "21", "Apply to the first table this week, then set alerts for a January wave"],
                ["2028", "20", "Get a summer 2027 internship inside a company, since several programs require or want one. Apply for the program from August 2027"],
                ["2029", "19", "Take intermediate accounting. AbbVie wanted three accounting courses, Caterpillar wants 18 hours of finance"],
                ["2030 and 2031", "17 to 18", "Protect your GPA. A 3.0 floor is common here, and it is easier to keep than to climb back to"]])),
            ("Sources", sources((*HUNTR, "open program"), (*KEYR, "open program"), (*ZOE, "open program"), (*CITIC, "open program"), (*AMZ, "open program"), (*BLUE, "MBA and experience requirement"), (*JCI, "open program"),
                                (*GEA, "structure"), (*GEAB, "2027 pay and GPA"), (*GEV, "structure"), (*LMT, "structure"), (*RTX, "structure"), (*JNJ, "structure"), (*CAT, "structure and requirements"), (*KEYF, "structure"), (*ROCHE, "structure"), (*IBX, "structure and last window"), (*ABBV, "expired posting"), (*BSX, "removed posting"), note=CLOSED_NOTE)),
        ],
        faqs=[("What is a financial leadership development program?", "A two or three year job for new graduates with planned rotations through a company's finance teams, plus training. FLDP, FMP and FRP are different names for the same idea."),
              ("What GPA do finance rotational programs want?", "3.0 is the most common floor in the programs we checked. KeyBank prefers 3.3 and Citi's cards program asks for 3.3 and above."),
              ("Do rotational programs require an internship?", "Some do. Huntington lists an internship or other relevant corporate finance experience as a basic requirement. Zoetis and KeyBank do not require one."),
              ("Are rotational programs better than investment banking?", "They are different. Banking pays more and opens deal jobs. Rotational programs give you a normal week and a path to running finance inside a company."),
              ("Can international students apply?", "Often not. Huntington, KeyBank and Amazon all say no visa sponsorship on the 2027 postings we read. Check each one before you spend an evening on it.")],
        related=["corporate-finance-internship", "finance-jobs-without-internship", "no-return-offer-finance", "corporate-finance-vs-corporate-banking", "corporate-finance-vs-m-and-a", "full-time-investment-banking-recruiting", "accounting-interview-questions", "where-business-grads-go"],
        cta=("Rotational programs ask accounting first. Drill it five minutes a day, free.", "Start training", "#train")),

    # ------------------------------------------------------------ 6. internship after graduation
    dict(
        slug="finance-internship-after-graduation", parent="finance-internships",
        h1="Finance internship after graduation: which ones allow it",
        title="Finance Internship After Graduation: Who Allows It | M&A Prep",
        desc="Can seniors get a finance internship after graduation? Which postings take graduates, which do not, how to read the graduation window, pay, and how to convert.",
        short="Yes, you can do a finance internship after graduation, but most large programs do not allow it. They want a graduation date after the summer. Exceptions exist: Capri Holdings' 2027 finance internship takes people who graduated within the past year and closes January 4, 2027. Always look for the graduation window in the posting.",
        lede=["Can seniors get internships? Is it okay to take a finance internship after graduation? Yes to both, with one catch: most big programs are built to hire people for the year after, so a May 2027 graduate does not fit a summer 2027 class. Here is who bends the rule and who does not."],
        sections=[
            ("Who takes graduates and who does not", tbl(["Posting", "Graduates allowed?", "The rule in plain words"], [
                ["<b>Capri Holdings</b> finance, New York and New Jersey, June 1 to August 5, 2027", "<b>Yes</b>", "Rising junior or senior, graduate within the past year, or graduate student. $20 an hour. Closes January 4, 2027"],
                ["<b>Jane Street</b> quantitative trader, New York", "<b>Yes</b>", "Says it welcomes people who already graduated and want a new career in finance"],
                ["<b>Houlihan Lokey</b> valuation off-cycle, London", "<b>Yes</b>", "Six months, final-year students or recent graduates. You need the right to work in the UK"],
                ["<b>Houlihan Lokey</b> M&amp;A off-cycle, Paris", "<b>Yes</b>", "Finishing or recently finished, French and English, six months of prior experience"],
                ["<b>T-Mobile</b> finance, three cities", "No", "You need at least one course left after the internship. Closes December 31, 2026"],
                ["<b>Regeneron</b> finance, accounting, tax, treasury", "No", "You must be going back to school the next semester"],
                ["<b>Point72 Academy</b> 2027 summer", "No for class of 2027", "Graduating December 2027 to July 2028"],
                ["<b>BlackRock</b> 2027 summer", "No for class of 2027", "Graduating September 2027 to July 2028"],
                ["<b>Ares</b> 2027 summer", "No for class of 2027", "Graduating December 2027 to August 2028"]])),
            ("How to read the graduation window", p("Find the line with dates in it. It decides everything, and it is often buried under the duties.")
             + tbl(["If it says", "And you graduate May 2027", "Do this"], [
                 ["\"Graduating between December 2027 and June 2028\"", "You are out", "Skip it. Look for the same firm's full-time role"],
                 ["\"Must be returning to school\"", "You are out, unless a master's program has accepted you", "Apply only if you have a real enrollment date"],
                 ["\"Currently enrolled\"", "Unclear. You are enrolled today, not in June", "Email the recruiter one question"],
                 ["\"Recent graduates welcome\" or \"within 12 months\"", "You are in", "Apply this week"],
                 ["Nothing at all", "Probably in", "Common at small firms. Apply and state your graduation date up front"]])
             + mail("Quick eligibility question, summer 2027 internship", "Hello,\nI'm interested in your summer 2027 finance internship. I finish my bachelor's in May 2027, so I would start as a recent graduate rather than a returning student.\nWould I be eligible? If not, is there a full-time or temporary role that would fit better?\nThank you,\nAlex")
             + p("<b>Example.</b> Do not hide the date and do not move it. The background check will find it.")),
            ("Do not extend college just to qualify", p("Some seniors push graduation back a semester to fit a window. It can work if you need the credits anyway. If you do not, you are paying tuition for a chance at an interview. Price that against a full-time job that takes you now, such as a " + a("finance-rotational-programs", "rotational program") + " or one of these " + a("finance-jobs-without-internship", "jobs that do not require an internship") + ".")),
            ("What it pays", tbl(["Internship", "Posted pay"], [
                ["Average US intern with a bachelor's in progress (NACE 2026)", "$23.35 an hour"],
                ["Capri Holdings, summer 2027", "$20 an hour"],
                ["Greenberg Advisors, a Maryland M&amp;A firm, spring, summer and fall 2027", "$16 an hour, after about six weeks of unpaid training"],
                ["T-Mobile finance, summer 2027 (students only)", "$27 to $50 an hour"]])
             + p("Unpaid deserves a harder look once you have a degree. The US Department of Labor uses a test of who benefits most from the arrangement. If it is the company, you may legally be an employee who is owed at least minimum wage. The more you do the regular work of the business, the more that question matters.")),
            ("Turn it into a job", ol(
                "<b>Before you accept, ask:</b> \"How many interns from the last two years were hired full time?\" A pause is an answer.",
                "<b>Get the end date in writing</b>, and set a reminder for six weeks before it.",
                "<b>In week two, say you want to stay.</b> You are the only intern who can start full time on Monday. That is your advantage, so use it.",
                "<b>Keep applying elsewhere the whole time.</b> A graduate intern with no offer in month three needs somewhere to go.",
                "<b>Set a limit.</b> One internship after graduation makes sense. A third one is a pattern interviewers will ask about.")
             + p("Conversion does happen. Blue Origin posted a Financial Analyst I job in September 2026 that was open only to its own 2026 interns. The federal government runs two routes: its Recent Graduates Program takes applications within two years of your degree, and Pathways interns can be converted to permanent jobs within 120 days of finishing.")),
            ("Does this apply to you? Check your year", card("21 and graduating in 2027", ["You fit \"recent graduate\" postings, small firms, and full-time jobs. Look at full-time first.", "A paid spring internship before May still counts as a student one. See " + a("off-cycle-finance-internships", "off-cycle internships") + "."])
             + card("20 and graduating in 2028", ["The windows above were written for you. Point72, BlackRock and Ares all name your dates. Do not wait for next year.", "Graduating a semester early, in December 2027? Several windows start that month, so you still fit."])
             + card("19, 18 or 17", ["You have the opposite problem: many postings say junior standing. Look at small firms such as Olsen Palmer, which lists sophomores through seniors.", "Leave your options open by not graduating early just to be done."])),
            ("Openings with your dates in mind", openings(("Other",), text="2027", limit=8)),
            ("Sources", sources((*CAPRI, "graduate rule, dates, close"), (*JSQT, "graduates welcome"), (*HLLON, "off-cycle rule"), (*HLPAR, "off-cycle rule"), (*TMO, "remaining course rule, pay, close"), (*REGN, "return to school rule"), (*P72, "graduation window"), (*BKJOB, "graduation window"), (*ARES, "graduation window"),
                                (*NACE26, "average intern pay"), (*GREEN, "pay and training period"), (*OLSEN, "who can apply"), (*DOL, "unpaid internship test"), (*BLUEC, "intern conversion job"), (*OPM, "federal rules"), note=CLOSED_NOTE)),
        ],
        faqs=[("Can you do an internship after you graduate?", "Yes, if the posting allows it. Search for \"recent graduate\" or \"off-cycle\" and read the graduation window. Most large US summer programs require you to graduate after the internship ends."),
              ("Can seniors get summer internships?", "Rising seniors, yes: that is the main group. Graduating seniors have fewer choices, mostly small firms, off-cycle roles and a few companies such as Capri Holdings."),
              ("Is it bad to do an internship after graduation?", "No. It is better than an empty summer. It becomes a problem when you do several in a row, or when it is unpaid and going nowhere."),
              ("Do investment banks take graduates as interns?", "Large US programs usually do not. In Europe, six-month off-cycle internships for graduates are normal, but you need the right to work there."),
              ("Should I take an internship or a full-time job?", "Take the full-time job if the work is close to what you want. An internship makes sense when it is at a clearly better employer and past interns were hired.")],
        related=["off-cycle-finance-internships", "finance-jobs-without-internship", "finance-rotational-programs", "no-return-offer-finance", "how-to-get-a-return-offer", "remote-finance-internships", "corporate-finance-internship", "full-time-investment-banking-recruiting"],
        cta=("New postings go up every week. Get the ones that fit your year by email, free.", "See what's open", "#recruit")),

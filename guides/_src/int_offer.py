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
MIZ = ("Mizuho | Greenhill, 2027 M&A Analyst, New York", "https://mizuho.wd1.myworkdayjobs.com/en-US/Mizuho_Confidential/job/XMLNAME-2027-M-A-Analyst---New-York_R7457")
MIZC = ("Mizuho | Greenhill, 2027 M&A Analyst, Chicago", "https://mizuho.wd1.myworkdayjobs.com/en-US/Mizuho_Confidential/job/Chicago/XMLNAME-2027-M-A-Analyst---Chicago_R7449")
GUGG = ("Guggenheim Securities, 2027 Investment Banking Analyst, Financial Sponsors Advisory", "https://guggenheim.wd1.myworkdayjobs.com/en-US/Guggenheim_Careers_Campus/job/XMLNAME-2027-Guggenheim-Securities-Investment-Banking-Analyst---New-York-Financial-Sponsors-Advisory---FSA--_15015")
MOEL = ("Sifter copy, Moelis 2027 Analyst, Private Capital Advisory", "https://sifter.finance/jobs/role/moelis-and-company-2027-analyst-investment-banking-private-capital-advisory-gp-led-new-yo-696e97ba")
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
LPL = ("LPL Financial, New Grad 2027 Foundational Analyst Rotational Program, Corporate Finance", "https://lplfinancial.wd1.myworkdayjobs.com/en-US/Confidential/job/New-Grad-2027---Foundational-Analyst-Rotational--FAR--Program---Corporate-Finance_R-052521")
AMZ = ("Amazon, Finance Rotational Program, Accounting", "https://www.amazon.jobs/en/jobs/10507283/amazon-finance-rotational-program-afrp-accounting-early-career-2027")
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
JPMLA = ("JPMorgan, 2028 Global Investment Banking Summer Analyst Program", "https://jpmc.fa.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1001/job/210816694")
BXS = ("Blackstone, Students", "https://www.blackstone.com/careers/students/")
KKRF = ("KKR, 2028 Summer Analyst Program FAQ (PDF)", "https://www.kkr.com/content/dam/kkr/careers/student-careers/resources/kkr-2028-summer-analyst-program-faq.pdf")
BKFAQ = ("BlackRock, FAQs for students in the Americas", "https://careers.blackrock.com/candidate-faqs-americas")
FIDIN = ("Fidelity, Internships", "https://jobs.fidelity.com/en/students/internships/")
PWCR = ("PwC, Entry level recruiting process", "https://www.pwc.com/us/en/careers/entry-level/recruiting.html")
DELR = ("Deloitte, Recruiting tips", "https://www.deloitte.com/us/en/careers/join-deloitte/recruiting-tips.html")
BAIND = ("Bain, Digital assessment", "https://www.bain.com/careers/hiring-process/digital-assessment/")

FORB = ("Forage, 5 ways to use Forage (resume advice)", "https://theforage.com/blog/?p=267")
ARIZ = ("University of Arizona, How to add a Forage job simulation to your resume", "https://career.arizona.edu/blog/2025/04/28/how-to-add-a-forage-job-simulation-to-your-resume-linkedin/")
MIAMI = ("Miami University, Resumes", "https://miamioh.edu/centers-institutes/career-center/professional-development/resumes.html")
MS27 = ("AnitaB.org job board copy, Morgan Stanley 2027 Investment Banking Summer Analyst", "https://jobs.anitab.org/companies/morgan-stanley/jobs/64372993-2027-investment-banking-summer-analyst-program-united-states")
CITI28 = ("Citi, 2028 Investment Banking Summer Analyst, New York", "https://jobs.citi.com/job/new-york/banking-investment-banking-summer-analyst-new-york-us-2028/287/104042601824")
KEYC = ("KeyBank, 2027 Commercial Bank Internship, Denver", "https://keybank.wd5.myworkdayjobs.com/External_Career_Site/job/Denver-CO/XMLNAME-2027-Summer-Commercial-Bank-Internship---Denver--Credit-_R-41397")
WTFC = ("Wintrust, 2027 Summer Internship, Wealth Management", "https://wintrust.wd1.myworkdayjobs.com/en-US/Search/job/Wintrust-2027-Summer-Internship--Wealth-Management_261937")
BXCA = ("Blackstone, 2027 Corporate Affairs Summer Analyst", "https://blackstone.wd1.myworkdayjobs.com/en-US/BX_External_Site/job/New-York/XMLNAME-2027-Corporate-Affairs-Summer-Analyst_46534-1")
EVRF = ("Evercore, FAQs", "https://www.evercore.com/careers/faqs/")
JPMFOR = ("JPMorganChase, Investment Banking Summer Analyst", "https://www.jpmorganchase.com/careers/explore-opportunities/programs/investment-banking-summer-analyst")
BOFSIM = ("Forage, Bank of America investment banking simulation", "https://www.theforage.com/simulations/bank-of-america/investment-banking-bwp7")

CLOSED_NOTE = "Checked January 2, 2027. Postings close without notice, so open the link before you plan around a date."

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
                ["Before day 1", "Excel shortcuts, the " + a("accounting-interview-questions", "three statements") + ", your group's last few deals or reports", "You can explain one recent deal in a minute"],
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
                "A summer 2027 internship can turn into your full-time job for 2028. Treat week one like the interview it is, and be honest with yourself about " + a("investment-banking-hours", "the hours") + ".",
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
        short="No return offer is common: about 28% of US interns do not get one, by NACE's 2026 numbers. In the first 48 hours, ask why, ask for a reference and start applying. In interviews, say it in two honest sentences and move on. As of January 2, 2027, class of 2027 finance roles are still open.",
        lede=["No return offer feels like a verdict. It is closer to a scheduling problem with a bad mood attached. In investment banking, Big 4 or anywhere else in finance, what you do in the next two weeks matters more than the reason you were given."],
        sections=[
            ("Where you stand", tbl(["Question", "Answer"], [
                ["How common is it?", "71.8% of US interns got an offer (2024-25 interns, all industries). So more than one in four did not"],
                ["Do interviewers ask?", "Assume yes. Many applications ask it too"],
                ["Can you leave the internship off your resume?", "You can, but a missing junior summer raises the same question with less trust"],
                ["Do seats open late?", "Yes. Interns turn offers down and groups hire short. Those seats often fill without a public posting"],
                ["Is it too late in January?", "For the biggest bank classes, mostly. For the rest of finance, no. See the open roles below"]])),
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
            ("Who still hires in January and spring", tbl(["Where", "Example open on January 2, 2027", "Note"], [
                ["Bank deal teams", "Mizuho | Greenhill M&amp;A analyst, New York and Chicago. Guggenheim sponsors team, New York", "$110,000 a year in New York. Mizuho offers no sponsorship"],
                ["Bank offices outside New York", "Citi investment banking analyst, Houston", "$110,000 a year, about $2,115 a week before tax. 3.5 GPA or above"],
                ["Valuation groups", "Houlihan Lokey portfolio valuation, Atlanta and Los Angeles", "Posted December 18 and 21. $80,000 to $95,000. Atlanta takes finance, accounting, data and math majors. Los Angeles wants math or data"],
                ["Regional bank programs", "KeyBank commercial bank rotational analyst, Cleveland", "Closes January 8, 2027. $75,000 plus $5,000 sign-on"],
                ["Corporate finance", "Zoetis finance rotational program, New Jersey", "Closes February 5, 2027. $61,000 to $85,000"],
                ["Asset managers", "Fidelity corporate finance, four cities", "$55,000 to $105,000 range. No visa sponsorship"],
                ["Big 4", "EY tax (business majors) opens January 19", "Listed to close February 17. KPMG takes graduates from the past 12 months on a rolling basis"]])
             + p("Look one step down in size from where you interned. Middle market banks, bank valuation groups, " + a("corporate-banking-internship", "corporate banking") + " and company finance teams all want someone who has already survived a summer. More in " + a("full-time-investment-banking-recruiting", "full-time banking recruiting") + " and " + a("finance-rotational-programs", "rotational programs") + ".")),
            ("From now to graduation", card("January (you are 21 and it is break)", ["Apply to everything dated: KeyBank and Huntington close January 8.", "Message people from the summer in the first full week of January, when they are back at their desks.", "Fix the one weakness you were told about, and get proof."])
             + card("February to March", ["Move toward smaller firms. Many hire when a person leaves, not on a calendar.", "Ask about spring and summer internships that accept graduates. " + a("finance-internship-after-graduation", "Some do.")])
             + card("April to June", ["Widen the job titles: credit analyst, treasury analyst, financial analyst, fund accounting.", "A paid finance job in July beats a perfect one you are still waiting for in October. You can move after a year."])),
            ("If you are not a senior yet", ul(
                "<b>Age 20, junior:</b> your summer has not happened, so prevent this instead. Ask for feedback in week three and use the " + a("how-to-get-a-return-offer", "return offer plan") + ".",
                "<b>Age 19, sophomore:</b> not being asked back from a sophomore program is minor. Summer 2028 junior roles are opening now, and nobody expects a sophomore return offer.",
                "<b>Ages 17 and 18:</b> one summer job that did not ask you back will not follow you. Ask why, thank them, and keep the reference.")),
            ("Sources", sources((*NACE26, "offer rate"), (*BINO, "reasons, late seats, owning it in interviews"), (*CITIH, "pay, GPA, open since November 27, 2026"), (*MIZ, "pay"), MIZC, (*GUGG, "pay"),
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
        desc="Full-time investment banking recruiting for the class of 2027: when postings opened and closed, which analyst roles are still open, and how to find the rest.",
        short="Full-time investment banking recruiting is small because interns fill most seats. For the class of 2027, big bank postings appeared from July to September 2026 and most have closed. As of January 2, 2027, Citi in Houston and Mizuho | Greenhill and Guggenheim in New York still have analyst jobs open. After those, seats come from networking.",
        lede=["Full-time investment banking recruiting is real, but it is the leftovers table, not the main buffet. Banks hire interns first, then post whatever is left. If you are a senior who wants a 2027 full-time investment banking analyst seat, you need to know what is still open, what closed, and how unposted seats get filled."],
        sections=[
            ("How it works now", tbl(["Fact", "What the firms say"], [
                ["Who fills the class", "PJT Partners: a majority of its full-time class usually comes from its interns, and it occasionally adds others"],
                ["At the extreme", "Blackstone's campus head says a large majority of analysts come from the summer program. Its 2025 class drew 57,000 applications for 138 roles"],
                ["When posts go up", "July to September for the biggest banks"],
                ["Who runs it", "Campus recruiting while a class is open. After that, usually the group with the empty seat"],
                ["Base pay", "$110,000 on the JPMorgan and Citi 2027 postings, about $2,115 a week before tax. Bonus is separate"]])),
            ("Class of 2027 roles still open", tbl(["Firm and role", "Where", "Posted", "What it asks for"], [
                ["<b>Moelis</b>, private capital advisory analyst", "New York", "Listed Dec 21, 2026", "Our tracker shows a <b>January 5, 2027</b> deadline, so go there first. $110,000"],
                ["<b>Mizuho | Greenhill</b>, M&amp;A analyst", "New York, Chicago", "Dec 8 and Oct 6", "Deal team work. No sponsorship. $110,000 in New York"],
                ["<b>Guggenheim</b>, financial sponsors analyst", "New York", "Dec 14, 2026", "Degree finished by spring 2027. $110,000"],
                ["<b>Citi</b>, investment banking analyst", "Houston", "Nov 27, 2026", "Bachelor's December 2026 to June 2027, 3.5 GPA or above. Two years, starts July with six weeks of training. $110,000"],
                ["<b>Houlihan Lokey</b>, portfolio valuation", "Atlanta, Los Angeles", "Dec 18 and Dec 21", "Atlanta lists finance, accounting, data and math majors. Los Angeles lists data, math and financial engineering. Start July 2027. No sponsorship. $80,000 to $95,000"],
                ["<b>Houlihan Lokey</b>, complex securities valuation", "New York, Los Angeles", "Dec 1", "Quantitative degree. Asks you not to contact the team directly. Respect that"],
                ["<b>PJT Camberview</b>, governance advice", "San Francisco", "Aug 13", "Still enrolled, graduating fall 2026 to spring 2027. Resume and a written prompt in one PDF. $120,000 expected base"],
                ["<b>FT Partners</b>, strategic insights", "San Francisco", "Aug 25", "3.40 GPA. $100,000. Research and writing, not the deal team"],
                ["<b>Huntington</b>, corporate banking analyst", "Cincinnati, Pittsburgh", "Dec 17", "Bachelor's, 0 to 2 years in underwriting or commercial banking. No sponsorship"]])
             + p("Be clear about what these are. Citi, Mizuho | Greenhill and Guggenheim are classic investment banking. Moelis's team advises private fund managers. Valuation, governance advice and corporate banking sit next to banking. They teach real skills and people do move from them, but do not tell an interviewer the job is M&amp;A when it is not.")),
            ("What already closed, and when", tbl(["Posting", "Went up", "Status now"], [
                ["JPMorgan global investment banking analyst (3.6 GPA minimum)", "July 15, 2026", "Inactive (job board copy)"],
                ["Morgan Stanley, activism defense, New York (3.4 GPA)", "August 8, 2026", "Closed (job board copy)"],
                ["Bank of America global investment banking analyst", "September 2, 2026", "Closed (job board copy)"],
                ["Wells Fargo investment banking analyst", "Before August 9, 2026", "Removed August 9 (job board copy)"],
                ["PJT Camberview, investor relations, New York", "August 13, 2026", "Closed by January 2, 2027. The San Francisco job is still up"]])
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
            ("Sources", sources((*PJTS, "share of the class from interns"), (*BXBI, "large majority from interns, 57,000 applications, 138 roles"), (*CITIH, "open role"), (*MIZ, "open role, pay"), (*MIZC, "open role"), (*GUGG, "open role, pay"), (*MOEL, "role and pay"), (*HLLA, "open role"), (*HLAT, "open role"), (*HLNY, "open role and no-contact request"),
                                (*PJTSF, "open role and base pay"), (*PJTNY, "closed New York role"), (*FTP, "open role"), (*HUNTCB, "open role"), (*JPMFT, "dates, GPA, pay, rolling classes"), (*MSFT, "dates and GPA"), (*BOFAFT, "dates"), (*WFFT, "removal date"), note=CLOSED_NOTE)),
        ],
        faqs=[("When does full-time investment banking recruiting start?", "For the class of 2027, JPMorgan's posting went up July 15, 2026, and others followed in August and early September. Expect a similar window in 2027 for 2028 graduates, though no bank has promised dates."),
              ("Can you get into investment banking full time without an internship at a bank?", "Yes, but it is harder. You need related experience such as valuation, audit or corporate banking, solid technicals, and people who will pass your name along."),
              ("Is it too late for 2027 full-time investment banking analyst roles?", "For most large bank classes, yes. But Citi in Houston, Mizuho | Greenhill and Guggenheim in New York, and several valuation teams still had jobs open on January 2, 2027. Small banks hire when they need someone."),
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
            ("Roles open now that do not require an internship", p("We read the requirements line on each posting and checked that it was still open on January 2, 2027.")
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
                 ["\"Preferred\" or \"a plus\"", "Apply anyway", "Amazon's 2027 finance rotational program says an internship is preferred, not required"],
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
                ["17, high school senior", "A real part-time job beats any paid \"finance camp\". Reliability is the first thing employers check. If you message adults you do not know about work, tell a parent first"]])),
            ("Sources", sources((*NACEIN, "offers per 100 students, 2025 survey"), (*MSVEA, "requirements and SIE rule"), (*MSFSR, "equivalent experience, two years customer-facing"), (*FIDYOU, "pay range and program"), (*FIDIS, "requirements and licenses"), (*FIDCS, "no degree or finance background needed"),
                                (*KEYR, "requirements, pay, close date"), (*ZOE, "requirements, pay, close date"), (*FEDR, "requirements and pay"), (*HUNTR, "internship in basic qualifications"), (*AMZ, "internship preferred"), (*KPMG, "12-month rule"), (*SIE, "format, cost, age, validity"), note=CLOSED_NOTE)),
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
        desc="Finance rotational programs for 2027 graduates: length, rotations, pay, GPA and deadlines at 14 employers, including which leadership programs are open now.",
        short="Finance rotational programs hire new graduates into two or three years of planned moves across teams. For 2027 graduates, Huntington and KeyBank close January 8, 2027 and Zoetis closes February 5. Posted base pay on most open ones falls between $61,000 and $90,000. A 3.0 GPA is the usual floor.",
        lede=["Finance rotational programs, also called financial leadership development programs, are the most overlooked good job for seniors who missed banking. You get a salary, a training plan and two to four different desks before you have to pick one. We checked each program on January 2, 2027 and kept only what we could confirm."],
        sections=[
            ("Open now for 2027 graduates", tbl(["Program", "Length and rotations", "Asks for", "Pay", "Closes"], [
                ["<b>Huntington</b> Finance Rotation Analyst, Columbus", "2 years, three 8-month rotations", "Bachelor's, plus an internship or other relevant corporate finance experience. No sponsorship", "Not on our copy", "<b>Jan 8, 2027</b>"],
                ["<b>KeyBank</b> Commercial Bank Rotational Analyst, Cleveland", "2 years, starts July 12, 2027", "Degree by May 2027, 3.3 GPA preferred. No sponsorship", "$75,000 plus $5,000 sign-on", "<b>Jan 8, 2027</b>"],
                ["<b>Zoetis</b> Finance Rotational Program, Parsippany NJ", "3 years, four 9-month rotations", "Degree December 2026 to June 2027, 3.0 GPA preferred", "$61,000 to $85,000", "<b>Feb 5, 2027</b>"],
                ["<b>Citi</b> U.S. Consumer Cards Analyst, Wilmington DE", "2 years, two 12-month rotations", "Graduating December 2026 to June 2027, 3.3 GPA and above", "$90,000 (posted range runs to $155,000)", "No date listed"],
                ["<b>Amazon</b> Finance Rotational Program, Accounting", "2 years, starts August 9, 2027", "Bachelor's in an accounting field, willing to move anywhere in the US. No sponsorship. Internship preferred, not required", "Not on our copy", "No date listed"],
                ["<b>LPL Financial</b> Foundational Analyst Rotational, Corporate Finance, Fort Mill SC and Charlotte", "2 years, three teams", "Graduating December 2026 to May 2027, 3.3 GPA minimum. All majors, finance and accounting preferred", "$29.36 to $48.93 an hour", "No date listed"]])
             + p("Two of these close Friday, January 8, 2027. Do those first.",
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
             + p("Already gone for this cycle: Boston Scientific's 2027 posting is no longer up. Most of the open ones above were posted in November and December, so look again every week this month and do not assume the season ended in the fall.")),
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
                ["December 2026", "21", "Zoetis, Citi and LPL all accept December 2026 degrees. Say you can start early"],
                ["Spring 2027", "21", "Apply to the first table this week, then check the second table every week in January. No internship yet? See " + a("finance-jobs-without-internship", "who hires without one") + ""],
                ["2028", "20", "Get a summer 2027 internship inside a company, since several programs require or want one. Start checking program pages in August 2027"],
                ["2029", "19", "Plan your classes. Caterpillar wants 18 hours of finance courses, and Amazon's program wants an accounting degree"],
                ["2030 and 2031", "17 to 18", "Protect your GPA. A 3.0 floor is common here, and it is easier to keep than to climb back to"]])),
            ("Sources", sources((*HUNTR, "open program"), (*KEYR, "open program"), (*ZOE, "open program"), (*CITIC, "open program"), (*AMZ, "open program"), (*BLUE, "MBA and experience requirement"), (*LPL, "open program"),
                                (*GEA, "structure"), (*GEAB, "2027 pay and GPA"), (*GEV, "structure"), (*LMT, "structure"), (*RTX, "structure"), (*JNJ, "structure"), (*CAT, "structure and requirements"), (*KEYF, "structure"), (*ROCHE, "structure"), (*IBX, "structure and last window"), (*BSX, "removed posting"), note=CLOSED_NOTE)),
        ],
        faqs=[("What is a financial leadership development program?", "A two or three year job for new graduates with planned rotations through a company's finance teams, plus training. FLDP, FMP and FRP are different names for the same idea."),
              ("What GPA do finance rotational programs want?", "3.0 is the most common floor in the programs we checked. KeyBank prefers 3.3, and LPL and Citi's cards program ask for 3.3 and above."),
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
                ["<b>T-Mobile</b> finance, three cities (closed December 31, 2026)", "No", "You needed at least one course left after the internship"],
                ["<b>Regeneron</b> finance, accounting, tax, treasury", "No", "You must be going back to school the next semester"],
                ["<b>Point72 Academy</b> 2027 summer (now full)", "No for class of 2027", "Graduating December 2027 to July 2028"],
                ["<b>BlackRock</b> 2027 summer (now closed)", "No for class of 2027", "Graduating September 2027 to July 2028"],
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
                ["Capri Holdings, summer 2027", "$20 an hour for 32 hours, about $640 a week before tax"],
                ["Greenberg Advisors, a Maryland M&amp;A firm, spring, summer and fall 2027", "$16 an hour, after about six weeks of unpaid training"],
                ["T-Mobile finance, summer 2027 (students only, now closed)", "$27 to $50 an hour"]])
             + p("Unpaid deserves a harder look once you have a degree. The US Department of Labor uses a test of who benefits most from the arrangement. If it is the company, you may legally be an employee who is owed at least minimum wage. The more you do the regular work of the business, the more that question matters.")),
            ("Turn it into a job", ol(
                "<b>Before you accept, ask:</b> \"How many interns from the last two years were hired full time?\" A pause is an answer.",
                "<b>Get the end date in writing</b>, and set a reminder for six weeks before it.",
                "<b>In week two, say you want to stay.</b> You are the only intern who can start full time on Monday. That is your advantage, so use it.",
                "<b>Keep applying elsewhere the whole time.</b> A graduate intern with no offer in month three needs somewhere to go.",
                "<b>Set a limit.</b> One internship after graduation makes sense. A third one is a pattern interviewers will ask about.")
             + p("Conversion does happen. Blue Origin posted a Financial Analyst I job in September 2026 that was open only to its own 2026 interns. The federal government runs two routes: its Recent Graduates Program takes applications within two years of your degree, and Pathways interns can be converted to permanent jobs within 120 days of finishing.")),
            ("Does this apply to you? Check your year", card("21 and graduating in 2027", ["You fit \"recent graduate\" postings, small firms, and full-time jobs. Look at full-time first.", "A paid spring internship before May still counts as a student one. See " + a("off-cycle-finance-internships", "off-cycle internships") + "."])
             + card("20 and graduating in 2028", ["The windows above were written for you. Point72, BlackRock and Ares all named your dates. BlackRock has closed and Point72's class is full, so look for the same window in smaller postings.", "Graduating a semester early, in December 2027? Several windows start that month, so you still fit."])
             + card("19, 18 or 17", ["You have the opposite problem: many postings say junior standing. Look at small firms. Olsen Palmer's spring posting, now closed, took sophomores through seniors.", "Leave your options open by not graduating early just to be done."])),
            ("Summer 2027 openings to check for the window", p("We track these but have not confirmed that each one takes graduates. Find the graduation line before you apply.") + openings(("Other",), text="2027", limit=8)),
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

    # ------------------------------------------------------------ 7. exploding offers
    dict(
        slug="exploding-offer-finance", parent="how-to-get-a-return-offer",
        h1="Exploding offers in finance: more time, better terms, and what reneging costs",
        title="Exploding Offer in Finance: How to Get More Time | M&A Prep",
        desc="Got an exploding offer in finance? What a fair deadline is, emails that ask for more time, what you can negotiate, and what reneging costs under school rules.",
        short="An exploding offer is one that expires very fast; Georgetown defines it as under 48 hours. NACE says one to two weeks is common and less can be undue pressure. Ask for more time in writing the same day, with a date and a reason. Do not accept planning to back out, because schools do punish reneging.",
        lede=["An exploding offer in finance works because you are scared. The firm knows what the market looks like and you do not. This page gives you what counts as normal, the words to ask for more time, and an honest price list for backing out. It is general information, not legal advice."],
        sections=[
            ("What a normal deadline looks like", tbl(["Source", "What it says about time to decide"], [
                ["NACE, the group for college recruiters and career centers", "One to two weeks is common. Less can be undue pressure. For a return offer to a rising senior, some employers give two weeks and some up to two months"],
                ["Georgetown", "Full-time and internship offers cannot expire before two weeks from the written offer. Bonuses cannot either"],
                ["Duke, 2026-27", "Bans exploding offers. Return offers from summer 2026: until November 2, 2026 or two weeks, whichever is later"],
                ["Carnegie Mellon", "Return offers: until October 15 or three weeks, whichever is later"],
                ["WashU", "Summer and fall offers: three weeks or December 1, whichever is later. Spring: March 1 or three weeks"],
                ["Delaware", "Summer and fall offers: three weeks or October 15, whichever is later. Spring: two weeks"]])
             + p("These are rules for employers who recruit through the school. They are not law, and a firm that never uses your career center can ignore them. But many large firms do use it, and your career center can make a phone call you cannot.")),
            ("The first hour after the call", ol(
                "<b>Say thank you, and do not say yes.</b> \"Thank you, I'm really happy to hear that. Could you send it in writing with the deadline?\"",
                "<b>Read the letter for six things:</b> start date, office, group, base pay, signing bonus and when you would have to pay it back, and the response date.",
                "<b>Write to every other firm you are in process with</b> before you do anything else. One line on the deadline is enough. It often speeds them up.",
                "<b>Email your career center</b> if the deadline is under two weeks. Ask if it breaks their policy.",
                "<b>Ask for more time today.</b> A request on day one sounds organized. The same request in the final hour sounds like a stall.")),
            ("Emails that work", mail("Offer for the analyst role: a question on timing", "Hi Marcus,\nThank you again for the offer. I'm excited about the group and I'm taking the decision seriously.\nI have one process that finishes on Friday, January 15. Could I give you my answer by Tuesday, January 19? I'd like to accept knowing I won't look back.\nIf that date doesn't work, please tell me the latest that does.\nThank you,\nElena")
             + mail("An offer deadline and your timeline", "Hi Rachel,\nI've received an offer elsewhere with a deadline of Friday, January 8. Your firm is my first choice, so I wanted to tell you before I respond.\nIs there any chance of finishing my interviews before then? I can be free any time this week.\nThank you,\nElena")
             + mail("My decision on the offer", "Hi Marcus,\nThank you for the offer and for the extra week. I've decided to accept a role at another firm, so I'm declining.\nI enjoyed meeting the team, and I hope we work across from each other one day.\nBest,\nElena")
             + p("<b>Examples.</b> Say \"first choice\" to one firm only, and only if it is true. Never invent a second offer. Bankers talk, and the bluff is easy to call.")),
            ("What you can negotiate", tbl(["Ask", "Chance", "How to put it"], [
                ["More time", "Good", "A date and a reason"],
                ["Start date", "Good", "\"I finish exams May 14. Could I start with the July class?\""],
                ["Office or group", "Fair", "Ask before you sign. After, it is a favor"],
                ["Relocation help", "Fair", "\"Is there a relocation payment for moves over a certain distance?\""],
                ["Signing bonus", "Low at big banks, better at small firms", "Only with a real competing offer"],
                ["Base pay in an analyst class", "Very low", "Everyone in the class is usually paid the same. Ask once, politely, or not at all"]])
             + p("That \"chance\" column is our judgment, not published data. Asking politely one time almost never costs an offer. Asking three times might.")),
            ("What reneging costs", p("Reneging means you accepted, then backed out. These are written school policies, not rumors.")
             + tbl(["School", "What happens"], [
                 ["Georgetown", "Temporary Handshake block and a required meeting. You can lose access to recruiting. No penalty if you signed 12 or more months before the start date"],
                 ["CU Boulder, Leeds", "Letter in your permanent file, immediate Handshake block, both employers told, apology due within 7 days. Exceptions: offers made over 12 months ahead, or a forced signing before October 31 for next summer"],
                 ["Delaware", "Immediate suspension of recruiting privileges. Can become permanent for all career services"],
                 ["UNC Chapel Hill", "Suspended until you meet with staff. For a full-time job, no Handshake or alumni services for up to 12 months after graduation"],
                 ["Rutgers Business School", "Recruiting privileges can be revoked for good. The policy says student conduct action could go as far as expulsion"]])
             + p("The firm's side costs more over time. You will meet those recruiters again, and the group you left will remember your name. The mistake to avoid is accepting \"just in case\" while planning to keep looking.",
                 "If you still have to do it: tell them the day you decide, by phone and then in writing, apologize once, and return any signing bonus the letter says you owe. If a contract or a repayment is involved, ask your school whether it has a student legal office.")),
            ("How much pressure to expect in each year", tbl(["Year", "What usually lands on you", "The move"], [
                ["Junior, 20", "Offers for summer 2027 made this winter. Small firms may want an answer in days", "Ask for two weeks and point to your school's spring policy"],
                ["Senior, 21", "Late full-time offers with short clocks, because your start date is close", "NACE says shorter clocks can be fair when graduation is near. Ask for one week and use all of it"],
                ["Sophomore, 19", "Offers for summer 2028, well over a year early", "Duke tells employers these go against its guidelines, and says it will not hold a sophomore responsible for reneging on one. Check your own school's rule before you sign"],
                ["17 and 18", "Mostly summer and campus jobs", "Get the pay and dates in writing. If you are under 18, show the letter to a parent or guardian before you sign"]])),
            ("Accept, wait or decline: a two-minute test", ul(
                "Would I be glad to start here if nothing else came? If yes, accept and stop looking.",
                "Is the other process at a final round, with a date? If yes, ask for time to that date.",
                "Is the other firm only a hope, with no interview booked? Then you are comparing an offer with nothing. Take the offer seriously.",
                "Did they refuse to give me even three days or put it in writing? That is your best look at how they treat analysts.")
             + p("Coming off a summer internship? Start with " + a("how-to-get-a-return-offer", "how return offers are decided") + ". Not sure about the hours you are signing up for? Read " + a("investment-banking-hours", "investment banking hours") + " and " + a("investment-banking-internship-salary", "intern pay") + ".")),
            ("Sources", sources((*NACEDL, "common deadlines and undue pressure"), (*GTOWN, "two-week rule, 48-hour definition, reneging"), (*DUKE, "ban, November 2 date, sophomore offers"), (*CMU, "deadlines"), (*WASHU, "deadlines"), (*UDEL, "deadlines and reneging"), (*UNC, "reneging"), (*LEEDS, "reneging and exceptions"), (*RBS, "reneging"),
                                note="Checked in December 2026. Schools update these policies each year, and yours may differ, so read your own career center's page. This is general information, not legal advice.")),
        ],
        faqs=[("What is an exploding offer?", "A job or internship offer with a very short deadline, meant to stop you from comparing. Georgetown's policy defines it as an offer that expires in less than 48 hours."),
              ("Can I ask for an extension on a job offer?", "Yes, and firms expect it. Ask the day you get the offer, give one reason and one exact date. They can say no, but a polite request very rarely costs you the offer."),
              ("Can you negotiate a return offer?", "Yes on timing, start date, office and sometimes group. Pay is usually fixed for the whole analyst class at large banks."),
              ("Is reneging on an offer illegal?", "In most cases it is a professional and school problem, not a criminal one. Your letter may include terms such as paying back a signing bonus. Read it, and get real legal help if money is at stake."),
              ("Will other banks find out if I renege?", "They can. Some schools tell both employers, and recruiters move between firms. Assume it will be known.")],
        related=["how-to-get-a-return-offer", "no-return-offer-finance", "investment-banking-internship-salary", "junior-year-finance-internships", "sophomore-finance-internships", "investment-banking-hours", "full-time-investment-banking-recruiting", "superday-guide"],
        cta=("Two processes at once is how you get choices. See what else is open, free.", "Open the tracker", "#recruit")),

    # ------------------------------------------------------------ 8. interview questions
    dict(
        slug="finance-internship-interview-questions", parent="behavioral-interview-questions-finance",
        h1="Finance internship interview questions, with answers",
        title="Finance Internship Interview Questions + Answers | M&A Prep",
        desc="30 finance internship interview questions with answers, sorted by round and by type: banking, trading, corporate finance, audit, wealth and more. Free to use.",
        short="Finance internship interviews usually run a recorded video or recruiter call, then live interviews. Expect three kinds of questions: your story, basic accounting and valuation, and one or two about the specific job. Below are 30 with short answers. JPMorgan gives investment banking applicants 7 days to finish its video, so practice before you apply.",
        lede=["These are the finance internship interview questions that keep coming up, with answers short enough to say out loud. They are sorted by round, then by type of internship. The personal answers are made-up examples."],
        sections=[
            ("What the process looks like at real firms", tbl(["Firm", "First step", "After that"], [
                ["JPMorgan (summer 2028 investment banking)", "Video interview invitation within 48 hours if you advance, 7 days to finish", "Live interviews"],
                ["Goldman Sachs", "Recorded video interview", "Superday with the business area"],
                ["Blackstone", "First-round video interview", "A series of in-person meetings"],
                ["BlackRock", "Recorded assessment due within five days: up to 3 minutes a question, under 15 minutes total", "Live interviews"],
                ["KKR (summer 2028)", "Recorded video", "Behavioral and technical rounds, sometimes a case or model"],
                ["Fidelity", "Resume review, then a recruiter phone call", "Interview"],
                ["PwC audit and tax", "Assessment", "Two back-to-back virtual interviews: one behavioral, one scenario"],
                ["Deloitte", "Varies by role", "Two to three rounds"]])),
            ("Round one: recruiter call or recorded video", qa([
                ("1. Tell me about yourself.", "Ninety seconds: where you started, one thing that turned you toward finance, what you have done about it, why this role now. Example ending: \"That's why I'm here for the credit role and not just any internship.\" More in " + a("tell-me-about-yourself-finance", "this guide") + "."),
                ("2. Why this firm?", "One fact you could not say about a competitor, one person you spoke to, one link to what you want to learn. If your answer works with the firm's name swapped out, start over."),
                ("3. Why finance?", "Point to something you did, not something you admire. \"I ran the budget for my brother's food truck and liked finding out why a busy week still lost money.\""),
                ("4. Tell me about a time you worked on a team.", "Situation, your job, what you did, the result. Spend most of it on what <i>you</i> did."),
                ("5. Tell me about a mistake.", "Pick a real one with a fix that lasted. \"I sent the wrong version of a file. Now I put the date in every file name.\" Perfectionism is not a mistake."),
                ("6. What have you been following in the markets?", "One story: what happened, why it matters, what you think happens next. Know one number.")])),
            ("Round two: accounting and valuation basics", qa([
                ("7. Walk me through the three financial statements.", "The income statement shows profit over a period. The balance sheet shows what a company owns and owes on one day. The cash flow statement explains how cash changed. Net income flows to the top of cash flow and into equity, and ending cash lands on the balance sheet."),
                ("8. Depreciation goes up by $10. What happens? (25% tax rate)", "Pre-tax income falls $10, so net income falls $7.50. On cash flow, add back the $10, so cash rises $2.50. On the balance sheet, cash is up $2.50 and equipment is down $10, so assets fall $7.50. Equity falls $7.50. It balances."),
                ("9. Can a company be profitable and run out of cash?", "Yes. It can sell on credit and not get paid, pile up inventory, buy equipment or repay debt."),
                ("10. What is working capital, and what happens when it goes up?", "In deals it usually means receivables plus inventory minus payables. When it goes up, the business has tied up more cash, so cash flow goes down."),
                ("11. Enterprise value or equity value: what is the difference?", "Equity value is what the shareholders' piece is worth. Enterprise value is the whole operating business, for all investors. A company with $500 million of market value, $200 million of debt and $50 million of cash has an enterprise value of $650 million. See " + a("enterprise-value-vs-equity-value", "the full version") + "."),
                ("12. How do you value a company?", "Three main ways: what similar public companies trade at, what buyers paid in past deals, and a discounted cash flow. Then say which you trust most here and why. " + a("valuation-methods-explained", "Methods explained") + "."),
                ("13. Walk me through a DCF.", "Forecast free cash flow for five to ten years, estimate a value for everything after, discount both back at the cost of capital, and add them up. That gives enterprise value. Subtract net debt to get equity value."),
                ("14. What is WACC? Do one.", "The average return that lenders and shareholders want, weighted by how much each puts in. With 60% equity at 10% and 40% debt at 5% before a 25% tax rate: 6.0% plus 40% of 3.75%, which is 1.5%. Total 7.5%."),
                ("15. When would you not use EV/EBITDA?", "For banks and insurers, where debt is part of the product, so you use price to earnings or price to book. Also for companies with little or no EBITDA.")])),
            ("By type of internship", qa([
                ("16. Investment banking: pitch me a deal you followed.", "Buyer, target, price, multiple if public, why they did it, and one risk. Then your view. Thirty seconds, then stop and let them ask."),
                ("17. Private equity: a fund pays $100 million with $40 million of equity. Five years later it sells for $130 million with $40 million of debt left. How did it do?", "Equity at exit is $90 million. Divided by $40 million, that is 2.25 times the money, or about 17.6% a year for five years."),
                ("18. Sales and trading: rates rise 0.5%. What happens to a bond with a duration of 7?", "Its price falls about 3.5%. Duration times the rate change, with the sign flipped. See " + a("bond-math-interview-questions", "bond math") + "."),
                ("19. Quant: roll a die, and you may re-roll once. You are paid the final number. What is the game worth?", "A single roll is worth 3.5. So keep a 4, 5 or 6 and re-roll a 1, 2 or 3. Half the time you average 5, half the time 3.5. The game is worth 4.25."),
                ("20. Equity research or asset management: pitch me a stock.", "Buy or sell, the price now, two reasons, the event that proves you right, and what would make you wrong. The last part is what separates you. " + a("how-to-pitch-a-stock-interview", "Full template") + "."),
                ("21. Corporate finance: budget was 1,000 units at $10. You sold 900 at $11. Explain the miss.", "Budget $10,000, actual $9,900, so you missed by $100. Volume cost $1,000 (100 fewer units at $10). Price added $900 (900 units at $1 more). Then ask why volume fell. The price rise may be the reason."),
                ("22. Credit or corporate banking: EBITDA is $50 million, debt is $250 million at 9%. Would you lend more?", "Debt is 5.0 times EBITDA. Interest is $22.5 million, so EBITDA covers it about 2.2 times. That is already tight for most banks. Ask how steady the cash flow is and what backs the loan before you say yes."),
                ("23. Accounting: how would you check that inventory is real?", "Go and count some of it. Trace from the list to the shelf to test that it exists, and from the shelf to the list to test that nothing is missing. Then check cost against invoices."),
                ("24. Wealth management: a client calls in a panic after a 10% drop. What do you say?", "Listen first. Ask when they need the money and go back to the plan. Do not promise a recovery. As an intern, say you would bring in the licensed advisor."),
                ("25. Real estate: a building earns $6 million a year. What happens to its value if cap rates go from 5% to 6%?", "Value is income divided by cap rate. It goes from $120 million to $100 million, a drop of about 17%, with the same tenants paying the same rent."),
                ("26. Risk: what does a one-day 95% VaR of $2 million mean?", "On about 1 day in 20, you would expect to lose more than $2 million. It does not say how much more, which is its main weakness.")])),
            ("Final round", qa([
                ("27. Why should we pick you over someone with a higher GPA?", "Name one thing you do better, prove it with one example, and stop."),
                ("28. Are you okay with long hours?", "Say yes only if it is true, then show a time you did it. " + a("are-you-ok-with-long-hours-answer", "Sample answers") + "."),
                ("29. Where else are you interviewing?", "Tell the truth in general terms: \"Two other credit teams. This is the one with the training I want.\" It should all point in one direction."),
                ("30. What questions do you have for me?", "Ask about their work: \"What did your last intern do that made you want them back?\" Never ask something the website answers. " + a("questions-to-ask-interviewer-finance", "More good ones") + ".")])),
            ("How much you are expected to know at your age", tbl(["Your year", "What interviewers forgive", "What they do not"], [
                ["Senior, 21", "Not knowing the firm's own software", "Weak technicals. For full-time roles, be ready for all 30, plus \"why are you still looking?\""],
                ["Junior, 20", "A slow start on a hard brain teaser", "Missing questions 7 to 15, or no reason for this type of finance"],
                ["Sophomore, 19", "Not having taken a valuation class", "Not trying. Know 7 to 13, since summer 2028 banking interviews are already coming"],
                ["Freshman, 18", "Almost everything technical", "No curiosity. Prepare 1 to 6 and one market story"],
                ["High school senior, 17", "Everything technical", "Being late, or a parent answering for you. For a local office job, prepare 1, 4 and 5"]])),
            ("Practice like this, starting tonight", ol(
                "Record question 1 on your phone. Watch it once with the sound off, then once with it on.",
                "Do five technical questions a day without notes. Say them. Reading does not count.",
                "Do not read answers off a screen or use an AI tool during a live or recorded test. Bain bans AI tools in its assessment outright, and interviewers can hear reading.",
                "Get one person to interrupt you halfway through. Real interviewers do.")
             + p("Then go deeper on your type: " + a("investment-banking-interview-questions", "banking") + ", " + a("sales-and-trading-interview-questions", "trading") + ", " + a("equity-research-interview-questions", "research") + " or " + a("accounting-interview-questions", "accounting") + ".")),
            ("Sources", sources((*JPMLA, "video timing"), (*GSP, "video and Superday"), (*BXS, "interview steps"), (*BKFAQ, "assessment format"), (*BKJOB, "five-day limit"), (*KKRF, "interview steps"), (*FIDIN, "interview steps"), (*PWCR, "assessment and interviews"), (*DELR, "number of rounds"), (*BAIND, "AI rule"))),
        ],
        faqs=[("What questions are asked in a finance internship interview?", "Your story, why this firm, a team example, a mistake, then basics: the three statements, how depreciation flows through them, and how to value a company. Most add one question about the exact job."),
              ("How do I prepare for a finance internship interview with no experience?", "Prepare three true stories from work, class or sports, learn questions 7 to 13, and follow one market story for a week. Freshmen and sophomores are judged more on curiosity than on models."),
              ("How technical are finance internship interviews?", "Banking, private equity and quant roles are the most technical. Corporate finance, audit and wealth management lean on behavior and basic accounting."),
              ("How long is a finance internship interview?", "It varies by firm. BlackRock's recorded assessment is under 15 minutes in total. A Superday is several interviews in one day.")],
        related=["behavioral-interview-questions-finance", "investment-banking-interview-questions", "accounting-interview-questions", "tell-me-about-yourself-finance", "superday-guide", "brain-teasers-finance-interviews", "how-to-pitch-a-stock-interview", "finance-internship-resume"],
        cta=("Reading answers is not practice. Say them to a mock interviewer, free.", "Try a mock interview", "#interview")),

    # ------------------------------------------------------------ 9. resume
    dict(
        slug="finance-internship-resume", parent="investment-banking-resume",
        h1="Finance internship resume: what to put on it at 17 to 21",
        title="Finance Internship Resume, Age 17 to 21: Examples | M&A Prep",
        desc="Finance internship resume help by age, 17 to 21: what goes on the page with no experience, one internship or two, before and after bullets, and GPA rules.",
        short="A finance internship resume is one page: education with graduation month and GPA, experience with numbers, activities, skills. With no internship, a paid job, a club role and one project fill it. Put your GPA on if it is 3.0 or higher, or if the posting asks. List simulations under certifications, never under experience.",
        lede=["A finance internship resume gets a short look, sometimes from software first. Blackstone says an AI tool helps with its first review. So the page has to be plain, honest and easy to scan. Here is what goes on it at each age, including when you have nothing yet."],
        sections=[
            ("The rules that do not change", tbl(["Item", "Do this", "Why"], [
                ["Length", "One page", "You are a student. Two pages reads as padding"],
                ["Graduation", "Month and year, like May 2028", "Blackstone's 2027 postings require it. Every firm sorts by it"],
                ["GPA", "Two decimals, as your transcript shows it", "Blackstone asks for it. Leaving it off makes people guess low"],
                ["Order", "Education, experience, activities, skills", "Recruiters look in the same places every time"],
                ["Format", "Plain text, no photo, no columns, no skill bars, saved as PDF", "Screening software trips on design"],
                ["Bullets", "Verb, what you did, a number, the result", "Numbers stop the eye"],
                ["Cover letter", "Check each firm", "Evercore requires one. Blackstone says it does not need one"]])),
            ("What goes on the page at each age", card("17: high school senior", ["Education: high school, expected graduation, GPA, one or two hard classes.", "A part-time job, babysitting, a family business or a team. All count.", "One club or volunteer role with a number in it.", "Skills: Excel, languages. Skip the \"objective\" line."], tag="College class of 2031")
             + card("18: freshman", ["College goes on top. High school stays, one line.", "No college GPA until your first grades post. Do not make one up. Write the SAT or ACT only if it helps you.", "Add the finance or investing club you joined, and what you did there."], tag="Class of 2030")
             + card("19: sophomore", ["Drop most of high school. One strong award can stay.", "One finance line is enough: a small internship, a stock pitch, a club analyst role.", "Get this version finished now. Summer 2028 banking applications are open or opening."], tag="Class of 2029")
             + card("20: junior", ["High school is gone.", "Last summer's job goes first, with three or four bullets.", "Add relevant coursework only if it shows something your jobs do not, like financial modeling or intermediate accounting."], tag="Class of 2028")
             + card("21: senior", ["Your best internship gets half the experience section. Older jobs shrink to one or two bullets.", "Finished in December? Write \"Available now\". It is an advantage.", "Passed the SIE? Put it in certifications."], tag="Class of 2027")
             + p("Miami University's career office gives a similar cutoff: high school details are not needed after sophomore year.")),
            ("With nothing, one internship, or two", tbl(["You have", "Fill the page with", "Leave off"], [
                ["<b>No internship</b>", "One paid job (4 bullets), one leadership role (3), one finance project (3), certifications", "A list of 15 clubs you attended once"],
                ["<b>One internship</b>", "The internship (4 to 5), a second job or research role (2 to 3), one club role (2)", "Duties every intern has, like \"attended meetings\""],
                ["<b>Two internships</b>", "The more relevant one first if dates allow, 4 bullets each. One activity", "Anything from high school, and your third club"]])
             + p("No internship and no idea where to start? See " + a("finance-jobs-without-internship", "finance jobs without an internship") + " and " + a("no-internship-junior-year-finance", "junior year with no internship") + ".")),
            ("Before and after bullets", p("These are made-up examples. Copy the shape, not the numbers.")
             + tbl(["Before", "After"], [
                 ["Worked as a cashier", "Handled about 120 sales a shift and balanced a $1,500 drawer nightly, with no shortage over $5 in eight months"],
                 ["Helped with the club budget", "Built a $9,000 budget in Excel for a 60-person club, and cut event costs 15% by rebidding two vendors"],
                 ["Responsible for research on companies", "Screened 85 local HVAC companies by size and owner age, and found 11 that the partner agreed to call"],
                 ["Assisted with financial analysis", "Compared monthly actuals with budget for four stores, and traced a $12,000 gap to double-booked freight"],
                 ["Participated in stock pitch competition", "Pitched a sell on a restaurant chain to three judges. Placed 2nd of 14 teams"]])
             + p("If you do not have a number, count something: people, files, hours, dollars, calls. If you truly cannot, name the output. Never guess a number you could not defend in an interview.")),
            ("GPA: when to show it", tbl(["Your GPA", "What to do", "Where it stands"], [
                ["3.6 or higher", "Show it", "JPMorgan's minimum for summer 2028 investment banking is 3.6"],
                ["3.4 to 3.59", "Show it", "Morgan Stanley's 2027 investment banking minimum was 3.4. Citi prefers 3.5 for 2028"],
                ["3.0 to 3.39", "Show it", "KeyBank's 2027 Denver internship asks for 3.3. Wintrust's 2027 one, now closed, asked for 3.0"],
                ["Below 3.0", "Leave it off unless the posting asks. If it asks, give it honestly", "Aim for firms that do not list a cutoff. Add a major GPA if it is better, and label it"]])
             + p("Never round 3.46 to 3.5. Firms check transcripts, and a wrong GPA can end an offer after you have signed it.")),
            ("Simulations, search funds and other gray areas", ul(
                "<b>Forage job simulations.</b> Forage itself says not to put them under internships or job experience. Use certifications or activities. JPMorganChase says doing one does not affect its hiring decisions, so think of it as practice.",
                "<b>Search fund internships.</b> Real work, so it goes under experience. Name the fund, say remote and part-time if it was, and describe what you did. Do not call it private equity or claim you closed a deal. See " + a("search-fund-internship", "search fund internships") + ".",
                "<b>Unpaid or family work.</b> Fine to list. Give the true title. \"CFO, family landscaping business\" at 18 gets a laugh, not a call.",
                "<b>Student fund.</b> Say the real size and what you owned: \"Covered two industrial stocks in a $40,000 student fund.\"",
                "<b>AI help.</b> Use it to fix grammar. If you cannot explain a bullet for two minutes, delete it."))
            ,
            ("A simulation line and a search fund line you can copy", card("Certifications (example)", body="Bank of America Investment Banking Job Simulation, Forage, December 2026. Self-paced: built a financial summary from a 10-K and a SWOT analysis of a streaming company.")
             + card("Experience (example)", items=["<b>Harbor Street Capital, Search Fund Intern</b> (remote, 12 hours a week), January to May 2027", "Researched 140 owner-led pest control companies in three states and wrote first-contact emails for the searcher", "Summarized financials for four companies that sent numbers. One reached the letter of intent stage before the seller withdrew"])
             + p("The fund is invented. Notice that it admits the deal did not close. That makes the rest easier to believe.")),
            ("Check it in five minutes", ol(
                "Read it out loud. Fix every line you stumble on.",
                "Cover everything but the bold text. Does it still tell your story?",
                "Point at each number and say where it came from.",
                "Copy the PDF into a plain text file. If the order is scrambled, simplify the layout.",
                "Send it to one person who will be blunt, then stop editing and apply.")
             + p("Applying to banks? The " + a("investment-banking-resume", "investment banking resume guide") + " goes line by line, and " + a("walk-me-through-your-resume", "walk me through your resume") + " covers what happens when they ask about it.")),
            ("Sources", sources((*BXCA, "graduation date, GPA and AI screening tool"), (*BXS, "no cover letter needed"), (*EVRF, "cover letter required"), (*JPMLA, "3.6 minimum"), (*MS27, "3.4 minimum"), (*CITI28, "3.5 preferred"), (*KEYC, "3.3"), (*WTFC, "3.0"),
                                (*MIAMI, "when to drop high school details"), (*FORB, "not under experience"), (*ARIZ, "how to list a simulation"), (*BOFSIM, "the simulation in the example"), (*JPMFOR, "Forage does not affect hiring"))),
        ],
        faqs=[("What should a finance internship resume look like with no experience?", "One page: education, one paid job with numbers, one club or leadership role, one finance project, and skills. A cash register job with real figures beats a vague finance title."),
              ("Should I put my GPA on my resume?", "Yes if it is 3.0 or higher, or if the posting asks. Below that, leave it off unless asked, and never round up."),
              ("Can I put a Forage simulation on my resume?", "Yes, under certifications or activities. Forage says not to list it as an internship or job, and calling it one will come apart in an interview."),
              ("Should I include high school on a college resume?", "Freshman year, yes. Sophomore year, only something impressive. After that, no."),
              ("Do finance internships need a cover letter?", "Some do. Evercore requires one for campus roles, while Blackstone says it is not necessary. Follow the posting.")],
        related=["investment-banking-resume", "investment-banking-cover-letter", "walk-me-through-your-resume", "finance-internships-for-freshmen", "search-fund-internship", "finance-jobs-without-internship", "finance-internship-interview-questions", "junior-year-finance-internships"],
        cta=("Resume done? Find somewhere to send it, with dates. Free.", "See what's open", "#recruit")),
]

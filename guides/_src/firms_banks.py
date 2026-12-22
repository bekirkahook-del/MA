#!/usr/bin/env python3
"""Bank and advisory firm internship guides (Dec 22, 2026): Goldman, JPMorgan, Morgan Stanley, Bank of America,
Citi, Wells Fargo, Evercore, Lazard, Jefferies. Every date and pay figure was checked on the page listed in Sources.
Built by career_build.py. Defines GUIDES only."""
from careerkit import a, card, mail, ol, openings, p, problem, qa, script_block, sources, tbl, ul  # noqa: F401

# ---------------------------------------------------------------- sources
GS_STU = ("Goldman Sachs: students page", "https://www.goldmansachs.com/careers/students")
GS_2028 = ("Goldman Sachs: 2028 Summer Analyst Program", "https://www.goldmansachs.com/careers/students/programs-and-internships/americas/2028-summer-analyst-program")
GS_PREP = ("Goldman Sachs: how to prepare", "https://www.goldmansachs.com/careers/students/prepare")
GS_ST = ("Goldman Sachs: 2027 New York sales and trading posting", "https://higher.gs.com/roles/155539")
GS_ENG = ("Goldman Sachs: 2027 New York engineering posting", "https://higher.gs.com/roles/171564?type=students")
GS_NA = ("Goldman Sachs: 2027 New York engineering New Analyst posting", "https://higher.gs.com/roles/171569")
GS_CTRL = ("Goldman Sachs: 2027 Dallas controllers posting", "https://higher.gs.com/roles/164003")
GS_AUD = ("Goldman Sachs: 2027 Dallas technology audit posting", "https://higher.gs.com/roles/170724")
GS_TAX = ("Goldman Sachs: 2027 Wilmington tax and trust posting", "https://higher.gs.com/roles/155814")
GS_ELS = ("Goldman Sachs: Emerging Leaders Series", "https://www.goldmansachs.com/careers/students/programs-and-internships/americas/emerging-leaders-series")
GS_POS = ("Goldman Sachs: Possibilities Series", "https://www.goldmansachs.com/careers/students/programs-and-internships/americas/possibilities-series")
FORTUNE = ("Fortune, June 2026", "https://fortune.com/2026/06/08/exclusive-goldman-sachs-intern-acceptance-rate-falls-below-1-for-third-straight-year/")
UC_GS = ("University of Chicago: Goldman Sachs page", "https://careeradvancement.uchicago.edu/careers-in/finance/finance-goldman-sachs-company-page/")
UC_ALL = ("University of Chicago: finance employer timelines", "https://careeradvancement.uchicago.edu/careers-in/finance/finance-meet-top-employers/")
UC_JPM = ("University of Chicago: J.P. Morgan page", "https://careeradvancement.uchicago.edu/careers-in/finance/finance-jp-morgan-chase-company-page/")
UC_MS = ("University of Chicago: Morgan Stanley page", "https://careeradvancement.uchicago.edu/careers-in/finance/finance-morgan-stanley-company-page/")
UC_EVR = ("University of Chicago: Evercore page", "https://careeradvancement.uchicago.edu/careers-in/finance/finance-evercore-company-page/")
EFC = ("eFinancialCareers: bank acceptance rates", "https://www.efinancialcareers.com/news/bank-acceptance-rate")
JOB = "https://jpmc.fa.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1001/job/"
JPM_FAQ = ("JPMorganChase: hiring FAQs", "https://www.jpmorganchase.com/careers/how-we-hire/faqs")
JPM_IB = ("JPMorganChase: Investment Banking Summer Analyst", "https://www.jpmorganchase.com/careers/explore-opportunities/programs/investment-banking-summer-analyst")
JPM_LA = ("USA.jobs copy of the 2028 Los Angeles posting", "https://www.usa.jobs/jobs/846529038-2028-global-investment-banking-summer-analyst-program-los-angeles")
JPM_RISK = ("JPMorganChase: 2027 Market Risk Emerging Talent", JOB + "210811859")
JPM_SALES = ("JPMorganChase: 2027 Market Sales Emerging Talent", JOB + "210811687")
JPM_DCM = ("JPMorganChase: 2027 Latin American DCM Emerging Talent", JOB + "210811409")
JPM_BIZ = ("JPMorganChase: 2027 Business Transformation internship", JOB + "210812061")
JPM_TAX = ("JPMorganChase: 2027 Corporate Tax internship", JOB + "210812023")
JPM_QR = ("JPMorganChase: 2027 Quantitative Research, Markets", JOB + "210774038")
JPM_PB = ("JPMorganChase: 2027 US Private Bank full-time analyst", JOB + "210763421")
JPM_CLDP = ("JPMorganChase: 2027 Chase Leadership Development, winter cohort", JOB + "210810495")
JPM_BTB = ("JPMorganChase: Building The Business Challenge", "https://jpmc.recsolu.com/app/collect/event/tHlLW9UDVjkeG8hyvOFycQ")
MS_BOARD = ("Morgan Stanley: campus job board", "https://morganstanley.tal.net/candidate/jobboard/vacancy/1/adv/")
MS_IB27 = ("AnitaB.org copy of the 2027 US investment banking posting", "https://jobs.anitab.org/companies/morgan-stanley/jobs/64372993-2027-investment-banking-summer-analyst-program-united-states")
MS_WM27 = ("Zing copy of the 2027 wealth management posting", "https://www.zing.com/jobdetails?jobIdHash=08a53b2fddb41b263572bf2b6b1a1b8e")
MS_PMIN = ("Morgan Stanley: Parametric operations intern, Minneapolis", "https://morganstanley.tal.net/vx/lang-en-GB/mobile-0/brand-2/candidate/so/pm/1/pl/1/opp/22502-Parametric-2027-Investment-Operations-Intern-Minneapolis/en-GB")
MS_PATL = ("Morgan Stanley: Parametric operations intern, Alpharetta", "https://morganstanley.tal.net/vx/lang-en-GB/mobile-0/brand-2/candidate/so/pm/1/pl/1/opp/21934-Parametric-2027-Investment-Operations-Intern-Parametric-Alpharetta-GA/en-GB")
MS_EI = ("Morgan Stanley: 2026 Early Insights", "https://morganstanley.tal.net/vx/mobile-0/brand-2/candidate/so/pm/1/pl/2/opp/22166-Morgan-Stanley-2026-Early-Insights-Program/en-GB")
MS_PWM = ("Morgan Stanley: Denver private wealth intern posting", "https://morganstanley.eightfold.ai/careers/job/549801919001")
BAC_APP = ("Bank of America: application process", "https://careers.bankofamerica.com/en-us/students/application-process")
BAC_CE = ("Bank of America: the campus experience page", "https://careers.bankofamerica.com/en-us/students/campus-experience")
BAC_27 = ("Bank of America: a closed 2027 posting with the application limits", "https://bankcampuscareers.tal.net/vx/mobile-0/brand-4/candidate/so/pm/1/pl/1/opp/14420-Quantitative-Data-Analytics-Summer-Analyst-Program-2027/en-GB")
BAC_SL = ("Bank of America: Student Leaders", "https://about.bankofamerica.com/en/making-an-impact/student-leaders")
BAC_BI = ("Business Insider, June 2026", "https://www.businessinsider.com/bank-of-america-summer-interns-wall-street-ai-2026-6")
BAC_NR = ("Bank of America newsroom, June 2026", "https://newsroom.bankofamerica.com/content/newsroom/press-releases/2026/06/bofa-to-welcome-nearly-4000-summer-interns-and-campus-recruits")
BAC_FIB = ("Forage: Bank of America investment banking simulation", "https://www.theforage.com/simulations/bank-of-america/investment-banking-bwp7")
BAC_FST = ("Forage: Bank of America sales and trading simulation", "https://www.theforage.com/simulations/bank-of-america/sales-and-trading-analyst-i5jo")
CW = "https://citi.wd5.myworkdayjobs.com/en-US/2/job/"
C_NY = ("Citi: 2028 New York investment banking posting", "https://jobs.citi.com/job/new-york/banking-investment-banking-summer-analyst-new-york-us-2028/287/104042601824")
C_CHI = ("Citi: 2028 Chicago posting", CW + "Chicago-Illinois-United-States/Banking---Investment-Banking--Summer-Analyst--Chicago---US--2028_261012451")
C_HOU = ("Citi: 2028 Houston posting", CW + "Houston-Texas-United-States/Banking---Investment-Banking--Summer-Analyst--Houston---US--2028_261012454")
C_LA = ("Citi: 2028 Los Angeles posting", CW + "Los-Angeles-California-United-States/Banking---Investment-Banking--Summer-Analyst--Los-Angeles---US--2028_261012373")
C_BOS = ("Citi: 2028 Boston technology software posting", CW + "Boston-Massachusetts-United-States/Banking---Investment-Banking--Summer-Analyst--Boston-Technology-Software---US--2028_261012368")
C_SFT = ("Citi: 2028 San Francisco technology posting", CW + "San-Francisco-California-United-States/Banking---Investment-Banking--Summer-Analyst--San-Francisco-Technology---US--2028_261012380")
C_SFH = ("Citi: 2028 San Francisco healthcare posting", CW + "San-Francisco-California-United-States/Banking---Investment-Banking--Summer-Analyst--San-Francisco-Healthcare---US--2028_261012378")
C_LAT = ("Citi: 2028 LatAm investment banking posting", CW + "New-York-New-York-United-States/Banking---Investment-Banking---LatAm-Summer-Analyst--New-York-City---US--2028_261012453")
C_FT = ("Citi: 2027 Houston investment banking full-time posting", CW + "Houston-Texas-United-States/Banking---Investment-Banking--Full-Time-Analyst--Houston---US-2027_26978694")
C_AUD = ("Citi: 2027 internal audit summer posting, Dallas area", CW + "Irving-Texas-United-States/Functions---Internal-Audit--Summer-Analyst--Dallas---USA--2027_26951372")
C_CWIL = ("Citi: 2027 Consumer Cards summer posting, Wilmington", CW + "Wilmington-Delaware-United-States/US-Consumer-Cards-Summer-Analyst--Wilmington--DE---USA-2026_261006863")
C_CFT = ("Citi: 2027 Consumer Cards full-time posting, Wilmington", CW + "Wilmington-Delaware-United-States/US-Consumer-Cards---Full-Time-Analyst--Wilmington--DE---USA--2027_261005759")
C_PRE = ("Citi: pre-internship programs", "https://jobs.citi.com/early-career-programs-pre-internships")
C_ST = ("Citi: 2027 New York sales and trading posting (closed)", CW + "Markets---Sales-and-Trading--Summer-Analyst--New-York-City---US--2027_25928736")
WF_NY = ("Wells Fargo: 2028 New York and Charlotte posting", "https://www.wellsfargojobs.com/en/jobs/r-588577/2028-investment-banking-summer-internship-early-careers/")
WF_CA = ("Wells Fargo: 2028 California posting", "https://www.wellsfargojobs.com/en/jobs/r-588587/2028-investment-banking-summer-internship-early-careers-california/")
WF_CHI = ("Wells Fargo: 2028 Chicago and DC posting", "https://wf.wd1.myworkdayjobs.com/en-US/WellsFargoJobs/job/WASHINGTON-DC/XMLNAME-2028-Investment-Banking-Summer-Internship---Early-Careers--Chicago-DC-_R-588594-1")
WF_PROC = ("Wells Fargo: early careers application process", "https://www.wellsfargojobs.com/en/early-careers/application-process/")
WF_CB = ("Built In copy of the 2027 commercial banking posting", "https://builtin.com/job/2027-commercial-banking-summer-internship-early-careers/9968062")
WF_CORP = ("Career.com copy of the 2027 corporate banking posting", "https://www.career.com/job/wells-fargo/2027-summer-internship-early-careers-corporate-banking/j202601022245082794170")
E_FAQ = ("Evercore: careers FAQs", "https://www.evercore.com/careers/faqs/")
E_ECM = ("Evercore: 2028 Equity Capital Markets posting (closed)", "https://evercore.tal.net/vx/mobile-0/appcentre-ext/brand-4/candidate/so/pm/1/pl/2/opp/3257-2028-Capital-Markets-Advisory-Equity-Capital-Markets-Summer-Analyst-Program-New-York/en-GB")
E_US = ("Evercore: US student programs", "https://www.evercore.com/careers/students-graduates/students-graduates-u-s/")
E_BRD = ("Evercore: student job board", "https://evercore.tal.net/vx/mobile-0/appcentre-ext/brand-4/candidate/jobboard/vacancy/2/adv/")
E_EXP = ("Evercore: experienced job board", "https://evercore.tal.net/vx/mobile-0/appcentre-ext/brand-4/candidate/jobboard/vacancy/3/adv/")
E_ISI = ("Simplify copy of the 2027 Evercore ISI research posting", "https://simplify.jobs/p/5ff922d8-903b-4a58-93ef-0751bd51ab11/Equity-Research-Intern")
LZ = "https://icbpjb.fa.ocs.oraclecloud.com/hcmUI/CandidateExperience/en/sites/lazardstudentcareers/job/"
L_GEN = ("Lazard: 2028 New York M&A and restructuring generalist", LZ + "6768")
L_RX = ("Lazard: 2028 New York restructuring and liability management", LZ + "6757")
L_SHA = ("Lazard: 2028 New York shareholder advisory", LZ + "6764")
L_CHI = ("Lazard: 2028 Chicago healthcare", LZ + "6766")
L_SFH = ("Lazard: 2028 San Francisco healthcare", LZ + "6762")
L_BOS = ("Lazard: 2028 Boston technology", LZ + "6750")
L_PCA = ("Lazard: 2028 private capital advisory", LZ + "6801")
L_AM = ("JobLeads copy of the 2027 Lazard Asset Management posting", "https://www.jobleads.com/us/job/2027-emerging-markets-equity-research-summer-internship--new-york--e1bb15569dc8493954bcc2cb21b7c7ce9")
JF = "https://jefferies.tal.net/vx/mobile-0/appcentre-ext/brand-4/candidate/so/pm/1/pl/2/opp/"
J_BRD = ("Jefferies: student job board", "https://jefferies.tal.net/vx/mobile-0/appcentre-ext/brand-4/candidate/jobboard/vacancy/2/adv/")
J_FI = ("Jefferies: 2028 fixed income sales and trading, New York", JF + "2059-2028-Fixed-Income-Sales-Trading-Summer-Analyst-New-York/en-GB")
J_EQ = ("Jefferies: 2028 equity sales and trading, New York", JF + "2061-2028-Equity-Sales-Trading-Summer-Analyst-New-York/en-GB")
J_Q28 = ("Jefferies: 2028 equity quantitative summer analyst, New York", JF + "2060-2028-Equity-Sales-Trading-Quantitative-Summer-Analyst-New-York/en-GB")
J_Q27 = ("Jefferies: 2027 equity quantitative summer analyst, New York", JF + "2069-2027-Equity-Sales-Trading-Quantitative-Summer-Analyst-New-York/en-GB")
J_PITCH = ("Jefferies: class of 2029 stock pitch competition", JF + "2064-Class-of-2029-US-Equity-Research-Stock-Pitch-Competition/en-GB")
J_TAX = ("Jefferies: 2027 tax accounting internship", JF + "2066-2027-Tax-Accounting-Internship-New-York/en-GB")
J_TECH = ("Jefferies: 2027 technology internship", JF + "2065-2027-Technology-Summer-Internship-New-York-and-Jersey-City/en-GB")
J_FT = ("Jefferies: 2027 Investment Banking Analyst, Houston, February start", "https://jefferies.tal.net/vx/lang-en-GB/mobile-0/appcentre-1/brand-4/candidate/so/pm/1/pl/2/opp/1858-2027-Investment-Banking-Analyst-Houston-Energy-Group-February-Start/en-GB")
NACE = ("NACE 2026 internship report", "https://www.naceweb.org/research/reports/2026/2026-nace-internship-and-co-op-report-and-dashboard")


def link(src, text):
    """In-text link to one of the source pages above."""
    return f'<a href="{src[1]}" rel="noopener">{text}</a>'


GUIDES = [
    # ================================================================ Goldman Sachs
    dict(
        slug="goldman-sachs-internship",
        parent="goldman-sachs-investment-banking-interview",
        h1="Goldman Sachs internship: four applications, and fewer than 1 in 100 get in",
        title="Goldman Sachs Internship 2028: Dates, Pay, Odds | M&A Prep",
        desc="Goldman Sachs internship facts: 2028 applications open January 1, 2027, four applications per student, $110,000 annualized pay, under 1% acceptance.",
        short="The Goldman Sachs internship for summer 2028 opens January 1, 2027 for select businesses. You may apply to up to four roles. Fewer than 1% of applicants were accepted for summer 2026. New York trading and engineering roles list at least $110,000 a year, about $2,115 a week before tax.",
        lede=["Most people who want a Goldman Sachs internship will not get one, including plenty with great grades. So plan for two things at once: make four strong, different applications here, and apply to other banks the same week.",
              "If you are a sophomore, this is the busiest month of your recruiting life. The window opens in days."],
        sections=[
            ("The facts, with a date on each one",
             card("January 1, 2027", ["Goldman says applications for <b>select businesses</b> open that day for summer 2028. Not every division has to open at once, so check again through January.", "If you graduate between about December 2028 and June 2029, this is your cycle."], tag="Opens")
             + tbl(["Question", "Answer"], [
                 ["Acceptance rate", "Under 1% for summer 2026, the third year in a row. Summer 2025: more than 360,000 applicants, 0.7% accepted (Fortune)"],
                 ["Class size", "About 2,500 interns worldwide"],
                 ["How many roles can I pick?", "Up to four, in any mix of business and location"],
                 ["Length", "9 to 10 weeks"],
                 ["Who it is for", "Usually students in the summer before their last year of college"],
                 ["Pay, New York, summer 2027 postings", "Sales and trading $110,000 annualized. Engineering $110,000 to $115,000. That is about $2,115 to $2,212 a week"],
                 ["GPA minimum", "Not published"],
                 ["Deadline", "Not published yet. Goldman reviews all season, so early beats late"]])),
            ("How to spend four applications",
             p("Four copies of the same bet is the common mistake. Each application is read by a business that wants to know why it, and not just why Goldman. Here is one way to split them. This is an example, not a rule from the firm.")
             + tbl(["Slot", "Example pick", "Why it earns a slot"], [
                 ["1. The one you want", "Investment banking, New York", "Your real first choice. Do not water it down"],
                 ["2. Same work, other city", "Investment banking, Houston or San Francisco", "Only if you have a true reason to live there"],
                 ["3. A cousin", "Asset and wealth management", "Uses the same company knowledge on a different team"],
                 ["4. The one people skip", "Controllers, risk or internal audit in Dallas or Salt Lake City", "Real finance work and a real Goldman badge"]])
             + p("Write one sentence per slot that would be false for the other three. If you cannot, drop the slot. " + a("why-investment-banking-answer", "Our why investment banking guide") + " shows how specific that sentence needs to be.")),
            ("What to do with your year, 17 to 21",
             tbl(["You are", "Goldman today", "Do this"], [
                 ["<b>17, high school senior</b>", "We found no high school internship on Goldman's student pages", "Pick a college with a student investment fund or finance club. See " + a("high-school-finance-internships", "what high schoolers can really apply for")],
                 ["<b>18, freshman</b>", "The Possibilities Series is for first-years. The spring 2026 edition is closed. The University of Chicago expects the next one, for the class of 2030, this winter", "Check the page every Monday in January and February. Have a one-page resume ready"],
                 ["<b>19, sophomore</b>", "Your summer 2028 application opens January 1. The Emerging Leaders Series for your class is closed", "Finish your resume before New Year's Eve. Apply in the first week"],
                 ["<b>20, junior</b>", "No undergraduate investment banking job was left on the site for summer 2027. Other divisions still show postings (next section)", "Apply to those now, then use the other banks as your main plan"],
                 ["<b>21, senior</b>", "New Analyst postings for 2027 graduates are live in engineering. The University of Chicago says full-time hiring is mainly for middle and back office roles", "If banking is the goal, " + a("full-time-investment-banking-recruiting", "full-time recruiting") + " at smaller firms is the better use of your week"]])),
            ("Juniors: the summer 2027 roles Goldman still had posted",
             p("We looked at Goldman's own job site on December 22, 2026. The only investment banking summer jobs left were for graduate-level Summer Associates and quantitative strategists. These undergraduate roles were still taking applications:")
             + ul(link(GS_ST, "Sales and trading, New York") + ", $110,000 annualized",
                  link(GS_CTRL, "Controllers") + ", Dallas and Salt Lake City. No pay listed",
                  link(GS_AUD, "Internal audit, technology") + ", Dallas",
                  link(GS_TAX, "Wealth management, tax and trust services") + ", Wilmington",
                  "Quantitative strategists in New York, Dallas, Salt Lake City and West Palm Beach",
                  "Engineering in New York, Dallas, Salt Lake City, Bellevue and Albany")
             + p("A live posting does not promise open seats. Still, you have four slots and nothing to lose. A summer in controllers with a strong review is also a better story next fall than no summer at all.")),
            ("The process, and how to handle the recorded interview",
             ol("<b>Resume and application.</b> You can use the same resume for all four, but answer each form on its own.",
                "<b>HireVue.</b> You record answers to set questions. Engineering applicants do a technical test first.",
                "<b>Superday.</b> Several live interviews, usually back to back. See " + a("superday-guide", "how a superday works") + ".")
             + script_block("Sample HireVue answer: a time you made a mistake", "\"I ran the budget for our club's fall conference and I booked the room before I had the ticket numbers. We sold 60 tickets for a 150-person room and lost about $400. I told the board the same day and showed them the numbers. Then I wrote a one-page rule that nobody signs a contract until half the tickets are sold. In the spring we used it and made $900. I still send that page to whoever runs the event.\"")
             + p("It is made up, but notice what it does: a small real number, no excuse, and a fix that lasted. Record yourself on your phone. If it runs past 90 seconds, cut the setup.")),
            ("Open and upcoming right now", p("Goldman does not post most dates early. When January 1 comes, trust its site over any list, including this one.") + openings(firm="goldman", text="^(?!.*Pittsburgh)")),
            ("Sources", sources(
                (*GS_STU, "January 1 opening date"), (*GS_2028, "length and who can apply"), (*GS_PREP, "four applications, HireVue, Superday"),
                (*FORTUNE, "acceptance rate and class size"), (*GS_ST, "New York trading pay"), (*GS_ENG, "New York engineering pay"), GS_CTRL, GS_AUD, GS_TAX,
                (*GS_NA, "full-time engineering roles for 2027 graduates"), GS_ELS, GS_POS, (*UC_GS, "a university page, not Goldman: full-time notes and program timing"))),
        ],
        faqs=[
            ("What is the Goldman Sachs internship acceptance rate?", "Under 1% for summer 2026, for the third straight year, according to Fortune. For summer 2025 it was 0.7% of more than 360,000 applicants. That is about 7 offers for every 1,000 people."),
            ("When do Goldman Sachs summer 2028 applications open?", "January 1, 2027 for select businesses, according to Goldman's student page. Closing dates were not posted when we checked on December 22, 2026."),
            ("How much do Goldman Sachs interns get paid?", "The 2027 New York sales and trading posting lists $110,000 annualized. Engineering lists $110,000 to $115,000. For 10 weeks at $110,000 that is about $21,150 before tax. Many other postings do not list pay."),
            ("Does Goldman Sachs have a GPA requirement?", "Goldman does not publish a minimum on the pages we checked. With fewer than 1 in 100 accepted, assume a low GPA needs a strong reason and strong experience next to it."),
            ("Can freshmen or sophomores intern at Goldman Sachs?", "The Summer Analyst program is usually for the summer before your last year. Freshmen have the Possibilities Series, a short program and not a summer job. Sophomores apply now for the summer after junior year."),
        ],
        related=["goldman-sachs-investment-banking-interview", "jpmorgan-internship", "morgan-stanley-internship", "superday-guide", "sophomore-finance-internships", "junior-year-finance-internships", "investment-banking-internship-salary"],
        cta=("Goldman's second step is a recorded interview. Practice answering out loud and get feedback, free.", "Practice interview questions", "#interview"),
    ),
    # ================================================================ JPMorgan
    dict(
        slug="jpmorgan-internship",
        parent="jpmorgan-investment-banking-interview",
        h1="JPMorgan internship: some postings stay open for less than a week",
        title="JPMorgan Internship 2027 and 2028: Dates, Pay | M&A Prep",
        desc="JPMorgan internship guide: the 2028 Los Angeles posting lasted six days. See what is open now for sophomores, juniors and seniors, plus pay and odds.",
        short="The JPMorgan internship moves fast. The 2028 Los Angeles banking posting went up December 1 and closed by December 7, 2026. A university calendar expects other cities on December 28. Banking pays $110,000 annualized, about $2,115 a week. In 2025, 0.7% of 630,000 applicants got in.",
        lede=["If you want a JPMorgan internship, the skill that matters this month is being ready early. You cannot write a resume in the time some of these postings stay up.",
              "The good news is buried on the bank's own job site: there are summer 2027 roles for sophomores, and one full-time program for seniors that closes on New Year's Eve. Both are below."],
        sections=[
            ("Closing soon: what JPMorgan has open for students today",
             p("Checked on JPMorgan's job site on December 22, 2026. Dates are the last safe day in Eastern time. Four of these end on New Year's Eve, so do them this week.")
             + tbl(["Role", "Who can apply", "Pay as posted", "Last safe day"], [
                 [link(JPM_SALES, "Market Sales, Emerging Talent") + ", New York, summer 2027", "Graduating December 2028 to June 2029", "$100,000 annualized", "<b>December 31, 2026</b>"],
                 [link(JPM_RISK, "Market Risk, Emerging Talent") + ", New York, summer 2027", "Same", "$100,000 annualized", "<b>December 31, 2026</b>"],
                 [link(JPM_DCM, "Latin American debt capital markets, Emerging Talent") + ", New York, summer 2027", "Same, and fluent in English and Spanish", "$100,000 annualized", "<b>December 31, 2026</b>"],
                 [link(JPM_PB, "US Private Bank full-time analyst") + ", many cities", "Graduating December 2026 to June 2027", "$100,000 to $110,000", "<b>December 31, 2026</b>"],
                 [link(JPM_CLDP, "Chase Leadership Development, full-time") + ", New York and Columbus", "Graduated December 2024 to December 2026", "$80,000 in New York", "January 21, 2027"],
                 [link(JPM_QR, "Quantitative Research, Markets") + ", summer 2027", "Graduating December 2027 to August 2028", "$110,000 annualized", "January 23, 2027"],
                 [link(JPM_TAX, "Corporate Tax") + ", Jersey City, Columbus, Chicago, summer 2027", "Accounting or tax major or minor, graduating 2027 to 2029", "$38.46 an hour in Jersey City, $34.61 in Chicago", "February 27, 2027"],
                 [link(JPM_BIZ, "Business Transformation") + ", Columbus, summer 2027", "Any student working on a bachelor's degree", "Not listed", "February 27, 2027"]])
             + p("The Emerging Talent, tax and Private Bank postings say no visa sponsorship, and that includes help with OPT or CPT. Read that section before you apply.")),
            ("Investment banking for summer 2028: the dates that matter",
             card("Monday, December 28, 2026", ["The University of Chicago's employer calendar expects JPMorgan's 2028 internships outside Houston to open around this day.", "JPMorgan has not confirmed it. The bank's own site showed no 2028 banking posting on December 22.", "Last year's cycle opened December 31, 2025. So start checking on the 28th, every morning."], tag="Expected, not official")
             + ul("<b>Los Angeles 2028:</b> posted December 1, listed as apply before December 7. Closed.",
                  "<b>Houston 2028:</b> already closed, per the University of Chicago.",
                  "<b>Requirements on the Los Angeles posting:</b> 3.6 GPA minimum and graduation from December 2028 to June 2029. You do not need a finance major.",
                  "<b>Length:</b> nine weeks, starting with five days of orientation and class.",
                  "<b>Cities offered for summer 2027:</b> New York, San Francisco, Chicago, Los Angeles, Houston, Dallas and Boston.")),
            ("The 48-hour drill",
             p("On the Los Angeles posting, people who moved forward got a HireVue link within 48 hours and had 7 days to finish it. Once you submit, you cannot edit. So do the slow parts before the posting exists.")
             + tbl(["When", "Do this"], [
                 ["Evening 1", "Final one-page PDF resume. Ask two people to read it for typos"],
                 ["Evening 1", "Save your transcript, GPA to two decimals and your exact graduation month in one note"],
                 ["Evening 2", "Pick your cities and groups. JPMorgan suggests <b>no more than three</b> summer applications in total"],
                 ["Evening 2", "Record three answers: why this group, a team conflict, a deal or market story you followed"],
                 ["Posting day", "Read the requirements first. Apply that day. Check the form twice, because fixing it means withdrawing"],
                 ["Within 7 days", "Do the HireVue in a quiet room with your phone off. Earlier is better, since the class fills as they go"]])
             + script_block("Sample: why this group, in 40 seconds", "\"I'm applying to Mid-Cap in Los Angeles. I grew up around my aunt's packaging company, which has about 80 workers, and I watched her try to sell it with no idea what it was worth. Those owners sell once in their life. I'd like to be on the team that gets that right. I have also read three of your recent mid-cap deals, and in two of them the seller was a family.\"")
             + p("That is an example. Swap in your own reason and only name deals you have read. " + a("walk-me-through-your-resume", "Walk me through your resume") + " is the other answer to have ready.")),
            ("By age: where JPMorgan fits",
             card("21, senior", ["The Private Bank program above is the real opening. It takes 2027 graduates and closes December 31.", "The University of Chicago says JPMorgan's other full-time hiring for 2027 graduates ran last summer and was mainly for middle and back office roles."], tag="Graduating 2027")
             + card("20, junior", ["Summer 2027 banking opened a year ago and is mostly filled. Be honest with yourself about that.", "What still helps: Quantitative Research if you code and like math, Corporate Tax if you study accounting, Business Transformation in Columbus for any major."], tag="Graduating 2028")
             + card("19, sophomore", ["You have two jobs. Apply to an Emerging Talent role for <b>this coming</b> summer, and to banking for summer 2028.", "Also look at " + link(JPM_BTB, "Building The Business Challenge") + ", a case contest in Delaware, April 14 to 16, 2027. It feeds the 2028 corporate and consumer banking programs."], tag="Graduating 2029")
             + card("18, freshman", ["Business Transformation asks only that you are working on a bachelor's degree, so you can apply. It says college athletes are a plus.", "Your banking cycle is about a year away. Use " + a("finance-internships-for-freshmen", "our freshman list") + " for this summer."], tag="Graduating 2030")
             + card("17, high school senior", ["JPMorgan runs The Fellowship Initiative through nonprofits in some cities. It is a college and career program, not an internship.", "The free banking simulation takes 3 to 4 hours. The bank says it does not count for or against you."], tag="Starting college 2027")),
            ("Pay in plain numbers",
             p("$110,000 annualized does not mean $110,000. Divide by 52: about $2,115 a week before tax. Over nine weeks that is about $19,000. The $100,000 Emerging Talent roles work out to about $1,923 a week. Corporate Tax in Jersey City at $38.46 an hour is about $1,538 for a 40-hour week. Our " + a("investment-banking-internship-salary", "internship salary guide") + " compares banks.")),
            ("Open and upcoming right now", openings(firm="jp ?morgan")),
            ("Sources", sources(
                JPM_SALES, JPM_RISK, JPM_DCM, JPM_PB, JPM_CLDP, JPM_QR, JPM_TAX, JPM_BIZ,
                (*JPM_LA, "a job-board copy: dates, GPA, pay, HireVue timing"), (*UC_ALL, "a university page: December 28 estimate and Houston closed"),
                (*UC_JPM, "a university page: last year's opening and full-time notes"), (*JPM_FAQ, "three-application advice, no edits"), (*JPM_IB, "nine weeks, training, Forage note"),
                (*EFC, "0.7% acceptance, quoting Financial News"),
                ("Tulane University copy of the 2027 banking posting", "https://careerengagement.tulane.edu/jobs/jpmorganchase-2027-global-investment-banking-summer-analyst-program/", "cities"),
                ("Wofford College copy of the simulation listing", "https://careercenter.wofford.edu/experiences/investment-banking-2/", "3 to 4 hours"),
                ("JPMorganChase: The Fellowship Initiative", "https://www.jpmorganchase.com/newsroom/stories/building-a-stronger-more-inclusive-economy-by-investing-in-young-people"), JPM_BTB)),
        ],
        faqs=[
            ("What is the JPMorgan internship acceptance rate?", "About 0.7% in 2025: 630,000 applicants for 4,100 intern roles worldwide, as reported by eFinancialCareers from Financial News. Two years earlier it was 2.8%. The bank does not publish a rate for each division."),
            ("When does the JPMorgan summer 2028 application open?", "Los Angeles and Houston banking have already closed. The University of Chicago expects other locations around December 28, 2026. JPMorgan has not confirmed a date, so check its site daily from then."),
            ("What GPA do you need for JPMorgan?", "The 2028 Los Angeles investment banking posting asks for at least 3.6 out of 4.0. Many other roles do not list a number."),
            ("How many JPMorgan internships can I apply to?", "The bank recommends no more than three for the summer. It is advice in the FAQ, not a hard block. For Los Angeles banking, only one application per person was considered."),
            ("Can sophomores intern at JPMorgan?", "Yes. The 2027 Emerging Talent roles in New York are for people graduating December 2028 to June 2029, which is most current sophomores. Three of them close December 31, 2026."),
        ],
        related=["jpmorgan-investment-banking-interview", "goldman-sachs-internship", "citi-internship", "walk-me-through-your-resume", "sophomore-finance-internships", "full-time-investment-banking-recruiting", "wealth-management-internship", "sales-and-trading-internship"],
        cta=("JPMorgan postings can vanish in days. Get an email when a tracked one opens, free.", "Track my applications", "#recruit"),
    ),
    # ================================================================ Morgan Stanley
    dict(
        slug="morgan-stanley-internship",
        parent="morgan-stanley-investment-banking-interview",
        h1="Morgan Stanley internship: how to use three slots, three offices and three groups",
        title="Morgan Stanley Internship 2028: Dates, GPA, Pay | M&A Prep",
        desc="Morgan Stanley internship guide: no 2028 date yet, but last year opened January 1. GPA 3.4 minimum, $52.89 an hour, 0.5% acceptance. What to do now.",
        short="Morgan Stanley has not announced a date for its summer 2028 internship. Last year's US banking window ran January 1 to February 15, 2026, with a 3.4 GPA minimum and pay of $52.89 an hour, about $2,116 for 40 hours. The acceptance rate was 0.5% in 2025.",
        lede=["A Morgan Stanley internship application is a ranking exercise. For summer 2027 the bank let banking applicants rank up to three offices and three groups. People who rank at random sound random in the interview.",
              "This page helps you rank on purpose, and tells you what is open while you wait for the 2028 date."],
        sections=[
            ("What we know, and what nobody knows yet",
             tbl(["Fact", "Status"], [
                 ["Summer 2028 opening date", "<b>Not announced.</b> No 2028 US role was on the bank's campus board on December 22, 2026"],
                 ["Last cycle, as a guide", "2027 US investment banking: January 1 to February 15, 2026, reviewed as people applied"],
                 ["GPA", "3.4 minimum for 2027 banking. 3.5 for 2027 wealth management"],
                 ["Pay", "$52.89 an hour for both of those"],
                 ["Banking offices last cycle", "New York, Houston, Menlo Park, San Francisco"],
                 ["Application limit, Americas", "Nine: up to three intern, three off-cycle and three full-time"],
                 ["Acceptance rate", "2.1% in 2023, 0.4% in 2024, 0.5% in 2025, as reported by eFinancialCareers"]])
             + p("The two 2027 postings are closed, so we read job-board copies of them. Expect 2028 to look similar, but do not bet a deadline on it. Treat <b>January 1, 2027</b> as the first day to check.")),
            ("Start with seniors: what is left at 21",
             p("Not much here, and it is better to hear that now. The University of Chicago's page says Morgan Stanley's full-time hiring for 2027 graduates happened in summer 2026 and was mainly for middle and back office roles. The US campus board had no undergraduate full-time role on December 22. The one New York off-cycle role is for doctoral students.",
               "Your better moves: smaller banks that hire when a deal team is short, and " + a("off-cycle-finance-internships", "off-cycle roles") + ". If you interned anywhere, " + a("finance-jobs-without-internship", "jobs that do not need a big-bank summer") + " is worth ten minutes too.")),
            ("Juniors and sophomores: one summer 2027 role you can still get",
             card("Parametric investment operations intern", [
                 "Parametric is part of Morgan Stanley Investment Management. It builds custom stock and bond portfolios.",
                 "<b>Who:</b> finance, accounting, economics, math, data and similar majors with at least <b>two years of college done</b> by the start. That fits juniors and current sophomores.",
                 "<b>When:</b> June 1 to August 13, 2027.",
                 "<b>Pay:</b> $28.50 an hour, about $1,140 a week. No housing help.",
                 "<b>Where:</b> " + link(MS_PMIN, "Minneapolis") + " and " + link(MS_PATL, "Alpharetta, Georgia") + ". The board also lists Seattle and Boston.",
                 "Resumes are read as they come in, and the posting does not name a closing date. Apply this week."], tag="Open December 22, 2026")
             + p("The work is matching trades, fixing breaks and handling corporate actions. It is not glamorous. It teaches you how money moves, which many first-year analysts cannot explain, and you finish with a project you present to leaders.")
             + p("Juniors aiming at banking should know the 2027 class was hired from applications sent almost a year ago. See " + a("no-internship-junior-year-finance", "what to do with no junior internship") + " for the full backup plan.")),
            ("Build your ranking before the form opens",
             p("Sophomores, do this over break. Fill in one line per group. If you cannot fill the last column, that group is not on your list yet.")
             + tbl(["Rank", "Group (example)", "Office (example)", "Your proof, in one line"], [
                 ["1", "Healthcare", "New York", "Two years in a hospital billing office; can explain why drug companies buy smaller ones"],
                 ["2", "Technology", "Menlo Park", "Took computer science; followed one software deal from rumor to close"],
                 ["3", "Mergers and acquisitions", "New York", "Built a merger model for a club pitch"]])
             + script_block("Sample: why did you rank that group first?", "\"I ranked healthcare first because I already know the customer. I worked two summers in a hospital billing office, so I have seen how one insurance rule changes what a hospital buys. When a device company gets sold, I can guess what the buyer is worried about. Technology is second because I like it, but I'd be learning it from zero.\"")
             + p("The last line is the trick. Saying why number two is number two makes number one sound true. For picking between groups, start with " + a("sales-and-trading-internship", "trading") + " versus banking, since those are different days.")),
            ("If you are 17 or 18",
             ul("<b>Freshman:</b> the Early Insights event on November 2 and 5, 2026 was for sophomores. It was two online sessions. If it repeats, the next one is fall 2027, when you will be one. Put a reminder in your phone for September.",
                "<b>Freshman, this summer:</b> local wealth offices sometimes hire. One private wealth intern posting in Denver paid $20 an hour. That is a branch job, not the national program, and it still counts as experience.",
                "<b>High school senior:</b> we found no Morgan Stanley internship for high school students. Take the hardest math you can handle and learn to read one company's yearly report.",
                "<b>Writing to an adviser's office under 18?</b> Use email, copy a parent or teacher, and do not meet anyone alone.")),
            ("Interview steps",
             p("The wealth management posting required a HireVue, due two days after the application closed. Banking interviews follow the usual path of a recorded or phone round and then a superday. Exact rounds are not published. Practice the technical side with our " + a("morgan-stanley-investment-banking-interview", "Morgan Stanley interview guide") + ".")),
            ("Open and upcoming right now", openings(firm="morgan stanley")),
            ("Sources", sources(
                (*MS_BOARD, "application limits and what was live on December 22"), (*MS_IB27, "a job-board copy: window, GPA, pay, offices, ranking"), (*MS_WM27, "a job-board copy: GPA, pay, HireVue"),
                (*EFC, "acceptance rates"), (*UC_MS, "a university page: 2028 date still to be announced, full-time notes"), MS_PMIN, MS_PATL, (*MS_EI, "sophomore event"), (*MS_PWM, "$20 an hour branch role"))),
        ],
        faqs=[
            ("When does the Morgan Stanley summer 2028 internship open?", "No date is posted. The 2027 US banking application opened January 1, 2026 and closed February 15, 2026. The University of Chicago also lists 2028 as to be announced."),
            ("How hard is it to get a Morgan Stanley internship?", "Reported acceptance was 0.5% in 2025, or about 1 in 200. That is slightly easier than 2024 and much harder than 2023, when it was 2.1%."),
            ("How much do Morgan Stanley interns make?", "The 2027 investment banking and wealth management postings listed $52.89 an hour, about $2,116 for a 40-hour week. Parametric operations interns get $28.50 an hour. A Denver wealth office role paid $20."),
            ("What GPA does Morgan Stanley require?", "3.4 for 2027 US investment banking and 3.5 for 2027 wealth management, according to copies of the postings. The 2028 numbers are not out."),
            ("How many Morgan Stanley roles can I apply to?", "In the Americas, up to nine in total: three internships, three off-cycle roles and three full-time roles."),
        ],
        related=["morgan-stanley-investment-banking-interview", "goldman-sachs-internship", "wealth-management-internship", "asset-management-internship", "off-cycle-finance-internships", "no-internship-junior-year-finance", "investment-banking-recruiting-sophomore-year"],
        cta=("Get an email the day a tracked Morgan Stanley program opens, and keep every deadline in one list. Free.", "Track my applications", "#recruit"),
    ),
    # ================================================================ Bank of America
    dict(
        slug="bank-of-america-internship",
        parent="bank-of-america-investment-banking-interview",
        h1="Bank of America internship: two opening months, January and July",
        title="Bank of America Internship: Dates, Odds, Limits | M&A Prep",
        desc="Bank of America internship guide: banking, markets and wealth open in January, other teams in July. Three applications, 0.8% odds, plus a freshman program.",
        short="The Bank of America internship opens in January for banking, markets and wealth, and in July for technology, risk, audit and finance. About 240,000 people applied for fewer than 2,000 spots in summer 2026, roughly 0.8%. You can have three active US applications. Pay for banking interns is not published.",
        lede=["Most guides tell you a Bank of America internship opens in January. That is half true. The bank hires in two waves, and the July wave is easy to miss.",
              "Freshmen get something too: a paid summer program that is taking applications right now, until February 15, 2027."],
        sections=[
            ("Find your month",
             card("January: check from January 1, 2027", ["Global Banking, Global Markets and Wealth Management open for summer 2028.", "The bank says January but does not give the day. Sophomores, this one is yours."], tag="Wave one")
             + card("July 2027", ["Technology, operations, regional banking strategy, enterprise credit, payments, the CFO group, audit, human resources and risk.", "If January goes badly, this is a second chance at the same bank."], tag="Wave two")
             + card("September 2027", ["Full-time programs launch. The bank says full-time jobs are posted when a business needs people."], tag="Full-time")
             + p("The first 2028 posting has already come and gone. An energy banking role in Houston was up in the fall, and its link was dead when we checked on December 22, 2026.")),
            ("Bank of America by the numbers",
             tbl(["Question", "Answer"], [
                 ["Acceptance rate, summer 2026", "About 240,000 applied for fewer than 2,000 internships, roughly 0.8% (Business Insider)"],
                 ["Total 2026 class", "Nearly 4,000 summer interns and full-time graduates together, from more than 500 colleges"],
                 ["Length", "10 weeks, 40 hours a week, paid"],
                 ["Banking intern pay", "Not published on the bank's pages. Ignore any site that gives an exact number with no link"],
                 ["GPA", "Varies by posting. Two closed 2027 programs, quantitative analytics and technology, preferred 3.5"],
                 ["In the office", "At least three days a week"],
                 ["Visa sponsorship", "Depends on the role, so read each posting"]])),
            ("The three-application rule, and why you will read other numbers",
             p("The bank's own pages do not agree with each other. Here is what each one says:")
             + ul("The application page: up to <b>three active</b> applications to US and Canada programs.",
                  "Summer 2027 postings: up to <b>eight</b> worldwide per season, of which <b>three</b> can be in the US and Canada.",
                  "The campus experience page: one office and one division a year.")
             + p("Plan on three in the US, and follow the rule printed on the posting you are applying to. A simple way to split them (an example, not advice from the bank): your top division in January, a backup city or division in January, and one kept back for July.")
             + script_block("Sample: why markets and not banking?", "\"I like finding out fast if I was wrong. In a class project I tracked how bond prices moved around four inflation reports. I guessed right on two and wrong on two, and I learned more from the wrong ones because I had written down my reasons. A banker waits months to see if the call was good. I want the daily scorecard.\"")
             + p("The recorded interview is where this bank will ask it. Our " + a("why-sales-and-trading-answer", "why sales and trading") + " guide has the banking version to compare.")),
            ("Freshmen: Student Leaders is open until February 15, 2027",
             p("Student Leaders is Bank of America's program for people about to start sophomore year of college. You work at a nonprofit, not at the bank. It is still paid, serious, and rare for a first-year.")
             + ul("<b>Apply:</b> December 14, 2026 to February 15, 2027, 11:59 pm Eastern.",
                  "<b>When:</b> seven weeks in June and July 2027, plus a three-day summit.",
                  "<b>Pay:</b> $18 an hour, or your local minimum wage if that is higher.",
                  "<b>Rules:</b> at least 18, finished high school in the last 24 months, 3.0 college GPA, allowed to work in the US.")
             + p("<b>Current high school students cannot apply for 2027.</b> Older articles may still say they can. If you are 17, note it for next year and use " + a("high-school-finance-internships", "the high school list") + " this summer.")
             + script_block("Sample answer: tell us about something you changed in your community", "\"Our food pantry closed at 4 and most parents work until 5. I asked the director for one late evening a week and she said they had no volunteers. I signed up eleven people from my dorm on a shared sheet, and we now run Thursdays until 7. About 30 families come who could not before.\"")),
            ("From HS senior to college senior",
             ol("<b>17.</b> No program here yet. Learn how a bank makes money: it borrows at one rate and lends at a higher one. Everything else builds on that.",
                "<b>18.</b> Student Leaders by February 15. Then try the free simulations: banking takes 4 to 5 hours, trading 3 to 4. They are practice. They are not internships, so list them under skills.",
                "<b>19.</b> January is your window for summer 2028. Resume done by December 31. Apply in the first days, because the bank reads applications as they come.",
                "<b>20.</b> On December 22 the bank's campus board had no summer 2027 role for US undergraduates. The honest plan is another firm for summer 2027 and Bank of America's September 2027 full-time list. Being turned down for the summer does not block you: the bank says you can apply again for full-time the next year. " + a("junior-year-finance-internships", "Start with what juniors can still get") + ".",
                "<b>21.</b> The bank calls internships its main path into full-time programs, and no US undergraduate full-time role was on the board in December. Check it monthly, and look hard at " + a("finance-rotational-programs", "rotational programs") + " elsewhere.")),
            ("The hiring steps",
             p("Online application, then a recorded video if your role uses one, then interviews online or in person, then an offer. Applications are read on a rolling basis. Practice the later rounds with our " + a("bank-of-america-investment-banking-interview", "Bank of America interview guide") + ".")),
            ("Open and upcoming right now", openings(firm="bank of america", text="^(?!.*Energy \\(Houston\\))")),
            ("Sources", sources(
                (*BAC_APP, "January, July and September timing, limits, steps, hours"), (*BAC_CE, "one office and one division a year, and applying again for full-time"), (*BAC_27, "eight worldwide and three in the US and Canada; 3.5 GPA preferred"),
                (*BAC_BI, "240,000 applicants and roughly 0.8%"), (*BAC_NR, "nearly 4,000 people from more than 500 colleges"), (*BAC_SL, "every Student Leaders fact"), BAC_FIB, BAC_FST)),
        ],
        faqs=[
            ("What is the Bank of America internship acceptance rate?", "Roughly 0.8% for summer 2026. Business Insider reported about 240,000 applicants for fewer than 2,000 internships."),
            ("When do Bank of America 2028 internships open?", "In January 2027 for Global Banking, Global Markets and Wealth Management. The bank does not name the day. Technology, risk, audit and other groups open in July."),
            ("How much does a Bank of America intern make?", "The bank does not publish intern pay for banking on the pages we checked. The one figure it does publish is $18 an hour for Student Leaders, who work at nonprofits."),
            ("Is Bank of America Student Leaders for high school students?", "Not for 2027. You must be 18 or older, already out of high school, and heading into sophomore year of college."),
            ("Can I apply to more than one Bank of America internship?", "Yes, up to three active applications for US and Canada programs. Some pages mention different limits, so follow the one on your posting."),
        ],
        related=["bank-of-america-investment-banking-interview", "wells-fargo-internship", "citi-internship", "sales-and-trading-internship", "finance-internships-for-freshmen", "risk-management-internship", "finance-rotational-programs", "junior-year-finance-internships"],
        cta=("Two waves, two sets of deadlines. Put both in one tracker and get reminded, free.", "Build my deadline list", "#recruit"),
    ),
    # ================================================================ Citi
    dict(
        slug="citi-internship",
        parent="citi-investment-banking-interview",
        h1="Citi internship: one application covers every New York banking group",
        title="Citi Internship 2028: Deadline Feb 1, Pay, GPA | M&A Prep",
        desc="Citi internship guide: 2028 investment banking closes February 1, 2027 in all six US cities. $110,000 pay, 3.5 GPA preferred, plus freshman programs.",
        short="The Citi internship deadline for summer 2028 investment banking is February 1, 2027. New York, Chicago, Houston, Los Angeles, San Francisco and Boston are all open now at $110,000 annualized, about $2,115 a week. Citi prefers a 3.5 GPA. It does not publish an acceptance rate.",
        lede=["A Citi internship in New York banking takes one application, and that single form puts you in front of the industry teams, M&amp;A, stock deals and bond deals.",
              "The catch: since everyone fills in the same form, your reason for wanting a group has to do all the work."],
        sections=[
            ("Open now for sophomores: every US banking posting, one deadline",
             card("Closes February 1, 2027", ["All of these went up in the first days of December.", "Citi calls February 1 the <b>anticipated</b> close, so do not plan on using the last day.", "For students graduating December 2028 to June 2029."], tag="Summer 2028")
             + tbl(["Office", "Team", "Pay"], [
                 [link(C_NY, "New York"), "All groups in one application: industry coverage, M&amp;A, equity and debt capital markets", "$110,000"],
                 [link(C_LAT, "New York, LatAm"), "Latin America banking. A separate LatAm capital markets posting is open too", "$110,000"],
                 [link(C_CHI, "Chicago"), "Investment banking", "$110,000"],
                 [link(C_HOU, "Houston"), "Investment banking", "$110,000"],
                 [link(C_LA, "Los Angeles"), "Investment banking", "$110,000"],
                 ["San Francisco", "Two postings: " + link(C_SFT, "technology") + " and " + link(C_SFH, "healthcare"), "$110,000"],
                 [link(C_BOS, "Boston"), "Technology software", "$110,000"]])
             + p("Pay is a yearly rate. Over the 10-week program that is about $21,150 before tax. The first week and a half is training. The preferred GPA is 3.5 or higher. Preferred is not required, but a lower number needs help from the rest of your resume.")),
            ("Try it: which Citi team gets the call?",
             p("Interviewers like to check that you know what each group does. This one covers two of them. The numbers are made up.")
             + problem("Stock or bonds?", "A company needs $500M for a new factory. Its stock trades at 20 times earnings. It can borrow at 6% and pays 25% tax. Which costs shareholders less in year one, and which Citi team would lead it?",
                       [("Yearly interest", "$500M x 6%", "$30M"), ("After tax", "$30M x (1 - 25%)", "$22.5M"),
                        ("Cost of debt after tax", "$22.5M / $500M", "4.5%"), ("Earnings new shares are owed", "$500M / 20", "$25M"),
                        ("Cost of stock", "$25M / $500M", "5.0%")],
                       "Debt is a little cheaper at 4.5% against 5.0%, so debt capital markets leads. Then add the part people forget: if the company already owes a lot, the safer answer can flip to stock, and equity capital markets gets the call.")
             + script_block("Sample: which group do you want, and why?", "\"Debt capital markets. In my corporate finance class we rebuilt the debt schedule of a grocery chain, and I got hooked on one question: why did they borrow for seven years and not ten? I like that the answer is part math and part mood of the market that week. I'd be happy in industrials too, because those companies borrow the most often.\"")),
            ("Citi's early programs, by class year",
             tbl(["Program", "For", "When to apply", "What it is"], [
                 ["<b>Freshman Discovery</b>", "Freshmen, any major", "Late March to early April", "Three days online in May"],
                 ["<b>Early Identification</b>", "Sophomores", "February, for the March start", "Three weeks online, two to three hours a day. Pick up to two business lines. Citi calls it a direct route to its internships"],
                 ["<b>D1 Athlete Development</b>", "First-years and sophomores on a Division 1 team, managers included", "March to April", "Runs June to August"]])
             + p("A resume is required for all of them, even as a freshman. Build it with " + a("finance-internship-resume", "our resume guide") + ". If you are <b>17</b> and still in high school, none of these are open to you yet. Being ready for Freshman Discovery next spring is a good goal.")),
            ("Juniors: what is left for summer 2027",
             p("New York trading for summer 2027 closed on November 6, 2026. We found no summer 2027 undergraduate banking role on Citi's US job site on December 22. These were still taking applications:")
             + ul(link(C_CWIL, "Consumer Cards summer analyst, Wilmington") + ". Posted December 15. $90,000 annualized, 10 weeks, graduating December 2027 to June 2028. Jacksonville and New York versions were still showing too.",
                  link(C_AUD, "Internal audit summer analyst, Dallas area") + ". $75,000 annualized, 3.3 GPA preferred, no visa sponsorship. Its expected close date has passed, but the form was still live.")
             + p("Cards is a real business with a profit and loss you can explain in interviews. If you want a deal job after college, spend the summer learning how the card unit makes money, then say it out loud in " + a("full-time-investment-banking-recruiting", "full-time interviews") + ".")),
            ("Seniors: a full-time banking job that was still live",
             card("Investment Banking Full Time Analyst, Houston, 2027", ["Graduating December 2026 to June 2027. GPA 3.5 or higher. $110,000.", "Posted in late November. The expected close date was December 4, yet it still accepted applications on December 22.", "Do not wait on this one. " + link(C_FT, "Apply tonight") + "."], tag="Full-time")
             + p("A " + link(C_CFT, "Consumer Cards full-time analyst role in Wilmington") + " for the same graduation dates was also live past its expected close. For most Citi analysts, though, the way in is the summer: the bank says its best summer analysts often come back.")),
            ("Open and upcoming right now", p("If this list still says expected for 2028, it is behind. The banking postings at the top of this page were live on December 22.") + openings(firm="^citi$", text="^(?!.*(2027 (Markets|IB)|Freshman Discovery))")),
            ("Sources", sources(
                (*C_NY, "deadline, pay, GPA, groups, training"), C_CHI, C_HOU, C_LA, C_SFT, C_SFH, C_BOS, C_LAT, (*C_PRE, "freshman, sophomore and athlete programs"),
                C_CWIL, C_AUD, C_FT, C_CFT, (*C_ST, "closing date"))),
        ],
        faqs=[
            ("When is the Citi 2028 summer analyst deadline?", "February 1, 2027 is the anticipated close for the US investment banking postings we checked, including New York, Chicago, Houston, Los Angeles, San Francisco and Boston."),
            ("What is the Citi internship acceptance rate?", "Citi does not publish one, and we found no reliable source for it. Be careful with sites that give an exact percentage and no link."),
            ("How much do Citi interns get paid?", "The 2028 investment banking postings list $110,000 annualized, about $2,115 a week. Consumer Cards 2027 lists $90,000, about $1,731 a week. Internal audit lists $75,000."),
            ("Does Citi have a program for freshmen?", "Yes. Freshman Discovery is a three-day online program in May, open to all majors. Applications run from late March to early April."),
            ("What GPA do you need for Citi?", "Investment banking prefers 3.5 or higher for 2028. The closed 2027 trading posting asked for 3.3."),
            ("What is the Citi interview process?", "The 2028 postings do not describe the rounds. Prepare a clear answer for why your group, plus basic accounting and valuation. Our " + a("citi-investment-banking-interview", "Citi interview guide") + " has the questions."),
        ],
        related=["citi-investment-banking-interview", "jpmorgan-internship", "bank-of-america-internship", "wells-fargo-internship", "finance-internships-for-freshmen", "sophomore-finance-internships", "corporate-banking-internship", "finance-internship-resume"],
        cta=("One Citi form, one answer to why this group. Practice it until it sounds like you.", "Practice my answers", "#interview"),
    ),
    # ================================================================ Wells Fargo
    dict(
        slug="wells-fargo-internship",
        parent="wells-fargo-investment-banking-interview",
        h1="Wells Fargo internship: closes January 24, and it wants work experience",
        title="Wells Fargo Internship 2028: Due Jan 24, Pay | M&A Prep",
        desc="Wells Fargo internship guide: 2028 investment banking ends January 24, 2027. $2,115 a week or $53 an hour by city, and six months of experience required.",
        short="The Wells Fargo internship in investment banking for summer 2028 ends January 24, 2027, and may come down early. New York, Charlotte, Chicago and DC pay $2,115 a week. San Francisco and Los Angeles pay $53 an hour. You need six months of work, training, military or school experience.",
        lede=["Two things make a Wells Fargo internship different. It asks for experience in writing, and it pays Californians by the hour.",
              "Neither should scare you off. The experience rule is easier to meet than it looks, and the pay comes out almost the same."],
        sections=[
            ("Pick a posting before January 24, 2027",
             card("Last day: January 24, 2027", ["Every posting below opened December 1, 2026.", "Wells Fargo warns that a posting can close early if enough people apply. Aim for the first week of January."], tag="Summer 2028")
             + tbl(["Posting", "Pay", "Teams named there"], [
                 [link(WF_NY, "New York and Charlotte"), "$2,115 a week in both", "15 industry and product groups"],
                 [link(WF_CHI, "Chicago and Washington, DC"), "$2,115 a week in both", "Chicago: industrials and mid-cap. DC: real estate, gaming, lodging and leisure"],
                 [link(WF_CA, "San Francisco and Los Angeles"), "$53.00 an hour in both", "San Francisco: healthcare, technology and media, M&amp;A. Los Angeles: mid-cap and private equity clients"],
                 ["Houston", "Closed", "Energy and power. It opened in late October, a month before the rest"]])
             + p("All of them run 10 weeks and want a graduation date of December 2028 or May to June 2029. None offers visa sponsorship, now or later. <b>Charlotte paying the same as New York is the quiet bargain here</b>, because rent is not the same.")),
            ("Weekly or hourly: work out your real summer pay",
             problem("San Francisco against New York", "One friend interns in New York at $2,115 a week. Another is in San Francisco at $53 an hour. Both work 10 weeks. What does each earn before tax if the hourly intern is paid for 40 hours? What if it is 50 hours at the same rate?",
                     [("New York", "$2,115 x 10", "$21,150"), ("San Francisco, 40 hours", "$53 x 40 x 10", "$21,200"), ("Gap", "$21,200 - $21,150", "$50"),
                      ("San Francisco, 50 hours", "$53 x 50 x 10", "$26,500")],
                     "At 40 hours the two jobs pay the same. Past that, hourly pay can pull ahead. The posting does not explain how extra hours are paid, so ask the recruiter once you have an offer: \"How is overtime handled for California interns?\"")),
            ("The six-month rule: count what you already have",
             p("The posting requires at least six months of work experience, or the same amount gained through work, training, military service or education. You do not need a past finance job. You need to show the months clearly. These are examples:")
             + tbl(["What you did", "How to write it"], [
                 ["Two summers at a pool", "Lead Lifeguard, May to August 2025 and 2026 (8 months). Trained 6 new guards and ran the schedule"],
                 ["Club treasurer", "Treasurer, September 2025 to present. Track a $4,200 budget for 45 members"],
                 ["Family business", "Bookkeeping, 5 hours a week since January 2026. Match invoices for a 3-truck moving company"],
                 ["ROTC or reserves", "List the unit, start date and one thing you were in charge of"],
                 ["Finance classes", "List the ones finished: accounting, corporate finance, statistics"]])
             + p("Put start and end months on every line, since someone may be counting. Wells Fargo also says you must speak for yourself: answers have to describe your own experience, and outside recording tools are not allowed in interviews. There is a background check that includes a FINRA check. " + a("investment-banking-resume", "Our banking resume guide") + " covers the layout.")),
            ("Your age, your move",
             p("<b>19, sophomore.</b> This is your cycle. Send one strong application to the office you would truly live in. If you like lending more than deals, wait for the summer wave: Wells Fargo's other internships open from mid-June to July and stay open into the fall.")
             + p("<b>20, junior.</b> Most of the bank's summer 2027 doors have shut. Commercial banking closed September 30, 2026 and corporate banking closed April 29, 2026. We saw no US undergraduate posting for summer 2027 on its site on December 22. Put this month into regional banks and " + a("corporate-banking-internship", "corporate banking programs") + " at other firms, which want the same skills.")
             + p("<b>21, senior.</b> We searched Wells Fargo's job site for undergraduate full-time programs on December 22 and found none posted. Commercial and credit analyst jobs at regional banks are the closest match. " + a("finance-internship-after-graduation", "Interning after graduation") + " is the other route.")
             + p("<b>18, freshman.</b> Start the six-month clock now. Any steady job from January to July does it, and you will apply about a year from today.")
             + p("<b>17, high school senior.</b> A bank teller or cashier job this summer counts as work experience later. Keep your start and end dates in a note. We found no Wells Fargo internship for high school students.")),
            ("What the bank does not tell you",
             ul("<b>Acceptance rate.</b> Not published, and we found no source we trust.",
                "<b>GPA.</b> The 2028 posting asks for strong grades and gives no number.",
                "<b>How many rounds.</b> Not on the posting. Prepare for a recorded or phone round and then a set of live ones. Our " + a("wells-fargo-investment-banking-interview", "Wells Fargo interview guide") + " has the questions.",
                "<b>Pay outside banking.</b> Old postings give a hint. 2027 commercial banking listed $39.91 an hour in Chicago, $43.27 in Boston and $36.06 in Charlotte. 2027 corporate banking listed $48. Those come from job-board copies.")),
            ("Open and upcoming right now", p("Our tracker can lag the bank. The three US postings in the first table were live on December 22, whatever the row below says.") + openings(firm="wells", text="^(?!.*Houston)")),
            ("Sources", sources(
                (*WF_NY, "deadline, pay, experience rule, sponsorship"), (*WF_CA, "hourly pay and teams"), (*WF_CHI, "pay and teams"), (*WF_PROC, "summer opening dates for other programs"),
                (*WF_CB, "a job-board copy"), (*WF_CORP, "a job-board copy"), (*UC_ALL, "a university page: Houston closed"))),
        ],
        faqs=[
            ("When is the Wells Fargo 2028 internship deadline?", "January 24, 2027 for the New York, Charlotte, Chicago, DC and California investment banking postings. The bank says postings can come down early."),
            ("How much do Wells Fargo investment banking interns make?", "$2,115 a week in New York, Charlotte, Chicago and Washington, DC. $53 an hour in San Francisco and Los Angeles, which is $2,120 for 40 hours."),
            ("Do I really need six months of experience?", "Yes, but it can come from work, training, military service or education. Part-time jobs and club roles help you show it."),
            ("When do other Wells Fargo internships open?", "Most programs outside corporate and investment banking open from mid-June to July and stay open into the fall, with applications read as they arrive."),
            ("Does Wells Fargo sponsor visas for interns?", "Not for the 2028 investment banking internship. The posting rules out sponsorship now and in the future."),
        ],
        related=["wells-fargo-investment-banking-interview", "bank-of-america-internship", "citi-internship", "corporate-banking-internship", "investment-banking-resume", "investment-banking-internship-salary", "finance-internship-after-graduation"],
        cta=("Turn that summer job into a line a banker will read. Track the January 24 deadline while you are there.", "Set up my recruiting plan", "#recruit"),
    ),
    # ================================================================ Evercore
    dict(
        slug="evercore-internship",
        parent="evercore-investment-banking-interview",
        h1="Evercore internship: a cover letter is required, and summer 2028 has closed",
        title="Evercore Internship: Cover Letter, Pay, Dates | M&A Prep",
        desc="Evercore internship guide: 2028 applications closed November 15, 2026. $120,000 annualized pay, two applications a year, and a cover letter you can copy.",
        short="Evercore internship applications for summer 2028 ran September 9 to November 15, 2026 and are closed. The program is 10 weeks at $120,000 annualized, about $2,308 a week. You get two applications a year, and each needs a cover letter. No acceptance rate is published.",
        lede=["The Evercore internship is one of the few where a cover letter still decides something. It is required, and there is no late window if you forget it.",
              "It also closed for summer 2028 before Thanksgiving. If you missed it, this page has two jobs: get you to a similar bank this month, and get you ready for Evercore's next opening."],
        sections=[
            ("The rules that trip people up",
             tbl(["Rule", "What Evercore says"], [
                 ["Applications a year", "Two at most. A withdrawn one still counts"],
                 ["Cover letter", "Required for campus applications"],
                 ["Late applications", "Not accepted"],
                 ["Rolling review?", "The 2028 posting said no. Everyone was read after the deadline, so day one and the last day were equal"],
                 ["Two final rounds?", "You must choose one office and team to go forward with"],
                 ["International students", "May apply"],
                 ["Graduation, 2028 program", "December 2028 to June 2029"],
                 ["GPA", "Not stated in our sources for banking. A copy of the 2027 research posting listed 3.5"]])
             + p("The calendar moved a lot. The University of Chicago says 2027 applications opened December 31, 2025. The 2028 ones opened September 9, 2026. That is more than three months earlier in the school year.")),
            ("A cover letter Evercore could actually read",
             p("Keep it to one page and three short paragraphs. Name the team, because you only get two tries. This is an example for a made-up student, so replace every fact.")
             + mail("2028 Summer Analyst, Restructuring, New York (example)",
                    "Dear Evercore recruiting team,\nI am a sophomore at a state school studying accounting, and I am applying to the Liability Management and Restructuring group in New York.\nLast summer I did the books for a chain of four diners that was behind on its rent. I built a 13-week cash forecast in Excel, and the owner used it to agree on a payment plan with two landlords. All four diners are still open. That was the first time I saw that the order in which people get paid can matter more than how much money there is.\nEvercore is my first choice because restructuring sits inside an advisory firm here, not next to a large lending business. I would like to learn how you advise a company when its lenders want different things. My resume is attached, and I would be glad to talk.\nThank you,\n[Your name]")
             + p("Why it works: one story, one reason for the group, and one reason for the firm. " + a("investment-banking-cover-letter", "Our cover letter guide") + " has a version for people with no work experience.")),
            ("Which teams take interns, and where",
             p("If you want to live outside New York, your choices narrow to M&amp;A. Everything specialized is in New York only.")
             + ul("<b>M&amp;A:</b> New York, Houston, Menlo Park, San Francisco, Chicago and Toronto.",
                  "<b>New York only, advice:</b> restructuring and liability management, shareholder advisory and defense, real estate.",
                  "<b>New York only, raising money:</b> equity capital markets, private capital markets and debt, private capital advisory, private funds.",
                  "<b>New York only, other businesses:</b> Evercore ISI (stock research) and wealth management.")
             + p("ISI is worth a look if you like stocks more than deals. A job-board copy of its 2027 research internship showed $115,000 annualized and asked for a stock pitch. See " + a("equity-research-internship", "equity research internships") + ".")),
            ("It is closed. So what do I do at my age?",
             qa([
                 ("I am 19, a sophomore, and I missed November 15", p("Apply elsewhere before New Year's. Lazard takes 2028 applications through January 14 and Perella Weinberg through early January. PJT, Moelis, Centerview and Guggenheim are on our tracker for this winter. The table below keeps the list current. Next fall you will be a junior, and Evercore's summer class will no longer be for you, so these are your real shots at this kind of bank.")),
                 ("I am 20, a junior", p("The 2027 class applied a year ago. There was no US student role on Evercore's student board on December 22, 2026, only offices in Europe. Get any deal or valuation job for this summer, then watch the experienced board from August 2027. " + a("no-internship-junior-year-finance", "This guide") + " has a fuller plan.")),
                 ("I am 21, a senior", p("Evercore says recent graduates should use the entry-level and experienced postings, not the campus ones. The University of Chicago says there is no set full-time season: jobs appear when a team needs someone. On December 22 the " + link(E_EXP, "experienced board") + " had a junior analyst role in shareholder analytics and an operations analyst role in wealth management. Set a reminder to look every Monday.")),
                 ("I am 18, a freshman", p("You have the best seat. If the next cycle also opens in September, you apply as a new sophomore, about nine months from now. Take accounting this spring and write a first draft of the letter over the summer.")),
                 ("I am 17, a high school senior", p("There is nothing to apply to here yet. When you pick classes for your first year of college, take accounting early. Bank interviews start with it.")),
             ])),
            ("Pay, and what the offer is worth",
             p("$120,000 annualized is about $2,308 a week, or roughly $23,000 over 10 weeks before tax. That is above the $110,000 that Citi, Jefferies and JPMorgan listed for 2028 banking interns, and the same as Lazard. Evercore does not publish how many interns get full-time offers. Across all industries, NACE found that 71.8% of interns did. Read " + a("how-to-get-a-return-offer", "how to get a return offer") + " before week one, not week nine.")),
            ("Similar banks: open and upcoming right now",
             p("Evercore has nothing open for US undergraduates today, so this table shows it alongside advisory banks that recruit the same students.")
             + openings(firm="^(evercore|lazard|moelis|pjt|perella|centerview|guggenheim|houlihan|solomon|william blair)", text="^(?!.*2027 (CVAS|Asset))", limit=14)),
            ("Sources", sources(
                (*E_FAQ, "cover letter, two applications, late and final round rules"), (*E_ECM, "dates, pay, length, not rolling"), (*E_US, "teams and offices"), (*E_BRD, "nothing in the US on December 22"), E_EXP,
                (*E_ISI, "a job-board copy"), (*UC_EVR, "a university page: last year's opening and no set full-time season"), (*L_GEN, "Lazard deadline"), (*NACE, "offer rate, all industries"))),
        ],
        faqs=[
            ("When do Evercore internship applications open?", "The 2028 program opened September 9, 2026 and closed November 15, 2026. The next opening date is not announced. If it follows the same calendar, expect September 2027."),
            ("Does Evercore require a cover letter?", "Yes, for campus applications, according to its FAQ page. Address one team and keep it to a page."),
            ("How much do Evercore interns make?", "The 2028 posting listed $120,000 annualized, about $2,308 a week before tax, for 10 weeks."),
            ("What is Evercore's acceptance rate?", "Evercore does not publish it, and we have no reliable figure. Any site that gives you an exact one should show where it came from."),
            ("How many Evercore roles can I apply to?", "Two per year. Withdrawing one does not give it back."),
            ("How does the Evercore interview work?", "Evercore does not list its rounds. It does say that if two teams want you in a final round, you must choose one. Practice with our " + a("evercore-investment-banking-interview", "Evercore interview guide") + "."),
        ],
        related=["evercore-investment-banking-interview", "lazard-internship", "jefferies-internship", "investment-banking-cover-letter", "restructuring-internship", "equity-research-internship", "how-to-get-a-return-offer"],
        cta=("Missed Evercore? Do not miss the next one. Get an email when a tracked bank opens, free.", "Track my applications", "#recruit"),
    ),
    # ================================================================ Lazard
    dict(
        slug="lazard-internship",
        parent="lazard-investment-banking-interview",
        h1="Lazard internship: eleven postings, one January deadline",
        title="Lazard Internship 2028: Apply by January 14 | M&A Prep",
        desc="Lazard internship guide: eleven 2028 postings close at the start of January 15, 2027. $120,000 annualized pay, nine weeks, and a 3.7 GPA on some teams.",
        short="The Lazard internship for summer 2028 closes at midnight as January 15, 2027 begins, so January 14 is your last safe day. Eleven US postings are open. Pay is about $120,000 annualized, or $2,308 a week, for nine weeks. Three teams ask for a 3.7 GPA.",
        lede=["A Lazard internship is not one job. The firm posts each team on its own, and you choose before you apply. That suits people who know what they like and punishes people who click the first link.",
              "Read the clock carefully too. The form shows 01/15/2027, 12:00 AM. That is the first minute of the 15th, not the end of it."],
        sections=[
            ("Pick your team before January 14",
             card("January 14, 2027", ["Treat this as the deadline.", "Most of the postings say Lazard reads applications as they come in, so the first week of January is better than the second.", "All postings want graduation in December 2028 or May to June 2029, from a US university."], tag="Last safe day")
             + tbl(["Office", "2028 posting", "GPA note"], [
                 ["New York", link(L_GEN, "M&amp;A and restructuring generalist"), "Top grades, no number"],
                 ["New York", link(L_RX, "Restructuring and liability management"), "Top grades, no number"],
                 ["New York", link(L_SHA, "Shareholder advisory and activism defense"), "<b>3.7 or higher</b>"],
                 ["New York", "Capital solutions, and corporate finance advisory (two postings)", "No number given"],
                 ["New York", link(L_PCA, "Private capital advisory") + " (Lazard CL)", "No number given"],
                 ["Chicago", link(L_CHI, "Healthcare"), "<b>3.7 or higher</b>"],
                 ["San Francisco", link(L_SFH, "Healthcare"), "<b>3.7 or higher</b>"],
                 ["San Francisco", "Technology", "Top grades, no number"],
                 ["Boston", link(L_BOS, "Technology"), "Top grades, no number"],
                 ["Minneapolis", "Industrials and technology", "Top grades, no number"]])
             + p("Every one lists about $120,000 a year, pro-rated. Most run nine weeks, so that is close to $20,800 before tax. The generalist program starts with a week of training in New York.")),
            ("Restructuring or mergers? Try the work first",
             p("Lazard is known for both, and you can apply straight to the restructuring team. This is the kind of thinking that team does. The numbers are made up.")
             + problem("Who gets paid?", "A company is worth $600M. It owes $400M to banks with first claim and $500M to bondholders behind them. The owners hold the stock. If it all gets settled at $600M, what does each group get?",
                       [("Banks", "First $400M of $600M", "$400M, or 100%"), ("Left over", "$600M - $400M", "$200M"),
                        ("Bondholders", "$200M / $500M", "40 cents on the dollar"), ("Stockholders", "Nothing left", "$0")],
                       "The bondholders are where the value runs out, so they often end up owning the company: they swap $500M of bonds for the new stock. If you found that part more fun than the math, apply to restructuring. If you asked who might buy the company, apply to M&amp;A.")
             + script_block("Sample: why restructuring at 19?", "\"Because everyone in the room wants something different and they are all right. In a class case the bank wanted to sell fast, the bondholders wanted time, and the founder wanted to keep his job. I spent a whole weekend on the order of claims. In a merger people mostly agree by the end. I'd like to learn the version where they don't.\"")
             + p("More on both: " + a("what-is-restructuring-investment-banking", "what restructuring bankers do") + " and " + a("restructuring-interview-questions", "the questions they ask") + ".")),
            ("Three weeks, day by day",
             tbl(["Dates", "Sophomore plan"], [
                 ["December 22 to 26", "Choose one team and one backup. Read the full posting twice. Fix your resume"],
                 ["December 27 to 31", "Find two people from your school at Lazard and send short notes. They may be off, so keep it to three lines"],
                 ["January 1 to 5", "<b>Apply.</b> Save the confirmation email"],
                 ["January 6 to 14", "Learn the basics: three statements, how debt is paid back, one recent deal in your team's industry"],
                 ["After January 14", "Move to banks still open. Citi closes February 1 and Wells Fargo January 24"]])
             + mail("Sophomore at [your school], question about the Boston technology team",
                    "Hi Maya,\nI'm a sophomore at [your school] applying to Lazard's Boston technology team for summer 2028. I saw you started there after graduating in 2024.\nCould I ask you two questions by phone in January? Ten minutes is plenty, and email works too.\nThanks,\n[Your name]")
             + p("If you are under 18, copy a parent or teacher on notes like this and do not meet anyone alone.")),
            ("If you are not a sophomore",
             tbl(["Age", "The straight answer"], [
                 ["<b>17</b>", "Lazard lists nothing for high school students. Join your college's investment club in the first week, because sophomore applications arrive about 14 months after you start"],
                 ["<b>18</b>", "Your turn is next fall. This cycle's postings went up October 23, 2026. Put October 1, 2027 in your calendar, and take accounting first"],
                 ["<b>20</b>", "Banking for summer 2027 is over. The only summer 2027 role on Lazard's student site on December 22 was for an AI engineer. A job-board copy also shows a 2027 stock research internship at Lazard Asset Management: $90,000 pro-rated, June 7 to August 13, for 2028 graduates. Search Lazard's own site to confirm it is live before you spend time on it"],
                 ["<b>21</b>", "No full-time role for 2027 graduates was on the student site. Smaller restructuring shops and " + a("full-time-investment-banking-recruiting", "banks that hire as they need people") + " are the better bet"]])),
            ("How it feels different from a big bank",
             p("Lazard has just over 3,000 people and is more than 175 years old. It gives advice and manages money. It does not have a giant lending business behind the bankers. For an intern that means small teams and early work, and also fewer other divisions to move into. If you want options, the " + a("jpmorgan-internship", "JPMorgan") + " and " + a("citi-internship", "Citi") + " guides describe the opposite kind of place.")),
            ("Open and upcoming right now", openings(firm="lazard")),
            ("Sources", sources(
                (*L_GEN, "deadline, pay, training, firm size and age"), (*L_RX, "deadline and rolling review"), (*L_SHA, "3.7 GPA"), (*L_CHI, "3.7 GPA"), (*L_SFH, "3.7 GPA"), L_BOS, L_PCA,
                (*L_AM, "a job-board copy, not confirmed as live"), (*C_NY, "Citi deadline"), (*WF_NY, "Wells Fargo deadline"))),
        ],
        faqs=[
            ("When is the Lazard summer 2028 internship deadline?", "January 15, 2027, but the form shows 12:00 AM. That is midnight at the start of the day, so submit by January 14."),
            ("How much does Lazard pay interns?", "About $120,000 annualized for the 2028 US postings, or roughly $2,308 a week for nine weeks. The asset management research internship for 2027 was listed at $90,000 on a job board."),
            ("What GPA does Lazard want?", "Chicago healthcare, San Francisco healthcare and New York shareholder advisory ask for 3.7 or higher. Most others say top academic performance with no number."),
            ("What is Lazard's internship acceptance rate?", "Lazard does not publish it. We found no reliable number."),
            ("What are Lazard interviews like?", "The postings do not say how many rounds there are. Restructuring candidates should know who gets paid first when a company cannot pay everyone. See our " + a("lazard-investment-banking-interview", "Lazard interview guide") + " for practice questions."),
            ("Can I apply to more than one Lazard team?", "The postings we read do not state a limit. Send one or two that match your story, not all eleven."),
        ],
        related=["lazard-investment-banking-interview", "evercore-internship", "restructuring-internship", "what-is-restructuring-investment-banking", "restructuring-interview-questions", "why-restructuring-answer", "investment-banking-recruiting-sophomore-year"],
        cta=("Restructuring interviews start with debt. Practice the basics free before January 14.", "Start the lessons", "#train"),
    ),
    # ================================================================ Jefferies
    dict(
        slug="jefferies-internship",
        parent="jefferies-investment-banking-interview",
        h1="Jefferies internship: one application per cycle, so aim it",
        title="Jefferies Internship 2027 and 2028: What's Open | M&A Prep",
        desc="Jefferies internship guide: US banking for 2028 is closed, trading is still open, and you get one application per cycle. Pay, roles and a stock pitch template.",
        short="Jefferies gives you one application per recruiting cycle. As of December 22, 2026, US investment banking internships for summer 2028 are closed, but New York sales and trading roles are still open at $100,000 annualized, about $1,923 a week. Banking listed $110,000. No GPA minimum or acceptance rate is published.",
        lede=["The Jefferies internship has the strictest application rule of the nine banks we checked. You get one each cycle. You cannot move it to another team, and withdrawing does not give it back.",
              "So the question is not how to apply. It is which single button to press, and today there are fewer buttons left than most lists say."],
        sections=[
            ("What is open and what is closed, checked December 22, 2026",
             tbl(["Role", "For", "Status"], [
                 [link(J_FI, "Fixed income sales and trading") + ", New York, 2028", "Sophomores", "<b>Open.</b> $100,000 annualized"],
                 [link(J_EQ, "Equity sales and trading") + ", New York, 2028", "Sophomores", "<b>Open.</b> Pay is printed as \"$100,00\", which looks like a typo for $100,000"],
                 [link(J_Q28, "Equity quantitative") + ", New York, 2028", "Sophomores in math, computer science or similar", "<b>Open.</b> $100,000 annualized"],
                 ["US investment banking, 2028: New York, San Francisco, Boston, Chicago, Charlotte", "Sophomores", "<b>Closed.</b> Paid $110,000 annualized, 10 weeks"],
                 [link(J_Q27, "Equity quantitative") + ", New York, 2027", "Juniors in math, computer science or similar", "<b>Open.</b> $100,000 annualized"],
                 [link(J_TECH, "Technology") + ", New York and Jersey City, 2027", "Graduation dates not listed", "<b>Open.</b> No pay listed"],
                 [link(J_TAX, "Tax accounting") + ", New York, 2027", "Juniors and sophomores who live in New York City", "<b>Open.</b> $30 an hour, two days a week in the office"],
                 [link(J_FT, "Investment Banking Analyst") + ", Houston energy, February 2027 start", "Seniors", "<b>Open.</b> $110,000 a year, full-time"]])
             + p("We opened twenty of the 2028 banking and private credit pages. Each said it was closed to applications. One more, in Dallas, had no notice but is gone from the job board. If another site still shows Jefferies banking as open, click through before you write anything. No closing dates are printed on the open roles, so treat every one as a this-week job.")),
            ("Should a future banker use the one shot on trading?",
             card("Yes, if", ["You check prices because you want to, not because a class told you to.", "You would be happy if the trading internship turned into your job.", "You have no other bank left that you want more."], tag="Press it")
             + card("No, if", ["You plan to switch to banking in week two. That is not how the program works, and people will notice.", "You cannot name one desk. The fixed income program covers rates, high yield, investment grade, loans, municipals and more.", "Other banking windows are still open. Lazard, Citi and Wells Fargo all are."], tag="Hold it")
             + p("In the fixed income program you rotate through a new desk each week, so you see most of the floor in one summer. Learn the difference between a desk that sells and one that takes risk before you apply. " + a("sales-and-trading-internship", "Our sales and trading guide") + " explains it in plain words.")),
            ("The two-page stock pitch Jefferies asked sophomores for",
             p("Jefferies runs a " + link(J_PITCH, "stock pitch contest") + " for sophomores. Entries for the class of 2029 were due December 20, 2026, and winners get to interview for a 2028 research internship. It is over, but the format is worth copying for any markets or research interview. The contest wanted two pages with roughly these parts:")
             + ol("<b>Header.</b> Company, ticker, today's price, your target price.",
                  "<b>What it does.</b> Three sentences. How it makes money, not its history.",
                  "<b>Why the market is wrong.</b> One clear idea.",
                  "<b>What will prove you right.</b> One to three events with rough dates.",
                  "<b>What could sink it.</b> One or two honest risks.",
                  "<b>The number.</b> How you got the target price.")
             + problem("Get to a target price", "Made-up example: a gym chain earns $2.00 a share and trades at $30. You think new locations take earnings to $2.60 next year and the price-to-earnings ratio stays the same. What is your target, and what is the gain?",
                       [("Ratio today", "$30 / $2.00", "15x"), ("Target price", "$2.60 x 15", "$39"), ("Gain", "($39 - $30) / $30", "30%")],
                       "$39, up 30%. Now try the bad case: if earnings only reach $2.10 and the ratio falls to 13x, the price is $27.30, down 9%. A pitch with both numbers beats a pitch with one.")
             + p("Go deeper with " + a("hedge-fund-interview-questions-stock-pitch", "how to pitch a stock out loud") + ".")),
            ("Seniors first, then everyone else",
             p("<b>Senior, 21.</b> This is the rare firm with a real opening for you. The Houston Energy group wants a full-time Investment Banking Analyst to start in February 2027. It takes people graduating from December 2026 to June 2027 and pays $110,000. If you finish this month, or can start before your last classes end, apply today and read up on oil and gas basics tonight.")
             + p("<b>Junior, 20.</b> Banking for summer 2027 is done. The quantitative, technology and tax roles above are the live ones. If you study accounting and live in New York City, the tax role is real, paid work. For other firms, use " + a("junior-year-finance-internships", "the junior-year list") + ".")
             + p("<b>Sophomore, 19.</b> Decide this week between trading here and banking elsewhere. Jefferies describes its interns as students finishing junior year, which for summer 2028 is you. The quantitative role wants math, computer science or something close. The other two trading postings do not name a major.")
             + p("<b>Freshman, 18.</b> Enter the stock pitch contest next fall if it runs again. This was the fourth one, and it rewards work you can start now. Start by tracking one company every week.")
             + p("<b>High school senior, 17.</b> No program yet. Open a practice portfolio with fake money, write down why you bought each stock, and check yourself in six months.")),
            ("Watch for fake recruiters",
             p("Jefferies warns that people pretend to be its recruiters. Real emails come from an address ending in jefferies.com. No real bank asks you to pay for training, share your bank login or interview only by chat app. If you are under 18, show a parent any offer before you answer it.")),
            ("Open and upcoming right now: Jefferies and banks like it",
             openings(firm="^(jefferies|houlihan|william blair|piper|raymond james|baird|moelis)", text="^(?!Jefferies 2028 Summer Analyst$)(?!.*CVAS)")),
            ("Sources", sources(
                (*J_BRD, "what was live on December 22"), (*J_FI, "pay, desk rotations"), (*J_EQ, "one application rule"), (*J_Q28, "pay"), (*J_Q27, "pay"), J_TECH, (*J_TAX, "pay, who can apply"), (*J_PITCH, "what the pitch must include"), (*J_FT, "full-time role, pay, graduation dates"),
                (*C_NY, "Citi still open"), (*L_GEN, "Lazard still open"), (*WF_NY, "Wells Fargo still open"))),
        ],
        faqs=[
            ("Is the Jefferies 2028 internship still open?", "Sales and trading in New York is. US investment banking is not. We opened twenty of the 2028 banking and private credit pages on December 22, 2026 and all were closed."),
            ("How many times can I apply to Jefferies?", "Once per recruiting cycle. You cannot transfer the application to another team, and withdrawing it does not free it up."),
            ("How much do Jefferies interns make?", "The 2028 investment banking postings listed $110,000 annualized for 10 weeks, about $21,150 before tax. Sales and trading lists $100,000, about $1,923 a week."),
            ("What is the Jefferies internship acceptance rate?", "Jefferies does not publish one, and it does not publish a GPA minimum in the postings we read."),
            ("What is the Jefferies interview process?", "It is not spelled out in the postings. For trading, expect to talk about markets and one idea of your own. For banking, use our " + a("jefferies-investment-banking-interview", "Jefferies interview guide") + "."),
            ("Does Jefferies hire seniors?", "Sometimes. On December 22, 2026 it had a full-time Investment Banking Analyst role in Houston for people graduating December 2026 to June 2027, starting in February."),
        ],
        related=["jefferies-investment-banking-interview", "evercore-internship", "lazard-internship", "sales-and-trading-internship", "equity-research-internship", "hedge-fund-interview-questions-stock-pitch", "full-time-investment-banking-recruiting"],
        cta=("You only get one Jefferies application. Practice the interview before you spend it, free.", "Practice interview questions", "#interview"),
    ),
]

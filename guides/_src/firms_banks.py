#!/usr/bin/env python3
"""Bank and advisory firm internship guides (Dec 22, 2026; openings rechecked Jan 2, 2027): Goldman, JPMorgan, Morgan Stanley, Bank of America,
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
GS = "https://higher.gs.com/roles/"
GS_IBNY = ("Goldman Sachs: 2028 New York investment banking posting", GS + "189903")
GS_IBCH = ("Goldman Sachs: 2028 Chicago investment banking posting", GS + "189891")
GS_IBSF = ("Goldman Sachs: 2028 San Francisco investment banking posting", GS + "189885")
GS_IBLA = ("Goldman Sachs: 2028 Los Angeles investment banking posting", GS + "189894")
GS_LAT = ("Goldman Sachs: 2028 New York Latin America capital solutions posting", GS + "189900")
GS_QIS = ("Goldman Sachs: 2028 New York quantitative investing posting", GS + "189893")
GS_PM = ("Goldman Sachs: 2028 New York portfolio management posting", GS + "189905")
GS_PWM = ("Goldman Sachs: 2028 New York private wealth management posting", GS + "189875")
H_GS = ("Harvard career center: Goldman Sachs 2028 Summer Analyst listing", "https://careerservices.fas.harvard.edu/jobs/goldman-sachs-2028-summer-analyst-program/")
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
JPM_28 = ("JPMorganChase: 2028 Global Investment Banking Summer Analyst Program", JOB + "210816694")
JPM_28S = ("JPMorganChase: 2028 Sophomore Analyst Program, Latin America Advisory", JOB + "210815231")
JPM_BTB = ("JPMorganChase: Building The Business Challenge", "https://jpmc.recsolu.com/app/collect/event/tHlLW9UDVjkeG8hyvOFycQ")
MS_BOARD = ("Morgan Stanley: campus job board", "https://morganstanley.tal.net/candidate/jobboard/vacancy/1/adv/")
MS_IB27 = ("AnitaB.org copy of the 2027 US investment banking posting", "https://jobs.anitab.org/companies/morgan-stanley/jobs/64372993-2027-investment-banking-summer-analyst-program-united-states")
MSJ = "https://morganstanley.tal.net/vx/lang-en-GB/mobile-0/brand-2/candidate/so/pm/1/pl/1/opp/"
MS_IB = ("Morgan Stanley: 2028 US investment banking posting", MSJ + "22573-2028-Investment-Banking-Summer-Analyst-Program-United-States/en-GB")
MS_GCM = ("Morgan Stanley: 2028 New York global capital markets posting", MSJ + "22514-2028-Global-Capital-Markets-Summer-Analyst-Program-New-York/en-GB")
MS_FI = ("Morgan Stanley: 2028 New York fixed income posting", MSJ + "22686-2028-Fixed-Income-Summer-Analyst-Program-New-York/en-GB")
MS_FIH = ("Morgan Stanley: 2028 Houston fixed income posting", MSJ + "22685-2028-Fixed-Income-Summer-Analyst-Program-Houston/en-GB")
MS_EQ = ("Morgan Stanley: 2028 institutional equity posting", MSJ + "22698-2028-Institutional-Equity-Summer-Analyst-Program-New-York/en-GB")
MS_ER = ("Morgan Stanley: 2028 equity research posting", MSJ + "22673-2028-Equity-Research-Summer-Analyst-Program-New-York/en-GB")
MS_PF = ("Morgan Stanley: 2028 public finance posting", MSJ + "22704-2028-Public-Finance-Summer-Analyst-Program-United-States/en-GB")
MS_WM = ("Morgan Stanley: 2028 wealth management posting", MSJ + "22737-2028-Wealth-Management-Summer-Analyst-Program-New-York/en-GB")
MS_PMIN = ("Morgan Stanley: Parametric operations intern, Minneapolis", "https://morganstanley.tal.net/vx/lang-en-GB/mobile-0/brand-2/candidate/so/pm/1/pl/1/opp/22502-Parametric-2027-Investment-Operations-Intern-Minneapolis/en-GB")
MS_PATL = ("Morgan Stanley: Parametric operations intern, Alpharetta", "https://morganstanley.tal.net/vx/lang-en-GB/mobile-0/brand-2/candidate/so/pm/1/pl/1/opp/21934-Parametric-2027-Investment-Operations-Intern-Parametric-Alpharetta-GA/en-GB")
MS_EI = ("Morgan Stanley: 2026 Early Insights", "https://morganstanley.tal.net/vx/mobile-0/brand-2/candidate/so/pm/1/pl/2/opp/22166-Morgan-Stanley-2026-Early-Insights-Program/en-GB")
MS_PWM = ("Morgan Stanley: Denver private wealth intern posting", "https://morganstanley.eightfold.ai/careers/job/549801919001")
BAC_APP = ("Bank of America: application process", "https://careers.bankofamerica.com/en-us/students/application-process")
BAC_CE = ("Bank of America: the campus experience page", "https://careers.bankofamerica.com/en-us/students/campus-experience")
BV = "https://bankcampuscareers.tal.net/vx/lang-en-GB/mobile-0/brand-4/candidate/so/pm/1/pl/1/opp/"
B_IB = ("Bank of America: 2028 Global Investment Banking posting", BV + "15301-Global-Investment-Banking-Summer-Analyst-Program-2028/en-GB")
B_EN = ("Bank of America: 2028 Houston energy banking posting", BV + "15270-Global-Investment-Banking-Summer-Analyst-Program-2028-Energy/en-GB")
B_CM = ("Bank of America: 2028 Global Capital Markets posting", BV + "15273-Global-Capital-Markets-Summer-Analyst-Program-2028/en-GB")
B_ST = ("Bank of America: 2028 Sales and Trading posting", BV + "15367-Global-Markets-Sales-Trading-Rotational-Summer-Analyst-Program-2028/en-GB")
B_CB = ("Bank of America: 2028 Global Corporate Banking posting", BV + "15390-Global-Corporate-Banking-Summer-Analyst-Program-2028/en-GB")
B_RS = ("Bank of America: 2028 Global Research posting", BV + "15356-Global-Research-Summer-Analyst-Program-2028/en-GB")
B_PF = ("Bank of America: 2028 Public Finance posting", BV + "15376-Public-Finance-Summer-Analyst-Program-2028/en-GB")
B_PB = ("Bank of America: 2028 Private Bank posting", BV + "15348-Wealth-Management-Summer-Analyst-Program-Private-Bank-2028/en-GB")
B_ML = ("Bank of America: 2028 Merrill client associate posting", BV + "15362-Wealth-Management-Summer-Analyst-Program-Merrill-Wealth-Management-Client-Associate-2028/en-GB")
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
C_TECH = ("Citi: 2027 technology summer posting, Irving", CW + "Irving-Texas-United-States/Technology--Application-Development--Summer-Analyst--Irving---USA--2027_261003288")
C_TFT = ("Citi: 2027 technology full-time posting, Irving", CW + "Irving-Texas-United-States/Technology--Application-Development--Full-Time-Analyst--Irving---USA--2027_261004387")
C_CFT = ("Citi: 2027 Consumer Cards full-time posting, Wilmington", CW + "Wilmington-Delaware-United-States/US-Consumer-Cards---Full-Time-Analyst--Wilmington--DE---USA--2027_261005759")
C_PRE = ("Citi: pre-internship programs", "https://jobs.citi.com/early-career-programs-pre-internships")
C_ST = ("Citi: 2027 New York sales and trading posting (closed)", CW + "Markets---Sales-and-Trading--Summer-Analyst--New-York-City---US--2027_25928736")
WF_NY = ("Wells Fargo: 2028 New York and Charlotte posting", "https://www.wellsfargojobs.com/en/jobs/r-588577/2028-investment-banking-summer-internship-early-careers/")
WF_CA = ("Wells Fargo: 2028 California posting", "https://www.wellsfargojobs.com/en/jobs/r-588587/2028-investment-banking-summer-internship-early-careers-california/")
WF_CHI = ("Wells Fargo: 2028 Chicago and DC posting", "https://wf.wd1.myworkdayjobs.com/en-US/WellsFargoJobs/job/WASHINGTON-DC/XMLNAME-2028-Investment-Banking-Summer-Internship---Early-Careers--Chicago-DC-_R-588594-1")
WJ = "https://wf.wd1.myworkdayjobs.com/en-US/WellsFargoJobs/job/"
WF_CBN = ("Wells Fargo: 2028 corporate banking posting, New York and Charlotte", WJ + "NEW-YORK-NY/XMLNAME-2028-Corporate-Banking-Summer-Internship---Early-Careers_R-592632-1")
WF_CBH = ("Wells Fargo: 2028 corporate banking posting, Houston", WJ + "HOUSTON-TX/XMLNAME-2028-Corporate-Banking-Summer-Internship---Early-Careers--Houston-_R-592623-1")
WF_MK = ("Wells Fargo: 2028 markets posting, New York, Charlotte and Houston", WJ + "NEW-YORK-NY/XMLNAME-2028-Markets-Summer-Analyst-Program---Early-Careers_R-592833")
WF_MKL = ("Wells Fargo: 2028 markets posting, Los Angeles", WJ + "LOS-ANGELES-CA/XMLNAME-2028-Markets-Summer-Analyst-Program-CA---Early-Careers_R-592839")
WF_RE = ("Wells Fargo: 2028 commercial real estate posting, four cities", WJ + "NEW-YORK-NY/XMLNAME-2028-Commercial-Real-Estate-Summer-Analyst-Program---Early-Careers_R-592847")
WF_REC = ("Wells Fargo: 2028 commercial real estate posting, California", WJ + "SAN-FRANCISCO-CA/XMLNAME-2028-Commercial-Real-Estate-Summer-Analyst-Program-CA---Early-Careers_R-591027")
WF_CO = ("Wells Fargo: 2028 chief operating office posting, Charlotte", WJ + "CHARLOTTE-NC/XMLNAME-2028-CIB-Chief-Operating-Office-Summer-Internship---Early-Careers--Charlotte-_R-592589-1")
WF_CON = ("Wells Fargo: 2028 chief operating office posting, New York", WJ + "NEW-YORK-NY/XMLNAME-2028-CIB-Chief-Operating-Office-Summer-Internship---Early-Careers--New-York-_R-592594-1")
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
        desc="Goldman Sachs internship facts: 2028 applications opened January 1, 2027. Four applications per student, pay by city, under 1% acceptance.",
        short="The Goldman Sachs internship for summer 2028 opened January 1, 2027 for select businesses, including investment banking. You may apply to up to four roles. Fewer than 1% of applicants were accepted for summer 2026. Banking in Chicago and San Francisco lists $110,000 a year, about $2,115 a week before tax.",
        lede=["Most people who want a Goldman Sachs internship will not get one, including plenty with great grades. So plan for two things at once: make four strong, different applications here, and apply to other banks the same week.",
              "If you are a sophomore, this is the busiest month of your recruiting life. The window opened on January 1."],
        sections=[
            ("The facts, with a date on each one",
             card("Open since January 1, 2027", ["Goldman says applications for <b>select businesses</b> are open for summer 2028. Not every division is up yet, so check again through January.", "If you graduate between about December 2028 and June 2029, this is your cycle."], tag="Summer 2028")
             + tbl(["Question", "Answer"], [
                 ["Acceptance rate", "Under 1% for summer 2026, the third year in a row. Summer 2025: more than 360,000 applicants, 0.7% accepted (Fortune)"],
                 ["Class size", "About 2,500 interns worldwide"],
                 ["How many roles can I pick?", "Up to four, in any mix of business and location"],
                 ["Length", "9 to 10 weeks"],
                 ["Who it is for", "Usually students in the summer before their last year of college"],
                 ["Pay, New York, summer 2027 postings", "Sales and trading $110,000 annualized. Engineering $110,000 to $115,000. That is about $2,115 to $2,212 a week"],
                 ["GPA minimum", "Not published"],
                 ["Deadline", "Goldman's postings do not name one. " + link(H_GS, "Harvard's career page") + " keeps its listing up until January 31, 2027. That is Harvard's date, not Goldman's, so aim for the first two weeks of January"]])),
            ("Summer 2028 roles that are open now",
             p("We opened each of these on Goldman's job site on January 2, 2027, and each was taking applications. Pay is the yearly rate on the posting.")
             + tbl(["Role", "City", "Pay as posted"], [
                 [link(GS_IBNY, "Investment banking, classic"), "New York", "$80,000 to $110,000"],
                 [link(GS_IBCH, "Investment banking, classic"), "Chicago", "$110,000"],
                 [link(GS_IBSF, "Investment banking"), "San Francisco", "$110,000"],
                 [link(GS_IBLA, "Investment banking"), "Los Angeles", "$110,000"],
                 [link(GS_LAT, "Capital solutions, Latin America"), "New York", "$80,000 to $110,000"],
                 [link(GS_QIS, "Asset and wealth management, quantitative investing"), "New York", "$90,000 to $110,000"],
                 [link(GS_PM, "Asset and wealth management, portfolio management"), "New York", "$90,000 to $110,000"],
                 [link(GS_PWM, "Private wealth management"), "New York", "$100,000"]])
             + p("This is not the full list. Goldman is adding roles, so search its site for your city before you use a slot.")),
            ("How to spend four applications",
             p("Four copies of the same bet is the common mistake. Each application is read by a business that wants to know why it, and not just why Goldman. Here is one way to split them. This is an example, not a rule from the firm.")
             + tbl(["Slot", "Example pick", "Why it earns a slot"], [
                 ["1. The one you want", "Investment banking, New York", "Your real first choice. Do not water it down"],
                 ["2. Same work, other city", "Investment banking, Chicago or San Francisco", "Only if you have a true reason to live there"],
                 ["3. A cousin", "Asset and wealth management", "Uses the same company knowledge on a different team"],
                 ["4. The one people skip", "Controllers, risk or internal audit in Dallas or Salt Lake City", "Real finance work and a real Goldman badge"]])
             + p("Write one sentence per slot that would be false for the other three. If you cannot, drop the slot. " + a("why-investment-banking-answer", "Our why investment banking guide") + " shows how specific that sentence needs to be.")),
            ("What to do with your year, 17 to 21",
             tbl(["You are", "Goldman today", "Do this"], [
                 ["<b>17, high school senior</b>", "We found no high school internship on Goldman's student pages", "Pick a college with a student investment fund or finance club. See " + a("high-school-finance-internships", "what high schoolers can really apply for")],
                 ["<b>18, freshman</b>", "The Possibilities Series is for first-years. The spring 2026 edition is closed. The University of Chicago expects the next one, for the class of 2030, this winter", "Check the page every Monday in January and February. Have a one-page resume ready"],
                 ["<b>19, sophomore</b>", "Your summer 2028 application is open now. The Emerging Leaders Series for your class is closed", "Finish your resume first. Apply by mid-January"],
                 ["<b>20, junior</b>", "No undergraduate investment banking job was left for summer 2027 when we looked in December. Other divisions still show postings (next section)", "Apply to those now, then use the other banks as your main plan"],
                 ["<b>21, senior</b>", link(GS_NA, "An engineering New Analyst posting") + " for 2027 graduates was still live on January 2. The University of Chicago says full-time hiring is mainly for middle and back office roles", "If banking is the goal, " + a("full-time-investment-banking-recruiting", "full-time recruiting") + " at smaller firms is the better use of your week"]])),
            ("Juniors: the summer 2027 roles Goldman still has posted",
             p("On December 22, 2026 the only investment banking summer jobs left on Goldman's site were for graduate-level Summer Associates and quantitative strategists. We reopened these undergraduate postings on January 2, 2027, and all five still took applications:")
             + ul(link(GS_ST, "Sales and trading, New York") + ", $110,000 annualized",
                  link(GS_CTRL, "Controllers") + ", Dallas and Salt Lake City. No pay listed",
                  link(GS_AUD, "Internal audit, technology") + ", Dallas",
                  link(GS_TAX, "Wealth management, tax and trust services") + ", Wilmington",
                  link(GS_ENG, "Engineering, New York") + ", $110,000 to $115,000 annualized")
             + p("In December the site also showed engineering in Dallas, Salt Lake City, Bellevue and Albany. A live posting does not promise open seats. Still, you have four slots and nothing to lose. A summer in controllers with a strong review is also a better story next fall than no summer at all.")),
            ("The process, and how to handle the recorded interview",
             ol("<b>Resume and application.</b> You can use the same resume for all four, but answer each form on its own.",
                "<b>HireVue.</b> You record answers to set questions. Engineering applicants do a technical test first.",
                "<b>Superday.</b> Several live interviews, usually back to back. See " + a("superday-guide", "how a superday works") + ".")
             + script_block("Sample HireVue answer: a time you made a mistake", "\"I ran the budget for our club's fall conference and I booked the room before I had the ticket numbers. We sold 60 tickets for a 150-person room and lost about $400. I told the board the same day and showed them the numbers. Then I wrote a one-page rule that nobody signs a contract until half the tickets are sold. In the spring we used it and made $900. I still send that page to whoever runs the event.\"")
             + p("It is made up, but notice what it does: a small real number, no excuse, and a fix that lasted. Record yourself on your phone. If it runs past 90 seconds, cut the setup.")),
            ("Open and upcoming right now", p("Goldman does not post most dates early. If a row here and Goldman's site disagree, trust Goldman.") + openings(firm="goldman", text="^(?!.*Pittsburgh)")),
            ("Sources", sources(
                (*GS_STU, "January 1 opening date"), (*GS_2028, "open for select businesses, length and who can apply"), (*GS_IBNY, "live January 2, pay, four applications"), GS_IBCH, GS_IBSF, GS_IBLA, GS_LAT, GS_QIS, GS_PM, GS_PWM, (*H_GS, "a university page: its listing dates"), (*GS_PREP, "four applications, HireVue, Superday"),
                (*FORTUNE, "acceptance rate and class size"), (*GS_ST, "New York trading pay"), (*GS_ENG, "New York engineering pay"), GS_CTRL, GS_AUD, GS_TAX,
                (*GS_NA, "full-time engineering roles for 2027 graduates"), GS_ELS, GS_POS, (*UC_GS, "a university page, not Goldman: full-time notes and program timing"))),
        ],
        faqs=[
            ("What is the Goldman Sachs internship acceptance rate?", "Under 1% for summer 2026, for the third straight year, according to Fortune. For summer 2025 it was 0.7% of more than 360,000 applicants. That is about 7 offers for every 1,000 people."),
            ("When do Goldman Sachs summer 2028 applications open?", "They opened January 1, 2027 for select businesses. Investment banking roles in New York, Chicago, San Francisco and Los Angeles were live when we checked on January 2. The postings do not name a closing date."),
            ("How much do Goldman Sachs interns get paid?", "The 2028 banking postings in Chicago, San Francisco and Los Angeles list $110,000 annualized, and New York lists $80,000 to $110,000. For 10 weeks at $110,000 that is about $21,150 before tax. Many other postings do not list pay."),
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
        desc="JPMorgan internship guide: the 2028 investment banking form ends January 3, 2027. Cities, the 3.6 GPA rule, pay, and what else is open by class year.",
        short="The JPMorgan internship moves fast. The summer 2028 investment banking application opened December 28, 2026 and ends January 3, 2027 at 11:59 pm Eastern. It covers seven US cities, asks for a 3.6 GPA and allows one application per person. In 2025, 0.7% of 630,000 applicants got in.",
        lede=["If you want a JPMorgan internship, the skill that matters is being ready early. The main 2028 banking form is up for seven days. You cannot build a good resume in that time.",
              "There is more on the bank's job site than banking: a 2028 program for current freshmen, summer 2027 internships open into February, and a full-time program for seniors. All are below."],
        sections=[
            ("What JPMorgan has open for students, soonest deadline first",
             p("Checked on JPMorgan's job site on January 2, 2027. Dates are the last safe day in Eastern time.")
             + tbl(["Role", "Who can apply", "Pay as posted", "Last safe day"], [
                 [link(JPM_28, "Investment Banking Summer Analyst, 2028") + ", seven US cities", "Graduating December 2028 to June 2029, 3.6 GPA", "Not listed", "<b>January 3, 2027, 11:59 pm</b>"],
                 [link(JPM_28S, "Sophomore Analyst, Latin America Advisory, 2028") + ", New York", "Graduating December 2029 to June 2030, 3.6 GPA, fluent in Spanish or Portuguese", "Not listed", "<b>January 15, 2027</b>"],
                 [link(JPM_QR, "Quantitative Research, Markets") + ", summer 2027", "Graduating December 2027 to August 2028", "$110,000 annualized", "January 23, 2027"],
                 [link(JPM_TAX, "Corporate Tax") + ", Jersey City, Columbus, Chicago, summer 2027", "Accounting or tax major or minor, graduating 2027 to 2029", "$38.46 an hour in Jersey City, $34.61 in Chicago", "February 27, 2027"],
                 [link(JPM_BIZ, "Business Transformation") + ", Columbus, summer 2027", "Any student working on a bachelor's degree", "Not listed", "February 27, 2027"],
                 [link(JPM_PB, "US Private Bank full-time analyst") + ", many cities", "Graduating December 2026 to June 2027", "$100,000 to $110,000", "No date shown, so go first"]])
             + p("The banking postings help with visas only for some STEM students, through OPT or CPT. The tax and Private Bank postings say no sponsorship at all. Read that section before you apply.")
             + p("Three summer 2027 Emerging Talent roles for sophomores, in market sales, market risk and Latin American debt, closed after December 31. They listed $100,000 annualized.")),
            ("Investment banking for summer 2028: one form, seven cities",
             card("Sunday, January 3, 2027, 11:59 pm Eastern", ["The posting went up December 28, 2026.", "JPMorgan fills the class as applications come in, and it counts <b>one application per person</b>.", "The city where you intern is the city where a full-time offer would be."], tag="Last day")
             + tbl(["City", "Groups named on the posting"], [
                 ["New York", "14 industry groups, specialized M&amp;A teams and capital markets"],
                 ["San Francisco", "Equity capital markets, healthcare, technology"],
                 ["Chicago", "Diversified industries, mid-cap"],
                 ["Los Angeles", "Consumer and retail, mid-cap"],
                 ["Houston", "Natural resources"],
                 ["Dallas", "Mid-cap"],
                 ["Boston", "Technology"]])
             + ul("<b>GPA:</b> 3.6 minimum. You do not need a finance degree.",
                  "<b>Length:</b> nine weeks.",
                  "<b>Missed it?</b> " + a("goldman-sachs-internship", "Goldman Sachs") + ", " + a("morgan-stanley-internship", "Morgan Stanley") + ", " + a("bank-of-america-internship", "Bank of America") + ", " + a("citi-internship", "Citi") + " and " + a("wells-fargo-internship", "Wells Fargo") + " all had 2028 forms open on January 2.",
                  "<b>A year from now:</b> last year's form opened December 31, 2025, and this one December 28, 2026. Be ready before winter break.")),
            ("The 48-hour drill",
             p("If you move forward, JPMorgan emails a HireVue link within 48 hours and you have 7 days to finish it. Once you submit, you cannot edit. So do the slow parts before you open the form. If you are reading this on the last day, do both evenings in one sitting.")
             + tbl(["When", "Do this"], [
                 ["Evening 1", "Final one-page PDF resume. Ask two people to read it for typos"],
                 ["Evening 1", "Save your transcript, GPA to two decimals and your exact graduation month in one note"],
                 ["Evening 2", "Pick your cities and groups. JPMorgan suggests <b>no more than three</b> summer applications in total"],
                 ["Evening 2", "Record three answers: why this group, a team conflict, a deal or market story you followed"],
                 ["Apply", "Read the requirements first. Check the form twice, because fixing it means withdrawing"],
                 ["Within 7 days", "Do the HireVue in a quiet room with your phone off. Earlier is better, since the class fills as they go"]])
             + script_block("Sample: why this group, in 40 seconds", "\"I'm applying to Mid-Cap in Los Angeles. I grew up around my aunt's packaging company, which has about 80 workers, and I watched her try to sell it with no idea what it was worth. Those owners sell once in their life. I'd like to be on the team that gets that right. I have also read three of your recent mid-cap deals, and in two of them the seller was a family.\"")
             + p("That is an example. Swap in your own reason and only name deals you have read. " + a("walk-me-through-your-resume", "Walk me through your resume") + " is the other answer to have ready.")),
            ("By age: where JPMorgan fits",
             card("21, senior", ["The Private Bank program above is the real opening. It takes 2027 graduates and was still live on January 2. It says programs close as seats fill.", "The University of Chicago says JPMorgan's other full-time hiring for 2027 graduates ran last summer and was mainly for middle and back office roles."], tag="Graduating 2027")
             + card("20, junior", ["Summer 2027 banking opened a year ago and is mostly filled. Be honest with yourself about that.", "What still helps: Quantitative Research if you code and like math, Corporate Tax if you study accounting, Business Transformation in Columbus for any major."], tag="Graduating 2028")
             + card("19, sophomore", ["Banking for summer 2028 comes first, by January 3. Then look at <b>this coming</b> summer: Business Transformation takes any bachelor's student, and Corporate Tax takes accounting and tax students graduating through 2029.", "Also look at " + link(JPM_BTB, "Building The Business Challenge") + ", a case contest in Delaware, April 14 to 16, 2027. It feeds the 2028 corporate and consumer banking programs."], tag="Graduating 2029")
             + card("18, freshman", ["If you graduate between December 2029 and June 2030 and speak Spanish or Portuguese, the 2028 Sophomore Analyst Program is for you. Last day January 15.", "Business Transformation asks only that you are working on a bachelor's degree, so you can apply. It says college athletes are a plus.", "For everyone else, the banking cycle is about a year away. Use " + a("finance-internships-for-freshmen", "our freshman list") + " for this summer."], tag="Graduating 2030")
             + card("17, high school senior", ["JPMorgan runs The Fellowship Initiative through nonprofits in some cities. It is a college and career program, not an internship.", "The free banking simulation takes 3 to 4 hours. The bank says it does not count for or against you."], tag="Starting college 2027")),
            ("Pay in plain numbers",
             p("$110,000 annualized does not mean $110,000. Divide by 52: about $2,115 a week before tax. Over nine weeks that is about $19,000. Banking listed that rate on a job-board copy of the December Los Angeles posting. The current form shows no number. Corporate Tax in Jersey City at $38.46 an hour is about $1,538 for a 40-hour week. Our " + a("investment-banking-internship-salary", "internship salary guide") + " compares banks.")),
            ("Open and upcoming right now", openings(firm="jp ?morgan")),
            ("Sources", sources(
                (*JPM_28, "dates, cities, groups, GPA, one application, HireVue timing"), JPM_28S, JPM_PB, JPM_QR, JPM_TAX, JPM_BIZ, (*JPM_SALES, "$100,000"), JPM_RISK, JPM_DCM,
                (*JPM_LA, "a job-board copy: pay"),
                (*UC_JPM, "a university page: last year's opening and full-time notes"), (*JPM_FAQ, "three-application advice, no edits"), (*JPM_IB, "nine weeks, training, Forage note"),
                (*EFC, "0.7% acceptance, quoting Financial News"),
                ("Wofford College copy of the simulation listing", "https://careercenter.wofford.edu/experiences/investment-banking-2/", "3 to 4 hours"),
                ("JPMorganChase: The Fellowship Initiative", "https://www.jpmorganchase.com/newsroom/stories/building-a-stronger-more-inclusive-economy-by-investing-in-young-people"), JPM_BTB)),
        ],
        faqs=[
            ("What is the JPMorgan internship acceptance rate?", "About 0.7% in 2025: 630,000 applicants for 4,100 intern roles worldwide, as reported by eFinancialCareers from Financial News. Two years earlier it was 2.8%. The bank does not publish a rate for each division."),
            ("When does the JPMorgan summer 2028 application open?", "The US investment banking form opened December 28, 2026 and ends January 3, 2027 at 11:59 pm Eastern. The year before, it opened December 31. Plan on the last week of December."),
            ("What GPA do you need for JPMorgan?", "The 2028 investment banking posting asks for at least 3.6 out of 4.0. Many other roles do not list a number."),
            ("How many JPMorgan internships can I apply to?", "The bank recommends no more than three for the summer. It is advice in the FAQ, not a hard block. For 2028 investment banking, only one application per person counts."),
            ("Can sophomores intern at JPMorgan?", "Yes. For summer 2027, Business Transformation in Columbus takes any bachelor's student and Corporate Tax takes accounting students graduating through 2029. Both run to late February 2027. Three Emerging Talent roles for sophomores closed after December 31."),
        ],
        related=["jpmorgan-investment-banking-interview", "goldman-sachs-internship", "citi-internship", "walk-me-through-your-resume", "sophomore-finance-internships", "full-time-investment-banking-recruiting", "wealth-management-internship", "sales-and-trading-internship"],
        cta=("JPMorgan postings can vanish in days. Get an email when a tracked one opens, free.", "Track my applications", "#recruit"),
    ),
    # ================================================================ Morgan Stanley
    dict(
        slug="morgan-stanley-internship",
        parent="morgan-stanley-investment-banking-interview",
        h1="Morgan Stanley internship: how to use three applications and three banking groups",
        title="Morgan Stanley Internship 2028: Open Now, GPA, Pay | M&A Prep",
        desc="Morgan Stanley internship guide: summer 2028 is open. 3.4 GPA for banking, $52.89 an hour, March 1 close for trading, and how to rank your groups.",
        short="The Morgan Stanley internship for summer 2028 is open. US investment banking asks for a 3.4 GPA, pays $52.89 an hour, about $2,116 for 40 hours, and lets you rank three groups. It names no closing date. Fixed income and public finance close March 1, 2027. Acceptance was 0.5% in 2025.",
        lede=["A Morgan Stanley internship application is a ranking exercise. For summer 2028 the bank lets banking applicants rank up to three groups. People who rank at random sound random in the interview.",
              "This page shows what is open, what each program asks for, and how to rank on purpose."],
        sections=[
            ("Summer 2028: what is open now",
             p("Morgan Stanley had 19 US postings for summer 2028 on its campus board on January 2, 2027. These are the ones finance students ask about most. For students graduating around December 2028 to June 2029.")
             + tbl(["Program", "Office", "GPA minimum", "Pay", "Closes"], [
                 [link(MS_IB, "Investment banking"), "New York, Houston, Menlo Park, San Francisco", "3.4", "$52.89 an hour", "No date given"],
                 [link(MS_GCM, "Global capital markets"), "New York. Menlo Park has its own posting", "3.4", "$52.89 an hour", "No date given"],
                 ["Fixed income trading", link(MS_FI, "New York") + " and " + link(MS_FIH, "Houston"), "3.0", "$52.89 an hour", "March 1"],
                 [link(MS_EQ, "Stock trading"), "New York", "3.0", "$52.89 an hour", "No date given, read as they arrive"],
                 [link(MS_ER, "Equity research"), "New York", "3.7", "$52.89 an hour", "March 1"],
                 [link(MS_PF, "Public finance"), "New York, San Francisco", "3.0", "$52.89 an hour", "March 1"],
                 [link(MS_WM, "Wealth management"), "Purchase, New York", "3.4", "$110,000 a year", "No date given"]])
             + p("<b>No date does not mean no rush.</b> Last year's banking form closed February 15, 2026. Treat the end of January as your own limit.")
             + ul("<b>Limit in the Americas:</b> nine applications, with up to three intern, three off-cycle and three full-time.",
                  "<b>Acceptance rate:</b> 2.1% in 2023, 0.4% in 2024, 0.5% in 2025, as reported by eFinancialCareers.")),
            ("Start with seniors: what is left at 21",
             p("Not much here, and it is better to hear that now. The University of Chicago's page says Morgan Stanley's full-time hiring for 2027 graduates happened in summer 2026 and was mainly for middle and back office roles. The US campus board had no undergraduate full-time role on January 2. The one New York off-cycle role is for doctoral students.",
               "Your better moves: smaller banks that hire when a deal team is short, and " + a("off-cycle-finance-internships", "off-cycle roles") + ". If you interned anywhere, " + a("finance-jobs-without-internship", "jobs that do not need a big-bank summer") + " is worth ten minutes too.")),
            ("Juniors and sophomores: one summer 2027 role you can still get",
             card("Parametric investment operations intern", [
                 "Parametric is part of Morgan Stanley Investment Management. It builds custom stock and bond portfolios.",
                 "<b>Who:</b> finance, accounting, economics, math, data and similar majors with at least <b>two years of college done</b> by the start. That fits juniors and current sophomores.",
                 "<b>When:</b> June 1 to August 13, 2027.",
                 "<b>Pay:</b> $28.50 an hour, about $1,140 a week. No housing help.",
                 "<b>Where:</b> " + link(MS_PMIN, "Minneapolis") + " and " + link(MS_PATL, "Alpharetta, Georgia") + ". Seattle and Boston have postings too.",
                 "Resumes are read as they come in, and the posting does not name a closing date, so go early."], tag="Open January 2, 2027")
             + p("The work is matching trades, fixing breaks and handling corporate actions. It is not glamorous. It teaches you how money moves, which many first-year analysts cannot explain, and you finish with a project you present to leaders.")
             + p("Juniors aiming at banking should know the 2027 class was hired from applications sent almost a year ago. See " + a("no-internship-junior-year-finance", "what to do with no junior internship") + " for the full backup plan.")),
            ("Build your ranking before you open the form",
             p("The banking posting splits its groups two ways. Nine New York groups hire through one generalist process: consumer retail, financial sponsors, healthcare, industrials, media and communications, M&amp;A, power and energy, technology, and transportation. Others place you straight on the team, such as real estate, financial institutions and private capital advisory in New York, technology in Menlo Park, and power and energy in Houston.")
             + p("Sophomores, fill in one line per group. If you cannot fill the last column, that group is not on your list yet.")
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
             p("The 2028 fixed income, stock trading and public finance postings say your application is not complete until you finish a HireVue. The link comes by email after you submit. The banking posting does not mention one. Banking interviews usually follow the usual path of a recorded or phone round and then a superday. Exact rounds are not published. Practice the technical side with our " + a("morgan-stanley-investment-banking-interview", "Morgan Stanley interview guide") + ".")),
            ("Open and upcoming right now", openings(firm="morgan stanley")),
            ("Sources", sources(
                (*MS_BOARD, "application limits and what was live on January 2"), (*MS_IB, "GPA, pay, offices, groups, ranking"), MS_GCM, (*MS_FI, "March 1 close, HireVue"), MS_FIH, MS_EQ, MS_ER, MS_PF, MS_WM, (*MS_IB27, "a job-board copy: last year's window"),
                (*EFC, "acceptance rates"), (*UC_MS, "a university page: full-time notes"), MS_PMIN, MS_PATL, (*MS_EI, "sophomore event"), (*MS_PWM, "$20 an hour branch role"))),
        ],
        faqs=[
            ("When does the Morgan Stanley summer 2028 internship open?", "It is open now. We saw 19 US postings for summer 2028 on January 2, 2027. Fixed income, equity research and public finance close March 1. Investment banking gives no date; last year it closed February 15."),
            ("How hard is it to get a Morgan Stanley internship?", "Reported acceptance was 0.5% in 2025, or about 1 in 200. That is slightly easier than 2024 and much harder than 2023, when it was 2.1%."),
            ("How much do Morgan Stanley interns make?", "The 2028 investment banking and trading postings list $52.89 an hour, about $2,116 for a 40-hour week. Wealth management lists $110,000 a year. Parametric operations interns get $28.50 an hour. A Denver wealth office role paid $20."),
            ("What GPA does Morgan Stanley require?", "For summer 2028: 3.4 for investment banking, capital markets and wealth management, 3.0 for trading and public finance, and 3.7 for equity research."),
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
        title="Bank of America Internship 2028: Open Now, Odds | M&A Prep",
        desc="Bank of America internship guide: summer 2028 banking, trading and wealth are open now, other teams in July. Three applications, 0.8% odds, GPA by program.",
        short="The Bank of America internship for summer 2028 is open now in banking, markets and wealth. Technology, risk, audit and finance open in July. About 240,000 people applied for fewer than 2,000 spots in summer 2026, roughly 0.8%. You get three US applications. Pay for banking interns is not published.",
        lede=["Most guides tell you a Bank of America internship opens in January. That is half true. The bank hires in two waves, and the July wave is easy to miss.",
              "Freshmen get something too: a paid summer program that is taking applications right now, until February 15, 2027."],
        sections=[
            ("Find your month",
             card("January: open now", ["Global Banking, Global Markets and Wealth Management are taking applications for summer 2028. The postings are in the table below.", "Sophomores, this one is yours."], tag="Wave one")
             + card("July 2027", ["Technology, operations, regional banking strategy, enterprise credit, payments, the CFO group, audit, human resources and risk.", "If January goes badly, this is a second chance at the same bank."], tag="Wave two")
             + card("September 2027", ["Full-time programs launch. The bank says full-time jobs are posted when a business needs people."], tag="Full-time")),
            ("Summer 2028: what is open now",
             p("All of these were live on the bank's campus board on January 2, 2027. They take students graduating between November 2028 and August 2029. The GPA is a preferred minimum unless we say required.")
             + tbl(["Program", "Cities", "GPA", "Closes"], [
                 [link(B_IB, "Investment banking"), "New York, Chicago, Los Angeles, Palo Alto, San Francisco", "3.5", "No date given"],
                 [link(B_EN, "Investment banking, energy"), "Houston", "3.5", "No date given"],
                 [link(B_CM, "Capital markets"), "New York, Charlotte, Chicago", "3.5", "No date given"],
                 [link(B_ST, "Sales and trading"), "New York", "3.5", "No date given"],
                 [link(B_CB, "Corporate banking"), "New York, Houston, San Francisco", "3.5", "No date given"],
                 [link(B_RS, "Research"), "New York", "3.5", "No date given"],
                 [link(B_PF, "Public finance"), "New York, Los Angeles, San Francisco", "3.0", "No date given"],
                 [link(B_PB, "Private Bank"), "New York, Boston, Chicago, Charlotte, Dallas and four more", "3.2", "<b>February 28, 2027</b>"],
                 [link(B_ML, "Merrill client associate"), "Many cities", "3.2, required", "<b>February 28, 2027</b>"]])
             + p("One trap: if you want leveraged finance in New York, apply to investment banking. If you want it in Charlotte, apply to capital markets. The posting says so, and the wrong form costs you one of three tries.")),
            ("Bank of America by the numbers",
             tbl(["Question", "Answer"], [
                 ["Acceptance rate, summer 2026", "About 240,000 applied for fewer than 2,000 internships, roughly 0.8% (Business Insider)"],
                 ["Total 2026 class", "Nearly 4,000 summer interns and full-time graduates together, from more than 500 colleges"],
                 ["Length", "10 weeks, 40 hours a week, paid"],
                 ["Banking intern pay", "Not published on the bank's pages. Ignore any site that gives an exact number with no link"],
                 ["GPA", "3.5 preferred for 2028 banking, trading and research. 3.2 for wealth. 3.0 for public finance"],
                 ["In the office", "At least three days a week"],
                 ["Visa sponsorship", "Banking and trading postings say generally no, with rare exceptions for special roles. Wealth postings say no"]])),
            ("The three-application rule, and why you will read other numbers",
             p("The bank's own pages do not agree with each other. Here is what each one says:")
             + ul("The application page: up to <b>three active</b> applications to US and Canada programs.",
                  "Summer 2028 postings: up to <b>eight</b> worldwide per season, of which <b>three</b> can be in the US and Canada.",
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
                "<b>19.</b> January is your window for summer 2028, and it is open. Apply in the first half of the month, because the bank reads applications as they come and the banking forms show no end date.",
                "<b>20.</b> On January 2 the bank's campus board had no summer 2027 role for US undergraduates. The honest plan is another firm for summer 2027 and Bank of America's September 2027 full-time list. Being turned down for the summer does not block you: the bank says you can apply again for full-time the next year. " + a("junior-year-finance-internships", "Start with what juniors can still get") + ".",
                "<b>21.</b> The bank calls internships its main path into full-time programs, and no US undergraduate full-time role was on the board on January 2. Check it monthly, and look hard at " + a("finance-rotational-programs", "rotational programs") + " elsewhere.")),
            ("The hiring steps",
             p("Online application, then a recorded video if your role uses one, then interviews online or in person, then an offer. Applications are read on a rolling basis. Practice the later rounds with our " + a("bank-of-america-investment-banking-interview", "Bank of America interview guide") + ".")),
            ("Open and upcoming right now", openings(firm="bank of america")),
            ("Sources", sources(
                (*BAC_APP, "January, July and September timing, limits, steps, hours"), (*BAC_CE, "one office and one division a year, and applying again for full-time"), (*B_IB, "cities, GPA, eight worldwide and three in the US and Canada"), B_EN, B_CM, (*B_ST, "visa rule"), B_CB, B_RS, B_PF, (*B_PB, "February 28 deadline"), (*B_ML, "February 28 deadline, 3.2 GPA"),
                (*BAC_BI, "240,000 applicants and roughly 0.8%"), (*BAC_NR, "nearly 4,000 people from more than 500 colleges"), (*BAC_SL, "every Student Leaders fact"), BAC_FIB, BAC_FST)),
        ],
        faqs=[
            ("What is the Bank of America internship acceptance rate?", "Roughly 0.8% for summer 2026. Business Insider reported about 240,000 applicants for fewer than 2,000 internships."),
            ("When do Bank of America 2028 internships open?", "They are open now for Global Banking, Global Markets and Wealth Management. Wealth postings close February 28, 2027. Banking and trading postings show no closing date. Technology, risk, audit and other groups open in July."),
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
        desc="Citi internship guide: 2028 investment banking closes February 1, 2027, and two postings shut early. $110,000 pay, 3.5 GPA preferred, freshman programs.",
        short="The Citi internship deadline for summer 2028 investment banking is February 1, 2027. New York, Chicago, Houston, San Francisco and Boston are open now at $110,000 annualized, about $2,115 a week. Los Angeles has closed. Citi prefers a 3.5 GPA. It does not publish an acceptance rate.",
        lede=["A Citi internship in New York banking takes one application, and that single form puts you in front of the industry teams, M&amp;A, stock deals and bond deals.",
              "The catch: since everyone fills in the same form, your reason for wanting a group has to do all the work."],
        sections=[
            ("Open now for sophomores: every US banking posting, one deadline",
             card("Closes February 1, 2027", ["All of these went up in the first days of December.", "Citi calls February 1 the <b>anticipated</b> close, and it means it. Los Angeles and San Francisco healthcare had the same date and were gone by January 2.", "For students graduating December 2028 to June 2029."], tag="Summer 2028")
             + tbl(["Office", "Team", "Pay"], [
                 [link(C_NY, "New York"), "All groups in one application: industry coverage, M&amp;A, equity and debt capital markets", "$110,000"],
                 [link(C_LAT, "New York, LatAm"), "Latin America banking. A separate LatAm capital markets posting is open too", "$110,000"],
                 [link(C_CHI, "Chicago"), "Investment banking", "$110,000"],
                 [link(C_HOU, "Houston"), "Investment banking", "$110,000"],
                 [link(C_SFT, "San Francisco"), "Technology. The healthcare posting has closed", "$110,000"],
                 [link(C_BOS, "Boston"), "Technology software", "$110,000"]])
             + p("We checked each of these on January 2, 2027. Pay is a yearly rate. Over the 10-week program that is about $21,150 before tax. The first week and a half is training. The preferred GPA is 3.5 or higher. Preferred is not required, but a lower number needs help from the rest of your resume.")),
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
             p("New York trading for summer 2027 closed on November 6, 2026. We found no summer 2027 undergraduate banking role on Citi's US job site. These were still taking applications on January 2:")
             + ul(link(C_CWIL, "Consumer Cards summer analyst, Wilmington") + ". Posted December 15. $90,000 annualized, 10 weeks, graduating December 2027 to June 2028. Jacksonville and New York versions are open too.",
                  link(C_AUD, "Internal audit summer analyst, Dallas area") + ". $75,000 annualized, 3.3 GPA preferred, no visa sponsorship. Its expected close date has passed, but the form is still live.",
                  link(C_TECH, "Technology, application development summer analyst, Irving") + ". $90,000 annualized, graduating December 2027 to May 2028. A Jacksonville version lists $80,000.")
             + p("Cards is a real business with a profit and loss you can explain in interviews. If you want a deal job after college, spend the summer learning how the card unit makes money, then say it out loud in " + a("full-time-investment-banking-recruiting", "full-time interviews") + ".")),
            ("Seniors: a full-time banking job that is still live",
             card("Investment Banking Full Time Analyst, Houston, 2027", ["Graduating December 2026 to June 2027. GPA 3.5 or higher. $110,000.", "Posted in late November. The expected close date was December 4, yet it still accepted applications on January 2.", "Do not wait on this one. " + link(C_FT, "Apply tonight") + "."], tag="Full-time")
             + p("A " + link(C_CFT, "Consumer Cards full-time analyst role in Wilmington") + " for the same graduation dates is also live past its expected close, and so is a " + link(C_TFT, "technology full-time analyst role in Irving") + " at $90,000. For most Citi analysts, though, the way in is the summer: the bank says its best summer analysts often come back.")),
            ("Open and upcoming right now", p("If this list and the table at the top disagree, trust the table. We checked those postings on January 2.") + openings(firm="^citi$", text="^(?!.*(2027 (Markets|IB)|Freshman Discovery))")),
            ("Sources", sources(
                (*C_NY, "deadline, pay, GPA, groups, training"), C_CHI, C_HOU, C_LA, C_SFT, C_SFH, C_BOS, C_LAT, (*C_PRE, "freshman, sophomore and athlete programs"),
                C_CWIL, C_AUD, C_TECH, C_FT, C_CFT, C_TFT, (*C_ST, "closing date"))),
        ],
        faqs=[
            ("When is the Citi 2028 summer analyst deadline?", "February 1, 2027 is the anticipated close for New York, Chicago, Houston, Boston and San Francisco technology. Los Angeles and San Francisco healthcare closed early, so do not wait."),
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
        desc="Wells Fargo internship guide: 2028 banking, markets and real estate postings end January 24, 2027. Pay by city, and six months of experience required.",
        short="Wells Fargo internship postings for summer 2028 in investment banking, corporate banking, markets and real estate end January 24, 2027, and may come down early. Investment banking pays $2,115 a week in New York and $53 an hour in California. You need six months of work, training, military or school experience.",
        lede=["Two things make a Wells Fargo internship different. It asks for experience in writing, and it pays Californians by the hour.",
              "Neither should scare you off. The experience rule is easier to meet than it looks, and the pay comes out almost the same."],
        sections=[
            ("Pick a posting before January 24, 2027",
             card("Last day: January 24, 2027", ["Investment banking opened December 1, 2026. Corporate banking, markets and real estate opened January 1, 2027.", "Wells Fargo warns that a posting can close early if enough people apply. Aim for the first half of January."], tag="Summer 2028")
             + tbl(["Investment banking posting", "Pay", "Teams named there"], [
                 [link(WF_NY, "New York and Charlotte"), "$2,115 a week in both", "15 industry and product groups"],
                 [link(WF_CHI, "Chicago and Washington, DC"), "$2,115 a week in both", "Chicago: industrials and mid-cap. DC: real estate, gaming, lodging and leisure"],
                 [link(WF_CA, "San Francisco and Los Angeles"), "$53.00 an hour in both", "San Francisco: healthcare, technology and media, M&amp;A. Los Angeles: mid-cap and private equity clients"],
                 ["Houston", "Closed", "Energy and power. It opened in late October, a month before the rest"]])
             + tbl(["New since January 1", "Pay", "Last day"], [
                 ["Corporate banking, " + link(WF_CBN, "New York and Charlotte") + " and " + link(WF_CBH, "Houston"), "$1,923 a week", "January 24"],
                 ["Markets, " + link(WF_MK, "New York, Charlotte, a few in Houston") + " and " + link(WF_MKL, "Los Angeles"), "$53 an hour", "January 24"],
                 ["Commercial real estate, " + link(WF_RE, "New York, Charlotte, Chicago, Dallas") + " and " + link(WF_REC, "San Francisco, Los Angeles, Irvine"), "$48 to $53 an hour", "January 24"],
                 ["Chief operating office, " + link(WF_CON, "New York") + " and " + link(WF_CO, "Charlotte"), "$1,654 a week in New York, $1,385 in Charlotte", "February 26"]])
             + p("All of them run 10 weeks. The banking and real estate postings want a graduation date of December 2028 to June 2029. The two markets postings print December 2027 to June 2028, a year earlier, which does not fit a 2028 summer job. Ask the recruiter before you rule yourself out. None offers visa sponsorship, now or later. <b>Charlotte investment banking paying the same as New York is the quiet bargain here</b>, because rent is not the same.")),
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
             p("<b>19, sophomore.</b> This is your cycle. Send one strong application to the office you would truly live in. If you like lending more than deals, corporate banking is open now too. Programs outside corporate and investment banking open from mid-June to July and stay open into the fall.")
             + p("<b>20, junior.</b> Most of the bank's summer 2027 doors have shut. Commercial banking closed September 30, 2026 and corporate banking closed April 29, 2026. We saw no US undergraduate posting for summer 2027 on its site on January 2. Put this month into regional banks and " + a("corporate-banking-internship", "corporate banking programs") + " at other firms, which want the same skills.")
             + p("<b>21, senior.</b> We searched Wells Fargo's job site for undergraduate full-time programs on January 2 and found none posted. Commercial and credit analyst jobs at regional banks are the closest match. " + a("finance-internship-after-graduation", "Interning after graduation") + " is the other route.")
             + p("<b>18, freshman.</b> Start the six-month clock now. Any steady job from January to July does it, and you will apply about a year from today.")
             + p("<b>17, high school senior.</b> A bank teller or cashier job this summer counts as work experience later. Keep your start and end dates in a note. We found no Wells Fargo internship for high school students.")),
            ("What the bank does not tell you",
             ul("<b>Acceptance rate.</b> Not published, and we found no source we trust.",
                "<b>GPA.</b> The 2028 posting asks for strong grades and gives no number.",
                "<b>How many rounds.</b> Not on the posting. Prepare for a recorded or phone round and then a set of live ones. Our " + a("wells-fargo-investment-banking-interview", "Wells Fargo interview guide") + " has the questions.",
                "<b>Pay in commercial banking.</b> The 2028 posting is not out. A job-board copy of the 2027 one listed $39.91 an hour in Chicago, $43.27 in Boston and $36.06 in Charlotte.")),
            ("Open and upcoming right now", p("Our tracker can lag the bank. Every open posting in the two tables at the top was live on January 2, whatever the row below says.") + openings(firm="wells", text="^(?!.*Houston)")),
            ("Sources", sources(
                (*WF_NY, "deadline, pay, experience rule, sponsorship"), (*WF_CA, "hourly pay and teams"), (*WF_CHI, "pay and teams"), (*WF_CBN, "pay, January 24"), WF_CBH, (*WF_MK, "pay, graduation dates"), WF_MKL, (*WF_RE, "pay, January 24"), WF_REC, (*WF_CON, "pay, February 26"), WF_CO, (*WF_PROC, "summer opening dates for other programs"),
                (*WF_CB, "a job-board copy"), (*WF_CORP, "a job-board copy"), (*UC_ALL, "a university page: Houston closed"))),
        ],
        faqs=[
            ("When is the Wells Fargo 2028 internship deadline?", "January 24, 2027 for investment banking, corporate banking, markets and commercial real estate. The chief operating office postings run to February 26. The bank says postings can come down early."),
            ("How much do Wells Fargo investment banking interns make?", "$2,115 a week in New York, Charlotte, Chicago and Washington, DC. $53 an hour in San Francisco and Los Angeles, which is $2,120 for 40 hours."),
            ("Do I really need six months of experience?", "Yes, but it can come from work, training, military service or education. Part-time jobs and club roles help you show it."),
            ("When do other Wells Fargo internships open?", "Most programs outside corporate and investment banking open from mid-June to July and stay open into the fall, with applications read as they arrive."),
            ("Does Wells Fargo sponsor visas for interns?", "Not for the 2028 corporate and investment banking internships. The postings rule out sponsorship now and in the future."),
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
                 ("I am 19, a sophomore, and I missed November 15", p("Apply elsewhere this month. Lazard takes 2028 applications through January 14. Perella Weinberg takes advisory applications through January 5 and New York capital markets through January 17. PJT, Guggenheim and Houlihan Lokey had 2028 postings open on January 2. The table below keeps the list current. Next fall you will be a junior, and Evercore's summer class will no longer be for you, so these are your real shots at this kind of bank.")),
                 ("I am 20, a junior", p("The 2027 class applied a year ago. There was no US student role on Evercore's student board on December 22, 2026, only offices in Europe. Get any deal or valuation job for this summer, then watch the experienced board from August 2027. " + a("no-internship-junior-year-finance", "This guide") + " has a fuller plan.")),
                 ("I am 21, a senior", p("Evercore says recent graduates should use the entry-level and experienced postings, not the campus ones. The University of Chicago says there is no set full-time season: jobs appear when a team needs someone. On December 22 the " + link(E_EXP, "experienced board") + " had a junior analyst role in shareholder analytics and an operations analyst role in wealth management. Set a reminder to look every Monday.")),
                 ("I am 18, a freshman", p("You have the best seat. If the next cycle also opens in September, you apply as a new sophomore, about nine months from now. Take accounting this spring and write a first draft of the letter over the summer.")),
                 ("I am 17, a high school senior", p("There is nothing to apply to here yet. When you pick classes for your first year of college, take accounting early. Bank interviews start with it.")),
             ])),
            ("Pay, and what the offer is worth",
             p("$120,000 annualized is about $2,308 a week, or roughly $23,000 over 10 weeks before tax. That is above the $110,000 that Citi, Jefferies and JPMorgan listed for 2028 banking interns, and the same as Lazard. Evercore does not publish how many interns get full-time offers. Across all industries, NACE found that 71.8% of interns did. Read " + a("how-to-get-a-return-offer", "how to get a return offer") + " before week one, not week nine.")),
            ("Similar banks: open and upcoming right now",
             p("Evercore had nothing open for US undergraduates when we last read its board on December 22, so this table shows it alongside advisory banks that recruit the same students.")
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
             + p("All eleven were still open when we checked on January 2, 2027.")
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
            ("Two weeks, day by day",
             tbl(["Dates", "Sophomore plan"], [
                 ["January 2 and 3", "Choose one team and one backup. Read the full posting twice. Fix your resume"],
                 ["January 4 and 5", "Find two people from your school at Lazard and send short notes. Keep each to three lines"],
                 ["By Friday, January 8", "<b>Apply.</b> Save the confirmation email"],
                 ["January 9 to 14", "Learn the basics: three statements, how debt is paid back, one recent deal in your team's industry"],
                 ["After January 14", "Move to banks still open. Wells Fargo closes January 24 and Citi February 1"]])
             + mail("Sophomore at [your school], question about the Boston technology team",
                    "Hi Maya,\nI'm a sophomore at [your school] applying to Lazard's Boston technology team for summer 2028. I saw you started there after graduating in 2024.\nCould I ask you two questions by phone this week? Ten minutes is plenty, and email works too.\nThanks,\n[Your name]")
             + p("If you are under 18, copy a parent or teacher on notes like this and do not meet anyone alone.")),
            ("If you are not a sophomore",
             tbl(["Age", "The straight answer"], [
                 ["<b>17</b>", "Lazard lists nothing for high school students. Join your college's investment club in the first week, because sophomore applications arrive about 14 months after you start"],
                 ["<b>18</b>", "Your turn is next fall. This cycle's postings went up October 23, 2026. Put October 1, 2027 in your calendar, and take accounting first"],
                 ["<b>20</b>", "Banking for summer 2027 is over. The only summer 2027 role on Lazard's student site on January 2 was for an AI engineer. A job-board copy also shows a 2027 stock research internship at Lazard Asset Management: $90,000 pro-rated, June 7 to August 13, for 2028 graduates. Search Lazard's own site to confirm it is live before you spend time on it"],
                 ["<b>21</b>", "No US full-time role for 2027 graduates was on the student site on January 2. Smaller restructuring shops and " + a("full-time-investment-banking-recruiting", "banks that hire as they need people") + " are the better bet"]])),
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
        desc="Jefferies internship guide: 2028 banking and most trading roles have closed, and you get one application per cycle. Pay, roles and a stock pitch template.",
        short="Jefferies gives you one application per recruiting cycle. For summer 2028, US investment banking closed by December 22, 2026, and New York fixed income and stock trading closed by January 2, 2027. Trading listed $100,000 annualized, about $1,923 a week. Banking listed $110,000. No GPA minimum or acceptance rate is published.",
        lede=["The Jefferies internship has the strictest application rule of the nine banks we checked. You get one each cycle. You cannot move it to another team, and withdrawing does not give it back.",
              "So the question is not how to apply. It is which single button to press, and there are fewer buttons left than most lists say."],
        sections=[
            ("What has closed, and what is worth a click",
             p("We read the roles on December 22, 2026 and went back on January 2, 2027. The second time, Jefferies' site asked us to prove we were a person before showing some pages. Where we could not confirm a role, we say so. Open the page before you write anything.")
             + tbl(["Role", "For", "Status"], [
                 ["US investment banking, 2028: New York, San Francisco, Boston, Chicago, Charlotte", "Sophomores", "<b>Closed.</b> Paid $110,000 annualized, 10 weeks"],
                 ["Fixed income trading and stock trading, New York, 2028", "Sophomores", "<b>Closed</b> by January 2. Fixed income listed $100,000 annualized"],
                 ["Equity quantitative, New York, 2027", "Juniors", "<b>Closed</b> by January 2"],
                 [link(J_Q28, "Equity quantitative") + ", New York, 2028", "Sophomores in math, computer science or similar", "Open December 22. Not confirmed since. $100,000 annualized"],
                 [link(J_TECH, "Technology") + ", New York and Jersey City, 2027", "Graduation dates not listed", "Open December 22. Not confirmed since. No pay listed"],
                 [link(J_TAX, "Tax accounting") + ", New York, 2027", "Juniors and sophomores who live in New York City", "Open December 22. Not confirmed since. $30 an hour, two days a week in the office"],
                 [link(J_FT, "Investment Banking Analyst") + ", Houston energy, February 2027 start", "Seniors", "Open December 22. Not confirmed since. $110,000 a year, full-time"]])
             + p("In December we opened twenty of the 2028 banking and private credit pages, and each said it was closed. The trading roles never printed a closing date either, and they were gone within eleven days. That is how Jefferies works: no date means go now.")),
            ("Should a future banker use the one shot on trading?",
             card("Yes, if", ["You check prices because you want to, not because a class told you to.", "You would be happy if the trading internship turned into your job.", "You have no other bank left that you want more."], tag="Press it")
             + card("No, if", ["You plan to switch to banking in week two. That is not how the program works, and people will notice.", "You cannot name one desk. The fixed income program covers rates, high yield, investment grade, loans, municipals and more.", "Other banking windows are still open. Lazard, Citi and Wells Fargo all are."], tag="Hold it")
             + p("The 2028 trading forms are closed, so this choice matters most for next cycle. In the fixed income program you rotate through a new desk each week, so you see most of the floor in one summer. Learn the difference between a desk that sells and one that takes risk before you apply. " + a("sales-and-trading-internship", "Our sales and trading guide") + " explains it in plain words.")),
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
             p("<b>Senior, 21.</b> This firm had a real opening for you. On December 22 the Houston Energy group wanted a full-time Investment Banking Analyst to start in February 2027. It takes people graduating from December 2026 to June 2027 and pays $110,000. If you finished in December, or can start before your last classes end, check that the page still takes applications and send yours the same day.")
             + p("<b>Junior, 20.</b> Banking for summer 2027 is done. The quantitative role has closed, which leaves the technology and tax roles above. If you study accounting and live in New York City, the tax role is real, paid work. For other firms, use " + a("junior-year-finance-internships", "the junior-year list") + ".")
             + p("<b>Sophomore, 19.</b> The quantitative role is the only 2028 trading job we have not seen close, and it wants math, computer science or something close. If that is not you, keep your one application for a later cycle and spend January on " + a("goldman-sachs-internship", "Goldman Sachs") + ", " + a("morgan-stanley-internship", "Morgan Stanley") + ", " + a("bank-of-america-internship", "Bank of America") + " and the others with 2028 forms open.")
             + p("<b>Freshman, 18.</b> Enter the stock pitch contest next fall if it runs again. This was the fourth one, and it rewards work you can start now. Start by tracking one company every week.")
             + p("<b>High school senior, 17.</b> No program yet. Open a practice portfolio with fake money, write down why you bought each stock, and check yourself in six months.")),
            ("Watch for fake recruiters",
             p("Jefferies warns that people pretend to be its recruiters. Real emails come from an address ending in jefferies.com. No real bank asks you to pay for training, share your bank login or interview only by chat app. If you are under 18, show a parent any offer before you answer it.")),
            ("Open and upcoming right now: Jefferies and banks like it",
             openings(firm="^(jefferies|houlihan|william blair|piper|raymond james|baird|moelis)", text="^(?!Jefferies 2028 Summer Analyst$)(?!.*CVAS)")),
            ("Sources", sources(
                (*J_BRD, "what was live on December 22"), (*J_FI, "pay, desk rotations, closed"), (*J_EQ, "one application rule, closed"), (*J_Q28, "pay"), (*J_Q27, "closed"), J_TECH, (*J_TAX, "pay, who can apply"), (*J_PITCH, "what the pitch must include"), (*J_FT, "full-time role, pay, graduation dates"),
                (*C_NY, "Citi still open"), (*L_GEN, "Lazard still open"), (*WF_NY, "Wells Fargo still open"))),
        ],
        faqs=[
            ("Is the Jefferies 2028 internship still open?", "Mostly not. US investment banking was closed by December 22, 2026, and New York fixed income and stock trading by January 2, 2027. We could not confirm the equity quantitative role after December 22, so check its page."),
            ("How many times can I apply to Jefferies?", "Once per recruiting cycle. You cannot transfer the application to another team, and withdrawing it does not free it up."),
            ("How much do Jefferies interns make?", "The 2028 investment banking postings listed $110,000 annualized for 10 weeks, about $21,150 before tax. Fixed income trading listed $100,000, about $1,923 a week."),
            ("What is the Jefferies internship acceptance rate?", "Jefferies does not publish one, and it does not publish a GPA minimum in the postings we read."),
            ("What is the Jefferies interview process?", "It is not spelled out in the postings. For trading, expect to talk about markets and one idea of your own. For banking, use our " + a("jefferies-investment-banking-interview", "Jefferies interview guide") + "."),
            ("Does Jefferies hire seniors?", "Sometimes. On December 22, 2026 it had a full-time Investment Banking Analyst role in Houston for people graduating December 2026 to June 2027, starting in February."),
        ],
        related=["jefferies-investment-banking-interview", "evercore-internship", "lazard-internship", "sales-and-trading-internship", "equity-research-internship", "hedge-fund-interview-questions-stock-pitch", "full-time-investment-banking-recruiting"],
        cta=("You only get one Jefferies application. Practice the interview before you spend it, free.", "Practice interview questions", "#interview"),
    ),
]

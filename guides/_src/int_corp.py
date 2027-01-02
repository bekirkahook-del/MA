#!/usr/bin/env python3
"""Finance internship guides: the pillar page and eight "corporate side" types (Dec 22, 2026; refreshed January 2, 2027).

finance-internships (pillar), asset management, wealth management, corporate finance,
corporate banking, accounting, real estate private equity, family office, risk management.

Every pay figure, date and rule comes from a page named in that guide's Sources list.
The worked problems use made-up numbers, are labelled that way, and are recomputed below.
Built by career_build.py. Not run on its own.
"""
from math import comb

from careerkit import a, card, mail, ol, openings, p, problem, qa, sources, tbl, ul

PILLAR = "finance-internships"


def x(url, text):
    """Outside link inside a table or paragraph."""
    return f'<a href="{url}" rel="noopener">{text}</a>'


def h3(t):
    return f"<h3>{t}</h3>"


# ------------------------------------------------------------- outside pages used more than once
NACE = "https://www.naceweb.org/internships"
NACE26 = "https://www.naceweb.org/research/reports/2026/2026-nace-internship-and-co-op-report-and-dashboard"
NACE_S = "https://cdn.uconnectlabs.com/wp-content/uploads/sites/630/2026/09/nace-2026-student-survey-highlights.pdf"
DOL = "https://www.dol.gov/agencies/whd/fact-sheets/71-flsa-internships"
FRONTIER = "https://recruiting2.ultipro.com/fro1003ftair/JobBoard/1efcf859-1b48-4a31-b014-ef62bdcab988/OpportunityDetail?opportunityId=f08f693d-aa02-4ae5-86a6-f07507a5c76d"
CAPRI = "https://capri.wd1.myworkdayjobs.com/en-US/Michael_Kors/job/XMLNAME-2027-Capri-Holdings-Summer-Corporate-Internship-Program---Finance_R_787646"
PULTE = "https://pultegroup.wd1.myworkdayjobs.com/en-US/PGI/job/Finance-Intern-Summer-2027---Las-Vegas_JR9887"
KEYDEN = "https://keybank.wd5.myworkdayjobs.com/External_Career_Site/job/Denver-CO/XMLNAME-2027-Summer-Commercial-Bank-Internship---Denver--Credit-_R-41397"
KEYROT = "https://keybank.wd5.myworkdayjobs.com/en-US/External_Career_Site/job/Cleveland-OH/XMLNAME-2027-Commercial-Bank-Rotational-Analyst-Program---Product--Risk---Operations-Track_R-41401"
KEYRISK = "https://keybank.wd5.myworkdayjobs.com/en-US/External_Career_Site/job/XMLNAME-2027-Summer-Risk-Management-Internship-Program--Cleveland_R-41378"
WEBBANK = "https://builtin.com/job/credit-intern/13667937"
BOH = "https://fa-enlf-saasfaprod1.fa.ocs.oraclecloud.com/hcmUI/CandidateExperience/en/sites/jobsearch/job/3003558"
TNT = "https://treasury.tn.gov/Internship-Program"
PSERS = "https://www.governmentjobs.com/careers/pabureau/jobs/newprint/5564428"
BAIRD = "https://baird.wd1.myworkdayjobs.com/en-US/Hidden/job/CA-Roseville/Internship---Private-Wealth-Management--Roseville--CA-Summer-2027-_R20261212"
BAIRD_CHI = "https://baird.wd1.myworkdayjobs.com/en-US/Hidden/job/IL-Chicago/Internship---Private-Wealth-Management--Chicago--IL-Summer-2027-_R20261121"
BAIRD_AM = "https://baird.wd1.myworkdayjobs.com/en-US/Hidden/job/WI-Milwaukee/Internship---Private-Asset-Management--Research-Team--Summer-2027-_R20261424"
BAIRD_RISK = "https://baird.wd1.myworkdayjobs.com/en-US/Hidden/job/WI-Milwaukee/Internship---Risk-Management--Milwaukee--WI-Summer-2027-_R20261403"
CORIENT = "https://ci.wd3.myworkdayjobs.com/en-US/CORIENT_EXTERNAL_CAREER-SITE/job/US-IL-Chicago-10-SWacker-3100/Wealth-Management-Intern--Summer-2027--Chicago-_JR6144"
CORIENT_EQ = "https://ci.wd3.myworkdayjobs.com/en-US/CORIENT_EXTERNAL_CAREER-SITE/job/US-MA-Boston-1-Post-Office-2400/Individual-Equity-Strategy-Intern--Summer-2027-_JR5861"
CORIENT_PI = "https://ci.wd3.myworkdayjobs.com/en-US/CORIENT_EXTERNAL_CAREER-SITE/job/US-TX-Dallas-5950-Sherry-0600/Portfolio-Implementation-Intern--Summer-2027-_JR5863"
CERITY = "https://ceritypartners.wd12.myworkdayjobs.com/en-US/202506/job/Baltimore-MD/Summer-2027-Wealth-Management-Internship_R1106"
BRIGHTON = "https://jobs.lever.co/brightonjones/5a660a48-2073-4b92-9413-4e4406792da9"
BRIGHTON_AZ = "https://jobs.lever.co/brightonjones/a495c660-4505-44dc-bea9-c788a83548e1"
PIMCO = "https://pimco.wd1.myworkdayjobs.com/en-US/pimco-careers/job/XMLNAME-2027-Summer-Intern---Client-Management-Account-Analyst--US_R106624"
CONNING = "https://conning.wd503.myworkdayjobs.com/en-US/conningcareers/job/Credit-Research-Intern--Summer-2027-_JR1133"
CIBC_ER = "https://cibc.wd3.myworkdayjobs.com/search/job/Chicago-IL/XMLNAME-2027-Summer-Intern---Private-Equity-Chicago_2620147"
VOYA = "https://godirect.wd5.myworkdayjobs.com/en-US/voya_jobs/job/IM-Entry-Level-Analyst-Program---Equity-Research-Associate_JR0033435"
WF_IB = "https://wf.wd1.myworkdayjobs.com/en-US/WellsFargoJobs/job/WASHINGTON-DC/XMLNAME-2028-Investment-Banking-Summer-Internship---Early-Careers--Chicago-DC-_R-588594-1"
GS28 = "https://www.goldmansachs.com/careers/students/programs-and-internships/americas/2028-summer-analyst-program"
PJT_RX = "https://pjtpartners.wd1.myworkdayjobs.com/en-US/Students/job/XMLNAME-2028-Summer-Analyst---Restructuring---Special-Situations_R0003624-2"
EMERSON = "https://jobs.lever.co/emersoncollective/36b6fde7-959c-42d4-8040-255923060a39"
BIOMED = "https://job-boards.greenhouse.io/biomedrealty/jobs/4734146006"
PLANET = "https://job-boards.greenhouse.io/planetlabs/jobs/8460730"
PLANET_ACC = "https://job-boards.greenhouse.io/planetlabs/jobs/8458747"
STRIPE = "https://stripe.com/jobs/search?gh_jid=8496305"
ROBINHOOD = "https://boards.greenhouse.io/robinhood/jobs/8357464"
CARDINAL = "https://cardinalhealth.wd1.myworkdayjobs.com/en-US/EXT/job/Finance-Internship--Summer-2027-_20185915"
ZOETIS = "https://zoetis.wd5.myworkdayjobs.com/en-US/zoetis/job/Parsippany/Finance-Analyst--Rotational-Program---Full-Time-2027_JR00021984-1"
FIDELITY_CF = "https://fmr.wd1.myworkdayjobs.com/en-US/targeted/job/Westlake-TX/XMLNAME-2027-Undergraduate-Full-Time---Corporate-Finance_2133637"
PNC = "https://pnc.wd5.myworkdayjobs.com/en-US/External/job/Corporate---Institutional-Banking-Undergraduate-Intern---Commercial---Corporate-Banking_R243321"
MTB_BOS = "https://mtb.wd5.myworkdayjobs.com/en-US/Campus/job/Boston-MA/XMLNAME-2027-Corporate-Summer-Internship-Program--Corporate-Banking_R92505"
HUNT_CB = "https://huntington.wd12.myworkdayjobs.com/en-US/HNBcareers/job/Cincinnati-OH/July-2027-Corporate-Banking-Analyst_R0074820"
HL_TAS = "https://hl.wd1.myworkdayjobs.com/en-US/Campus/job/New-York-NY-USA/Summer-2027-Financial-Analyst--Class-of-2028---Transaction-Advisory-Services---Financial-Due-Diligence---Multiple-Locations_R2918"
HL_TAS_FT = "https://hl.wd1.myworkdayjobs.com/en-US/Campus/job/Houston-TX-USA/XMLNAME-2027-Financial-Analyst--Class-of-2027---Transaction-Advisory-Services---Financial-Due-Diligence---Houston_R3872"
HL_RE = "https://hl.wd1.myworkdayjobs.com/en-US/Campus/job/Chicago-IL-USA/Summer-2028-Financial-Analyst--Class-of-2029---Real-Estate-Valuation-and-Advisory-Services---Multiple-Locations_R3803"
PJT_RE = "https://pjtpartners.wd1.myworkdayjobs.com/en-US/Students/job/XMLNAME-2028-Summer-Analyst---Park-Hill-Real-Estate_R0003632"
BAIN_RE = "https://baincapital.wd1.myworkdayjobs.com/en-US/External_Public/job/XMLNAME-2028-Real-Estate-Summer-Analyst_REQ_108454"
BMO_AUD = "https://bmo.wd3.myworkdayjobs.com/en-US/External/job/Chicago-IL-USA/US-Corporate-Audit-Analyst--Summer-2027--Co-op-Internship----10-Weeks_R260032862-1"
CITI_IA = "https://citi.wd5.myworkdayjobs.com/en-US/2/job/Irving-Texas-United-States/Functions---Internal-Audit--Summer-Analyst--Dallas---USA--2027_26951372"
COIN_ACC = "https://job-boards.greenhouse.io/coinbase/jobs/8173991"
COIN_RISK = "https://job-boards.greenhouse.io/coinbase/jobs/8175447"
UMB_RISK = "https://umb.wd1.myworkdayjobs.com/UMBExternal/job/Kansas-City-MO/Risk-Reporting-and-Analytics-Intern_R-9856"
ICAP_RISK = "https://job-boards.greenhouse.io/icapitalnetwork/jobs/8938447002"
HOOD_RISK = "https://job-boards.greenhouse.io/robinhood/jobs/8421861"
FHLB_IN = "https://fhlbi.wd1.myworkdayjobs.com/FHLBI_Careers/job/Indianapolis/Market-Risk-Intern_R634"
FHLB_TX = "https://fhlb.wd1.myworkdayjobs.com/FHLB_Careers/job/Irving-TX/Market-Risk-Intern_REQ-449"
OPENSESAME = "https://job-boards.greenhouse.io/opensesame/jobs/8418223"
PM_TAX = "https://plantemoran.wd1.myworkdayjobs.com/en-US/pmexternalcareers/job/Chicago-Riverside-Plaza/XMLNAME-2027-Tax-Solutions-Group-Intern_JR-00438"
PM_28 = "https://plantemoran.wd1.myworkdayjobs.com/en-US/pmexternalcareers/job/Southfield/XMLNAME-2028-Audit-or-Tax-Intern_JR-01033-1"
ASSOC = "https://associatedbank.wd1.myworkdayjobs.com/external_careers/job/Green-Bay-433-Main/XMLNAME-2027-Corporate-Intern---Risk--Business-Resumption-_JR106559"
ACNB = "https://careers.rhsmith.umd.edu/jobs/acnb-bank-2027-summer-internship-program/"
CORSAIR_FPA = "https://careercentral.pitt.edu/jobs/corsair-financial-planning-and-analysis-fpa-ai-and-analytics-intern/"
CORSAIR_IA = "https://careercentral.pitt.edu/jobs/corsair-internal-audit-intern/"
TACTILE = "https://job-boards.greenhouse.io/tactilemedical/jobs/4528752009"
SCULPTOR = "https://sculptor.wd12.myworkdayjobs.com/en-US/Sculptor_External_Career_Site/job/Real-Estate-Intern--Acquisitions--Summer-2028_JR1104"
AMH = "https://amh.wd12.myworkdayjobs.com/en-US/External_Careers/job/Acquisitions-and-Dispositions-Intern_JR102445-1"
BMO_NY = "https://bmo.wd3.myworkdayjobs.com/en-US/External/job/New-York-NY-USA/Risk-Analyst--Summer-2027--Co-op-Internship----10-Weeks_R260032866-1"
BMO_CHI = "https://bmo.wd3.myworkdayjobs.com/en-US/External/job/Chicago-IL-USA/Risk-Analyst--Summer-2027--Co-op-Internship----10-Weeks_R260032864-1"
SSMR = "https://statestreet.wd1.myworkdayjobs.com/en-US/Global/job/State-Street-Enterprise-Risk-Management---Market-Risk-Internship---Summer-2027_R-801739"
BLK = "https://blackrock.tal.net/candidate/so/pm/1/pl/1/opp/11986-2027-Summer-Internship-Program-AMERS/"
BLKFAQ = "https://careers.blackrock.com/candidate-faqs-americas"
WELL = "https://www.wellington.com/en-us/institutional/about-wellington/campus-programs"
KPMG = "https://www.kpmguscareers.com/early-career/"
DCF = "https://apply.deloitte.com/en_US/careers/JobDetail/Consultative-Offerings-Investment-Banking-Summer-Analyst-Corporate-Finance/364072"
EYDATES = "https://www.ey.com/en_us/careers/early-careers-application-timelines-and-guidance"
SIE = "https://www.finra.org/registration-exams-ce/qualification-exams/securities-industry-essentials-exam"
VITA = "https://www.irs.gov/individuals/irs-tax-volunteers"
CHI = "https://chicagobusinessinstitute.org/how-to-apply/"
SEO = "https://career.seo-usa.org/apply-faq/"
BLS_FA = "https://www.bls.gov/ooh/business-and-financial/financial-analysts.htm"
BLS_AC = "https://www.bls.gov/ooh/business-and-financial/accountants-and-auditors.htm"
BLS_PFA = "https://www.bls.gov/ooh/business-and-financial/personal-financial-advisors.htm"
BLS_LO = "https://www.bls.gov/ooh/business-and-financial/loan-officers.htm"
SIFT_RISK = "https://sifter.finance/jobs/area/risk-compliance"
SIFT_WM = "https://sifter.finance/jobs/summer/2027/wealth-management"

# ------------------------------------------------------------- the math on these pages
# pay
assert round(23.35 * 40 * 10) == 9340
assert round(110_000 / 52) == 2115 and round(110_000 / 52 * 10, -2) == 21_200
assert round(120_000 / 52) == 2308
# budget variance (corporate finance)
assert 10_000 * 50 == 500_000 and 11_000 * 47 == 517_000
assert 10_000 * (50 - 30) == 200_000 and 11_000 * (47 - 31) == 176_000
assert 200_000 / (47 - 31) == 12_500
assert 1_000 * 20 - 3 * 11_000 - 1 * 11_000 == -24_000 == 176_000 - 200_000
# debt coverage (commercial banking), $M
_pay = 4 * .08 / (1 - 1.08 ** -7)
_ds = .4 + _pay
assert round(_pay, 2) == .77 and round(_ds, 2) == 1.17
assert round((2.4 - .6) / _ds, 2) == 1.54 and round((2.4 * .75 - .6) / _ds, 2) == 1.03
assert round(1.25 * _ds + .6, 2) == 2.06 and round(1 - (1.25 * _ds + .6) / 2.4, 2) == .14
# adjusted EBITDA (accounting, deal advisory), $M
assert round(5 + .6 + .25 - .15 - .12, 2) == 5.58 and round(.58 * 8, 2) == 4.64
# apartment building (real estate), $M
_noi = [1.2 * 1.03 ** i for i in range(6)]
_cash = sum(n - .72 for n in _noi[:5])
assert round(_noi[5], 2) == 1.39 and round(_cash, 2) == 2.77
assert round(_noi[5] / .06, 1) == 23.2 and round((_cash + _noi[5] / .06 - 12) / 8, 2) == 1.74
assert round(_noi[5] / .065, 1) == 21.4 and round((_cash + _noi[5] / .065 - 12) / 8, 2) == 1.52


def _npv(r, cap):
    f = [-8] + [n - .72 for n in _noi[:5]]
    f[5] += _noi[5] / cap - 12
    return sum(c / (1 + r) ** i for i, c in enumerate(f))


assert _npv(.1295, .06) > 0 > _npv(.1300, .06) and _npv(.097, .065) > 0 > _npv(.098, .065)
# client allocation (wealth), $000
assert round(1000 * .9 * .3) == 270 and round(880 * .6) == 528 and round(880 * .4) == 352
assert round(528 * .3, 1) == 158.4 and round(352 / 40, 1) == 8.8
# performance attribution (asset management), %
assert round(.4 * 15 + .6 * 4, 1) == 8.4 and round(.3 * 12 + .7 * 5, 1) == 7.1
assert round(.1 * (12 - 7.1) - .1 * (5 - 7.1), 1) == .7 and round(.4 * 3 - .6 * 1, 1) == .6
# family liquidity (family office), $M
assert 70 + 30 + 10 + 90 == 200 and round(70 * .7) + 30 + 10 == 89 and 89 - 30 - 14 == 45
assert round((90 + 30) / (90 + 30 + 45) * 100) == 73
# value at risk (risk management)
assert round(1.645 * .012 * 10_000_000) == 197_400
assert round(100 * sum(comb(250, k) * .05 ** k * .95 ** (250 - k) for k in range(19, 251))) == 5
assert 5_000_000 * .02 * .4 == 40_000

T = "Start training free"

GUIDES = [
    # ================================================================ 1. PILLAR
    dict(
        slug=PILLAR, parent="investment-banking-recruiting-timeline",
        h1="Finance internships: every type, pay, dates and how to get one",
        title="Finance Internships: Every Type, Pay and Dates | M&A Prep",
        desc="19 kinds of finance internships compared: what you do, real 2027 and 2028 pay, when each one hires, how hard it is, and what to do at age 17 to 21.",
        short="Finance internships run from $16 an hour at a small bank or advisory firm to more than $2,000 a week at a large investment bank. Most big-bank seats for summer 2027 are gone. Company finance, regional bank, accounting and wealth seats are still open, some into March and April 2027.",
        lede=["People say \"finance internship\" as if it were one job. It is at least 19, and their deadlines can fall more than a year apart. That is why a junior can feel finished in January while an airline, a homebuilder and a bank in Denver are all still reading resumes.",
              "Use the big table to pick a type, then the age table to see what is realistic for you right now. Each row links to a full guide with pay, dates, practice questions and open seats."],
        sections=[
            ("Three facts before you pick",
             tbl(["Question", "Number", "Source"], [
                 ["What does an average intern make?", "$23.35 an hour for bachelor's students, all fields. Ten weeks at 40 hours is $9,340 before tax.", x(NACE, "NACE 2026 report")],
                 ["Do interns get hired?", "71.8% were offered a job and 88.3% of those accepted. The overall intern-to-hire rate was 63.1%.", x(NACE26, "NACE 2026 report")],
                 ["Is every internship paid?", "No. 58% were paid in 2026, down from 62% a year earlier.", x(NACE_S, "NACE 2026 student survey")],
             ]) + p(f"Banks and funds often post a yearly number. It is not what you take home. $110,000 a year is about $2,115 a week, or roughly $21,200 before tax for ten weeks.")),
            ("Every type of finance internship compared",
             p("Pay is from one real posting per row, with the summer it belongs to. The difficulty column is our own read of how many seats exist and how early they go. Firms rarely publish acceptance rates, so treat it as an opinion.")
             + tbl(["Type", "What you do", "Posted pay", "When it hires", "How hard", "Best first step"], [
                 [a("investment-banking-internship", "Investment banking"), "Models and slides for company sales and stock or bond deals", x(WF_IB, "$2,115 a week") + " (Wells Fargo, 2028)", "First. Summer 2028 is open now.", "Very hard", "Accounting and valuation basics, then alumni calls"],
                 [a("private-equity-internship", "Private equity"), "Help decide which companies to buy", x("https://baincapital.wd1.myworkdayjobs.com/en-US/External_Public/job/XMLNAME-2028-Summer-Analyst--Path-into-Private-Equity_REQ_108451-1", "$2,100 a week") + " (Bain Capital, 2028)", "Large firms early, small firms by email", "Very hard", "Learn a paper LBO"],
                 [a("hedge-fund-internship", "Hedge fund"), "Research stocks and other bets", x("https://careers.point72.com/CSJobDetail?jobCode=CPA-0014081&amp;jobName=2027-point72-academy-investment-analyst-summer-internship-program-us&amp;locale=English&amp;location=New+York+%7C+San+Francisco+%7C+Chicago+%7C+West+Palm+Beach+%2F+Miami&amp;retURL=%2FCSCareerSearch", "$120,000 to $140,000 a year, prorated") + " (Point72, 2027)", "Early. Point72 sets no deadline.", "Very hard", "Write one full stock pitch"],
                 [a("quant-internship", "Quant"), "Math, code and trading research", x("https://careers.twosigma.com/careers/JobDetail/New-York-New-York-United-States-Quantitative-Researcher-Intern-2027-Summer/13945", "$5,800 a week") + " (Two Sigma, 2027)", "Early and rolling", "Very hard", "Probability problems and Python"],
                 [a("venture-capital-internship", "Venture capital"), "Meet startups, write investment memos", x("https://job-boards.greenhouse.io/galaxydigitalservices/jobs/6266798004", "$55 an hour") + " (Galaxy, 2027)", "Late and scattered", "Hard", "Write up five startups you would back"],
                 [a("private-credit-internship", "Private credit"), "Decide who gets a loan outside the banks", x("https://blueowl.wd1.myworkdayjobs.com/en-US/blue_owl_private/job/Alternative-Credit-Intern---Summer-2028_R-102509", "$2,115 a week") + " minimum (Blue Owl, 2028)", "Early. Ares opens as soon as January.", "Hard", "Learn coverage and leverage ratios"],
                 [a("restructuring-internship", "Restructuring"), "Advise companies that cannot pay their debt", x(PJT_RX, "$120,000 a year, prorated") + " (PJT Partners, 2028)", "Now for summer 2028", "Very hard", "Learn who gets paid first"],
                 [a("sales-and-trading-internship", "Sales and trading"), "Sit with a trading desk and its clients", x("https://higher.gs.com/roles/155539", "$110,000 a year, prorated") + " (Goldman, 2027)", "Early. Citi closed 2027 on November 6.", "Hard", "Follow one market daily"],
                 [a("equity-research-internship", "Equity research"), "Build models and write about public stocks", x(CIBC_ER, "$25 to $27 an hour") + " (CIBC Chicago, 2027)", "Mixed. Fidelity takes 2028 applications this winter.", "Hard", "Write a two-page stock note"],
                 [a("consulting-internship", "Consulting"), "Solve one business problem for a client", x("https://eyglobal.yello.co/jobs/O_x9q8HQoGeaeGgbXszQvQ?job_board_id=c1riT--B2O-KySgYWsZO1Q", "$45 an hour") + " (EY-Parthenon, 2027)", "Set windows. EY lists February 8 to 17.", "Hard", "Practice cases out loud"],
                 [a("asset-management-internship", "Asset management"), "Help run or sell funds", x(PIMCO, "$43.26 an hour") + " (PIMCO client team, 2027)", "Big firms from January to October the year before, pensions and insurers through January", "Medium to hard", "Know one fund and what it owns"],
                 [a("wealth-management-internship", "Wealth management"), "Help advisers look after families' money", x(BAIRD, "$20 an hour") + " (Baird, 2027)", "All winter and spring, office by office", "Easier", "Walk in or email a local office"],
                 [a("corporate-finance-internship", "Corporate finance"), "Budgets, forecasts and cash inside a company", x(FRONTIER, "$20.00 to $24.50 an hour") + " (Frontier Airlines, 2027)", "September to April", "Easier", "Get good at Excel"],
                 [a("corporate-banking-internship", "Corporate and commercial banking"), "Judge whether a business can repay a loan", x(KEYDEN, "$27 an hour plus $2,000") + " (KeyBank Denver, 2027)", "Large banks early, regional banks into January", "Medium", "Learn to read a cash flow statement"],
                 [a("accounting-internship", "Accounting"), "Audit, tax or deal checks", x(PM_28, "$36 an hour") + " (Plante Moran, 2028)", "Big 4 a year ahead, others rolling", "Medium", "Two accounting classes and a 3.0"],
                 [a("real-estate-private-equity-internship", "Real estate private equity"), "Price buildings and plan the sale", x(AMH, "$22 an hour") + " (AMH acquisitions, 2027)", "Small firms in winter, large firms early", "Medium to hard", "Build one property model"],
                 [a("family-office-internship", "Family office"), "Invest and organize one rich family's money", "$2,800 to $3,461 a week (Dalio, 2027, the top end, now closed)", "No season", "Hard to find", "Ask alumni, then email"],
                 [a("risk-management-internship", "Risk management"), "Measure what could go wrong and say so", x(ASSOC, "$16.02 to $27.46 an hour") + " (Associated Bank, 2027)", "Fall to January", "Medium", "Statistics and Excel"],
                 [a("search-fund-internship", "Search fund"), "Help one buyer find a small company", "Unpaid with credit up to about $25 an hour. See the guide.", "All year", "Easiest deal seat", "One good cold email"],
             ])),
            ("Which finance internship fits me?",
             tbl(["If this sounds like you", "Start with", "Skip for now"], [
                 ["I want the hardest, best-paid start and can work late nights", a("investment-banking-internship", "Investment banking"), "Wealth management"],
                 ["I like companies more than markets, and I want evenings", a("corporate-finance-internship", "Corporate finance"), "Sales and trading"],
                 ["I like people and explaining things", a("wealth-management-internship", "Wealth management") + " or " + a("corporate-banking-internship", "commercial banking"), "Quant"],
                 ["I read about stocks for fun", a("equity-research-internship", "Equity research") + " or " + a("asset-management-internship", "asset management"), "Audit"],
                 ["I am strong in math and code", a("quant-internship", "Quant") + " or " + a("risk-management-internship", "risk"), "Wealth management"],
                 ["I want a skill that always gets hired", a("accounting-internship", "Accounting"), "Venture capital"],
                 ["I want deals but have no name-brand school", a("search-fund-internship", "Search fund") + " or a small " + a("private-equity-internship", "private equity") + " firm", "Large hedge funds"],
                 ["I walk through buildings and guess the rent", a("real-estate-private-equity-internship", "Real estate"), "Consulting"],
             ])),
            ("What to do at 17, 18, 19, 20 and 21",
             tbl(["Age", "You are probably", "What is real right now", "Go to"], [
                 ["17", "High school senior", "Almost no finance internships take high school students. One that does: the paid " + x(CHI, "Chicago Summer Business Institute") + " for city students, applications February 1 to March 31. Otherwise a paid summer job beats a fake title.", a("high-school-finance-internships", "High school guide")],
                 ["18", "College freshman (class of 2030)", "Small banks, accounting teams and local wealth offices. Some 2027 postings only ask for one finished year of college.", a("finance-internships-for-freshmen", "Freshman guide")],
                 ["19", "Sophomore (class of 2029)", "Two jobs at once: apply for summer 2028 at banks now, and find any finance seat for summer 2027. " + x(GS28, "Goldman Sachs") + " opened its 2028 summer form on January 1 for some businesses.", a("sophomore-finance-internships", "Sophomore guide")],
                 ["20", "Junior (class of 2028)", "The most open seats are for you. If you have a seat, plan the return offer. If you do not, apply this week.", a("junior-year-finance-internships", "Junior guide") + ", " + a("no-internship-junior-year-finance", "no internship yet") + ", " + a("how-to-get-a-return-offer", "return offers")],
                 ["21", "Senior (class of 2027)", "Full-time roles starting summer 2027, rotational programs, and firms that take recent graduates as interns.", a("full-time-investment-banking-recruiting", "Full-time banking") + ", " + a("finance-rotational-programs", "rotational programs") + ", " + a("finance-jobs-without-internship", "jobs without an internship") + ", " + a("finance-internship-after-graduation", "after graduation")],
             ])),
            ("Seats with a deadline still ahead",
             tbl(["Employer", "Role", "Pay", "Apply by"], [
                 [x(CAPRI, "Capri Holdings"), "Finance, treasury, planning, internal audit (New York area)", "$20 an hour", "January 4, 2027"],
                 [x(EMERSON, "Emerson Collective"), "Finance, eight weeks (San Francisco)", "$25 an hour", "January 5, 2027, 3 PM Eastern"],
                 [x(CIBC_ER, "CIBC"), "Stock research for the bank's investment team (Chicago)", "$25 to $27 an hour", "Listing ends January 8, 2027"],
                 [x(BIOMED, "BioMed Realty"), "Finance and asset planning (San Diego)", "$21 to $25 an hour", "January 8, 2027"],
                 [x(BMO_NY, "BMO"), "Risk, ten weeks (New York, Chicago)", "$45,000 to $110,000 a year, by city", "January 14, 2027"],
                 [x(KEYDEN, "KeyBank"), "Commercial bank credit (Denver)", "$27 an hour plus $2,000", "January 15, 2027"],
                 [x(BOH, "Bank of Hawaii"), "Summer intern program (Honolulu)", "$19 an hour", "January 18, 2027"],
                 [x(TNT, "Tennessee Treasury"), "Mostly virtual, ten weeks", "Paid, rate not listed", "January 29, 2027"],
                 [x(WEBBANK, "WebBank"), "Credit and counterparty risk (New Jersey)", "Paid, see posting", "January 31, 2027"],
                 [x(PLANET, "Planet Labs"), "Budgets and forecasts, or accounting (San Francisco)", "$35 or $40 an hour", "January 31, 2027, 11:45 PM Pacific"],
                 [x(OPENSESAME, "OpenSesame"), "Accounting and finance, fully remote", "$20 an hour", "February 14, 2027"],
                 [x(PULTE, "PulteGroup"), "Finance, several cities", "$21 to $27 an hour", "March 12, 2027"],
                 [x(FRONTIER, "Frontier Airlines"), "Treasury (Denver)", "$20.00 to $24.50 an hour", "April 16, 2027"],
             ]) + p("All 13 were open when we checked on January 2, 2027, so skip any row whose date has gone by. A deadline is the last day, not the plan. Pulte says it closes each role as it fills.")),
            ("Finance internships by firm",
             p("Dates, pay, rules and rounds for the names people search most.")
             + ul("<b>Large banks:</b> " + ", ".join(a(s + "-internship", n) for s, n in [("goldman-sachs", "Goldman Sachs"), ("jpmorgan", "JPMorgan"), ("morgan-stanley", "Morgan Stanley"), ("bank-of-america", "Bank of America"), ("citi", "Citi"), ("wells-fargo", "Wells Fargo")]),
                  "<b>Advisory banks:</b> " + ", ".join(a(s + "-internship", n) for s, n in [("evercore", "Evercore"), ("lazard", "Lazard"), ("jefferies", "Jefferies")]),
                  "<b>Investors and traders:</b> " + ", ".join(a(s + "-internship", n) for s, n in [("blackstone", "Blackstone"), ("kkr", "KKR"), ("apollo", "Apollo"), ("blackrock", "BlackRock"), ("fidelity", "Fidelity"), ("citadel", "Citadel"), ("jane-street", "Jane Street")]),
                  "<b>Consulting:</b> " + ", ".join(a(s + "-internship", n) for s, n in [("mckinsey", "McKinsey"), ("bcg", "BCG"), ("bain", "Bain")]),
                  "<b>Big 4:</b> " + ", ".join(a(s + "-internship", n) for s, n in [("deloitte", "Deloitte"), ("pwc", "PwC"), ("ey", "EY"), ("kpmg", "KPMG")]))),
            ("How to get one in six steps",
             ol(f"Pick two types, not nine. One reach, one that is still hiring.",
                f"Fix the page they see first: {a('finance-internship-resume', 'your resume')}. One page, numbers in most lines.",
                "Apply to ten open postings in the first week. Newest first.",
                f"Write to five people at those firms and ask for {a('how-to-prepare-for-a-coffee-chat', 'a short call')}.",
                f"Practice {a('finance-internship-interview-questions', 'the questions everyone asks')} until you stop sounding rehearsed.",
                f"Know the rules before an offer comes, especially a {a('exploding-offer-finance', 'short deadline on an offer')}.")
             + p(f"Cannot move for the summer? See {a('remote-finance-internships', 'remote finance internships')}. Missed summer completely? {a('off-cycle-finance-internships', 'Off-cycle internships')} run in fall and spring. Finished one and got no offer? {a('no-return-offer-finance', 'Start here')}.")),
            ("Open and upcoming right now", openings(text="^(?!citi 2027 markets).*2027", limit=15, title="2027 programs")),
            ("Sources", sources(
                ("NACE internships page", NACE, "average intern pay, conversion rate, offers per 100 students"),
                ("NACE 2026 Internship and Co-op Report", NACE26, "offer and acceptance rates"),
                ("NACE 2026 student survey highlights", NACE_S, "share of internships that were paid"),
                ("US Department of Labor, Fact Sheet 71", DOL, "when an unpaid internship is legal"),
                ("Frontier Airlines posting", FRONTIER, "pay by class year and deadline"),
                ("Capri Holdings posting", CAPRI, "pay and deadline"),
                ("PulteGroup posting", PULTE, "pay and deadline"),
                ("KeyBank Denver posting", KEYDEN, "pay and deadline"),
                ("Bank of Hawaii posting", BOH, "pay and deadline"),
                ("Tennessee Treasury internship page", TNT, "dates and deadline"),
                ("WebBank posting on Built In", WEBBANK, "deadline"),
                ("CIBC posting", CIBC_ER, "pay and end date"),
                ("BMO posting, New York", BMO_NY, "pay range and deadline"),
                ("BMO posting, Chicago", BMO_CHI, "pay range and deadline"),
                ("Emerson Collective posting", EMERSON, "pay and deadline"),
                ("BioMed Realty posting", BIOMED, "pay and deadline"),
                ("Planet Labs planning posting", PLANET, "pay and deadline"),
                ("Planet Labs accounting posting", PLANET_ACC, "pay and deadline"),
                ("OpenSesame posting", OPENSESAME, "pay and deadline"),
                ("Goldman Sachs 2028 summer analyst program", GS28, "opened January 1"),
                ("Dalio Family Office copy on ApplyAll", "https://applyall.com/jobs/us/2027-summer-intern-investment-global-macro-at-dforeferrals-jc_8e00042d8307ecc1f07959e3", "the family office pay figure"),
                ("Ares early careers", "https://www.ares.com/us/careers/early-careers", "application windows"),
                ("Fidelity asset management students", "https://jobs.fidelity.com/en/students/asset-management/", "equity research timing"),
                ("EY application timelines", EYDATES, "February window, no year printed"),
                ("Citi markets posting", "https://citi.wd5.myworkdayjobs.com/en-US/2/job/Markets---Sales-and-Trading--Summer-Analyst--New-York-City---US--2027_25928736", "closing date"),
                ("Greenberg Advisors posting", "https://greenberg-advisors.com/wp-content/uploads/2026/10/GA-Investment-Banking-Internship_10-19-26.pdf", "the $16 an hour low end, after an unpaid training period"),
                ("Chicago Summer Business Institute", CHI, "high school eligibility and dates"),
                note="All other pay figures link straight to the posting in the table. Checked January 2, 2027. Most rows are from one posting, so your office may pay more or less.")),
        ],
        faqs=[
            ("Is it too late to get a finance internship for summer 2027?", "No, unless you only want a large investment bank. As of January 2, 2027 there are open seats at companies, regional banks, accounting firms and wealth offices, with deadlines from January 4 to April 16, 2027."),
            ("What finance internship pays the most?", "Quant trading and research. Two Sigma posts $5,800 a week for bachelor's students in summer 2027. Large banks post around $110,000 a year, prorated, which is about $2,115 a week."),
            ("Can a freshman get a finance internship?", f"Yes, mostly at smaller employers. Some 2027 postings ask only that you finish your first year and are 18. {a('finance-internships-for-freshmen', 'The freshman guide')} lists where to look."),
            ("Are unpaid finance internships legal?", "Sometimes. For companies run for profit, the US Department of Labor asks who benefits most. If it is the company, you are an employee and must get at least minimum wage. Real work for no pay is a warning sign."),
            ("How do I find finance internships near me?", "Search the career pages of banks, credit unions, hospitals, insurers and any company with a headquarters in your area. Then add your city to the search. Local offices often post late, and most applicants never look past the national programs."),
            ("Does an internship actually help you get a job?", "NACE's 2025 survey found students with a paid internship got 85 full-time offers per 100 students, against 77 for students with none. The bigger gain is the offer from the place you interned."),
        ],
        related=["finance-internship-resume", "finance-internship-interview-questions", "investment-banking-internship", "corporate-finance-internship", "junior-year-finance-internships", "sophomore-finance-internships", "off-cycle-finance-internships", "how-to-get-a-return-offer"],
        cta=("Track every open internship in one place and get the new ones first.", "See open internships", "#recruit"),
    ),

    # ================================================================ 2. ASSET MANAGEMENT
    dict(
        slug="asset-management-internship", parent=PILLAR,
        h1="Asset management internship: pay, seats still open and what you really do",
        title="Asset Management Internship 2027: Pay and Dates | M&A Prep",
        desc="Asset management internship pay for summer 2027, from $17.88 at a state pension to $59.13 at BlackRock, who is still hiring, and how performance is measured.",
        short="An asset management internship puts you at a firm that invests other people's money through funds. Posted summer 2027 pay ran from $17.88 an hour at a state pension to $59.13 at BlackRock. Most big fund companies filled early, but PIMCO, New York Life, Conning and Baird still listed seats on January 2, 2027.",
        lede=["Most asset management interns never pick a stock. They explain funds to clients, check numbers, or compare one manager with another. The stock-picking seats are few, and they often want a stock pitch you have already written.",
              "The other seats are still a good way in, and in January they are most of what is left."],
        sections=[
            ("Pay and deadlines, summer 2027",
             tbl(["Employer", "Work", "Pay", "Who can apply", "Status"], [
                 [x(CIBC_ER, "CIBC"), "Stock research for the bank's investment team, Chicago, about ten weeks", "$25 to $27 an hour", "Graduating December 2027 or June 2028, 3.2 GPA", "Listing ends January 8, 2027"],
                 [x("https://career.mercy.edu/jobs/new-york-life-insurance-company-summer-2027-new-york-life-investment-internship-institutional-client-group-icg/", "New York Life Investments"), "Large-client team, New York", "$27 an hour plus $3,000", "Graduating December 2027 to June 2029", "University listing ends January 27, 2027"],
                 [x(TNT, "Tennessee Treasury"), "The state office that includes the pension system, mostly virtual", "Paid, rate not listed", "Undergraduates, graduate students, recent graduates", "Final deadline January 29, 2027"],
                 [x(PIMCO, "PIMCO"), "Client account analyst, Newport Beach, Austin or New York, ten weeks", "$43.26 an hour", "Any major, 3.2 GPA, graduating December 2027 to June 2028", "No date listed. Open January 2."],
                 [x(CONNING, "Conning"), "Credit research on company bonds, Hartford, June 7 to August 13", "$25 an hour", "Graduating December 2027 to June 2028", "No date listed. Open January 2."],
                 [x(BAIRD_AM, "Baird"), "Research team data and analysis, Milwaukee", "Rate not listed", "Graduating December 2027 or later", "No date listed. Posted December 18."],
             ]) + p(f"Already closed for 2027: {x(WELL, 'Wellington')} on October 2, BlackRock ($45.67 to $59.13 an hour for investments seats), Pennsylvania's school pension on December 24 ($17.88), and Wilshire and Marsh at the end of December. More on the biggest name in the {a('blackrock-internship', 'BlackRock internship guide')}.")),
            ("Four desks, four different summers",
             tbl(["Desk", "A normal week", "You need"], [
                 ["Research", "Read company filings, update a model, sit in on calls with management", f"A finished pitch. Start with {a('how-to-pitch-a-stock-interview', 'how to pitch a stock')}."],
                 ["Portfolio and risk", "Pull holdings, check limits, explain why the fund beat or missed its index", "Excel, some statistics"],
                 ["Client and product", "Build client reports, prepare meetings, answer questions about fees and returns", "Clear writing"],
                 ["Manager research", "Score outside funds for pensions and families", "Patience with long documents"],
             ])),
            ("The question every desk asks: did we win, and why?",
             problem("Explain a good year",
                     "Your fund held 40% in tech, which returned 15%, and 60% in everything else, which returned 4%. The index held 30% in tech, which returned 12%, and 70% in everything else, which returned 5%. How much did the fund win by, and was it the bet or the picks? (Made-up numbers.)",
                     [("Fund return", "40% x 15% + 60% x 4%", "8.4%"),
                      ("Index return", "30% x 12% + 70% x 5%", "7.1%"),
                      ("Win", "8.4% - 7.1%", "1.3 points"),
                      ("From owning more tech", "10% x (12% - 7.1%) and -10% x (5% - 7.1%)", "0.7 points"),
                      ("From picking within groups", "40% x (15% - 12%) + 60% x (4% - 5%)", "0.6 points"),
                      ("After a 0.65% fee", "1.3 - 0.65", "0.65 points")],
                     "A little over half the win came from owning more tech, not from choosing better stocks. And the picks outside tech lost. Half of the total win then went to fees. Say that in an interview and you sound like someone who has done the job.")),
            ("Dates by class year",
             ol("<b>Juniors, age 20 (class of 2028).</b> Send CIBC first, because its listing ends January 8. Then PIMCO, Conning and New York Life, and Tennessee before January 29. Your fallback is a client or operations seat, which can still turn into a full-time offer.",
                f"<b>Seniors, age 21 (class of 2027).</b> Most summer programs want people who go back to school. Look at full-time seats instead. {x(VOYA, 'Voya')} posted an entry-level equity research job in New York on December 28 for December 2026 to summer 2027 graduates, at $75,000 to $90,000. Tennessee says recent graduates can apply to its internship.",
                f"<b>Sophomores, age 19 (class of 2029).</b> You have two targets. For this summer, New York Life takes graduates through June 2029 and Baird sets no latest date. For summer 2028, Wellington says its program is built for sophomores and juniors, and Fidelity takes research applications in {x('https://jobs.fidelity.com/en/students/asset-management/', 'winter 2027')}. BlackRock says its investing applications {x(BLKFAQ, 'open in January')} and are read in February and March. That is this month, so check its site every week. See {a('sophomore-finance-internships', 'sophomore programs')}.",
                "<b>Freshmen, age 18 (class of 2030).</b> Big firms will not look yet, though nothing in Baird's Milwaukee graduation rule shuts you out. Join the student investment fund and ask for the boring job, such as tracking the portfolio each week. That is the portfolio desk in small form.",
                "<b>High school seniors, age 17.</b> No fund company internship to point you to. Pick one public fund, read its yearly report, and write one page on why it beat or lost to its index.")),
            ("Three questions you will get",
             qa([("Active or passive?", "Passive funds copy an index for a very low fee. Active funds try to beat it and charge more. A fair answer says when active can earn its fee, for example in small companies that few people study, and admits that the fee is a certain cost and the win is not."),
                 ("Pitch me a stock.", f"Give the name, what the market believes, what you believe that is different, the number that proves it, and what would make you wrong. Two minutes. The {a('equity-research-interview-questions', 'equity research questions')} go deeper."),
                 ("Why asset management and not banking?", "Say you would rather own the result than finish the deal. Then name one investment you followed for months and what you learned when it moved against you.")])),
            ("Is it good for investment banking?",
             p(f"It helps, but less than you hope. Banks like the markets knowledge and the name. They will still test accounting and valuation, and a client-report summer does not teach either. It leads more naturally to {a('equity-research-internship', 'equity research')}, {a('wealth-management-internship', 'wealth management')} or a full-time seat at the same firm.",
               "The honest downside: research teams are small and people stay for years, so openings are rare. Ask in the interview how many past interns got full-time offers, and on which desk.",
               f"The long-run pay is solid. The US median for financial and investment analysts was {x(BLS_FA, '$102,740 in May 2025')}. That covers all ages, not first-years.")),
            ("Open and upcoming right now", openings(text="blackrock|pimco|t\\. rowe|wellington|asset management|investment management|invesco", limit=10)),
            ("Sources", sources(
                ("Pennsylvania job bulletin, PSERS investment intern", PSERS, "pay, rules, closing date"),
                ("New York Life listing at Mercy University", "https://career.mercy.edu/jobs/new-york-life-insurance-company-summer-2027-new-york-life-investment-internship-institutional-client-group-icg/", "pay, class years, end date"),
                ("CIBC", CIBC_ER, "pay, GPA, class years, end date"),
                ("Conning", CONNING, "pay, dates, class years"),
                ("Baird asset management research", BAIRD_AM, "graduation rule and posting date"),
                ("Voya equity research associate", VOYA, "pay and graduation window"),
                ("Wilshire posting", "https://jobs.smartrecruiters.com/WilshireAdvisorsLLC/744000162833240-internship-investment-solutions-summer-2027-", "closed"),
                ("Marsh posting", "https://mmc.wd1.myworkdayjobs.com/en-US/MMC/job/Marsh-People-and-Investments--Investment-Analyst-Internship--Boston--College-Program-2027_R_368735", "closed"),
                ("Tennessee Treasury", TNT, "dates, eligibility, virtual format"),
                ("PIMCO", PIMCO, "pay, cities and eligibility"),
                ("BlackRock careers", BLK, "length, pay, graduation window"),
                ("BlackRock candidate FAQ, Americas", BLKFAQ, "when each area opens"),
                ("Wellington campus programs", WELL, "class years and closing date"),
                ("Fidelity students", "https://jobs.fidelity.com/en/students/asset-management/", "2028 research timing"),
                ("US Bureau of Labor Statistics, financial analysts", BLS_FA, "median pay"))),
        ],
        faqs=[
            ("How much do asset management interns make?", "Postings for summer 2027 ranged from $17.88 an hour at Pennsylvania's school pension to $45.67 to $59.13 for BlackRock investments interns. Mid-size firms and insurers cluster around $25 to $27."),
            ("When do asset management internships open?", "It depends on the firm. BlackRock opens investing seats in January, about 17 months before the summer, and client and corporate seats in March. Wellington closed its 2027 round on October 2, 2026. Pensions, insurers and consultants post later, through January."),
            ("Are there remote asset management internships?", "A few. Tennessee's state Treasury internship is mostly virtual, with at least three visits to the Nashville office all summer. Pennsylvania's school pension, now closed for 2027, allowed remote work inside the state after training. Investment teams at large managers usually want you in the office."),
            ("What is the difference between asset management and wealth management?", f"Asset managers run the funds. Wealth managers look after the people who buy them. {a('wealth-management-internship', 'Wealth management internships')} are easier to get and involve more client contact."),
        ],
        related=["blackrock-internship", "fidelity-internship", "equity-research-internship", "wealth-management-internship", "hedge-fund-internship", "how-to-pitch-a-stock-interview", PILLAR],
        cta=("Asset management interviews turn on one good pitch. Practice yours with instant feedback.", T, "#interview"),
    ),

    # ================================================================ 3. WEALTH MANAGEMENT
    dict(
        slug="wealth-management-internship", parent=PILLAR,
        h1="Wealth management internship: what it pays, who takes freshmen, and who is still hiring",
        title="Wealth Management Internship 2027: Pay and Openings | M&A Prep",
        desc="Wealth management internships for summer 2027 pay about $17 to $40 an hour and many are still open. See who takes freshmen, a client case, and real downsides.",
        short="A wealth management internship means helping financial advisers serve families: plans, account reviews and meeting prep. Summer 2027 postings pay from $17 to $40 an hour, and many are still open in January. Baird alone hires branch by branch at $20 an hour, and its rules let current freshmen apply.",
        lede=["This may be the easiest finance internship to get. It is also the easiest one to waste. In a good office you build financial plans and sit in client meetings. In a bad one you make cold calls from a list and learn nothing.",
              "The seats are local and fill one office at a time, so most of your competition lives near you. Early January is a fine time to start."],
        sections=[
            ("Who is hiring for summer 2027",
             tbl(["Firm", "Where", "Pay", "Rules on class year"], [
                 [x(BAIRD, "Baird"), "Many branches. Roseville, California was posted December 30, and " + x(BAIRD_CHI, "Chicago") + " is open too.", "$20 an hour", "Graduating December 2027 or later, so freshmen to juniors"],
                 [x(CORIENT, "Corient"), "Chicago, June to August, in the office five days", "$35.50 an hour", "Rising juniors or seniors. Rising sophomores are welcome."],
                 [x(CORIENT_EQ, "Corient, stock strategy team"), "Boston, Chicago or New York", "$37.50 to $40 an hour", "Rising seniors"],
                 [x(CERITY, "Cerity Partners"), "Baltimore, posted December 29. Other cities too.", "Paid, rate not listed", "Undergraduates with a 3.2 GPA"],
                 [x("https://app.joinrunway.io/job/cmx6okf30000j8k4dnhb4y4x7", "UBS advice center"), "Weehawken, New Jersey", "$33.65 an hour", "Graduating December 2027 to June 2028, 3.2 GPA"],
                 [x(BRIGHTON, "Brighton Jones"), "Seattle or " + x(BRIGHTON_AZ, "Scottsdale") + ", June 14 to August 5", "$23 in Seattle, $17 in Scottsdale", "On track for a bachelor's. People who applied by December 1 went first."],
                 [x("https://builtin.com/job/financial-planning-intern-albuquerque-nm-summer-2027/13691036", "Allworth Financial"), "Albuquerque. Job board listing runs to January 16, 2027.", "$20 an hour, part-time", "Students working toward the CFP, a planning license"],
                 [x("https://willisjohnsonwealth.applytojob.com/apply/8BO1PK3daa/Wealth-Management-Internship-Summer-2027", "Willis Johnson"), "Houston, three to five interns", "$18 an hour for undergraduates", "Juniors, seniors and recent graduates, 3.2 GPA"],
                 [x(SIFT_WM, "Empower"), "Wealth team, Boston", "$22 to $24 an hour", "Class of 2028. Job board says apply by January 5, 2027."],
                 [x(ACNB, "ACNB Bank"), "Gettysburg, Pennsylvania, wealth team", "Paid hourly, rate not listed", "Rising sophomores and up. Listing ends January 14, 2027."],
             ]) + p("For scale, Morgan Stanley's national wealth program for 2027 posted $52.89 an hour. Its deadline was March 13, 2026, more than a year before the summer began. One local Morgan Stanley office in Denver paid $20. Same logo, different job.")),
            ("What the week looks like",
             p(f"Cerity's posting is a fair picture. Interns shadow client meetings, use planning software, help prepare performance reports, research tax questions and build spreadsheets for plans. UBS interns also study for the SIE, a basic industry exam.")
             + ul("<b>Before a meeting:</b> pull the accounts, update net worth, list what changed since last time.",
                  "<b>During:</b> sit quietly, take notes, spot what the client worries about.",
                  "<b>After:</b> write the follow-up, open the paperwork, log everything.")),
            ("A client case to practice",
             problem("The $1 million client who is nearly retired",
                     "A client is 62 and has $1,000,000, with 90% in stocks. She needs $120,000 for a house in 12 months. From age 65 she will spend $40,000 a year from the account. What worries you, and what mix would you discuss with her adviser? (Made-up case. Not advice.)",
                     [("Damage if stocks fall 30% today", "$900,000 x 30%", "$270,000 lost"),
                      ("Set aside the house money", "$1,000,000 - $120,000", "$880,000 left to invest"),
                      ("Try 60% stocks, 40% bonds", "$880,000 x 60% and 40%", "$528,000 and $352,000"),
                      ("Same 30% fall", "$528,000 x 30%", "$158,400 lost"),
                      ("Years of spending in bonds", "$352,000 / $40,000", "8.8 years")],
                     "The house money should not be in stocks at all, because she needs it in a year. With 60/40 on the rest, bonds alone cover almost nine years of spending, so she is not forced to sell stocks after a crash. Then ask what she would do if the account fell by $158,000. Her answer matters more than the math.")
             + p("Good interns finish with questions: Is the money in a retirement account? What about Social Security? Does she have other savings? An interviewer is listening for that.")),
            ("Which offices take your year",
             tbl(["You", "Where you stand", "This month"], [
                 ["Junior, 20", "Fits nearly every row above", "Send five applications, then email two advisers in the same office. Ask what share of interns came back full time."],
                 ["Senior, 21", "Willis Johnson takes recent graduates. Most others want you back in school.", "Look for full-time client service or associate adviser jobs. Pass the SIE first and put it at the top of your resume."],
                 ["Sophomore, 19", "Baird and Corient's Chicago office fit you. So does Cerity on paper.", f"Take this summer here, and use fall to aim at {a('investment-banking-recruiting-sophomore-year', 'banking for summer 2028')} if that is the real goal."],
                 ["Freshman, 18", "Baird's graduation rule includes you. Corient in Chicago and ACNB take rising sophomores.", "You can sit the SIE at 18 without a firm. It costs $100 and shows you mean it."],
                 ["High school senior, 17", "No posting here takes you", "Ask one local adviser for a 20-minute visit. If you are under 18, have a parent or teacher read your email and come along or stay on the call."],
             ]) + p(f"SIE rules come straight from {x(SIE, 'FINRA')}: open to anyone 18 or older, 75 questions, results good for four years. Passing it does not let you sell anything.")),
            ("Questions that sort good interns from bad ones",
             qa([("The market drops 15% and a client wants to sell everything. What do you say?", "You are an intern, so first you get the adviser. Then show you know the shape of a good answer: listen, ask what changed in the client's life, go back to the plan they agreed to, and check how many years of spending sit in safe money."),
                 ("How does the firm make money?", "Usually a yearly percentage of what it manages. At 1%, a $1,000,000 client pays $10,000 a year. Some firms earn commissions on products instead. Know which one you are talking to."),
                 ("Are you comfortable selling?", "Be honest. Advisers build their own client list, and early years are mostly that. \"I like helping people and I can handle hearing no\" is better than pretending it is not sales.")])),
            ("What nobody tells you",
             ul("<b>Some offices are really call centers.</b> Ask how much of the day is outbound calling, and whether interns get a planning project.",
                f"<b>Pay later can be great or thin.</b> The US median for advisers was {x(BLS_PFA, '$105,070 in May 2025')}, but it depends on the clients you bring in, and the field is projected to grow just 1% over ten years.",
                f"<b>Bankers rank it low.</b> It proves you are professional and can talk to people. It does not prove you can model. Pair it with {a('dcf-interview-questions', 'DCF practice')} if you want to switch.",
                "<b>Walk away if they want money from you</b> for training, or ask for a list of your family and friends to call.")),
            ("Open and upcoming right now", openings(text="wealth|financial planning|fisher investments", limit=10)),
            ("Sources", sources(
                ("Baird, Roseville", BAIRD, "pay and graduation rule"),
                ("Baird, Chicago", BAIRD_CHI, "same rule, still open January 2"),
                ("Corient, Chicago", CORIENT, "pay and class years"),
                ("Corient, stock strategy", CORIENT_EQ, "pay, cities, class year"),
                ("Cerity Partners, Baltimore", CERITY, "tasks, GPA, still open January 2"),
                ("UBS posting copy on Runway", "https://app.joinrunway.io/job/cmx6okf30000j8k4dnhb4y4x7", "pay, SIE study, eligibility"),
                ("Allworth posting on Built In", "https://builtin.com/job/financial-planning-intern-albuquerque-nm-summer-2027/13691036", "pay and end date"),
                ("Willis Johnson", "https://willisjohnsonwealth.applytojob.com/apply/8BO1PK3daa/Wealth-Management-Internship-Summer-2027", "pay and class size"),
                ("Sifter wealth management list", SIFT_WM, "Empower row, as of January 1, 2027"),
                ("ACNB listing at the University of Maryland", ACNB, "class years and end date"),
                ("Morgan Stanley wealth posting copy on Zing", "https://www.zing.com/jobdetails?jobIdHash=08a53b2fddb41b263572bf2b6b1a1b8e", "national program pay and deadline"),
                ("Morgan Stanley Denver office posting", "https://morganstanley.eightfold.ai/careers/job/549801919001", "$20 an hour"),
                ("Brighton Jones, Seattle", BRIGHTON, "pay, dates, priority date"),
                ("Brighton Jones, Scottsdale", BRIGHTON_AZ, "the $17 low end"),
                ("FINRA, SIE exam", SIE, "age, cost and format"),
                ("US Bureau of Labor Statistics, financial advisers", BLS_PFA, "median pay and outlook"))),
        ],
        faqs=[
            ("How much does a wealth management internship pay?", "Local offices post $17 to $20 an hour for summer 2027. Larger firms pay more: UBS lists $33.65 and Corient $35.50 to $40. Morgan Stanley's national program listed $52.89 and closed in March 2026."),
            ("Can freshmen get a wealth management internship?", "Yes. Baird's 2027 postings ask only for graduation in December 2027 or later, which includes current freshmen. Corient's Chicago office says rising sophomores are welcome, and ACNB Bank takes them too."),
            ("Is a wealth management internship good for investment banking?", "It is a fair first line on a resume for a freshman or sophomore. For a junior it is a weaker bridge, because it does not involve deals or modeling. Get the finance basics somewhere else at the same time."),
            ("Do I need a license to be an intern?", "No. Interns support licensed advisers. UBS prefers interns who pass the SIE before they start, but does not require it. The exam costs $100 and is open to anyone 18 or older."),
            ("How do I find one near me?", "Use the office finder on the websites of large brokerages, then search for independent advisers in your city. Email the branch manager directly. Many small offices never post a job at all."),
        ],
        related=["finance-internships-for-freshmen", "asset-management-internship", "family-office-internship", "morgan-stanley-internship", "remote-finance-internships", "coffee-chat-questions", PILLAR],
        cta=("Advisers hire people who can hold a conversation. Practice the ones that matter.", T, "#coffee"),
    ),

    # ================================================================ 4. CORPORATE FINANCE
    dict(
        slug="corporate-finance-internship", parent=PILLAR,
        h1="Corporate finance internship: planning and treasury seats still open for summer 2027",
        title="Corporate Finance Internship 2027: FP&A, Treasury | M&A Prep",
        desc="Corporate finance internships pay $20 to $40 an hour and hire later than banks. Real FP&A and treasury seats open to April 2027, plus a budget problem to try.",
        short="A corporate finance internship puts you inside one company's finance team, working on budgets (FP&A), cash (treasury) or controls. Most summer 2027 postings pay $20 to $40 an hour. Many are open now: Frontier Airlines takes treasury applications until April 16, 2027, and PulteGroup until March 12.",
        lede=["If you missed banking, read this page first. Every company with a few hundred people has a finance team, and those teams hire interns months after Wall Street stops.",
              f"One warning on the name. Inside a bank, \"corporate finance\" can mean {a('corporate-finance-vs-m-and-a', 'deal work')}. On this page it means the finance department of a normal company: an airline, a homebuilder, a toy maker."],
        sections=[
            ("Still taking applications for summer 2027",
             tbl(["Company and team", "Pay an hour", "Who", "Deadline"], [
                 [x(CAPRI, "Capri Holdings, finance teams") + " (New York and New Jersey)", "$20, 32 hours a week", "Rising juniors and seniors, graduates within a year", "<b>January 4, 2027</b>"],
                 [x(EMERSON, "Emerson Collective, finance") + " (San Francisco, eight weeks)", "$25", "Rising sophomores, juniors and seniors", "<b>January 5, 2027</b>, 3 PM Eastern"],
                 [x(BIOMED, "BioMed Realty, asset planning") + " (San Diego)", "$21 to $25", "Undergraduates, no class year in what we checked", "<b>January 8, 2027</b>"],
                 [x(CORSAIR_FPA, "Corsair, planning and AI") + " (Milpitas, California)", "$30", "One finished year of college, 18+", "University listing ends January 18, 2027"],
                 [x(STRIPE, "Stripe, finance and strategy") + " (San Francisco, New York)", "Not shown", "Graduating December 2027 to June 2028", "<b>January 29, 2027</b>"],
                 [x(PLANET, "Planet Labs, FP&amp;A") + " and " + x(PLANET_ACC, "accounting") + " (San Francisco)", "$35 and $40", "Undergraduates", "<b>January 31, 2027</b>, read as they arrive"],
                 [x(OPENSESAME, "OpenSesame, accounting and finance") + " (remote)", "$20", "Students and new graduates", "<b>February 14, 2027</b>"],
                 [x(CARDINAL, "Cardinal Health, finance") + " (Dublin, Ohio)", "$23", "Graduating December 2027 to June 2028", "Expected to close February 28, 2027"],
                 [x(PULTE, "PulteGroup, finance") + " (Las Vegas, Orlando and others)", "$21 to $27", "Sophomores and up, 18+", "<b>March 12, 2027</b>, closes as filled"],
                 [x(FRONTIER, "Frontier Airlines, treasury") + " (Denver)", "$20.00 freshman, $20.50 sophomore, $21.50 junior, $22.50 senior", "Any year. Prefers three years of classes.", "<b>April 16, 2027</b>"],
                 [x("https://job-boards.greenhouse.io/hasbro/jobs/4470038009", "Hasbro, finance") + " (Boston, Renton)", "$34 to $38", "Prefers one year of school left, but invites students with about two", "Rolling, October to March"],
                 [x(ROBINHOOD, "Robinhood, corporate finance") + " (New York)", "$33", "See posting", "None listed, posted November 13"],
                 [x("https://graybar.wd1.myworkdayjobs.com/en-US/Careers/job/Summer-2027-Intern---Treasury_R264887", "Graybar, treasury") + " (St. Louis area)", "$20", "Juniors graduating December 2027 to May 2028", "None listed, posted mid-December"],
                 [x("https://learfield.wd5.myworkdayjobs.com/en-US/Learfield/job/Corporate-FP-A-Intern_R101676", "Learfield, FP&amp;A") + " (Dallas)", "Not shown", "Juniors and seniors", "None listed, posted December 17"],
             ]) + p("\"None listed\" means it can vanish on any day. Do those first. T-Mobile proves it: its program went up on December 3 at $27 to $50 an hour and was gone by January 2.")),
            ("The three teams you could join",
             tbl(["Team", "The question it answers", "What an intern does"], [
                 ["FP&amp;A (financial planning and analysis)", "Are we on budget, and what happens next?", "Update the monthly report, explain misses, rebuild an ugly spreadsheet"],
                 ["Treasury", "Do we have enough cash, and where is it?", "Daily cash position, cash forecasts, bank fees. At Frontier, also fuel, insurance and aircraft loans."],
                 ["Internal audit and accounting", "Are the numbers and the controls right?", f"Test samples, write up gaps. More in the {a('accounting-internship', 'accounting guide')}."],
             ]) + p("FP&amp;A gives the best stories for later interviews, because you learn why a business makes money. Treasury teams are small and easy to overlook, which is a good reason to apply.")),
            ("Try the real job: explain the miss",
             problem("Sales beat the budget. Why did profit fall?",
                     "The plan was 10,000 units at $50, costing $30 each. The company sold 11,000 units at $47, and they cost $31 each. Revenue is up, but gross profit is down. Explain it to a manager in one sentence. (Made-up numbers.)",
                     [("Revenue: plan and actual", "10,000 x $50 and 11,000 x $47", "$500,000 and $517,000"),
                      ("Gross profit: plan and actual", "10,000 x $20 and 11,000 x $16", "$200,000 and $176,000"),
                      ("Extra units", "1,000 x $20 planned profit", "+$20,000"),
                      ("Lower price", "11,000 x -$3", "-$33,000"),
                      ("Higher cost", "11,000 x -$1", "-$11,000"),
                      ("Check", "20 - 33 - 11", "-$24,000, which matches")],
                     "\"We sold 10% more units, but we cut the price by $3 to do it and each unit cost $1 more, so gross profit came in $24,000 under plan.\" That sentence is the whole internship. Everything else is finding out why.")
             + p("The next question is always \"was the discount worth it?\" At the new $16 profit per unit, the company needed 12,500 units to hit the plan, not 11,000.")),
            ("If you are 20 or 21, start here",
             card("Junior (class of 2028)", ["Best odds of any finance path in January. Apply to six rows this week, soonest date first.", "Ask each recruiter if interns can move into the full-time finance program.", "Already have a bank seat? Leave these for someone else and work on your return offer."], tag="Age 20")
             + card("Senior (class of 2027)", [f"Capri takes graduates from the past year, and OpenSesame takes new graduates. BioMarin's planning internship ({x('https://www.biomarin.com/job/intern-financial-planning-analysis/', '$24 to $50 an hour')}) does too.", f"Your main target is full-time: financial analyst jobs and {a('finance-rotational-programs', 'rotational programs')}.", f"Two to start with. {x(ZOETIS, 'Zoetis')} runs a finance rotation in New Jersey at $61,000 to $85,000, and its listing ends February 5, 2027. {x(FIDELITY_CF, 'Fidelity')} hires 2027 graduates into corporate finance at $55,000 to $105,000 and closes when full."], tag="Age 21")),
            ("If you are 17, 18 or 19",
             card("Sophomore (class of 2029)", ["Frontier, Pulte, Corsair, Hasbro and Emerson Collective all fit you.", "A summer here makes your banking or consulting application for 2028 much stronger. You will have real numbers to talk about."], tag="Age 19")
             + card("Freshman (class of 2030)", ["Frontier prints a freshman pay rate, which is rare. Corsair needs one finished year.", "Emerson Collective takes rising sophomores, which is you. It closes January 5, so do it first."], tag="Age 18")
             + card("High school senior", ["No company here takes you before college. Learn Excel well: sums, lookups, pivot tables.", "Ask to help with the books at a place you already work, or be treasurer of a club. That is FP&amp;A with smaller numbers."], tag="Age 17")),
            ("Does it lead to investment banking?",
             p(f"It can, but not by itself. Banks like that you know how a company runs. You must add {a('valuation-methods-explained', 'valuation')} and {a('merger-model-accretion-dilution', 'deal math')} on your own. The usual route is a summer here, then a small bank or {a('off-cycle-finance-internships', 'an off-cycle seat')}, then a larger one.",
               "Plenty of people stay, and for good reasons. The hours are normal, promotions are steady and you live where you want. The trade is slower pay growth and work that repeats every month. If routine makes you miserable, you will know by July.")),
            ("What they ask in the interview",
             qa([("Walk me through the three financial statements.", "Income statement shows profit over a period. Cash flow statement starts from that profit and shows where cash really went. Balance sheet shows what the company owns and owes on one day. Profit adds to equity, and ending cash lands on the balance sheet."),
                 ("How can a profitable company run out of cash?", f"Customers pay late, stock piles up, or it spends on equipment. Growth makes all three worse. See {a('net-working-capital-explained', 'working capital')}."),
                 ("Tell me about a time you found a mistake.", "Have a real one. Say what was wrong, how you spotted it, who you told and what you changed so it would not happen again.")])),
            ("Open and upcoming right now", openings(text="corporate finance|corporate development|treasury", limit=8) + p("BNY's rows are bank jobs that serve companies. The Accenture row is a company deal team, which is rare for students.")),
            ("Sources", sources(
                ("Frontier Airlines", FRONTIER, "pay by class year, tasks, deadline"),
                ("PulteGroup", PULTE, "pay, rules, closing date"),
                ("Capri Holdings", CAPRI, "pay, hours, teams, deadline"),
                ("Corsair listing at Pitt", CORSAIR_FPA, "pay and class rule"),
                ("Emerson Collective", EMERSON, "pay, class years, deadline"),
                ("BioMed Realty", BIOMED, "pay and deadline"),
                ("Stripe", STRIPE, "class years and closing date"),
                ("OpenSesame", OPENSESAME, "pay, remote, closing date"),
                ("Cardinal Health", CARDINAL, "pay, class years, expected closing date"),
                ("Robinhood", ROBINHOOD, "pay"),
                ("Hasbro", "https://job-boards.greenhouse.io/hasbro/jobs/4470038009", "pay and rolling dates"),
                ("Planet Labs, planning", PLANET, "pay and deadline"),
                ("Planet Labs, accounting", PLANET_ACC, "pay and deadline"),
                ("Graybar", "https://graybar.wd1.myworkdayjobs.com/en-US/Careers/job/Summer-2027-Intern---Treasury_R264887", "pay and class years"),
                ("Learfield", "https://learfield.wd5.myworkdayjobs.com/en-US/Learfield/job/Corporate-FP-A-Intern_R101676", "location and class years"),
                ("T-Mobile", "https://careers.t-mobile.com/summer-2027-finance-internship/job/7BABB43D5B137DAAA8A6AA3274EE930C", "pay, now closed"),
                ("Zoetis", ZOETIS, "full-time pay and end date"),
                ("Fidelity", FIDELITY_CF, "full-time pay"),
                ("BioMarin", "https://www.biomarin.com/job/intern-financial-planning-analysis/", "pay and recent graduates"))),
        ],
        faqs=[
            ("What does a corporate finance intern do?", "Mostly reports, forecasts and checks. You compare what the company planned with what happened, find out why, and put it in a clean table. Treasury interns track cash instead."),
            ("How much do FP&amp;A interns make?", "Summer 2027 postings run from about $20 an hour at Capri to $34 to $38 at Hasbro and $40 on Planet Labs' accounting team. Location and class year explain most of the gap."),
            ("Can I get one with no experience?", "Yes. Several 2027 postings ask only for enrollment, being 18 and one or two finished years of college. Strong Excel and one accounting class put you ahead of most applicants."),
            ("When should I apply for summer 2027?", "Now. Companies post from September through spring, and most close a role as soon as it is filled. Frontier's April 16 date is unusually late."),
            ("Are there remote corporate finance internships?", f"Few. OpenSesame's accounting and finance internship is fully remote at $20 an hour. Capri and most of the postings here want you on site. {a('remote-finance-internships', 'Our remote guide')} covers what is real."),
        ],
        related=["corporate-banking-internship", "accounting-internship", "finance-rotational-programs", "corporate-finance-vs-m-and-a", "no-internship-junior-year-finance", "net-working-capital-explained", "finance-internship-resume", PILLAR],
        cta=("Finance team interviews start with the three statements. Get them right in ten minutes a day.", T, "#train"),
    ),

    # ================================================================ 5. CORPORATE + COMMERCIAL BANKING
    dict(
        slug="corporate-banking-internship", parent=PILLAR,
        h1="Corporate banking internship: commercial bank seats, pay and the one ratio to know",
        title="Corporate Banking Internship 2027: Pay and Seats | M&A Prep",
        desc="Corporate and commercial banking internships for summer 2027 pay $15 to $48 an hour. See who is hiring into January 2027 and work a debt coverage check.",
        short="A corporate banking internship teaches you to decide whether a company can repay a loan. Large banks paid up to $48 an hour for summer 2027 and are closed. Regional banks are not: KeyBank in Denver pays $27 an hour plus $2,000 and accepts applications until January 15, 2027.",
        lede=["Lending is the oldest business in finance and one of the least glamorous. That is why seats are left. It is also one of the closest things to investment banking that still hires in winter: you read financial statements, judge risk and write a memo that someone senior signs.",
              f"The names are confusing. Corporate banking serves big companies. Commercial banking serves mid-size and local ones. The skill is the same. The split is explained in {a('corporate-finance-vs-corporate-banking', 'corporate finance vs corporate banking')}."],
        sections=[
            ("Banks still hiring, and what they pay",
             tbl(["Bank", "Role", "Pay an hour", "Rules", "Deadline"], [
                 [x(KEYDEN, "KeyBank"), "Commercial bank credit, Denver, May 26 to August 6", "$27 plus $2,000 to sign", "Graduating by May 2028, 3.3 GPA", "<b>January 15, 2027</b>"],
                 [x(BOH, "Bank of Hawaii"), "Summer intern program", "$19", "Rising juniors and seniors, spring 2027 graduates", "<b>January 18, 2027</b>"],
                 [x(WEBBANK, "WebBank"), "Credit and counterparty risk, New Jersey, May 17 to August 20", "Paid, see posting", "Junior or senior in fall 2027", "<b>January 31, 2027</b>"],
                 [x(PNC, "PNC"), "Commercial and corporate banking, ten weeks, Cincinnati and other cities", "$25.24 to $42.07", "Sophomores and juniors, 3.2 GPA", "None listed. Posted again December 29."],
                 [x(MTB_BOS, "M&amp;T Bank, corporate banking"), "Corporate banking, Boston", "$18 to $28", "3.0 GPA, no class year stated", "Listing ends <b>January 22, 2027</b>"],
                 [x("https://mtb.wd5.myworkdayjobs.com/en-US/Campus/job/XMLNAME-2027-Commercial-Credit-Internship---SI--Buffalo_R92481", "M&amp;T Bank, credit"), "Commercial credit, Buffalo and other cities", "$18 to $28", "3.0 GPA, no class year stated", "None listed, posted in December"],
                 [x("https://stbancorp.wd5.myworkdayjobs.com/en-US/ST_Bank_Careers/job/Intern--Credit-Administration_R-1804", "S&amp;T Bank"), "Credit administration, up to 29 hours a week", "Starts at $15", "High school diploma and in a degree program", "None listed"],
             ])
             + p("Closed for 2027, so you know the ceiling: Wells Fargo corporate banking ($48) and commercial banking ($36.06 to $43.27 by city), and Truist ($41 to $45). PNC's posting says to expect it to stay up for two business days. That is why you check every week and apply the day you see it.")),
            ("What you do from Monday to Friday",
             ul("<b>Spread financials.</b> Type a company's statements into the bank's template so every borrower looks alike. Dull, and the fastest accounting lesson you will ever get.",
                "<b>Run the ratios.</b> Debt against earnings, cash against payments, this year against last.",
                "<b>Write the credit memo.</b> What the company does, why it needs the money, what could go wrong, how the bank gets repaid.",
                "<b>Watch old loans.</b> Check that borrowers still meet the promises in their contracts, called covenants.",
                "<b>Present.</b> KeyBank's summer ends with a capstone project.")),
            ("The check that decides most loans",
             problem("Can this company carry a $4 million loan?",
                     "A parts maker earns $2.4 million of EBITDA. It pays $0.3 million in taxes and spends $0.3 million a year just keeping machines running. It already pays $0.4 million a year on old debt. It wants $4 million more, paid back evenly over seven years at 8%. The bank wants at least 1.25 times coverage. (Made-up company and rules.)",
                     [("Cash left for lenders", "2.4 - 0.3 - 0.3", "$1.8M"),
                      ("Yearly payment on the new loan", "$4M, 8%, 7 years", "$0.77M"),
                      ("All debt payments", "0.4 + 0.77", "$1.17M"),
                      ("Coverage today", "1.8 / 1.17", "1.54x"),
                      ("Coverage if EBITDA drops 25%", "(1.8 - 0.6) / 1.17", "1.03x"),
                      ("EBITDA where it hits 1.25x", "1.25 x 1.17 + 0.6", "$2.06M, a 14% drop")],
                     "It passes today at 1.54x. But a 14% fall in earnings breaks the bank's rule, and at 25% there is almost nothing left over. A strong answer is not yes or no. It is \"yes, if\": a smaller loan, a longer term, the machines as security, or a look at how far earnings fell in the last bad year.")
             + p("In the stress row, taxes stay at $0.3 million to keep it simple. In real life they would fall a little. Say so and you get extra credit.")),
            ("What to do this winter, by age",
             h3("20, a junior with no summer seat") + p("This is your best substitute for banking. KeyBank asks students to stick to their top three internships in 12 months, so choose cities you would really move to. Send PNC the same day, because its page may not stay up long. In your cover note, say you want to learn credit, not that banking said no.")
             + h3("21, a senior") + p(f"Skip most internships and go for analyst programs. KeyBank's two-year {x(KEYROT, 'commercial bank rotational program')} in Cleveland starts July 12, 2027 and closes January 8, 2027. {x(HUNT_CB, 'Huntington')} has a corporate banking analyst job in Cincinnati or Pittsburgh that starts in July 2027. Bank of Hawaii's internship also takes spring 2027 graduates.")
             + h3("19, a sophomore") + p("WebBank is unusual: it wants people who will be juniors or seniors next fall, so you count. PNC asks for sophomore or junior standing, and M&amp;T states no class year. A credit summer now is a real edge for bank applications for 2028, which are open or opening.")
             + h3("18, a freshman") + p(f"S&amp;T Bank asks for a high school diploma and a four-year degree in progress, and says nothing about class year. {x(ACNB, 'ACNB Bank')} takes rising sophomores and has a commercial lending seat in Frederick, Maryland. Its listing ends January 14, 2027.")
             + h3("17, a high school senior") + p("Apply for a summer teller job at a local bank or credit union once you meet its age rule. You will see how a bank earns money and meet the lenders upstairs. It counts for more than most \"virtual finance programs\".")),
            ("Credit questions they like",
             qa([("What are the five Cs of credit?", "Character, capacity, capital, collateral and conditions. Do not just list them. Say capacity matters most, because cash pays loans and selling the collateral is the backup."),
                 ("Would you lend to a company with high profit and negative cash flow?", "Maybe. Find out why. If it is growing and waiting on customer payments, a short-term credit line fits. If it keeps needing cash to fund losses hidden elsewhere, no."),
                 ("Tell me about a company you would not lend to.", "Pick a real public one. Name its debt, its yearly interest and what threatens its sales. Two minutes of homework puts you in the top group.")])),
            ("Where it goes, and the downsides",
             p(f"The training travels well. Credit analysts move into {a('private-credit-internship', 'private credit')}, leveraged finance and {a('investment-banking-groups-explained', 'debt groups at investment banks')}. Inside the bank, the path runs from analyst to portfolio manager or relationship manager.",
               f"The downsides are real. The first months are data entry. Banks are slow and full of forms. Pay grows more slowly than in investment banking: the US median for loan officers of all kinds was {x(BLS_LO, '$76,690 in May 2025')}. And a lender's best result is getting the money back, so you spend your day thinking about what could go wrong.")),
            ("Open and upcoming right now", openings(text="corporate bank|commercial bank|client coverage", limit=10)),
            ("Sources", sources(
                ("KeyBank Denver", KEYDEN, "pay, dates, rules, deadline"),
                ("KeyBank rotational analyst program", KEYROT, "start date and deadline"),
                ("Bank of Hawaii", BOH, "pay and deadline"),
                ("WebBank on Built In", WEBBANK, "dates, tasks and deadline"),
                ("PNC", PNC, "pay, GPA, class years, two-day posting note"),
                ("M&amp;T Bank, Boston", MTB_BOS, "pay, GPA, end date"),
                ("Huntington", HUNT_CB, "full-time start and cities"),
                ("Truist", "https://truist.wd1.myworkdayjobs.com/en-US/Careers/job/XMLNAME-2027-Wholesale-Client-Coverage---Credit-Summer-Intern--Internship-_R0121545", "pay, now closed"),
                ("M&amp;T Bank", "https://mtb.wd5.myworkdayjobs.com/en-US/Campus/job/XMLNAME-2027-Commercial-Credit-Internship---SI--Buffalo_R92481", "pay and GPA"),
                ("S&amp;T Bank", "https://stbancorp.wd5.myworkdayjobs.com/en-US/ST_Bank_Careers/job/Intern--Credit-Administration_R-1804", "pay and requirements"),
                ("ACNB listing at the University of Maryland", ACNB, "class years, locations, end date"),
                ("Wells Fargo commercial banking on Built In", "https://builtin.com/job/2027-commercial-banking-summer-internship-early-careers/9968062", "pay by city, closed September 30, 2026"),
                ("Wells Fargo corporate banking on Career.com", "https://www.career.com/job/wells-fargo/2027-summer-internship-early-careers-corporate-banking/j202601022245082794170", "$48 an hour, ended April 29, 2026"),
                ("US Bureau of Labor Statistics, loan officers", BLS_LO, "median pay"))),
        ],
        faqs=[
            ("Is corporate banking the same as investment banking?", "No. Corporate bankers lend money and keep the relationship for years. Investment bankers advise on one-time deals and sell stock or bonds. Corporate banking has shorter hours and lower pay."),
            ("How much do commercial banking interns make?", "For summer 2027, smaller regional banks post about $15 to $28 an hour and PNC lists $25.24 to $42.07. Truist listed $41 to $45, and Wells Fargo $36.06 to $43.27 for commercial banking and $48 for corporate banking, before those closed."),
            ("Is a commercial banking internship good for investment banking?", "Yes, it is one of the better bridges. You leave able to read statements, judge debt and write clearly. Add valuation practice and you can compete for smaller banks and debt teams."),
            ("What GPA do I need?", "The open 2027 postings ask for 3.0 at M&amp;T, 3.2 at PNC and 3.3 at KeyBank Denver. S&amp;T Bank's posting names no minimum."),
        ],
        related=["corporate-finance-vs-corporate-banking", "private-credit-internship", "risk-management-internship", "wells-fargo-internship", "corporate-finance-internship", "investment-banking-internship", "what-is-ebitda", PILLAR],
        cta=("Credit interviews are accounting interviews. Drill the statements until they are easy.", T, "#train"),
    ),

    # ================================================================ 6. ACCOUNTING
    dict(
        slug="accounting-internship", parent=PILLAR,
        h1="Accounting internship: Big 4 dates, pay and firms still hiring for 2027",
        title="Accounting Internship 2027: Big 4 Dates and Pay | M&A Prep",
        desc="Accounting internships pay $24 to $48 an hour. Big 4 dates that matter in January 2027, firms still hiring for summer, and a deal advisory problem.",
        short="An accounting internship is audit, tax, deal checks or a company's own books. Big 4 summer 2027 audit postings listed about $29 to $48 an hour, and PwC has already closed. Mid-size CPA firms and companies still hire at $24 to $40. KPMG opens its next applications January 20, 2027.",
        lede=["Nobody brags about an accounting internship at a party. Then recruiting season comes and the accounting interns have jobs. The work is steady and almost every company needs it.",
              "Two clocks are running. The Big 4 are already filling 2028. Everyone else is still filling 2027. Know which one you are on."],
        sections=[
            ("The Big 4 calendar",
             tbl(["Firm", "Summer 2027", "What is next", "Limit"], [
                 [a("kpmg-internship", "KPMG"), "Not confirmed as open", f"Applications open {x(KPMG, 'January 20, 2027')}. Interview picks usually within two weeks.", "Two active applications"],
                 [a("ey-internship", "EY"), "Audit posting listed $36.00 to $48.08 an hour", f"Tax roles for business and technology majors run {x(EYDATES, 'January 19 to February 17')}. For audit, EY says check back in January.", "Two jobs in six months"],
                 [a("pwc-internship", "PwC"), f"{x('https://pwc.to/us-application-deadlines', 'Closed September 25, 2026')}. Audit posting listed $29.25 to $48.00.", "The Destination CPA route to 2028 closed October 2, 2026. Watch for new 2028 dates.", "Not stated in what we checked"],
                 [a("deloitte-internship", "Deloitte"), "Sophomore Discovery program closed May 1, 2026 at $28 to $32", f"Its deal arm lists an {x(DCF, 'investment banking summer role')} for spring and summer 2029 graduates at $25 an hour", "Not stated in what we checked"],
             ])),
            ("Open for summer 2027 outside the Big 4",
             tbl(["Employer", "Work", "Pay an hour", "Who", "Deadline"], [
                 [x("https://withum.wd108.myworkdayjobs.com/en-US/CR_Career_Site/job/Tax-Summer-Internship-2027_JR-100356", "Withum"), "Tax, many offices", "$25 to $38", "Juniors and seniors, 3.0 preferred", "None. Open January 2."],
                 [x(PM_TAX, "Plante Moran"), "Tax solutions group, 18 offices from Denver to Detroit. Pay is for Colorado, Illinois, Ohio and Massachusetts.", "$33 to $36", "Returning to school after, 3.0 GPA, on the CPA track", "Ongoing"],
                 [x(HL_TAS, "Houlihan Lokey"), "Deal advisory (checking a company's earnings), New York", "$70,000 to $115,000 a year", "Accounting majors graduating December 2027 to June 2028", "None, posted December 30"],
                 [x(BMO_AUD, "BMO"), "Internal audit, Chicago, June 7 to August 13", "$45,000 to $95,000 a year", "See posting", "<b>January 14, 2027</b>"],
                 [x(CITI_IA, "Citi"), "Internal audit, Dallas area, ten weeks", "$75,000 a year", "Graduating December 2027 to June 2028, 3.3 GPA preferred", "None listed"],
                 [x(CORSAIR_IA, "Corsair"), "Internal audit, California", "$25", "One finished year of college, 18+", "Listing ends January 18, 2027"],
                 [x(PLANET_ACC, "Planet Labs"), "Company accounting, San Francisco, ten weeks", "$40", "Undergraduates in accounting or finance", "<b>January 31, 2027</b>"],
                 [x(COIN_ACC, "Coinbase"), "Company accounting, New York, hybrid, 12 weeks", "$40", "Accounting or a related major", "None listed"],
                 [x(TACTILE, "Tactile Medical"), "Company accounting, Minneapolis", "$24", "Rising sophomores and up, 3.0 GPA", "None, posted December 2"],
             ]) + p(f"Yearly figures are prorated for the summer or set by job grade, so ask for the hourly rate. Tennessee's state Treasury also lists accounting among its {x(TNT, 'mostly virtual internships')}, with a final deadline of January 29, 2027.")),
            ("Audit, tax, deals or in-house",
             tbl(["Track", "You spend the summer", "Leads to"], [
                 ["Audit", "Testing samples and asking clients for proof", "Any finance job. The widest door."],
                 ["Tax", "Preparing and checking returns, reading rules", "Steady demand, more specialized"],
                 ["Deal advisory (transaction services)", "Checking if a company for sale really earns what it claims", f"{a('investment-banking-internship', 'Banking')} and private equity. The closest to deals."],
                 ["In-house or internal audit", "Closing the books, testing controls at one company", f"{a('corporate-finance-internship', 'Corporate finance')}"],
             ]) + p("Deal advisory rarely takes people with no accounting. Grant Thornton's summer 2027 posting for that team wanted an accounting degree in progress and a 3.0. Houlihan Lokey asks for an accounting major who can sit for the CPA. If banking is your goal, ask for this team by name.")),
            ("Your next date, by class",
             tbl(["Class", "Mark this", "Why"], [
                 ["2028 (junior, 20)", "This week, then January 20", "Apply to Withum, Plante Moran and Houlihan Lokey now. Ask KPMG about winter 2028, when busy-season interns are needed most."],
                 ["2029 (sophomore, 19)", "January 19 and 20", f"You are the main target for 2028 internships. Get your resume and transcript ready before then. Plante Moran already lists its {x(PM_28, '2028 audit or tax internship')} at $36 an hour in some states. Finish intermediate accounting early if you can."],
                 ["2027 (senior, 21)", "Now", "Skip internships unless you are staying for a fifth year. Apply for full-time roles. " + x(HL_TAS_FT, "Houlihan Lokey's Houston deal team") + " posted one on December 30 for 2027 accounting graduates at $75,000 to $85,000."],
                 ["2030 (freshman, 18)", "Late January", f"Tax season starts. {x(VITA, 'The IRS volunteer program')} trains you for free to prepare real returns. Also try Tactile Medical and Corsair. KPMG has {x('https://www.kpmguscareers.com/early-career/program/', 'early programs')} that start in freshman year."],
                 ["High school senior, 17", "Before August", "Take accounting if your school offers it. Pick a college whose accounting program big firms visit. That choice matters more than any summer program."],
             ])),
            ("A deal advisory problem",
             problem("What does this company really earn?",
                     "A seller says EBITDA is $5.0 million. You find four things. The owner pays himself $900,000, but a hired manager would cost $300,000. There was a one-time $250,000 lawsuit cost. A January job with $150,000 of profit was booked in December. A new warehouse will add $120,000 a year of rent that is not in the numbers yet. The buyer pays 8 times EBITDA. (Made-up company.)",
                     [("Reported", "", "$5.00M"),
                      ("Owner's extra pay", "900 - 300", "+$0.60M"),
                      ("Lawsuit will not repeat", "", "+$0.25M"),
                      ("Profit booked too early", "", "-$0.15M"),
                      ("Rent that is coming", "", "-$0.12M"),
                      ("Adjusted EBITDA", "5.00 + 0.60 + 0.25 - 0.15 - 0.12", "$5.58M"),
                      ("Change in price at 8x", "0.58 x 8", "$4.64M")],
                     f"The company is worth $4.64 million more than the seller's own number suggests. Real deals often go the other way. The December job is the one to dig into: if one sale was booked early, there may be more. New to the term? Read {a('what-is-ebitda', 'what EBITDA is')}.")),
            ("Good for investment banking?",
             p(f"Audit alone is a slow bridge. Deal advisory is a fast one. Either way you walk in knowing the thing most finance majors fake, and the {a('accounting-interview-questions', 'accounting questions')} in a bank interview will feel easy.",
               f"The downsides: winter busy season means long weeks, much of the first year is checking other people's work, and the big raises come after the CPA. The US median for accountants and auditors was {x(BLS_AC, '$83,680 in May 2025')}, with about 115,300 openings a year expected through 2035. It is a safe field, not a fast one.")),
            ("Open and upcoming right now", openings(text="kpmg|deloitte|pwc|\\bey\\b|valuation", limit=10)),
            ("Sources", sources(
                ("KPMG early career", KPMG, "opening date, limit, timing"),
                ("EY application timelines", EYDATES, "windows and limit"),
                ("EY audit posting", "https://eyglobal.yello.co/jobs/nX-4sKd1Sxb5NkR6umkZeQ?locale=en", "pay"),
                ("PwC deadlines", "https://pwc.to/us-application-deadlines", "closed dates"),
                ("PwC audit posting", "https://jobs.us.pwc.com/job/san-francisco/audit-intern-summer-2027-destination-cpa/932/85153914320", "pay"),
                ("Deloitte Corporate Finance posting", DCF, "class year and pay"),
                ("KPMG early career programs", "https://www.kpmguscareers.com/early-career/program/", "freshman programs"),
                ("Deloitte Discovery copy on Tech:NYC", "https://jobs.technyc.org/companies/deloitte-2-548ffef4-5e36-4ac1-9d45-edef2fdcac69/jobs/56576607-audit-assurance-discovery-intern-sophomore-junior-accounting-profile-summer-2027", "pay and end date"),
                ("Withum", "https://withum.wd108.myworkdayjobs.com/en-US/CR_Career_Site/job/Tax-Summer-Internship-2027_JR-100356", "pay, offices, still open"),
                ("Plante Moran, 2027 tax solutions", PM_TAX, "pay, offices and rules"),
                ("Plante Moran, 2028 audit or tax", PM_28, "pay"),
                ("Houlihan Lokey deal advisory, summer 2027", HL_TAS, "pay and class years"),
                ("Houlihan Lokey deal advisory, full-time", HL_TAS_FT, "pay and class years"),
                ("BMO internal audit", BMO_AUD, "pay range, dates, deadline"),
                ("Citi internal audit", CITI_IA, "pay, GPA, class years"),
                ("Planet Labs", PLANET_ACC, "pay and deadline"),
                ("Coinbase", COIN_ACC, "pay and length"),
                ("Corsair at Pitt", CORSAIR_IA, "pay and class rule"),
                ("Tactile Medical", TACTILE, "pay and class rule"),
                ("Grant Thornton posting on Clera", "https://www.getclera.com/jobs/grant-thornton-us/financial-due-diligence-intern-summer-2027-3d1adwx8ou20", "deal team requirements"),
                ("Tennessee Treasury", TNT, "accounting track and deadline"),
                ("IRS tax volunteers", VITA, "free training"),
                ("US Bureau of Labor Statistics, accountants", BLS_AC, "median pay and openings"))),
        ],
        faqs=[
            ("How much do Big 4 interns make?", "Summer 2027 audit postings listed $36.00 to $48.08 an hour at EY and $29.25 to $48.00 at PwC. Deloitte's sophomore program listed $28 to $32. City and state set where you land."),
            ("Is it too late for a Big 4 internship in summer 2027?", "Mostly. PwC closed in September 2026. KPMG and EY open new applications in January 2027, so check whether any 2027 seats are in that batch. Mid-size firms are the better bet for this summer."),
            ("Do I have to be an accounting major?", "For audit and most tax roles, yes, or on a path to the CPA. Internal audit and company accounting teams often accept finance majors. EY has separate tax roles for business and technology majors."),
            ("What is a busy season internship?", "A winter internship, when audit and tax teams need the most help. Some students take a light semester to do it. Expect more hours and more real client work than in summer."),
            ("Can freshmen get accounting internships?", "A few. Tactile Medical takes rising sophomores at $24 an hour for summer 2027. The IRS volunteer tax program is unpaid but gives you client work in your first year."),
        ],
        related=["deloitte-internship", "pwc-internship", "ey-internship", "kpmg-internship", "corporate-finance-internship", "accounting-interview-questions", "what-is-ebitda", PILLAR],
        cta=("Can you walk through the three statements without notes? Check in five minutes.", T, "#train"),
    ),

    # ================================================================ 7. REAL ESTATE PE
    dict(
        slug="real-estate-private-equity-internship", parent=PILLAR,
        h1="Real estate private equity internship: pay, open seats and a building to price",
        title="Real Estate Private Equity Internship: Pay, Seats | M&A Prep",
        desc="Real estate private equity internships pay $20 to $40 an hour, more at large funds. Summer 2027 and 2028 seats open now, plus a cap rate problem to solve.",
        short="In a real estate private equity internship you help a firm buy buildings, improve them and sell them. Smaller firms post $20 to $25 an hour for summer 2027 and still hire in January. Large funds are already on 2028: Sculptor lists $115,000 to $125,000 a year, prorated, for the class of 2029.",
        lede=["Real estate is the friendliest corner of private equity for students without a famous school. There are many small owners and developers, and most will never visit your campus. They hire the person who writes, shows up and has already priced a building.",
              f"The skill is narrower than general {a('private-equity-internship', 'private equity')}. One asset, one rent roll, one loan. You can learn the core of it this weekend."],
        sections=[
            ("Real postings and where they stand",
             tbl(["Firm", "Seat", "Pay", "Who", "Status"], [
                 [x(AMH, "AMH"), "Buying and selling homes, Las Vegas, ten weeks from June to August 2027", "$22 an hour", "Enrolled or graduated", "Open January 2. Interviews start in January."],
                 [x(BIOMED, "BioMed Realty"), "Finance and asset planning at an owner of lab buildings, San Diego, summer 2027", "$21 to $25 an hour", "Undergraduates", "<b>Apply by January 8, 2027</b>"],
                 [x("https://jobs.ashbyhq.com/outpost/66eb4d20-787d-4935-b39b-4968818c8764", "Outpost"), "Real estate investments, Austin or Los Angeles, summer 2027", "$20 an hour", "See posting", "None listed, posted December 21"],
                 [x("https://directlyapply.com/job/6b16626922e4bfe879dae724", "Lincoln Avenue Communities"), "Affordable housing deals, Santa Monica, June 7 to August 13, 2027", "$25 an hour, $32 for graduate students", "Graduating spring 2027 or spring 2028", "Posted December 7"],
                 [x("https://builtin.com/job/fund-finance-internship-summer-2027/13785772", "Faropoint"), "Fund finance, Hoboken, summer 2027", "$25 an hour", "Class of 2028", "Posted about December 19"],
                 [x(SCULPTOR, "Sculptor"), "Acquisitions, New York, June 5 to August 11, <b>2028</b>", "$115,000 to $125,000 a year, prorated", "Class of 2029", "Open. Rolling, with an end date of April 16, 2027."],
                 [x(BAIN_RE, "Bain Capital"), "Real estate investing, Boston, summer <b>2028</b>", "$2,100 a week", "See posting", "Open. No date listed."],
                 [x(PJT_RE, "PJT Park Hill"), "Raising money for real estate funds, New York, summer <b>2028</b>", "$120,000 a year, prorated", "Graduating fall 2028 to spring 2029", "Open. No date listed."],
                 [x(HL_RE, "Houlihan Lokey"), "Valuing buildings, Chicago, Dallas or New York, summer <b>2028</b>", "$85,000 a year", "Graduating December 2028 to June 2029", "Open. Posted December 30."],
             ]) + p("Closed, but useful for planning: Henderson Park paid $16,000 for ten weeks and shut on November 20, 2026. It also asked for a past real estate investing internship. FCP paid $25 an hour and closed December 4.")),
            ("What the job is",
             p("A deal lands as a 60-page brochure and a rent roll. You find what similar buildings rent and sell for, put the numbers in a model, and write why the price is right or wrong. Most deals die. AMH's posting is a good picture: research markets, price homes from market values and rents, and help build the reports that go to senior leaders.")
             + tbl(["Word", "Plain meaning"], [
                 ["NOI (net operating income)", "Rent minus running costs, before the loan"],
                 ["Cap rate", "NOI divided by price. A lower cap rate means a higher price."],
                 ["Equity multiple", "All the cash you got back, divided by the cash you put in"],
                 ["Acquisitions", "The team that buys. The seat most people mean."],
                 ["Asset management", "The team that runs the building after closing. Easier to enter, very useful."],
             ])),
            ("Price a building",
             problem("Buy the apartments at a 6% cap rate?",
                     "An apartment building costs $20 million and earns $1.2 million of NOI in the first year. You borrow $12 million at 6%, interest only, and put in $8 million. NOI grows 3% a year. You sell after five years at the same cap rate, based on the next year's NOI. What is the equity multiple? What if buyers then want a 6.5% cap rate? (Made-up building, no fees.)",
                     [("Cap rate going in", "1.2 / 20", "6.0%"),
                      ("Interest each year", "12 x 6%", "$0.72M"),
                      ("Cash to owners over five years", "Five years of NOI less interest", "$2.77M"),
                      ("NOI in year six", "1.2 x 1.03, five times", "$1.39M"),
                      ("Sale at 6.0%, then pay the loan", "1.391 / 6.0% - 12", "$11.19M"),
                      ("Equity multiple", "(2.77 + 11.19) / 8", "1.74x, about 13% a year"),
                      ("Sale at 6.5% instead", "1.391 / 6.5% - 12", "$9.40M"),
                      ("New multiple", "(2.77 + 9.40) / 8", "1.52x, about 9.7% a year")],
                     "Half a point on the exit cap rate cost more than three points of yearly return. That is the lesson of the business: you control rents and repairs, but the market sets your sale price. Always show the worse case before someone asks.")
             + p(f"To see the same idea with a company instead of a building, try the {a('paper-lbo-practice-problems', 'paper LBO problems')}.")),
            ("Where each year should aim",
             card("Class of 2029, sophomores", ["Sculptor, PJT Park Hill and Houlihan Lokey have summer 2028 seats for your class, open now. Bain Capital lists one too.", "Take any property job this summer: leasing office, brokerage, property manager. Large funds want proof you like real estate, not just finance."], tag="Age 19")
             + card("Class of 2028, juniors", ["AMH, BioMed, Outpost, Lincoln Avenue and Faropoint all fit. BioMed is first, with a January 8 deadline.", "Then write to 20 local owners and developers. Look at who bought the last ten buildings in your city.", f"If a large fund is the dream, expect to get there after a few years in banking or brokerage. The {a('private-equity-recruiting-timeline', 'PE timeline')} shows how."], tag="Age 20")
             + card("Class of 2027, seniors", ["Lincoln Avenue names spring 2027 graduates, and AMH takes people who have already graduated.", "Search full-time titles too: acquisitions analyst, asset management analyst, underwriting analyst, commercial real estate credit analyst."], tag="Age 21")
             + card("Freshmen and high school seniors", ["Ask to shadow a commercial broker or property manager for a day.", "Keep a list: ten buildings near you, with rent, price and cap rate. It is a better interview story than any certificate.", "Under 18? Have a parent read the message first, and never tour an empty building with someone you just met."], tag="Age 17 and 18")),
            ("An email that gets a reply",
             mail("Student who priced 412 Main Street", "Hi Ms. Ortiz,\nI am a junior at State University and I follow apartment sales in Columbus. I used public records to price the building on Main Street your firm bought in May. I got to a cap rate near 6%, and I am not sure I handled taxes correctly.\nCould I ask you two questions about it by phone for 15 minutes? I am also looking for a summer 2027 internship and would start with whatever is least fun.\nThank you,\nJordan Lee")
             + p("Names, city and building are examples. Swap in a real deal and do the math first. The admitted mistake is what makes it work.")),
            ("Before you commit",
             ul("<b>It is a specialty.</b> Two summers in real estate and people stop picturing you anywhere else.",
                "<b>Small firms may have no full-time seat.</b> Ask early what happened to the last intern.",
                "<b>Rates run your life.</b> When borrowing gets expensive, deals stop, and so does hiring.",
                f"<b>It can lead to banking,</b> mostly to real estate groups. General banks will still test you on {a('valuation-methods-explained', 'company valuation')}.")),
            ("Open and upcoming right now", openings(text="real estate|\\bjll\\b", limit=8)),
            ("Sources", sources(
                ("AMH", AMH, "tasks, interviews from January, still open"),
                ("BioMed Realty", BIOMED, "pay, tasks, deadline"),
                ("Bain Capital real estate", BAIN_RE, "pay and summer"),
                ("PJT Park Hill real estate", PJT_RE, "pay and class years"),
                ("Houlihan Lokey real estate valuation", HL_RE, "pay, cities, class years, Argus"),
                ("Outpost", "https://jobs.ashbyhq.com/outpost/66eb4d20-787d-4935-b39b-4968818c8764", "pay"),
                ("Lincoln Avenue copy on DirectlyApply", "https://directlyapply.com/job/6b16626922e4bfe879dae724", "pay and class years"),
                ("Faropoint on Built In", "https://builtin.com/job/fund-finance-internship-summer-2027/13785772", "pay and class"),
                ("Sculptor", SCULPTOR, "2028 dates, pay, class year"),
                ("Henderson Park", "https://hendersonpark.com/careers/investment-summer-analyst/", "pay and closing date"),
                ("FCP posting copy", "https://unlisted.careers/job/fcp-2027-summer-private-equity-internship-fcp-2289805f", "pay and closing date"),
                ("Blackstone posting at the University of Washington", "https://careers.uw.edu/jobs/blackstone-2027-blackstone-real-estate-core-breit-shareholder-relations-summer-analyst/", "$110,000 a year for an investor relations seat"))),
        ],
        faqs=[
            ("How much do real estate private equity interns make?", "Smaller firms list $20 to $25 an hour for summer 2027. Henderson Park paid $16,000 for ten weeks, which is $40 an hour at 40 hours. Large funds quote yearly figures: Sculptor lists $115,000 to $125,000, prorated, for summer 2028, and Bain Capital lists $2,100 a week."),
            ("Is Blackstone real estate open for summer 2027?", "The one 2027 real estate posting we found was for shareholder relations at $110,000 a year, prorated. That is a client role, not buying buildings. Check the firm's site for the current list."),
            ("What should I know for the interview?", "Cap rate, NOI, equity multiple, and one real building you can price from memory. Many firms also give a short Excel test: rents in, costs out, loan, sale, return."),
            ("Do I need Argus?", "It helps for office and retail work, and Houlihan Lokey's valuation team strongly prefers it. For apartments, strong Excel is usually enough. Do not pay a lot for a course before someone asks for it."),
        ],
        related=["private-equity-internship", "blackstone-internship", "private-credit-internship", "irr-moic-cheat-sheet", "sophomore-finance-internships", "paper-lbo-practice-problems", "search-fund-internship", PILLAR],
        cta=("Returns math is the whole interview. Practice IRR and multiples until they are quick.", T, "#train"),
    ),

    # ================================================================ 8. FAMILY OFFICE
    dict(
        slug="family-office-internship", parent=PILLAR,
        h1="Family office internship: how to find one, what it pays and what you do",
        title="Family Office Internship: Pay, How to Find One | M&A Prep",
        desc="Family office internships rarely get posted. Real 2027 pay from $25 an hour to $3,461 a week, where to look, an email to send, and a cash planning case.",
        short="A family office invests and organizes the money of one rich family, or a few. A family office internship can pay $25 to $38 an hour, and the Dalio Family Office listed $2,800 to $3,461 a week for summer 2027. Most are never advertised, so you find them through people and direct emails.",
        lede=["There is no family office recruiting season. There is no campus booth. Some are a handful of people who look after everything from farmland to startups and would rather not be found.",
              "That is annoying, and it is also the opening. A short, careful message from a student stands out there in a way it never will at a big bank."],
        sections=[
            ("One family or many: know which you are applying to",
             tbl(["", "Single family office", "Multi-family office"], [
                 ["Who it serves", "One family", "Many wealthy families"],
                 ["Feels like", "A tiny investment firm with odd errands", f"A high-end {a('wealth-management-internship', 'wealth management')} firm"],
                 ["Posts jobs?", "Rarely", "Yes, on a normal careers page"],
                 ["Good for", "Investing range, contact with decision makers", "Training, structure, a name people know"],
                 ["Main risk", "No plan for you, no full-time seat", "Client paperwork more than investing"],
             ]) + p("Search results mix the two. Corient, for example, calls itself a multi-family office and posts internships in several cities. Most of what you will find online is the second kind.")),
            ("What postings have paid",
             tbl(["Office", "Role", "Pay", "Status"], [
                 ["Dalio Family Office (one family)", "Global macro research, New York, summer 2027, two seats", "$2,800 to $3,461 a week", "Now closed. Last seen live November 6, 2026."],
                 ["Delaware Ladera (one family)", "Energy research, Boston, one day a week", "$30 to $35 an hour", "Now closed. Listing ended December 19, 2026. Took students after one year of business classes."],
                 [x("https://cdo.business.rice.edu/jobs/stone-garden-group-student-intern-investments-full-time/", "Stone Garden Group") + " (one family)", "15-week investments internship, Houston, in person", "Not in what we checked", "Runs programs for undergraduates"],
                 [x("https://internentry.com/jobs/private-investments-intern-summer-2027-3effea7b", "SCS, part of Focus") + " (many)", "Private investments, Boston, June 8 to August 13, 2027", "$25 an hour", "Posted in September. December 2027 to spring 2028 graduates."],
                 [x(CORIENT_PI, "Corient") + " (many)", "Portfolio team, Chicago or Dallas, summer 2027", "$37.50 an hour", "Open January 2. Rising seniors. No deadline listed."],
                 ["Rockefeller (many)", "Wealth planning in its family office group, New York", "$35 an hour", "Apply-by date was September 22. 2028 graduates. Posted in August."],
             ]) + p("Three of these six are already closed. We keep them because they show what the work pays and when it gets posted.")),
            ("What fills the day",
             p("Delaware Ladera's posting is unusually clear. Interns get one question at a time, such as how a certain energy market works. They dig through filings and government data, build a table or chart, and write a short memo. They are told they will not be asked to recommend investments.",
               "Other weeks are less tidy. You may compare two private funds, track money promised but not yet paid in, check a property bill, and book a meeting with the tax lawyer. If you need a neat job description, this is not your place.")),
            ("How to find the ones nobody posts",
             ol("<b>Start with alumni.</b> Search LinkedIn for your school plus \"family office\", then plus \"family capital\", \"holdings\" or \"family investments\". Many never use the words family office.",
                "<b>Work backward from money.</b> Who sold a big company near you in the last ten years? Search that person's name with \"capital\" or \"ventures\".",
                "<b>Ask the helpers.</b> Local tax, estate and private bank people know every family office in town. Ask who takes interns.",
                "<b>Look at small deals.</b> Press releases list who invested. Family names show up often.",
                "<b>Offer part-time.</b> One day a week in spring is easy to say yes to. Summer often follows.")
             + mail("Student research help, one day a week", "Hi Mr. Reyes,\nI am a sophomore at State University studying finance. I read that your group owns two industrial buildings and invests in small manufacturers.\nI wrote a two-page note on how higher power prices affect plants like those. It is attached. If it is useful, I would like to help with research one day a week this spring, on any topic you need.\nIf that is not possible, could I ask how you chose this kind of work? Ten minutes would be plenty.\nThank you,\nSam Carter")
             + p("The names are examples. Send your own note, never a promise of one. Keep the family's name out of public posts. Privacy is the first test, and you are being graded from the first email.")),
            ("The case they like: can the family pay its bills?",
             problem("Rich on paper, short on cash",
                     "A family has $200 million: $90 million in private funds, $70 million in stocks, $30 million in bonds, $10 million in cash. It has promised another $30 million to private funds. It spends $7 million a year. Stocks fall 30% and the private funds ask for all of the promised money over two years. Is there a problem? (Made-up family.)",
                     [("Money you can reach after the fall", "70 x 70% + 30 + 10", "$89M"),
                      ("Owed to private funds", "", "$30M"),
                      ("Two years of spending", "2 x 7", "$14M"),
                      ("Left over", "89 - 30 - 14", "$45M"),
                      ("Share now locked up", "120 / (120 + 45)", "73%, up from 45%")],
                     "They can pay. But nearly three quarters of the money is now locked away, and they never chose that. A good intern says: stop new promises to private funds until the mix comes back, and keep at least two years of spending in cash and bonds. We assumed private fund values did not move, which is generous.")),
            ("From 21 down to 17",
             p("<b>At 21,</b> these offices like people with a year or two somewhere else first. If one offers you a full-time job straight from school, ask who will train you. Without a teacher you can lose two years. A multi-family office is the safer first job.",
               "<b>At 20,</b> use both lists. Apply to Corient and SCS as normal jobs. Put your real effort into ten private emails, because the pile there is small.",
               f"<b>At 19,</b> you are the best fit for part-time work in the spring. Delaware Ladera's seat only needed one year of business classes. A memo from that job is gold in {a('sophomore-finance-internships', 'sophomore recruiting')}.",
               "<b>At 18,</b> learn to write a clean one-page memo with a source for each number. It is the only skill all of these places share. Ask a professor to grade one.",
               "<b>At 17,</b> wait. You would be asking private people for access to private things. If a family friend works at one, ask for a conversation, with a parent in the loop, not a job.")),
            ("The honest trade",
             p(f"You get range, trust and a seat near the person who decides. You give up training, a known name and a clear next step. Bankers may not recognize the office, so your resume has to explain the work in numbers. For people who want investing later, it pairs well with {a('asset-management-internship', 'asset management')} or {a('venture-capital-internship', 'venture capital')}. For banking, it is a good story but not proof you can model.",
               "One more thing. In a family office the family is the boss, the client and sometimes the problem. Ask people who left why they left.")),
            ("Open and upcoming right now", p("Our tracker has no single family offices today, because they rarely post. These are the closest wealth seats.") + openings(text="family office|private wealth|wealth management", limit=6)),
            ("Sources", sources(
                ("Dalio Family Office copy on ApplyAll", "https://applyall.com/jobs/us/2027-summer-intern-investment-global-macro-at-dforeferrals-jc_8e00042d8307ecc1f07959e3", "pay, seats, last seen date"),
                ("Delaware Ladera at Babson", "https://career.babson.edu/jobs/friends-of-babson-ugccd-research-intern-investment-team-at-delaware-ladera/", "pay, tasks, rules"),
                ("Stone Garden Group at Rice", "https://cdo.business.rice.edu/jobs/stone-garden-group-student-intern-investments-full-time/", "length and format"),
                ("SCS copy on InternEntry", "https://internentry.com/jobs/private-investments-intern-summer-2027-3effea7b", "pay and dates"),
                ("Corient", CORIENT_PI, "pay, cities, class year"),
                ("Rockefeller copy on Simplify", "https://simplify.jobs/p/607b8626-1f8c-40b2-acbb-1852fe591947/Summer-Analyst-Intern", "pay, class year, apply-by date"),
                note="Several of these are copies on job boards or university sites, because the offices do not keep public career pages. Confirm with the office. Checked January 2, 2027.")),
        ],
        faqs=[
            ("How much does a family office internship pay?", "Multi-family offices listed $25 to $37.50 an hour for summer 2027. Single family offices vary wildly: Delaware Ladera paid $30 to $35 an hour part-time, and the Dalio Family Office listed $2,800 to $3,461 a week."),
            ("How do I get one with no connections?", "Make the connection. Find small offices through alumni, local deals and press releases, then send a short email with a real piece of research attached. Ten careful emails beat a hundred copies."),
            ("Is a family office internship good for private equity?", "It can be, if the office buys companies directly and you worked on it. If it mostly picks outside funds, it points toward asset management instead. Ask before you accept."),
            ("Do family offices take freshmen?", "Now and then, part-time. Delaware Ladera's posting asked for one finished year of business classes. Without that, expect to lead with a writing sample."),
        ],
        related=["wealth-management-internship", "asset-management-internship", "venture-capital-internship", "private-equity-internship", "how-to-prepare-for-a-coffee-chat", "coffee-chat-questions", "off-cycle-finance-internships", PILLAR],
        cta=("Private offices hire from conversations. Practice yours before you send the email.", T, "#coffee"),
    ),

    # ================================================================ 9. RISK MANAGEMENT
    dict(
        slug="risk-management-internship", parent=PILLAR,
        h1="Risk management internship: seats open now, pay and the math they test",
        title="Risk Management Internship 2027: Pay and Openings | M&A Prep",
        desc="Risk management internships for summer 2027: BMO closes January 14, WebBank January 31. Real pay, the kinds of risk teams, and a value at risk problem.",
        short="A risk management internship puts you on the team that measures what a bank could lose and tells traders and lenders when to stop. Summer 2027 postings start near $16 an hour at a regional bank and reach $43.50 at iCapital in New York. BMO takes applications until January 14 and WebBank until January 31.",
        lede=["Risk is the job at a bank that students forget to apply for. It uses the same math as trading and the same credit skills as lending, and it is easy to overlook.",
              "If you want deals, this is not the straight road. If you like finding the hole in someone else's plan, it may be the best seat in the building."],
        sections=[
            ("Deadlines first",
             tbl(["Where", "What", "Pay", "Who", "Apply by"], [
                 [x(BMO_NY, "BMO, New York") + " and " + x(BMO_CHI, "Chicago"), "Ten weeks across market, credit, operational and other risk teams, June 7 to August 13", "$55,000 to $110,000 a year in New York, $45,000 to $95,000 in Chicago", "One to two years of intern or project work, or a mix with school", "<b>January 14, 2027</b>"],
                 [x(UMB_RISK, "UMB"), "Risk reports and analytics, Kansas City", "$33,786 to $49,698 a year", "See posting", "45 days from November 30, so about <b>January 14, 2027</b>"],
                 [x(WEBBANK, "WebBank"), "Credit and counterparty risk, New Jersey", "Paid, see posting", "Junior or senior in fall 2027", "<b>January 31, 2027</b>"],
                 [x(ASSOC, "Associated Bank"), "Keeping the bank running in a crisis, Green Bay, Milwaukee or Omaha", "$16.02 to $27.46 an hour", "Sophomores to seniors when it starts, not yet graduated", "None listed, posted December 30"],
                 [x(BAIRD_RISK, "Baird"), "Projects across the risk department, Milwaukee", "Rate not listed", "Local students of any major, graduating May 2028 to May 2029", "None listed, posted December 10"],
                 [x(ICAP_RISK, "iCapital"), "Risk services, New York, June 9 to August 6", "$43.50 an hour", "Graduating in 2028 or 2029", "None listed"],
                 [x(HOOD_RISK, "Robinhood"), "Enterprise risk, Washington, DC", "$32 an hour", "Graduating winter 2027 or spring 2028", "None listed"],
                 [x(COIN_RISK, "Coinbase"), "Payment risk, New York, hybrid, 12 weeks", "$40 an hour", "Technology, finance or analytics majors", "None listed"],
                 [x(FHLB_IN, "FHLBank Indianapolis"), "Market risk, ten weeks", "Paid, rate not listed", "Done with sophomore year by summer", "None listed"],
                 [x(FHLB_TX, "FHLBank Dallas"), "Market risk, Irving, Texas", "Rate not listed", "3.25 GPA", "None listed"],
             ]) + p(f"BMO and UMB post yearly ranges for the job, not a promise to interns. Ask the recruiter for the hourly rate. An FHLBank is a lender owned by its member banks. Already gone: State Street's Boston seats ($41,600 to $65,000 a year), KeyBank's Cleveland risk internship ($23 an hour), RBC's investment risk seat in Minneapolis ($30 an hour), and JPMorgan's market risk program for sophomores, which had an apply-by date of December 12.")),
            ("The kinds of risk, in plain words",
             tbl(["Team", "The bad day it plans for", "Skills"], [
                 ["Market risk", "Prices move against the bank", "Statistics, Python or strong Excel"],
                 ["Credit risk", "A borrower stops paying", f"Reading statements. Same base as {a('corporate-banking-internship', 'commercial banking')}."],
                 ["Operational risk", "A system fails, a person makes a costly mistake, a thief gets in", "Process thinking, clear writing"],
                 ["Model risk", "The formula everyone trusts is wrong", "Math, patience, some courage"],
                 ["Compliance and money laundering", "The bank helps a criminal without knowing it", "Detail, rules, judgment"],
             ]) + p("The first two are closest to the money and lead to the most other jobs. When a form asks you to rank teams, that is the order to use if you want options.")),
            ("The number every market risk team prints daily",
             problem("Is the risk model broken?",
                     "A desk holds $10 million of stock that moves 1.2% on a typical day (one standard deviation). What loss should it beat on only 5% of days? Last year had 250 trading days, and losses were worse than that number on 19 of them. Is the model fine? (Made-up desk. The 95% one-sided multiplier is 1.645.)",
                     [("One-day value at risk, 95%", "$10,000,000 x 1.2% x 1.645", "$197,400"),
                      ("Bad days you should expect", "250 x 5%", "12.5"),
                      ("Bad days you got", "", "19"),
                      ("Chance of 19 or more if the model is right", "Binomial, 250 days at 5%", "About 5%")],
                     "It is suspicious, not proven. A correct model would do this about one year in twenty. The better move is to look at when the 19 days happened. If they came in one cluster, the model reacts too slowly when markets turn rough. And never call $197,400 the most you can lose. It is the line you cross on the bad days. It says nothing about how far.")
             + p("Credit teams have their own version. A $5 million loan with a 2% chance of default, where you would lose 40% if it happened, has an expected loss of 2% x 40% x $5 million = $40,000 a year.")),
            ("Is there a seat for your year?",
             ul(f"<b>Sophomores (19):</b> better than most fields. WebBank, Associated Bank, Baird, iCapital and FHLBank Indianapolis all accept you for summer 2027. JPMorgan's program was built for your class, so set a reminder for next fall. {a('sophomore-finance-internships', 'More for sophomores')}.",
                "<b>Juniors (20):</b> do BMO and UMB first, because both close around January 14. Then Baird, iCapital and Robinhood, then WebBank before January 31. Lead with a project where you checked something and found it wrong. If your school has a trading or stats class with code, put the code on your resume.",
                f"<b>Seniors (21):</b> aim at full-time. A job board lists two {x(SIFT_RISK, 'risk programs for 2027 graduates')} in New York: BNY at $52,000 to $80,000 and Deutsche Bank at $75,000. KeyBank's {x(KEYROT, 'two-year analyst program')} with a risk rotation closes January 8.",
                "<b>Freshmen (18):</b> nothing above takes you. Take statistics this spring instead of next year, and learn enough Python to load a price file and measure how much it moves.",
                "<b>High school seniors (17):</b> no internship here either. AP Statistics is the best early step. Then track one stock for 60 days and work out its typical daily move. You will understand the problem above.")),
            ("Interview questions worth ten minutes",
             qa([("Explain value at risk to my grandmother.", "\"On 19 days out of 20, we should not lose more than this amount. On the other day, we could lose more, and this number does not tell you how much.\""),
                 ("A trader makes a lot of money and ignores your limit. What do you do?", "Write it down and raise it the same day, through the proper chain, even though the trade is winning. A limit that bends for winners is not a limit. This is a character question. Do not hedge."),
                 ("Which risk is most overlooked right now?", "Pick one, explain who would lose and how it could spread, then name the number you would watch. A clear, modest answer beats a scary one.")])),
            ("Can it lead to trading or banking?",
             p(f"Sometimes. Market risk people sit near the desks and learn the products, and a few cross over to {a('sales-and-trading-internship', 'sales and trading')}. Credit risk maps well to lending and {a('private-credit-internship', 'private credit')}. For investment banking it is a weak bridge, because you review deals and do not build them. If that is your goal, use the summer to meet bankers inside the same company.",
               f"As a career it holds up. The US median for financial risk specialists was {x(BLS_FA, '$117,330 in May 2025')}, higher than for financial and investment analysts. That figure covers all levels of experience.",
               "The downsides: you are a cost, not a money maker, so bonuses are smaller. You will be told you are slowing things down. And when you do the job perfectly, nothing happens, and nobody notices.")),
            ("Open and upcoming right now", openings(text="\\brisk\\b|restructuring", limit=8) + p(f"Restructuring rows are here because it is the other side of credit risk: what happens after a borrower fails. See the {a('restructuring-internship', 'restructuring guide')}.")),
            ("Sources", sources(
                ("BMO, New York", BMO_NY, "dates, teams, deadline, posted range"),
                ("BMO, Chicago", BMO_CHI, "same program in Chicago"),
                ("UMB", UMB_RISK, "pay range and 45-day window"),
                ("Associated Bank", ASSOC, "pay, cities, class years"),
                ("Baird risk management", BAIRD_RISK, "class years"),
                ("iCapital", ICAP_RISK, "pay, dates, class years"),
                ("Robinhood", HOOD_RISK, "pay and class years"),
                ("Coinbase payment risk", COIN_RISK, "pay and length"),
                ("FHLBank Indianapolis", FHLB_IN, "length and class rule"),
                ("FHLBank Dallas", FHLB_TX, "GPA"),
                ("State Street market risk", SSMR, "tasks and pay, now closed"),
                ("State Street AI risk copy on Sifter", "https://sifter.finance/jobs/role/state-street-state-street-enterprise-risk-management-ai-risk-governance-summer-inte-cc5ff68c", "pay, closed December 28"),
                ("WebBank on Built In", WEBBANK, "class rule and deadline"),
                ("Sifter risk and compliance list", SIFT_RISK, "BNY and Deutsche Bank rows, as of January 1, 2027"),
                ("KeyBank risk internship", KEYRISK, "pay, posting expired September 4, 2026"),
                ("KeyBank rotational program", KEYROT, "January 8 deadline"),
                ("RBC investment risk", "https://rbc.wd3.myworkdayjobs.com/en-US/ExternalPrivatePostingStudents/job/Summer-2027-Global-Asset-Management-Investment-Risk-Internship---Minneapolis--MN_R-0000189986", "pay and closed date"),
                ("JPMorgan program on the New York Labor Department board", "https://seasonalworks.labor.ny.gov/new-york-ny/2027-market-risk-management-internship-emerging-talent-summer-experience-program/C851ABA585334117A8759A3C812EED9A/job/", "class years and apply-by date"),
                ("US Bureau of Labor Statistics, financial analysts", BLS_FA, "median pay for risk specialists"))),
        ],
        faqs=[
            ("What does a risk management intern do?", "Runs and checks daily or weekly risk reports, looks into numbers that moved, and helps write up limits and problems. State Street's market risk posting also mentioned talking with trading desks."),
            ("How much do risk interns get paid?", "Open summer 2027 postings run from $16.02 an hour at the low end of Associated Bank's range to $32 at Robinhood, $40 at Coinbase and $43.50 at iCapital. KeyBank listed $23 and RBC $30 for summer 2027. JPMorgan's sophomore market risk program listed $100,000 a year, prorated."),
            ("Do I need to know how to code?", "For market and model risk, some Python or SQL helps a lot. For credit, operational and compliance teams, good Excel and clear writing matter more."),
            ("Is risk management a good internship for sophomores?", "Yes. JPMorgan ran a paid market risk internship just for sophomores for summer 2027, and five employers in our table accept them too. It also gives you real data to talk about when bank applications for the next summer open."),
        ],
        related=["corporate-banking-internship", "sales-and-trading-internship", "quant-internship", "private-credit-internship", "jpmorgan-internship", "sophomore-finance-internships", "bond-math-interview-questions", PILLAR],
        cta=("Risk interviews mix stats, markets and judgment. Practice all three for free.", T, "#interview"),
    ),
]

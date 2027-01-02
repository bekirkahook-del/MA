#!/usr/bin/env python3
"""Bank and brokerage internship guides, part 3 (Jan 2, 2027): RBC, UBS, Barclays, Deutsche Bank, Baird,
Raymond James, Piper Sandler. Every date and pay figure was checked on a page listed in Sources.
Open and closed status was rechecked on the night of January 1, 2027.
Built by career_build.py. Defines GUIDES only."""
from careerkit import a, card, mail, ol, openings, p, problem, qa, script_block, sources, tbl, ul  # noqa: F401


def link(src, text):
    """In-text link to one of the source pages below."""
    return f'<a href="{src[1]}" rel="noopener">{text}</a>'


# ---------------------------------------------------------------- RBC
_RJ = "https://jobs.rbc.com/ca/en/job/"
_RW = "https://rbc.wd3.myworkdayjobs.com/en-US/"
_NYC = "New-York-New-York-United-States-of-America/"
RB_NY = ("RBC: 2028 New York investment banking posting", _RJ + "RBCAA0088R0000191661EXTERNALENCA/2028-Capital-Markets-Global-Investment-Banking-Summer-Analyst")
RB_NYW = ("RBC Workday copy of the New York posting", _RW + "RBCEARLYTALENT1/job/XMLNAME-2028-Capital-Markets--Global-Investment-Banking-Summer-Analyst_R-0000191661")
RB_HOU = ("RBC: 2028 Houston energy posting", _RJ + "RBCAA0088R0000191659EXTERNALENCA/2028-Capital-Markets-Global-Investment-Banking-Summer-Analyst")
RB_SFT = ("RBC: 2028 San Francisco technology posting", _RJ + "RBCAA0088R0000191660EXTERNALENCA/2028-Capital-Markets-Global-Investment-Banking-Summer-Analyst")
RB_SFM = ("RBC: 2028 San Francisco M&A posting", _RW + "RBCEARLYTALENT1/job/XMLNAME-2028-Capital-Markets--Global-Investment-Banking-Summer-Analyst---San-Francisco-M-A_R-0000192008")
RB_ST = ("RBC: 2028 sales and trading posting", _RW + "RBCGLOBAL1/job/" + _NYC + "XMLNAME-2028-Capital-Markets--Global-Markets-Sales---Trading-Analyst_R-0000191757")
RB_OR = ("RBC: 2028 markets origination posting", _RW + "RBCGLOBAL1/job/" + _NYC + "XMLNAME-2028-Capital-Markets--Global-Markets-Origination-Summer-Analyst_R-0000191762")
RB_ER = ("RBC: 2028 equity research posting", _RJ + "RBCAA0088R0000191769EXTERNALENCA/2028-Global-Markets-Summer-Associate-Equity-Research")
RB_RE = ("RBC: 2028 Dallas real estate posting", _RW + "RBCGLOBAL1/job/Dallas-Texas-United-States-of-America/XMLNAME-2028-Capital-Markets--Real-Estate-Capital-Partners-Summer-Analyst_R-0000191700-1")
RB_GRM = ("RBC: US Group Risk Management Rotational Program 2027", _RJ + "RBCAA0088R0000193148EXTERNALENCA/Analyst-US-Group-Risk-Management-Rotational-Program-2027")
RB_WIL = ("RBC: 2027 Wilmington securitization posting", _RJ + "RBCAA0088R0000188801EXTERNALENCA/2027-Global-Markets-Summer-Analyst-Securitization-Financing-Portfolio-Managment-Delaware")
RB_WM = ("RBC: 2027 US Wealth Management posting, Minneapolis", _RW + "ExternalPrivatePostingStudents/job/Summer-2027-US-Wealth-Management-Internship_R-0000187999-2")
RB_WT = ("Job board copy of the 2027 wealth technology posting", "https://jobs.msccn.org/minneapolis-mn/summer-2027-us-wealth-management-technology-internship/534FD77AB2484BFABF54345F02942633/job/")
RB_PROG = ("RBC Capital Markets: programs page", "https://www.rbccm.com/en/careers/programs.page")
RB_MUNI = ("RBC: full-time healthcare municipal finance analyst, New York", _RW + "RBCGLOBAL1/job/" + _NYC + "Analyst--US-Municipal-Finance--Healthcare-M-A-Investment-Banking_R-0000194349")
RB_TS = ("RBC: full-time trade support analyst, New York", _RW + "RBCGLOBAL1/job/" + _NYC + "Analyst--Trade-Support_R-0000186969-1")
RB_TOR = ("RBC: 2028 Toronto investment banking posting (Canada)", _RW + "RBCEARLYTALENT1/job/TORONTO-Ontario-Canada/XMLNAME-2028-Capital-Markets--Global-Investment-Banking-Summer-Analyst--4-Months-_R-0000195084")
RB_TB = ("RBC: 2027 Toronto transaction banking posting (Canada)", _RW + "RBCGLOBAL1/job/TORONTO-Ontario-Canada/XMLNAME-2027-Capital-Markets--Global-Transaction-Banking--Client-Management-Summer-Analyst--4-Months-_R-0000194953")
RB_SIF = ("Sifter: when RBC student postings went up and came down", "https://sifter.finance/jobs/firm/rbc-capital-markets")

# ---------------------------------------------------------------- UBS
_UE = "https://www.ubs.com/global/en/careers/early-careers/"
UB_GM = ("Ramapo College copy of the 2028 Global Markets posting", "https://careercenter.ramapo.edu/jobs/ubs-2028-summer-internship-global-markets-new-york/")
UB_SUM = ("UBS: Summer Internship Program", _UE + "summer-internship-program.html")
UB_FAQ = ("UBS: early careers FAQ", _UE + "faq.html")
UB_GTP = ("UBS: Graduate Talent Program", _UE + "graduate-talent-program.html")
UB_TT = ("UBS: Tomorrow's Talent program", _UE + "tomorrows-talent-program.html")
UB_LIST = ("inroad: UBS summer 2028 roles, with opening dates", "https://www.the-inroad.com/companies/ubs/summer-internship/2028")
UB_L27 = ("inroad: UBS summer 2027 roles, open and closed", "https://www.the-inroad.com/companies/ubs/summer-internship/2027")
UB_BNY = ("Finance Link copy of the 2028 New York banking posting", "https://thefinancelink.com/jobs/ubs-2028-summer-internship-global-banking-new-york-1223764a1758e2e2c7b2686abb54f5e015ca64d0")
UB_BCH = ("Base Career copy of the 2028 Chicago banking posting", "https://basecareer.co/jobs/2028-summer-internship-global-banking-chicago-chicago-c44705ac695546d6a7a58b10aa13f468")
UB_BER = ("Base Career copy of the 2028 equity research posting", "https://basecareer.co/jobs/2028-summer-internship-global-equity-research-new-new-york-city-8428a931ec6c497f95c9dbe66148b15e")
UB_TRK = ("Trackr: 2028 Global Markets, opening date and first stage", "https://app.the-trackr.com/programme/4e54c6cbom/2028-summer-internship-global-markets")
UB_FA = ("Intern Dock copy of the 2027 New Jersey financial advisor posting", "https://www.interndock.com/internships/ubs/2027-summer-internship-financial-advisor-new-jersey-0d31419e-e565-4f23-9400-8b7fb3be8322")

# ---------------------------------------------------------------- Barclays
_BC = "https://search.jobs.barclays/"
_BW = "https://barclays.wd3.myworkdayjobs.com/en-US/External_Career_Site_Barclays"
_BWJ = _BW + "/job/New-York-745-7th-Avenue/"
BA_FAQ = ("Barclays: early careers FAQ", _BC + "faqs")
BA_PROC = ("Barclays: application process", _BC + "internship-graduate-application")
BA_DISC = ("Barclays: Discovery Programme", _BC + "discovery")
BA_LIST = ("Barclays: US internship search results", _BC + "search-jobs/intern/United%20States/22545/1/2/6252001/39x7599983215332/-98x5/50/2")
BA_COV = ("Barclays: 2028 Coverage/M&A posting", _BWJ + "Banking-Analyst--Coverage-M-A--Summer-Internship-Program-2028-New-York-City_JR-0000137802")
BA_CM = ("Barclays: 2028 Capital Markets posting", _BWJ + "Banking-Analyst--Capital-Markets--Summer-Internship-Program-2028-New-York-City_JR-0000137800")
BA_CHI = ("Barclays: 2028 Chicago posting", _BW + "/job/Chicago-190-South-LaSalle-Street/Banking-Analyst-Summer-Internship-Program-2028-Chicago_JR-0000137785")
BA_SF = ("Barclays: 2028 San Francisco posting", _BW + "/job/San-Francisco-Four-Embarcadero-Center/Banking-Analyst-Summer-Internship-Program-2028-San-Francisco_JR-0000137795")
BA_HOU = ("Barclays: 2028 Houston posting", _BW + "/job/Houston-609-Main-Street/Banking-Analyst-Summer-Internship-Program-2028-Houston_JR-0000137789")
BA_ST = ("Barclays: 2028 Sales, Trading and Structuring posting", _BWJ + "Sales--Trading-and-Structuring-Analyst-Summer-Internship-Program-2028-New-York_JR-0000139050")
BA_ER = ("Barclays: 2028 Equity Research posting", _BWJ + "Equity-Research-Analyst-Summer-Internship-Program-2028-New-York_JR-0000139045")
BA_PF = ("Barclays: 2028 Public Finance posting", _BWJ + "Public-Finance-Analyst-Summer-Internship-Program-2028-New-York_JR-0000139048")
BA_FT = ("Barclays: Banking Analyst Graduate Program 2027", "https://barclays.wd3.myworkdayjobs.com/External_Career_Site_Barclays/job/New-York-745-7th-Avenue/Banking-Analyst--Coverage-M-A--Graduate-Program-2027-New-York-City_JR-0000123420-1")
BA_OPS = ("newgrad.ai copy of the 2027 Whippany operations posting", "https://newgrad.ai/jobs/2027-operations-analyst-summer-internship-program-whippany-81f8a712")
BA_EXT = ("Extern: Barclays Discovery Program guide", "https://www.extern.com/post/barclays-discovery-program-guide")
BA_CR = ("Barclays: 2028 Credit Research posting", _BWJ + "Credit-Research-Analyst-Summer-Internship-Program-2028-New-York_JR-0000139046")
BA_QA = ("Barclays: 2028 Markets Quantitative Analyst posting", _BWJ + "Markets-Quantitative-Analyst-Summer-Internship-Program-2028-New-York_JR-0000139049")
BA_SIF = ("Sifter: when Barclays student postings went up and came down", "https://sifter.finance/jobs/firm/barclays")

# ---------------------------------------------------------------- Deutsche Bank
_DR = "https://db.recsolu.com/external/requisitions/"
DB_WIN = ("Deutsche Bank: application windows by country", "https://karriere.db.com/students-graduates/your-application/index?language_id=1")
DB_FIC = ("Deutsche Bank: 2028 Fixed Income and Currencies posting", _DR + "peMNnhnvhIBj-AzUqy2KPQ")
DB_NY = ("Deutsche Bank: 2028 New York coverage posting (closed)", _DR + "YNydZ1yak-QN6nbI3l31uA")
DB_CHI = ("Deutsche Bank: 2028 Chicago coverage posting (closed)", _DR + "bpGaW8NZsDblM1-CMeMZeQ")
DB_AUD = ("Deutsche Bank: 2027 Jacksonville audit posting", _DR + "G2ethYSdrLjbil3JM9fNng")
DB_CARY = ("Deutsche Bank: 2027 Cary technology posting", _DR + "ETGZI4z2L5qr_QzQNJC8KQ")
DB_CRO = ("Deutsche Bank: 2027 Graduate Program, Chief Risk Office", _DR + "iWzWiizt9RqJt9Mf-_jBKg")
DB_ANY = ("Deutsche Bank: 2027 New York audit posting", _DR + "DpatuTjTogsHXPYkvDMOKw")
DB_HR = ("Deutsche Bank: 2027 New York human resources posting", _DR + "mYSuRov0X1bpzooud15iWg")
DB_TNY2 = ("Deutsche Bank: 2027 New York technology posting", _DR + "utrM7YhSIN2pudx_g6Rh2w")
DB_WM = ("Kelley School copy of the 2027 wealth management posting", "https://careers.kelley.iu.edu/jobs/deutsche-bank-deutsche-bank-internship-program-private-bank-wealth-management-new-york-2027/")
DB_WMC = ("Deutsche Bank: 2027 wealth management page, registration closed", _DR + "xm023EaOyAqDMSBwX2AJOQ")
DB_QT = ("Kelley School copy of the 2027 quant posting", "https://careers.kelley.iu.edu/jobs/deutsche-bank-deutsche-bank-internship-program-quant-gsa-new-york-2027/")
DB_SIF = ("Sifter: when Deutsche Bank student postings went up and came down", "https://sifter.finance/jobs/firm/deutsche-bank")

# ---------------------------------------------------------------- Baird
_BJ = "https://www.bairdcareers.com/"
_BWD = "https://baird.wd1.myworkdayjobs.com/en-US/"
BD_PROG = ("Baird: internship program and FAQs", _BJ + "internships/firmwide-intern-program/")
BD_JOBS = ("Baird: job search and hiring steps", _BJ + "jobs/")
BD_BOARD = ("Baird: internship search on its job board", _BWD + "Careers?q=internship")
BD_DEBT = ("Baird: 2028 Debt Advisory posting", _BJ + "jobs/r20261397/internship-investment-banking-analyst-debt-advisory-new-york-and-chicago-summer-2028/")
BD_SHAD = ("Baird: New York shadow week posting", _BWD + "Careers/job/Institutional-Equities-Sales---Trading-Shadow-Week--May-2027----New-York-City_R20261061-1")
BD_WP = ("Baird: Wealth Planning year-round posting", _BJ + "jobs/r20261027/internship-wealth-planning-year-round/")
BD_IS = ("Baird: Investment Solutions year-round posting", _BJ + "jobs/r20261339/internship-pwm-investment-solutions-year-round/")
_BR = _BWD + "Careers/job/"
_BI = "/Internship---Private-Wealth-Management--"
BD_BRANCH = {
    "Dayton": _BR + "OH-Miamisburg" + _BI + "Dayton--OH-Summer-2027-_R20261039",
    "Owensboro": _BR + "KY-Owensboro" + _BI + "Owensboro--KY-Summer-2027-_R20261051",
    "Paducah": _BR + "KY-Paducah" + _BI + "Paducah--KY-Summer-2027-_R20261083-1",
    "Evansville": _BR + "IN-Evansville" + _BI + "Evansville--IN-Summer-2027-_R20261102-1",
    "Butler": _BR + "PA-Butler" + _BI + "Butler--PA-Summer-2027-_R20261132-1",
    "Durango": _BR + "CO-Durango" + _BI + "Durango--CO-Summer-2027-_R20261183-1",
    "Cleveland": _BR + "OH-Cleveland" + _BI + "Cleveland--OH-Summer-2027-_R20261104-2",
    "Janesville": _BR + "WI-Janesville" + _BI + "Janesville--WI-Summer-2027-_R20261290-1",
    "Rockford": _BR + "IL-Rockford" + _BI + "Rockford--IL-Summer-2027-_R20261291-1",
    "Abilene": _BR + "TX-Abilene" + _BI + "Abilene--TX-Summer-2027-_R20261336-1",
    "Sioux City": _BR + "IA-Sioux-City" + _BI + "Sioux-City--IA-Summer-2027-_R20261218-1"}


def br(city):
    return link((city, BD_BRANCH[city]), city)


BD_FPF = ("Baird: Financial Planning Foundations Program Associate", _BR + "WI-Milwaukee/Financial-Planning-Foundations-Program-Associate_R20261414-1")
BD_OPS = ("Baird: Operations Risk and Regulatory year-round posting", _BR + "WI-Milwaukee/Internship---Operations-Risk---Regulatory--Year-Round-_R20261387-2")
BD_REC = ("Baird: Wealth Management Recruiting year-round posting", _BR + "WI-Milwaukee/Internship---Private-Wealth-Management-Recruiting--Year-Round-_R20261429-1")
BD_SHM = ("Baird: Milwaukee shadow week posting", _BR + "WI-Milwaukee/Institutional-Equities-Sales---Trading-Shadow-Week--August-2027----Milwaukee_R20261062-1")
BD_SIF = ("Sifter: posting dates for Baird roles", "https://sifter.finance/jobs/firm/baird")

# ---------------------------------------------------------------- Raymond James
_RY = "https://raymondjames.wd1.myworkdayjobs.com/en-US/"
_RC = "https://www.raymondjames.com/careers/"
RJ_IB = ("Raymond James: 2028 investment banking posting", _RY + "raymondjamesearlycareers/job/New-York-New-York---United-States/XMLNAME-2028-Investment-Banking-Summer-Analyst-Program-Multiple-Locations_R-0014150")
RJ_WU = ("WayUp copy of the 2028 posting, with the city list", "https://www.wayup.com/i-Financial-Services-j-2028-Investment-Banking-Summer-Analyst-Program-Multiple-Locations-Raymond-James-985211896537296/")
RJ_BOARD = ("Raymond James: early careers job board", "https://raymondjames.wd1.myworkdayjobs.com/RaymondJamesEarlyCareers")
RJ_AUD = ("Raymond James: 2027 TriState internal audit posting", _RY + "RaymondJamesEarlyCareers/job/XMLNAME-2027-TriState-Capital---Internal-Audit-Summer-Associate---Pittsburgh--PA_R-0013979")
RJ_BR = ("Raymond James: Birmingham, Michigan branch posting", _RY + "RaymondJamesEarlyCareers/job/Branch-Seasonal-Associate---Birmingham--MI-35J_R-0013749")
RJ_SIF = ("Sifter: posted and closed dates for Raymond James roles", "https://sifter.finance/jobs/firm/raymond-james")
RJ_FAQ = ("Raymond James: internship FAQ", _RC + "internships-and-student-programs/internship-faq")
RJ_SEL = ("Raymond James: selection process", _RC + "internships-and-student-programs/our-internship-selection-process")
RJ_PROG = ("Raymond James: internships and student programs", _RC + "internships-and-student-programs")
RJ_ER = ("Raymond James: equity research internships", _RC + "early-career-experience/equity-research-internships-and-career-development")
RJ_WM = ("Base Career copy of the 2027 wealth management posting", "https://basecareer.co/jobs/2027-summer-internship-wealth-management-multiple-39ab06d3522c41f1bfc9faf37963b24f")
RJ_WML = ("L3VLUP: when the wealth posting left the careers feed", "https://www.l3vlup.com/tracker/raymond-james-2027-summer-internship-wealth-management-multiple-locations")
RJ_FM = ("Raymond James: full-time Financial Modeling Analyst, St. Petersburg", _RY + "RaymondJamesCareers/job/Saint-Petersburg-Florida---United-States/Financial-Modeling---Analysis-Associate_R-0013514")

# ---------------------------------------------------------------- Piper Sandler
_PS = "https://pipersandler.wd501.myworkdayjobs.com/en-US/Piper_Sandler_Careers"
_PC = _PS + "/job/Campus-Recruiting---2028-Investment-Banking-Summer-Analyst---"
PS_BOARD = ("Piper Sandler: job board, campus roles", _PS + "?q=campus+recruiting")
PS_MIN = ("Piper Sandler: 2028 Minneapolis posting", _PC + "Minneapolis--MN_R-100784")
PS_NY = ("Piper Sandler: 2028 New York posting", _PC + "New-York--NY_R-100785")
PS_CHI = ("Piper Sandler: 2028 Chicago posting", _PC + "Chicago--IL_R-100783")
PS_CLT = ("Piper Sandler: 2028 Charlotte posting", _PC + "Charlotte--NC_R-100782")
PS_SF = ("Piper Sandler: 2028 San Francisco posting", _PC + "San-Francisco--CA_R-100786")
PS_ATL = ("Piper Sandler: 2028 Atlanta posting", _PC + "Atlanta--GA_R-100778")
PS_BHM = ("Piper Sandler: 2028 Birmingham, Michigan posting", _PC + "Birmingham--MI_R-100780")
PS_CAP = ("Piper Sandler: 2028 Capital Solutions posting", _PC + "Capital-Solutions_R-100813")
PS_BOS = ("WayUp copy of the 2028 Boston posting", "https://www.wayup.com/i-Banking-j-Campus-Recruiting-2028-Investment-Banking-Summer-Analyst-Boston-MA-Piper-Sandler-53496858920694/")
PS_TYS = ("Notify copy of the 2028 Tysons Corner posting", "https://notify.careers/postings/1711e897-2284-4942-832a-34dc1c1eee8b")
PS_TIME = ("Piper Sandler: hiring timelines", "https://www.pipersandler.com/careers/students/hiring-timelines")
PS_CEP = ("Bentley University: 2026 Career Exploration Program notice", "https://careeredge.bentley.edu/blog/2025/10/20/hot-opportunity-alert-piper-sandler-2026-career-exploration-program-cep/")
PS_PF = ("newgrad.ai copy of the 2027 public finance posting", "https://newgrad.ai/jobs/2027-summer-internship-program-public-finance-e9cbd918")
PS_EST = ("Built In copy of the 2027 equity sales and trading posting", "https://builtin.com/job/2027-summer-internship-program-equity-sales-trading/11388990")
PS_BIO = ("Piper Sandler: Chicago biotechnology research posting", _PS + "/job/Equity-Research-Intern---Healthcare-Biotechnology_R-100837")
PS_MB = ("Piper Sandler: Merchant Banking Analyst posting", _PS + "/job/Merchant-Banking-Analyst_R-100821")
PS_SIF = ("Sifter: how long Piper Sandler postings stayed up", "https://sifter.finance/jobs/firm/piper-sandler")

IB = "investment-banking-internship"

GUIDES = [
    # ==================================================================== RBC
    dict(
        slug="rbc-internship", parent=IB,
        h1="RBC internship: what is still open after the New Year's Eve cutoff",
        title="RBC Internship 2027 and 2028: What Is Still Open | M&A Prep",
        desc="RBC internship guide, January 2027: US summer 2028 roles closed at New Year. One US summer 2027 seat is open, plus the deadline rule that catches people.",
        short="The RBC internship window for summer 2028 is closed in the US. The postings came down around New Year's Eve 2026. Juniors still have one US seat for summer 2027, in Wilmington, Delaware. The 2028 New York roles listed $110,000 a year, about $2,115 a week. That batch first went up in early November.",
        lede=["If you came here to apply for an RBC internship in New York for summer 2028, you are a day or two late. Plenty of people are. The postings said January 1. The small print said RBC stops taking applications at 11:59 PM on the day <b>before</b> that date, which was New Year's Eve.",
              "This page shows what you can still apply to, what closed, and the one skill the open US job asks for. RBC is a Canadian bank and most of its student jobs are in Toronto, so read the city before you click."],
        sections=[
            ("What you can still apply to",
             tbl(["Role", "Where", "For", "Pay", "Closes"], [
                 [link(RB_WIL, "Securitization portfolio analyst, summer 2027"), "Wilmington, Delaware", "Juniors and rising seniors. 10 weeks", "Not listed on the page we read", "No date shown"],
                 [link(RB_MUNI, "Healthcare municipal finance analyst, full time"), "New York", "Bachelor's degree and up to one year of experience", "$95,000 to $105,000 a year", "No date shown"],
                 [link(RB_TS, "Trade support analyst, full time"), "New York", "Read the experience lines before you apply", "$70,000 to $105,000 a year", "No date shown"],
                 [link(RB_TB, "Transaction banking, summer 2027"), "<b>Toronto, Canada</b>", "Four-month student job", "See the posting", "January 11, so finish on <b>January 10</b>"]])
             + p("We checked each one on the night of January 1, 2027. Wilmington is the only US summer job left that we could find. Seniors, look hard at the municipal finance job. It is about hospitals and nonprofits borrowing money, and \"0 to 1 year\" can include you.",
                 "The Canadian roles need the right to work in Canada. If you have it, RBC has many summer 2027 student jobs up in Toronto and Mississauga.")),
            ("The fine print that cost people a seat",
             script_block("How RBC words it, in plain English", "The posting lists an \"application deadline.\" Lower down, a note says applications are accepted until 11:59 PM on the day prior to that deadline.")
             + p("So a January 11 deadline means January 10 at night. A Sunday, this year. Write the earlier date in your calendar and ignore the later one. One more habit: some RBC jobs sit on two sites, and this cycle the New York banking job showed January 1 on one and December 31 on the other. When two dates disagree, trust the earlier one.")),
            ("What closed, so you know what to expect next time",
             tbl(["Role (now closed)", "City", "What made it different", "Annual rate"], [
                 ["Investment banking 2028", "New York", "Eight industry groups and seven product groups", "$110,000"],
                 ["Investment banking 2028", "Houston", "Energy and nothing else", "$110,000"],
                 ["Investment banking 2028, two postings", "San Francisco", "One for technology, one for M&amp;A", "$110,000"],
                 ["Sales and trading 2028", "New York", "Trading desks", "$110,000"],
                 ["Markets origination 2028", "New York", "Building bonds out of loans", "$110,000"],
                 ["Equity research 2028", "New York", "Writing about stocks", "$110,000"],
                 ["Real estate lending 2028", "Dallas", "One week in New York, then nine in Dallas", "Not listed"],
                 ["Risk rotational program, full time 2027", "New York", "Four six-month rotations", "$95,000 to $100,000"]])
             + p("$110,000 is a yearly rate, not a summer check. Ten weeks of it is roughly $21,150 before tax. " + link(RB_SIF, "A job tracker") + " shows the 2028 batch going up around November 4 and coming down on December 31 and January 1, so it was live for about eight weeks.")),
            ("Practice the Wilmington job in one calculation",
             p("The posting says interns check \"borrowing base\" compliance. In plain words: a lender only lends against loans that are being paid on time. The numbers below are made up.")
             + problem("Is the borrower over its limit?", "A car lender pledges $200M of loans. $12M of them are more than 60 days late, so they do not count. The bank lends 85 cents per dollar of good loans. The lender has already borrowed $162M. Is that allowed?",
                       [("Good loans", "$200M &minus; $12M", "$188M"), ("Limit", "$188M × 85%", "$159.8M"), ("Borrowed", "", "$162.0M"), ("<b>Over by</b>", "$162.0M &minus; $159.8M", "<b>$2.2M</b>")],
                       "Not allowed. The borrower must pay back $2.2M or add about $2.6M of good loans ($2.2M ÷ 85%). Saying that second fix out loud is what makes you sound like you have done the job.")),
            ("Who should do what, 17 to 21",
             ol("<b>20, junior (class of 2028).</b> Wilmington first, this weekend. Then use our " + a("corporate-banking-internship", "corporate banking") + " and " + a("risk-management-internship", "risk") + " pages for backups. Next time, look in September and October: RBC's Minneapolis wealth jobs for summer 2027 paid $20 to $30 an hour and closed in the fall.",
                "<b>21, senior (class of 2027).</b> Municipal finance, then trade support. Have a transcript ready as a PDF, because the risk program asked for one and others may.",
                "<b>19, sophomore (class of 2029).</b> RBC is done for your summer. Two close cousins are not. " + a("ubs-internship", "UBS opened five US roles on January 1") + ", and " + a("barclays-internship", "Barclays still has ten tracks up") + ". Do one of those before Monday, January 4 ends.",
                "<b>18, freshman (class of 2030).</b> Your RBC window is likely November 2027. Get one line of real work on your resume by then. A job with a cash register counts.",
                "<b>17, high school senior.</b> The US postings we read all want college students. Learn how a car loan works.")),
            ("\"Why RBC and not an American bank?\"",
             script_block("Example answer, change every detail", "\"I want energy, and I want Houston. RBC hired one group there last cycle and it was energy, so I'd know my work from day one. I grew up near a refinery and my uncle does turnaround maintenance, so I've heard oil prices argued at dinner for years. At a bigger New York program I might be placed in consumer. Here I know what I'm signing up for.\"")
             + p("It works because it names a fact about RBC that is false for most banks. Swap in your own city and your own reason. Can you apply to several RBC roles at once? Its " + link(RB_PROG, "programs page") + " says one program per intake year, but that page is mostly about London, and the US postings we read do not repeat it. Ask a campus recruiter.")),
            ("Other banks with US desks, open or coming", p("RBC's own open jobs are in the first table. This list covers other Canadian and global banks.") + openings(firm="^(bmo|td |scotia|citi$|citi )", text="^(?!.*Freshman)")),
            ("Sources", sources(
                (*RB_WIL, "the open summer 2027 seat"), (*RB_MUNI, "pay and experience"), (*RB_TS, "pay"), (*RB_TB, "January 11 date and the day-before rule"), (*RB_TOR, "a Canadian 2028 role still up"), (*RB_SIF, "a third-party record of posting dates"),
                (*RB_NY, "deadline rule, pay, groups"), RB_NYW, RB_HOU, RB_SFT, RB_SFM, RB_ST, RB_OR, RB_ER, RB_RE,
                (*RB_GRM, "rotations, pay, documents"), RB_WM, RB_WT, (*RB_PROG, "one program per intake year"))),
        ],
        faqs=[
            ("Is the RBC internship for summer 2028 still open?", "Not in the US. The New York, Houston, San Francisco and Dallas postings closed around December 31, 2026. Some 2028 roles in Toronto and other Canadian cities are still up, but those are Canadian jobs."),
            ("When will RBC open summer 2029 applications?", "RBC has not said. The summer 2028 US batch went up in early November 2026, so start checking on November 1, 2027."),
            ("How much do RBC interns get paid?", "The 2028 banking and markets postings in New York, Houston and San Francisco listed $110,000 a year, about $2,115 a week. Minneapolis wealth management listed $20 to $30 an hour for summer 2027. All of those are now closed."),
            ("What is the RBC internship acceptance rate?", "RBC does not publish one. Any percentage you see online is a guess."),
        ],
        related=[IB, "ubs-internship", "barclays-internship", "corporate-banking-internship", "finance-internships-houston", "risk-management-internship", "sophomore-finance-internships", "finance-internship-deadlines"],
        cta=("Put the real cutoff in your tracker, one day before the printed date. Free.", "Track my applications", "#recruit"),
    ),
    # ==================================================================== UBS
    dict(
        slug="ubs-internship", parent=IB,
        h1="UBS internship: five US roles just opened, and you get three applications",
        title="UBS Internship 2028: Now Open, Pay, Test Clock | M&A Prep",
        desc="UBS internship guide: five US summer 2028 roles opened January 1, 2027 at $52.88 an hour. You get three applications a year and seven days for the tests.",
        short="The UBS internship for summer 2028 opened in the US on January 1, 2027. Global Banking is hiring in New York, Chicago and San Francisco, with Global Markets and Equity Research in New York. Pay starts at $52.88 an hour. You get three applications per school year and seven days to finish the tests.",
        lede=["The UBS internship opened for US sophomores on New Year's Day, which is a very bank thing to do. Five roles went up at once. Before you click all five, know the two rules that sink people.",
              "First, you get three applications per school year across the whole US and Canada, and each city counts. Applying to banking in New York, Chicago and San Francisco spends all three. Second, once you apply, the online tests are due within 168 hours with no second try. Pick your week, then press submit."],
        sections=[
            ("The five doors, checked January 1, 2027",
             tbl(["Summer 2028 role", "City", "Pay per hour", "What the posting asks for"], [
                 [link(UB_BNY, "Global Banking"), "New York", "$52.88", "Excel, PowerPoint, and proof you can use AI tools"],
                 [link(UB_BCH, "Global Banking"), "Chicago", "$52.88", "Same"],
                 [link(UB_LIST, "Global Banking"), "San Francisco", "Not on the copy we read", "Same program, third city"],
                 [link(UB_TRK, "Global Markets"), "New York", link(UB_GM, "$52.88 to $55.28"), "A coding language if you want quantitative trading"],
                 [link(UB_BER, "Global Equity Research"), "New York", "$52.88", "Interest in stocks. The posting offers no visa, OPT or CPT help"]])
             + p("The postings we read want a graduation date between December 2028 and June 2029, a GPA of 3.2 or higher, and any major. The job runs 10 weeks. At 40 hours, $52.88 is about $2,115 a week. UBS says interns get no benefits and no bonus.",
                 "We read these roles on copies posted by schools and job boards, not on UBS's own job board, so search the title there before you apply. No closing date is listed on the trackers we checked. The one date we found is on " + link(UB_GM, "a college copy") + " of the markets role, which expires <b>January 16, 2027</b>. Treat that as your outside limit. We found no US posting yet for summer 2028 wealth or asset management.")),
            ("How to spend three applications",
             p("UBS says roles are advertised for an initial four weeks, can stay up until filled, and are read as they arrive. So be early, but do not burn all three in one night.")
             + tbl(["If you want", "Send now", "Keep in your pocket"], [
                 ["Investment banking", "One city you would live in", "One slot for a second city, one for a role you would also say yes to"],
                 ["Trading or sales", "Global Markets", "Equity research, only if you like writing"],
                 ["Stocks and writing", "Equity Research. The team follows over 3,500 stocks", "Global Markets"],
                 ["Wealth management", "Nothing yet", "All three, in case a wealth role is posted this spring"]])),
            ("The 168 hours, planned",
             ol("<b>This weekend.</b> Do the free practice tests UBS links to. Take one numerical set with a timer. Use a personal email, since UBS says so and your school inbox may block the messages.",
                "<b>Monday, January 4, 10 AM.</b> You apply with a resume. Most regions do not ask for a cover letter. The test links come soon after.",
                "<b>Tuesday and Wednesday.</b> Verbal and numerical reasoning, one per sitting, in a quiet room.",
                "<b>Thursday and Friday.</b> Inductive-logical reasoning (patterns) and the UBS Culture Match, which asks how you would act at work.",
                "<b>Weekend.</b> Your buffer. Laptops die and Wi-Fi drops.",
                "<b>Monday, January 11, 10 AM.</b> Time is up. Next comes a recorded video interview, then final interviews online or in person.")
             + p("The day split is our example. The four tests, the clock and the no-retake rule are UBS's. If you passed within the last six months, you skip them. Practice for the video with our " + a("hirevue-investment-banking", "recorded interview guide") + ".")),
            ("A numerical question like the ones you will see",
             problem("Growth from a table", "A wealth unit starts the year with $480B of client money. Clients add $24B and take out $9B. Markets add 5% on the starting amount. What is the ending total, and how fast did it grow? (Made-up numbers.)",
                     [("Net new money", "$24B &minus; $9B", "$15B"), ("Market gain", "$480B × 5%", "$24B"), ("Ending total", "$480B + $15B + $24B", "$519B"), ("<b>Growth</b>", "$39B ÷ $480B", "<b>≈ 8.1%</b>")],
                     "The trap is dividing by $519B. Growth is always over the starting number. Aim for under 75 seconds. More drills are in " + a("mental-math-finance-interviews", "mental math for finance interviews") + ".")),
            ("Juniors: the phone-advice seat, and why we can't call it open",
             p("UBS has a Wealth Advice Center in Weehawken, New Jersey. It helps over 200,000 clients by phone. Interns spend 10 weeks there at $33.65 an hour (about $1,346 a week), study for the SIE or Series 66 exam, and may get an offer for a full-time advisor program.",
               "For summer 2027 UBS posted it twice. One version closed January 1. The other, " + link(UB_FA, "Financial Advisor, New Jersey") + ", went up December 2. " + link(UB_L27, "One tracker still lists it") + ", but we could not confirm it on UBS's own board. Search the title on UBS's own careers site. If it loads, apply today. It wants a December 2027 to June 2028 graduate with a 3.2 GPA.",
               "Be honest with yourself about it. This is a people job with a license, not a side door into deals.")
             + script_block("Example: \"A client calls with $60,000 from selling a truck and wants to buy one stock. What do you say?\"", "\"I'd ask before I answer. What is the money for, and when do you need it? Do you have savings for an emergency? Do you owe anything at a high rate? If he needs it for a house next year, one stock could wreck that plan, and I would say so plainly. Then I'd bring in the licensed advisor, because as an intern I can't recommend anything.\"")),
            ("By age, from 17 to 21",
             tbl(["You are", "Your UBS move"], [
                 ["<b>19, sophomore</b>", "This is your week. Choose one role today, practice the tests Sunday, apply Monday"],
                 ["<b>20, junior</b>", "Check the New Jersey role first. If it is gone, use " + a("wealth-management-internship", "other wealth internships") + ". The cap is per school year, so next fall should be a fresh three"],
                 ["<b>21, senior</b>", link(UB_GTP, "The Graduate Talent Program") + " usually opens in September for the US and Canada, so the 2027 intake is mostly past. The three-application cap covers it too. Look for single openings, then " + a("finance-jobs-without-internship", "jobs that do not need an internship")],
                 ["<b>18, freshman</b>", "UBS runs a one-day US event called " + link(UB_TT, "Tomorrow's Talent") + ", but its page says it is for the second-to-last year of college. Your real date is January 1, 2028, if UBS repeats this year's timing"],
                 ["<b>17, high school senior</b>", "The US listings we found are for college students. Learn what an advisor, a broker and a bank each do"]])),
            ("Other large banks, open or coming", openings(firm="^(barclays|citi$|bank of america|goldman|jpmorgan|j\\.p\\. morgan|morgan stanley|wells fargo|hsbc|bnp)", text="2028", limit=8)),
            ("Sources", sources(
                (*UB_LIST, "the five US roles and their January 1 opening"), (*UB_BNY, "posting date"), (*UB_BCH, "pay, GPA, graduation window, AI skills"), (*UB_BER, "coverage and visa rule"), (*UB_TRK, "opening date, no closing date"), (*UB_GM, "markets pay, January 16 listing date"),
                (*UB_SUM, "three-application limit, four-week window, tests"), (*UB_FAQ, "168 hours, no retakes"), UB_GTP, (*UB_TT, "one day, second-to-last year"), (*UB_FA, "pay, exams, next step"), (*UB_L27, "which summer 2027 roles are listed or closed"))),
        ],
        faqs=[
            ("Is the UBS summer 2028 internship open?", "Yes, according to job trackers and copies of the postings. Five US roles opened January 1, 2027: Global Banking in New York, Chicago and San Francisco, plus Global Markets and Global Equity Research in New York. Check each one on UBS's own careers site."),
            ("How many UBS internships can you apply to?", "Three across all divisions and offices in the US and Canada in one school year. Two cities for the same job count as two. The full-time Graduate Talent Program has the same cap of three."),
            ("How much does UBS pay interns?", "The 2028 banking and equity research roles list $52.88 an hour. Global Markets lists $52.88 to $55.28. The 2027 advisor role in New Jersey listed $33.65."),
            ("What GPA do you need for UBS?", "3.2 or higher in the 2028 postings we read."),
            ("What is the UBS internship acceptance rate?", "UBS does not publish it."),
        ],
        related=["wealth-management-internship", "sales-and-trading-internship", "equity-research-internship", "barclays-internship", "hirevue-investment-banking", "mental-math-finance-interviews", "sophomore-finance-internships", "gpa-for-investment-banking"],
        cta=("UBS's first round includes a recorded video. Practice yours out loud and get feedback, free.", "Practice interview questions", "#interview"),
    ),
    # ==================================================================== Barclays
    dict(
        slug="barclays-internship", parent=IB,
        h1="Barclays internship: you get one application, so choose before you click",
        title="Barclays Internship 2028: The One Application Rule | M&A Prep",
        desc="Barclays internship guide: you get one application a year worldwide and only the first counts. All ten US summer 2028 tracks are open. Compare them here.",
        short="A Barclays internship application is a one-shot choice. You may apply to one internship or graduate program a year, worldwide, and only the first one counts. All ten US summer 2028 tracks were still open on January 1, 2027. They pay $110,000 a year, about $2,115 a week, and fill first come, first served.",
        lede=["At most banks you can spread your bets. A Barclays internship does not work that way. You get one application per year for its internship and graduate programs, anywhere in the world. Send three and Barclays reads the first one and ignores the rest.",
              "That makes the real question which one, and most guides skip it. While other banks shut their summer 2028 doors over the holidays, Barclays left all ten open. Seats fill as people apply, so choose this week and not in March."],
        sections=[
            ("Ten US tracks for summer 2028, side by side",
             tbl(["Track", "City", "You will spend the summer", "Choose it if"], [
                 [link(BA_COV, "Coverage and M&amp;A"), "New York", "Advising companies in one industry on deals", "You can name an industry and talk about it for five minutes"],
                 [link(BA_CM, "Capital Markets"), "New York", "Helping companies sell stock and bonds", "You like deals but also check the market every day"],
                 [link(BA_CHI, "Banking"), "Chicago", "Deal work in a smaller office", "You want to live there after college"],
                 [link(BA_SF, "Banking"), "San Francisco", "Same, on the West Coast", "Your story is in technology or healthcare"],
                 [link(BA_HOU, "Banking"), "Houston", "Same, in Texas", "Energy makes sense to you"],
                 [link(BA_ST, "Sales, Trading and Structuring"), "New York", "Rotating through three desks", "You think fast and lose calmly"],
                 [link(BA_ER, "Equity Research"), "New York", "Writing about stocks", "You like reading filings and writing clearly"],
                 [link(BA_CR, "Credit Research"), "New York", "Two coverage areas, judging who can pay back debt", "You ask \"what could go wrong?\" first"],
                 [link(BA_PF, "Public Finance"), "New York", "Raising money for cities, states and nonprofits", "You care where roads and hospitals come from"],
                 [link(BA_QA, "Markets Quantitative Analyst"), "New York", "Math and code for the trading side", "Your best classes are math and computer science. This one likes a 3.4 GPA"]])
             + p("We opened all ten on Barclays' own job site on January 1, 2027. Each one still took applications and none printed a closing date. The last column is our advice, not theirs.")),
            ("Three questions that settle it",
             ol("<b>Which one could you defend for two minutes with no notes?</b> The final round includes a talk with a senior person about your motivation. If the answer is a city, pick the city posting.",
                "<b>What does your resume already prove?</b> A stock pitch club points to research. A campus sales job points to trading and sales. One application means no room for a stretch that nothing supports.",
                "<b>Where else are you applying?</b> If five other banks already have your banking application, use this one for the thing you like better.")
             + script_block("Example: the motivation answer for Public Finance", "\"My town voted down a school bond twice, then passed a smaller one. I went to the meetings because my mom teaches there. Nobody could explain what the interest would cost per house. I worked it out from the bond documents and it was less than people were yelling about. I'd like to be the person who gets that number right before the vote.\"")),
            ("What the postings share",
             tbl(["Item", "What Barclays says"], [
                 ["Pay", "$110,000 minimum and maximum in nine of the ten postings. That is a yearly rate, about $21,150 for 10 weeks before tax. The Houston page lists none"],
                 ["Length", "10 weeks in the US postings. Barclays' global FAQ says 6 to 9, so trust your posting"],
                 ["GPA", "\"Ideally\" 3.2 or higher. 3.4 for the quantitative track"],
                 ["Who", "Students who finish their degree within a year of the internship"],
                 ["Tests", "Two short interactive assessments, then an assessment center in person or online with two or three stages"],
                 ["AI rule", "No AI helpers or transcription bots in the interview. Barclays will stop it and withdraw you"]])),
            ("Juniors: the seat that lasted six days",
             p("Summer 2027 at Barclays came and went early. The " + "operations internship in Whippany, New Jersey (now closed) listed $75,000 a year and ended September 28. Then something odd happened. An equity research internship for summer 2027 in New York appeared on December 23 and was gone by December 29. That is the shape of a late opening: no warning, six days, over Christmas.",
               "It tells you how to hunt now. " + link(BA_SIF, "A tracker") + " shows Barclays' last nine student postings stayed up for a middle value of five days. So check the " + link(BA_LIST, "US search page") + " every Monday and Thursday, with a finished resume in the folder.")
             + p("Two rules help you. First, if you already got a no for a 2027 internship, that was this year's one shot. Second, the one-shot rule covers student programs only, and Barclays says you can apply to its other jobs at any time. For this summer, also look at " + a("corporate-finance-internship", "corporate finance") + ", " + a("off-cycle-finance-internships", "off-cycle roles") + " and " + a("no-internship-junior-year-finance", "a plan for juniors with nothing yet") + ".")),
            ("From 17 to 21: when to use your one shot",
             card("19, sophomore", ["Every track in the table is for your class.", "Read two postings tonight, sleep on it, and apply by Friday, January 8. Rolling means the pile only gets taller."], tag="Use it now")
             + card("20, junior", ["Save it for September 2027, when full-time programs should come back. That is based on this year's timing, not a promise.", "Spend your energy on the six-day openings instead. Check whether each one is a student program before you apply."], tag="Save it")
             + card("21, senior", ["The 2027 graduate program in New York closed December 23. We found no other US analyst program open for your class.", "Regular analyst jobs on the same site do not use up your one shot. See " + a("full-time-investment-banking-recruiting", "full-time banking recruiting") + " for who still hires in January."], tag="Look sideways")
             + card("18 and 17", ["Barclays does not take first-years for summer internships. It points freshmen and sophomores to short insight events.", "Its " + link(BA_DISC, "Discovery Programme") + " is for students two years from graduation. No US date is up. One guide has the last US deadline we can find as November 7, 2025.", "At 17, just learn the difference between the ten tracks above. You will be ahead of most sophomores."], tag="Not yet")),
            ("International students, read this line twice",
             p("Barclays says it will not sponsor a work visa unless your degree qualifies for the 24-month STEM OPT extension. That sounds strict, but several banks say no to everyone. If your major is on the STEM list, this may be one of your better shots. You still handle your own OPT or CPT paperwork. See " + a("finance-internships-for-international-students", "finance internships for international students") + ".")),
            ("What our tracker has for Barclays", p("The table at the top is fuller. This one updates on its own when something new is posted.") + openings(firm="barclays")),
            ("Sources", sources(
                (*BA_FAQ, "one application, rolling review, first-years"), (*BA_PROC, "assessments and AI rule"), (*BA_LIST, "US student roles"), (*BA_COV, "pay, GPA, visa rule"), BA_CM, BA_CHI, BA_SF, BA_HOU, (*BA_ST, "three rotations"), BA_ER, (*BA_CR, "two coverage areas"), BA_PF, (*BA_QA, "3.4 GPA"),
                (*BA_SIF, "a third-party record: the December research seat and five-day middle value"), (*BA_FT, "the graduate program that closed"), (*BA_OPS, "2027 pay and September 28 close"), BA_DISC, (*BA_EXT, "last US Discovery deadline"))),
        ],
        faqs=[
            ("How many Barclays internships can I apply to?", "One per year, worldwide, counting both internships and graduate programs. If you send more, only the first is considered."),
            ("When is the Barclays internship deadline for summer 2028?", "The US postings print no deadline. All ten were open on January 1, 2027. Barclays fills seats first come, first served, so apply as soon as you have chosen a track."),
            ("How much do Barclays interns make?", "$110,000 a year in the 2028 New York, Chicago and San Francisco postings, which is about $2,115 a week."),
            ("What is the Barclays internship acceptance rate?", "Barclays does not publish one."),
            ("Can freshmen apply to Barclays?", "Not for summer internships. Barclays sends first and second-years to insight events that last one or two days."),
        ],
        related=[IB, "sales-and-trading-internship", "equity-research-internship", "deutsche-bank-internship", "ubs-internship", "finance-internships-for-international-students", "why-investment-banking-answer", "full-time-investment-banking-recruiting"],
        cta=("One application, one motivation interview. Practice your answer until it holds up. Free.", "Practice my answer", "#interview"),
    ),
    # ==================================================================== Deutsche Bank
    dict(
        slug="deutsche-bank-internship", parent=IB,
        h1="Deutsche Bank internship: banking is shut, but five summer 2027 jobs are not",
        title="Deutsche Bank Internship 2027: Open to February 1 | M&A Prep",
        desc="Deutsche Bank internship guide: summer 2027 audit, technology and HR roles in New York, Cary and Jacksonville are open until February 1, 2027. Pay by city.",
        short="A Deutsche Bank internship for summer 2027 is still possible. Technology, audit and human resources roles in New York, Cary and Jacksonville were open on January 1, 2027, and the bank lists February 1 as the last day. Pay runs from $63,750 to $100,000 a year. Summer 2028 banking and trading roles closed in December.",
        lede=["Juniors keep hearing that summer 2027 is over. For a Deutsche Bank internship, it is not. The bank publishes a table of application windows by country, and its US technology, audit and HR roles run until February 1, 2027. We opened each posting below on January 1 and it still loaded with an apply link.",
              "The catch is that these are not the jobs people brag about. Good. That is why they are still there in January."],
        sections=[
            ("Juniors: what is left for summer 2027, and what it pays",
             tbl(["Role", "Where", "Annual rate", "About per week"], [
                 [link(DB_TNY2, "Technology, Data and Innovation"), "New York", "$100,000", "$1,923"],
                 [link(DB_CARY, "Technology, Data and Innovation"), "Cary, North Carolina", "$85,000", "$1,635"],
                 [link(DB_ANY, "Group Audit"), "New York", "$75,000", "$1,442"],
                 [link(DB_HR, "Human Resources"), "New York", "$75,000", "$1,442"],
                 [link(DB_AUD, "Group Audit"), "Jacksonville, Florida", "$63,750", "$1,226"]])
             + p("You need to finish your degree between December 1, 2027 and July 31, 2028. That is most of the class of 2028. The audit posting takes any degree. The technology postings want computer science, engineering, math or something close. Internships run 10 weeks from June.",
                 "<b>Two rows on the bank's table that may already be gone.</b> It also shows wealth management and quant in New York as open to February 1. But the wealth page we found on its application site says registration is closed, even though " + link(DB_WM, "a college copy") + " at $100,000 a year runs to February 2. The quant job wanted a master's or PhD student. Check both, but do not build your week around them.")),
            ("Deadlines here end at 9 AM, not midnight",
             tbl(["Window", "What", "Status on January 1, 2027"], [
                 ["To February 1, 2027", "Summer 2027 technology, audit and HR", "<b>Open</b>"],
                 ["To February 1, 2027", "2027 Graduate Program for seniors: technology, audit, risk, wealth", "<b>Open</b> by the bank's table"],
                 ["November 30 to December 21, 9 AM Eastern", "Summer 2028 investment banking coverage and capital markets", "Closed"],
                 ["November 30 to December 28, 9 AM Eastern", "Summer 2028 Fixed Income and Currencies, New York", "Closed"]])
             + p("Both December deadlines fell at 9 in the morning. If February 1 works the same way, anyone who plans to apply that evening is already out. Finish by <b>Friday, January 29</b> at the latest. Better, send it by January 11, because single postings can close early.",
                 "The " + link(DB_WIN, "official table") + " is worth a bookmark. It sorts the US programs by city and date.")),
            ("What an audit intern does, in five minutes",
             p("Audit is the least glamorous word in banking, and two of the five open jobs are audit. You check whether the bank follows its own rules. Here is a made-up case you can use in the interview.")
             + problem("The missing signature", "Bank policy says any trade above $5M needs two approvals. You pull 40 such trades at random. Three have one approval. There were 1,200 of these trades last year. What do you report?",
                       [("Failure rate in the sample", "3 ÷ 40", "7.5%"), ("If the rest look the same", "1,200 × 7.5%", "about 90 trades"), ("Next check", "Who approved the 3?", "Same desk, or different ones?")],
                       "The number is not the finding. Three misses from one trader is a person problem. Three misses from three desks means the system lets trades through with one signature. Say you would test more trades before you tell anyone it is about 90, because 40 is a small sample.")),
            ("The postings ask how you use AI",
             p("Several of the 2027 postings list the same requirement: use AI tools to work better, and use judgment on what comes out. So have one true story ready.")
             + script_block("Example answer", "\"I'm treasurer for my dorm council and we get about 60 receipts a term. I used an AI tool to pull the store, date and total off each photo into a sheet. Then I checked every line over $50 by hand and ten of the small ones. It had read an 8 as a 3 twice. So now the total has to match the bank statement before I send it.\"")
             + p("Good answers name the check. If your story has no mistake in it, the interviewer will ask whether you looked.")),
            ("One row on the bank's table does not add up",
             p("The same official page shows a \"2027 Summer Internship Early Recruitment\" window for fixed income, coverage and capital markets in New York, Chicago and San Francisco. It runs from December 15, 2026 to <b>January 16, 2027</b>, for students graduating in 2028.",
               "We looked for a live posting to match it on January 1 and did not find one. If you want banking or trading for summer 2027, search the bank's site this weekend and email the campus team to ask. Use one line: \"Your US page lists an early recruitment window to January 16 for 2028 graduates. Is there a posting I can apply to?\"")),
            ("Seniors, and everyone from 17 to 21",
             ul("<b>21, senior.</b> The 2027 Graduate Program is a full-time job starting in July 2027. The bank's table lists New York (technology, audit, risk, wealth), Cary (technology) and Jacksonville (audit). The " + link(DB_CRO, "risk posting in New York") + " still had an apply button on January 1, lists $75,000 and takes any degree. You need to finish school by July 31, 2027 and have no more than 12 months of relevant full-time work. Compare it with " + a("finance-rotational-programs", "other rotational programs") + ".",
                "<b>20, junior.</b> The first table is your list. Pick two that fit your classes and send both by January 11. Then read " + a("risk-management-internship", "risk management internships") + ".",
                "<b>19, sophomore.</b> Summer 2028 banking here is over. " + a("ubs-internship", "UBS") + " and " + a("barclays-internship", "Barclays") + " are still taking your class. Next fall, watch for the summer 2028 versions of the jobs on this page. This year some copies were up by August.",
                "<b>18, freshman.</b> The bank runs a New York event for sophomores called Develop with Deutsche Bank. Last time it took applications October 5 to November 4. Put a reminder in your phone for October 1, 2027.",
                "<b>17, high school senior.</b> Spring into Banking, which you may see online, is not in the US. Take statistics if your school has it. Audit, risk and quant all start there.")),
            ("More risk, audit and operations jobs for 2027", p("Deutsche Bank's own dates are above. These are similar seats at other firms.") + openings(text="^(?!Emerson)(?!Deutsche).*(audit|risk|operations|rotational|corporate bank)", limit=10)),
            ("Sources", sources(
                (*DB_WIN, "all US windows, the odd row, sophomore event, graduate rules"), (*DB_TNY2, "pay and graduation window"), DB_CARY, (*DB_ANY, "New York audit pay"), (*DB_HR, "pay"), (*DB_AUD, "any degree, pay"), (*DB_CRO, "full-time risk pay"),
                (*DB_WM, "pay and listing date"), (*DB_WMC, "shows registration closed"), (*DB_QT, "master's or PhD, $110,000"), (*DB_SIF, "a third-party record of when the 2028 roles closed"), DB_FIC, (*DB_NY, "December 21 deadline at 9 AM"), DB_CHI)),
        ],
        faqs=[
            ("Is the Deutsche Bank internship for summer 2027 still open?", "Yes, for technology in New York and Cary, group audit in New York and Jacksonville, and human resources in New York. The bank's table lists February 1, 2027 as the end."),
            ("Can I still apply for Deutsche Bank summer 2028?", "Not for US investment banking or markets. Coverage and capital markets closed around December 21 and Fixed Income and Currencies on December 28, 2026, at 9 AM Eastern."),
            ("How much does Deutsche Bank pay interns?", "The open summer 2027 roles range from $63,750 a year for audit in Jacksonville to $100,000 for technology in New York. Divide by 52 for a week: about $1,226 to $1,923."),
            ("Does Deutsche Bank sponsor visas for interns?", "The US postings we read say no. They ask for people who can work in the US now and will not need sponsorship later."),
            ("What is the Deutsche Bank internship acceptance rate?", "The bank does not publish one."),
        ],
        related=["risk-management-internship", "junior-year-finance-internships", "finance-rotational-programs", "barclays-internship", "sales-and-trading-internship", "finance-internships-nyc", "corporate-finance-internship", "no-internship-junior-year-finance"],
        cta=("Two dates, January 16 and February 1. Put both in one tracker, free.", "Track my applications", "#recruit"),
    ),
    # ==================================================================== Baird
    dict(
        slug="baird-internship", parent=IB,
        h1="Baird internship: 11 branch offices still hiring, and freshmen can apply",
        title="Baird Internship 2027: Branch Jobs, Pay, Cities | M&A Prep",
        desc="Baird internship guide: 11 branch offices listed summer 2027 roles at $20 an hour on January 1, 2027, open to freshmen. Cities, a sample email and dates.",
        short="A Baird internship is usually in a branch office or Milwaukee, not on Wall Street. On January 1, 2027, 11 branches still listed summer 2027 wealth roles at $20 an hour for students graduating December 2027 or later, so freshmen can apply. Baird hosts over 300 interns a year and about 45% become full-time staff.",
        lede=["Here is the odd thing about a Baird internship. The firm that recruits sophomores for a $110,000 banking seat also hires freshmen at $20 an hour in Paducah, Kentucky. Both say Baird on the resume.",
              "The branch job is the one people overlook, and it is the one you can still get for this summer. But it is shrinking. We counted 15 offices on December 21 and 11 on January 1. Pittsburgh, Bowling Green, Salt Lake City and Columbus, Indiana filled or came down in under two weeks."],
        sections=[
            ("The 11 branches still listed",
             tbl(["Region", "Office"], [
                 ["Kentucky", br("Owensboro") + ", " + br("Paducah")],
                 ["Ohio", br("Cleveland") + ", " + br("Dayton")],
                 ["Indiana and Pennsylvania", br("Evansville") + " IN, " + br("Butler") + " PA"],
                 ["Upper Midwest", br("Janesville") + " WI, " + br("Rockford") + " IL, " + br("Sioux City") + " IA"],
                 ["West and Texas", br("Durango") + " CO, " + br("Abilene") + " TX"]])
             + p("The job starts in June 2027, runs 37.5 to 40 hours a week and is in person. At 40 hours that is $800 a week. Baird does not sponsor visas for it. You prepare folders, sit in on client meetings and learn how a financial advisor earns a living.",
                 "Notice the towns. A student from Paducah who applies in Paducah likely faces far fewer people than anyone applying in New York. If you live near one of these for the summer, you have an edge that no GPA buys.")),
            ("An email to send after you apply",
             mail("Summer 2027 intern role in Owensboro", "Hi Ms. Carter,\nI'm a sophomore at Western Kentucky studying finance, and I'll be home in Owensboro from May to August. I applied yesterday for the summer private wealth role in your office.\nLast summer I worked the front desk at my dentist's office. I scheduled about 40 people a day and learned how to calm down someone who is upset about a bill.\nIf it helps, I can stop by this week before classes start again. My resume is attached.\nThank you,\nSam Reed, 270-555-0148")
             + p("Example only, and the names are made up. Copy the shape: where you will live, that you already applied, one real job, one easy offer. If you are under 18, tell a parent before you meet anyone from the internet, and only meet at the office.")),
            ("Four other jobs with the Baird name on them",
             tbl(["Type", "Where", "Pay", "Who", "When"], [
                 ["<b>Year-round intern</b>", "Milwaukee", "Not on the postings we read", "Local students, most graduating May 2028 or later", "Now, for May or June starts"],
                 ["<b>Investment banking, summer 2028</b>", link(BD_DEBT, "Debt Advisory, New York and Chicago"), "$110,000 a year, pro-rated", "Graduating winter 2028 or spring 2029", "Now. Up since December 10"],
                 ["<b>Equity research</b>", "Milwaukee", "Not confirmed", "Any major", "Baird says it opens in January and is usually filled by September"],
                 ["<b>Trading shadow week</b>", "New York or Milwaukee", "Unpaid", "College students in business", "Now"]])
             + p("Two rules on the banking posting catch people. Your application does not count until you finish a separate assessment called Suited. And Baird asks you to focus on one or two locations. Debt Advisory is the only 2028 banking team we could still open. The Houston energy page is gone.")),
            ("Milwaukee: internships that do not end in August",
             p("Baird also hires students who work full time in summer and 15 to 20 hours a week during school. If you study in or near Milwaukee, this beats any single summer.")
             + ul(link(BD_WP, "Wealth Planning") + ". Three days in the office, starts June 2027, and you take the SIE exam. May 2028 graduates or later.",
                  link(BD_IS, "Investment Solutions") + ". Starts June 2027, for a local student graduating May 2028 or later.",
                  link(BD_OPS, "Operations Risk and Regulatory") + ". Starts May 2027, graduating May 2028 to May 2029. You check that bank and custodian records match.",
                  link(BD_REC, "Wealth Management Recruiting") + ". Starts May 2027. More people than spreadsheets.")
             + p(link(BD_BOARD, "Baird's board") + " shows more in finance data, technology, marketing and public relations. Over half of Baird's interns work in Milwaukee.")),
            ("Seniors: a three-year program with a January 29 deadline",
             tbl(["Financial Planning Foundations, Milwaukee", "What the posting says"], [
                 ["First six months", "Client Resource Team: paperwork, calls and account service, plus the Series 7 and Series 66 licenses"],
                 ["Next two and a half years", "Building financial plans and earning the CFP certification"],
                 ["Where it leads", "Baird's full-time Financial Advisor Training Program"],
                 ["Before you start", "A bachelor's degree and a passed SIE exam"],
                 ["Apply by", "<b>January 29, 2027</b>, a Friday"]])
             + p("The " + link(BD_FPF, "posting") + " gives no pay number and says Baird will not sponsor a visa. If the idea of finding your own clients at 22 scares you, this is the patient version: you learn the work first. If you apply, say in your letter when you will sit for the SIE.")),
            ("What to do at each age",
             ul("<b>20, junior:</b> apply to every branch you could live near, this weekend. Then check the board for equity research each Monday in January.",
                "<b>21, senior:</b> the Foundations program above. Branch internships want a graduation date of December 2027 or later, so they are not for you.",
                "<b>19, sophomore:</b> banking for 2028 and a branch job for 2027 are different summers. You can go for both.",
                "<b>18, freshman:</b> the $20 branch role is one of the few real finance jobs open to you. Say in the first line that you graduate in 2030 and will be back every summer. See " + a("finance-internships-for-freshmen", "more for freshmen") + ".",
                "<b>17, high school senior:</b> ask a nearby branch for a 20 minute visit in June, with a parent in the loop. Next year you can apply for real.")),
            ("Shadow weeks: free labor or a cheap look?",
             p("The " + link(BD_SHAD, "New York week") + " runs May 17 to 21, 2027. The " + link(BD_SHM, "Milwaukee week") + " runs August 9 to 13. Both pay nothing. You watch traders and salespeople for five days. Flights and a hotel could cost more than a week's pay at your summer job, so only go if you live close or have a free couch. If you do go, it gives you an honest line for " + a("why-sales-and-trading-answer", "\"why sales and trading?\"") + ".")),
            ("More wealth and regional bank openings", p("Baird has more branches than any tracker catches, so use the list at the top for Baird.") + openings(firm="^(baird|edward jones|stifel|william blair|goldman|schwab|lincoln|northwestern)", text="(wealth|planning|advis|william blair|lincoln|stifel)(?!.*Energy)", limit=8)),
            ("Sources", sources(
                (*BD_PROG, "300 interns, 75 locations, 45%, banking and research timing"), (*BD_BOARD, "which branches still list roles"), (("Baird: Cleveland branch posting"), BD_BRANCH["Cleveland"], "pay, hours, graduation rule"), (*BD_DEBT, "banking terms and pay"), (*BD_FPF, "phases, exams, January 29 deadline"),
                BD_WP, BD_IS, BD_OPS, BD_REC, BD_SHAD, BD_SHM, (*BD_JOBS, "hiring steps and scam notice"), (*BD_SIF, "a third-party record of posting dates"))),
        ],
        faqs=[
            ("How much do Baird interns get paid?", "$20 an hour in the summer 2027 branch postings we read. Investment banking interns for summer 2028 are listed at $110,000 a year, pro-rated for 10 weeks."),
            ("Can freshmen intern at Baird?", "Yes, in branch wealth management. The rule is a graduation date of December 2027 or later, which includes the classes of 2028, 2029 and 2030."),
            ("What is the Baird internship acceptance rate?", "Baird does not publish it. It does say about 45% of interns move into full-time jobs, which is a different number."),
            ("When does Baird investment banking recruiting open?", "Baird says December, for current sophomores. Equity research opens in January."),
            ("Does Baird ever ask applicants for money?", "No. Baird warns about fake recruiters and says it never asks for payment. If someone does, it is a scam."),
        ],
        related=["wealth-management-internship", "raymond-james-internship", "william-blair-internship", "finance-internships-for-freshmen", "finance-internships-chicago", "asset-management-internship", "sophomore-finance-internships", "how-to-get-a-return-offer"],
        cta=("Applying to six branches is six small jobs. Keep them in one list, free.", "Track my applications", "#recruit"),
    ),
    # ==================================================================== Raymond James
    dict(
        slug="raymond-james-internship", parent=IB,
        h1="Raymond James internship: postings last about a week, so get ready first",
        title="Raymond James Internship 2027 and 2028: Dates | M&A Prep",
        desc="Raymond James internship guide: the 2028 banking role was up seven days over Christmas. See how long postings last, what is open now, and how to catch one.",
        short="A Raymond James internship can open and close in the same week. Summer 2028 investment banking went up December 21, 2026 and was gone by December 28. On January 1, 2027, one student role was on the early careers board: internal audit in Pittsburgh for summer 2027. There is no single application date, so you need alerts.",
        lede=["Raymond James posted its summer 2028 banking internship four days before Christmas and took it down three days after. If you were asleep on a couch, you missed it. That is the normal speed of a Raymond James internship, not bad luck.",
              "The firm says it posts roles as they are approved, at different points of the year, and reads applications as they come. So the skill here is speed, not perfection. A finished resume sitting in a folder beats a better one you start after the job appears."],
        sections=[
            ("How long recent postings lasted",
             tbl(["Role", "Posted", "Gone", "Days up"], [
                 ["TriState Capital Markets, Pittsburgh, summer 2027", "December 14", "December 17", "3"],
                 ["Branch associate, Fort Lauderdale", "December 15", "December 18", "3"],
                 ["Branch associate, Beverly Hills", "December 11", "December 15", "4"],
                 ["Branch associate, Birmingham, Alabama", "December 14", "December 18", "4"],
                 ["<b>Investment banking, summer 2028</b>", "December 21", "December 28", "<b>7</b>"],
                 ["TriState credit, operations and anti-money-laundering, Pittsburgh", "December 2", "December 9", "7"],
                 ["Industrials banking analyst, New York, full time 2027", "November 20", "December 9", "19"],
                 [link(RJ_AUD, "TriState internal audit, Pittsburgh, summer 2027"), "December 2, then again December 18", "Down December 9, now back", "<b>Open January 1</b>"]])
             + p("Dates for closed roles come from " + link(RJ_SIF, "a job tracker") + " and not the firm. It puts the middle value for the last 11 student postings at seven days. Look at the last row, though. The audit job came down and returned nine days later. A closed Raymond James posting is not always dead, so check again.")),
            ("The one you can apply to today",
             p("TriState Capital is a Pittsburgh bank that Raymond James owns. Its " + link(RJ_AUD, "internal audit summer associate role") + " takes juniors and seniors in finance, business or IT with a 3.0 GPA. The posting shows no pay and no end date.",
               "If you are a junior with no plan for summer, apply today. Audit means checking whether the bank follows its own rules. Our " + a("deutsche-bank-internship", "Deutsche Bank page") + " has a five-minute audit case you can practice on, and " + a("risk-management-internship", "risk management internships") + " use the same skills.")),
            ("Set up this weekend so you catch the next one",
             ol("Make two resumes: one for clients and branches, one for banking and audit. One page each. Our " + a("finance-internship-resume", "resume guide") + " has the layout.",
                "Turn on job alerts on the " + link(RJ_BOARD, "early careers board") + ". Then check it yourself Monday, Wednesday and Friday. With three-day postings, once a week is not enough.",
                "Pick your three. Raymond James asks you to keep it to your top three choices.",
                "Test your camera. If you pass the resume read, you usually get <b>three days</b> to record a video interview.",
                "Know that you will be fingerprinted and background checked if hired. It is normal in brokerage. Answer the forms honestly.")),
            ("What the 2028 banking posting said (now closed)",
             tbl(["Item", "Detail"], [
                 ["Cities", "New York, Houston, Nashville, Chicago, Atlanta, St. Petersburg, Boston, Charlotte and McLean"],
                 ["Graduation", "December 2027 to June 2029"],
                 ["Pay range", "$62,353.20 to $105,000 a year. That is about $1,199 to $2,019 a week, and it likely differs by city"],
                 ["Visa", "No sponsorship, now or later"]])
             + p("Look at that graduation window. Most banks wanted only the class of 2029 for summer 2028. This one, on paper, also let in the class of 2028, meaning juniors who would finish school before the internship starts. If the role comes back and that is you, ask the recruiter one short question first: \"Is this open to May 2028 graduates who want to intern after graduation?\"")),
            ("The branch job: 18 and in college is most of the test",
             p("Branch associates help a financial advisor's office with paperwork, client meetings and small projects. A December posting in Birmingham, Michigan (now closed) asked for full-time enrollment in business, finance or something related, and age 18 or older on the day you apply. No year in school, no license, no travel. It was part time and in person.",
               "That makes it one of the few finance jobs a freshman can win. None was up on January 1, but offices post these one at a time, all year.")),
            ("Three days, one camera: a question to practice",
             p("The firm says interviews can mix behavior and technical questions. Assume you get a client question for wealth roles.")
             + script_block("Example: \"Tell us about a time you explained something complicated.\"", "\"I tutor algebra at the library. A dad came in upset because his daughter was failing and he couldn't help her. I stopped talking about x and used his phone bill: a fixed charge plus so much per gigabyte. He got it in two minutes, and then he explained it to her. I learned to ask people what they already pay for before I explain anything.\"")
             + p("Under a minute, one real person, one lesson. More prompts are in " + a("behavioral-interview-questions-finance", "behavioral questions for finance") + ".")),
            ("Your calendar, by age",
             tbl(["Age and class", "Now", "Next"], [
                 ["<b>20, class of 2028</b>", "TriState audit today. Branch roles as they show up", "Equity research interns are hired for the summer after junior year, so that door is for the class behind you. Ask about full-time roles in the fall"],
                 ["<b>21, class of 2027</b>", "Interns who convert to full time are rising seniors, so go straight for associate jobs. Skip the Financial Modeling Analyst listings in St. Petersburg. One " + link(RJ_FM, "asks for three to six years") + " of work", link(RJ_ER, "Equity Research Associate Program") + ": two years minimum, no cut-off date, 3.5 GPA preferred"],
                 ["<b>19, class of 2029</b>", "2028 banking is closed here. Alerts on, then apply to " + a("ubs-internship", "UBS") + " or " + a("barclays-internship", "Barclays"), "Research: resumes and interviews in July and August, offers by September, for the summer after junior year"],
                 ["<b>18, class of 2030</b>", "Alert for branch roles near home or school", "The firm says it is adding roles for first and second-years"],
                 ["<b>17, class of 2031</b>", "Too young for the branch postings until your birthday", "Note the date you turn 18. Apply the summer after"]])
             + p("Sophomores who like wealth management: a 17-city program for summer 2027 was posted October 6, wanted juniors, and asked for your top two cities in order. It left the careers feed after October 16. If it repeats, the first week of October 2027 is yours.")),
            ("Similar firms, open or coming", p("Raymond James moves faster than any tracker, so this list covers firms like it. Use the firm's own board for today's roles.") + openings(firm="^(stifel|edward jones|schwab|houlihan|lincoln|oppenheimer|harris williams|truist|keybank)", text="^(?!.*Commercial Real)", limit=10)),
            ("Sources", sources(
                (*RJ_AUD, "the open role, GPA and who can apply"), (*RJ_BOARD, "what was live January 1"), (*RJ_SIF, "a third-party record of posting dates and the seven-day middle value"), (*RJ_IB, "graduation window, pay range, visa"), (*RJ_WU, "city list"), (*RJ_BR, "age rule"),
                (*RJ_FAQ, "rolling review, top three, fingerprints, conversion"), (*RJ_SEL, "three-day video window"), (*RJ_PROG, "first and second-year roles"), (*RJ_ER, "research timing"), (*RJ_WM, "17 cities and who qualified"), (*RJ_WML, "when it came down"), (*RJ_FM, "experience asked for"))),
        ],
        faqs=[
            ("When does the Raymond James internship open?", "There is no one date. The firm posts roles as they are approved. This cycle, wealth management opened in early October 2026 and summer 2028 investment banking ran from December 21 to December 28, 2026."),
            ("Is Raymond James still hiring summer 2027 interns?", "On January 1, 2027, the early careers board held one student role: TriState Capital internal audit in Pittsburgh. New ones appear without notice."),
            ("How much do Raymond James interns make?", "The 2028 investment banking posting, now closed, gave a range of $62,353.20 to $105,000 a year. Most other postings we read did not show a clear intern rate."),
            ("Can a freshman get a Raymond James internship?", "Yes. The branch posting we read asked for full-time college enrollment and age 18 or older, and named no class year."),
            ("What is the Raymond James acceptance rate?", "The firm does not publish one."),
        ],
        related=["wealth-management-internship", "baird-internship", "piper-sandler-internship", "finance-internships-atlanta", "finance-internships-for-freshmen", "equity-research-internship", "hirevue-investment-banking", "finance-internship-resume"],
        cta=("Postings here last days, not weeks. Get an email when a tracked one opens, free.", "Track my applications", "#recruit"),
    ),
    # ==================================================================== Piper Sandler
    dict(
        slug="piper-sandler-internship", parent=IB,
        h1="Piper Sandler internship: the city you pick decides the industry you work in",
        title="Piper Sandler Internship: Groups by Office, Dates | M&A Prep",
        desc="Piper Sandler internship guide: summer 2028 banking closed December 31, 2026. See which groups hire in each of nine offices, pay, and when to apply next.",
        short="Piper Sandler internship applications for summer 2028 investment banking closed December 31, 2026, one month after they opened. All 12 postings listed $110,000 a year, about $2,115 a week. Each office hires for different groups, so choosing a city also chooses your industry. Seniors still have one full-time analyst job open.",
        lede=["Most banks let you apply first and find your group later. A Piper Sandler internship works the other way round. Each office posting named the groups that take interns there, and the lists barely overlap. Pick Atlanta and you have picked banks and insurers. Pick Boston and you have picked technology.",
              "The summer 2028 round opened December 1 and shut on New Year's Eve, so nobody can apply today. What you can do is steal the map below, pick your office early, and be first in line next December."],
        sections=[
            ("Which group hires in which office",
             tbl(["Office", "Groups that took summer 2028 analysts (now closed)"], [
                 ["Minneapolis (headquarters)", "Consumer, equity private placements, healthcare, services and industrials"],
                 ["New York", "Capital advisory, chemicals, equity capital markets, financial services, financial sponsors, healthcare, restructuring"],
                 ["Chicago", "Debt capital markets, healthcare, services and industrials"],
                 ["Charlotte", "Consumer, healthcare, services and industrials, technology"],
                 ["San Francisco", "Consumer, financial services, healthcare, technology"],
                 ["Atlanta", "Financial services"],
                 ["Birmingham, Michigan", "Services and industrials"],
                 ["Boston", "Technology"],
                 ["Tysons Corner, Virginia", "Technology"]])
             + p("The other three postings were New York teams that work with private funds: Capital Solutions, Private Funds Group and Secondary Capital Advisory. They asked for a 3.5 GPA. The nine office postings named no minimum.",
                 "Healthcare shows up in five offices, more than anything else. If you can talk about a drug, a device or a hospital, you have five doors here.")),
            ("The terms were the same everywhere",
             ul("<b>Pay:</b> $110,000 a year, which comes to about $21,150 for 10 weeks before tax.",
                "<b>Training:</b> one week near the Minneapolis headquarters, then your office.",
                "<b>Graduation:</b> December 2028 or May or June 2029, with a business-related degree.",
                "<b>Visa:</b> not open to F-1 students who need sponsorship.",
                "<b>After:</b> the firm calls the summer a direct pipeline to its full-time analyst jobs for the next year.",
                "<b>Limit on applications:</b> we found none published. Two offices with one honest theme look better than nine.")),
            ("Match yourself to an office: a two-minute exercise",
             ol("Write down three companies you could talk about without notes.",
                "Name the industry of each one. If two match, that is your group.",
                "Find the offices above that hire for it. Cross out any city you would not live in for two years after college.",
                "Write one sentence that is only true for that office and group.")
             + script_block("Example: the sentence for Birmingham, Michigan", "\"I want services and industrials in Birmingham because I spent two summers at a stamping plant that sold to two carmakers. I saw what happens to 90 people when one customer cuts orders. I'd like to work on the sale of companies like that one, close to where they are.\"")
             + p("Swap the plant for whatever you know. " + a("investment-banking-groups-explained", "Our guide to banking groups") + " explains each one.")),
            ("Two calendars, and the banking one moved",
             p("The firm's " + link(PS_TIME, "timeline page") + " for summer 2027 gave these dates, and says they can change:")
             + tbl(["Program", "Opens", "Deadline", "What it paid for summer 2027 (now closed)"], [
                 ["Equity sales and trading", "September", "October", "$21 to $30 an hour, GPA 3.5, sophomores and up"],
                 ["Fixed income", "September", "October", "Not confirmed"],
                 ["Public finance", "September", "October", "$21 an hour in Minneapolis"],
                 ["Corporate support", "September", "October", "Not confirmed"],
                 ["Investment banking", "January, but <b>December 1</b> this cycle", "February, but <b>December 31</b> this cycle", "Not confirmed. Summer 2028 listed $110,000"]])
             + p("Read the last row again. Banking opened a month earlier than the page would make you guess. A student who planned to apply in January has nothing to click. So start checking on November 15, 2027, not in January. Put markets and public finance in your calendar for September 1.")),
            ("Seniors: one job is open, and others show up late",
             p("The " + link(PS_MB, "Merchant Banking Analyst") + " job in Minneapolis was live on January 1. It is for spring and summer 2027 graduates and lists $80,000, a GPA generally above 3.5, and a June start with three weeks of training. The team invests in growing companies, so it is closer to " + a("private-equity-internship", "private equity") + " than to banking.",
               "Do not stop there. " + link(PS_SIF, "A tracker") + " shows other full-time 2027 analyst jobs popping up all fall, one office at a time:")
             + tbl(["Full-time 2027 role (now closed)", "Up from", "To"], [
                 ["Healthcare biotechnology banking, San Francisco", "October 21", "November 25"],
                 ["Debt capital markets, New York", "December 8", "December 15"],
                 ["Public finance, Des Moines, Leawood KS and Columbus OH", "October", "December"]])
             + p("The middle value across the firm's student postings was 35 days, but the New York one lasted a week. Check " + link(PS_BOARD, "the job board") + " every Monday. More on the hunt is in " + a("full-time-investment-banking-recruiting", "full-time banking recruiting") + ".")),
            ("The listing that says intern and is not one",
             p("Search \"intern\" on the job board and you will see an " + link(PS_BIO, "Equity Research Intern for healthcare biotechnology") + " in Chicago. Read it slowly. It says outright that it is not a summer internship. It wants a PhD, a master's or two years of healthcare work, runs about three months at $21 to $30 an hour, and is meant to lead to a salaried job. Undergraduates should skip it. The \"Summer Associate\" banking listings are for MBA students, so skip those too.")),
            ("Your move at 17, 18, 19, 20 and 21",
             tbl(["You are", "What to do"], [
                 ["<b>20, junior</b>", "We saw no undergraduate summer 2027 seat on the board on January 1. Try " + a("houlihan-lokey-internship", "Houlihan Lokey") + ", " + a("restructuring-internship", "restructuring shops") + " and the " + a("no-internship-junior-year-finance", "backup plan") + ". Then come back in the fall for full-time jobs"],
                 ["<b>21, senior</b>", "Merchant banking this week if your GPA is near 3.5. The Monday check if it is not"],
                 ["<b>19, sophomore</b>", "This door is shut for summer 2028. Use the office exercise above on banks still open, like " + a("ubs-internship", "UBS") + " and " + a("barclays-internship", "Barclays") + ". Markets and public finance may open for you in September 2027"],
                 ["<b>18, freshman</b>", "You have 11 months, which is plenty. The firm has run a two-day Career Exploration Program for sophomores of any major. " + link(PS_CEP, "The last one we can confirm") + " was in January 2026, with an October 27 deadline. Look for it in October 2027, then apply for banking in December"],
                 ["<b>17, high school senior</b>", "Nothing to apply to. Pick one local company and find out who owns it, who it sells to and what could hurt it."]])),
            ("Banks like this one that are open now", openings(firm="^(houlihan|guggenheim|jefferies|lincoln|moelis|lazard|pjt|william blair)", text="^(?!Jefferies 2028 Summer Analyst$)(?!.*(CVAS|Asset Management)).*(2027|2028)", limit=10)),
            ("Sources", sources(
                (*PS_MIN, "groups, dates, training, visa"), (*PS_NY, "groups and pay"), PS_CHI, PS_CLT, PS_SF, PS_ATL, PS_BHM, PS_BOS, PS_TYS, (*PS_CAP, "3.5 GPA"), (*PS_BOARD, "what was live January 1"),
                (*PS_TIME, "the two calendars"), (*PS_SIF, "a third-party record of posting dates"), (*PS_EST, "pay and GPA"), (*PS_PF, "pay"), (*PS_CEP, "sophomore program dates"), PS_BIO, (*PS_MB, "full-time role for seniors"))),
        ],
        faqs=[
            ("Can I still apply to Piper Sandler for summer 2028?", "No. The investment banking postings opened December 1 and ended December 31, 2026. We saw no undergraduate summer role on the board on January 1, 2027."),
            ("When will the next Piper Sandler internship open?", "The firm has not said. Markets, public finance and corporate roles opened in September last cycle, and banking opened December 1. Start checking in September 2027."),
            ("How much does Piper Sandler pay interns?", "Investment banking summer analysts for 2028 were listed at $110,000 a year, about $2,115 a week. Markets and public finance roles for summer 2027 were listed between $21 and $30 an hour."),
            ("Does Piper Sandler have a GPA cutoff?", "The nine office postings listed none. The three New York private capital postings asked for at least 3.5."),
            ("What is the Piper Sandler acceptance rate?", "The firm does not publish one."),
        ],
        related=[IB, "investment-banking-groups-explained", "baird-internship", "raymond-james-internship", "houlihan-lokey-internship", "guggenheim-internship", "restructuring-internship", "finance-internships-charlotte"],
        cta=("Pick your office now and put December 1 in your tracker. Free.", "Track my applications", "#recruit"),
    ),
]

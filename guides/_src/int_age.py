#!/usr/bin/env python3
"""Internship guides by age and situation, 17 to 22 (Dec 22, 2026).

Six pages: juniors (summer 2027, still open), sophomores, high school, no internship junior year,
remote, and off-cycle. Every number, date and pay rate links to the page it came from. Rows marked
"copy" were read on a job board or a university career site, not on the employer's own page.
Written as of December 22, 2026. Built by career_build.py. Not run on its own.
"""
from careerkit import a, card, mail, ol, openings, p, problem, qa, sources, tbl, ul

PILLAR = "finance-internships"

# ---------------------------------------------------------------- sources: key -> (name, url)
S = {
    # surveys, government
    "nace": ("NACE, internship data", "https://www.naceweb.org/internships"),
    "nacerate": ("NACE 2026 Internship and Co-op Report", "https://www.naceweb.org/research/reports/2026/2026-nace-internship-and-co-op-report-and-dashboard"),
    "nacepaid": ("NACE 2026 Student Survey", "https://cdn.uconnectlabs.com/wp-content/uploads/sites/630/2026/09/nace-2026-student-survey-highlights.pdf"),
    "hs": ("Handshake Internships Index 2025", "https://joinhandshake.com/themes/handshake/dist/assets/downloads/network-trends/Handshake-Internships-Index-2025.pdf"),
    "ashby": ("Ashby, referrals report", "https://www.ashbyhq.com/talent-trends-report/reports/referrals"),
    "dol": ("US Department of Labor, Fact Sheet 71", "https://www.dol.gov/agencies/whd/fact-sheets/71-flsa-internships"),
    "ftc": ("Federal Trade Commission, job scams", "https://consumer.ftc.gov/articles/job-scams"),
    "irsw4": ("IRS, Form W-4 and student withholding", "https://www.irs.gov/faqs/irs-procedures/form-w-4-excess-fica-students-withholding"),
    "irssum": ("IRS, summer jobs and tax planning", "https://www.irs.gov/newsroom/school-is-out-for-the-summer-but-tax-planning-is-year-round"),
    # trackers
    "sifter": ("Sifter, summer 2027 roles", "https://sifter.finance/jobs/summer/2027"),
    "sift29": ("Sifter, class of 2029 roles", "https://sifter.finance/jobs/class/2029"),
    "inrchi": ("The Inroad, Chicago", "https://www.the-inroad.com/summer-internships/finance/chicago"),
    "inroff": ("The Inroad, US off-cycle roles", "https://www.the-inroad.com/off-cycle-internships/finance/us"),
    # summer 2027, dated
    "gsfc": ("Golden State Farm Credit", "https://gsfarmcredit.hire.trakstar.com/jobs/fk0znuq?fjb_hash=ezLpq610"),
    "ssalpha": ("State Street Alpha", "https://statestreet.wd1.myworkdayjobs.com/en-US/Global/job/State-Street-Alpha---Summer-Internship-2027_R-802438"),
    "marsh": ("Marsh", "https://mmc.wd1.myworkdayjobs.com/en-US/MMC/job/Marsh-People-and-Investments--Investment-Analyst-Internship--Boston--College-Program-2027_R_368735"),
    "regiment": ("Regiment Securities", "https://www.regimentsecurities.com/careers/summer-internship-2027"),
    "tapestry": ("Tapestry", "https://tapestry.wd108.myworkdayjobs.com/en-US/Tapestry_Careers/job/Summer-Finance-Internship_JR20962"),
    "marykay": ("Mary Kay", "https://gfj.marykay.com/hiring/2027-summer-internships-finance-dallas-tx-6aa20c0ded63c30a4168409d"),
    "minnfed": ("Minneapolis Fed", "https://rb.wd5.myworkdayjobs.com/en-US/FRS/job/Undergraduate-Intern---Business-Analysis-Focus_R-0000033976"),
    "capri": ("Capri Holdings", "https://capri.wd1.myworkdayjobs.com/en-US/Michael_Kors/job/XMLNAME-2027-Capri-Holdings-Summer-Corporate-Internship-Program---Finance_R_787646"),
    "emerson": ("Emerson Collective", "https://jobs.lever.co/emersoncollective/4066ec1d-c06d-43d6-8bab-3a314a92c64b"),
    "empower": ("Empower (Built In copy)", "https://builtin.com/job/summer-2027-intern-wealth-solutions-boston-ma/13700738"),
    "centric": ("Centric Brands", "https://careers-centricbrands.icims.com/jobs/24841/finance-intern-%28fp%26a%29---summer-2027-internship-program/job"),
    "biomed": ("BioMed Realty", "https://job-boards.greenhouse.io/biomedrealty/jobs/4734146006"),
    "keyden": ("KeyBank, Denver", "https://keybank.wd5.myworkdayjobs.com/External_Career_Site/job/Denver-CO/XMLNAME-2027-Summer-Commercial-Bank-Internship---Denver--Credit-_R-41397"),
    "boh": ("Bank of Hawaii", "https://fa-enlf-saasfaprod1.fa.ocs.oraclecloud.com/hcmUI/CandidateExperience/en/sites/careersite/job/3003558"),
    "yosemite": ("Yosemite Farm Credit (job-board copy)", "https://nextraise.ai/jobs/capital-markets-lending-intern-at-yosemite-farm-credit-173e616dc849"),
    "opens": ("OpenSesame", "https://job-boards.greenhouse.io/opensesame/jobs/8418223"),
    "cardinal": ("Cardinal Health", "https://cardinalhealth.wd1.myworkdayjobs.com/en-US/EXT/job/Finance-Internship--Summer-2027-_20185915"),
    "pultefl": ("PulteGroup, Central Florida", "https://pultegroup.wd1.myworkdayjobs.com/en-US/PGI/job/Finance-Intern-Summer-2027---Central-Florida_JR9895"),
    "pultelv": ("PulteGroup, Las Vegas", "https://pultegroup.wd1.myworkdayjobs.com/en-US/PGI/job/Finance-Intern-Summer-2027---Las-Vegas_JR9887"),
    "frontier": ("Frontier Airlines", "https://recruiting2.ultipro.com/fro1003ftair/JobBoard/1efcf859-1b48-4a31-b014-ef62bdcab988/OpportunityDetail?opportunityId=f08f693d-aa02-4ae5-86a6-f07507a5c76d"),
    # summer 2027, by firm type and city
    "ares": ("Ares, early careers", "https://www.ares.com/us/careers/early-careers"),
    "hps": ("HPS", "https://job-boards.greenhouse.io/hpsinterns"),
    "pwc": ("PwC deadlines", "https://pwc.to/us-application-deadlines"),
    "kpmg": ("KPMG, early career", "https://www.kpmguscareers.com/early-career/"),
    "ey": ("EY timelines", "https://www.ey.com/en_us/careers/early-careers-application-timelines-and-guidance"),
    "mtb": ("M&T Bank, Buffalo", "https://mtb.wd5.myworkdayjobs.com/en-US/Campus/job/XMLNAME-2027-Commercial-Credit-Internship---SI--Buffalo_R92481"),
    "wintchi": ("Wintrust, Chicago", "https://wintrust.wd1.myworkdayjobs.com/en-US/Search/job/Wintrust-2027-Summer-Internship--Commercial-Banking_261936"),
    "winttx": ("Wintrust, Texas", "https://wintrust.wd1.myworkdayjobs.com/en-US/Search/job/Wintrust-2027-Summer-Internship--Commercial-Banking--Texas-_261946"),
    "ftp": ("FT Partners (Sifter copy)", "https://sifter.finance/jobs/role/ft-partners-2027-special-executions-group-summer-analyst-6f57d67a"),
    "bdocap": ("BDO Capital Advisors (Sifter copy)", "https://sifter.finance/jobs/role/bdo-summer-analyst-investment-banking-bdo-capital-advisors-summer-2027-3dc1ad96"),
    "icap": ("iCapital (Sifter copy)", "https://sifter.finance/jobs/role/icapital-corporate-finance-summer-2027-intern-c360da2e"),
    "valley": ("Valley Bank (Built In copy)", "https://www.builtinnyc.com/job/intern-syndicated-finance/13774869"),
    "cme": ("CME Group", "https://cmegroup.wd1.myworkdayjobs.com/en-US/cme_careers/job/Rates-and-OTC-Products-Internship---Summer-2027_35089"),
    "kbra": ("KBRA (Built In copy)", "https://builtin.com/job/2027-summer-intern-corporate-credit-funds-chicago/13008373"),
    "manu": ("Manulife John Hancock", "https://careers.manulife.com/global/en/job/JR26120326/Summer-Intern-2027-Fixed-Income-Intern"),
    "ssleg": ("State Street, leveraged finance", "https://statestreet.wd1.myworkdayjobs.com/en-US/Global/job/State-Street-Investment-Management---Global-Leveraged-Finance-Intern---2027-Summer_R-800756"),
    "santander": ("Santander", "https://santander.wd3.myworkdayjobs.com/SantanderCareers/job/Dallas/XMLNAME-2027-Auto-Financial-Planning---Analysis-Summer-Analyst-Program---Dallas_Req1629548"),
    "learfield": ("Learfield", "https://learfield.wd5.myworkdayjobs.com/en-US/Learfield/job/Corporate-FP-A-Intern_R101676"),
    "hilti": ("Hilti", "https://careers.hilti.group/en-us/jobs/20762-en/finance-intern-summer-2027/"),
    "tiaa": ("TIAA and Nuveen", "https://tiaa.wd1.myworkdayjobs.com/en-US/Search/job/Early-Talent-Internship--Corporate-Finance--OCFO---Nuveen-Finance-_R261000273-1"),
    "fifth": ("Fifth Third (job-board copy)", "https://us.trabajo.org/job-2850-8c6b5b8195a28345b7e0da0ebca8b9ea"),
    "wfcity": ("Wells Fargo commercial banking (Built In copy)", "https://builtin.com/job/2027-commercial-banking-summer-internship-early-careers/9968062"),
    "jpmcity": ("JPMorganChase cities (Tulane copy)", "https://careerengagement.tulane.edu/jobs/jpmorganchase-2027-global-investment-banking-summer-analyst-program/"),
    # summer 2028 and sophomore programs
    "citi28": ("Citi, 2028 investment banking", "https://jobs.citi.com/job/new-york/banking-investment-banking-summer-analyst-new-york-us-2028/287/104042601824"),
    "wf28": ("Wells Fargo, 2028 investment banking", "https://www.wellsfargojobs.com/en/jobs/r-588577/2028-investment-banking-summer-internship-early-careers/"),
    "rbc28": ("RBC Capital Markets, 2028", "https://jobs.rbc.com/ca/en/job/RBCAA0088R0000191661EXTERNALENCA/2028-Capital-Markets-Global-Investment-Banking-Summer-Analyst"),
    "roth28": ("Rothschild & Co, 2028", "https://www.rothschildandco.com/en/careers/students-and-graduates/opportunities/us-2028-global-advisory-summer-analyst---global-markets-solutions-new-york/"),
    "pwp28": ("Perella Weinberg, 2028", "https://pwpcareers.tal.net/vx/mobile-0/appcentre-pwpext/brand-4/candidate/so/pm/1/pl/2/opp/1123-2028-US-Advisory-Summer-Analyst-NY-CHI-FL-LA-SF/en-GB"),
    "laz28": ("Lazard, 2028", "https://icbpjb.fa.ocs.oraclecloud.com/hcmUI/CandidateExperience/en/sites/lazardstudentcareers/job/6768"),
    "gs28": ("Goldman Sachs, students", "https://www.goldmansachs.com/careers/students"),
    "kkr28": ("KKR, 2028 summer analyst FAQ", "https://www.kkr.com/content/dam/kkr/careers/student-careers/resources/kkr-2028-summer-analyst-program-faq.pdf"),
    "bofa28": ("Bank of America, application process", "https://careers.bankofamerica.com/en-us/students/application-process"),
    "bain28": ("Bain Capital, Path into Private Equity, summer 2028", "https://baincapital.wd1.myworkdayjobs.com/en-US/External_Public/job/XMLNAME-2028-Summer-Analyst--Path-into-Private-Equity_REQ_108451-1"),
    "piper28": ("Piper Sandler, 2028 summer analyst, Charlotte", "https://pipersandler.wd501.myworkdayjobs.com/en-US/Piper_Sandler_Careers/job/Campus-Recruiting---2028-Investment-Banking-Summer-Analyst---Charlotte--NC_R-100782"),
    "chalist": ("Internships.com, Charlotte finance list", "https://www.internships.com/browse/finance/charlotte-nc"),
    "fid28": ("Fidelity, asset management student programs", "https://jobs.fidelity.com/en/students/asset-management/"),
    "jpmlat": ("JPMorganChase, 2027 Latin America debt capital markets internship", "https://jpmc.fa.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1001/job/210811409"),
    "apollo": ("Apollo, 2027 sophomore summer analyst", "https://athene.wd5.myworkdayjobs.com/en-US/nonpubapollocareersite/job/XMLNAME-2026-Sophomore-Summer-Analyst_R253747"),
    "corient": ("Corient, wealth management intern, Chicago (Sifter copy)", "https://sifter.finance/jobs/role/corient-wealth-management-intern-summer-2027-chicago-771b2444"),
    "inroads": ("INROADS, internships program", "https://inroads.org/internships/"),
    "mlt": ("MLT Career Prep 2029, application", "https://mlt.smapply.org/prog/careerprep2029_application/"),
    "seo": ("SEO Career, application FAQ", "https://career.seo-usa.org/apply-faq/"),
    "citiei": ("Citi, early career pre-internship programs", "https://jobs.citi.com/early-career-programs-pre-internships"),
    "discover": ("Citadel and Citadel Securities, Discover Citadel", "https://www.citadel.com/careers/programs-and-events/discover-citadel/"),
    "datathon": ("Citadel Securities, Women's Datathon", "https://www.citadelsecurities.com/careers/programs-and-events/datathons/apply-womens-datathon/"),
    "jpmbtb": ("JPMorganChase, Building The Business Challenge", "https://jpmc.recsolu.com/app/collect/event/tHlLW9UDVjkeG8hyvOFycQ"),
    "gwi": ("Girls Who Invest, FAQ", "https://www.girlswhoinvest.org/apply-faqs"),
    "gsels": ("Goldman Sachs, Emerging Leaders Series", "https://www.goldmansachs.com/careers/students/programs-and-internships/americas/emerging-leaders-series"),
    "bainff": ("Bain, First Forward", "https://www.bain.com/careers/work-with-us/internships-programs/first-forward/"),
    "welling": ("Wellington, campus programs", "https://www.wellington.com/en-us/institutional/about-wellington/campus-programs"),
    "bofasl": ("Bank of America, Student Leaders", "https://about.bankofamerica.com/en/making-an-impact/student-leaders"),
    "fttp": ("Jane Street, FTTP New York", "https://www.janestreet.com/apply-fttp-nyc/"),
    # high school
    "v1435": ("1435 Capital Management, venture analyst, summer 2027", "https://careers.1435capital.com/careers/venture-analyst-summer-2027"),
    "csbi": ("Chicago Summer Business Institute, how to apply", "https://chicagobusinessinstitute.org/how-to-apply/"),
    "l4l": ("NYC Ladders for Leaders", "https://www.nyc.gov/site/dycd/services/jobs-internships/about-nyc-ladders-for-leaders.page"),
    "l4lfaq": ("NYC Ladders for Leaders, 2026 FAQ", "https://www.nyc.gov/assets/dycd/downloads/pdf/Ladders_for_Leader_2026_FAQS.pdf"),
    "syep": ("NYC Summer Youth Employment Program", "https://www.nyc.gov/site/dycd/services/jobs-internships/summer-youth-employment-program-syep.page"),
    "austin": ("City of Austin, high school internships", "https://www.austintexas.gov/economic-development/programs/high-school-internship-opportunities"),
    "ri": ("PrepareRI internship application", "https://skillsforri.tfaforms.net/143"),
    "fando": ("Futures and Options, internship program", "https://futuresandoptions.org/internship-program-application/"),
    "bostip": ("Federal Reserve Bank of Boston, high school interns", "https://www.bostonfed.org/community-development/expanding-employment-opportunities/todays-interns-tomorrows-professionals.aspx"),
    "fidks": ("Fidelity Bank (Wichita), high school internship", "https://www.fidelitybank.com/high-school-internship-program/"),
    "deltacu": ("Delta Community Credit Union, student worker programs", "https://www.deltacommunitycu.com/home/careers/student-worker-programs.html"),
    "royal": ("Royal Credit Union, High School Teller Program", "https://www.rcu.org/info/high-school-teller-program"),
    "marshall": ("Marshall Community Credit Union, student tellers", "https://www.marshallcommunitycu.com/education/financial-education/CU-in-School-9th-12th-Grade.html"),
    "vstrong": ("Valley Strong Credit Union, high school branch", "https://www.valleystrong.com/high-school-branch-teller"),
    "wharton": ("Wharton Global Youth, Essentials of Finance", "https://globalyouth.wharton.upenn.edu/programs-courses/essentials-of-finance/"),
    "whcost": ("Wharton Global Youth, costs", "https://globalyouth.wharton.upenn.edu/costs-and-aid/"),
    "fiddisc": ("Fidelity Investments, career discovery programs", "https://jobs.fidelity.com/en/students/career-discovery-programs/"),
    "amp": ("Jane Street, AMP", "https://www.janestreet.com/join-jane-street/programs-and-events/amp/"),
    "deca": ("DECA, competitive events", "https://www.deca.org/compete"),
    "fbla": ("FBLA, high school competitive events", "https://www.fbla.org/high-school/competitive-events/"),
    "jpmhs": ("JPMorganChase, students and graduates", "https://www.jpmorganchase.com/careers/explore-opportunities/students-and-graduates"),
    # simulations
    "forage": ("Forage, job simulations", "https://www.theforage.com/"),
    "fbofa": ("Forage, Bank of America investment banking simulation", "https://www.theforage.com/simulations/bank-of-america/investment-banking-bwp7"),
    "fbofast": ("Forage, Bank of America sales and trading simulation", "https://www.theforage.com/simulations/bank-of-america/sales-and-trading-analyst-i5jo"),
    "fjpm": ("JPMorganChase investment banking simulation (Wofford copy)", "https://careercenter.wofford.edu/experiences/investment-banking-2/"),
    "jpmsim": ("JPMorganChase, investment banking summer analyst program", "https://www.jpmorganchase.com/careers/explore-opportunities/programs/investment-banking-summer-analyst"),
    # full-time, class of 2027
    "relx": ("RELX, financial analyst rotational program, Dayton", "https://relx.wd3.myworkdayjobs.com/en-US/relx/job/Financial-Analyst-Rotational-Program_R119866-1"),
    "honey": ("Honeywell Technologies, Future Finance Leaders Program (Morehouse copy)", "https://careerdevelopment.morehouse.edu/jobs/honeywell-technologies-future-finance-leaders-program-recent-grad-full-time-us-person-required/"),
    "zoetis": ("Zoetis, finance rotational program (job-board copy)", "https://jobs.opennash.com/companies/zoetis/jobs/51ce8e14e6d421ca44b8/"),
    "lpl": ("LPL Financial, 2027 graduate rotational program", "https://lplfinancial.wd1.myworkdayjobs.com/en-US/Confidential/job/New-Grad-2027---Foundational-Analyst-Rotational--FAR--Program---Corporate-Finance_R-052521"),
    "fiserv": ("Fiserv, 2027 finance and accounting analyst program", "https://fiserv.wd5.myworkdayjobs.com/en-US/EXT/job/XMLNAME-2027-Finance---Accounting-Analyst-Program--Milwaukee--WI-_R-10403816"),
    # remote
    "caresource": ("CareSource, finance and business analytics intern", "https://caresource.wd1.myworkdayjobs.com/en-US/CareSource/job/Remote/XMLNAME-2027-Summer-Internship-Program---Finance-and-Business-Analytics-Intern_R14479"),
    "endeav": ("Endeavour, FP&A intern", "https://job-boards.greenhouse.io/summer_intern_program/jobs/4533281009"),
    "allstate": ("Allstate, 2027 finance internship", "https://allstate.wd5.myworkdayjobs.com/en-US/sourcing_event/job/XMLNAME-2027-Finance-Internship_R36961"),
    "amgen": ("Amgen, undergraduate finance and accounting co-op", "https://amgen.wd1.myworkdayjobs.com/en-US/Careers/job/Undergrad-Co-op---Finance-Accounting_R-258006"),
    "globe": ("Globe Life, investment intern, spring 2027", "https://globelife.wd5.myworkdayjobs.com/en-US/Globe-Life-Careers/job/Investment-Intern---2027-Spring-Internship_JR101678"),
    "stout": ("Stout, ESOP valuation intern, spring 2027 (College Recruiter copy)", "https://www.collegerecruiter.com/job/2948215438-part-time-intern-spring-2027-employee-stock-ownership-plans-esop-chicagonewyorkremote"),
    "labcorp": ("Labcorp, financial analytics intern (job-board copy)", "https://www.olive.jobs/job/pst_60cbceec03c56fbe"),
    "deltek": ("Deltek, strategic finance intern (job-board copy)", "https://www.justjobs.com/career/18616531/Intern-Strategic-Finance"),
    "grey": ("Greymont Advisors, analyst program", "https://greymontadvisors.com/analyst-program"),
    "mirante": ("Mirante Partners, private equity sourcing intern (job-board copy)", "https://www.caferemote.com/jobs/mirante-partners-private-equity-sourcing-intern"),
    "nflu": ("Nfluence Partners, spring 2027 remote internship (Villanova copy, expired)", "https://connections.villanova.edu/jobs/nfluence-partners-nfluence-investment-banking-internship-spring-2027-remote/"),
    "demo": ("11 Internships, a remote listing marked as a demo job", "https://11internships.com/internship/financial-analyst-intern-summer-2027-campbell-advisors-remote-united-states-ep92a5hw"),
    # off-cycle
    "greenb": ("Greenberg Advisors, investment banking intern, 2027", "https://greenberg-advisors.com/wp-content/uploads/2026/10/GA-Investment-Banking-Internship_10-19-26.pdf"),
    "olsen": ("Olsen Palmer, investment banking student analyst (internships.com copy)", "https://www.internships.com/posting/investment-banking-student-analyst-spring-semester-internship-olsen-palmer-llc-1105693735"),
    "uhaul": ("U-Haul, financial analysis spring internship", "https://uhaul.wd1.myworkdayjobs.com/en-US/UhaulJobs/job/Financial-Analysis-Spring-Internship_R259171"),
    "assurant": ("Assurant, spring 2027 investments co-op", "https://assurant.wd1.myworkdayjobs.com/en-US/External_Limited_Posting/job/Spring-2027-Co-Op-Intern--Investments_R-116443"),
    "willis": ("Willis Johnson, wealth management internship, spring 2027", "https://willisjohnsonwealth.applytojob.com/apply/GvbCPvr56J/Wealth-Management-Internship-Spring-2027"),
    "copper": ("Copper Run Capital, buy-side M&A intern, spring 2027 (job-board copy)", "https://www.genzjobs.com/jobs/677214803-spring-2027-buy-side-m-a-investment-banking-internship-columbus"),
    "anima": ("Anima Capital, part-time private markets analyst (Johns Hopkins copy)", "https://illd.jhu.edu/jobs/part-time-private-markets-investment-analyst/"),
    "ardian": ("Ardian, secondaries and primaries intern, September 2027", "https://ardian.wd103.myworkdayjobs.com/en-US/ArdianCareers/job/Secondaries---Primaries-Intern---September-2027-I-NYC_JR1002354"),
    "fedex": ("FedEx, tax co-op, fall 2027", "https://careers.fedex.com/co-op-tax-fall-2027-memphis-tn/job/P25-402823-1"),
    "geaero": ("GE Aerospace, finance co-op, fall 2027", "https://geaerospace.wd5.myworkdayjobs.com/en-US/GE_ExternalSite/job/Finance-Co-op---US---Fall-2027_R5030148-1"),
    "lennox": ("Lennox, treasury analyst co-op", "https://uscareers-lennox.icims.com/jobs/55346/treasury-analyst-co-op/job"),
    "msapp": ("Morgan Stanley, Americas student programs", "https://morganstanley.tal.net/candidate/jobboard/vacancy/1/adv/"),
}


def x(key, text):
    """Outside link to a source, used inside tables so the reader can click straight through to apply."""
    return f'<a href="{S[key][1].replace("&", "&amp;")}" rel="noopener">{text}</a>'


def srcs(*rows, note=""):
    """rows: "key" or ("key", "what it supports")"""
    return sources(*[(*S[r], ) if isinstance(r, str) else (*S[r[0]], r[1]) for r in rows], note=note)


ALERTS = '<a href="/tools/internship-alerts/">free email alerts</a>'
CALC = '<a href="/tools/recruiting-timeline-calculator/">recruiting timeline calculator</a>'
COPY = "Rows marked <b>copy</b> were read on a job board or a college career site, not the employer's own page. Check the employer's site before you spend an hour on it."

GUIDES = [
    # ================================================================== 1. juniors, summer 2027
    dict(
        slug="junior-year-finance-internships", parent=PILLAR,
        h1="Finance internships for summer 2027: what juniors can still get",
        title="Finance Internships Summer 2027: Open for Juniors | M&A Prep",
        desc="Finance internships for summer 2027 still open to juniors: close dates from December 29 to April 16, pay, a city table and a 4-week plan you can start now.",
        short="Yes, juniors can still get finance internships for summer 2027. The biggest bank programs have mostly moved on to summer 2028, but one job tracker counted 431 open summer 2027 finance roles on December 21, 2026. The ones we checked are mostly in corporate finance, regional banking, credit and wealth management. Close dates run from December 29 to April 16.",
        lede=["If you are a junior with no offer, you are late for the famous banks and on time for almost everyone else. Finance internships for summer 2027 are still posted at airlines, hospital suppliers, home builders, farm lenders and regional banks. They pay, they count, and nobody at your finance club is bragging about them yet.",
              f"Everything below was checked on or just before December 22, 2026. If you are a sophomore, go to {a('sophomore-finance-internships', 'sophomore finance internships')} instead. The full map of internship types is in {a(PILLAR, 'finance internships')}."],
        sections=[
            ("What is closed and what is open",
             tbl(["Type of firm", "Summer 2027 status", "Proof"], [
                 ["Largest banks, investment banking and trading", "Mostly closed. They are now taking applications for summer 2028.", f"{x('citi28', 'Citi')} and {x('wf28', 'Wells Fargo')} have 2028 postings up"],
                 ["Private credit and big buyside", "Mostly closed, a few windows left", f"{x('hps', 'HPS')} closed October 31. {x('ares', 'Ares')} says applications can open as early as January, then around March and August"],
                 ["Small and mid-size M&amp;A boutiques", "Scattered seats, rolling", f"{x('bdocap', 'BDO Capital Advisors')}, Richmond, $28 to $32 an hour (copy)"],
                 ["Corporate finance (FP&amp;A, treasury)", "Wide open", "See the dated table below"],
                 ["Regional and commercial banks", "Open", f"{x('mtb', 'M&amp;T')}, Buffalo, $18 to $28 an hour"],
                 ["Wealth and asset management", "Open", f"{x('manu', 'Manulife John Hancock')}, Boston, $46,800 to $54,600 annualized"],
                 ["Big Four", "Mostly closed", f"{x('pwc', 'PwC')} closed September 25. {x('kpmg', 'KPMG')} opens January 20, but its page names no summer. Our {a('kpmg-internship', 'KPMG guide')} explains why 2028 is more likely"]])
             + p(f"\"Annualized\" is not what lands in your account. $54,600 annualized is $1,050 a week before tax. For what each job is like day to day, see {a('corporate-finance-internship', 'corporate finance')}, {a('corporate-banking-internship', 'corporate banking')} and {a('wealth-management-internship', 'wealth management')}.")),
            ("Finance internships with a close date, December to April",
             tbl(["Closes", "Role", "Where", "Pay"], [
                 ["Dec 29", x("gsfc", "Golden State Farm Credit, credit"), "California", "$20/hr"],
                 ["Dec 30", x("ssalpha", "State Street Alpha"), "Boston", "$41,600 to $65,000 annualized"],
                 ["Dec 31", x("marsh", "Marsh, investment analyst") + " (video interview due)", "Boston", "$27/hr"],
                 ["Jan 1", x("tapestry", "Tapestry, finance"), "New York", "$20/hr"],
                 ["Jan 2", x("marykay", "Mary Kay, finance"), "Dallas area", "From $20/hr"],
                 ["Jan 3", x("minnfed", "Minneapolis Fed, business analysis"), "Minneapolis", "$23/hr"],
                 ["Jan 4", x("capri", "Capri Holdings, FP&amp;A, treasury, audit"), "New York and New Jersey", "$20/hr"],
                 ["Jan 4", x("empower", "Empower, wealth solutions") + " (copy, closes 12:01 am on January 5)", "Boston", "$22 to $24/hr"],
                 ["Jan 5", x("emerson", "Emerson Collective, venture operations"), "See posting", "$25/hr"],
                 ["Jan 8", x("centric", "Centric Brands, FP&amp;A"), "New York", "$22/hr"],
                 ["Jan 8", x("biomed", "BioMed Realty, finance"), "San Diego", "$21 to $25/hr"],
                 ["Jan 15", x("keyden", "KeyBank, commercial credit"), "Denver", "$27/hr plus $2,000"],
                 ["Jan 18", x("boh", "Bank of Hawaii"), "Hawaii", "$19/hr"],
                 ["Feb 7", x("yosemite", "Yosemite Farm Credit, lending") + " (copy)", "Turlock, CA", "$20/hr"],
                 ["Feb 14", x("opens", "OpenSesame, accounting and finance"), "Remote", "$20/hr"],
                 ["Feb 28", x("cardinal", "Cardinal Health, finance"), "Dublin, OH", "$23/hr"],
                 ["Mar 12", x("pultefl", "PulteGroup, Central Florida") + " or " + x("pultelv", "Las Vegas"), "Florida, Nevada", "$21 to $27/hr"],
                 ["Apr 16", x("frontier", "Frontier Airlines, treasury"), "See posting", "$20 to $24.50/hr"]])
             + p("A close date is the last possible day, not the smart day. Several review as they go and can shut early. " + COPY)),
            ("Windows that have not opened yet",
             ul(f"<b>January 20:</b> {x('kpmg', 'KPMG')} opens. Check that the posting says 2027 before you use one of your two applications.",
                f"<b>January 19 to February 17:</b> {x('ey', 'EY')} lists this window for tax roles open to business majors, and February 8 to 17 for consulting. The page prints no year, so check it on the day.",
                f"<b>January, then about March:</b> {x('ares', 'Ares')} opens in waves. Its 2027 program takes students graduating December 2027 to August 2028.",
                f"<b>Any week through April:</b> small firms and {a('search-fund-internship', 'search funds')} often post late or never post at all. That is what the emails below are for.")),
            ("Finance internships near you: five cities",
             tbl(["City", "Who has been hiring there", "Seen open for summer 2027"], [
                 ["New York", f"Banks, consumer brands, fund platforms. {x('jpmcity', 'JPMorganChase')} listed it for 2027 investment banking (copy).", f"{x('icap', 'iCapital corporate finance')}, $43.50/hr (copy). {x('valley', 'Valley Bank syndicated finance')}, $20.53 to $34.23/hr (copy). {x('ftp', 'FT Partners')}, $100,000 annualized (copy)."],
                 ["Chicago", f"Trading firms, the CME exchange, commercial banks. {x('inrchi', 'One tracker')} had 115 of 134 companies still open on December 21.", f"{x('cme', 'CME Group')}, $21.68 to $36.10/hr. {x('wintchi', 'Wintrust')}, $19/hr. {x('kbra', 'KBRA credit funds')}, $26/hr (copy)."],
                 ["Boston", f"Asset managers. {x('welling', 'Wellington')} closed October 2.", f"{x('ssleg', 'State Street leveraged finance')}. {x('manu', 'John Hancock fixed income')}. Plus three rows in the table above."],
                 ["Dallas area", "Corporate finance, consumer lending, commercial banking.", f"{x('santander', 'Santander FP&amp;A')} (3.5 GPA). {x('learfield', 'Learfield FP&amp;A')}. {x('hilti', 'Hilti')}, Plano, $21/hr. {x('winttx', 'Wintrust')}, Frisco, $19/hr."],
                 ["Charlotte", f"Big bank offices. {x('wfcity', 'Wells Fargo')} commercial banking paid $36.06/hr there but closed September 30 (copy).", f"{x('tiaa', 'TIAA and Nuveen corporate finance')}, $22 to $30/hr. {x('fifth', 'Fifth Third corporate coverage')} (copy)."]])
             + p("Live somewhere else? Search your state's biggest employers plus \"FP&amp;A intern\", then every bank and credit union with a head office in your state.")),
            ("How many applications, how many conversations",
             p(f"Finance internships on Handshake averaged {x('hs', '192 applications each')} from February 2024 to January 2025. Two years earlier it was 67. So a resume sent cold is one of about 200.",
               f"A name helps. Across 38 million applications for all kinds of jobs, {x('ashby', 'Ashby found')} 40% of referred candidates got an interview. Cold applicants ended up with an offer about 2 times in 1,000. Those are not intern-only numbers, but the gap is hard to ignore.")
             + tbl(["Each week", "Target", "Why"], [
                 ["Applications", "10", "Enough volume, still time to tailor the first bullet"],
                 ["Emails to alumni and local firms", "15", "Most will not answer. That is normal"],
                 ["Real conversations", "4 to 5", "15 minutes each"],
                 ["Follow-ups", "Everyone from last week", "One polite nudge, then stop"]])
             + p("Those targets are our plan, not a statistic.")),
            ("Your 4-week plan from December 22",
             tbl(["Week", "Apply", "Talk", "Fix"], [
                 ["1: Dec 22 to 28", "The six roles that close by January 3", "List 40 alumni. Send nothing on December 24 or 25", f"One-page {a('finance-internship-resume', 'resume')}, three bullets with numbers"],
                 ["2: Dec 29 to Jan 4", "Capri, Emerson, Empower, Centric, BioMed", "First 15 emails", f"{a('tell-me-about-yourself-finance', 'Tell me about yourself')} in 60 seconds"],
                 ["3: Jan 5 to 11", "KeyBank, Bank of Hawaii, 8 local banks", "5 calls, 15 new emails", "The three statements and one stock or company you can discuss"],
                 ["4: Jan 12 to 18", "Cardinal Health, PulteGroup, OpenSesame, 5 more local banks", "5 calls. Ask each person for one more name", f"Mock interview with {a('finance-internship-interview-questions', 'real internship questions')}"]])
             + p("Still nothing by late January? Keep the same weekly numbers. Do not spend February rewriting your resume instead of sending it.")),
            ("The email to send this week",
             mail("Junior at [your college], summer 2027", "Hi Ms. Rivera,\nI am a junior studying finance at [college], and I saw that you moved from our program into commercial lending at [bank].\nI am looking for a summer 2027 internship and I would like to learn how your credit team is set up. Could I ask you three questions on a 15-minute call next week? Tuesday or Thursday after 3 works for me.\nThank you,\n[Name], [phone]")
             + p(f"Example only. Swap in a real detail about the person or it reads like spam. More on the call itself in {a('coffee-chat-questions', 'coffee chat questions')}. If you are under 18, have a parent or teacher look over messages to people you do not know.")),
            ("Does this page fit your year?",
             tbl(["You are", "What to do with this page"], [
                 ["<b>20, junior, graduating spring 2028</b>", "All of it is for you. Cardinal Health and TIAA both ask for graduation between December 2027 and June 2028, and that range is common."],
                 ["<b>20 or 21, graduating December 2027</b>", "Same postings, and this is your last summer. In every interview, ask if the team can start full-time hires in January 2028."],
                 ["<b>21, senior, graduating spring 2027</b>", f"Most of these need you to return to school. Exceptions: Bank of Hawaii takes spring 2027 graduates, Capri takes graduates from the past year and OpenSesame from the past 12 months. Then read {a('finance-internship-after-graduation', 'internships after graduation')} and {a('no-return-offer-finance', 'no return offer')}."],
                 ["<b>19, sophomore</b>", "PulteGroup takes sophomores and the Minneapolis Fed takes any enrolled student. Your bigger race is summer 2028."],
                 ["<b>17 or 18</b>", f"{a('high-school-finance-internships', 'High school options')} or {a('finance-internships-for-freshmen', 'freshman options')}."]])),
            ("Openings we're tracking for summer 2027",
             openings(text=r"^(?!Citi 2027 Markets|UBS|Apollo).*2027 .*(Corporate|Wealth|Commercial|Risk|Intern\b)", limit=7)),
            ("Sources", srcs(
                "sifter", ("hs", "192, 100 and 67 applications per finance internship"), ("ashby", "all jobs, not internships only"), ("nacepaid", "58% of internships paid"),
                "citi28", "wf28", "hps", "ares", "bdocap", "mtb", "manu", "pwc", "kpmg", "ey", "gsfc", "ssalpha", "marsh", "tapestry", "marykay", "minnfed", "capri", "emerson", "empower", "centric", "biomed",
                "keyden", "boh", "yosemite", "opens", "cardinal", "pultefl", "pultelv", "frontier", "jpmcity", "icap", "valley", "ftp", "inrchi", "cme", "wintchi", "kbra", "welling", "ssleg", "santander", "learfield",
                "hilti", "winttx", "wfcity", "tiaa", "fifth")),
        ],
        faqs=[
            ("Can I still get an internship for summer 2027?", "Yes. On December 21, 2026 one tracker listed 431 open summer 2027 finance roles, and some employers take applications until March or April. What is mostly gone is the investment banking class at the largest banks."),
            ("Are finance internships paid?", "Most posted ones are. Every hourly rate in the dated table on this page falls between $19 and $27. Across all majors, NACE's 2026 student survey found only 58% of internships were paid, so read the posting before you say yes."),
            ("How do I find a finance internship near me?", "Start with employers, not job boards. List the 20 largest companies, banks and credit unions with an office near you, check each careers page for \"finance\", \"FP&amp;A\", \"treasury\" and \"credit\", then email one alum at each."),
            ("Is it too late for investment banking in summer 2027?", "For the largest banks, mostly yes. Our tracker still shows scattered 2027 seats at smaller and mid-size banks with no deadline listed. Apply the same day you see one, and confirm on the firm's own site that it is still live."),
            ("What if I get a corporate finance internship but want banking?", f"Take it. You will leave with real statements, budgets and forecasts to talk about, which beats a blank summer. Then plan for {a('full-time-investment-banking-recruiting', 'full-time banking recruiting')} in the fall."),
        ],
        related=[PILLAR, "corporate-finance-internship", "no-internship-junior-year-finance", "off-cycle-finance-internships", "finance-internship-resume", "finance-internship-interview-questions", "how-to-get-a-return-offer", "sophomore-finance-internships"],
        cta=("Track every open summer 2027 role and its deadline in one list, free.", "See open internships", "#recruit"),
    ),

    # ================================================================== 2. sophomores
    dict(
        slug="sophomore-finance-internships", parent=PILLAR,
        h1="Sophomore finance internships: summer 2027 and summer 2028",
        title="Sophomore Finance Internships: 2027 and 2028 | M&A Prep",
        desc="Sophomore finance internships mean two things: a job this summer, or applying now for junior summer 2028. Dates, pay and programs still open for each one.",
        short="Sophomore finance internships are really two races. One is a job for summer 2027. The other is applying now, as a sophomore, for the big junior internships of summer 2028. The second is on a clock: RBC stops December 31, Perella Weinberg January 5, Lazard January 15, Wells Fargo January 24 and Citi February 1. Do that one first.",
        lede=["People say \"sophomore internship\" and mean two different things. Mix them up and you miss the one that matters more. Sophomore finance internships for this summer are nice to have. The applications for junior summer are the ones banks are reading right now, while you are still a sophomore.",
              f"If you expect to graduate between December 2028 and June 2029, you are in the right place. The longer story is in {a('investment-banking-recruiting-sophomore-year', 'investment banking recruiting as a sophomore')}."],
        sections=[
            ("Two races, side by side",
             tbl(["", "Race A: summer 2027", "Race B: summer 2028"], [
                 ["When you would work", "After sophomore year", "After junior year"],
                 ["When you apply", "Now through spring", "Right now. Many close by February 1"],
                 ["Who hires", "Corporate finance, regional banks, wealth managers, a few special programs", "Banks, private equity, asset managers"],
                 ["What it leads to", "A better resume and a real story", "Often a full-time offer: 63.1% of interns in NACE's latest report converted"],
                 ["If you miss it", "You lose one summer", "You fight for leftovers next year"]])
             + p(f"A count from {x('sift29', 'one tracker')} on December 21 shows the split. Of 350 open internships that name the class of 2029, 273 were for summer 2028 and 58 were for summer 2027.")),
            ("Race B first: summer 2028 dates still ahead",
             tbl(["Firm", "Date", "Worth knowing"], [
                 [x("gs28", "Goldman Sachs"), "Opens January 1, 2027", "Summer 2028 internships"],
                 [x("kkr28", "KKR"), "Opens January 2, 2027", "Three applications at most, interviews roll"],
                 [x("bofa28", "Bank of America"), "Opens in January", "Investment banking, markets and wealth. Other areas open in July"],
                 [x("rbc28", "RBC Capital Markets, New York"), "Last day is December 31, 2026", "Listed as January 1, but it stops at 11:59 PM the day before"],
                 [x("roth28", "Rothschild, Global Markets Solutions"), "Closes January 1, 2027", "You cannot apply to this and the generalist role. Pick one"],
                 [x("pwp28", "Perella Weinberg"), "Closes January 5, 2027", "Several US offices, but you only interview for one program"],
                 [x("laz28", "Lazard, New York"), "Closes January 15, 2027", "Restructuring is a separate posting"],
                 [x("wf28", "Wells Fargo investment banking"), "Closes January 24, 2027", "$2,115 a week in New York and Charlotte"],
                 [x("citi28", "Citi investment banking, New York"), "Closes February 1, 2027", "Opened December 1"],
                 [x("bain28", "Bain Capital, Path into Private Equity"), "No close date seen", "For current sophomores. Boston, 10 weeks, $2,100 a week"],
                 [x("piper28", "Piper Sandler, Charlotte"), f"Posted December 1. {x('chalist', 'One job board')} shows it closing December 31", "Graduation December 2028 or May/June 2029"],
                 [x("fid28", "Fidelity equity research and direct lending"), "\"Winter 2027\"", "Boston and Chicago, for summer 2028"]])
             + p(f"Our {CALC} turns your graduation date into a personal list. Bank by bank detail starts with {a('goldman-sachs-internship', 'Goldman Sachs')}, {a('citi-internship', 'Citi')} and {a('wells-fargo-internship', 'Wells Fargo')}.")),
            ("Race A: summer 2027 jobs that take sophomores",
             tbl(["Role", "Who qualifies", "Pay", "Deadline"], [
                 [x("jpmlat", "JPMorganChase, Latin America debt capital markets, New York"), "Graduating December 2028 to June 2029, fluent Spanish", "$100,000 annualized, about $1,923 a week", "Shown as before January 1, 1:00 AM. Treat December 31 as the last day"],
                 [x("regiment", "Regiment Securities, Chicago"), "Class of 2028 or 2029, 3.5 GPA", "$17.05/hr", "December 31"],
                 [x("minnfed", "Minneapolis Fed"), "Any enrolled undergraduate", "$23/hr", "January 3"],
                 [x("inroads", "INROADS") + " (matches you with employers)", "3.0 GPA, one summer left before graduation", "Set by the employer", "March 1 in our tracker. A match is not guaranteed"],
                 [x("pultefl", "PulteGroup finance, Florida") + " or " + x("pultelv", "Las Vegas"), "Sophomore standing or above", "$21 to $27/hr", "March 12"],
                 [x("apollo", "Apollo, sophomore summer analyst"), "Class of 2029, 10 weeks", "$70,000 to $100,000 annualized", "Not shown. Live on December 8"],
                 [x("corient", "Corient wealth management, Chicago") + " (copy)", "Class of 2028 to 2030", "$35.50/hr", "Rolling"],
                 [x("valley", "Valley Bank, New York area") + " (copy)", "Rising sophomores and up", "$20.53 to $34.23/hr", "Not shown"]])
             + p("Nothing near you? A local accounting firm, a wealth office or a family business's books all work. You want one summer where you touched real numbers.")),
            ("Programs that are not internships but open doors",
             tbl(["Program", "What it is", "Date"], [
                 [x("datathon", "Citadel Securities Women's Datathon"), "Miami, February 5 to 7", "Apply by January 11"],
                 [x("mlt", "MLT Career Prep 2029"), "Coaching for students graduating fall 2028 to summer 2029. US citizens, permanent residents and DACA", "January 15, final February 15"],
                 [x("citiei", "Citi Early Identification"), "Three weeks, virtual, sophomores only", "February window, March start"],
                 [x("discover", "Discover Citadel"), "New York, early April, first and second years", "Apply by March 5"],
                 [x("jpmbtb", "JPMorganChase Building The Business"), "Case contest in Delaware, April 14 to 16", "See the page"],
                 [x("seo", "SEO Career"), "Training plus partner internships. 3.2 GPA, any major", "Reviewed October to April"]])
             + p(f"<b>Already closed for this cycle:</b> {x('gwi', 'Girls Who Invest')} (October 15), {x('gsels', 'Goldman Emerging Leaders')}, {x('bainff', 'Bain First Forward')} (November 30) and {x('welling', 'Wellington')} (October 2). Freshman friends can put those on next fall's calendar.")),
            ("The question every sophomore gets, with an answer",
             qa([("\"You're only a sophomore. Why finance, and why now?\"",
                  "<b>Example:</b> \"Last year I kept the books for my club, about $6,000, and I liked finding out why we were always short in March. That pushed me to take accounting early. I read about one deal a week and write down who paid what and why. I'm applying now because your process starts now, and I would like to learn here for a summer before I commit.\"<br><br><b>Why it works:</b> one small true thing, one habit, one honest reason. No speech about passion."),
                 ("\"You have no finance experience. What can you offer?\"",
                  "<b>Example:</b> \"I haven't worked on a deal. I have closed a register to the penny for a year, and I built a three-statement model on my own from a public company's filing. I can walk you through where I got stuck.\"<br><br><b>Rule:</b> never invent the model. Build it first, then say it.")])
             + p(f"Practice both out loud, then work through {a('walk-me-through-your-resume', 'walk me through your resume')}.")),
            ("What changes with each year",
             ul("<b>17, high school senior.</b> None of this applies yet. Learn what a balance sheet is and pick a college with an active finance club.",
                f"<b>18, freshman.</b> You are one cycle early, which is a gift. See {a('finance-internships-for-freshmen', 'freshman internships')}, and note that Discover Citadel takes first years.",
                "<b>19, sophomore.</b> Run Race B every weekday until February 1, then Race A through spring.",
                f"<b>20, junior.</b> The 2028 postings above mostly ask for graduation between December 2028 and June 2029. If you graduate in spring 2028, they are not for you, and applying anyway wastes a slot at firms that limit applications. Use {a('junior-year-finance-internships', 'the junior list for summer 2027')}. The one exception: if you are truly adding a semester and will finish in December 2028, you fit the 2028 class. Have a reason ready.",
                f"<b>21, senior.</b> Skip internships that need you back on campus. Aim at {a('full-time-investment-banking-recruiting', 'full-time banking roles')}, {a('finance-rotational-programs', 'rotational programs')} or {a('off-cycle-finance-internships', 'off-cycle internships')} that take new graduates.")),
            ("Your next 14 days",
             ol("Write down your exact graduation month. Every posting filters on it.",
                f"Finish one clean page: {a('investment-banking-resume', 'the resume format banks expect')}.",
                "Apply to RBC, Rothschild and Perella Weinberg this week, then Lazard, Wells Fargo and Citi.",
                "Set phone alerts for January 1 (Goldman) and January 2 (KKR).",
                "Pick three Race A jobs you could reach from home and apply to those too.",
                f"Email two juniors at your college who already have 2027 offers. Ask what they were asked. {a('how-to-prepare-for-a-coffee-chat', 'How to prepare')}.")),
            ("Openings we're tracking for the class of 2029",
             openings(text=r"sophomore|INROADS|Explore|Embark|(RBC|Rothschild|Perella|Lazard|Goldman|Citi|Wells|KKR|Bank of America|JPMorgan|Morgan Stanley|BlackRock|BNY).*2028", limit=9)),
            ("Sources", srcs(("nace", "63.1% conversion for 2024-25 interns"), "sift29", "gs28", "kkr28", "bofa28", "rbc28", "roth28", "pwp28", "laz28", "wf28", "citi28", "bain28", "piper28", "chalist", "fid28", "jpmlat", "regiment", "minnfed", "inroads",
                             "pultefl", "pultelv", "apollo", "corient", "valley", "datathon", "mlt", "citiei", "discover", "jpmbtb", "seo", "gwi", "gsels", "bainff", "welling")),
        ],
        faqs=[
            ("Can sophomores get finance internships?", "Yes, though fewer are built for them. On December 21, 2026 one tracker had 58 open summer 2027 internships that name the class of 2029. PulteGroup, the Minneapolis Fed and several wealth managers also accept sophomores."),
            ("When do sophomores apply for investment banking internships?", "Now. Applications for summer 2028 are open or opening while you are a sophomore. RBC stops taking them December 31, Lazard closes January 15, Wells Fargo January 24 and Citi February 1, 2027. Goldman opens January 1."),
            ("Do sophomore finance internships pay?", "The ones listed here do. Hourly pay runs from $17.05 at Regiment Securities to $35.50 at Corient in Chicago, and JPMorganChase lists $100,000 annualized for its summer program."),
            ("What if I have no internship after sophomore year?", "Get any paid job, then add one finance project you can explain in detail. The junior application is what counts most, and it goes in before this summer even starts."),
            ("Can I apply as a sophomore if I graduate early?", "Go by your graduation date, not your class name. If you will finish by June 2028, you belong in the summer 2027 pool with juniors, and the 2028 programs will screen you out."),
        ],
        related=["investment-banking-recruiting-sophomore-year", "finance-internships-for-freshmen", "investment-banking-recruiting-timeline", "junior-year-finance-internships", "investment-banking-internship", "private-equity-internship", "investment-banking-resume", PILLAR],
        cta=("Summer 2028 deadlines are closing now. Track every one in a single list, free.", "Open the deadline tracker", "#recruit"),
    ),

    # ================================================================== 3. high school
    dict(
        slug="high-school-finance-internships", parent=PILLAR,
        h1="High school finance internships for summer 2027: what really exists",
        title="High School Finance Internships for Summer 2027 | M&A Prep",
        desc="Finance internships for high school students in summer 2027: real paid programs with dates, teen teller jobs, course costs and what to skip. No hype.",
        short="High school finance internships exist, but they are rare. The one we found at a large firm is Fidelity's five-week program in Boston and Merrimack, and its last round is closed. For summer 2027, look at paid city programs, a small venture firm in New Jersey and student teller jobs. The first deadlines are January 13 and January 18, 2027.",
        lede=["If you searched for finance internships for high school students in summer 2027, a lot of what came up was a course you pay for. Real high school finance internships are few, mostly local, and open to a small slice of students each. You did not miss a secret list.",
              "The good news: at 17 nobody expects a deal on your resume. A paid job where you handle money, plus one thing you built yourself, puts you ahead of most college freshmen."],
        sections=[
            ("What each option really is",
             tbl(["Option", "Real job?", "Money", "Good for"], [
                 ["Paid local internship", "Yes", "You earn. $13 to $17 an hour in the programs below that post a rate", "A real reference"],
                 ["Student teller at a credit union", "Yes", "You earn a wage", "Cash handling, customers"],
                 ["Ask a local business yourself", "Yes, if you agree on hours and pay", "Varies", "Showing drive"],
                 ["DECA or FBLA finance events", "No, a contest", "Club dues and travel", "Interview practice in disguise"],
                 ["Online job simulation", "No, homework from an employer", "Free", "Finding out if you like the work"],
                 ["Summer course at a university", "No, a class", f"You pay. {x('whcost', 'Wharton')} is $8,599 plus a $100 fee", "Learning and dorm life"]])
             + p("Paying for a course does not make it an internship. Never list it as one.")),
            ("What the big finance firms offer",
             tbl(["Firm", "What it is", "Status"], [
                 [x("fiddisc", "Fidelity Investments, high school internship"), "A real internship. Five weeks in Boston or Merrimack, NH, aimed at older students who come through partner community groups or its Boundless network", "The 2026 round is closed. No 2027 dates or pay posted. Ask your counselor if a local group is a partner"],
                 [x("fiddisc", "Fidelity, Boundless Summits"), "Career days for high school girls", "March 16, 2027 in Westlake, TX and June 15, 2027 in Durham, NC. Registration opens in spring"],
                 [x("amp", "Jane Street AMP"), "Not an internship. A free five-week math and coding program for 2027 graduates who have had barriers to advanced classes. Housing, meals and travel paid, plus a $5,000 scholarship if you finish", "June 28 to July 30, 2027. Applications open early in 2027"],
                 [x("jpmhs", "JPMorganChase"), "Says it offers ways for high school students to see the industry", "The page names no internship and no pay"]])
             + p("If you are a senior and AMP fits you, put a reminder in your phone for the first week of January.")),
            ("Local programs for summer 2027 with real dates",
             tbl(["Program", "Who can apply", "Pay", "Deadline"], [
                 [x("ri", "PrepareRI"), "Rhode Island public high school juniors, 16 and up", "$17/hr, up to $3,700", "January 13, 2027"],
                 [x("l4l", "NYC Ladders for Leaders"), "NYC residents 16 to 24 with past paid or volunteer work. In 2026 high schoolers had to be rising seniors", f"Paid. The {x('l4lfaq', '2026 rules')} said at least $16.50/hr for six weeks", "January 18, 2027"],
                 [x("austin", "City of Austin internships"), "Austin residents 15 to 18", "$13/hr, 20 hours a week, May 31 to July 9", "February 26, 2027"],
                 [x("csbi", "Chicago Summer Business Institute"), "Chicago sophomores, juniors and seniors, 3.0 average, household income under $80,000", "Paid, six weeks", "February 1 to March 31"],
                 [x("v1435", "1435 Capital Management, venture analyst"), "Rising juniors, rising seniors and rising college freshmen, 16 and up. In person near Princeton, NJ", "Paid, 10 weeks full-time", "April 4, 2027"],
                 [x("fando", "Futures and Options"), "NYC juniors and seniors", "Paid, six weeks", "See the page"],
                 [x("bostip", "Boston Fed, high school interns"), "Boston Public Schools students who finished sophomore year", "See the page", "See the page"],
                 [x("fidks", "Fidelity Bank, Wichita") + " (not Fidelity Investments)", "Current seniors at three Wichita high schools", "$13/hr, summer training then part-time through April", "See the page"]])
             + p("Only 1435 Capital is an investing firm. It says it gets hundreds of applications and usually takes four interns, so apply and keep going. The city programs place you with many kinds of employers. Write \"finance, banking or accounting\" wherever the form asks what you want.",
                 f"In New York, also watch the {x('syep', 'Summer Youth Employment Program')} for ages 14 to 24. Its 2027 dates were not posted when we checked. Last year it closed March 13.")),
            ("Bank jobs you can have at 16 to 18",
             p("A teller drawer is the most underrated line a high school student can have. These credit unions run programs for students:")
             + ul(f"{x('deltacu', 'Delta Community')}, Atlanta: juniors and seniors in a work-based learning class, 15 to 20 hours a week.",
                  f"{x('royal', 'Royal Credit Union')}, Wisconsin and Minnesota: wage plus school credit.",
                  f"{x('marshall', 'Marshall Community')}, Michigan: 11th graders apply each spring.",
                  f"{x('vstrong', 'Valley Strong')}, Bakersfield: a branch inside a high school.")
             + p("Not in those states? Search \"student teller\" plus your county, or ask any credit union branch if it has a school program.")),
            ("Summer courses: read the price first",
             p(f"{x('wharton', 'Wharton Essentials of Finance')} is one example. It runs two weeks and is only for students now in grades 9 to 11, so <b>current seniors cannot go</b>. Priority deadline January 27, final deadline March 19, 2027. Total: $8,699 with the fee, before travel.",
               "We have not seen a bank say that a paid summer course helps you get hired. If the cost would strain your family, skip it without guilt. The same topics are free in library books and on this site.")),
            ("Free things that count for more than you think",
             ul(f"<b>Job simulations.</b> {x('forage', 'Forage')} is free. {x('fbofa', 'Bank of America investment banking')} takes about 4 to 5 hours. They are practice, not work experience. {x('jpmsim', 'JPMorganChase says')} its own are optional and do not affect hiring.",
                f"<b>Contests.</b> {x('deca', 'DECA')} has Business Finance and Financial Consulting. {x('fbla', 'FBLA')} has Banking and Financial Systems, Securities and Investments and more.",
                f"<b>An investing club.</b> Five people, one stock each, one page each, once a month. Start with {a('how-to-pitch-a-stock-interview', 'how to pitch a stock')} and {a('valuation-methods-explained', 'how companies get valued')}.")),
            ("The email that gets a local yes",
             mail("Junior at Lincoln High, summer help with your books", "Hello Mr. Patel,\nI am a junior at Lincoln High and I have been coming to your store for years. I want to study finance, and I would like to see how a real business tracks its money.\nCould I help for eight hours a week this summer with simple things, like entering receipts or tracking inventory in a spreadsheet? I can start June 14.\nMy mom, copied here, is happy to talk too.\nThank you,\nJordan Lee")
             + p("Example names. Send it to ten places: an accountant, an insurance office, a car dealer, a restaurant with more than one location. If you are under 18, copy a parent, meet at the business during open hours, and never share your Social Security number or bank details before there is a signed offer.")),
            ("For parents, in four lines",
             ul("No real job charges an application, training or placement fee.",
                "Ask who supervises your teen, where, and during what hours.",
                "Ask the school office if your state requires work papers for minors.",
                "Let your teen write the email and make the call. Employers notice.")),
            ("From 17 to 21: when real internships start",
             tbl(["Age", "Where you are", "What opens up"], [
                 ["16 to 17", "High school junior", "Most of the programs above. This is your last full summer before college applications."],
                 ["17 to 18", "High school senior", "Jane Street AMP, 1435 Capital, Austin and Chicago still fit. This summer, save money and learn Excel. Pick a college with an active investment club."],
                 ["18", "College freshman", f"The first real programs: {x('inroads', 'INROADS')}, {x('fttp', 'Jane Street FTTP')} for first years, and {x('bofasl', 'Bank of America Student Leaders')}, open December 14 to February 15. It is for college students, not high school students. See {a('finance-internships-for-freshmen', 'freshman internships')}."],
                 ["19", "Sophomore", f"Banks take applications for the big junior internship. {a('sophomore-finance-internships', 'Dates here')}."],
                 ["20", "Junior", f"The internship that often turns into a job offer. {a('junior-year-finance-internships', 'What juniors do')}."],
                 ["21", "Senior", f"Full-time job, or {a('finance-rotational-programs', 'a rotational program')} if the internship did not work out."]])
             + p(f"If banking is the goal, read {a('investment-banking-for-high-school-students', 'investment banking for high school students')} next. It covers colleges and majors.")),
            ("Programs to know for your first year of college",
             openings(text=r"^(?!Jane Street FTTP).*(first-year|freshm|INROADS|Possibilities)", limit=4)),
            ("Sources", srcs("fiddisc", "amp", "jpmhs", "ri", "l4l", "l4lfaq", "syep", "austin", "csbi", "v1435", "fando", "bostip", "fidks", "deltacu", "royal", "marshall", "vstrong", "wharton", "whcost", "forage", "fbofa", "jpmsim", "deca", "fbla", "inroads", "fttp", "bofasl", ("ftc", "honest employers do not charge you to get a job"))),
        ],
        faqs=[
            ("Do big finance firms hire high school interns?", "Rarely. Fidelity runs a five-week high school internship in Boston and Merrimack through community partners, and its 2026 round is closed. We found no large investment bank with a posted high school finance internship for summer 2027."),
            ("Can a 17-year-old get a finance internship?", "Yes, at a small scale. 1435 Capital Management in New Jersey takes students 16 and up, and city programs in New York, Austin and Chicago can place you in an office. A student teller job is the most practical way in."),
            ("Are high school finance internships paid?", "The ones on this page are. Rates we could confirm run from $13 an hour in Austin and Wichita to $17 in Rhode Island. If you have to pay to take part, it is a course, not an internship."),
            ("Does a Forage certificate count as an internship?", "No. It is a few hours of practice tasks. List it under projects or certificates with the word \"simulation\", never under work experience."),
            ("What can I do if there is no program in my city?", "Ask ten local businesses with the email above, apply for a teller job, and run a small investing club. Three months of any of those gives you something true to talk about."),
        ],
        related=["investment-banking-for-high-school-students", "finance-internships-for-freshmen", "sophomore-finance-internships", "remote-finance-internships", "how-to-pitch-a-stock-interview", "valuation-methods-explained", "where-business-grads-go", PILLAR],
        cta=("Learn how finance works in 5 minutes a day. Free, no experience needed.", "Start the free training", "#train"),
    ),

    # ================================================================== 4. no internship junior year
    dict(
        slug="no-internship-junior-year-finance", parent=PILLAR,
        h1="No internship junior year in finance: what it costs and what to do",
        title="No Internship Junior Year in Finance? A Real Plan | M&A Prep",
        desc="No internship junior year in finance? See what it costs using NACE data, a month by month plan for spring and summer, and honest interview answers to use.",
        short="No internship junior year in finance is a setback, not the end. In NACE's 2025 survey, students with a paid internship averaged 85 job offers per 100 students, and students with none averaged 77. The bigger loss is the return offer. Replace it with one real job, one project and an early start on full-time applications.",
        lede=["Search \"no internship junior year finance reddit\" and you get two kinds of answer: \"you're done\" and \"it's fine\". Both are wrong. No internship junior year in finance closes the easiest door, which is getting hired by the place you interned. It leaves the others open, and they take more work.",
              f"Before you plan for zero, check that it is really over. It is December, and {a('junior-year-finance-internships', 'summer 2027 roles are still open')}, some into April."],
        sections=[
            ("What it really costs you",
             tbl(["What you lose", "The number", "Read it this way"], [
                 ["Overall job offers", f"{x('nace', '85 vs 77')} offers per 100 students, paid internship vs none", "A gap, not a cliff"],
                 ["The return offer", f"{x('nacerate', '71.8%')} of interns got a full-time offer", "This is the big one. You start fall with none"],
                 ["The conversion route", f"{x('nace', '63.1%')} of 2024-25 interns became full-time hires", "Firms fill seats with people they already know"],
                 ["Investment banking specifically", "We found no firm that publishes how many full-time seats go to past interns", "Assume few are left, and aim wider"]])
             + p("Two honest limits. These numbers cover all majors, not finance alone. And students who get internships may differ in grades and contacts, so the internship itself did not cause the whole gap.")),
            ("What to do in spring, month by month",
             tbl(["Month", "Main job", "Done when"], [
                 ["January", "10 applications a week to corporate finance, credit unions, regional banks and local wealth offices", "40 sent"],
                 ["February", f"Ask small firms for part-time work now. {a('off-cycle-finance-internships', 'Off-cycle roles')} start all year", "20 emails, 5 calls"],
                 ["March", "Pick one project from the list below and start it", "First draft exists"],
                 ["April", "Ask two professors and one employer to be references. Take any late summer opening", "Three names agreed"],
                 ["May", "Lock the summer: a paid job plus the project", "Start date in writing"]])),
            ("What to do that summer",
             tbl(["Option", "What it pays", "What you can say in October"], [
                 ["Small M&amp;A or advisory firm", f"{x('greenb', 'Greenberg Advisors')}, Maryland: $16/hr after about six unpaid training weeks", "\"I built buyer lists and company profiles\""],
                 ["Remote or part-time co-op", f"{x('amgen', 'Amgen')}: $28.87/hr, 20 hours a week, May to November 2027", "\"I closed the month with a finance team\""],
                 [a("search-fund-internship", "Search fund internship"), "Often little or no cash. Ask first", "\"I screened companies and called owners\""],
                 ["Local accountant, credit union, dealership office", "Usually hourly", "\"I reconciled accounts and found errors\""],
                 ["Ordinary job plus a finance project", "Full wages", "\"I worked 40 hours and still did this\""]])
             + p(f"An unpaid role at a for-profit company has to pass the {x('dol', 'Labor Department test')} on who benefits most, you or them. If you would be doing free labor with no training, take the paid job. \"I needed to earn money\" is a perfectly good sentence in an interview.")),
            ("One project that beats a weak internship",
             p("Pick a business you can get real numbers for, with permission, or a public company. Write two pages: should a bank lend to it? This is the exact work of a credit intern.")
             + problem("Practice: can this repair company afford the loan?",
                       "Illustrative numbers. An HVAC repair company earns $400,000 of EBITDA. It wants a loan with payments of $250,000 a year. Is it safe?",
                       [("Coverage today", "$400,000 / $250,000", "1.6x"),
                        ("Bad year, EBITDA down 25%", "$400,000 x 0.75", "$300,000"),
                        ("Coverage in the bad year", "$300,000 / $250,000", "1.2x"),
                        ("How far can EBITDA fall?", "($400,000 - $250,000) / $400,000", "37.5%")],
                       "It can pay, and earnings could drop 37.5% before it could not. A strong memo then asks what would cause that: one big customer leaving, a warm winter, the owner retiring. Taxes and new trucks also come out of that cash, so the true cushion is thinner.")
             + p(f"Other good ones: a {a('how-to-pitch-a-stock-interview', 'one-page stock pitch')} with a price target, or a model of a company you use every day.")),
            ("How to explain it in an interview",
             qa([("\"I don't see an internship last summer. What happened?\"",
                  "<b>Example:</b> \"I applied late and mostly to big banks, and I didn't get one. That was my mistake. I worked full time at a hardware store, and at night I wrote a credit memo on a local distributor. I started this year's applications in August, not January.\"<br><br>Own it in one line, then move to what you did. Fifteen seconds of explaining, forty of work."),
                 ("\"Did you get any interviews?\"",
                  "<b>Example:</b> \"Yes, four. I got to one final round and lost it on accounting questions. I've since worked through the three statements until I could teach them. Happy to be tested.\"<br><br>If the true answer is none, say so, and say what you changed."),
                 ("\"Why should we pick you over someone who interned?\"",
                  "<b>Example:</b> \"They know an office already. I can't claim that. I can show you two pages of analysis I did with no one checking on me, and a manager who will tell you I never missed a shift.\"<br><br>Do not attack the other candidates. Hand over proof."),
                 ("\"Were you just not trying?\"",
                  "Rare, but it comes up. <b>Example:</b> \"I tried in the wrong places. Sixty applications, almost no calls to people. This year I flipped that.\"")])
             + p(f"These are examples. Use your own facts, because the follow-up question is always about the details. More practice in {a('behavioral-interview-questions-finance', 'behavioral questions for finance')}.")),
            ("How late is this, by age",
             card("21, senior, graduating spring 2027", [
                 "Apply for full-time jobs now. Fiserv's program, for one, asks for 0 to 2 years of experience, so a graduate with none can apply.",
                 f"Rotational programs still up: {x('relx', 'RELX')}, Dayton, $48,900 to $81,500, starts June 14, US citizens only. {x('honey', 'Honeywell Technologies')}, $75,000, listing ends January 9 (copy). {x('zoetis', 'Zoetis')}, New Jersey, $61,000 to $85,000 (copy). {x('fiserv', 'Fiserv')}, Milwaukee, June 21 start, 3.5 GPA.",
                 f"Then read {a('finance-jobs-without-internship', 'finance jobs without an internship')} and {a('finance-rotational-programs', 'finance rotational programs')}."], tag="Most urgent")
             + card("20, junior, graduating 2028", [
                 "You have a spring, a summer and a fall. That is plenty if you start this week.",
                 f"Be ready in August. {x('lpl', 'LPL Financial')} posted its 2027 graduate finance program on August 18, with a September 25 priority date. You have no return offer to wait for, so be first.",
                 "Graduating December 2027? Your clock is six months shorter. Start full-time applications in June."], tag="This page is for you")
             + card("19, 18 or 17", [
                 f"You have not missed anything. Sophomores: {a('sophomore-finance-internships', 'the 2028 applications are open now')}. Freshmen and high school seniors: get one job with money in it and keep your grades up."], tag="Relax, then plan")),
            ("Should you delay graduation to get another summer?",
             p(f"It can work, because firms screen on graduation date. A junior who moves from May 2028 to December 2028 fits postings such as {x('piper28', 'Piper Sandler')}, which asks for December 2028 or May/June 2029.",
               "It also costs a semester of tuition and rent, and may change your aid. Only do it if you can name the use for the time: a double major, a real co-op, a better GPA. Talk to your financial aid office before you talk to a recruiter.")),
            ("Last seen open for summer 2027",
             openings(text=r"^(?!Citi 2027 Markets|UBS|Apollo).*2027 .*(Corporate|Wealth|Commercial|Real Estate|Investment Management)", limit=6)),
            ("Sources", srcs(("nace", "85 vs 77 offers per 100 students, 63.1% conversion"), ("nacerate", "71.8% offer rate"), "greenb", "amgen", "dol", "relx", "honey", "zoetis", "fiserv", "lpl", "piper28")),
        ],
        faqs=[
            ("Is it bad to have no internship junior year?", "It hurts, mostly because you start senior fall without a return offer. It does not lock you out. NACE's 2025 survey shows students with no internship still averaged 77 job offers per 100 students, against 85 for those with a paid one."),
            ("Can I get a finance job with no internship at all?", f"Yes. Rotational and corporate finance programs are the realistic door. Fiserv's 2027 program asks for 0 to 2 years of experience and a 3.5 GPA. Investment banking is much harder. See {a('finance-jobs-without-internship', 'finance jobs without an internship')} for where to aim."),
            ("What should I put on my resume instead?", "Your paid job with numbers in it (cash handled, people trained, errors found), one finance project with a link, and a leadership role. Do not list a job simulation as an internship."),
            ("Should I do an unpaid internship so I have something?", "Only if it teaches you, has a named supervisor and you can afford it. Otherwise a paid job plus your own project tells a better story and pays rent."),
            ("Is the advice on Reddit about this right?", "Treat it as stories, not data. People post when things go very well or very badly. Use the survey numbers for the odds and Reddit for ideas on what to try."),
        ],
        related=["junior-year-finance-internships", "finance-jobs-without-internship", "off-cycle-finance-internships", "finance-rotational-programs", "search-fund-internship", "behavioral-interview-questions-finance", "finance-internship-after-graduation", "no-return-offer-finance"],
        cta=("Practice \"why no internship?\" and every other interview question out loud, free.", "Start interview practice", "#interview"),
    ),

    # ================================================================== 5. remote
    dict(
        slug="remote-finance-internships", parent=PILLAR,
        h1="Remote finance internships: which ones are real",
        title="Remote Finance Internships for 2027: What's Real | M&A Prep",
        desc="Remote finance internships for 2027 that are real, with pay and dates, how to spot a scam in five minutes, and why a job simulation is not an internship.",
        short="Remote finance internships are real but scarce, and most are in corporate finance rather than banking. Two we found for summer 2027: OpenSesame pays $20 an hour and closes February 14, and CareSource lists $41,200 to $66,000 annualized. A free online simulation is not an internship. Any \"job\" that asks you for money is a scam.",
        lede=["Three different things get called remote finance internships: paid jobs you do from home, free practice tasks with a certificate, and scams. They look alike in a search result. This page sorts them.",
              f"One uncomfortable truth first. Many finance teams want interns in the room, and some say so. {x('greenb', 'Greenberg Advisors')} writes \"not remote\" right in its posting. Treat remote as one part of your search, not all of it."],
        sections=[
            ("Real, practice or scam: how to tell",
             tbl(["", "Real remote internship", "Job simulation", "Scam"], [
                 ["Who pays", "They pay you, on a schedule", "Nobody. It is free", "You pay, or you move money for them"],
                 ["Hiring steps", "Application, live interview, written offer", "None. You just start", "Hired by text in a day"],
                 ["Supervisor", "A named person with a work email", "None", "A first name on a chat app"],
                 ["Length", "Weeks or months", "3 to 5 hours", "\"Start today, laptop check on the way\""],
                 ["On your resume", "Experience", "Projects or certificates", "Nowhere. Report it"]])),
            ("Remote finance internships we found for 2027",
             tbl(["Employer and team", "Dates", "Pay", "Who and when"], [
                 [x("opens", "OpenSesame, accounting and finance"), "June 17 to August 28", "$20/hr", "Current students or graduates of the past 12 months. Closes February 14"],
                 [x("caresource", "CareSource, finance and analytics"), "12 weeks, summer", "$41,200 to $66,000 annualized, about $20 to $32/hr", "Rising juniors and seniors, or graduated in the past six months"],
                 [x("amgen", "Amgen, finance and accounting co-op"), "May to November, 20 hours a week", "$28.87/hr", "18 or older, one year of college done, 3.0 GPA. No deadline"],
                 [x("endeav", "Endeavour, FP&amp;A"), "Summer", "See posting", "Rising seniors, class of 2028"],
                 [x("allstate", "Allstate, finance"), "12 weeks, summer", "See posting", "You must live in Illinois or Texas"],
                 [x("globe", "Globe Life, investments"), "Titled spring 2027, but the text also describes June 7 to August 13. Ask which", "See posting", "20 hours a week, 3.0 GPA, juniors and seniors preferred"],
                 [x("stout", "Stout, ESOP valuation") + " (copy)", "January to April 30", "$20 to $40/hr", "15 to 30 hours a week, 3.0 GPA"],
                 [x("labcorp", "Labcorp, financial analytics") + " (copy)", "11 weeks, summer", "$20 to $25/hr", "See posting"],
                 [x("deltek", "Deltek, strategic finance") + " (copy)", "Summer", "$20 to $22/hr", "See posting"]])
             + p("Read the location line twice. \"Remote\" often means remote inside certain states, as with Allstate. " + COPY)),
            ("Small firms and search funds: the remote back door",
             p(f"Tiny investing firms use remote students to find companies and call owners. It is real work, close to what a private equity analyst does early on. The pay is where it gets uneven.")
             + tbl(["Firm", "Format", "Pay"], [
                 [x("grey", "Greymont Advisors"), "14 weeks, fully remote, spring 2027 (already filled)", "Class credit plus a bonus, not hourly"],
                 [x("mirante", "Mirante Partners") + " (copy)", "Part-time sourcing, apply by February 13", "Not stated. Ask"],
                 [x("nflu", "Nfluence Partners") + " (copy, expired)", "20 hours a week, spring 2027, 3.5 GPA", "Unpaid"]])
             + p(f"The {a('search-fund-internship', 'search fund internship guide')} explains how to find these and what good ones look like. An unpaid role at a for-profit firm should be mainly for your benefit under the {x('dol', 'Labor Department test')}. If you are 20 hours a week into cold emails with no teaching, you are cheap labor.")),
            ("Job simulations: useful, just not jobs",
             tbl(["Simulation", "Time", "What you practice"], [
                 [x("fbofa", "Bank of America, investment banking"), "4 to 5 hours", "Core banking tasks"],
                 [x("fbofast", "Bank of America, sales and trading"), "3 to 4 hours", "Markets tasks"],
                 [x("fjpm", "JPMorganChase, investment banking") + " (copy)", "3 to 4 hours", "No application, certificate at the end"]])
             + p(f"{x('forage', 'Forage')} hosts them free. {x('jpmsim', 'JPMorganChase says')} they are optional and do not affect hiring, so do one or two for yourself, not to impress anyone.",
                 "<b>Resume line that is honest:</b> \"Investment banking job simulation (Forage), 2026. Self-paced, about 4 hours.\" Put it under Projects. Calling it \"Intern, Bank of America\" is a lie that takes a recruiter ten seconds to catch.")),
            ("The five-minute scam check",
             p(f"The {x('ftc', 'Federal Trade Commission')} is blunt about this: honest employers never ask you to pay to get a job.")
             + ol("Search the company name with the words \"scam\", \"review\" and \"complaint\".",
                  "Find the same job on the company's own careers page. Not there? Email the company and ask.",
                  "Look at the sender's address. A free email account is a bad sign for a finance firm.",
                  "Stop if they send a check and ask you to send part of it back, or to buy gift cards. The check is fake.",
                  "Stop if they charge for training, a starter kit or a certificate.",
                  "Refuse any job that is receiving and reshipping packages.")
             + p(f"Not every bad listing is a crime. One board we checked shows {x('demo', 'a remote summer 2027 analyst listing')} that its own page labels a demo job. You could spend an hour applying to nobody. Report real scams at ReportFraud.ftc.gov and to your state attorney general. If you are under 18, have a parent on any call with someone you have not met.")),
            ("Ask this before you say yes",
             mail("Questions before I accept", "Hi Dana,\nThank you for the offer. I'm excited about it. Before I sign, could you confirm a few things in writing?\n1. Who will I report to, and how often will we talk live?\n2. What is the hourly rate, and am I an employee (W-2) or a contractor (1099)?\n3. Which hours do I need to be online, and in which time zone?\n4. Which states can I work from?\n5. Will I use a company laptop or my own?\nThanks again,\nSam")
             + p("Example names. A real employer will answer. A fake one will tell you to hurry.")),
            ("Pay and tax basics",
             ul(f"Being a student does not make you exempt from federal income tax. You fill in a W-4, and you may get withheld tax back by filing a return. ({x('irsw4', 'IRS')})",
                f"Employees get a W-2 by January 31. Contractors cover their own income tax plus Social Security and Medicare taxes. ({x('irssum', 'IRS')})",
                "So $20 an hour as a contractor is worth less than $20 an hour as an employee. Ask for more, or ask to be an employee.")
             + p("This is general information, not tax advice.")),
            ("Who has a real shot, by year",
             tbl(["Year", "Honest odds", "Best move"], [
                 ["17 to 18, high school senior", "Low. Amgen, for one, requires you to be 18 with a year of college", "Simulations, a local paid job, a finance club"],
                 ["18, freshman", "Low to fair", "Amgen fits if you finish freshman year first. Most others want older students"],
                 ["19, sophomore", "Fair", "CareSource takes rising juniors. OpenSesame takes any current student"],
                 ["<b>20, junior</b>", "Best. Most postings are written for you", "Apply to every one in the table you qualify for, then add in-person roles within an hour of home. Two remote offers are rare. One remote and one local is realistic"],
                 ["<b>21, senior</b>", "Good, if they take graduates", f"OpenSesame allows 12 months after graduation, CareSource six. Use one as a bridge while you apply for full-time work, and see {a('finance-internship-after-graduation', 'internships after graduation')}"]])
             + p(f"For in-person openings with close dates, use {a('junior-year-finance-internships', 'the summer 2027 list')}. To hear about new ones first, set {ALERTS}.")),
            ("Sources", srcs("opens", "caresource", "amgen", "endeav", "allstate", "globe", "stout", "labcorp", "deltek", "greenb", "grey", "mirante", "nflu", "dol", "forage", "fbofa", "fbofast", "fjpm", "jpmsim", "ftc", "demo", "irsw4", "irssum")),
        ],
        faqs=[
            ("Are remote finance internships legit?", "Many are. Look for a posting on the company's own site, a live interview, a named manager and pay in writing. If they ask you for money or send you a check to deposit, walk away."),
            ("Do investment banks offer remote internships?", "We did not find a large bank posting a remote internship for summer 2027. Remote banking work is mostly at small advisory firms, often part-time and sometimes unpaid."),
            ("How much do remote finance internships pay?", "In the postings we read for 2027, hourly pay ran from $20 to $40. Several small investing firms paid credit, a bonus or nothing."),
            ("Is Forage an internship?", "No. Forage hosts free, self-paced job simulations that take a few hours. They are good practice and belong under projects on your resume."),
            ("Will a remote internship look worse on my resume?", "The resume line is the same: employer, title, dates, results. Few recruiters will ask where you sat. Many will ask what you did, so finish something you can describe."),
        ],
        related=["search-fund-internship", "corporate-finance-internship", "accounting-internship", "junior-year-finance-internships", "off-cycle-finance-internships", "high-school-finance-internships", "finance-internship-resume", PILLAR],
        cta=("See open finance internships and filter for the ones that fit you, free.", "See open internships", "#recruit"),
    ),

    # ================================================================== 6. off-cycle
    dict(
        slug="off-cycle-finance-internships", parent=PILLAR,
        h1="Off-cycle finance internships: spring, fall and after graduation",
        title="Off-Cycle Finance Internships: Spring and Fall 2027 | M&A Prep",
        desc="Off-cycle finance internships for spring and fall 2027: open roles with pay and dates, gap semester math, and what still works after you graduate.",
        short="Off-cycle finance internships run outside June to August: spring, fall, a gap semester or after graduation. For 2027 we found roles paying from $15 to $40 an hour, including a January start at Assurant in New York, a July to December co-op at FedEx and a September internship at Ardian that takes May 2027 graduates.",
        lede=["Summer gets all the attention. Off-cycle finance internships exist because work does not stop in September. A small bank that loses an analyst in October needs help in October.",
              f"They suit three people: the student who missed summer, the student who can work part-time near campus, and the graduate who needs one more line before a full-time job. On December 22, 2026 {x('inroff', 'one tracker')} showed 287 of 302 US companies with off-cycle finance roles still open."],
        sections=[
            ("The off-cycle calendar",
             tbl(["Season", "Usual dates", "When to apply", "Best for"], [
                 ["Spring", "January or February to April or May", "November and December is best, says Olsen Palmer. Small firms can go later", "Part-time near campus"],
                 ["Long co-op", "May or July to December", "Fall and winter before", "Students who can skip fall classes"],
                 ["Fall", "September to December", "Early. Ardian posted in November, FedEx in December", "New graduates, gap semesters"],
                 ["Any time", "When someone quits or a deal lands", "Email first, no posting needed", "Boutiques and search funds"]])
             + p("Dates come from the postings below. There is no single industry calendar, which is the whole point.")),
            ("Spring 2027: starts within weeks",
             tbl(["Role", "Where", "Pay", "Notes"], [
                 [x("assurant", "Assurant, investments co-op"), "New York area, two office days", "$25/hr", "January start, six months. Graduating December 2027 to June 2029"],
                 [x("uhaul", "U-Haul, financial analysis"), "Phoenix, on site", "$17/hr", "February 1 to April 30"],
                 [x("willis", "Willis Johnson, wealth management"), "Houston", "$18/hr, $21 for graduates", "Juniors, seniors and recent graduates, 3.2 GPA"],
                 [x("greenb", "Greenberg Advisors, M&amp;A"), "Rockville, MD, on site", "$16/hr after about six unpaid training weeks", "All class years. Send a cover letter, resume and one or two PowerPoint samples"],
                 [x("copper", "Copper Run Capital, buy-side M&amp;A") + " (copy)", "Columbus, OH", "From $15/hr", "Must be enrolled. Juniors and seniors preferred"],
                 [x("olsen", "Olsen Palmer, bank M&amp;A") + " (copy)", "Washington, DC", "Paid", "Sophomores to seniors. Runs fall, spring and summer"],
                 [x("anima", "Anima Capital, private markets") + " (copy)", "New York, about five hours a week", "$21/hr", "Closes January 16. US citizens only"],
                 [x("stout", "Stout, ESOP valuation") + " (copy)", "Remote", "$20 to $40/hr", "January to April 30, 15 to 30 hours a week"]])
             + p(COPY + f" More work-from-home roles are in {a('remote-finance-internships', 'remote finance internships')}.")),
            ("Longer co-ops and fall 2027",
             tbl(["Role", "Dates", "Pay", "Who qualifies"], [
                 [x("lennox", "Lennox, treasury, Richardson, TX"), "Late April or May through summer, may run into fall", "$19.80 to $22/hr", "Juniors graduating fall 2027 or spring 2028. At least 10 hours a week"],
                 [x("amgen", "Amgen, finance and accounting, remote"), "May to November, 20 hours a week", "$28.87/hr", "One year of college done"],
                 [x("fedex", "FedEx, tax, Memphis area"), "July 18 to December 31, full-time", "$25/hr, plus $2,000 if you move over 50 miles", "Students or graduates of the past six months, 3.0 GPA. Hybrid, so you must live within 50 miles"],
                 [x("ardian", "Ardian, private equity secondaries, New York"), "September to the end of December", "Not shown", "May 2027 graduates, or students free to work full-time"],
                 [x("geaero", "GE Aerospace, finance, Cincinnati"), "Fall 2027, 10-week project", "From $18.25/hr, rises by class year", "Graduating August 2028 to June 2030, 3.0 GPA"]])
             + p(f"Larger banks have a few too. {x('msapp', 'Morgan Stanley')} lets one person apply to three off-cycle programs on top of three summer and three full-time ones.")),
            ("Is a gap semester worth it? Run the numbers",
             problem("Example: take fall off for the FedEx co-op",
                     "Pay is from the posting. Rent is a made-up $900 a month for five and a half months. Is it worth it in cash terms?",
                     [("Weeks worked", "July 18 to December 31 = 167 days / 7", "23.9 weeks"),
                      ("Hours", "167 / 7 x 40", "954"),
                      ("Gross pay", "954 x $25", "$23,850"),
                      ("Rent", "5.5 x $900", "$4,950"),
                      ("Left before tax and food", "$23,850 - $4,950", "$18,900")],
                     "The cash works. Now weigh the hidden costs: you may graduate a semester later, start your full-time salary later, and change your aid or housing. A gap semester makes sense when the job is closer to what you want than any summer you could still get.")
             + p("Before you say yes, get three answers in writing: does your college let you stay enrolled or take leave, what happens to scholarships and loans, and, if you are an international student, what your international office allows.")),
            ("Who should go off-cycle, ages 17 to 22",
             ul("<b>17 to 18.</b> Mostly not yet. Greenberg says all class years can apply, so a freshman near Rockville could try. Others should build grades first.",
                f"<b>19, sophomore.</b> A spring job near campus is a smart quiet move while you apply for {a('sophomore-finance-internships', 'summer 2028')}. Olsen Palmer and Assurant both take your class, and GE Aerospace wants you for fall.",
                "<b>20, junior, no summer offer.</b> Run two searches at once. Summer 2027 first, then a co-op that starts in May (Lennox, Amgen) as your backup. A co-op that runs into fall also overlaps with full-time hiring season, so you are inside a finance team when jobs get posted.",
                "<b>20 or 21, junior with a summer offer.</b> A spring role is a warm-up. Ten hours a week at a boutique means you arrive in June knowing how to format a page. Check that your summer employer has no rule against it.",
                f"<b>21, senior, no full-time offer.</b> Off-cycle is your bridge. Apply for full-time jobs and for internships that take new graduates in the same week. Ardian, FedEx and Willis Johnson all do. Start with {a('no-return-offer-finance', 'no return offer')} if a summer did not convert.",
                f"<b>22, already graduated.</b> Watch the wording. \"Currently enrolled\" rules you out. \"Recent graduate\" or \"within six months\" does not. Six months goes fast, so apply before you walk. {a('finance-internship-after-graduation', 'Full guide here')}.")),
            ("How to ask for a role that is not posted",
             mail("Part-time help this spring, 15 hours a week", "Hi Mr. Osei,\nI'm a junior at [college], 20 minutes from your office. I saw that your firm advised on [deal] last month.\nIf your team is short on hands this spring, I can work 15 hours a week, Tuesdays and Thursdays plus Friday mornings, from January 19 to May 7. I can build buyer lists, clean up company profiles and check numbers. A one-page sample is attached.\nWould a 10-minute call this week be useful?\nThank you,\n[Name]")
             + p("Example only. Three things make it work: exact hours, exact dates, and a sample they can judge in a minute. Send it to 25 small firms within driving distance. If you are under 18, copy a parent or teacher and meet only at the office."),
             ),
            ("Questions they will ask you",
             qa([("\"Why are you looking off-cycle?\"", "<b>Example:</b> \"I started recruiting late and missed summer. I would rather learn now than wait. I have 15 hours a week and I live close by.\" Short and true beats clever."),
                 ("\"Can you handle this with classes?\"", "<b>Example:</b> \"I have four classes, all Monday and Wednesday. Tuesday and Thursday are yours. In finals week, May 3 to 7, I would need to drop to five hours.\" Naming the hard week makes people trust the rest."),
                 ("\"What happens when the term ends?\"", "<b>Example:</b> \"I would like to stay through summer if the work is there. If not, you will have a clean handoff file.\" Greenberg says outright that it prefers interns who stay for more than one season, and others think it.")])
             + p(f"Next, drill the technical side with {a('finance-internship-interview-questions', 'finance internship interview questions')}. For new roles as they appear, turn on {ALERTS}.")),
            ("Sources", srcs("inroff", "assurant", "uhaul", "willis", "greenb", "copper", "olsen", "anima", "stout", "lennox", "amgen", "fedex", "ardian", "geaero", "msapp")),
        ],
        faqs=[
            ("What is an off-cycle internship in finance?", "Any internship outside the normal June to August window. It can be part-time in spring, full-time in fall, or a six-month co-op. The work is the same as a summer role, usually with fewer interns around you."),
            ("Do off-cycle internships lead to full-time offers?", "Sometimes. We found no public conversion rate for off-cycle interns alone, so ask the firm directly: how many of your last five interns were hired? A clear answer tells you a lot."),
            ("Is it too late for a spring 2027 internship?", "No, but move this week. Several spring roles start in January or February and were still posted in December. Small firms can say yes in days."),
            ("When do I apply for fall 2027?", "Now through late summer. FedEx and Ardian posted fall roles in late 2026, and Ardian's starts in September 2027. Smaller firms often wait until July or August."),
            ("Can I do an internship after I graduate?", "Yes, if the posting allows it. FedEx takes people up to six months after graduation, and Ardian names May 2027 graduates. Skip any posting that says you must be enrolled."),
        ],
        related=["finance-internship-after-graduation", "no-internship-junior-year-finance", "junior-year-finance-internships", "no-return-offer-finance", "search-fund-internship", "investment-banking-internship", "full-time-investment-banking-recruiting", PILLAR],
        cta=("Off-cycle roles go to people who ask. Practice the coffee chat first, free.", "Practice a coffee chat", "#coffee"),
    ),
]

#!/usr/bin/env python3
"""Buy side firm internship guides, set 3 (Dec 22, 2026).

Bain Capital, Carlyle, Ares, Blue Owl, Vanguard, T. Rowe Price, PIMCO, State Street.
Every date, pay figure and rule comes from a source listed at the bottom of its page.
Weekly pay is our own math (annual / 52, or hourly x 40). Worked problems are made up and labeled.
Built by career_build.py together with the other internship pages.
"""
from careerkit import a, card, mail, ol, openings, p, problem, qa, script_block, sources, tbl, ul


def ext(src, text):
    """Link to a firm's own job posting from a source tuple."""
    return f'<a href="{src[1]}" rel="noopener">{text}</a>'

SIFT = ("Sifter, list of open finance roles (December 21, 2026)", "https://github.com/sifterfinance/finance-internships")

# ---- Bain Capital
BCWD = "https://baincapital.wd1.myworkdayjobs.com/en-US/External_Public/job/"
BC_PE = ("Bain Capital, 2028 Summer Analyst, Path into Private Equity", BCWD + "XMLNAME-2028-Summer-Analyst--Path-into-Private-Equity_REQ_108451-1")
BC_CR = ("Bain Capital, 2028 Credit Summer Analyst", BCWD + "XMLNAME-2028-Credit-Summer-Analyst_REQ_108450")
BC_SS = ("Bain Capital, 2028 Special Situations Summer Analyst", BCWD + "XMLNAME-2028-Special-Situations-Summer-Analyst_REQ_108440")
BC_RE = ("Bain Capital, 2028 Real Estate Summer Analyst", BCWD + "XMLNAME-2028-Real-Estate-Summer-Analyst_REQ_108454")
BC_BD = ("Bain Capital job board", "https://baincapital.wd1.myworkdayjobs.com/External_Public")
BC_27 = ("Bain Capital on LinkedIn, 2027 programs live (January 2, 2026)", "https://www.linkedin.com/feed/update/urn:li:activity:7412904135227772929")
BC_IT = ("Built In, Investors of Tomorrow posting copy", "https://builtin.com/job/bain-capital-investors-tomorrow-november-december-2026/11394613")
BC_EX = ("Extern, Bain Capital internship guide", "https://www.extern.com/post/bain-capital-internship-guide")
BC_CO = ("Bain & Company, global affiliations", "https://www.bain.com/about/global-affiliations/")
BC_AB = ("Bain Capital, about us", "https://www.baincapital.com/about-us")

# ---- Carlyle
CG_BD = ("Carlyle job board", "https://carlyle.wd1.myworkdayjobs.com/Carlyle")
CG_CS = ("Simplify, Client Solutions Group Intern posting copy", "https://simplify.jobs/p/ec88276a-5f25-4fa6-b066-98f10336fb3f/Client-Solutions-Group-Intern")
CG_JB = ("Jorb, Carlyle posting record", "https://www.jorb.ai/firms/carlyle")
CG_IR = ("Out for Undergrad, 2025 Global Private Equity Investor Relations Summer Analyst", "https://careers.outforundergrad.org/companies/the-carlyle-group/jobs/40433508-2025-global-private-equity-investor-relations-summer-analyst")
CG_GC = ("SPARC, 2024 Summer Analyst, Global Credit posting copy", "https://sparc.world/jobs/64591517535e757e284e55a2")
CG_FI = ("Carlyle, our firm", "https://www.carlyle.com/our-firm")
CG_DL = ("Carlyle, 2-Year Associate, Direct Lending (Summer 2027)", "https://carlyle.wd1.myworkdayjobs.com/en-US/Carlyle/job/XMLNAME-2-Year-Associate--Direct-Lending--Summer-2027-_R-00343")
CG_UI = ("Useintervyo, Carlyle application and interview reports", "https://www.useintervyo.com/firms/carlyle/application")

# ---- Ares
AR_28 = ("Ares, 2028 Summer Intern posting (R8842)", "https://aresmgmt.wd1.myworkdayjobs.com/en-US/External/job/XMLNAME-2028-Summer-Intern_R8842")
AR_EC = ("Ares, early careers and FAQ", "https://www.ares.com/careers/early-careers")
AR_A = ("Built In, Ares 2027 Summer Intern, first window", "https://builtin.com/job/2027-summer-intern/8090426")
AR_B = ("Built In, Ares 2027 Summer Intern, second window", "https://builtin.com/job/2027-summer-intern/8605419")
AR_C = ("Built In NYC, Ares 2026 Summer Intern, late window", "https://www.builtinnyc.com/job/2026-summer-intern/7084231")
AR_M = ("Ares, 2027 Marketing Summer Intern", "https://aresmgmt.wd1.myworkdayjobs.com/en-US/External/job/New-York-NY/XMLNAME-2027-Marketing-Summer-Intern_R8949")
AR_BD = ("Ares job board", "https://aresmgmt.wd1.myworkdayjobs.com/External")

# ---- Blue Owl
BO_AC = ("Blue Owl, Alternative Credit Intern, Summer 2028", "https://blueowl.wd1.myworkdayjobs.com/en-US/blue_owl_private/job/Alternative-Credit-Intern---Summer-2028_R-102509")
BO_PB = ("Blue Owl, second job board", "https://blueowl.wd1.myworkdayjobs.com/blue_owl_private")
BO_MB = ("Blue Owl, main job board", "https://blueowl.wd1.myworkdayjobs.com/blueowl")
BO_GP = ("BeBee, Blue Owl Credit Intern summer 2027 copy", "https://bebee.com/us/jobs/credit-intern-summer-2027-on-site-wgaesf-new-york--lensa-7428_5b5e603e488f0fcea2b8c1fd53e833a4802b648810880b367cf8b17ecdae4189")
BO_IC = ("The Big Job Site, Summer 2027 Institutional Capital internship copy", "https://us.thebigjobsite.com/details/A8C36C36607DC044B7EE032D8A02F8A8/summer-2027--institutional-capital-internship")
BO_EX = ("Extern, Blue Owl internship guide", "https://www.extern.com/post/blue-owl-internship-guide")
BO_SH = ("BeBee, Fall 2026 Seton Hall intern posting copy", "https://bebee.com/us/jobs/fall-2026-intern-seton-hall-university-blue-owl-capital-holdings-short-hills--ss-us-j5pmka")
BO_VC = ("Blue Owl, Value Creation Group analyst program", "https://blueowl.wd1.myworkdayjobs.com/en-US/blueowl/job/GP-Strategic-Capital--Value-Creation-Group---Analyst_R-102423")

# ---- Vanguard
VGW = "https://vanguard.wd5.myworkdayjobs.com/en-US/"
VG_ST = ("Vanguard, student programs", "https://www.vanguardjobs.com/students/")
VG_EC = ("Vanguard, early career programs", "https://www.vanguardjobs.com/early-career/")
VG_IM = ("Built In, College to Corporate Investment Management Intern copy", "https://builtin.com/job/college-corporate-investment-management-intern/9558142")
VG_PM = ("Vanguard, College to Corporate Technical Product Manager", VGW + "vanguard_external/job/College-to-Corporate-IT-Internship---Technical-Product-Manager_181969")
VG_AD = ("Vanguard, College to Corporate Advice", VGW + "contractors_restricted/job/College-to-Corporate---Advice_177482")
VG_IS = ("Vanguard, College to Corporate Investment Systems", VGW + "vanguard_external/job/College-to-Corporate-IT-Internship-Investment-Systems--PA-_182782")
VG_IN = ("Internships.com, Vanguard listings", "https://www.internships.com/c/vanguard")
VG_FI = ("Extern, summer 2027 finance internship guide", "https://www.extern.com/post/finance-internships-summer-2027-guide")
VG_BL = ("UNC Charlotte, Vanguard Business Leadership internship copy", "https://hireaniner.charlotte.edu/jobs/9bb6689a70fb2ebf086841bec8cc9721")
VG_CR = ("Vanguard, Client Relationship Associate", VGW + "vanguard_external/job/Client-Relationship-Associate_182668")
VG_RA = ("Vanguard, College to Corporate Risk and Security Analyst, Charlotte", VGW + "vanguard_external/job/Charlotte-NC/College-to-Corporate-IT-Internship---Risk---Security---Analyst---NC-_181764")
VG_RE = ("Vanguard, College to Corporate Risk and Security Engineer, Dallas", VGW + "vanguard_external/job/DallasFt-Worth-TX/College-to-Corporate-IT-Internship---Risk---Security---Engineer_181851")
VG_AP = ("Vanguard, College to Corporate Application Development, Charlotte", VGW + "vanguard_external/job/Charlotte-NC/College-to-Corporate-IT-Internship-Application-Development--NC-_182781")
VG_TO = ("Vanguard, College to Corporate Technology Operations, Malvern", VGW + "vanguard_external/job/Malvern-PA/College-to-Corporate-IT-Internship---Technology-Operations--PA-_181788")
VG_TR = ("Vanguard, Technology Leadership Program, Risk and Security Analyst, Charlotte", VGW + "vanguard_external/job/Charlotte-NC/Technology-Leadership-Program---Risk---Security-Analyst--NC-_181760")
VG_TD = ("Vanguard, Technology Leadership Program, Data Analyst, Malvern", VGW + "vanguard_external/job/Malvern-PA/Technology-Leadership-Program---Data---Analytics--Analyst----PA_180088-1")
VG_CO = ("Vanguard, 2027 spring and summer co-op, Malvern", VGW + "vanguard_external/job/XMLNAME-2027-Spring-Summer-Co-op-Opportunities---Malvern-Philly_182371-1")
VG_EX = ("Extern, Vanguard internship guide", "https://www.extern.com/post/vanguard-internship-guide")

# ---- T. Rowe Price
TRJ = "https://troweprice.gr8people.com/jobs"
TR_BD = ("T. Rowe Price, US job list", TRJ)
TR_CS = ("T. Rowe Price, 2027 Client Services", TRJ + "/21957/2027-client-services-internship-program")
TR_FA = ("T. Rowe Price, 2027 Fund Accounting", TRJ + "/21964/2027-fund-accounting-internship-program")
TR_IO = ("T. Rowe Price, 2027 Investment Operations", TRJ + "/21963/2027-investment-operations-internship-program")
TR_GP = ("T. Rowe Price, 2027 Global Product", TRJ + "/21958/2027-global-product-internship-program")
TR_CT = ("T. Rowe Price, 2027 Controllers and Global Tax", TRJ + "/21961/2027-controllers-global-tax-group-internship-program")
TR_BE = ("T. Rowe Price, 2027 Business Enablement", TRJ + "/21960/2027-business-enablement-internship-program")
TR_PR = ("T. Rowe Price, 2027 Procurement", TRJ + "/21959/2027-procurement-internship-program")
TR_QE = ("T. Rowe Price, 2027 Quantitative Equity Investing", TRJ + "/21956/2027-quantitative-equity-investing-internship-program")
TR_ER = ("NewGrad, Equity Research Internship, Summer 2027 copy", "https://newgrad.ai/jobs/equity-research-internship-opportunity-summer-2027-0b179eab")
TR_TK = ("The Trackr, T. Rowe Price Equity Research dates", "https://app.the-trackr.com/programme/dyyvr1f6fj/equity-research-internship-summer-2027")
TR_IP = ("T. Rowe Price, internships page", "https://www.troweprice.com/en/us/careers/career-pathways/internships")
TR_AS = ("Jobs Every Hour, Associate Sales Consultant copy", "https://jobseveryhour.com/job/associate-sales-consultant-december-2026-spring-2027-graduat-t-rowe-price/")
TR_AC = ("Provieo, Associate Sales Consultant (marked closed)", "https://www.provieo.com/briefs/t-rowe-price-associate-sales-consultant")
TR_RD = ("Inroad, T. Rowe Price open roles", "https://www.the-inroad.com/companies/t-rowe-price")

# ---- PIMCO
PMW = "https://pimco.wd1.myworkdayjobs.com/en-US/pimco-careers/job/XMLNAME-2027-Summer-Intern---"
PM_TA = ("PIMCO, 2027 Trading Analyst", PMW + "Trading-Analyst--US_R106763")
PM_CM = ("PIMCO, 2027 Client Management Account Analyst", PMW + "Client-Management-Account-Analyst--US_R106624")
PM_SE = ("PIMCO, 2027 Technology Analyst, Software Engineering", PMW + "Technology-Analyst--Software-Engineering_R106745")
PM_TS = ("PIMCO, 2027 Trade Support Analyst", PMW + "Trade-Support-Analyst_R106744")
PM_PS = ("Internships.com, PIMCO Private Strategies Analyst copy", "https://www.internships.com/posting/2027-summer-intern-private-strategies-analyst-us-residential-mortgages-npb-pimco-1078922670")
PM_BN = ("Bandana, PIMCO Private Strategies Analyst copy", "https://bandana.com/jobs/83ed229a-1c69-4000-a3cd-4bed76529d6d")
PM_ST = ("Hiring Cafe, PIMCO Product Strategy Analyst copy", "https://hiringcafe.com/job/2027-summer-intern-product-strategy-analyst-us-pimco-newport-beach-a1kxkvu939drntel")
PM_BD = ("Diversity Jobs, PIMCO Business Development Support copy (expired)", "https://diversityjobs.com/career/17990431/2027-Summer-Intern-Business-Development-Support-Analyst-Us-California-Newport-Beach")
PM_GW = ("Meterwork, PIMCO Strategic Accounts Analyst copy", "https://meterwork.com/job/2027-summer-intern-global-wealth-management-strategic-accounts-analyst-us_at_pimco_VF4WJ")
PM_IN = ("PIMCO, internships", "https://www.pimco.com/us/en/about-us/careers/students/internships")
PM_PP = ("PIMCO Prep", "https://www.pimco.com/us/en/about-us/careers/students/pimco-prep")
PM_FT = ("PIMCO, full-time opportunities", "https://www.pimco.com/us/en/about-us/careers/students/full-time-opportunities")
PM_JB = ("Jorb, PIMCO posting record", "https://www.jorb.ai/firms/pimco")
PM_RD = ("Inroad, PIMCO summer internship 2027", "https://www.the-inroad.com/companies/pimco/summer-internship/2027")

# ---- State Street
SSW = "https://statestreet.wd1.myworkdayjobs.com/en-US/Global/job/"
SS_AL = ("State Street, Alpha Summer Internship 2027", SSW + "State-Street-Alpha---Summer-Internship-2027_R-802438")
SS_DI = ("State Street, Data Intelligence Summer Internship 2027", "https://careers.statestreet.com/global/en/job/STSTGLOBALR802496EXTERNALENGLOBAL/State-Street-Product-Team-Data-Intelligence-Summer-Internship-2027")
SS_AI = ("Sifter, State Street AI Risk Governance internship", "https://sifter.finance/jobs/role/state-street-state-street-enterprise-risk-management-ai-risk-governance-summer-inte-cc5ff68c")
SS_CR = ("State Street, Sales Enablement internship, Charles River", SSW + "Sales-Enablement--Summer-internship---CRD_R-802510")
SS_PJ = ("State Street, Project Manager internship, Charles River", SSW + "Burlington-Massachusetts/Project-Manager---Summer-Internship-CRD_R-802513")
SS_IX = ("State Street, Index Strategy Analyst internship", SSW + "State-Street-Investment-Management---Index-Strategy-Analyst---2027-Summer-Internship_R-800658")
SS_DE = ("State Street, Data Engineering and Product intern, January to June 2027", SSW + "Data-Engineering---Product--Technology-Intern---Full-time-Internship--Jan---June-2027-_R-801276")
SS_FS = ("State Street, Full Stack Development intern, January to June 2027", "https://statestreet.wd1.myworkdayjobs.com/global/job/full-stack-development-intern--full-time-internship--jan---june-2027-_r-801232")
SS_LS = ("Litespace, State Street internship log", "https://www.litespace.io/internships/companies/state-street")
SS_RD = ("Inroad, State Street open roles and stages", "https://www.the-inroad.com/companies/state-street")
SS_EC = ("State Street, early careers", "https://careers.statestreet.com/global/en/state-street-early-careers")
SS_PD = ("State Street, Alpha Professional Development Program 2027", "https://statestreet.wd1.myworkdayjobs.com/en-US/Global/job/Boston-Massachusetts/XMLNAME--Alpha-Professional-Development-Program-2027_R-799663")
SS_PL = ("LinkedIn, Alpha Professional Development Program, September deadline", "https://www.linkedin.com/feed/update/urn:li:activity:7505729165736718337")
SS_WE = ("State Street, US Wealth 2027 Summer Internship", SSW + "State-Street-Investment-Management---US-Wealth---2027-Summer-Internship_R-800715")
SS_JB = ("Jorb, State Street posting record", "https://www.jorb.ai/firms/state-street")

GUIDES = [
    # ------------------------------------------------------------------ 1. Bain Capital
    dict(
        slug="bain-capital-internship", parent="private-equity-internship",
        h1="Bain Capital internship: four summer 2028 jobs, one test, and sophomores only",
        title="Bain Capital Internship: Summer 2028 Pay and Process | M&A Prep",
        desc="Bain Capital opened four summer 2028 internships in November 2026, all in Boston at $2,100 a week. Who can apply, the 12-minute test, and options for juniors.",
        short="The Bain Capital internship for summer 2028 is open now. Four 10-week jobs in Boston went up on November 20 to 23, 2026, each paying about $2,100 a week. Three ask for current sophomores. No closing date is printed, so apply early. Summer 2027 is closed.",
        lede=["First, the name. The Bain Capital internship is at an investment firm. It is not Bain & Company, the consulting firm. Bain & Company's own site calls Bain Capital a separate company that shares no management or information with it. The applications and interviews are different too.",
              f"Second, the timing. Bain Capital hires for the summer after junior year while you are still a sophomore, about 18 months ahead. If you are a junior, you missed this door. The junior section below shows which ones are left. For the consulting firm, see {a('bain-internship', 'the Bain & Company guide')}."],
        sections=[
            ("The four summer 2028 jobs side by side",
             tbl(["Track", "Who it asks for", "What you would do", "Posted"], [
                 ["Path into Private Equity", "Current sophomores", "Work with the North America private equity team after a week of training", "Nov 23, 2026"],
                 ["Credit", "Current sophomores, any major, GPA 3.6 or higher", "Lending and bond research, and a seat in Credit Committee meetings", "Nov 20, 2026"],
                 ["Special Situations", "Current sophomores, any major, GPA 3.6 or higher", "Company research, tracking relative value, buy, sell or hold calls", "Nov 20, 2026"],
                 ["Real Estate", "Strong academic record. The posting names no class year", "Real estate investing work with the Boston team", "Nov 20, 2026"],
             ])
             + p("All four are 10 weeks, start in June 2028, sit in Boston, and list an expected weekly base salary of $2,100. That is $21,000 for the summer before tax. Multiply by 52 and it equals about $109,200 a year. The private equity posting says a full-time offer would begin in July 2029.",
                 "All four were live on the firm's own board on January 2, 2027.")),
            ("The window moved up by six weeks",
             p("The summer 2027 programs went live on January 2, 2026. A third-party guide says they were closed by early February. The summer 2028 programs went live in November instead.",
               "None of the four postings prints a deadline. If last cycle is a guide, these stay open for weeks, not months.",
               f"Compare other firms on the {a('finance-internship-deadlines', 'internship deadlines page')}.")),
            ("A computer tests you before a person reads you",
             p("Bain Capital asks applicants to finish a Predictive Index assessment. It has two parts and takes about 20 minutes.")
             + ol("<b>Behavioral.</b> No timer. You pick words that describe you. Answer honestly and quickly.",
                  "<b>Cognitive.</b> Twelve minutes on the clock. The link arrives in a second email after you finish part one, so check spam that day.",
                  "<b>Before you start.</b> Do two timed practice sets of number series, word pairs and shape patterns. Skip slow ones.",
                  "<b>Setup.</b> Laptop, charger, quiet room, paper.")
             + p("No passing score is published.")),
            ("Your options at 20, 21, 19, 18 and 17",
             card("Junior, age 20: this class is full, so go around", [
                 "Summer 2027 is closed and summer 2028 is built for people graduating a year after you.",
                 "The normal second route is a summer in banking, credit or restructuring, then private equity a year or two after college.",
                 f"Spend your time on seats that still exist: {a('junior-year-finance-internships', 'what is open to juniors now')} and {a('private-credit-internship', 'private credit internships')}.",
                 "The Real Estate posting names no class year. Its summer is 2028, though, after you graduate. Ask before you spend an evening on it."], tag="Class of 2028")
             + card("Senior, age 21: skip the internships and read the main board", [
                 "On January 2 the board still listed an Analyst job in asset-based finance in Boston, opened December 15, 2026. Read the experience line before you apply.",
                 f"For the usual path into deals, use {a('full-time-investment-banking-recruiting', 'full-time banking recruiting')}."], tag="Class of 2027")
             + card("Sophomore, age 19: this is your page, and it is this month", [
                 "Apply to the track you can defend in one minute. A 3.6 is the printed line for Credit and Special Situations.",
                 "A sophomore event called Investors of Tomorrow ran in Boston on November 19 and online on December 2, 2026. Registration closed October 25. If you went, your assessment already counts toward the summer application."], tag="Class of 2029")
             + card("Freshman, age 18: your turn is next November", [
                 "You will be a sophomore when the next set likely opens. Watch from early November 2027, and look for the sophomore event about a month earlier.",
                 "Protect your GPA now. The printed line is 3.6."], tag="Class of 2030")
             + card("High school senior, age 17: nothing here, and that is fine", [
                 "We found no Bain Capital program for high school students. Learn to read an income statement first."], tag="Class of 2031")),
            ("Practice: would you buy this company?",
             problem("Example: a car wash chain (numbers are made up)",
                     "The chain earns $40M of EBITDA. You pay 10 times that and borrow half. Five years later EBITDA is $60M, debt is down to $120M, and buyers now pay only 9 times. What did you make?",
                     [["Price", "10 x $40M", "$400M"], ["Your cash in", "$400M less $200M debt", "$200M"],
                      ["Sale price", "9 x $60M", "$540M"], ["Your cash out", "$540M less $120M debt", "$420M"],
                      ["Multiple of money", "$420M / $200M", "2.1x"], ["Yearly return", "2.1 to the power 1/5, less 1", "About 16%"]],
                     "Now say the part that gets offers: growth did most of the work, the lower multiple hurt, and the deal still made money. Then name one fact you would check first, such as how many members cancel each month.")
             + p(f"More like this: {a('paper-lbo-practice-problems', 'five paper LBO problems')}. Candidates quoted by a third-party guide describe two 30-minute first rounds, one a case and one about you, then a final round with three or four cases. The firm does not publish its interview steps.")),
            ("A 30-second answer to the question you will get",
             script_block("Example answer: why Bain Capital and not Bain & Company?",
                          "I like the case work consultants do, but I want to live with the answer. At a consulting firm you hand over the plan. At an investment firm you own the company for years and find out if you were right. My club stock pitch taught me that. I was right about the product and wrong about the debt, and I only learned it because we held the position.")
             + p("Swap in your own story: what the jobs share, how they differ, proof you felt it.")),
            ("Open and upcoming right now",
             openings(firm=r"bain cap|kkr|blackstone|general atlantic", limit=8)
             + p("If a Bain Capital line above still says \"expected\", go by the firm's own board. All four summer 2028 jobs were up on January 2, 2027.")),
            ("Sources", sources(
                (*BC_PE, "pay, dates, class year, training week and assessment"), (*BC_CR, "GPA line, any major, Credit Committee"),
                (*BC_SS, "GPA line and tasks"), (*BC_RE, "no class year named"), (*BC_BD, "roles listed"),
                (*SIFT, "analyst role opened December 15"), (*BC_27, "last cycle's opening date"),
                (*BC_IT, "sophomore event dates"), (*BC_EX, "third party: closing month and interview reports"),
                (*BC_CO, "separate company from Bain Capital"))),
        ],
        faqs=[
            ("Is Bain Capital the same as Bain & Company?", "No. Bain Capital invests money. Bain & Company is a consulting firm. Bain & Company says the two are separate and share no management or information."),
            ("How much does the Bain Capital internship pay?", "The summer 2028 postings list an expected weekly base salary of $2,100 for 10 weeks. That is $21,000 before tax."),
            ("What is the Bain Capital internship acceptance rate?", "The firm does not publish one. The private equity posting describes a small class size and gives no number. Any percentage you see online is a guess."),
            ("Can a junior apply for the Bain Capital internship?", "Not for summer 2027, which is closed. Three of the four summer 2028 jobs ask for current sophomores. Juniors usually come in after a first job in banking or credit."),
            ("Is there a deadline for summer 2028?", "None is printed. The jobs went up November 20 to 23, 2026. Last cycle opened in January and was reported closed by early February, so treat it as weeks, not months."),
        ],
        related=["private-equity-internship", "carlyle-internship", "kkr-internship", "blackstone-internship", "sophomore-finance-internships", "bain-internship", "finance-internships-boston", "paper-lbo-practice-problems"],
        cta=("Bain Capital interviews are mostly cases: price, debt, what goes wrong. Practice the math in 5-minute sets, free.", "Start training free", "#train"),
    ),

    # ------------------------------------------------------------------ 2. Carlyle
    dict(
        slug="carlyle-internship", parent="private-equity-internship",
        h1="Carlyle internship: there is no single program, so here is how to catch one",
        title="Carlyle Internship: Dates, Pay and How to Apply | M&A Prep",
        desc="Carlyle has no single summer class. Each team posts its own internship, sometimes for under three weeks. Past dates, posted pay, and what to do now.",
        short="The Carlyle internship is not one program. Each team posts its own job on its own date. The summer 2027 Client Solutions job in New York opened October 20, 2026, paid $7,000 to $7,500 a month, and was gone by November 6. We found no US internship on its board on January 2, 2027.",
        lede=["People search for the Carlyle internship as if there were one front door. There is not. Other big private equity firms open one summer class on one day. At Carlyle, a single team decides it wants an intern, posts the job, fills it and takes it down.",
              "So you cannot plan around one date. You have to be set up to see a posting in its first few days. This page shows what has been posted before and how to set that up."],
        sections=[
            ("Three real postings, three different clocks",
             tbl(["Job", "Who could apply", "When it showed up", "Posted pay", "Now"], [
                 ["Client Solutions Group Intern, summer 2027, New York", "Graduating Spring 2028. GPA 3.5 or higher preferred. A past finance internship strongly preferred", "Oct 20, 2026. Off the site by Nov 6", "$7,000 to $7,500 a month, about $1,615 to $1,730 a week", "Closed"],
                 ["Private Equity Investor Relations Summer Analyst, summer 2025, New York", "Graduating Fall 2025 to Spring 2026", "Dated Dec 20, 2023. Seen live Sept 13, 2024 and gone by Oct 9, 2024", "Not printed", "Closed, old cycle"],
                 ["Global Credit Summer Analyst, summer 2024, New York", "Graduating Winter 2024 to Spring 2025. GPA 3.5 or higher preferred", "Around mid 2023, going by a job site's age stamp", "$100,000 a year rate, about $1,923 a week", "Closed, old cycle"],
             ])
             + p("One job was first dated 18 months before the summer. Another came about eight months before and lasted roughly 17 days. There is one pattern worth using: the last two were both gone by early November of the year before. So for summer 2028, look hardest in September and October 2027.")),
            ("What the open job was really about: raising money",
             p("Most students picture buying companies. The summer 2027 job was on the other side of the building, with the people who bring in the money that gets invested.")
             + tbl(["", "Investing teams", "Client Solutions and investor relations"], [
                 ["Daily work", "Models, company research, deal memos", "Pitch decks, reports for clients, briefs before a sales trip, client database upkeep"],
                 ["Who you talk to", "Bankers, lenders, company managers", "Pension funds, family offices, wealth platforms"],
                 ["What helps", "LBO and credit math", "Clear writing, neat slides, and the SIE exam, which the posting called a plus"],
                 ["Honest downside", "Very few student seats", "It is hard to switch to deals later without asking early"],
             ])
             + p(f"Carlyle runs three segments: private equity, private credit and AlpInvest, which invests in other firms' funds. Learn all three before any interview. If credit interests you most, read {a('private-credit-internship', 'the private credit guide')} too.")),
            ("Set your trap in 15 minutes",
             ol("Open Carlyle's job board and search the word \"intern\", then \"summer\", then \"analyst\". Titles are not consistent.",
                "Create a job alert there if the board offers one. Use an email you read daily.",
                "Put a repeating 5-minute check on Monday and Thursday. A posting that lasts 17 days gives you about five looks.",
                "Keep one resume ready for investing teams and one for client teams. Change the top third only.",
                "Found the job on another site? Look it up on Carlyle's own board before you give any details. The firm warns that its people do not contact candidates from personal email addresses or start interviews by text message.")),
            ("Which year are you?",
             tbl(["You are", "What Carlyle offers you now", "Best move this week"], [
                 ["<b>Junior, 20</b><br>graduating 2028", "Nothing listed for summer 2027 in the US. The one we saw for your class closed in November", f"Apply to credit, valuation and client teams elsewhere. Start at {a('junior-year-finance-internships', 'junior internships still open')}, and keep checking Carlyle through March"],
                 ["<b>Senior, 21</b><br>graduating 2027", "A two-year Direct Lending associate job for summer 2027 is posted at $150,000, but it needs two to three years of experience. It is not for new graduates", f"Aim for a credit analyst or banking seat now and treat that posting as your 2029 plan. See {a('finance-jobs-without-internship', 'full-time jobs without an internship')}"],
                 ["<b>Sophomore, 19</b><br>graduating 2029", "Nothing listed for summer 2028 yet. Past jobs opened anywhere from 8 to 18 months early", "Start the alert now, then check twice a week from September 2027"],
                 ["<b>Freshman, 18</b><br>graduating 2030", "No first-year program found", "Ask if your school is one of the 20-plus in the Carlyle Collegiate Series"],
                 ["<b>High school, 17</b>", "Nothing", f"Learn what the firm does: {a('what-is-private-equity', 'private equity in plain words')}. That is enough for now"],
             ])),
            ("An email to an alum on a client team",
             mail("Penn State junior, one question about Client Solutions",
                  "Hi Ms. Rivera,\nI'm a finance junior at Penn State. I saw that you moved from a bank to Carlyle's client team. I missed the fall internship posting and want to understand the work before the next one.\nWhen a new intern joins, what does a good first month look like? If a 10-minute call is easier, I'm free Tuesday or Thursday after 3 pm Eastern.\nThank you,\nJordan Lee")
             + p("Names here are made up. Send it to one person, not ten people on the same team. If you are under 18, have a parent, teacher or counselor read messages before you send them, and keep calls on a school account.")),
            ("Interview: what is known and what is not",
             p("Carlyle does not publish its interview steps for interns. Candidate reports on third-party sites mention a recorded video interview for a credit role in 2022 and a phone call followed by a simple LBO in 2015. Those are old, so take them as a hint.")
             + qa([
                 ("Why would a pension fund give money to Carlyle and not buy an index fund?", "It wants returns that do not come only from the stock market, and it can lock money up for years. The trade is higher fees and no quick exit. Say both sides."),
                 ("We raised a fund and then rates went up. A client is worried. What do you prepare?", "One page: how much debt each company carries, how much of it floats, how much cash covers the interest, and which two companies need watching. Lead with the two problems. Clients trust the page that shows them."),
                 ("Walk me through a buyout in one minute.", f"Buy a company with part debt, part your own cash. Use its cash flow to pay the debt down. Sell it later. You win from growth, from less debt, or from a higher price. Numbers to practice with are in the {a('irr-moic-cheat-sheet', 'IRR and MOIC sheet')}."),
             ])),
            ("Open and upcoming right now",
             p("If Carlyle has a dated job, it shows here. If not, these are the closest private equity and credit names that do.")
             + openings(firm=r"carlyle|kkr|blackstone|bain cap|general atlantic", limit=8)),
            ("Sources", sources(
                (*CG_BD, "no US internships when read on January 2, 2027"), (*CG_CS, "summer 2027 job, pay and requirements"),
                (*CG_JB, "opening date, removal date, London six-month internship, fraud notice"), (*CG_IR, "summer 2025 investor relations job"),
                (*CG_GC, "summer 2024 credit job and pay"), (*CG_DL, "pay and experience for the associate job"),
                (*CG_FI, "three segments"), (*CG_UI, "2024 posting dates, Collegiate Series numbers, candidate reports"))),
        ],
        faqs=[
            ("Does Carlyle have a summer 2027 internship?", "It had at least one. The Client Solutions Group job in New York opened October 20, 2026 and was no longer listed by November 6. We found no US internship on the board on January 2, 2027."),
            ("When do Carlyle summer 2028 internships open?", "Carlyle gives no date. Past postings came 8 to 18 months before the summer, and the last two were gone by early November. Check often now and twice a week in September and October 2027."),
            ("How much do Carlyle interns make?", "The summer 2027 Client Solutions posting listed $7,000 to $7,500 a month. An older summer 2024 credit posting used a $100,000 yearly rate, about $1,923 a week."),
            ("What GPA do you need for Carlyle?", "Both the 2024 credit posting and the 2027 client posting preferred 3.5 or higher. Preferred is not the same as required, but expect many applicants above it."),
            ("What is Carlyle's acceptance rate?", "Carlyle does not publish one."),
        ],
        related=["private-equity-internship", "bain-capital-internship", "kkr-internship", "apollo-internship", "private-credit-internship", "junior-year-finance-internships", "off-cycle-finance-internships", "finance-internships-nyc"],
        cta=("Carlyle jobs can vanish in under three weeks. Follow the firms you want and see new openings in one place, free.", "See the openings tracker", "#recruit"),
    ),

    # ------------------------------------------------------------------ 3. Ares
    dict(
        slug="ares-internship", parent="private-credit-internship",
        h1="Ares internship: several windows a year, and you get one group",
        title="Ares Management Internship: 2027 and 2028 Dates | M&A Prep",
        desc="Ares hires interns in rounds. The summer 2028 investing round closed December 16, 2026. See every past window, the six groups, and what is still open for 2027.",
        short="The Ares internship opens in rounds, not once a year. The summer 2028 round for investing groups ran only November 30 to December 16, 2026 and is closed. More groups usually post around March and August. One summer 2027 job, in marketing in New York, is open until January 31, 2027.",
        lede=["The Ares internship works differently from most summer programs in one useful way: missing the first round does not end your year. Ares says US applications usually come at three points, starting as early as January, then around March and August.",
              "The catch is that each round is for different teams, and you can interview with only one group. So choose the group before you worry about the date."],
        sections=[
            ("Every window we could confirm",
             tbl(["For summer", "Closed", "Which teams", "Graduation dates asked"], [
                 ["2028", "Dec 16, 2026, 11:59 pm Eastern. Opened Nov 30", "Direct Lending, Opportunistic Credit, Infrastructure Debt, Insurance Solutions, Corporate Opportunities, Secondaries", "Dec 2028 to Aug 2029"],
                 ["2027", "Jan 16, 2026", "Investing groups", "Dec 2027 to Aug 2028"],
                 ["2027", "Mar 8, 2026", "Commercial finance, client relations, partnership management, investor relations, corporate strategy, wealth and others", "Dec 2027 to Aug 2028"],
                 ["2026", "Sept 28, 2025", "A late round", "See the posting"],
             ])
             + p("Two things to notice. The main round moved about a month earlier this year. And it was open for 17 days. If the pattern holds, client, strategy and wealth teams for summer 2028 should post around March 2027. That is our reading of past rounds, not a date Ares has announced.")),
            ("Still open for summer 2027",
             card("2027 Marketing Summer Intern, Global Client Solutions, New York", [
                 "Posted December 21, 2026. Ares's job record gives January 31, 2027 as the end date, but the firm can fill it sooner.",
                 "In the form, pick \"Wealth Management Solutions\" from the Business Group menu. A wrong pick can send you to a team that is not hiring.",
                 "It shows no pay rate and no class year. Juniors are the natural fit for a summer 2027 job.",
                 "It is marketing, not lending. You would help explain credit funds to financial advisors. For a junior with no summer job, that is a real line at a real credit firm."], tag="Juniors, by January 31")),
            ("One group only. Choose with this table",
             tbl(["Group", "City", "In plain words", "Pick it if"], [
                 ["Direct Lending", "Chicago, Los Angeles, New York", "Lends straight to mid-size companies, often ones owned by private equity. $446 billion managed as of September 2026", "You like cash flow and want the biggest team"],
                 ["Opportunistic Credit", "Los Angeles", "Lends or buys debt when a situation is messy", "You enjoy puzzles and downside cases"],
                 ["Infrastructure Debt", "New York", "Loans for things like power and transport", "You like long contracts and steady cash"],
                 ["Insurance Solutions", "New York", "Invests for insurance companies", "You like portfolios more than single deals"],
                 ["Corporate Opportunities", "Los Angeles", "Private equity", "You want ownership, not lending"],
                 ["Secondaries", "New York", "Buys stakes in funds that already exist", "You like comparing many managers"],
             ])
             + p("The posting asked for beginner to middling Excel and called finance knowledge a plus, not a must. That is a friendly bar on paper. Expect the interview to test it anyway.")),
            ("What Ares puts in writing",
             ul("<b>Length and pay:</b> 10 weeks, paid. Ares says it offers no unpaid internships. The summer 2028 posting printed no rate.",
                "<b>Cover letter:</b> not required.",
                "<b>Majors:</b> all welcome.",
                "<b>Interviews:</b> vary by team, a mix of video and in person.",
                "<b>Coffee chats:</b> Ares says it cannot offer one-on-one informational interviews and points students to its events. Go to those. Do not flood analysts' inboxes.")),
            ("If you graduate in...",
             ul(f"<b>2028 (junior, 20).</b> Apply to the marketing job above, then look at smaller lenders, bank credit teams and {a('corporate-banking-internship', 'corporate banking')}. A summer spent reading loan agreements is the best ticket into a firm like Ares after college.",
                "<b>2027 (senior, 21).</b> The internship needs you to still be in school after the summer, so it is not for you. On January 2 the board still had an Exchange Services analyst or associate job in Denver, opened December 14, 2026. Read the years-of-experience line first. "
                + f"If neither fits, a bank {a('finance-rotational-programs', 'rotational program')} with a credit track gets you there in two years.",
                "<b>2029 (sophomore, 19).</b> If you applied by December 16, watch your email, including spam. If you missed it, you are not done. Get ready for a March round with the client and strategy teams, and read the tracker weekly from mid February.",
                "<b>2030 (freshman, 18).</b> You are one cycle early. Late November 2027 is your likely start. Use this year to learn Excel to the level the posting asks for.",
                "<b>2031 (high school senior, 17).</b> Ares lists nothing for you. A summer job where you handle money and talk to customers is a good start.")),
            ("The 10-minute credit case",
             problem("Example: can this company pay us back? (made-up numbers)",
                     "A dental supply company earns $50M of EBITDA. It wants a $250M loan at 10% interest. It must spend $10M a year on equipment. Ignore taxes. Is the loan safe if EBITDA drops 25%?",
                     [["Debt to EBITDA", "$250M / $50M", "5.0x"], ["Interest", "10% x $250M", "$25M"],
                      ["Interest cover", "$50M / $25M", "2.0x"], ["Cash left today", "$50M - $25M - $10M", "$15M"],
                      ["EBITDA after the drop", "$50M x 75%", "$37.5M"], ["Cash left then", "$37.5M - $25M - $10M", "$2.5M"],
                      ["Break-even drop", "($50M - $35M) / $50M", "30%"]],
                     "It survives a 25% drop, barely, and fails past 30%. A lender does not care that sales could double. We get our interest and nothing more. So end with protection: ask for a smaller loan, or a rule that lets us step in if debt goes above 6x.")
             + p(f"Need the base first? Read {a('what-is-ebitda', 'what EBITDA means')}.")),
            ("Open and upcoming right now",
             openings(firm=r"^ares|blackstone|oaktree|kkr|bain cap", text=r"credit|202[78] summer analyst|ares|K-Star", limit=8)
             + p("If the Ares line above still shows an estimated January date, ignore it. The real summer 2028 window was November 30 to December 16, 2026.")),
            ("Sources", sources(
                (*AR_28, "groups, cities, dates, one-group rule, Excel level (now closed)"), (*AR_EC, "three application points, cover letter, no unpaid roles, informational interviews"),
                (*AR_A, "January 2026 closing"), (*AR_B, "March 2026 closing and teams"), (*AR_C, "September 2025 closing"),
                (*AR_M, "marketing job, end date January 31, 2027"), (*AR_BD, "full-time roles"), (*SIFT, "Exchange Services opening date"))),
        ],
        faqs=[
            ("Is the Ares summer 2028 internship still open?", "Not for the investing groups. That round closed December 16, 2026. Ares usually posts more teams around March and August."),
            ("Can I apply to more than one group at Ares?", "The summer 2028 posting asked for group and location preferences, but said you can interview and intern with only one business group."),
            ("How much does Ares pay interns?", "Ares says the program is paid, but the summer 2028 posting did not print a rate. We will not guess."),
            ("Does Ares have a summer 2027 internship left?", "Yes, one. A marketing internship in New York was posted December 21, 2026 and runs until January 31, 2027. The investing seats for 2027 closed in January 2026."),
            ("What is the Ares internship acceptance rate?", "Ares does not publish it."),
        ],
        related=["private-credit-internship", "blue-owl-internship", "apollo-internship", "blackstone-internship", "corporate-banking-internship", "finance-internships-los-angeles", "restructuring-internship", "bankruptcy-recovery-waterfall"],
        cta=("Credit interviews ask one thing five ways: do we get paid back? Practice it free.", "Start training free", "#train"),
    ),

    # ------------------------------------------------------------------ 4. Blue Owl
    dict(
        slug="blue-owl-internship", parent="private-credit-internship",
        h1="Blue Owl internship: check the second job board, where the interns are",
        title="Blue Owl Internship: Summer 2028 Is Open, With Pay | M&A Prep",
        desc="Blue Owl posts interns on a second job board most students never open. A summer 2028 credit internship is up now at $2,115 a week. Dates, pay and eligibility.",
        short="Blue Owl has a summer 2028 internship open now: Alternative Credit in New York, posted December 9, 2026, paying at least $2,115 a week. Summer 2027 jobs closed November 2, 2026. Interns are posted on a separate Blue Owl job board, not the main one.",
        lede=["The Blue Owl internship is easy to miss for a silly reason. The firm runs two job boards. The main one, which comes up first in a search, had no internships when we read it. The interns are on a second board with a slightly different address.",
              "Bookmark the second one. It holds a summer 2028 job right now, and there is no deadline printed on it."],
        sections=[
            ("The open job, in one table",
             tbl(["Question", "Answer from the posting"], [
                 ["Title", "Alternative Credit Intern, Summer 2028"],
                 ["Team", "Asset-based finance"],
                 ["City", "New York"],
                 ["Posted", "December 9, 2026"],
                 ["Pay", "At least $2,115 a week. Over a full year that would be about $110,000"],
                 ["How many", "Multiple interns"],
                 ["Class year, GPA, deadline", "None stated"],
                 ["Deals the team names", "About $7 billion of buy now, pay later loans, about $5 billion of consumer loans, about CAD $2 billion of Canadian mortgages, and part of a $400 million pool of jet engines"],
             ])
             + p("The firm itself managed $330 billion as of September 30, 2026, across credit, real assets and a unit that buys stakes in other investment firms.")),
            ("What asset-based finance means",
             p("A normal lender asks: can this company pay? An asset-based lender asks: what is in the pile, and what is it worth if the company disappears? The pile can be 200,000 phone loans, a stack of mortgages or a jet engine. You study the pile more than the boss.",
               "That is why the team likes people who are comfortable with a big spreadsheet. If you enjoy sorting 50,000 rows and spotting that one state defaults twice as often, say so in the interview.")
             + problem("Example: how bad can it get before we lose? (made-up pool)",
                       "We lend $80M against a pool of $100M of one-year consumer loans. The pool charges 18% interest. We charge 9%. If 10% of borrowers pay nothing at all, are we fine? At what default rate do we start losing?",
                       [["Pool pays if nobody defaults", "$100M x 1.18", "$118M"], ["Pool pays with 10% defaults", "90% x $118M", "$106.2M"],
                        ["What we are owed", "$80M x 1.09", "$87.2M"], ["Cushion", "$106.2M - $87.2M", "$19.0M"],
                        ["Break-even", "1 - $87.2M / $118M", "About 26% defaults"]],
                       "We are fine at 10%. We start losing at about 26%. The follow-up is always the same: what would push defaults from 10% to 26%? Good answers are a jump in unemployment or a lender that quietly loosened its rules last year.")),
            ("Summer 2027: closed, but learn the pattern",
             p("Blue Owl listed separate summer 2027 internships by team. All shared a deadline of November 2, 2026.")
             + tbl(["What", "Detail"], [
                 ["Teams", "Credit, Real Assets, Institutional Capital, Private Wealth, GP Strategic Capital, plus legal, technology, operations and finance"],
                 ["Length", "8 weeks, not 10"],
                 ["Pay range", "$33.65 to $72.00 an hour. At 40 hours that is about $1,346 to $2,880 a week"],
                 ["Who", "The Institutional Capital posting asked for the Class of 2028 or 2029, so sophomores could apply too"],
                 ["Cities", "Institutional Capital listed New York, Chicago, Millburn NJ and Greenwich CT"],
                 ["Next step", "Interviews begin January 2027. Offers by mid February"],
             ])
             + p("If you applied, January is your interview month. If you did not, expect the next team-by-team set in the fall of 2027.")),
            ("The side door in New Jersey",
             p("Blue Owl runs a recurring internship with Seton Hall University in Short Hills, New Jersey. The Fall 2026 posting was open to freshmen, sophomores and juniors, paid $33.46 an hour and closed July 2, 2026.",
               "We rarely see an investment firm put \"open to freshman\" in writing. If you go to Seton Hall, ask your career center for the next date. If you do not, take the lesson: look for term-time jobs at the offices near your campus, not only summer jobs in New York.")),
            ("Tap your year",
             qa([
                 ("I'm a junior (20). Is there anything left?", f"Not for summer 2027 on the board we read. The open job is for summer 2028, after you graduate, so ask the recruiter before applying. A better use of your time: other lenders and {a('off-cycle-finance-internships', 'term-time internships')} near you. If you applied by November 2, prepare the pool problem above, because interviews start in January."),
                 ("I'm a senior (21). Can I start full time?", f"The Value Creation Group has a two-year rotating analyst program at $95,000 to $105,000, but it asks for one to two years of work first. So your move is a credit or accounting job now, then this. Look at {a('finance-jobs-without-internship', 'full-time routes without an internship')}."),
                 ("I'm a sophomore (19). Is the summer 2028 job for me?", "Most likely. A summer 2028 intern who comes back full time usually graduates in 2029. The posting does not say so, which means it does not rule you out either. Apply now. A posting with no deadline can close any day."),
                 ("I'm a freshman (18). Is it too early?", "For New York, yes. For Short Hills, no, if you attend Seton Hall. Everyone else: take the first accounting course early. The one freshman-friendly job we found leaned on accounting."),
                 ("I'm in high school (17). What can I do?", "Nothing at Blue Owl yet. If you are choosing colleges and you are near New Jersey, it is worth knowing which ones have a standing internship with a firm like this."),
             ])),
            ("Send this with your application",
             script_block("Example: two lines for the \"why this team\" box",
                          "I like credit where the answer is in the data. For a class project I sorted 40,000 public loan records by state and loan size, and found that the smallest loans failed most often, which I did not expect. I would like to do that with real money behind it.")
             + p(f"Do the project before you write the line. Public loan data is free and it takes a weekend. More help: {a('finance-internship-resume', 'the internship resume guide')}.")),
            ("Open and upcoming right now",
             openings(firm=r"blue owl|oaktree|blackstone|kkr", text=r"blue owl|2028 summer analyst|K-Star", limit=8)
             + p("Blue Owl's own second board is linked below. Check it directly, since its jobs often do not show up in lists like this one.")),
            ("Sources", sources(
                (*BO_AC, "summer 2028 job, pay, deals, firm size"), (*BO_PB, "where interns are posted"), (*BO_MB, "main board, no internships in the copy we read"),
                (*BO_GP, "summer 2027 length, pay range, interview and offer dates"), (*BO_IC, "Class of 2028 or 2029, cities"), (*BO_EX, "third party: list of teams"),
                (*BO_SH, "Fall 2026 Seton Hall job"), (*BO_VC, "two-year program pay and experience"))),
        ],
        faqs=[
            ("Does Blue Owl have a summer 2028 internship?", "Yes. An Alternative Credit internship in New York was posted December 9, 2026. The posting gives no deadline, GPA or class year."),
            ("Is the Blue Owl summer 2027 internship still open?", "No. The team postings had a deadline of November 2, 2026. Interviews begin in January 2027."),
            ("How much does Blue Owl pay interns?", "The summer 2028 credit job pays at least $2,115 a week. Summer 2027 postings listed $33.65 to $72.00 an hour."),
            ("Can freshmen intern at Blue Owl?", "Yes, through one route we confirmed. The Fall 2026 Seton Hall internship in Short Hills was open to freshmen, sophomores and juniors. It closed July 2, 2026."),
            ("What is Blue Owl's acceptance rate?", "Blue Owl does not publish one."),
        ],
        related=["private-credit-internship", "ares-internship", "apollo-internship", "sophomore-finance-internships", "finance-internships-nyc", "finance-internships-for-freshmen", "off-cycle-finance-internships", "finance-internship-resume"],
        cta=("Two job boards at one firm is why students miss deadlines. We track openings in one list, free.", "See the openings tracker", "#recruit"),
    ),

    # ------------------------------------------------------------------ 5. Vanguard
    dict(
        slug="vanguard-internship", parent="asset-management-internship",
        h1="Vanguard internship: a named program for every year of college",
        title="Vanguard Internship 2027: What Is Still Open | M&A Prep",
        desc="Vanguard has a program for each college year. Its investing internship closed in June 2026, but technology and advice seats for summer 2027 were open January 2.",
        short="The Vanguard internship is called College to Corporate, a paid 10-week summer program for sophomores and juniors. The investing seat for summer 2027 closed in June 2026. Technology seats in Malvern, Charlotte and Dallas and an advice seat were still open on January 2, 2027. Vanguard also has set programs for freshmen, sophomores and seniors.",
        lede=["Most firms give students one answer: apply junior year. The Vanguard internship is one step on a ladder. There is a named program for first year, second year, third year and fourth year, and each one feeds the next.",
              "The other thing to know is the split. The seat everyone wants, investment management, opens and closes before junior year even starts. The seats people forget, in financial advice and technology, were still open in the first days of January."],
        sections=[
            ("The ladder",
             tbl(["College year", "Program", "What it is", "When"], [
                 ["First", "EXPLORE Days", "A virtual event to meet people who work there", "Dates go up on the student page"],
                 ["Second", "North Star", "A two-day virtual program on careers and skills", "Dates go up on the student page"],
                 ["Second or third", "College to Corporate (C2C)", "10-week paid internship in finance, sales, marketing, projects, client work, investing, technology or data", "Usually opens in August for the next summer"],
                 ["Fourth", "Full-time and two-year rotation programs", "Client, finance, technology and investing tracks", "June for investing, late summer for most others"],
             ])
             + p("Offices for C2C are Malvern PA, Charlotte NC, Dallas TX and Scottsdale AZ. None of them is in New York, so check that you would live there for a summer.")),
            ("Summer 2027 seats, from gone to open",
             tbl(["Seat", "Where", "What it asks for", "Status on January 2, 2027"], [
                 ["Investment Management", "Malvern", "GPA 3.5 or higher required, any major, age 18 at start", "Closed. Taken down June 16, 2026"],
                 ["Business Leadership", "Charlotte", "Any major", "Closed. A university copy gave December 22, 2026 as the last day"],
                 ["Finance", "Malvern", "See next year's posting", "Closed October 19, 2026. The page is gone"],
                 ["Technical Product Manager", "Malvern, Charlotte, Dallas", "Technology, data or related major", "Closed. Posted December 17, 2026 and gone by January 2"],
                 ["Advice", "Malvern, Charlotte, Dallas, Scottsdale", "A current junior in a CFP Board registered program. GPA 3.2 or higher preferred", "<b>Open.</b> Posted November 12, 2026"],
                 [f"{ext(VG_RA, 'Risk and Security Analyst')}", "Charlotte", "Computer science, cybersecurity, IT, risk or related major", "<b>Open.</b> Posted September 11, 2026"],
                 [f"{ext(VG_RE, 'Risk and Security Engineer')}", "Dallas", "Computer science, cybersecurity, IT or related major", "<b>Open.</b> Posted August 31, 2026"],
                 [f"{ext(VG_AP, 'Application Development')}", "Charlotte", "Computer science, IT or related major, plus some coding in a language such as Java or Python", "<b>Open.</b> Posted October 2, 2026"],
                 [f"{ext(VG_TO, 'Technology Operations')}", "Malvern", "Computer science, IT or related major", "<b>Open.</b> Posted August 27, 2026"],
                 [f"{ext(VG_IS, 'Investment Systems (technology)')}", "Malvern", "Computer science, IT, engineering or related major", "<b>Open.</b> Posted October 2. One listing gave December 30 as the end, but Vanguard still takes applications"],
             ])
             + p("The five open technology seats all prefer a GPA of 3.2 or higher, and none prints a closing date. The one posted in mid December lasted about two weeks, so do not wait for a deadline to appear.",
                 "The Advice seat is the overlooked one. Because you must be in a registered financial planning program, most finance majors cannot apply. That shrinks the field for those who can. It also leads to the Financial Advisor Development Program after graduation.",
                 f"No Vanguard posting we read offers visa sponsorship. If that matters for you, see {a('finance-internships-for-international-students', 'the international student guide')}.")),
            ("The investing seat is a June job",
             p("The Investment Management intern in Malvern works across bonds, stocks, strategy or risk for 10 weeks. For summer 2027 the posting was gone by mid June 2026, a full year ahead. Vanguard's student page says internships usually open in August. For this one seat, that was already too late.",
               "The full-time version is even tighter. Vanguard says its Investment Management Development Program takes applications for two weeks at the start of June and lists a minimum GPA of 3.5. Put June 1, 2027 in your phone now if you are a sophomore or a junior.")),
            ("What to do now, by age",
             card("20, junior", [
                 "Look at the technology and advice seats first. They are what is left for summer 2027. The risk and security analyst seat in Charlotte is the closest to finance.",
                 "Want to invest? Your shot is the two-week full-time window in early June 2027. Spend the summer somewhere you can talk about funds or bonds.",
                 f"Philadelphia area students: Vanguard also posted a six-month 2027 co-op for software roles. More nearby names are in {a('finance-internships-philadelphia', 'the Philadelphia guide')}."])
             + card("21, senior", [
                 "Client Relationship Associate is hiring in Malvern, Charlotte and Scottsdale. Base pay is $52,000 to $55,000, and the posting puts first-year pay at $74,500 to $77,500 with bonuses.",
                 "You must pass the SIE exam at least 14 days before you start. Vanguard gives you study material and pays for the exam.",
                 "It is a phone job. Go in knowing that. A client representative job is also the first rotation in Vanguard's own Accelerated Career Development Program, so it is a normal starting point there.",
                 "Technology majors: the two-year Technology Leadership Program takes December 2026 and spring 2027 graduates. Two of its jobs were open on January 2: " + f"{ext(VG_TR, 'Risk and Security Analyst in Charlotte')} and {ext(VG_TD, 'Data Analyst in Malvern')}." + " The two-year finance rotation takes applications from late August to early September, so that one is done."])
             + card("19, sophomore", [
                 "C2C takes sophomores as well as juniors, so summer 2027 is not off limits.",
                 "Sign up for North Star when it posts. For summer 2028 investing seats, start checking in May 2027."])
             + card("18, freshman", ["EXPLORE Days is built for you and it is online. Go, ask one question, and write down the name of the person who answers it."])
             + card("17, high school senior", [f"No program yet. Open a practice portfolio, learn what an index fund is and why it is cheap, and read {a('high-school-finance-internships', 'what is real for high school students')}."])),
            ("Practice the call",
             p("Client and advice interviews often include a role play. Here is one to rehearse out loud.")
             + script_block("The prompt (example)", "\"I'm 61, I retire in four years, and the market dropped 10% this month. I want to sell everything today.\"")
             + script_block("A strong reply", "\"That's a scary month, and I'm glad you called before doing it. Can I ask two things first? How much of this money do you need in the next two years, and what did you plan to live on the first year you stop working? If that part is already in cash and bonds, then what fell is money you won't touch for a decade. I can place any trade you decide on. I'd just like you to see the whole picture before we do.\"")
             + p("Why it works: you calm, you ask, you explain, and you leave the choice with the client. Do not promise the market will come back. Nobody can, and a good interviewer will catch it.")),
            ("Pay",
             p("Vanguard's intern postings say \"paid\" and stop there. One third-party guide estimates $25 to $58 an hour depending on the track. That is not from Vanguard, so use it as a rough range only.")),
            ("Open and upcoming right now",
             p("Vanguard jobs show here when they have a date. The others are close neighbors in asset management.")
             + openings(firm=r"vanguard|blackrock|rowe|pimco|fidelity inv|state street", text=r"2027|vanguard", limit=8)),
            ("Sources", sources(
                (*VG_ST, "program for each year, C2C fields, offices, August opening"), (*VG_EC, "full-time programs, June window, finance rotation dates, minimum GPA"),
                (*VG_IM, "investing seat and removal date"), (*VG_PM, "posted December 17, now closed"), (*VG_AD, "posted November 12, CFP rule"),
                (*VG_RA, "majors, GPA, posting date"), (*VG_RE, "majors, GPA, posting date"), (*VG_AP, "majors, GPA, posting date"), (*VG_TO, "majors, GPA, posting date"),
                (*VG_IS, "posted October 2"), (*VG_IN, "December 30 closing date"), (*VG_FI, "October 19 closing date for finance and business leadership"), (*VG_BL, "December 22 closing date"),
                (*VG_CR, "pay and SIE rule"), (*VG_TR, "graduation dates, majors"), (*VG_TD, "graduation dates, majors"), (*VG_CO, "six-month co-op"), (*VG_EX, "third-party pay estimate"))),
        ],
        faqs=[
            ("When does the Vanguard internship open for summer 2028?", "Vanguard says internships usually open in August for the next summer. The investing seat for summer 2027 was already closed by June 16, 2026, so start checking in May 2027."),
            ("Is Vanguard still hiring interns for summer 2027?", "Yes, in some areas. On January 2, 2027 the Advice internship and technology seats in Malvern, Charlotte and Dallas were open. The investing and business leadership internships are closed."),
            ("What GPA do you need for Vanguard?", "The investing internship required 3.5. The technology and advice postings preferred 3.2 or higher."),
            ("Does Vanguard hire freshmen?", "Not as interns that we found. It runs a virtual event for first-year students called EXPLORE Days."),
            ("What is Vanguard's internship acceptance rate?", "Vanguard does not publish it."),
        ],
        related=["asset-management-internship", "fidelity-internship", "t-rowe-price-internship", "blackrock-internship", "wealth-management-internship", "finance-internships-philadelphia", "finance-internships-charlotte", "finance-rotational-programs"],
        cta=("Vanguard seats open in June, August, October and December. Get new ones sent to you, free.", "See the openings tracker", "#recruit"),
    ),

    # ------------------------------------------------------------------ 6. T. Rowe Price
    dict(
        slug="t-rowe-price-internship", parent="asset-management-internship",
        h1="T. Rowe Price internship: one posting, two class years",
        title="T. Rowe Price Internship 2027: Seats, Pay, GPA | M&A Prep",
        desc="Most T. Rowe Price summer 2027 internships take juniors and sophomores in one posting, at $25 an hour. See each seat, GPA line, pay and the video step.",
        short="Most T. Rowe Price internships for summer 2027 accept anyone graduating from December 2027 to mid 2029, so juniors and sophomores can both apply. Most pay $25 an hour in Maryland. Stock research pays more, at a $90,000 yearly rate, but that seat closed May 25, 2026.",
        lede=["The T. Rowe Price internship breaks a rule you have probably heard: that the summer before senior year is the only one that counts. Most of its summer 2027 postings accept two graduating classes at once. A sophomore can be a paid intern in 2027 and try again for a different team in 2028.",
              "The trade is that most of these seats are not picking stocks. They are in client service, accounting, operations and product. That is how the firm actually runs, and it is where the openings are."],
        sections=[
            ("The summer 2027 seats",
             tbl(["Seat", "City", "Graduating", "GPA on the posting", "Pay"], [
                 ["Client Services", "Owings Mills MD", "Dec 2027 to mid 2029", "3.0 required, any major", "$25 an hour"],
                 ["Investment Operations", "Owings Mills", "Dec 2027 to mid 2029", "3.0 preferred, any major", "$25 an hour"],
                 ["Fund Accounting", "Owings Mills", "Dec 2027 to mid 2029", "3.0 preferred, accounting or related majors", "$25 an hour"],
                 ["Business Enablement", "Owings Mills", "Dec 2027 to mid 2029", "No number printed. Accounting basics and Oracle or a similar system", "$25 an hour"],
                 ["Procurement", "Owings Mills", "Dec 2027 to mid 2029", "3.2 required", "$25 an hour"],
                 ["Global Product", "Baltimore", "Dec 2027 to mid 2029", "3.2 preferred, Excel with Power BI or Tableau", "$25 an hour"],
                 ["Controllers and Global Tax", "Owings Mills", "<b>Dec 2028 to mid 2029 only</b>", "3.2 preferred, accounting majors preferred", "$25 an hour"],
                 ["Quantitative Equity Investing", "Baltimore", "Dec 2027 to mid 2028", "3.5 preferred, coding skill", "$75,000 yearly rate, about $1,442 a week"],
             ])
             + p("At 40 hours, $25 is about $1,000 a week, and Client Services can earn overtime. Look at the tax row again. It is a summer 2027 job that takes current sophomores and turns juniors away. That is rare.")),
            ("Are these still open? The honest answer",
             p("Yes, as of January 2, 2027. We read the firm's own US job list that day and all eight were on it. Outside trackers disagree: one dated December 21 showed only Quantitative Equity, and another showed none of them.",
               "No closing date is printed, so check the list yourself before you plan around one seat. It takes two minutes. If the apply button works, apply the same day. The firm's own page says most openings come in the fall, yet the 2027 jobs above that show a date went up on July 20. Check for the button, not the season.")),
            ("The two investing seats run on their own clock",
             tbl(["", "Equity Research", "Quantitative Equity"], [
                 ["Opened", "March 16, 2026", "July 20, 2026"],
                 ["Closed", "May 25, 2026", "No date printed. Listed on January 2, 2027"],
                 ["Length", "10 weeks, Baltimore", "10 weeks, Baltimore"],
                 ["GPA", "3.5 required", "3.5 preferred"],
                 ["Yearly rate", "$90,000, about $1,731 a week", "$75,000, about $1,442 a week"],
                 ["What you do", "Follow an industry and one or two companies, build a three-statement model, pitch a rating", "Test factors, stock selection models and new data sets with Python or R"],
                 ["Where it leads", "Meant to lead to the full-time Associate Analyst job. Interns with a year left can earn a second summer", "Not stated"],
             ])
             + p(f"Equity Research opened in March for a job 15 months away. If summer 2028 follows, that is March 2027. Have a stock pitch ready by then. {a('equity-research-internship', 'The equity research guide')} covers what to put in it.")),
            ("What happens after you hit apply",
             ol("<b>Text or email, same day.</b> A few yes or no questions on work papers and graduation date. The firm says 3 to 5 minutes. You get one for each job you apply to.",
                "<b>HireVue, about 45 minutes.</b> An online assessment plus recorded video answers. Some questions limit your time or your retakes.",
                "<b>Live interviews.</b> The firm does not publish how many.",
                "<b>Work papers.</b> The postings say they do not support visa sponsorship now or later.")
             + script_block("Example 60-second video answer: tell us about a time you caught a mistake",
                            "I run the books for my club. In October our bank balance was $212 higher than my sheet. It was good news, so nobody wanted to look. I went line by line and found a sponsor had paid us twice. I told our president, emailed the sponsor, and sent it back that week. Now I match the bank to the sheet every Friday. It takes ten minutes.")
             + p("Short, specific, and it ends with a habit. That is what an operations or accounting manager wants to hear.")),
            ("Find your graduation date",
             ul("<b>December 2027 to mid 2028 (junior, 20).</b> Everything in the first table except tax. Apply to two seats, not eight, since each one sends its own assessment. If you want markets and can code, lead with Quantitative Equity.",
                "<b>December 2026 to mid 2027 (senior, 21).</b> The job written for your exact class was Associate Sales Consultant, in Owings Mills and Colorado Springs, at $67,000 to $93,000 with paid study time for the Series 7 and 66. It went up November 2, 2026. One tracker now marks it closed, and it was not on the firm's job list on December 22, 2026. Search \"sales\" and \"client\" there once a week.",
                "<b>December 2028 to mid 2029 (sophomore, 19).</b> You have the best hand on this page. Tax takes only you, and most of the other seats take you too. Use 2027 to get in the building and March 2027 to try for research in 2028.",
                f"<b>2030 (freshman, 18).</b> Not yet. But if next year's jobs keep the two-class rule, you could apply for summer 2028 as soon as next spring. Until then, try {a('finance-internships-for-freshmen', 'freshman options')}.",
                "<b>2031 (high school senior, 17).</b> No program here. If you like accounting, take it early in college. It is the skill most of these teams share.")),
            ("Fund accounting in one problem",
             problem("Example: what is one share worth? (made-up fund)",
                     "A fund owns $500M of stocks and $10M of cash. It owes $2M in fees. There are 20 million shares. Find the price per share. Then someone finds a stock was priced $5M too high. What should the price have been?",
                     [["Net assets", "$500M + $10M - $2M", "$508M"], ["Price per share", "$508M / 20M", "$25.40"],
                      ["Fixed net assets", "$508M - $5M", "$503M"], ["Correct price", "$503M / 20M", "$25.15"],
                      ["Error", "$0.25 / $25.15", "About 1%"]],
                     "One percent sounds small. But everyone who bought that day overpaid and everyone who sold got too much, and the fund has to sort it out. That is why these teams hire careful people.")),
            ("Open and upcoming right now",
             openings(firm="rowe", text="2027", limit=6)
             + p(f"No luck here? {a('fidelity-internship', 'Fidelity')} and {a('vanguard-internship', 'Vanguard')} hire for the same kinds of teams.")),
            ("Sources", sources(
                (*TR_BD, "seats still listed"), (*TR_CS, "GPA, pay, steps after applying"), (*TR_IO, "class years, GPA"), (*TR_FA, "GPA and pay"), (*TR_BE, "requirements"),
                (*TR_PR, "GPA"), (*TR_GP, "GPA and tools"), (*TR_CT, "sophomore-only dates"), (*TR_QE, "pay, dates, GPA"), (*TR_ER, "research seat pay and rules"),
                (*TR_TK, "research opening and closing dates"), (*TR_IP, "minimum GPA and fall note"), (*TR_AS, "senior role, pay, licenses"), (*TR_AC, "senior role closed"), (*TR_RD, "second tracker"), (*SIFT, "quant seat open December 21"))),
        ],
        faqs=[
            ("How much does the T. Rowe Price internship pay?", "Seven of the eight summer 2027 seats on this page list $25 an hour. Quantitative Equity lists a $75,000 yearly rate, and Equity Research listed $90,000."),
            ("Can sophomores apply to T. Rowe Price?", "Yes. Most summer 2027 postings accept graduates through May or June 2029, which includes current sophomores. The tax and controllers seat takes only that group."),
            ("What GPA do you need?", "The firm's internship page says at least 3.0 for undergraduates. Equity Research required 3.5."),
            ("When does the T. Rowe Price summer 2028 internship open?", "No date is posted. For summer 2027, Equity Research opened March 16, 2026 and other seats went up around July 20, 2026."),
            ("What is the acceptance rate?", "T. Rowe Price does not publish one."),
        ],
        related=["asset-management-internship", "equity-research-internship", "fidelity-internship", "vanguard-internship", "sophomore-finance-internships", "accounting-internship", "hirevue-investment-banking", "finance-jobs-without-internship"],
        cta=("Your first round here is a recorded video. Practice answering out loud and get feedback, free.", "Try a mock interview", "#interview"),
    ),

    # ------------------------------------------------------------------ 7. PIMCO
    dict(
        slug="pimco-internship", parent="asset-management-internship",
        h1="PIMCO internship: the hourly rate is on every posting, and it tells you a lot",
        title="PIMCO Internship 2027: Pay by Desk and What's Open | M&A Prep",
        desc="PIMCO prints one exact hourly rate per summer 2027 intern desk, from $37.50 to $52.88. See pay, GPA, city, the process and which seats were still open.",
        short="The PIMCO internship is a 10-week summer program for students in their second-to-last year. Summer 2027 pay is printed by desk: $52.88 an hour for trading and software, $43.26 for client and trade support, $37.50 for business development. Three US postings were still live on January 2, 2027.",
        lede=["Most firms hide behind a pay range. The PIMCO internship postings each print one number. Line them up and you get a map of the firm.",
              "PIMCO is a bond house, started in 1971 in Newport Beach, California. Most intern seats are still there, with some in Austin and New York. If your whole plan is stocks, this is the wrong firm. If you can explain why a bond falls when rates rise, keep reading."],
        sections=[
            ("Desk by desk: rate, GPA line, city",
             tbl(["Summer 2027 desk", "Hourly", "40-hour week, about", "Minimum GPA", "Where"], [
                 ["Trading Analyst", "$52.88", "$2,115", "3.2", "Newport Beach"],
                 ["Private Strategies, home loans", "$52.88", "$2,115", "3.2", "Newport Beach"],
                 ["Software Engineering", "$52.88", "$2,115", "3.5", "Austin"],
                 ["Client Management Account Analyst", "$43.26", "$1,730", "3.2", "Newport Beach, Austin, New York"],
                 ["Trade Support Analyst", "$43.26", "$1,730", "3.2", "Newport Beach"],
                 ["Product Strategy", "$43.26", "$1,730", "3.5", "Newport Beach"],
                 ["Wealth Strategic Accounts", "$43.26", "$1,730", "3.3", "Newport Beach, New York"],
                 ["Business Development Support", "$37.50", "$1,500", "See posting", "Newport Beach"],
             ])
             + p("The top group either touches risk or writes code. The middle group keeps clients and trades running. The gap is $9.62 an hour, about $3,850 over ten 40-hour weeks. PIMCO also adds a bonus to help you move for the summer.")),
            ("What is still up in January",
             p("PIMCO posted most of these in mid August 2026 and prints no deadline. It warns that applications are read in phases and that later ones may not all be reviewed. So \"open\" and \"still reading\" are not the same thing.")
             + ul("<b>Live on PIMCO's site on January 2, 2027:</b> Client Management Account Analyst, Trade Support Analyst and Software Engineering.",
                  "<b>Taken down:</b> Trading Analyst, Private Strategies, Business Development Support and Wealth Strategic Accounts. One tracker still showed Trading as open in December. PIMCO's own page did not.",
                  "<b>Not on the board when we read it January 2:</b> Product Strategy.")
             + p("Last season's roles were gone by April 21, 2026, according to one tracker. A junior applying in January is late, not too late. Pick one desk and apply before classes start.")),
            ("From resume to offer",
             ol("<b>Resume review.</b> No cover letter is needed, according to one tracker.",
                "<b>Online stage.</b> Selected people take a cognitive assessment and record a one-way video interview on HireVue. Software applicants also get a coding test.",
                "<b>Live video interviews.</b> Expect questions about you and questions about markets.",
                "<b>The summer.</b> Early June to mid August. Week one is training called PIMCO Fundamentals. You get formal feedback in the middle and at the end.")
             + p("One polite warning. PIMCO says it cannot give individual guidance or introductions outside the formal process. Cold emails asking for a referral are likely wasted here. Put the hour into the bond problem below.")),
            ("The bond problem everyone should be able to do",
             problem("Example: rates rise by one point",
                     "A five-year bond pays $4 a year on $100 and trades at $100. Yields jump from 4% to 5%. What is the new price? Then check the shortcut with a duration of 4.45.",
                     [["Value of five $4 payments at 5%", "$4 x 4.3295", "$17.32"], ["Value of $100 in five years", "$100 / 1.05^5", "$78.35"],
                      ["New price", "$17.32 + $78.35", "$95.67"], ["Real drop", "$100 - $95.67", "$4.33"],
                      ["Shortcut", "4.45 x 1 point", "$4.45"]],
                     "The shortcut says $4.45, the truth is $4.33. The bond fell a little less than duration says. That gap is convexity, and saying the word at the right moment is worth more than the arithmetic.")
             + p(f"Twenty more in {a('bond-math-interview-questions', 'bond math interview questions')}.")),
            ("Who should do what, from 21 down to 17",
             tbl(["Age and year", "The rule that affects you", "Do this in January"], [
                 ["21, senior", "PIMCO says the internship is its main source for the full-time Analyst Program. Full-time applications are still read as they come", f"Look past the Analyst Program at operations, client analytics and security jobs on the board, and read the experience line. Also run {a('sales-and-trading-internship', 'bank bond desks')} and their full-time versions"],
                 ["20, junior", "You must be enrolled in fall 2027 and able to start full time between January and August 2028. Graduating early, in summer 2027, rules you out", "Apply to one open desk first. Learn the bond problem, then the yield curve, then one PIMCO fund"],
                 ["19, sophomore", "PIMCO Prep is a live webinar for second-year students of any major. The next one is planned for April 2027. It is not an application", "Watch for sign-up. The real summer 2028 jobs should open around July or August 2027"],
                 ["18, freshman", "Nothing for first-years", "Take the class that covers present value. Everything on this page rests on it"],
                 ["17, high school", "Nothing", f"Try the same math with a savings account. Then see {a('high-school-finance-internships', 'honest options at 17')}"],
             ])),
            ("Why bonds? A sample answer",
             script_block("Example, about 25 seconds",
                          "I like that a bond has an end date. With a stock you can be right for ten years and still not know why. With a bond I can write down what I get paid, when, and the two or three things that stop it. I started by tracking why my grandmother's bond fund lost money in a year when nothing defaulted. The answer was duration, and I have been reading about it since.")
             + p("Use your own reason. The test is whether you mention a real bond idea without being asked.")),
            ("Open and upcoming right now",
             openings(firm=r"pimco|blackrock|rowe", text="2027", limit=6)),
            ("Sources", sources(
                (*PM_TA, "rate, GPA, start dates (now closed)"), (*PM_CM, "rate, cities, phases"), (*PM_SE, "rate and GPA"), (*PM_TS, "rate and GPA"), (*PM_PS, "rate and closing"),
                (*PM_BN, "founding year, training week, relocation bonus"), (*PM_ST, "rate and GPA"), (*PM_GW, "rate and GPA"), (*PM_BD, "rate"), (*PM_IN, "second-to-last year rule"), (*PM_PP, "April 2027 webinar"),
                (*PM_FT, "internship as main pipeline, no introductions"), (*PM_JB, "season dates and stages"), (*PM_RD, "open roles, cover letter"), (*SIFT, "open December 21"))),
        ],
        faqs=[
            ("How much does the PIMCO internship pay?", "For summer 2027, $52.88 an hour for trading, private strategies and software, $43.26 for most client and support desks, and $37.50 for business development support."),
            ("What GPA do you need for PIMCO?", "Trading, Private Strategies, Client Management and Trade Support list 3.2 for summer 2027. Software Engineering and Product Strategy list 3.5. Wealth Strategic Accounts lists 3.3."),
            ("What is the PIMCO internship acceptance rate?", "PIMCO does not publish one. Percentages on other sites are estimates."),
            ("Can sophomores intern at PIMCO?", "The Summer Analyst Program is for students in their second-to-last year. Sophomores can join PIMCO Prep, a webinar planned for April 2027."),
            ("When does the PIMCO summer 2028 internship open?", "No date is posted. Summer 2027 roles began to appear in July 2026, with most US undergraduate desks in mid August."),
        ],
        related=["asset-management-internship", "bond-math-interview-questions", "blackrock-internship", "sales-and-trading-internship", "finance-internships-los-angeles", "hirevue-investment-banking", "state-street-internship", "junior-year-finance-internships"],
        cta=("Bond questions are the ones finance majors skip. Drill price, yield and duration in 5 minutes, free.", "Start training free", "#train"),
    ),

    # ------------------------------------------------------------------ 8. State Street
    dict(
        slug="state-street-internship", parent="asset-management-internship",
        h1="State Street internship: seats open about two weeks at a time",
        title="State Street Internship 2027: Open Seats, Deadlines | M&A Prep",
        desc="State Street posts internships one seat at a time, open about two weeks each. What was open in January 2027, the January 4 deadlines, pay and who can apply.",
        short="The State Street internship is posted one seat at a time, and many stay up for less than three weeks. On January 2, 2027 two summer 2027 seats near Boston were open until January 4, and a January to June seat until January 5. Postings list $41,600 to $65,000 a year, about $800 to $1,250 a week.",
        lede=["If you are a junior with no summer job in January, put this one on your list. The State Street internship does not open once and close. Small teams post one seat each, leave it up for about two weeks and take it down. New ones were still appearing in the third week of December.",
              "That is good news if you check often and bad news if you check once. The dates below will go stale quickly. The pattern should hold longer."],
        sections=[
            ("Deadlines, nearest first",
             tbl(["Seat", "Where", "Who it asks for", "Apply by"], [
                 [f"{ext(SS_PJ, 'Project Manager at Charles River')}, June 7 to August 14, 2027", "Burlington MA", "A student in business, IT, project management or a related field", "<b>January 4, 2027</b>"],
                 [f"{ext(SS_CR, 'Sales Enablement at Charles River')}, June 7 to August 14, 2027", "Burlington MA", "A bachelor's or master's student", "<b>January 4, 2027</b>"],
                 [f"{ext(SS_DE, 'Data Engineering and Product')}, January to June 2027", "Quincy MA", "Python and SQL skills. Underclassmen may apply", "<b>January 5, 2027</b>, moved from December 31"],
             ])
             + p("These were the only three student seats on the firm's board on January 2. Five others from December are gone: Alpha, Data Intelligence, AI Risk, Index Strategy and Full Stack Development. None of the postings we opened asked for a finance major only.",
                 "Reading this after January 5? Go to the board and search \"2027\" and \"internship\". The pattern further down says what to expect.",
                 "Pay is the same line on nearly every posting: $41,600 to $65,000 a year for the Boston area. As an hourly rate that is $20.00 to $31.25.")),
            ("Two businesses, one name",
             p("State Street does two very different jobs. Know which one you applied to before you talk to anyone.")
             + tbl(["", "The bank side", "State Street Investment Management"], [
                 ["What it does", "Holds and counts other people's investments: safekeeping, fund accounting, administration, trading software", "Runs money itself, mostly index funds and ETFs. $5.9 trillion"],
                 ["Teams with interns", "Alpha, Charles River, Data Intelligence, risk, product, technology", "Index strategy, US wealth, client portfolios"],
                 ["Good fit if you like", "Systems, data, controls, how markets work underneath", "Funds, clients, markets"],
             ])
             + script_block("Example answer: what does State Street do?",
                            "When a pension fund buys a stock, someone has to hold it, count it, price it every night and collect the dividend. State Street does that for big investors. It also sells the software they trade on. Separately, it runs its own index funds. I'm applying to the first part because I like being the person who makes sure the number is right.")),
            ("How fast a seat disappears",
             tbl(["Seat that already closed", "Up", "Gone", "Days"], [
                 ["Quantitative Risk (Clifton NJ)", "Nov 25", "Nov 28", "3"],
                 ["Investment Solutions Group", "Nov 25", "Nov 29", "4"],
                 ["Strategic Risk", "Dec 9", "Dec 18", "9"],
                 ["Data Intelligence (Boston)", "Dec 17", "Dec 30", "13"],
                 ["Liquidity Product", "Dec 2", "Dec 16", "14"],
                 ["Alpha (Boston)", "Dec 16", "Dec 30", "14"],
                 ["Market Risk", "Dec 1", "Dec 18", "17"],
                 ["US Wealth", "Nov 3", "Nov 28", "25"],
             ])
             + p("Now the useful part. Closed seats come back. A Data Intelligence internship closed December 1, and a new one for the same team went up December 17. The full-time Alpha program had a September 18 deadline, then returned in December for about three days. If you miss a team, keep it on your list.")),
            ("The January to June door",
             p("State Street also posts full-time internships that run January to June 2027. One was left on January 2, the data seat in the first table. It needs at least 30 hours a week, four days in the office, and no future visa sponsorship. It wants real Python and SQL work, not just a class.",
               "One line in that posting is rare: \"Underclassmen may apply.\" A freshman or sophomore who lives near Boston and can take a light semester could get six months of experience before most classmates have a first internship. Talk to your adviser about credits and aid before you say yes. "
               + f"More on this route: {a('off-cycle-finance-internships', 'off-cycle internships')}.")),
            ("Your next seven days, by class",
             tbl(["Year", "Plan"], [
                 ["<b>Junior (20)</b>", "Day 1: the two Charles River seats, if it is still January 4 or earlier. Then check the board every Monday and Thursday through March. The US Wealth seat, now closed, asked for students graduating December 2027 or May 2028, which is you"],
                 ["<b>Senior (21)</b>", "Internships want current students, so go to Professional Development Programs: two years, rotating jobs, for new graduates. The Alpha one starts July 2027, lists $52,000 to $84,760, and took December 2026 and May 2027 graduates. It closed December 21, 2026, for the second time. Watch for others and for plain entry-level jobs in the same category"],
                 ["<b>Sophomore (19)</b>", "Read each posting for class year. Some name none, and then you can apply. The Markets team opened its rising senior program October 26, 2026. If that repeats, late October 2027 is your start for summer 2028"],
                 ["<b>Freshman (18)</b>", "The January to June data seat is the only one we found that invites you in writing. Without coding projects, build two this spring and try the next round"],
                 ["<b>High school senior (17)</b>", f"No program found. If you are headed to a Boston school, State Street is a strong first internship to aim at. Other local names: {a('finance-internships-boston', 'Boston finance internships')}"],
             ])),
            ("A one-evening kit for two-week windows",
             ol("One resume in PDF, with a tools line: Excel, PowerPoint, and any Python, SQL, Power BI or Tableau you can prove.",
                "One 90-word paragraph on why you want this side of finance. Change the team name and one sentence each time.",
                "One project you can show on screen in three minutes. For Data Intelligence, price ten grocery items for two weeks and chart them. It is a tiny version of what the team sells.",
                "One story about finding an error. Risk and operations teams ask for it in some form.",
                "A folder with your transcript and work papers. Hunting for them costs people a deadline.",
                "A tracker sheet: seat, job number, date posted, date closing, date applied.")
             + p("One site that follows the firm lists the stages as an online assessment, then a video interview. State Street does not list stages on its early careers page.")),
            ("Open and upcoming right now",
             p("State Street seats turn over too fast for a monthly check, so use the firm's board for those. These are other asset managers in our tracker.")
             + openings(firm=r"state street|blackrock|pimco|rowe", text=r"2027|state street", limit=6)),
            ("Sources", sources(
                (*SS_PJ, "dates, pay, who can apply"), (*SS_CR, "dates, pay, place"), (*SS_AL, "dates and pay (now closed)"), (*SS_DI, "team and dates (now closed)"), (*SS_AI, "dates (now closed)"),
                (*SS_IX, "fund size (now closed)"), (*SS_DE, "end date, hours, underclassmen line, sponsorship"), (*SS_FS, "now closed"), (*SIFT, "posting dates and apply-by dates"),
                (*SS_LS, "opening and closing dates of past seats"), (*SS_WE, "graduation dates asked (now closed)"), (*SS_EC, "two-year programs"), (*SS_PD, "program pay, classes and December end date (now closed)"),
                (*SS_PL, "September deadline"), (*SS_JB, "October 26 opening"), (*SS_RD, "stages"))),
        ],
        faqs=[
            ("Is State Street still hiring interns for summer 2027?", "Yes, as of January 2, 2027, but only just. Two Charles River seats in Burlington, Massachusetts close January 4. New seats went up in the weeks of December 1, 8 and 14, so check the board twice a week."),
            ("How much does State Street pay interns?", "Summer 2027 postings in the Boston area list $41,600 to $65,000 a year, which is $20.00 to $31.25 an hour."),
            ("Can freshmen or sophomores intern at State Street?", "Some can. The January to June 2027 data posting, open until January 5, says underclassmen may apply. Other postings name no class year."),
            ("When does the State Street summer 2028 internship open?", "No date is posted. The summer 2027 season opened October 26, 2026 with a Markets program and kept adding seats through mid December."),
            ("What is the State Street internship acceptance rate?", "State Street does not publish one."),
        ],
        related=["asset-management-internship", "risk-management-internship", "finance-internships-boston", "fidelity-internship", "northern-trust-internship", "off-cycle-finance-internships", "no-internship-junior-year-finance", "finance-rotational-programs"],
        cta=("Two-week windows are easy to miss. Follow the firms you want and see new openings in one place, free.", "See the openings tracker", "#recruit"),
    ),
]

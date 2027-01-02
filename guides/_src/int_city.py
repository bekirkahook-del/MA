#!/usr/bin/env python3
"""Finance internships by city (Jan 2, 2027): ten pages.

New York, Chicago, Boston, Charlotte, Dallas, Houston, San Francisco, Philadelphia, Atlanta, Los Angeles.
Each page is built from jobs read on the firm's own system on January 1 or 2, 2027. Pay, dates and class years
link to the posting. Rows marked "copy" were read on a job board or a college career site.
S holds every source: key -> (name, url, what we read there). Closed postings stay in Sources only.
Built by career_build.py. Not run on its own.
"""
from careerkit import a, card, mail, ol, openings, p, problem, qa, script_block, sources, tbl, ul

PILLAR = "finance-internships"
WD = "myworkdayjobs.com/en-US"
WFJ = f"https://wf.wd1.{WD}/WellsFargoJobs/job"
TRU = f"https://truist.wd1.{WD}/Careers/job"
HLC = f"https://hl.wd1.{WD}/Campus/job"
CITI = f"https://citi.wd5.{WD}/2/job"
GUG = f"https://guggenheim.wd1.{WD}/Guggenheim_Careers_Campus/job"
MUF = f"https://mufgub.wd3.{WD}"
VOY = f"https://godirect.wd5.{WD}/voya_jobs/job"
PROT = f"https://roberthalf.wd1.{WD}/ProtivitiGraduate/job"
CIBC = f"https://cibc.wd3.{WD}/campus/job"
BMO = f"https://bmo.wd3.{WD}/External/job/Chicago-IL-USA"
BARC = f"https://barclays.wd3.{WD}/External_Career_Site_Barclays/job"
PJT = f"https://pjtpartners.wd1.{WD}/Students/job"
GH = "https://job-boards.greenhouse.io"

S = {}


def add(**rows):
    for k, v in rows.items():
        assert k not in S, k
        S[k] = v


def x(key, text):
    """Link to the posting or page a row came from."""
    return f'<a href="{S[key][1].replace("&", "&amp;")}" rel="noopener">{text}</a>'


def srcs(*keys, note=""):
    return sources(*[(S[k][0], S[k][1]) for k in keys], note=note)


def op(*args, **kw):
    return openings(*args, **kw).replace("\u2013", " to ")


ALERTS = '<a href="/tools/internship-alerts/">free email alerts</a>'
CALC = '<a href="/tools/recruiting-timeline-calculator/">recruiting timeline calculator</a>'
SAFE = "Under 18? Use a school email, tell a parent or teacher who you are writing to, and keep any meeting on a school call or in a public place."

# ------------------------------------------------------------ used on more than one page
add(
    lbr=("Federal Reserve, large commercial banks, September 30, 2026", "https://www.federalreserve.gov/releases/lbr/current/", "Insured US commercial banks with $300 million or more in assets, ranked by assets, with the city each is headquartered in"),
    f500=("Greater Houston Partnership, Economy at a Glance, June 2026", "https://wpb.houston.org/app/uploads/2026/06/Glance-June-2026-Final.pdf", "2026 Fortune 500 headquarters by metro: New York 62, Houston 27, Chicago 27, Dallas 24, San Jose 22, San Francisco 20, Atlanta 14, Boston 14"),
    osc=("New York State Comptroller, securities industry report, October 2026", "https://www.osc.ny.gov/press/releases/2026/10/wall-street-first-half-profits-soar-nearly-46-billion", "NYC securities jobs 207,400 in 2025; average salary including bonus $561,770; Texas 91,800 securities jobs, up 18,800 since 2019"),
    calaw=("California Labor Commissioner, Equal Pay Act", "https://www.dir.ca.gov/dlse/california_equal_pay_act.htm", "Employers with 15 or more employees must put the pay scale in job postings"),
    wfib=("Wells Fargo, 2028 investment banking, New York and Charlotte", f"{WFJ}/NEW-YORK-NY/XMLNAME-2028-Investment-Banking-Summer-Internship---Early-Careers_R-588577", "$2,115 a week in both cities, 10 weeks, graduating December 2028 or May/June 2029, posting ends January 24, 2027, no sponsorship"),
    wfcb=("Wells Fargo, 2028 corporate banking, New York and Charlotte", f"{WFJ}/NEW-YORK-NY/XMLNAME-2028-Corporate-Banking-Summer-Internship---Early-Careers_R-592632-1", "$1,923 a week in both cities, posting ends January 24, 2027"),
    wfmk=("Wells Fargo, 2028 markets, New York, Charlotte, Houston", f"{WFJ}/NEW-YORK-NY/XMLNAME-2028-Markets-Summer-Analyst-Program---Early-Careers_R-592833", "$53 an hour, limited seats in Houston, posting ends January 24, 2027"),
    wfcre=("Wells Fargo, 2028 commercial real estate, New York, Charlotte, Dallas, Chicago", f"{WFJ}/NEW-YORK-NY/XMLNAME-2028-Commercial-Real-Estate-Summer-Analyst-Program---Early-Careers_R-592847", "$48 to $53 an hour, 10 weeks, graduating December 2028 to June 2029, posting ends January 24, 2027"),
    wfca=("Wells Fargo, 2028 investment banking, California", f"{WFJ}/SAN-FRANCISCO-CA/XMLNAME-2028-Investment-Banking-Summer-Internship---Early-Careers--California-_R-588587", "$53 an hour in San Francisco (tech, media, telecom, M&A) and Los Angeles (financial sponsors), posting ends January 24, 2027"),
    wfcreca=("Wells Fargo, 2028 commercial real estate, California", f"{WFJ}/SAN-FRANCISCO-CA/XMLNAME-2028-Commercial-Real-Estate-Summer-Analyst-Program-CA---Early-Careers_R-591027", "San Francisco, Irvine, Los Angeles, $48 to $53 an hour"),
    truib=("Truist, 2028 investment banking, Atlanta, New York, Charlotte", f"{TRU}/Atlanta-GA/XMLNAME-2028-Investment-Banking-Summer-Analyst---Industry-Coverage---Real-Estate-Investment-Banking--Internship-_R0123139-1", "$48 an hour, about 10 weeks, graduating December 2028 or May/June 2029, posted January 1, comes down January 16, 2027, no sponsorship"),
    truco=("Truist, 2028 corporate banking, Charlotte, Atlanta, New York", f"{TRU}/Charlotte-NC/XMLNAME-2028-Corporate-Banking-Summer-Analyst_R0123233", "$48 an hour, comes down January 15, 2027"),
    trust=("Truist, 2028 sales and trading, New York, Atlanta, Charlotte", f"{TRU}/New-York-NY/XMLNAME-2028-Sales---Trading-Summer-Analyst--Internship-_R0123156-1", "$48 an hour, comes down January 16, 2027"),
    hunt=("Huntington, 2028 corporate and investment banking, five cities", f"https://huntington.wd12.{WD}/HNBcareers/job/Columbus-OH/Summer-2028-Corporate-and-Investment-Banking-Intern_R0078823", "Columbus, New York, Chicago, Charlotte, Houston; comes down February 5, 2027; no pay shown"),
    hlpv=("Houlihan Lokey, summer 2028 portfolio valuation, nine cities", f"{HLC}/Summer-2028-Financial-Analyst--Class-of-2029---Portfolio-Valuation-and-Fund-Advisory-Services---Multiple-Locations_R3802", "$85,000 to $95,000 annual rate; Atlanta, Los Angeles, San Francisco, New York, Boston, Chicago, Dallas, Houston, Washington; graduating December 2028 to June 2029"),
    hlto=("Houlihan Lokey, summer 2028 transaction opinions, five cities", f"{HLC}/Dallas-TX-USA/Summer-2028-Financial-Analyst--Class-of-2029---Transaction-Opinions---Multiple-Locations_R3805", "$100,000 annual rate; Dallas, Atlanta, Houston, New York, Chicago"),
    hldd=("Houlihan Lokey, summer 2028 due diligence, five cities", f"{HLC}/Dallas-TX-USA/Summer-2028-Financial-Analyst--Class-of-2029----Transaction-Advisory-Services---Financial-and-Accounting-Due-Diligence-Reporting---Multiple-Locations_R3804", "$80,000 to $86,000 annual rate; accounting majors eligible for a CPA license"),
    hlcs=("Houlihan Lokey, 2027 full-time complex securities, New York and Los Angeles", f"{HLC}/New-York-NY-USA/XMLNAME-2027-Financial-Analyst--Corporate-Valuation-Advisory-Services--Complex-Securities---Multiple-Locations_R3792", "$85,000, graduating November 2026 to June 2027"),
    honey=("Honeywell, Future Finance Leaders internship", "https://careers.honeywell.com/en/sites/Honeywell/job/155510", "$24.50 an hour; Charlotte headquarters, Atlanta, Houston, Rosemont; 3.0 GPA; relocation and short-term housing help if you live 50 or more miles away; apply before March 31, 2027"),
    ibstr=("Corient, equity strategy intern, Boston, Chicago, New York", f"https://ci.wd3.{WD}/CORIENT_EXTERNAL_CAREER-SITE/job/Individual-Equity-Strategy-Intern--Summer-2027-_JR5861", "$37.50 to $40 an hour, rising seniors, age 18 or older"),
    vgc2c=("Vanguard, College to Corporate, advice track", f"https://vanguard.wd5.{WD}/vanguard_external/job/College-to-Corporate---Advice_177482", "Malvern, Charlotte, Dallas/Fort Worth, Scottsdale; posted November 12, 2026"),
    fidcf=("Fidelity, 2027 full-time corporate finance", f"https://fmr.wd1.{WD}/targeted/job/Westlake-TX/XMLNAME-2027-Undergraduate-Full-Time---Corporate-Finance_2133637", "$55,000 to $105,000; Westlake TX, Boston, Jersey City, Smithfield RI"),
    fidyou=("Fidelity, 2027 FidYOU full-time program", f"https://fmr.wd1.{WD}/targeted/job/Westlake-TX/XMLNAME-2027-Undergraduate-Full-Time--Analyst-----FidYOU-Program_2135271", "$44,000 to $87,000; six locations including Westlake TX and Boston"),
    voyafa=("Voya, financial analyst intern, Atlanta, Hartford, New York", f"{VOY}/Atlanta-GA/Financial-Analyst-Intern_JR0033537", "$23 to $27 an hour, posted December 28, 2026"),
    mufca=("MUFG, 2028 corporate and investment banking, San Francisco and Los Angeles", f"{MUF}/MUFG-EarlyCareers/job/XMLNAME-2028-Corporate--Investment-Banking-and-Markets--CIB-M--Summer-Analyst-Program---GCIB---San-Francisco---Los-Angeles--CA_10081031-WD", "$45 an hour, June 5 to August 11, 2028, 3.3 GPA preferred, graduating winter 2028 or spring 2029"),
    pimco=("PIMCO, client management intern, Newport Beach, Austin, New York", f"https://pimco.wd1.{WD}/pimco-careers/job/XMLNAME-2027-Summer-Intern---Client-Management-Account-Analyst--US_R106624", "$43.26 an hour, 10 weeks, graduating December 2027 to June 2028"),
    stripe=("Stripe, finance and strategy intern", "https://stripe.com/jobs/search?gh_jid=8496305", "Application window closes January 29, 2027; 12 weeks, summer 2027, San Francisco or New York, graduating December 2027 to June 2028"),
)
# ================================================================== New York
add(
    jsamp=("Jane Street, Academy of Math and Programming", "https://www.janestreet.com/join-jane-street/programs-and-events/amp/", "Class of 2027 high school graduates, New York, June 28 to July 30, 2027, apply by March 11, 2027; tuition, housing, meals and travel covered, $5,000 scholarship"),
    jsfttp=("Jane Street, first-year program", "https://www.janestreet.com/join-jane-street/programs-and-events/fttp/", "A few days of classes and a mock trading game for first-year students, accepting applications"),
    cit=("Citadel and Citadel Securities, discover day", "https://www.citadel.com/careers/programs-and-events/discover-citadel/", "Two days in New York in early April 2027 for students graduating December 2028 to June 2030, apply by March 5, 2027"),
    ladders=("NYC Ladders for Leaders", "https://www.nyc.gov/site/dycd/services/jobs-internships/about-nyc-ladders-for-leaders.page", "Ages 16 to 24, lives in the five boroughs, earlier work or volunteer experience, 30 hours of training; last deadline shown January 16, 2026"),
    syep=("NYC Summer Youth Employment Program", "https://www.nyc.gov/site/dycd/services/jobs-internships/about-syep.page", "Ages 14 to 24, lottery; 2026 deadline March 13, 2026"),
    nylaw=("New York State Department of Labor, pay transparency", "https://dol.ny.gov/pay-transparency", "Job postings must show a pay range"),
    nyfedj=("New York Fed, junior summer analyst", "https://www.newyorkfed.org/careers/student-programs-and-internships/junior-summer-analyst-program", "2027 applications closed, back in September 2027"),
    nyfeds=("New York Fed, sophomore program", "https://www.newyorkfed.org/careers/student-programs-and-internships/sophomore-career-exploration-program", "2027 applications closed, back in September 2027"),
    stevens=("Stevens Institute of Technology, summer intern housing", "https://www.stevens.edu/page-basic/summer-intern-housing-rates", "Hoboken, May 31 to August 8, 2027; shared double $3,150 for 6 weeks, $4,200 for 8, $5,250 for 10; $500 deposit"),
    icapdd=("iCapital, investment due diligence", f"{GH}/icapitalnetwork/jobs/8959236002", "$43.50 an hour plus relocation and transport stipends, June 9 to August 6, rising juniors and seniors"),
    icapcf=("iCapital, corporate finance", f"{GH}/icapitalnetwork/jobs/8937982002", "$43.50 an hour, June 9 to August 6, graduating 2028 or 2029"),
    hood=("Robinhood, corporate finance", "https://boards.greenhouse.io/robinhood/jobs/8357464", "$33 an hour"),
    galst=("Galaxy, sales and trading", f"{GH}/galaxydigitalservices/jobs/6242350004", "$55 an hour, June 7 to August 6, 2027, graduating December 2027 to June 2028"),
    schon=("Schonfeld, compensation accounting intern", f"{GH}/schonfeld/jobs/8171705", "$100,000 to $115,000 annual rate, summer 2027, posted November 13, 2026"),
    mzwk=("Mizuho, workout and restructuring intern", f"https://mizuho.wd1.{WD}/Mizuho_Confidential/job/New-York-NY-1271-AOA6th-Ave/XMLNAME-2027-Portfolio-Management_R7551", "$35 an hour, graduating December 2027 to June 2028"),
    mzfi=("Mizuho, fixed income trading, derivatives", f"https://mizuho.wd1.{WD}/Mizuho_Confidential/job/New-York-NY-1271-AOA6th-Ave/Summer-2027-Fixed-Income-Sales-and-Trading-Internship---Derivatives-Risk-Solutions-Americas_R7585", "$2,115.38, graduating May 2028"),
    voyair=("Voya, investor relations", f"{VOY}/New-York-NY/Investor-Relations-Intern_JR0033493", "$23 an hour, posted December 28, 2026"),
    p72=("Point72, sector analyst internship", f"https://boards.greenhouse.io/point72/jobs/8885715002", "$100,000 annual rate, prorated"),
    mzma=("Mizuho, 2027 M&A analyst, New York", f"https://mizuho.wd1.{WD}/Mizuho_Confidential/job/New-York-NY-1271-AOA6th-Ave/XMLNAME-2027-M-A-Analyst---New-York_R7457", "$110,000"),
    stepfs=("StepStone, 2027 private equity analyst", "https://www.stepstonegroup.com/current-opportunities/?gh_jid=8112319", "$112,500, graduating December 2026 to June 2027, rolling"),
    voyaeq=("Voya, equity research associate, entry level", f"{VOY}/New-York-NY/IM-Entry-Level-Analyst-Program---Equity-Research-Associate_JR0033435", "$75,000 to $90,000, starts July 2027"),
    affirm=("Affirm, capital markets specialist, early career", f"{GH}/affirm/jobs/8205833003", "$137,500 on-target pay, spring 2027 graduates"),
    pjtny=("PJT Partners, 2028 strategic advisory, New York", f"{PJT}/XMLNAME-2028-Summer-Analyst---Strategic-Advisory--New-York-_R0003627", "$120,000 annual rate, 10 weeks"),
    gugny=("Guggenheim, 2028 investment banking, New York", f"{GUG}/New-York-City-NY--US/XMLNAME-2028-Guggenheim-Securities-Investment-Banking-Summer-Analyst---New-York-Generalist-Program_14974", "$110,000 annual rate, 10 weeks"),
    bw=("Bridgewater, 2028 investment associate intern", f"{GH}/bridgewater89/jobs/8937917002", "$71,000 total for 8 weeks"),
    sculp=("Sculptor, 2028 real estate intern", f"https://sculptor.wd12.{WD}/Sculptor_External_Career_Site/job/Real-Estate-Intern--Acquisitions--Summer-2028_JR1104", "$115,000 to $125,000 annual rate, class of 2029, closes April 16, 2027"),
    gsny=("Goldman Sachs, 2028 investment banking, New York", "https://higher.gs.com/roles/189903", "Accepting applications, checked January 2, 2027"),
)
NYC = dict(
    slug="finance-internships-nyc", parent=PILLAR,
    h1="Finance internships in NYC: who is still hiring for summer 2027",
    title="Finance Internships NYC, Summer 2027: Open Jobs | M&A Prep",
    desc="Finance internships in NYC for summer 2027 and 2028, with posted pay from $23 to $55 an hour, close dates, high school programs and the real cost of a room.",
    short="Finance internships in NYC are still open for summer 2027, mostly outside the big banks. Postings live on January 2, 2027 pay $23 to $55 an hour at firms like Voya, Robinhood, iCapital and Galaxy. Banks are already hiring for summer 2028. High school seniors can apply to Jane Street's free summer program until March 11.",
    lede=[f"New York is still the center of American finance, and state law makes employers print the pay. That second part helps you. Below are finance internships in NYC for summer 2027, with the number next to each one, then the 2028 bank programs, then what you can do at 17 or 18.",
          f"Every link was checked January 1 or 2. For the map of job types, start at {a(PILLAR, 'finance internships')}."],
    sections=[
        ("The city in four numbers",
         tbl(["Number", "What it is"], [
             ["207,400", f"Securities industry jobs in the city in 2025, the most since 2000 ({x('osc', 'state comptroller')})"],
             ["$561,770", "Average securities salary with bonus in 2025. That average includes people who own boats. You are not the average yet."],
             ["62", f"Fortune 500 headquarters in the metro area in 2026, first in the country ({x('f500', 'Houston partnership count')}). Each one has a finance department."],
             ["$23 to $55", "Hourly pay range on the summer 2027 postings below"]])
         + p(f"New York State {x('nylaw', 'requires a pay range')} in job ads. If an NYC posting hides the pay, treat that as a fact about the employer.")),
        ("Juniors: summer 2027 seats open right now",
         tbl(["Employer and team", "Pay", "Posted", "Who it takes"], [
             [x("schon", "Schonfeld, compensation accounting"), "$100,000 to $115,000 annual rate, about $1,923 to $2,212 a week", "Nov 13", "Class year not printed"],
             [x("galst", "Galaxy, sales and trading"), "$55/hr", "Nov 3", "Graduating Dec 2027 to June 2028"],
             [x("mzfi", "Mizuho, bond and derivatives desk"), "$2,115 a week", "Nov 24", "Graduating May 2028"],
             [x("p72", "Point72, sector analyst"), "$100,000 a year, prorated (about $1,923 a week)", "Oct 14", "Class year not printed"],
             [x("icapcf", "iCapital, corporate finance") + " or " + x("icapdd", "due diligence"), "$43.50/hr plus moving and transport stipends", "Nov 18 to 23", "Rising juniors and rising seniors"],
             [x("mzwk", "Mizuho, workout and restructuring"), "$35/hr", "Nov 13", "Graduating Dec 2027 to June 2028"],
             [x("hood", "Robinhood, corporate finance"), "$33/hr", "Nov 13", "Class year not printed"],
             [x("voyair", "Voya, investor relations"), "$23/hr", "Dec 28", "Anyone in a bachelor's program. No class year and no term printed, so ask about summer."],
             [x("stripe", "Stripe, finance and strategy"), "Not shown", "Dec 17", "Graduating Dec 2027 to June 2028. Closes January 29."]])
         + p("Look at the Posted column. Eight of these nine went up in November or December. That is the New York calendar for you: banks fill first, then funds and tech companies post in late fall.")),
        ("Seniors: full-time jobs that start in 2027",
         ul(f"{x('affirm', 'Affirm')}, capital markets specialist: $137,500 on-target pay for spring 2027 graduates.",
            f"{x('stepfs', 'StepStone')}, private equity analyst: $112,500, for people graduating December 2026 to June 2027. Reviewed as applications arrive.",
            f"{x('mzma', 'Mizuho')}, M&amp;A analyst: $110,000.",
            f"{x('hlcs', 'Houlihan Lokey')}, complex securities valuation: $85,000, New York or Los Angeles.",
            f"{x('voyaeq', 'Voya')}, equity research associate: $75,000 to $90,000, starting July 2027.")
         + p(f"Banks offer these seats to last summer's interns first. {a('full-time-investment-banking-recruiting', 'Full-time recruiting')} covers how leftover seats get filled.")),
        ("Sophomores: the 2028 window is open today",
         tbl(["Program", "Posted pay", "Date to know"], [
             [x("bw", "Bridgewater, investment associate"), "$71,000 for 8 weeks. Yes, in total, for 8 weeks.", "None listed"],
             [x("pjtny", "PJT Partners, strategic advisory"), "$120,000 annual rate, about $2,308 a week", "None listed"],
             [x("gugny", "Guggenheim, investment banking"), "$110,000 annual rate, about $2,115 a week", "None listed"],
             [x("gsny", "Goldman Sachs, investment banking"), "On the application page", "Opened around January 1"],
             [x("trust", "Truist, sales and trading"), "$48/hr", "Comes down January 16"],
             [x("wfib", "Wells Fargo, investment banking"), "$2,115 a week", "Last day January 24"],
             [x("sculp", "Sculptor, real estate"), "$115,000 to $125,000 annual rate", "April 16"]])
         + p(f"Want to see a trading floor before you commit? {x('cit', 'Citadel and Citadel Securities')} run a two-day visit in New York in early April for students graduating December 2028 to June 2030. Apply by March 5.",
             f"The New York Fed's {x('nyfedj', 'junior')} and {x('nyfeds', 'sophomore')} programs are closed for 2027. Both come back in September.")),
        ("Ages 17 and 18: what a high schooler can really get in New York",
         card("Jane Street AMP", tag="Best offer in the city for a 17-year-old", items=[
             f"Five weeks in New York, June 28 to July 30, 2027, for the high school class of 2027 ({x('jsamp', 'details')}).",
             "Free. Housing, meals, travel and tuition are covered, and finishers get a $5,000 scholarship.",
             "It is math and programming, not banking, and it is meant for students who have faced barriers to advanced STEM classes.",
             "Apply by March 11, 2027, 11:59 pm Eastern."])
         + ul(f"<b>Live in the five boroughs?</b> {x('ladders', 'Ladders for Leaders')} places people 16 to 24 in paid internships after 30 hours of training. You need some earlier work or volunteering. Last winter's deadline was January 16, and the 2027 date was not posted when we looked, so check the page today.",
              f"<b>{x('syep', 'Summer Youth Employment Program')}:</b> ages 14 to 24, by lottery. Last year's deadline was March 13.",
              f"<b>First year of college:</b> {x('jsfttp', 'Jane Street runs a few days')} of classes and mock trading for first-years, and our tracker has it in New York March 21 to 25 with a January 31 deadline.",
              f"<b>Everyone else:</b> the large banks we checked do not list a summer 2027 internship for current high school students. {a('high-school-finance-internships', 'This guide')} has the options that do exist. {SAFE}")),
        ("Run the rent before you say yes",
         problem("The Hoboken room test (our example)",
                 f"{x('stevens', 'Stevens')} in Hoboken, New Jersey rents shared doubles to interns from May 31 to August 8, 2027: $5,250 for 10 weeks, plus a $500 deposit. You have two offers, both 10 weeks at 40 hours.",
                 [("Offer A at $23 an hour", "$23 x 40 x 10", "$9,200 before tax"),
                  ("Offer B at $33 an hour", "$33 x 40 x 10", "$13,200 before tax"),
                  ("Room as a share of A", "$5,250 / $9,200", "57%"),
                  ("Room as a share of B", "$5,250 / $13,200", "40%")],
                 "The $10 an hour gap is $4,000, which covers most of the room. Ask for a relocation stipend before you accept the lower one. iCapital prints one in its posting, so the question is normal.")
         ),
        ("Open and upcoming right now", op(text=r"\bNYC\b|New York", limit=8)),
        ("Sources", srcs("osc", "f500", "nylaw", "schon", "galst", "mzfi", "p72", "icapcf", "icapdd", "mzwk", "hood", "voyair", "stripe", "affirm", "stepfs", "mzma", "hlcs", "voyaeq", "bw", "pjtny", "gugny", "gsny", "trust", "wfib", "sculp", "cit", "nyfedj", "nyfeds", "jsamp", "jsfttp", "ladders", "syep", "stevens")),
    ],
    faqs=[
        ("Are there finance internships in NYC for high school students?", "A few. Jane Street's free five-week program in New York takes 2027 high school graduates, with a March 11, 2027 deadline. Ladders for Leaders takes city residents aged 16 to 24."),
        ("How much do finance interns make in New York?", "On the summer 2027 postings we checked January 2, pay runs from $23 an hour at Voya to $55 an hour at Galaxy, and a few funds post annual rates of $100,000 or more. Bank programs for 2028 post about $2,115 a week, and PJT Partners works out to about $2,308."),
        ("Is it too late for summer 2027 in New York?", "Not outside the largest banks. The table on this page has nine lines of live postings, and Stripe and Voya put theirs up on December 17 and 28."),
        ("When do NYC finance internships open?", "Banks opened many summer 2028 programs in December 2026 and on January 1, 2027, about 18 months early. Funds, tech companies and corporate finance teams posted summer 2027 roles mainly from September to December."),
    ],
    related=["investment-banking-internship", "junior-year-finance-internships", "high-school-finance-internships", "finance-internship-deadlines", "goldman-sachs-internship", "jane-street-internship", "finance-internships-philadelphia", "corporate-finance-internship"],
    cta=("Build your New York target list and get the deadlines in order.", "Open the recruiting tracker", "#recruit"),
)
# ================================================================== Chicago
add(
    illaw=("Illinois Department of Labor, pay transparency", "https://labor.illinois.gov/laws-rules/conmed/equal-pay-act-salary-transparency.html", "Employers with 15 or more employees must show pay and benefits in postings after January 1, 2025"),
    imcra=("IMC, research analyst intern", "https://job-boards.eu.greenhouse.io/imc/jobs/4823946101", "$165,000 base rate, 10 weeks from June 7, 2027, graduating September 2027 to July 2028, no sponsorship"),
    imclp=("IMC, Launchpad quant trading program", "https://job-boards.eu.greenhouse.io/imc/jobs/5040483101", "Chicago, posted December 1, 2026, graduating September 2028 to July 2029"),
    optff=("Optiver, FutureFocus Quants 2027", "https://www.optiver.com/join-us/jobs/8843445002/?gh_jid=8843445002", "Five-day program in Chicago, STEM majors graduating December 2028 to June 2030"),
    akuna=("Akuna Capital, trading sneak peek for women", "https://www.akunacapital.com/careers/job/8011686/?gh_jid=8011686", "May 24 to 26 or May 27 to 28, 2027, Chicago; travel and housing covered; graduating December 2027 to July 2028"),
    peak=("PEAK6, trading internship for women", f"https://peak6group.wd1.{WD}/PEAK6/job/Trading-Internship-for-Women--Summer-2027_JR105061", "$60 to $75 an hour, travel and housing paid, graduating December 2027 to June 2028"),
    bmofin=("BMO, finance analyst intern", f"{BMO}/Finance-Analyst--Summer-2027--Co-op-Internship----10-Weeks_R260032868-1", "$45,000 to $95,000 annual range, application deadline January 14, 2027"),
    bmorisk=("BMO, risk analyst intern", f"{BMO}/Risk-Analyst--Summer-2027--Co-op-Internship----10-Weeks_R260032864-1", "Application deadline January 14, 2027"),
    bmogov=("BMO, governance and controls intern", f"{BMO}/Governance-and-Controls-Analyst--Summer-2027--Co-op-Internship----10-Weeks_R260035185", "Application deadline January 14, 2027"),
    harfi=("Harris Associates, fixed income internship", f"{GH}/harrisprivatejobboard/jobs/4737230006", "$100,000 annual rate, May to August 2027, written lending question"),
    harpw=("Harris Associates, private wealth internship", f"{GH}/harrisprivatejobboard/jobs/4737464006", "$30 an hour, 12 weeks, current sophomores"),
    har28=("Harris Associates, 2028 equity research internship", f"{GH}/harrisprivatejobboard/jobs/4702510006", "$8,300 a month, May to August 2028"),
    kbracf=("KBRA, corporate credit funds, Chicago", f"{GH}/krollbondratingagency/jobs/8971580002", "$26 an hour, June 2 to August 5, 2027, no sponsorship"),
    kbrafi=("KBRA, financial institutions, Chicago", f"{GH}/krollbondratingagency/jobs/8971556002", "$26 an hour, June 2 to August 5, 2027"),
    corchi=("Corient, wealth management intern, Chicago", f"https://ci.wd3.{WD}/CORIENT_EXTERNAL_CAREER-SITE/job/Wealth-Management-Intern--Summer-2027--Chicago-_JR6144", "$35.50 an hour, rising sophomores welcome, age 18 or older"),
    bairdpw=("Baird, private wealth intern, Chicago", f"https://baird.wd1.{WD}/Hidden/job/Internship---Private-Wealth-Management--Chicago--IL-Summer-2027-_R20261121", "$20 an hour, starts June 2027, graduating December 2027 or later"),
    psbio=("Piper Sandler, biotech equity research intern", f"https://pipersandler.wd501.{WD}/Piper_Sandler_Careers/job/Chicago-IL/Equity-Research-Intern---Healthcare-Biotechnology_R-100837", "$21 to $30 an hour, science degree, posted December 16, 2026"),
    mesirow=("Mesirow, internships", "https://www.mesirow.com/careers/internships", "9 weeks, class of 2028, 3.2 GPA, pay not published"),
    citichi=("Citi, 2028 investment banking, Chicago", f"{CITI}/Chicago-Illinois-United-States/Banking---Investment-Banking--Summer-Analyst--Chicago---US--2028_261012451", "$110,000 annual rate, closes February 1, 2027, 3.5 GPA preferred"),
    barchi=("Barclays, 2028 banking, Chicago", f"{BARC}/Chicago-190-South-LaSalle-Street/Banking-Analyst-Summer-Internship-Program-2028-Chicago_JR-0000137785", "$110,000 annual rate, 10 weeks"),
    cibcchi=("CIBC, 2028 investment banking, industrials, Chicago", f"{CIBC}/Chicago-IL/XMLNAME-2028-Investment-Banking-Summer-Analyst---Industrials--Chicago-_2626477", "$115,000 annual rate, comes down January 15, 2027"),
    truchi=("Truist, 2028 investment banking, industrials, Chicago", f"{TRU}/Chicago-IL/XMLNAME-2028-Investment-Banking-Summer-Analyst---Industrials---Services---Chicago--IL--Internship-_R0123154", "$48 an hour, comes down January 16, 2027"),
    gugchi=("Guggenheim, 2028 investment banking, Chicago", f"{GUG}/Chicago-IL--US/XMLNAME-2028-Guggenheim-Securities-Investment-Banking-Summer-Analyst---Chicago-Technology---Services_14970", "$110,000 annual rate"),
    wfchi=("Wells Fargo, 2028 investment banking, Chicago and Washington", f"{WFJ}/WASHINGTON-DC/XMLNAME-2028-Investment-Banking-Summer-Internship---Early-Careers--Chicago-DC-_R-588594-1", "$2,115 a week, posting ends January 24, 2027"),
    mzchi=("Mizuho, 2027 M&A analyst, Chicago", f"https://mizuho.wd1.{WD}/Mizuho_Confidential/job/Chicago/XMLNAME-2027-M-A-Analyst---Chicago_R7449", "$110,000, graduating May or June 2027"),
    uic=("University of Illinois Chicago, intern housing", "https://housing.uic.edu/guest-and-conferences/uic-non-affiliated-housing/intern/", "May 23 to August 1, 2027; 2027 rates by February 1; rates shown $68 a night shared, $75 private bedroom in a four-person apartment"),
    chiyouth=("Chicago Youth Works, questions", "https://www.chicagoyouthworks.org/faq", "Residents 14 to 24; 2026 applications ran March 10 to May 29"),
)
CHI = dict(
    slug="finance-internships-chicago", parent=PILLAR,
    h1="Finance internships in Chicago for summer 2027 and 2028",
    title="Finance Internships Chicago: Summer 2027, 2028 | M&A Prep",
    desc="Finance internships in Chicago open now: trading firms, BMO, Harris, KBRA and bank programs, with pay from $20 an hour to a $165,000 rate and close dates.",
    short="Chicago is two job markets. Trading firms pay the most: IMC posts a $165,000 base rate for a 10-week summer 2027 internship. Everyone else, from BMO to KBRA to Harris Associates, posts about $20 to $48 an hour. BMO's summer 2027 finance, risk and controls postings close January 14, 2027, so start there.",
    lede=["Finance internships in Chicago split down the middle. On one side are trading firms that want math. On the other are banks, rating agencies and investment managers that want accounting, writing and a clean Excel file. Pick a side before you apply, because one resume does not work for both.",
          f"All postings were checked January 1 or 2, 2027. Illinois employers with 15 or more workers must print the pay (the state page is in Sources), so the numbers below are theirs, not ours."],
    sections=[
        ("This week first: the BMO deadline",
         p(f"BMO's US bank is {x('lbr', 'headquartered in Chicago')} and is the 17th largest in the country by assets. It put up a batch of 10-week summer 2027 internships at 320 South Canal Street on December 29 and 30. Three of them fit a finance student:")
         + ul(x("bmofin", "Finance analyst intern"), x("bmorisk", "Risk analyst intern"), x("bmogov", "Governance and controls intern"))
         + p("All three list an application deadline of <b>January 14, 2027</b>. The pay range is $45,000 to $95,000 a year, or about $865 to $1,827 a week. Ranges that wide usually cover every school year and level, so ask the recruiter where a junior lands.")),
        ("Side one: the trading firms",
         tbl(["Program", "What you get", "Who can apply"], [
             [x("imcra", "IMC, research analyst intern"), "$165,000 base rate, about $3,173 a week, 10 weeks from June 7", "Juniors: graduating September 2027 to July 2028"],
             [x("peak", "PEAK6, trading internship for women"), "$60 to $75/hr, travel and housing paid", "Juniors: graduating December 2027 to June 2028"],
             [x("akuna", "Akuna, trading sneak peek for women"), "Two or three days in late May, travel and housing covered", "Juniors: graduating December 2027 to July 2028"],
             [x("imclp", "IMC, Launchpad"), "Quant trading program, posted December 1", "Sophomores: graduating September 2028 to July 2029"],
             [x("optff", "Optiver, FutureFocus Quants"), "Five days in the Chicago office", "Freshmen and sophomores in STEM: graduating December 2028 to June 2030"]])
         + p(f"The IMC research job is the odd one out. It asks for economics, business or finance majors, not computer science. Read {a('imc-internship', 'our IMC guide')} and {a('optiver-internship', 'our Optiver guide')}, then practice {a('mental-math-finance-interviews', 'mental math')} daily.")),
        ("Side two: credit, wealth and research for summer 2027",
         tbl(["Employer", "Pay", "Fine print"], [
             [x("harfi", "Harris Associates, fixed income"), "$100,000 annual rate, about $1,923 a week", "Two written answers required. Reviewed as they arrive."],
             [x("corchi", "Corient, wealth management"), "$35.50/hr", "Rising sophomores welcome. Must be 18."],
             [x("harpw", "Harris Associates, private wealth"), "$30/hr", "Current sophomores only, 12 weeks"],
             [x("kbracf", "KBRA, credit funds") + " or " + x("kbrafi", "financial institutions"), "$26/hr", "June 2 to August 5. No visa sponsorship."],
             [x("psbio", "Piper Sandler, biotech research"), "$21 to $30/hr", "Wants a science degree. Biology majors, this is yours."],
             [x("bairdpw", "Baird, private wealth"), "$20/hr", "Graduating December 2027 or later"],
             [x("mesirow", "Mesirow"), "Not published", "Class of 2028, 3.2 GPA, 9 weeks"]])),
        ("Try the real Harris question",
         p(f"The {x('harfi', 'Harris fixed income application')} asks you to pick two businesses or people you know: one you would lend $100,000 for five years at 10%, and one you would not. Then it asks the lowest rate you would take, and what would change your no to a yes. It is the best interview question in the city, and you can answer it tonight.")
         + script_block("How a strong answer is built (made-up example)",
                        "\"I would lend to the laundromat on my block. At 10%, the interest is $10,000 a year. I counted customers on two Saturdays and a Tuesday, and I think it clears about $45,000 a year before debt. So it covers my interest about 4.5 times, and its machines can be sold if it fails. I would not lend to my friend's food truck. It lost its best spot last spring and owns nothing but the truck. I would change my mind if the truck were pledged to me and a parent with steady income signed too.\"")
         + p(f"Use your own block, your own counts and your own numbers. The math is simple: cash coming in divided by interest owed. {a('bond-math-interview-questions', 'Bond math questions')} go further.")),
        ("What to do at each age in Chicago",
         ul("<b>21, senior:</b> " + x("mzchi", "Mizuho's M&amp;A analyst job") + " in Chicago pays $110,000 and takes May or June 2027 graduates.",
            "<b>20, junior:</b> apply to BMO by January 14, then KBRA and Harris this weekend. They overlap enough to reuse your notes.",
            "<b>19, sophomore:</b> you have the best menu in the city. The Harris and Corient wealth jobs are for this coming summer, IMC Launchpad is for your class, and the 2028 bank table is below.",
            "<b>18, first-year:</b> Corient takes rising sophomores for summer 2027. Optiver's five-day program takes students graduating as late as June 2030.",
            f"<b>17, high school senior:</b> {x('chiyouth', 'Chicago Youth Works')} places city residents aged 14 to 24. Applications for 2026 ran March 10 to May 29, and 2027 dates were not posted when we checked. The jobs are paid, and few are in finance. Ask for an office or bank placement. {SAFE}")),
        ("Summer 2028 banking seats in Chicago",
         tbl(["Bank", "Posted pay", "Apply before"], [
             [x("cibcchi", "CIBC, industrials"), "$115,000 rate", "January 15"],
             [x("truchi", "Truist, industrials and services"), "$48/hr", "January 16"],
             [x("wfchi", "Wells Fargo"), "$2,115 a week", "January 25"],
             [x("citichi", "Citi"), "$110,000 rate", "February 1"],
             [x("hunt", "Huntington"), "Not shown", "February 5"],
             [x("barchi", "Barclays") + ", " + x("gugchi", "Guggenheim"), "$110,000 rate", "No date listed"],
             [x("har28", "Harris, equity research") + " (not a bank)", "$8,300 a month", "No date listed"]])
         + p("Count the word \"industrials\" in that table. Chicago banking teams cover manufacturers, packaging and business services. If you are asked why Chicago, name one Midwest industrial company and a deal it did.")),
        ("Where interns without a couch sleep",
         p(f"The {x('uic', 'University of Illinois Chicago')} rents to outside interns from May 23 to August 1, 2027. The rates on its page are $68 a night for a shared room and $75 for a private bedroom in a four-person apartment. Ten weeks shared is 70 nights, or $4,760. New rates are promised by February 1 and applications open that month.",
             "On $26 an hour for 40 hours, ten weeks is $10,400 before tax. That shared room takes 46% of it. On PEAK6 money, the room is free. Chicago in one paragraph.")),
        ("Open and upcoming right now", op(text="Chicago", firm="^(?!CME)", limit=10)),
        ("Sources", srcs("illaw", "lbr", "bmofin", "bmorisk", "bmogov", "imcra", "peak", "akuna", "imclp", "optff", "harfi", "corchi", "harpw", "kbracf", "kbrafi", "psbio", "bairdpw", "mesirow", "mzchi", "cibcchi", "truchi", "wfchi", "citichi", "hunt", "barchi", "gugchi", "har28", "chiyouth", "uic")),
    ],
    faqs=[
        ("Which companies offer finance internships in Chicago for summer 2027?", "Postings live on January 2, 2027 include IMC, PEAK6, BMO, Harris Associates, KBRA, Corient, Baird, Piper Sandler and Mesirow. BMO's finance, risk and controls postings close January 14."),
        ("What do trading internships in Chicago pay?", "IMC lists a $165,000 base rate for its research analyst internship, which is about $3,173 a week for 10 weeks. PEAK6 lists $60 to $75 an hour and pays for travel and housing."),
        ("Can a freshman get a finance internship in Chicago?", "Yes. Corient's Chicago wealth management internship pays $35.50 an hour and welcomes rising sophomores who are at least 18. Optiver's five-day FutureFocus program takes STEM students graduating through June 2030."),
        ("Is Chicago good for investment banking?", "Yes, especially for industrial companies. CIBC, Truist, Citi, Barclays, Guggenheim and Wells Fargo all have summer 2028 Chicago postings up, most at about $110,000 to $115,000 a year, prorated."),
    ],
    related=["quant-internship", "imc-internship", "optiver-internship", "sales-and-trading-internship", "wealth-management-internship", "northern-trust-internship", "sophomore-finance-internships", "finance-internships-nyc"],
    cta=("Trading interviews start with numbers. Practice free, a few minutes a day.", "Start training", "#train"),
)
# ================================================================== Boston
BAINC = f"https://baincapital.wd1.{WD}/External_Public/job/Boston"
add(
    malaw=("Goodwin, Massachusetts pay transparency law", "https://www.goodwinlaw.com/en/insights/publications/2025/10/alerts-practices-emp-massachusetts-pay-transparency", "Employers with 25 or more employees in Massachusetts must show pay ranges in postings from October 29, 2025"),
    panag=("PanAgora, investments summer intern", f"https://empower.wd12.{WD}/PanAgora/job/Summer-Intern---Investments_R0063558", "$25 to $56.25 an hour, Boston"),
    arrow=("Arrowstreet Capital, quantitative researcher intern", f"https://arrowstreetcapital.wd5.{WD}/Campus_Careers/job/Quantitative-Researcher-Intern--Summer-2027_R1505", "$3,500 to $5,000 a week; undergraduate or graduate students"),
    acad=("Acadian, investment associate intern", f"{GH}/acadianassetmanagementllc/jobs/4720681006", "Master's students $50 an hour, PhD students $65, 10 weeks from June"),
    hasb=("Hasbro, finance internship, Boston", f"{GH}/hasbro/jobs/4470038009", "$36 to $38 an hour, 10 to 12 weeks, reviewed October to March"),
    fidic=("Fidelity, investor center intern, Boston", f"https://fmr.wd1.{WD}/targeted/job/Boston-MA/Intern--Investor-Center---Boston--MA_2135876", "$20 to $32 an hour, June 7 to August 13, 2027, college juniors, no sponsorship"),
    vrtax=("Vertex, tax department intern", f"https://vrtx.wd501.{WD}/vertex_intern/job/Boston-MA/Summer-2027-Intern--Tax-Department_REQ-31400", "$23 to $27 an hour, May to August 2027, deadline January 15, 2027"),
    vrrev=("Vertex, revenue accounting intern", f"https://vrtx.wd501.{WD}/vertex_intern/job/Boston-MA/Summer-2027-Intern--Revenue-Accounting_REQ-31401", "$23 to $27 an hour, May to August 2027, deadline January 15, 2027"),
    bcpipe=("Bain Capital, 2028 Path into Private Equity", f"{BAINC}/XMLNAME-2028-Summer-Analyst--Path-into-Private-Equity_REQ_108451-1", "$2,100 a week, 10 weeks from June 2028, current sophomores, posted November 2026"),
    bccr=("Bain Capital, 2028 credit summer analyst", f"{BAINC}/XMLNAME-2028-Credit-Summer-Analyst_REQ_108450", "$2,100 a week, GPA 3.6 or higher"),
    bcre=("Bain Capital, 2028 real estate summer analyst", f"{BAINC}/XMLNAME-2028-Real-Estate-Summer-Analyst_REQ_108454", "$2,100 a week"),
    bcss=("Bain Capital, 2028 special situations summer analyst", f"{BAINC}/XMLNAME-2028-Special-Situations-Summer-Analyst_REQ_108440", "$2,100 a week, GPA 3.6 or higher"),
    weiss=("Weiss Asset Management, 2028 fundamental internship (copy on a college career site)", "https://careercentral.pitt.edu/jobs/weiss-asset-management-summer-2028-internship-fundamental/", "$15,000 to $17,000 a month, June 5 to August 11, 2028, listing expires January 18, 2027"),
    citibos=("Citi, 2028 investment banking, Boston technology software", f"{CITI}/Boston-Massachusetts-United-States/Banking---Investment-Banking--Summer-Analyst--Boston-Technology-Software---US--2028_261012368", "$110,000 annual rate, closes February 1, 2027, 3.5 GPA preferred"),
    pjtbos=("PJT Partners, 2028 strategic advisory, Boston", f"{PJT}/Boston/XMLNAME-2028-Summer-Analyst---Strategic-Advisory--Boston-_R0003626", "$120,000 annual rate"),
    gugbos=("Guggenheim, 2028 investment banking, Boston technology", f"{GUG}/Boston-MA--US/XMLNAME-2028-Guggenheim-Securities-Investment-Banking-Summer-Analyst---Boston-Technology_14969", "$110,000 annual rate"),
    futbos=("City of Boston, futureBOS youth jobs", "https://www.boston.gov/futureBOS", "Ages 14 to 18 and 19 to 24; next round to check in March 2027"),
    bosfed=("Boston Fed, early career internships", "https://www.bostonfed.org/careers/early-career-internships", "Paid program for income-eligible high school students through the Boston Private Industry Council, opens in late winter"),
    emer=("Emerson College, summer intern housing", "https://emerson.edu/policy-and-resources/institutional-resources/summer-conference-and-internship-housing/", "From $525 a week, six-week minimum, utilities included"),
)
BOS = dict(
    slug="finance-internships-boston", parent=PILLAR,
    h1="Finance internships in Boston: the money manager city",
    title="Finance Internships Boston, Summer 2027 + 2028 | M&A Prep",
    desc="Finance internships in Boston are mostly at money managers. See live 2027 and 2028 postings from Fidelity, Bain Capital and Arrowstreet with pay and dates.",
    short="Boston's finance internships lean toward investing, not banking. Live summer 2027 postings on January 2 run from $20 an hour at a Fidelity investor center to $5,000 a week at Arrowstreet. Sophomores can already apply to four Bain Capital programs for summer 2028 at $2,100 a week. Vertex's accounting internships close January 15, 2027.",
    lede=["Most cities ask interns to help sell something. Boston mostly asks them to decide what to own. Finance internships in Boston cluster at firms that manage other people's money, so the interview is often one question: what would you buy, and why?",
          f"That changes how you prepare. Less memorizing {a('enterprise-value-vs-equity-value', 'enterprise value')} formulas, more having an opinion about one company. There is a pitch outline below you can fill in tonight."],
    sections=[
        ("Juniors: eight desks still open for summer 2027",
         tbl(["Where", "Posted pay", "You need"], [
             [x("arrow", "Arrowstreet, quantitative research"), "$3,500 to $5,000 a week", "Serious math and coding. Undergrads can apply."],
             [x("panag", "PanAgora, investments"), "$25 to $56.25/hr", "Very wide range. Ask where an undergrad lands."],
             [x("ibstr", "Corient, stock research"), "$37.50 to $40/hr", "Rising senior, 18 or older"],
             [x("hasb", "Hasbro, finance"), "$36 to $38/hr", "Yes, the toy company. Reviews run October to March."],
             [x("fidic", "Fidelity, investor center"), "$20 to $32/hr", "College junior, June 7 to August 13, no visa sponsorship"],
             [x("vrtax", "Vertex, tax") + " and " + x("vrrev", "revenue accounting"), "$23 to $27/hr", "<b>Apply by January 15</b>"],
             [x("acad", "Acadian, investments"), "$50/hr master's, $65/hr PhD", "Graduate students only"]])
         + p(f"Hasbro says it gives priority to students entering their final year, and also welcomes people with about two years left. That is a polite way of saying sophomores should try. {a('asset-management-internship', 'Asset management internships')} explains the jobs at the first three firms.")),
        ("Seniors and the class of 2027",
         p(f"Fidelity has two full-time programs open with Boston seats: {x('fidcf', 'corporate finance')} at $55,000 to $105,000 and the {x('fidyou', 'FidYOU')} client program at $44,000 to $87,000. The ranges are wide because they cover several states. No offer yet? {a('finance-jobs-without-internship', 'Finance jobs without an internship')} has a plan, and client service at a fund company is a real way in.")),
        ("Fill-in stock pitch for a Boston interview",
         card("One page, six lines", tag="Made-up company, real structure", items=[
             "<b>What it is:</b> \"Harborline sells replacement filters for hospital air systems.\"",
             "<b>What I would do:</b> \"Buy. It trades at $40. I think it is worth $52 in two years.\"",
             "<b>Why the market is wrong:</b> \"Investors see one weak quarter. 80% of sales are filters that must be replaced each year.\"",
             "<b>The math:</b> \"It should earn $2.60 a share in two years. At 20 times earnings, that is $52, or 30% up.\"",
             "<b>What could break it:</b> \"One hospital chain is 25% of sales. If it leaves, I am wrong.\"",
             "<b>What would change my mind:</b> \"Two quarters in a row of falling renewals.\""])
         + p(f"Check the arithmetic out loud: $2.60 times 20 is $52, and $52 over $40 is 1.30. Then pick a real company you can visit. {a('how-to-pitch-a-stock-interview', 'How to pitch a stock')} has the longer version.")),
        ("Sophomores: private equity is hiring you now, which is strange but true",
         p(f"{x('lbr', 'State Street')} is the biggest bank based here, 11th in the country by assets. But the loudest sophomore hiring is at Bain Capital. In November it posted four Boston programs for summer 2028. Each is 10 weeks and pays <b>$2,100 a week</b>.")
         + ul(f"{x('bcpipe', 'Path into Private Equity')}: for current sophomores.",
              f"{x('bccr', 'Credit')} and {x('bcss', 'special situations')}: both list a 3.6 GPA.",
              f"{x('bcre', 'Real estate')}: wants strong grades too.")
         + tbl(["Also open for 2028", "Posted pay", "Closes"], [
             [x("weiss", "Weiss Asset Management, fundamental") + " (copy)", "$15,000 to $17,000 a month", "January 18"],
             [x("citibos", "Citi, software banking"), "$110,000 rate", "February 1"],
             [x("pjtbos", "PJT Partners"), "$120,000 rate", "Not listed"],
             [x("gugbos", "Guggenheim, technology banking"), "$110,000 rate", "Not listed"],
             [x("hlpv", "Houlihan Lokey, portfolio valuation"), "$85,000 to $95,000 rate", "Not listed"]])
         + p(f"Notice that the two banking teams named after a sector are both technology. {a('bain-capital-internship', 'Our Bain Capital guide')} covers its interviews.")),
        ("Ages 17 and 18: two real doors",
         ul(f"{x('bosfed', 'Boston Fed')}: a paid program for high school students whose families meet an income limit. You apply through the Boston Private Industry Council, and it opens in late winter.",
            f"{x('futbos', 'futureBOS')}: city jobs for ages 14 to 18, and a second track for 19 to 24. The city says to check back in March 2027.",
            f"First-years: Arrowstreet and PanAgora do not name a class year in their postings. You are a long shot, and a short polite email costs nothing. Start with {a('finance-internships-for-freshmen', 'the freshman guide')} instead.")
         + p(SAFE)),
        ("A bed for ten weeks",
         p(f"{x('emer', 'Emerson College')} rents intern rooms downtown from $525 a week, utilities included, with a six-week minimum. Ten weeks is $5,250. At Fidelity's low end of $20 an hour, ten 40-hour weeks is $8,000 before tax, so the room takes about two thirds of it. At Bain Capital's $2,100 a week, it takes a quarter.",
             f"Massachusetts employers with 25 or more workers {x('malaw', 'have had to post pay')} since October 29, 2025. Use that number to do this sum before you accept, not after.")),
        ("Open and upcoming right now", op(text="Boston", limit=8)),
        ("Sources", srcs("arrow", "panag", "ibstr", "hasb", "fidic", "vrtax", "vrrev", "acad", "lbr", "bcpipe", "bccr", "bcss", "bcre", "weiss", "citibos", "pjtbos", "gugbos", "hlpv", "fidcf", "fidyou", "bosfed", "futbos", "emer", "malaw")),
    ],
    faqs=[
        ("What finance internships are open in Boston for summer 2027?", "On January 2, 2027, live Boston postings included Arrowstreet, PanAgora, Corient, Hasbro, Fidelity and Vertex. The two Vertex accounting internships close January 15."),
        ("How much do Boston finance internships pay?", "Posted pay runs from $20 an hour at a Fidelity investor center to $5,000 a week at Arrowstreet for quantitative research. Corporate finance at Hasbro posts $36 to $38 an hour."),
        ("Does Bain Capital hire sophomores in Boston?", "Yes. Its Path into Private Equity program for summer 2028 is for current sophomores, lasts 10 weeks and pays $2,100 a week. Credit, real estate and special situations programs are open too."),
        ("Are there finance programs for high school students in Boston?", "The Boston Fed runs a paid program for income-eligible high school students through the Boston Private Industry Council. The city's futureBOS program places ages 14 to 18 in summer jobs."),
    ],
    related=["asset-management-internship", "bain-capital-internship", "fidelity-internship", "state-street-internship", "private-equity-internship", "how-to-pitch-a-stock-interview", "sophomore-finance-internships", "finance-internships-philadelphia"],
    cta=("Practice saying your pitch out loud before someone asks for it.", "Try a mock interview", "#interview"),
)
# ================================================================== Charlotte
add(
    bofahq=("Bank of America, Charlotte", "https://about.bankofamerica.com/en/local/charlotte", "Headquartered in Charlotte"),
    lplint=("LPL Financial, 2027 finance internship", f"https://lplfinancial.wd1.{WD}/Confidential/job/Fort-MillCharlotte/FAR-Program--Summer-2027-Internship--Finance_R-052660", "$25 an hour, June 1 to August 6, 2027, sophomores or juniors, 3.0 GPA, no sponsorship"),
    lplft=("LPL Financial, 2027 finance rotational program, full-time", f"https://lplfinancial.wd1.{WD}/Confidential/job/Fort-MillCharlotte/New-Grad-2027---Foundational-Analyst-Rotational--FAR--Program---Corporate-Finance_R-052521", "$29.36 to $48.93 an hour, two years, three teams, graduating December 2026 to May 2027, 3.3 GPA"),
    ally=("Ally, finance internship (copy on a job board)", "https://bandana.com/jobs/c17ef912-9828-4492-afd3-11aef1559aa3", "$25 to $33 an hour, May 25 to July 30, 2027, graduating December 2027 to May 2029"),
    barings=("Barings, corporate finance and operations internship (copy on a job board)", "https://jobs.ttpb.com/jobs/719039973-2027-corporate-finance-operations-summer-internship-|-charlotte-nc-usa", "10 weeks, juniors graduating spring 2028, 3.0 GPA"),
    mufclt=("MUFG, 2028 investment banking, Charlotte", f"{MUF}/MUFG-Careers/job/Charlotte-NC/XMLNAME-2028-Investment-Banking-Summer-Analyst---Charlotte_10081287-WD", "$33 an hour, 10 weeks, 201 South Tryon Street, graduating December 2028 to June 2029"),
    trufx=("Truist, 2028 foreign exchange, Charlotte and Atlanta", f"{TRU}/Charlotte-NC/XMLNAME-2028-FX-Solutions-Group-Summer-Analyst--Internship-_R0123161-1", "$48 an hour, comes down January 16, 2027"),
    trude=("Truist, 2028 derivatives, Charlotte and Atlanta", f"{TRU}/Charlotte-NC/XMLNAME-2028-Derivatives-Solutions-Summer-Analyst--Internship-_R0123162-1", "$48 an hour, comes down January 16, 2027"),
    vgcra=("Vanguard, client relationship associate, Charlotte", f"https://vanguard.wd5.{WD}/vanguard_external/job/Client-Relationship-Associate_182668", "$74,500 to $77,500 in the first year, including $52,000 to $55,000 base"),
    key27=("KeyBanc Capital Markets, 2027 investment banking, Charlotte", f"https://keybank.wd5.{WD}/External_Career_Site/job/Charlotte-NC/XMLNAME-2027-KBCM-Investment-Banking-Summer-Analyst---Charlotte--NC_R-37713", "$1,730 a week"),
    queens=("Queens University of Charlotte, summer intern housing", "https://www.queens.edu/rentals/summer-intern-housing/", "June 5 to August 31, 2027, $40 a night, eight-week minimum, $120 parking"),
    stevclt=("Stevens Institute of Technology, summer intern housing (New York comparison)", "https://www.stevens.edu/page-basic/summer-intern-housing-rates", "Shared double $5,250 for 10 weeks in summer 2027"),
    cltyouth=("Spectrum News, Charlotte Mayor's Youth Employment Program, March 2026", "https://spectrumlocalnews.com/charlotte/news/2026/03/29/mayor-s-youth-employment-program", "High school students; 1,200 applied in 2026, goal of 1,000 placed; two, four and six-week internships"),
)
CLT = dict(
    slug="finance-internships-charlotte", parent=PILLAR,
    h1="Finance internships in Charlotte: New York pay, cheaper bed",
    title="Finance Internships Charlotte NC: 2027 and 2028 | M&A Prep",
    desc="Finance internships in Charlotte pay the same as New York at Wells Fargo and Truist. See live 2027 and 2028 postings, January deadlines and intern housing.",
    short="Charlotte is a bank town. Wells Fargo posts the same $2,115 a week for its 2028 banking internship in Charlotte as in New York, and Truist posts $48 an hour in both. Truist's Charlotte programs come down January 15 and 16, 2027, and Wells Fargo's last day is January 24. Summer 2027 seats are fewer.",
    lede=[f"Two of the country's ten largest banks by assets, {x('lbr', 'Bank of America and Truist')}, are headquartered here, and Wells Fargo runs investment banking seats here next to New York's. Finance internships in Charlotte are bank internships first and everything else second.",
          "The best reason to pick it is boring and strong: the same paycheck goes further."],
    sections=[
        ("Same offer, two cities: do the sum",
         tbl(["Wells Fargo 2028 investment banking, 10 weeks", "Charlotte", "New York"], [
             ["Posted pay", f"$2,115 a week ({x('wfib', 'same posting')})", "$2,115 a week"],
             ["Ten weeks before tax", "$21,150", "$21,150"],
             ["A student bed, 70 nights", f"$2,800 at {x('queens', 'Queens University')}, $40 a night", f"$5,250 at {x('stevclt', 'Stevens')} in Hoboken, shared"],
             ["Left before tax, food and fun", "$18,350", "$15,900"]])
         + p("That is $2,450 more for the same job. Queens asks for at least eight weeks and charges $120 for parking, and you will probably want the car. The bed prices are for summer 2027. Your 2028 price will differ, but the gap is the point.",
             "New York still wins on the number of firms. If you lose your offer in July there, you can walk to another building. Know which problem you would rather have.")),
        ("Juniors: what is left for summer 2027",
         ul(f"<b>{x('honey', 'Honeywell')}, finance, headquarters:</b> $24.50 an hour, and help with moving and short-term housing if you live 50 or more miles away. The posting says US person required. Apply before March 31. This is the easiest good answer on the page.",
            f"<b>{x('lplint', 'LPL Financial')}, Fort Mill and Charlotte:</b> $25 an hour, June 1 to August 6, for sophomores and juniors with a 3.0. The early-review date has passed and it is still up, so send it today.",
            f"<b>{x('vgc2c', 'Vanguard')}, adviser track:</b> wants a junior already in a certified financial planner course.",
            f"<b>{x('ally', 'Ally')}, finance (copy):</b> $25 to $33 an hour, May 25 to July 30.",
            f"<b>{x('barings', 'Barings')}, corporate finance and operations (copy):</b> juniors graduating spring 2028, 3.0 GPA.")
         + p("The last two come from job boards, so find them on the company's own site before you spend an hour on the application. For a price check on banking this summer, KeyBanc's Charlotte analyst posting showed $1,730 a week (it comes down January 4, so treat it as gone).")),
        ("Seniors: two full-time ways in",
         tbl(["Program", "Pay", "Fine print"], [
             [x("vgcra", "Vanguard, client relationship associate"), "$74,500 to $77,500 in year one", "Base is $52,000 to $55,000. The rest includes a one-time bonus of up to $12,500."],
             [x("lplft", "LPL, finance rotation"), "$29.36 to $48.93/hr", "Two years, three teams, 3.3 GPA, graduating December 2026 to May 2027"]])
         + p(f"{a('finance-rotational-programs', 'Rotational programs')} compares LPL with the others. Skip the 2028 table below: those programs want a December 2028 to June 2029 graduation date.")),
        ("Sophomores: the January list, in the order it closes",
         tbl(["Comes down", "Program in Charlotte", "Posted pay"], [
             ["January 15", x("truco", "Truist, corporate banking"), "$48/hr"],
             ["January 16", x("truib", "Truist, investment banking"), "$48/hr"],
             ["January 16", x("trust", "Truist, sales and trading"), "$48/hr"],
             ["January 16", x("trufx", "Truist, currencies") + " and " + x("trude", "derivatives"), "$48/hr"],
             ["January 25", x("wfib", "Wells Fargo, investment banking"), "$2,115 a week"],
             ["January 25", x("wfcb", "Wells Fargo, corporate banking"), "$1,923 a week"],
             ["January 25", x("wfmk", "Wells Fargo, markets"), "$53/hr"],
             ["January 25", x("wfcre", "Wells Fargo, commercial real estate"), "$48 to $53/hr"],
             ["February 5", x("hunt", "Huntington, corporate and investment banking"), "Not shown"],
             ["No date", x("mufclt", "MUFG, investment banking"), "$33/hr"]])
         + p("Apply at least a day before each date. Wells Fargo says a posting can come down early if enough people apply. Neither bank sponsors visas for these roles. Plan on graduating between December 2028 and June 2029. One oddity: the Wells Fargo markets posting prints December 2027 to June 2028, which does not fit a 2028 internship. Ask the recruiter before you rule yourself out.",
             f"Truist's posting says its Charlotte banking seats sit in consumer and retail or in technology, media and telecom. Name one of those groups when they ask why Charlotte. {a('truist-internship', 'Truist')} and {a('wells-fargo-internship', 'Wells Fargo')} have their own guides.")),
        ("An email to a Charlotte banker who went to your school",
         mail("Junior from [your school], one question about Charlotte",
              "Hi Ms. Reyes,\nI'm a junior at [your school] and saw you moved to Charlotte after graduating in 2023.\nI'm deciding between a corporate finance internship there and waiting for a bank seat in New York. Could I ask you two questions by phone, 15 minutes, any day next week after 4?\n1. How do people in Charlotte move from a company to a bank?\n2. Which local group should I be reading about?\nThank you,\n[Name], [school], class of 2028")
         + p(f"Why it works: it names the city, gives a real choice, and can be answered in two lines. Change the details to true ones. {a('coffee-chat-questions', 'Coffee chat questions')} has better follow-ups than \"what's a typical day\".")),
        ("Ages 17 and 18: the mayor's program is bigger than it sounds",
         p(f"Charlotte's {x('cltyouth', 'youth employment program')} drew 1,200 high school applicants in 2026 and aimed to place 1,000, in internships of two, four or six weeks. Local news covered it in late March, so start asking your counselor in February. Ask for an office placement. In this city a surprising number of offices are banks.",
             f"College first-years: LPL takes sophomores, which means you can apply next winter for summer 2028. {SAFE}")),
        ("Open and upcoming right now", op(text="Charlotte", firm="^(?!TIAA)", limit=8)),
        ("Sources", srcs("lbr", "bofahq", "wfib", "queens", "stevclt", "truco", "truib", "trust", "trufx", "trude", "wfcb", "wfmk", "wfcre", "hunt", "mufclt", "honey", "lplint", "vgc2c", "ally", "barings", "key27", "vgcra", "lplft", "cltyouth")),
    ],
    faqs=[
        ("Do Charlotte finance internships pay less than New York?", "Not at the big banks. Wells Fargo lists $2,115 a week for 2028 investment banking in both cities, and Truist lists $48 an hour in both. Corporate roles pay less: Honeywell posts $24.50 and LPL posts $25."),
        ("When do I need to apply for Charlotte banking internships?", "For summer 2028, in the first half of January 2027 to be safe. Truist's Charlotte postings come down January 15 and 16, and Wells Fargo's last day is January 24."),
        ("Which banks are headquartered in Charlotte?", "Bank of America, the second largest US bank by assets, and Truist, the ninth, on the Federal Reserve's September 30, 2026 list."),
        ("Is there still anything open in Charlotte for summer 2027?", "Yes. On January 2, 2027, Honeywell, LPL Financial and Vanguard had live postings. Honeywell's comes down March 31."),
    ],
    related=["bank-of-america-internship", "truist-internship", "wells-fargo-internship", "corporate-banking-internship", "finance-rotational-programs", "investment-banking-recruiting-sophomore-year", "finance-internships-atlanta", "finance-internships-nyc"],
    cta=("Nine Charlotte postings come down in January. Put them in one list.", "Track my deadlines", "#recruit"),
)
# ================================================================== Dallas
add(
    gsqs=("Goldman Sachs, 2027 investment banking quantitative strats, Dallas", "https://higher.gs.com/roles/171548", "Summer 2027, Dallas, taking applications, checked January 2, 2027"),
    gsdal=("Goldman Sachs, 2028 investment banking, Dallas", "https://higher.gs.com/roles/189888", "Summer 2028, Dallas, taking applications, checked January 2, 2027"),
    citiaud=("Citi, 2027 internal audit summer analyst, Irving", f"{CITI}/Irving-Texas-United-States/Functions---Internal-Audit--Summer-Analyst--Dallas---USA--2027_26951372", "$75,000 annual rate, 10 weeks, graduating December 2027 to June 2028, 3.3 GPA preferred; planned close date October 22, 2026 but still taking applications January 2, 2027"),
    learf=("Learfield, corporate finance intern, Dallas", f"https://learfield.wd5.{WD}/Learfield/job/Corporate-FP-A-Intern_R101676", "Nine weeks, June 1 to July 30, 2027, juniors and seniors graduating by August 2028, find your own housing, no pay shown"),
    bgre=("Brookfield real estate (BGRE), logistics intern, Dallas", f"https://brookfield.wd5.{WD}/bgre/job/Intern--Logistics_R2053861", "$25 an hour, 10 weeks, summer 2027"),
    etfin=("Energy Transfer, finance and reporting intern, Dallas", "https://energytransfer.referrals.selectminds.com/jobs/intern-finance-reporting-19210", "12 weeks from May 2027, graduating fall 2027 or spring 2028, no housing stipend, no pay shown"),
    cerfw=("Cerity Partners, wealth management intern, Fort Worth", f"https://ceritypartners.wd12.{WD}/202506/job/Fort-Worth-TX/Wealth-Management-Intern_R820", "$22 an hour, 30 to 40 hours a week, 3.2 GPA"),
    txcap=("Texas Capital, 2028 investment banking, class of 2029", f"https://texascapitalbank.wd12.{WD}/Careers/job/Dallas-TX/XMLNAME-2028-IB-Summer-Analyst--for-class-of-2029-_JR106367-1", "Dallas, graduating December 2028 to May 2029, posted December 2, 2026, no pay shown"),
    koch=("Koch, 2028 real estate investment analyst intern, Dallas", "https://koch.avature.net/en_US/careers/JobDetail/United-States-Summer-2028-Koch-Real-Estate-Investment-Analyst-Internship/193733", "12 weeks, summer 2028; the team manages more than $10 billion"),
    hlcv=("Houlihan Lokey, 2028 corporate valuation, four cities", f"{HLC}/Dallas-TX-USA/Summer-2028-Financial-Analyst--Class-of-2029---Corporate-Valuation-Advisory-Services---Multiple-Locations_R3798", "$85,000 annual rate; Dallas, Atlanta, New York, Chicago"),
    fidsd=("Fidelity, 2027 investment sales development program, full-time", f"https://fmr.wd1.{WD}/targeted/job/Smithfield-RI/XMLNAME-2027-Undergraduate---Investment-Sales-Development-Program_2133499", "Full-time 2027, includes Westlake, Texas"),
    msvea=("Morgan Stanley, 2027 wealth management associate program, Dallas", f"https://ms.wd5.{WD}/External/job/Dallas-TX-1445/XMLNAME-2027-Wealth-Management-Virtual-Engagement-Associate--VEA--Program---Dallas--TX_JR042825", "Full-time 2027, Dallas"),
    dalwk=("City of Dallas, Dallas Works summer jobs", "https://content.govdelivery.com/accounts/TXDALLAS/bulletins/41e32cc", "2026 program began June 29, 2026; partners include Bank of Texas, EY, Hunt Consolidated, JPMorgan Chase and WTW"),
    utd=("University of Texas at Dallas, summer intern housing", "https://housing.utdallas.edu/?p=4156", "May 30 to August 1, 2027; applications open January 2027"),
    tcu=("Texas Christian University, intern housing", "https://housing.tcu.edu/collegiate-interns/", "Fort Worth, $350 a week, 14 days to 12 weeks, applications close April 23, 2027, $200 deposit"),
)
DAL = dict(
    slug="finance-internships-dallas", parent=PILLAR,
    h1="Finance internships in Dallas and Fort Worth",
    title="Finance Internships Dallas: Summer 2027, 2028 | M&A Prep",
    desc="Finance internships in Dallas, Irving, Fort Worth and Westlake: who is hiring for 2027 and 2028, what they pay, and how to ask when a posting hides it.",
    short="Dallas is the fast-growing one. Texas added 18,800 securities jobs between 2019 and 2025, a rise of about 26%. Goldman Sachs, Citi, Brookfield, Learfield and Energy Transfer all had summer 2027 postings live on January 2, 2027. Many Texas postings leave out the pay, so this page shows who prints it and how to ask.",
    lede=[f"Finance keeps moving to Texas, and you can count it. The state had {x('osc', '91,800 securities jobs')} in 2025, up about 26% from 2019. Finance internships in Dallas now include Goldman Sachs and Citi seats, not just local firms.",
          "Two warnings. \"Dallas\" on a posting can mean Irving, Westlake or Fort Worth, and those are different commutes. And about half the employers below do not tell you the pay."],
    sections=[
        ("Who prints the pay and who makes you ask",
         tbl(["Summer 2027, for juniors", "Pay", "Where you will drive"], [
             [x("citiaud", "Citi, internal audit"), "$75,000 annual rate, about $1,442 a week", "Irving"],
             [x("bgre", "Brookfield real estate, warehouses team"), "$25/hr", "Cedar Springs Road, Dallas"],
             [x("cerfw", "Cerity Partners, wealth management"), "$22/hr", "Fort Worth"],
             [x("gsqs", "Goldman Sachs, banking quant team"), "Not on the page we read", "Dallas"],
             [x("learf", "Learfield, corporate finance"), "<b>Not shown</b>", "Dallas. College sports business, juniors and seniors."],
             [x("etfin", "Energy Transfer, finance and reporting"), "<b>Not shown</b>", "Dallas. 12 weeks from May, no housing money."],
             [x("vgc2c", "Vanguard, adviser track"), "<b>Not shown</b>", "Dallas and Fort Worth area"]])
         + p("Citi's listing planned to close in October, and it was still taking applications on January 2. Late seats like that are real, and they vanish without notice. Do that one first.",
             f"Learfield sets its dates in stone: June 1 to July 30, with your own housing sorted. {a('corporate-finance-internship', 'Corporate finance internships')} covers what you would do all day.")),
        ("How to ask about pay without sounding like you only want pay",
         script_block("On the first recruiter call, after they ask if you have questions",
                      "\"Two quick ones. First, what would a good summer look like to the person I'd report to? Second, I'd be moving from out of town, so I'm working out a budget. Is there an hourly range for interns, and any help with housing?\"")
         + p("The budget line does the work. It gives a reason and it is true for most people. If they say \"competitive\", ask \"Is it closer to $20 or $30 an hour?\" People correct a wrong number faster than they volunteer a right one. Then write down what they say and the date.")),
        ("Seniors, 21: Westlake wants you more than downtown does",
         p(f"Fidelity's campus in Westlake, between Dallas and Fort Worth, is on three full-time 2027 programs: {x('fidcf', 'corporate finance')} ($55,000 to $105,000), {x('fidyou', 'FidYOU')} ($44,000 to $87,000) and {x('fidsd', 'investment sales')}. Morgan Stanley has a {x('msvea', 'wealth management associate program')} in Dallas.",
             f"These are client and company-finance jobs, not banking. If you wanted banking and missed, {a('off-cycle-finance-internships', 'off-cycle internships')} are the usual way back. Read that before you take a sales seat you will resent.")),
        ("Sophomores: summer 2028 in Dallas",
         tbl(["Firm", "What the job is", "Pay"], [
             [x("gsdal", "Goldman Sachs"), "Investment banking", "On the application page"],
             [x("txcap", "Texas Capital"), "Investment banking at the city's own bank. Class of 2029.", "Not shown"],
             [x("wfcre", "Wells Fargo"), "Commercial real estate lending. Last day January 24.", "$48 to $53/hr"],
             [x("hlto", "Houlihan Lokey"), "Opinions on whether a deal price is fair", "$100,000 rate"],
             [x("hlpv", "Houlihan Lokey"), "Valuing what private funds own", "$85,000 to $95,000 rate"],
             [x("hlcv", "Houlihan Lokey"), "Valuing companies for tax and accounting", "$85,000 rate"],
             [x("koch", "Koch"), "Buying real estate, 12 weeks, a team with more than $10 billion", "Not shown"]])
         + p(f"{x('lbr', 'Texas Capital')} has about $32 billion in assets and is based in Dallas. Interviewers at the home bank like hearing that you know it is the home bank. Houlihan's Dallas office runs several different teams, so apply to the one whose work you can explain in a sentence. {a('houlihan-lokey-internship', 'Our Houlihan guide')} helps.")),
        ("First-years and high school seniors",
         card("If you are 18, in your first year", items=[
             "Cerity's Fort Worth posting names no class year. It wants a 3.2 and a business major.",
             "Dallas has 24 Fortune 500 headquarters, fourth in the country. Each has a finance department, and a call to the HR office is free.",
             f"Be ready by next December, when summer 2029 postings start to appear. {a('finance-internships-for-freshmen', 'Freshman plan')}."])
         + card("If you are 17, in high school", items=[
             f"{x('dalwk', 'Dallas Works')} is the city's summer jobs program. Its 2026 partners included JPMorgan Chase, EY, Bank of Texas and WTW.",
             "Last year's jobs began June 29. Ask your counselor in February how your school signs up, and ask for one of those partners by name.",
             SAFE])),
        ("Housing, if Texas is not home",
         p(f"{x('utd', 'UT Dallas')} in Richardson rents to interns from May 30 to August 1, 2027, and its form opens this month. {x('tcu', 'TCU')} in Fort Worth charges $350 a week for two to twelve weeks, and closes its form April 23. Nine weeks at TCU is $3,150. At $22 an hour for 35 hours a week, nine weeks is $6,930 before tax.",
             "Check the map before you check the price. TCU works for Cerity. It is a long daily drive to Irving.")),
        ("If nothing above fits you",
         p(f"On January 2 our live tracker had no Dallas-only job that is not already on this page. Two places to look next: {a('finance-internships-houston', 'Houston')}, where the energy banking seats are, and {a('finance-internship-deadlines', 'every deadline we track')}, where you can pick out the national programs that hire in Texas.")),
        ("Sources", srcs("osc", "f500", "lbr", "citiaud", "bgre", "cerfw", "gsqs", "learf", "etfin", "vgc2c", "fidcf", "fidyou", "fidsd", "msvea", "gsdal", "txcap", "wfcre", "hlto", "hlpv", "hlcv", "koch", "dalwk", "utd", "tcu")),
    ],
    faqs=[
        ("Which finance internships are open in Dallas for summer 2027?", "On January 2, 2027, we found live postings from Goldman Sachs, Citi in Irving, Brookfield's real estate group, Learfield, Energy Transfer, Vanguard and Cerity Partners in Fort Worth."),
        ("How much do finance interns make in Dallas?", "Where pay is printed for summer 2027, it runs from $22 an hour at Cerity Partners to a $75,000 annual rate at Citi, about $1,442 a week. For 2028, Houlihan Lokey posts up to a $100,000 rate."),
        ("Is Dallas a good place to start in investment banking?", "Yes. Goldman Sachs, Texas Capital and Houlihan Lokey all have summer 2028 Dallas programs open. Texas had 91,800 securities jobs in 2025, up about 26% from 2019."),
        ("Is there cheap intern housing near Dallas?", "TCU in Fort Worth charges $350 a week in summer 2027, with a 14-day minimum. UT Dallas rents to interns from May 30 to August 1 and opens its application in January."),
    ],
    related=["goldman-sachs-internship", "citi-internship", "houlihan-lokey-internship", "corporate-finance-internship", "real-estate-private-equity-internship", "finance-jobs-without-internship", "fidelity-internship", "finance-internships-houston"],
    cta=("Keep the Texas dates in one list, next to everything else you applied to.", "See the openings list", "#recruit"),
)
# ================================================================== Houston
add(
    scotia=("Scotiabank, 2027 investment banking, energy, Houston", "https://jobs.scotiabank.com/job/Houston-2027-Investment-Banking-Summer-Analyst%2C-Energy-TX-78234/609157917/", "$110,000 annual rate, graduating December 2027 to July 2028, no sponsorship"),
    nextd=("NextDecade, finance and investor relations intern", f"https://nextdecade.wd501.{WD}/GlobalCareers/job/Intern--Finance---Investor-Relations_JR107", "About 10 weeks, summer 2027, Houston, graduating December 2027 to May 2028"),
    jllval=("JLL, valuations advisory intern, Houston", f"https://jll.wd1.{WD}/jllcareers/job/Houston-TX/Valuations-Advisory-Summer-2027-Internship---Houston--TX_REQ530565", "Students at a local four-year university, 40 hours a week, comes down February 3, 2027"),
    total=("TotalEnergies, finance intern (copy on the University of Houston career site)", "https://careercenter.bauer.uh.edu/jobs/totalenergies-american-services-inc-summer-2027-ipower-finance-intern/", "3.2 GPA, listing expires January 31, 2027"),
    bbva=("BBVA, low carbon advisory intern (copy on the University of Houston career site)", "https://careercenter.bauer.uh.edu/jobs/bbva-2027-cib-sustainability-and-low-carbon-transition-advisory/", "$30 an hour, listing expires January 31, 2027"),
    citihou=("Citi, 2028 investment banking, Houston", f"{CITI}/Houston-Texas-United-States/Banking---Investment-Banking--Summer-Analyst--Houston---US--2028_261012454", "$110,000 annual rate, closes February 1, 2027"),
    citihft=("Citi, 2027 investment banking full-time, Houston", f"{CITI}/Houston-Texas-United-States/Banking---Investment-Banking--Full-Time-Analyst--Houston---US-2027_26978694", "$110,000, 3.5 GPA, graduating December 2026 to June 2027, starts in July with six weeks of training"),
    barhou=("Barclays, 2028 banking, Houston", f"{BARC}/Houston-609-Main-Street/Banking-Analyst-Summer-Internship-Program-2028-Houston_JR-0000137789", "609 Main Street, 10 weeks, 3.2 GPA, posted December 15, 2026, no pay shown"),
    cibceng=("CIBC, 2028 energy and infrastructure banking, Houston", f"{CIBC}/Houston-TX/XMLNAME-2028-Investment-Banking-Summer-Analyst---Energy---Infrastructure--Houston-_2626136", "Graduating December 2028 to June 2029, comes down January 15, 2027, no pay shown"),
    cibclev=("CIBC, 2028 leveraged finance, Houston", f"{CIBC}/New-York-NY/XMLNAME-2028-Global-Leveraged-Finance-Summer-Analyst--Houston-_2625311", "$115,000 annual rate, 10 weeks, comes down January 22, 2027"),
    wfhou=("Wells Fargo, 2028 corporate banking, Houston", f"{WFJ}/HOUSTON-TX/XMLNAME-2028-Corporate-Banking-Summer-Internship---Early-Careers--Houston-_R-592623-1", "$1,923 a week, last day January 24, 2027"),
    truhou=("Truist, 2028 energy corporate banking, Houston", f"{TRU}/Houston-TX/XMLNAME-2028-Energy-Corporate-Banking-Summer-Analyst_R0123234", "$48 an hour, comes down January 15, 2027"),
    hlfdd=("Houlihan Lokey, 2027 full-time financial due diligence, Houston", f"{HLC}/Houston-TX-USA/XMLNAME-2027-Financial-Analyst--Class-of-2027---Transaction-Advisory-Services---Financial-Due-Diligence---Houston_R3872", "$75,000 to $85,000, graduating December 2026 to June 2027, CPA track"),
    prothou=("Protiviti, 2027 audit and financial advisory consultant, Houston", f"{PROT}/HOUSTON/Houston-Internal-Audit-and-Financial-Advisory-Consultant---2027_JR-257689-1", "$72,000 to $87,000"),
    houjobs=("City of Houston, summer jobs", "https://www.houstontx.gov/hr/gyow/summer_jobs.html", "Ages 16 to 24, $14 an hour, 32 hours a week, eight weeks; apply February 9 to March 21, 2027"),
)
HOU = dict(
    slug="finance-internships-houston", parent=PILLAR,
    h1="Finance internships in Houston: banking with a hard hat nearby",
    title="Finance Internships Houston: Energy and Banks | M&A Prep",
    desc="Finance internships in Houston run on energy. Live 2027 and 2028 programs at Scotiabank, Citi, CIBC, Truist and JLL, with pay, close dates and oil math.",
    short="In Houston, finance mostly means energy. The metro has 27 Fortune 500 headquarters, led by Chevron, Phillips 66 and ConocoPhillips. Scotiabank's summer 2027 energy banking internship was live January 2, 2027 at a $110,000 annual rate. Two summer 2028 energy programs, at CIBC and Truist, come down January 15.",
    lede=["You do not need to have grown up around oil. You do need to know what a barrel costs this week. Finance internships in Houston sit at banks that lend to energy companies, and at the energy companies themselves, and both will check whether you read past the headline.",
          "Most of the big-name summer jobs here are for 2028. There are still good ones for this summer, and one of them only takes local students."],
    sections=[
        ("Who you could end up working for",
         p(f"{x('f500', '27 Fortune 500 companies')} are based in metro Houston, tied with Chicago for second behind New York. Together they bring in about $1.28 trillion a year. Sorted by what they do:")
         + tbl(["Kind of company", "Houston names", "What an intern in finance might touch"], [
             ["Oil and gas producers", "Chevron, ConocoPhillips, Occidental, EOG, Devon, APA", "Budget for wells, price hedges"],
             ["Pipelines and gas exports", "Enterprise, Kinder Morgan, Plains, Targa, Cheniere", "Contracts, debt, steady cash flows"],
             ["Refining and services", "Phillips 66, Halliburton, Baker Hughes, NOV, KBR", "Margins, project costs"],
             ["Power", "NRG, CenterPoint", "Rate cases, new plants"],
             ["Not energy at all", "Sysco, Hewlett Packard Enterprise, WM, Corebridge", "Ordinary corporate finance, less competition"]])
         + p("The last row is a tip. Everyone applies to Chevron.")),
        ("The ten-minute oil calculation to know before a Houston interview",
         problem("Why a small price drop hurts a lot (made-up company)",
                 "A producer pumps 10,000 barrels a day. It costs $45 to produce each one, all in. Oil is $70. Then it falls to $60. How much profit disappears?",
                 [("Barrels in a year", "10,000 x 365", "3.65 million"),
                  ("Profit at $70", "3.65 million x ($70 - $45)", "$91.25 million"),
                  ("Profit at $60", "3.65 million x ($60 - $45)", "$54.75 million"),
                  ("Fall in oil price", "$10 / $70", "14%"),
                  ("Fall in profit", "$36.5 million / $91.25 million", "40%")],
                 "Oil fell 14% and profit fell 40%, because the costs did not move. That is why banks here care so much about how much a company has hedged. Say that sentence in the interview.")
         + p(f"Next step: {a('what-is-ebitda', 'what EBITDA is')} and {a('valuation-multiples', 'how multiples work')}, since energy deals are priced on both.")),
        ("Juniors: this summer, still open",
         tbl(["Employer", "Pay", "What to know"], [
             [x("scotia", "Scotiabank, energy banking"), "$110,000 rate, about $2,115 a week", "A real banking seat in January. Graduating December 2027 to July 2028. No sponsorship."],
             [x("bbva", "BBVA, low carbon advisory") + " (copy)", "$30/hr", "Listing expires January 31"],
             [x("honey", "Honeywell, finance"), "$24.50/hr", "Moving help if you live 50 or more miles away. US person required. Comes down March 31."],
             [x("nextd", "NextDecade, finance and investor relations"), "Not shown", "Gas export company. Graduating December 2027 to May 2028."],
             [x("total", "TotalEnergies, finance") + " (copy)", "Not shown", "3.2 GPA. Listing expires January 31."],
             [x("jllval", "JLL, property valuation"), "Not shown", "For students at a local four-year school. Comes down February 3."]])
         + p("JLL wants people already enrolled nearby. If you go to the University of Houston, Rice, Texas Southern or St. Thomas, that rule removes most of your competition. Use it.")),
        ("Seniors: Citi is hiring full-time analysts here",
         p(f"{x('citihft', 'Citi investment banking')} in Houston has a full-time 2027 analyst job open: $110,000, a 3.5 GPA, graduation between December 2026 and June 2027, and a July start with six weeks of training. A full-time banking seat in January does not last. Apply today, then email two analysts in the group.",
             f"Accounting major? {x('hlfdd', 'Houlihan Lokey due diligence')} pays $75,000 to $85,000 and {x('prothou', 'Protiviti')} pays $72,000 to $87,000. Checking a seller's numbers is a sane way into deals: {a('quality-of-earnings-report', 'quality of earnings')} explains the work.")),
        ("Sophomores: the 2028 programs, soonest first",
         ol(f"<b>By January 14:</b> {x('cibceng', 'CIBC energy and infrastructure')} (pay not shown) and {x('truhou', 'Truist energy corporate banking')} ($48/hr). Both come down on the 15th.",
            f"<b>By January 21:</b> {x('cibclev', 'CIBC leveraged finance')}, $115,000 annual rate, which means big loans to companies that already owe a lot.",
            f"<b>By January 24:</b> {x('wfhou', 'Wells Fargo corporate banking')}, $1,923 a week. Its {x('wfmk', 'markets program')} has a few Houston seats at $53/hr.",
            f"<b>By January 31:</b> {x('citihou', 'Citi investment banking')}, $110,000 annual rate.",
            f"<b>By February 4:</b> {x('hunt', 'Huntington')}, which lists Houston among five cities.",
            f"<b>No date printed:</b> {x('barhou', 'Barclays')}, 10 weeks at 609 Main Street, and three {a('houlihan-lokey-internship', 'Houlihan Lokey')} teams: {x('hlto', 'transaction opinions')}, {x('hldd', 'due diligence')} and {x('hlpv', 'portfolio valuation')}.")),
        ("Ages 16 to 18: the city job with a date on it",
         p(f"The {x('houjobs', 'City of Houston summer jobs program')} is for ages 16 to 24. Applications run <b>February 9 to March 21, 2027</b>. It pays $14 an hour for 32 hours a week over eight weeks, which is $3,584. Ask for a budget, procurement or city finance office. First-year college students can use it too, and \"I worked on a city budget\" beats another summer of nothing.",
             f"No big Houston bank we checked lists a summer job for high school students. You can still ask a local banker for a 15-minute call about their job. {SAFE}")),
        ("Moving here for the summer",
         p("We could not find a Houston college with a public 2027 price for outside interns, so there is no number on this page. Ask the recruiter what last year's interns did, and ask whether the firm pays for relocation. Honeywell prints that it does. Plan on a car, and check the drive at 7:30 am, not at noon.")),
        ("Open and upcoming right now", op(text="Houston", limit=8)),
        ("Sources", srcs("f500", "scotia", "bbva", "honey", "nextd", "total", "jllval", "cibceng", "truhou", "cibclev", "wfhou", "wfmk", "citihou", "hunt", "barhou", "hlto", "hldd", "hlpv", "citihft", "hlfdd", "prothou", "houjobs")),
    ],
    faqs=[
        ("What finance internships are open in Houston for summer 2027?", "Scotiabank energy banking, NextDecade, Honeywell and JLL valuations had live postings on January 2, 2027. TotalEnergies and BBVA were listed on the University of Houston career site until January 31."),
        ("How much does an investment banking internship pay in Houston?", "Scotiabank posts a $110,000 annual rate for summer 2027, about $2,115 a week. Citi posts the same rate for 2028, and CIBC posts $115,000 for leveraged finance."),
        ("Do I need to know oil and gas?", "You need the basics: the current oil price, what hedging is, and why profit moves more than price. The worked example on this page covers the third one."),
        ("Can high school students work in finance in Houston?", "The City of Houston's summer jobs program takes ages 16 to 24 at $14 an hour. Apply February 9 to March 21, 2027, and ask for a finance or budget office."),
    ],
    related=["investment-banking-internship", "citi-internship", "corporate-banking-internship", "no-internship-junior-year-finance", "risk-management-internship", "investment-banking-groups-explained", "full-time-investment-banking-recruiting", "finance-internships-dallas"],
    cta=("Energy interviews still start with the basics. Drill them free.", "Start training", "#train"),
)
# ================================================================== San Francisco
add(
    nvca=("National Venture Capital Association, 2026 yearbook", "https://nvca.org/?p=124853", "California companies raised $191.2 billion across 4,846 venture deals in 2025, about 60% of US deal value"),
    mongsf=("MongoDB, finance intern, San Francisco", "https://www.mongodb.com/careers/job/?gh_jid=8462946", "$63,700 to $82,400 annual rate, 12 weeks, housing and commuting help, posted December 8, 2026"),
    plfpa=("Planet Labs, financial planning intern", f"{GH}/planetlabs/jobs/8460730", "$35 an hour for undergraduates, 10 weeks from June 7 or June 21, 2027, San Francisco, three office days a week, closes February 1, 2027"),
    plfin=("Planet Labs, finance and accounting intern", f"{GH}/planetlabs/jobs/8458747", "$40 an hour for undergraduates, 10 weeks, San Francisco, closes February 1, 2027"),
    gofund=("GoFundMe, finance intern", f"{GH}/gofundme/jobs/8379980", "$30 an hour, summer 2027, near the San Francisco office, undergraduates"),
    bdosf=("BDO Capital Advisors, 2027 investment banking summer analyst, San Francisco", "https://ebqb.fa.us2.oraclecloud.com/hcmUI/CandidateExperience/en/sites/cx/job/14702", "$40 to $45 an hour, summer 2027"),
    hlsf=("Houlihan Lokey, 2027 portfolio valuation, San Francisco", f"{HLC}/San-Francisco-CA-USA/Summer-2027-Financial-Analyst--Class-of-2028---Portfolio-Valuation-and-Fund-Advisory-Services---Multiple-Locations_R2915", "$70,000 to $100,000 annual rate, class of 2028"),
    ardsf=("Ardian, secondaries intern, San Francisco", f"https://ardian.wd103.{WD}/ArdianCareers/job/Secondaries---Primaries-Intern---Summer-2027---SF_JR1001962", "Summer 2027, current undergraduates"),
    lenovo=("Lenovo, investment analyst intern, San Jose", "https://jobs.lenovo.com/en_US/careers/JobDetail/Investment-Analyst-Internship/84762", "$31 to $44 an hour, must be local to the Bay Area, corporate venture team"),
    protsf=("Protiviti, 2027 audit and financial advisory intern, San Francisco", f"{PROT}/SAN-FRANCISCO/San-Francisco-Internal-Audit-and-Financial-Advisory-Intern---2027_JR-258938", "$28 to $38 an hour, 18 or older, graduating within 12 months after the internship"),
    jllsf=("JLL, leasing intern, San Francisco", f"https://jll.wd1.{WD}/jllcareers/job/San-Francisco-CA/Leasing-Summer-2027-Internship---San-Francisco--CA_REQ540027", "June 7 to August 13, 2027, no housing provided"),
    citisf=("Citi, 2028 technology banking, San Francisco", f"{CITI}/San-Francisco-California-United-States/Banking---Investment-Banking--Summer-Analyst--San-Francisco-Technology---US--2028_261012380", "$110,000 annual rate, closes February 1, 2027"),
    pjtsf=("PJT Partners, 2028 strategic advisory, San Francisco", f"{PJT}/San-Francisco/XMLNAME-2028-Summer-Analyst---Strategic-Advisory--San-Francisco-_R0003628", "$120,000 annual rate"),
    pjtcam=("PJT Camberview, 2028 summer analyst, San Francisco", f"{PJT}/San-Francisco/XMLNAME-2028-Summer-Analyst---PJT-Camberview--San-Francisco-_R0003631", "$120,000 annual rate"),
    mzsf=("Mizuho, 2028 M&A summer analyst, San Francisco", f"https://mizuho.wd1.{WD}/Mizuho_Confidential/job/San-Francisco/XMLNAME-2028-M-A-Summer-Analyst---San-Francisco_R7500", "$2,115.38 a week, 3.5 GPA"),
    barsf=("Barclays, 2028 banking, San Francisco", f"{BARC}/San-Francisco-Four-Embarcadero-Center/Banking-Analyst-Summer-Internship-Program-2028-San-Francisco_JR-0000137795", "$110,000 annual rate"),
    ftp28=("FT Partners, 2028 investment banking summer analyst, San Francisco", f"{GH}/financialtechnologypartners/jobs/8929161002", "$110,000 a year, 3.7 GPA, 1400 SAT or 30 ACT strongly preferred"),
    gsawm=("Goldman Sachs, 2028 asset and wealth management, San Francisco", "https://higher.gs.com/roles/189880", "Summer 2028, taking applications, checked January 2, 2027"),
    mzsfft=("Mizuho, 2027 investment banking analyst, San Francisco", f"https://mizuho.wd1.{WD}/Mizuho_Confidential/job/San-Francisco/XMLNAME-2027-Investment-Banking-Analyst---San-Francisco_R7546", "$110,000, full-time 2027"),
    pjtcft=("PJT Camberview, 2027 governance analyst, full-time", f"{PJT}/San-Francisco/XMLNAME-2027-Full-Time-Analyst---PJT-Camberview--Governance---San-Francisco-_R0003478", "$120,000, full-time 2027"),
    strft=("Stripe, finance and strategy rotational program, full-time", "https://stripe.com/jobs/search?gh_jid=8325189", "Full-time 2027, recent graduates, application window closes January 29, 2027"),
    sffed=("San Francisco Fed, internship program", "https://www.frbsf.org/work-with-us/careers/sf-fed-internship-program/", "Summer 2027 applications ran September 14 to October 15, 2026"),
    ofa=("City of San Francisco, Opportunities for All", "https://www.sf.gov/news-mayor-lurie-kicks-off-summer-2026-opportunities-for-all-black-2-san-francisco-internship-initiatives", "Paid internships for ages 13 to 24 in 2026"),
    ofad=("City of San Francisco, youth career programs", "https://www.sf.gov/hrc-youth-career-exploration-opportunities", "2026 application deadline April 10"),
    scu=("Santa Clara University, intern housing", "https://www.scu.edu/auxiliary-services/conference-services/edge-housing/", "June 20 to August 28, 2027; $5,992 for 8 weeks, $7,490 for 10; $500 deposit"),
)
SFO = dict(
    slug="finance-internships-san-francisco", parent=PILLAR,
    h1="Finance internships in San Francisco and the Bay Area",
    title="Finance Internships San Francisco 2027, 2028 | M&A Prep",
    desc="Finance internships in San Francisco: tech company finance teams at $30 to $40 an hour, bank tech groups, and venture. Live postings, pay and close dates.",
    short="In San Francisco, look inside tech companies first. Stripe, MongoDB, Planet Labs and GoFundMe had summer 2027 finance internships live on January 2, 2027, with posted pay from $30 to $40 an hour. Stripe closes January 29 and Planet Labs February 1. Bank technology groups here are hiring for 2028.",
    lede=["Ask a student what finance means in San Francisco and you will hear \"venture capital\". Ask who is hiring interns and the answer is different: company finance teams, then bank technology groups, and venture a distant third.",
          f"California companies took in {x('nvca', '$191.2 billion of venture money')} in 2025, about 60% of the US total. Somebody has to count how fast it gets spent. That somebody could be you, and finance internships in San Francisco are mostly that job."],
    sections=[
        ("Three doors, ranked by how likely they are to open",
         ol("<b>Finance team at a tech company.</b> Budgets, forecasts, board numbers. Most of the live postings we found for this summer are here or close to it.",
            "<b>Technology group at a bank.</b> Selling and raising money for software companies. Few seats, 18 months early, high grades.",
            f"<b>Venture fund.</b> We found very few with an internship posted anywhere. {a('venture-capital-internship', 'The venture guide')} explains how people get in by showing up with companies worth looking at.")),
        ("Juniors: open for summer 2027, sorted by deadline",
         tbl(["Closes", "Team", "Posted pay"], [
             ["January 29", x("stripe", "Stripe, finance and strategy"), "Not shown"],
             ["February 1", x("plfin", "Planet Labs, finance and accounting"), "$40/hr"],
             ["February 1", x("plfpa", "Planet Labs, financial planning"), "$35/hr"],
             ["No date", x("mongsf", "MongoDB, finance"), "$63,700 to $82,400 rate, plus housing help. 12 weeks."],
             ["No date", x("bdosf", "BDO Capital Advisors, investment banking"), "$40 to $45/hr"],
             ["No date", x("hlsf", "Houlihan Lokey, portfolio valuation"), "$70,000 to $100,000 rate"],
             ["No date", x("lenovo", "Lenovo, investment analyst, San Jose"), "$31 to $44/hr, Bay Area locals only"],
             ["No date", x("gofund", "GoFundMe, finance"), "$30/hr"],
             ["No date", x("protsf", "Protiviti, audit and advisory"), "$28 to $38/hr"],
             ["No date", x("ardsf", "Ardian, buying stakes in funds") + " and " + x("jllsf", "JLL, leasing"), "Not shown"]])
         + p("BDO is the surprise: a real banking seat for this summer, still up in January. Lenovo is the closest thing to venture on the list, since that team invests in startups for the company.",
             f"California {x('calaw', 'makes employers with 15 or more workers')} put the pay scale in the ad. Two rows here show nothing, so ask.")),
        ("The question a startup finance team will ask you",
         problem("How long does the money last? (made-up company)",
                 "A software company has $24 million in the bank. It brings in $1.5 million a month and spends $2.5 million. What is its runway, and what happens if it cuts spending by 20%?",
                 [("Money lost each month", "$2.5m - $1.5m", "$1.0 million"),
                  ("Runway today", "$24m / $1.0m", "24 months"),
                  ("Spending after a 20% cut", "$2.5m x 0.8", "$2.0 million"),
                  ("New monthly loss", "$2.0m - $1.5m", "$0.5 million"),
                  ("New runway", "$24m / $0.5m", "48 months")],
                 "A 20% cut doubled the runway. Then say the smart part: \"But if the cut slows sales, the $1.5 million shrinks too, so I would check which spending brings in customers.\"")
         + p(f"Bank technology groups ask a cousin of this: what is a company worth if it loses money? They use sales instead of profit. {a('valuation-multiples', 'Valuation multiples')} shows how.")),
        ("Seniors: three that start in 2027",
         ul(f"{x('strft', 'Stripe finance rotation')}: for new graduates, window closes January 29.",
            f"{x('mzsfft', 'Mizuho investment banking analyst')}: $110,000.",
            f"{x('pjtcft', 'PJT Camberview governance analyst')}: $120,000. Writing and judgment matter as much as Excel here.")
         + p(f"If you have no internship behind you, apply to Stripe and read {a('finance-jobs-without-internship', 'this')} first.")),
        ("Sophomores: bank seats for summer 2028",
         tbl(["Group", "Pay", "Watch for"], [
             [x("pjtsf", "PJT Partners") + " and " + x("pjtcam", "PJT Camberview"), "$120,000 rate", "Camberview advises boards on shareholders. Less known, same pay."],
             [x("mzsf", "Mizuho, M&amp;A"), "$2,115 a week", "3.5 GPA"],
             [x("wfca", "Wells Fargo, tech and M&amp;A"), "$53/hr", "Last day January 24"],
             [x("citisf", "Citi, technology"), "$110,000 rate", "Closes February 1"],
             [x("barsf", "Barclays"), "$110,000 rate", "No date listed"],
             [x("ftp28", "FT Partners"), "$110,000 rate", "3.7 GPA, and it likes a 1400 SAT or 30 ACT. Yes, still."],
             [x("mufca", "MUFG, corporate banking"), "$45/hr", "June 5 to August 11, 2028"],
             [x("gsawm", "Goldman Sachs, asset and wealth"), "On the application page", "Not banking, often less crowded"]])
         + p(f"{x('hlpv', 'Houlihan Lokey')} also lists San Francisco for 2028 valuation at $85,000 to $95,000. And the {x('sffed', 'San Francisco Fed')} is done for 2027: it took applications from September 14 to October 15, so put September on your calendar.")),
        ("For ages 13 to 18, and first-years",
         p(f"The city's {x('ofa', 'Opportunities for All')} program placed people aged 13 to 24 in paid internships in summer 2026. {x('ofad', 'Last year')} the deadline was April 10. The 2027 date was not up when we looked, so check in March. Say you want an office with a budget, then ask to sit in when it is discussed.",
             f"First-years at college: email the finance lead at a startup with fewer than 50 people. They rarely post and often need help. {SAFE}")),
        ("The rent problem, in numbers",
         p(f"{x('scu', 'Santa Clara University')}, about an hour south, rents intern rooms from June 20 to August 28, 2027. Eight weeks is $5,992 and ten is $7,490, plus $90 a month to park. At GoFundMe's $30 an hour, ten full weeks is $12,000 before tax, so a ten-week room takes 62% of it. MongoDB says it helps with housing. That line is worth more than a few dollars an hour.")),
        ("Open and upcoming right now", op(text=r"\(SF\)|San Francisco|Menlo Park|\bSF\b", limit=8)),
        ("Sources", srcs("nvca", "stripe", "plfin", "plfpa", "mongsf", "bdosf", "hlsf", "lenovo", "gofund", "protsf", "ardsf", "jllsf", "calaw", "pjtsf", "pjtcam", "mzsf", "wfca", "citisf", "barsf", "ftp28", "mufca", "gsawm", "hlpv", "sffed", "strft", "mzsfft", "pjtcft", "ofa", "ofad", "scu")),
    ],
    faqs=[
        ("Which tech companies have finance internships in San Francisco for summer 2027?", "Stripe, MongoDB, Planet Labs and GoFundMe all had finance internships live on January 2, 2027. Stripe's window closes January 29 and Planet Labs closes February 1."),
        ("What do finance interns earn in San Francisco?", "Tech company finance teams post $30 to $40 an hour for undergraduates. BDO's investment banking internship posts $40 to $45. Summer 2028 banking programs post rates from $110,000 to $120,000 a year."),
        ("Can undergraduates get venture capital internships in San Francisco?", "Some do, but few funds post them. Corporate venture teams are more open: Lenovo's investment analyst internship in San Jose pays $31 to $44 an hour and takes Bay Area locals."),
        ("Is the San Francisco Fed internship still open for 2027?", "No. Applications ran from September 14 to October 15, 2026. Expect the next round in September 2027."),
    ],
    related=["venture-capital-internship", "corporate-finance-internship", "pjt-partners-internship", "private-equity-vs-venture-capital", "finance-internship-resume", "junior-year-finance-internships", "barclays-internship", "finance-internships-los-angeles"],
    cta=("Tech finance teams ask \"why finance, why us\". Practice both answers.", "Try a mock interview", "#interview"),
)
# ================================================================== Philadelphia
add(
    citicc=("Citi, consumer cards summer analyst, Wilmington", f"{CITI}/Wilmington-Delaware-United-States/US-Consumer-Cards-Summer-Analyst--Wilmington--DE---USA-2026_261006863", "$90,000 annual rate, juniors graduating December 2027 to June 2028; the title says 2026"),
    citicft=("Citi, consumer cards full-time analyst, Wilmington, 2027", f"{CITI}/Wilmington-Delaware-United-States/US-Consumer-Cards---Full-Time-Analyst--Wilmington--DE---USA--2027_261005759", "$90,000 to $155,000 range, 3.3 GPA"),
    kbrapa=("KBRA, credit profile intern, Dresher", f"{GH}/krollbondratingagency/jobs/8971611002", "$23 an hour, June 2 to August 5, 2027, no sponsorship, any concentration"),
    perpay=("Perpay, finance intern, Philadelphia", f"{GH}/perpay/jobs/4536787007", "10 to 12 weeks, graduating winter 2027 to summer 2028, relocation assistance, no pay shown"),
    cerpa=("Cerity Partners, wealth management intern, West Conshohocken", f"https://ceritypartners.wd12.{WD}/202506/job/West-Conshohocken-PA/Wealth-Management-Intern_R1026", "Paid, summer 2027, 3.2 GPA"),
    vgit=("Vanguard, technology internship, investment systems, Malvern", f"https://vanguard.wd5.{WD}/vanguard_external/job/Malvern-PA/College-to-Corporate-IT-Internship-Investment-Systems--PA-_182782", "Summer 2027, computer science and related majors, 3.2 GPA preferred"),
    vgcoop=("Vanguard, 2027 co-op, Malvern", f"https://vanguard.wd5.{WD}/vanguard_external/job/XMLNAME-2027-Spring-Summer-Co-op-Opportunities---Malvern-Philly_182371-1", "Six-month co-op; Drexel students start March 29, others in January; software roles"),
    llr=("LLR Partners, 2027 investment analyst, Philadelphia", f"{GH}/llrpartnersjobs/jobs/4468904009", "Full-time, graduating by June 2027; the firm has raised more than $7.5 billion across seven funds"),
    llrcc=("LLR Partners, case competition for the class of 2029", f"{GH}/llrpartnersjobs/jobs/4512321009", "Teams of four, $1,000 to each winner, early interviews for summer 2028; sign-up ended January 2, 2027"),
    protph=("Protiviti, 2027 audit and financial advisory consultant, Philadelphia", f"{PROT}/PHILADELPHIA/Philadelohia-Internal-Audit-and-Financial-Advisory-Consultant---2027_JR-260635-1", "$72,000 to $87,000"),
    c2l=("City of Philadelphia, Career Connected Learning", "https://www.phila.gov/programs/career-connected-learning-phl-c2l-phl/", "Residents 12 to 24; 2027 dates not posted"),
    drex=("Drexel University, summer intern housing", "https://drexel.edu/campusservices/eventConference/conferenceCenter/summer-intern-housing/", "June 12 to August 6, 2027, application opens in January, 18 or older"),
)
PHL = dict(
    slug="finance-internships-philadelphia", parent=PILLAR,
    h1="Finance internships in Philadelphia, the suburbs and Wilmington",
    title="Finance Internships Philadelphia: Summer 2027 | M&A Prep",
    desc="Finance internships in Philadelphia are spread from Malvern to Wilmington. See live 2027 postings at Citi, Vanguard, KBRA and Perpay, plus pay and housing.",
    short="Most finance internships we found near Philadelphia are not in the city itself. Vanguard is in Malvern, KBRA's team is in Dresher, and Citi's credit card group is in Wilmington, Delaware, where its summer 2027 analyst job posts a $90,000 annual rate. All three were live on January 2, 2027. Search by suburb, or you will miss them.",
    lede=["Type \"finance internships Philadelphia\" into a job site and you get a short, sad list. Type Malvern, Conshohocken, Dresher or Wilmington and it gets better. This page does that search for you.",
          "It is a smaller market than New York, and the grade cutoffs we saw are gentler: 3.2 at Cerity Partners and 3.3 for a full-time job at Citi."],
    sections=[
        ("The map: where the finance jobs sit",
         tbl(["Place", "What is there", "Live for summer 2027"], [
             ["Wilmington, Delaware", f"Credit card and consumer banking. {x('lbr', 'The Federal Reserve')} lists 17 large banks with a legal home here, including PNC, TD and Santander. The biggest one based in Philadelphia itself ranks 1,158th.", x("citicc", "Citi, consumer cards") + ", $90,000 rate"],
             ["Malvern", "Vanguard", x("vgc2c", "Adviser track") + " and " + x("vgit", "investment systems")],
             ["Dresher", "KBRA's real estate credit team", x("kbrapa", "KBRA intern") + ", $23/hr"],
             ["West Conshohocken", "Wealth managers", x("cerpa", "Cerity Partners") + ", paid, 3.2 GPA"],
             ["Center City", "Startups, private equity, accounting firms", x("perpay", "Perpay, finance") + ", moving help offered"]])
         + p("A legal home is not the same as a big office, so do not tell PNC you admire its Wilmington headquarters. But cards really are the local trade.")),
        ("Juniors: apply in this order",
         ol(f"<b>{x('citicc', 'Citi consumer cards')}.</b> The title still says 2026. The text asks for graduation between December 2027 and June 2028, which is you. About $1,731 a week.",
            f"<b>{x('kbrapa', 'KBRA')}.</b> June 2 to August 5. Any concentration, with finance, accounting or math preferred. You will read property loans. No visa sponsorship.",
            f"<b>{x('perpay', 'Perpay')}.</b> 10 to 12 weeks, graduating winter 2027 to summer 2028. It says customers have used more than $1 billion of spending power, so credit questions are fair game.",
            f"<b>{x('vgc2c', 'Vanguard adviser track')}.</b> Only if you are in a certified financial planner course already. Otherwise skip it. {a('vanguard-internship', 'The Vanguard guide')} covers the rest.",
            f"<b>{x('cerpa', 'Cerity')}.</b> No class year named, so sophomores and first-years can try too.")),
        ("Mini case: does this credit card customer make money?",
         problem("The Wilmington question (made-up numbers)",
                 "A customer carries a $3,000 balance all year at 20% interest. The bank pays 4% to borrow that money. Four out of every 100 dollars lent are never repaid. Rewards, mail and service cost $150. What is left?",
                 [("Interest earned", "$3,000 x 20%", "$600"),
                  ("Cost of the bank's money", "$3,000 x 4%", "$120"),
                  ("Expected losses", "$3,000 x 4%", "$120"),
                  ("Rewards and service", "given", "$150"),
                  ("Profit before tax", "$600 - $120 - $120 - $150", "$210")],
                 "$210, or 7% of the balance. Now the follow-up: losses double to 8%. Profit falls to $90. That is why a card team watches losses every single day.")
         + p("Try the same customer paying in full each month. No interest, so the bank lives on store fees. Would you still want them? Most card banks say yes, and the reason makes a good answer.")),
        ("The co-op calendar is a back door",
         p(f"Here is proof that local hiring is not only a summer thing. {x('vgcoop', 'Vanguard')} runs six-month roles that start March 29 for Drexel students and in January for others. Those ones are software jobs, but the calendar is the point: a six-month intern is normal there.",
             f"If you attend any school nearby and missed summer, ask a wealth manager or a small fund about 15 hours a week this spring. {a('off-cycle-finance-internships', 'Off-cycle internships')} has the wording.")),
        ("Seniors, sophomores and first-years",
         p(f"<b>21, graduating:</b> {x('llr', 'LLR Partners')} is hiring a 2027 investment analyst straight from college. That is private equity with no banking first, which is uncommon, and the firm has raised over $7.5 billion. {x('protph', 'Protiviti')} pays $72,000 to $87,000, and {x('citicft', 'Citi cards')} has a full-time analyst job with a 3.3 GPA and a $90,000 to $155,000 range.",
             f"<b>19, sophomore:</b> we found no summer 2028 finance posting in Philadelphia on January 2. Apply to {a('finance-internships-nyc', 'New York')} for 2028 and use Cerity for this summer.",
             "<b>18, first-year:</b> put next November on your calendar. LLR ran a case competition this winter for the class of 2029, with teams of four, $1,000 for each winner and early interviews. It has closed. If it returns, your class would be next.")),
        ("If you are 17",
         p(f"The city's {x('c2l', 'Career Connected Learning')} program offers paid internships and projects to residents aged 12 to 24. The 2027 dates were not posted when we checked. Ask for a credit union, a bank branch or a nonprofit's finance office. {SAFE}")),
        ("Living here for ten weeks",
         p(f"{x('drex', 'Drexel')} houses outside interns from June 12 to August 6, 2027, with early and late stays possible. You must be 18 unless a parent comes along. The form opens this month. That is a good base for Center City. For Malvern, Dresher or Wilmington, ask your manager how people without cars get in before you sign anything.")),
        ("Open and upcoming right now", op(text="Philadelphia|Malvern|Wilmington|Bala Cynwyd|Conshohocken", limit=8)),
        ("Sources", srcs("lbr", "citicc", "vgc2c", "vgit", "kbrapa", "cerpa", "perpay", "vgcoop", "llr", "llrcc", "protph", "citicft", "c2l", "drex")),
    ],
    faqs=[
        ("What companies have finance internships near Philadelphia?", "For summer 2027, live postings on January 2 included Citi in Wilmington, Vanguard in Malvern, KBRA in Dresher, Cerity Partners in West Conshohocken and Perpay in Center City."),
        ("How much do Philadelphia finance internships pay?", "KBRA posts $23 an hour in Dresher. Citi posts a $90,000 annual rate in Wilmington, about $1,731 a week. Perpay and Cerity do not print a figure."),
        ("Does Vanguard have finance internships in Malvern?", "Yes. Its adviser internship for summer 2027 takes juniors enrolled in a certified financial planner program, and a separate technology internship supports investment systems."),
        ("Can I do a finance internship in Philadelphia during the school year?", "Yes, if you ask. Vanguard runs six-month co-ops in Malvern that start in January or March, though those are software roles. For finance, ask small firms directly about part-time spring or fall work."),
    ],
    related=["vanguard-internship", "citi-internship", "susquehanna-internship", "pnc-internship", "wealth-management-internship", "private-equity-internship", "off-cycle-finance-internships", "finance-internships-boston"],
    cta=("Short market, so write better emails. Find people to talk to.", "Plan a coffee chat", "#coffee"),
)
# ================================================================== Atlanta
add(
    gafin=("Georgia Department of Economic Development, fintech", "https://georgia.org/industries/fintech", "More than 260 fintech companies in Georgia as of 2025; the area is called Transaction Alley"),
    hlatl=("Houlihan Lokey, 2027 investment banking, Atlanta business services", f"{HLC}/Atlanta-GA-USA/XMLNAME-2027-Investment-Banking-Summer-Financial-Analyst--Class-of-2028----Atlanta-Business-Services_R2863", "$110,000 annual rate, summer 2027, class of 2028"),
    genpt=("Genuine Parts, finance and accounting intern", f"https://genpt.wd1.{WD}/Careers/job/Finance-and-Accounting-Internship---Summer-2027_R26_0000038193", "May 24 to July 30, 2027, rising juniors and seniors, 3.25 GPA preferred"),
    assur=("Assurant, global finance intern, Atlanta", f"https://assurant.wd1.{WD}/Assurant_Careers/job/Atlanta-GA/Summer-2027-Intern--Global-Finance-Intern_R-115643", "$25 an hour, 12 weeks, May 17 to August 7, 2027, graduating December 2027 to June 2029"),
    protatl=("Protiviti, 2027 audit and financial advisory intern, Atlanta", f"{PROT}/ATLANTA---PEACHTREE-RD/Atlanta-Internal-Audit-and-Financial-Advisory-Intern---2027_JR-258876-1", "$28 to $38 an hour, 18 or older"),
    atlfed=("Atlanta Fed, 2027 strategy and risk intern", f"https://rb.wd5.{WD}/FRS/job/Atlanta-GA/XMLNAME-2027-Summer-Internship-Program---Strategy-and-Risk-Intern_R-0000034090", "Paid, transit passes, no housing, comes down January 9, 2027, no sponsorship"),
    trsc=("Truist, 2028 structured credit, Atlanta", f"{TRU}/Atlanta-GA/XMLNAME-2028-Structured-Credit-Summer-Analyst_R0123235", "$48 an hour, comes down January 15, 2027"),
    trmm=("Truist, 2028 middle market sponsors and corporate finance, Atlanta", f"{TRU}/Atlanta-GA/XMLNAME-2028-Middle-Market-Sponsors---Corporate-Finance-Summer-Analyst_R0123236", "$48 an hour, comes down January 15, 2027"),
    trpf=("Truist, 2028 project finance, Atlanta", f"{TRU}/Atlanta-GA/XMLNAME-2028-Project-Finance-Summer-Analyst--Internship-_R0123164-1", "$48 an hour, comes down January 16, 2027"),
    trlf=("Truist, 2028 leveraged finance, Atlanta", f"{TRU}/Atlanta-GA/XMLNAME-2028-Leveraged-Finance-Summer-Analyst--Internship-_R0123166-1", "$48 an hour, comes down January 16, 2027"),
    trer=("Truist, 2028 equity research, New York and Atlanta", f"{TRU}/New-York-NY/XMLNAME-2028-Equity-Research-Summer-Analyst--Internship-_R0123158-1", "$48 an hour, comes down January 16, 2027"),
    gugatl=("Guggenheim, 2028 investment banking, Atlanta business services", f"{GUG}/Atlanta-GA--US/XMLNAME-2028-Guggenheim-Securities-Investment-Banking-Summer-Analyst---Atlanta-Business-Services_14968", "$110,000 annual rate"),
    roark=("Roark Capital, 2028 summer analyst, Atlanta", f"{GH}/roarkcapitalgroup/jobs/5442468008", "Private equity, $43 billion managed, franchise companies, 3.7 GPA minimum"),
    voypm=("Voya, 2027 junior portfolio analyst, Atlanta", f"{VOY}/Atlanta-GA/IM-Entry-Level-Analyst-Program-Jr-Portfolio-Analyst_JR0033433", "$75,000 to $90,000, full-time from July 2027"),
    voycr=("Voya, 2027 junior credit research analyst, Atlanta", f"{VOY}/Atlanta-GA/IM-Entry-Level-Analyst-Program---Jr-Credit-Research-Analyst_JR0033434", "$75,000 to $90,000, full-time from July 2027"),
    marre=("Marsh Re, 2027 risk analyst, Atlanta", f"https://mmc.wd1.{WD}/MMC/job/Atlanta---Lenox/Marsh-Re--Risk-Analyst---Atlanta---College-Program-2027_R_375706", "$70,000, reviewed as applications arrive"),
    hlpva=("Houlihan Lokey, 2027 portfolio valuation, full-time, Atlanta", f"{HLC}/Atlanta-GA-USA/XMLNAME-2027-Financial-Analyst--Class-of-2027---Portfolio-Valuation-and-Fund-Advisory-Services---Atlanta_R3780", "$80,000 to $95,000, class of 2027"),
    atlyouth=("CBS News Atlanta, summer youth employment", "https://www.cbsnews.com/atlanta/news/atlanta-highlights-success-of-summer-youth-employment-program-giving-nearly-6000-teens-a-jumpstart/", "The city program placed almost 6,000 young people; in January 2026 sign-up was about to open"),
    gtech=("Georgia Tech, intern lodging", "https://conference.gatech.edu/internlodging", "May 23 to August 3, 2027, $52.46 a night plus tax, $50 fee, 14-night minimum, 18 or older"),
)
ATL = dict(
    slug="finance-internships-atlanta", parent=PILLAR,
    h1="Finance internships in Atlanta: Truist, payments and the rest",
    title="Finance Internships Atlanta: Summer 2027, 2028 | M&A Prep",
    desc="Finance internships in Atlanta: a banking seat for summer 2027, ten Truist programs closing mid January, company finance jobs, pay and intern housing.",
    short="Two clocks are running in Atlanta. Truist's summer 2028 programs, at $48 an hour, went up January 1, 2027 and come down January 15 and 16. For summer 2027, Houlihan Lokey still had an Atlanta investment banking seat up on January 2 at a $110,000 annual rate, and Assurant, Protiviti and Genuine Parts were hiring too.",
    lede=["Sophomores who want a bank in the South should jump to the two-week list below and apply. Juniors and seniors have a little more air, except for one Atlanta Fed job that closes January 8.",
          f"Finance internships in Atlanta cover more than banking. Georgia counts {x('gafin', 'more than 260 fintech companies')}, enough that the area is nicknamed Transaction Alley, and 14 Fortune 500 companies are {x('f500', 'based in the metro area')}."],
    sections=[
        ("Juniors: summer 2027 in Atlanta",
         card("The banking one", tag="Rare in January", items=[
             f"{x('hlatl', 'Houlihan Lokey, business services')}: $110,000 annual rate, about $2,115 a week, class of 2028.",
             f"Business services means staffing, testing labs, security, uniforms. Learn two recent deals in it before you apply. {a('houlihan-lokey-internship', 'Houlihan guide')}."])
         + tbl(["Company finance", "Pay", "Dates and rules"], [
             [x("protatl", "Protiviti, audit and advisory"), "$28 to $38/hr", "18 or older"],
             [x("assur", "Assurant, global finance"), "$25/hr", "May 17 to August 7. Graduating December 2027 to June 2029, so sophomores count."],
             [x("honey", "Honeywell, finance"), "$24.50/hr", "Moving help past 50 miles. US person required. Comes down March 31."],
             [x("voyafa", "Voya, financial analyst"), "$23 to $27/hr", "Posted December 28. Ask about the term."],
             [x("genpt", "Genuine Parts, finance and accounting"), "Not shown", "May 24 to July 30. Rising juniors and seniors, 3.25 preferred."],
             [x("atlfed", "Atlanta Fed, strategy and risk"), "Paid, rate not shown", "<b>Last day January 8.</b> Free transit passes, no housing."]])),
        ("Seniors, 21: full-time, class of 2027",
         ul(f"{x('hlpva', 'Houlihan Lokey, portfolio valuation')}: $80,000 to $95,000.",
            f"{x('voypm', 'Voya, portfolio analyst')} and {x('voycr', 'credit research')}: $75,000 to $90,000, starting July 2027. Research seats for new graduates do not come up often.",
            f"{x('marre', 'Marsh Re, risk analyst')}: $70,000. Insurance for insurance companies. Strange, stable and good at math.")
         + p(f"{a('asset-management-internship', 'Asset management')} explains what the two Voya jobs feel like day to day.")),
        ("The two-week list: Truist in Atlanta, summer 2028",
         tbl(["Apply by", "Team", "What it does, in plain words"], [
             ["January 14", x("truco", "Corporate banking"), "Lends to large companies"],
             ["January 14", x("trsc", "Structured credit"), "Lends against pools of loans"],
             ["January 14", x("trmm", "Middle market sponsors"), "Lends to companies owned by private equity"],
             ["January 15", x("truib", "Investment banking"), "Sells companies. Atlanta covers consumer, healthcare and real estate."],
             ["January 15", x("trust", "Sales and trading"), "Trades for clients"],
             ["January 15", x("trer", "Equity research"), "Writes opinions on stocks"],
             ["January 15", x("trpf", "Project finance"), "Funds power plants and roads"],
             ["January 15", x("trlf", "Leveraged finance"), "Loans for buyouts"],
             ["January 15", x("trufx", "Currencies") + " and " + x("trude", "derivatives"), "Helps companies fix prices and rates"]])
         + p("All pay $48 an hour for about 10 weeks. All want graduation in December 2028 or May or June 2029. None sponsors a visa. Pick two that you can explain. Applying to all ten says you do not know which one you want.",
             f"Also open for 2028: {x('gugatl', 'Guggenheim business services')} at a $110,000 rate, and {x('roark', 'Roark Capital')}, a private equity firm that owns franchise brands and sets a hard 3.7 GPA minimum. {a('truist-internship', 'Our Truist guide')} has interview notes.")),
        ("How a payments company makes money",
         problem("The swipe (made-up processor, real logic)",
                 "Stores run $50 million a month through a processor. It charges them 2.5%. It passes 2.1% on to the customer's bank and the card network. Its own costs are $120,000 a month. What does it earn, and what if volume grows 10%?",
                 [("Charged to stores", "$50m x 2.5%", "$1,250,000"),
                  ("Passed on", "$50m x 2.1%", "$1,050,000"),
                  ("Kept", "$1,250,000 - $1,050,000", "$200,000"),
                  ("Profit", "$200,000 - $120,000", "$80,000"),
                  ("Profit at $55m a month", "$55m x 0.4% - $120,000", "$100,000")],
                 "Volume up 10%, profit up 25%. The costs stayed put. If an Atlanta fintech asks why investors like payments, that is the answer in one line.")),
        ("First-years and high schoolers",
         p("<b>18:</b> Protiviti's age rule is 18, but it is aimed at people near graduation. Assurant reaches back to June 2029 graduates, which is one year ahead of you. So your job this year is a campus bank branch, a family friend's books, or a fintech that needs help with support tickets and spreadsheets.",
             f"<b>17:</b> the city's {x('atlyouth', 'summer youth employment program')} has placed almost 6,000 young people. Last January it was just about to open sign-ups, and we did not find the 2027 date. Search for it this week and again in February. {a('investment-banking-for-high-school-students', 'Banking for high school students')} has things to learn meanwhile. {SAFE}")),
        ("Where to stay",
         p(f"{x('gtech', 'Georgia Tech')} rents to interns from other schools, May 23 to August 3, 2027, at $52.46 a night plus tax and a $50 fee, with a 14-night minimum. Seventy nights is about $3,672 before tax. Against ten weeks at Assurant's $25 an hour ($10,000 before tax), that is 37%. You must be 18. It is in Midtown, so check the train to your office first.")),
        ("Open and upcoming right now", op(text="Atlanta", limit=8)),
        ("Sources", srcs("gafin", "f500", "truco", "trsc", "trmm", "truib", "trust", "trer", "trpf", "trlf", "trufx", "trude", "gugatl", "roark", "hlatl", "protatl", "assur", "honey", "voyafa", "genpt", "atlfed", "hlpva", "voypm", "voycr", "marre", "atlyouth", "gtech")),
    ],
    faqs=[
        ("When is the deadline for Truist's 2028 internships in Atlanta?", "The postings come down January 15 or 16, 2027, depending on the team. Apply by January 14 for corporate banking, structured credit and middle market sponsors, and by January 15 for the rest."),
        ("Are there investment banking internships in Atlanta for summer 2027?", "Yes, at least one. Houlihan Lokey's Atlanta business services posting was live on January 2, 2027, at a $110,000 annual rate for the class of 2028."),
        ("What do company finance internships pay in Atlanta?", "Assurant posts $25 an hour, Honeywell $24.50, Voya $23 to $27 and Protiviti $28 to $38 for summer 2027."),
        ("Why is Atlanta known for fintech?", "Georgia had more than 260 fintech companies as of 2025, and the state's economic development office uses the nickname Transaction Alley for the area."),
    ],
    related=["truist-internship", "houlihan-lokey-internship", "private-equity-internship", "accounting-internship", "sophomore-finance-internships", "finance-rotational-programs", "finance-internships-charlotte", "finance-internships-houston"],
    cta=("Two weeks is enough to get ready if you start today.", "Practice interview questions", "#train"),
)
# ================================================================== Los Angeles
add(
    rclco=("RCLCO Fund Advisors, investments intern, Los Angeles", f"{GH}/rclco/jobs/8243963", "$5,800 a month, 10 weeks, Brentwood office four days a week; advises on about $88 billion of real estate"),
    hudpac=("Hudson Pacific Properties, finance internship", "https://jobs.ashbyhq.com/hudson-pacific-properties/274543ab-0f02-43a5-a80e-10ecdf4636a9", "$25 an hour, 10 weeks from June 14, 2027, deadline January 31, answers in April, no housing"),
    cerla=("Cerity Partners, wealth management intern, El Segundo", f"https://ceritypartners.wd12.{WD}/202506/job/El-Segundo-Office/Wealth-Management-Internship_R831", "$25 an hour, 30 to 40 hours a week, 3.2 GPA"),
    pimts=("PIMCO, trade support intern, Newport Beach", f"https://pimco.wd1.{WD}/pimco-careers/job/Newport-Beach-CA-USA/XMLNAME-2027-Summer-Intern---Trade-Support-Analyst_R106744", "$43.26 an hour, summer 2027"),
    wfmkla=("Wells Fargo, 2028 markets, Los Angeles", f"{WFJ}/LOS-ANGELES-CA/XMLNAME-2028-Markets-Summer-Analyst-Program-CA---Early-Careers_R-592839", "$53 an hour, last day January 24, 2027"),
    mufla=("MUFG, 2028 investment banking, Los Angeles", f"{MUF}/MUFG-Careers/job/Los-Angeles-CA/XMLNAME-2028-Investment-Banking-Summer-Analyst---Los-Angeles_10081282-WD-1", "$33 an hour, 10 weeks, 11755 Wilshire Boulevard"),
    hlla=("Houlihan Lokey, 2027 portfolio valuation, full-time, Los Angeles", f"{HLC}/Los-Angeles-CA-USA/XMLNAME-2027-Financial-Analyst--Class-of-2027---Portfolio-Valuation-and-Fund-Advisory-Services---Los-Angeles_R3715", "$80,000 to $95,000, class of 2027"),
    hirela=("HIRE LA's Youth", "https://hirelayouth.com/", "Ages 14 to 24, page lists $17.27 an hour"),
    lacou=("Los Angeles County, Youth@Work", "https://opportunity.lacounty.gov/youthatwork/", "Paid work for ages 14 to 24"),
    oxy=("Occidental College, summer intern housing", "https://www.oxy.edu/offices-services/events-campus/summer-camps-programs/summer-intern-housing", "May 23 to July 31, 2027; shared $3,190 for five weeks plus $652 a week, single $4,605 plus $943 a week; 18 or older; 5 to 10 weeks"),
)
LAX = dict(
    slug="finance-internships-los-angeles", parent=PILLAR,
    h1="Finance internships in Los Angeles: property, banks and bonds",
    title="Finance Internships Los Angeles 2027 and 2028 | M&A Prep",
    desc="Finance internships in Los Angeles for 2027 and 2028: real estate firms, home-grown banks, PIMCO down the coast, posted pay, dates and a commute warning.",
    short="Los Angeles is small for banking and strong for real estate. RCLCO pays $5,800 a month for a 10-week summer 2027 internship, and Hudson Pacific pays $25 an hour with a January 31, 2027 deadline. PIMCO pays $43.26 an hour, but it is in Newport Beach, a different county. Wells Fargo and MUFG are hiring for 2028.",
    lede=["Nobody moves to Los Angeles for spreadsheets, which helps you. The finance internships in Los Angeles are fewer than in New York, spread over a huge area, and heavy on buildings. So ask for real estate before you ask for \"banking\".",
          f"The other thing LA has is its own banks. The Federal Reserve {x('lbr', 'counts 18 large ones')} based in the city."],
    sections=[
        ("Before you apply: look at the map, then the clock",
         card("The Newport Beach trap", tag="Ask this first", items=[
             f"PIMCO's two postings, {x('pimco', 'client management')} and {x('pimts', 'trade support')}, are the best paid ones here for summer 2027. The office is in Newport Beach, in Orange County.",
             "Wells Fargo's commercial real estate seats may be in Irvine, also Orange County.",
             "RCLCO is in Brentwood on the west side. Cerity is in El Segundo, near the airport. MUFG's bankers are on Wilshire Boulevard.",
             "Pick where you sleep after you know which one said yes. Ask \"how do interns get to the office?\" on the first call."])),
        ("Juniors: summer 2027 in and around the city",
         tbl(["Firm", "Pay", "Read this part"], [
             [x("pimts", "PIMCO, trade support") + " and " + x("pimco", "client management"), "$43.26/hr, about $1,730 a week", "Newport Beach. Bonds, not stocks."],
             [x("rclco", "RCLCO, real estate investments"), "$5,800 a month", "10 weeks, four office days. Starts you toward a full-time analyst seat."],
             [x("hudpac", "Hudson Pacific, property company"), "$25/hr", "<b>Apply by January 31.</b> Starts June 14. You hear in April."],
             [x("cerla", "Cerity Partners, wealth management"), "$25/hr", "El Segundo. 3.2 GPA, 30 to 40 hours a week."]])
         + p(f"RCLCO says the work is real analysis and that interns are considered for full-time analyst jobs. It advises on about $88 billion of property. That makes it the strongest line on this page for anyone aiming at {a('real-estate-private-equity-internship', 'real estate private equity')}.",
             "Hudson Pacific's April answer is late. Keep interviewing elsewhere while you wait.")),
        ("Seniors, 21: the class of 2027",
         p(f"Houlihan Lokey has two full-time openings with Los Angeles seats: {x('hlla', 'portfolio valuation')} at $80,000 to $95,000 and {x('hlcs', 'complex securities')} at $85,000. Both are about putting a price on things that do not trade. Dry, respected, and a common bridge to other jobs. {a('full-time-investment-banking-recruiting', 'Full-time recruiting')} has the wider plan.")),
        ("The real estate question you will get in LA",
         problem("What is this building worth? (made-up building)",
                 "An office building collects $6.0 million a year in rent. Running it costs $2.4 million. Buyers want a 6% yearly return on similar buildings. What is it worth, and what if buyers start asking for 7%?",
                 [("Income after running costs", "$6.0m - $2.4m", "$3.6 million"),
                  ("Value at 6%", "$3.6m / 0.06", "$60 million"),
                  ("Value at 7%", "$3.6m / 0.07", "about $51.4 million"),
                  ("Change", "$51.4m / $60m - 1", "about -14%")],
                 "Same building, same tenants, 14% cheaper. The return buyers ask for is called the cap rate. Say: \"When rates rise, cap rates tend to rise, and values fall even if rents hold.\"")
         + p("Then drive past a real one. Count the lit floors at 2 pm. An opinion about one actual LA building beats any definition.")),
        ("Banks that grew up here",
         tbl(["Bank", "Assets, September 30, 2026", "US rank"], [
             ["City National, Los Angeles", "$102 billion", "30th"],
             ["East West, Pasadena", "$86 billion", "34th"],
             ["Banc of California, Los Angeles", "$35 billion", "55th"],
             ["Cathay, Los Angeles", "$26 billion", "76th"],
             ["Bank of Hope, Los Angeles", "$19 billion", "94th"]])
         + p(f"These are commercial banks: they lend to local companies, landlords and importers. None of the five is in the postings we checked, so go straight to their own career pages and ask about summer 2027. If you speak a second language, say so in the first line of your email. {a('corporate-banking-internship', 'Corporate banking')} explains the job.")),
        ("Sophomores: summer 2028",
         ul(f"<b>Wells Fargo</b>, last day January 24: {x('wfmkla', 'markets')} at $53/hr, {x('wfca', 'investment banking')} at $53/hr, where the LA seats cover private equity clients, and {x('wfcreca', 'commercial real estate')} at $48 to $53/hr.",
            f"<b>MUFG</b>, no date listed: {x('mufla', 'investment banking')} at $33/hr and {x('mufca', 'corporate banking')} at $45/hr. Yes, the banking one pays less. They are separate teams.",
            f"<b>Houlihan Lokey</b>: {x('hlpv', 'portfolio valuation')} at an $85,000 to $95,000 rate.")
         + p(f"Houlihan does not have to be a stranger to you. {a('houlihan-lokey-internship', 'Read how it hires')}, since it also has both senior jobs above.")),
        ("Ages 14 to 18, and your first year of college",
         p(f"{x('hirela', 'HIRE LA')} and the county's {x('lacou', 'Youth@Work')} both place people aged 14 to 24 in paid jobs. HIRE LA's page lists $17.27 an hour. Placements vary, so ask for a city office, a credit union or a nonprofit with a bookkeeper.",
             f"At 18, ask a local property manager if you can help track rents for the summer. It sounds dull. In two years it is a better interview story than a club title. {SAFE}")),
        ("Housing with a real price on it",
         p(f"{x('oxy', 'Occidental College')} rents to interns from May 23 to July 31, 2027, for five to ten weeks. A shared room is $3,190 for five weeks and $652 for each extra week, so ten weeks is $6,450. A single is $4,605 plus $943 a week, or $9,320 for ten. At $25 an hour you would earn $10,000 before tax in ten weeks. Share the room.")),
        ("Open and upcoming right now", op(text=r"\bLA\b|Los Angeles|Newport Beach", limit=8)),
        ("Sources", srcs("lbr", "pimco", "pimts", "wfcreca", "rclco", "hudpac", "cerla", "wfmkla", "wfca", "mufla", "mufca", "hlpv", "hlla", "hlcs", "hirela", "lacou", "oxy")),
    ],
    faqs=[
        ("What finance internships are in Los Angeles for summer 2027?", "RCLCO, Hudson Pacific and Cerity Partners had live postings on January 2, 2027. PIMCO had two in Newport Beach, in Orange County. Hudson Pacific's deadline is January 31."),
        ("How much do finance internships pay in Los Angeles?", "For summer 2027, $25 an hour at Hudson Pacific and Cerity, $5,800 a month at RCLCO, and $43.26 an hour at PIMCO. Wells Fargo posts $53 an hour for its 2028 markets program."),
        ("Is PIMCO in Los Angeles?", "No. Its main internship postings are in Newport Beach, in Orange County. Plan housing and driving for there, not for downtown Los Angeles."),
        ("Are there finance jobs for high school students in LA?", "HIRE LA and the county's Youth@Work program place ages 14 to 24 in paid jobs. They are general programs, so ask for an office or finance placement."),
    ],
    related=["real-estate-private-equity-internship", "pimco-internship", "houlihan-lokey-internship", "wealth-management-internship", "wells-fargo-internship", "cold-email-investment-banking", "finance-internships-san-francisco", "finance-internships-dallas"],
    cta=("Hudson Pacific closes January 31. Put it where you will see it.", "Open the tracker", "#recruit"),
)

GUIDES = [NYC, CHI, BOS, CLT, DAL, HOU, SFO, PHL, ATL, LAX]

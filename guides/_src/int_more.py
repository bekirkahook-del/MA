#!/usr/bin/env python3
"""Cross-cutting internship guides (Jan 2, 2027): visas, GPA, HireVue, certificates, MSF,
insight programs, programs for women, internship prep, student funds, and the deadline calendar.

Every date, pay figure and rule links to the page it came from. Rows marked "posting end date" use
the date the firm's own job page says the ad comes down. The deadline page is the one that goes
stale first: refresh its rows in January, June and September.
Built by career_build.py together with the internship pages.
"""
import html

from careerkit import a, card, mail, ol, openings, p, problem, qa, script_block, sources, tbl, ul

PARENT = "finance-internships"


def x(src, text):
    """Outside link from a source tuple. No link if the posting is closed or closes by January 5, 2027."""
    if src[1] in SHUT:
        return text
    return f'<a href="{html.escape(src[1], quote=True)}" rel="noopener">{text}</a>'


def op(**k):
    return openings(**k).replace("\u2013", " to ")


def srcs(*rows, note=""):
    """sources(), without repeats"""
    seen, out = set(), []
    for r in rows:
        if r[1] not in seen:
            seen.add(r[1])
            out.append((r[0] + " (now closed)",) + tuple(r[1:]) if r[1] in GONE and "closed" not in r[0] else r)
    return sources(*out, note=note)


# ---------------------------------------------------------------- sources used on more than one page
JPM = ("JPMorgan 2028 Investment Banking Sophomore Analyst Program, Latin America team, New York", "https://jpmc.fa.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1001/job/210815231")
JPM27 = ("JPMorgan 2027 Investment Banking Summer Analyst (Tulane University copy, 2027 cycle, now closed)", "https://careerengagement.tulane.edu/jobs/jpmorganchase-2027-global-investment-banking-summer-analyst-program/")
BARC = ("Barclays 2028 Banking Analyst internship, Chicago", "https://search.jobs.barclays/job/chicago/banking-analyst-summer-internship-program-2028-chicago/13015/103680420416")
TD = ("TD 2028 Summer Analyst, investment banking generalist, New York", "https://wd3.myworkdaysite.com/recruiting/td/TD_Bank_Careers/job/XMLNAME-2028-Summer-Analyst-Program---Investment-Banking--Generalist--New-York-_R_1527132")
TDCM = ("TD 2028 Summer Analyst, capital markets, New York", "https://td.wd3.myworkdayjobs.com/TD_Bank_Careers/job/New-York-New-York/XMLNAME-2028-Summer-Analyst-Program---Capital-Markets--New-York-_R_1527391")
MIZ = ("Mizuho 2028 Investment Banking Summer Analyst, San Francisco", "https://mizuho.wd1.myworkdayjobs.com/en-US/Mizuho_Confidential/job/XMLNAME-2028-Investment-Banking-Summer-Analyst---San-Francisco_R7499")
WF = ("Wells Fargo 2028 Investment Banking Summer Internship", "https://www.wellsfargojobs.com/en/jobs/r-588577/2028-investment-banking-summer-internship-early-careers/")
STIF = ("Stifel and KBW 2028 Investment Banking Summer Analyst", "https://careers-stifel.icims.com/jobs/11840/2028-kbw-investment-banking-summer-analyst---richmond/job")
STIFNY = ("Stifel 2028 Investment Banking Summer Analyst, New York", "https://careers-stifel.icims.com/jobs/11609/2028-stifel-investment-banking-summer-analyst---new-york/job")
SANT = ("Santander 2028 Investment Banking Summer Analyst, San Francisco", "https://santander.wd3.myworkdayjobs.com/pt-BR/SantanderCareers/job/XMLNAME-2028-Investment-Banking-Summer-Analyst-Program---San-Francisco_Req1636519")
WB = ("William Blair 2028 Leveraged Finance Summer Analyst, Chicago", "https://www.williamblair.com/Careers/job-description?gh_jid=5280560007")
HSBC = ("HSBC 2028 Investment Banking internship, New York", "https://apply.careers.hsbc.com/emergingtalent/job/New-York-Investment-Banking-Internship-NY-10001/1378904557/")
SCOT = ("Scotiabank 2028 Investment Banking internship, New York (Pace University copy)", "https://careerservices.pace.edu/jobs/scotiabank-2028-investment-banking-internship-nyc/")
DBF = ("Deutsche Bank 2028 Fixed Income and Currencies internship, New York", "https://db.recsolu.com/external/requisitions/peMNnhnvhIBj-AzUqy2KPQ")
DBAPP = ("Deutsche Bank, application windows and process", "https://careers.db.com/students-graduates/your-application/")
BMO = ("BMO 2028 Middle Market M&A internship, Minneapolis", "https://bmo.wd3.myworkdayjobs.com/External/job/Minneapolis-MN-USA/Middle-Market-M-A-Internship---Minneapolis--MN--Summer-2028-_R260031876-1")
PIPER = ("Piper Sandler 2028 Investment Banking Summer Analyst, Chicago", "https://pipersandler.wd501.myworkdayjobs.com/Piper_Sandler_Careers/job/Chicago-IL/Campus-Recruiting---2028-Investment-Banking-Summer-Analyst---Chicago--IL_R-100783")
HW = ("Harris Williams 2028 M&A Summer Analyst, Boston", "https://pnc.wd5.myworkdayjobs.com/HarrisWilliams/job/Harris-Williams-Boston---1-Int-MA043/XMLNAME-2028-M-A-Summer-Analyst---Boston_R243373")
SOL = ("Solomon Partners 2028 Investment Banking Summer Analyst, New York", "https://job-boards.greenhouse.io/solomonpartnersstudentsgraduates/jobs/4716102006")
FTP = ("FT Partners 2028 Summer Analyst, San Francisco", "https://job-boards.greenhouse.io/financialtechnologypartners/jobs/8929161002")
CITI = ("Citi 2028 Investment Banking Summer Analyst, New York", "https://jobs.citi.com/job/new-york/banking-investment-banking-summer-analyst-new-york-us-2028/287/104042601824")
RBC = ("RBC 2028 Global Investment Banking Summer Analyst, New York", "https://rbc.wd3.myworkdayjobs.com/RBCEARLYTALENT1/job/New-York-New-York-United-States-of-America/XMLNAME-2028-Capital-Markets--Global-Investment-Banking-Summer-Analyst_R-0000191661")
HL = ("Houlihan Lokey 2028 Power, Utilities and Renewables analyst, New York", "https://hl.wd1.myworkdayjobs.com/Campus/job/New-York-NY-USA/XMLNAME-2028-Summer-Financial-Analyst---Power--Utilities---Renewables--Class-of-2029----New-York_R3853")
PJT = ("PJT Partners 2028 Summer Analyst, Private Capital Solutions", "https://pjtpartners.wd1.myworkdayjobs.com/en-US/Students/job/XMLNAME-2028-Summer-Analyst---Private-Capital-Solutions_R0003633")
PWP = ("Perella Weinberg 2028 Advisory Summer Analyst", "https://pwpcareers.tal.net/vx/mobile-0/appcentre-pwpext/brand-4/candidate/so/pm/1/pl/2/opp/1123-2028-US-Advisory-Summer-Analyst-NY-CHI-FL-LA-SF/en-GB")
GUGG = ("Guggenheim Securities 2028 Summer Analyst, New York", "https://guggenheim.wd1.myworkdayjobs.com/en-US/Guggenheim_Careers_Campus/job/XMLNAME-2028-Guggenheim-Securities-Investment-Banking-Summer-Analyst---New-York-Generalist-Program_14974")
LAZ = ("Lazard 2028 Summer Analyst, New York", "https://icbpjb.fa.ocs.oraclecloud.com/hcmUI/CandidateExperience/en/sites/lazardstudentcareers/job/6768")
MOE = ("Moelis student opportunities list", "https://moelis-careers.tal.net/candidate/jobboard/vacancy/2/adv/")
CAP = ("Capstone Partners Summer Internship 2028, Boston", "https://huntington.wd12.myworkdayjobs.com/HNBcareers/job/Boston-MA/Capstone-Partners---Summer-Internship-2028_R0078049")
SMBC = ("SMBC 2028 Summer Intern Program", "https://smbc.recsolu.com/jobs/FWDD8heolSKwlq61ecBxNw?job_board_id=eaXXV_6DqjCnE-NZ7B8R6A")
UBS = ("UBS summer internship program (rules for the US and Canada)", "https://www.ubs.com/global/en/careers/early-careers/summer-internship-program.html")
UBSFAQ = ("UBS early careers FAQ", "https://www.ubs.com/global/en/careers/early-careers/faq.html")
UBSGM = ("UBS 2028 Global Markets internship, New York (Ramapo College copy)", "https://careercenter.ramapo.edu/jobs/ubs-2028-summer-internship-global-markets-new-york/")
GSP = ("Goldman Sachs, how to prepare", "https://www.goldmansachs.com/careers/students/prepare")
GS28 = ("Goldman Sachs 2028 Summer Analyst Program", "https://www.goldmansachs.com/careers/students/programs-and-internships/americas/2028-summer-analyst-program")
KKR = ("KKR 2028 Summer Analyst FAQ", "https://www.kkr.com/content/dam/kkr/careers/student-careers/resources/kkr-2028-summer-analyst-program-faq.pdf")
KEYD = ("KeyBank 2027 Commercial Bank internship, Denver", "https://keybank.wd5.myworkdayjobs.com/External_Career_Site/job/Denver-CO/XMLNAME-2027-Summer-Commercial-Bank-Internship---Denver--Credit-_R-41397")
KEYR = ("KeyBank 2027 Commercial Bank Rotational Analyst Program, Cleveland", "https://keybank.wd5.myworkdayjobs.com/External_Career_Site/job/Cleveland-OH/XMLNAME-2027-Commercial-Bank-Rotational-Analyst-Program---Product--Risk---Operations-Track_R-41401")
FITCH = ("Fitch Ratings Associate Analyst Program 2027, New York", "https://careers.fitch.group/job/New-York-Associate-Analyst-Program%2C-Fitch-Ratings%2C-New-York-2027-NY-10001/1453092533/")
FITCHC = ("Fitch Ratings Associate Analyst Program 2027, Chicago", "https://careers.fitch.group/job/Chicago-Associate-Analyst-Program%2C-Fitch-Ratings%2C-Chicago-2027-IL-60290/1453093633/")
FTI = ("FTI Consulting 2027 IMPACT Leadership Program", "https://fticonsulting.wd108.myworkdayjobs.com/FTIConsultingCareers/job/United-States/XMLNAME-2027-IMPACT-Leadership-Program_JR260427")
TROW = ("T. Rowe Price 2027 quantitative equity internship", "https://troweprice.gr8people.com/jobs/21956/2027-quantitative-equity-investing-internship-program")
MS27 = ("Morgan Stanley 2027 Investment Banking Summer Analyst (job board copy, now closed)", "https://jobs.anitab.org/companies/morgan-stanley/jobs/64372993-2027-investment-banking-summer-analyst-program-united-states")
MSWM = ("Morgan Stanley 2027 Wealth Management Summer Analyst (job board copy)", "https://www.zing.com/jobdetails?jobIdHash=08a53b2fddb41b263572bf2b6b1a1b8e")
JQR = ("JPMorgan 2027 Quantitative Research, Markets summer internship", "https://jpmc.fa.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1001/job/210774038")
IMC = ("IMC Launchpad", "https://www.imc.com/us/careers/students-graduates/programs/launchpad")
OPTQ = ("Optiver QuantFocus 2027", "https://www.optiver.com/join-us/jobs/events/chicago/quantfocus-performance-research-2027/")
P72 = ("Point72 Market Intelligence 2027 internship", "https://job-boards.greenhouse.io/point72/jobs/8885715002")
SPARK = ("Citadel Securities Spark", "https://www.citadelsecurities.com/careers/programs-and-events/citadel-securities-spark/")
DISC = ("Discover Citadel", "https://www.citadel.com/careers/programs-and-events/discover-citadel/")
DATA = ("Citadel Securities Women's Datathon", "https://www.citadelsecurities.com/careers/programs-and-events/datathons/apply-womens-datathon/")
IGNITE = ("Citadel Securities Ignite Women's Trading Program", "https://www.citadelsecurities.com/careers/programs-and-events/ignite-womens-trading-program/")
FIVE = ("Five Rings QT Connect", "https://job-boards.greenhouse.io/fiveringsllc/jobs/5473043008")
DRW = ("Discover DRW Trading", "https://www.drw.com/work-at-drw/listings/discover-drw-trading-3671773")
FTTP = ("Jane Street FTTP, New York", "https://www.janestreet.com/apply-fttp-nyc/")
JSP = ("Jane Street programs and events", "https://www.janestreet.com/join-jane-street/programs-and-events/")
SIGD = ("SIG Discovery Program, capital markets", "https://careers-sig.icims.com/jobs/11259/discovery-program%3a-capital-markets-%28on-site%29/job")
SIGW = ("SIG Discovery Event: Women at Susquehanna", "https://careers-sig.icims.com/jobs/14555/discovery-event%3a-women-at-susquehanna-%28virtual%29/job")
OPTF = ("Optiver FutureFocus", "https://www.optiver.com/join-us/students/programs/futurefocus/")
OPTFT = ("Optiver FutureFocus Tech 2027", "https://www.optiver.com/join-us/jobs/technology/chicago/futurefocus-tech-2027/")
CITIP = ("Citi early career programs", "https://jobs.citi.com/early-career-programs-pre-internships")
LAUNCH = ("SMBC Launch Sophomore Program 2027 (Boston University copy)", "https://careers.bu.edu/events/2027/01/29/register-here-smbc-launch-sophomore-program-2027/")
MLT = ("MLT Career Prep 2029", "https://mlt.smapply.org/prog/careerprep2029_application/")
GWI = ("Girls Who Invest application FAQ", "https://www.girlswhoinvest.org/apply-faqs")
BASL = ("Bank of America Student Leaders", "https://about.bankofamerica.com/en/making-an-impact/student-leaders")
CREW = ("Bain CREW", "https://www.bain.com/careers/work-with-us/internships-programs/crew/")
FIRSTF = ("Bain First Forward", "https://www.bain.com/careers/work-with-us/internships-programs/first-forward/")
JPMB = ("JPMorgan Building The Business Challenge", "https://jpmc.recsolu.com/app/collect/event/tHlLW9UDVjkeG8hyvOFycQ")
RJF = ("Raymond James internship FAQ", "https://www.raymondjames.com/careers/internships-and-student-programs/internship-faq")
CSBI = ("Chicago Summer Business Institute, how to apply", "https://chicagobusinessinstitute.org/how-to-apply/")
NACE = ("NACE, internships and conversion rates", "https://www.naceweb.org/internships")
JPM28 = ("JPMorgan 2028 Investment Banking Summer Analyst Program, New York (last day January 3, 2027)", "https://jpmc.fa.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1001/job/210816694")
MSIB = ("Morgan Stanley 2028 Investment Banking Summer Analyst, United States", "https://morganstanley.tal.net/vx/lang-en-GB/mobile-0/brand-2/candidate/so/pm/1/pl/1/opp/22573-2028-Investment-Banking-Summer-Analyst-Program-United-States/en-GB")
MSFI = ("Morgan Stanley 2028 Fixed Income Summer Analyst, New York", "https://morganstanley.tal.net/vx/lang-en-GB/mobile-0/brand-2/candidate/so/pm/1/pl/1/opp/22686-2028-Fixed-Income-Summer-Analyst-Program-New-York/en-GB")
MSW28 = ("Morgan Stanley 2028 Wealth Management Summer Analyst, New York", "https://morganstanley.tal.net/vx/lang-en-GB/mobile-0/brand-2/candidate/so/pm/1/pl/1/opp/22737-2028-Wealth-Management-Summer-Analyst-Program-New-York/en-GB")
MSER = ("Morgan Stanley 2028 Equity Research Summer Analyst, New York", "https://morganstanley.tal.net/vx/lang-en-GB/mobile-0/brand-2/candidate/so/pm/1/pl/1/opp/22673-2028-Equity-Research-Summer-Analyst-Program-New-York/en-GB")
BOFA = ("Bank of America 2028 Global Investment Banking Summer Analyst", "https://bankcampuscareers.tal.net/vx/lang-en-GB/mobile-0/brand-4/candidate/so/pm/1/pl/1/opp/15301-Global-Investment-Banking-Summer-Analyst-Program-2028/en-GB")
BOFAST = ("Bank of America 2028 Sales and Trading Summer Analyst", "https://bankcampuscareers.tal.net/vx/lang-en-GB/mobile-0/brand-4/candidate/so/pm/1/pl/1/opp/15367-Global-Markets-Sales-Trading-Rotational-Summer-Analyst-Program-2028/en-GB")
BOFAPB = ("Bank of America 2028 Private Bank Summer Analyst", "https://bankcampuscareers.tal.net/vx/lang-en-GB/mobile-0/brand-4/candidate/so/pm/1/pl/1/opp/15348-Wealth-Management-Summer-Analyst-Program-Private-Bank-2028/en-GB")
CIBCGM = ("CIBC 2028 Global Markets Summer Analyst, New York", "https://cibc.wd3.myworkdayjobs.com/en-US/campus/job/New-York-NY/XMLNAME-2028-Global-Markets-Summer-Analyst_2625302")
MUFG = ("MUFG 2028 Global Markets Summer Analyst, New York", "https://mufgub.wd3.myworkdayjobs.com/en-US/MUFG-EarlyCareers/job/XMLNAME-2028-Corporate--Investment-Banking-and-Markets--CIB-M--Summer-Analyst-Program---Global-Markets---New-York_10081029-WD")
BXPE = ("Blackstone 2028 Private Equity Summer Analyst", "https://blackstone.wd1.myworkdayjobs.com/en-US/Blackstone_Campus_Careers/job/New-York/XMLNAME-2028-Blackstone-Private-Equity--BCP---Summer-Analyst---New-York--San-Francisco_46931")
BXFI = ("Blackstone 2027 Future Innovators Program, Miami", "https://blackstone.wd1.myworkdayjobs.com/en-US/Blackstone_Campus_Careers/job/Miami/XMLNAME-2027-Blackstone-Future-Innovators-Program--Session-1--March-18-_47037")
BW = ("Bridgewater 2028 Investment Associate Intern", "https://job-boards.greenhouse.io/bridgewater89/jobs/8937917002")
BWM = ("Bridgewater 2028 Macro Research Immersion (visa terms)", "https://job-boards.greenhouse.io/bridgewatercampusrecruiting/jobs/8916612002")
BCAPC = ("Bain Capital 2028 Credit Summer Analyst", "https://baincapital.wd1.myworkdayjobs.com/en-US/External_Public/job/XMLNAME-2028-Credit-Summer-Analyst_REQ_108450")
P72A = ("Point72 Academy 2028 Summer Internship", "https://boards.greenhouse.io/point72/jobs/8876354002?gh_jid=8876354002")
GSROLE = ("Goldman Sachs 2028 Investment Banking Classic, New York", "https://higher.gs.com/roles/189903")

# closed, or closing by January 5, 2027: named in tables without a link
SHUT = {t[1] for t in (JPM28, JPM27, STIF, STIFNY, MIZ, SANT, HSBC, DBF, PIPER, HW, RBC, HL, MS27, MSWM, WB, BMO, CAP, PWP, MOE)}
# ads that were already down on January 2, 2027: kept in Sources because the facts came from them
GONE = {t[1] for t in (MIZ, SANT, HSBC, DBF, PIPER, HW, RBC, HL)}

GUIDES = []

# ================================================================ 1. international students
SITS = ("Study in the States (DHS), training opportunities for F-1 students", "https://studyinthestates.dhs.gov/students/training-opportunities-in-the-united-states")
ICE = ("ICE, SEVP practical training", "https://www.ice.gov/sevis/practical-training")
USCIS = ("USCIS, Optional Practical Training for F-1 students", "https://www.uscis.gov/working-in-the-united-states/students-and-exchange-visitors/optional-practical-training-opt-for-f-1-students")
STEMH = ("Study in the States, STEM OPT eligibility", "https://studyinthestates.dhs.gov/stem-opt-hub/for-students/students-determining-stem-opt-extension-eligibility")
NCPT = ("NAFSA, legal challenge to the CPT messages", "https://www.nafsa.org/legal-defense-CPT")
NDS = ("NAFSA, legal challenge to the duration of status rule", "https://www.nafsa.org/legal-defense-DS")
NFEE = ("NAFSA, proposed OPT fee rule", "https://www.nafsa.org/optional-practical-training-fees-rule-portal")
FEDFEE = ("Department of Homeland Security, proposed OPT fee rule", "https://public-inspection.federalregister.gov/2026-20660.pdf")
SHRM = ("SHRM, appeals court and the $100,000 H-1B fee", "https://www.shrm.org/topics-tools/news/appeals-court-blocks-100k-h1b-fee")

GUIDES.append(dict(
    slug="finance-internships-for-international-students", parent=PARENT,
    h1="Finance internships for international students: F-1 rules and who sponsors",
    title="Finance Internships for International Students | M&A Prep",
    desc="F-1 students can do paid finance internships. The CPT, OPT and STEM OPT rules, plus what 24 real finance postings say about visa sponsorship, firm by firm.",
    short="Yes, F-1 students can do paid finance internships, usually through CPT. After graduation you get up to 12 months of OPT, plus 24 more with a STEM degree. Sponsorship is the hard part: most summer 2028 bank postings we read say no. Bridgewater and JPMorgan leave a door open for STEM degrees.",
    lede=["Finance internships for international students come down to two separate questions. Does the government let you work? Usually yes, with the right paperwork. Will the firm hire someone who needs a visa later? At most banks, the posting says no. Read that line before you spend an evening on the application.",
          "This page is general information, not immigration advice. Your school's international office (the DSO) decides what you can do, and rules are moving this winter."],
    sections=[
        ("The three ways to work, in one table",
         tbl(["", "CPT", "OPT", "STEM OPT extension"], [
             ["What it is", "Work that is part of your course of study", "Work in your field, usually after graduation", "Extra time for STEM degrees"],
             ["How long", "Set by your school and program", "12 months at each education level", "24 more months"],
             ["When you can start", "After one full academic year", "Only after USCIS approves it", "After your first OPT"],
             ["Who approves", "Your DSO, who gives you a new I-20", "DSO recommends, USCIS approves", "DSO recommends, USCIS approves"],
             ["What the firm must do", "Sign an offer letter or agreement", "Give you work in your field", "Use E-Verify, sign Form I-983, at least 20 hours a week"],
             ["Trap", "One year or more of full-time CPT wipes out OPT after graduation", "Apply no later than 60 days after your degree ends", "Many firms do not take part"]])
         + p("A normal 10-week summer on full-time CPT is far below the one-year limit. Before graduation, OPT also exists, but it is capped at 20 hours a week during school and eats into your 12 months.")),
        ("What 2028 and 2027 postings say about sponsorship",
         p("We read the work authorization line in each posting. The words matter: \"no sponsorship to start\" is softer than \"now or in the future.\" A linked name was still up on January 2, 2027. No link means that posting has closed or closes by January 5, but next year's wording is usually close.")
         + tbl(["Firm and posting", "What the posting says, in short"], [
             ["<b>Door open, at least partly</b>", ""],
             [x(BWM, "Bridgewater") + ", 2028 investment associate intern", "H-1B sponsorship and OPT support, but only for STEM degrees"],
             [x(JPM, "JPMorgan") + ", 2028 investment banking", "Limited support for STEM degrees heavy in finance, and only for CPT or OPT. No other visa help"],
             [x(BOFA, "Bank of America") + ", 2028 investment banking", "Generally no, now or later. Exceptions are possible for some highly specialized roles"],
             [x(OPTQ, "Optiver") + ", QuantFocus 2027", "Supportive of US sponsorship for the role"],
             [x(IMC, "IMC") + ", Launchpad", "No visa rule for the 2-day program. Helps future hires who need sponsorship, case by case"],
             ["<b>STEM degree only</b>", ""],
             [x(BARC, "Barclays") + ", 2028 banking", "No sponsorship unless your degree qualifies for the 24-month STEM extension. Will not sign CPT or OPT papers beyond proof of employment"],
             [x(TD, "TD") + ", 2028 investment banking", "OPT holders need a STEM degree on the I-20. No employer sponsorship"],
             ["<b>Softer no</b>", ""],
             [x(SANT, "Santander") + ", 2028 San Francisco", "Must be able to start full time without sponsorship"],
             ["<b>No, now or later</b>", ""],
             [f"{x(WF, 'Wells Fargo')}, {x(STIF, 'Stifel and KBW')}, {x(WB, 'William Blair')}, {x(HSBC, 'HSBC')}, {x(DBF, 'Deutsche Bank')}, {x(BMO, 'BMO')}, {x(MUFG, 'MUFG')}, {x(CIBCGM, 'CIBC')}, {x(MSW28, 'Morgan Stanley')} (wealth management)", "No sponsorship for these 2028 roles, now or in the future. MUFG also will not hire on student visa status"],
             [f"{x(MIZ, 'Mizuho')}, {x(SCOT, 'Scotiabank')}, {x(HW, 'Harris Williams')}", "No sponsorship, and no help with OPT, CPT or STEM OPT paperwork (Harris Williams names STEM OPT)"],
             [f"{x(PIPER, 'Piper Sandler')}, {x(FTI, 'FTI Consulting')}", "Will not employ F-1 holders who need sponsorship later"],
             [x(SOL, "Solomon Partners") + ", 2028 New York", "US citizens and permanent residents only"]])
         + p(f"We found no sponsorship line for Goldman Sachs, so ask before you count on it. {x(P72, 'Point72')} asks about CPT and OPT on the form itself, so answer exactly.")),
        ("Your major decides more than your GPA here",
         p("Look at the table again. Almost every firm that leaves a door open points at the same thing: a degree that counts as STEM. That turns 12 months of work into 36, which gives a firm three years with you before a visa is needed.")
         + ul("Ask your registrar for the federal code (CIP code) of your major. Do not guess from the name.",
              "Ask if your business school has a STEM version of finance, such as quantitative finance or business analytics.",
              "If you can still switch, do it early. The degree on your I-20 is what TD looks at.",
              f"Trading and quant firms were the friendliest group we found. See {a('quant-internship', 'quant internships')} and {a('imc-internship', 'the IMC guide')}.")),
        ("What you can do by year, 21 down to 17",
         ul("<b>21, senior graduating May 2027.</b> USCIS takes post-graduation OPT requests from 90 days before your program ends to 60 days after, and within 30 days of your DSO's recommendation. For a May 15 finish, that is about February 14 to July 14, 2027. File early, because you cannot start work until it is approved. Search for firms that use E-Verify if you have a STEM degree.",
            "<b>20, junior.</b> CPT for summer 2027 needs a signed offer letter first, then your DSO. Book the DSO meeting the week you get the offer. Ask one question: which course or credit will this internship count toward?",
            "<b>19, sophomore.</b> You are picking summer 2028 firms right now. Sort your list by the sponsorship line before you sort by prestige. Ten applications to firms that say no is ten wasted evenings.",
            "<b>18, first year.</b> CPT needs one full academic year first, so a fall 2026 starter should ask the DSO about the exact date before saying yes to a summer 2027 job. Use this year to lock in a STEM-coded major.",
            f"<b>17, high school senior.</b> Nothing to apply for yet. When you compare colleges, ask each one: is your finance degree STEM-coded, does it give credit for internships (CPT needs that), and how many F-1 students got finance jobs last year? {a('high-school-finance-internships', 'High school options')} are here.")),
        ("How to answer the two questions on every form",
         p("Most applications ask two things. Answer both truthfully. A wrong answer can cost you the offer after a background check.")
         + tbl(["Question", "Common F-1 answer", "Why"], [
             ["Are you authorized to work in the US?", "Depends on your status on the start date. Ask your DSO how to answer with CPT or OPT", "Your permission is tied to dates and an employer"],
             ["Will you need sponsorship now or in the future?", "Usually yes, if you plan to stay after OPT ends", "H-1B is sponsorship, even if it is three years away"]])
         + mail("Work authorization question, 2028 summer analyst program",
                "Hi [Name],\nI am a sophomore at [School] studying [major], which is a STEM-coded degree. I am on an F-1 visa and would use CPT for a summer 2028 internship. After graduation in [month, year] I would have up to 36 months of work authorization through OPT and the STEM extension.\nDoes this role consider candidates in that position? If not, I would rather know now and save your team the time.\nThank you,\n[Name]")
         + p("If you are under 18, have a parent, teacher or counselor read any email to a stranger before you send it, and keep replies on email.")),
        ("What is changing right now (checked January 2, 2027)",
         tbl(["Topic", "Status"], [
             ["CPT limits announced in August 2026", "A court put them on hold nationwide on November 17, 2026. The government has 60 days to appeal, which runs to mid-January"],
             ["End of \"duration of status\"", "A court threw out the rule on November 16, 2026. The old system stays unless an appeal changes that"],
             ["OPT fee of $70,000, then $30,000 for later OPT", "Only proposed. The school would have to pay it. Comments closed November 9, 2026. Not in effect"],
             ["$100,000 H-1B payment", "Struck down June 8, 2026. An appeals court refused to pause that on July 24, 2026. The government's appeal is still open, so it could come back"]])
         + p("The newest reports we found run from July to early December 2026. Any of these can flip with one ruling. Ask your DSO for the current answer in the week you need it, not from a page like this one.")),
        ("Trading firms and programs to check first", op(cats=("Markets",), limit=8)),
        ("Sources", srcs(
            (*SITS, "CPT and OPT rules"), (*ICE, "employer letter, I-983, E-Verify"), (*USCIS, "OPT filing window"), (*STEMH, "STEM OPT terms"),
            (*NCPT, "status of CPT limits"), (*NDS, "status rule"), (*NFEE, "fee proposal status"), (*FEDFEE, "fee amounts"), (*SHRM, "H-1B payment"),
            BWM, JPM, BOFA, MUFG, CIBCGM, MSW28, OPTQ, IMC, BARC, TD, SANT, WF, STIF, WB, HSBC, DBF, BMO, MIZ, SCOT, HW, PIPER, FTI, SOL, P72,
            note="Checked January 2, 2027. Immigration rules and postings can change in a day. Confirm with your international student office and on the firm's own page.")),
    ],
    faqs=[
        ("Can F-1 students do investment banking internships?", "Yes. CPT allows full-time summer work once you finish one academic year and your school agrees the job fits your program. The limit is the firm. Most summer 2028 bank postings we read will not hire someone who needs sponsorship later."),
        ("Which banks sponsor international students for internships?", "Of the postings we read, Bridgewater offers H-1B sponsorship for STEM degrees. JPMorgan's 2028 investment banking postings support CPT or OPT for STEM degrees heavy in finance. Barclays will consider people whose degree qualifies for the STEM extension. Wells Fargo, Stifel, William Blair, HSBC, Deutsche Bank and Mizuho say no for their 2028 roles."),
        ("Does CPT use up my OPT?", "Only if you do a lot of it. One year or more of full-time CPT removes OPT at that education level. A single summer does not come close."),
        ("Is a finance degree STEM?", "Sometimes. It depends on the federal code your school gave the major, not the name. Ask the registrar for the CIP code and check the STEM list with your DSO."),
        ("Should I hide that I need sponsorship?", "No. The firm will find out when it checks your papers, and a false answer is a reason to pull an offer. Apply where the posting allows you instead."),
    ],
    related=["quant-internship", "imc-internship", "optiver-internship", "jpmorgan-internship", "barclays-internship", "gpa-for-investment-banking", "finance-internship-deadlines", "masters-in-finance-for-investment-banking"],
    cta=("Fewer firms can say yes, so each interview counts more. Practice the technical and behavioral questions free.", "Start training free", "#train"),
))

# ================================================================ 2. GPA
WINT = ("Wintrust 2027 Wealth Management internship", "https://wintrust.wd1.myworkdayjobs.com/en-US/Search/job/Wintrust-2027-Summer-Internship--Wealth-Management_261937")
SCULP = ("Sculptor real estate intern, Summer 2028", "https://sculptor.wd12.myworkdayjobs.com/Sculptor_External_Career_Site/job/New-York-NY/Real-Estate-Intern--Acquisitions--Summer-2028_JR1104")
DELCF = ("Deloitte Corporate Finance Investment Banking Summer Analyst", "https://apply.deloitte.com/en_US/careers/JobDetail/Consultative-Offerings-Investment-Banking-Summer-Analyst-Corporate-Finance/364072")
JEFF = ("Jefferies 2028 Investment Banking Summer Analyst, New York", "https://jefferies.tal.net/vx/mobile-0/appcentre-ext/brand-4/candidate/so/pm/1/pl/2/opp/2051-2028-Investment-Banking-Summer-Analyst-Program-New-York-Mergers-Acquisitions/en-GB")
RBCR = ("RBC US Group Risk Management Rotational Program 2027", "https://rbc.wd3.myworkdayjobs.com/RBCEARLYTALENT1/job/New-York-New-York-United-States-of-America/Analyst--US-Group-Risk-Management-Rotational-Program-2027_R-0000193148-1")

SHUT |= {WINT[1], JEFF[1], RBCR[1]}
GONE |= {WINT[1], JEFF[1], RBCR[1]}

GUIDES.append(dict(
    slug="gpa-for-investment-banking", parent=PARENT,
    h1="What GPA do you need for investment banking? The written rules, firm by firm",
    title="GPA for Investment Banking: Real Cutoffs by Firm | M&A Prep",
    desc="JPMorgan asks for 3.6, Morgan Stanley 3.4, UBS 3.2. The GPA rule in more than 25 real bank postings, and what to do if you are under 3.5.",
    short="A 3.5 GPA clears most written cutoffs for investment banking. In summer 2028 postings, FT Partners asks for 3.7, JPMorgan 3.6, Stifel and Mizuho 3.5, and Morgan Stanley 3.4. HSBC, UBS and Harris Williams accept 3.2. Bank of America and Citi prefer 3.5. Many banks, including Wells Fargo and Jefferies, print no number at all.",
    lede=["What GPA do you need for investment banking? People online say 3.5, or 3.7, or \"it depends.\" You do not have to guess. A lot of banks print the number. We opened the postings and copied down what each one says.",
          "The number is a gate, not a score. Above it, a 3.9 does not beat a 3.7 with a better story. Below it, a computer or a recruiter may stop reading."],
    sections=[
        ("GPA rules in real postings",
         p("A linked name was still up on January 2, 2027. No link means that posting has closed or closes by January 5. The rule rarely changes from one year to the next, so it still tells you where the line is.")
         + tbl(["Firm", "Posting", "Rule as written"], [
             ["<b>Hard minimum</b>", "", ""],
             [x(FTP, "FT Partners"), "2028 investment banking", "3.7 minimum. 1400 SAT or 30 ACT strongly preferred"],
             [x(JPM, "JPMorgan"), "2028 investment banking", "3.6 minimum"],
             [x(BCAPC, "Bain Capital"), "2028 credit and special situations", "3.6 or higher"],
             [f"{x(STIF, 'Stifel and KBW')}, {x(MIZ, 'Mizuho')}", "2028 investment banking", "3.5 minimum"],
             [x(DBF, "Deutsche Bank"), "2028 fixed income and currencies", "3.5 minimum"],
             [f"{x(SOL, 'Solomon Partners')}, {x(SANT, 'Santander')}", "2028 investment banking", "3.5 or higher"],
             [x(MSIB, "Morgan Stanley"), "2028 investment banking and capital markets", "3.4 minimum"],
             [x(MSFI, "Morgan Stanley"), "2028 fixed income and equity trading desks", "3.0 minimum"],
             [f"{x(HSBC, 'HSBC')}, {x(HW, 'Harris Williams')}", "2028 investment banking and M&A", "3.2 minimum"],
             [x(UBS, "UBS"), "All US and Canada summer internships", "3.2 or higher"],
             ["<b>Preferred, not required</b>", "", ""],
             [f"{x(BOFA, 'Bank of America')}, {x(CITI, 'Citi')}", "2028 investment banking", "3.5 preferred"],
             [x(MUFG, "MUFG"), "2028 global markets", "3.3 preferred"],
             [x(WB, "William Blair"), "2028 leveraged finance", "3.5 preferred, but says it is open to all applicants"],
             [x(BMO, "BMO"), "2028 middle market M&A", "3.4 preferred, plus two finance or accounting classes with a B or better"],
             [f"{x(BARC, 'Barclays')}, {x(TD, 'TD')}", "2028 investment banking", "3.2 \"ideally\" (Barclays), 3.2 preferred (TD)"],
             ["<b>No number printed</b>", "", ""],
             [f"{x(WF, 'Wells Fargo')}, {x(PWP, 'Perella Weinberg')}, {x(RBC, 'RBC')}, {x(HL, 'Houlihan Lokey')}, {x(GUGG, 'Guggenheim')}, {x(JEFF, 'Jefferies')}, {x(PIPER, 'Piper Sandler')}", "2028 investment banking", "General words only, such as strong academics"],
             [x(PJT, "PJT Partners"), "2028 private capital solutions", "No number, but your GPA must be on the resume"]])
         + p("We found no printed GPA rule in Goldman Sachs's 2028 investment banking posting. Rules can differ by office and group inside the same bank, so check your exact posting.")),
        ("What \"minimum,\" \"preferred\" and silence really mean",
         tbl(["Wording", "How to read it", "Should you apply below it?"], [
             ["Minimum 3.6", "The form asks your GPA and can filter on it", "Not with a 3.4. Use the time on another bank"],
             ["Preferred 3.5", "A person can still say yes", "Yes, from about 3.3 up, with someone inside who knows your name"],
             ["No number", "They still see it. Silence is not \"we do not care\"", "Yes, but expect to be asked about it"]])
         + p("The middle column is our reading, not a firm statement. No bank publishes how many people it takes below its own line.")),
        ("Can you still move your GPA? Do the math first",
         problem("The 3.3 sophomore",
                 "Example: you have a 3.3 after 60 credits. You will take 30 more credits before full-time recruiting. What do you need to average to reach 3.5?",
                 [("Points you have", "3.3 x 60", "198"), ("Points you need at 90 credits", "3.5 x 90", "315"),
                  ("Points to earn", "315 - 198", "117"), ("Average on the next 30 credits", "117 / 30", "3.9")],
                 "You need a 3.9 for a full year. Possible, but hard. With only 15 credits left the answer is 4.3, which most schools cannot give. That is when you stop chasing the number and start working around it.")),
        ("Under 3.5: a plan for each band",
         card("3.4 to 3.49", ["Morgan Stanley's line is 3.4, so 3.40 clears it. Bank of America and Citi only prefer 3.5. William Blair, BMO, Barclays, TD and UBS are in play too.", "Never round 3.47 up to 3.5. Write 3.47. Some forms ask for a transcript."], tag="Close")
         + card("3.2 to 3.39", ["UBS, HSBC and Harris Williams will read you. So will Morgan Stanley's trading desks, which ask for 3.0, and every bank with no printed number.", f"Aim at {a('corporate-banking-internship', 'corporate banking')} too. KeyBank's Denver credit internship for summer 2027 asks for 3.3.", "List your major GPA next to your overall GPA if it is higher. Label both."], tag="Work the middle")
         + card("3.0 to 3.19", [f"Look at Deloitte Corporate Finance, whose investment banking summer analyst role requires 3.0 (3.2 preferred), and Morgan Stanley's trading desks at 3.0. {a('wealth-management-internship', 'Wealth management')} is often easier to enter too: Wintrust asked for 3.0.", "Boutiques with a small team often care more about whether you can do the work. Email them directly."], tag="Go around")
         + card("Below 3.0", ["The big names are not realistic for this summer. A strong local job, a real project and two better semesters are.", "If there is a reason (illness, work hours, family), keep it to one sentence and show the trend since."], tag="Rebuild")),
        ("A script for \"walk me through your grades\"",
         script_block("Example answer, 30 seconds",
                      "\"My overall is a 3.3. I took 18 credits and worked 20 hours a week in my first year, and I did not handle it well. Since then I cut my hours and my last three semesters are a 3.7, including an A in intermediate accounting. If you look at anything on my transcript, I would look at that trend.\"")
         + p("It works because it owns the number, gives one cause, and ends on proof. Use your own facts. Interviewers can ask for the transcript, and HSBC's posting says your grade must match the official one.")),
        ("How much your GPA matters at each age",
         tbl(["Age and year", "What the number does for you now", "Best move"], [
             ["20, junior", "It is on every summer 2027 form still open, and it will be on your full-time forms in 2027", "Protect it this spring. An offer can be conditional on graduating in good standing"],
             ["21, senior", f"Mostly fixed. {x(FITCH, 'Fitch')} asks 3.3 for its July 2027 analyst class, and KeyBank prefers 3.3 for its rotational program", f"Pick {a('finance-rotational-programs', 'programs')} by their printed number"],
             ["19, sophomore", "The number after three semesters is the one summer 2028 banks see. Deadlines run from now to February", "Apply where you clear the line today"],
             ["18, first year", "You will apply next fall and winter with only two or three semesters of grades. One bad class weighs a lot", "Take the hard class with a lighter load"],
             ["17, high school senior", "Your high school GPA will not be on a bank form. Your first two college semesters will", "Do not overload your first fall. SAT or ACT can still matter: FT Partners prefers a 1400 or 30, and Sculptor asks for the score"]])),
        ("Banks taking applications now", op(cats=("IB",), limit=10)),
        ("Sources", srcs(FTP, JPM, BCAPC, STIF, MIZ, DBF, SOL, SANT, MSIB, MSFI, HSBC, GSROLE, BOFA, MUFG, HW, UBS, CITI, WB, BMO, BARC, TD, WF, PWP, RBC, HL, GUGG, JEFF, PIPER, PJT, KEYD, DELCF, WINT, FITCH, KEYR, SCULP,
                         note="Checked January 2, 2027. Several of these postings have closed; we use them only for the rule. Confirm the number on your own posting.")),
    ],
    faqs=[
        ("Is a 3.4 GPA too low for investment banking?", "No, but it cuts your list. JPMorgan, Stifel, Mizuho and FT Partners print minimums above it. Morgan Stanley's minimum is exactly 3.4. Bank of America, Citi, William Blair, TD, Barclays and UBS do not rule you out."),
        ("What GPA does Goldman Sachs require?", "We found no printed minimum in Goldman's 2028 investment banking posting, which opened January 1, 2027. That does not mean it is ignored. Treat 3.5 or higher as a safe target and do not read silence as a pass."),
        ("Do banks check your GPA?", "Some ask for proof. RBC's 2027 risk rotational program wants transcripts, and HSBC says the grade must be as shown on your official transcript. Assume it will be checked and write the exact number."),
        ("Does major matter if my GPA is high?", "Less than people think. William Blair says all majors are considered. BMO wants two finance or accounting classes with a B or better, so take those two wherever you are."),
        ("Should I leave my GPA off my resume?", "Only if the posting does not ask. PJT and Stifel require it. When a recruiter sees no GPA, they usually assume it is low, so a 3.3 with a good trend beats a blank."),
    ],
    related=["investment-banking-resume", "investment-banking-internship", "jpmorgan-internship", "finance-internship-resume", "corporate-banking-internship", "junior-year-finance-internships", "finance-internship-deadlines", "masters-in-finance-for-investment-banking"],
    cta=("GPA gets you read. The interview gets you hired. Practice the technicals free.", "Practice questions free", "#train"),
))

# ================================================================ 3. HireVue
BOFAV = ("Bank of America campus careers FAQ, video interview", "https://bankcampuscareers.tal.net/vx/lang-en-GB/mobile-0/brand-4/xf-855921536d6d/candidate/faq/topic/local/20")
WFFAQ = ("Wells Fargo careers FAQ, On-Demand Screen", "https://www.wellsfargojobs.com/en/frequently-asked-questions/")
BLK = ("BlackRock candidate FAQ, Americas", "https://careers.blackrock.com/candidate-faqs-americas")
JPMFAQ = ("JPMorgan, how we hire FAQ", "https://www.jpmorganchase.com/careers/how-we-hire/faqs")
JPMH = ("JPMorgan digital interview handbook", "https://www.jpmorganchase.com/content/dam/jpmorganchase/documents/careers/jpmc-digital-handbook.pdf")
RJP = ("Raymond James internship selection process", "https://www.raymondjames.com/careers/internships-and-student-programs/our-internship-selection-process")
KPMGC = ("KPMG early careers", "https://www.kpmguscareers.com/early-career/")
BXS = ("Blackstone students page", "https://www.blackstone.com/careers/students/")
UBST = ("UBS, 10 tips for video interviews", "https://www.ubs.com/global/en/careers/about-us/stories/2017/10-tips-for-video-interview-success.html")
HVG = ("HireVue, guide to video interviews", "https://www.hirevue.com/blog/hiring/video-interviewing-guide")
GSJ = ("Goldman Sachs Japan, local students", "https://www.goldmansachs.com/japan/careers/students/students-local")

GUIDES.append(dict(
    slug="hirevue-investment-banking", parent=PARENT,
    h1="HireVue investment banking questions: which banks use it and how to answer",
    title="HireVue Investment Banking Questions and Answers | M&A Prep",
    desc="Goldman, JPMorgan, Morgan Stanley and Stifel use HireVue. See how long you get at each, eight practice questions with sample answers, and a setup checklist.",
    short="Goldman Sachs, JPMorgan, Morgan Stanley and Stifel all name HireVue as an early interview step. You record answers alone, with no person on the call. JPMorgan's 2028 posting sends the link within 48 hours and gives you seven days. Expect motivation and teamwork questions first. Most banks do not publish the number of questions.",
    lede=["HireVue investment banking questions are mostly the ones you already expect: tell me about yourself, why this bank, a time your team had a problem. What trips people up is the format. You look at a dot, a clock runs, and nobody nods.",
          "UBS and Wells Fargo use recorded interviews too, but their public pages do not say which company runs them. The prep is the same."],
    sections=[
        ("Who uses recorded video, and how long you get",
         tbl(["Firm", "What its page or posting says", "Your clock"], [
             [x(GSP, "Goldman Sachs"), "Recorded HireVue interview if your resume is picked. Then a Superday. Engineers do a technical test first", "Not published for the US"],
             [x(JPM, "JPMorgan"), "HireVue required for the 2028 investment banking posting", "Link within 48 hours, then 7 days"],
             [x(MSFI, "Morgan Stanley"), "HireVue needed for a complete application (2028 fixed income, equity research, public finance)", "Instructions emailed after you apply. Applications close March 1"],
             [x(STIF, "Stifel and KBW"), "HireVue first round required. No review until you finish it. Then a Super Day", "Not published. Offers are rolling, so go fast"],
             [x(UBS, "UBS"), "Online tests first. If you pass, you may get a link to record an interview. People make the decisions, not software", "7 days for the tests, no retakes"],
             [x(WFFAQ, "Wells Fargo"), "Some jobs use an \"On-Demand Screen\": you record answers to set questions. A vendor emails you", "In the email. Results usually count for 6 months"],
             [x(BOFAV, "Bank of America"), "Recorded first round, with practice questions before the real ones", "Up to 15 minutes. Logs you out after 30 idle minutes"],
             [x(BLK, "BlackRock"), "Short recorded assessment, one sitting", "5 days. Up to 3 minutes a question, under 15 in total"],
             [x(KKR, "KKR"), "Recorded video, then live interviews", "Not published"],
             [x(SMBC, "SMBC"), "Video interview required for 2028. Not considered until it is in", "Not published. Applications close noon ET, January 19, 2027"],
             [x(RJP, "Raymond James"), "Recorded video, then the business group", "Typically 3 days"],
             [x(FTI, "FTI Consulting"), "Two questions, one minute each (IMPACT program)", "Link within 2 business days, live for 96 hours"]])
         + p(f"Not every video call is recorded. {x(KPMGC, 'KPMG')} runs two live video interviews, and {x(BXS, 'Blackstone')} puts a team member on the first call.")),
        ("How long should an answer be?",
         p("Three pages give real numbers. FTI gives one minute. BlackRock gives up to three. Goldman's page for students in Japan says two minutes a question and about 20 minutes in all, but that is Japan only. HireVue itself says firms often give around 30 seconds to read and prepare, and around three minutes to answer.",
           "So build every answer in two sizes: a 60-second version and a two-minute version. Stop when you are done. Filling the clock with a second ending makes a good answer worse.")),
        ("Eight practice questions with sample answers",
         p("These are practice questions we wrote from what the firms say they look for. They are not leaked questions, and the sample answers are made up. Use your own stories. Try each one out loud before you open it.")
         + qa([
             ("1. Tell me about yourself.", f"Example: \"I am a sophomore at a state school studying finance. I started by keeping the books for my uncle's shop, which is where I learned that profit and cash are not the same thing. That led me to our investment fund, where I cover two industrial companies. I want a summer where I do that work on live deals, which is why I applied here.\" Four sentences, one thread. More in {a('tell-me-about-yourself-finance', 'tell me about yourself')}."),
             ("2. Why investment banking?", f"Name the work, not the prestige. \"I like taking a messy company and explaining it in ten pages and one model. I want to do that for a real sale, with a deadline and a client.\" See {a('why-investment-banking-answer', 'why investment banking')}."),
             ("3. Why this bank?", "Use one person, one deal and one fact about the program. \"I spoke with an analyst in your healthcare group who told me [what you learned]. I read about [deal]. And your program puts interns on [detail from the posting].\" If you can swap in another bank's name and it still works, rewrite it."),
             ("4. Tell me about a team that was not working.", "Context, action, result. \"Two people on our case team stopped replying a week out. I called each one instead of texting the group. One had an exam, so we traded sections. We finished a day early and placed second.\" Say what you did, not what \"we\" did."),
             ("5. Tell me about a mistake you made.", "Pick a real one with a fix. \"I sent a sponsor letter with last year's date. The sponsor caught it. I apologized the same hour, resent it, and made a five-line check I still use before anything goes out.\""),
             ("6. Walk me through a deal you have followed.", f"Who bought whom, for how much, why, and what you think of the price. Finish with one risk. If you do not have a deal, pick one today. {a('what-is-mergers-and-acquisitions', 'M&A basics')} covers the reasons companies buy each other."),
             ("7. How do you handle two deadlines at once?", "\"I ask both people when they truly need it, tell them what I can do by when, and send the first piece early. Last spring I had a midterm and a pitch on the same day, so I moved my part of the pitch up two days.\""),
             ("8. Walk me through a DCF.", f"Some banks save technicals for later, but have the one-minute version ready: forecast free cash flow, discount it at the cost of capital, add a terminal value, subtract net debt to get to equity. Practice more in {a('dcf-interview-questions', 'DCF questions')}.")])),
        ("Setup checklist: do this before you click start",
         ul("Camera at eye level. A stack of books under the laptop works.",
            "Light in front of you, not behind.",
            "Look at the camera dot, not at your own face. UBS asks for good eye contact with the camera.",
            "Shirt and jacket. JPMorgan recommends professional business attire on camera.",
            "Plug in. Close every other tab. Phone in another room.",
            "One sticky note next to the lens with three words per story. No script. People can see your eyes read.",
            "Do the practice question the system offers. Bank of America's has one.",
            "Pick an hour when the house is quiet and you are not tired. You choose the time, so use that.",
            "After: spend 20 minutes writing down what went well and what did not. JPMorgan's own guide suggests it.")),
        ("Who gets this link, and when, by age",
         card("19, sophomore: this month", [f"Summer 2028 banking is where the links are going now. Goldman opened January 1. Morgan Stanley's fixed income desk closes March 1. Record your 60-second answers before you apply, because JPMorgan's link comes within 48 hours.", "JPMorgan's sophomore case competition in April also asks for a HireVue within 48 hours of applying."], tag="Busiest")
         + card("20, junior: fewer links, higher stakes", ["Summer 2027 roles still use it. T. Rowe Price's quant internship sends HireVue questions, some with a time limit or limited retakes. Raymond James gives you about three days.", f"When you apply full time next year, expect the same tool again. Save your best takes. {a('finance-internship-interview-questions', 'More interview questions')} are here."], tag="Still open")
         + card("21, senior: check old results", ["Wells Fargo says assessment outcomes usually count for six months. If you did not pass one in the fall, ask or wait before you reapply.", "For full-time jobs, swap class stories for internship stories."], tag="Full time")
         + card("18, first year: practice, not panic", [f"Most freshman programs ask for a short essay or resume. Bain's First Forward used HireVue prompts last fall, and it is closed. Look at {a('finance-insight-programs', 'insight programs')} for what is still open."], tag="Low pressure")
         + card("17, high school senior: nothing to record yet", ["We found no large bank that sends high school students a recorded interview. Film one 60-second \"about me\" on your phone, watch it once, delete it. Do not post it publicly or send videos of yourself to people you do not know."], tag="Skip")),
        ("Banks taking summer 2028 applications", op(cats=("IB",), text="2028", limit=8)),
        ("Sources", srcs(GSP, JPM, JPMFAQ, JPMH, MSFI, MSER, STIF, UBS, UBSFAQ, UBST, WFFAQ, BOFAV, BLK, KKR, SMBC, RJP, FTI, KPMGC, BXS, TROW, FIRSTF, JPMB, GSJ, HVG, GS28)),
    ],
    faqs=[
        ("How many questions are in the Goldman Sachs HireVue?", "Goldman does not publish the number for US roles. Its page only says selected applicants record a HireVue interview before the Superday. Numbers you see on forums are other students' memories."),
        ("Can you redo a HireVue answer?", "It depends on the firm. T. Rowe Price warns that some questions have limited retakes. UBS allows no retakes on its online tests. Assume you get one try and treat extra tries as luck."),
        ("Does AI score my HireVue?", "UBS says its own people make the decisions. Most other banks do not say on their public pages. Speak for a tired recruiter: clear first line, one story, short ending."),
        ("How soon should I do it after the invite?", "Within two or three days. Use one evening to practice and the next to record. Stifel makes offers on a rolling basis, so day one beats day seven."),
        ("Does everyone who applies get one?", "No. Goldman sends it only if your resume is picked. SMBC sends it after a first review. A link means someone, or some rule, already said yes once."),
    ],
    related=["finance-internship-interview-questions", "behavioral-interview-questions-finance", "goldman-sachs-internship", "jpmorgan-internship", "ubs-internship", "wells-fargo-internship", "superday-guide", "why-investment-banking-answer"],
    cta=("Practice out loud with a mock interview that asks follow-ups. Free to start.", "Start a mock interview", "#interview"),
))

# ================================================================ 4. certificates
SIE = ("FINRA, Securities Industry Essentials exam", "https://www.finra.org/registration-exams-ce/qualification-exams/securities-industry-essentials-exam")
CFAS = ("CFA Institute, CFA Program for students", "https://www.cfainstitute.org/programs/cfa-program/students")
CFAE = ("CFA Institute, exam format and pass rates", "https://www.cfainstitute.org/programs/cfa-program/exam")
CFAD = ("CFA Institute, dates and fees", "https://www.cfainstitute.org/programs/cfa-program/dates-fees")
CFAW = ("Analyst.guide, 2027 Level I windows (third-party copy)", "https://analyst.guide/guides/cfa-level-1-exam-dates")
BMCB = ("Bloomberg, certificate courses", "https://professional.bloomberg.com/products/bloomberg-terminal/education/certificate-courses/")
BMCBAB = ("Babson College library, Bloomberg Market Concepts", "https://libguides.babson.edu/c.php?g=26345&p=7588385")
BMCBEN = ("Bentley University, Bloomberg certification", "https://www.bentley.edu/centers/trading-room/certification-programs/bloomberg-certification")
BMCUCI = ("UC Irvine Merage, Bloomberg Market Concepts", "https://merage.uci.edu/ciwm-events/bloomberg.html")
MOS = ("Certiport, Microsoft Office Specialist bundle", "https://store.certiport.com/mos-bundle-courseware-practice-test-voucher/p/12005555")

GUIDES.append(dict(
    slug="finance-certifications-for-college-students", parent=PARENT,
    h1="Finance certifications for college students: cost, age rules and which ones count",
    title="Finance Certifications for College Students | M&A Prep",
    desc="The SIE costs $100 and you must be 18. CFA Level I opens 23 months before graduation. Costs, age rules, hours and which finance certificates recruiters notice.",
    short="Start with the SIE exam: $100, 75 scored questions, open to anyone 18 or older with no employer. Bloomberg Market Concepts is often free with a school email and takes 8 to 12 hours. CFA Level I costs $1,140 to $1,490 and opens 23 months before you graduate. None of them replaces an internship.",
    lede=["Finance certifications for college students are sold hard and asked for rarely. We searched the text of summer 2028 postings from 23 investment banks for \"SIE\" and \"CFA.\" None required either one. One bank, Capstone Partners, called the SIE a plus.",
          "That does not make them useless. A certificate can prove interest when you have little else on the page. It just should not come before grades, a job, or interview practice."],
    sections=[
        ("The certificates, side by side",
         tbl(["Certificate", "Cost", "Who can take it", "Time", "What it is good for"], [
             [x(SIE, "SIE"), "$100", "Age 18 or older. No firm needed", "1 hour 45 minutes. Study time is up to you", "Wealth management, brokerage, sales and trading, operations"],
             [x(BMCB, "Bloomberg Market Concepts (BMC)"), "Free with a school email at many colleges. $249 on your own", "Anyone with access", "8 hours at Bentley and UC Irvine, about 12 at Babson", "First-years with an empty resume. Basic market words"],
             [x(CFAS, "CFA Level I"), "$1,140 early, $1,490 standard", "Exam no more than 23 months before your graduation month", "300+ hours of study on average", "Equity research, asset management"],
             [x(MOS, "Microsoft Excel (MOS)"), "$297 for the US bundle with course, practice test and voucher", "Anyone", "Self-paced", "Office jobs. Banks care if you are fast, not if you are certified"]])
         + p("Prices were checked in late December 2026. A valid passport is required for the CFA exam, so check yours before you pay.")),
        ("An honest ranking for recruiters",
         ol("<b>No certificate, but a real internship, club role or job.</b> Still first. Every time.",
            "<b>SIE.</b> Cheap, official and useful on day one at a firm that needs you licensed. Passing it does not make you licensed. For that you need a sponsoring firm and another exam, such as the Series 7. Your pass is good for four years.",
            "<b>CFA Level I.</b> Respected in research and asset management because it is hard. Over ten years, about 41% passed. In investment banking it is a nice line, not a key.",
            "<b>BMC.</b> Fine for a first-year. By junior year it looks thin.",
            "<b>Paid \"investment banking certificates\" from course sellers.</b> None of the 23 banks we searched asked for one. If you learn better from a course, buy it for the skill, not the badge.")
         + p(f"For most people the best 40 hours go into {a('accounting-interview-questions', 'accounting questions')} and {a('dcf-interview-questions', 'DCF questions')}. Interviewers test those out loud.")),
        ("CFA Level I: when each class can sit",
         p("The rule is counted in months. Your exam window can be no more than 23 months before the month you expect your degree.")
         + tbl(["You graduate", "Earliest window", "Next one you can use"], [
             ["May 2027", "Already open", "May 11 to 17, 2027. Standard deadline February 10"],
             ["May 2028", "August 2026", "May 11 to 17, 2027"],
             ["December 2028", "January 2027 by the rule", "May 11 to 17, 2027. February registration is closed"],
             ["May 2029", "June 2027 by the rule", "August 15 to 22, 2027. Early price ends January 20, standard April 29"],
             ["May 2030", "June 2028 by the rule", "August 2028, if CFA Institute keeps the same four windows"],
             ["May 2031", "June 2029 by the rule", "August 2029, same condition"]])
         + p(f"The 2027 dates come from a third-party page, because CFA Institute shows them inside an interactive tool. Confirm on its {x(CFAD, 'dates and fees page')} before you pay. Exams run in February, May, August and November.")),
        ("Can you fit 300 hours in? Work it out",
         problem("The August trap",
                 "Example: a junior has a banking internship that starts June 7, 2027. She wants the August 15 exam and can start studying February 1. How many hours a week does she need if she wants to finish before the job starts?",
                 [("Weeks, February 1 to June 7", "126 days / 7", "18"), ("Hours a week", "300 / 18", "16.7"),
                  ("If she studied right up to August 15", "195 days / 7 = 27.9 weeks", "10.8 hours a week")],
                 "16.7 hours a week on top of classes is a part-time job. The 10.8 version only works if she studies through a banking summer, which will not happen. August suits people with a normal 40-hour summer. Everyone else should look at May or November.")),
        ("What to do at your age",
         tbl(["Age", "Do this", "Skip this"], [
             ["17", "You cannot sit the SIE until you turn 18. Learn from free videos and a paper stock portfolio. BMC is easier once a college gives you an email", "Paying for any certificate"],
             ["18, first year", "BMC in January if your school pays. Sit the SIE this summer if you have no internship", "CFA. You are not allowed yet"],
             ["19, sophomore", "SIE if you want wealth management, brokerage or trading. Otherwise spend the time on summer 2028 applications, which are open now", "MOS, unless your school gives it free"],
             ["20, junior", "Your interviews test accounting and valuation, so do those first. CFA in May 2027 only if you want research or asset management and can find the hours", "A third beginner certificate"],
             ["21, senior", "SIE now if you are applying to brokers, banks or wealth firms. It shows you can start faster. Level I if research is the goal", f"Waiting for a certificate to start applying. See {a('finance-jobs-without-internship', 'finance jobs without an internship')}"]])),
        ("What is on the SIE, and how to write it on a resume",
         tbl(["SIE section", "Share", "Questions"], [
             ["Capital markets", "16%", "12"], ["Products and their risks", "44%", "33"], ["Trading, accounts and banned activities", "31%", "23"], ["Rules and regulators", "9%", "7"]])
         + p("There are also five extra questions that do not count, and you will not know which. The pass mark is 70. If you fail, the wait to retry drops on January 19, 2027 to 15 days after the first and second tries (it was 30), and 60 days after the third (it was 180).")
         + script_block("Resume lines (examples)", "Securities Industry Essentials (SIE) exam, passed March 2027<br>CFA Level I exam, passed August 2027<br>Bloomberg Market Concepts, completed January 2027")
         + p("Write what you passed and when. Do not write \"licensed\" for the SIE, and do not list an exam you only plan to take unless you are registered with a date.")),
        ("Sources", srcs(SIE, CFAS, CFAE, CFAD, CFAW, BMCB, BMCBAB, BMCBEN, BMCUCI, MOS, CAP, BARC, BMO, BOFA, MSIB, CITI, GUGG, HW, HL, HSBC, JEFF, JPM, MIZ, PWP, PIPER, PJT, RBC, SANT, SCOT, SMBC, TD, WF,
                         ("Evercore 2028 Capital Markets Advisory Summer Analyst (closed)", "https://evercore.tal.net/vx/mobile-0/appcentre-ext/brand-4/candidate/so/pm/1/pl/2/opp/3257-2028-Capital-Markets-Advisory-Equity-Capital-Markets-Summer-Analyst-Program-New-York/en-GB"),
                         note="Checked in December 2026. The bank postings are the 23 we searched for certificate rules. Fees change, so confirm before you pay.")),
    ],
    faqs=[
        ("Can I take the SIE without a job?", "Yes. FINRA lets anyone 18 or older sit it, and you do not need a firm. The Series 7 is different: a member firm has to sponsor you for that."),
        ("Can a sophomore take CFA Level I?", "Most cannot yet. If you graduate in May 2029, the 23-month rule makes August 2027 your first window. December 2028 graduates can sit in May 2027."),
        ("Is Bloomberg Market Concepts worth it?", "If your school pays, yes, once, early. It takes about a day or two of real work and teaches the basic words. At $249 of your own money, no."),
        ("Do certifications help you get into investment banking?", "Barely. None of the 23 summer 2028 bank postings we searched required one. GPA, experience, networking and technical answers decide it."),
        ("Should I put a free online course on my resume?", "One is fine if it is relevant and you can answer questions on it. Four in a row tells the reader you had time and used it on badges."),
    ],
    related=["finance-internship-resume", "gpa-for-investment-banking", "equity-research-internship", "wealth-management-internship", "asset-management-internship", "accounting-interview-questions", "finance-jobs-without-internship", "student-investment-fund"],
    cta=("Interviewers test skills, not badges. Practice accounting and valuation in 5-minute drills, free.", "Start training free", "#train"),
))

# ================================================================ 5. master's in finance
VT = ("Vanderbilt MS Finance, tuition", "https://business.vanderbilt.edu/masters-in-finance/admissions/tuition-financial-aid/")
VO = ("Vanderbilt MS Finance, outcomes", "https://business.vanderbilt.edu/masters-in-finance/outcomes/")
VA = ("Vanderbilt MS Finance, admissions", "https://business.vanderbilt.edu/masters-in-finance/admissions/")
MT = ("MIT Sloan MFin, tuition", "https://mitsloan.mit.edu/mfin/admissions/tuition-and-financial-aid")
MO = ("MIT Sloan MFin, 2025 employment report", "https://cdn.cdo.mit.edu/wp-content/uploads/sites/67/2026/02/2025-MFin-Employment-Report.pdf")
MA_ = ("MIT Sloan MFin, how to apply", "https://mitsloan.mit.edu/mfin/admissions/how-to-apply")
UT = ("UT Austin MS Finance, tuition", "https://www.mccombs.utexas.edu/graduate/specialized-masters/ms-finance/admissions/tuition-financial-aid/")
UO = ("UT Austin MS Finance, 2025 employment report", "https://www.mccombs.utexas.edu/wp-content/uploads/2026/03/25-MSF-Employment-Report.pdf")
UA = ("UT Austin MS Finance, application process", "https://www.mccombs.utexas.edu/graduate/specialized-masters/ms-finance/admissions/application-process/")
ND = ("Notre Dame MS in Finance", "https://mendoza.nd.edu/graduate/finance-msf")
VILL = ("Villanova MS in Finance, admissions", "https://www.villanova.edu/university/business/academics/graduate-programs/msf/admissions.html")
PRI = ("Princeton Master in Finance, placement", "https://bcf.princeton.edu/academic-programs/master-in-finance/recruiting-career-development-and-job-placements/")

GUIDES.append(dict(
    slug="masters-in-finance-for-investment-banking", parent=PARENT,
    h1="Masters in finance for investment banking: cost, placement and when it is worth it",
    title="Masters in Finance for Investment Banking | M&A Prep",
    desc="Tuition runs $55,600 to $96,884 for a one-year program. At Vanderbilt 46% went to investment banking, at UT Austin 11%. Real placement data and 2027 deadlines.",
    short="A master's in finance gives seniors a second shot at investment banking, but it is no sure thing. In official Class of 2025 reports, 46% of Vanderbilt's working graduates went into investment banking, about 20% at MIT and 11% at UT Austin. Tuition for a one-year program runs from $55,600 to $96,884.",
    lede=["A masters in finance for investment banking is the most common plan B for seniors who missed out. It resets your class year and puts you back in front of campus recruiters. It also costs about as much as a new car, or two.",
          "Below are the numbers schools publish themselves. Where a school does not split out investment banking, we say so."],
    sections=[
        ("What it costs and where graduates land",
         tbl(["Program", "Length", "Tuition", "Went to investment banking", "Average base pay"], [
             [x(VO, "Vanderbilt"), "9 months", x(VT, "$76,700"), "46%", "$94,144, plus $9,250 average signing bonus"],
             [x(MO, "MIT Sloan"), "12 or 18 months", x(MT, "$96,884 or $133,007"), "19.6% (includes transaction advisory)", "$122,858"],
             [x(UO, "UT Austin"), "10 months", x(UT, "$55,600 Texas residents, $59,700 others"), "11%, or 7 people (includes sales and trading)", "$82,968 overall, $105,000 for that group"],
             [x(ND, "Notre Dame"), "11 months", "$74,618", "Not split out on its page", "About $89,000"],
             [x(VILL, "Villanova"), "11 months", "$57,000", "Not split out on its page", "Not listed there"]])
         + p("Tuition is for 2026 to 2027 or the newest figure on the page. Living costs, fees and lost pay are extra. Outcomes are the Class of 2025. Schools count in different ways, so compare the direction, not the decimals.")),
        ("Read an employment report like a skeptic",
         tbl(["Look for", "Why", "Example"], [
             ["How many people were looking", "A big percent of a small group is still few people", "Vanderbilt: 84 students, 70 job hunting, 94% accepted within six months"],
             ["Offers at graduation, not only at six months", "It tells you how recruiting really went", "UT Austin: 59.4% had an offer by graduation, 94.2% six months later"],
             ["What \"investment banking\" includes", "Advisory at an accounting firm is not a bank analyst seat", "MIT groups banking with transaction advisory"],
             ["Who the class is", "A class full of people with work experience is not your comparison", "MIT: 89% international, median GPA 3.85"],
             ["What the program is for", "Some are built for quants", "Princeton takes about 40 people from about 1,000 applicants, mostly for quant roles"]])),
        ("The payback math nobody shows you",
         problem("Take the job or do the degree?",
                 "Example: you have a $70,000 corporate finance offer. Or you pay Vanderbilt's $76,700 tuition, skip nine months of pay, and land its average package. How long until the degree pays for itself?",
                 [("Pay you give up", "$70,000 x 9 / 12", "$52,500"), ("Tuition plus lost pay", "$76,700 + $52,500", "$129,200"),
                  ("Less the signing bonus", "$129,200 - $9,250", "$119,950"), ("Extra base pay a year", "$94,144 - $70,000", "$24,144"),
                  ("Years to break even", "$119,950 / $24,144", "About 5.0")],
                 "About five years, before taxes, rent, loan interest and raises. Bank analyst bonuses would shorten it. If you end up in the same kind of job you could have had anyway, it never pays back.")),
        ("When it is worth it, and when it is not",
         card("Do it if", ["You have a 3.6 or better and a story, but started too late or your school has no bank recruiting.", "You need a STEM-coded degree for work authorization. Check the code first.", "The school's own report shows the exact job you want, with a number you can live with.", "You can start networking in the spring, months before class."], tag="Yes")
         + card("Do not do it if", ["Your GPA is under 3.3 and that is why you missed. Banks still see the undergraduate number.", "You did not get interviews because you did not apply widely. That is free to fix.", f"You have a decent full-time offer now. Work a year and move. {a('off-cycle-finance-internships', 'Off-cycle roles')} and small banks hire all year.", "You would borrow all of it for a school that will not show you a placement number."], tag="No")
         + p("One trap with short programs: a 9 or 10-month program has no summer in the middle, so there is no internship to turn into an offer. You apply for full-time jobs in your first weeks. An 18-month version can leave room for a summer. Ask before you pay for either.")),
        ("Dates for the fall 2027 class",
         tbl(["Deadline", "Program"], [
             ["January 5, 2027, 3pm ET", x(MA_, "MIT Sloan MFin") + ". Decisions March 10. $150 fee"],
             ["January 12, March 30, May 4, 2027", x(UA, "UT Austin") + ", step one of each round"],
             ["January 13, February 24, April 28, 2027", x(VA, "Vanderbilt") + ", rounds 3 to 5. Final date for international applicants April 5"],
             ["January 15, March 15, June 1, 2027", x(VILL, "Villanova") + ". Another part of its site says June 15 for the last one"]])
         + p("Banks do hire master's students into the usual programs. JPMorgan's investment banking posting takes people who finish a master's within two years of their bachelor's. Deutsche Bank takes first-year master's students, and Guggenheim and Houlihan Lokey postings for 2028 accept master's degrees.")),
        ("Ask this before you apply",
         mail("Question about investment banking placement, MS Finance",
              "Hi [Name],\nI am a senior at [School] applying for fall 2027. Before I do, could you share three numbers for the last class?\n1. How many people were looking for investment banking analyst jobs?\n2. How many got one, and at which banks?\n3. How many of those had a banking internship before they started?\nI would also like to speak with one graduate who switched into banking through the program.\nThank you,\n[Name]")
         + p("If the answer is a list of logos and no numbers, that is an answer.")),
        ("Where you stand, by year",
         ol("<b>Senior, 21.</b> Run both tracks until March. Apply to one or two programs in January while you keep applying to full-time jobs. "
            f"Start with {a('full-time-investment-banking-recruiting', 'full-time recruiting')} and {a('no-return-offer-finance', 'no return offer')}. Put down a deposit only when you have compared it with a real job.",
            f"<b>Junior, 20.</b> Too early to plan on it. Get any finance work this summer, because programs and banks both ask for it. {a('no-internship-junior-year-finance', 'No internship yet?')} Fix that first. Keep your GPA at 3.6 or up so the door stays open.",
            "<b>Sophomore, 19.</b> You do not need this. Summer 2028 applications are open right now, and they are free.",
            "<b>First year, 18.</b> Take calculus, statistics and accounting early. Those are the classes that make you a fit for any program later.",
            "<b>High school senior, 17.</b> Some colleges let you add a master's in a fifth year. Ask about it on tours, but choose the school for its undergraduate placement.")),
        ("Sources", srcs(VO, VT, VA, MO, MT, MA_, UO, UT, UA, ND, VILL, PRI, JPM28, DBAPP, GUGG, HL)),
    ],
    faqs=[
        ("Is a master's in finance worth it for investment banking?", "Sometimes. It helps most if your grades are strong and your school had no bank recruiting. At Vanderbilt, 46% of the Class of 2025 went to investment banking. At UT Austin it was 11%. Always check the school's own report."),
        ("Is an MSF or an MBA better for a senior?", "An MSF. It is built for people with little or no work experience and feeds analyst jobs. MBAs feed associate jobs and usually want several years of work first."),
        ("Do banks recruit MSF students?", "Yes. JPMorgan, Deutsche Bank, Guggenheim and Houlihan Lokey all have programs that accept master's students. Recruiting starts early, so for a fall 2027 start you should be emailing bankers by spring."),
        ("What GPA do I need for a top MSF?", "MIT's class had a median of 3.85, Vanderbilt's average was 3.8 and Notre Dame's was 3.6. Those are class figures, not cutoffs."),
        ("Can I apply after the January deadline?", "Yes, at several schools. Vanderbilt runs rounds to April 28, UT Austin to May 4 and Villanova to June, 2027. Later rounds usually have less scholarship money."),
    ],
    related=["full-time-investment-banking-recruiting", "no-return-offer-finance", "finance-jobs-without-internship", "off-cycle-finance-internships", "finance-rotational-programs", "gpa-for-investment-banking", "finance-internships-for-international-students", "finance-internship-after-graduation"],
    cta=("Before you spend $76,700, spend a week on interview practice. It is free.", "Start training free", "#train"),
))

# ================================================================ 6. insight programs
HRTX = ("Hudson River Trading, Explore HRT", "https://www.hudsonrivertrading.com/careers/job/?gh_jid=8447676")
GSELS = ("Goldman Sachs Emerging Leaders Series", "https://www.goldmansachs.com/careers/students/programs-and-internships/americas/emerging-leaders-series")
GSPOS = ("Goldman Sachs Possibilities Series", "https://www.goldmansachs.com/careers/students/programs-and-internships/americas/possibilities-series")
EDYOU = ("JPMorgan Career.edYOU Academy", "https://www.jpmorganchase.com/careers/explore-opportunities/programs/career-edyou")
MSEI = ("Morgan Stanley 2026 Early Insights Program", "https://morganstanley.tal.net/vx/mobile-0/brand-2/candidate/so/pm/1/pl/2/opp/22166-Morgan-Stanley-2026-Early-Insights-Program/en-GB")
BXFL = ("Blackstone US Future Leaders Program 2026 (University of North Carolina event page)", "https://careerhub.unc.edu/event/2026-blackstone-us-future-leaders-program/")
BCGL = ("BCG Launch", "https://careers.bcg.com/global/en/on-campus/programs/bcg-launch")
SEO = ("SEO Career, who can apply", "https://career.seo-usa.org/apply-faq/")
WHAR = ("Wharton Global Youth, Essentials of Finance", "https://globalyouth.wharton.upenn.edu/programs-courses/essentials-of-finance/")
AMP = ("Jane Street AMP", "https://www.janestreet.com/join-jane-street/programs-and-events/amp/")

GUIDES.append(dict(
    slug="finance-insight-programs", parent=PARENT,
    h1="Finance insight programs: freshman and sophomore programs open for 2027",
    title="Finance Insight Programs 2027 for Underclassmen | M&A Prep",
    desc="Which freshman and sophomore finance programs are open now, who can apply and when they close. SMBC, FTI, Jane Street, Citadel, DRW, Blackstone and more.",
    short="Finance insight programs are short, free events, usually one to five days, where banks and trading firms meet students before internship season. At least a dozen US ones are taking applications in January 2027. The next deadlines are January 22 for SMBC Launch and DRW, and January 27 for FTI Consulting.",
    lede=["Finance insight programs are the earliest way in. No model, no long interview, often a paid trip. Some lead straight to an interview for the real internship, which is the part that matters.",
          "Most are for people who graduate between December 2028 and June 2029, so today's sophomores. A few take freshmen. We checked each one on January 2, 2027."],
    sections=[
        ("Open now, by deadline",
         tbl(["Apply by", "Program", "Who", "What you get"], [
             ["January 15 (next to last), February 15 (final)", x(MLT, "MLT Career Prep 2029"), "Class of 2029", "Long-term coaching for internship recruiting"],
             ["January 22", x(LAUNCH, "SMBC Launch"), "Sophomores graduating December 2028 to May 2029. No sponsorship", "One virtual day, January 29. You hear back by January 26"],
             ["January 22", x(DRW, "Discover DRW: Trading"), "STEM majors graduating December 2028 to June 2029", "Three days in Chicago in March or April. Travel paid. Fast track for 2028"],
             ["January 27, 11:59pm ET", x(FTI, "FTI Consulting IMPACT"), "Graduating December 2028 to August 2029, 3.0 GPA", "Two virtual days in March. Priority look for summer 2028. Answer by February 19"],
             ["January 31, 11:59pm ET", x(FTTP, "Jane Street FTTP"), "First-year students, STEM leaning", "March 21 to 25 in New York. Travel, meals and housing paid"],
             ["February 9", x(SPARK, "Citadel Securities Spark"), "Quant majors graduating winter 2028 or spring 2029", "Three days in March. Direct path to the 2028 trading internship"],
             ["February 12", x(BXFI, "Blackstone Future Innovators"), "Sophomores graduating fall 2028 to spring 2029", "One day in Miami, March 18. Technology side, not investing"],
             ["March 5", x(DISC, "Discover Citadel"), "First and second years graduating December 2028 to June 2030", "Two days in New York, early April"],
             ["March 29", x(BCGL, "BCG Launch"), "Any undergraduate in the US or Canada", "Online sessions on consulting and cases. Live events end February 17"],
             ["Rolling, apply early", x(IMC, "IMC Launchpad"), "Graduating September 2028 to July 2029", "Two days in Chicago, March 18 or March 31. Travel paid. Fast track"],
             ["Rolling", x(HRTX, "Explore HRT"), "First or second years who code well in C++ or Python", "April 12 to 14 in New York. Travel paid"],
             ["Rolling", x(OPTF, "Optiver FutureFocus"), "First and second years in STEM", "Five days. The Chicago tech track runs in March or April, travel paid"],
             ["Rolling", x(JSP, "Jane Street Bridge"), "First and second years", "One day on strategy and product, or sales and trading"]])
         + p("Five Rings QT Connect closes January 4, so it is gone by the time most people read this. Look for it again next winter.")),
        ("Opening next",
         tbl(["When", "Program", "Who"], [
             ["February", x(CITIP, "Citi Early ID"), "Sophomores. Virtual, three weeks from March, two to three hours a day"],
             ["March to April", x(CITIP, "Citi D1 Athlete program"), "First and second-year Division I athletes. Virtual, June to August"],
             ["Late March to early April", x(CITIP, "Citi Freshman Discovery"), "All first-years, any major. Three virtual days in May"],
             ["Any time", x(SEO, "SEO Career"), "First-years to juniors. 3.2 GPA, and 3.0 is considered"]])),
        ("Closed, so put them on next fall's calendar",
         p("These are the famous ones. All of them closed before January. If you are a freshman, this table is your September to-do list.")
         + tbl(["Program", "Last timing we could confirm"], [
             [x(GSELS, "Goldman Sachs Emerging Leaders Series"), "Page says applications are closed"],
             [x(GSPOS, "Goldman Sachs Possibilities Series"), "Page says applications are closed (first-years). Last dates shown are spring 2026"],
             [x(MSEI, "Morgan Stanley Early Insights"), "Ran November 2 and 5, 2026, online"],
             [x(BXFL, "Blackstone Future Leaders"), "Ran December 1 to 3, 2026 in New York. Needed online games and a recorded interview"],
             [x(FIRSTF, "Bain First Forward"), "Closed November 30, 2026"],
             [x(EDYOU, "JPMorgan Career.edYOU Academy"), "Registration closed (sophomores, virtual)"]])
         + p(f"Programs aimed at women have their own page, with each one's current rule: {a('finance-programs-for-women', 'finance programs for women')}.")),
        ("Which ones are worth your time",
         p("Time is the real cost. Rank programs by what happens after them.")
         + card("Tier 1: leads to an interview or offer", ["Spark, DRW, IMC, Optiver, FTI. Their pages use words like direct path, fast track or priority. Apply even if it costs you a weekend."])
         + card("Tier 2: you meet the people who hire", ["SMBC Launch, Discover Citadel, Jane Street. Get two names and write to them the next day."])
         + card("Tier 3: you learn the business", ["BCG Launch, Citi Freshman Discovery. Good for a first resume line and for finding out you hate something."])
         + p("Online job simulations, like the ones on Forage, are not insight programs. Nobody at the firm meets you.")),
        ("The short answer most of them ask for",
         p("Applications are usually a resume, and sometimes one question such as \"Why this program?\" Write it once, then change two lines for each firm.")
         + script_block("Example answer (made up), about 120 words",
                        "\"I run the cash register and the weekly order sheet at my family's restaurant. Last winter our biggest supplier raised prices 8%, and I built a small spreadsheet to see which dishes still made money. We cut three. That was the first time I saw a loan officer look at our numbers and ask better questions than I had. I want to understand that side of the table. I am a sophomore studying finance, I have taken accounting, and I have never been inside a bank's corporate team. One day of hearing how your bankers decide who gets a loan would tell me if this is the work I should chase for summer 2028.\"")
         + p("Real detail, one reason, one honest gap. Do not copy it. Yours has to be true.")),
        ("Find your row: who can apply at each age",
         tbl(["You are", "What is open to you"], [
             ["<b>20, junior (class of 2028)</b>", f"Almost none of these. Insight programs feed the summer after next, and that is not you, unless you graduate in December 2028. Your move is a summer 2027 job: {a('junior-year-finance-internships', 'what is open for juniors')}"],
             ["<b>21, senior</b>", f"None. Use the time on {a('finance-rotational-programs', 'rotational programs')} and {a('finance-internship-after-graduation', 'internships after graduation')}"],
             ["<b>19, sophomore (class of 2029)</b>", f"Nearly the whole first table. Pick four. At the same time, apply for summer 2028 itself, because banks do not wait for these programs. Plan: {a('sophomore-finance-internships', 'sophomore internships')}"],
             ["<b>18, freshman (class of 2030)</b>", f"Jane Street FTTP, Discover Citadel, Explore HRT, FutureFocus and BCG Launch now. Citi Freshman Discovery in March. Then the September list. JPMorgan also has a real 2028 job for your class, if you speak Spanish or Portuguese and have a 3.6: the {x(JPM, 'sophomore analyst program')} on its Latin America team, open until January 15"],
             ["<b>17, high school senior</b>", f"No bank program. {x(AMP, 'Jane Street AMP')} is free, for 2027 graduates who faced barriers to advanced STEM classes, and closes March 11. {x(WHAR, 'Wharton Essentials of Finance')} takes grades 9 to 11 only, and you pay for it, so it is for your younger friends. More: {a('high-school-finance-internships', 'high school options')}"]])
         + p("If you are under 18, check with a parent before you travel to or share personal details with any program, and only use the firm's own website.")),
        ("Early programs on our tracker", op(text=r"freshman|sophomore|first-year|discover|FTTP|FutureFocus|Launchpad|Explore|Innovators|Spark", limit=14)),
        ("Sources", srcs(MLT, LAUNCH, DRW, FTI, FTTP, SPARK, BXFI, DISC, BCGL, IMC, HRTX, OPTF, OPTFT, JSP, FIVE, CITIP, SEO, GSELS, GSPOS, MSEI, BXFL, FIRSTF, EDYOU, JPM, AMP, WHAR,
                         note="Checked January 2, 2027. Firms close early when they fill, so trust the live page over this table.")),
    ],
    faqs=[
        ("What is a finance insight program?", "A short event, from one day to about a week, where a firm teaches you what it does and looks at you as a future intern. They are usually for freshmen and sophomores. Most are free, and many pay for travel."),
        ("Do insight programs lead to internships?", "Some do. Citadel Securities calls Spark a direct path to its 2028 trading internship. DRW, IMC and Optiver offer a faster process to people who do well. FTI gives priority. Others promise nothing."),
        ("Can freshmen apply to insight programs?", "Yes, to some. Jane Street FTTP is only for first-years. Discover Citadel, Explore HRT and Optiver FutureFocus take first and second years. Citi Freshman Discovery opens in late March or early April 2027."),
        ("Is Goldman Sachs Possibilities open?", "No. On January 2, 2027 the page said applications are closed. The last dates it shows are spring 2026, so check it again in the fall."),
        ("Should I skip insight programs and just apply for the internship?", "Sophomores should do both, and the internship comes first. Summer 2028 banking applications are open now, and some close before the programs even run."),
    ],
    related=["sophomore-finance-internships", "finance-internships-for-freshmen", "finance-programs-for-women", "investment-banking-recruiting-sophomore-year", "finance-internship-deadlines", "quant-internship", "high-school-finance-internships", "jane-street-internship"],
    cta=("Track every program and deadline in one place, free.", "Open my recruiting plan", "#recruit"),
))

# ================================================================ 7. programs for women
FID = ("Fidelity career discovery programs (Boundless, FidHacks)", "https://jobs.fidelity.com/en/students/career-discovery-programs/")
RTS = ("Rock The Street, Wall Street programs", "https://rockthestreetwallstreet.com/programs/")
FORTE = ("Fort\u00e9 College Fast Track to Finance Conference", "https://www.fortefoundation.org/college/events/finance/")
JSI = ("Jane Street INSIGHT", "https://www.janestreet.com/join-jane-street/programs-and-events/insight/")
JSW = ("Jane Street WiSE", "https://www.janestreet.com/join-jane-street/programs-and-events/wise/")
JSIL = ("Jane Street INSIGHT London application", "https://www.janestreet.com/apply-insight-ldn/")

GUIDES.append(dict(
    slug="finance-programs-for-women", parent=PARENT,
    h1="Finance programs for women in 2027: what is open and who can apply now",
    title="Finance Programs for Women 2027: Who Can Apply | M&A Prep",
    desc="Girls Who Invest, Fort\u00e9, Citadel's Women's Datathon, Jane Street INSIGHT, Bain CREW and more: dates, rules, and which ones now take every gender.",
    short="Two finance programs for women are open to US students right now: Citadel Securities' Women's Datathon (apply by January 11, 2027) and Jane Street's WiSE for incoming freshmen. Girls Who Invest and Bain CREW closed last fall. Several, including Girls Who Invest, accept every gender, so read each rule.",
    lede=["Finance programs for women do not all follow one rule. Some say women only. Some kept a women's name but take everyone. Old lists online often miss the difference, or send you to a page that closed months ago.",
          "So here is each program with the rule its own page prints, checked January 2, 2027."],
    sections=[
        ("Every program, its rule today, and its status",
         tbl(["Program", "Who it says can apply", "Status"], [
             [x(DATA, "Citadel Securities Women's Datathon"), "Undergraduates 18 or older at US or Canadian schools, graduating December 2028 to June 2030. The eligibility text does not state a gender rule", "<b>Open.</b> Apply by January 11. Miami, February 5 to 7. Answer by January 19"],
             [x(JSW, "Jane Street WiSE"), "Women, transgender and gender-expansive people about to start their first year of university", "<b>Accepting.</b> Travel, meals and housing paid"],
             [x(JSI, "Jane Street INSIGHT"), "Women, transgender and gender-expansive people", f"Accepting, but the session with open dates is {x(JSIL, 'London, April 5 to 10')}, for students in Europe, the Middle East and Africa"],
             [x(SIGW, "Women at Susquehanna"), "Open to all students, with a focus on women in their first to third year", "Listed from Dublin, virtual, early February. Applications reviewed in early January"],
             [x(RTS, "Rock The Street, Wall Street"), "High school students, mostly through partner schools, and a career center for university women", "Runs all year. Ask your school about it"],
             [x(FID, "Fidelity Boundless Summits"), "Female high school students", "March 16 (Boston, Merrimack, Westlake) and June 15 (Durham). Registration opens in spring 2027"],
             [x(FID, "Fidelity Boundless, college"), "Female college students: job shadow and one-to-one mentors", "2026 round closed. Join the list for the next one"],
             [x(FORTE, "Fort\u00e9 Fast Track to Finance"), "First-years to juniors, any background", "Next one is fall 2027. $25 to hold a seat. Registration closed for now"],
             [x(GWI, "Girls Who Invest Scholars"), "All gender identities, men included. First-years and sophomores", "Closed October 15, 2026. Early deadline was September 15"],
             [x(CREW, "Bain CREW"), "Sophomores who want to connect with Bain's women's network. No gender rule in the text", "Closed November 30, 2026"],
             [x(IGNITE, "Citadel Securities Ignite"), "Sophomore women in quant majors", "Closed. Runs January 11 to 15 in New York"]])),
        ("How to read an eligibility line",
         p("Read three lines on the page before you apply.")
         + ul("<b>The who line.</b> \"Open to all\" means all. \"With a focus on women\" still means all can apply. \"For sophomore women\" means what it says.",
              "<b>The year line.</b> Graduation dates knock out more people than anything else. June 2030 is the cutoff for the Datathon, so freshmen on a four-year plan fit.",
              "<b>The location line.</b> INSIGHT and Women at Susquehanna show sessions run from Europe. Check that US students can come before you write an essay.")
         + p("Men reading this: Girls Who Invest says yes to you in plain words. If you apply, be someone who adds to the room.")),
        ("Girls Who Invest, since it is the one everybody asks about",
         tbl(["Question", "Answer from its FAQ"], [
             ["Who", "First-years and sophomores at four-year schools, or two-year sophomores who will transfer by fall 2027"],
             ["Major", "Any. Its alumni cover more than 100 majors"],
             ["GPA", "No minimum"],
             ["What you send", "Resume, transcript, an essay of 350 to 500 words, a one-minute video"],
             ["What it is", "Online classes from December, then an online or in-person track. The in-person one is four weeks at Wharton, late May to late June, then an internship"],
             ["Is the internship promised?", "No. Only sophomores can ask for the internship track, and a match is not guaranteed"],
             ["Next round", "Not posted yet. Last year it closed in mid-October"]])
         + p(f"If you want the investing side, also read {a('asset-management-internship', 'asset management internships')} and {a('student-investment-fund', 'student investment funds')}. Both are open to you right now.")),
        ("The Datathon: a plan to finish by January 11",
         ol("<b>This weekend:</b> open the form. Put your graduation month at the top of your resume.",
            "<b>By Wednesday, January 6:</b> write one line on a project where you used data. A class project in Python or Excel counts. Name the question, the data, and what you found.",
            "<b>By Friday, January 8:</b> submit. Do not wait for the last day.",
            "<b>After that:</b> download any public data set and try to answer one question in two hours, with three charts. That is the skill a datathon tests.")
         + p("You do not need to be a math genius. You do need to clean a messy table and explain a chart to someone who has not seen it.")),
        ("How to use a women's network without it being awkward",
         p("Many banks and funds have an employee group for women. Members are often happy to talk. Ask for one small thing.")
         + mail("Sophomore at [School], one question about your group",
                "Hi [Name],\nI saw that you are part of the women's network at [Firm]. I am a sophomore at [School] and I am applying for summer 2028 in [group].\nCould I have 15 minutes in the next two weeks? I would like to hear how you chose your team and what you would do differently as a sophomore.\nI am free Tuesday after 3 and Thursday morning.\nThank you,\n[Name]")
         + p(f"Write down what they tell you and use it in your interview. {a('how-to-prepare-for-a-coffee-chat', 'How to run that call')}. If you are under 18, let a parent or teacher see the message first and keep calls on a school or video line.")),
        ("Best move for you, 17 through 21",
         card("Juniors (20)", ["Most of these skip you, because they feed summer 2028. Fort\u00e9 takes juniors, but only in the fall.", f"Your strongest card is the alumni list: women from your school now working in finance. Ten emails, then {a('junior-year-finance-internships', 'the summer 2027 jobs still open')}."], tag="Class of 2028")
         + card("Seniors (21)", ["We found no program here that hires seniors. Rock The Street's career center lists internships and early career jobs, so check it weekly.", f"Use it with {a('finance-jobs-without-internship', 'this plan for seniors')}."], tag="Class of 2027")
         + card("Sophomores (19)", ["Datathon by January 11. Then the open-to-all programs. There are more of them and several lead to interviews.", f"{a('finance-insight-programs', 'The full list is here')}."], tag="Class of 2029")
         + card("Freshmen (18)", ["Datathon too: June 2030 graduates fit. Save September for Girls Who Invest, and start the essay in August."], tag="Class of 2030")
         + card("High school seniors (17)", ["WiSE is built for you, if you like math and start college this fall. You do not need to know finance.", "Fidelity's Summits are for high school girls. Registration opens in spring."], tag="Class of 2031")),
        ("Sources", srcs(DATA, JSW, JSI, JSIL, JSP, SIGW, RTS, FID, FORTE, GWI, CREW, FIRSTF, IGNITE,
                         note="Checked January 2, 2027. Rules can change in the middle of a season, so read the page again on the day you apply.")),
    ],
    faqs=[
        ("Can men apply to Girls Who Invest?", "Yes. Its FAQ says it welcomes all gender identities, including male students. You still need to be a first-year or sophomore. The 2027 round closed on October 15, 2026."),
        ("What finance programs for women are open right now?", "Citadel Securities' Women's Datathon until January 11, 2027, and Jane Street's WiSE for people starting university this fall. INSIGHT is taking applications for a London session for students in Europe, the Middle East and Africa."),
        ("Are there finance programs for high school girls?", "Yes. Fidelity runs Boundless Summits on March 16 and June 15, 2027. Rock The Street, Wall Street works through schools. Jane Street WiSE is for people about to start university."),
        ("Do these programs help with investment banking?", "Some. They give you a name inside a firm and a line on your resume. Most of the ones open now lean toward trading and investing, so pair them with normal banking applications."),
        ("Do I need a finance major?", "No. Girls Who Invest and Fort\u00e9 take any major. The trading programs want math, statistics, computer science or something close."),
    ],
    related=["finance-insight-programs", "finance-internships-for-freshmen", "sophomore-finance-internships", "asset-management-internship", "student-investment-fund", "quant-internship", "how-to-prepare-for-a-coffee-chat", "finance-internship-deadlines"],
    cta=("Write your first networking email and prep the call, free.", "Prep a coffee chat", "#coffee"),
))

# ================================================================ 8. how to prepare for the internship
JPMIB = ("JPMorgan Investment Banking Summer Analyst program", "https://www.jpmorganchase.com/careers/explore-opportunities/programs/investment-banking-summer-analyst")
GSNOTE = ("Goldman Sachs, note to 2026 summer interns (June 17, 2026)", "https://www.goldmansachs.com/careers/blog/welcome-to-our-2026-summer-interns")
DUKE = ("Duke Economics, how to convert your internship (PDF)", "https://econ.duke.edu/sites/econ.duke.edu/files/documents/How%20to%20Convert%20Your%20Internship_0.pdf")

GUIDES.append(dict(
    slug="how-to-prepare-for-investment-banking-internship", parent=PARENT,
    h1="How to prepare for an investment banking internship: the month before and the first two weeks",
    title="How to Prepare for an Investment Banking Internship | M&A Prep",
    desc="A four-week plan before your banking internship starts, a comps error drill, what to wear, scripts for getting work, and a day-by-day first two weeks.",
    short="To prepare for an investment banking internship, spend the last four weeks on three things: Excel without a mouse, how the three statements connect, and checking your own work. Most programs run nine or ten weeks and train you first. JPMorgan gives five days of classroom training, so you need to be fast, not finished.",
    lede=["You have the offer for summer 2027. Here is how to prepare for an investment banking internship without wasting your spring on things the bank will teach you anyway.",
          "Nobody expects you to know everything in June. They do expect you to be on time, to write things down and to catch your own mistakes."],
    sections=[
        ("The plan on one page",
         p("Example dates assume a Monday, June 7 start. Move them to fit yours.")
         + tbl(["When", "Do this", "You are done when"], [
             ["Now to April", "Keep your grades up, clear the background check, sign the lease", "Nothing is waiting on you from HR"],
             ["Week of May 10", "Excel: 30 minutes a day, no mouse", "You can build and format a small table with the keyboard only"],
             ["Week of May 17", "Accounting: link the three statements", "You can walk one change through all three out loud"],
             ["Week of May 24", "Valuation: comps and a simple DCF", "You can explain each input to a friend"],
             ["Week of May 31", "Read up on your group, buy shoes, fix your sleep", "You can name three recent deals your group worked on"],
             ["June 7", "Start", "You have a notebook, a pen and your ID"]])
         + p(f"Program length varies. {x(JPMIB, 'JPMorgan')} runs nine weeks and starts with five days on accounting, modeling, valuation and Excel. {x(CITI, 'Citi')} runs ten, with a week and a half of training. {x(LAZ, 'Lazard')} runs nine, with a week of training in New York.")),
        ("What to learn, and what to skip",
         p("Harris Williams spelled out what it wanted in its 2028 analyst posting (now closed). It is the clearest public list we found, so use it as your target.")
         + tbl(["Learn it", "Why", "Skip it"], [
             ["Excel formulas, tables, data validation, conditional formatting", "Named in the posting. You will use them on day one", "Macros from scratch. Knowing what one does is enough"],
             ["How the income statement, balance sheet and cash flow link", "Every model is built on it", "Rare accounting rules"],
             ["Reading a 10-K fast: revenue by segment, debt, share count", "This is where comps come from", "Reading it front to back"],
             ["Comps, then a basic DCF", "Most first tasks touch one of them", "Building a full LBO from a blank sheet"],
             ["Short, clear emails", "Your name is on all of them", "Fancy words"]])
         + p(f"Brush up here: {a('accounting-interview-questions', 'accounting questions')}, {a('valuation-multiples', 'valuation multiples')}, {a('dcf-interview-questions', 'DCF questions')}. You already passed an interview on this. Now the goal is speed.")),
        ("Drill: find the four mistakes",
         p("This is the real job in the first month. An analyst hands you a page and asks you to check it. Give yourself five minutes. The companies are made up.")
         + p("<b>Peer comparison ($ in thousands, except per share)</b>")
         + tbl(["Company", "Price", "Shares (m)", "Equity value", "Net debt", "EV", "EBITDA", "EV / EBITDA"], [
             ["Alder", "$20.00", "50", "1,000", "200", "1,200", "150", "8.0x"],
             ["Birch", "$45.00", "30", "1,350", "(150)", "1,500", "125", "12.0x"],
             ["Cedar", "$12.50", "80", "1,000", "400", "1,400", "175", "8.0x"],
             ["Dune", "$31.00", "40", "1,240", "60", "1,300", "100", "1.3x"],
             ["<b>Average</b>", "", "", "", "", "", "", "<b>7.3x</b>"]])
         + problem("Check it line by line",
                   "Rebuild each number. Then read the labels. Labels hide the worst mistakes.",
                   [("Units", "$20.00 x 50 million shares = $1,000 million", "The page is in millions, not thousands"),
                    ("Birch EV", "1,350 - 150 of net cash", "1,200, not 1,500. The multiple is 9.6x"),
                    ("Dune multiple", "1,300 / 100", "13.0x, not 1.3x"),
                    ("Average", "(8.0 + 9.6 + 8.0 + 13.0) / 4", "9.7x, not 7.3x")],
                   "Net debt in brackets means the company has more cash than debt, so enterprise value is lower than equity value. Also missing: the date of the share prices. The units are the easiest one to miss, because every number still looks right.")),
        ("What to wear",
         p("Look at your start email first. If it says nothing, go formal on day one and copy the analysts after that.")
         + ul(f"<b>Day one:</b> {x(DUKE, 'Duke')} tells its students a dark suit, a plain white or pale blue shirt and a simple tie, or a dark skirt or pant suit. Closed shoes you can stand in for 12 hours.",
              f"<b>Normal days:</b> {x(RJF, 'Raymond James')} says dress for your day: business casual most of the time, formal for some meetings. Keep a jacket at your desk.",
              "<b>Weekends in the office:</b> business casual is the safe pick.",
              "<b>Budget:</b> two pairs of pants, five shirts and one jacket cover ten weeks. Nobody tracks repeats. They do notice wrinkles.")),
        ("The first two weeks",
         ol("<b>Day 1.</b> Arrive 20 minutes early. Learn the names of everyone in your row. Write down the staffer's name. That is the person who hands out work.",
            "<b>Days 2 to 5, training.</b> Sit near the front. Save every template. Trade numbers with five interns, because you will need help at odd hours.",
            "<b>First desk day.</b> Ask your analyst three things: how they like drafts sent, what the group's style guide is, and when they want to hear from you.",
            "<b>First task.</b> Repeat it back with the deadline. Save a new version each time. Print the page before you send it. Typos show up on paper.",
            "<b>End of week 1.</b> Send your analyst a two-line note: what you finished, what is open.",
            "<b>Week 2.</b> Ask for feedback once, on one piece of work. Fix that thing by Friday. Have one coffee with someone outside your group.",
            "<b>Every night.</b> Ask if anyone needs help before you go. Then go. Sitting there doing nothing impresses nobody.")
         + p(f"Goldman's CEO told the 2026 class to {x(GSNOTE, 'take ownership, ask questions, escalate early and take accuracy seriously')}. \"Escalate early\" is the one interns get wrong. A problem at 4pm is fixable. The same problem at midnight is a story about you.")),
        ("Say this",
         script_block("When you get a task", "\"Got it. You want a one-page profile of the company, same format as the last one, by 6 tonight. Should I use the 10-K or the last quarter for the numbers?\"")
         + script_block("When two people need you at once", "\"I can do both, but not both by 5. I have the comps for Maya and the logo page for Dan. Which one should go first?\"")
         + script_block("When you find your own mistake after sending", "\"I sent the comps at 3:10. Birch's net cash was added and should be subtracted, so its multiple is 9.6x, not 12.0x. Fixed version attached, old one is out of the folder.\"")
         + p("Ask other interns first, then the analyst, then the associate. Never ask a managing director where the color printer is.")),
        ("Questions we would ask in your spot, by year",
         qa([("I am 20, a junior, and I start in June. What is the single best use of January to April?", f"Finish strong in accounting and sleep. Then read one deal announcement a week and write three lines on why it happened. Ten weeks later you go back to school with an offer or without one, so also read {a('how-to-get-a-return-offer', 'how to get a return offer')} now."),
             ("I am 21, a senior, and I start full time in the summer. Is this for me?", "Yes, with one change. You have longer training, and often licensing exams after you start. Ask HR in May for the exam dates. The comps drill and the scripts are the same."),
             ("I am 19 and recruiting for summer 2028. Should I learn this now?", f"Only the accounting and valuation rows, because interviews test them. Save the first-day advice. Your job this month is applying: {a('sophomore-finance-internships', 'the sophomore plan')}."),
             ("I am 18 with a small local internship. Does any of this carry over?", "Almost all of it. A three-person office notices a typo faster than a bank does. Do the drill, use the task script, and ask for feedback in week two."),
             ("I am 17. What can I do now?", f"Learn Excel shortcuts and read one annual report from a company you buy from. Then look at {a('high-school-finance-internships', 'what is open to high school students')}. If you work somewhere this summer, tell a parent your hours and who you report to.")])),
        ("The number that should calm you down",
         p(f"Across US employers, {x(NACE, '63.1% of interns became full-time hires')}, according to NACE's 2026 report. Banks do not publish one shared figure, and some groups take everyone while others do not. Ask a second-year analyst in your group what happened last summer. That answer beats any average.")
         + p("One rule with no second chance: if you are under 21, do not drink at work events, no matter who hands you the glass. Duke warns its students it can cost the offer, or end the internship on the spot. Keep personal things off your work email too. Assume someone reads it.")),
        ("Sources", srcs(JPMIB, CITI, LAZ, ("Harris Williams 2028 M&A Summer Analyst, Boston (now closed)", HW[1]), KKR, DUKE, RJF, GSNOTE, NACE,
                         note="Checked January 2, 2027. The plan, drill and scripts are ours. Duke's PDF is undated, so use it for habits, not dress codes at one bank.")),
    ],
    faqs=[
        ("What should I study before an investment banking internship?", "Excel without a mouse, how the three statements link, and comps. Add a simple DCF if you have time. Banks teach the rest: JPMorgan's program starts with five days of classes on accounting, modeling, valuation and Excel."),
        ("How long is an investment banking internship?", "Nine or ten weeks at most large banks. JPMorgan and Lazard run nine. Citi runs ten. KKR's 2028 program is ten weeks, June 5 to August 11, 2028."),
        ("What do I wear on my first day?", "A dark suit unless your start email says something else. After that, copy the analysts. Raymond James describes most days as business casual."),
        ("How early should I arrive?", "On day one, 20 minutes before you were told. After that, be there before your analyst. Duke tells its students that being the last intern in every day counts against you."),
        ("What if I do not know how to do a task?", "Say so in the first five minutes, not the last. Ask another intern, then your analyst. Bring what you tried so they can point at the step that broke."),
    ],
    related=["investment-banking-internship", "how-to-get-a-return-offer", "no-return-offer-finance", "investment-banking-hours", "what-do-investment-banking-analysts-do", "accounting-interview-questions", "what-is-a-pitch-book", "investment-banking-internship-salary"],
    cta=("Get fast before June. Free accounting, valuation and Excel drills.", "Start training", "#train"),
))

# ================================================================ 9. student investment fund
DAY = ("University of Dayton, Davis Center for Portfolio Management", "https://udayton.edu/centers/davis/index.php")
DAYT = ("University of Dayton, Davis Center student teams", "https://udayton.edu/centers/davis/student-teams.php")
OSU = ("Ohio State, Student Investment Management results through October 2026", "https://fisher.osu.edu/news/real-money-markets-and-learning-business-buckeyes-who-are-managing-millions")
OSUA = ("Ohio State, about Student Investment Management", "https://fisher.osu.edu/academic-departments/department-finance/programs/student-investment-management/about-sim")
NDA = ("Notre Dame AIM newsletter, fall 2025 (PDF)", "https://aim.nd.edu/assets/678529/fall_2025_aim_newsletter.pdf")
TRIN = ("Trinity University Student Managed Fund", "https://trinity.edu/business/student-experiences/smf")
CAY = ("Cornell, the Cayuga Fund", "https://business.cornell.edu/centers/parker/the-cayuga-fund/")
UTA = ("UT Austin, AIM Investment Center student programs", "https://www.mccombs.utexas.edu/centers-initiatives/aim-investment-center/students/")
XAV = ("Xavier University student fund", "https://www.xavier.edu/capital-fund/")
COMF = ("Commonfund, the case for student-managed funds", "https://www.commonfund.org/research-center/articles/the-case-for-student-managed-investment-funds")
CLUB = ("Investor.gov, Investment Clubs bulletin (updated October 20, 2026)", "https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins-33")

GUIDES.append(dict(
    slug="student-investment-fund", parent=PARENT,
    h1="Student investment fund: how they work, how to get in, and how to start one",
    title="Student Investment Fund: How to Join or Start One | M&A Prep",
    desc="How student-managed investment funds work, seven real ones with their size, the interview, a full stock pitch with the math, and resume lines that hold up.",
    short="A student investment fund is real money, usually part of a university's endowment, that students invest under a professor. Sizes run from about $1.5 million at Cornell's Cayuga Fund to $85.5 million at Dayton. Most pick members in the fall with a short interview and a stock pitch. Gains stay with the school.",
    lede=["A student investment fund gives you the one thing a class cannot: a decision with real money behind it, and a result you have to explain later. That is most of an investing interview.",
          "You do not need an internship first. At many schools you do not need to be a finance major either. You need one good stock idea and the nerve to defend it."],
    sections=[
        ("Seven real funds, from their own pages",
         tbl(["Fund", "Money", "Who runs it", "Worth knowing"], [
             [x(DAY, "Dayton, Davis Center"), "$85.5 million (December 31, 2025)", "About 80 undergraduates", "Ranked the largest in the country. Began in 1999 with $1 million. Takes first-years and sophomores each fall, then trains them for 10 weeks"],
             [x(NDA, "Notre Dame, AIM"), "About $28 million", "25 students a semester", "A 6-credit class since 1995. Each student covers two stocks"],
             [x(TRIN, "Trinity (Texas)"), "More than $18 million (2026)", "Student managers", "Started in 1998 with $500,000. Holds 19 stocks"],
             [x(OSUA, "Ohio State, SIM"), "$10 million", "About 35 students a semester", "Started with $5 million. No more than 5% in one stock, and only companies worth $1 billion or more"],
             [x(XAV, "Xavier"), "$9.3 million (March 2026)", "Students in a class", "44 holdings"],
             [x(CAY, "Cornell, Cayuga Fund"), "About $1.5 million", "A class. MBA and undergraduate students can take part", "Uses endowment money"],
             [x(UTA, "UT Austin, AIM"), "See its page", "Undergraduate and graduate teams", "First-round interview is 25 minutes, then 20 minutes with faculty (dates shown are from an earlier year)"]])),
        ("How a fund works, week to week",
         p("The school puts up the money. A professor or a board sets the rules. Students split into sectors, research stocks, pitch them and vote. The fund buys, holds and reports. You never keep the profit. The school owns the fund, so " + x(COMF, "gains go to the school") + ". You are not the only one doing this: in the survey Commonfund cites, 229 of 657 colleges said they had one.")
         + tbl(["Job", "What you do", "Good for"], [
             ["Analyst", "Cover two or three companies, build the model, write the pitch", "Everyone. Start here"],
             ["Sector lead", "Pick which ideas reach the vote", "Sophomores and juniors"],
             ["Portfolio manager", "Decide size, sell rules and cash", "Juniors and seniors"],
             ["Risk and reporting", "Track results against an index, write the report", "People who like data. Often the least crowded seat"]])
         + p(f"Be honest about results. Ohio State's fund {x(OSU, 'published its own')}: 8.91% a year since 1991 against 11.13% for the S&P 500, and 12.99% against 12.06% over the last five years. Trailing the index is not a scandal. Not knowing why you did would be.")),
        ("The interview, and a full pitch you can copy the shape of",
         p("Expect \"why this fund,\" one accounting question, and a stock. Keep the stock pitch under three minutes. BoxCo below is made up.")
         + script_block("Example pitch, about 90 seconds",
                        "\"I would buy BoxCo at $40. It makes packaging for grocery brands. The market thinks it is a slow paper company, so it trades at 16 times earnings of $2.50. I think that misses two things. First, 30% of sales now come from refill contracts that renew every year. Second, a new plant opens in the spring and cuts shipping cost. I get earnings of $2.80 next year. At 19 times, which is what steadier packaging companies get, that is about $53. What could go wrong: the biggest customer is 22% of sales. If they leave, I see $2.30 at 12 times, or about $28. I would know I am wrong if renewals drop below 90%.\"")
         + problem("Is it worth the risk?",
                   "Same example. Work out the gain, the loss, and the price you would rather pay.",
                   [("Good case", "$2.80 x 19 = $53.20", "+33% from $40"),
                    ("Bad case", "$2.30 x 12 = $27.60", "-31% from $40"),
                    ("Same cases at a $32 price", "53.20 / 32 and 27.60 / 32", "+66% and -14%")],
                   "At $40 you risk $1 to make about $1. That is a coin flip, so you need to be right more often than not. At $32 the same idea pays almost five to one. Saying \"I like it, but at $32\" is a better answer than a loud buy.")
         + p(f"More practice: {a('how-to-pitch-a-stock-interview', 'how to pitch a stock')} and {a('hedge-fund-interview-questions-stock-pitch', 'hedge fund pitch questions')}.")),
        ("No fund at your school? Start one in this order",
         ol("<b>Find the professor first.</b> Someone who teaches investments and will sign a form. Without a faculty name, nothing else happens.",
            "<b>Run a paper portfolio for one semester.</b> Ten stocks, one index to beat, every trade written down with the date.",
            "<b>Write two pages of rules.</b> What you may buy, the most you can put in one stock, when you must sell, who votes.",
            "<b>Hold three open pitch nights.</b> Keep a list of who came. Schools fund things students show up for.",
            "<b>Ask for money last.</b> Go to the finance department, then the foundation that runs the endowment, with your record and your rules. Ask for a small amount.",
            "<b>Publish a report every semester,</b> including the losers.")
         + mail("Faculty adviser for a student investment fund",
                "Dear Professor [Name],\nI am a sophomore in your FIN 301 class. Six of us want to run a paper stock portfolio this spring and turn it into a student-managed fund if the record is good enough.\nWe have drafted one page of rules, including a 5% limit per stock. Would you look at it and consider being our adviser? We would need about one hour a month.\nCould I come by your office hours on Wednesday?\nThank you,\n[Name]")
         + p(f"<b>Do not pool your friends' cash to get going.</b> A club where people chip in money can fall under securities laws, above all if even one member is passive. {x(CLUB, 'Investor.gov explains when')}. Use paper trades until the school is involved.")),
        ("How to write it on your resume",
         tbl(["Weak", "Better (example numbers)"], [
             ["Member of student investment fund", "Analyst, $2M student fund: covered 3 industrial stocks; pitched 1 buy, approved 9 to 4"],
             ["Did valuation and research", "Built DCF and peer comparison for a $6B packaging company; set a $53 target against a $40 price"],
             ["Helped the portfolio beat the market", "Recommended selling 1 holding after renewals fell two quarters in a row; fund avoided a further 18% drop"],
             ["Passionate about investing", "Cut it. The lines above already say it"]])
         + p(f"Only write numbers you can defend. Every line is an invitation: they will open the 10-K and ask. Layout help: {a('finance-internship-resume', 'finance internship resume')}.")),
        ("Your next step, from the closest to a job to the furthest",
         ol(f"<b>Senior, 21:</b> write up your two best calls and your worst one, a page each. Send them with full-time applications in research and asset management. A bad call explained well gets you further than a good one you cannot explain. Openings: {a('equity-research-internship', 'equity research')}.",
            f"<b>Junior, 20:</b> if you are in a fund, run for a lead seat now, before spring elections. If you are not, join a pitch night this month. Buy-side interviews for summer 2027 will ask you for a stock. {a('asset-management-internship', 'Asset management internships')} care about it most.",
            "<b>Sophomore, 19:</b> this is the year it pays off, since summer 2028 interviews are happening now. Ask when the next intake is. Dayton's comes in the fall, and many schools do the same. Prepare one pitch and reuse it everywhere.",
            "<b>Freshman, 18:</b> go to every open meeting this spring. Ask an analyst if you can shadow one stock. Come fall, you are the applicant they already know.",
            f"<b>High school senior, 17:</b> check this list before you pick a college. Ask admissions, \"Can a first-year join the student fund?\" Run a paper portfolio now. You cannot open your own brokerage account until you are an adult, and you do not need one to learn. More: {a('investment-banking-for-high-school-students', 'finance in high school')}.")),
        ("Buy-side openings that like a stock pitch", op(cats=("Buy side",), limit=8)),
        ("Sources", srcs(DAY, DAYT, NDA, TRIN, OSU, OSUA, XAV, CAY, UTA, COMF, CLUB,
                         note="Fund sizes are from each school's own page, read January 2, 2027. They move with the market. BoxCo and the resume numbers are made up.")),
    ],
    faqs=[
        ("Do students keep the profits?", "No. The university owns the fund, so the gains benefit the university. You keep the experience and the resume line."),
        ("Do I need to be a finance major to join a student investment fund?", "Usually not for clubs. Some funds are classes with required courses, so check the page. Notre Dame's is a 6-credit class. Dayton trains first-years and sophomores for 10 weeks after they join."),
        ("How big are student investment funds?", "The ones we checked run from about $1.5 million at Cornell's Cayuga Fund to $85.5 million at Dayton. Many clubs start with a paper portfolio and no money at all."),
        ("Does a student fund help with investment banking?", "Yes. It gives you accounting practice, a valuation you built and a real decision to talk about. Investing and research jobs care about it even more."),
        ("Can we start a fund with our own money?", "Be careful. Pooling money from members can bring in securities laws, especially if someone only puts in cash and does not help decide. Start with a paper portfolio and get a professor involved."),
    ],
    related=["how-to-pitch-a-stock-interview", "asset-management-internship", "equity-research-internship", "hedge-fund-interview-questions-stock-pitch", "finance-internship-resume", "long-short-equity-explained", "valuation-multiples", "finance-certifications-for-college-students"],
    cta=("Practice a stock pitch and get it graded, free.", "Practice an interview", "#interview"),
))


# ---------------------------------------------------------------- 10. deadlines
# (last day shown, source, link text, kind, pay or rule). Rows checked against the live posting on January 2, 2027.
_WD = "https://wf.wd1.myworkdayjobs.com/en-US/WellsFargoJobs/job/"
_TR = "https://truist.wd1.myworkdayjobs.com/en-US/Careers/job/"
_HL = "https://hl.wd1.myworkdayjobs.com/en-US/Campus/job/"
_MZ = "https://mizuho.wd1.myworkdayjobs.com/en-US/Mizuho_Confidential/job/"
_GH = "https://job-boards.greenhouse.io/"
EMER = ("Emerson Collective finance intern, summer 2027 (closes January 5)", "https://jobs.lever.co/emersoncollective/36b6fde7-959c-42d4-8040-255923060a39")
SHUT |= {EMER[1]}
_BDO = "https://ebqb.fa.us2.oraclecloud.com/hcmUI/CandidateExperience/en/sites/bdoentrylevelcareers/job/"
BDOSF = ("BDO Capital Advisors summer 2027 investment banking analyst, San Francisco", _BDO + "14702")
BDOR = ("BDO Capital Advisors summer 2027 investment banking analyst, Richmond", _BDO + "10683")

DL_JR = [
    ("Jan 5, 3 PM ET", EMER, "Emerson Collective finance and venture operations", "Buy side", "$25 an hour"),
    ("Jan 7", ("CIBC 2027 equity research intern, Chicago", "https://cibc.wd3.myworkdayjobs.com/en-US/search/job/Chicago-IL/XMLNAME-2027-Summer-Intern---Private-Equity-Chicago_2620147"), "CIBC equity research, Chicago", "Research", "$25 to $27 an hour; 3.2 GPA"),
    ("Jan 8", ("BioMed Realty summer 2027 finance intern, San Diego", _GH + "biomedrealty/jobs/4734146006"), "BioMed Realty finance, San Diego", "Real estate", "$21 to $25 an hour"),
    ("Jan 14", KEYD, "KeyBank commercial bank, Denver", "Bank", "$27 an hour plus $2,000"),
    ("Jan 14", ("Mizuho 2027 Global Transaction Banking Summer Analyst, New York", _MZ + "XMLNAME-2027-Banking-Summer-Analyst--NY----Global-Transaction-Banking_R7632"), "Mizuho transaction banking, New York", "Bank", "$35 an hour; 3.5 GPA"),
    ("Jan 14", ("BMO 2027 risk analyst internship, New York", "https://bmo.wd3.myworkdayjobs.com/en-US/External/job/New-York-NY-USA/Risk-Analyst--Summer-2027--Co-op-Internship----10-Weeks_R260032866-1"), "BMO risk, New York and Chicago", "Bank", "10 weeks"),
    ("Jan 18", ("Bank of Hawaii 2027 Summer Intern Program", "https://fa-enlf-saasfaprod1.fa.ocs.oraclecloud.com/hcmUI/CandidateExperience/en/sites/jobsearch/job/3003558"), "Bank of Hawaii, Honolulu", "Bank", "$19 an hour"),
    ("Jan 21", ("M&amp;T Bank 2027 corporate banking internship, Boston", "https://mtb.wd5.myworkdayjobs.com/en-US/Campus/job/Boston-MA/XMLNAME-2027-Corporate-Summer-Internship-Program--Corporate-Banking_R92505"), "M&amp;T corporate banking, Boston", "Bank", "$18 to $28 an hour; 3.0 GPA"),
    ("Jan 21", ("Marsh 2027 government health consulting financial intern", "https://mmc.wd1.myworkdayjobs.com/en-US/MMC/job/Minneapolis---South-Seventh/Government-Health-Consulting-Financial-Summer-Intern---College-Program-2027_R_362071"), "Marsh health consulting, Minneapolis", "Consulting", "$27 an hour; 3.0 preferred"),
    ("Jan 23", JQR, "JPMorgan quantitative research, New York", "Markets", "Heavy math and coding"),
    ("Jan 29", ("Stripe finance and strategy intern", "https://stripe.com/jobs/search?gh_jid=8496305"), "Stripe finance and strategy", "Corporate", "Graduating Dec 2027 to Jun 2028"),
    ("Jan 30", ("Ares 2027 marketing summer intern, New York", "https://aresmgmt.wd1.myworkdayjobs.com/en-US/External/job/New-York-NY/XMLNAME-2027-Marketing-Summer-Intern_R8949"), "Ares marketing, New York", "Buy side", "Marketing, not deals"),
    ("Jan 31", ("Planet Labs financial planning intern", _GH + "planetlabs/jobs/8460730"), "Planet Labs financial planning, San Francisco", "Corporate", "$35 to $40 an hour"),
    ("Feb 1", DBAPP, "Deutsche Bank audit, quant and private bank", "Bank", "New York; class of 2028"),
    ("Feb 14", ("OpenSesame accounting and finance intern, remote", _GH + "opensesame/jobs/8418223"), "OpenSesame accounting and finance, remote", "Corporate", "$20 an hour"),
    ("Feb 27", ("JPMorgan 2027 corporate tax internship, Jersey City", "https://jpmc.fa.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1001/job/210812023"), "JPMorgan corporate tax, Jersey City", "Bank", "Tax, not investment banking"),
    ("Feb 28", ("Cardinal Health finance internship, summer 2027", "https://cardinalhealth.wd1.myworkdayjobs.com/en-US/EXT/job/Finance-Internship--Summer-2027-_20185915"), "Cardinal Health finance, Dublin, Ohio", "Corporate", "$23 an hour"),
    ("Mar 11", ("PulteGroup finance intern, summer 2027, Las Vegas", "https://pultegroup.wd1.myworkdayjobs.com/en-US/PGI/job/Finance-Intern-Summer-2027---Las-Vegas_JR9887"), "PulteGroup finance, Las Vegas", "Corporate", "$21 to $27 an hour"),
    ("Apr 16", ("Frontier Airlines treasury intern, Denver", "https://recruiting2.ultipro.com/fro1003ftair/JobBoard/1efcf859-1b48-4a31-b014-ef62bdcab988/OpportunityDetail?opportunityId=f08f693d-aa02-4ae5-86a6-f07507a5c76d"), "Frontier Airlines treasury, Denver", "Corporate", "$20 to $24.50 an hour"),
]
DL_SR = [
    ("Jan 5", MOE, "Moelis secondaries (GP-led) analyst, New York", "Bank", "Class of 2027"),
    ("Jan 7", KEYR, "KeyBank rotational program, Cleveland", "Bank", "$75,000 plus $5,000 to sign"),
    ("Jan 7", ("Huntington 2027 finance rotation analyst, Columbus", "https://huntington.wd12.myworkdayjobs.com/en-US/HNBcareers/job/Columbus-OH/Finance-Rotation-Analyst_R0074952"), "Huntington finance rotation, Columbus", "Bank", "Budgeting and forecasting"),
    ("Jan 7", ("CIBC private banking underwriter analyst, Chicago", "https://cibc.wd3.myworkdayjobs.com/campus/job/Chicago-IL/Private-Banking-Underwriter-Analyst-Chicago_2622073"), "CIBC private bank underwriter, Chicago", "Credit", "$72,500"),
    ("Jan 17", ("U.S. Bank 2027 business banking rotational program", "https://usbank.wd1.myworkdayjobs.com/US_Bank_Careers/job/Gresham-OR/XMLNAME-2027-Business-Banking-Rotational-Development-Program_2026-0039027"), "U.S. Bank business banking rotation, Oregon", "Bank", "$68,680 to $80,800"),
    ("Jan 29", FITCH, "Fitch Ratings associate analyst, New York and Chicago", "Credit", "$75,000 in New York, $70,000 in Chicago"),
    ("Feb 1", DBAPP, "Deutsche Bank 2027 Graduate Program", "Bank", "Audit, risk, private bank in New York"),
    ("Feb 4", ("Zoetis finance rotational program 2027", "https://zoetis.wd5.myworkdayjobs.com/en-US/zoetis/job/Parsippany/Finance-Analyst--Rotational-Program---Full-Time-2027_JR00021984-1"), "Zoetis finance rotation, New Jersey", "Corporate", "$61,000 to $85,000; 3.0 preferred"),
    ("Apr 4", ("S&amp;P Global CREDit Graduate Program, Colorado", "https://spgi.wd5.myworkdayjobs.com/SPGI_Careers/job/Colorado-US/CREDit-Graduate-Program-Analyst---Corporates_332373-2"), "S&amp;P credit analyst program, Colorado", "Credit", "$75,000 to $81,000; starts September"),
]
DL_SO = [
    ("Jan 5", PWP, "Perella Weinberg advisory, five US cities", "Bank", "Rolling review"),
    ("Jan 5", CAP, "Capstone Partners, Boston", "Bank", "$30 an hour"),
    ("Jan 7", ("HSBC 2028 relationship management internship, Houston", "https://apply.careers.hsbc.com/emergingtalent/job/Houston-Relationship-Management-Corporate-and-Institutional-Banking-Internship-TX-77056/1378903857/"), "HSBC corporate banking, Houston", "Bank", "$100,000"),
    ("Jan 8", ("Centerview investment banking summer analyst (Wesleyan copy)", "https://careercenter.wesleyan.edu/jobs/centerview-partners-investment-banking-summer-analyst/"), "Centerview", "Bank", "A school's date, not the firm's"),
    ("Jan 10", TD, "TD investment banking and capital markets, New York", "Bank", "3.2 GPA preferred in markets"),
    ("Jan 14", LAZ, "Lazard", "Bank", "$120,000"),
    ("Jan 14", ("Truist 2028 corporate banking summer analyst, Charlotte", _TR + "Charlotte-NC/XMLNAME-2028-Corporate-Banking-Summer-Analyst_R0123233"), "Truist corporate banking", "Bank", "$48 an hour"),
    ("Jan 15", ("Truist 2028 investment banking summer analyst, Atlanta", _TR + "Atlanta-GA/XMLNAME-2028-Investment-Banking-Summer-Analyst---Industry-Coverage---Real-Estate-Investment-Banking--Internship-_R0123139-1"), "Truist investment banking, research and trading", "Bank", "$48 an hour"),
    ("Jan 15", MUFG, "MUFG global markets, New York", "Markets", "$45 an hour; 3.3 preferred"),
    ("Jan 16", UBSGM, "UBS global markets, New York", "Markets", "A school's date, not the firm's"),
    ("Jan 17", ("Perella Weinberg 2028 Capital Markets Advisory Summer Analyst, New York", "https://pwpcareers.tal.net/vx/lang-en-GB/mobile-0/appcentre-1/brand-4/candidate/so/pm/1/pl/2/opp/1146-2028-Capital-Markets-Advisory-Summer-Analyst-NY/en-GB"), "Perella Weinberg capital markets, New York", "Bank", "$110,000; 10 weeks"),
    ("Jan 18", ("Weiss Asset Management 2028 internship (University of Pittsburgh copy)", "https://careercentral.pitt.edu/jobs/weiss-asset-management-summer-2028-internship-fundamental/"), "Weiss Asset Management, Boston", "Buy side", "Quant track opens in February"),
    ("Jan 19, noon ET", SMBC, "SMBC summer intern program", "Bank", "One program, several desks"),
    ("Jan 21", CIBCGM, "CIBC global markets, New York", "Markets", "$115,000"),
    ("Jan 24", WF, "Wells Fargo investment banking", "Bank", "$2,115 a week; can close early"),
    ("Jan 24", ("Wells Fargo 2028 Corporate Banking Summer Internship", _WD + "NEW-YORK-NY/XMLNAME-2028-Corporate-Banking-Summer-Internship---Early-Careers_R-592632-1"), "Wells Fargo corporate banking", "Bank", "$1,923 a week"),
    ("Jan 24", ("Bain Capital 2028 Path into Private Equity (Harvard copy)", "https://careerservices.fas.harvard.edu/jobs/bain-capital-2028-summer-analyst-path-into-private-equity/"), "Bain Capital, Path into Private Equity", "Buy side", "A school's date, not the firm's"),
    ("Jan 31", DELCF, "Deloitte Corporate Finance", "Bank", "3.0 GPA"),
    ("Jan 31", CITI, "Citi investment banking, six US cities", "Bank", "$110,000; 3.5 preferred"),
    ("Feb 19", SCOT, "Scotiabank investment banking, New York", "Bank", "A school's copy, and that copy expires January 30"),
    ("Feb 26", ("Wells Fargo 2028 CIB Chief Operating Office internship, New York", _WD + "NEW-YORK-NY/XMLNAME-2028-CIB-Chief-Operating-Office-Summer-Internship---Early-Careers--New-York-_R-592594-1"), "Wells Fargo chief operating office", "Bank", "$1,654 a week in New York"),
    ("Feb 28", BOFAPB, "Bank of America Private Bank", "Wealth", "Wealth management"),
    ("Mar 1", MSFI, "Morgan Stanley fixed income, research, public finance", "Markets", "$52.89 an hour"),
    ("Apr 15", ("Sculptor real estate intern, summer 2028", "https://sculptor.wd12.myworkdayjobs.com/en-US/Sculptor_External_Career_Site/job/Real-Estate-Intern--Acquisitions--Summer-2028_JR1104"), "Sculptor real estate, New York", "Buy side", "$115,000 to $125,000"),
]
OPEN_JR = [
    (("Houlihan Lokey 2027 investment banking summer analyst, Atlanta", _HL + "XMLNAME-2027-Investment-Banking-Summer-Financial-Analyst--Class-of-2028----Atlanta-Business-Services_R2863"), "Houlihan Lokey investment banking, Atlanta", "$110,000"),
    (BDOSF, "BDO Capital Advisors investment banking, San Francisco", "$40 to $45 an hour"),
    (BDOR, "BDO Capital Advisors investment banking, Richmond", "$28 to $32 an hour"),
    (("Mizuho summer 2027 fixed income internship, derivatives risk solutions", _MZ + "New-York-NY-1271-AOA6th-Ave/Summer-2027-Fixed-Income-Sales-and-Trading-Internship---Derivatives-Risk-Solutions-Americas_R7585"), "Mizuho derivatives, New York", "$2,115 a week"),
    (("Citi US consumer cards summer analyst 2027, Wilmington", "https://citi.wd5.myworkdayjobs.com/en-US/2/job/Wilmington-Delaware-United-States/US-Consumer-Cards-Summer-Analyst--Wilmington--DE---USA-2026_261006863"), "Citi consumer cards, Delaware", "$90,000"),
    (("PIMCO 2027 client management intern", "https://pimco.wd1.myworkdayjobs.com/en-US/pimco-careers/job/XMLNAME-2027-Summer-Intern---Client-Management-Account-Analyst--US_R106624"), "PIMCO client management, California", "$43.26 an hour"),
    (("Galaxy 2027 ventures intern, New York", _GH + "galaxydigitalservices/jobs/6266798004"), "Galaxy ventures, New York", "$55 an hour"),
    (("Robinhood corporate finance intern, summer 2027", "https://boards.greenhouse.io/robinhood/jobs/8357464"), "Robinhood corporate finance", "$33 an hour"),
    (("Conning credit research intern, summer 2027", "https://conning.wd503.myworkdayjobs.com/en-US/conningcareers/job/Credit-Research-Intern--Summer-2027-_JR1133"), "Conning credit research, Hartford", "$25 an hour"),
]
OPEN_SR = [
    (("Citi investment banking full-time analyst 2027, Houston", "https://citi.wd5.myworkdayjobs.com/en-US/2/job/Houston-Texas-United-States/Banking---Investment-Banking--Full-Time-Analyst--Houston---US-2027_26978694"), "Citi investment banking, Houston", "$110,000; 3.5 GPA"),
    (("Guggenheim 2027 investment banking analyst, financial sponsors, New York", "https://guggenheim.wd1.myworkdayjobs.com/en-US/Guggenheim_Careers_Campus/job/XMLNAME-2027-Guggenheim-Securities-Investment-Banking-Analyst---New-York-Financial-Sponsors-Advisory---FSA--_15015"), "Guggenheim sponsors group, New York", "$110,000"),
    (("Mizuho 2027 M&amp;A analyst, New York", _MZ + "XMLNAME-2027-M-A-Analyst---New-York_R7457"), "Mizuho M&amp;A, New York", "$110,000"),
    (("Houlihan Lokey 2027 complex securities analyst, New York", _HL + "New-York-NY-USA/XMLNAME-2027-Financial-Analyst--Corporate-Valuation-Advisory-Services--Complex-Securities---Multiple-Locations_R3792"), "Houlihan Lokey complex securities, New York", "$85,000"),
    (("Voya investment management analyst program, equity research", "https://godirect.wd5.myworkdayjobs.com/en-US/voya_jobs/job/IM-Entry-Level-Analyst-Program---Equity-Research-Associate_JR0033435"), "Voya equity research, New York", "$75,000 to $90,000"),
]
OPEN_SO = [
    (GS28, "Goldman Sachs", "Opened January 1; four applications at most"),
    (BXPE, "Blackstone", "Opened December 28; $110,000"),
    (MSIB, "Morgan Stanley investment banking", "3.4 GPA; $52.89 an hour"),
    (BOFA, "Bank of America investment banking", "Three applications at most"),
    (("Barclays 2028 Banking Analyst internship, New York", "https://barclays.wd3.myworkdayjobs.com/en-US/External_Career_Site_Barclays/job/New-York-745-7th-Avenue/Banking-Analyst--Coverage-M-A--Summer-Internship-Program-2028-New-York-City_JR-0000137802"), "Barclays", "Opened November 23; $110,000"),
    (PJT, "PJT Partners", "Nine roles"),
    (GUGG, "Guggenheim", "$110,000"),
    (P72A, "Point72 Academy", "$120,000"),
    (BW, "Bridgewater", "$71,000 in total for eight weeks"),
]
TXCON = ("Harvard career services, consulting deadlines in 2026", "https://careerservices.fas.harvard.edu/blog/2026/06/11/consulting-application-deadlines/")
WFAPP = ("Wells Fargo early careers, application timeline", "https://www.wellsfargojobs.com/en/early-careers/application-process/")
BOFAT = ("Bank of America students, application timeline", "https://careers.bankofamerica.com/en-us/students/application-process")
EYT = ("EY early careers timelines", "https://www.ey.com/en_us/careers/early-careers-application-timelines-and-guidance")
KPMGE = ("KPMG early career key dates", "https://www.kpmguscareers.com/early-career/")
PWCD = ("PwC US application deadlines", "https://pwc.to/us-application-deadlines")
KKRS = ("KKR student careers", "https://www.kkr.com/careers/student-careers")
NYCL = ("NYC Ladders for Leaders, 2027 deadline", "https://www.nyc.gov/site/dycd/services/jobs-internships/nyc-ladders-for-leaders.page")
AUST = ("City of Austin high school internships", "https://www.austintexas.gov/economic-development/programs/high-school-internship-opportunities")


def _dl(rows):
    return tbl(["Last day to apply", "Firm and role", "Type", "Pay or rule"],
               [[f"<b>{d}</b>", x(s, t), k, n] for d, s, t, k, n in rows])


def _nd(rows):
    return tbl(["No closing date posted", "What the ad says"], [[x(s, t), n] for s, t, n in rows])


GUIDES.append(dict(
    slug="finance-internship-deadlines", parent=PARENT,
    h1="Finance Internship Deadlines: The Calendar Through December 2027",
    title="Finance Internship Deadlines: 2027 and 2028 Dates | M&A Prep",
    desc="Finance internship deadlines for summer 2027, summer 2028 and full-time jobs, by class year and firm type, with the next 60 days first and every date sourced.",
    short="The biggest finance internship deadlines now are for summer 2028, so for sophomores: Lazard on January 14, Truist by January 15, Wells Fargo on January 24 and Citi on January 31, 2027. Juniors still have about 20 dated summer 2027 jobs, mostly at smaller banks and companies. Apply early, because most firms fill as they go.",
    lede=["Find your class year below and work from the top of that table. Each table starts with the next 60 days, and each row links to the posting we read on January 2, 2027.",
          "One warning about dates. We list the last day you can apply. Many job sites show the day the ad comes down instead, which is one day later. If the site says January 15, be done on the 14th."],
    sections=[
        ("The next 60 days: what to do first",
         tbl(["Your year", "You are applying for", "Your next big dates"], [
             ["<b>Junior, class of 2028</b>", "Summer 2027", "January 7 CIBC, January 14 KeyBank and Mizuho, January 21 M&amp;T, January 29 Stripe"],
             ["<b>Senior, class of 2027</b>", "Full-time, starting summer 2027", "January 7 KeyBank and Huntington, January 29 Fitch, February 4 Zoetis"],
             ["<b>Sophomore, class of 2029</b>", "Summer 2028", "January 14 Lazard, January 15 Truist, January 24 Wells Fargo, January 31 Citi"],
             ["<b>Freshman, class of 2030</b>", "Early programs now, summer 2029 jobs next fall", "January 31 Jane Street, February 15 Bank of America Student Leaders"],
             ["<b>High school senior</b>", "City programs and one free trading program", "January 18 New York City, February 26 Austin, March 11 Jane Street"]])
         + p(f"Not sure which summer you are in? The {a('investment-banking-recruiting-timeline', 'recruiting timeline')} explains why banks hire two summers ahead. The " '<a href="/tools/recruiting-timeline-calculator/">timeline calculator</a>' " does it from your graduation date. The next table updates itself, so start there if you are reading this later in the year.")),
        ("Closing soonest, from our live tracker",
         op(text=r"2027|2028", limit=12)),
        ("Age 20, juniors: summer 2027 deadlines",
         p(f"Most large banks have closed their summer 2027 programs. These jobs were still open on January 2. If this list looks thin for your goals, read {a('no-internship-junior-year-finance', 'no internship junior year')} next.")
         + _dl(DL_JR)
         + _nd(OPEN_JR)
         + p("No closing date does not mean no rush. Treat those as due this week.")),
        ("Age 21, seniors: full-time deadlines",
         _dl(DL_SR) + _nd(OPEN_SR)
         + p(f"More on this route: {a('full-time-investment-banking-recruiting', 'full-time banking recruiting')} and {a('finance-rotational-programs', 'rotational programs')}.")),
        ("Age 19, sophomores: summer 2028 deadlines",
         p("This is the busy table. Salaries here are yearly rates paid for about 10 weeks. $110,000 a year is about $2,115 a week before tax.")
         + _dl(DL_SO) + _nd(OPEN_SO)
         + p(f"Already gone for 2028: the ads we followed at RBC, HSBC (investment banking), Santander, Piper Sandler and Deutsche Bank (fixed income). JPMorgan's main banking program closes January 3. {x(KKRS, 'KKR')} says its application opens January 2. Full plan: {a('sophomore-finance-internships', 'sophomore internships')}.")),
        ("Ages 17 and 18: dates that are really for you",
         tbl(["Last day", "Program", "Who it takes"], [
             ["<b>Jan 15</b>", x(JPM, "JPMorgan sophomore analyst, Latin America team"), "Freshmen graduating December 2029 to June 2030 who speak Spanish or Portuguese"],
             ["<b>Jan 18</b>", x(NYCL, "NYC Ladders for Leaders"), "New York City residents, high school or college, with past work or volunteering"],
             ["<b>Jan 31</b>", x(FTTP, "Jane Street FTTP"), "College first-years"],
             ["<b>Feb 15</b>", x(BASL, "Bank of America Student Leaders"), "College freshmen, 18 or older. Not for current high school students in 2027"],
             ["<b>Feb 26</b>", x(AUST, "City of Austin internships"), "High school students. Needs an essay"],
             ["<b>Mar 5</b>", x(DISC, "Discover Citadel"), "First and second years"],
             ["<b>Mar 11</b>", x(AMP, "Jane Street AMP"), "2027 high school graduates who faced barriers to advanced STEM classes. Free"],
             ["<b>Mar 31</b>", x(CSBI, "Chicago Summer Business Institute"), "Chicago high school students. Opens February 1"]])
         + p(f"At 17, no large bank has an internship for you, so do not pay anyone who says otherwise. Use a parent's help on forms that ask for personal details. More: {a('high-school-finance-internships', 'high school options')}, {a('finance-internships-for-freshmen', 'freshman internships')} and {a('finance-insight-programs', 'every insight program date')}.")),
        ("January to December 2027, by type of firm",
         p("\"Last cycle\" means it happened in the past year and the date may move. Everything else comes from the firm's own page.")
         + tbl(["When", "Type", "What happens", "For"], [
             ["January", "Big banks", f"{x(BOFAT, 'Bank of America')} opens banking, markets and wealth internships in January", "Sophomores"],
             ["January 20", "Big Four", f"{x(KPMGE, 'KPMG')} opens applications", "Check the class year on each ad"],
             ["January 19 to February 17", "Big Four", f"{x(EYT, 'EY')} tax and process roles. EY consulting runs February 8 to 17. The page gives no year", "Check before you plan on it"],
             ["March 29, last cycle", "Consulting", f"First intern deadline at McKinsey and Bain, per {x(TXCON, 'Harvard')}", "Sophomores, for summer 2028"],
             ["June 2, last cycle", "Consulting", "BCG intern deadline, same list", "Sophomores, for summer 2028"],
             ["June to July", "Banks, non-deal jobs", f"{x(WFAPP, 'Wells Fargo')} opens internships outside its investment bank", "Rising juniors and seniors"],
             ["July", "Banks, non-deal jobs", f"{x(BOFAT, 'Bank of America')} opens technology, operations, risk, audit and finance internships", "Rising juniors and seniors"],
             ["July 7 to August 11, last cycle", "Consulting", "Full-time deadlines at BCG (July 7), Bain (July 19) and McKinsey (August 11)", "Class of 2028"],
             ["August to September", "Banks", f"{x(WFAPP, 'Wells Fargo')} usually opens full-time jobs; Bank of America does in September", "Class of 2028"],
             ["September 25, last cycle", "Big Four", f"{x(PWCD, 'PwC')} closed its summer applications", "Juniors"],
             ["November to January 1, last cycle", "Investment banks", "2028 postings opened November 23 at Barclays, December 1 at Wells Fargo, January 1 at Goldman Sachs and Truist", "Today's freshmen, for summer 2029, if it repeats"]])
         + p(f"Consulting has its own odd calendar. See {a('consulting-internship', 'consulting internships')} and {a('accounting-internship', 'accounting internships')}.")),
        ("How a deadline really works",
         ul("<b>Rolling means first come, first read.</b> HSBC's ad says it may close early if too many people apply. Wells Fargo's can too.",
            "<b>The page can be wrong.</b> Deutsche Bank's timeline still showed an early banking window to January 16. On January 2 its 2028 fixed income ad already said registration was closed.",
            "<b>Time zones count.</b> SMBC closes at noon Eastern. Frontier closes at 11:59 PM Mountain.",
            "<b>A far date is not a promise.</b> BDO's San Francisco banking ad for summer 2027 is set to stay up until mid-December 2027, months after the summer ends. Do not read that as time to spare.",
            "<b>A school's copy is a hint.</b> Centerview's ad expires January 8 on Wesleyan's site and January 12 on Harvard's. Use the earlier one.")),
        ("Your 20-minute routine, every Sunday",
         ol("Open your table above and the live tracker. Copy every job due in the next 14 days into a sheet.",
            "Use five columns: firm, last day, link, who you have talked to, status.",
            "Set your own due date three days before the real one. That covers a crashed site, a missing transcript and a bad night.",
            "Send the two that close first. Then send one that has no closing date.",
            "Write to one person at a firm due in the next two weeks.",
            "Delete anything whose link is dead. Do not mourn it.")
         + p(f"Before you hit submit, run the {a('finance-internship-resume', 'resume checklist')}. Many banks send a {a('hirevue-investment-banking', 'recorded interview')} soon after you apply, so practice first.")),
        ("Sources", srcs(*[r[1] for r in DL_JR], *[r[0] for r in OPEN_JR], *[r[1] for r in DL_SR], FITCHC, *[r[0] for r in OPEN_SR],
                         *[r[1] for r in DL_SO], TDCM, *[r[0] for r in OPEN_SO], JPM, NYCL, FTTP, BASL, AUST, DISC, AMP, CSBI,
                         BOFAT, KPMGE, EYT, TXCON, WFAPP, PWCD, KKRS, DBF, RBC, HSBC, SANT, PIPER, JPM28,
                         note="Checked January 2, 2027. Postings close early and dates move, so trust the live page over this one. Rows marked as a school's date come from a career-center copy.")),
    ],
    faqs=[
        ("When are finance internship applications due?", "For summer 2028 banking, many close in January 2027: Lazard January 14, Truist January 14 and 15, Wells Fargo January 24, Citi January 31. For summer 2027, company and regional bank jobs run through February and March."),
        ("Is it too late to get a summer 2027 finance internship?", "No, but most large investment banks have closed. On January 2, 2027 we found about 20 dated jobs and more with no date, at regional banks, companies, and a few deal teams such as Houlihan Lokey in Atlanta and BDO in San Francisco."),
        ("When do summer 2028 investment banking applications close?", "Most dated ones close between January 5 and March 1, 2027. Goldman Sachs, Blackstone, Bank of America and Barclays show no closing date, so they can close any day."),
        ("When will summer 2029 applications open?", "Nobody has posted dates. If last cycle repeats, banks open between November 2027 and January 2028, and today's freshmen apply."),
        ("Should I wait until the deadline to apply?", "No. Most firms read applications as they arrive. Aim to apply in the first week, and never later than three days before the last day."),
    ],
    related=["junior-year-finance-internships", "sophomore-finance-internships", "investment-banking-recruiting-timeline", "finance-insight-programs", "full-time-investment-banking-recruiting", "finance-rotational-programs", "high-school-finance-internships", "finance-internship-resume"],
    cta=("Get every deadline for your class year in one list, free.", "Open my recruiting plan", "#recruit"),
))

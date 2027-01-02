#!/usr/bin/env python3
"""Cross-cutting internship guides (Dec 22, 2026): visas, GPA, HireVue, certificates, MSF,
insight programs, programs for women, internship prep, student funds, and the deadline calendar.

Every date, pay figure and rule links to the page it came from. Rows marked "posting end date" use
the date the firm's own job page says the ad comes down. The deadline page is the one that goes
stale first: refresh DUE27, DUE28, FULLTIME and EARLY in January, June and September.
Built by career_build.py together with the internship pages.
"""
import html

from careerkit import a, card, mail, ol, openings, p, problem, qa, script_block, sources, tbl, ul

PARENT = "finance-internships"


def x(src, text):
    """Outside link from a source tuple."""
    return f'<a href="{html.escape(src[1], quote=True)}" rel="noopener">{text}</a>'


def op(**k):
    return openings(**k).replace("\u2013", " to ")


def srcs(*rows, note=""):
    """sources(), without repeats"""
    seen, out = set(), []
    for r in rows:
        if r[1] not in seen:
            seen.add(r[1])
            out.append(r)
    return sources(*out, note=note)


# ---------------------------------------------------------------- sources used on more than one page
JPM = ("JPMorgan 2028 Investment Banking Summer Analyst, Los Angeles (job board copy)", "https://www.usa.jobs/jobs/846529038-2028-global-investment-banking-summer-analyst-program-los-angeles")
JPM27 = ("JPMorgan 2027 Investment Banking Summer Analyst (Tulane University copy)", "https://careerengagement.tulane.edu/jobs/jpmorganchase-2027-global-investment-banking-summer-analyst-program/")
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
MS27 = ("Morgan Stanley 2027 Investment Banking Summer Analyst (job board copy)", "https://jobs.anitab.org/companies/morgan-stanley/jobs/64372993-2027-investment-banking-summer-analyst-program-united-states")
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
    desc="F-1 students can do paid finance internships. The CPT, OPT and STEM OPT rules, plus what 19 real finance postings say about visa sponsorship, firm by firm.",
    short="Yes, F-1 students can do paid finance internships, usually through CPT. After graduation you get up to 12 months of OPT, plus 24 more with a STEM degree. Sponsorship is the hard part: most summer 2028 bank postings we read say no. JPMorgan offers limited sponsorship for STEM degrees heavy in finance.",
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
         p("We read the work authorization line in each posting. The words matter: \"no sponsorship to start\" is softer than \"now or in the future.\"")
         + tbl(["Firm and posting", "What the posting says, in short"], [
             ["<b>Door open, at least partly</b>", ""],
             [x(JPM, "JPMorgan") + ", 2028 and 2027 investment banking", "Limited sponsorship for STEM degrees heavy in finance"],
             [x(OPTQ, "Optiver") + ", QuantFocus 2027", "Supportive of US sponsorship for the role"],
             [x(IMC, "IMC") + ", Launchpad", "No visa rule for the 2-day program. Helps future hires who need sponsorship, case by case"],
             ["<b>STEM degree only</b>", ""],
             [x(BARC, "Barclays") + ", 2028 banking", "No sponsorship unless your degree qualifies for the 24-month STEM extension. Will not sign CPT or OPT papers beyond proof of employment"],
             [x(TD, "TD") + ", 2028 investment banking", "OPT holders need a STEM degree on the I-20. No employer sponsorship"],
             ["<b>Softer no</b>", ""],
             [x(SANT, "Santander") + ", 2028 San Francisco", "Must be able to start full time without sponsorship"],
             ["<b>No, now or later</b>", ""],
             [f"{x(WF, 'Wells Fargo')}, {x(STIF, 'Stifel and KBW')}, {x(WB, 'William Blair')}, {x(HSBC, 'HSBC')}, {x(DBF, 'Deutsche Bank')}, {x(BMO, 'BMO')}", "No sponsorship for these 2028 roles, now or in the future"],
             [f"{x(MIZ, 'Mizuho')}, {x(SCOT, 'Scotiabank')}, {x(HW, 'Harris Williams')}", "No sponsorship, and no help with OPT, CPT or STEM OPT paperwork (Harris Williams names STEM OPT)"],
             [f"{x(PIPER, 'Piper Sandler')}, {x(FTI, 'FTI Consulting')}", "Will not employ F-1 holders who need sponsorship later"],
             [x(SOL, "Solomon Partners") + ", 2028 New York", "US citizens and permanent residents only"]])
         + p(f"We found no sponsorship line for Goldman Sachs, so ask before you count on it. {x(P72, 'Point72')} asks about CPT and OPT on the form itself, so answer exactly.")),
        ("Your major decides more than your GPA here",
         p("Look at the table again. The banks that leave a door open all point at the same thing: a degree that counts as STEM. That turns 12 months of work into 36, which gives a firm three years with you before a visa is needed.")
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
        ("What is changing right now (checked December 22, 2026)",
         tbl(["Topic", "Status"], [
             ["CPT limits announced in August 2026", "A court put them on hold nationwide on November 17, 2026. The government had 60 days to appeal"],
             ["End of \"duration of status\"", "A court threw out the rule on November 16, 2026. The old system stays unless an appeal changes that"],
             ["OPT fee of $70,000, then $30,000 for later OPT", "Only proposed. The school would have to pay it. Comments closed November 9, 2026. Not in effect"],
             ["$100,000 H-1B payment", "Struck down June 8, 2026. An appeals court refused to pause that on July 24, 2026"]])
         + p("Any of these can flip with one ruling. Ask your DSO for the current answer in the week you need it, not from a page like this one.")),
        ("Trading firms and programs to check first", op(cats=("Markets",), limit=8)),
        ("Sources", srcs(
            (*SITS, "CPT and OPT rules"), (*ICE, "employer letter, I-983, E-Verify"), (*USCIS, "OPT filing window"), (*STEMH, "STEM OPT terms"),
            (*NCPT, "status of CPT limits"), (*NDS, "status rule"), (*NFEE, "fee proposal status"), (*FEDFEE, "fee amounts"), (*SHRM, "H-1B payment"),
            JPM, JPM27, OPTQ, IMC, BARC, TD, SANT, WF, STIF, WB, HSBC, DBF, BMO, MIZ, SCOT, HW, PIPER, FTI, SOL, P72,
            note="Checked December 22, 2026. Immigration rules and postings can change in a day. Confirm with your international student office and on the firm's own page.")),
    ],
    faqs=[
        ("Can F-1 students do investment banking internships?", "Yes. CPT allows full-time summer work once you finish one academic year and your school agrees the job fits your program. The limit is the firm. Most summer 2028 bank postings we read will not hire someone who needs sponsorship later."),
        ("Which banks sponsor international students for internships?", "Of the postings we read, JPMorgan's investment banking postings offer limited sponsorship for STEM degrees heavy in finance. Barclays will consider people whose degree qualifies for the STEM extension. Wells Fargo, Stifel, William Blair, HSBC, Deutsche Bank and Mizuho say no for their 2028 roles."),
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

GUIDES.append(dict(
    slug="gpa-for-investment-banking", parent=PARENT,
    h1="What GPA do you need for investment banking? The written rules, firm by firm",
    title="GPA for Investment Banking: Real Cutoffs by Firm | M&A Prep",
    desc="JPMorgan asks for 3.6. FT Partners wants 3.7. HSBC and UBS take 3.2. The GPA rule in more than 20 real postings, and what to do if you are under 3.5.",
    short="A 3.5 GPA clears most written cutoffs for investment banking. In summer 2028 postings, FT Partners asks for 3.7, JPMorgan 3.6, and Stifel, Mizuho and Deutsche Bank 3.5. HSBC, UBS and Harris Williams accept 3.2. Many banks, including Wells Fargo and Jefferies, print no number at all.",
    lede=["What GPA do you need for investment banking? People online say 3.5, or 3.7, or \"it depends.\" You do not have to guess. A lot of banks print the number. We opened the postings and copied down what each one says.",
          "The number is a gate, not a score. Above it, a 3.9 does not beat a 3.7 with a better story. Below it, a computer or a recruiter may stop reading."],
    sections=[
        ("GPA rules in real postings",
         tbl(["Firm", "Posting", "Rule as written"], [
             ["<b>Hard minimum</b>", "", ""],
             [x(FTP, "FT Partners"), "2028 investment banking", "3.7 minimum. 1400 SAT or 30 ACT strongly preferred"],
             [x(JPM, "JPMorgan"), "2028 and 2027 investment banking", "3.6 minimum"],
             [f"{x(STIF, 'Stifel and KBW')}, {x(MIZ, 'Mizuho')}", "2028 investment banking", "3.5 minimum"],
             [x(DBF, "Deutsche Bank"), "2028 fixed income and currencies", "3.5 minimum"],
             [f"{x(SOL, 'Solomon Partners')}, {x(SANT, 'Santander')}", "2028 investment banking", "3.5 or higher"],
             [x(MS27, "Morgan Stanley"), "2027 investment banking, last cycle", "3.4 minimum"],
             [f"{x(HSBC, 'HSBC')}, {x(HW, 'Harris Williams')}", "2028 investment banking and M&A", "3.2 minimum"],
             [x(UBS, "UBS"), "All US and Canada summer internships", "3.2 or higher"],
             ["<b>Preferred, not required</b>", "", ""],
             [x(CITI, "Citi"), "2028 investment banking", "3.5 preferred"],
             [x(WB, "William Blair"), "2028 leveraged finance", "3.5 preferred, but says it is open to all applicants"],
             [x(BMO, "BMO"), "2028 middle market M&A", "3.4 preferred, plus two finance or accounting classes with a B or better"],
             [f"{x(BARC, 'Barclays')}, {x(TD, 'TD')}", "2028 investment banking", "3.2 \"ideally\" (Barclays), 3.2 preferred (TD)"],
             ["<b>No number printed</b>", "", ""],
             [f"{x(WF, 'Wells Fargo')}, {x(PWP, 'Perella Weinberg')}, {x(RBC, 'RBC')}, {x(HL, 'Houlihan Lokey')}, {x(GUGG, 'Guggenheim')}, {x(JEFF, 'Jefferies')}, {x(PIPER, 'Piper Sandler')}", "2028 investment banking", "General words only, such as strong academics"],
             [x(PJT, "PJT Partners"), "2028 private capital solutions", "No number, but your GPA must be on the resume"]])
         + p("We did not find a printed GPA rule for Goldman Sachs. Rules can differ by office and group inside the same bank, so check your exact posting.")),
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
         card("3.4 to 3.49", ["Morgan Stanley's last posting took 3.4. BMO prefers 3.4. Citi, William Blair, Barclays, TD, HSBC and UBS are all in play.", "Never round 3.47 up to 3.5. Write 3.47. Some forms ask for a transcript."], tag="Close")
         + card("3.2 to 3.39", ["HSBC, UBS and Harris Williams will read you. So will every bank with no printed number.", f"Aim at {a('corporate-banking-internship', 'corporate banking')} too. KeyBank's Denver credit internship for summer 2027 asks for 3.3.", "List your major GPA next to your overall GPA if it is higher. Label both."], tag="Work the middle")
         + card("3.0 to 3.19", [f"Look at Deloitte Corporate Finance, whose investment banking summer analyst role requires 3.0 (3.2 preferred), and {a('wealth-management-internship', 'wealth management')} (Wintrust asks 3.0).", "Boutiques with a small team often care more about whether you can do the work. Email them directly."], tag="Go around")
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
        ("Sources", srcs(FTP, JPM, JPM27, STIF, MIZ, DBF, SOL, SANT, MS27, HSBC, HW, UBS, CITI, WB, BMO, BARC, TD, WF, PWP, RBC, HL, GUGG, JEFF, PIPER, PJT, KEYD, DELCF, WINT, FITCH, KEYR, SCULP,
                         note="Checked in December 2026. Jefferies and Morgan Stanley postings shown here are closed to new applicants; we use them only for the rule. Confirm the number on your own posting.")),
    ],
    faqs=[
        ("Is a 3.4 GPA too low for investment banking?", "No, but it cuts your list. JPMorgan, Stifel, Mizuho and FT Partners print minimums above it. Citi, William Blair, BMO, TD, Barclays, HSBC and UBS do not rule you out at 3.4."),
        ("What GPA does Goldman Sachs require?", "We found no printed minimum on Goldman's student pages in December 2026. That does not mean it is ignored. Treat 3.5 or higher as a safe target and do not read silence as a pass."),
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
    desc="Goldman, JPMorgan and Stifel use HireVue. See how long you get at each bank, eight practice questions with sample answers, and a setup checklist.",
    short="Goldman Sachs, JPMorgan and Stifel all name HireVue as an early interview step. You record answers alone, with no person on the call. JPMorgan's 2028 posting sends the link within 48 hours and gives you seven days. Expect motivation and teamwork questions first. Most banks do not publish the number of questions.",
    lede=["HireVue investment banking questions are mostly the ones you already expect: tell me about yourself, why this bank, a time your team had a problem. What trips people up is the format. You look at a dot, a clock runs, and nobody nods.",
          "UBS and Wells Fargo use recorded interviews too, but their public pages do not say which company runs them. The prep is the same."],
    sections=[
        ("Who uses recorded video, and how long you get",
         tbl(["Firm", "What its page or posting says", "Your clock"], [
             [x(GSP, "Goldman Sachs"), "Recorded HireVue interview if your resume is picked. Then a Superday. Engineers do a technical test first", "Not published for the US"],
             [x(JPM, "JPMorgan"), "HireVue required for the 2028 investment banking posting", "Link within 48 hours, then 7 days"],
             [x(STIF, "Stifel and KBW"), "HireVue first round required. No review until you finish it. Then a Super Day", "Not published. Offers are rolling, so go fast"],
             [x(UBS, "UBS"), "Online tests first. If you pass, you may get a link to record an interview. People make the decisions, not software", "7 days for the tests, no retakes"],
             [x(WFFAQ, "Wells Fargo"), "Some jobs use an \"On-Demand Screen\": you record answers to set questions. A vendor emails you", "In the email. Results usually count for 6 months"],
             [x(BOFAV, "Bank of America"), "Recorded first round, with practice questions before the real ones", "Up to 15 minutes. Logs you out after 30 idle minutes"],
             [x(BLK, "BlackRock"), "Short recorded assessment, one sitting", "5 days. Up to 3 minutes a question, under 15 in total"],
             [x(KKR, "KKR"), "Recorded video, then live interviews", "Not published"],
             [x(SMBC, "SMBC"), "Video interview required for 2028. Not considered until it is in", "Application closes noon ET, December 23, 2026"],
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
             ("6. Walk me through a deal you have followed.", f"Who bought whom, for how much, why, and what you think of the price. Finish with one risk. If you do not have a deal, pick one this week. {a('what-is-mergers-and-acquisitions', 'M&A basics')} covers the reasons companies buy each other."),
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
         card("19, sophomore: this month", [f"Summer 2028 banking is where the links are going now. Stifel closes December 27. Goldman opens January 1. Record your 60-second answers before you apply, because JPMorgan's link comes within 48 hours.", "JPMorgan's sophomore case competition in April also asks for a HireVue within 48 hours of applying."], tag="Busiest")
         + card("20, junior: fewer links, higher stakes", ["Summer 2027 roles still use it. T. Rowe Price's quant internship sends HireVue questions, some with a time limit or limited retakes. Raymond James gives you about three days.", f"When you apply full time next year, expect the same tool again. Save your best takes. {a('finance-internship-interview-questions', 'More interview questions')} are here."], tag="Still open")
         + card("21, senior: check old results", ["Wells Fargo says assessment outcomes usually count for six months. If you did not pass one in the fall, ask or wait before you reapply.", "For full-time jobs, swap class stories for internship stories."], tag="Full time")
         + card("18, first year: practice, not panic", [f"Most freshman programs ask for a short essay or resume. Bain's First Forward used HireVue prompts this fall, and it is closed. Look at {a('finance-insight-programs', 'insight programs')} for what is still open."], tag="Low pressure")
         + card("17, high school senior: nothing to record yet", ["We found no large bank that sends high school students a recorded interview. Film one 60-second \"about me\" on your phone, watch it once, delete it. Do not post it publicly or send videos of yourself to people you do not know."], tag="Skip")),
        ("Banks taking summer 2028 applications", op(cats=("IB",), text="2028", limit=8)),
        ("Sources", srcs(GSP, JPM, JPM27, JPMFAQ, JPMH, STIF, UBS, UBSFAQ, UBST, WFFAQ, BOFAV, BLK, KKR, SMBC, RJP, FTI, KPMGC, BXS, TROW, FIRSTF, JPMB, GSJ, HVG, GS28)),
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
    lede=["Finance certifications for college students are sold hard and asked for rarely. We searched the text of summer 2028 postings from 21 investment banks for \"SIE\" and \"CFA.\" None required either one. One bank, Capstone Partners, called the SIE a plus.",
          "That does not make them useless. A certificate can prove interest when you have little else on the page. It just should not come before grades, a job, or interview practice."],
    sections=[
        ("The certificates, side by side",
         tbl(["Certificate", "Cost", "Who can take it", "Time", "What it is good for"], [
             [x(SIE, "SIE"), "$100", "Age 18 or older. No firm needed", "1 hour 45 minutes. Study time is up to you", "Wealth management, brokerage, sales and trading, operations"],
             [x(BMCB, "Bloomberg Market Concepts (BMC)"), "Free with a school email at many colleges. $249 on your own", "Anyone with access", "8 hours at Bentley and UC Irvine, about 12 at Babson", "First-years with an empty resume. Basic market words"],
             [x(CFAS, "CFA Level I"), "$1,140 early, $1,490 standard", "Exam no more than 23 months before your graduation month", "300+ hours of study on average", "Equity research, asset management"],
             [x(MOS, "Microsoft Excel (MOS)"), "$297 for the US bundle with course, practice test and voucher", "Anyone", "Self-paced", "Office jobs. Banks care if you are fast, not if you are certified"]])
         + p("Prices were checked in December 2026. A valid passport is required for the CFA exam, so check yours before you pay.")),
        ("An honest ranking for recruiters",
         ol("<b>No certificate, but a real internship, club role or job.</b> Still first. Every time.",
            "<b>SIE.</b> Cheap, official and useful on day one at a firm that needs you licensed. Passing it does not make you licensed. For that you need a sponsoring firm and another exam, such as the Series 7. Your pass is good for four years.",
            "<b>CFA Level I.</b> Respected in research and asset management because it is hard. Over ten years, about 41% passed. In investment banking it is a nice line, not a key.",
            "<b>BMC.</b> Fine for a first-year. By junior year it looks thin.",
            "<b>Paid \"investment banking certificates\" from course sellers.</b> None of the 21 banks we searched asked for one. If you learn better from a course, buy it for the skill, not the badge.")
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
             ["18, first year", "BMC over winter break if your school pays. Sit the SIE this summer if you have no internship", "CFA. You are not allowed yet"],
             ["19, sophomore", "SIE if you want wealth, brokerage or trading. Otherwise spend the time on summer 2028 applications, which are open now", "MOS, unless your school gives it free"],
             ["20, junior", "Your interviews test accounting and valuation, so do those first. CFA in May 2027 only if you want research or asset management and can find the hours", "A third beginner certificate"],
             ["21, senior", "SIE now if you are applying to brokers, banks or wealth firms. It shows you can start faster. Level I if research is the goal", f"Waiting for a certificate to start applying. See {a('finance-jobs-without-internship', 'finance jobs without an internship')}"]])),
        ("What is on the SIE, and how to write it on a resume",
         tbl(["SIE section", "Share", "Questions"], [
             ["Capital markets", "16%", "12"], ["Products and their risks", "44%", "33"], ["Trading, accounts and banned activities", "31%", "23"], ["Rules and regulators", "9%", "7"]])
         + p("There are also five extra questions that do not count, and you will not know which. The pass mark is 70. If you fail, the wait to retry drops on January 19, 2027 to 15 days after the first and second tries (it was 30), and 60 days after the third (it was 180).")
         + script_block("Resume lines (examples)", "Securities Industry Essentials (SIE) exam, passed March 2027<br>CFA Level I exam, passed August 2027<br>Bloomberg Market Concepts, completed January 2027")
         + p("Write what you passed and when. Do not write \"licensed\" for the SIE, and do not list an exam you only plan to take unless you are registered with a date.")),
        ("Sources", srcs(SIE, CFAS, CFAE, CFAD, CFAW, BMCB, BMCBAB, BMCBEN, BMCUCI, MOS, CAP, BARC, BMO, CITI, GUGG, HW, HL, HSBC, JEFF, JPM, MIZ, PWP, PIPER, PJT, RBC, SANT, SCOT, SMBC, TD, WF,
                         ("Evercore 2028 Capital Markets Advisory Summer Analyst (closed)", "https://evercore.tal.net/vx/mobile-0/appcentre-ext/brand-4/candidate/so/pm/1/pl/2/opp/3257-2028-Capital-Markets-Advisory-Equity-Capital-Markets-Summer-Analyst-Program-New-York/en-GB"),
                         note="Checked in December 2026. The bank postings are the 21 we searched for certificate rules. Fees change, so confirm before you pay.")),
    ],
    faqs=[
        ("Can I take the SIE without a job?", "Yes. FINRA lets anyone 18 or older sit it, and you do not need a firm. The Series 7 is different: a member firm has to sponsor you for that."),
        ("Can a sophomore take CFA Level I?", "Most cannot yet. If you graduate in May 2029, the 23-month rule makes August 2027 your first window. December 2028 graduates can sit in May 2027."),
        ("Is Bloomberg Market Concepts worth it?", "If your school pays, yes, once, early. It takes about a day or two of real work and teaches the basic words. At $249 of your own money, no."),
        ("Do certifications help you get into investment banking?", "Barely. None of the 21 summer 2028 bank postings we searched required one. GPA, experience, networking and technical answers decide it."),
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
WU = ("WashU Olin MS in Finance, cost", "https://olin.washu.edu/programs/specialized-masters/ms-in-finance/cost-aid-scholarships.php")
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
             [x(WU, "WashU Olin"), "2 semesters", "$81,500 (corporate finance track)", "Not checked", "Not checked"],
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
        ("Sources", srcs(VO, VT, VA, MO, MT, MA_, UO, UT, UA, ND, WU, VILL, PRI, JPM, DBAPP, GUGG, HL)),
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

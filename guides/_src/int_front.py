#!/usr/bin/env python3
"""Internship guides, front office and investing jobs (Dec 22, 2026).

Ten pages: investment banking, private equity, hedge fund, venture capital, consulting,
sales and trading, equity research, quant, restructuring, private credit.

Pay is quoted the way each posting states it, always with its cycle, and the weekly figure is
computed here (salary / 52, hourly x 40). Every date and pay figure has its posting in Sources.
Worked problems are illustrative and are computed below with asserts, not typed in from memory.
Built by career_build.py.
"""
from careerkit import a, card, mail, ol, openings, p, problem, qa, script_block, sources, tbl, ul


# ---------------------------------------------------------------- helpers
def op(*x, **k):
    """Tracker labels use en dashes for date ranges. These pages do not."""
    return openings(*x, **k).replace("\u2013", " to ")


yr = lambda n: f"about ${n / 52:,.0f} a week"                      # annualized salary -> week
yr2 = lambda lo, hi: f"about ${lo / 52:,.0f} to ${hi / 52:,.0f} a week"
hr = lambda n: f"${n * 40:,.0f} for 40 hours"                       # hourly -> 40-hour week
hr2 = lambda lo, hi: f"${lo * 40:,.0f} to ${hi * 40:,.0f} for 40 hours"
mo = lambda n: f"about ${n * 12 / 52:,.0f} a week"                  # monthly -> week
mo2 = lambda lo, hi: f"about ${lo * 12 / 52:,.0f} to ${hi * 12 / 52:,.0f} a week"
PAYHEAD = ["Firm and seat", "Cycle", "Pay as posted", "Per week"]
SAFE = "Under 18? Use a school email, tell a parent or teacher who you are writing to, and keep any meeting on a school call or in a public place."

# ---------------------------------------------------------------- sources used on more than one page
NACE = ("NACE, internships research page", "https://www.naceweb.org/internships")
NACER = ("NACE, 2026 Internship and Co-op Report", "https://www.naceweb.org/research/reports/2026/2026-nace-internship-and-co-op-report-and-dashboard")
FINRA = ("FINRA, Securities Industry Essentials exam", "https://www.finra.org/registration-exams-ce/qualification-exams/securities-industry-essentials-exam")
DISC = ("Citadel, Discover Citadel and Citadel Securities", "https://www.citadel.com/careers/programs-and-events/discover-citadel/")
CAP28 = ("Citadel, Citadel Associate Program summer 2028", "https://www.citadel.com/careers/details/equities-citadel-associate-program-summer-internship-2028/")
CAP27 = ("Citadel, Citadel Associate Program full time 2027", "https://www.citadel.com/careers/details/equities-citadel-associate-program-full-time-program-2027-us/")
LAZ_RX = ("Lazard, 2028 Restructuring and Liability Management summer analyst", "https://icbpjb.fa.ocs.oraclecloud.com/hcmUI/CandidateExperience/en/sites/lazardstudentcareers/job/6757")
JPM28 = ("JPMorgan, 2028 Global Investment Banking summer analyst", "https://jpmc.fa.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1001/job/210816694")
LAZ_MA = ("Lazard, 2028 New York M&amp;A and Restructuring generalist", "https://icbpjb.fa.ocs.oraclecloud.com/hcmUI/CandidateExperience/en/sites/lazardstudentcareers/job/6768")
KKRFAQ = ("KKR, 2028 Summer Analyst Program FAQ", "https://www.kkr.com/content/dam/kkr/careers/student-careers/resources/kkr-2028-summer-analyst-program-faq.pdf")
INSIGHT = ("Insight Partners 2028 posting, Harvard career center", "https://careerservices.fas.harvard.edu/jobs/insight-partners-2028-summer-investment-analyst/")
WAVE = ("General Atlantic, Wavebreak 2027 summer analyst", "https://job-boards.greenhouse.io/generalatlantic/jobs/6274493004")
GALAXY = ("Galaxy, 2027 venture investing internship", "https://job-boards.greenhouse.io/galaxydigitalservices/jobs/6266798004")
GS_ST = ("Goldman Sachs, 2027 Sales and Trading summer analyst", "https://higher.gs.com/roles/155539")
GS28 = ("Goldman Sachs, 2028 Americas summer analyst program", "https://www.goldmansachs.com/careers/students/programs-and-internships/americas/2028-summer-analyst-program")
HLSF = ("Houlihan Lokey, summer 2027 portfolio valuation, San Francisco", "https://hl.wd1.myworkdayjobs.com/en-US/Campus/job/San-Francisco-CA-USA/Summer-2027-Financial-Analyst--Class-of-2028---Portfolio-Valuation-and-Fund-Advisory-Services---Multiple-Locations_R2915")
FIDAM = ("Fidelity, asset management student programs", "https://jobs.fidelity.com/en/students/asset-management/")
PIPER_RX = ("Piper Sandler 2027 Restructuring summer analyst, job board copy", "https://cclerock.com/apply/job/campus-recruiting-2027-investment-banking-summer-analyst-restructuring-at-piper-sandler-new-york-ny-cDkySWh3b2dvdWtDcGtCR2RXajFLYTBaL1E9PQ==")

# ---------------------------------------------------------------- worked problems, computed
# 1. Accretion
_ni, _sh, _px, _price, _tni = 200, 100, 40, 600, 40
EPS0 = _ni / _sh
NEWSH = _price / _px
EPS_STOCK = (_ni + _tni) / (_sh + NEWSH)
INT_AT = _price * .08 * (1 - .25)
EPS_DEBT = (_ni + _tni - INT_AT) / _sh
assert round(EPS_STOCK, 2) == 2.09 and round(EPS_DEBT, 2) == 2.04 and round(EPS_STOCK / EPS0 - 1, 3) == .043
# 2. Paper LBO
ENTRY, DEBT0 = 9 * 40, 5 * 40
EQ0 = ENTRY - DEBT0
FCF = 46 - DEBT0 * .08 - 15
DEBT5 = DEBT0 - 5 * FCF
EQ5 = 9 * 52 - DEBT5
MOIC, IRR = EQ5 / EQ0, (EQ5 / EQ0) ** .2 - 1
EQ5B = 8 * 52 - DEBT5
MOICB, IRRB = EQ5B / EQ0, (EQ5B / EQ0) ** .2 - 1
assert (ENTRY, EQ0, FCF, DEBT5, EQ5) == (360, 160, 15, 125, 343) and round(MOIC, 1) == 2.1 and round(IRR * 100, 1) == 16.5
assert round(IRRB * 100, 1) == 12.7 and EQ5 - EQ0 == 12 * 9 + 75
# 3. Stock pitch
BEAR, BASE, BULL = 3.5 * 12, 4.0 * 15, 4.4 * 17
EVP = .25 * BEAR + .5 * BASE + .25 * BULL
assert round(EVP, 1) == 59.2 and round((BASE - 50) / (50 - BEAR), 2) == 1.25
# 4. VC ownership
OWN0 = 4 / (16 + 4)
OWN1 = OWN0 * .8 * .8
VCP = OWN1 * 250
assert round(OWN1, 3) == .128 and round(VCP) == 32 and round((VCP / 4) ** (1 / 6) - 1, 2) == .41 and round(40 / OWN1, 1) == 312.5 and round(100 / OWN1) == 781
# 5. Gym case
R0, R1 = 20 * 2000 * 50 * 12, 20 * 1900 * 50 * 12
assert (R0, R1, R0 - 18_000_000, R1 - 18_600_000) == (24_000_000, 22_800_000, 6_000_000, 4_200_000)
NEEDMEM = 24_600_000 / (20 * 12 * 54)
assert round(1_800_000 / (20 * 1900 * 12), 2) == 3.95 and int(NEEDMEM) == 1898
# 6. DV01
DV = 25e6 * 8 * .0001
HEDGE = DV / (1.9 * .0001)
assert abs(DV - 20_000) < .01 and round(HEDGE / 1e6) == 105 and round(DV * 7 - DV * 3) == 80_000
# 7. EPS build
EB = lambda m: (2160 * m - 20) * .76 / 100
assert round(EB(.155), 2) == 2.39 and round(EB(.15), 2) == 2.31 and round(EB(.155) / 2.25 - 1, 3) == .063 and round(EB(.155) * 18 / 36 - 1, 3) == .196


# 8. Market making against someone who may have peeked at one die
def fair(offer):
    know = [d for d in range(1, 7) if d + 7 > offer]
    pi, pu = .5 * len(know) / 6, .5 * .5
    return pi / (pi + pu), (pi * (sum(know) / len(know) + 7) + pu * 10.5) / (pi + pu)


assert tuple(round(x, 3) for x in fair(11)) == (.4, 11.3) and tuple(round(x, 3) for x in fair(12)) == (.25, 11.125)


# 9. Waterfall
def fall(ev, claims=(60, 300, 150, 200)):
    out = []
    for c in claims:
        x = min(ev, c)
        out.append((x, x / c))
        ev -= x
    return out


assert [round(x[0]) for x in fall(500)] == [60, 300, 140, 0] and [round(x[0]) for x in fall(600)] == [60, 300, 150, 90]
# 10. Credit check
COVER = 4 + 3 + 13.5 + 1.35                    # EBITDA that just pays equipment, taxes, interest, repayment
assert round(COVER, 2) == 21.85 and round((1 - COVER / 30) * 100) == 27 and round(135 / 5.5, 1) == 24.5 and round((1 - 135 / 5.5 / 30) * 100) == 18
assert 135 / 24 == 5.625 and 135 / 30 == 4.5 and round(30 / 13.5, 1) == 2.2 and round(23 / 14.85, 2) == 1.55 and 135 / 6 == 22.5 and round(1 - 13.5 / 30, 2) == .55 and round(1 - 135 / 300, 2) == .55

GUIDES = [
    # ================================================================ 1. INVESTMENT BANKING
    dict(
        slug="investment-banking-internship", parent="finance-internships",
        h1="Investment banking internship: pay, timing and how to get one",
        title="Investment Banking Internship 2027: Pay and Dates | M&A Prep",
        desc="Investment banking internships pay about $2,115 to $2,308 a week. See real postings, what is still open for summer 2027, and the summer 2028 deadlines.",
        short="An investment banking internship is a 9 to 10 week paid summer job, usually after junior year. Most large-bank postings list $110,000 to $120,000 annualized, about $2,115 to $2,308 a week. Most summer 2027 seats are filled, so juniors should target boutiques and regional offices. Sophomores should be applying for summer 2028 this month.",
        lede=["The hard part of an investment banking internship is not the interview. It is the calendar. Banks fill the summer after junior year about 16 months ahead, so a student who starts looking in junior spring has missed most of it.",
              "This page shows what the job pays in real postings, what is still open for summer 2027 as of January 2, 2027, and which summer 2028 deadlines land between now and February 1."],
        sections=[
            ("The job in one table", tbl(["Question", "Answer"], [
                ["How long", "9 to 10 weeks. JPMorgan's 2028 program is nine, Citi's is ten"],
                ["When", "The summer between junior and senior year, for the main program"],
                ["GPA in postings", "3.6 minimum at JPMorgan (2028), 3.4 minimum at Morgan Stanley (2027), 3.5 preferred at Citi (2028)"],
                ["First step after you apply", "Often a recorded video interview. JPMorgan gives you 7 days to finish it once invited"],
                ["Last step", f"A round of back-to-back interviews. See the {a('superday-guide', 'superday guide')}"]])),
            ("What investment banking interns are paid", tbl(PAYHEAD, [
                ["Evercore, New York", "Summer 2028", "$120,000 annualized", yr(120000)],
                ["Lazard, New York", "Summer 2028", "$120,000 annualized", yr(120000)],
                ["JPMorgan, New York and six more US cities", "Summer 2028", "$110,000 annualized", yr(110000)],
                ["Citi, New York", "Summer 2028", "$110,000 annualized", yr(110000)],
                ["Wells Fargo, New York and Charlotte", "Summer 2028", "$2,115 a week", "$2,115"],
                ["Houlihan Lokey, Atlanta", "Summer 2027", "$110,000 annualized", yr(110000)],
                ["KeyBanc Capital Markets, Charlotte", "Summer 2027", "$1,730 a week, plus $2,000 at signing", "$1,730"],
                ["Morgan Stanley, US", "Summer 2027", "$52.89 an hour", hr(52.89)],
                ["Deloitte Corporate Finance, Charlotte, Chicago, Dallas", "2029 graduates", "$25 an hour", hr(25)],
                ["Regiment Securities, Chicago", "Summer 2027, now closed", "$17.05 an hour", hr(17.05)],
                ["Greenberg Advisors, Rockville MD", "Spring, summer, fall 2027", "$16 an hour, after about 6 unpaid training weeks", hr(16)]])
             + p(f"Annualized means the yearly rate, paid only for the weeks you work. Ten weeks at $110,000 is about ${110000 / 52 * 10:,.0f} before tax. For comparison, NACE puts the average for all bachelor's-level interns at $23.35 an hour. More detail is in {a('investment-banking-internship-salary', 'IB internship salary')}.")),
            ("What an investment banking intern does all day",
             p("An example day, not a schedule from any one bank:")
             + tbl(["Part of the day", "What you are doing"], [
                 ["Morning", "Fix comments that came in overnight. Pull financials and update a comparable companies sheet"],
                 ["Afternoon", "Sit in on a call, take notes, start pages for a pitch book"],
                 ["Evening", "Seniors mark up your pages. Much of the real work happens now"],
                 ["Before you leave", "Check every number against its source and send a clean version"]])
             + p(f"Training comes first: about a week and a half at Citi. After that, {a('what-do-investment-banking-analysts-do', 'the work looks like an analyst job')} with smaller pieces and more checking.")),
            ("Juniors: what is left for summer 2027",
             p("Large banks filled this class long ago. Morgan Stanley's 2027 window ran January 1 to February 15, 2026. But late seats are real. These were still up on the firms' own job sites on January 2, 2027:")
             + tbl(["Seat", "Date", "Who it fits"], [
                 ["KeyBanc Capital Markets, technology banking, Charlotte", "Job site shows January 4, 2027 as the end date. Apply by January 3", "Graduating by May 2028. 3.5 GPA minimum. No visa sponsorship"],
                 ["<a href=\"https://jobs.scotiabank.com/job/Houston-2027-Investment-Banking-Summer-Analyst%2C-Energy-TX-78234/609157917/\" rel=\"noopener\">Scotiabank, energy banking</a>, Houston", "No close date shown", "Graduating December 2027 to July 2028. $110,000 annualized, about $2,115 a week. A real deal team at a large bank, so send it first"],
                 ["Houlihan Lokey, business services banking, Atlanta", "No close date shown", "Class of 2028"],
                 ["FT Partners, special executions group, New York", "Posted December 7, 2026. No close date shown", "Graduating December 2027 to June 2028, with SQL or Python"],
                 ["Mizuho, global transaction banking, New York", "Ends January 15, 2027", "Spring 2028 graduates, 3.5 GPA minimum. $35 an hour. Corporate clients, not M&amp;A"],
                 ["Houlihan Lokey, portfolio valuation, San Francisco", "No close date shown", "Graduating December 2027 to June 2028. Valuation, not deals. $70,000 to $100,000 annualized"]])
             + p("More from our tracker:")
             + op(("IB",), text="2027", limit=8)
             + p("Rows marked \"Oct 9 check\" are the oldest. Confirm those on the bank's site before you spend an hour on them.")),
            ("Sophomores: summer 2028 deadlines coming up", tbl(["Bank", "Date to know", "Note"], [
                ["JPMorgan", "<b>Last day January 3, 2027</b>", "New York, Boston, Chicago, Houston, Dallas, San Francisco and Los Angeles. One application only"],
                ["Moelis, William Blair", "<b>Close January 3, 2027</b>", "Moelis wants one location only"],
                ["Perella Weinberg", "Closes January 5, 2027", "Chicago posting. You interview for one program only"],
                ["Capstone Partners", "Ends January 6, 2027", "Class of 2029. $30 an hour. Part of Huntington"],
                ["Lazard", "<b>Last day January 14, 2027</b>", "New York generalist, M&amp;A and restructuring"],
                ["Wells Fargo", "Closes January 24, 2027", "May close early if volume is high"],
                ["Citi", "Closes February 1, 2027", "One application covers all New York IB groups"],
                ["Goldman Sachs", "Open since January 1, 2027, for select businesses", "Up to four applications. New York, Chicago, Houston and Dallas banking posts are up"],
                ["PJT, Guggenheim, LionTree", "Open January 2, 2027. No close date shown", "New York. PJT lists $120,000 annualized, Guggenheim $110,000"],
                ["Baird", "Was due to open in late December, for two weeks", "Check its site today"],
                ["Already closed", "Evercore, November 15, 2026", "It shows how early this starts"]])),
            ("Investment banking at 17, 18, 19, 20 and 21", tbl(["You are", "Honest status", "Do this week"], [
                ["<b>20, junior</b> (2028 grad)", "Big banks are done. Boutiques, regional offices and corporate banking are not", "Apply to every live row above that fits. Then write ten short emails to banks with fewer than 50 people near your school or home"],
                ["<b>21, senior</b> (2027 grad)", "You are applying for a job now, not a summer", f"Go to the full-time table below and read {a('full-time-investment-banking-recruiting', 'full-time IB recruiting')}"],
                ["<b>19, sophomore</b> (2029 grad)", "This is your main season. It ends by spring", "Do the January 3 banks first, then Lazard, Wells Fargo and Goldman. Ask one upperclassman for a mock interview"],
                ["<b>18, freshman</b> (2030 grad)", "One big program takes you: JPMorgan's 2028 Sophomore Analyst Program, Latin America team, New York", f"Fluent in Spanish or Portuguese, 3.6 GPA, graduating December 2029 to June 2030? Apply by January 15, 2027. Everyone else: learn accounting, join the finance club, and aim for a {a('finance-internships-for-freshmen', 'small local summer role')}"],
                ["<b>17, high school senior</b>", "No bank internship is realistic. That is fine", f"Do a free Forage banking simulation (Bank of America's takes 4 to 5 hours) and read {a('investment-banking-for-high-school-students', 'IB for high school students')}"]])),
            ("A technical question worth practicing",
             problem("Is this deal accretive?", "Example. Buyer: 100M shares at $40, net income $200M. Target: net income $40M, bought for $600M. Compare paying all stock with paying all debt at 8% interest and a 25% tax rate. Ignore synergies.",
                     [("Buyer EPS today", "$200M ÷ 100M", f"${EPS0:.2f}"),
                      ("All stock: new shares", "$600M ÷ $40", f"{NEWSH:.0f}M"),
                      ("All stock: new EPS", "$240M ÷ 115M", f"<b>${EPS_STOCK:.2f}, up {(EPS_STOCK / EPS0 - 1) * 100:.1f}%</b>"),
                      ("All debt: after-tax interest", "$600M × 8% × 75%", f"${INT_AT:.0f}M"),
                      ("All debt: new EPS", "($240M − $36M) ÷ 100M", f"<b>${EPS_DEBT:.2f}, up {(EPS_DEBT / EPS0 - 1) * 100:.1f}%</b>")],
                     f"Both work, and stock wins, which surprises people. The buyer trades at 20x earnings, so its stock costs 1 ÷ 20 = 5%. Debt costs 6% after tax. The target earns $40M on $600M, or 6.7%. Anything cheaper than 6.7% is accretive. More in {a('merger-model-accretion-dilution', 'accretion and dilution')}.")),
            ("The email that gets small banks to answer",
             mail("Junior at [school], summer 2027", "Hi [first name],\nI'm a junior at [school] studying [major]. I saw your team advised on the sale of [company], and I liked that the buyer was [one specific detail].\nI'm looking for a summer 2027 internship and would take any size of role. I can already build a comps sheet and a basic three-statement model, and I'm happy to send one.\nCould I ask you two questions on a 10-minute call next week?\n[Name, phone]")
             + p(f"Send it to a person, not to info@. More versions are in {a('cold-email-investment-banking', 'cold emails for IB')}. {SAFE}")),
            ("The offer, and seniors without one",
             p("NACE's 2026 report covers all industries, not just banks. Employers made offers to 71.8% of interns, and 63.1% of interns became full-time hires. The banks here do not publish their own rate. No offer is not the end. We checked these class of 2027 analyst jobs on January 2, 2027:")
             + tbl(["Full-time seat, 2027 start", "Status", "Base"], [
                 ["Moelis, private capital advisory, New York", "Our tracker shows a January 5, 2027 deadline", "$110,000"],
                 ["Mizuho | Greenhill, M&amp;A analyst, New York", "Open. Posted December 8, 2026", "$110,000"],
                 ["Guggenheim, financial sponsors, New York", "Open. Posted December 14, 2026", "$110,000"],
                 ["Citi, investment banking, Houston", "Open. Posted November 27, 2026", "$110,000"],
                 ["Goldman Sachs New Analyst Program", "\"Select businesses\" open", "Not on that page"]])
             + p(f"After two years, analysts move to private equity, credit, hedge funds or a company. See {a('investment-banking-exit-opportunities', 'IB exit opportunities')}.")),
            ("Sources", sources(
                ("Citi, 2028 New York IB summer analyst", "https://jobs.citi.com/job/new-york/banking-investment-banking-summer-analyst-new-york-us-2028/287/104042601824", "dates, pay, GPA, training"),
                ("Wells Fargo, 2028 IB summer internship", "https://www.wellsfargojobs.com/en/jobs/r-588577/2028-investment-banking-summer-internship-early-careers/", "weekly pay, January 24 end date"),
                (*JPM28, "nine weeks, pay, GPA, video interview, January 3 end"),
                ("JPMorgan, 2028 Sophomore Analyst Program, Latin America Advisory", "https://jpmc.fa.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1001/job/210815231", "January 15 end, languages, graduation dates"),
                ("Evercore, 2028 summer analyst", "https://evercore.tal.net/vx/mobile-0/appcentre-ext/brand-4/candidate/so/pm/1/pl/2/opp/3257-2028-Capital-Markets-Advisory-Equity-Capital-Markets-Summer-Analyst-Program-New-York/en-GB", "pay, closing date"),
                (*LAZ_MA, "pay, last day January 14"),
                ("Morgan Stanley 2027 IB summer analyst, AnitaB job board copy", "https://jobs.anitab.org/companies/morgan-stanley/jobs/64372993-2027-investment-banking-summer-analyst-program-united-states", "window, GPA, pay"),
                ("Houlihan Lokey, 2027 summer financial analyst, Atlanta", "https://hl.wd1.myworkdayjobs.com/en-US/Campus/job/XMLNAME-2027-Investment-Banking-Summer-Financial-Analyst--Class-of-2028----Atlanta-Business-Services_R2863"),
                ("Scotiabank, 2027 investment banking summer analyst, energy, Houston", "https://jobs.scotiabank.com/job/Houston-2027-Investment-Banking-Summer-Analyst%2C-Energy-TX-78234/609157917/", "pay and graduation dates"),
                ("KeyBanc Capital Markets, 2027 summer analyst, Charlotte", "https://keybank.wd5.myworkdayjobs.com/en-US/External_Career_Site/job/Charlotte-NC/XMLNAME-2027-KBCM-Investment-Banking-Summer-Analyst---Charlotte--NC_R-37713", "pay, GPA, end date"),
                ("FT Partners, 2027 Special Executions Group", "https://job-boards.greenhouse.io/financialtechnologypartners/jobs/8975523002"),
                ("Mizuho, 2027 Global Transaction Banking summer analyst", "https://mizuho.wd1.myworkdayjobs.com/en-US/Mizuho_Confidential/job/XMLNAME-2027-Banking-Summer-Analyst--NY----Global-Transaction-Banking_R7632", "pay, GPA, January 15 end date"),
                HLSF,
                ("Capstone Partners, summer 2028 internship", "https://huntington.wd12.myworkdayjobs.com/en-US/HNBcareers/job/Boston-MA/Capstone-Partners---Summer-Internship-2028_R0078049", "pay, January 6 end date"),
                ("PJT, 2028 Strategic Advisory", "https://pjtpartners.wd1.myworkdayjobs.com/en-US/Students/job/XMLNAME-2028-Summer-Analyst---Strategic-Advisory--New-York-_R0003627"),
                ("Guggenheim, 2028 New York generalist", "https://guggenheim.wd1.myworkdayjobs.com/en-US/Guggenheim_Careers_Campus/job/XMLNAME-2028-Guggenheim-Securities-Investment-Banking-Summer-Analyst---New-York-Generalist-Program_14974"),
                ("LionTree, 2028 US Advisory", "https://job-boards.greenhouse.io/liontree/jobs/5250586007"),
                ("Regiment Securities, summer 2027 internship", "https://www.regimentsecurities.com/careers/summer-internship-2027"),
                ("Greenberg Advisors, internship posting", "https://greenberg-advisors.com/wp-content/uploads/2026/10/GA-Investment-Banking-Internship_10-19-26.pdf"),
                ("Deloitte Corporate Finance, IB summer analyst", "https://apply.deloitte.com/en_US/careers/JobDetail/Consultative-Offerings-Investment-Banking-Summer-Analyst-Corporate-Finance/364072"),
                (*GS28, "open since January 1, select businesses"), ("Goldman Sachs, 2028 investment banking, New York", "https://higher.gs.com/roles/189903"), ("Goldman Sachs, student job search", "https://higher.gs.com/campus", "cities"),
                ("Goldman Sachs, how to prepare", "https://www.goldmansachs.com/careers/students/prepare", "four-application limit"),
                ("Capstack, IB in Chicago (read on the banks' pages December 11, 2026)", "https://capstackcareers.com/library/investment-banking-in-chicago", "Moelis, William Blair, Perella and Baird dates"),
                (*NACE, "average intern wage, conversion rate"), (*NACER, "offer rate"),
                ("Olsen Palmer, student analyst posting", "https://www.internships.com/posting/investment-banking-student-analyst-spring-semester-internship-olsen-palmer-llc-1105693735", "sophomores through seniors"),
                ("MACA Advisors summer analyst, Built In copy", "https://builtin.com/job/investment-banking-summer-analyst/13684166"),
                ("Forage, Bank of America IB simulation", "https://www.theforage.com/simulations/bank-of-america/investment-banking-bwp7"),
                ("Mizuho | Greenhill, 2027 M&amp;A analyst", "https://mizuho.wd1.myworkdayjobs.com/en-US/Mizuho_Confidential/job/XMLNAME-2027-M-A-Analyst---New-York_R7457"),
                ("Guggenheim, 2027 financial sponsors analyst", "https://guggenheim.wd1.myworkdayjobs.com/en-US/Guggenheim_Careers_Campus/job/XMLNAME-2027-Guggenheim-Securities-Investment-Banking-Analyst---New-York-Financial-Sponsors-Advisory---FSA--_15015"),
                ("Citi, 2027 full-time IB analyst, Houston", "https://citi.wd5.myworkdayjobs.com/en-US/2/job/Houston-Texas-United-States/Banking---Investment-Banking--Full-Time-Analyst--Houston---US-2027_26978694"),
                ("Moelis 2027 analyst, Sifter copy", "https://sifter.finance/jobs/role/moelis-and-company-2027-analyst-investment-banking-private-capital-advisory-gp-led-new-yo-696e97ba"),
                ("Goldman Sachs, New Analyst Program", "https://www.goldmansachs.com/careers/students/programs-and-internships/americas/new-analyst-program"))),
        ],
        faqs=[
            ("How much do investment banking interns make?", "Most large-bank postings for summer 2027 and 2028 list $110,000 to $120,000 annualized, about $2,115 to $2,308 a week. Small boutiques can pay far less: two we checked list $16 and $17.05 an hour."),
            ("What GPA do you need for an investment banking internship?", "Postings we checked ask for 3.4 to 3.6, and Citi says 3.5 preferred. Below that, smaller banks and a warm introduction matter more than another online application."),
            ("Can sophomores get investment banking internships?", "The main program is for the summer after junior year, but you apply as a sophomore. For the summer after sophomore year, look at boutiques. Olsen Palmer in Washington, DC and Regiment in Chicago both took sophomores this cycle, though those postings have closed."),
            ("Are there remote investment banking internships?", "A few, at small firms. MACA Advisors posted a remote or hybrid one in December 2026 for Spanish speakers, and calls it an educational program without stating pay. Ask about pay and real deal work before you say yes."),
            ("Where are IB internships besides New York?", "Current seats include Chicago, Charlotte, Houston, Atlanta, San Francisco and McLean, Virginia. Have a local reason to be there and say it early."),
        ],
        related=["investment-banking-recruiting-timeline", "investment-banking-interview-questions", "investment-banking-resume", "how-to-network-for-investment-banking", "restructuring-internship", "corporate-banking-internship", "sophomore-finance-internships", "how-to-get-a-return-offer"],
        cta=("Get told the day a new IB internship opens, and practice the technicals while you wait. Free.", "See open IB internships", "#recruit"),
    ),

    # ================================================================ 2. PRIVATE EQUITY
    dict(
        slug="private-equity-internship", parent="what-is-private-equity",
        h1="Private equity internship: who hires undergrads, pay and dates",
        title="Private Equity Internship: Pay, Dates, Who Hires | M&A Prep",
        desc="Which private equity firms take undergraduate interns, what they pay for 2027 and 2028, when applications open, and a paper LBO to practice before you apply.",
        short="A private equity internship is a 10-week summer seat on a team that buys companies. Few firms offer one to undergraduates. Recent postings pay $2,100 a week at Bain Capital (summer 2028) and $115,000 annualized at Audax (about $2,212 a week). KKR's page gives January 2, 2027 as the day summer 2028 applications open.",
        lede=["Most private equity firms do not want interns. They want bankers with two years of training. So the private equity internship market is small: a few giant firms, some mid-sized ones, and a long tail of tiny firms that may take a student who asks well.",
              "Here is who really posts seats, what they pay, and what to do if you are a junior who missed the big ones."],
        sections=[
            ("PE internships at a glance", tbl(["", "Large and mid-sized firms", "Small firms"], [
                ["Examples", "KKR, Blackstone, Bain Capital, Audax, Charlesbank", "Argosy, Graham Partners, local buyout firms, search funds"],
                ["When they hire", "12 to 18 months ahead", "Fall through spring for the same year"],
                ["What they test", "LBO math, a case study, fit", "Can you write, model a little, and be trusted with a list"]])),
            ("Pay in recent private equity postings", tbl(PAYHEAD, [
                ["Bain Capital, Path into Private Equity, Boston", "Summer 2028", "$2,100 a week", "$2,100"],
                ["Audax Private Equity, Boston and San Francisco", "Summer 2028, closed Dec 21, 2026", "$115,000 annualized", yr(115000)],
                ["Insight Partners, New York (growth)", "Summer 2028", "$110,000 annualized", yr(110000)],
                ["General Atlantic Wavebreak, New York (secondaries)", "Summer 2027, now closed", "$4,580 per pay period", "Posting does not define the period. If two weeks, $2,290"],
                ["Schroders Capital, New York (buyout fund team)", "2027, closed Dec 12, 2026", "$32 an hour", hr(32)],
                ["Henderson Park, Charleston (real estate PE)", "Summer 2027, closed Nov 20, 2026", "$16,000 for 10 weeks", "$1,600"]])
             + p("Graham Partners, Argosy and Ardian do not state intern pay in the postings we read. Watch out for corporate seats at famous names: KKR's 2027 Human Capital internship pays $35 an hour, and it is an HR job.")),
            ("What the ten weeks look like",
             p("Graham Partners, near Philadelphia, publishes more detail than most, so it is a good map of a mid-market summer:")
             + tbl(["Piece", "What the firm lists"], [
                 ["Modeling school", "About 35 hours with an outside training company"],
                 ["Accounting", "About 20 hours with a university professor"],
                 ["Talks", "About 30 hours with partners, portfolio company CEOs and lenders"],
                 ["Live deals", "Building LBO models that support a real investment decision"],
                 ["Your own project", "Find and present a new area the firm could invest in"]])
             + p("At a tiny firm, expect less teaching and more sourcing: lists of companies, calls to owners, and one-page summaries. That is still real experience.")),
            ("When to apply", tbl(["Firm", "Window", "For"], [
                ["Bain Capital, Path into PE", "Posted in the fall. Still up January 2, 2027", "Current sophomores, summer 2028"],
                ["KKR", "Page gives January 2, 2027 as opening day. Rolling interviews, three applications max", "Graduating December 2028 to June 2029"],
                ["Blackstone", "Roles go up as early as January through March", "College juniors for the following year's program, per its site"],
                ["Goldman Sachs, Alternatives Investing, New York", "Open since January 1, 2027. $90,000 to $110,000 annualized", "Summer 2028"],
                ["Roark Capital, Atlanta", "Posted November 13, 2026. No close date shown", "Summer 2028"],
                ["Insight Partners", "Open until May 21, 2027. Superdays start in January", "Graduating December 2028 to June 2029"],
                ["Ardian, New York and San Francisco (secondaries)", "Up January 2, 2027. No close date shown", "Graduating December 2027 to June 2028, summer 2027"],
                ["Audax Private Equity", "Closed December 21, 2026", "Summer 2028"],
                ["Graham Partners", "Closed December 17, 2026", "Class of 2028, summer 2027"]])
             + p("Rolling means early wins. Insight says it will run one or two superdays a month until the class is full, so the May date is not a plan.")),
            ("Open and upcoming right now", op(("Buy side",), firm=r"Riverside|Charlesbank|KKR|Blackstone|Bain Capital|Roark|General Atlantic|Adams Street|Graham Partners|Alpine|Stellex|Advent|K1|LLR", limit=9)),
            ("Your move, oldest first",
             card("Senior, 21: the analyst job without the internship", ["Some firms skip interns completely. Warburg Pincus says it offers no internships. Its class of 2027 analyst job listed a $125,000 base.", "By now, look at small funds, teams that invest in other funds, and companies that buy other companies.", f"The common path is still {a('private-equity-vs-investment-banking', 'banking first')}, then PE in two years."], tag="Class of 2027")
             + card("Junior, 20: summer 2027 is a small-firm hunt", ["Apply to Ardian's summer 2027 seats in New York and San Francisco, and to the 2027 rows in the tracker above.", "Argosy, near Philadelphia, has a page asking class of 2028 students to email a resume. It was still up January 2 and lists no deadline.", f"Widen the net to {a('search-fund-internship', 'search funds')} and {a('private-credit-internship', 'private credit')}. The skills carry over."], tag="Class of 2028")
             + card("Sophomore, 19: this is the year", ["Bain Capital's program takes only current sophomores.", "Check KKR's page today. Pick your three applications before you start the first one.", "Learn the paper LBO below until you can do it out loud."], tag="Class of 2029")
             + card("Freshman, 18: get one real business job", ["Bookkeeping, a family business, or a local company's finance desk beats a fake title.", "Pick one industry and learn who owns the companies in it."], tag="Class of 2030")
             + card("High school senior, 17: nothing yet", ["No PE firm we checked takes high school interns. Learn how a business makes money first.", f"Start with {a('what-is-an-lbo', 'what an LBO is')}. It is the one idea the whole job rests on."], tag="College 2031")),
            ("Paper LBO: practice this before any PE interview",
             problem("Do it in five minutes, no calculator", "Example. You buy a company with $40M of EBITDA at 9x, using 5x of debt at 8% interest. EBITDA averages $46M over five years and ends at $52M. Taxes, equipment and working capital use $15M a year. You sell at 9x after five years.",
                     [("Price", "$40M × 9", f"${ENTRY}M"), ("Debt and equity in", "$40M × 5 = $200M debt", f"${EQ0}M equity"),
                      ("Cash to pay debt, per year", "$46M − $16M interest − $15M", f"${FCF:.0f}M"), ("Debt after five years", "$200M − $75M", f"${DEBT5:.0f}M"),
                      ("Exit equity", "$52M × 9 − $125M", f"${EQ5:.0f}M"), ("<b>Return</b>", "$343M ÷ $160M", f"<b>{MOIC:.1f}x, about {IRR * 100:.1f}% a year</b>")],
                     f"Then split the $183M gain: $108M from higher EBITDA ($12M × 9) and $75M from paying down debt. If the exit multiple slips to 8x, the return drops to {MOICB:.1f}x and about {IRRB * 100:.1f}%. Say that before you are asked. More in {a('paper-lbo-practice-problems', 'paper LBO practice')}.")
             + p("Interest is held flat at $16M to keep it doable by hand. Say so out loud.")),
            ("How to ask a small firm",
             script_block("Say this on the call", "\"I know you may not have a formal program. I'd like to spend the summer helping you source. I picked commercial landscaping in Ohio, built a list of 60 owner-run companies, and called four of them. Can I send you the list?\"")
             + p(f"Change the industry and make the list true. Doing a slice of the job first is good proof you want it. {SAFE}")),
            ("From intern to investor",
             p(f"Bain Capital says its sophomore program can lead to a full-time offer for July 2029, and its 2027 analyst class was posted at a $110,000 base. Graham Partners says top interns may get offers. Many PE interns still choose a bank first because it is broader training. Compare in {a('private-equity-salary', 'PE salary')} and the {a('private-equity-recruiting-timeline', 'PE recruiting timeline')}.")),
            ("Sources", sources(
                ("Bain Capital, 2028 Path into Private Equity", "https://baincapital.wd1.myworkdayjobs.com/en-US/External_Public/job/XMLNAME-2028-Summer-Analyst--Path-into-Private-Equity_REQ_108451-1", "pay, sophomores only, full-time path"),
                ("Audax Private Equity, 2028 summer analyst", "https://job-boards.greenhouse.io/audaxprivateequity/jobs/4762177005", "pay, December 21 deadline"),
                (*INSIGHT, "pay, May 21 deadline, superdays"), (*WAVE, "pay per period"), (*KKRFAQ, "January 2 opening, three-application limit"),
                ("Goldman Sachs, 2028 Alternatives Investing, New York", "https://higher.gs.com/roles/189899"),
                ("Roark Capital, 2028 summer analyst", "https://job-boards.greenhouse.io/roarkcapitalgroup/jobs/5442468008"),
                ("KKR, 2027 Human Capital summer analyst", "https://www.kkr.com/careers/student-careers/student-career-opportunities/post?gh_jid=6149022004", "$35 an hour"),
                ("Blackstone, students page", "https://www.blackstone.com/careers/students/", "January through March postings"),
                ("Graham Partners, 2027 summer analyst", "https://ats.rippling.com/graham-partners/jobs/aae8c2c3-defc-40f2-a2cb-fdade9ecfd4a", "training hours, offers"),
                ("Graham Partners on Handshake", "https://app.joinhandshake.com/public/jobs/11989062", "December 17 deadline"),
                ("Argosy, 2027 summer analyst program", "https://argosycapital.com/careers/2027-summer-analysts/"),
                ("Ardian, summer 2027 secondaries intern", "https://ardian.wd103.myworkdayjobs.com/en-US/ArdianCareers/job/Secondaries---Primaries-Intern---Summer-2027-I-New-York_JR1001760"),
                ("Ardian, summer 2027 secondaries intern, San Francisco", "https://ardian.wd103.myworkdayjobs.com/en-US/ArdianCareers/job/San-Francisco/Secondaries---Primaries-Intern---Summer-2027---SF_JR1001962"),
                ("Schroders 2027 PE intern, Arcadia University", "https://careerlaunchpad.arcadia.edu/jobs/schroder-investment-management-north-america-inc-2027-private-equity-intern-part-time-on-site-in-nyc/"),
                ("Henderson Park, investment summer analyst", "https://hendersonpark.com/careers/investment-summer-analyst/"),
                ("Warburg Pincus 2027 analyst program, InforCapital copy", "https://inforcapital.com/jobs/warburg-pincus-2027-us-analyst-program-full-time/", "no internships, $125,000"),
                ("Bain Capital 2027 analyst program, LinkedIn", "https://www.linkedin.com/jobs/view/2027-north-america-private-equity-analyst-associate-program-at-bain-capital-4432946674", "$110,000 base"),
                ("Greymont Advisors, analyst program", "https://greymontadvisors.com/analyst-program", "remote sourcing internship"))),
        ],
        faqs=[
            ("Can you get a private equity internship as a sophomore?", "You apply as a sophomore for the summer after junior year. Bain Capital's Path into Private Equity takes only current sophomores, and KKR's page gives January 2, 2027 as opening day for the same class. For this coming summer, small firms are the realistic target."),
            ("How much do private equity interns make?", "Recent postings run from $32 an hour at Schroders (2027) to $115,000 annualized at Audax (summer 2028), which is about $2,212 a week. Small firms often pay hourly and may not post a number."),
            ("What GPA do private equity firms want?", "Many postings just say strong academics. Graham Partners states 3.6 or higher for summer 2027. A specific deal idea can carry a slightly lower number at a small firm."),
            ("Are there remote private equity internships?", "Some, mostly sourcing. Greymont Advisors ran a 14-week remote one for spring 2027, paid in academic credit plus a bonus rather than hourly. That cohort is full. Be careful with unpaid remote roles that never name a deal."),
            ("Do I need banking experience first?", "Not for the intern programs above. Two years in banking first is still the usual way into full-time PE."),
        ],
        related=["private-equity-interview-questions", "why-private-equity-answer", "irr-moic-cheat-sheet", "lbo-interview-questions", "venture-capital-internship", "private-credit-internship", "blackstone-internship", "kkr-internship"],
        cta=("PE interviews come down to LBO math said out loud. Practice it free, five minutes at a time.", "Practice LBO questions", "#train"),
    ),

    # ================================================================ 3. HEDGE FUND
    dict(
        slug="hedge-fund-internship", parent="what-is-a-hedge-fund",
        h1="Hedge fund internship: real pay, open seats and the pitch you need",
        title="Hedge Fund Internship 2027 and 2028: Pay, Dates | M&A Prep",
        desc="Hedge fund internship pay runs from about $1,731 to $5,769 a week in real postings. See who hires undergrads, close deadlines and a stock pitch template.",
        short="A hedge fund internship pays more than almost any other finance summer. D. E. Shaw's 2027 fundamental research posting lists $25,000 a month, and Citadel's 2028 stock-picking program lists $2,500 to $3,000 a week. Seats are few. Weiss Asset Management takes summer 2028 applications until January 18, 2027.",
        lede=["A hedge fund internship is really one long question: can you find something the market has wrong, and prove it? Funds will teach you the software. They will not teach you to be curious about companies.",
              "So this page is built around the pitch. First the pay and dates, then the seats, then a stock pitch skeleton with the math filled in."],
        sections=[
            ("Three kinds of hedge fund seat", tbl(["Seat", "What you do", "What they test", "Who posts it"], [
                ["Fundamental analyst", "Research companies, build models, pitch longs and shorts", "A stock pitch and accounting", "Point72, Citadel, D. E. Shaw, Weiss"],
                ["Macro", "Form views on rates, currencies and whole economies", "How you reason about cause and effect", "Bridgewater, Balyasny"],
                ["Quant and data", "Find patterns with code", f"Probability and Python. See {a('quant-internship', 'quant internships')}", "D. E. Shaw, Schonfeld, Point72's Cubist"]])),
            ("Hedge fund intern pay, as posted", tbl(PAYHEAD, [
                ["D. E. Shaw, fundamental research, New York", "Summer 2027", "$25,000 a month, plus overtime and $10,000 at signing", mo(25000)],
                ["Balyasny, macro quant analyst, New York", "Summer 2027", "$20,000 a month (job board copy)", mo(20000)],
                ["Weiss, fundamental track, Boston", "Summer 2028", "$15,000 to $17,000 a month", mo2(15000, 17000)],
                ["Citadel Associate Program, New York", "Summer 2028", "$2,500 to $3,000 a week", "$2,500 to $3,000"],
                ["Point72 Academy", "Summer 2027", "$120,000 to $140,000 annualized", yr2(120000, 140000)],
                ["Point72, sector analyst in research", "Summer 2027", "$100,000 annualized", yr(100000)],
                ["Point72, Canvas supply chain research", "Summer 2027", "$90,000 annualized", yr(90000)]])
             + p("Bridgewater prices it another way: $71,000 in total for its 8-week 2028 investment associate internship in New York, signing bonus included. That posting was open January 2, 2027.")),
            ("What you do, week by week",
             p("Point72 describes its 8-week Academy summer as classroom teaching, casework on portfolios, and a mentor. This is an example of how that time could be spent:")
             + tbl(["Stretch", "Work"], [
                 ["First two weeks", "Classes on accounting, modeling and how to present an idea"],
                 ["Middle weeks", "Sit with an investing team. Follow one sector. Update models after earnings and check the data behind each claim"],
                 ["Last weeks", "Finish one idea and defend it in front of people who will argue"]])
             + p("Expect to be judged on how you think. Eight weeks is too short to prove a stock call right.")),
            ("Dates that matter this month", ul(
                "<b>D. E. Shaw, summer 2027:</b> it reviews on a rolling basis, usually finishes its class early in the first quarter, and tells students to apply by the end of the year before. For a junior, that date has just passed. If the fundamental seat is still listed, apply today.",
                "<b>Weiss, summer 2028:</b> fundamental track opened December 18, 2026 and closes January 18, 2027. The quant track should open in February.",
                "<b>Schonfeld, summer 2027:</b> its quantitative research intern seat in Greenwich went up December 17, 2026, at $90,000 to $120,000 annualized. It was still open January 2.",
                "<b>Point72 Academy, summer 2028:</b> open since October 19 on our tracker. One application worldwide, so choose your region with care. Summer 2027 is full.",
                "<b>Discover Citadel:</b> a two-day New York event in early April for first and second years. Apply by March 5, 2027.")),
            ("Open and upcoming right now", op(("Buy side",), firm=r"Point72|Citadel|D\.E\. Shaw|Bridgewater|Millennium|Sculptor|Bracebridge|Weiss", limit=12)),
            ("What your pitch log should look like at each age",
             p("Funds ask \"what have you been watching?\" at every level. Keep a dated log from now on: the idea, the price that day, why, and what happened. Here is a fair target by age.")
             + tbl(["Age", "Log", "Seat to go after"], [
                 ["17", "Three companies you use. One page each on how they make money. No price target needed", "None yet. School investing club, or start one"],
                 ["18", "One long idea with a simple earnings model, and one you changed your mind about", "Discover Citadel. A summer with any local money manager"],
                 ["19", "Four ideas, one of them a short. Each has a date by which you will be proven right or wrong", "Weiss, Citadel and Point72 for summer 2028, all open now"],
                 ["20", "Two finished pitches you can defend for 20 minutes, with notes on what went wrong", f"D. E. Shaw and Schonfeld for 2027. Then {a('equity-research-internship', 'equity research')} and small funds, which hire late"],
                 ["21", "A track record on paper with dates, wins and losses", "Citadel's full-time Associate Program was taking 2027 graduates when we checked, at $125,000 to $135,000 base"]])),
            ("A stock pitch skeleton, with the math",
             script_block("Example pitch, 60 seconds", "\"I'd buy Company X at $50. The market thinks earnings will be $3.60 next year. I get $4.00, because the price increase from June has not shown up in reported numbers yet. At 15 times earnings that is a $60 stock, up 20%. If I'm wrong and customers push back, earnings are $3.50 and the multiple falls to 12, so $42, down 16%. We find out in the April report. I'd sell if monthly orders drop two months in a row.\"")
             + problem("Is the bet worth it?", "Example. Give the bear case 25%, the base case 50% and the bull case 25%. Today's price is $50.",
                       [("Bear", "$3.50 × 12", f"${BEAR:.0f}, down 16%"), ("Base", "$4.00 × 15", f"${BASE:.0f}, up 20%"), ("Bull", "$4.40 × 17", f"${BULL:.2f}, up 50%"),
                        ("Weighted value", "25% × $42 + 50% × $60 + 25% × $74.80", f"<b>${EVP:.2f}, up {(EVP / 50 - 1) * 100:.0f}%</b>"),
                        ("Base gain against bear loss", "$10 ÷ $8", "1.25 to 1")],
                       "Good answer: \"The average looks fine, but I only make $1.25 for each $1 I risk in the normal case. A quarter of my value comes from the bull case, so I would start small and add after April.\" That is how an investor talks.")
             + p(f"Longer version: {a('how-to-pitch-a-stock-interview', 'how to pitch a stock')} and {a('hedge-fund-interview-questions-stock-pitch', 'hedge fund interview questions')}.")),
            ("How hard is it, and what helps",
             p("Citadel and Citadel Securities together took 0.36% of more than 115,900 internship applicants in 2026. Do not build your year around one name.",
               "What helps: a written pitch attached to your email, a stock nobody else in your club is pitching, and knowing why the other side disagrees with you. D. E. Shaw says it wants students from all academic disciplines and that no finance experience is needed.")),
            ("After the summer",
             p(f"Weiss says strong interns are typically offered full-time jobs. Point72's internship feeds its full-time Academy, which had placed more than 230 analysts by November 2025. Without an offer, sell-side research or banking for two years is the usual way back in. See {a('private-equity-vs-hedge-fund', 'PE vs hedge fund')} for how the paths differ.")),
            ("Sources", sources(
                ("D. E. Shaw 2027 fundamental research intern, Penn Career Services", "https://careerservices.upenn.edu/jobs/the-d-e-shaw-group-fundamental-research-analyst-intern-new-york-summer-2027/", "pay, no finance background needed"),
                ("D. E. Shaw, internships", "https://www.deshaw.com/careers/fundamental-research-analyst-intern-new-york-summer-2027-5709", "rolling review and timing advice"),
                ("Weiss Asset Management 2028, University of Pittsburgh", "https://careercentral.pitt.edu/jobs/weiss-asset-management-summer-2028-internship-fundamental/", "dates, pay, offers"),
                (*CAP28, "weekly pay"), (*CAP27, "full-time pay and status"), (*DISC, "March 5 deadline"),
                ("Point72 Academy, 2027 internship", "https://careers.point72.com/CSJobDetail?jobCode=CPA-0014081&jobName=2027-point72-academy-investment-analyst-summer-internship-program-us&locale=English&location=New+York+%7C+San+Francisco+%7C+Chicago+%7C+West+Palm+Beach+%2F+Miami&retURL=%2FCSCareerSearch", "pay, program, one application"),
                ("Point72, 2027 sector analyst", "https://job-boards.greenhouse.io/point72/jobs/8885715002?gh_jid=8885715002"),
                ("Point72, 2027 Canvas researcher", "https://careers.point72.com/CSJobDetail?jobCode=PMI-0015452"),
                ("Balyasny macro quant intern, xlookup copy", "https://xlookup.app/jobs/137391-quantitative-analyst-macro-investment-team-summer-internship-balyasny"),
                ("Schonfeld, 2027 quantitative research intern", "https://job-boards.greenhouse.io/schonfeld/jobs/8498386"),
                ("Bridgewater, 2028 investment associate intern", "https://job-boards.greenhouse.io/bridgewater89/jobs/8937917002", "total pay, 8 weeks"),
                ("Fortune, Citadel internship acceptance", "https://fortune.com/2026/06/11/115k-young-people-applied-citadel-internships-350-made-cut-acceptance-rate-0-36/", "both Citadel firms combined"))),
        ],
        faqs=[
            ("How much do hedge fund interns make?", "Posted pay runs from about $1,731 a week (Point72's Canvas research team, summer 2027) to about $5,769 a week (D. E. Shaw, summer 2027). Small funds rarely post a number, so ask."),
            ("Can freshmen or sophomores intern at a hedge fund?", "Sophomores apply now for summer 2028. Freshmen have events rather than seats, such as Discover Citadel, open to students graduating December 2028 to June 2030. A small local manager may take either if you bring a written idea."),
            ("Do you need to know how to code?", "For quant and many macro seats, yes. For fundamental seats, no, though Excel is a must and basic Python helps you test an idea faster."),
            ("What do hedge funds ask in intern interviews?", "Pitch me a stock. What would change your mind? What is the other side missing? Then accounting basics and, at some funds, a probability question."),
            ("Are there hedge fund internships outside New York?", "Yes. Weiss is in Boston, Schonfeld's quant seat is in Greenwich, and Point72's Academy also lists San Francisco, Chicago and South Florida."),
        ],
        related=["why-hedge-funds-answer", "long-short-equity-explained", "equity-research-internship", "quant-internship", "asset-management-internship", "citadel-internship", "valuation-multiples", "what-is-a-hedge-fund"],
        cta=("Say your pitch out loud before a portfolio manager hears it. Try a free mock interview.", "Start a mock interview", "#interview"),
    ),

    # ================================================================ 4. VENTURE CAPITAL
    dict(
        slug="venture-capital-internship", parent="private-equity-vs-venture-capital",
        h1="Venture capital internship: where the seats are and how to get one",
        title="Venture Capital Internship 2027: Pay and Openings | M&A Prep",
        desc="Venture capital internships for summer 2027: real pay from $25 to $55 an hour, who is still hiring, one that takes high school students, and the ownership math.",
        short="A venture capital internship is usually found, not applied to. There is no shared calendar, and most funds are tiny. Posted summer 2027 seats pay $31 to $44 an hour at Lenovo Capital and $55 at Galaxy. Emerson Collective closes January 5, 2027. Insight Partners is taking summer 2028 applications until May 21, 2027.",
        lede=["Venture capital is a small business with a large reputation. Many funds you read about are a handful of people, and none of them has time to run a summer program.",
              "That is bad news if you like portals, and good news if you like people. A venture capital internship often goes to the student who already sent the partner two good companies. Below: the posted seats, then how to create one."],
        sections=[
            ("Seats we could find, and what they pay", tbl(PAYHEAD, [
                ["Galaxy, venture investing", "June 7 to August 6, 2027", "$55 an hour", hr(55)],
                ["Lenovo Capital, San Jose (posted Dec 8)", "Summer 2027", "$31 to $44 an hour, by years of college", hr2(31, 44)],
                ["StepStone, venture team, Baltimore", "Summer 2027", "$70,000 annualized", yr(70000)],
                ["Insight Partners, New York", "Summer 2028", "$110,000 annualized", yr(110000)],
                ["Emerson Collective, venture <i>operations</i>", "June 14 to August 6, 2027", "$25 an hour", hr(25)],
                ["First Analysis, Chicago, banking and VC (posted Dec 3)", "Summer 2027", "Not stated", "Ask before you accept"]])
             + p("Emerson's role supports the team. It is not an investing seat, and the posting says so. StepStone puts money into other VC funds as well as into companies, wants a 3.2 GPA and a December 2027 or spring 2028 graduation, and reviews as applications arrive. Its applicants must be at least 18.")),
            ("What a VC intern really does", tbl(["Task", "What it means", "How often"], [
                ["Sourcing", "Find startups, write to founders, get a first call. Insight calls it the lifeblood of the firm", "Every day"],
                ["Market maps", "Lay out every company in a niche and who funded it", "Weekly"],
                ["First calls", "Listen, take notes, write half a page on whether to meet again", "Weekly"],
                ["Memos", "Argue for or against one investment, with the risks", "A few in a summer"],
                ["Fund work", "Track how current companies are doing, prep for partner meetings", "In between"]])
             + p("Notice what is missing: long financial models. Early startups have little to model. Judgment and writing matter more. Growth funds like Insight sit closer to private equity and do more numbers.")),
            ("There is no season",
             p("In banking, many deadlines land in the same few weeks. Look at how scattered these are:")
             + tbl(["When", "What happened"], [
                 ["August 3, 2026", "StepStone posted its summer 2027 seat"],
                 ["November 4, 2026", "Insight opened summer 2028"],
                 ["December 8, 2026", "Lenovo Capital posted for summer 2027. You need to be local to the Bay Area"],
                 ["January 5, 2027, 3pm ET", "Emerson Collective closes"],
                 ["January 2027", "Insight begins superdays, one or two a month until full"],
                 ["April 4, 2027", "1435 Capital closes its high school program"]])
             + p("So set an alert, check once a week, and spend the rest of the time on the plan further down.")),
            ("Open and upcoming right now", op(("Buy side",), firm=r"Insight Partners|Adams Street|Bessemer|JMI|Susquehanna Growth|Silversmith|General Atlantic", limit=8)),
            ("Which venture seat fits your age", tbl(["Age and year", "Realistic seat", "Proof to build first"], [
                ["<b>17</b>, high school senior", "1435 Capital Management, Princeton NJ, runs a paid, in-person, 10-week program for high school students and rising college freshmen, 16 and up. It says it gets hundreds of applications and usually takes four. Apply by April 4, 2027", "One page on a startup you use, and why it wins or loses"],
                ["<b>18</b>, freshman", "Campus venture funds, startup jobs, university incubators", "Work inside a startup, even five hours a week. Knowing how one runs beats knowing the terms"],
                ["<b>19</b>, sophomore", "Insight for summer 2028. A startup or small fund for this summer", "Ten founder conversations and a written map of one niche"],
                ["<b>20</b>, junior", "StepStone, Lenovo, Galaxy, First Analysis and Adams Street for summer 2027", "Two investment memos you can send as PDFs"],
                ["<b>21</b>, senior", "A startup's finance or operations team, growth equity, or banking. Entry-level VC jobs are rare", "Pick the job that teaches one industry deeply. Funds hire that later"]])),
            ("The math every VC intern should know",
             problem("What does the fund own at the end?", "Example. A fund puts $4M into a startup valued at $16M before the money. Two later rounds each sell 20% of the company to new investors, and the fund does not add money. Six years later the company sells for $250M. How did the fund do?",
                     [("Ownership at the start", "$4M ÷ ($16M + $4M)", f"{OWN0 * 100:.0f}%"),
                      ("After two rounds", "20% × 80% × 80%", f"{OWN1 * 100:.1f}%"),
                      ("Fund's share of the sale", "12.8% × $250M", f"${VCP:.0f}M"),
                      ("<b>Return</b>", "$32M ÷ $4M", "<b>8.0x, about 41% a year</b>"),
                      ("Sale price needed for 10x", "$40M ÷ 12.8%", "$312.5M")],
                     "Now the partner's question: does this matter to a $100M fund? For this one deal to pay back the whole fund, the company would have to sell for about $781M. That is why VCs pass on good, steady businesses. (This skips liquidation preferences, which decide who gets paid first in a weak sale.)")),
            ("How to make your own internship", ol(
                "Pick one narrow area you honestly like. \"Software for dentists\" is better than \"AI\".",
                "Map it: 20 to 30 companies, what each does, last round, who invested.",
                "Talk to five founders. Ask what is broken, not for a job.",
                "Pick the two companies you would back and write one page each. Include the reason you might be wrong.",
                "Send both pages to three investors who have backed that area. Ask for 15 minutes.")
             + mail("Two dental software companies you may not have seen", "Hi [first name],\nI'm a junior at [school]. You led the round in [company], so I thought you would care about this space.\nI mapped 26 companies and spoke with five founders. The two I would meet are attached, one page each. The second one has a real problem with churn, and I say why I would still take the call.\nIf it is useful, I'd like to do this for you over the summer.\n[Name]")
             + p(f"The numbers in that email are placeholders. Use only what you did. {SAFE}")),
            ("Where it leads",
             p(f"StepStone asks for interns who want to join its team after graduation. Most small funds cannot hire you full time, so treat the summer as proof and contacts. Common next steps are a startup, {a('investment-banking-internship', 'investment banking')} in tech, growth equity, or {a('consulting-internship', 'consulting')}, then back to VC later. If you want ownership of whole companies instead, read {a('private-equity-internship', 'private equity internships')}.")),
            ("Sources", sources(
                (*GALAXY, "pay, dates, diligence work"),
                ("Lenovo, investment analyst internship", "https://jobs.lenovo.com/en_US/careers/JobDetail/Investment-Analyst-Internship/84762", "pay range, local to Bay Area"),
                ("StepStone, 2027 Venture Capital summer analyst", "https://www.stepstonegroup.com/current-opportunities/?gh_jid=8094340", "pay, GPA, age rule"),
                (*INSIGHT, "sourcing focus, dates, pay"),
                ("Emerson Collective, venture operations internship", "https://jobs.lever.co/emersoncollective/4066ec1d-c06d-43d6-8bab-3a314a92c64b", "pay, January 5 deadline"),
                ("First Analysis, banking and VC intern", "https://apply.workable.com/j/E00CB4D5A0"),
                ("US Department of Labor, Fact Sheet 71", "https://www.dol.gov/agencies/whd/fact-sheets/71-flsa-internships", "when interns must be paid"),
                ("1435 Capital Management, venture analyst for high school students", "https://careers.1435capital.com/careers/venture-analyst-summer-2027", "ages, deadline, class size"))),
        ],
        faqs=[
            ("Do venture capital internships pay?", "The posted ones do: $25 to $55 an hour in the summer 2027 postings we checked. Small funds sometimes offer unpaid or credit-only roles. Under US rules, an intern who is really doing an employee's job is owed at least minimum wage."),
            ("Can high school students get a VC internship?", "Rarely. 1435 Capital Management in Princeton, New Jersey runs one for students 16 and up, usually takes about four, and closes April 4, 2027. You must be able to commute there."),
            ("Is there a venture capital internship for sophomores?", "Insight Partners is taking applications now for summer 2028, for students graduating December 2028 to June 2029. For this summer, a startup job is easier to get and nearly as useful."),
            ("What questions do VC interviews ask?", "Pitch a startup you would back. Name one you would pass on. How big is the market? What would have to be true for this to return the fund? Have two companies ready that are not famous."),
            ("Are VC internships remote?", "The investing seats above name an office: San Jose, Baltimore, New York or Chicago. First Analysis lists its seat as hybrid. If you want remote, offer a small fund a few hours of research a week during the school year."),
        ],
        related=["private-equity-internship", "private-equity-vs-venture-capital", "market-sizing-questions", "family-office-internship", "search-fund-internship", "remote-finance-internships", "high-school-finance-internships", "coffee-chat-questions"],
        cta=("VC seats open on random Tuesdays. Get an email when one does. Free.", "Track VC internships", "#recruit"),
    ),

    # ================================================================ 5. CONSULTING
    dict(
        slug="consulting-internship", parent="consulting-case-interview",
        h1="Consulting internship: the real calendar, pay and case prep",
        title="Consulting Internship 2027 and 2028: Pay, Dates | M&A Prep",
        desc="Consulting internships pay about $1,800 to $2,100 a week. McKinsey closes 14 months early. See the spring 2027 dates by age, pay by firm and a worked case.",
        short="A consulting internship pays about $1,800 to $2,100 a week at strategy firms: Bain lists $9,000 a month and EY-Parthenon $45 an hour. McKinsey, Bain and BCG hire 12 to 15 months ahead, so summer 2027 is closed there. The next big windows are EY from February 8 to 17, then McKinsey, Bain and BCG again in spring 2027.",
        lede=["The consulting internship calendar catches people every year. McKinsey's deadline for summer 2027 was March 29, 2026. If you are a junior now, that date passed when you were a sophomore.",
              "The fix depends on your year. This page gives the dates in order, with the age each one is for, then the pay, then a full case you can practice tonight."],
        sections=[
            ("Consulting internship facts", tbl(["", "Strategy firms", "Big Four and implementation"], [
                ["Names", "McKinsey, Bain, BCG, EY-Parthenon, Oliver Wyman", "Deloitte, PwC, EY, KPMG"],
                ["Who gets in", "Rising seniors, plus a few sophomore programs", "Rising seniors, plus earlier leadership programs"],
                ["Length", "8 to 10 weeks at McKinsey", "Most of June through mid-August at PwC"],
                ["Main test", "Case interview, plus a game or online test", "Behavioral, and often a shorter case"],
                ["Limits", "BCG asks for your top two offices", "EY: two jobs in six months. KPMG: two active applications"]])),
            ("What consulting interns are paid", tbl(PAYHEAD, [
                ["Bain, Associate Consultant Intern", "US, current page", "$9,000 a month", mo(9000)],
                ["McKinsey, Business Analyst Intern", "Fall 2026 job board repost", "$108,000 annualized", yr(108000)],
                ["Oliver Wyman, US offices", "Summer 2027, job board copy", "$2,100 a week", "$2,100"],
                ["EY-Parthenon, Strategy and Execution", "Summer 2027", "$45 an hour", hr(45)],
                ["EY-Parthenon, Transaction Analytics", "Summer 2027", "$48.08 to $50.48 an hour", hr2(48.08, 50.48)]])
             + p("BCG does not show intern pay on the page we read. The McKinsey figure comes from a repost, not the firm's own site, so treat it as likely rather than confirmed.")),
            ("The next six months, by date and by age", tbl(["Date", "What", "Who should care"], [
                ["Now", "BCG Launch, free online sessions through February 17. Register by March 29. It is not an application", "18 to 20"],
                ["January 19 to February 5", "EY-Parthenon deals internships, per a University of Georgia notice. EY labels them FY28", "19 and 20. Read which graduation dates fit"],
                ["January 20", "KPMG applications open. Rolling, so go early", "18 to 20"],
                ["<b>February 8 to 17</b>", "EY consulting and EY-Parthenon undergraduate window. Ten days", "<b>19 and 20</b>"],
                ["March to April (our estimate)", "McKinsey, Bain and BCG intern windows for summer 2028. Last cycle: March 29 for McKinsey and Bain's first round, June 2 for BCG", "<b>19, sophomores</b>"],
                ["August (last cycle)", "Bain's second intern round closed August 31, 2026", "19, second chance"],
                ["Next fall", "First-year case clubs and sophomore events. Bain's First Forward closed November 30, 2026", "17, heading to college"]])
             + p("If you are 17, the only useful step now is mental math and reading. No consulting firm in our research hires high school interns. If you are 18, join the case club and find a summer job where you deal with customers. It gives you better interview stories than a fancy title.")),
            ("Juniors: what is still possible for summer 2027",
             p(f"MBB (McKinsey, Bain and BCG) is closed, and PwC's 2027 deadline was September 25, 2026. What is left is smaller and specialist firms, plus any Big Four job that gets reposted. We could not confirm dates for those, so check career pages weekly. A corporate strategy or {a('corporate-finance-internship', 'corporate finance')} summer also counts as good evidence.",
               "Then aim at full-time. In 2026 McKinsey's full-time deadline was August 11 and BCG's was July 7. So your real MBB application is due before your senior year starts, and your summer job is the story you will tell in it.")),
            ("What interns do in a normal week",
             ul("<b>Monday:</b> the team agrees on the question for the week. You own one small piece, called a workstream.",
                "<b>Midweek:</b> build the analysis. EY-Parthenon's posting names customer segments, market sizing and research from reports and news.",
                "<b>Before the client meeting:</b> turn your answer into two or three slides. The headline must say the point, not the topic.",
                "<b>Friday:</b> feedback from your manager. Ask for one thing to fix next week.")
             + p("This is an example week. Travel depends on the client, so ask in the interview.")),
            ("Open and upcoming right now", op(("Consulting",), limit=8)),
            ("Mini case: the gym chain",
             problem("Profit fell from $6.0M to $4.2M. Why, and what now?", "Example. 20 gyms, $50 a month. Last year each gym had 2,000 members and total costs were $18.0M. This year each has 1,900 members and costs are $18.6M. The CEO wants to raise the price by $4. Good idea?",
                     [("Revenue last year", "20 × 2,000 × $50 × 12", f"${R0 / 1e6:.1f}M"), ("Revenue this year", "20 × 1,900 × $50 × 12", f"${R1 / 1e6:.1f}M"),
                      ("What drove the $1.8M drop", "$1.2M lost members, $0.6M costs", "Two thirds is members"),
                      ("Price rise needed to fix it alone", "$1.8M ÷ (38,000 members × 12)", "$3.95 a month"),
                      ("Members needed at $54", "$24.6M ÷ (20 × 12 × $54)", f"About {int(NEEDMEM):,} per gym")],
                     "So $4 only works if you lose about two members per gym. After a year when each gym lost 100, that is a bad bet. Say so, then go after the real problem: why are people leaving, and is it every gym or five of them?")
             + script_block("How to open it", "\"So profit is down $1.8M and you want to know whether a $4 increase fixes it. I'd like to look at three things: what drove the drop, what the increase is worth if members stay, and how many we can afford to lose. Can I start with the drop?\"")
             + p(f"Practice more with {a('profitability-case-interview', 'profitability cases')} and {a('market-sizing-questions', 'market sizing questions')}.")),
            ("What gets you an interview",
             ul("Numbers on your resume. Not \"helped run events\" but what changed and by how much.",
                "One place where you led people and it was hard.",
                "The online test. BCG gives you 48 hours after the invite. McKinsey's Solve game is allotted 70 minutes and needs a computer, not a phone.",
                f"A real reason. See {a('why-consulting-answer', 'how to answer why consulting')}.")
             + p("Be realistic about odds. McKinsey said in 2024 it planned to hire about 1% of applicants across all roles. BCG's CEO said 1.7 million people applied in a year. Apply to six to ten firms, not three.")),
            ("The full-time offer, and seniors",
             p("First-year base pay for new graduates is $120,000 at both Bain and BCG, in the US postings we read. Kearney's 2027 posting listed $100,000 to $105,000. Seniors: BCG put up a late job for spring 2027 graduates in its Great Lakes offices, and it has already been filled. Check career pages every week for the next one, and apply to smaller firms now.",
               f"After two or three years, people leave for company strategy teams, startups, private equity or business school. {a('investment-banking-vs-consulting', 'Banking vs consulting')} compares the two paths.")),
            ("Sources", sources(
                ("Bain, Associate Consultant Internship", "https://www.bain.com/careers/work-with-us/internships-programs/associate-consultant-internship/", "$9,000 a month"),
                ("McKinsey intern posting, Lensa repost", "https://lensa.com/job-v1/mckinsey-company/austin-tx/business-analyst-intern/53c361ceb39ece9cde6bbc9f3bea2a07", "$108,000"),
                ("McKinsey, Business Analyst Intern", "https://www.mckinsey.com/careers/search-jobs/jobs/businessanalystintern-15275", "8 to 10 weeks"),
                ("McKinsey, Solve FAQ", "https://www.mckinsey.com/~/media/mckinsey/careers%20redesign/interviewing/main/solve%20faqs.pdf"),
                ("Harvard career center, consulting deadlines", "https://careerservices.fas.harvard.edu/blog/2026/06/11/consulting-application-deadlines/", "2027 deadlines for McKinsey and BCG"),
                ("Bain 2027 intern deadlines, Duke", "https://careerhub.students.duke.edu/jobs/bain-company-associate-consultant-internship-2/"),
                ("Bain, First Forward", "https://www.bain.com/careers/work-with-us/internships-programs/first-forward/"),
                ("BCG, US Associate page", "https://careers.bcg.com/global/en/on-campus/united-states-associate-job-opportunities", "closed for 2027, 48-hour test"),
                ("BCG Launch", "https://careers.bcg.com/global/en/on-campus/programs/bcg-launch"),
                ("BCG, Associate, Great Lakes, spring 2027 graduates", "https://careers.bcg.com/global/en/job/69056/Associate-Short-Lead-Time-Campus-Great-Lakes", "$120,000, now filled"),
                ("EY-Parthenon, Strategy and Execution 2027", "https://eyglobal.yello.co/jobs/O_x9q8HQoGeaeGgbXszQvQ?job_board_id=c1riT--B2O-KySgYWsZO1Q", "pay, work, office days"),
                ("EY-Parthenon, Transaction Analytics 2027", "https://eyglobal.yello.co/jobs/os6PjvRXE64CjFU87aT3hw?locale=en"),
                ("EY, application timelines", "https://www.ey.com/en_us/careers/early-careers-application-timelines-and-guidance", "February window, two-job limit"),
                ("University of Georgia, EY dates", "https://calendar.uga.edu/event/employer-of-the-day-ey-5797", "January 19 to February 5"),
                ("KPMG, early career", "https://www.kpmguscareers.com/early-career/"),
                ("PwC, entry-level recruiting", "https://www.pwc.com/us/en/careers/entry-level/recruiting.html"),
                ("Oliver Wyman US 2027 intern, newgrad.ai copy", "https://newgrad.ai/jobs/oliver-wyman-summer-2027-intern-us-a89bde3f"),
                ("Bain, Associate Consultant posting", "https://www.bain.com/careers/find-a-role/position/?jobid=10397", "$120,000 base"),
                ("Kearney, 2027 Business Analyst", "https://kearney.recsolu.com/jobs/TmpnHEjDUVEY2J47faReDg?locale=en"),
                ("Business Insider, McKinsey hiring", "https://www.businessinsider.com/mckinsey-job-candidate-criteria-hiring-ai-2026-1"),
                ("BCG, CEO interview", "https://www.bcg.com/about/expertise/ai-changing-consulting-and-pricing-models"))),
        ],
        faqs=[
            ("When do consulting internships open for summer 2028?", "EY's consulting window is February 8 to 17. We expect McKinsey and Bain around March 2027 and BCG in mid-April, based on last cycle. Those three have not confirmed dates."),
            ("Is it too late for a summer 2027 consulting internship?", "At McKinsey, Bain and BCG, yes. Check smaller and specialist firms this month. If none works out, take a strong corporate role and apply full time next July and August."),
            ("Can freshmen get consulting internships?", "Not client roles at large strategy firms. KPMG says its earlier programs start as early as freshman year. Otherwise build case skills and get customer or project work."),
            ("Do consulting firms care about your major?", "Mostly no. They care about grades, leadership and the case. Specialist jobs are the exception, so read the posting."),
            ("Do consulting firms want a cover letter?", "BCG says it does not require one for summer or full-time jobs. Rules differ by firm, so check each posting before you spend a day writing."),
        ],
        related=["consulting-case-interview", "market-sizing-questions", "mckinsey-internship", "bcg-internship", "bain-internship", "deloitte-internship", "where-business-grads-go", "finance-internship-resume"],
        cta=("Cases are half math and half talking. Practice the talking half with a free mock interview.", "Start a mock interview", "#interview"),
    ),

    # ================================================================ 6. SALES AND TRADING
    dict(
        slug="sales-and-trading-internship", parent="sales-and-trading-interview-questions",
        h1="Sales and trading internship: pay, 2028 deadlines and desk math",
        title="Sales and Trading Internship: Pay and Deadlines | M&A Prep",
        desc="Sales and trading internships pay about $1,800 to $2,212 a week. Five summer 2028 deadlines fall between January 3 and 24, 2027. See dates, pay and desk math.",
        short="A sales and trading internship pays about $1,800 to $2,212 a week at a bank. Summer 2028 deadlines are here: BMO January 3, TD January 10, MUFG January 15, CIBC January 22, Wells Fargo January 24, all 2027. Goldman Sachs opened January 1. Juniors: Mizuho still has a summer 2027 seat in New York.",
        lede=["If you are a sophomore, stop reading after the first table and apply. Five banks close their summer 2028 sales and trading internship between January 3 and January 24, while most students are still on break.",
              "Everyone else: this page covers what the desk is like, how the pay works, and what a junior or senior can still do."],
        sections=[
            ("Summer 2028 deadlines, in order", tbl(["Bank", "Closes", "Pay as posted", "Per week", "Worth knowing"], [
                ["BMO, New York", "<b>January 3, 2027</b>", "$110,000 annualized", yr(110000), "3.4 GPA preferred. You match to one desk in week one"],
                ["TD, New York", "<b>January 10, 2027</b>", "We could not confirm it", "", "Interviews roll from January to March"],
                ["MUFG, New York", "<b>January 15, 2027</b>", "$45 an hour", hr(45), "3.3 GPA preferred. June 5 to August 11, 2028"],
                ["CIBC, New York", "<b>January 22, 2027</b>", "$115,000 annualized", yr(115000), "Two five-week desk placements. December 2028 to June 2029 graduates"],
                ["Wells Fargo, New York, Charlotte, a few in Houston", "<b>January 24, 2027</b>", "$53 an hour", hr(53), "The ad asks for December 2027 to June 2028 graduates. Ask if your class fits"],
                ["Goldman Sachs, New York and other cities", "Open since January 1, 2027. No close date shown", "$110,000 annualized in New York", yr(110000), "9 to 10 weeks. Up to four applications"],
                ["BNP Paribas, New York", "No date shown. Check it is still up", "$110,000 annualized", yr(110000), "Two desk rotations"]])
             + p("Finish each one the day before. RBC's posting said January 1, but it took applications only until 11:59pm the night before. RBC, HSBC ($48.07 an hour) and Jefferies ($100,000 annualized) have now closed for summer 2028. For scale, Goldman and Citi both posted $110,000 annualized for summer 2027.")),
            ("Sales, trading, structuring: pick before they ask", tbl(["Desk job", "You are good at", "Intern task"], [
                ["Sales", "Talking, remembering people, explaining simply", "Write the morning note. Listen to client calls. Follow up on requests"],
                ["Trading", "Fast math, calm under pressure, admitting you are wrong", "Track prices, build a small tool, run a mock book"],
                ["Structuring", "Longer math and product design", "Price a custom trade and explain it on one page"]])
             + p(f"Interviewers ask this in the first five minutes. \"Either\" is a weak answer. See {a('why-sales-and-trading-answer', 'how to answer why S&amp;T')}.")),
            ("A day on the floor",
             ul("<b>Before the open:</b> read overnight news, help with the morning meeting, know three prices that moved and why.",
                "<b>The open:</b> do not ask questions. Watch, write them down.",
                "<b>Midday:</b> slower. This is when you sit with someone and ask.",
                "<b>The close:</b> check positions and prices against the system.",
                "<b>After:</b> your own project, usually a short market pitch you present at the end.")
             + p("That is an example day. In Jefferies' fixed income program interns switch desks every week, so your real job is to get a desk to want you back.")),
            ("Open and upcoming right now", op(("Markets",), firm=r"RBC|BNP|Citadel Securities|Jane Street", limit=8)),
            ("What to do now if you are 17 to 21",
             ul(f"<b>17, high school senior:</b> free practice only. Bank of America's trading simulation on Forage takes 3 to 4 hours. Follow one market, such as the 10-year Treasury, and write a line a day about why it moved.",
                "<b>18, freshman:</b> once you turn 18 you can take FINRA's SIE exam. No job or sponsor needed: 75 questions, 1 hour 45 minutes, 70 to pass, $100, good for four years. Also apply to Jane Street's first-year trading program (New York, March 21 to 25, 2027).",
                "<b>19, sophomore:</b> the deadline table is yours. Do BMO first, then TD and MUFG. Then Discover Citadel, open to first and second years, by March 5, 2027.",
                f"<b>20, junior:</b> summer 2027 at a big bank desk is close to gone, with one good exception. Mizuho's fixed income sales and trading internship in New York was open January 2 with no close date. It lists $2,115 a week and wants May 2028 graduates. Galaxy, a crypto firm, pays $55 an hour for nine weeks on its New York desk. After those, try {a('risk-management-internship', 'risk')}, {a('corporate-banking-internship', 'corporate banking')}, energy and commodity companies, and small broker-dealers. Then be early for full-time. Citi's class of 2027 markets job was posted July 16, 2026 with a close date seven days later.",
                "<b>21, senior:</b> bank desks are nearly done. CIBC's 2027 markets job in New York ($115,000) and Barclays' Delta One trading role ($110,000) have both closed. One nearby job was open January 2: Affirm's capital markets specialist role in New York for spring 2027 graduates, at $137,500 on-target pay. Check bank sites every week, because jobs do get reposted.")),
            ("Desk math: what does a move cost you?",
             problem("The bond hedge", "Example. You own $25M of 10-year notes with a duration of 8. You hedge by selling 2-year notes with a duration of 1.9. Then the 10-year yield rises 0.07% and the 2-year rises 0.03%. What did you make or lose? Assume both trade at 100.",
                     [("Your risk per 0.01% (called DV01)", "$25M × 8 × 0.0001", f"${DV:,.0f}"),
                      ("2-years to sell for the same risk", "$20,000 ÷ (1.9 × 0.0001)", f"About ${HEDGE / 1e6:.0f}M"),
                      ("Loss on the 10-year", "7 × $20,000", "−$140,000"), ("Gain on the 2-year hedge", "3 × $20,000", "+$60,000"),
                      ("<b>Net</b>", "", "<b>−$80,000</b>")],
                     "You were hedged against all yields moving together, and they did not. The gap between long and short yields widened. That is called a steepening, and you had a bet against it without meaning to. Naming the risk you still have is the whole point of the question.")
             + p(f"Do the warm-ups in {a('mental-math-finance-interviews', 'mental math')} and {a('bond-math-interview-questions', 'bond math questions')}.")),
            ("Standing out when everyone \"loves markets\"",
             script_block("Example answer: what is your best trade idea?", "\"I'd own 2-year notes against 10-years. If growth slows, the front end should fall in yield more. I'm wrong if inflation picks up again, because then the front end sells off too. I'd cut it if the gap narrows by 0.15%.\"")
             + p("It works because it has a trade, a reason, a way to be wrong and an exit. Write a new one each Sunday. After eight weeks you will sound different from everyone else in the room.")),
            ("From intern to full-time",
             p(f"Desks hire people they liked sitting next to. At the end, ask two people on different desks if they would take you. Full-time bases for the class of 2027 were $110,000 at Barclays and $115,000 at CIBC, before bonus. You will also need licenses such as the Series 7, which require an employer to sponsor you. People later move to hedge funds, asset managers or company treasury teams. {a('investment-banking-vs-sales-and-trading', 'Banking vs S&amp;T')} compares the two.")),
            ("Sources", sources(
                ("RBC, 2028 Global Markets Sales and Trading", "https://rbc.wd3.myworkdayjobs.com/en-US/RBCEARLYTALENT1/job/XMLNAME-2028-Capital-Markets--Global-Markets-Sales---Trading-Analyst_R-0000191757-1", "pay, deadline"),
                ("HSBC, 2028 Markets internship", "https://apply.careers.hsbc.com/emergingtalent/job/New-York-Markets-Sales-and-Trading-Internship-NY-10001/1378833857/"),
                ("BMO, 2028 Global Markets", "https://bmo.wd3.myworkdayjobs.com/en-US/External/job/Global-Markets-Summer-Analyst-2028-Internship---New-York_R260032927"),
                ("CIBC, 2028 Global Markets", "https://cibc.wd3.myworkdayjobs.com/en-US/campus/job/New-York-NY/XMLNAME-2028-Global-Markets-Summer-Analyst_2625302", "pay, placements, January 22 end date"),
                ("Wells Fargo, 2028 Markets", "https://wf.wd1.myworkdayjobs.com/en-US/WellsFargoJobs/job/NEW-YORK-NY/XMLNAME-2028-Markets-Summer-Analyst-Program---Early-Careers_R-592833", "pay, cities, January 24 end date"),
                ("Goldman Sachs, 2028 Sales and Trading, New York", "https://higher.gs.com/roles/189896", "pay, length"), (*GS28, "open since January 1"), ("Goldman Sachs, student job search", "https://higher.gs.com/campus", "cities"),
                ("Goldman Sachs, how to prepare", "https://www.goldmansachs.com/careers/students/prepare", "four-application limit"),
                ("Mizuho, summer 2027 fixed income sales and trading", "https://mizuho.wd1.myworkdayjobs.com/en-US/Mizuho_Confidential/job/New-York-NY-1271-AOA6th-Ave/Summer-2027-Fixed-Income-Sales-and-Trading-Internship---Derivatives-Risk-Solutions-Americas_R7585", "pay, graduation date"),
                ("Galaxy, 2027 sales and trading internships", "https://job-boards.greenhouse.io/galaxydigitalservices/jobs/6242350004", "pay, length"),
                ("Affirm, Capital Markets Specialist, 2027", "https://job-boards.greenhouse.io/affirm/jobs/8205833003"),
                ("TD, 2028 Global Markets", "https://wd3.myworkdaysite.com/recruiting/td/TD_Bank_Careers/job/XMLNAME-2028-Summer-Analyst-Program---Global-Markets-Sales--Trading--New-York-_R_1526976-1"),
                ("MUFG, 2028 Global Markets", "https://mufgub.wd3.myworkdayjobs.com/en-US/MUFG-EarlyCareers/job/XMLNAME-2028-Corporate--Investment-Banking-and-Markets--CIB-M--Summer-Analyst-Program---Global-Markets---New-York_10081029-WD"),
                ("BNP Paribas, 2028 Global Markets", "https://careers.cib.bnpparibas/jobs/2028-summer-analyst-internship-global-markets-sales-trading/"),
                ("Jefferies, 2028 Fixed Income", "https://jefferies.tal.net/vx/mobile-0/appcentre-ext/brand-4/candidate/so/pm/1/pl/2/opp/2059-2028-Fixed-Income-Sales-Trading-Summer-Analyst-New-York/en-GB", "pay, weekly rotation, one application"),
                (*GS_ST, "2027 pay"),
                ("Citi, 2027 Sales and Trading summer analyst", "https://citi.wd5.myworkdayjobs.com/en-US/2/job/Markets---Sales-and-Trading--Summer-Analyst--New-York-City---US--2027_25928736", "closed November 6, 2026"),
                ("Citi 2027 full-time markets analyst, Meterwork copy", "https://meterwork.com/job/markets-sales-and-trading-full-time-analyst-new-york-usa-2027_at_citigroup_WmG7l", "July 16 to 23 window"),
                ("CIBC, 2027 Analyst, Global Markets", "https://cibc.wd3.myworkdayjobs.com/en-US/search/job/XMLNAME-2027-Analyst-I--Global-Markets_2616189"),
                ("Barclays, 2027 Delta One analyst", "https://barclays.wd3.myworkdayjobs.com/en-US/External_Career_Site_Barclays/job/S-T--Delta-One-Trading-Analyst-Graduate-Program-2027-New-York_JR-0000118428"),
                (*FINRA, "SIE rules and cost"), (*DISC, "March 5 deadline"),
                ("Jane Street, first-year program", "https://www.janestreet.com/apply-fttp-nyc/", "March 21 to 25"),
                ("DRW, Chicago trading internship", "https://www.drw.com/work-at-drw/listings/quantitative-trading-analyst-intern-3375090"),
                ("Forage, Bank of America trading simulation", "https://www.theforage.com/simulations/bank-of-america/sales-and-trading-analyst-i5jo"))),
        ],
        faqs=[
            ("How much do sales and trading interns make?", "Bank postings for summer 2028 list $100,000 to $115,000 annualized, or $45 to $53 an hour. That is about $1,800 to $2,212 for a 40-hour week. Trading firms such as Citadel Securities and Jane Street pay much more, for a harder math test."),
            ("Is it too late for a summer 2027 sales and trading internship?", "At large banks, nearly. Citi's 2027 posting closed November 6, 2026. The one large-bank seat we confirmed open on January 2 is Mizuho's fixed income desk in New York, for May 2028 graduates. Otherwise look at risk, treasury, commodities and small broker-dealers, then apply full time in July."),
            ("Do you need a license to intern on a trading desk?", "No bank posting we read asks interns for one. The SIE is optional, open to anyone 18 or older, and shows you are serious."),
            ("What do sales and trading interviews ask?", "Where did the 10-year close? Pitch a trade. What happens to bonds when rates rise? Quick mental math. Sales or trading, and why?"),
            ("Is sales and trading only in New York?", "Mostly. Wells Fargo also lists Charlotte and Houston, and Goldman Sachs lists Boston, Houston and San Francisco. Trading firms hire in Chicago too, where IMC and DRW run internships."),
        ],
        related=["sales-and-trading-interview-questions", "quant-internship", "hedge-fund-internship", "equity-research-internship", "goldman-sachs-internship", "bank-of-america-internship", "brain-teasers-finance-interviews", "full-time-investment-banking-recruiting"],
        cta=("Mental math and bond questions, five minutes a day, free. Start before the interviews do.", "Practice desk math", "#train"),
    ),

    # ================================================================ 7. EQUITY RESEARCH
    dict(
        slug="equity-research-internship", parent="equity-research-interview-questions",
        h1="Equity research internship: open seats, pay and a model to practice",
        title="Equity Research Internship 2027: Pay and Openings | M&A Prep",
        desc="Equity research internships still open for summer 2027, pay from $18 to $77 an hour, buy side vs sell side, and an earnings model you can practice today.",
        short="An equity research internship is a summer spent learning a few companies better than almost anyone. Summer 2027 seats are still open: CIBC in Chicago pays $25 to $27 an hour and closes January 8, 2027, and LifeSci Capital in New York pays $25. Large firms post $90,000 to $115,000 annualized.",
        lede=["Research is the quiet corner of finance recruiting. Seats stay open into January, teams hire one or two people at a time, and a good writing sample counts for a lot. That makes the equity research internship one of the best late options for a junior.",
              "This page lists what is open, shows the pay, and gives you the short earnings model that interviewers ask about."],
        sections=[
            ("Sell side or buy side?", tbl(["", "Sell side", "Buy side"], [
                ["Works at", "A bank or broker: Evercore, BNP Paribas, Leerink, LifeSci", "An investor: Fidelity, T. Rowe Price, Lazard Asset Management, CIBC's team"],
                ["Who reads your work", "Outside investors who are clients of the bank", "A few people inside the firm"],
                ["Output", "Published notes, ratings, price targets", "A buy or sell call that real money follows"],
                ["Intern test", "Writing, modeling, speed after earnings", "A stock pitch and how you defend it"],
                ["Feels like", "Journalism with spreadsheets", "Detective work with spreadsheets"]])),
            ("Posted pay for research interns", tbl(PAYHEAD, [
                ["Fidelity, equity research analyst", "Summer 2027, closed Dec 3, 2026", "$50 to $77 an hour", hr2(50, 77)],
                ["Evercore ISI", "Summer 2027, job board copy", "$115,000 annualized", yr(115000)],
                ["BNP Paribas, New York", "Summer 2027, now closed", "$110,000 annualized", yr(110000)],
                ["Leerink Partners (healthcare)", "Summer 2027, job board copy", "$110,000 annualized", yr(110000)],
                ["Lazard Asset Management", "Summer 2027, job board copy", "$90,000 annualized", yr(90000)],
                ["Thrivent, Minneapolis, 12 weeks", "Summer 2027, now closed", "$45 an hour", hr(45)],
                ["<b>Goldman Sachs, New York</b>", "<b>Summer 2028, open since Jan 1</b>", "$110,000 annualized", yr(110000)],
                ["<b>CIBC, Chicago</b>", "<b>Summer 2027, open to Jan 8</b>", "$25 to $27 an hour", hr2(25, 27)],
                ["<b>LifeSci Capital, New York, 8 weeks</b>", "<b>Summer 2027, recruiting since Dec 1</b>", "$25 an hour", hr(25)],
                ["O'Keefe Stevens, Rochester NY", "Summer 2027, listing expired Nov 22", "$18 an hour", hr(18)]])),
            ("Two seats to apply for this week",
             card("CIBC, buy-side equity research, Chicago", ["Ten weeks, June through August.", "3.2 GPA or better. Graduating December 2027 or June 2028.", "You model companies, listen to earnings calls and present an investment case to the team.", "It wants proof of interest: an investing club, stock pitches or your own reading. Closes January 8, 2027."], tag="Juniors")
             + card("LifeSci Capital, New York", ["Eight weeks, forty hours a week, in the office.", "Equity research takes rising juniors <b>and</b> rising seniors, which is rare. Sophomores can apply for this coming summer.", "Biotech focus. A biology or chemistry student who can read a balance sheet has an edge."], tag="Sophomores and juniors")),
            ("Tracked research and asset management openings", op((), text=r"Lazard 2027|T\. Rowe|Wellington|Dodge|Harris Associates", limit=8)),
            ("What the summer feels like",
             p("Your summer is shaped by earnings season, which lands in the middle of it.")
             + tbl(["Weeks", "Pace", "What you do"], [
                 ["Early", "Slow", "Learn the sector. Rebuild a model from the company's filings, line by line"],
                 ["Mid July into August", "Fast", "Reports come out. Update the model, listen to the call, help write the note the same day"],
                 ["Last", "Yours", "One company, one opinion, one presentation. Evercore ISI's posting calls for an in-depth stock pitch"]])),
            ("Practice: build next year's earnings in four lines",
             problem("Are you above or below the Street?", "Example. A company had $2,000M in sales. You expect 8% growth and a 15.5% operating margin. Interest is $20M, tax is 24%, and there are 100M shares. The average analyst expects $2.25 per share. The stock is $36.",
                     [("Sales", "$2,000M × 1.08", "$2,160M"), ("Operating profit", "$2,160M × 15.5%", "$334.8M"),
                      ("Net income", "($334.8M − $20M) × 76%", "$239.2M"), ("<b>Your EPS</b>", "$239.2M ÷ 100M", f"<b>${EB(.155):.2f}</b>"),
                      ("Against the Street", "$2.39 vs $2.25", "6.3% higher"), ("Value at 18x", "$2.39 × 18", f"About $43, up {(EB(.155) * 18 / 36 - 1) * 100:.0f}%")],
                     f"The follow-up: \"How much of your call depends on margin?\" At a 15.0% margin, EPS is ${EB(.15):.2f}. So half a point of margin is worth $0.08, more than half of your gap to the Street. You had better have a reason margins rise. That answer is worth more than the $43.")
             + p(f"If any line was hard, start with {a('accounting-interview-questions', 'accounting questions')} and {a('valuation-multiples', 'valuation multiples')}.")),
            ("A writing ladder from 17 to 21",
             p("Research hires on writing, so each year should leave something you can attach.")
             + ol("<b>17:</b> explain one company to a friend in 200 words. No jargon. If they can repeat it, it works.",
                  "<b>18:</b> read one quarterly report and write half a page: what changed, what management avoided. Pitch in your school's investing club.",
                  "<b>19:</b> a two-page note with a real model behind it. Send it with your LifeSci application. For summer 2028, Goldman Sachs opened its New York research seat on January 1, and Fidelity says its equity research associate internship takes applications in winter 2027.",
                  "<b>20:</b> the same note, updated after an earnings report, with a paragraph on what you got wrong. This is the best attachment a junior can have. Use it for CIBC now.",
                  f"<b>21:</b> a full note, plus a job search that starts today. Voya has a research associate job open in New York, starting July 2027, at $75,000 to $90,000. No research internship? {a('finance-jobs-without-internship', 'Here is how people get hired without one')}.")),
            ("The one-page note, as a checklist",
             ul("First line: buy, hold or sell, the price, and your target.", "Second line: what the market believes and why it is wrong.", "Three numbers that prove it, each with its source.",
                "One chart. Label it with the point, not the topic.", "What would make you change your mind, and the date you will know.", "What you do not know. Say it plainly.")
             + p("Email it to two analysts who cover small companies in your state. Smaller companies get less coverage, so a careful student can add something. " + SAFE)),
            ("Where research leads",
             p(f"The next step is research associate, full time, on the team that saw you work. From there people move to hedge funds, asset managers, or investor relations at a company they covered. The Voya job above starts lower than the $110,000 many banks post for new analysts, so go in for the work. See {a('equity-research-vs-investment-banking', 'equity research vs investment banking')} and {a('why-equity-research-answer', 'how to answer why equity research')}.")),
            ("Sources", sources(
                ("CIBC, 2027 equity research intern, Chicago", "https://cibc.wd3.myworkdayjobs.com/search/job/Chicago-IL/XMLNAME-2027-Summer-Intern---Private-Equity-Chicago_2620147", "pay, January 8 end date, requirements"),
                ("LifeSci Partners, 2027 internships", "https://jobs.lever.co/lifescipartners/ee947583-ddb0-4e94-be10-bae3fe3bc4b4", "pay, who can apply"),
                ("Fidelity, 2027 equity research analyst intern", "https://fmr.wd1.myworkdayjobs.com/en-US/targeted/job/Equity-Research-Analyst-Intern---Summer-2027_2135338", "pay, closed December 3"),
                (*FIDAM, "winter 2027 applications for summer 2028"), ("Goldman Sachs, 2028 equity research, New York", "https://higher.gs.com/roles/189919", "pay"),
                ("Evercore ISI intern, Simplify copy", "https://simplify.jobs/p/5ff922d8-903b-4a58-93ef-0751bd51ab11/Equity-Research-Intern", "pay, stock pitch"),
                ("BNP Paribas, 2027 equity research", "https://bwelcome.hr.bnpparibas/uk_UA/externalcareers/JobDetail/New-York-New-York-2027-Summer-Analyst-Internship-Global-Markets-Equity-Research/76308"),
                ("Leerink 2027 intern, Built In copy", "https://builtin.com/job/equity-research-intern-summer-2027/11109469"),
                ("Lazard Asset Management 2027 intern, JobLeads copy", "https://www.jobleads.com/us/job/2027-emerging-markets-equity-research-summer-internship--new-york--e1bb15569dc8493954bcc2cb21b7c7ce9"),
                ("Thrivent, 2027 equity research intern", "https://thrivent.wd5.myworkdayjobs.com/en-US/PrivateExternal/job/Equity-Research-Analyst-Intern---Summer-2027_REQ-48119-2"),
                ("O'Keefe Stevens intern, Central Washington University", "https://careerservices.cwu.edu/jobs/okeefe-stevens-advisory-equity-research-internship/"),
                ("Voya, Equity Research Associate 2027", "https://godirect.wd5.myworkdayjobs.com/en-US/voya_jobs/job/IM-Entry-Level-Analyst-Program---Equity-Research-Associate_JR0033435"))),
        ],
        faqs=[
            ("Is it too late to get an equity research internship for summer 2027?", "No. CIBC's Chicago seat is open until January 8, 2027 and LifeSci Capital in New York started formal recruiting on December 1. Keep checking into spring, because small teams post when they need someone."),
            ("How much do equity research interns make?", "Postings for summer 2027 run from $18 an hour at a small firm in Rochester to $77 at the top of Fidelity's range. Large sell-side teams list about $110,000 to $115,000 annualized, roughly $2,115 to $2,212 a week."),
            ("Do I need the CFA?", "No. No intern posting we read asks for it. A strong note about one company does more for you at this stage."),
            ("What do equity research interviews ask?", "Pitch a stock. Walk me through the three statements. What do you read? Explain a recent earnings report. Many teams also give a short writing or modeling test."),
            ("Can freshmen do equity research?", "Formal seats start with rising juniors at best. As a freshman, write notes and ask a local investment adviser for a few hours a week."),
        ],
        related=["equity-research-interview-questions", "how-to-pitch-a-stock-interview", "asset-management-internship", "hedge-fund-internship", "fidelity-internship", "dcf-interview-questions", "no-internship-junior-year-finance", "wealth-management-internship"],
        cta=("See every research and asset management seat we track, with deadlines. Free.", "See open research seats", "#recruit"),
    ),

    # ================================================================ 8. QUANT
    dict(
        slug="quant-internship", parent="brain-teasers-finance-interviews",
        h1="Quant internship: pay, programs by year and a real trading problem",
        title="Quant Internship 2027: Pay, Programs, Problem | M&A Prep",
        desc="Quant internships pay about $4,500 to $5,800 a week at top firms. See real postings, first-year programs with spring 2027 dates and a worked market game.",
        short="A quant internship is the best paid summer in finance. Jane Street lists $300,000 annualized (about $5,769 a week), Two Sigma $5,800 a week, and IMC and DRW $250,000 annualized. The biggest firms fill early, but freshmen and sophomores have programs with deadlines from January to March 2027.",
        lede=["Quant firms do not care much about your resume lines. They give you a problem, change it halfway, and watch what you do. A state school student who loves probability has a real chance here.",
              "Below: what each quant internship role is, what it pays, which programs take 18 and 19 year olds this spring, and a market-making problem close to what trading firms really ask."],
        sections=[
            ("Trader, researcher or developer", tbl(["Role", "The job", "The test", "Background"], [
                ["Quant trader", "Set prices, manage risk, decide fast", "Probability, betting games, mental math", "Any major with strong math"],
                ["Quant researcher", "Find signals in data and prove they are real", "Statistics, coding, a research talk", "Math, stats, physics, CS. Many have a PhD"],
                ["Quant developer", "Build the systems that trade", "Algorithms and systems", "CS or engineering"]])
             + p("Jane Street says no particular major is needed for its trading internship, and no finance background.")),
            ("What quant interns are paid", tbl(PAYHEAD, [
                ["Jane Street, quantitative trader, New York", "2027 posting", "$300,000 annualized", yr(300000)],
                ["Two Sigma, quantitative researcher, bachelor's", "Summer 2027", "$5,800 a week", "$5,800"],
                ["Hudson River Trading, software engineering", "2027 posting", "$5,800 a week", "$5,800"],
                ["IMC, Chicago", "From June 7, 2027", "$250,000 annualized", yr(250000)],
                ["DRW, quantitative trading analyst, Chicago", "Summer 2027", "$250,000 annualized", yr(250000)],
                ["Citadel (the hedge fund), quant research", "2027 posting", "$4,500 to $5,800 a week", "$4,500 to $5,800"],
                ["<b>Tower Research, trader or researcher, New York and Chicago</b>", "<b>Summer 2027, open Jan 2</b>", "$3,500 to $5,700 a week", "$3,500 to $5,700"],
                ["<b>IMC, research analyst, Chicago</b>", "<b>Summer 2027, open Jan 2</b>", "$165,000 base listed", yr(165000)],
                ["<b>Schonfeld, Greenwich</b>", "<b>Summer 2027, open Jan 2</b>", "$90,000 to $120,000 annualized", yr2(90000, 120000)]])
             + p("Read those as a rate, not a total. Eleven weeks at $5,800 is $63,800 before tax. Still a lot. We found no firm here that publishes how many interns get offers.")),
            ("Practice: make me a market", 
             problem("Three dice and a stranger", "Example. We will roll three dice. You must quote a price to buy and a price to sell the total. You say 10 at 11. I buy from you at 11. Half the time, people like me have secretly seen one die, and they buy only when it makes 11 a good price. The rest of the time I am guessing and buy half the time. Was your 11 a good price?",
                     [("Fair value of three dice", "3.5 × 3", "10.5, so 11 looks like +0.5 for you"),
                      ("When does a peeker buy at 11?", "One die + 7 is over 11", "Only with a 5 or a 6"),
                      ("Chance this buyer peeked", "(½ × ⅓) ÷ (½ × ⅓ + ½ × ½)", f"{fair(11)[0] * 100:.0f}%"),
                      ("Fair value, given that I bought", "40% × 12.5 + 60% × 10.5", f"<b>{fair(11)[1]:.1f}</b>"),
                      ("Your real edge at 11", "11 − 11.3", "<b>−0.3. You are losing</b>"),
                      ("Try selling at 12 instead", "Only a 6 makes a peeker buy", f"Fair {fair(12)[1]:.3f}, edge +{12 - fair(12)[1]:.3f}")],
                     "The lesson is the job: the fact that someone wants to trade with you is information. If you only said \"fair is 10.5, so 11 is fine\", you gave the answer everyone gives. Try it yourself with two dice, or with a peeker 20% of the time.")
             + p(f"More warm-ups: {a('brain-teasers-finance-interviews', 'brain teasers')} and {a('mental-math-finance-interviews', 'mental math')}.")),
            ("Programs by year", tbl(["Year and age", "Program", "Date"], [
                ["Freshman, 18", "Jane Street FTTP, a few days in New York for first-years. Travel, food and housing covered", "Runs March 21 to 25, 2027. Our tracker shows a January 31 deadline"],
                ["Freshman, 18", "Two Sigma first-year internship", "Expected January 2027, our estimate"],
                ["Freshman or sophomore, 18 to 19", "Discover Citadel and Citadel Securities, two days in New York", "Apply by March 5, 2027"],
                ["Women, any year that fits", "Citadel Securities Women's Datathon, Miami", "Apply by January 11, 2027"],
                ["Sophomore, 19", "Main internships for summer 2028. Jane Street reviews all year with no fixed deadline", "Expect most other firms in summer and fall 2027, our estimate"],
                ["Junior, 20", "Schonfeld and Tower Research for math and coding. IMC's research analyst seat asks for economics, business or finance majors, and Python is a plus, not a must", "Now. These fill as they go"],
                ["Senior, 21", "Full-time 2027 graduate roles, next table", "Now"],
                ["High school senior, 17", "Jane Street AMP, a five-week summer program for students finishing high school this year. Check its page for who qualifies", "Taking applications on January 2, 2027"]])
             + p("Not in those programs? For any age, the plan is the same: a probability book, a coding project with real data, and games where you bet under pressure. Jane Street even lists poker as a class topic.")),
            ("Seniors: graduate quant jobs still posted", tbl(["Firm", "Role, 2027 start", "Base salary"], [
                ["Five Rings, New York", "Quant trader, still open January 2, 2027", "$300,000"],
                ["IMC, Chicago", "Quant researcher, bachelor's or master's, still open January 2, 2027", "$250,000"],
                ["DRW, Chicago and New York", "Quant researcher", "$250,000 to $300,000"],
                ["GTS, New York", "Quant trader, 3.6 GPA or higher. Check it is still up", "$150,000 to $225,000"]])
             + p("That spread is worth a look. The same job title can pay twice as much at one firm as at another. IMC allows one application per role each year, so prepare first, then apply.")),
            ("Tracked quant openings", op((), firm=r"Jane Street|Two Sigma|Cubist|D\.E\. Shaw|Citadel Securities", limit=10)),
            ("A trading intern's day, from the firms themselves",
             tbl(["Time", "At Jane Street"], [
                 ["9:00", "Project work with a full-time trader as your mentor"],
                 ["11:30", "Class. Topics run from odd financial products to information theory"],
                 ["2:00", "Elective workshop, such as coding a trading algorithm"],
                 ["4:00", "Mock trading in teams, on a scenario the traders built"]])
             + p("IMC splits its ten weeks into classes on game theory and options, then a real project, then a presentation to colleagues. In both places you will lose fake money in front of people. Explain what you missed and move on. Hiding a mistake is the habit that hurts.")),
            ("How to apply without wasting your one shot",
             ul("<b>One application rules.</b> Jane Street considers one application for every open role worldwide. Hudson River Trading does not allow several internship applications. Choose trader or researcher before you click.",
                "<b>The online test comes fast.</b> Practice timed arithmetic for two weeks before you submit.",
                "<b>Talk while you think.</b> Interviewers want your guess, your range and how sure you are.",
                "<b>Take the hint.</b> When they change the problem, they are testing whether you update.",
                "<b>No cover letter</b> at Jane Street. Use the time for problems.")
             + p(f"If you like markets more than math, {a('sales-and-trading-internship', 'sales and trading')} or a {a('hedge-fund-internship', 'fundamental hedge fund seat')} may fit better. Nothing wrong with that.")),
            ("After the internship",
             p("A return offer means a graduate job at pay like the table above. Without one, your interview skills carry over to other trading firms, data science and software. Before you sign a full-time contract, ask whether it has a non-compete clause, how long it lasts and whether you are paid during it.")),
            ("Sources", sources(
                ("Jane Street, quantitative trader internship", "https://www.janestreet.com/join-jane-street/position/8617344002/", "pay, no required major"),
                ("Jane Street, trading internship", "https://www.janestreet.com/join-jane-street/internships/trading/", "typical day"),
                ("IMC, US internships", "https://www.imc.com/us/careers/students-graduates/internships", "three phases"),
                ("Jane Street, interviewing", "https://www.janestreet.com/join-jane-street/interviewing/", "one application, no deadline, no cover letter"),
                ("Jane Street, FTTP New York", "https://www.janestreet.com/apply-fttp-nyc/"), ("Jane Street, FTTP", "https://www.janestreet.com/join-jane-street/programs-and-events/fttp/", "costs covered"),
                ("Jane Street, programs and events", "https://www.janestreet.com/join-jane-street/programs-and-events/", "AMP"),
                ("Two Sigma, 2027 quantitative researcher intern", "https://careers.twosigma.com/careers/JobDetail/New-York-New-York-United-States-Quantitative-Researcher-Intern-2027-Summer/13945"),
                ("Hudson River Trading, internship posting", "https://www.hudsonrivertrading.com/careers/job/?gh_jid=8052083"),
                ("IMC, 2027 quant internship", "https://www.imc.com/us/careers/jobs/4907399101"), ("IMC, graduate quantitative researcher", "https://www.imc.com/us/careers/jobs/4907368101"),
                ("DRW, quantitative trading analyst intern", "https://www.drw.com/work-at-drw/listings/quantitative-trading-analyst-intern-3375090"), ("DRW, quantitative researcher", "https://www.drw.com/work-at-drw/listings/quantitative-researcher-3481214"),
                ("Citadel, quantitative research intern", "https://www.citadel.com/careers/details/quantitative-research-analyst-intern-us/", "pay, 11 weeks"),
                ("Schonfeld, 2027 quantitative research intern", "https://job-boards.greenhouse.io/schonfeld/jobs/8498386"),
                (*DISC, "deadline and class years"),
                ("Citadel Securities, Women's Datathon", "https://www.citadelsecurities.com/careers/programs-and-events/datathons/apply-womens-datathon/"),
                ("Five Rings graduate trader, Built In copy", "https://builtin.com/job/campus-full-time-2027-quantitative-trader/13465488"),
                ("GTS, quantitative trader 2027", "https://careers-gtsx.icims.com/jobs/1608/job?mobile=true&needsRedirect=false"),
                ("Five Rings, 2027 campus full time", "https://job-boards.greenhouse.io/fiveringsllc/jobs/5255334008"),
                ("Tower Research, summer 2027 quant intern", "https://www.tower-research.com/open-positions/?gh_jid=8024128", "pay, cities"),
                ("IMC, 2027 research analyst intern", "https://job-boards.eu.greenhouse.io/imc/jobs/4823946101", "pay, majors, June 7 start"))),
        ],
        faqs=[
            ("How much do quant interns make?", "At the top trading firms, about $4,500 to $5,800 a week in 2027 postings. Smaller groups pay less. Schonfeld's Greenwich seat lists $90,000 to $120,000 annualized, about $1,731 to $2,308 a week."),
            ("Can a freshman get a quant internship?", "A few firms take first-years. Two Sigma has run a first-year internship, and Jane Street and Citadel run short programs with spring 2027 dates. Treat those as the way in."),
            ("Do quant firms only hire from top schools?", "No posting we read limits you to a list of schools. Contest results and real coding projects help if recruiters do not visit your campus."),
            ("What GPA do you need for a quant internship?", "Most postings we read do not state one. GTS asks for 3.6 or higher for its graduate role. Test results count for more."),
            ("Is it too late for summer 2027?", "For the largest trading firms, mostly. Schonfeld, Tower Research and IMC's research analyst seat were open on January 2, 2027. Firms hire until full, so apply now, not next month."),
        ],
        related=["jane-street-internship", "citadel-internship", "sales-and-trading-internship", "hedge-fund-internship", "mental-math-finance-interviews", "sophomore-finance-internships", "finance-internships-for-freshmen", "risk-management-internship"],
        cta=("Ten minutes of timed math a day, free. It is a common first screen at trading firms.", "Train mental math", "#train"),
    ),

    # ================================================================ 9. RESTRUCTURING
    dict(
        slug="restructuring-internship", parent="what-is-restructuring-investment-banking",
        h1="Restructuring internship: banks, advisers, pay and the waterfall",
        title="Restructuring Internship 2027 and 2028: Pay, Dates | M&A Prep",
        desc="Restructuring internships pay up to $120,000 annualized. See who is hiring for 2027 and 2028, bankers vs advisers, and a recovery waterfall to practice.",
        short="A restructuring internship puts you on teams that help companies that cannot pay their debts. PJT and Lazard list $120,000 annualized for summer 2028, about $2,308 a week, and Guggenheim lists $110,000. Lazard's last day is January 14, 2027. Few summer 2027 seats are left, so juniors should widen to advisers and valuation teams.",
        lede=["Restructuring is one of the most technical internships in banking, and most students never look at it. You learn who gets paid when there is not enough money for everyone, and you read legal documents that most bankers skip.",
              "There are two very different versions of a restructuring internship. Pick the right one first, because the interviews are not the same."],
        sections=[
            ("Two jobs with one name", tbl(["", "Restructuring banker", "Turnaround adviser"], [
                ["Firms", "Houlihan Lokey, PJT, Lazard, Evercore, Piper Sandler, Ducera", "Alvarez and Marsal, FTI, AlixPartners, Ankura"],
                ["Works on", "The debt: new loans, swaps, sales, who gets what", "The company: cash, costs, daily operations"],
                ["Main tool", "Recovery waterfall and a debt model", "13-week cash flow forecast"],
                ["Where you sit", "Mostly your office", "Often at the client, sometimes in a warehouse"],
                ["Interview", "Harder technicals on debt and bankruptcy", "Accounting, cash and how you handle people"],
                ["Later paths", "Distressed and credit funds", "CFO track, operations, private equity portfolio teams"]])),
            ("Pay by posting", tbl(PAYHEAD, [
                ["Houlihan Lokey, Financial Restructuring, New York", "Summer 2028, now closed", "$120,000 annualized", yr(120000)],
                ["PJT, Restructuring and Special Situations", "Summer 2028", "$120,000 annualized", yr(120000)],
                ["Lazard, Restructuring and Liability Management", "Summer 2028, 9 weeks", "About $120,000 annualized", yr(120000)],
                ["Guggenheim, Restructuring, New York", "Summer 2028", "$110,000 annualized", yr(110000)],
                ["Piper Sandler, New York", "Summer 2027, job board copy, since removed", "$110,000 annualized", yr(110000)],
                ["Alvarez and Marsal, seven US cities", "Summer 2028", "$25 to $35 an hour", hr2(25, 35)],
                ["Ankura, New York", "Summer 2027, closed Sep 20, 2026", "$34 an hour", hr(34)]])
             + p("Banks pay more per week. Advisers put you in front of a real company sooner.")),
            ("If you are 19, 20, 21, 18 or 17: tap yours", qa([
                ("I'm 19, a sophomore. What is open?", "This is your window for summer 2028. PJT posted its restructuring seat in December for fall 2028 to spring 2029 graduates. Guggenheim posted its own on December 1. Lazard takes applications through January 14, 2027 and reads them as they come. Houlihan Lokey has closed. Alvarez and Marsal posted December 17, 2026 for Dallas, New York, Atlanta, Scottsdale, Houston, Los Angeles and Troy, Michigan. Apply to all four this week, then learn the waterfall below."),
                ("I'm 20, a junior. Is summer 2027 gone?", f"Mostly. Piper Sandler had a New York restructuring seat for December 2027 to June 2028 graduates. The job board copy is gone, so check its careers page. Houlihan Lokey had two nearby seats open on January 2: portfolio valuation in San Francisco, and financial due diligence in New York for accounting majors. After that, look at regional turnaround firms, bankruptcy groups at accounting firms, court-appointed trustees and {a('corporate-banking-internship', 'bank workout teams')}. A summer in {a('private-credit-internship', 'credit')} is just as good on a resume."),
                ("I'm 21, a senior. Can I start here?", "Yes, but the pure restructuring jobs are thin now. Houlihan Lokey listed class of 2027 analyst jobs in New York at $120,000 and Minneapolis at $100,000 to $120,000, and neither shows on its own site anymore. It did have a due diligence job in Houston open on January 2, at $75,000 to $85,000, for accounting majors on the CPA track. Try turnaround advisers too. Strong accounting helps there more than a banking internship."),
                ("I'm 18, a freshman. What helps?", "Take accounting early and do well in it. Then pick one public company in trouble and follow it for a semester: its debt, its cash, its deadlines. One page a month. Almost nobody your age has that."),
                ("I'm 17. Is there anything for me?", "No internships. But court papers in big bankruptcies are public, and the first-day statement explains in plain English how a company got into trouble. Read one about a store you know. It is better than any textbook at your stage.")])),
            ("What fills the ten weeks", tbl(["Banker intern", "Adviser intern"], [
                ["Map every piece of debt: size, rate, due date, what backs it", "Build next week's cash forecast from bank records and unpaid bills"],
                ["Read loan agreements and list what lenders can block", "Compare last week's forecast to what happened, and explain the gap"],
                ["Update recoveries each time value or debt changes", "Call store or plant managers to find out what a number means"],
                ["Prepare pages for creditor meetings", "Prepare the weekly report lenders read"]])
             + p("Alvarez and Marsal's 2028 posting names 13-week cash flow models directly. Thirteen weeks is one quarter, long enough to see trouble coming and short enough to be right.")),
            ("The waterfall: who gets paid?",
             problem("Find the fulcrum", "Example. A company in bankruptcy is worth $500M. It owes $60M for bankruptcy costs and rescue financing, $300M to first-lien lenders, $150M to second-lien lenders and $200M to unsecured creditors. Who gets what? What if it is worth $600M?",
                     [("Costs and rescue loan", "Paid first", "$60M, 100%"), ("First lien", "$440M left", "$300M, 100%"),
                      ("Second lien", "$140M left for $150M", f"<b>$140M, {fall(500)[2][1] * 100:.0f}%</b>"), ("Unsecured", "Nothing left", "$0"),
                      ("At $600M: second lien", "$240M left", "$150M, 100%"), ("At $600M: unsecured", "$90M left for $200M", f"<b>$90M, {fall(600)[3][1] * 100:.0f}%</b>")],
                     f"The fulcrum is the first group that is not paid in full. At $500M it is the second lien. At $600M it is the unsecured creditors. That group often ends up owning the company, so everyone fights about value. If you hold the second lien, you argue the company is worth less. Say that and you sound like you have done this. Full version: {a('bankruptcy-recovery-waterfall', 'recovery waterfall')}.")),
            ("Open and upcoming right now", op((), text=r"Restructuring|Ducera|Alvarez|FTI|AlixPartners|Ankura", limit=10)),
            ("How to prepare in two weeks",
             tbl(["Days", "Do"], [
                 ["1 to 3", f"Learn the order of claims, and what secured means. Use {a('restructuring-interview-questions', 'restructuring interview questions')}"],
                 ["4 to 6", "Do the waterfall at five different values until you can see the fulcrum move"],
                 ["7 to 9", "Pick one real company in trouble. Write down its debt, cash and next due date from its filings"],
                 ["10 to 12", "Learn the menu: extend the debt, swap it for shares, sell pieces, raise rescue money, file"],
                 ["13 to 14", "Say your answer to \"what should this company do?\" in two minutes"]])
             + script_block("Example answer: why restructuring?", "\"I like that the answer is not obvious and everyone at the table wants something different. I followed one retailer this fall. The business still made money, but a loan came due that it could not replace. I kept asking who gives up what, and I'd like to do that for a living.\"")
             + p(f"Use a company you truly followed. More examples: {a('why-restructuring-answer', 'why restructuring')}.")),
            ("When times are good, is there work?",
             p("Yes, less of it. Many deals now happen without a court: Houlihan's posting names liability management, capital solutions and distressed sales next to restructurings. Interns still see live work. The bigger risk is a slow team, so ask how many mandates the group is on.")),
            ("After the summer",
             p(f"Restructuring analysts are wanted by distressed debt funds and private credit teams, because they can read a loan agreement. If you do not get an offer back, {a('no-return-offer-finance', 'start here')}. If you want to compare it with regular M&amp;A work, see {a('investment-banking-groups-explained', 'IB groups explained')}.")),
            ("Sources", sources(
                ("Houlihan Lokey, 2028 Financial Restructuring", "https://hl.wd1.myworkdayjobs.com/en-US/Campus/job/XMLNAME-2028-Summer-Financial-Analyst---Financial-Restructuring--Class-of-2029----New-York_R3678", "pay, types of work"),
                ("PJT, 2028 Restructuring and Special Situations", "https://pjtpartners.wd1.myworkdayjobs.com/en-US/Students/job/XMLNAME-2028-Summer-Analyst---Restructuring---Special-Situations_R0003624-2", "pay, graduation dates"),
                (*LAZ_RX, "pay, last day January 14, 9 weeks"), (*PIPER_RX, "pay"),
                ("Guggenheim, 2028 Restructuring summer analyst", "https://guggenheim.wd1.myworkdayjobs.com/en-US/Guggenheim_Careers_Campus/job/XMLNAME-2028-Guggenheim-Securities-Investment-Banking-Summer-Analyst---New-York-Capital-Structure-Advisory-Group--Restructuring-_14976-1", "pay"),
                HLSF,
                ("Houlihan Lokey, summer 2027 financial due diligence, New York", "https://hl.wd1.myworkdayjobs.com/en-US/Campus/job/New-York-NY-USA/Summer-2027-Financial-Analyst--Class-of-2028---Transaction-Advisory-Services---Financial-Due-Diligence---Multiple-Locations_R2918"),
                ("Houlihan Lokey, class of 2027 financial due diligence, Houston", "https://hl.wd1.myworkdayjobs.com/en-US/Campus/job/Houston-TX-USA/XMLNAME-2027-Financial-Analyst--Class-of-2027---Transaction-Advisory-Services---Financial-Due-Diligence---Houston_R3872", "pay, CPA track"),
                ("Alvarez and Marsal, 2028 Restructuring and Turnaround", "https://careers.alvarezandmarsal.com/jobs/18295495-summer-analyst-restructuring-and-turnaround-nacr", "pay, cities, cash flow work"),
                ("Ankura 2027 intern, Simplify copy", "https://simplify.jobs/p/0162f9a1-fad4-4bd6-abb4-96fc20be2b4d/University-Intern"),
                ("AlixPartners, internships", "https://www.alixpartners.com/careers/students-and-recent-graduates/internships/", "2027 is closed"),
                ("Houlihan Lokey class of 2027, New York, Meterwork copy", "https://meterwork.com/job/financial-analyst-class-of-2027-financial-restructuring-new-york_at_houlihan-lokey_YBY3C"),
                ("Houlihan Lokey class of 2027, Minneapolis, LinkedIn", "https://www.linkedin.com/jobs/view/financial-analyst-class-of-2027-financial-restructuring-minneapolis-at-houlihan-lokey-4443979854"))),
        ],
        faqs=[
            ("How much do restructuring interns make?", "Restructuring banks list $110,000 to $120,000 annualized, about $2,115 to $2,308 a week. Turnaround advisers list $25 to $35 an hour, which is $1,000 to $1,400 for 40 hours."),
            ("Do you need to know bankruptcy law?", "No. You need the order of who gets paid, the difference between Chapter 7 (sell everything) and Chapter 11 (keep running and fix the debt), and strong accounting."),
            ("Is restructuring harder to get than regular banking?", "The technical questions are harder. If you can walk through a waterfall out loud and say where the fulcrum is, you are already well prepared."),
            ("Where are restructuring internships outside New York?", "Alvarez and Marsal's 2028 posting covers Dallas, Atlanta, Scottsdale, Houston, Los Angeles and Troy, Michigan, as well as New York. Houlihan Lokey has also posted restructuring jobs in Minneapolis."),
        ],
        related=["restructuring-interview-questions", "bankruptcy-recovery-waterfall", "what-is-restructuring-investment-banking", "private-credit-internship", "investment-banking-internship", "lazard-internship", "evercore-internship", "accounting-interview-questions"],
        cta=("Lazard's last day is January 14. Practice waterfall and credit questions free before you hit submit.", "Practice restructuring questions", "#train"),
    ),

    # ================================================================ 10. PRIVATE CREDIT
    dict(
        slug="private-credit-internship", parent="finance-internships",
        h1="Private credit internship: who hires, what it pays, how to prepare",
        title="Private Credit Internship 2027 and 2028: Pay, Firms | M&A Prep",
        desc="Private credit internships at Audax, Blue Owl, KKR, Oaktree and more: pay for 2027 and 2028, when they open, and a leverage and coverage check to practice.",
        short="A private credit internship is a summer on a team that lends money to companies instead of buying them. Audax Private Debt and Jefferies Finance list $110,000 annualized for summer 2028, Blue Owl lists $2,115 a week and Bain Capital $2,100. KKR's page gives January 2, 2027 as opening day. For summer 2027, HPS and Oaktree have closed.",
        lede=["Private credit means loans made by investment funds, not banks. It has grown into a career of its own, and firms now hire students straight into it. If you treat it as a backup for private equity, interviewers can tell.",
              "The private credit internship rewards a certain kind of person: one who asks \"what could go wrong?\" before \"how big could this get?\""],
        sections=[
            ("How it differs from the jobs next door", tbl(["", "Private credit", "Private equity", "Bank lending"], [
                ["You are", "The lender", "The owner", "The lender"],
                ["Best case", "You get your money back with interest", "You multiply your money", "You get your money back with interest"],
                ["Main question", "Can they pay if things go badly?", "How much can this grow?", "Does it fit the bank's rules?"],
                ["Intern output", "A credit memo", "An LBO model", "A credit memo and a covenant check"],
                ["Read more", "This page", a("private-equity-internship", "PE internships"), a("corporate-banking-internship", "Corporate banking internships")]])),
            ("Posted pay", tbl(PAYHEAD, [
                ["Audax Private Debt, New York", "Summer 2028", "$110,000 annualized", yr(110000)],
                ["Jefferies Finance, private credit, New York", "Summer 2028", "$110,000 annualized", yr(110000)],
                ["Blue Owl, alternative credit", "Summer 2028", "At least $2,115 a week", "$2,115"],
                ["Bain Capital, Credit and Special Situations, Boston", "Summer 2028", "$2,100 a week", "$2,100"],
                ["Oaktree, Los Angeles", "Summer 2027, closed Dec 20, 2026", "$50 an hour", hr(50)],
                ["HPS", "Summer 2027, closed Oct 31, 2026", "$28.50 to $35 an hour, plus a $4,000 summer bonus", hr2(28.5, 35)],
                ["State Street, leveraged finance, Boston", "Summer 2027, now closed", "$41,600 to $65,000 annualized", yr2(41600, 65000)],
                ["Conning, credit research, Hartford", "Summer 2027, open Jan 2", "$25 an hour", hr(25)]])),
            ("How close are you to a seat?",
             p("Sorted by distance, not by age.")
             + tbl(["Who", "Distance", "What to do"], [
                 ["<b>Sophomore, 19</b>", "Closest. Summer 2028 is open now", "Audax, Jefferies Finance, Blue Owl and Bain Capital are posted. Bain takes current sophomores with a 3.6 GPA. KKR lets you pick three, so use one on Private Credit or Leveraged Credit. Fidelity's direct lending internship in Chicago takes applications this winter"],
                 ["<b>Junior, 20</b>", "Close, if you widen the search", f"HPS, Oaktree and State Street have closed 2027. Conning's credit research seat in Hartford was still open January 2. Then try insurance company investment teams, regional banks and {a('restructuring-internship', 'restructuring')}. All of them teach you to read a loan"],
                 ["<b>Senior, 21</b>", "One step away", f"Take a credit seat anywhere: a bank's credit training program, ratings, leveraged finance. Those are common first steps toward a fund. {a('finance-rotational-programs', 'Rotational programs')} at banks often include a credit stop"],
                 ["<b>Freshman, 18</b>", "Two years out", "Work somewhere that extends credit: a local bank branch, a credit union, a car dealer's finance desk. Ask why people get turned down"],
                 ["<b>High school senior, 17</b>", "Far, and that is fine", "Learn what interest really costs. Take a $1,000 balance, a 25% rate, and work out what is owed after a year with no payments. Then ask what a lender would want to know about you"]])),
            ("Open and upcoming right now", op(("Buy side",), firm=r"Charlesbank|Apollo|KKR|Blackstone|Audax|Oaktree|Barings|Hayfin|Atlas SP|Waterfall", limit=12)
             + p("Ares told students its applications tend to open around January, March and August. Its 2028 posting broke that pattern: it ran November 30 to December 16, 2026. Dates move, so turn on alerts.")),
            ("What you do from Monday to Friday", tbl(["Step in a deal", "Your part", "What seniors check"], [
                ["A buyout firm asks for a loan", "Summarize the company on one page", "Did you say how it makes money in one sentence?"],
                ["First look", "Spread three years of financials. Work out leverage and coverage", "Are the \"adjustments\" to EBITDA believable?"],
                ["Diligence", "Call notes, customer lists, competitor checks", "What did you find that the seller did not mention?"],
                ["Credit memo", "Draft the risks section", "Is the worst risk first?"],
                ["After the loan", "Update the monthly report on companies already in the fund", "Who is getting close to a limit?"]])
             + p("Jefferies Finance says its analysts work on teams of three to five and write the approval memos. That is a lot of writing for a finance job.")),
            ("Practice: would you make this loan?",
             problem("The five-minute credit check", "Example. A company earns $30M of EBITDA and wants to borrow $135M at 10%, repaying 1% of the loan each year. It spends $4M on equipment and $3M on taxes. A buyer is paying $300M for it. The loan says debt cannot go above 6x EBITDA. Is it safe?",
                     [("Leverage", "$135M ÷ $30M", "4.5x"), ("Interest coverage", "$30M ÷ $13.5M", "2.2x"),
                      ("After equipment, taxes and repayment", "$23M ÷ ($13.5M + $1.35M)", "1.55x"),
                      ("Loan against value", "$135M ÷ $300M", "45%"),
                      ("EBITDA where the 6x limit trips", "$135M ÷ 6", "<b>$22.5M, a 25% drop</b>"),
                      ("EBITDA where cash just covers everything", "$4M + $3M + $13.5M + $1.35M", "<b>$21.85M, a 27% drop</b>")],
                     "Good answer: \"Principal looks safe, because the value would have to fall by more than half. My worry is the limit. It trips after a 25% drop, and cash runs short at 27%, so we would get almost no warning. I'd ask for 5.5x, which trips at an 18% drop. I'd also check that the $30M is real. If $6M of it is hopeful add-backs, true leverage is 5.6x.\" (Taxes are held flat to keep it simple.)")
             + p(f"Brush up with {a('what-is-ebitda', 'what is EBITDA')} and {a('lbo-interview-questions', 'LBO questions')}. Lenders look at the same model from the other side.")),
            ("Say no well",
             script_block("Example answer: tell me about a loan you would not make", "\"A restaurant chain. Coverage looked fine at 2 times, but almost all of the growth came from opening new sites, and sales at older ones were falling. If openings stop, so does the story. I'd rather lend less against the older stores only.\"")
             + p("In equity interviews you pitch what to buy. In credit, a smart no is just as strong. Prepare one yes and one no. Attach a one-page credit memo to your application and put the risks first."),
             ),
            ("What comes after",
             p(f"The next step is analyst at the same fund, or two years in leveraged finance or restructuring and then a fund. Ask about hours, since firms do not publish them. The upside is steadier and lower than private equity. {a('private-equity-vs-investment-banking', 'PE vs IB')} and {a('investment-banking-career-path', 'the IB career path')} help you see where credit sits.")),
            ("Sources", sources(
                ("Audax Private Debt, 2028 summer analyst", "https://job-boards.greenhouse.io/audaxprivatedebt/jobs/4764330005", "pay, documents"),
                ("Jefferies Finance, 2028 private credit", "https://jefferies.tal.net/vx/lang-en-GB/mobile-0/appcentre-1/brand-4/candidate/so/pm/1/pl/2/opp/2039-2028-Jefferies-Finance-Summer-Analyst-Program-New-York-Private-Credit/en-GB", "pay, team size, memos"),
                ("Blue Owl, 2028 alternative credit intern", "https://blueowl.wd1.myworkdayjobs.com/en-US/blue_owl_private/job/Alternative-Credit-Intern---Summer-2028_R-102509"),
                (*KKRFAQ, "January 2 opening, three applications"),
                ("Bain Capital, 2028 Credit", "https://baincapital.wd1.myworkdayjobs.com/en-US/External_Public/job/XMLNAME-2028-Credit-Summer-Analyst_REQ_108450", "pay, sophomores, GPA"),
                ("Bain Capital, 2028 Special Situations", "https://baincapital.wd1.myworkdayjobs.com/en-US/External_Public/job/XMLNAME-2028-Special-Situations-Summer-Analyst_REQ_108440", "pay"),
                ("Oaktree 2027 internships, Brookfield careers site", "https://brookfield.wd5.myworkdayjobs.com/en-US/brookfield/job/XMLNAME-2027-Summer-Internships--Investment_2026-599"),
                ("HPS, intern job board", "https://job-boards.greenhouse.io/hpsinterns"),
                ("State Street, 2027 leveraged finance intern", "https://statestreet.wd1.myworkdayjobs.com/en-US/Global/job/State-Street-Investment-Management---Global-Leveraged-Finance-Intern---2027-Summer_R-800756"),
                ("Conning, 2027 credit research intern", "https://conning.wd503.myworkdayjobs.com/en-US/conningcareers/job/Credit-Research-Intern--Summer-2027-_JR1133"),
                ("Ares, early careers", "https://www.ares.com/us/careers/early-careers", "usual opening months"),
                ("Ares, 2028 summer intern", "https://aresmgmt.wd1.myworkdayjobs.com/en-US/External/job/XMLNAME-2028-Summer-Intern_R8842", "November 30 to December 16"),
                (*FIDAM, "direct lending internship, Chicago"))),
        ],
        faqs=[
            ("How much do private credit interns make?", "Large funds list about $110,000 annualized for summer 2028, or about $2,115 a week. Summer 2027 postings ranged from $25 an hour at Conning to $50 an hour at Oaktree."),
            ("Is private credit easier to get into than private equity?", "The firms do not publish acceptance rates, so nobody can say. Show that you like lending itself. Do not call it your backup in the interview."),
            ("What do private credit interviews ask?", "Walk me through how you would decide on this loan. What is a covenant? Which matters more, leverage or coverage? When would a lender prefer a slower-growing company? Expect a short case like the one above."),
            ("Can you get a private credit internship as a sophomore?", "For the summer after junior year, yes, and you apply now. For this summer, look at local banks and credit unions. They teach the same first lesson: who pays back and who does not."),
            ("Which cities have private credit internships?", "New York shows up most in the postings above. Los Angeles (Oaktree, Ares), Chicago (Ares, Fidelity) and Boston (Bain Capital) also have seats."),
        ],
        related=["private-equity-internship", "restructuring-internship", "corporate-banking-internship", "apollo-internship", "kkr-internship", "lbo-interview-questions", "what-is-ebitda", "junior-year-finance-internships"],
        cta=("Credit desks open quietly and close fast. Get an email when one goes up. Free.", "Track credit internships", "#recruit"),
    ),
]

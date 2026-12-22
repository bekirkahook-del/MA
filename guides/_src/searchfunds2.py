#!/usr/bin/env python3
"""Search fund guides, second set (Dec 22, 2026): jobs, accelerators, the model, finding a company, the LOI,
quality of earnings, SBA loans, valuing a small business, seller financing and Europe.

Extends searchfunds.py and uses the same Stanford and Yale numbers. SBA rules are from SOP 50 10 8.1 (in force
since October 1, 2026). Small-business multiples are from the Q3 2026 Market Pulse and BizBuySell reports.
Worked examples are labeled illustrative and are computed below, not typed in.
Built by career_build.py together with the other career pages.
"""
import datetime

from careerkit import a, card, mail, ol, openings, p, problem, qa, script_block, sources, tbl, ul

PILLAR = "what-is-a-search-fund"
CTA = ("Search fund interviews test valuation, LBO math and deal judgment. Practice them free, 5 minutes at a time.", "Start training free")
ADVICE = "This page is for learning. It is not legal, tax or lending advice."

STAN = ("Stanford GSB, 2026 Search Fund Study (Case E967)", "https://www.gsb.stanford.edu/faculty-research/case-studies/2026-search-fund-study-selected-observations")
IESE = ("IESE Business School, International Search Funds 2026 (ST-689-E)", "https://www.iese.edu/media/research/pdfs/ST-0689-E")
YALE = ("Yale School of Management, Decomposing the Search Fund Model (Nov 2026)", "https://som.yale.edu/sites/default/files/2026-11/Decomposing-the-Search-Fund-Model-into-Elementary-Concepts.pdf")
SOP = ("SBA, SOP 50 10 8.1 (effective October 1, 2026)", "https://legacy.sba.gov/document/sop-50-10-lender-development-company-loan-programs")
SBA7 = ("US Small Business Administration, 7(a) loans", "https://www.sba.gov/loans/7a-loans/")
SBAFEE = ("SBA Information Notice 5000-881797, FY 2027 fees", "https://www.sba.gov/document/information-notice-5000-881797-fy-2027-7a-program-fees/")
FED = ("Federal Reserve, H.15 interest rates", "https://www.federalreserve.gov/releases/h15/")
PULSE = ("IBBA and M&A Source, Market Pulse Q3 2026", "https://businessbrokerexpertsinc.com/wp-content/uploads/2026/11/2026_Q3-Market-Pulse-Report.pdf")
BBS = ("BizBuySell, Insight Report Q3 2026", "https://www.bizbuysell.com/insight-report/")
BBFEE = ("BizBuySell, business broker fees", "https://www.bizbuysell.com/learning-center/article/business-broker-fees/")
AXIAL = ("Axial, Dead Deal Report on 2025's broken LOIs", "https://www.axial.net/forum/dead-deal-report-unpacking-2025s-broken-lois/")
IBBA = ("IBBA, glossary of business brokerage terms", "https://www.ibba.org/resource-center/glossary/")
LIVEOAK = ("Live Oak Bank, business acquisition loans", "https://www.liveoak.bank/business-loans/acquisition-loans/")
MUNERA = ("Munera Capital, SBA acquisition loan timeline (Dec 2026)", "https://www.muneracapital.com/learn/guides/sba-loan-timeline")
SFP = ("Search Fund Partners, active searchers", "https://www.searchfunds.net/searchers")
HERITAGE = ("Heritage Search Partners, investment associate", "https://jobs.ashbyhq.com/heritage-holding/3faa9a3d-566e-4962-9ee9-4d5aad4eb5e3")
SATURN = ("Saturn Five, operations analyst (JobLeads)", "https://www.jobleads.com/us/job/operations-analyst--denver--e271c903668de51849b190f79943c4db9")
MEADOW = ("Meadow Equity Partners, chief of staff", "https://www.chiefofstaff.network/jobs/chief-of-staff-meadow-equity-partners-yg6")
ALPINE = ("Alpine Investors, 2028 sourcing internship", "https://jobs.ashbyhq.com/alpine-internships/f92a6ba8-95d2-4972-91b1-44c2d4d4e9fa/application")
NAUTIC = ("Nautic Partners, business development analyst intern (Babson)", "https://career.babson.edu/jobs/nautic-partners-business-development-analyst-intern/")
MIRANTE = ("Mirante Partners, sourcing intern (CafeRemote)", "https://www.caferemote.com/jobs/mirante-partners-private-equity-sourcing-intern")
KINTARRA = ("Kintarra, buyside acquisitions internship (LSU Alexandria)", "https://careercenter.lsua.edu/jobs/kintarra-technologies-buyside-deal-acquisitions-internship-investment-sourcing-paid-remote/")
EXECCAP = ("ExecCap Advisors, winter 2027 internship post", "https://www.linkedin.com/posts/execcap-advisors_execcapadvisors-internship-privateequity-activity-7534315539939123200-6Tzh")
GLEN = ("Glendenning Partners, sourcing associate posting", "https://career.rady.ucsd.edu/jobs/glendenning-partners-sourcing-associate/")

LBOCALC = '<a href="/tools/lbo-calculator/">LBO calculator</a>'
XLS = '<a href="/tools/excel-templates/">free Excel templates</a>'


# ---------------------------------------------------------------- shared math
def split(basis, pref, years, equity, cap=0.25):
    """Same waterfall as searchfunds.py: preferred return first, then the searcher earns a third of `cap` at close,
    a third over 4 years and a third on an investor IRR ladder from 20% to 35%."""
    first = min(equity, basis * (1 + pref) ** years)
    common = equity - first
    s = cap
    for _ in range(200):
        inv = first + common * (1 - s)
        irr = (inv / basis) ** (1 / years) - 1
        step = min(max((irr - 0.20) / 0.15, 0), 1)
        s = 0.5 * s + 0.5 * cap / 3 * (1 + min(years / 4, 1) + step)
    inv = first + common * (1 - s)
    return dict(first=first, common=common, share=s, searcher=common * s, inv=inv, moic=inv / basis, irr=(inv / basis) ** (1 / years) - 1)


def monthly(principal, rate, years):
    """Level monthly payment."""
    r, n = rate / 12, years * 12
    return principal * r / (1 - (1 + r) ** -n)


D = lambda x: f"${x:,.0f}"
K = lambda x: f"${x / 1e3:,.0f}K"
MM = lambda x: f"${x:.1f}M"
MM2 = lambda x: f"${x:.2f}M"

# ---- jobs: what is left in a search budget after the searcher's own pay (Stanford medians and averages)
BUDGET, PAY = 550_000, 148_000
LEFT = BUDGET - 2 * PAY
assert LEFT == 254_000

# ---- accelerators: what a skipped step-up is worth (illustrative)
STEP_EXTRA = 550_000 * 0.5
STEP_FV = STEP_EXTRA * 1.08 ** 5
STEP_SEARCHER = STEP_FV * 0.25


# ---- the model: $8.0M revenue, 25% margin, 6.0x
def model(g=0.08, exit_mult=6.0):
    rev, margin, tax, rate, note_rate = 8.0, 0.25, 0.25, 0.09, 0.06
    e0 = rev * margin
    price, fees, senior = 6.0 * e0, 0.5, 2.5 * e0
    note = 0.10 * price
    cash_eq = price + fees - senior - note
    basis = cash_eq + 1.5 * 0.55
    amort, bal, cash, rows = senior / 7, senior, 0.0, []
    for y in range(1, 6):
        last, rev = rev, rev * (1 + g)
        e = rev * margin
        da = capex = 0.02 * rev
        interest = bal * rate + note * note_rate
        taxes = tax * max(e - da - interest, 0)
        nwc = 0.10 * (rev - last)
        fcf = e - interest - taxes - capex - nwc
        bal -= amort
        cash += fcf - amort
        rows.append(dict(y=y, rev=rev, e=e, interest=interest, taxes=taxes, capex=capex, nwc=nwc, fcf=fcf, bal=bal, cash=cash, dsc=e / (interest + amort)))
    ev = rows[-1]["e"] * exit_mult
    eq = ev - bal - note + cash
    return dict(e0=e0, price=price, fees=fees, senior=senior, note=note, cash_eq=cash_eq, basis=basis, amort=amort, rows=rows, ev=ev, eq=eq, w=split(basis, 0.08, 5, eq))


MD = model()
W = MD["w"]
LASTR = MD["rows"][-1]
assert abs(MD["senior"] + MD["note"] + MD["cash_eq"] - MD["price"] - MD["fees"]) < 1e-9
assert abs(W["searcher"] + W["inv"] - MD["eq"]) < 1e-9
assert 0.185 < W["irr"] < 0.20  # the example is built to land just under the 20% hurdle
MROW = lambda name, key, f=MM2: [name] + [f(r[key]) for r in MD["rows"]]
SENS = []
for _g in (0.0, 0.04, 0.08, 0.12):
    row = [f"{_g:.0%} growth"]
    for _x in (5.0, 6.0, 7.0):
        _w = model(_g, _x)["w"]
        row.append(f'{_w["irr"] * 100:.0f}% / {MM2(_w["searcher"]) if _w["searcher"] > 0.004 else "$0"}')
    SENS.append(row)
CASHBACK = W["inv"] / (MD["cash_eq"] + 0.55)

# ---- finding a company: the funnel (illustrative rates)
WEEKLY, WEEKS = 50, 60
CONTACTS = WEEKLY * WEEKS
REPLY = CONTACTS * 0.05
CALLS = REPLY * 0.5
LOIS = 2.5
assert (CONTACTS, REPLY, CALLS) == (3000, 150, 75)

# ---- LOI: comparing two offers, and the exclusivity clock
NOTE_B = 900_000 * 0.06 / (1 - 1.06 ** -5)
PV_NOTE = NOTE_B * (1 - 1.10 ** -5) / 0.10
PV_EARN = 500_000 * 0.5 / 1.10 ** 2
PV_B = 4_200_000 + PV_NOTE + PV_EARN
SIGN = datetime.date(2027, 1, 11)
END60 = SIGN + datetime.timedelta(days=60)
assert END60 == datetime.date(2027, 3, 12)

# ---- quality of earnings: seller's number against the accountant's
NI, INT, TAX, DA = 540, 35, 25, 140
REP = NI + INT + TAX + DA
ADD = [("Owner paid $260K, a hired manager costs $160K", 100, True), ("One lawsuit, settled, with invoices", 60, True), ("Family vehicles and phones", 30, True),
       ("\"One-time\" website rebuild, billed in each of the last 3 years", 40, False), ("Owner's daughter on payroll, who runs the office full-time", 55, False)]
SELLER = REP + sum(x[1] for x in ADD)
OK = REP + sum(x[1] for x in ADD if x[2])
QOE = OK - 35 - 45
MULT = 4.5
assert (REP, SELLER, OK, QOE) == (740, 1025, 930, 850)
PGAP = (SELLER - QOE) * MULT


# ---- SBA loan example
def fee(loan):
    """FY 2027 upfront guaranty fee for a 7(a) loan of $700,001 to $5M with the 75% guaranty."""
    g = loan * 0.75
    return 0.035 * min(g, 1e6) + 0.0375 * max(g - 1e6, 0)


assert round(fee(5e6)) == 138_125  # matches the SBA's own example
SPRICE, SOTHER, SEBITDA = 3_500_000, 250_000, 880_000
SLOAN = 3e6
for _ in range(100):  # the fee is part of the project, so solve for the loan
    SLOAN = 0.9 * (SPRICE + SOTHER + fee(SLOAN))
STOTAL = SPRICE + SOTHER + fee(SLOAN)
SEQ = 0.10 * STOTAL
assert abs(SLOAN + SEQ - STOTAL) < 0.01
RATE = 0.0725 + 0.03
SPAY = 12 * monthly(SLOAN, RATE, 10)
SDSC = SEBITDA / SPAY
SNEED = 1.25 * SPAY
SDROP = 1 - SNEED / SEBITDA
STRESS = [[f"{r:.2%}", D(monthly(SLOAN, r, 10)), D(12 * monthly(SLOAN, r, 10)), f"{SEBITDA / (12 * monthly(SLOAN, r, 10)):.2f}x"] for r in (0.0925, 0.1025, 0.1125)]

# ---- valuing a small business
V = [("Net income", 190), ("Owner's salary", 140), ("Payroll tax and benefits on that salary", 20), ("Interest", 15), ("Depreciation", 45), ("Owner's personal truck", 12), ("One-time lawsuit", 28)]
SDE = sum(x[1] for x in V)
MGR = 120
AEB = SDE - MGR
assert (SDE, AEB) == (450, 330)
LOW, HIGH = SDE * 2.8, SDE * 3.3
VMAXDEBT = AEB * 1000 / 1.25
VMAXLOAN = VMAXDEBT / (12 * monthly(1, RATE, 10))

# ---- seller note schedules
NP, NR = 400_000, 0.06
NPAY = monthly(NP, NR, 5)
SCHED, _bal = [], NP
for _y in range(1, 6):
    _open, _int = _bal, 0.0
    for _m in range(12):
        i = _bal * NR / 12
        _int += i
        _bal -= NPAY - i
    SCHED.append([str(_y), D(_open), D(12 * NPAY), D(_int), D(12 * NPAY - _int), D(abs(_bal) if abs(_bal) < 1 else _bal)])
NINT = 60 * NPAY - NP
assert abs(_bal) < 0.01
SBY = 190_000
SBY_END = SBY * 1.06 ** 10
SBY_PV = SBY_END / 1.10 ** 10
TLOAN = 12 * monthly(1_200_000, RATE, 10)
TN5, TN7 = 12 * monthly(150_000, 0.06, 5), 12 * monthly(150_000, 0.06, 7)
TE = 280_000
T5, T7, T0 = TE / (TLOAN + TN5), TE / (TLOAN + TN7), TE / TLOAN
assert T5 < 1.25 < T7 < T0


GUIDES = [
    # =============================================================== 1. JOBS
    dict(
        slug="search-fund-jobs", parent=PILLAR,
        h1="Search fund jobs: who hires analysts, associates and operators",
        title="Search Fund Jobs: Analyst, Associate, Operator | M&A Prep",
        desc="Search fund jobs for students and new grads: who really hires, posted pay from $70,000, roles at companies searchers buy, and dates through early 2027.",
        short="Most search fund jobs are not at the search fund. A searcher has about two years of cash and rarely hires full-time. The real seats are at small companies after they are bought, at firms that own many small companies, and at investors who back searchers. One current analyst posting pays $70,000 to $80,000 for 0 to 4 years of experience.",
        lede=["Type \"search fund jobs\" into a job board and you mostly get unpaid internships. The paid full-time work exists, but it sits one step over from where people look.",
              f"If you want the internship version, start with {a('search-fund-internship', 'search fund internships')}. This page is about real jobs, plus the few student roles that lead to one."],
        sections=[
            ("Five seats, and what each one asks for",
             tbl(["Seat", "Real example (December 2026)", "Experience", "Pay as posted"], [
                 ["Operations analyst across many small companies", "Saturn Five, Denver. Tracks 30+ companies with $2M to $10M of EBITDA", "0 to 4 years", "$70,000 to $80,000 base, 10% bonus"],
                 ["Chief of staff to an owner-CEO", "Meadow Equity Partners, Chicago. Owns testing labs", "3 to 10 years", "$100,000 to $125,000 base, 20% to 50% bonus"],
                 ["Associate at a fund that backs searchers", "Heritage Search Partners, Boston or New York. 75+ minority investments", "3+ years, MBA not required", "Not stated"],
                 ["Sourcing analyst at a PE firm", "Alpine Investors, Austin. Calls owners all day", "Summer 2028, for Spring 2029 graduates", "Not stated"],
                 ["Part-time sourcing for one searcher", "Glendenning Partners, remote", "None", "$25 an hour, about 10 hours a week"]])
             + p("Saturn Five and Meadow are not search funds. They buy and hold small companies, which makes the daily work close to what you would do for a searcher after a deal. The Glendenning deadline was December 20, so treat it as a pay marker for the next one.")),
            ("Why the searcher probably can't hire you",
             p(f"Do the math on the budget. Stanford's 2026 study puts the median raise at {D(BUDGET)} per searcher, for a search of about two years. Searchers paid themselves {D(PAY)} a year on average. Two years of that is {D(2 * PAY)}.",
                f"That leaves roughly <b>{D(LEFT)}</b>, or {D(LEFT / 2)} a year, for travel, data tools, benefits, lawyers and accountants. One $70,000 analyst would eat more than half of it. This mixes a median with an average, so it is a sketch. But it explains why the ads say part-time.")
             + p("After a purchase the picture flips. The median company bought in 2024 and 2025 had $8.1 million of revenue and 30 employees. It now has a new CEO, a bank that wants monthly reports, and often no finance person beyond a bookkeeper.")),
            ("Student roles you can apply to right now",
             tbl(["Role", "What the posting says", "Date to know"], [
                 ["ExecCap Advisors, winter cohort", "Remote, 10 to 20+ hours, January 18 to April 30. Unpaid, with a possible $10,000 sourcing bonus. All undergraduates", "Due December 24, 2026"],
                 ["Nautic Partners, business development analyst intern", "Providence, 20 hours a week, $30 an hour, starts January 2027", "Listing ends January 8, 2027"],
                 ["Kintarra, buyside acquisitions intern", "Remote, 10 to 12 hours, paid hourly (rate not given). Says three interns went full-time in 2025", "Listing ends January 16, 2027"],
                 ["Mirante Partners, sourcing intern", "Remote in the US, part-time, can turn into a full-time summer role. Rising juniors and seniors", "Apply by February 13, 2027"],
                 ["Alpine Investors, sourcing summer analyst 2028", "Austin. No finance experience needed. Strong interns can return full-time", "Opens early 2027"]])
             + p("Nautic is a mid-size private equity firm, and Kintarra is an IT company that buys others. Both teach the same skill a searcher needs: finding owners and sorting good companies from bad.")),
            ("Bigger PE programs on the tracker", openings(firm="Riverside|Audax|Alpine", limit=6, title="PE openings")),
            ("How to find the jobs nobody posts",
             ol("<b>List the backers.</b> Search Fund Partners names its active searchers on its site. Check the sites of other backers for the same.",
                "<b>Sort by date of purchase.</b> The best time to write is 3 to 12 months after a deal. Before that the CEO is learning names. Later the reports have been figured out.",
                "<b>Look up the company, not the fund.</b> The job is at \"Smith Fire Safety\", and its page will never say \"search fund\".",
                "<b>Search these titles:</b> chief of staff, operations analyst, finance manager, business analyst, integration associate.",
                "<b>Offer a project first.</b> A small company can say yes to a four-week project much faster than to a salary.")
             + mail("Weekly numbers for [Company], free 2-week trial",
                    "Hi [Name],\nCongratulations on buying [Company] in the spring. I'm a senior at [school] studying accounting, and I'm looking for a first job at a small company with a new owner.\nMost new CEOs I've read about end up building the weekly report themselves. I'd like to take that off you: jobs booked, jobs finished, cash in, cash out and who owes you money, on one page every Monday.\nCould I build version one over two weeks, for free, from exports you already have? If it helps, we can talk about a role from June.\n[Your name]")),
            ("The first 90 days in one of these jobs",
             tbl(["Weeks", "What you build", "Why it matters"], [
                 ["1 to 2", "One page of weekly numbers from the existing software", "The CEO stops guessing"],
                 ["3 to 5", "A 13-week cash forecast", "Loan payments start right away and payroll does not wait"],
                 ["6 to 8", "Profit by customer and by job type", "Small companies often lose money on someone they like"],
                 ["9 to 12", "The monthly package for the board and the bank", "This is the document investors judge the CEO on"]])
             + p("It is a sample plan, and you can use it in an interview. Bring it printed. Then ask which line they would move to week one.")),
            ("Interview answer: \"Why us and not a bank?\"",
             script_block("Sample, 40 seconds", "\"I like the part of finance where the number changes what someone does on Monday. At a bank I'd spend two years describing companies. Here there are 30 people and one person who needs to know if we can afford a second truck. I've done the smaller version: I built a weekly sales sheet for the store I work at, and the manager moved two shifts because of it. I know the name won't help me the way a bank's would. I'm fine with that trade if I'm close to the decisions.\"")
             + p("Swap in your own true story. The last two sentences matter most, because the CEO is wondering if you will leave for a brand name in six months.")),
            ("What to aim for by class year",
             ul("<b>21, senior graduating in 2027.</b> You are the right age for the operations analyst seat. Write to 20 companies in January, after budgets reset. The Heritage type of job comes later, after three years of work.",
                "<b>20, junior.</b> If summer 2027 is still open, a searcher-owned company will take a summer analyst long after banks have closed. Ask in February and March. Mirante's spring role is the backup that can become a summer.",
                "<b>19, sophomore graduating in Spring 2029.</b> Alpine's 2028 sourcing program is written for your exact class. Fill in the interest form now and apply when it opens in early 2027.",
                "<b>18, freshman.</b> Take a part-time list-building role for a semester. It is easier to get than anything with a brand, and it is the experience the later jobs ask about.",
                "<b>17, high school senior.</b> We found no posting open to you. Get a normal job at a small business and learn how it makes money: what sells, who is late paying, what breaks. That is a better story at 19 than a made-up title. Keep a parent in the loop before you send details to anyone you met online.")),
            ("Sources", sources((*SATURN, "duties, pay, experience"), (*MEADOW, "duties, pay, apply-by date"), (*HERITAGE, "experience, investments"), (*ALPINE, "class year and opening window"), (*GLEN, "hourly pay, December 20 deadline"),
                                (*NAUTIC, "pay, hours, dates"), (*KINTARRA, "hours, conversions"), (*MIRANTE, "eligibility and deadline"), (*EXECCAP, "dates and terms"), (*STAN, "raise size, searcher pay, company size"), (*SFP, "list of active searchers"))),
        ],
        faqs=[
            ("Do search funds hire full-time analysts?", "Rarely while they are still searching. The budget covers one or two people. Full-time hiring happens at the company after it is bought, or at investors and holding companies that own many small businesses."),
            ("How much do search fund jobs pay?", "It depends on the seat. A current operations analyst posting pays $70,000 to $80,000 plus a 10% bonus. A chief of staff posting pays $100,000 to $125,000 plus 20% to 50%. Part-time sourcing for one searcher was posted at $25 an hour."),
            ("Can I get a search fund job right after college?", "Yes, on the operating side. Look for 0 to 4 years of experience. Jobs at the investors who back searchers usually ask for about three years of work first."),
            ("Is a search fund associate the same as a private equity associate?", "No. A search fund associate mostly finds and screens companies for one buyer. A PE associate works on several deals for a fund and is paid far more. The screening skill carries over."),
            ("Do these jobs lead to running a company?", "They can. You see how a small company is run from close up, and you meet the investors. Most searchers still get several years of work and often an MBA first. The median searcher is 32."),
        ],
        related=["search-fund-internship", "search-fund-interview-questions", PILLAR, "search-fund-salary", "finance-jobs-without-internship", "private-equity-internship", "finance-internship-after-graduation", "search-fund-accelerators"],
        cta=("These interviews turn on EBITDA, cash and judgment. Get quick at all three, free.", "Start training free"),
    ),
    # =============================================================== 2. ACCELERATORS
    dict(
        slug="search-fund-accelerators", parent=PILLAR,
        h1="Search fund accelerators and incubators: who they take and what they pay",
        title="Search Fund Accelerators: Terms, Equity, Dates | M&A Prep",
        desc="Search fund accelerators compared: Search Fund Accelerator, NextGen, Brydon, Novastone, Kingsway and bETA. Equity up to 25%, fees, 2027 dates, internships.",
        short="A search fund accelerator pays or trains you to find a company, then funds the purchase. Most offer up to 25% of the company's common equity, the same ceiling as a normal solo search, plus a team. Some also pay a salary. Brydon takes six people a year and closes applications January 19, 2027. Almost all want years of work experience.",
        lede=["A normal searcher spends three months raising money from about 13 investors, then works alone. Search fund accelerators skip most of that. One main backer helps you search and brings the money for the purchase.",
              "The word covers very different things, from a paid job to a class with a deposit. Here is what each one publishes about itself."],
        sections=[
            ("The programs side by side",
             tbl(["Program", "What you get", "Equity you can earn", "Who it takes"], [
                 ["Search Fund Accelerator (New Orleans, Denver)", "Boot camp, office, weekly coaching, help with closing. Starts in March or August. Salary not stated", "Up to 25%, with a small slice swapped with your group", "Solo searchers, usually MBAs, with permanent US work authorization"],
                 ["NextGen Growth Partners, CEO-in-Residence", "Four weeks of training, one to two years to search, a contact database of 100,000+ leads, committed money", "Up to 25% of common", "Future CEOs. You may invest up to 10% in your own deal"],
                 ["Brydon Group, CEO-in-Residence", "Salary for up to two years, $30M to $40M of equity to invest", "\"Significant\", no number given", "Six a year, ideally 10+ years after an MBA"],
                 ["Kingsway (listed company)", "Base salary, support from a public parent", "Up to 25% of common, in three parts", "Experienced operators"],
                 ["Novastone Capital Advisors, part-time search", "Search while keeping your job, on a 24-month plan", "Up to 20% carried interest", "Usually 15+ years of work. You pay 5,000 to join and 5,000 a year (dollars, euros or pounds)"],
                 ["New Majority Capital, bETA", "10-week class for underrepresented buyers, with some travel. Training only, no promise of money", "None taken", "People actively buying a small business themselves"]])
             + p("Alpine Investors belongs next to this list. Its CEO-in-Training program has placed 149 people as of February 2026, mostly from MBA programs, into companies Alpine already owns. No search, and no published equity terms.")),
            ("Accelerator or incubator?",
             p("People use the words loosely. Sort programs by who pays whom.")
             + card("They fund you", ["One main investor, training and committed money. Brydon and Kingsway say they pay a salary while you look.", "Examples: Search Fund Accelerator, NextGen, Brydon, Kingsway.", "The catch: that investor also decides whether your deal gets done."], tag="Incubator style")
             + card("You pay them", ["You buy training, a network or access to investors.", "Examples: Novastone's part-time track and bETA.", "The catch: if you never buy a company, you are out the fee."], tag="Program style")),
            ("What bETA really costs",
             p("bETA calls itself free, and it can be. You put $5,000 in escrow and pay a $250 setup fee that does not come back. If you close on a business within 24 months of graduating, the $5,000 is returned.",
                "So the price is $250 if you buy and $5,250 if you don't. Compare that with Stanford's data: 42% of finished searches ended with no company. That number is for investor-backed searchers, so it is only a rough guide, but plan as if you might lose the deposit.",
                "The Spring 2027 groups are in Los Angeles and Washington, DC. Applications closed December 20, 2026. The next session is planned for fall.")),
            ("Work the numbers: does the backer cost you equity?",
             p("In a traditional search, investors who paid for the search are credited with 1.5 times their money when a company is bought. Search Fund Accelerator says it charges no such step-up. What is that worth? An illustrative case with $550,000 of search money:")
             + problem("Value of skipping the step-up", "$550,000 of search money, 8% preferred return, company sold after five years, searcher earns the full 25%.",
                       [("Extra investor credit from the step-up", "$550K × 0.5", D(STEP_EXTRA)), ("What it grows to at 8% for 5 years", f"{D(STEP_EXTRA)} × 1.08<sup>5</sup>", D(STEP_FV)), ("<b>Searcher's 25% of that</b>", f"{D(STEP_FV)} × 25%", f"<b>{D(STEP_SEARCHER)}</b>")],
                       "Nice to have, but small next to the big questions: will this backer say yes to your deal, and can you go elsewhere if they say no?")),
            ("Internships at these programs",
             ul("<b>ExecCap Advisors.</b> An independent sponsor that starts its first ETA accelerator group in June 2027. Winter interns help build it. Remote, unpaid with a possible bonus, open to all undergraduates, due December 24, 2026.",
                "<b>NextGen Growth Partners.</b> Its winter 2027 internship (January 11 to March 19, 15 to 20 hours a week, unpaid) was for MBA students and has closed.",
                "<b>Search Fund Accelerator.</b> Its site describes paid MBA interns for 10 to 12 weeks. An older undergraduate posting asked for 20 hours a week over at least 12 weeks, unpaid, for course credit. We could not confirm a current one.")
             + p(f"Undergraduates usually do better with a solo searcher. See {a('search-fund-internship', 'search fund internships')} for how to reach them.")),
            ("Questions to ask before you sign anything",
             ol("How many people started in each past group, and how many bought a company? Ask for the count, not a percentage.",
                "Who can veto my deal? Can I take it to another investor if you pass?",
                "What do I keep if I leave after 12 months?",
                "Is the equity on common stock only, and what gets paid before me?",
                "Do I owe fees, and when do they stop?",
                "Can I call two people who did not buy a company?")
             + p("Search Fund Accelerator puts its odds of buying a company at 85%, against 50% for a traditional search. NextGen says every individual CEO-in-Residence in its first fund did. Those are the firms' own numbers. Stanford's figure for all concluded US and Canadian searches is 58%.")),
            ("If you are 17 to 21, use this list backwards",
             p("Nobody on it takes a college student as a searcher. What helps is reading what they ask for and working back to today.")
             + tbl(["They ask for", "Start it at", "How"], [
                 ["Proof you can lead people", "17 or 18", "Shift lead, team captain, club president. Be able to say who you hired or let go"],
                 ["Comfort with cold outreach", "18 or 19", "Fundraising, sales or a sourcing internship. Count your calls"],
                 ["A view on an industry", "19 or 20", "One four-page memo on a dull business such as elevator repair or lab testing"],
                 ["Deal basics", "20", f"Build a {a('search-fund-model', 'search fund model')} once from a blank sheet"],
                 ["Work experience", "21 and after", "Take the job that gives you people or profit to manage soonest. Consulting, banking and operations all show up in searcher backgrounds"]])
             + p("Seniors: Search Fund Accelerator, NextGen and Brydon all post their openings with the traits they want. Read one this week and write one true line of proof for each trait. The blanks are your plan for the next five years.")),
            ("Sources", sources(("Search Fund Accelerator, FAQ", "https://www.searchfundaccelerator.com/faq-1", "start months, solo rule, location"), ("Search Fund Accelerator, economics", "https://www.searchfundaccelerator.com/sfa-economics", "equity and no step-up"),
                                ("NextGen Growth Partners, entrepreneurs", "https://nextgengp.com/entrepreneurs/", "terms"), ("NextGen winter 2027 internship, Yale SOM", "https://cdo.som.yale.edu/jobs/ngp-nextgen-growth-partners-mba-associate-internship-winter-2027/", "internship dates"),
                                ("Brydon Group, 2027 CEO-in-Residence", "https://apply.workable.com/the-brydon-group/j/9A7FF0D15A/", "cohort size, dates, experience"), ("Kingsway Financial, Investor Day 2026 transcript", "https://stockanalysis.com/stocks/kwy/transcripts/588836-investor-day-2026/", "pay and equity"),
                                ("Novastone Capital Advisors, executive search program", "https://novastone-ca.com/programs/executive-search/", "fees and carry"), ("New Majority Capital, bETA", "https://nmcbeta.com/beta", "deposit and format"),
                                ("Alpine Investors, 2026 report", "https://alpineinvestors.com/wp-content/uploads/2026/06/FFG26_Report_FINAL.pdf", "CEO-in-Training count"), (*EXECCAP, "accelerator launch and internship"), (*STAN, "success rates, raise size"),
                                note="Checked in December 2026. Success rates marked as the firm's own have not been audited by anyone we could find.")),
        ],
        faqs=[
            ("What is a search fund accelerator?", "A program that helps someone buy and run a small company. Some fund the purchase and may pay you a salary while you look. Others are classes you pay for. The equity ceiling at the funded ones is usually 25%, the same as a traditional solo search."),
            ("Is Search Fund Accelerator a good program?", "It is one of the older ones, with 10 groups so far, and it publishes its terms, which is a good sign. It only takes solo searchers with permanent US work authorization. Talk to past searchers, including ones who did not buy a company."),
            ("When is the Brydon CEO-in-Residence deadline?", "January 19, 2027 for the 2027 group. There is an online information session on January 7, and the group starts May 17, 2027."),
            ("Can a college student join a search fund accelerator?", "Not as a searcher, at any program we checked. They look for years of work, often after an MBA. Students can intern at some of them."),
        ],
        related=["how-to-start-a-search-fund", "search-fund-economics", "search-fund-investors", PILLAR, "self-funded-search-fund", "search-fund-jobs", "entrepreneurship-through-acquisition"],
        cta=CTA,
    ),
    # =============================================================== 3. MODEL
    dict(
        slug="search-fund-model", parent=PILLAR,
        h1="Search fund model explained: build one in Excel, step by step",
        title="Search Fund Model: Excel Steps and Full Example | M&A Prep",
        desc="How to build a search fund model in Excel: sources and uses, debt schedule, searcher equity and returns. One full example worked from price to payout.",
        short=f"A search fund model is a small LBO model with one extra tab: the split between investors and the searcher. In the example here, a $12.0 million purchase at 6.0x EBITDA grows 8% a year and sells at the same multiple. After five years investors make {W['moic']:.1f}x, a {W['irr'] * 100:.0f}% IRR, and the searcher earns about {MM(W['searcher'])}.",
        lede=["You can build a search fund model in an afternoon. It has seven blocks, no circular references and maybe 60 formulas.",
              f"If debt and exit multiples are new to you, read {a('what-is-an-lbo', 'what an LBO is')} first. Everything below is one illustrative deal, computed start to finish, so you can check your own file against it."],
        sections=[
            ("The deal in one table",
             tbl(["Input", "Example", "Where to sanity-check it"], [
                 ["Revenue and margin", "$8.0M at 25%, so $2.0M of EBITDA", "Stanford's median deal: $8.1M and 25%"],
                 ["Price", "6.0x = $12.0M", "Median multiple in 2024 and 2025: 6.2x"],
                 ["Deal costs", "$0.5M", "Lawyers, accountants, lender fees"],
                 ["Bank loan", "2.5x EBITDA = $5.0M at 9%, repaid over 7 years", "Made-up rate. Use a real quote"],
                 ["Seller note", "10% of price = $1.2M at 6%, principal due at exit", f"{a('seller-financing-explained', 'How seller notes work')}"],
                 ["Growth", "8% a year", "Your riskiest guess"],
                 ["Tax, capex, working capital", "25% of taxable profit, 2% of revenue, 10% of added revenue", "Company history"],
                 ["Exit", "Year 5 at 6.0x", "Same as entry. Be suspicious of anything higher"]])),
            ("Block 1: sources and uses",
             tbl(["Uses", "$M", "Sources", "$M"], [
                 ["Purchase price", f"{MD['price']:.1f}", "Bank loan", f"{MD['senior']:.1f}"], ["Deal costs", f"{MD['fees']:.1f}", "Seller note", f"{MD['note']:.1f}"],
                 ["", "", "New investor cash", f"{MD['cash_eq']:.1f}"], ["<b>Total</b>", f"<b>{MD['price'] + MD['fees']:.1f}</b>", "<b>Total</b>", f"<b>{MD['senior'] + MD['note'] + MD['cash_eq']:.1f}</b>"]])
             + p(f"Investor cash is the plug: total uses minus debt. Then add one search fund detail. Say investors spent $0.55M on the search. It converts at 1.5x, or $0.825M. So their preferred equity starts at {MD['cash_eq']:.1f} + 0.825 = <b>${MD['basis']:.3f}M</b>, even though only $6.85M of cash went in.")),
            ("Block 2: five years of cash flow",
             tbl(["$M", "Year 1", "Year 2", "Year 3", "Year 4", "Year 5"], [
                 MROW("Revenue", "rev"), MROW("EBITDA (25%)", "e"), MROW("Less interest", "interest"), MROW("Less cash taxes", "taxes"), MROW("Less capex", "capex"), MROW("Less working capital", "nwc"),
                 MROW("<b>Free cash flow</b>", "fcf")])
             + p("Two shortcuts keep this simple. Interest is charged on the opening balance, so nothing goes in circles. Depreciation equals capex, so taxable profit is EBITDA minus capex minus interest.",
                 f"More on each line in {a('free-cash-flow-explained', 'free cash flow explained')} and {a('net-working-capital-explained', 'net working capital')}.")),
            ("Block 3: debt and cash",
             tbl(["$M", "Year 1", "Year 2", "Year 3", "Year 4", "Year 5"], [
                 MROW("Bank loan, end of year", "bal"), MROW("Cash, end of year", "cash"), MROW("EBITDA ÷ (interest + principal)", "dsc", lambda x: f"{x:.2f}x")])
             + p(f"Principal is $5.0M ÷ 7 = ${MD['amort']:.2f}M a year. Year 1 coverage is {MD['rows'][0]['dsc']:.2f}x. If that line ever drops near 1.2x, the deal has too much debt. In this version spare cash just piles up. In a real deal the bank or the board would have a say.")),
            ("Block 4: the exit and the split",
             problem("Who gets what in year 5", "EBITDA has grown to $2.94M. Sell at 6.0x.",
                     [("Company value", f"${LASTR['e']:.2f}M × 6.0", MM(MD["ev"])), ("Less bank loan", "", f"-{MM(LASTR['bal'])}"), ("Less seller note", "", f"-{MM(MD['note'])}"), ("Plus cash", "", f"+{MM(LASTR['cash'])}"),
                      ("<b>Equity</b>", "", f"<b>{MM(MD['eq'])}</b>"), ("Investors' 8% preferred, first in line", f"${MD['basis']:.3f}M × 1.08<sup>5</sup>", MM(W["first"])), ("Left for common stock", "", MM(W["common"])),
                      ("Searcher's share", "2 of 3 tranches = 16.7%", f"<b>{MM(W['searcher'])}</b>"), ("Investors, total", "preferred + 83.3% of common", f"<b>{MM(W['inv'])}</b>"), ("Investor return", f"{MM(W['inv'])} ÷ ${MD['basis']:.2f}M over 5 years", f"<b>{W['moic']:.1f}x, {W['irr'] * 100:.0f}% IRR</b>")],
                     f"The searcher can earn 25%, but the last third only starts to pay when investors clear a 20% IRR. This deal lands at {W['irr'] * 100:.0f}%. Missing by one point costs the searcher that whole tranche.")
             + p(f"Measured on actual cash in ($6.85M) the investors made {CASHBACK:.1f}x. Always say which base you used. The mechanics of the split are in {a('search-fund-economics', 'search fund economics')}.")),
            ("Block 5: the table people will argue about",
             tbl(["Investor IRR / searcher payout", "Exit at 5.0x", "Exit at 6.0x", "Exit at 7.0x"], SENS)
             + p("Read down the middle column. With no growth, five years of work as CEO pays the searcher almost nothing on top of salary, and investors still make 9%. That gap is the point of the structure: investors are paid first.",
                 "Read across the 8% row. One turn of multiple moves the searcher by $0.5M to $0.6M. You control growth more than you control what a buyer will pay, so spend your time there.")),
            ("How to lay it out in Excel",
             tbl(["Tab", "What goes in it", "A formula to know"], [
                 ["Inputs", "Every assumption, blue font, one place only", "None. Nothing is calculated here"],
                 ["S&amp;U", "The table in block 1", "Investor cash = SUM(uses) - bank loan - seller note"],
                 ["Operating", "Revenue to free cash flow", "=Prior revenue*(1+growth)"],
                 ["Debt", "Opening, paid, closing, interest", "=MIN(opening balance, scheduled payment)"],
                 ["Returns", "Exit, preferred, common, split", "=MIN(equity, basis*(1+8%)^years)"],
                 ["Tables", "Sensitivity", "Data &gt; What-If &gt; Data Table"]])
             + p(f"Want a shortcut? Our {XLS} include an LBO model and an IRR calculator, and the {LBOCALC} checks your returns in the browser. Build your own once anyway. Interviewers can tell.")
             + card("Five checks before you show anyone", ["Sources equal uses.", "Loan balance never goes below zero.", "Investor payout plus searcher payout equals total equity.", "Set growth to 0% and the multiple to 6.0x. Your IRR should read 9%.", "Change one input. If a number on another tab does not move, it was typed in."], tag="Checks")),
            ("Which version to build at your age",
             ul("<b>17.</b> Blocks 1 and 4 on paper with no debt payoff. Buy at $12.0M, sell at $17.6M, and work out who gets what. It is a strong project for a business or statistics class.",
                "<b>18 and 19.</b> All five blocks in Excel, copying the numbers here until yours match. It takes most people a weekend.",
                "<b>20.</b> Do it from blank with a real small company: a local gym chain, a lab, a trucking firm. Use a public filing or a made-up summary you label as made up. Bring one printed page to interviews.",
                "<b>21.</b> Add monthly cash for year one. That is what a new CEO needs in the first weeks, and it is the version that gets you hired at a company a searcher just bought.")),
            ("Three questions you may get about it",
             qa([("Why does the searcher get almost nothing at 0% growth?", "The preferred return keeps compounding at 8%. After five years it needs about $10.5M before common stock gets a dollar. With flat earnings and debt paydown only, there is little left."),
                 ("Where does the return come from in the base case?", f"EBITDA growth adds $0.94M × 6.0 = $5.6M. Paying down the bank loan adds $3.6M, and cash builds by $3.3M. Take off the $0.5M of deal costs and equity rises from $5.8M to {MM(MD['eq'])}. The multiple adds nothing because it did not change."),
                 ("What would you change first if the bank said no?", "Lower the loan and raise the seller note or the equity. Then check coverage and IRR again. A lower price fixes both, so ask for that too.")])
             + p(f"More drills in {a('paper-lbo-practice-problems', 'paper LBO practice problems')}. {ADVICE}")),
            ("Sources", sources((*STAN, "median deal, multiple, margin, raise size"), (*YALE, "structure: preferred return, step-up, three tranches"), note="The deal is invented. Its size follows Stanford's medians, the split follows Yale's description, and every result was calculated in code.")),
        ],
        faqs=[
            ("What is a search fund model?", "A spreadsheet that shows what happens to the money when a searcher buys, runs and sells one company. It covers the purchase, the debt, yearly cash flow, the exit and the split between investors and the searcher."),
            ("How is it different from an LBO model?", "The purchase, debt and cash flow parts are the same. A search fund model adds search capital with its 1.5x credit, an 8% preferred return and the searcher's three-part equity."),
            ("Is there a free search fund model template?", f"Start from a simple LBO template and add the split at the end. We have {XLS} with an LBO model and an IRR calculator, both free."),
            ("What IRR should a search fund model show?", "Base cases that need 35% to look good are a warning sign. Stanford's 2026 study shows 33.9% across all funds, but that falls to about 20% without the top 10%."),
            ("Do interns build these models?", "Sometimes, once a letter of intent is signed. Most of an intern's time goes to finding companies. Being able to update one safely still sets you apart."),
        ],
        related=["search-fund-economics", "what-is-an-lbo", "paper-lbo-practice-problems", "irr-moic-cheat-sheet", "lbo-value-creation-bridge", "search-fund-interview-questions", "self-funded-search-fund", "free-cash-flow-explained"],
        cta=("Test yourself on LBO math and returns, five minutes at a time. Free.", "Start training free"),
    ),
    # =============================================================== 4. FINDING A BUSINESS
    dict(
        slug="how-to-find-a-business-to-buy", parent=PILLAR,
        h1="How to find a business to buy: brokers, listings and cold outreach",
        title="How to Find a Business to Buy: Brokers to Outreach | M&A Prep",
        desc="How to find a business to buy: listing sites, brokers and direct outreach compared, with the funnel math from 3,000 owners to one deal and a letter to copy.",
        short="There are three ways to find a business to buy: listing sites, brokers and writing to owners directly. Plan on volume. Searchers contact thousands of owners, have real talks with somewhere between a few dozen and 100, and buy one. At 50 new companies a week, 3,000 contacts takes 60 weeks. Most small deals on the market sell for well under $1 million.",
        lede=["The question of how to find a business to buy sounds like a shopping question. It is closer to a sales job. Someone has to write 50 good messages a week for a year.",
              "That someone is often an intern. If you want to work for a searcher, this page is your training manual."],
        sections=[
            ("Three channels compared",
             tbl(["", "Listing sites", "Brokers and bankers", "Direct outreach"], [
                 ["What it is", "Public ads, such as BizBuySell", "People hired by the seller to run a sale", "You write to owners who are not selling yet"],
                 ["Speed", "Today", "Weeks", "Months"], ["Competition", "Anyone with a browser", "Other buyers on the same email list", "Often just you"],
                 ["What it costs you", "Free to browse", "Seller usually pays the commission", "Your time, plus data tools"],
                 ["Typical size", "Mostly small", "Small to mid-size", "Whatever you target"],
                 ["Good for", "Learning prices", "Real sellers with papers ready", "The best companies"]])
             + p("Searchers outside the US and Canada scored their sources from 1 (never used) to 5 (used only that). Their own research and outreach scored 4.0. Brokers scored 3.3. Investment banks scored 2.2 and trade shows 2.0. Most people use a mix.")),
            ("What is for sale right now",
             p("BizBuySell counted 2,132 closed sales in the third quarter of 2026, reported by brokers. The median business sold for $350,000 and made $156,000 a year for its owner.")
             + tbl(["Group", "Share of sales", "Median price", "Median cash flow"], [
                 ["Under $1 million", "78%", "$250,000", "$123,000"], ["Over $1 million", "22%", "$1.8 million", "$559,000"]])
             + p("Compare that with the $2.5 million of EBITDA in the median search fund deal. Public listings mostly show companies too small for a traditional searcher. They fit a buyer using their own money and an SBA loan far better.")),
            ("The funnel, worked backwards from one deal",
             problem("How many owners do you need to contact?", "These rates are illustrative. Your own numbers after 500 messages are worth more than anyone's average.",
                     [("Weeks of outreach", "50 new companies a week", f"{WEEKS} weeks"), ("Owners contacted", f"{WEEKLY} × {WEEKS}", f"<b>{CONTACTS:,}</b>"), ("Owners who reply", "5%", f"{REPLY:.0f}"), ("Real conversations", "half of the replies", f"{CALLS:.0f}"),
                      ("Signed letters of intent", "about 1 in 30 conversations", f"{LOIS}"), ("Companies bought", "", "<b>1</b>")],
                     "The 2.5 is real: in Stanford's study, searchers who bought a company signed that many on average. Yale's guide describes the same shape: thousands contacted, up to about 100 serious talks, one purchase.")
             + p("Look at where one extra point helps. Raise the reply rate from 5% to 6% and you get 15 more conversations from the same 3,000 names. That is why searchers care so much about a clean list and a good first line.")),
            ("Step 1: write the rules before the list",
             tbl(["Rule", "Example", "Where to check it"], [
                 ["Industry", "Fire alarm inspection", "Trade association member lists"], ["Place", "Ohio, Indiana, Kentucky", "State license lookups"], ["Size", "15 to 60 employees", "LinkedIn headcount, website team page"],
                 ["Age", "Founded before 2005", "State business registry"], ["Owner", "One family, no private equity owner", "News search, website footer"], ["Repeat revenue", "Yearly inspections required by code", "Services page"]])
             + p("Use sources you can explain. If you cannot say where a name came from, the searcher cannot trust it.")),
            ("Step 2: write to the owner like a person",
             mail("[Company name] and the next owner",
                  "Dear Ms. [Name],\nI work with [Searcher], who is looking to buy and run one inspection company in the Midwest. She would move there and run it herself.\nYou have been licensed in Ohio since 1998 and you still do your own school contracts. That is the kind of company she wants.\nIf you have ever wondered what happens to the business after you, would you take a 15-minute call with her? If now is wrong, I can check back in a year.\n[Your name], analyst for [Searcher], [phone]")
             + p("Three things make it work: a true detail about the company, a real person who will run it, and an easy no. Never pretend to be a customer, and never say you are someone you are not.",
                 "Owners are usually not ready. Market Pulse found that 86% to 90% of sellers had planned for less than a year or not at all. Retirement was the top reason for selling. So \"check back in a year\" is a real plan. Put it in the calendar.")),
            ("Step 3: work with brokers",
             ul("<b>Know who pays.</b> BizBuySell's guide says 10% to 15% of the price up to about $1 million is typical, with a lower rate above that, and the seller generally pays.",
                "<b>Be easy to believe.</b> Brokers get many curious people. Send three lines: what you buy, where the money comes from, how fast you answer.",
                "<b>Reply the same day.</b> Closed deals of $2 million to $5 million drew an average of 4.3 offers in Q3 2026. Below $500,000, about half drew only one.",
                "<b>Ask why it is for sale and what happened to the last buyer.</b> Among sales in the $2 million to $5 million range that failed, 43% fell apart after a signed letter of intent.")),
            ("Mini case: pursue, call or pass?",
             p("Three made-up listings. Decide before you open the answers. Search funds usually want repeat revenue and no giant customer.")
             + tbl(["Listing", "Revenue", "Owner's cash flow", "Asking", "Detail"], [
                 ["A. Commercial pest control", "$1.6M", "$420K", "$1.35M", "22 years old, monthly contracts, biggest customer 6%"],
                 ["B. Restaurant", "$900K", "$150K", "$450K", "Lease ends in 14 months"], ["C. Machine shop", "$3.1M", "$700K", "$2.9M", "One customer is 48% of sales"]])
             + qa([("A. Pest control", f"Pursue. The ask is 1.35 ÷ 0.42 = {1.35 / 0.42:.1f}x cash flow, near the 3.3x median for deals of $1 million to $2 million. Contracts repeat and no customer matters too much. First question: who does the selling?"),
                   ("B. Restaurant", f"Pass. The ask is {450 / 150:.1f}x, above the 2.39x average BizBuySell shows for restaurants, and the lease could end the business."),
                   ("C. Machine shop", f"One call. The ask is {2.9 / 0.7:.1f}x for a company that could lose half its sales with one email. Ask how long that customer has been there and if there is a contract. If not, pass or cut the price hard.")])),
            ("Who can do what, ages 17 to 21",
             tbl(["Age", "Your job in the search", "Proof you can show"], [
                 ["17", "Lists only. Pick one trade in your county and record 25 companies with year founded and services", "The sheet, with a source for each row"],
                 ["18", "Lists plus the first draft of letters that someone else signs", "Reply rate on a batch of 200"], ["19", "Run one industry from research to first replies", "A two-page memo on why that industry"],
                 ["20", "Sit in on owner calls, screen broker packages", "Ten one-paragraph pass or pursue notes"], ["21", "Own the channel: brokers, follow-ups, weekly report", "Conversations per month, before and after you"]])
             + p("If you are under 18, do not call or meet owners on your own. Do the research, and let the adult you work for make contact.",
                 f"Next step after a good call is usually a {a('letter-of-intent-to-buy-a-business', 'letter of intent')}. To sort prices quickly, use {a('how-to-value-a-small-business', 'how to value a small business')}. {ADVICE}")),
            ("Sources", sources((*BBS, "sales counts, prices, restaurant multiple"), (*BBFEE, "commission range and who pays"), (*PULSE, "offers per deal, failed sales, planning, medians"), (*IESE, "source scores from 1 to 5"), (*STAN, "LOIs signed, deal size"), (*YALE, "funnel shape"),
                                note="Checked in December 2026. BizBuySell figures are deals reported voluntarily by brokers. Market Pulse surveyed 251 brokers and advisors about 162 deals.")),
        ],
        faqs=[
            ("What is the best website to find a business to buy?", "BizBuySell tracks about 50,000 businesses for sale and recently sold, so it is the best place to learn prices. Good companies above $1 million of earnings are more often found through brokers, bankers or direct letters."),
            ("How long does it take to find a business to buy?", "For search funds, the median from launch to closing is 21 months in the 2024 and 2025 group. We found no solid figure for people buying small local businesses with their own money."),
            ("Do buyers pay business brokers?", "Usually not. The seller generally pays. A buyer who hires a broker to search for them pays separately, and BizBuySell mentions flat fees of $5,000 to $25,000."),
            ("What is a proprietary deal?", "One you found yourself, before the owner hired anyone to sell. It usually means fewer rival buyers. It also means messy records and an owner who may change their mind."),
        ],
        related=["search-fund-internship", "how-to-start-a-search-fund", "letter-of-intent-to-buy-a-business", "how-to-value-a-small-business", "self-funded-search-fund", "search-fund-jobs", "cold-email-investment-banking"],
        cta=("Know in 30 seconds if a price makes sense. Practice valuation free.", "Start training free"),
    ),
    # =============================================================== 5. LOI
    dict(
        slug="letter-of-intent-to-buy-a-business", parent=PILLAR,
        h1="Letter of intent to buy a business: what goes in it, with a sample",
        title="Letter of Intent to Buy a Business: Sample + Terms | M&A Prep",
        desc="What a letter of intent to buy a business says, which parts bind you, how long exclusivity lasts, a plain sample outline, and why signed LOIs still die.",
        short="A letter of intent to buy a business sets the price, structure and timeline before the expensive work starts. Most of it is not binding. Usually four parts are: exclusivity, confidentiality, who pays costs and which state's law applies. Exclusivity often runs 30 to 90 days, while closing tends to take two to four months after signing.",
        lede=["A letter of intent to buy a business is two to five pages long and gets signed before anyone has checked the numbers. It feels like the finish line. It is closer to the start of an audit.",
              f"Interns get pulled in at this exact moment, because the work triples overnight. {ADVICE} Real letters go through a lawyer who does small deals."],
        sections=[
            ("What binds and what doesn't",
             tbl(["Term", "Usually binding?", "What it means in practice"], [
                 ["Price and structure", "No", "Can change after diligence, and often does"], ["Closing date", "No", "A goal"], ["Conditions, such as getting a loan", "No", "Your list of ways out"],
                 ["<b>Exclusivity (no-shop)</b>", "<b>Yes</b>", "The seller can't talk to other buyers for a set number of days"], ["<b>Confidentiality</b>", "<b>Yes</b>", "You can't tell the seller's staff or customers"],
                 ["<b>Costs</b>", "<b>Yes</b>", "Usually each side pays its own"], ["<b>Governing law</b>", "<b>Yes</b>", "Which state's courts decide a fight"], ["Break-up fee", "Rare at this stage", "One side pays if it walks"]])
             + p("One trap has its own court case. If the letter says both sides will \"negotiate in good faith\", that promise can be enforced even when the price is not. In SIGA v. PharmAthene (2013), Delaware's top court held that a party who broke that duty could owe the profits the other side expected. So lawyers read that phrase very carefully.")),
            ("How long is exclusivity?",
             tbl(["Source", "Typical length"], [
                 ["Kegler Brown, Ohio law firm", "Often 30 to 90 days"], ["Baker McKenzie, US guide", "Commonly 30 to 60 days"], ["Braverman Law, for founder-owned companies of $5M to $30M", "30 to 60 days"], ["A real letter filed with the SEC in December 2025, $8M price", "60 days"]])
             + problem("Does 60 days get you to closing?", f"You sign on Monday, January 11, 2027 with 60 days of exclusivity.",
                       [("Exclusivity ends", "January 11 + 60 days", "March 12, 2027"), ("Median time from LOI to closing", "Market Pulse, Q3 2026", "2 to 4 months"), ("Likely closing window", "", "March 11 to May 11, 2027")],
                       "On the slow end you run out two months early. Ask for 60 days plus an automatic 30 if you are still working and have a lender letter. Sellers will want proof of progress in return.")),
            ("A sample outline in plain words",
             p("We wrote this to teach the parts. It is a skeleton for a class or a mock deal and should not be signed.")
             + card("Letter of intent: [Buyer] and [Company]", [
                 "<b>1. What we are buying.</b> All of the assets (or all of the stock) of [Company], free of debt.",
                 "<b>2. Price.</b> $3,500,000, based on trailing EBITDA of $880,000. If diligence shows a different EBITDA, we will talk about the price.",
                 "<b>3. How we pay.</b> $3,300,000 in cash at closing from a bank loan and our equity, plus a $200,000 seller note.",
                 "<b>4. Working capital.</b> The business comes with a normal level of receivables, inventory and payables. We will agree on a number before closing.",
                 "<b>5. Your role after closing.</b> You will help as a consultant for six months.",
                 "<b>6. What has to happen first.</b> Our review of the books, a bank commitment, the landlord's consent, and a signed purchase agreement.",
                 "<b>7. Timing.</b> We aim to close within 90 days.",
                 "<b>8. Exclusivity (binding).</b> For 60 days you will not talk to other buyers.",
                 "<b>9. Confidentiality (binding).</b> Neither side tells employees, customers or suppliers without the other's consent.",
                 "<b>10. Costs and law (binding).</b> Each side pays its own costs. The law of [state] applies.",
                 "<b>11. Everything else is not binding.</b> Only sections 8, 9 and 10 create legal duties."], tag="Sample outline")
             + p("Look at section 3 with an SBA loan in mind. Since October 1, 2026 the SBA bans earnouts paid to the seller, limits the seller to 24 months as a consultant, and counts a seller note toward the down payment only if it gets no payments during the loan. A letter that breaks those rules has to be rewritten later, when you have less room to ask.")),
            ("Which offer would the seller take?",
             p("An illustrative seller gets two letters on the same day. Offer A is $5.0 million in cash. Offer B says $5.6 million.")
             + problem("What is Offer B worth today?", "Discount future payments at 10%, because they might not arrive.",
                       [("Cash at closing", "", "$4,200,000"), ("$900,000 seller note, 5 yearly payments at 6%", f"5 payments of {D(NOTE_B)}", D(PV_NOTE)), ("$500,000 earnout in 2 years, 50% likely", "$250,000 ÷ 1.10<sup>2</sup>", D(PV_EARN)), ("<b>Value today</b>", "", f"<b>{D(PV_B)}</b>")],
                       f"The headline gap is $600,000. The real gap is about {K(PV_B - 5e6)}. Many owners would take the certain cash. And a buyer using an SBA loan could not offer the earnout at all.")),
            ("Why signed letters still die",
             p("Axial studied 75 deals that broke after a signed letter in 2025. It names one main reason for each.")
             + tbl(["Main reason", "Share of broken deals"], [["Problems found in diligence, outside the earnings report", "25.3%"], [f"{a('quality-of-earnings-report', 'Quality of earnings')} showed lower EBITDA", "21.3%"], ["Price or structure talks failed", "14.7%"], ["Seller backed out", "13.3%"], ["Financing fell through", "10.7%"], ["The business got worse", "8.0%"]])
             + p("Search funds see it constantly. Outside the US and Canada, the average searcher in 2024 and 2025 signed close to six letters. Those who ended up buying a company signed 4.6. In Stanford's US data, searchers who bought signed 2.5.",
                 "Broken search fund deals in Axial's group had been in exclusivity for 70 days on average. That is ten weeks of work, plus legal and accounting bills.")),
            ("What an intern does in the 48 hours after signing",
             ol("Build the request list: three years of tax returns, monthly financials, customer list by sales, payroll, leases, licenses, insurance.",
                "Set up a shared folder with numbered sections, and a tracker showing what arrived and what is missing.",
                f"Put the letter's terms into the {a('search-fund-model', 'model')} so price, loan and seller note match the paper.",
                "Count the days. Put the end of exclusivity on everyone's calendar with a warning two weeks before.",
                "Keep your mouth shut. The seller's employees usually do not know. One careless LinkedIn message can end a deal.")
             + p("Can you name these five from memory? That is a complete answer to \"What happens after an LOI is signed?\" in an interview.")),
            ("How students at each age can use this",
             tbl(["Year", "Use it for"], [
                 ["21, senior", "Expect one question on it in any search fund, lower mid-market bank or PE interview. Lead with price, structure, exclusivity, conditions"],
                 ["20, junior", "Take a public deal letter from the SEC's site and mark each line binding or not. That is a strong interview sample"],
                 ["19, sophomore", "Run the two-offer problem above with your own discount rate and explain why it changes the answer"],
                 ["18, freshman", "Learn four words: exclusivity, diligence, contingency, close"],
                 ["17", "Do a mock deal in class. One group sells a pizza shop, one buys it, both sign a one-page version"]])),
            ("Sources", sources(("Kegler Brown, deal protection provisions", "https://www.keglerbrown.com/publications/deal-protection", "exclusivity length"), ("Baker McKenzie, US private M&A guide", "https://resourcehub.bakermckenzie.com/en/resources/global-private-ma-guide-limited/north-america/united-states-of-america/topics/preliminary-documents", "what binds, break fees"),
                                ("Braverman Law, letters of intent (July 2026)", "https://bravermanlawfirm.com/m-a/letter-of-intent-business-sale/", "the four binding parts"), ("Sheppard Mullin on SIGA v. PharmAthene", "https://www.sheppardhealthlaw.com/2013/09/articles/mergers-and-acquisitions/when-is-a-non-binding-term-sheet-or-letter-of-intent-enforced-as-a-binding-contract/", "good faith duty"),
                                ("SEC filing, Exousia Pro letter of intent (Dec 2025)", "https://www.sec.gov/Archives/edgar/data/1492448/000155335025000218/maji_ex6z25.htm", "a real letter"), (*AXIAL, "why letters break, days in exclusivity"), (*PULSE, "months from LOI to closing"), (*IESE, "letters signed"), (*STAN, "letters signed, US"), (*SOP, "earnout ban, consultant limit, standby notes"))),
        ],
        faqs=[
            ("Is a letter of intent to buy a business legally binding?", "Mostly no, partly yes. Price and structure usually are not. Exclusivity, confidentiality, costs and governing law usually are. The letter should say which is which, and a lawyer should check it."),
            ("Can a seller back out after signing a letter of intent?", "Often, yes, because the sale itself is not agreed yet. They still have to respect exclusivity and confidentiality. In Axial's 2025 sample, 13.3% of broken deals ended because of the seller's decision."),
            ("Do you pay a deposit with a letter of intent?", "It varies. Small deals run by brokers sometimes ask for one. Searchers buying larger companies usually offer their time and diligence spending instead. If you pay one, the letter should say when you get it back."),
            ("What is the difference between an LOI and a purchase agreement?", "The LOI is a short outline signed before diligence. The purchase agreement is the long, fully binding contract signed at or near closing."),
            ("How many LOIs does a searcher sign?", "In Stanford's US and Canada data, 2.5 on average for those who bought a company. In IESE's international data for 2024 and 2025 it was 4.6 for those who bought and 8.2 for those who did not."),
        ],
        related=["how-to-find-a-business-to-buy", "quality-of-earnings-report", "search-fund-model", "sba-loan-to-buy-a-business", "seller-financing-explained", "how-to-start-a-search-fund", "net-working-capital-explained"],
        cta=("Deal terms come up in every interview. Practice explaining them out loud, free.", "Start training free"),
    ),

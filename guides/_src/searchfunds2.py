#!/usr/bin/env python3
"""Search fund guides, second set (Dec 22, 2026; refreshed Jan 2, 2027): jobs, accelerators, the model, finding a company, the LOI,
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
ALPINV = ("Alpine Investors, summer 2028 investing internship", "https://jobs.ashbyhq.com/alpine-internships/15c49853-cf48-4356-a01c-bae4bcaa1dbb")
ROARK = ("Roark Capital, 2028 summer analyst", "https://job-boards.greenhouse.io/roarkcapitalgroup/jobs/5442468008")
BAINPE = ("Bain Capital, 2028 Path into Private Equity", "https://baincapital.wd1.myworkdayjobs.com/en-US/External_Public/job/XMLNAME-2028-Summer-Analyst--Path-into-Private-Equity_REQ_108451-1")
GLEN = ("Glendenning Partners, sourcing associate, winter 2027 (now closed)", "https://jobs.dover.com/glendenning-partners/ceb11a9c-35f6-4c66-939f-bb81c298aded")
HLPARIS = ("Houlihan Lokey, 6-month off-cycle internship, Paris", "https://hl.wd1.myworkdayjobs.com/en-US/Campus/job/Paris-France/XMLNAME-6-Month-Off-Cycle-Internship---Corporate-Finance--M-A-_R3827")
EXECCAP = ("ExecCap Advisors, winter 2027 internship post", "https://www.linkedin.com/posts/execcap-advisors_execcapadvisors-internship-privateequity-activity-7534315539939123200-6Tzh")

def go(src, text):
    """Link a role in a table straight to its posting."""
    return f'<a href="{src[1].replace("&", "&amp;")}" rel="noopener">{text}</a>'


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
        desc="Search fund jobs for students and new grads: who really hires, posted pay from $70,000, roles at companies searchers buy, and early 2027 deadlines.",
        short="Most search fund jobs are not at the search fund. A searcher has about two years of cash and rarely hires full-time. The real seats are at small companies after they are bought, at firms that own many small companies, and at investors who back searchers. One current analyst posting pays $70,000 to $80,000 for 0 to 4 years of experience.",
        lede=["Type \"search fund jobs\" into a job board and you mostly get unpaid internships. The paid full-time work exists, but it sits one step over from where people look.",
              f"If you want the internship version, start with {a('search-fund-internship', 'search fund internships')}. This page is about real jobs, plus the few student roles that lead to one."],
        sections=[
            ("Five seats, and what each one asks for",
             tbl(["Seat", "Real example (posted in late 2026)", "Experience", "Pay as posted"], [
                 ["Operations analyst across many small companies", "Saturn Five, Denver. Tracks 30+ companies with $2M to $10M of EBITDA", "0 to 4 years", "$70,000 to $80,000 base, 10% bonus"],
                 ["Chief of staff to an owner-CEO", "Meadow Equity Partners, Chicago. Owns testing labs. Apply before January 26, 2027", "3 to 10 years", "$100,000 to $125,000 base, 20% to 50% bonus"],
                 ["Associate at a fund that backs searchers", "Heritage Search Partners, Boston or New York. 75+ minority investments", "3+ years, MBA not required", "Not stated"],
                 ["Sourcing analyst at a PE firm", "Alpine Investors, Austin. Calls owners all day", "Summer 2028, for Spring 2029 graduates", "Not stated"],
                 ["Part-time sourcing for one searcher", "Glendenning Partners, remote (posting now closed)", "None stated", "$25 an hour, about 10 hours a week"]])
             + p("Saturn Five and Meadow are not search funds. They buy and hold small companies, which makes the daily work close to what you would do for a searcher after a deal. Glendenning is a search fund, and its winter 2027 posting closed on December 20, 2026. Learn from it anyway: step two was a work sample, a list of 50 targets with your method explained.")),
            ("Why the searcher probably can't hire you",
             p(f"Do the math on the budget. Stanford's 2026 study puts the median raise at {D(BUDGET)} per searcher, for a search of about two years. Searchers paid themselves {D(PAY)} a year on average. Two years of that is {D(2 * PAY)}.",
                f"That leaves roughly <b>{D(LEFT)}</b>, or {D(LEFT / 2)} a year, for travel, data tools, benefits, lawyers and accountants. One $70,000 analyst would eat more than half of it. This mixes a median with an average, so it is a sketch. But it explains why the ads say part-time.")
             + p("After a purchase the picture flips. The median company bought in 2024 and 2025 had $8.1 million of revenue and 30 employees. It now has a new CEO, a bank that wants monthly reports, and often no finance person beyond a bookkeeper.")),
            ("Student roles to apply to in January 2027",
             tbl(["Role", "What the posting says", "Date to know"], [
                 [go(NAUTIC, "Nautic Partners, business development analyst intern"), "Providence, 20 hours a week, $30 an hour, starts January 2027", "Listing ends January 8, 2027"],
                 [go(MIRANTE, "Mirante Partners, sourcing intern"), "Remote in the US, part-time, can turn into a full-time summer role. Rising juniors and seniors", "Apply by February 13, 2027"],
                 [go(ALPINE, "Alpine Investors, sourcing summer analyst 2028"), "Austin. Graduating spring 2029. No finance experience needed. Strong interns can return full-time", "Opens early 2027. Interest form is up now"],
                 [go(ALPINV, "Alpine Investors, investing intern 2028"), "San Francisco. Graduating winter 2028 or spring 2029", "Applications open in January 2027"],
                 [go(ROARK, "Roark Capital, summer analyst 2028"), "Atlanta. Buys franchise businesses. 3.7 GPA minimum", "Open now, no close date shown"],
                 [go(BAINPE, "Bain Capital, Path into Private Equity 2028"), "Boston, 10 weeks, $2,100 a week. For current sophomores", "Open now, no close date shown"]])
             + p("None of these is a search fund. They are firms that buy companies. The sourcing roles at Nautic, Mirante and Alpine teach the skill a searcher needs most: finding owners and sorting good companies from bad. The other three are harder to get and teach deal analysis. We checked all six on January 2, 2027.")),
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
            ("Sources", sources((*SATURN, "duties, pay, experience"), (*MEADOW, "duties, pay, apply-by date"), (*HERITAGE, "experience, investments"), (*ALPINE, "class year and opening window"), (*ALPINV, "class years, January opening"), (*ROARK, "location, GPA"), (*BAINPE, "pay, class year"), (*GLEN, "hourly pay, deadline, work sample"), 
                                (*NAUTIC, "pay, hours, dates"), (*MIRANTE, "eligibility and deadline"), (*STAN, "raise size, searcher pay, company size"), (*SFP, "list of active searchers"))),
        ],
        faqs=[
            ("Do search funds hire full-time analysts?", "Rarely while they are still searching. The budget covers one or two people. Full-time hiring happens at the company after it is bought, or at investors and holding companies that own many small businesses."),
            ("How much do search fund jobs pay?", "It depends on the seat. A current operations analyst posting pays $70,000 to $80,000 plus a 10% bonus. A chief of staff posting pays $100,000 to $125,000 plus 20% to 50%. For student sourcing, one PE firm posts $30 an hour, and a search fund role that is now closed offered $25."),
            ("Can I get a search fund job right after college?", "Yes, on the operating side. Look for 0 to 4 years of experience. Jobs at the investors who back searchers usually ask for about three years of work first."),
            ("Is a search fund associate the same as a private equity associate?", "No. A search fund associate mostly finds and screens companies for one buyer. A PE associate works on several deals for a fund and is usually paid more. The screening skill carries over."),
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
                "The Spring 2027 groups are in Los Angeles and Washington, DC. The stated deadline was December 20, 2026, but the site still showed an Apply Now button on January 2, 2027, so ask if they take late applications. The next session is planned for fall.")),
            ("Work the numbers: does the backer cost you equity?",
             p("In a traditional search, investors who paid for the search are credited with 1.5 times their money when a company is bought. Search Fund Accelerator says it charges no such step-up. What is that worth? An illustrative case with $550,000 of search money:")
             + problem("Value of skipping the step-up", "$550,000 of search money, 8% preferred return, company sold after five years, searcher earns the full 25%.",
                       [("Extra investor credit from the step-up", "$550K × 0.5", D(STEP_EXTRA)), ("What it grows to at 8% for 5 years", f"{D(STEP_EXTRA)} × 1.08<sup>5</sup>", D(STEP_FV)), ("<b>Searcher's 25% of that</b>", f"{D(STEP_FV)} × 25%", f"<b>{D(STEP_SEARCHER)}</b>")],
                       "Nice to have, but small next to the big questions: will this backer say yes to your deal, and can you go elsewhere if they say no?")),
            ("Internships at these programs",
             ul("<b>ExecCap Advisors.</b> An independent sponsor that starts its first ETA accelerator group in June 2027. Winter interns help build it. Remote, unpaid with a possible bonus, open to all undergraduates. This round closed December 24, 2026, so ask about summer.",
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
            ("Is there a free search fund model template?", f"Start from a simple LBO template and add the split at the end. Our {XLS} page has an LBO model and an IRR calculator."),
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
              f"Interns get pulled in at this moment, because the work piles up fast. {ADVICE} Real letters go through a lawyer who does small deals."],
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
             + p("Search funds see it too. Outside the US and Canada, the average searcher in 2024 and 2025 signed close to six letters. Those who ended up buying a company signed 4.6. In Stanford's US data, searchers who bought signed 2.5.",
                 "Broken search fund deals in Axial's group had been in exclusivity for 70 days on average. That is ten weeks of work, plus legal and accounting bills.")),
            ("What an intern does in the 48 hours after signing",
             ol("Build the request list: three years of tax returns, monthly financials, customer list by sales, payroll, leases, licenses, insurance.",
                "Set up a shared folder with numbered sections, and a tracker showing what arrived and what is missing.",
                f"Put the letter's terms into the {a('search-fund-model', 'model')} so price, loan and seller note match the paper.",
                "Count the days. Put the end of exclusivity on everyone's calendar with a warning two weeks before.",
                "Keep it quiet. The seller's staff may not know the company is for sale. One careless LinkedIn message can end a deal.")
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
                                ("SEC filing, Exousia Pro letter of intent (Dec 2025)", "https://www.sec.gov/Archives/edgar/data/1492448/000155335025000218/maji_ex6z25.htm", "a real letter"), (*AXIAL, "why letters break, days in exclusivity"), (*PULSE, "months from LOI to closing"), (*IESE, "letters signed"), (*STAN, "letters signed, US"), (*SOP, "earnout ban, consultant limit, standby notes"), note="Checked in December 2026. The two offers and the sample outline are invented for teaching.")),
        ],
        faqs=[
            ("Is a letter of intent to buy a business legally binding?", "Mostly no, partly yes. Price and structure usually are not. Exclusivity, confidentiality, costs and governing law usually are. The letter should say which is which, and a lawyer should check it."),
            ("Can a seller back out after signing a letter of intent?", "Often, yes, because the sale itself is not agreed yet. They still have to respect exclusivity and confidentiality. In Axial's 2025 sample, 13.3% of broken deals ended because of the seller's decision."),
            ("How long does a letter of intent last?", "The exclusivity part usually runs 30 to 90 days. Closing took a median of two to four months after the letter in Q3 2026, so many buyers need an extension. Some letters renew on their own, so read that line before you sign."),
            ("What is the difference between an LOI and a purchase agreement?", "The LOI is a short outline signed before diligence. The purchase agreement is the long, fully binding contract signed at or near closing."),
            ("How many LOIs does a searcher sign?", "In Stanford's US and Canada data, 2.5 on average for those who bought a company. In IESE's international data for 2024 and 2025 it was 4.6 for those who bought and 8.2 for those who did not."),
        ],
        related=["how-to-find-a-business-to-buy", "quality-of-earnings-report", "search-fund-model", "sba-loan-to-buy-a-business", "seller-financing-explained", "how-to-start-a-search-fund", "net-working-capital-explained"],
        cta=("Deal terms come up in every interview. Practice explaining them out loud, free.", "Start training free"),
    ),
    # =============================================================== 6. QUALITY OF EARNINGS
    dict(
        slug="quality-of-earnings-report", parent=PILLAR,
        h1="Quality of earnings report: what it checks, with a worked example",
        title="Quality of Earnings Report: Add-Backs and Example | M&A Prep",
        desc="A quality of earnings report tests whether a company's EBITDA is real. What it checks, add-backs that fail, a worked example, cost and the 2026 SBA rule.",
        short=f"A quality of earnings report (QoE) is an accountant's test of whether a company's profit is real and will repeat. It ends in one number: adjusted EBITDA. In our example the seller claims $1,025,000 and the report supports $850,000. At 4.5x, that is {D(PGAP * 1000)} off the price. SBA lenders must get one for most purchases of $3 million or more.",
        lede=["A seller says the business makes a million dollars. A quality of earnings report asks: for whom, which year, and will it happen again?",
              f"If EBITDA itself is new to you, start with {a('what-is-ebitda', 'what is EBITDA')}. Then come back, because this is where the number gets argued over."],
        sections=[
            ("QoE, audit and valuation are three different jobs",
             tbl(["", "Quality of earnings", "Audit", "Business valuation"], [
                 ["Question", "Are the earnings real and repeatable?", "Do the statements follow accounting rules?", "What is the company worth?"], ["Ends with", "Adjusted EBITDA", "An opinion letter", "A dollar value"],
                 ["Main user", "Buyer and lender", "Owners, lenders, investors", "Lender, courts, tax, buyer"], ["Looks closely at", "Add-backs, customers, cash in the bank", "Whole financial statements", "Multiples, cash flow, assets"]])
             + p("Many small companies have never been audited. So the QoE is often the first time anyone outside has checked the books.")),
            ("The SBA rule since October 1, 2026",
             ul("<b>When:</b> first-time purchases and expansions where the business price is $3 million or more. Real estate the business occupies does not count toward the $3 million if it has its own appraisal.",
                "<b>Not needed for:</b> owner buyouts and employee-ownership deals.",
                "<b>Who:</b> an independent professional working for the lender's benefit. A report made by or for the seller does not count. A report the buyer ordered can be used if the lender's own reviewer checks it.",
                "<b>Must include a \"cash proof\":</b> bank statements matched to the income statement and tax returns for the last 12 months and the last two fiscal years.",
                "<b>What it decides:</b> the lender has to use the report's earnings to test the loan. If coverage fails, the loan gets cut.")
             + p(f"Full loan rules are in {a('sba-loan-to-buy-a-business', 'SBA loans to buy a business')}. Investor-backed searchers without an SBA loan are not bound by this, but they normally want a QoE anyway. {ADVICE}")),
            ("Worked example: from net income to adjusted EBITDA",
             p("An illustrative landscaping company. All figures in thousands.")
             + tbl(["Line", "Seller says", "Report says", "Why"], [
                 ["Net income", f"{NI}", f"{NI}", "From the tax return"], ["Interest, taxes, depreciation", f"{INT + TAX + DA}", f"{INT + TAX + DA}", ""], ["<b>Reported EBITDA</b>", f"<b>{REP}</b>", f"<b>{REP}</b>", ""]]
                 + [[n, f"+{v}", f"+{v}" if ok else "0", w] for (n, v, ok), w in zip(ADD, ["Accepted. A new owner can hire at $160K", "Accepted. Will not repeat", "Accepted. Personal", "Rejected. It happens every year", "Rejected. Someone has to do that job"])]
                 + [["December invoices for January work", "0", "-35", "Sales booked too early"], ["Owner's building rented to the company below market", "0", "-45", "The new owner will pay full rent"], ["<b>Adjusted EBITDA</b>", f"<b>{SELLER:,}</b>", f"<b>{QOE}</b>", f"<b>{(SELLER - QOE) / SELLER:.0%} lower</b>"]])
             + problem("What the gap costs", f"The letter of intent said {MULT}x EBITDA.",
                       [("Price on the seller's number", f"{SELLER:,} × {MULT}", D(SELLER * MULT * 1000)), ("Price on the report's number", f"{QOE} × {MULT}", D(QOE * MULT * 1000)), ("<b>Difference</b>", f"{SELLER - QOE} × {MULT}", f"<b>{D(PGAP * 1000)}</b>"),
                        ("Most debt payments allowed at 1.25x, seller's number", f"{SELLER:,} ÷ 1.25", f"{D(SELLER / 1.25 * 1000)} a year"), ("Same, report's number", f"{QOE} ÷ 1.25", f"{D(QOE / 1.25 * 1000)} a year")],
                       "Notice the last two adjustments. Nobody listed them, because sellers list the items that help. Finding the ones that hurt is what you pay for.")),
            ("Four tests for any add-back",
             ol("<b>Is there paper?</b> An invoice, a payroll record, a settlement letter. No paper, no add-back.",
                "<b>Has it happened before?</b> Check three years. A \"one-time\" cost that shows up twice is a cost.",
                "<b>Would the new owner still pay it?</b> If yes, it stays in.",
                "<b>What is missing?</b> Look for costs that are too low: rent, the owner's pay, skipped repairs, a family member working for free.")
             + p("Unsupported add-backs are one of the reasons brokers gave for small sales falling apart in Market Pulse's Q3 2026 survey.")),
            ("What it costs and how long it takes",
             p("These are published prices, checked in December 2026. A quote for a real deal depends on how messy the books are.")
             + tbl(["Firm", "Listed price", "Time"], [
                 ["Kerdai, lender report", "$9,500, for prices up to $5M", "10 business days once documents are in"], ["OGScapital", "From $9,500 for an SBA deal", "10 to 14 business days"], ["Cooper CPA", "From $12,500 for deals up to about $5M", "3 to 4 weeks"],
                 ["Midwest CPA", "About $15,000 under $5M, $18,000 to $25,000 when an SBA lender requires it", "2 to 4 weeks"]])
             + p(f"Set that against the example. A $15,000 report moved the price by {D(PGAP * 1000)}. And the danger is common: in Axial's study of 75 deals that broke after a signed letter in 2025, 21.3% broke because the report's EBITDA did not match. One buyer there said EBITDA was off by between $265,000 and $594,000.")),
            ("Try it: accept or reject?",
             qa([("The owner's country club dues, $18,000 a year", "Accept, if invoices show it. A new owner does not need the club. Ask one follow-up: do big customers get entertained there?"),
                 ("A $70,000 truck repair \"after an accident\"", "Maybe. Ask for the insurance claim. If the fleet is old and repairs run $50,000 every year, only the extra part is one-time."),
                 ("Owner takes no salary at all", "This one cuts EBITDA. Someone must run the company, so subtract market pay for that job. Sellers often present it as good news."),
                 ("Revenue from a contract that ended in June", "Take it out. The last 12 months include sales that will not repeat."),
                 ("Staff bonuses the owner \"chose\" to pay", "Reject unless the team would stay without them. Test it by asking what happened in the year with no bonus.")])),
            ("Interview answer: \"What is quality of earnings?\"",
             script_block("Sample, 30 seconds", "\"It's a check on whether EBITDA is real and repeatable. The accountant ties sales to the bank statements, then goes through each add-back. The seller might show a million dollars. If $175,000 of that is costs that recur, sales booked early, rent that's too low and a relative's real job, the buyer is paying four or five times that amount for profit that isn't there. It also gives the lender a number to size the loan on.\"")
             + p("Seniors and juniors should be able to add one example of an adjustment that lowers EBITDA. Most candidates only name the ones that raise it.")),
            ("Practice by age",
             tbl(["Age", "Exercise", "Time"], [
                 ["21", f"Read two job posts for transaction services at accounting firms. This report is the core product of that team. See {a('accounting-internship', 'accounting internships')}", "1 hour"],
                 ["20", "Take the example above, change three lines and rebuild adjusted EBITDA in Excel with a reason for each", "2 hours"],
                 ["19", "Finish your first accounting class, then explain why December invoices for January work are a problem", "20 minutes"],
                 ["18", "Memorize the four add-back tests. Use them on any company in a case competition", "20 minutes"],
                 ["17", "Ask a parent or neighbor who owns a business which costs a new owner would not have. You just did an add-back list", "30 minutes"]])),
            ("Sources", sources((*SOP, "Appendix 15: threshold, independence, cash proof, use of findings"), (*AXIAL, "share of broken deals, buyer comment"), (*PULSE, "unsupported add-backs"), ("Kerdai", "https://www.kerdai.com/", "price and time"), ("OGScapital, quality of earnings", "https://ogscapital.com/service/quality-of-earnings/", "price and time"),
                                ("Cooper CPA Group, quality of earnings", "https://www.coopercpagroup.com/quality-of-earnings", "price and time"), ("Midwest CPA, pricing", "https://midwest.cpa/pricing/", "price and time"), note="Prices are examples we found published, not recommendations. The landscaping company is invented and its totals are computed.")),
        ],
        faqs=[
            ("Who pays for a quality of earnings report?", "Usually the buyer, or the buyer through the lender. In an SBA loan it can count as part of the project cost. Some sellers buy their own before going to market, but an SBA lender cannot rely on that one."),
            ("Is a quality of earnings report required for an SBA loan?", "Yes, since October 1, 2026, for first-time purchases and expansions when the business price is $3 million or more. Lenders can ask for one on smaller deals too."),
            ("How long does a quality of earnings report take?", "Published timelines run from about 10 business days to four weeks for small companies, counted from when the seller hands over complete records. That last part is what usually slips."),
            ("What is the difference between EBITDA and adjusted EBITDA?", "EBITDA is profit before interest, taxes, depreciation and amortization. Adjusted EBITDA also removes one-time and personal items and puts costs such as owner pay and rent at market levels."),
        ],
        related=["what-is-ebitda", "sba-loan-to-buy-a-business", "letter-of-intent-to-buy-a-business", "how-to-value-a-small-business", "accounting-interview-questions", "search-fund-model", "net-working-capital-explained", "accounting-internship"],
        cta=("Adjusted EBITDA is a favorite interview topic. Drill it free, 5 minutes at a time.", "Start training free"),
    ),
    # =============================================================== 7. SBA LOAN
    dict(
        slug="sba-loan-to-buy-a-business", parent=PILLAR,
        h1="SBA loan to buy a business: 2026 rules, down payment and math",
        title="SBA Loan to Buy a Business: New 2026 Rules + Math | M&A Prep",
        desc="How an SBA loan to buy a business works after October 1, 2026: 10% down, 1.25x coverage, who qualifies, fees, timeline and a $3.5 million worked example.",
        short="An SBA loan to buy a business is a bank loan of up to $5 million that the government partly guarantees. Since October 1, 2026 a first-time buyer needs at least 10% equity, and the company's past earnings must cover yearly debt payments 1.25 times. The loan runs up to 10 years, and every owner of 20% or more signs a personal guarantee.",
        lede=["You never borrow from the SBA. You get an SBA loan to buy a business from a bank, and the SBA promises the bank most of its money back if you fail. You still owe all of it.",
              f"The rules changed this fall, so be careful with older guides. {ADVICE} Check anything that matters to you on sba.gov or with a lender."],
        sections=[
            ("The rules on one page",
             tbl(["Rule", "Since October 1, 2026"], [
                 ["Largest 7(a) loan", "$5 million. The SBA guarantees up to 75% above $150,000"], ["Equity from a first-time buyer", "10% of total project cost. The lender cannot waive it"], ["Coverage", "1.25x on last year or the average of the last two. Projections cannot be used to pass"],
                 ["Length", "Up to 10 years, no balloon. Real estate can stretch it"], ["Highest variable rate", "Prime plus 3.0% on loans above $350,000. With prime at 7.25% on December 30, 2026, that is 10.25%"],
                 ["Reports", f"Independent valuation above a $350,000 price. {a('quality-of-earnings-report', 'Quality of earnings')} at $3 million or more"], ["Owners", "All must be US citizens or US nationals living in the US"], ["Guarantee", "Unlimited, from anyone with 20% or more"],
                 ["Seller", "Must leave as owner and employee. May consult for up to 24 months. No earnouts"]])),
            ("What counts as your 10%",
             card("Counts", ["Cash you did not borrow, including a gift with a paper trail.", "A personal loan, if you repay it from income outside the business.", "What you already spent on required due diligence reports."], tag="Yes")
             + card("Counts for up to half", ["A seller note with no payments of principal or interest for the whole SBA loan. Interest may build up.", "Money from small investors who own under 20% and have no control."], tag="Up to 5 of the 10 points")
             + card("Does not count", ["A seller note you start paying next month.", "Cash borrowed against the company you are buying."], tag="No")
             + p(f"So on a $2 million project you need $200,000, and at least $100,000 of that has to be real money. More on the note itself in {a('seller-financing-explained', 'seller financing explained')}.")),
            ("Worked example: a $3.5 million company",
             p(f"An illustrative purchase. EBITDA was {D(SEBITDA)} last year, after paying a manager's salary. The buyer also needs {D(SOTHER)} for working capital, lawyers and reports. The SBA's upfront fee can be paid from the loan, so it is part of the project.")
             + tbl(["Uses", "", "Sources", ""], [
                 ["Purchase price", D(SPRICE), "SBA loan, 90%", D(SLOAN)], ["Working capital and costs", D(SOTHER), "Seller note on full standby, 5%", D(SEQ / 2)], ["SBA upfront fee", D(fee(SLOAN)), "Buyer's cash, 5%", D(SEQ / 2)], ["<b>Total</b>", f"<b>{D(STOTAL)}</b>", "<b>Total</b>", f"<b>{D(STOTAL)}</b>"]])
             + problem("Does it pass?", "10-year loan at 10.25%, the highest variable rate allowed today.",
                       [("Upfront fee", "3.5% of first $1M guaranteed + 3.75% of the rest", D(fee(SLOAN))), ("Monthly payment", "", D(SPAY / 12)), ("Yearly payments", "× 12", D(SPAY)), ("<b>Coverage</b>", f"{D(SEBITDA)} ÷ {D(SPAY)}", f"<b>{SDSC:.2f}x, passes</b>"), ("EBITDA needed for 1.25x", f"{D(SPAY)} × 1.25", D(SNEED))],
                       f"EBITDA can fall {SDROP:.0%} before the deal would have failed the test. At {D(SPRICE)} the price is above $3 million, so a quality of earnings report is required, and that report's EBITDA is the one that counts.")
             + p("If rates move, the payment moves with them:") + tbl(["Rate", "Monthly", "Yearly", "Coverage"], STRESS)),
            ("The upfront fee, by loan size",
             tbl(["Loan", "Guaranteed 75%", "FY 2027 fee"], [[D(x), D(x * 0.75), D(fee(x))] for x in (1e6, 2e6, 3e6, 5e6)])
             + p("That schedule covers loans of $700,001 to $5 million approved in the government's 2027 fiscal year. Smaller loans pay 2% or 3% of the guaranteed part. Manufacturers and a few other groups pay nothing on loans up to $700,000.")),
            ("From letter to closing",
             tbl(["Step", "Who does it", "What slows it down"], [
                 ["1. Talk to two or three lenders before you sign a letter", "You", "Waiting until you have a deal"], [f"2. Sign the {a('letter-of-intent-to-buy-a-business', 'letter of intent')}", "You and the seller", "Terms that break SBA rules"],
                 ["3. Send three years of business tax returns, this year's numbers, your resume and personal finances", "You and the seller", "Missing returns"], ["4. Valuation, quality of earnings report, site visit", "Lender's experts", "Messy books"],
                 ["5. Credit approval and SBA loan number", "Lender, or the SBA in 5 to 10 business days", "A lender new to SBA loans"], ["6. Lease, insurance, licenses, final contract", "Lawyers", "Landlords"], ["7. Closing", "Everyone", ""]])
             + p("Live Oak, a large SBA lender, says 60 days on average. Munera Capital says to plan on 60 to 90 days from signed letter to funding. Market Pulse found a median of two to four months for all small deals.")),
            ("What lenders look at in you",
             ul("<b>Experience.</b> The lender has to document that you know the industry or how to manage. Prior work in the trade helps a lot.", "<b>Credit.</b> Your personal credit gets pulled.",
                "<b>Cash left over.</b> If the 10% is your last dollar, expect questions.", "<b>Your house.</b> If the business has too few assets to secure the loan, the lender must look at equity in real estate you own.",
                "<b>Your citizenship status.</b> The current rule is strict: every owner and guarantor must be a US citizen or national who lives in the US.")),
            ("What this means at 17, 18, 19, 20 and 21",
             ul("<b>21.</b> Can a new graduate do this? The SBA rulebook we read sets no minimum age, but it does want experience, equity and a guarantee. A realistic route is two to five years working in the kind of company you want to buy. Banking is another: SBA lending teams hire credit analysts.",
                f"<b>20.</b> Learn the coverage formula cold. It is the same one used in {a('corporate-banking-internship', 'corporate banking')} and {a('private-credit-internship', 'private credit')} interviews. Practice line: \"I'd want 1.25 times at last year's earnings, and I'd check it again with a 20% drop.\"",
                "<b>19.</b> Rebuild the $3.5 million example in Excel. Then find the highest price that still passes at 1.25x.", "<b>18.</b> Start a credit history and never miss a payment. It sounds dull. It is on every lender's list.",
                "<b>17.</b> Nothing to apply for here. If your family runs a business, ask how it borrows and what the bank asks to see each year.")),
            ("Sources", sources((*SOP, "Appendix 15: equity, coverage, term, reports, seller limits, citizenship"), (*SBA7, "maximum loan, how lenders work"), (*SBAFEE, "upfront fee schedule"), (*FED, "prime rate, December 30, 2026"), (*LIVEOAK, "documents, 60-day average"), (*MUNERA, "60 to 90 days"), (*PULSE, "months from LOI to closing"),
                                ("SBA, lender turnaround times", "https://www.sba.gov/sba-lenders/", "5 to 10 business days"), ("New Majority Capital, bETA FAQ", "https://nmcbeta.com/beta", "680 credit score"), note="Rules checked in December 2026 against SOP 50 10 8.1. The SBA updates them often and lenders can be stricter. The example company is invented and its math was run in code.")),
        ],
        faqs=[
            ("How much do you have to put down on an SBA loan to buy a business?", "At least 10% of the total project cost for a first purchase. Up to half of that can come from a seller note on full standby or similar limited sources, so the lowest cash share is about 5%. Many lenders want more."),
            ("What credit score do you need?", "The SBA rulebook leaves most of that to the lender, and lenders differ. New Majority Capital, which trains buyers, tells its fellows that lenders typically want 680. Ask each lender for its own cutoff."),
            ("Can I use projections to qualify?", "No. For a purchase, the coverage test uses last year's results or the average of the last two. Lenders may read your projections, but they cannot rely on them to pass."),
            ("Can an international student get an SBA loan?", "Not under the current rule. Every owner and guarantor must be a US citizen or US national whose main home is in the US."),
            ("What happens if the business fails?", "The lender collects what it can from the business, then from the owners who signed. The SBA's guarantee protects the bank. It does not erase your debt."),
        ],
        related=["self-funded-search-fund", "seller-financing-explained", "quality-of-earnings-report", "how-to-value-a-small-business", "letter-of-intent-to-buy-a-business", "corporate-banking-internship", "private-credit-internship", "how-to-find-a-business-to-buy"],
        cta=("Coverage ratios come up in banking and credit interviews. Practice them free.", "Start training free"),
    ),
    # =============================================================== 8. VALUATION
    dict(
        slug="how-to-value-a-small-business", parent=PILLAR,
        h1="How to value a small business: SDE, EBITDA and real multiples",
        title="How to Value a Small Business: SDE and Multiples | M&A Prep",
        desc="How to value a small business with current numbers: SDE vs EBITDA, median multiples by deal size from Q3 2026, a full worked example and a class project.",
        short="To value a small business, find the yearly cash it gives one owner, then multiply. In Q3 2026 the median small deal sold for 2.0x that cash under $500,000, 2.8x from $500,000 to $1 million, and 3.3x from $1 million to $2 million. Bigger deals use EBITDA: 3.8x from $2 million to $5 million. So the first question is how big the deal is.",
        lede=["You can value a small business on one sheet of paper. The hard part is not the multiplying. It is agreeing on which profit to multiply.",
              f"Big-company methods such as {a('valuation-methods-explained', 'DCF and public comps')} rarely fit a plumbing company with one owner. This page covers what brokers and buyers use instead."],
        sections=[
            ("What small companies sold for in Q3 2026",
             tbl(["Deal size", "Median multiple", "Of what", "Sale price vs asking"], [
                 ["Under $500,000", "2.0x", "SDE", "87%"], ["$500,000 to $1 million", "2.8x", "SDE", "94%"], ["$1 million to $2 million", "3.3x", "SDE", "91%"], ["$2 million to $5 million", "3.8x", "EBITDA", "100%"], ["$5 million to $50 million", "5.3x (only 7 deals)", "EBITDA", "117% (few deals)"]])
             + p("Source: Market Pulse, a survey of 251 brokers and advisors about 162 closed deals. The smallest group has been at 2.0x in all but 7 of the last 53 quarters.",
                 "BizBuySell, with 2,132 sales in the same quarter, shows the same pattern: an average of 2.30x cash flow under $1 million and 3.73x above it. The median search fund deal, at $16 million, went for 6.2x EBITDA.")),
            ("SDE or EBITDA?",
             tbl(["", "SDE", "Adjusted EBITDA"], [
                 ["Full name", "Seller's discretionary earnings", "Earnings before interest, taxes, depreciation, amortization, cleaned up"], ["Owner's pay", "One owner's whole pay is added back", "A normal manager's pay is taken out"],
                 ["Answers", "What does one working owner take home before tax and debt?", "What does the company earn if I hire someone to run it?"], ["Used for", "Owner-run companies, mostly under $2 million", "Larger companies and investors"]])
             + p("The difference is one salary. That is why 3x SDE and 4x EBITDA can come out near the same price. When someone quotes a multiple, your first question is always \"of what?\"")),
            ("Worked example: a heating and cooling company",
             p("Illustrative. Revenue is $1.9 million and the owner works full-time. Figures in thousands.")
             + tbl(["Start with net income, then add back", "$K"], [[n, f"{v}"] for n, v in V] + [["<b>SDE</b>", f"<b>{SDE}</b>"], ["Less a hired manager, with benefits", f"-{MGR}"], ["<b>Adjusted EBITDA</b>", f"<b>{AEB}</b>"]])
             + problem("Turn it into a price range", "The size group is not obvious, so try both.",
                       [("At 2.8x SDE ($500K to $1M group)", f"{SDE} × 2.8", MM2(LOW / 1000)), ("At 3.3x SDE ($1M to $2M group)", f"{SDE} × 3.3", f"${HIGH / 1000:.3f}M"), ("Same range as an EBITDA multiple", f"{LOW:,.0f} ÷ {AEB} and {HIGH:,.0f} ÷ {AEB}", f"{LOW / AEB:.1f}x to {HIGH / AEB:.1f}x"),
                        ("<b>Working range</b>", "", f"<b>about ${LOW / 1000:.1f}M to ${HIGH / 1000:.1f}M</b>")],
                       "Both answers land above $1 million, so the second group fits better. But the lower number is your opening position if the records are messy or the owner does all the selling.")),
            ("Check it a second way: can the business pay for itself?",
             p(f"A bank will not lend on a multiple. It lends on cash. At the SBA's 1.25x coverage rule, {D(AEB * 1000)} of EBITDA supports {D(VMAXDEBT)} of yearly payments. Over 10 years at 10.25%, that carries a loan of about <b>{MM2(VMAXLOAN / 1e6)}</b>.",
                f"The loan needed on a {MM(HIGH / 1000)} price with 10% down is about {MM2(HIGH * 0.9 / 1000)}. So the price passes, with room to spare. If it had not, the price would be too high no matter what the multiple said. The formula is explained in {a('sba-loan-to-buy-a-business', 'SBA loans to buy a business')}.")),
            ("What moves a business up or down",
             tbl(["Pushes the multiple up", "Pushes it down"], [
                 ["Customers on yearly contracts", "Every job is a new sale"], ["A manager who stays", "The owner is the only one customers call"], ["Biggest customer under 10% of sales", "One customer near half"], ["Clean monthly books", "Add-backs with no invoices"], ["Room to grow without new equipment", "Trucks and machines that are due for replacement"]])
             + p("Industry matters too. In BizBuySell's Q3 2026 data, restaurants sold for an average of 2.39x cash flow and manufacturers for 3.02x.",
                 "Check working capital as well. In most deals under $5 million, receivables and inventory were not part of the multiple. Buyers paid for them separately or brought their own. So a $1.4 million price may need another check for the cash the business runs on.")),
            ("Five mistakes students make",
             ol("Using a public company's multiple. If a listed HVAC giant trades at 15x, that tells you nothing about a shop with eight vans.", f"Multiplying SDE by an EBITDA multiple. In the example, {SDE} × 3.8 gives {MM2(SDE * 3.8 / 1000)}, at least {D((SDE * 3.8 - HIGH) * 1000)} too much.",
                "Using the best year. Buyers look at the last 12 months and the average of three years.", "Forgetting to pay the manager. If you plan to hire someone, use EBITDA.", "Giving one number. A range with a reason beats a decimal point.")
             + p(f"Public-company methods still matter for interviews. See {a('valuation-multiples', 'valuation multiples')} for those.")),
            ("A class project you can finish in a week",
             card("Value five local listings", ["Pick one trade and one state on a listing site.", "Record asking price, revenue and cash flow for five companies.", "Compute price ÷ cash flow for each, then the median.", "Compare it with the table at the top. Is your trade higher or lower, and why?", "Write half a page on the listing you would call first."], tag="Project")
             + p("Asking prices are not sale prices. Deals under $2 million closed at 87% to 94% of asking, so take about 10% off before you compare.")),
            ("How much of this you need, by year",
             tbl(["Year", "Be able to do this"], [
                 ["Senior, 21", "Value a company from a three-line summary out loud in two minutes, with a range and the main risk. It is a fair interview test at a searcher or a small bank"],
                 ["Junior, 20", "Rebuild SDE and EBITDA from a tax return summary. Know why the multiples differ"], ["Sophomore, 19", "Finish the class project and put the sheet in your cold emails to searchers"],
                 ["Freshman, 18", "Explain SDE to a friend using a food truck"], ["High school senior, 17", "Do the food truck yourself: sales, costs, owner's pay, then 2.0x. It makes a good economics project"]])
             + script_block("Sample two-minute answer", f"\"Net income is 190. I add back the owner's pay and benefits, interest, depreciation and two personal or one-time items, so SDE is about 450. Deals this size went for around 3 times SDE last quarter, so I'd say $1.3 to $1.5 million. If I had to hire a manager, EBITDA is 330, and that price is about 4 to 4.5 times. My main worry is that the owner sells every job himself, so I'd start at the low end.\"")
             + p(ADVICE)),
            ("Sources", sources((*PULSE, "multiples by size, sale price vs asking, working capital"), (*BBS, "average cash flow multiples"), (*IBBA, "definitions of SDE and adjusted EBITDA"), (*SOP, "1.25x coverage rule"), (*FED, "prime rate behind the 10.25%"), (*STAN, "median search fund deal"),
                                note="Multiples are for the third quarter of 2026 and change every quarter. BizBuySell reports averages and Market Pulse reports medians, so they will not match exactly. The heating company is invented.")),
        ],
        faqs=[
            ("How many times profit is a small business worth?", "In Q3 2026, about 2.0x to 3.3x seller's discretionary earnings for deals under $2 million and 3.8x EBITDA from $2 million to $5 million, based on Market Pulse medians. Strong contracts and a good manager push it up."),
            ("What is the difference between SDE and EBITDA?", "SDE adds back one owner's full pay. EBITDA takes out a normal manager's pay. For the same company SDE is higher, so its multiple is lower."),
            ("Can you value a small business by its revenue?", "As a quick check only. BizBuySell's Q3 2026 averages were 0.62x revenue under $1 million and 0.97x above. Two companies with the same sales can have very different profit, so cash flow comes first."),
            ("Do I need a professional valuation?", "For a class or an interview, no. For an SBA-backed purchase above $350,000, the lender has to order an independent one. For taxes, divorce or a lawsuit, hire a certified appraiser."),
        ],
        related=["valuation-multiples", "what-is-ebitda", "quality-of-earnings-report", "how-to-find-a-business-to-buy", "sba-loan-to-buy-a-business", "valuation-methods-explained", "seller-financing-explained", "self-funded-search-fund"],
        cta=("Get fast at multiples and EBITDA. Free practice, 5 minutes at a time.", "Start training free"),
    ),
    # =============================================================== 9. SELLER FINANCING
    dict(
        slug="seller-financing-explained", parent=PILLAR,
        h1="Seller financing explained: notes, standby and a payment schedule",
        title="Seller Financing Explained: Notes, Standby, Math | M&A Prep",
        desc="Seller financing explained with real numbers: how often it is used, a full payment schedule, SBA standby rules, taxes, and what a standby note is worth.",
        short=f"Seller financing means the seller lets you pay part of the price later, with interest. In 2026 it made up about 13% of small-deal value. On a {D(NP)} note at 6% over five years, you pay {D(NPAY)} a month and {D(NINT)} of interest in total. If the note has to help your SBA down payment, the seller gets no payments at all until the SBA loan is gone.",
        lede=["Here is seller financing explained in one line: the seller becomes one of your lenders. They hand over the company and take a promise for part of the money.",
              f"It sounds like a favor. It is also a signal. A seller who refuses to leave a dollar behind may know something you don't. {ADVICE}"],
        sections=[
            ("How much of a deal sellers really finance",
             tbl(["Deal size, Q3 2026", "Buyer's own money", "Bank loan", "Seller note", "Earnout and other"], [
                 ["Under $500,000", "71%", "13%", "14%", "3%"], ["$500,000 to $1 million", "34%", "49%", "10%", "8%"], ["$1 million to $2 million", "30%", "56%", "10%", "3%"], ["$2 million to $5 million", "33%", "50%", "13%", "4%"], ["$5 million to $50 million", "42%", "39%", "18%", "1%"]])
             + p("The average across groups was 13% in 2026, up from 10% in 2024 and 2025. Either way it is a minority piece. Sellers got 81% to 86% of the value in cash at closing. If a course tells you to buy a company with nothing but a seller note, these are the numbers to hold up against it. Rows can miss 100% by a point from rounding.")),
            ("A full schedule, year by year",
             p(f"Illustrative: a {D(NP)} note, 6% interest, equal monthly payments for five years.")
             + tbl(["Year", "Opening balance", "Paid", "Interest", "Principal", "Closing balance"], SCHED)
             + p(f"The monthly payment is {D(NPAY)}. In Excel: <b>=PMT(6%/12, 60, -400000)</b>. Interest shrinks every year because the balance does. Total interest is {D(NINT)}, or 16% of what you borrowed.")),
            ("The terms people negotiate",
             tbl(["Term", "What it means", "Who wants it"], [
                 ["Interest-only start", "No principal for 6 to 24 months", "Buyer"], ["Balloon", "Small payments, then the rest at once", "Seller, usually"], ["Subordination", "The bank gets paid before the seller", "Bank, always"],
                 ["Full standby", "No payments at all while the bank loan is open", "Bank and buyer"], ["Offset right", "Buyer can cut the note if the seller hid something", "Buyer"], ["Personal guarantee", "Buyer pays even if the company cannot", "Seller"]])
             + p("Offset is the quiet star here. If a $60,000 tax bill from before closing shows up, you subtract it from what you owe instead of suing. Without that clause, you chase someone who has retired to Florida.")),
            ("Two kinds of note in an SBA deal",
             card("Regular note", ["Payments start right after closing.", "Does not count toward your 10% down.", "Its payments count in the lender's 1.25x coverage test. An interest-only note is tested as if it paid off over 10 years or less."], tag="Paid now")
             + card("Full standby note", ["No principal or interest for the whole SBA loan, up to 10 years.", "Can supply up to half of your 10% down.", "Interest may build up and gets paid after the bank is done."], tag="Paid last")
             + p(f"What does a standby note cost the seller? Take {D(SBY)} at 6%, building up for 10 years. It grows to {D(SBY_END)}. If the seller thinks 10% is a fair return for that risk, it is worth {D(SBY_PV)} today, or {SBY_PV / SBY:.0%} of its face. Expect a careful seller to ask for a higher price or a higher rate in exchange.")),
            ("When the note breaks the deal, and how to fix it",
             problem("Coverage with a seller note", f"Price $1.5M. EBITDA {D(TE)}. SBA loan $1.2M at 10.25% for 10 years. Buyer cash $150,000. Seller note $150,000 at 6%.",
                     [("SBA payments", "yearly", D(TLOAN)), ("Note over 5 years", "yearly", D(TN5)), ("Coverage", f"{D(TE)} ÷ {D(TLOAN + TN5)}", f"<b>{T5:.2f}x, fails 1.25x</b>"), ("Same note over 7 years", "yearly", D(TN7)), ("Coverage", f"{D(TE)} ÷ {D(TLOAN + TN7)}", f"<b>{T7:.2f}x, passes</b>")],
                     "The seller gets the same $150,000 back, two years slower and with more interest. That one change saves the deal. Being the intern who spots it is worth more than any formatting.")),
            ("Taxes and the interest rate, briefly",
             ul("<b>Installment sale.</b> When at least one payment comes after the tax year of the sale, the seller can often spread the gain over the years they get paid. It does not work for inventory or for a loss.",
                "<b>Not everything spreads.</b> Depreciation recapture is taxed in the year of the sale, even if the cash comes later.", "<b>Interest is regular income</b> to the seller, reported separately from the gain.",
                "<b>There is a floor on the rate.</b> If a note charges too little, the IRS can treat part of the price as interest. For January 2027 the federal rates are 4.71% up to three years, 4.91% for over three and up to nine, and 5.36% beyond that, with yearly compounding.")
             + p("A 6% five-year note clears that floor. The seller's accountant should check the rest.")),
            ("Interview questions with short answers",
             qa([("Why would a buyer want a seller note?", "It lowers the cash needed, and it keeps the seller interested in a smooth handover. If the seller lied, the unpaid balance gives you something to hold."),
                 ("Why would a seller agree?", "It can raise the price, bring in more buyers and spread the tax bill. It also earns interest. The cost is risk: they are behind the bank if things go wrong."),
                 ("Is a seller note debt or equity in an LBO?", "Debt, below the bank loan. In an SBA deal, a full standby note can count toward the equity requirement, but it is still owed."),
                 ("Seller note or earnout?", "A note is owed no matter what, unless there is an offset. An earnout is only paid if the business hits a target. The SBA bans earnouts paid to the seller.")])),
            ("Where this shows up from 17 to 21",
             ul("<b>21 and 20.</b> Lower mid-market banks, search funds and small PE firms ask about it because their deals use it. Big banks mostly do not. Know the four answers above and the coverage fix.", f"<b>19.</b> Add a note to your {a('search-fund-model', 'search fund model')} and watch what happens to IRR when it replaces investor cash.",
                "<b>18.</b> Build the five-year schedule in Excel from the first row. Check that the last balance is zero.", "<b>17.</b> It is the same math as a car loan. Work out the monthly payment on a $10,000 car at 6% for five years. You should get $193.")),
            ("Sources", sources((*PULSE, "how buyers paid, by deal size"), (*SOP, "standby rules, coverage treatment, earnout ban"), ("IRS Topic 705, installment sales", "https://www.irs.gov/taxtopics/tc705", "installment method, recapture"), ("IRS Publication 537", "https://www.irs.gov/publications/p537", "stated interest rules"),
                                ("IRS Revenue Ruling 2027-2", "https://www.irs.gov/pub/irs-drop/rr-27-02.pdf", "January 2027 federal rates"), (*FED, "prime rate behind the 10.25%"), note="Checked in December 2026. All schedules are illustrative and computed.")),
        ],
        faqs=[
            ("What is a typical seller note?", "It varies by deal. In Q3 2026 seller notes covered 10% to 18% of deal value on average, depending on size. Rates and length are negotiated, and we found no public survey that settles a typical rate, so ask your broker or lender what they see."),
            ("What is a full standby seller note?", "A note with no principal or interest payments while the SBA loan is open. It can count for up to half of a first-time buyer's 10% equity. Interest may build up and gets paid later."),
            ("What happens if the buyer stops paying a seller note?", "It depends on the contract. The seller may have rights over the business or a personal guarantee, but the bank usually comes first. On full standby, the seller agrees not to act without the bank's consent."),
            ("Can you buy a business with 100% seller financing?", "It is rare in the data. Sellers received 81% to 86% of value in cash at closing in Q3 2026. An SBA loan also needs at least 10% equity from a first-time buyer."),
        ],
        related=["sba-loan-to-buy-a-business", "letter-of-intent-to-buy-a-business", "self-funded-search-fund", "how-to-value-a-small-business", "search-fund-model", "bankruptcy-recovery-waterfall", "what-is-an-lbo", "private-credit-internship"],
        cta=("Debt terms are easy points in an interview. Practice them free.", "Start training free"),
    ),
    # =============================================================== 10. EUROPE
    dict(
        slug="search-fund-europe", parent=PILLAR,
        h1="Search funds in Europe: countries, internships and visas",
        title="Search Fund Europe: Spain, UK and Internships | M&A Prep",
        desc="Search fund Europe guide for students: 291 funds in 17 countries, Spain and UK numbers, internships in Berlin, Brussels and Paris, languages and 2027 dates.",
        short="Search fund Europe activity has a clear center: Spain. IESE counted 291 search funds in 17 European countries through December 2025, with 98 in Spain and 52 in the UK. About 78% of finished European searches bought a company, against 58% in the US and Canada. Most internships we found ask for a local language, and some for EU citizenship.",
        lede=["The search fund Europe market is younger and smaller than the American one, and it runs through one school more than any other: IESE in Barcelona.",
              f"This page is for students in Europe, and for Americans who want a semester or summer there. For the basics of the model, read {a('what-is-a-search-fund', 'what is a search fund')} first."],
        sections=[
            ("Where the search funds are",
             tbl(["Country", "Search funds", "Companies bought"], [
                 ["Spain", "98", "56"], ["UK", "52", "17"], ["Italy", "36", "15"], ["France", "35", "15"], ["Germany", "32", "14"], ["Poland", "11", "5"], ["Portugal", "7", "4"], ["Netherlands", "5", "Not listed here"], ["Austria", "4", "Not listed here"], ["Switzerland", "3", "Not listed here"]])
             + p("Count through December 2025, from IESE's 2026 study. Seven more countries have one or two each. Spain alone has a third of the funds. The UK has many searches but few purchases so far.")),
            ("Europe next to the US",
             tbl(["", "Europe (IESE)", "US and Canada (Stanford)"], [
                 ["Finished searches that bought a company", "78% (135 of 172)", "58%"], ["Time spent searching", "23 months, average", "21 months, median"], ["Purchase price", "$15M, average", "$16.0M, median"], ["Company revenue", "$11M, average", "$8.1M, median"], ["Company EBITDA", "$2.6M, average", "$2.5M, median"], ["Employees", "50, average", "30, median"]])
             + p("Read that with care. One column is averages and the other is medians, and averages run higher. The deals look alike. The hit rate is the real gap.",
                 "Searchers in Europe had a median age of 33. About 64% had an MBA and 36% worked with a partner. Only 5% were women.")),
            ("Internships in Europe with 2027 start dates",
             tbl(["Firm", "Where", "Language", "Dates and rules"], [
                 ["Pina Capital, private equity intern", "Berlin or Frankfurt", "German and English", "At least 3 months from early 2027"], ["Schulze Nachfolgekapital", "Berlin", "German and English", "3 to 6 months, full-time, from February 2027"], ["Linta Partners, founder's associate intern", "Berlin", "German and English", "At least 12 weeks, first quarter of 2027. Invests in searchers"],
                 ["WAD Capital, analyst internship", "Brussels, hybrid", "English. Dutch, French, German or Italian helps", "3 to 6 months. Final-year students and recent graduates. EU citizens only, no visa help"],
                 [go(HLPARIS, "Houlihan Lokey, M&amp;A off-cycle intern") + " (a bank, not a search fund)", "Paris", "French and English, both fluent", "Six months from July or September 2027. At least 6 months of earlier M&amp;A or similar internships"],
                 ["HoldCo Iberia, sourcing analyst intern", "Remote, Spain", "Spanish or Portuguese, plus English", "Pays a stipend. Needs access to SABI, a company database. Listing closes January 4, 2027"]])
             + p("These are over, but show what to watch for. Inveready in Barcelona wanted native Spanish for a January start and stopped taking applications December 25, 2026. Riva Capital in Barcelona hired paid analysts for six months from September 2026. Vericor Capital in the UK paid minimum wage for remote cold calling, with a deadline in May 2026. Perennia Capital in London ran an unpaid autumn term and posted again for interns in October 2026. Ask if that one is still open.",
                 f"Small firms take listings down fast. Confirm each one on its own page. US options are in {a('search-fund-internship', 'search fund internships')}.")),
            ("Can you legally work there?",
             card("You hold an EU passport", ["You generally don't need a work permit anywhere in the EU.", "The UK is separate. An EU passport alone does not give you the right to work there."], tag="Easiest")
             + card("You are a US student", ["Ask your study abroad office first. Student permits often allow some work, with limits that differ by country.", "Then ask the firm in writing: \"Can you host a student who needs a permit?\" Many tiny firms are not set up for it, so ask early.", "A remote internship still has tax and permit rules. Ask, do not guess."], tag="Plan early")
             + card("You are an EU or UK student going to the US", [f"Different rules apply. Start with {a('finance-internships-for-international-students', 'finance internships for international students')}."], tag="Other way")
             + p("This is general information, not immigration advice. Your school's international office can check your own case.")),
            ("An email that fits a European searcher",
             mail("Practicante para marzo a julio, analista de búsqueda", "Hola [name],\n\nI'm a third-year business student at [school] in Madrid. I read that you're looking for a B2B services company with 1 to 3 million euros of EBITDA.\n\nI built a list of 25 companies in that range from public filings, with owner age where it was available. It's attached.\n\nI'm free 20 hours a week from March to July, with a university internship agreement. I speak Spanish and English. Could we talk for 15 minutes?\n\nGracias,\n[name]\n[phone]")
             + p("Two European details in there. In France a signed internship agreement between student, school and firm is required, and schools elsewhere use them too, so say you can get one. And official company records are easy to search in some countries. The UK's Companies House lists directors and filed documents for free, which helps you spot older owners.",
                 "If you are under 18, have a parent read it first, and keep any call on video with an adult nearby.")),
            ("Programs that place searchers",
             ul("<b>Novastone Capital Advisors.</b> Runs a program that backs future CEOs. It reports 32 deals and more than 70 searchers in 11 countries since 2019. Those are its own numbers.",
                "<b>WAD Capital, Brussels.</b> CEO-in-Residence role with a monthly fee and full funding for the purchase. It looks for companies with 1 to 5 million euros of EBITDA and asks for at least two European languages.")
             + p(f"Both are for people with work experience, not students. How such programs trade pay for ownership is covered in {a('search-fund-accelerators', 'search fund accelerators')}.")),
            ("Conferences on the calendar",
             tbl(["Event", "Date", "Notes"], [
                 ["London Business School ETA Conference", "April 8 and 9, 2027", "Student-run, 8th edition, more than 300 people expected"], ["INSEAD ETA Conference, Fontainebleau", "May 22, 2027", "Near Paris"], ["IESE International Search Fund Conference, Barcelona", "Last held October 15 and 16, 2026", "The student fee was 350 euros. It has run every two years, so the next is likely in 2028"]])
             + p("One day there can replace months of cold emails. Prices and student rules change, so check each site.")),
            ("What to do from here, youngest first",
             ul("<b>17.</b> Keep up your second language. In Europe it decides who gets hired. We found no search fund there that takes high school interns.", "<b>18.</b> Pick a school with the language or the location. Read IESE's study summary, it's free.",
                "<b>19.</b> Plan the study abroad term now. Junior spring in Madrid, Barcelona, Berlin or London puts you within a train ride of the searchers.",
                "<b>20.</b> This is the best window. European internships often run 3 to 6 months and start in January, February or September. That fits a semester abroad or a gap term, not a 10-week US summer. Start emailing about four months ahead. If your junior summer is set aside for US banking, use the spring.",
                "<b>21.</b> Final-year students and new graduates are who most of these listings want. Several of the roles above run up to six months, which is hard to fit in before you graduate. Compare that with a master's in finance in Europe, and ask each school about internship terms and work rights. See " + a('masters-in-finance-for-investment-banking', "master's in finance") + " and " + a('off-cycle-finance-internships', 'off-cycle internships') + ".")),
            ("Sources", sources((*IESE, "country counts, European averages, searcher profile"), (*STAN, "US and Canada comparison"), ("Searchers Hub, jobs board", "https://www.searchershub.com/jobs", "Pina, Schulze and Linta listings"), ("WAD Capital, analyst internship", "https://wadcap.com/analyst-intern-form", "length, languages, citizenship"), ("WAD Capital, CEO-in-Residence", "https://wadcap.com/join-cir", "program terms"),
                                ("Inveready listing on Kit Empleo", "https://www.kitempleo.es/empleo/600863825/off-cycle-analyst-venture-and-private-equity-barcelona", "requirements, deadline"), (*HLPARIS, "intakes, languages, experience"), ("HoldCo Iberia listing on Eurojobs", "https://www.eurojobs.com/jobs/39547287/job-39547287", "closing date, languages"), ("Riva Capital post", "https://es.linkedin.com/posts/iagocanela_searchfund-eta-privateequity-activity-7482370584786481152-NUzM", "2026 analyst role"),
                                ("Vericor Capital listing, The R3cruit", "https://ther3cruit.co.uk/the-details-3600/", "2026 role, expired"), ("Perennia Capital listing, Searchfunder", "https://searchfunder.com/post/uk-search-fund-internship-application-autumn-2026", "2026 role, expired"), ("Perennia Capital, October 2026 post", "https://www.linkedin.com/feed/update/urn:li:activity:7513522493488447491", "intern hiring post"), ("Novastone, executive search program", "https://novastone-ca.com/programs/executive-search/", "deals, searchers, countries"),
                                ("LBS ETA Club post", "https://www.linkedin.com/feed/update/urn:li:activity:7524085569346342912", "April 2027 dates"), ("INSEAD ETA Conference", "https://www.insead.edu/insead-centre-entrepreneurship/entrepreneurship-through-acquisition/conference", "May 2027 date"), ("IESE International Search Fund Conference", "https://apply.iese.edu/international-search-fund-conference/", "2026 dates and student fee"), ("Your Europe, work permits", "https://europa.eu/youreurope/citizens/work/work-abroad/work-permits/index_en.htm", "EU nationals and work permits"), ("Service Public, internships in France", "https://www.service-public.gouv.fr/particuliers/vosdroits/F16734?lang=en", "internship agreement"), ("GOV.UK, company information", "https://www.gov.uk/get-information-about-a-company", "free Companies House records"), ("CapitalPad, search fund conferences", "https://capitalpad.com/search-fund-conferences/", "two-year cycle"),
                                note="Listings checked in December 2026, and the Paris one on January 2, 2027. Dollar figures are IESE's.")),
        ],
        faqs=[
            ("Which European country has the most search funds?", "Spain, with 98 of the 291 European search funds IESE counted through December 2025. The UK is second with 52, then Italy with 36, France with 35 and Germany with 32."),
            ("Are search funds in Europe more successful than in the US?", "A larger share of finished searches end in a purchase: about 78% against 58%. That is not the same as higher returns. IESE puts the overall return outside the US and Canada at 2.8x, against 4.75x in Stanford's US and Canada data."),
            ("Can I get a search fund internship in Europe with only English?", "It is harder. WAD Capital in Brussels works in English but asks for EU citizenship. UK funds work in English and need the right to work in the UK. The German and Spanish listings we found all ask for the local language."),
            ("When do European search funds hire interns?", "All year. Most listings we saw were for January to March 2027 starts and ran 3 to 6 months. September is the other common start."),
        ],
        related=["search-fund-internship", "what-is-a-search-fund", "off-cycle-finance-internships", "finance-internships-for-international-students", "search-fund-accelerators", "masters-in-finance-for-investment-banking", "search-fund-jobs", "remote-finance-internships"],
        cta=("Interviews in Berlin and Barcelona ask the same technicals. Practice them free.", "Start training free"),
    ),
]

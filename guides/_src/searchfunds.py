#!/usr/bin/env python3
"""Search fund / entrepreneurship through acquisition guides (Dec 22, 2026; refreshed Jan 2, 2027).

Why: zero pages on the site mentioned search funds. Google autocomplete shows steady demand for
"search fund internship", "search fund vs private equity", "search fund salary", "search fund
interview questions", "search fund investors" and "self funded search fund". Most ranking pages
still quote Stanford's 2024 study; these use the 2026 study (published June 30, 2026).

Every statistic comes from a source listed at the bottom of its page. Worked examples are labeled
illustrative and are computed below, not typed in.
Built by career_build.py together with the internship pages.
"""
from careerkit import a, card, mail, ol, p, problem, qa, script_block, sources, tbl, ul

PILLAR = "what-is-a-search-fund"
CTA = ("Search fund and PE interviews test the same things: valuation, LBO math and deal judgment. Practice them free, 5 minutes at a time.", "Start training free")

STAN = ("Stanford GSB, 2026 Search Fund Study (Case E967)", "https://www.gsb.stanford.edu/faculty-research/case-studies/2026-search-fund-study-selected-observations")
PRIMER = ("Stanford GSB, A Primer on Search Funds (2026 edition)", "https://www.gsb.stanford.edu/faculty-research/case-studies/primer-search-funds-practical-guide-entrepreneurs-embarking-search")
IESE = ("IESE Business School, International Search Funds 2026 (ST-689-E)", "https://www.iese.edu/media/research/pdfs/ST-0689-E")
YALE = ("Yale School of Management, Decomposing the Search Fund Model (Nov 2026)", "https://som.yale.edu/sites/default/files/2026-11/Decomposing-the-Search-Fund-Model-into-Elementary-Concepts.pdf")
YECON = ("Yale School of Management, Exploring Search Fund Entrepreneur Economics", "https://som.yale.edu/sites/default/files/2025-04/Exploring%20Search%20Fund%20Entrepreneur%20Economics.pdf")
YSTRUCT = ("Yale School of Management, Exploring Various Search Fund Structures", "https://som.yale.edu/sites/default/files/2025-04/Exploring%20Various%20Search%20Fund%20Structures.pdf")
YSBA = ("Yale School of Management, Understanding the SBA 7(a) Loan Program", "https://som.yale.edu/sites/default/files/2025-04/Exploring%20and%20Understanding%20the%20U.S.%20Small%20Business%20Administration%207%28a%29%20Loan%20Program.pdf")
SBA7 = ("US Small Business Administration, 7(a) loans", "https://www.sba.gov/loans/7a-loans/")
SBAN = ("SBA Information Notice 5000-880695, SOP 50 10 8.1", "https://cdn.www.sba.gov/app/uploads/2026/08/12204953/SBA%20Information%20Notice%205000-880695%20-%20Issuance%20of%20SOP%2050%2010%208.1.pdf?download=1")
NALLS = ("Nalls Davis, New SBA Rules for Main Street Acquisitions (Oct 2026)", "https://www.nallslaw.com/new-sba-rules-for-main-street-acquisitions-what-buyers-and-sellers-need-to-know")
CC25 = ("Citrin Cooperman, Fees and Carried Interest in the Independent Sponsor Sector (2025 report)", "https://www.citrincooperman.com/In-Focus-Resource-Center/Uncharted-No-More-Fees-and-Carried-Interest-in-the-Independent-Sponsor-Sector")
CC26 = ("Citrin Cooperman, 2026 Independent Sponsor Report", "https://www.citrincooperman.com/Focused-Programs/Independent-Sponsor-Report")
DOL = ("US Department of Labor, Fact Sheet 71: internships", "https://www.dol.gov/agencies/whd/fact-sheets/71-flsa-internships")
GLEN = ("Glendenning Partners, winter 2027 sourcing associate posting", "https://jobs.dover.com/glendenning-partners/ceb11a9c-35f6-4c66-939f-bb81c298aded")
LIGHT = ("Lighthouse Equity Partners, internships", "https://lighthouseequitypartners.com/internships/")
ARC = ("Arcbright Partners, careers", "https://arcbrightpartners.com/careers")
SFP = ("Search Fund Partners, support for searchers (lists active searchers)", "https://www.searchfunds.net/searchers")
PLP = ("Pacific Lake Partners, our story", "https://www.pacificlake.com/our-story")
RELAY = ("Relay Investments, about and FAQ", "https://www.relayinvestments.com/about")
ANA = ("Anacapa Partners, strategy", "https://www.anacapapartners.com/site/global/anacapa/strategy/index.gsp")
BOOTH = ("Chicago Booth Polsky Center, ETA program", "https://polsky.uchicago.edu/programs-events/entrepreneurship-through-acquisition/")
PENN = ("Penn Venture Lab, ETA program", "https://venturelab.upenn.edu/ETA")
CBS = ("Columbia Business School, ETA course B8523", "https://courses.business.columbia.edu/B8523")
CETA = ("Columbia ETA club", "https://groups.gsb.columbia.edu/ceta/home/")


# ---------------------------------------------------------------- the waterfall, computed
def split(basis, pref, years, equity, cap=0.25, served=None):
    """Investors get basis + compounding preferred return first. The searcher shares what is left:
    a third of `cap` at close, a third vesting over 4 years, a third on an IRR ladder 20% -> 35%.
    IRR is what investors net, so the ladder is solved by repeated substitution."""
    first = min(equity, basis * (1 + pref) ** years)
    common = equity - first
    vest = min((years if served is None else served) / 4, 1)
    s = cap
    for _ in range(200):
        inv = first + common * (1 - s)
        irr = (inv / basis) ** (1 / years) - 1
        step = min(max((irr - 0.20) / 0.15, 0), 1)
        s = 0.5 * s + 0.5 * cap / 3 * (1 + vest + step)
    inv = first + common * (1 - s)
    return dict(first=first, common=common, share=s, searcher=common * s, inv=inv, moic=inv / basis, irr=(inv / basis) ** (1 / years) - 1)


def loan(principal, rate, years):
    """Level annual payment."""
    return principal * rate / (1 - (1 + rate) ** -years)


M = lambda x: f"${x:.1f}M" if x >= 0.95 or x == 0 else f"${x:.2f}M"
R = [(eq, split(9.04, 0.08, 5, eq)) for eq in (10.0, 15.0, 25.0, 35.44, 50.0)]
ROWS_ECON = [[M(eq), M(r["first"]), M(r["common"]), f'{r["share"] * 100:.1f}%', f'<b>{M(r["searcher"])}</b>', f'{r["moic"]:.1f}x', f'{r["irr"] * 100:.0f}%'] for eq, r in R]
assert abs(split(9.04, 0.08, 5, 35.44)["searcher"] - 4.65) < 0.05  # matches Yale's published example

SBA_PAY = loan(3.0, 0.10, 10)
NOTE_PAY = loan(0.6, 0.06, 5)
DSCR = 1.0 / (SBA_PAY + NOTE_PAY)
MAXPAY = 1.0 / 1.25

GUIDES = [
    # ------------------------------------------------------------------ 1. pillar
    dict(
        slug=PILLAR, parent="what-is-private-equity",
        h1="What is a search fund? How it works, with 2026 data",
        title="What Is a Search Fund? How It Works (2026 Data) | M&A Prep",
        desc="A search fund backs one or two people to find, buy and run a small company. How it works, who invests, what searchers earn and the real success rates.",
        short="A search fund is a small pool of investor money that pays one or two people (the searchers) to find one private company, buy it and run it as CEO. The median recent deal costs about $16 million. Of searches that have ended, 58% bought a company and 42% did not.",
        lede=["Most people think there are two ways to run a company: start one or climb to the top of one. A search fund is the third way. You raise a little money, spend about two years looking, buy one good small business and become its CEO.",
              f"This is the main guide. For the student angle, go to {a('search-fund-internship', 'search fund internships')}. For the money, see {a('search-fund-economics', 'search fund economics')}."],
        sections=[
            ("How a search fund works, step by step",
             tbl(["Stage", "What happens", "Typical time"], [
                 ["1. Raise", "Pitch investors for money to cover your salary and search costs", "3 to 12 months"],
                 ["2. Search", "Contact thousands of owners, meet dozens, sign a letter of intent (LOI)", "18 to 24 months"],
                 ["3. Close", "Due diligence, bank debt, investor equity, purchase agreement", "3 to 6 months"],
                 ["4. Operate", "Become CEO, keep it steady, then grow it", "4 to 7 years"],
                 ["5. Exit", "Sell the company and split the proceeds", "6 to 12 months"]])
             + p("Times are from Yale School of Management's 2026 field guide. Add it up and a full run takes seven to eight years. It is a career choice, not a side project.")),
            ("The two pots of money",
             p("This part confuses almost everyone, so take it slowly. Investors put money in <b>twice</b>.")
             + tbl(["", "Search capital", "Acquisition capital"], [
                 ["When", "Day one", "When a deal is ready to close"],
                 ["Size", "Median $550,000 per searcher", "Most of the equity for a roughly $16M purchase"],
                 ["Pays for", "Salary, travel, software, diligence", "The company"],
                 ["Must investors join?", "They already chose to", "No. It is a right, not a duty"],
                 ["If no deal happens", "The money is gone", "Never called"]])
             + p("As a reward for going first, search capital usually converts at 1.5x when a deal closes. An investor who put in $50,000 is credited with $75,000 of the new company.")),
            ("What the numbers say in 2026",
             p("Stanford has tracked this model since 1984. Its 2026 study covers 862 funds in the US and Canada.")
             + tbl(["Measure", "2026 study"], [
                 ["Funds tracked since 1984", "862"],
                 ["Concluded searches that bought a company", "58%"],
                 ["Same figure for searches launched 2021 to 2024", "48%"],
                 ["Acquisitions that made investors money", "74%"],
                 ["Total IRR for investors, before taxes", "33.9%"],
                 ["Return on investment", "4.75x"],
                 ["Same two, without funds that returned 10x or more", "27% and 2.8x"]])
             + p(f"Read the last row twice. A small group of huge winners lifts the average a lot. We break that down in {a('search-fund-returns', 'search fund returns')}.")),
            ("What kind of company gets bought",
             tbl(["2024 to 2025 deals", "Median"], [
                 ["Purchase price", "$16.0M"], ["Revenue", "$8.1M"], ["EBITDA", "$2.5M"], ["EBITDA margin", "25%"],
                 ["Price", "6.2x EBITDA"], ["Employees", "30"], ["Time from launch to close", "21 months"]])
             + p("These are steady, boring companies on purpose: repeat customers, healthy margins, an owner who wants to retire. Services was the top industry in 2024 and 2025, followed by software and education.",
                 f"If multiples like 6.2x are new to you, read {a('valuation-multiples', 'valuation multiples')} and {a('what-is-ebitda', 'what EBITDA is')} first.")),
            ("Who becomes a searcher",
             ul("Median age is 32.", "80% have an MBA. 61% took a class on buying a business.", "Top backgrounds: consulting (19%), private equity (18%), banking and finance (15%).",
                "34% search with a partner. Partnered searches bought a company 58% of the time, solo searches 43%.", "14% are women.")
             + p("You do not need an MBA. You do need investors to believe you can run a company of 30 people, and work experience helps: people with more than two years after college closed 55% of the time, against 40% for those with a year or less.")),
            ("What the searcher earns",
             tbl(["Phase", "Pay"], [
                 ["While searching", "$148,000 average salary (2024 to 2025)"],
                 ["First year as CEO", "$256,000 median total cash"],
                 ["CEO for 5+ years", "$325,000 median total cash"],
                 ["Equity", "Up to 25% of the common equity solo, up to 30% shared by partners"]])
             + p(f"The equity is where the big money can be, and it is far from guaranteed. Among CEOs who sold, 22% made $10 million or more and another 22% made nothing. More in {a('search-fund-salary', 'search fund salary')}.")),
            ("Types of search funds",
             tbl(["Type", "Who pays for the search", "Trade-off"], [
                 ["Traditional", "A group of 10 to 20 investors", "Salary and mentors, but you give up most of the equity"],
                 [a("self-funded-search-fund", "Self-funded"), "You do", "You can own most of the company, but you usually guarantee the loan yourself"],
                 ["Accelerator or incubator", "One sponsor firm", "More support and structure, less ownership"],
                 ["Long-duration", "Investors who plan to hold 10+ years", "Built to keep buying and never rush a sale. 63% of the 67 Stanford counted launched since 2024"]])),
            ("Is a search fund right for you?",
             card("Good signs", ["You want to run something, not advise the people who do.", "You can take rejection every day for two years.", "You would move to a small city for the right company.", "Your family is on board with uneven pay."], tag="Yes")
             + card("Warning signs", ["You mainly want prestige or a safe path.", "You dislike cold calls. Searching is a sales job.", "You need high, steady pay right now."], tag="Think twice")
             + p(f"The cheapest way to find out is to spend a semester with someone doing it. That is what a {a('search-fund-internship', 'search fund internship')} is for.")),
            ("Sources", sources(
                (*STAN, "fund counts, returns, deal medians, searcher profile, pay"), (*YALE, "stages, timing, step-up, equity terms"), (*PRIMER, "structure and terms"))),
        ],
        faqs=[
            ("Is a search fund the same as private equity?", f"No. A private equity firm buys many companies and hires managers to run them. A searcher buys one and becomes its CEO. See {a('search-fund-vs-private-equity', 'search fund vs private equity')}."),
            ("How much money do you need to start a search fund?", "In a traditional search, almost none of your own. Investors fund it. The median raise in 2024 and 2025 was $550,000 per searcher from about 13 investors. In a self-funded search you cover all costs yourself."),
            ("What is the success rate of search funds?", "Stanford's 2026 study found 58% of concluded searches bought a company. Of those purchases, 74% made money for investors. For searches launched from 2021 to 2024 that have ended, the purchase rate drops to 48%."),
            ("Who invented the search fund?", "Stanford credits Professor Irv Grousbeck and three of his students. The first funds date to 1984. One early searcher, Jim Southern, later co-founded Pacific Lake, now one of the best-known investors in search funds."),
            ("Can you do a search fund without an MBA?", "Yes. In the latest group 80% had an MBA, so 20% did not. Without one, investors will lean harder on your work experience and references."),
            ("What happens if a searcher never finds a company?", "The fund closes and the search capital is lost. The searcher does not have to pay it back. That was the result for 42% of concluded searches."),
        ],
        related=["search-fund-internship", "search-fund-vs-private-equity", "search-fund-economics", "how-to-start-a-search-fund", "self-funded-search-fund", "entrepreneurship-through-acquisition", "search-fund-interview-questions", "what-is-private-equity"],
        cta=CTA,
    ),
    # ------------------------------------------------------------------ 2. internship
    dict(
        slug="search-fund-internship", parent=PILLAR,
        h1="Search fund internships: what you do, pay and how to get one",
        title="Search Fund Internships: Pay, Tasks, How to Get One | M&A Prep",
        desc="Search fund internships are the easiest way for a student to touch real deals. What interns do, real 2026-27 postings and pay, red flags and a cold email.",
        short="A search fund intern helps one or two searchers find a company to buy: building lists of targets, researching industries, writing to owners and screening deals. Most are remote, part-time and open to undergraduates. Pay ranges from unpaid with credit to about $25 an hour, sometimes with a bonus if your lead becomes the deal.",
        lede=["Goldman takes fewer than 1 in 100 applicants. A searcher working alone from a spare room gets far fewer emails and needs the help more. That gap is your chance.",
              f"New to the model? Read {a(PILLAR, 'what a search fund is')} first. It takes five minutes and you will need it for the interview."],
        sections=[
            ("What a search fund intern does all day",
             tbl(["Task", "What it looks like", "Skill you build"], [
                 ["Industry research", "Is commercial laundry a good business? Who are the top 50 owners?", "Market sizing, judgment"],
                 ["Target lists", "Find 50 companies a week that fit the searcher's rules", "Sourcing, data tools"],
                 ["Outreach", "Draft and track emails and letters to owners", "Sales writing"],
                 ["Screening", "Read a broker's summary, estimate EBITDA, say pass or call", f"{a('what-is-ebitda', 'EBITDA')}, quick valuation"],
                 ["CRM work", "Keep every owner and follow-up in HubSpot or similar", "Organization"],
                 ["Deal support", "Help with a model or diligence list if an LOI gets signed", f"{a('what-is-an-lbo', 'LBO basics')}"]])
             + p("One searcher, Arcbright Partners, publishes the split for its interns: sourcing and outreach 35%, research 30%, screening 15%, CRM and AI tools 15%, learning sessions 5%. Expect a lot of list building. The deal work is real, but it comes in bursts.")),
            ("Real search fund internships and what they paid",
             p("These were posted publicly for 2026 and 2027. Some have closed. Use them to know what normal looks like.")
             + tbl(["Fund", "Setup", "Hours", "Pay as posted"], [
                 ["Glendenning Partners, sourcing associate (applications closed December 20)", "Remote, Jan 11 to Mar 26, 2027", "About 10 a week", "$25 an hour"],
                 ["Lighthouse Equity Partners", "Remote, June 1 to Aug 15, rising juniors and seniors", "5 days a week, 4 hours a day", "$35,000 finder's fee if a company you source is bought"],
                 ["Arcbright Partners", "Structured split of tasks, NDA required", "Set with the intern", "Honorarium or academic credit"],
                 ["Several solo searchers on Searchfunder, fall 2026", "Remote", "10 to 15 a week", "Unpaid, credit supported"]])
             + p("Two things stand out. Almost everything is remote. And cash pay is thin, so be picky about who you learn from.")),
            ("Is an unpaid search fund internship legal?",
             p("Sometimes. For a for-profit employer in the US, the Labor Department points to a \"primary beneficiary\" test. It asks who gains more from the arrangement: you or the firm. School credit, real training and a schedule built around classes point toward you. Doing the work an employee would do points toward the firm, and then you are owed at least minimum wage.",
                "No single factor decides it. But if a searcher wants 20 hours a week of pure list building with no teaching, that is a job, and jobs are paid.")),
            ("Where to find one",
             ol("<b>Investor websites.</b> Funds that back searchers publish who they back. Search Fund Partners lists its active searchers by name on one page. That is a ready-made outreach list.",
                "<b>Searchfunder.</b> The main online community for searchers. It has a jobs area where solo searchers post intern roles.",
                "<b>Handshake and school job boards.</b> Search \"search fund\", \"entrepreneurship through acquisition\" and \"sourcing intern\".",
                "<b>ETA clubs.</b> Columbia, Chicago Booth, Yale, Wharton and others have them. Second-year MBAs about to launch a search often want help and have no budget for staff.",
                "<b>LinkedIn.</b> Search the title \"Searcher\" or \"Managing Partner\" with \"search fund\", then filter by your school.")
             + p(f"Send 30 short emails before you judge the channel. Our {a('cold-email-investment-banking', 'cold email guide')} covers follow-ups.")),
            ("The cold email",
             mail("Finance sophomore, can build your HVAC target list",
                  "Hi [Name],\nI saw on [investor's] site that you're searching for a services business in the Midwest. I'm a sophomore studying finance and I want to learn how a search works from the inside.\nI put together 15 commercial HVAC companies in Ohio with owner names and founding year, attached. If it's useful, I'd like to do this for you about 10 hours a week this spring.\nWould a 15-minute call next week work?\n[Your name]")
             + p("The attachment is the whole trick. You already did the job once. Swap in your own school, a real industry they list and a real list you built.")),
            ("What the hiring process looks like",
             p("Glendenning's posting lays out its steps, and they are typical: resume plus three short answers, a behavioral assessment, a work sample (build a list of 50 targets), a one-page memo, then a 45-minute conversation.",
                f"Prepare for that with {a('search-fund-interview-questions', 'search fund interview questions')}. The most likely test is not a technical one. It is \"here are our rules, find me ten companies\".")),
            ("Questions to ask before you say yes",
             card("A good searcher can answer all of these", [
                 "How long have you been searching, and who are your investors?", "What did your last intern do in week one? Can I talk to them?",
                 "How often will we meet, and will you review my work?", "Will I see a CIM, a model or an owner call?", "Is it paid? If not, how does the credit work?"])
             + card("Walk away if", ["They will not name their investors or say they are self-funded.", "They have six interns and no plan for any of them.", "They ask you to pay for training.", "They want you to call owners pretending to be someone else."], tag="Red flags")),
            ("What to do at 17, 18, 19, 20 and 21",
             tbl(["Your age", "Realistic move", "Why it works"], [
                 ["17, high school senior", "Shadow a local owner who bought their business, then offer one free target list to a searcher near you", "Most postings ask for a college student, but nobody turns down a good list"],
                 ["18, freshman", "10 hours a week, remote, during a semester", "First finance line on your resume, no GPA needed yet"],
                 ["19, sophomore", "Spring or summer internship, before junior recruiting starts", "Gives you a deal story in time for bank and PE interviews"],
                 ["20, junior", "Spring internship if your summer 2027 plan fell through, or a second one next to it", "Lighthouse and others take rising seniors"],
                 ["21, senior", "Ask for a full-time associate or analyst seat, or a paid internship after graduation", "A searcher who just signed a deal needs help with diligence and the first 100 days"]])
             + p("Seniors, one honest warning. A searcher has a fixed budget and one job to fill at most, so full-time roles are rare. The better target is a searcher who has already bought a company. That business has 30 employees, a new CEO and nobody to build reports. Search \"chief of staff\" or \"finance analyst\" at companies owned by search fund CEOs.",
                 "If you are 17, get a parent involved before you share personal details with someone you met online, and keep calls on video with your parent aware.")),
            ("How to write it on your resume",
             tbl(["Weak", "Strong"], [
                 ["Interned at a search fund", "Search Fund Analyst Intern, [Fund] ($1M to $5M EBITDA targets)"],
                 ["Helped find companies", "Built a list of 400 pest control companies in 6 states; 22 owners replied and 3 reached a first call"],
                 ["Did research", "Wrote a 4-page industry memo that moved the fund from staffing to fire safety"]])
             + p(f"The examples are illustrative. Use your own true numbers. In interviews this becomes a deal story, which most sophomores do not have. See {a('finance-internship-resume', 'how to write a finance internship resume')}.")),
            ("How it compares to other internships",
             tbl(["", "Search fund", "Boutique bank", "Big bank summer analyst"], [
                 ["Who gets in", "Anyone who shows useful work", "Networking and basics", "Top 1% or so of applicants"],
                 ["Pay", "$0 to about $25 an hour", "Often hourly", "About $53 an hour"],
                 ["Brand on resume", "Low", "Medium", "High"],
                 ["Closeness to decisions", "Very high", "Medium", "Low"],
                 ["Leads to a full-time job there", "Rarely", "Sometimes", "Often"]])
             + p(f"Best use: freshman or sophomore year, or during a semester, as the step that gets you a {a('investment-banking-internship', 'banking')} or {a('private-equity-internship', 'private equity')} internship later.")),
            ("Sources", sources(GLEN, LIGHT, ARC, (*SFP, "active searcher list"), DOL, (*CETA, "says members get summer internships with current searchers"),
                                note="Postings checked in December 2026. Small funds take listings down fast. The unpaid roles were listings on Searchfunder that have since expired.")),
        ],
        faqs=[
            ("Do search fund internships pay?", "Some do. Recent postings range from unpaid with academic credit to $25 an hour. A few add a bonus if a company the intern found is bought, such as the $35,000 finder's fee Lighthouse Equity Partners lists."),
            ("Can freshmen get a search fund internship?", "Yes. Searchers care about whether you can build a clean list and write a good email. A sample of your work beats a class year."),
            ("Are search fund internships remote?", "Most are. Searchers often work alone, and research, lists and outreach can be done from anywhere."),
            ("Does a search fund internship help for investment banking?", "It helps with your story and gives you real examples of screening companies. It does not replace technical prep. You will still be asked accounting, valuation and DCF questions."),
            ("How many hours a week is it?", "Usually 10 to 20 during the school year. Glendenning asks for about 10. Lighthouse's summer role is four hours a day, five days a week."),
        ],
        related=["search-fund-interview-questions", PILLAR, "finance-internships", "private-equity-internship", "off-cycle-finance-internships", "cold-email-investment-banking", "sophomore-finance-internships", "remote-finance-internships"],
        cta=("Land the first call, then nail it. Practice valuation and fit questions free, 5 minutes at a time.", "Start training free"),
    ),
    # ------------------------------------------------------------------ 3. interview questions
    dict(
        slug="search-fund-interview-questions", parent=PILLAR,
        h1="Search fund interview questions, with answers",
        title="Search Fund Interview Questions and Answers | M&A Prep",
        desc="25 search fund interview questions with answers, for interns, analysts and searchers pitching investors: fit, screening, deal math and a sample case.",
        short="Search fund interviews test three things: do you understand the model, can you tell a good small company from a bad one, and can you do quick deal math. Interns also get a work sample, usually a target list. Know the 2026 numbers: $16M median price, 6.2x EBITDA, 58% of concluded searches buy.",
        lede=["There are two kinds of search fund interview. In one, a searcher is hiring you as an intern or associate. In the other, you are the searcher and investors are deciding whether to back you. This page covers both.",
              "Click a question to see the answer. Say yours out loud first."],
        sections=[
            ("Questions about the model", qa([
                ("What is a search fund, in one minute?", "\"It's a small pool of capital that pays one or two people to find, buy and run a single private company. Investors fund the search first, then choose whether to fund the deal. The searcher becomes CEO and can earn up to about 25% of the equity if investors do well.\""),
                ("How is this different from private equity?", "\"A PE firm owns a portfolio and hires managers. A searcher buys one company and is the manager. The deals are also much smaller, about $16 million at the median.\""),
                ("Why would an owner sell to a searcher instead of a competitor?", "A competitor may cut staff and drop the name. A searcher moves in, keeps the team and carries the company on. For an owner who is retiring and cares about employees, that can matter as much as the last dollar of price."),
                ("What are the odds of success?", "\"Stanford's 2026 study says 58% of concluded searches bought a company, and 74% of those made money for investors. For searches launched since 2021 the purchase rate is lower, about 48%.\" Knowing the second number shows you read past the headline."),
                ("Why do investors put money in twice?", "The first check buys an option. They learn how the searcher thinks for two years before deciding on the big check. In return, their first check converts at about 1.5x."),
                ("What is the step-up?", "Search capital is credited at 1.5x when a deal closes. $50,000 of search money becomes $75,000 of equity in the company."),
            ])),
            ("Screening questions", qa([
                ("What makes a good search fund company?", "Recurring or repeat revenue, margins around 20% or better, EBITDA of $1M to $5M, no customer above roughly 10% to 15% of sales, low need for new equipment, an industry that is growing, and an owner with a real reason to leave."),
                ("What would make you pass right away?", "One customer is half of revenue. The owner is the only salesperson. Revenue swings with the economy. Earnings that only appear after a page of add-backs. A turnaround."),
                ("Is a roofing company a good target?", "Think out loud. Storm work is lumpy, but commercial re-roofing and maintenance contracts repeat. Ask how much is service work, how leads arrive and whether crews are employees or subcontractors. The answer is less important than the questions."),
                ("How would you find 50 commercial laundry companies in Texas?", "Say your steps: trade association member lists, state license and permit data, Google Maps by city, LinkedIn by industry and headcount, then a sheet with owner name, age of company, size guess and email. Then you would rank them by fit before anyone writes a word."),
                ("An owner says EBITDA is $2 million. How do you check it?", "Ask for three years of tax returns and financials. List each add-back and ask if a new owner would still pay it. Subtract a market salary for the owner's job. In a real deal, an accounting firm does a quality of earnings report."),
                ("What is an add-back you would reject?", "\"One-time\" costs that show up every year, and the owner's below-market pay treated as savings. If you must hire a $180,000 CEO, that cost is real."),
            ])),
            ("Deal math questions",
             problem("Quick return on a search deal", "You buy a company with $2.5M EBITDA at 6x with half debt. In five years EBITDA is $3.5M, debt is gone and you sell at 7x. What do equity holders make, before fees and the searcher's share?",
                     [("Price", "$2.5M × 6", "$15.0M"), ("Equity in", "$15.0M × 50%", "$7.5M"), ("Exit value", "$3.5M × 7", "$24.5M"), ("Debt left", "", "$0"),
                      ("<b>MOIC</b>", "$24.5M ÷ $7.5M", "<b>3.3x</b>"), ("<b>IRR</b>", "3.3x over 5 years", "<b>≈ 27%</b>")],
                     f"Same steps as any {a('paper-lbo-practice-problems', 'paper LBO')}. Then add one sentence: \"about a third of that gain is paying down debt, the rest is growth and a slightly better multiple.\"")
             + problem("Can the company pay its loan?", "A buyer borrows $3.0M at 10% over 10 years to buy a company with $1.0M of EBITDA. The yearly payment is about $490K. Is that safe?",
                       [("Coverage", "$1.0M ÷ $0.49M", "≈ 2.0x"), ("SBA minimum for a first purchase", "", "1.25x"), ("Room", "2.0x against 1.25x", "Healthy")],
                       "Then name what is missing: taxes, new equipment and any seller note also come out of that $1.0M, so real coverage is lower.")
             + qa([("Would you rather buy at 4x with no growth or 7x growing 12% a year?", "There is no single right answer. At 4x with no growth, debt paydown does the work and you must believe earnings hold. At 7x you need the growth to show up. Say which risk you would rather own and what you would check."),
                   ("How does multiple expansion happen?", "You buy a $2.5M EBITDA company that depends on its founder and sell a $5M EBITDA company with a manager, clean books and less customer risk. Bigger and safer sells for more per dollar of earnings.")])),
            ("Fit questions for interns", qa([
                ("Why a search fund and not a bank?", "\"I want to see how someone decides whether to buy a business. At a bank I would build pages about that decision. Here I get to help make the list it starts from.\" Then name the industry this searcher is looking at."),
                ("This is mostly list building. Are you fine with that?", "Say yes, and prove it: mention a tedious thing you did well and kept accurate. Searchers quit on interns who get bored in week three."),
                ("Tell me about a time you got rejected a lot.", "Sales jobs, fundraising, club recruiting and cold emails all work. Give the number of tries, what you changed and what happened."),
                ("How do you use AI tools?", "Be specific about one workflow and how you checked it. \"I used it to pull owner names from 200 websites, then hand-checked 30 and found 4 errors\" beats \"I use it for research\"."),
            ])),
            ("Questions investors ask searchers", qa([
                ("Why you?", "Investors back the person first, because there is no company yet. Show times you led people, sold something and kept going when it was bad."),
                ("Why now, and is your partner or family on board?", "They ask because searches fail when life at home does. You may have to move to wherever the company is. Have a real answer."),
                ("What will you search for?", "Two or three industries with a reason for each, plus rules on size, margin and geography. Say you expect to change your mind, and how you would decide."),
                ("What will you do in your first 100 days as CEO?", "Listen, meet every employee and top customer, and change very little. The common advice is to avoid big moves in the first six months."),
                ("What if you have not found anything after 18 months?", "Talk about what you would change by month 6 and month 12. Stanford found that searchers who signed an LOI in the first six months ended up buying a company 74% of the time."),
            ])),
            ("The work sample: how to win it",
             ol("<b>Restate the rules</b> at the top: industry, size, region, what counts as a fail.", "<b>Quality over count.</b> If they ask for 50, send 50 real ones, not 80 with 30 bad.",
                "<b>Add one useful column</b> nobody asked for, like \"years in business\" or \"owner near retirement age?\"", "<b>Flag your top 5</b> with one line each on why.", "<b>List what you were unsure about.</b> Searchers trust people who say so.")),
            ("Which ones to practice at 17, 18, 19, 20 or 21",
             ul("<b>17.</b> You are asking an owner for a day of shadowing, not sitting an interview. Practice one answer: why you want to see how the business runs. Two sentences is plenty.",
                "<b>18.</b> The rejection question and the \"this is mostly list building\" question. Then make a practice list of 10 companies in one trade, so you have something to show.",
                "<b>19.</b> All the intern fit questions, plus a full work sample of 25 companies with your top 5 flagged.",
                "<b>20.</b> Add the quick return problem above. Do it on paper, out loud, in under five minutes.",
                "<b>21.</b> Everything here. Spend the most time on \"4x with no growth or 7x with growth\", because a full-time hire is expected to have an opinion and defend it.")),
            ("Sources", sources((*STAN, "success rates, deal medians, LOI timing"), (*YALE, "step-up, equity, first six months advice"), (*NALLS, "1.25x coverage rule"))),
        ],
        faqs=[
            ("Are search fund interviews technical?", "Less than banking interviews. Expect EBITDA, multiples, simple LBO math and business judgment. You will rarely be asked detailed accounting questions as an intern."),
            ("How long is a search fund interview process?", "For interns, often one or two calls plus a work sample. One posted process has four steps ending in a 45-minute conversation. For searchers raising a fund, the median raise takes about three months."),
            ("What should I ask a searcher in an interview?", "Ask how they chose their industries, what killed their last signed LOI, and what a great intern did for them. The LOI question usually starts the best part of the conversation."),
        ],
        related=["search-fund-internship", PILLAR, "private-equity-interview-questions", "paper-lbo-practice-problems", "irr-moic-cheat-sheet", "search-fund-economics", "what-is-ebitda", "behavioral-interview-questions-finance"],
    ),
    # ------------------------------------------------------------------ 4. how to start
    dict(
        slug="how-to-start-a-search-fund", parent=PILLAR,
        h1="How to start a search fund: a step-by-step plan",
        title="How to Start a Search Fund: Step-by-Step (2026) | M&A Prep",
        desc="How to start a search fund in 9 steps: choose a structure, write the PPM, raise about $550K, run the search, sign an LOI and close. With 2026 timing data.",
        short="Pick a structure (investor-backed or self-funded), talk to 25 to 35 people already doing it, write a private placement memorandum, and raise about $550,000 per searcher from roughly 13 investors. Then contact thousands of owners. Recent searchers took a median of 21 months from launch to closing.",
        lede=["You can start a search fund with no company, no idea for a product and very little of your own money. What you cannot skip is the order. Here is the plan, with the timing real searchers hit.",
              f"If you are still deciding whether to do it at all, start with {a(PILLAR, 'what a search fund is')}."],
        sections=[
            ("Step 1: Decide who pays for the search",
             tbl(["", "Investor-backed", "Self-funded"], [
                 ["Salary while searching", "Yes, about $148,000 on average", "No"], ["Your ownership", "Up to 25% (solo)", "Often a majority"],
                 ["Deal size", "About $16M median", "Usually smaller, often $500K to $1.5M of EBITDA"], ["Personal guarantee on debt", "Usually no", "Yes, with an SBA loan"], ["Who can fire you", "A board", "Nobody but the bank"]])
             + p(f"The full comparison is in {a('self-funded-search-fund', 'self-funded search funds')}.")),
            ("Step 2: Talk to 25 to 35 people first",
             p("Relay Investments, one of the larger backers of searchers, tells people to speak with 25 to 35 searchers and operators before they raise. Talk to some who failed. Ask what month they knew.",
                "These calls also become your investor introductions. Former searchers write checks.")),
            ("Step 3: Solo or with a partner?",
             tbl(["", "Solo", "Partners"], [
                 ["Bought a company (concluded searches)", "43%", "58%"], ["Max equity", "Up to 25%", "Up to 30%, shared"], ["Returned 5x to 10x", "12%", "27%"]])
             + p("Partners do better in Stanford's data on both counts. But each one ends up with less of the pie, and a bad partnership can sink the company. Do not team up with someone you have never worked with.")),
            ("Step 4: Write the PPM",
             p("The private placement memorandum is the legal offering document investors read. Use a lawyer who has done search funds before. It usually covers:")
             + ul("Who you are and why you will be a good CEO", "The industries you will search and why", "Rules for a good target: size, margin, growth, customer mix", "How you will find companies: direct outreach, brokers or both", "The budget for two years, and how many units you are selling", "Terms: step-up, preferred return and your equity")),
            ("Step 5: Raise the search capital",
             tbl(["2024 to 2025 searchers", "Median"], [["Raised per searcher", "$550,000"], ["Number of investors", "13"], ["Time to raise", "3 months"]])
             + p(f"One lead investor makes the rest easier. Relay says it typically takes 15% to 25% of a search. See {a('search-fund-investors', 'who invests in search funds')}.")),
            ("Step 6: Build the outreach machine",
             p("Now you are in sales. Thousands of emails and calls turn into dozens of real owner conversations. This is where interns earn their keep.")
             + tbl(["Funnel stage", "Rough scale"], [["Owners contacted", "Thousands"], ["Meaningful conversations", "Dozens to about a hundred"], ["LOIs signed by those who bought", "2.5 on average"], ["Companies bought", "One"]])
             + p("Run two channels: write to owners directly, and get to know brokers so you see what is for sale. Track everything in a CRM from day one.")),
            ("Step 7: Get to an LOI early",
             p("Time is the enemy. In Stanford's data, searchers who signed a letter of intent in the first six months went on to buy a company 74% of the time. Within the first year, 65%.",
                "The buyers in the latest group signed their first LOI about seven months in, and most first LOIs did not close.")
             + tbl(["Why signed LOIs die", "Share of searchers citing it"], [["Something found in due diligence", "79%"], ["Price", "45%"], ["Investors not convinced", "40%"]])),
            ("Step 8: Close the deal",
             ul("<b>Quality of earnings:</b> an accounting firm checks that profits are real and repeat.", "<b>Debt:</b> a bank loan and often a seller note, where the owner is paid part of the price over time.",
                "<b>Equity:</b> your investors decide, one by one, whether to put in the big check.", "<b>Legal:</b> purchase agreement, employment terms, board.")
             + p(f"In Yale's worked example, a $15.5M purchase uses $7.75M of bank debt and about $8.2M of investor cash. The math is in {a('search-fund-economics', 'search fund economics')}.")),
            ("Step 9: Take over without breaking it",
             p("On day one 30 people wonder if they still have jobs. Tell them. Meet the top customers. Keep the seller around for the handover. The standard advice is to change as little as you can for six months, because you do not yet know which odd habits are holding the place up.")),
            ("What to do now if you are a student",
             ol(f"Get a {a('search-fund-internship', 'search fund internship')}. One semester shows you the daily grind.", f"Learn the deal math: {a('what-is-an-lbo', 'LBO basics')} and {a('irr-moic-cheat-sheet', 'IRR and MOIC')}.",
                "Take a job where you lead people or sell. Searchers with more than two years of work after college did better: 55% bought, against 40%.", "Read Stanford's primer. It is the standard manual.", f"Look at {a('entrepreneurship-through-acquisition', 'schools with ETA classes')} if an MBA is in your plan.")),
            ("Sources", sources((*STAN, "timing, raise size, LOI data, partner data"), (*PRIMER, "the standard how-to"), (*YALE, "PPM contents, funnel, deal example"), (*RELAY, "25 to 35 conversations, 15% to 25% stake"), (*YSTRUCT, "self-funded deal size"))),
        ],
        faqs=[
            ("How long does it take to start a search fund?", "Raising the money takes a median of three months once you formally begin, but most people spend months before that meeting investors and searchers. From launch to buying a company, the recent median is 21 months."),
            ("How much does it cost to run a search fund?", "The median raise is $550,000 per searcher for about two years. It covers salary, travel, software, legal work and diligence on deals that fall through."),
            ("Do I need my own money?", "Not in a traditional search. In a self-funded search you need to cover living costs, search costs and part of the down payment. SBA rules ask for at least 10% equity in a first purchase."),
            ("Can I start a search fund right out of college?", "It is rare. The median searcher is 32. Investors are betting that you can run a company, so a few years of managing people or deals helps a lot."),
            ("What is a PPM in a search fund?", "A private placement memorandum. It is the offering document that tells investors who you are, what you will look for, your budget and the terms."),
        ],
        related=[PILLAR, "self-funded-search-fund", "search-fund-investors", "search-fund-economics", "search-fund-internship", "entrepreneurship-through-acquisition", "search-fund-salary", "what-is-an-lbo"],
        cta=CTA,
    ),
    # ------------------------------------------------------------------ 5. economics
    dict(
        slug="search-fund-economics", parent=PILLAR,
        h1="Search fund economics: who gets what, with a calculator",
        title="Search Fund Economics: Equity, Step-Up, Waterfall | M&A Prep",
        desc="Search fund economics explained: the 1.5x step-up, 8% preferred return, three equity tranches and a full exit waterfall. Includes a free searcher calculator.",
        short="Investors get their money back first, plus a preferred return that is usually 8% a year. What remains is the common equity. A solo searcher can earn up to 25% of it in three equal parts: one at closing, one over about four years as CEO, and one only if investors earn a 20% to 35% IRR.",
        lede=["\"You get 25% of the company\" is the line people hear. It is not quite true. You get up to 25% of what is left after investors are paid back with interest, and a third of that depends on how well they do.",
              "This page walks the money from the first check to the last. Then try your own numbers in the calculator."],
        sections=[
            ("The four terms to know",
             tbl(["Term", "What it means", "Usual number"], [
                 ["Step-up", "Search money counts for more once a deal closes", "1.5x: $50,000 becomes $75,000"],
                 ["Preferred return", "Interest-like growth investors collect before the searcher", "8% a year, compounding"],
                 ["Participating preferred", "Investors get money back and still share in the rest", "Standard in traditional searches"],
                 ["Carried equity", "The searcher's share of the common", "Up to 25% solo, up to 30% for partners"]])),
            ("How the searcher's equity is earned",
             tbl(["Part", "Share (solo)", "Earned when"], [
                 ["1. Acquisition", "8.33%", "The deal closes"], ["2. Time", "8.33%", "Bit by bit over about 4 years as CEO"], ["3. Performance", "8.33%", "Investors net a 20% IRR (start) up to 35% (full)"]])
             + p("The third part is a ladder. At a 28% IRR you are 8 points into a 15-point climb, so you earn 8/15 of it, about 4.4%. At 19% you earn none of it.")),
            ("A full example, start to finish",
             p("This follows the worked example in Yale's November 2026 field guide, which uses medians from the Stanford study. The company and searcher are made up.")
             + tbl(["Step", "Math", "Result"], [
                 ["Buy", "$2.5M EBITDA × 6.2", "$15.5M"], ["Bank loan", "50%", "$7.75M"], ["Investor cash, with deal costs", "", "$8.2M"],
                 ["Search capital, stepped up", "$550K × 1.5", "$0.83M"], ["<b>Investor basis</b>", "", "<b>$9.04M</b>"],
                 ["Five years later", "7% growth a year, debt repaid", "$3.5M EBITDA"], ["Sell", "$3.5M × 10, plus cash, minus costs", "$35.4M to owners"],
                 ["Investors first", "$9.04M plus 8% a year for 5 years", "$13.3M"], ["Common equity left", "$35.4M − $13.3M", "$22.2M"],
                 ["<b>Searcher</b>", "21.0% of the common", "<b>$4.65M</b>"], ["<b>Investors, total</b>", "$13.3M + $17.5M", "<b>$30.8M: 3.4x, 28% IRR</b>"]])
             + p("Notice how the 25% turned into 21% of the common, and about 13% of the total. Still $4.65 million for someone who put in no cash.")),
            ("What moves the searcher's payout",
             p("Same company, same $9.04M basis, same five years. Only the sale value changes. These rows are our own math using the terms above.")
             + tbl(["Sale value to owners", "Investors first", "Common left", "Searcher's share", "Searcher gets", "Investor MOIC", "Investor IRR"], ROWS_ECON)
             + p("Look at the $10M row. The company sold for more than investors put in, and the searcher gets nothing, because the preferred return used up all of it. This is why \"a modest win\" can feel like a loss to the CEO.")),
            ("Why the exit multiple matters so much",
             p("In the example, the company was bought at 6.2x and sold at 10x. Yale's authors point out that about two-thirds of the gain in company value came from that jump, not from growth. If it had sold at the same 6.2x, investors would have made about 2.3x instead of 3.4x, and the searcher about $1.5 million instead of $4.65 million.",
                f"You control growth and quality. You do not control what buyers pay in five years. See {a('lbo-value-creation-bridge', 'the value creation bridge')} for how to split a return into its parts.")),
            ("Practice problem",
             problem("Find the searcher's take", "Investors have a $6M basis and an 8% preferred return. After exactly 5 years the owners receive $20M. The searcher has earned the first two parts and none of the third. What does the searcher get? (1.08 to the 5th is about 1.47.)",
                     [("Investors first", "$6M × 1.47", "$8.8M"), ("Common left", "$20M − $8.8M", "$11.2M"), ("Share earned", "8.33% + 8.33%", "16.7%"), ("<b>Searcher</b>", "$11.2M × 16.7%", "<b>≈ $1.9M</b>")],
                     "Then check the third part: investors would get $18.1M on $6M, about 3.0x or a 25% IRR. That is above 20%, so in practice some of the third part would be earned too. Good catch if you said so.")),
            ("What the data says about real payouts",
             ul("Among search fund CEOs who have sold, 22% got $10 million or more in equity. The same share, 22%, got zero.", "Yale puts the median equity payout for those who exit at about $2.25 million, or roughly $300,000 for each year of the journey.",
                "Many searchers never get that far: 42% of concluded searches ended with no company.")
             + p(f"Cash pay along the way is covered in {a('search-fund-salary', 'search fund salary')}.")),
            ("Sources", sources((*YALE, "worked example, tranches, step-up, median payout"), (*YECON, "IRR ladder and vesting"), (*PRIMER, "20% to 30% equity in three parts"), (*STAN, "payout distribution"))),
        ],
        faqs=[
            ("How much equity does a searcher get?", "Up to 25% of the common equity for a solo searcher and up to 30% shared between partners, earned in three equal parts. It sits behind investors' capital and preferred return."),
            ("What is the step-up in a search fund?", "Investors who fund the search are credited with 1.5 times that amount when a company is bought. It pays them for taking the earliest risk."),
            ("What is a search fund preferred return?", "A yearly return, usually 8% compounding, that builds up on investors' money and is paid before the searcher shares in anything."),
            ("Do searchers invest their own money?", "Not in a traditional search fund. Their stake is earned through work. Self-funded searchers do put in cash and usually sign a personal guarantee."),
            ("Is the searcher's equity taxed as capital gains?", "It depends on how the equity is set up and held. Searchers use a tax lawyer when the deal is structured, and you should too."),
        ],
        related=[PILLAR, "search-fund-returns", "search-fund-salary", "irr-moic-cheat-sheet", "lbo-value-creation-bridge", "self-funded-search-fund", "paper-lbo-practice-problems", "how-to-start-a-search-fund"],
        cta=("If you can walk through this waterfall, you can walk through an LBO. Practice both free.", "Start training free"),
    ),
    # ------------------------------------------------------------------ 6. self-funded
    dict(
        slug="self-funded-search-fund", parent=PILLAR,
        h1="Self-funded search: buying a business with an SBA loan",
        title="Self-Funded Search Fund: SBA Rules and Math (2026) | M&A Prep",
        desc="How a self-funded search works: you pay for the search, use an SBA 7(a) loan up to $5M and can own most of the company. New October 2026 SBA rules inside.",
        short="In a self-funded search you pay your own way while you look, then buy a smaller company, often $500,000 to $1.5 million of EBITDA, with an SBA 7(a) loan of up to $5 million. You can end up owning most of it. The price of that is no salary while you search and a personal guarantee on the loan.",
        lede=["Stanford says self-funded searches are the most common kind, though nobody counts them carefully. You keep far more of the company. You also carry far more of the risk.",
              "SBA rules for buying a business changed on October 1, 2026. Many guides still show the old ones. The current rules are below."],
        sections=[
            ("Self-funded vs traditional",
             tbl(["", "Self-funded", "Traditional"], [
                 ["Pays for the search", "You", "10 to 20 investors"], ["Salary while searching", "None", "About $148,000 average"], ["Typical target EBITDA", "$500K to $1.5M", "$1M to $5M, median $2.5M"],
                 ["Main debt", "SBA 7(a) loan", "Bank loan, often no personal guarantee"], ["Your ownership", "Often 70% or more", "Up to 25% solo"], ["Board control", "Usually you", "Investors"], ["If it fails", "Your savings and maybe your house", "Your time"]])
             + p("One published case: Ross Butler, a 2021 Yale graduate, bought an IT company in Cleveland with an SBA loan and preferred equity. He put in no personal cash and kept 75% of the equity.")),
            ("The SBA rules that matter (updated October 1, 2026)",
             tbl(["Rule", "What it says now"], [
                 ["Maximum 7(a) loan", "$5 million"], ["Your equity", "At least 10% of the project for a first purchase"],
                 ["Seller note as equity", "Counts only if it is on full standby (no payments during the loan), and with other limited sources covers no more than half the 10%"],
                 ["Debt coverage", "Earnings must be at least 1.25x yearly debt payments, up from 1.15x"], ["Based on", "Last year or the average of the last two. Projected growth generally does not count"],
                 ["Quality of earnings report", "Required when the business price is $3 million or more"], ["Personal guarantee", "Everyone who owns 20% or more"],
                 ["Earnouts", "Not allowed"], ["Seller can stay on as a consultant", "Up to 24 months, up from 12"], ["Loan length", "Usually up to 10 years, longer with real estate"]])
             + p("This is a plain summary, not legal advice. Lenders can be stricter than the SBA, and a lawyer who does these deals is worth the money.")),
            ("The math on a $4 million purchase",
             p("An illustrative deal: a company earning $1.0M of EBITDA, bought at 4x.")
             + tbl(["Source of money", "Share", "Amount", "Yearly payment"], [
                 ["SBA 7(a) loan, 10 years at 10%", "75%", "$3.0M", f"${SBA_PAY * 1000:,.0f}K"], ["Seller note, 5 years at 6%", "15%", "$0.6M", f"${NOTE_PAY * 1000:,.0f}K"], ["Cash equity", "10%", "$0.4M", "None"],
                 ["<b>Total</b>", "100%", "<b>$4.0M</b>", f"<b>${(SBA_PAY + NOTE_PAY) * 1000:,.0f}K</b>"]])
             + p(f"Coverage is $1.0M ÷ ${SBA_PAY + NOTE_PAY:.2f}M, or about {DSCR:.1f}x. That clears 1.25x. The most debt service this company could carry under the rule is $1.0M ÷ 1.25 = ${MAXPAY * 1000:,.0f}K a year. But taxes, equipment and your own salary come out of the same $1.0M, so {DSCR:.1f}x is less roomy than it looks.",
                 "Interest rates here are made up for the example. SBA rates move with the prime rate.")),
            ("What can go right",
             p("Yale published a model of a self-funded deal: $1M EBITDA bought at 4x with 80% debt, outside investors funding the 20% equity for a 10% preferred return and 25% of the common, and the searcher keeping 75%. With 10% yearly growth and a sale at 5.5x in year five, the searcher makes about $4.6 million and investors make 3.1x.",
                "That is about what a traditional searcher makes in Yale's $15.5M example, from a company less than half the size. Ownership does that.")),
            ("What can go wrong",
             ul("<b>The guarantee is real.</b> If the company cannot pay, the bank can come after what you own.", "<b>Small means fragile.</b> At $1M of EBITDA, losing one customer or one manager can wipe out your cushion.",
                "<b>You are alone.</b> No board, no investor group, no one checking your diligence.", "<b>Broken deals cost you.</b> Legal and accounting bills on a deal that dies come out of your savings.",
                "<b>You may have to be the salesperson, the CFO and the HR department</b> for the first year.")),
            ("Who should pick this path",
             card("Self-funded fits if you", ["Want to stay in one city. Investors usually want a national search.", "Have savings or a working partner to cover one to two years.", "Care more about control than about size.", "Do not have the resume investors look for."], tag="Good fit")
             + card("Go traditional if you", ["Need a salary now.", "Want a bigger company and a board that has done it before.", "Will not sign a personal guarantee."], tag="Better fit elsewhere")),
            ("Do self-funded searchers have investors?",
             p("Often, yes, but only once there is a deal. You find the company first, then raise the equity gap from individuals. Outside investors usually stay under 20% each, because anyone at 20% or more has to guarantee the SBA loan. The big traditional search investors mostly stay out of these deals.",
                f"More in {a('search-fund-investors', 'search fund investors')}.")),
            ("Sources", sources((*SBAN, "effective date of the new rules"), (*NALLS, "summary of acquisition changes"), (*SBA7, "loan maximum and uses"), (*YSBA, "guarantees, deal structure, modeled returns"), (*YSTRUCT, "typical size, pros and cons"), (*YALE, "how common it is"),
                                ("Yale School of Management, Ross Butler acquires BPI", "https://som.yale.edu/blog/ross-butler-21-acquires-cleveland-based-bpi-information-systems"))),
        ],
        faqs=[
            ("How much money do I need for a self-funded search?", "Plan for your living costs for a year or two, search and diligence costs, and at least part of a 10% down payment. On a $4M purchase, 10% is $400,000, which can come partly from investors."),
            ("Can you buy a business with 10% down?", "With an SBA 7(a) loan, 10% is the minimum equity for a first purchase. Up to half of that can come from a seller note on full standby or similar sources, so some buyers put in 5% cash. Lenders may ask for more."),
            ("What is the SBA debt coverage ratio for buying a business?", "As of October 1, 2026, at least 1.25x for a first acquisition. It was 1.15x before. It is based on past earnings, not projections."),
            ("What is the difference between a self-funded searcher and an independent sponsor?", f"A self-funded searcher plans to be the CEO. An independent sponsor finds deals, raises money for each and usually hires the CEO. See {a('search-fund-vs-independent-sponsor', 'search fund vs independent sponsor')}."),
            ("Do I have to personally guarantee an SBA loan?", "Yes, if you own 20% or more of the business. The guarantee is unlimited."),
        ],
        related=[PILLAR, "search-fund-economics", "how-to-start-a-search-fund", "search-fund-investors", "search-fund-vs-independent-sponsor", "entrepreneurship-through-acquisition", "what-is-an-lbo", "search-fund-salary"],
        cta=CTA,
    ),
    # ------------------------------------------------------------------ 7. vs PE
    dict(
        slug="search-fund-vs-private-equity", parent=PILLAR,
        h1="Search fund vs private equity: 9 real differences",
        title="Search Fund vs Private Equity: Pay, Risk, Role | M&A Prep",
        desc="Search fund vs private equity compared: deal size, daily work, pay, risk and career path. Which one fits you, and how to go from one to the other.",
        short="Private equity firms buy many companies with a big fund and hire people to run them. A searcher buys one small company and runs it. PE pays more, sooner and with less risk. A search fund makes you a CEO around age 34, with up to 25% of the upside and a real chance of ending with nothing.",
        lede=["Both buy private companies with debt and equity. After closing day they have almost nothing in common. One goes looking for the next deal. The other goes to work at the company.",
              f"Background: {a('what-is-private-equity', 'what private equity is')} and {a(PILLAR, 'what a search fund is')}."],
        sections=[
            ("Side by side",
             tbl(["", "Search fund", "Private equity"], [
                 ["Companies bought", "One", "Many, across a fund"], ["Who runs it", "The searcher, as CEO", "A hired or existing CEO"], ["Typical size", "$16M median price", "From about $10M to many billions"],
                 ["Money", "Raised for one deal, investors opt in", "Committed fund, managers decide"], ["Team", "One or two people", "Dozens to thousands"], ["Your day", "Cold calls, then running a company", "Models, diligence, portfolio reviews"],
                 ["Holding period", "Often 5 to 7 years or more", "Usually 3 to 7 years"], ["Pay early on", "About $148,000 while searching", f"See {a('private-equity-salary', 'PE salary')}"], ["Biggest risk", "No deal, or a failed company", "Not making partner"]])),
            ("The job is different, not just the size",
             p("A PE associate looks at a company from outside. You study it, model it, help buy it, then watch it through monthly reports. A search CEO deals with the forklift that broke this morning.",
                "Ask yourself which bad day you would rather have: a model that will not balance at midnight, or telling an employee of 15 years that the job is going away. Neither is fun. One of them is yours.")),
            ("How the money compares",
             tbl(["", "Search fund", "Private equity"], [
                 ["Upside", "Up to 25% of common equity in one company", "A slice of carry across a fund"], ["Spread of outcomes", "Huge: 22% of exited CEOs made $10M+, 22% made $0", "Narrower: pay rises each year if you stay"], ["When it arrives", "At exit, often year 7 or 8", "Salary and bonus now, carry later"], ["Diversified?", "No. One company", "Yes"]])
             + p(f"Investors in search funds have done well: a 33.9% IRR in Stanford's 2026 count, or 27% without the biggest winners. But investors own many searches. You own one. See {a('search-fund-returns', 'search fund returns')}.")),
            ("Deal differences an interviewer may ask about",
             ul("<b>Debt:</b> search deals use less. Yale's standard example is 50%. Large LBOs can go higher.", "<b>Price:</b> 6.2x EBITDA at the median. Bigger companies cost more per dollar of earnings.",
                "<b>Value creation:</b> in search it is mostly growth, better systems and a higher multiple at exit. In large PE it also includes cost cuts and add-on purchases.",
                "<b>Sourcing:</b> searchers write to owners directly. Large PE firms mostly see deals through banks running auctions.")
             + p(f"The return math is identical. If you know {a('irr-moic-cheat-sheet', 'IRR and MOIC')} and a {a('paper-lbo-practice-problems', 'paper LBO')}, you can do both.")),
            ("Can you go from one to the other?",
             p("<b>PE to search:</b> common. In the latest group, 18% of searchers came from private equity, second only to consulting. You already know deals. What you will need to show is that you can lead people.",
                "<b>Search to PE:</b> possible, mostly as an operating partner or at a small firm that values someone who has run a company. It is not a planned path to a large fund.",
                "<b>After selling:</b> many go again, invest in new searchers or join boards.")),
            ("Which should a student aim for?",
             card("Aim for PE first if", ["You want training and a strong name on your resume.", "You like analysis more than managing.", "You are not sure yet. PE keeps more doors open."], tag="Private equity")
             + card("Aim for search if", ["You have wanted to run something since you were a kid.", "You would take $150,000 and control over $300,000 and a boss.", "You are fine being unknown."], tag="Search fund")
             + p(f"You can test both before graduation. Do a {a('search-fund-internship', 'search fund internship')} during a semester and aim for a {a('private-equity-internship', 'PE')} or {a('investment-banking-internship', 'banking')} summer.")),
            ("How to answer \"Why PE and not a search fund?\"",
             script_block("Sample", "\"I like the idea of running a company one day, and I looked closely at search funds. But right now I want to see twenty deals, not one, and learn from people who have done it for decades. I would rather build judgment across many companies before I bet several years on a single one.\"")
             + p("Flip it if you are in the other chair. The point is to show you know both and chose.")),
            ("So what do you do this year?",
             tbl(["Your age", "Move", "Why"], [
                 ["17", "Run something small: a team, a shift, a club budget", "It tells you which chair you would like, the analyst's or the owner's"],
                 ["18", "Join a finance club and talk to one local owner who bought the business", "You hear both worlds before you pick a side"],
                 ["19", f"Do the bank and PE applications first. See {a('sophomore-finance-internships', 'sophomore internships')}", "Big junior-summer programs take applications while you are a sophomore. Searchers hire all year"],
                 ["20", "Search fund work during a semester, PE or banking in the summer", "You get one real deal story and one known name"],
                 ["21", "Not sure? Take the job with the most training", "PE to search is a common move. Search to PE is not"]])),
            ("Sources", sources((*STAN, "deal size, returns, pay, backgrounds"), (*YALE, "roles, debt level, timeline"), note="PE descriptions are general. Size and holding period vary a lot by firm.")),
        ],
        faqs=[
            ("Is a search fund considered private equity?", "It is a close cousin. It buys private companies with equity and debt, and some people call it micro private equity. The difference is that the person who finds the deal becomes the CEO."),
            ("Which pays more, a search fund or private equity?", "Private equity pays more in salary and bonus for most people. A search fund can pay more in total if the company does very well, but 22% of CEOs who sold received no equity payout at all."),
            ("Do search funds use LBOs?", "Yes. Most purchases use bank debt plus investor equity, so the math is the same as a small LBO."),
            ("Is a search fund riskier than private equity as a career?", "Yes. 42% of concluded searches never bought a company. A PE job pays you whether or not this year's deals work."),
        ],
        related=[PILLAR, "private-equity-internship", "what-is-private-equity", "private-equity-vs-venture-capital", "search-fund-vs-independent-sponsor", "search-fund-salary", "why-private-equity-answer", "private-equity-salary"],
        cta=("PE and search interviews both test LBO math. Get fast at it, free.", "Start training free"),
    ),
    # ------------------------------------------------------------------ 8. vs independent sponsor
    dict(
        slug="search-fund-vs-independent-sponsor", parent=PILLAR,
        h1="Search fund vs independent sponsor: fees, carry and role",
        title="Search Fund vs Independent Sponsor, Compared | M&A Prep",
        desc="Search fund vs independent sponsor: who runs the company, how each gets paid (2% closing fee, 5% of EBITDA, carry) and which one fits your background.",
        short="Both buy companies without a committed fund, raising money deal by deal. A searcher buys one company and becomes the CEO, with investors paying for the search. An independent sponsor pays their own way, keeps the current CEO or hires one, and earns fees plus carried interest on each deal they do.",
        lede=["These get mixed up because neither has a big fund behind it. The clean way to tell them apart: after closing, where does this person sit? In the CEO's chair, or on the board?",
              "The independent sponsor numbers here come from Citrin Cooperman's yearly survey, the one the industry quotes."],
        sections=[
            ("Side by side",
             tbl(["", "Search fund", "Independent sponsor"], [
                 ["Role after closing", "CEO", "Board member and owner's representative"], ["Number of companies", "One", "Several over time"], ["Search costs paid by", "Investors (traditional)", "The sponsor"], ["Money for the deal", "Mostly the same group that funded the search", "New investors each time, often family offices"],
                 ["Typical target", "Median $2.5M EBITDA", "79% target $2M to $5M EBITDA"], ["Paid through", "Salary plus up to 25% of common equity", "Closing fee, yearly fee and carry"], ["Usual background", "MBA, about 32, first-time CEO", "Former PE or banking professionals"]])),
            ("How independent sponsors get paid",
             tbl(["Fee", "Most common answer in the survey"], [
                 ["Closing fee", "2% of the transaction value (56% of those using a percentage)"], ["Closing fee in dollars", "$251,000 to $500,000 is the most common range"],
                 ["Yearly management fee", "5% of EBITDA (69% of those using a percentage)"], ["Yearly fee in dollars", "$251,000 to $500,000 for 54%"], ["Hurdle rate", "8% to 9.9% for 63%"], ["Top carry rate", "25% or more on a typical deal for 64%"]])
             + p("These are 2025 survey results from more than 170 people in the field. The 2026 edition, with 187 respondents, found that 84% of those who had sold a company returned at least 3x to investors. Remember that survey respondents choose to answer, so treat that as a flattering picture.")),
            ("Work the numbers on one deal",
             problem("Year-one pay on a $20M deal", "An independent sponsor closes a $20M purchase of a company with $4M EBITDA. The closing fee is 2% and the yearly fee is 5% of EBITDA. What comes in during the first year, before any carry?",
                     [("Closing fee", "$20M × 2%", "$400K"), ("Yearly fee", "$4M × 5%", "$200K"), ("<b>Total</b>", "", "<b>$600K</b>")],
                     "Now subtract what it took: maybe two years with no pay, plus legal bills on the deals that died. A searcher would have earned a salary through that time instead.")),
            ("Which one is riskier?",
             p("They carry different risks. A traditional searcher is paid while looking, but has one shot and must be good at running a company. An independent sponsor has no paycheck until a deal closes, but can do several and does not need to be an operator.",
                "The sponsor also has a trust problem. With no fund, sellers worry the money will not show up. Searchers have a softer version of that: investors can say no to the deal, and 40% of searchers said lack of investor support killed at least one LOI.")),
            ("Which fits you?",
             card("Search fund", ["You want to lead people every day.", "You are early in your career.", "You want mentors and a salary while you look."], tag="Operator")
             + card("Independent sponsor", ["You have closed deals before and have investor contacts.", "You want to own pieces of several companies.", "You can go a year or two without income."], tag="Dealmaker")
             + p(f"There is a middle ground. A {a('self-funded-search-fund', 'self-funded searcher')} pays their own way like a sponsor but becomes the CEO like a searcher.")),
            ("What this means for interns",
             p(f"Both hire students, and the work overlaps: target lists, industry memos and first-pass screening. With a sponsor you are more likely to see models and lender materials. With a searcher you are more likely to talk to owners. Either one belongs in your {a('search-fund-internship', 'search fund internship')} hunt, so search for \"independent sponsor intern\" too.")),
            ("Where each one fits, from 17 to 21",
             p("At 17 or 18, neither is a job you need to chase. Take the deal above, change the price by 10% and work out the new fees and carry by hand. Once you can explain who gets paid and when, you know more about this than most interns do on day one.",
               "At 19, write to searchers first. Many investors list the searchers they back on their own sites, so they are easier to find than sponsors. At 20, lean toward a sponsor if banking or PE interviews are next, since models and lender papers are easier to talk about there.",
               "At 21, ask both the same thing before you say yes: who will teach me, and what happens to my job if no deal closes this year? These are very small teams, and that answer matters more than the title.")),
            ("Sources", sources((*CC25, "fees, hurdles and carry"), (*CC26, "target size, returns, family offices"), (*STAN, "search fund size, LOI failures"), (*YALE, "searcher role and equity"))),
        ],
        faqs=[
            ("What is an independent sponsor?", "Someone who finds companies to buy and raises money for each deal separately, instead of raising a fund first. Older articles say \"fundless sponsor\"."),
            ("Do independent sponsors run the companies they buy?", "Usually no. They sit on the board, help with strategy and keep or hire a CEO."),
            ("What carry do independent sponsors get?", "Carry is usually tiered. In the 2025 Citrin Cooperman survey, 64% could reach 25% or more at the top tier, and most used an 8% to 9.9% hurdle."),
            ("Can a searcher become an independent sponsor?", "Yes. After an exit, a former searcher has a track record and investor contacts, which are the two things a sponsor needs."),
        ],
        related=[PILLAR, "search-fund-vs-private-equity", "self-funded-search-fund", "search-fund-investors", "search-fund-economics", "private-equity-internship", "family-office-internship", "what-is-private-equity"],
        cta=CTA,
    ),
    # ------------------------------------------------------------------ 9. salary
    dict(
        slug="search-fund-salary", parent=PILLAR,
        h1="Search fund salary: searcher, CEO, analyst and intern pay",
        title="Search Fund Salary: Searcher, CEO and Intern Pay | M&A Prep",
        desc="Search fund pay in 2026: searchers average $148,000, new CEOs $256,000 and long-serving CEOs $325,000, plus equity. What interns and associates make too.",
        short="Searchers averaged $148,000 a year while searching in 2024 and 2025. After buying a company, first-year CEOs earned a median of $256,000 in total cash, and those five or more years in earned $325,000. Equity can add millions or nothing: of CEOs who sold, 22% got $10 million or more and 22% got zero.",
        lede=["Search fund pay comes in three layers: a modest salary while you look, a real CEO paycheck once you buy, and equity that may or may not pay at the end. Most articles only talk about the third.",
              "All pay figures are from Stanford's 2026 study unless noted."],
        sections=[
            ("Pay at each stage",
             tbl(["Stage", "Cash pay", "Notes"], [
                 ["Searching", "$148,000 average", "Up from $139,000 in the prior group"], ["CEO, base at purchase", "$208,000 median", "Recent deals"], ["CEO, first year", "$256,000 median total cash", "Includes a $50,000 median bonus"],
                 ["CEO, 5+ years", "$325,000 median total cash", "$270,000 base plus $69,000 bonus at the medians"]])
             + p("Medians for base and bonus do not add up exactly to the median total, because the middle person is different for each one.")),
            ("The equity: a coin flip with a long tail",
             tbl(["Equity value to the CEO", "CEOs who have exited", "CEOs still operating (on paper)"], [["$10 million or more", "22%", "19%"], ["Zero", "22%", "24%"], ["Something in between", "56%", "57%"]])
             + p(f"Yale puts the median payout among those who exit at about $2.25 million. Spread over the whole journey, that is around $300,000 a year on top of salary. The formula is in {a('search-fund-economics', 'search fund economics')}, with a calculator.")),
            ("Compared with staying in banking or consulting",
             p("Be honest about the cost. A strong MBA graduate in banking or consulting will usually out-earn a searcher's $148,000 from day one. Over two years of searching, that gap is real money, and 42% of concluded searches end without a company.")
             + tbl(["Question", "Search fund", "Bank or consulting firm"], [["Cash in years 1 and 2", "Lower", "Higher"], ["Cash in years 3 to 7", "Closer", "Higher if promoted"], ["Chance of a $10M+ outcome", "Real but small", "Very small in this window"], ["Chance of falling behind", "High", "Low"]])
             + p(f"See {a('private-equity-salary', 'private equity salary')} and {a('investment-banking-internship-salary', 'banking internship pay')} for the other side.")),
            ("What search fund interns and associates make",
             tbl(["Role", "Posted pay"], [["Sourcing associate, Glendenning Partners (remote, 10 hours a week)", "$25 an hour"], ["Summer intern, Lighthouse Equity Partners", "$35,000 finder's fee if a sourced company is bought"], ["Intern, Arcbright Partners", "Honorarium or credit"], ["MBA intern, ExecCap (posted via Yale)", "Unpaid, with a $10,000 success bonus"], ["Many solo searchers", "Unpaid with credit"]])
             + p(f"Success bonuses sound great, but do the math. With about half of searches never buying anything, and most purchases coming from other leads, a $35,000 fee might be worth a few hundred dollars on average. Judge the role on what you will learn. More in {a('search-fund-internship', 'search fund internships')}.")),
            ("Self-funded searchers",
             p(f"They earn nothing while they look. After the purchase they set their own salary, inside what the bank allows, and own far more of the company. Yale's model of one deal gives the searcher about $4.6 million after five years from a $4 million purchase. That is a scenario, not an average. See {a('self-funded-search-fund', 'self-funded search')}.")),
            ("How pay gets set and raised",
             ul("<b>While searching:</b> it is a line in your budget, agreed when you raise the fund.", "<b>As CEO:</b> the board sets it. Size of company matters most: a $2.5M EBITDA business cannot pay like a big one.", "<b>Raises:</b> they follow growth. Many boards tie the bonus to EBITDA and a few goals.", "<b>Watch out for:</b> asking for a large raise early. Investors notice.")),
            ("What this money means if you are 17 to 21",
             ul("<b>17.</b> Nothing here is your pay yet. An hourly job with a real boss beats an unpaid title at this age.",
                "<b>18.</b> If you take unpaid search work, cap it at one semester and get the credit in writing first.",
                "<b>19.</b> Ten hours a week at $25 is $250 a week during term. That is a fair target to ask for once you have done one good list.",
                "<b>20.</b> Price the unpaid summer before you accept. Ten weeks of 40 hours at $25 is $10,000 you did not earn. Do the search work in a semester and keep the summer for a paid job if you can.",
                "<b>21.</b> The $148,000 searcher salary is not a first-job number. Most people who get it have years of work behind them. Pick your first job for what it teaches: selling, leading people or doing deals.")),
            ("Sources", sources((*STAN, "searcher and CEO pay, equity outcomes"), (*YALE, "median payout and yearly equivalent"), GLEN, LIGHT, ARC, (*YSBA, "self-funded model"))),
        ],
        faqs=[
            ("How much does a search fund CEO make?", "A median of $256,000 in total cash in the first year and $325,000 after five or more years, based on Stanford's 2026 study. Equity comes on top if the company is sold well."),
            ("How much do searchers get paid while searching?", "$148,000 a year on average for those active in 2024 and 2025. It comes out of the search capital investors put in."),
            ("How much do search fund analysts make?", "Few search funds have full-time analysts. Part-time sourcing roles are usually paid by the hour. One current posting pays $25 an hour."),
            ("Do search fund CEOs get rich?", "Some do. 22% of those who sold made $10 million or more in equity. The same share made nothing. The median was around $2.25 million."),
        ],
        related=["search-fund-economics", PILLAR, "search-fund-internship", "search-fund-returns", "private-equity-salary", "investment-banking-internship-salary", "self-funded-search-fund", "search-fund-vs-private-equity"],
        cta=CTA,
    ),
    # ------------------------------------------------------------------ 10. returns
    dict(
        slug="search-fund-returns", parent=PILLAR,
        h1="Search fund returns: what the 2026 Stanford study really says",
        title="Search Fund Returns 2026: 33.9% IRR, Explained | M&A Prep",
        desc="Search funds returned a 33.9% IRR and 4.75x in Stanford's 2026 study. Without the top 10% it is 20% and 2.1x. How to read the data like an investor.",
        short="Search funds in the US and Canada have returned a 33.9% IRR and 4.75x to investors since 1984, per Stanford's 2026 study. Take out the best 10% of funds and that falls to about 20% and 2.1x. A quarter of acquisitions lost money. The average is great because a few funds were enormous.",
        lede=["\"Search funds return 34% a year\" is true and misleading at the same time. This page shows both halves, using the study published June 30, 2026.",
              "If IRR and ROI are fuzzy, spend two minutes on the <a href=\"/guides/irr-moic-cheat-sheet/\">IRR and MOIC cheat sheet</a> first."],
        sections=[
            ("The headline, and what is under it",
             tbl(["Group of funds", "IRR", "ROI"], [["All funds", "33.9%", "4.75x"], ["Without the top 3", "32.8%", "3.78x"], ["Without the top 5", "31.9%", "3.42x"], ["Without every fund that made 10x or more", "27%", "2.8x"], ["Without the top 10% of funds", "20%", "2.1x"]])
             + p("Three funds out of hundreds move the ROI by a full turn. That is what a power law looks like. Venture capital investors know the feeling.")),
            ("What happens to 100 searches",
             p("Using Stanford's rates for concluded searches, out of 100 people who start:")
             + tbl(["Outcome", "About how many of 100"], [["Never buy a company", "42"], ["Buy one and lose all the money", "6"], ["Buy one and lose part of it", "9"], ["Make 1x to 2x", "12"], ["Make 2x to 5x", "16"], ["Make 5x to 10x", "10"], ["Make more than 10x", "5"]])
             + p("We worked these out from the published percentages: 58% buy, 74% of those gain, and so on. About 31 of 100 at least double investors' money.")),
            ("A second opinion from Yale",
             p("Yale researchers studied a different set of investors and got a cooler picture.")
             + tbl(["", "Stanford 2026", "Yale"], [["Concluded searches that bought", "58%", "64%"], ["Acquisitions with a gain", "74%", "68%"], ["Winners that made more than 10x", "11%", "3%"], ["Losers that lost everything", "39%", "23%"]])
             + p("The big gap is in the giant winners. One reason Yale offers: the investors in its sample may have missed them or put in less. If you could miss the best few deals, your own return would look like the lower rows in the first table.")),
            ("Are recent funds doing worse?",
             tbl(["Launch years", "Share that bought a company"], [["2007 to 2010", "86%"], ["2015 to 2018", "52%"], ["2019 to 2020", "60%"], ["2021 to 2022", "46%"], ["2023 to 2024", "49% so far"]])
             + p("More searchers are chasing similar companies. The ROI edged up from the 2024 study (4.5x to 4.75x) while the IRR slipped (35.1% to 33.9%), which fits longer holding periods. The most recent groups have not had time to exit, so nobody knows their real returns yet.")),
            ("What drives a good result",
             ul("<b>Repeat revenue.</b> Companies with recurring customers returned more.", "<b>Some debt at purchase.</b> Deals with some borrowing beat those with none.", "<b>Services businesses</b> did well as a group.", "<b>Partners.</b> 27% of partnered searches made 5x to 10x, against 12% of solo ones.",
                "<b>Selling at a higher multiple.</b> In Yale's worked example, about two-thirds of the gain in company value came from selling at 10x after buying at 6.2x.")
             + p("The last one is the one to worry about. If buyers pay less in the future, returns fall even if the companies are fine.")),
            ("Outside the US and Canada",
             p("IESE Business School tracks the rest of the world: 492 funds in 48 countries. Investors there have made 2.8x and a 30% IRR, up from 2.0x and 18% in the prior study. Spain has the most funds (98), then Mexico (59), Brazil (53), the UK (52) and Germany (32). In 2025, 82 new funds launched outside North America.")),
            ("How to talk about this in an interview",
             script_block("Sample", "\"The headline is a 34% IRR, but it's concentrated. Without the funds that returned 10x or more it's about 27% and 2.8x, and four in ten searches never buy anything. So for an investor it only works as a portfolio. For the searcher, who has one company, the average isn't the number that matters.\"")
             + p("That answer shows you can read a return figure instead of repeating it. It works for any asset class.")),
            ("Use these numbers at your age",
             tbl(["Age", "Do this", "What you learn"], [
                 ["17", "Take the 100-search table to your statistics class. Compare the average result with the middle one", "Why a few giant winners make an average lie"],
                 ["18", f"Turn 4.75x into a yearly rate for 5, 6 and 7 years. The {a('irr-moic-cheat-sheet', 'IRR and MOIC cheat sheet')} helps", "The same multiple is worth less when it takes longer"],
                 ["19", "Say the sample answer above from memory in under 30 seconds", "How to sound calm with numbers"],
                 ["20", "Multiply 58% by 74% and explain the result: about 43 of every 100 searches end up making investors money", "How to build a figure nobody handed you"],
                 ["21", "Offered a job with equity at a company a searcher just bought? Ask the price paid, the debt, and what has to happen before your equity is worth anything", "How to value your own offer"]])),
            ("Sources", sources((*STAN, "all US and Canada figures"), (*YALE, "comparison with Yale's investor research"), (*IESE, "international figures"),
                                ("Stanford GSB Insights, Search Funds Keep Offering a Proven Path to Ownership", "https://www.gsb.stanford.edu/insights/search-funds-keep-offering-proven-path-ownership"),
                                note="Returns are before taxes and include company values that have not been sold yet. Past returns do not predict future ones. This page is for learning, not investment advice.")),
        ],
        faqs=[
            ("What is the average return of a search fund?", "The total for all US and Canadian funds is a 33.9% IRR and 4.75x ROI in Stanford's 2026 study. Leaving out funds that made 10x or more, it is 27% and 2.8x."),
            ("How many search funds fail?", "42% of concluded searches never bought a company. Of those that did, 26% lost investors money. Together, a bit over half end with no gain."),
            ("Do search funds beat the stock market?", "Over the full history, yes. Stanford's public market equivalent is 2.88, meaning investors made almost three times what the same cash in the market would have made. That includes the giant winners."),
            ("How long do search fund investors wait for their money?", "Many years. The search takes about two, then the company is usually held for five or more."),
        ],
        related=["search-fund-economics", "search-fund-investors", PILLAR, "irr-moic-cheat-sheet", "search-fund-salary", "lbo-value-creation-bridge", "private-equity-vs-venture-capital", "search-fund-vs-private-equity"],
        cta=("Can you turn a MOIC into an IRR in your head? Practice it free, with instant feedback.", "Start training free"),
    ),
    # ------------------------------------------------------------------ 11. ETA
    dict(
        slug="entrepreneurship-through-acquisition", parent=PILLAR,
        h1="Entrepreneurship through acquisition (ETA): a plain guide",
        title="Entrepreneurship Through Acquisition (ETA) Guide | M&A Prep",
        desc="ETA means buying a business instead of starting one. The five ways to do it, which schools teach it, clubs and conferences, and how a student can begin.",
        short="Entrepreneurship through acquisition (ETA) means becoming an entrepreneur by buying an existing, profitable business instead of starting one. The search fund is the best-known way. Others are self-funded search, accelerators, long-duration funds and buying the company you already work for.",
        lede=["Startups begin at zero. ETA begins with customers, employees and profit on day one. You skip the hardest part of building a company and pay for that privilege.",
              f"People often use ETA and \"search fund\" as if they mean the same thing. Every {a(PILLAR, 'search fund')} is ETA, but not all ETA is a search fund."],
        sections=[
            ("ETA vs starting a company",
             tbl(["", "Buy (ETA)", "Start"], [["Day one", "Revenue, staff, customers", "An idea"], ["Main early risk", "Overpaying, or breaking it", "Nobody wants it"], ["Money needed", "Millions, mostly from banks and investors", "Small at first"], ["Most common failure", "Never finding a company", "Running out of cash"], ["Ceiling", "A good regional or niche company", "Anything"], ["Boss on day one", "A lender and maybe a board", "Nobody"]])),
            ("Five ways to do it",
             tbl(["Path", "How it works", "Good for"], [
                 ["Traditional search fund", "10 to 20 investors fund a two-year search and the purchase", "MBAs who want a salary and mentors"], [a("self-funded-search-fund", "Self-funded search"), "You pay to look, then use an SBA loan", "People who want control and one location"],
                 ["Accelerator or incubator", "One firm funds and trains a group of searchers", "First-timers who want structure"], ["Long-duration fund", "Investors commit for 10+ years to buy and build", "People who never want to sell"], ["Management buyout", "Buy the company you work for", "Managers whose owner is retiring"]])),
            ("Why it is growing",
             p("Two groups need each other. Many owners are near retirement with no one to hand the company to. The Census Bureau counts about 1 million US firms with 10 to 99 employees, and Yale's authors note that even 1% of those would be 10,000 targets.",
                "On the other side, more young professionals want to run something. In Stanford's latest group, 61% of searchers had taken an ETA class, up from 37% for those who launched in 2020 and 2021.")),
            ("Schools that teach ETA",
             tbl(["School", "What it offers", "Open to undergrads?"], [
                 ["Wharton / Penn", "MGMT 2130 (undergraduate), two MBA courses, an incubator and a fellowship of up to $50,000 for final-year graduate students", "<b>Yes.</b> MGMT 2130, and Venture Lab events are open to all Penn students"],
                 ["Chicago Booth", "Course, discovery cohort, fellows program, visiting advisors", "MBA focus"], ["Columbia", "Course B8523 (offered again in spring 2027) and a club with 225 members", "MBA focus"], ["Yale", "ETA club and the largest free library of notes and cases", "Notes are free to anyone"], ["Stanford", "Home of the search fund study and primer", "Both are published for anyone"]])
             + p("The free material is better than most paid courses. Start with Stanford's primer, then Yale's 2026 field guide.")),
            ("Conferences and communities",
             ul("<b>Booth-Kellogg ETA Conference.</b> The largest, with more than 900 people a year. The 13th was held October 30, 2026 in Chicago, so expect the next in fall 2027.", "<b>School clubs.</b> Many let outsiders join events. Ask.", "<b>Searchfunder.</b> The biggest online community. Good for finding searchers who need interns.", "<b>Podcasts.</b> Booth's ETA Insider interviews searchers of every type.")),
            ("What size company, and how much?",
             p("A traditional searcher's median purchase in 2024 and 2025 cost $16 million, with $8.1 million of revenue, $2.5 million of EBITDA and 30 employees. Self-funded buyers usually go smaller, about $500,000 to $1.5 million of EBITDA.",
                f"To see how a price like that gets paid for, read {a('what-is-an-lbo', 'what an LBO is')}. It is the same thing, only smaller.")),
            ("How to start as a student",
             ol("Read two free documents: Stanford's primer and Yale's field guide.", f"Learn to read three financial statements and {a('what-is-ebitda', 'EBITDA')}.", f"Get a {a('search-fund-internship', 'search fund internship')} for a semester.", "Shadow a small business owner for a day. Ask what they would worry about if they sold.", "Take a first job that teaches you to lead, sell or do deals. Most searchers start around 30.", f"When you are ready, follow {a('how-to-start-a-search-fund', 'the nine steps')}.")),
            ("One step for each age, 17 to 21",
             tbl(["You are", "This year", "Time it takes"], [
                 ["17", "Ask three local owners how they got the business: started it, bought it or inherited it. Somebody will tell you an ETA story without knowing the word", "Three short chats"],
                 ["18", "Take accounting as early as your school allows, and read Stanford's primer over one break", "One class, one weekend"],
                 ["19", "Work for one searcher for a semester. At Penn, take MGMT 2130 while you are still an undergrad", "About 10 hours a week"],
                 ["20", "Spend the summer on deals or on sales. A searcher needs both, and sales is the one students skip", "One summer"],
                 ["21", "Take a first job where you lead people, sell or close deals. Most searchers start around 30, so you are not behind", "The next few years"]])),
            ("Sources", sources((*YALE, "definition, target counts, variants"), (*STAN, "ETA course share, deal medians"), (*YSTRUCT, "structures and self-funded size"), PENN, BOOTH, CBS, CETA)),
        ],
        faqs=[
            ("What does ETA stand for in business?", "Entrepreneurship through acquisition: becoming a business owner by buying a company that already exists."),
            ("Is ETA less risky than a startup?", "The business risk is lower because the company already makes money. But you take on debt, you may never find a company, and you can still lose everything investors put in."),
            ("Can an undergraduate study ETA?", "Yes. Penn has an undergraduate course, MGMT 2130. Elsewhere, you can read the Stanford and Yale material for free and work for a searcher."),
            ("What is the best book on ETA?", "\"HBR Guide to Buying a Small Business\" by Richard Ruback and Royce Yudkoff and \"Buy Then Build\" by Walker Deibel are two popular ones. Read a free Yale note first to see if the topic holds you."),
        ],
        related=[PILLAR, "how-to-start-a-search-fund", "self-funded-search-fund", "search-fund-internship", "search-fund-vs-private-equity", "search-fund-investors", "where-business-grads-go", "what-is-an-lbo"],
        cta=CTA,
    ),
    # ------------------------------------------------------------------ 12. investors
    dict(
        slug="search-fund-investors", parent=PILLAR,
        h1="Search fund investors: who they are and what they look for",
        title="Search Fund Investors: Who They Are, What They Want | M&A Prep",
        desc="Who invests in search funds: Pacific Lake, Search Fund Partners, Relay, Anacapa and others, with facts from their own sites, plus terms and how to pitch.",
        short="Search fund investors are dedicated firms, former searchers and wealthy individuals. A typical search has about 13 of them. The best-known firms include Pacific Lake, Search Fund Partners, Relay Investments and Anacapa. They back the person first, then decide separately whether to fund the company.",
        lede=["Finding investors is the first test of a searcher: it is sales, and there is no product yet. It also matters to students, because investor websites are the best free map of who is searching right now.",
              "Facts about each firm come from its own website in December 2026."],
        sections=[
            ("Well-known search fund investors",
             tbl(["Firm", "What it says about itself", "Based in"], [
                 ["Pacific Lake Partners", "Founded 2009. 200+ search funds backed, 120+ companies, $1.58B of committed capital across 8 funds", "Boston and the Bay Area"],
                 ["Search Fund Partners", "Founded 2003 as the first PE fund dedicated to search funds. More than 150 search acquisitions", "Menlo Park, CA"],
                 ["Relay Investments", "First fund in 2013. More than $200M managed, 250+ searchers backed, 160+ companies. Also invests outside the US", "Boston"],
                 ["Anacapa Partners", "Run by a former searcher who led three searches between 1990 and 2005", "Check its site"]])
             + p("This is a starting list, not a ranking. Dozens of smaller firms and hundreds of individuals also invest.")),
            ("The three kinds of investors",
             tbl(["Type", "What they add", "What to know"], [["Dedicated firms", "Money, templates, a network of CEOs", "Often lead. Relay says it usually takes 15% to 25% of a search"], ["Former searchers", "Real advice at 10 pm", "Smaller checks, very high value"], ["Individuals and family offices", "Industry contacts", "May be new to the model, so explain more"]])
             + p("A good group has all three. One lead firm sets the tone, a few ex-CEOs pick up the phone, and individuals fill the rest.")),
            ("What they get",
             ul("The right, but not the duty, to invest in the company you find.", "A 1.5x step-up on the search money if you buy.", "A preferred return, usually 8% a year, before you share in profits.", "Seats on the board.")
             + p(f"Across all US and Canadian funds they have made a 33.9% IRR, or 27% without the biggest winners. See {a('search-fund-returns', 'returns')} and {a('search-fund-economics', 'economics')}.")),
            ("What they look for in a searcher",
             ul("<b>Leadership you can prove.</b> People you managed, not titles you held.", "<b>Sales ability.</b> If you cannot get a meeting with them, how will you get one with an owner?", "<b>Staying power.</b> A time you kept going when it was going badly.", "<b>Honesty about gaps.</b> They have seen every resume. They want to know you can be coached.", "<b>A partner or family who agreed to this.</b> They will ask.")
             + p("Relay suggests talking with 25 to 35 people in the field before you raise. Investors can tell who did.")),
            ("How to pitch them",
             ol("Get introduced by a searcher they already backed.", "Send a one-page summary and a resume, not a 40-page PPM.", "On the call, tell your story in two minutes, then ask what they have seen fail.", "Follow up with one thing they asked for, within a day.", "Ask a clear question at the end: \"Would you like to see the PPM?\"", "Close the lead first. Others follow.")
             + p("The median raise took three months and 13 investors. Some will say no, and a few of those will invest in the company later.")),
            ("Investors in self-funded searches",
             p(f"Different crowd. The dedicated firms mostly skip SBA deals: the companies are small, and any owner with 20% or more must guarantee the loan. {a('self-funded-search-fund', 'Self-funded searchers')} usually raise the equity gap from individuals after they have a signed deal. Investors in those deals often get a preferred return plus a smaller share of the common.")),
            ("How students can use this list",
             p("Investors publish the names of the searchers they back. Search Fund Partners lists more than 40 active ones on a single page. Each is a one or two person team that could use help.")
             + ol("Open an investor's page and copy 20 searcher names.", "Find each fund's website and what it wants to buy.", "Build a short target list for the five you like best.", f"Send it with the {a('search-fund-internship', 'cold email in our internship guide')}.")),
            ("At 17, 18, 19, 20 and 21, what to take from this page",
             p("<b>17 and 18:</b> you are not pitching anyone. Read three investor sites and write one line on what each looks for in a person. Compare your three lines with the section above. That is a free list of things to build in college.",
               f"<b>19:</b> start the list of 20 searchers above. Write to five. <b>20:</b> ask the searcher you work with if you can sit in on one investor call and only listen. One hour of that teaches more than a month of reading. <b>21:</b> look at who these investors have already backed and bought with, then check {a('search-fund-jobs', 'search fund jobs')} at those companies. A business that was just bought needs hands.")),
            ("Sources", sources(PLP, SFP, ("Search Fund Partners, approach", "https://www.searchfunds.net/approach"), RELAY, ("Relay Investments, home page FAQ", "https://www.relayinvestments.com/"), ANA, (*STAN, "investor count, raise time, returns"), (*YSBA, "why institutions avoid SBA deals"))),
        ],
        faqs=[
            ("How many investors does a search fund have?", "A median of 13 in 2024 and 2025. Ten to twenty is the usual range."),
            ("How much does each investor put in?", "With a median raise of $550,000 per searcher and 13 investors, the average is about $42,000. The larger check comes later, if they like the company."),
            ("Can I invest in a search fund?", "Search funds are private offerings, which in the US are generally limited to accredited investors. The minimums and the risk of losing it all are high."),
            ("Do search fund investors take board seats?", "Yes. Boards usually have three to five people, mostly investors, sometimes with an industry expert."),
        ],
        related=[PILLAR, "how-to-start-a-search-fund", "search-fund-returns", "search-fund-economics", "search-fund-internship", "self-funded-search-fund", "family-office-internship", "search-fund-vs-independent-sponsor"],
        cta=CTA,
    ),
]

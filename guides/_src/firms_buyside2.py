#!/usr/bin/env python3
"""Buy-side firm internship guides, part 2 (Dec 22, 2026): Point72, D. E. Shaw, Two Sigma, Bridgewater,
Optiver, Susquehanna, Hudson River Trading, IMC. Facts come from each firm's own pages or a named outlet,
listed under Sources. Practice problems and sample answers are made up and labeled that way; the math was
checked by code. Built by career_build.py.
"""
from careerkit import a, card, ol, openings, p, problem, qa, script_block, sources, tbl, ul

# ---------------------------------------------------------------- sources
PAC = ("Point72, 2028 Academy Investment Analyst Summer Internship (US) posting", "https://boards.greenhouse.io/point72/jobs/8876354002?gh_jid=8876354002", "dates, pay, steps, one-application rule, AI rule")
PIS = ("Point72, 2027 Investment Services Summer Internship posting", "https://boards.greenhouse.io/point72/jobs/8811167002?gh_jid=8811167002", "length, offices, pay")
PCV = ("Point72, Canvas Fundamental Researcher internship posting", "https://boards.greenhouse.io/point72/jobs/8885693002?gh_jid=8885693002", "graduation window and pay")
PSA = ("Point72, Sector Analyst, Proprietary Research internship posting", "https://job-boards.greenhouse.io/point72/jobs/8885715002?gh_jid=8885715002", "graduation window and pay")
PKE = ("Point72 (Cubist), PhD quant internship posting", "https://boards.greenhouse.io/point72/jobs/7297642002?gh_jid=7297642002", "PhD requirement and pay")
PCC = ("Point72, Academy Coffee Chats, Class of 2029 (EMEA)", "https://boards.greenhouse.io/point72/jobs/8974521002?gh_jid=8974521002", "UK coffee chats")

DIN = ("D. E. Shaw, Internships", "https://www.deshaw.com/careers/internships", "open roles, length, timing advice")
DQR = ("D. E. Shaw, Quantitative Researcher Intern, summer 2027", "https://www.deshaw.com/careers/quantitative-researcher-intern-new-york-summer-2027-5890", "pay, bonus, housing, stipends")
DVS = ("D. E. Shaw, Venture Studio Intern, summer 2027", "https://www.deshaw.com/careers/venture-studio-startup-incubator-intern-new-york-summer-2027-6166", "pay")
DFR = ("University of Pennsylvania copy, D. E. Shaw Fundamental Research Analyst Intern, summer 2027", "https://careerservices.upenn.edu/jobs/the-d-e-shaw-group-fundamental-research-analyst-intern-new-york-summer-2027/", "pay and the no-experience line")
DCA = ("D. E. Shaw, campus site", "https://www.campus.deshaw.com/", "closed roles, London programme, firm history")
DGU = ("D. E. Shaw, Preparing for an interview", "https://www.deshaw.com/careers/interviewing-guide", "question types")
DFQ = ("D. E. Shaw, Candidate FAQ", "https://www.deshaw.com/careers/faq", "human review, writing sample rules, sponsorship")
DRA = ("D. E. Shaw, Rotational Associates Program", "https://www.deshaw.com/careers/rotational-associates-program-6020", "full-time option and pay")

TIN = ("Two Sigma, Internships", "https://www.twosigma.com/careers/internships/", "class size, class-year rules, housing, timing")
TQR = ("Two Sigma, Quantitative Researcher Intern, summer 2027", "https://careers.twosigma.com/careers/JobDetail/New-York-New-York-United-States-Quantitative-Researcher-Intern-2027-Summer/13945", "pay, length, requirements")
TFT = ("Two Sigma, Quantitative Researcher, full-time campus hire", "https://careers.twosigma.com/careers/JobDetail/New-York-New-York-United-States-Quantitative-Researcher-Full-Time-Campus-Hire/13946", "full-time base pay")
TAI = ("Two Sigma, AI Research Scientist Intern, summer 2027", "https://careers.twosigma.com/careers/JobDetail/New-York-New-York-United-States-AI-Research-Scientist-Intern-2027-Summer/14096", "graduate students only, pay")
TSW = ("Two Sigma, Software Engineering Internship, summer 2027", "https://careers.twosigma.com/careers/JobDetail/New-York-New-York-United-States-Software-Engineering-Internship-Summer-2027/14016", "software pay, length and team matching")
THW = ("Two Sigma, Hardware Engineering Internship, summer 2027", "https://careers.twosigma.com/careers/JobDetail/New-York-New-York-United-States-TSS-Hardware-Engineering-Internship-Summer-2027/14289", "hardware pay and requirements")
TSF = ("Two Sigma, Software Engineering, full-time campus hire, New York", "https://careers.twosigma.com/careers/JobDetail/New-York-New-York-United-States-Software-Engineering-Full-Time-Campus-Hire-NYC/14014", "full-time software base pay")
TNS = ("Two Sigma, New Seekers Summit", "https://www.twosigma.com/new-seekers-summit/", "who it is for")
TNA = ("Two Sigma, a researcher's path from New Seekers Summit", "https://www.twosigma.com/articles/how-new-seekers-summit-kick-started-one-quantitative-researchers-career-at-two-sigma/", "one-day virtual format, one attendee's path")
TIV = ("Two Sigma, Interviewing for quantitative research and modeling", "https://www.twosigma.com/careers/interviewing-at-two-sigma/interviewing-for-quantitative-research-modeling/", "the three topics, prep call, hints")
TPH = ("PracHub, Two Sigma first-year software internship guide", "https://prachub.com/resources/two-sigma-first-year-swe-internship-2027-oa-interviews-and-preparation", "2026 opening and closing dates")

BIA = ("Bridgewater, 2028 Investment Associate Intern posting", "https://job-boards.greenhouse.io/bridgewater89/jobs/8937917002", "pay, length, betting, projects")
BWK = ("Bridgewater, Working at Bridgewater", "https://www.bridgewater.com/working-at-bridgewater", "which classes can apply, event dates and status")
BMR = ("Bridgewater, Macro Research in Markets Immersion form", "https://job-boards.greenhouse.io/bridgewatercampusrecruiting/jobs/8916612002", "sophomore event, travel, work authorization")
BHK = ("Bridgewater, Hackathon Immersion form", "https://job-boards.greenhouse.io/bridgewatercampusrecruiting/jobs/8916615002", "sophomore event, what teams build")
BMC = ("Bridgewater x Metaculus 2026 Competition", "https://www.bridgewater.com/bridgewater-x-metaculus-2026-competition", "2026 dates, prize pool, who could enter")

OFQ = ("Optiver, FutureFocus: Quants 2027 (Chicago)", "https://www.optiver.com/join-us/jobs/8843445002/?gh_jid=8843445002", "sessions, eligibility, fast track")
OFT = ("Optiver, FutureFocus: Tech 2027 (Chicago)", "https://www.optiver.com/join-us/jobs/8843460002/?gh_jid=8843460002", "sessions and eligibility")
OQF = ("Optiver, QuantFocus: Performance Research (2027)", "https://www.optiver.com/join-us/jobs/8948242002/?gh_jid=8948242002", "project deadline, dates, eligibility")
OQA = ("Optiver US campus recruiting Q&A", "https://www.optiver.com/join-us/careers-in-focus/getting-hired/optiver-us-campus-recruiting-qa/", "process, mental math, reapplying")
OST = ("Optiver, From FutureFocus to quant trading internship", "https://www.optiver.com/join-us/careers-in-focus/programs-and-events/from-futurefocus-to-optivers-quant-trading-internship/", "ten weeks, two interns who came from the program")
OBI = ("Built In Chicago copy, Optiver Quantitative Intern (Summer 2027)", "https://www.builtinchicago.org/job/quantitative-intern-summer-2027/10031643", "eligibility, base range, removal date")
OLV = ("Levels.fyi, Optiver internships", "https://www.levels.fyi/internships/Optiver/Software-Engineer-Intern", "self-reported hourly pay")

SHM = ("Susquehanna, Careers", "https://sig.com/careers/", "outage notice, seen December 21, 2026 and January 2, 2027")
SIN = ("Susquehanna, Interns and co-ops", "https://sig.com/careers/interns-co-ops/", "former interns on the daily schedule")
STR = ("Susquehanna, Trading careers", "https://sig.com/careers/trading/", "program format, Discovery Programs")
SGT = ("Susquehanna, Game theory and decision science", "https://sig.com/who-we-are/game-theory-decision-science/", "poker, other games, bias puzzles")
SFO = ("Fortune, Susquehanna intern pay (July 2026)", "https://fortune.com/2026/07/10/wall-street-firm-susquehanna-high-salaries-gen-z-masters-phds-interns-ai-entry-level-talent-war/", "weekly pay, housing, meals")
SHR = ("HR Dive, interns at $8,600 a week", "https://www.hrdive.com/news/which-company-offers-interns-8600-per-week/825063/", "second source on pay")
SFY = ("Quant Blueprint copy, SIG First Year Discovery Event", "https://www.quantblueprint.com/jobs/sig-first-year-discovery-event-2026", "an older first-year event")

HSW = ("HRT, Software Engineering Internship, summer 2027", "https://www.hudsonrivertrading.com/careers/job/?gh_jid=8052083", "pay by city, one-application rule, AI rule")
HDS = ("HRT, Data Scientist Intern, 2027", "https://www.hudsonrivertrading.com/careers/job/?gh_jid=8257369", "STEM requirement and pay")
HHW = ("HRT, Hardware Engineer internship", "https://www.hudsonrivertrading.com/careers/job/?gh_jid=7899574", "graduation year and pay")
HAL = ("HRT, Algorithm Development Internship", "https://www.hudsonrivertrading.com/careers/job/?gh_jid=7964062", "cities still listed and pay")
HEX = ("HRT, Explore HRT", "https://www.hudsonrivertrading.com/careers/job/?gh_jid=8447676", "April 2027 dates and eligibility")
HST = ("HRT, Student opportunities", "https://www.hudsonrivertrading.com/student-opportunities", "interview steps, review time, Inside HRT, winter program")
HFT = ("HRT, Software Engineer, 2027 grads", "https://www.hudsonrivertrading.com/careers/job/?gh_jid=8052122", "full-time base pay")

IRA = ("IMC, Research Analyst Intern, summer 2027", "https://job-boards.eu.greenhouse.io/imc/jobs/4823946101", "majors, pay, start date, sponsorship")
IQR = ("IMC, Quantitative Research Intern (BS/MS), summer 2027", "https://job-boards.eu.greenhouse.io/imc/jobs/4907399101", "graduation window, pay, reapplying")
ILP = ("IMC, Launchpad", "https://www.imc.com/us/careers/students-graduates/programs/launchpad", "2027 dates, eligibility, travel, interview steps")
ILS = ("IMC, 2027 Launchpad Software Engineer Program posting", "https://job-boards.eu.greenhouse.io/imc/jobs/5039502101", "sponsorship line")
INT = ("IMC, US internship page", "https://www.imc.com/us/careers/students-graduates/internships", "the three phases")
IPR = ("IMC, Recruitment process", "https://www.imc.com/us/careers/recruitment-process", "steps, penultimate-year rule, what traders do")
IPS = ("IMC, Prosperity 4 announcement", "https://www.imc.com/us/corporate-news/prosperity-4", "2026 contest facts")
ICH = ("IMC, 2027 US Chess Academy interest form", "https://job-boards.eu.greenhouse.io/imc/jobs/4974924101", "interest form")
IGR = ("IMC, Graduate Quantitative Researcher (BS/MS)", "https://job-boards.eu.greenhouse.io/imc/jobs/4907368101", "full-time option")

CODE = ('<pre style="overflow-x:auto;font-size:13.5px;line-height:1.55;padding:14px;border:1px solid var(--line,#DDE3EC);border-radius:10px;margin:10px 0">'
        "def gaps(feed):\n"
        "    expected, missing = None, set()\n"
        "    for n in feed:\n"
        "        if expected is None or n == expected:\n"
        "            expected = n + 1\n"
        "        elif n &gt; expected:\n"
        "            missing.update(range(expected, n))\n"
        "            expected = n + 1\n"
        "        else:\n"
        "            missing.discard(n)   # late or repeated\n"
        "    return sorted(missing)</pre>")

GUIDES = [
    # ------------------------------------------------------------------ Point72
    dict(
        slug="point72-internship", parent="hedge-fund-internship",
        h1="Point72 internship: one application, no deadline, no AI",
        title="Point72 Internship: 2028 Academy, Pay, Steps | M&A Prep",
        desc="The Point72 internship for summer 2028 is open now with no deadline. Posted pay, who can apply, the case study, and a stock pitch problem with full math.",
        short="The Point72 internship for summer 2028 is open. The Academy program runs 8 weeks, takes any major, and is for people graduating December 2028 to July 2029. The posted base is $120,000 to $140,000 a year, prorated, or about $2,310 to $2,690 a week. There is no set deadline and seats close when they fill.",
        lede=["Point72 trains stock pickers from scratch, and it hires them early. The Point72 internship for summer 2028 opened on October 19, 2026. That is about 20 months before anyone starts.",
              "Two rules make it different. You get one application to the Academy internship, worldwide. And the posting bans any use of generative AI when you fill it out. So the version you send has to be yours, and it has to be ready."],
        sections=[
            ("Pick your door first",
             tbl(["Internship", "Who", "Posted base, prorated", "About, per week"], [
                 ["<b>Academy, summer 2028</b>, 8 weeks", "Graduating December 2028 to July 2029, any major", "$120,000 to $140,000", "$2,310 to $2,690"],
                 ["Investment Services, summer 2027, 10 weeks, New York or Stamford", "Working toward a bachelor's. No graduation year listed", "$90,000", "$1,730"],
                 ["Canvas Fundamental Researcher, summer 2027, 10 weeks, New York", "Bachelor's between fall 2027 and spring 2028", "$90,000 plus overtime", "$1,730"],
                 ["Sector Analyst, Proprietary Research, summer 2027, 10 weeks, New York", "Bachelor's between fall 2027 and spring 2028", "$100,000 plus overtime", "$1,920"],
                 ["Cubist quant research, summer 2027", "PhD students", "$240,000 to $300,000", "$4,620 to $5,770"]])
             + p("All five were on the firm's job board on January 2, 2027. The pay is a yearly rate, so an Academy intern earns roughly $18,500 to $21,500 before tax over 8 weeks, not $120,000.",
                 "Investment Services is the least known of the group. It covers finance, compliance, operations, HR and communications. Those teams are more than half the firm. If you like hedge funds but do not want to pick stocks, start there.")),
            ("Why \"no deadline\" should make you hurry",
             p("The posting says candidates are considered as they apply until the program is full. A deadline would tell you how long you have. This tells you nothing, so assume the answer is \"less than you think\".",
                 "It cuts the other way too. With one application in the world and no second try, a rushed essay this week is worse than a good one in mid January. Give yourself two weeks, then send it.")),
            ("Four steps, in order",
             ol("<b>Application, essays and resume.</b> Write the essays yourself. Point72 says generative AI is strictly prohibited here.",
                "<b>Case study, by invitation.</b> The posting says it is a chance to show your experience and your business judgment. Have an opinion about a few companies ready.",
                "<b>Online assessment.</b> Sent if your case study passes.",
                "<b>One-on-one video interviews</b> with several people on the Academy team.")
             + p("Interns later finish the summer with a final investment pitch. The internship can lead into the full-time Academy Associate Program, which has graduated more than 250 analysts since 2015, as of August 2026.")),
            ("Practice: right about the company, wrong about the trade",
             problem("The price increase nobody noticed (made-up company)",
                     "MugCo sells for $60 a share. Investors expect it to earn $4.00 a share, so they pay 15 times earnings. You found something: it just raised prices 5% on products that make up 60% of its $1,000 million in sales. You think 2% of those sales will be lost, at a 50% gross margin. Tax is 25% and there are 100 million shares. Is it a buy? If you are wrong, you think the stock drops to 14 times $4.00.",
                     [["Extra profit from price", "$600m x 5%", "$30m"],
                      ["Profit lost with customers", "$600m x 2% x 50%", "$6m"],
                      ["After tax", "($30m - $6m) x 75%", "$18m"],
                      ["Per share", "$18m / 100m", "$0.18, so $4.18"],
                      ["If you are right", "$4.18 x 15", "$62.70, up $2.70"],
                      ["If you are wrong", "$4.00 x 14", "$56.00, down $4.00"],
                      ["How often you must be right", "$4.00 / ($2.70 + $4.00)", "about 60%"]],
                     "Your research was right and it is still a poor trade. You risk $4.00 to make $2.70, so you need to be right about 60% of the time just to break even. Say that out loud in an interview. \"I like the insight but not the price\" beats forcing a buy.")
             + p(f"For the structure of a full pitch, use {a('how-to-pitch-a-stock-interview', 'how to pitch a stock')}. For what comes after it, see {a('hedge-fund-interview-questions-stock-pitch', 'hedge fund interview questions')}.")),
            ("What to do this winter, by year",
             card("19, sophomore, Class of 2029: this is your cycle", [
                 "You are inside the summer 2028 Academy window. Most of your classmates have not noticed.",
                 "Week one: pick two companies you already use and read their last annual reports.",
                 "Week two: write the essays, have one person check them for clarity, then submit."], tag="Best fit")
             + card("20, junior, Class of 2028", [
                 "The 2027 Academy posting was not on the firm's job board when we checked on January 2. Do not plan around it.",
                 "Canvas, Sector Analyst and Investment Services for summer 2027 were. Your graduation date fits all three.",
                 "Canvas studies supply chains and spends its days talking with company executives. Sector Analyst works beside data scientists. Choose people or data."], tag="Three 2027 options")
             + card("21, senior, Class of 2027", [
                 "We found no US Academy full-time posting for 2027 graduates on the board. The summer internship is the feeder for it.",
                 f"Aim at equity research or an asset manager now and come back with a real pitch. {a('finance-jobs-without-internship', 'Jobs that do not need an internship')} covers the routes."], tag="Side door")
             + card("18, freshman, Class of 2030, and 17, high school senior", [
                 "We found no Point72 program for you yet. The Academy application for your class is still ahead.",
                 f"Keep a one-page log of stock ideas with the date and the price. By sophomore fall you will have a track record, even if it is a bad one. A {a('student-investment-fund', 'student investment fund')} gives you people to argue with."], tag="Not yet")),
            ("Hedge fund openings to run alongside", openings(firm=r"point72|^citadel$|two sigma|d\.e\. shaw|millennium", limit=8)),
            ("Sources", sources(PAC, PIS, PCV, PSA, PKE, PCC)),
        ],
        faqs=[
            ("How much does a Point72 intern make?", "The summer 2028 Academy posting lists $120,000 to $140,000 a year, prorated. That is about $2,310 to $2,690 a week before tax. The 2027 Investment Services internship lists $90,000, about $1,730 a week."),
            ("Is the Point72 Academy internship for 2027 still open?", "The firm's job board showed only the 2028 Academy internship when we checked on January 2, 2027. Other 2027 internships, such as Investment Services and Canvas, were still listed."),
            ("What is the Point72 Academy acceptance rate?", "The firm does not publish one. It does say more than 250 analysts have graduated from the Academy since 2015, which suggests small classes."),
            ("Do you need to be a finance major?", "No. The posting says your major is not a determining factor and that all fields are welcome."),
            ("Does Point72 do coffee chats?", "In the UK, yes. It posted Academy coffee chats for the Class of 2029 on December 9, 2026, and says they are not interviews. We did not find a US version."),
        ],
        related=["hedge-fund-internship", "citadel-internship", "de-shaw-internship", "how-to-pitch-a-stock-interview", "hedge-fund-interview-questions-stock-pitch", "why-hedge-funds-answer", "equity-research-internship", "sophomore-finance-internships"],
        cta=("One application means no practice run. Rehearse the pitch first, free.", "Try a mock interview", "#interview"),
    ),
    # ------------------------------------------------------------------ D. E. Shaw
    dict(
        slug="de-shaw-internship", parent="hedge-fund-internship",
        h1="D. E. Shaw internship: what is open, what closed, what it pays",
        title="D. E. Shaw Internship: 2027 Roles, Pay, 2028 | M&A Prep",
        desc="The D. E. Shaw internship posts $25,000 a month for quant interns. See which summer 2027 roles are still open, which closed, and how to prepare for 2028.",
        short="A D. E. Shaw internship runs 10 to 12 weeks from early June. Summer 2027 quant research interns in New York are posted at $25,000 a month plus a $25,000 sign-on bonus. Quant, software and startup roles were still listed on January 2, 2027. The stock research and trading roles have closed. The firm advises applying before the new year, so apply now if you want one.",
        lede=["The D. E. Shaw internship is split in two right now. The quant and software side still lists jobs for summer 2027. The side a finance major would want has already shut.",
              "The firm says it usually finishes picking interns early in the first quarter, and it recommends applying before the calendar year ends. That date has passed. The jobs are still up, so you are late but not shut out. Count in days, not weeks."],
        sections=[
            ("Status board, January 2, 2027",
             tbl(["Role, summer 2027", "Status", "Who it suits"], [
                 ["Quantitative Researcher, New York", "<b>Open</b>", "Strong math and statistics"],
                 ["Software Developer, New York", "<b>Open</b>", "Computer science and builders"],
                 ["Venture Studio (startup incubator), New York", "<b>Open</b>", "People who like starting things"],
                 ["Quant and software roles for PhD students", "<b>Open</b>", "Doctoral students"],
                 ["Fundamental Research Analyst", "Closed", "Would-be stock and credit pickers"],
                 ["Proprietary Trading", "Closed", "Traders"],
                 ["Cove private equity, strategy and business development, systems, legal", "Closed", "Everyone else"],
                 ["Anything for summer 2028", "Not open. The campus site has a form that will notify you", "Class of 2029"]])
             + p("Interns are usually in the summer before they graduate, but the firm invites all class years and all majors to apply.")),
            ("What $25,000 a month turns into",
             tbl(["Quant research intern, New York, summer 2027", "Amount"], [
                 ["Monthly base", "$25,000, plus overtime"],
                 ["Base per week", "About $5,770"],
                 ["Base over 12 weeks", "About $69,200"],
                 ["Sign-on bonus", "$25,000"],
                 ["Self-study stipend", "$3,300"],
                 ["Technology stipend", "$4,000"],
                 ["Housing", "Furnished housing, or $10,000 toward your own"]])
             + p("All before tax. The weekly and 12-week lines are our math. The Venture Studio role is posted at $13,000 a month, which is $3,000 a week, with the same housing and stipends. The closed stock research role was posted at $25,000 a month with a $10,000 sign-on, according to a University of Pennsylvania copy.")),
            ("The interview guide is public. Few people read it",
             p("D. E. Shaw publishes its own guide to its interviews. It sorts questions into three kinds: things you have done, situations you might face, and case studies. One of its case examples asks whether a company should renovate its office or move. There is no formula for that. They want to see you sort a messy choice.",
                 "Technical roles add probability, statistics, algorithms, logic or programming. Trading and stock research interviews do not assume finance knowledge, but they do test whether you can reason with statistics.",
                 "Some roles ask for a <b>writing sample</b>, and the rules are strict. It must be expository, several pages, no more than 15, and entirely your own work with no edits from anyone else. Fiction and cover letters do not count. Find one good paper now, before you need it.")),
            ("Practice: the manager who never loses",
             problem("Twelve good months in a row",
                     "A friend shows you a fund manager who beat the market in all 12 of the last 12 months. There are 4,000 managers. Suppose none of them has any skill and each month is a coin flip. How surprised should you be? Then suppose 1% of them have real skill and win 70% of months. What are the odds this one is skilled?",
                     [["Chance of 12 for 12 by luck", "(1/2)^12", "1 in 4,096"],
                      ["Lucky managers you would expect", "4,000 / 4,096", "about 1"],
                      ["Chance of at least one", "1 - (4,095/4,096)^4,000", "about 62%"],
                      ["Skilled ones going 12 for 12", "40 x 0.7^12", "about 0.55"],
                      ["Lucky ones going 12 for 12", "3,960 / 4,096", "about 0.97"],
                      ["Odds this one is skilled", "0.55 / (0.55 + 0.97)", "about 36%"]],
                     "With 4,000 people flipping coins, one perfect year is the normal result. Even when some managers are good, this one is more likely lucky than skilled. The follow-up is the real test: what would you ask next? Good answers: how many managers were in the group, how big were the wins, and does it hold up in months you were not shown."),
             ),
            ("Your year, your door",
             tbl(["Age and year", "What exists for you", "Do this first"], [
                 ["<b>21, senior</b>", "The Rotational Associates Program: 12 months, three groups, any major, no finance experience. Posted base of $145,000 to $200,000. It is one of the firm's main entry points into investment roles", "Apply, and have a writing sample ready in case they ask"],
                 ["<b>20, junior</b>", f"Quant, software and Venture Studio for summer 2027. If you wanted the closed finance roles, see {a('point72-internship', 'Point72')}, which still listed some", "Send it in the first week of January. Applications are read as they come in"],
                 ["<b>19, sophomore</b>", "You can apply now, though most interns are a year older. Summer 2028 is your main shot", "Fill in the notify form on the campus site"],
                 ["<b>18, freshman</b>", "No first-year program was listed when we checked. The firm's old fellowships address now leads to the campus site, which shows none open", "Write one long paper you are proud of. It becomes the sample"],
                 ["<b>17, high school senior</b>", "Nothing here for you yet", "Take statistics if your school offers it"]])
             + p(f"One exception on location: the London Insight Programme is on April 8, 2027, for students at UK or European universities graduating in 2029. It closes January 4, 2027. If you are at a US school, compare {a('finance-insight-programs', 'US insight programs')} instead.")),
            ("If you only have five days",
             ol("<b>Day 1.</b> Choose one role. The firm says people who apply to several may face several sets of interviewers.",
                "<b>Day 2.</b> Cut the resume to one page. Lead with the hardest problem you solved, not the job title.",
                "<b>Day 3.</b> Pick a writing or code sample. Read the rules above twice.",
                "<b>Day 4.</b> Do ten probability questions with a pen. Say each step out loud.",
                "<b>Day 5.</b> Submit. The firm says a person reads every application.")
             + p(f"Then keep going with {a('brain-teasers-finance-interviews', 'brain teasers')} while you wait.")),
            ("Tracked openings at D. E. Shaw and similar funds", openings(firm=r"d\.e\. shaw|two sigma|point72|^citadel$", limit=7)),
            ("Sources", sources(DIN, DQR, DVS, DFR, DCA, DGU, DFQ, DRA)),
        ],
        faqs=[
            ("How much do D. E. Shaw interns make?", "Quant research interns in New York are posted at $25,000 a month for summer 2027, about $5,770 a week, plus a $25,000 sign-on bonus. Venture Studio interns are posted at $13,000 a month."),
            ("When does the D. E. Shaw 2028 internship open?", "The firm has not given a date. Nothing for 2028 was listed on January 2, 2027. The campus site has a form that will notify you when summer 2028 opens."),
            ("What is the D. E. Shaw internship acceptance rate?", "The firm does not publish one. Be careful with any site that quotes a number and does not say where it came from."),
            ("Do you need finance experience for D. E. Shaw?", "No. The firm says no previous finance experience is necessary for its stock research internship, and its interview guide says the same about candidates in general."),
            ("Does D. E. Shaw sponsor visas?", "Its candidate FAQ says yes: if it hires someone who needs work authorization, it will work with that person to apply."),
        ],
        related=["hedge-fund-internship", "two-sigma-internship", "quant-internship", "point72-internship", "brain-teasers-finance-interviews", "finance-rotational-programs", "masters-in-finance-for-investment-banking", "finance-internships-nyc"],
        cta=("Know the day summer 2028 roles open. Deadline alerts are free.", "Open the tracker", "#recruit"),
    ),
    # ------------------------------------------------------------------ Two Sigma
    dict(
        slug="two-sigma-internship", parent="hedge-fund-internship",
        h1="Two Sigma internship: two main tracks and about 80 seats",
        title="Two Sigma Internship: Pay, Tracks, Interview | M&A Prep",
        desc="A Two Sigma internship posts $5,800 a week for research and $4,325 for software. Who fits each track, first-year programs, and a worked data problem.",
        short="A Two Sigma internship lasts 10 weeks in New York. The firm takes about 80 interns a summer. For summer 2027, quant research posts $5,800 a week and software engineering posts $4,325, the same for bachelor's, master's and PhD students. Both were still listed on January 2, 2027.",
        lede=["The thing to know about a Two Sigma internship is that finance is optional. The firm says more than half of its people came from outside the industry. It hires for math, data and code, then teaches the money part.",
              f"The second thing: the two tracks have different age rules. A sophomore can apply for software this summer, but usually not for research. For how this compares with a trading firm, see {a('quant-internship', 'quant internships')}."],
        sections=[
            ("Research or engineering?",
             tbl(["", "Quantitative research", "Software engineering"], [
                 ["Who can apply", "About one year left in your degree. For most people that means juniors", "Undergraduates entering junior or senior year, plus graduate students"],
                 ["Main skill", "Statistics on messy real data", "Writing code other people depend on"],
                 ["What they want to see", "One serious research project and one programming language", "Technical coursework and strong code. The posting says finance experience is not required"],
                 ["Your summer", "One project, one mentor, a final presentation", "One project, one mentor, a final presentation. Teams are matched 2 to 3 months before you start"],
                 ["Summer 2027 status", "<b>Listed</b>", "<b>Listed</b>"]])
             + p("Status checked January 2, 2027. Both run 10 weeks at the SoHo office. The firm provides corporate housing for the whole program and helps with relocation.")),
            ("The pay gap between the tracks",
             tbl(["Summer 2027 role", "Bachelor's", "Master's", "PhD"], [
                 ["Quantitative researcher", "$5,800 a week", "$5,800", "$5,800"],
                 ["Software engineer", "$4,325 a week", "$4,325", "$4,325"],
                 ["Hardware engineer", "$4,325 a week", "$4,325", "Bachelor's and master's students only"],
                 ["AI research scientist", "Not eligible", "$5,000", "$5,500"]])
             + p("Over ten weeks that is $58,000 for research and $43,250 for software, before tax. In both, a 20-year-old earns the same as someone finishing a doctorate.",
                 "Be careful with copies on job boards. Some still show $4,900 for research and $3,800 for software. The live postings say $5,800 and $4,325.",
                 "The hardware role is the one people miss. It is for students who have done digital logic or computer architecture in class. It says a past hardware job is not required.")),
            ("If you are a first- or second-year",
             card("First-Year Software Engineering Internship", [
                 "Ten weeks in the New York office for people in the first year of a four-year degree.",
                 "Summer 2026 applications opened January 28 and were set to close March 31, according to PracHub, a prep site.",
                 "The summer 2027 version was not posted on January 2, 2027. If the pattern holds, look from mid January."], tag="Watch for January")
             + card("New Seekers Summit", [
                 "A one-day online program for first- and second-years who are curious about quant research. No finance background needed.",
                 "It runs once a year. The 2027 date was not posted when we checked.",
                 "It can lead somewhere. The firm profiles an attendee who later interned in 2024 and then joined full time."], tag="Low effort, real upside")),
            ("What the interview covers, in the firm's words and ours",
             p("Two Sigma names three areas for quant research candidates: open-ended data problems, coding and algorithms, and statistics. PhD candidates can swap statistics for their own field. A recruiter sets up a prep call first. Use it to ask which of the three you will get.",
                 "The firm also says it is fine to give a rough first answer and improve it, and that interviewers will offer hints. So silence is the worst strategy. Say your simple version, say what is wrong with it, then fix it.")),
            ("Practice: is this signal real?",
             problem("One good year of data",
                     "You built a trading signal. In 250 trading days it made 0.05% a day on average. The daily results bounce around with a standard deviation of 1%. Your teammate wants to trade it. Is one year enough proof? A common rule asks for a t-score of at least 2. What changes if trading costs 0.02% a day?",
                     [["Noise in the average", "1% / square root of 250", "0.063%"],
                      ["t-score after one year", "0.05% / 0.063%", "0.79"],
                      ["Days needed for a score of 2", "(2 x 1% / 0.05%)^2", "1,600 days"],
                      ["In years, at 252 days", "1,600 / 252", "about 6.3"],
                      ["Average after costs", "0.05% - 0.02%", "0.03% a day"],
                      ["Days needed after costs", "(2 x 1% / 0.03%)^2", "about 4,440, or 17.6 years"]],
                     "No. One year cannot separate this signal from luck. Notice what a tiny cost does: it takes away 40% of the profit and nearly triples the data you need. Strong candidates then offer a fix, such as testing the same idea on many stocks at once, or on years they have not looked at yet.")
             ),
            ("How to describe your project",
             script_block("Example answer, made-up student", "\"I wanted to know if rain changes bike-share rides or just moves them. I had two years of city data. My first model said rain cut rides by 15%, but I had mixed weekends with weekdays. When I split them, weekday rides barely fell, because commuters still ride. Weekend rides fell by half. If I did it again I would hold back the last three months before I touched anything, because I tuned the model on data I later used to grade it.\"")
             + p("It has a question, a mistake, a fix and a thing learned. No finance in it anywhere. That is fine here.")),
            ("Your plan by class year",
             ul("<b>Junior, 20.</b> Research if you have about a year left and a real project. Apply now, since the firm's advice on timing is \"as early as possible\". If you are a coder, the software role is the better fit. Send it now, along with " + a('hudson-river-trading-internship', 'Hudson River Trading') + ", where software internships were still listed too.",
                "<b>Senior, 21.</b> Two full-time campus jobs were listed in December: quant researcher, with a posted base of $300,000, and software engineer in New York, at $225,000. Both take bachelor's through doctorate. Graduating in May? That is your line, not the internship.",
                "<b>Sophomore, 19.</b> This is the rare firm where you do not have to wait. The software track takes people entering junior year, which is you next fall, and it was listed. Apply now. For research, aim at summer 2028. Applications go up the summer or fall before.",
                "<b>Freshman, 18.</b> January is your month. Check the first-year internship weekly.",
                f"<b>High school senior, 17.</b> No program yet, but if the first-year internship keeps running, you are its target a year from January. Learn Python this spring. {a('high-school-finance-internships', 'What high schoolers can do now')} has more.")),
            ("Openings we track here", openings(firm=r"two sigma|d\.e\. shaw|jane street|^citadel$", limit=8)),
            ("Sources", sources(TIN, TQR, TSW, THW, TAI, TFT, TSF, TNS, TNA, TIV, TPH)),
        ],
        faqs=[
            ("What is the Two Sigma internship salary?", "The summer 2027 quantitative researcher internship posts $5,800 a week at every degree level, or $58,000 over 10 weeks before tax. The software and hardware internships post $4,325 a week."),
            ("What is the Two Sigma acceptance rate?", "The firm does not publish one. It says it takes about 80 interns each summer, which is a better number to plan around."),
            ("Can freshmen intern at Two Sigma?", "Yes, in some years. The First-Year Software Engineering Internship ran for summer 2026. The 2027 version had not been posted by January 2, 2027."),
            ("What is on the Two Sigma interview?", "For quant research, the firm lists open-ended data analysis, coding and algorithms, and statistics. Interviews are by video, and there is a prep call beforehand."),
        ],
        related=["quant-internship", "hedge-fund-internship", "de-shaw-internship", "hudson-river-trading-internship", "finance-internships-for-freshmen", "brain-teasers-finance-interviews", "finance-internships-nyc", "high-school-finance-internships"],
        cta=("The first-year posting could open in January. Get told when it does, free.", "Set an alert", "#recruit"),
    ),
    # ------------------------------------------------------------------ Bridgewater
    dict(
        slug="bridgewater-internship", parent="hedge-fund-internship",
        h1="Bridgewater internship: the summer you bet against the firm",
        title="Bridgewater Internship: $71,000, Dates, 2028 | M&A Prep",
        desc="The Bridgewater internship pays $71,000 for 8 weeks and lets interns bet their pay on markets. Summer 2028 is open now. Dates, events and practice inside.",
        short="The Bridgewater internship pays $71,000 for 8 weeks in New York, including a sign-on bonus, plus housing. Summer 2028 applications opened November 11, 2026 for the Class of 2029. Summer 2027 is closed. Two sophomore events, with travel paid, take applications in January and February 2027.",
        lede=["Most internships ask for your opinion. The Bridgewater internship asks what you would stake on it. From the first week, interns can put part of their pay behind a view on real markets, and Bridgewater takes the other side.",
              "That tells you what the firm is testing. It trades on views about whole economies: growth, inflation, interest rates, currencies. It wants people who will say what they think, put a number on it, and find out they were wrong."],
        sections=[
            ("What is open and when",
             tbl(["What", "For", "Status on January 2, 2027"], [
                 ["<b>Investment Associate internship, summer 2028</b>", "Class of 2029", "<b>Open.</b> No deadline listed"],
                 ["Investment Associate internship, summer 2027", "Class of 2028", "Closed"],
                 ["Economic research event", "Sophomores who applied to the internship", "\"Coming soon.\" Applications due to open in January 2027. Event on March 19"],
                 ["Hackathon, New York, several days", "Sophomores who applied to the internship", "\"Coming soon.\" Applications due to open in February 2027. Event on April 16 and 17"],
                 ["Macro investing event, January 8, 2027", "Same", "Closed"],
                 ["Metaculus forecasting contest", "Open to anyone in 2026", "\"Coming soon\" for the next one"]])
             + p("The events are the interesting part. They are invitation-only, and you must also apply to the internship. The firm's forms describe last year's version: travel paid, plus up to two nights in a hotel. If you apply to the internship now, you are in line for both.")),
            ("$71,000 for eight weeks, decoded",
             p("Divide it and you get about $8,875 a week. That looks higher than the weekly base at the other funds we cover, but it is not the same kind of number. It is <b>total</b> pay and includes a sign-on bonus. Bridgewater does not split the two in the posting. Other firms list base pay alone. Housing is on top.",
                 "The job itself: real research projects, a short version of the class first-year hires take, and your own market views from week one. The firm used to hire investors and engineers separately. It has merged them, so coders and history majors now apply for the same role.")),
            ("A debate prompt, both sides",
             p("Bridgewater does not publish its interview questions. It does say it wants people who trace cause and effect. So practice with a prompt like this: <b>\"Unemployment jumps half a point. Do government bonds go up or down?\"</b>")
             + tbl(["", "Bonds go up", "Bonds go down"], [
                 ["Chain", "Fewer jobs, less spending, lower inflation, central bank cuts rates, bond prices rise", "Fewer jobs, government spends more to help, it borrows more, more bonds to sell, prices fall"],
                 ["Needs to be true", "Inflation is close to target, so the central bank is free to cut", "The budget response is large and buyers are already nervous"],
                 ["What would prove it wrong", "Inflation stays high while jobs fall", "The government does nothing"]])
             + script_block("Example answer, about 40 seconds", "\"Up, and I'd say 70%. When people lose jobs they spend less, so prices rise more slowly, and that gives the central bank room to cut. Bond prices rise when rates fall. The word doing the work is 'room'. If inflation is already high, they can't cut, and the chain breaks at step three. So before I bet, I'd want one number: where inflation is against the target. If it's more than a point above, I'd drop to about even.\"")
             + p(f"It takes a side, gives a number, and names the weak link. If bond prices and rates still feel backwards, spend an hour on {a('bond-math-interview-questions', 'bond math')}.")),
            ("Practice: who is the better forecaster?",
             problem("Loud versus careful",
                     "Two interns each forecast four events. Ana says 90% for every one. Ben says 70% for every one. Three of the four happen. Who did better? Score each forecast as (forecast minus result) squared, where the result is 1 if it happened and 0 if not. Lower is better. This is called a Brier score.",
                     [["Ana, three hits", "3 x (0.9 - 1)^2", "0.03"],
                      ["Ana, one miss", "(0.9 - 0)^2", "0.81"],
                      ["Ana, average", "(0.03 + 0.81) / 4", "0.21"],
                      ["Ben, three hits", "3 x (0.7 - 1)^2", "0.27"],
                      ["Ben, one miss", "(0.7 - 0)^2", "0.49"],
                      ["Ben, average", "(0.27 + 0.49) / 4", "0.19"]],
                     "Ben wins, barely. Both picked the same side every time, but Ana paid more for sounding sure. If all four had happened, Ana would win easily, 0.01 to 0.09. Confidence is only worth it when you have earned it.")
             + p("Try it for free: write ten forecasts tonight with a percentage and a date. Score them in March.")),
            ("From senior to high school, in that order",
             ol("<b>Senior, 21, Class of 2027.</b> The careers page takes direct applications for the internship only. Check the job openings page for full-time roles and read the experience line first. A year in economic research or rates trading is a good way back.",
                f"<b>Junior, 20, Class of 2028.</b> Summer 2027 is closed, and summer 2028 is labeled for the class below you. This door is shut for an internship. Put the hours into {a('point72-internship', 'Point72')}, where some 2027 roles were still listed, or {a('sales-and-trading-internship', 'sales and trading')} for macro work at a bank.",
                "<b>Sophomore, 19, Class of 2029.</b> Everything on this page is built for you. Apply to the internship this month. Then apply for the economic research event in January and the hackathon in February.",
                "<b>Freshman, 18, Class of 2030.</b> Too early to apply. Not too early to forecast. The 2026 contest was open to anyone, ran January 12 to March 13, and had a $30,000 prize pool. The best forecasters could be considered for internships.",
                "<b>High school senior, 17.</b> Same contest, but read the official rules on age before you enter. If you can't win prizes, you can still keep score privately.")),
            ("Work papers, before you spend a weekend on this",
             p("The event forms say interns must be able to work in the US for at least three years from their start date. H-1B sponsorship and help with post-graduation work permits are only for people with a science, technology, engineering or math degree. If you are an international student in economics, ask whether your program counts as STEM before you apply.",
                 f"{a('finance-internships-for-international-students', 'Our guide for international students')} explains how to find out.")),
            ("Other hedge funds to apply to at the same time", openings(firm=r"point72|^citadel$|d\.e\. shaw|two sigma|millennium", limit=8)),
            ("Sources", sources(BIA, BWK, BMR, BHK, BMC)),
        ],
        faqs=[
            ("How much does the Bridgewater internship pay?", "$71,000 in total for the 8-week summer 2028 internship, including a sign-on bonus. Housing is provided on top of that."),
            ("Is the Bridgewater 2027 internship still open?", "No. Bridgewater's site lists the summer 2027 internship, for the Class of 2028, as closed. Summer 2028, for the Class of 2029, is accepting applications."),
            ("What is the Bridgewater internship acceptance rate?", "The firm does not publish this. We did not find a sourced figure either."),
            ("Do you need to study finance for Bridgewater?", "No. The posting names economics and finance along with computer science, math, statistics, political science, history and natural science."),
            ("Do interns really bet their own pay?", "It is offered, not required, as the posting puts it. Interns have the opportunity to bet with their intern pay on markets the firm trades, using an in-house tool."),
        ],
        related=["hedge-fund-internship", "point72-internship", "de-shaw-internship", "sales-and-trading-internship", "why-hedge-funds-answer", "what-is-a-hedge-fund", "bond-math-interview-questions", "sophomore-finance-internships"],
        cta=("Practice defending an opinion out loud before someone paid to disagree does it.", "Try a mock interview", "#interview"),
    ),
    # ------------------------------------------------------------------ Optiver
    dict(
        slug="optiver-internship", parent="quant-internship",
        h1="Optiver internship: the March week that can replace the interview",
        title="Optiver Internship: Pay, FutureFocus, Tests | M&A Prep",
        desc="The main Optiver internship for summer 2027 has closed, but five-day programs in March and April 2027 can lead to a fast-tracked offer. Dates and pay here.",
        short="The main Optiver internship posting for summer 2027 came down in October 2026. The way in now is FutureFocus, a week in Chicago between March 8 and April 9, 2027, travel paid. It takes STEM students graduating December 2028 to June 2030, and top performers may get a fast-tracked internship offer.",
        lede=["Everyone prepares for the Optiver internship by drilling mental math. Fewer people know there is a five-day program where doing well can let you skip the normal hiring process.",
              "Applications for that week were open on January 2, 2027. So is a small research program with a homework deadline on January 22, 2027. Start with those."],
        sections=[
            ("Three ways in that are still open",
             card("FutureFocus: Quants, Chicago, five days", [
                 "Pick one week: March 8 to 12, March 15 to 19, March 29 to April 2, or April 5 to 9, 2027.",
                 "For bachelor's students in a STEM field graduating December 2028 to June 2030.",
                 "You learn market making, play trading games and sit with traders. Travel and hotel are covered.",
                 "Step one is a resume. Step two is an online assessment. No deadline is listed."], tag="First- and second-years")
             + card("FutureFocus: Tech, Chicago, five days", [
                 "March 8 to 12, March 15 to 19, or April 5 to 9, 2027.",
                 "For computer science students graduating December 2028 to June 2029. That is one class narrower than the quant version."], tag="Second-years")
             + card("QuantFocus: Performance Research, Chicago, February 18 and 19", [
                 "Finish a take-home project by <b>January 22, 2027 at 11:59pm</b> local time. You can start it any day before then.",
                 "It can lead to a 2027 internship or a full-time job. You must graduate by June 2029.",
                 "The work is figuring out how exchanges behave at very high speed. It suits people who know computer networks and hardware."], tag="Juniors and seniors too")),
            ("The pay number that confuses everyone",
             p("Optiver's current program pages do not list pay. A Built In Chicago copy of the summer 2027 Quantitative Intern posting showed a base salary range of <b>$70,000 to $88,000</b>. It does not say if that is a yearly rate or the whole summer.",
                 "Here is a clue. Interns on Levels.fyi report $175 an hour for 2026. Forty hours a week for ten weeks at $175 is exactly $70,000. That fits the \"whole summer\" reading, or about $7,000 a week. It is a guess from self-reported data, not a fact from the firm. If you get an offer, ask one question: is this the total for the internship?",
                 "The same copy listed flights, housing and a commuting stipend on top.")),
            ("Mental math: necessary, not enough",
             p("That is close to how Optiver puts it. Its campus Q&amp;A says traders need mental math, and also need to decide fast and stay calm. It tests all three. Set a timer for 60 seconds and try these eight in your head.")
             + qa([
                 ("48 x 25", "<b>1,200.</b> Multiplying by 25 is dividing by 4 and adding two zeros. 48 / 4 = 12."),
                 ("96 x 104", "<b>9,984.</b> Both are 4 away from 100. So 10,000 minus 4 x 4."),
                 ("35 squared", "<b>1,225.</b> Ends in 25. In front: 3 x 4 = 12."),
                 ("17 x 19", "<b>323.</b> One below 18 squared, which is 324."),
                 ("15% of 340", "<b>51.</b> 10% is 34, half of that is 17."),
                 ("3.6 / 0.12", "<b>30.</b> Same as 360 / 12."),
                 ("5/16 as a decimal", "<b>0.3125.</b> Halve 5 four times: 2.5, 1.25, 0.625, 0.3125."),
                 ("1,001 - 387", "<b>614.</b> Subtract from 1,000 to get 613, then add 1.")])
             + p(f"More tricks and longer drills are in {a('mental-math-finance-interviews', 'mental math for finance interviews')}.")),
            ("Practice: should you guess?",
             problem("The test that punishes wrong answers (made-up scoring)",
                     "A timed test gives +1 for a right answer and -1 for a wrong one. Skipping scores 0. Each question has four choices. When should you guess? What if a wrong answer cost only 1/3 of a point?",
                     [["Blind guess", "1/4 x 1 - 3/4 x 1", "-0.50"],
                      ["One choice ruled out", "1/3 x 1 - 2/3 x 1", "-0.33"],
                      ["Two ruled out", "1/2 x 1 - 1/2 x 1", "0, break-even"],
                      ["Blind guess, small penalty", "1/4 x 1 - 3/4 x 1/3", "0, break-even"]],
                     "With a full-point penalty, guess only when you are more than 50% sure. With a one-third penalty, a blind guess costs nothing on average and ruling out even one choice makes it worth it. This is trading in miniature: act when the odds beat the price. Before any real test, read the scoring rule first. It decides your whole strategy.")
             ),
            ("The rules of applying",
             ul("The process is an online assessment, then behavioral and technical interviews, then a final interview by video.",
                "You are considered for <b>one campus role at a time</b>. Finish one before applying to another, so lead with your first choice.",
                "If you are rejected, you can try the same role again next season.",
                "You can use whatever programming language you like from the ones the test supports.",
                "No finance knowledge is needed. The firm says many new hires have none.")),
            ("What each class should do before spring",
             p("<b>Second-year, 19, graduating 2029.</b> You fit all three programs. If you study math or statistics, take Quants. Computer science, choose between Quants and Tech by asking which you would rather do at 7am. Two people Optiver profiled went from the Chicago quant week to internships.",
                 "<b>Third-year, 20, graduating 2028.</b> The summer 2027 quant posting covered your class, but Built In shows it was removed on October 23, 2026. FutureFocus starts at December 2028 graduates, so it misses most of you. QuantFocus is the live option if your background is technical. Otherwise look at firms with 2027 roles still listed, such as " + a('imc-internship', 'IMC') + ".",
                 "<b>Fourth-year, 21, graduating 2027.</b> QuantFocus can lead to a full-time start in 2027. Outside that, the US graduate quant roles on the board are for PhDs.",
                 "<b>First-year, 18, graduating by June 2030.</b> The quant week takes you. That is unusual. Practice for a week or two and apply in January. " + a('finance-internships-for-freshmen', 'Other first-year options') + " are worth lining up too.",
                 "<b>High school senior, 17.</b> If the rules stay the same, you can apply for this in about a year. Play strategy games, which Optiver itself suggests, and get your arithmetic fast. It costs nothing.")),
            ("Sources", sources(OFQ, OFT, OQF, OQA, OST, OBI, OLV)),
        ],
        faqs=[
            ("How much do Optiver interns get paid?", "A Built In Chicago copy of the summer 2027 quant internship showed a base range of $70,000 to $88,000. It does not say whether that is for the summer or a yearly rate. Interns on Levels.fyi report $175 an hour for 2026."),
            ("Is the Optiver summer 2027 internship still open?", "The US quant posting was removed on October 23, 2026, according to Built In Chicago, and it was not on Optiver's job board on January 2, 2027. QuantFocus can still lead to a 2027 internship in Performance Research."),
            ("What is the Optiver acceptance rate?", "The firm does not publish one."),
            ("What is Optiver FutureFocus?", "A five-day program in Chicago for students graduating December 2028 to June 2030, with travel and hotel covered. Strong performers could get a fast-tracked internship offer."),
            ("Is there a mental math test at Optiver?", "Optiver says mental math is assessed during its hiring process and suggests practicing it before the online assessment. It does not publish the exact format."),
        ],
        related=["quant-internship", "imc-internship", "susquehanna-internship", "jane-street-internship", "mental-math-finance-interviews", "brain-teasers-finance-interviews", "finance-internships-chicago", "finance-internships-for-freshmen"],
        cta=("Speed comes from reps. Do ten a day until March, free.", "Start training", "#train"),
    ),
    # ------------------------------------------------------------------ Susquehanna
    dict(
        slug="susquehanna-internship", parent="quant-internship",
        h1="Susquehanna internship: poker, options and about $7,600 a week",
        title="Susquehanna (SIG) Internship: Pay and Poker | M&A Prep",
        desc="A Susquehanna internship mixes a trading desk with classes on options for 10 weeks. Reported pay, what to do while the job site is down, and a poker problem.",
        short="A Susquehanna internship lasts 10 weeks and splits each day between a trading desk and class. Fortune reported in July 2026 that undergraduates earn around $7,600 a week and graduate students $8,600 for 2027 roles, with free housing. The firm's application site went down in December 2026 and was still down on January 1, 2027.",
        lede=["Susquehanna, also called SIG, uses poker to train traders. That is not a perk. The firm says poker teaches people to decide when they can't see all the cards, which is what trading is. It says it is home to two World Series of Poker bracelet winners who co-wrote a book on poker math.",
              "So the Susquehanna internship is a good fit if you like odds, games and being told exactly why your decision was bad."],
        sections=[
            ("If the application page will not load",
             p("It's not your laptop. We first saw an outage notice for the recruiting platform on sig.com on December 21, 2026. The same notice was still there on January 2, now dated January 1, 2027. It links to a short form where you can share your interest instead. We could not open the job listings either, so we can't tell you which summer 2027 roles are still taking applications.",
                 "Use the form linked from sig.com itself, not from an email or a message. Then check the careers page twice a week. Save your resume and a list of the roles you want, so you can apply the day it returns.")),
            ("A day there, from people who did it",
             tbl(["Part of the day", "First five weeks", "Last five weeks"], [
                 ["Morning", "On a trading desk, asking questions", "Class"],
                 ["Lunch", "Poker table, chess or card games with other interns", "Same"],
                 ["Afternoon", "Class", "On a different trading desk"],
                 ["What class covers", "Options theory", "Mock trading, buying and selling options in real time"]])
             + p("This comes from a former trading intern's account on the firm's site, so your year may differ. Another says interns lived in a downtown Philadelphia hotel. Two details should cheer up business majors. One trading intern studied economics and statistics. Another arrived with no finance experience.")),
            ("What it pays, and who says so",
             tbl(["Summer 2027", "A week", "Over 10 weeks", "Source"], [
                 ["Undergraduates", "Around $7,600, depending on the role", "About $76,000", "Fortune"],
                 ["Master's and PhD, quant trading and research", "$8,600", "$86,000", "Fortune and HR Dive"]])
             + p("Both are before tax. Fortune also reported free housing, breakfast and lunch, and a possible signing bonus. HR Dive noted that the figure is public because New York City law requires it, and that the Philadelphia and Hong Kong postings do not show pay.")),
            ("Practice: how often is he bluffing?",
             problem("The $30 bet",
                     "There is $60 in the middle. Your opponent bets $30. Your hand only beats a bluff. It costs $30 to call. How often must he be bluffing for a call to make sense? Then you work out that he would bet this way with 6 strong hands and 3 bluffs. What now?",
                     [["You win if you call and he is bluffing", "$60 + $30", "$90"],
                      ["You lose if he is not", "", "$30"],
                      ["Break-even bluff rate", "$30 / ($90 + $30)", "25%"],
                      ["His real bluff rate", "3 / (6 + 3)", "33%"],
                      ["Value of a call", "1/3 x $90 - 2/3 x $30", "+$10"]],
                     "Call. You will lose two times out of three and still make $10 a hand on average. Now flip it. If you were him, how many bluffs should you mix in with 6 strong hands so that calling is neither good nor bad? You need bluffs to be 25% of your bets, so 2 bluffs, not 3. That last step is the difference between playing odds and game theory.")
             + p(f"You do not need to gamble to learn this. A deck of cards, a friend and a pile of paper clips works. For more number puzzles use {a('brain-teasers-finance-interviews', 'our brain teasers')}.")),
            ("The other half: catching your own bias",
             p("Susquehanna publishes short puzzles on four thinking errors: looking only for proof you are right, getting stuck on the first number you hear, trusting whatever comes to mind first, and being fooled by how a question is worded. Do them before you interview. Here is one of ours, in the same spirit. All numbers are made up.")
             + tbl(["", "Got an offer", "No offer"], [
                 ["In the finance club", "40", "60"],
                 ["Not in the club", "30", "20"]])
             + p("Does the club help? Most people see 40 beat 30 and say yes. Look at rates. In the club, 40 of 100 got offers, which is 40%. Outside it, 30 of 50 did, which is 60%. The bigger number came from the bigger group. A good candidate then adds: \"and that still doesn't prove the club hurts, because I don't know who joins it.\"")),
            ("Where you stand at each age",
             ul("<b>20, junior.</b> Internships like this usually target you, but we couldn't check the exact graduation dates during the outage. Fill in the interest form and prepare. Work on options basics: what a call and a put are, and why someone would buy one.",
                "<b>21, senior.</b> We could not confirm full-time openings because of the outage. Use the same form and say you graduate in 2027. Apply elsewhere at the same time.",
                "<b>19, sophomore.</b> Ask about <b>Discovery Programs</b>. The firm built them for people who can't apply for the internship yet, and they include an early look at how its interviews work. No 2027 dates were visible to us.",
                "<b>18, freshman.</b> There has been a virtual First Year Discovery Event, open to first-years in math, computer science, finance, economics and engineering. We only found an older copy of it. Look for a new one when the site is back.",
                f"<b>17, high school senior.</b> There's no program for you, and the best preparation is cheap: play games where you can't see everything, and write down why you made each choice. If you will be in Philadelphia next fall, read {a('finance-internships-philadelphia', 'finance internships in Philadelphia')}.")),
            ("The Drexel door",
             p("Susquehanna also hires co-ops from Drexel University, who work there as part of their degree. If you are choosing colleges, or already at Drexel, that is a real second path. A former software co-op wrote about getting projects of their own as the term went on.",
                 f"Not at Drexel? {a('off-cycle-finance-internships', 'Off-cycle internships')} explains how to find work outside the summer.")),
            ("Sources", sources(SHM, SIN, STR, SGT, SFO, SHR, SFY)),
        ],
        faqs=[
            ("How much does Susquehanna pay interns?", "Fortune reported in July 2026 that undergraduates make around $7,600 a week and that master's and PhD interns make $8,600 a week for summer 2027 roles, plus free housing and meals."),
            ("Do you have to know poker to intern at Susquehanna?", "No. The firm uses poker to teach decision making after you arrive. Knowing the odds behind a call helps you think the way they do."),
            ("What is the Susquehanna internship acceptance rate?", "The firm does not publish one, and we did not find a sourced number."),
            ("Why is the SIG careers site not working?", "Its recruiting platform has had an outage since at least December 21, 2026. The notice on sig.com, dated January 1, 2027 when we last looked, offers a form to share your interest in the meantime."),
            ("Does Susquehanna take freshmen?", "Not for the internship. Its Discovery Programs are for students who are not eligible yet."),
        ],
        related=["quant-internship", "jane-street-internship", "optiver-internship", "imc-internship", "finance-internships-philadelphia", "brain-teasers-finance-interviews", "sales-and-trading-interview-questions", "off-cycle-finance-internships"],
        cta=("Get your odds and mental math up before the site comes back. Free practice.", "Start training", "#train"),
    ),
    # ------------------------------------------------------------------ HRT
    dict(
        slug="hudson-river-trading-internship", parent="quant-internship",
        h1="Hudson River Trading internship: one application, code first",
        title="Hudson River Trading Internship: Pay, Tests | M&A Prep",
        desc="A Hudson River Trading internship pays $5,800 a week in New York. Which summer 2027 roles are open, the coding test, and an April 2027 program for freshmen.",
        short="A Hudson River Trading internship pays a $5,800 weekly base in New York, plus a signing bonus, housing and meals. Several summer 2027 roles were still listed on January 2, 2027. You may apply to only one. First- and second-years can apply to Explore HRT, in New York April 12 to 14, 2027.",
        lede=["Hudson River Trading, or HRT, is a firm of programmers that trades. A Hudson River Trading internship starts with a coding test, not a stock pitch. Knowing how markets work is not required. If that sounds wrong for you, " + a('hedge-fund-internship', 'hedge fund internships') + " are a different job.",
              "The unusual rule is about applying. You pick one role. HRT reads your application and considers you for everything it has open. Sending three gets you nothing extra. It is not allowed."],
        sections=[
            ("Choose your one role",
             tbl(["Summer 2027 role", "Where", "Weekly base", "Choose it if"], [
                 ["Software engineering, C++ or Python", "New York, Chicago, Austin, London, Singapore", "$5,800 in New York, 4,350 pounds in London", "You study computer science or close to it"],
                 ["Data scientist", "New York", "$5,800", "You study any STEM subject. The posting says computer science is not required"],
                 ["Hardware engineer", "New York", "$5,800", "You design chips or circuits and graduate in 2028"],
                 ["Algorithm development, bachelor's or master's", "London and Singapore. New York is not on the listing", "4,350 pounds in London", "You love math and can move for the summer"]])
             + p("Status checked January 2, 2027. Every one of these adds a signing bonus, paid housing and meals. Summers run from late May to mid August.",
                 "A tip on choosing: the data scientist role went up on October 5, about three months after software engineering. If you are a statistics or physics major, it is the newest door and the one that fits you best.")),
            ("What happens after you click submit",
             ol("<b>Up to two weeks of quiet.</b> The firm asks for that long to review. Don't email on day four.",
                "<b>A coding test.</b> C++ or Python. Pick the one you can write without looking things up.",
                "<b>One or two technical phone screens.</b> Be ready to explain your code while you write it.",
                "<b>A final round</b> with several interviews in one visit.")
             + p("Using AI tools in a test or interview is banned unless they tell you otherwise. HRT says it checks, and that it can end the interview or take back an offer. So practice without autocomplete too. The first time you code without it should not be the real test.")),
            ("Practice: find the missing messages",
             p("Exchanges number every message they send. If number 104 never shows up, your picture of the market is wrong. <b>Task:</b> given the numbers in the order they arrive, return the ones that are missing. Messages can come late or twice. Go through the list once.",
                 "Try it with 101, 102, 105, 103, 103, 107, 108 before you open the answer.")
             + '<details><summary>One solution, tested</summary><div class="ans">' + CODE
             + p("It returns 104 and 106. When 105 arrives early, 103 and 104 are marked missing. Then 103 shows up late and comes off the list. The second 103 changes nothing.",
                 "Now say the costs. Time grows with the length of the list plus the size of the gaps. Memory grows with how many are missing. Then raise the problem yourself: \"If one bad message says number 9 billion, this fills up memory. I'd cap the gap or store ranges.\" That sentence is worth more than the code.") + "</div></details>"
             + p("We checked this version against 20,000 random message lists. You should test yours too, starting with an empty list and a list of one.")),
            ("First- and second-years: April in New York",
             tbl(["Program", "Dates", "Who", "Status"], [
                 ["<b>Explore HRT</b>", "New York, April 12 to 14, 2027. Also London, Singapore and Mumbai in March and April", "Full-time students in their first two years, in math, computer science, statistics or physics, who are strong in C++ or Python", "<b>Open</b> since December 11, 2026"],
                 ["Inside HRT", "New York, spring, three days", "First- and second-years in STEM", "No date found"],
                 ["Women in Trading and Technology winter internship", "New York, January, 2 to 4 weeks", "Second-years", "2027 closed. Check back for January 2028"]])
             + p("Travel and hotel are paid for Explore HRT, and it can put you on a faster track for a later internship. One thing to check: the posting says first two years of university, while the student page says 2029 graduates. If you graduate in 2030, the posting includes you. Apply, and let them decide.")),
            ("Make the resume show code",
             p("Two versions of the same line, from a made-up student.")
             + ul("<b>Weak:</b> \"Built a stock market dashboard using Python and APIs.\"",
                  "<b>Better:</b> \"Wrote a Python service that stores 2 million price updates a day. Cut lookup time from 900 to 40 milliseconds by changing how the data was indexed.\"")
             + p(f"The second has a size, a before, an after and a reason. If you don't have a number, go measure one. {a('finance-internship-resume', 'Our internship resume guide')} covers the rest of the page.")),
            ("Can you apply right now?",
             tbl(["You are", "Answer", "Move"], [
                 ["21, senior", "Yes, for a job. A software role for 2027 graduates was listed with a $300,000 US base", "Apply to that, not the internship"],
                 ["20, junior", "Yes. Summer 2027 is your summer", "Pick the one role now. Code every day until the test"],
                 ["19, sophomore", "Yes. Explore HRT is aimed at your class. The software posting names no graduation year, but the student page says the summer program is for 2028 graduates", "Explore HRT first"],
                 ["18, freshman", "Yes, for Explore HRT, if your code is already strong", "Be honest about \"high proficiency\". If not yet, next year is fine"],
                 ["17, high school senior", "No", "Pick one language and finish one real project by September"]])),
            ("A dated deadline at a similar firm",
             p(f"HRT lists no closing dates. {a('jane-street-internship', 'Jane Street')} does for its first-year program, so put it on your calendar next to Explore HRT.") + openings(firm=r"jane street", limit=3)),
            ("Sources", sources(HSW, HDS, HHW, HAL, HEX, HST, HFT)),
        ],
        faqs=[
            ("What is the Hudson River Trading intern salary?", "A $5,800 weekly base in New York for summer 2027, plus a signing bonus, housing and meals. As a yearly rate that is about $301,600, but nobody earns that in one summer."),
            ("What is the HRT acceptance rate?", "The firm does not publish it."),
            ("Can I apply to more than one HRT internship?", "No. HRT says to apply to the one role you want most, and it will consider you for all open positions."),
            ("Do I need to know finance for HRT?", "No. The software internship posting says knowledge of trading or markets is not required."),
            ("Does HRT take freshmen?", "The summer internship is aimed at 2028 graduates, but Explore HRT is for students in their first one to two years. The New York session is April 12 to 14, 2027."),
        ],
        related=["quant-internship", "two-sigma-internship", "jane-street-internship", "optiver-internship", "citadel-internship", "finance-internships-for-freshmen", "finance-internships-nyc", "finance-internship-resume"],
        cta=("Track Explore HRT next to every other date that matters to you, free.", "Open the tracker", "#recruit"),
    ),
    # ------------------------------------------------------------------ IMC
    dict(
        slug="imc-internship", parent="quant-internship",
        h1="IMC internship: a trading firm with a seat for finance majors",
        title="IMC Trading Internship: Pay, Launchpad 2027 | M&A Prep",
        desc="The IMC internship in Chicago has a 2027 role for finance and economics majors. Posted pay, Launchpad dates for sophomores, and a worked options problem.",
        short="An IMC internship runs 10 weeks in Chicago from June 7, 2027. Quant research interns are posted at a $250,000 base salary, about $4,810 a week. Research Analyst interns, a role for finance and economics majors, are posted at $165,000, about $3,170 a week. Sophomores can apply to Launchpad, two-day programs starting March 18.",
        lede=["Trading firms mostly want math and computer science majors. The IMC internship has an exception. Its Research Analyst role asks for economics, business or finance, and Excel. Python is a plus, not a must.",
              "It was posted on November 4, 2026 and was still listed on January 2, 2027. If you are a junior in a business school who assumed this world was closed, read the first table."],
        sections=[
            ("Match your major to a role",
             tbl(["You study", "Summer 2027 role", "Posted base", "About, per week", "About, for 10 weeks"], [
                 ["<b>Finance, economics, business</b>", "<b>Research Analyst intern</b>, Chicago", "$165,000", "$3,170", "$31,700"],
                 ["Math, statistics, physics, engineering", "Quantitative Research intern, Chicago", "$250,000", "$4,810", "$48,100"]])
             + p("Both Chicago roles are for people graduating September 2027 to July 2028, and housing is included. We read the base as a yearly rate and divided by 52. Nobody is paid $250,000 for ten weeks.",
                 "The US quant trader internship was not on the job board when we checked. Machine learning internships in New York were. The Research Analyst posting does not offer visa sponsorship.")),
            ("The ten weeks, in three parts",
             ol("<b>Class.</b> Trading and research interns learn options theory and game theory. One former trading intern said the teaching part lasted five weeks.",
                "<b>A real project.</b> You might test a trading idea or build a tool. The firm says the work is meant to be used after you leave.",
                "<b>Presenting it.</b> You show the result to colleagues and leaders. A mentor reviews your work along the way.")
             + p("IMC says traders there spend a lot of time in Python looking for ways to improve automated trading. So don't picture shouting on a floor. Picture a spreadsheet person with strong opinions.")),
            ("Practice: a good bet that usually loses",
             problem("One call option, one earnings report",
                     "A stock is at $50. After earnings tomorrow it will be $60 with a 30% chance, $52 with a 40% chance, or $40 with a 30% chance. A call option lets you buy at $50. What is it worth? What is a put worth, which lets you sell at $50? Someone offers you the call for $3.50. Do you buy it, and how often do you lose?",
                     [["Call", "30% x $10 + 40% x $2 + 30% x $0", "$3.80"],
                      ["Put", "30% x $10", "$3.00"],
                      ["Average price tomorrow", "30% x $60 + 40% x $52 + 30% x $40", "$50.80"],
                      ["Check: call minus put", "$3.80 - $3.00 = $50.80 - $50", "$0.80, it matches"],
                      ["Edge at $3.50", "$3.80 - $3.50", "$0.30 a share"],
                      ["How often you lose", "40% + 30%", "70%"]],
                     "Buy it. At $52 you get back $2 and lose $1.50. At $40 you lose all $3.50. Only $60 makes money, a $6.50 gain. You lose 70% of the time and it is still the right trade, because the average is on your side. Say the check in row four out loud. Interviewers like people who catch their own mistakes. This ignores interest and trading costs."),
             ),
            ("Launchpad: two days, second-years only",
             card("Launchpad: Trading, March 18 and 19, 2027", [
                 "Mock trading by hand and by algorithm, plus time with traders.",
                 "For people who like probability and quick decisions. Economics is on the list of majors."], tag="Chicago")
             + card("Launchpad: Software, March 31 and April 1, 2027", [
                 "Hands-on technical workshops and a look at intern projects.",
                 "The posting for this one says sponsorship is not offered."], tag="Chicago")
             + p("Both are for people graduating September 2028 to July 2029, and both can speed you toward a <b>summer 2028</b> internship. Travel, meals and hotel are paid. You can only attend one. The steps are a resume review, an assessment, and behavioral and technical interviews. Applications are read as they come in, and no deadline is shown.")),
            ("Two side doors that start with a game",
             p("<b>Prosperity</b> is IMC's online trading contest for university students in STEM. The 2026 edition ran 16 days from April 14. The year before drew 22,600 players on more than 12,600 teams. Some strong players have gone on to internships and jobs. The 2027 date was not announced when we checked.",
                 "<b>US Chess Academy</b> has an interest form open for 2027. The form gives few details. If you play seriously, it takes two minutes.")),
            ("Where to start, by age",
             tbl(["Age", "Year", "Best move at IMC"], [
                 ["20", "Junior, graduating 2028", "This is your cycle. IMC says all its internships are for students in their second-to-last year. Choose one role: Research Analyst or Quantitative Research. One application per role per year"],
                 ["21", "Senior, graduating 2027", "Skip the internship. A graduate quant researcher job in Chicago was listed for September 2026 to July 2027 graduates, starting February or August 2027. It needs a quantitative degree"],
                 ["19", "Sophomore, graduating 2029", "Launchpad. Apply before spring classes start, since applications are read as they arrive"],
                 ["18", "Freshman, graduating 2030", "Not eligible for Launchpad yet. Enter Prosperity in spring with a friend who codes. Losing teaches plenty"],
                 ["17", "High school senior", "Nothing at IMC for you now. Learn what a call and a put are. You just did, if you worked the problem above"]])
             + p(f"Business majors should also read {a('sales-and-trading-internship', 'sales and trading internships')}, which use the same skills at a bank. If Chicago is the draw, there is {a('finance-internships-chicago', 'a full list of finance internships there')}.")),
            ("Applying without wasting your shot",
             ul("<b>One role is better.</b> You may apply to more than one, but each has its own process and IMC suggests choosing.",
                "<b>Rejected?</b> You can try the same role again when the next season begins in 2027.",
                "<b>Have another offer?</b> IMC asks you to tell the recruiter about deadlines early. Do it. It helps them move faster.",
                f"<b>Finance majors:</b> open the interview with a decision you made using numbers, not with your love of markets. {a('mental-math-finance-interviews', 'Fast arithmetic')} helps for any assessment.")),
            ("Sources", sources(IRA, IQR, ILP, ILS, INT, IPR, IPS, ICH, IGR)),
        ],
        faqs=[
            ("How much do IMC interns make?", "Summer 2027 Quantitative Research interns are posted at a $250,000 base, about $4,810 a week. Research Analyst interns are posted at $165,000, about $3,170 a week. Housing is included for both."),
            ("What is the IMC internship acceptance rate?", "The firm does not publish one."),
            ("Can finance majors intern at IMC?", "Yes. The Research Analyst internship in Chicago asks for economics, business, finance or a related degree. Python is preferred but not required."),
            ("What is IMC Launchpad?", "A two-day program in Chicago for second-year students. In 2027 the trading version is March 18 and 19 and the software version is March 31 and April 1. It can speed up your application for a summer 2028 internship."),
            ("What is the IMC interview process?", "IMC lists an application, an assessment for some roles, and then a series of interviews. It says the process varies by role."),
        ],
        related=["quant-internship", "optiver-internship", "susquehanna-internship", "sales-and-trading-internship", "finance-internships-chicago", "mental-math-finance-interviews", "brain-teasers-finance-interviews", "junior-year-finance-internships"],
        cta=("Get faster at the math that trading firms ask on day one, free.", "Start training", "#train"),
    ),
]

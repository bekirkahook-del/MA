#!/usr/bin/env python3
"""Bank internship guides, batch 2 (Dec 22, 2026; openings rechecked Jan 2, 2027): Houlihan Lokey, Moelis, PJT Partners,
Centerview, Perella Weinberg, Guggenheim Securities, William Blair.

Every date, pay figure and rule comes from a page opened in December 2026 or on January 2, 2027 and listed in that
guide's Sources. Worked examples are made up for practice and say so.
"""
from careerkit import a, card, mail, ol, openings, p, problem, qa, script_block, sources, tbl, ul

HL = "https://hl.wd1.myworkdayjobs.com/en-US/Campus"
HL_HOU = HL + "/job/XMLNAME-2027-Financial-Analyst--Class-of-2027---Transaction-Advisory-Services---Financial-Due-Diligence---Houston_R3872"
PJT = "https://pjtpartners.wd1.myworkdayjobs.com/en-US/Students"
GS = "https://guggenheim.wd1.myworkdayjobs.com/en-US/Guggenheim_Careers_Campus"
PW_CM = "https://pwpcareers.tal.net/vx/lang-en-GB/mobile-0/appcentre-1/brand-4/candidate/so/pm/1/pl/2/opp/1146-2028-Capital-Markets-Advisory-Summer-Analyst-NY/en-GB"
WB = "https://www.williamblair.com/Careers/job-description?gh_jid="

GUIDES = [
    # ------------------------------------------------------------------ Houlihan Lokey
    dict(
        slug="houlihan-lokey-internship",
        parent="investment-banking-internship",
        h1="Houlihan Lokey internship: what is still open after the December deadline",
        title="Houlihan Lokey Internship 2027, 2028: What's Open | M&A Prep",
        desc="Houlihan Lokey internship seats still open for summer 2027 and 2028, with pay by practice, end dates, full-time roles for seniors and a restructuring problem.",
        short="Houlihan Lokey's New York M&A posting for summer 2028 ended December 19, 2026, but the firm is still hiring. On January 2, 2027, private debt, valuation and due diligence roles were open for summer 2028, and juniors still had three summer 2027 postings. Summer 2028 pay runs $80,000 to $120,000 annualized.",
        lede=["The Houlihan Lokey internship has an odd calendar. The New York M&A posting for summer 2028 ended December 19, 2026, and it's easy to stop looking there. On January 2 the firm's board still had seats for sophomores, juniors and seniors.",
              "The uncomfortable part: most of what's left isn't M&A. It's valuation, due diligence and private debt. Those are real jobs with real pay, and they lead to different careers."],
        sections=[
            ("What was on the board on January 2, 2027",
             tbl(["For", "Seat", "Where", "Posted pay, annualized", "Last day"], [
                 ["<b>Summer 2028</b> (class of 2029)", "Secondaries and Directs Advisory", "West Palm Beach", "$110,000", "None shown"],
                 ["", "Private Debt Advisory", "New York", "$110,000", "None shown"],
                 ["", "Portfolio Valuation and Fund Advisory", "9 offices", "$85,000 to $95,000", "None shown"],
                 ["", "Corporate Valuation", "Dallas, Atlanta, New York, Chicago", "$85,000", "None shown"],
                 ["", "Financial due diligence", "Dallas, Atlanta, Houston, New York, Chicago", "$80,000 to $86,000", "None shown"],
                 ["<b>Summer 2027</b> (class of 2028)", "Investment banking, Business Services", "Atlanta", "$110,000", "None shown"],
                 ["", "Portfolio Valuation", "San Francisco", "$70,000 to $100,000", "None shown"],
                 ["", "Financial due diligence", "New York", "$70,000 to $115,000", "None shown"],
                 ["<b>Full time 2027</b> (class of 2027)", "Portfolio Valuation", "Los Angeles, Atlanta", "$80,000 to $95,000", "None shown"],
                 ["", "<a href=\"" + HL_HOU + "\" target=\"_blank\" rel=\"noopener\">Financial due diligence</a>", "Houston", "$75,000 to $85,000", "None shown"],
             ])
             + p("Smaller teams were open for summer 2028 too: transaction opinions and fund opinions at $100,000, digital value creation at $95,000, real estate valuation at $85,000 and dispute resolution at $80,000. A New York power seat closed after January 1. Annualized isn't take-home. $110,000 is about $2,115 a week before tax, and $85,000 is about $1,635. The US program runs 10 weeks and starts with a week of training.")),
            ("You're hired by a practice, not by the bank",
             p("Houlihan's annual report says it hires junior staff \"directly into one of our business practices.\" The practice on the posting is the job.")
             + tbl(["Practice", "Revenue, fiscal 2026", "What an intern works on", "Summer 2028 pay seen"], [
                 ["Corporate Finance", "$1,744.6 million", "Selling companies, buying companies, raising money", "$110,000"],
                 ["Financial Restructuring", "$528.7 million", "Companies that can't pay their debt, and the lenders fighting over them", "$120,000 (New York, now closed)"],
                 ["Financial and Valuation Advisory", "$344.2 million", "Putting a defensible price on companies, loans and funds", "$80,000 to $100,000"],
             ])
             + p(f"New York restructuring was posted at $10,000 more than M&A. The firm doesn't say why. If it interests you, start with {a('what-is-restructuring-investment-banking', 'what restructuring bankers do')} and the wider {a('restructuring-internship', 'restructuring internship guide')}.")),
            ("What \"number one\" means here",
             p("Houlihan did more M&A deals in 2025 than any other bank in the LSEG table: 458, against 441 for Goldman Sachs. That's a count, not a dollar total, so expect companies you've never heard of. The firm says it does more deals than other banks with smaller teams, which is good news for an intern.")
             + p("It also led 2025 distressed deals with 83. PJT had 55 and Lazard had 50.")),
            ("Find your graduation year",
             tbl(["You graduate", "The true answer", "What to do"], [
                 ["<b>2027</b>, about 21", "No US investment banking analyst seat was listed. Portfolio valuation was, in Los Angeles and Atlanta, plus New York if you're fluent in Japanese. Financial due diligence in Houston is the newest posting. Los Angeles starts July 2027 and wants a data, math or financial engineering degree.", f"Apply now. Then widen the search with {a('finance-jobs-without-internship', 'jobs that don' + chr(39) + 't need a prior internship')}."],
                 ["<b>2028</b>, about 20", "Three summer 2027 seats, all posted in December. Atlanta is the only banking one. It needs the Suited assessment and offers no visa sponsorship.", f"Send Atlanta first. If you have accounting classes, add New York due diligence. It's the same work as a {a('quality-of-earnings-report', 'quality of earnings report')}."],
                 ["<b>2029</b>, about 19", "New York M&A closed December 19, and the New York power seat closed after January 1. The two $110,000 seats left are private debt in New York and secondaries in West Palm Beach.", f"Apply now, since neither shows a last day. See {a('sophomore-finance-internships', 'the sophomore guide')} for other banks."],
                 ["<b>2030</b>, about 18", "Nothing yet. The program to want is Investment Banking Insight Day, for sophomores. This cycle's deadline was October 19, with events in New York and Chicago.", "Set a reminder for mid-September 2027. Take accounting before then."],
                 ["<b>2031</b>, about 17", "We found no US high school program on the firm's careers pages.", f"Don't wait on this firm. {a('high-school-finance-internships', 'These options are open to high school students')}."],
             ])),
            ("Practice: who gets paid first?",
             problem("A company worth less than it owes",
                     "Example with made-up numbers. A company is worth $300 million. It owes $200 million on a secured loan, $250 million on unsecured bonds and $50 million to suppliers. The bonds and suppliers rank equally. What does each group recover?",
                     [["Pay the secured loan", "$200M of $300M", "Paid in full, $100M left"],
                      ["Add up the next group", "$250M + $50M", "$300M of claims"],
                      ["Divide what's left", "$100M ÷ $300M", "33 cents on the dollar"],
                      ["Split it", "$250M × 33% and $50M × 33%", "About $83M and $17M"],
                      ["Shareholders", "Nothing left", "$0"]],
                     "The bonds are where the value runs out, so bondholders will likely end up owning the company. Bankers call that the fulcrum. Now the follow-up: what if the company is worth only $180 million? Then the secured loan recovers 90 cents and becomes the fulcrum, and everyone below it gets nothing.")
             + p(f"More of these are in the {a('bankruptcy-recovery-waterfall', 'recovery waterfall guide')}.")),
            ("If you're applying to valuation, have this answer ready",
             p("They'll ask whether you really want M&A and are settling. Answer it before they do.")
             + script_block("Example, change the details", "\"I like the part where you have to defend a number. In my [class] project two of us valued the same company and landed 30% apart. Working out why was the best week of the semester. Valuation is that question every day, on loans and funds that don't trade. If I later want to do deals, I'll be better at them for knowing what things are worth.\"")),
            ("Summer 2027 seats at other banks",
             p("Juniors shouldn't lean on one firm in January. These come from our tracker.")
             + openings(cats=("IB",), firm="McLean|Piper|Raymond|TD Sec|BDO|Loop|Lincoln|Regions|Scotia", text="2027", limit=10)),
            ("Sources", sources(
                ("Houlihan Lokey early careers board", HL, "every open seat above, checked January 2, 2027"),
                ("Power, Utilities and Renewables, New York, summer 2028", HL + "/job/XMLNAME-2028-Summer-Financial-Analyst---Power--Utilities---Renewables--Class-of-2029----New-York_R3853", "January 1 end date, now closed"),
                ("New York M&A, summer 2028", HL + "/job/XMLNAME-2028-Investment-Banking-Summer-Financial-Analyst--Class-of-2029----NY-M-A_R3721-1", "December 19 end date"),
                ("New York Financial Restructuring, summer 2028", HL + "/job/XMLNAME-2028-Summer-Financial-Analyst---Financial-Restructuring--Class-of-2029----New-York_R3678", "$120,000"),
                ("Portfolio Valuation, summer 2028", HL + "/job/Summer-2028-Financial-Analyst--Class-of-2029---Portfolio-Valuation-and-Fund-Advisory-Services---Multiple-Locations_R3802", "9 locations, pay"),
                ("Atlanta Business Services, summer 2027", HL + "/job/XMLNAME-2027-Investment-Banking-Summer-Financial-Analyst--Class-of-2028----Atlanta-Business-Services_R2863", "junior seat, Suited, no sponsorship"),
                ("Financial due diligence, New York, summer 2027 (Built In copy)", "https://builtin.com/job/summer-2027-financial-analyst-class-2028-transaction-advisory-services-financial-due-diligence-new-york/13827716", "pay range, from a job board copy"),
                ("Portfolio Valuation, Los Angeles, full time 2027", HL + "/job/XMLNAME-2027-Financial-Analyst--Class-of-2027---Portfolio-Valuation-and-Fund-Advisory-Services---Los-Angeles_R3715", "senior seat, pay, majors, July start"),
                ("Financial due diligence, Houston, full time 2027", HL_HOU, "senior seat, pay"),
                ("Houlihan Lokey fiscal 2026 annual report", "https://www.sec.gov/Archives/edgar/data/1302215/000130221526000061/hlify2610k.pdf", "revenue by practice, how juniors are hired"),
                ("Houlihan Lokey early careers", "https://hl.com/careers/early-careers/", "2025 deal counts from LSEG"),
                ("US internships", "https://hl.com/careers/early-careers/internships-united-states", "10 weeks, training week"),
                ("Paperclip program guide", "https://www.meetpaperclip.com/guides/freshman-sophomore-finance-programs/houlihan-lokey-investment-banking-insight-day", "Insight Day deadline and cities, from a career site"))),
        ],
        faqs=[
            ("Is Houlihan Lokey still hiring for summer 2027?", "Yes, as of January 2, 2027. The board listed Atlanta Business Services in investment banking, portfolio valuation in San Francisco and financial due diligence in New York. All three are for the class of 2028."),
            ("What does a Houlihan Lokey intern make?", "It depends on the practice. Summer 2028 postings showed $120,000 annualized for New York restructuring, $110,000 for corporate finance and $80,000 to $100,000 for valuation, opinions and due diligence. For a 10-week summer, $110,000 comes to about $21,150 before tax."),
            ("What is the Houlihan Lokey acceptance rate?", "The firm doesn't publish one. Any percentage you see online is a guess."),
            ("Do I have to take the Suited assessment?", "For the corporate finance postings we read, yes. The New York M&A posting gave candidates 5 calendar days to finish it after the link arrives."),
            ("Does Houlihan Lokey have a freshman program?", "We didn't find one in the US. Its Insight Day is for sophomores, and this cycle's applications closed October 19, 2026."),
        ],
        related=["restructuring-internship", "bankruptcy-recovery-waterfall", "junior-year-finance-internships", "sophomore-finance-internships", "william-blair-internship", "alvarez-and-marsal-internship", "investment-banking-internship-salary"],
        cta=("Get told when a bank you want posts a new seat.", "See the tracker", "#recruit"),
    ),

    # ------------------------------------------------------------------ Moelis
    dict(
        slug="moelis-internship",
        parent="moelis-investment-banking-interview",
        h1="Moelis internship: one application, one city, January 3",
        title="Moelis Internship 2028: Deadlines, Pay and Rules | M&A Prep",
        desc="Moelis internship deadlines for summer 2028 by office and group, the one-application rule, $110,000 pay, Suited, and a table to help you pick your one posting.",
        short="Most Moelis internship postings for summer 2028 listed January 3, 2027 as the deadline when we read the board on December 22. Los Angeles Shareholder Advisory listed December 31. You may send one application to one location, and it only counts once your Suited score is shared. Pay is $110,000 annualized, about $2,115 a week, for 10 weeks.",
        lede=["The Moelis internship comes down to one choice. The summer 2028 postings let you apply once, to one location. So the hard part is picking, not clicking.",
              "January 3 is a Sunday, right after New Year's. An application without a shared Suited score isn't considered, so finish both on the same day and leave room for a login problem."],
        sections=[
            ("Each student posting and the deadline it listed",
             tbl(["Posting", "City", "Deadline on the board"], [
                 ["Shareholder Advisory", "Los Angeles", "December 31, 2026. That date has passed"],
                 ["Investment Banking (generalist)", "New York", "January 3, 2027"],
                 ["Investment Banking", "Chicago", "January 3, 2027"],
                 ["Investment Banking", "Boston", "Shows December 15, 2027, which looks like a typo. Treat it as January 3."],
                 ["Life Sciences", "New York", "January 3, 2027"],
                 ["Capital Markets", "New York", "January 3, 2027"],
                 ["Private Capital Advisory: GP-led, Co-Invest, or Primary Fundraising (three separate postings)", "New York", "January 3, 2027"],
                 ["<b>Full time:</b> 2027 Analyst, Private Capital Advisory GP-led", "New York", "January 5, 2027"],
             ])
             + p("That's the board on December 22, 2026. Moelis's site would not show it to us again on January 2, so open the board before you count on a row. Already gone in December: the Los Angeles generalist seat and San Francisco, which had a December 15 deadline, and Houston, which one tracking site says shut before its listed date. A posted deadline here is the latest it can close, not a promise.")
             + p("<b>Missed it?</b> " + a("lazard-internship", "Lazard") + " takes summer 2028 applications through January 14, " + a("wells-fargo-internship", "Wells Fargo") + " through January 24 and " + a("citi-internship", "Citi") + " until February 1.")),
            ("Choosing your one posting",
             tbl(["If this sounds like you", "Look at", "Why"], [
                 ["\"I don't know which group I want.\"", "New York or Chicago", "The New York posting says you join as a generalist and see deals across industries."],
                 ["\"I'm a biology major and I can read a trial result.\"", "Life Sciences", "Few finance majors can. It's your edge."],
                 ["\"I follow activist investors and board fights.\"", "Shareholder Advisory, next cycle", "That's the group's whole job. This cycle's deadline was the earliest, December 31."],
                 ["\"I like how companies raise money.\"", "Capital Markets", "Debt and equity raises instead of mergers."],
                 ["\"I want to understand private equity from the inside.\"", "Private Capital Advisory", "Primary fundraising raises new funds. GP-led helps a fund move a company it owns into a new vehicle. Co-invest finds partners for a single deal."],
             ])
             + p("Then two gut checks. Would you live in that city for two years after college? Can you name one deal or news story that fits the group? If either answer is no, pick again.")),
            ("The unusual thing about Moelis, and how to use it",
             p(f"{a('houlihan-lokey-internship', 'Houlihan Lokey')} tells investors how much it earns from M&A and from restructuring. Moelis doesn't. Its quarterly filing says a restructuring job \"may evolve to require a sale of all or a portion of the client,\" so it won't split the numbers. That's a real clue about how the place works, and it's in a public document you can cite.")
             + script_block("Example answer: why Moelis?", "\"I want to be a generalist in my first job, because I'd rather find my sector on real deals than guess it now. Something in your quarterly filing stuck with me. You don't split revenue by type of advice, since a restructuring can turn into a sale. I like problems that can end more than one way. In [class or club] I looked at [a retailer short on cash], and the best answer turned out to be [selling a division], not cutting costs. I want to learn to see that early.\"")
             + p(f"Practice it out loud with the {a('moelis-investment-banking-interview', 'Moelis interview guide')}, which covers the questions.")),
            ("After you hit submit",
             ul("<b>Suited.</b> About 30 minutes, and the firm says it looks at more than 50 traits. It's required for the summer 2028 postings.",
                "<b>Resume.</b> One page. A cover letter isn't required.",
                "<b>First round.</b> One or two interviews.",
                "<b>Final round.</b> On site with several senior bankers.",
                "<b>The summer.</b> Ten weeks. The first is training in financial modeling and valuation.")),
            ("Your age, your real options",
             qa([
                 ("I'm 21 and graduating in 2027", p("One full-time seat was listed, with a January 5 deadline: Private Capital Advisory, GP-led, in New York. It wants graduation between December 2026 and July 2027 and pays $110,000. Be honest with yourself about fit. Moelis says it expects finance experience for full-time banking roles, including past banking internships. If you have a banking or private equity internship, apply by Monday, January 4.")),
                 ("I'm 20 and need summer 2027", p(f"Moelis had no US summer 2027 analyst seat on the December 22 board. Its New York deadlines for that class were in January 2026. The only off-cycle seat was in Paris. Put your energy into {a('junior-year-finance-internships', 'banks that still have summer 2027 seats')}, then come back as a full-time candidate. One job site first spotted this year's full-time posting on August 7, 2026, so start checking in early August 2027.")),
                 ("I'm 19 and this page is about me", p("Yes. Pick one posting, apply and take Suited the same day. Most deadlines are January 3. If you applied to the Leadership Development Program this fall, you already know the office rule: it was one location there too.")),
                 ("I'm 18, a freshman", p("Your entry point is the Leadership Development Program, two days for sophomores, with a chance to interview for the summer program. This year's applications were due October 22, 2026. Next year's date isn't out. Until then, the firm's Virtual Discovery Series is open to all students.")),
                 ("I'm 17, in high school", p(f"One real thing, and only if you go to a New York City public high school: Moelis takes part in Career Discovery Week through the Partnership for New York City. Ask your school counselor about it. Everyone else should look at {a('high-school-finance-internships', 'high school finance options')}.")),
             ])),
            ("Other independent banks taking summer 2028 applications",
             p("The one-application rule is Moelis's rule. It doesn't stop you from applying to other firms, and you should.")
             + openings(cats=("IB",), firm="Lazard|Rothschild|Perella|Ducera|Greenhill|LionTree|Jefferies", text="2028", limit=8)),
            ("Sources", sources(
                ("Moelis student opportunities board", "https://moelis-careers.tal.net/vx/lang-en-GB/mobile-0/appcentre-1/brand-4/candidate/jobboard/vacancy/2/adv/", "every deadline above, checked December 22, 2026"),
                ("2028 Summer Analyst, New York City", "https://moelis-careers.tal.net/vx/lang-en-GB/mobile-0/appcentre-1/brand-4/candidate/so/pm/1/pl/2/opp/510-2028-Summer-Analyst-Investment-Banking-New-York-City/en-GB", "one application, Suited, pay, graduation window, training week"),
                ("Moelis, explore opportunities", "https://www.moelis.com/careers/explore-opportunities/", "interview steps, Discovery Series, Career Discovery Week"),
                ("Moelis third quarter 2026 filing", "https://www.sec.gov/Archives/edgar/data/1596967/000119312526450261/mc-20260930.htm", "why revenue isn't split"),
                ("2027 Analyst, GP-led (Sifter copy)", "https://sifter.finance/jobs/role/moelis-and-company-2027-analyst-investment-banking-private-capital-advisory-gp-led-new-yo-696e97ba", "full-time pay and graduation window, from a job site"),
                ("2027 Analyst, GP-led (Fyntraq listing)", "https://fyntraq.io/offers/2027-analyst-investment-banking-private-capital-moelis-and-company-new-york-e4934f72c769c8e0a20eeb31f0ef86ec7d3532be724a41bafb8567ad4442ee0d", "August 7 detection date, from a job site"),
                ("Moelis on LinkedIn", "https://www.linkedin.com/feed/update/urn:li:activity:7511856236817178624", "2026 Leadership Development Program deadline"),
                ("Superday AI timeline", "https://www.superdayai.com/blog/moelis-summer-analyst-2028-timeline", "third-party check of closed offices and last cycle's dates"))),
        ],
        faqs=[
            ("Can I apply to two Moelis offices?", "Not for summer 2028. The posting says to apply to only one location and one application. A general FAQ on the firm's site mentions two, but the posting is the rule for this program."),
            ("Is there a Moelis internship for summer 2027?", "Not for US undergraduates on the December 22, 2026 board. That class was mostly hired in early 2026."),
            ("What GPA does Moelis want?", f"The posting doesn't print a minimum. That isn't the same as no standard. See {a('gpa-for-investment-banking', 'what GPA banks look for')}."),
            ("What is the Moelis acceptance rate?", "Not published. Moelis doesn't share how many people apply or how many offers it makes."),
            ("Do I need to be a finance major?", "No. The firm says it welcomes every major and that no prior experience is needed for its campus programs. You still need to answer basic accounting and valuation questions."),
        ],
        related=["moelis-investment-banking-interview", "evercore-internship", "lazard-internship", "pjt-partners-internship", "perella-weinberg-internship", "restructuring-internship", "sophomore-finance-internships", "finance-internship-deadlines"],
        cta=("Practice a Moelis-style interview before the real one.", "Start a mock interview", "#interview"),
    ),

    # ------------------------------------------------------------------ PJT Partners
    dict(
        slug="pjt-partners-internship",
        parent="pjt-partners-investment-banking-interview",
        h1="PJT Partners internship: nine postings that opened in one week",
        title="PJT Partners Internship 2028: All Nine Postings | M&A Prep",
        desc="The PJT Partners internship for summer 2028 opened December 16, 2026. All nine postings, $120,000 pay, extra essay rules and a full-time role for seniors.",
        short="PJT Partners posted nine summer 2028 internships on December 16 and 17, 2026, in New York, Boston and San Francisco. No deadline is shown. The postings list $120,000 annualized, about $2,308 a week, and require the Suited assessment. One full-time analyst job for the class of 2027 is open too. We checked on January 2, 2027.",
        lede=["If you're waiting for spring to apply for a PJT Partners internship, stop. The firm's students page still says US applications \"generally open in the spring.\" The summer 2028 postings went up the week before Christmas.",
              "PJT is known for restructuring, so that's the door people notice first. There are eight others. Some of them ask for a short essay that restructuring doesn't, so read before you click."],
        sections=[
            ("Pick a door",
             tbl(["Posting", "City", "The work", "Read this before you apply"], [
                 ["Strategic Advisory", "New York", "Mergers, spin-offs and board advice in most industries", "Resume with GPA and graduation month"],
                 ["Strategic Advisory", "San Francisco", "Technology companies only", "Same"],
                 ["Strategic Advisory", "Boston", "Mostly industrials, tech, media and telecom", "Same"],
                 ["Capital Markets", "New York", "Advice on raising debt and equity", "Same"],
                 ["Restructuring and Special Situations", "New York", "Bankruptcies, exchange offers, creditor fights", "One-page PDF that lists your summer 2027 plan"],
                 ["Camberview", "New York", "Shareholder advice: activists, votes, investor relations", "Rank three teams"],
                 ["Camberview", "San Francisco", "Activism defense or governance", "50 to 100 word answer, plus summer 2027 plan"],
                 ["Park Hill Real Estate", "New York", "Raising money for real estate funds", "Summer 2027 plan. Real estate or finance experience preferred"],
                 ["Private Capital Solutions", "New York", "Sales of stakes in private funds, continuation funds", "Summer 2027 plan"],
             ])
             + ul("<b>Eligible:</b> undergraduates graduating fall 2028 to spring 2029.",
                  "<b>Suited:</b> required. Use the same email you used on the application, or the two won't match.",
                  "<b>Size:</b> 1,314 people and 140 partners as of September 30, 2026. Small for a firm this well known.",
                  "<b>Class size:</b> not set. The firm says it varies by year and that every intern is eligible for a full-time offer.")),
            ("The resume line most sophomores forget",
             p("At least four of the postings ask you to include your <b>summer 2027</b> internship. That's next summer, before the one you're applying for. The likely reason is to see whether you'll arrive with experience. Here's how to write it honestly.")
             + tbl(["Your situation", "What to write"], [
                 ["Signed", "Incoming Summer Analyst, [Firm], June 2027"],
                 ["Offered, not signed", "Offer received: [Firm], summer 2027"],
                 ["Nothing yet", "Leave it off. Don't write \"seeking.\" Spend January getting something local and update the firm if they interview you."],
             ])
             + p(f"A search fund, a small private equity shop or a local accounting firm all count. {a('search-fund-internship', 'Search fund internships')} are one place to look, and our guide covers how to ask.")),
            ("Mini case for the restructuring door",
             p("PJT ranked first worldwide in restructuring for the first half of 2026 in the LSEG tables. Much of that work happens out of court, by trading old debt for new. Here's one with made-up numbers.")
             + problem("Is this exchange offer worth it?",
                       "A company has $500 million of unsecured bonds at 8%, due in a year, and no way to repay. The bonds trade at 60 cents. It offers each holder 75 cents of new secured notes at 10%, due in five years. Holders of 90% say yes. What changed?",
                       [["Bonds handed in", "$500M × 90%", "$450M"],
                        ["New notes issued", "$450M × 75%", "$337.5M"],
                        ["Old bonds left", "$500M × 10%", "$50M"],
                        ["Total debt now", "$337.5M + $50M", "$387.5M, down $112.5M"],
                        ["Yearly interest before", "$500M × 8%", "$40.0M"],
                        ["Yearly interest after", "$33.75M + $4.0M", "$37.75M"]],
                       "Interest barely moves. What the company bought is time: most of the debt is now due in five years. Holders say yes because new notes worth even 90% of face give them 67.5 cents, against 60 today, and now they have collateral. The follow-up interviewers love: what about the 10% who refused? They still get paid in full in a year if the company survives, so expect the deal to need a very high yes rate.")
             + p(f"Weak on this? The {a('pjt-partners-investment-banking-interview', 'PJT interview guide')} and {a('why-restructuring-answer', 'why restructuring')} come next.")),
            ("The Camberview essay, done in under 100 words",
             script_block("Example, invented to show the shape", "\"I got interested in shareholders by losing to one. As club treasurer I wanted to move our fund into index funds. A member who'd read our bylaws pointed out that I needed a vote, and I lost it. Before the second vote I asked five people what worried them, fixed two of those things, and won. Camberview does that for public companies: find out what investors care about before the vote, not after. I'd like to learn it from people who do it every week.\"")
             + p("Why it works: one story, one lesson, one link to what the group does. No list of adjectives.")),
            ("Oldest to youngest: where you fit",
             card("Seniors (21, class of 2027)", [
                 "One full-time job was open on January 2: Camberview Governance in San Francisco. Base pay is $120,000. A New York investor relations role has come down since December.",
                 "It needs an answer of up to 300 words on why you want that work. Without it you won't be considered. The posting has been up since August.",
                 "It asks for basic capital markets knowledge, not modeling."], tag="Open now")
             + card("Juniors (20, class of 2028)", [
                 "No summer 2027 analyst posting was on the board on January 2.",
                 "PJT says occasional full-time openings go up in early August, with interviews in August and September. That's your next shot, in 2027.",
                 f"Until then, a restructuring or credit summer anywhere helps most. See {a('junior-year-finance-internships', 'the junior year guide')}."], tag="Next chance: August 2027")
             + card("Sophomores (19, class of 2029)", [
                 "This is your cycle. The interview is structured: industry understanding, corporate finance basics, then behavior.",
                 "Camberview holds a virtual session on January 5, 2027 at noon Pacific for freshmen and sophomores. Sign up through PJT's events page."], tag="Apply now")
             + card("Freshmen (18, class of 2030)", [
                 "The January 5 session is open to you too. Go. It costs you an hour.",
                 "If this year's timing holds, your applications open in December 2027."], tag="One thing to do")
             + card("High school seniors (17)", [
                 "Nothing at PJT is for you yet, and we won't pretend otherwise.",
                 "Read about one bankruptcy you've heard of and work out who got paid. That habit is worth more than a certificate."], tag="Nothing yet")),
            ("Other restructuring doors to try",
             openings(cats=("IB",), firm="Ducera|Piper|Lazard", limit=6)),
            ("Sources", sources(
                ("PJT Partners student board", PJT, "all nine postings and the full-time role, checked January 2, 2027"),
                ("Strategic Advisory, New York", PJT + "/job/XMLNAME-2028-Summer-Analyst---Strategic-Advisory--New-York-_R0003627", "pay, resume rules"),
                ("Strategic Advisory, San Francisco", PJT + "/job/XMLNAME-2028-Summer-Analyst---Strategic-Advisory--San-Francisco-_R0003628", "technology only, 10 weeks"),
                ("Strategic Advisory, Boston", PJT + "/job/XMLNAME-2028-Summer-Analyst---Strategic-Advisory--Boston-_R0003626", "industries"),
                ("Restructuring and Special Situations", PJT + "/job/XMLNAME-2028-Summer-Analyst---Restructuring---Special-Situations_R0003624-2", "one page, summer 2027 line"),
                ("Camberview, San Francisco", PJT + "/job/XMLNAME-2028-Summer-Analyst---PJT-Camberview--San-Francisco-_R0003631", "50 to 100 word answer"),
                ("Private Capital Solutions", PJT + "/job/XMLNAME-2028-Summer-Analyst---Private-Capital-Solutions_R0003633", "group description, summer 2027 line"),
                ("Park Hill Real Estate", PJT + "/job/XMLNAME-2028-Summer-Analyst---Park-Hill-Real-Estate_R0003632", "group description, summer 2027 line"),
                ("Camberview Governance, full time", PJT + "/job/XMLNAME-2027-Full-Time-Analyst---PJT-Camberview--Governance---San-Francisco-_R0003478", "300 word answer, pay"),
                ("PJT students page", "https://www.pjtpartners.com/careers/students", "class size, offers, interview, August full-time timing"),
                ("PJT November 2026 investor slides (Exa copy)", "https://exa.ai/library/organization/ns69yrv9ynk/earnings/6nzrjcm6rv5/slides", "headcount, partners, restructuring rank"),
                ("Camberview session, January 5", "https://pjtpartners.wd1.myworkdayjobs.com/en-US/PrivateEvents/job/PJT-Camberview-Virtual-Information-Session--SF-Office-Opportunities----2028-Summer-Analyst-Recruiting---January-5_R0003623", "open to freshmen and sophomores"))),
        ],
        faqs=[
            ("When is the PJT Partners internship deadline?", "None is shown on the summer 2028 postings. They opened December 16 and 17, 2026, and all nine were still up on January 2, 2027. With no date printed, a posting can come down any day, so apply now."),
            ("How much do PJT interns make?", "The summer 2028 postings we read list an expected annualized base of $120,000. Over 10 weeks that's about $23,080 before tax. Moelis, Perella Weinberg and Guggenheim posted $110,000 for the same summer."),
            ("What is PJT's acceptance rate?", "The firm doesn't publish it. It does say the number of interns changes each year and that it has no set target."),
            ("Does PJT sponsor visas?", "The students page says it looks at sponsorship case by case. Ask campus recruiting before you build your plan around it."),
            ("Can I apply to more than one group?", "We didn't see a limit printed on the postings we read. Two well-explained choices beat five. Interviewers can see all of them."),
        ],
        related=["pjt-partners-investment-banking-interview", "restructuring-internship", "restructuring-interview-questions", "why-restructuring-answer", "moelis-internship", "houlihan-lokey-internship", "evercore-internship"],
        cta=("Drill restructuring and M&A technicals until they're boring.", "Start training", "#train"),
    ),

    # ------------------------------------------------------------------ Centerview
    dict(
        slug="centerview-internship",
        parent="centerview-partners-investment-banking-interview",
        h1="Centerview internship: the posting you won't find on its website",
        title="Centerview Internship 2028: Dates and How to Apply | M&A Prep",
        desc="The Centerview internship has no dates on the firm's site, but two universities listed it December 8, 2026. How to apply, the one-office rule and what to email.",
        short="Centerview's website shows no dates for its internship, but Harvard and Wesleyan listed the summer analyst role on December 8, 2026. Those listings expire January 12 and January 8, 2027. Apply through your school's job board if it's there, or the firm's resume form. Choose one office. Pay isn't published.",
        lede=["The Centerview internship is easy to miss. The firm's site gives no date, and the University of Chicago's employer page still said timing was to be announced. Meanwhile two other career centers had it up.",
              "The uncomfortable part: where you go to school changes how you hear about this one. It doesn't have to change whether you apply."],
        sections=[
            ("What's known, what's reported, what nobody will tell you",
             tbl(["Question", "Best answer we found", "How solid"], [
                 ["When is it open?", "Listed December 8, 2026 at Harvard (expires January 12) and Wesleyan (expires January 8). Both were still up on January 2", "School listings. Expiry dates belong to the school's system, not always the firm"],
                 ["Which summer?", "The listings don't say. An NYU event page from November is for the firm's 2028 Menlo Park technology program, so we read them as summer 2028", "Our reading"],
                 ["Where?", "New York, Menlo Park and San Francisco in the US. London and Paris too", "Firm"],
                 ["Who can apply?", "College juniors for the summer itself. Any school, any major, and little or no finance exposure is fine", "Firm"],
                 ["Training?", "One week, then live projects", "School listing"],
                 ["Pay?", "Not published. A job site, Aced, reads Labor Department visa filings as a $130,000 base for full-time New York analysts", "Reported, and not an intern figure"],
                 ["Class size, GPA cutoff, acceptance rate?", "Not published", "Nobody outside knows"],
             ])),
            ("How to apply when there's no job posting",
             ol("<b>Search your school's job board first.</b> The title is plain: \"Investment Banking Summer Analyst.\" Search the firm name instead.",
                "<b>Not there? Use the form on the firm's careers page.</b> It asks for contact details, a resume, a category and an office. Choose the undergraduate summer internship category.",
                "<b>Pick one office.</b> The page says applications for multiple offices won't be reviewed. Menlo Park and San Francisco are separate choices.",
                "<b>Use the comments box.</b> It's optional. Fill it in anyway. Two or three sentences is enough.",
                "<b>Email your career center.</b> Ask whether Centerview sends them the role. If it does, apply that way.")
             + script_block("Example for the comments box", "\"Sophomore at [school], graduating May 2029. I'm applying for the summer 2028 analyst program in New York only. I ran [project], which is where I learned to build a model someone else could check. Happy to send a transcript or a writing sample.\"")),
            ("One email, not twenty",
             p("Most networking advice says email everyone. Here that can hurt you. Centerview asks applicants not to send unsolicited emails to multiple people at the firm. So choose one person you share something real with, and write once.")
             + mail("[School] sophomore, one question about the analyst years",
                    "Hi [Name],\nI'm a sophomore at [school] and I'm applying to the New York office. We both [took Professor X's class / ran track / grew up in Ohio].\nI read that the firm hopes analysts stay for the long run. Could I ask you one question about what your second or third year looked like? Ten minutes is plenty, and email works too.\nThanks for reading,\n[Name], class of 2029")
             + p(f"If they don't answer, that's your answer. Don't try the next name on the list. {a('cold-email-investment-banking', 'The cold email guide')} is for the banks that don't mind. If you're under 18, show a parent or counselor any message before you send it to an adult you don't know.")),
            ("Will you stay? That's the real interview question",
             p("Many banks hire analysts for two years and expect them to leave. Centerview says its hope is that analysts \"will choose to stay with us,\" and it sells an experience \"head-and-shoulders above traditional two-year programs.\" Career guides commonly report a three-year analyst program. The firm doesn't print a number, so ask.")
             + tbl(["If they ask", "Weak", "Better"], [
                 ["Where do you see yourself in five years?", "\"Private equity.\"", "\"Advising companies. I'd like to be good enough that a client asks for me.\""],
                 ["Why us and not a bigger bank?", "\"The deals and the prestige.\"", "\"Lean teams, and you train people as if they're staying.\""],
                 ["What do you want to ask?", "\"What are the hours?\"", "\"How many of the analysts you started with are still here?\""],
             ])
             + p(f"If you already know you want to leave for private equity in two years, be careful here. The {a('centerview-partners-investment-banking-interview', 'Centerview interview guide')} goes deeper on fit and technicals.")),
            ("Practice on a deal the firm advised",
             problem("DoorDash buys Instacart",
                     "On October 29, 2026 DoorDash agreed to buy Instacart for $65.00 a share, about $17 billion, a 26% premium. At least 75% is cash. The all-stock choice is 0.3372 DoorDash shares. Centerview was DoorDash's lead financial advisor. What can you work out from those numbers alone?",
                     [["Instacart's price before the news", "$65.00 ÷ 1.26", "About $51.60"],
                      ["Implied share count", "$17B ÷ $65", "About 260 million"],
                      ["Least cash paid", "$17B × 75%", "$12.75B"],
                      ["Most stock issued", "$17B × 25%", "$4.25B"],
                      ["DoorDash price used", "$65 ÷ 0.3372", "About $193 a share"]],
                     "Now say what it means. Paying mostly cash limits how many new shares DoorDash issues, so its owners keep more of the upside. The cost is that the cash has to come from somewhere, which is why the deal had a bridge loan ready. The deal hadn't closed when we wrote this: the companies expected late 2027 or the first half of 2028."),
             ),
            ("Five class years, five answers",
             p("<b>Sophomores, about 19.</b> This is your window. Aim to be in before January 8, the earlier of the two dates.",
               "<b>Juniors, about 20.</b> We couldn't find a public count of summer 2027 seats left, so assume few or none. Better news: the firm says it hires full-time analysts from campuses \"and also in the marketplace.\" A strong banking summer elsewhere gives you a second try next fall.",
               "<b>Seniors, about 21.</b> There's no dated full-time posting. The same form takes full-time resumes, and the firm keeps them on file. Use it, but build your plan around " + a("full-time-investment-banking-recruiting", "firms with a live full-time opening") + ". After a year at another bank, that \"marketplace\" line applies to you.",
               "<b>Freshmen, about 18.</b> Show up. The University of Chicago listed four Centerview events this fall, and two NYU clubs hosted one in November. Going as a freshman costs you an hour.",
               "<b>High school seniors, about 17.</b> There's nothing to apply to, but you can use this. The firm recruits formally at \"a number of\" campuses, not all of them. Before you commit to a college, ask its career center which banks came to campus last year.")),
            ("Bigger banks that are open now",
             p("Don't wait on one firm. " + a("goldman-sachs-internship", "Goldman Sachs") + ", " + a("morgan-stanley-internship", "Morgan Stanley") + " and " + a("bank-of-america-internship", "Bank of America") + " all had summer 2028 applications open on January 2. " + a("jpmorgan-internship", "JPMorgan") + " banking ends January 3. If a row below says \"expected,\" check the firm's own board.")
             + openings(cats=("IB",), firm="Goldman Sachs|Morgan Stanley|JPMorgan|UBS|Solomon|Tidal|Nomura", text="2028", limit=8)),
            ("Sources", sources(
                ("Centerview careers page", "https://www.centerviewpartners.com/careers", "who can apply, one office, no mass emails, long-term model"),
                ("Harvard career center listing", "https://careerservices.fas.harvard.edu/jobs/centerview-partners-investment-banking-summer-analyst-3/", "posted December 8, 2026, expires January 12, 2027"),
                ("Wesleyan career center listing", "https://careercenter.wesleyan.edu/jobs/centerview-partners-investment-banking-summer-analyst/", "expires January 8, 2027, training week"),
                ("NYU information session", "https://nyu.campuslabs.com/engage/event/12977924", "names the 2028 Menlo Park program"),
                ("University of Chicago employer page", "https://careeradvancement.uchicago.edu/careers-in/finance/finance-meet-top-employers/", "campus events, timing to be announced"),
                ("DoorDash press release", "https://about.doordash.com/en-us/news/doordash-to-acquire-instacart", "deal terms and advisors"),
                ("Aced salary page", "https://www.aced.io/jobs/investment-banking/centerview", "third-party reading of visa filings"),
                ("Wall Street Guide", "https://www.wallstreetguide.net/post/centerview-partners-career-guide", "three-year program, as reported by career sites"))),
        ],
        faqs=[
            ("Is the Centerview internship open for summer 2028?", "Two university career centers listed the summer analyst role on December 8, 2026, and both listings were still up on January 2, 2027. The firm's own site gives no date. Check your school's board, then use the resume form."),
            ("How much does Centerview pay interns?", "The firm doesn't publish it, and we couldn't confirm an intern number. Reported figures online are mostly for full-time analysts."),
            ("What is Centerview's acceptance rate?", "Not published. Neither is the class size, so nobody can calculate it."),
            ("Can I apply to New York and San Francisco?", "No. The careers page says applications for multiple offices won't be reviewed."),
            ("Do I need a target school?", "The firm says it's open to candidates from all schools. It also recruits formally on only some campuses, so students elsewhere have to find the door themselves."),
        ],
        related=["centerview-partners-investment-banking-interview", "evercore-internship", "cold-email-investment-banking", "coffee-chat-questions", "sophomore-finance-internships", "finance-internships-san-francisco", "gpa-for-investment-banking"],
        cta=("Turn one good email into a conversation that helps.", "Prep a coffee chat", "#coffee"),
    ),

    # ------------------------------------------------------------------ Perella Weinberg
    dict(
        slug="perella-weinberg-internship",
        parent="investment-banking-internship",
        h1="Perella Weinberg internship: your city decides your group",
        title="Perella Weinberg Internship 2028: Offices and Pay | M&A Prep",
        desc="The Perella Weinberg internship for summer 2028 closes January 5, 2027. Which city does which group, $110,000 pay, the interview steps and a four-day plan.",
        short="The Perella Weinberg advisory internship for summer 2028 closes January 5, 2027. Each city does one thing: Chicago and Los Angeles do industrials, San Francisco technology, Palm Beach private funds, New York generalist or restructuring. A separate New York capital markets posting closes January 17. Pay is $110,000 annualized.",
        lede=["The Perella Weinberg internship looks like one application. It's really six different jobs behind one button. Choose Los Angeles because you like the beach and you've chosen industrial companies.",
              "And you're not first in line. Some sophomores met the firm in November through a program that led straight to interviews. You have until January 5. Use less of it than that."],
        sections=[
            ("City by city",
             tbl(["City", "Group", "Status on January 2, 2027"], [
                 ["New York", "Generalist, which covers M&A and restructuring. Or restructuring from day one", "Open. A separate restructuring posting closed December 1"],
                 ["Chicago", "Industrials", "Open"],
                 ["Los Angeles", "Industrials", "Open"],
                 ["San Francisco", "Technology", "Open"],
                 ["Palm Beach", "Private funds advisory", "Open"],
                 ["New York, separate posting", "<a href=\"" + PW_CM + "\" target=\"_blank\" rel=\"noopener\">Capital Markets Advisory</a>", "Open until <b>January 17, 2027</b>"],
                 ["Houston", "Energy", "Treat as closed. It's in the posting's text but not its title, and the separate Houston posting was off the board by December 6. Email recruiting before you pick it"],
             ])
             + ul("<b>Deadline:</b> January 5, 2027, a Tuesday, for the five-city advisory posting.",
                  "<b>Who:</b> graduating December 2028 to June 2029.",
                  "<b>Pay:</b> $110,000 annualized, prorated for 10 weeks. That's about $2,115 a week, or $21,150 for the summer before tax.",
                  "<b>Training:</b> one week up front, then a buddy and ongoing classes.")),
            ("Who's ahead of you",
             p("The U.S. Advisory Prep Program took applications until October 25. Students picked for its November 6 workshop were invited to interview for summer 2028. Those who did well went to an in-person day and got a fast track to the final round.")
             + p("So some seats may be spoken for already. The posting itself says to apply early because selections and interviews are being finalized this winter. That's not a reason to skip it. It's a reason to apply by Monday, January 4.")),
            ("Four days, one application",
             tbl(["When", "Do this", "Done when"], [
                 ["Saturday, January 2", "Choose the city. Write one sentence on why that group, not why that place. Read one deal story in its industry", "You can name the buyer, the seller and the reason"],
                 ["Sunday, January 3", f"Fix the resume. One page, numbers in half the bullets. {a('finance-internship-resume', 'Resume guide')}", "Someone else has read it"],
                 ["<b>Monday, January 4</b>", "Submit", "You have the confirmation email"],
                 ["Tuesday, January 5", "The advisory door closes. You're already through it", ""],
                 ["The week after", f"Practice {a('valuation-methods-explained', 'valuation methods')} and your story. First rounds are an hour, long enough to get past memorized lines", "Two timed mock interviews"],
             ])
             + p("Too late for January 5? The New York capital markets posting gives you until January 17. It pays the same and takes the same graduation dates.")),
            ("How the firm says it hires",
             ol("Events, if you can get to one.",
                "The online application.",
                "A resume review.",
                "A first interview of one hour, on your motivations and your technical skills.",
                "A final round with the team.",
                "Offers. The stated goal is to turn interns into full-time analysts.")
             + p("We didn't see Suited or a recorded video interview mentioned anywhere in that process. If you've been dreading those, this is good news, and it puts more weight on the resume.")),
            ("Read the last earnings release first",
             p("Perella Weinberg is a public company with about 700 people. Its numbers are free to read, so read them.")
             + ul("Third quarter 2026 revenue was $251 million, up 53% from a year earlier. For nine months it was $557 million, up only 5%.",
                  "The firm started a review of the business in the second quarter that led to job cuts. It expects about $28 million in costs from it through the end of 2026.",
                  "It also grew. It bought Gleacher Shacklock, a London firm, on September 1, and added 14 partners and 13 managing directors during the year.")
             + p("Read those together and you have a firm moving people toward the areas that work. Ask about it, politely, at the end.")
             + script_block("Example question to ask", "\"I saw the third quarter was strong after a slower first half, and that the firm shifted people toward certain areas this year. How has that changed what analysts in [Chicago industrials] get staffed on?\"")
             + p("It shows you did the reading. It also tells you something you need to know before you sign.")),
            ("What's here for you, by class",
             ul("<b>Class of 2029 (19): open.</b> Both postings above are yours. The advisory one closes first.",
                "<b>Class of 2028 (20): not posted.</b> No summer 2027 seat. The firm says it recruits full-time hires in August, so mark August 2027. The best way to arrive is a deal internship anywhere, even a small one. " + a("no-internship-junior-year-finance", "What to do if you don't have one yet") + ".",
                "<b>Class of 2027 (21): not posted.</b> The August window has passed. Off-cycle internships exist, but only in Europe. Look at " + a("off-cycle-finance-internships", "off-cycle seats in the US") + " and smaller banks.",
                "<b>Class of 2030 (18): next fall.</b> The Prep Program is the way in. This year's deadline was October 25 and next year's isn't out. Start checking in September 2027, and learn accounting before then.",
                "<b>Class of 2031 (17): nothing.</b> The Prep Program is for college students. If you're choosing between colleges, one in or near a city with several banks makes the next two years easier. " + a("finance-internships-chicago", "Chicago") + " is a good example.")),
            ("Other deadlines landing in the same weeks",
             openings(cats=("IB",), firm="Perella|Rothschild|Lazard|RBC|Ducera|Jefferies", text="2028", limit=7)),
            ("Sources", sources(
                ("Perella Weinberg student board", "https://pwpcareers.tal.net/vx/lang-en-GB/mobile-0/appcentre-pwpext/brand-4/candidate/jobboard/vacancy/2/adv/", "open postings and their deadlines"),
                ("2028 US Advisory Summer Analyst", "https://pwpcareers.tal.net/vx/mobile-0/appcentre-pwpext/brand-4/candidate/so/pm/1/pl/2/opp/1123-2028-US-Advisory-Summer-Analyst-NY-CHI-FL-LA-SF/en-GB", "groups by city, pay, dates, one-program rule"),
                ("2028 Capital Markets Advisory Summer Analyst, New York", PW_CM, "second posting, pay, graduation dates"),
                ("Intern and graduate recruitment", "https://pwpartners.com/careers/intern-graduate-recruitment/", "hiring steps, August full-time timing, Europe off-cycle"),
                ("U.S. Advisory Prep Program", "https://pwpcareers.tal.net/vx/lang-en-GB/mobile-0/appcentre-1/brand-4/candidate/so/pm/1/pl/1/opp/1117-U-S-Advisory-Prep-Program/en-GB", "October 25 deadline, interview invitations"),
                ("Third quarter 2026 results", "https://investors.pwpartners.com/news-releases/news-release-details/perella-weinberg-reports-third-quarter-2026-results/", "revenue, job cuts, hires, acquisition"),
                ("Superday AI timeline", "https://www.superdayai.com/blog/perella-weinberg-summer-analyst-2028-timeline", "third-party check: restructuring and Houston postings gone, no assessment published"),
                ("Bentley University career center", "https://careeredge.bentley.edu/blog/2025/12/15/hot-opportunity-alert-perella-weinberg-2027-us-advisory-summer-analyst/", "last cycle's January 18, 2026 deadline"))),
        ],
        faqs=[
            ("When does the Perella Weinberg internship close?", "January 5, 2027 for the summer 2028 US advisory posting, and January 17 for New York capital markets advisory. The firm asks people to apply early because it's reviewing and interviewing over the winter."),
            ("Can I interview for two offices?", "No. The posting says you'll only be invited to interview for one program."),
            ("What does the internship pay?", "$110,000 annualized, prorated for 10 weeks. The posting says other pay may include a discretionary bonus, so don't count on one."),
            ("What's the acceptance rate?", "The firm doesn't publish applicant numbers or class size."),
            ("Is there a Perella Weinberg internship for summer 2027?", "None was on the student board when we checked. Last cycle's US posting closed January 18, 2026, according to Bentley University's career center."),
        ],
        related=["moelis-internship", "lazard-internship", "evercore-internship", "restructuring-internship", "finance-internship-deadlines", "superday-guide", "finance-internships-houston"],
        cta=("Build your application plan with every deadline in one place.", "Open the planner", "#recruit"),
    ),

    # ------------------------------------------------------------------ Guggenheim Securities
    dict(
        slug="guggenheim-internship",
        parent="investment-banking-internship",
        h1="Guggenheim Securities internship: rank your groups before the form asks",
        title="Guggenheim Internship 2028: Groups, Pay and Dates | M&A Prep",
        desc="The Guggenheim internship for summer 2028 opened December 1, 2026. Eleven postings explained, $110,000 pay, the ranking form people miss and a scoring sheet.",
        short="Guggenheim Securities opened its summer 2028 internships on December 1, 2026 and prints no closing date. Eleven postings cover New York, Chicago, Boston, Atlanta and Richmond, Virginia. Pay is $110,000 annualized for 10 weeks. Interviews look close: its sophomore program promised in-person slots on January 14, 2027.",
        lede=["The Guggenheim internship has a trap at the end. After you apply, a second form shows up in your Workday inbox asking you to rank your choices. Miss it and your application is only half done.",
              "The other thing to know: this isn't a normal menu. Next to the usual M&A groups there's one that turns burger royalties and tax liens into bonds. Decide your order before the form asks."],
        sections=[
            ("The basics",
             tbl(["", "Summer 2028"], [
                 ["Opened", "December 1, 2026. New York Financial Sponsors was added around December 16"],
                 ["Closes", "No date on the firm's postings, and all eleven were still up on January 2, 2027. Indiana's school listing expired January 1 and Harvard's expires January 4, but those are school system dates"],
                 ["Who", "Bachelor's or master's students finishing December 2028 or spring 2029"],
                 ["Length and pay", "10 weeks at $110,000 annualized, about $2,115 a week"],
                 ["Next step", "The posting says it will fill most of its full-time analyst class from interns"],
                 ["Acceptance rate", "Not published"],
             ])),
            ("The second form",
             ol("Submit each posting you want, one at a time.",
                "At the end, Workday asks whether you'll be applying to more jobs this season. When you're finished, answer <b>No</b>.",
                "That triggers a ranking questionnaire in your Workday inbox. It's an inbox inside the site, so don't wait for an email.",
                "Fill it in the same day and take a screenshot.")
             + p("If you applied in December and this is news to you, log in now.")),
            ("Eleven postings in plain words",
             tbl(["Posting", "City", "What you'd do"], [
                 ["Generalist Program", "New York", "See several groups' work"],
                 ["Capital Structure Advisory", "New York", "Restructuring. Recent clients include Rite Aid, Hertz and Family Dollar"],
                 ["Structured Products Origination", "New York", "Pool steady cash flows such as franchise royalties, data centers or tax liens, then sell bonds backed by them"],
                 ["Leveraged Finance and Debt Advisory", "New York", "Loans and other debt, often to pay for a takeover"],
                 ["Equity Capital Markets", "New York", "IPOs and other stock sales"],
                 ["Private Capital Solutions", "New York", "Private fundraising, and continuation funds for private equity firms"],
                 ["Financial Sponsors Advisory", "New York", "Private equity firms as clients, across every product"],
                 ["Technology and Services", "Chicago", "Mostly selling software and services companies"],
                 ["Technology", "Boston", "Same idea, with software and fintech"],
                 ["Business Services", "Atlanta", "Same idea, business and tech services"],
                 ["Healthcare", "Richmond", "Pharma services, working with the New York healthcare team"],
             ])
             + p("Structured products is the quiet star. The firm says it's the top underwriter of nontraditional asset-backed bonds, with more than $195 billion raised since 2014. If you like math and hate small talk, look there first.")),
            ("Score them before you rank them",
             p("Give each group 0 to 3 on four questions. Double the first, because that's what you'll do all day. Here's an example for a made-up accounting major who loves puzzles.")
             + tbl(["Group", "Would I enjoy the daily work? (×2)", "Can I prove interest?", "Would I live there?", "Can I answer its technicals?", "Total"], [
                 ["Structured Products", "3 × 2 = 6", "1", "3", "2", "<b>12</b>"],
                 ["Capital Structure Advisory", "2 × 2 = 4", "2", "3", "2", "11"],
                 ["Generalist", "2 × 2 = 4", "2", "3", "1", "10"],
                 ["Richmond Healthcare", "1 × 2 = 2", "0", "1", "1", "4"],
             ])
             + p("Two rules. Don't rank a group you can't talk about for two minutes. And don't leave the generalist program last if you're unsure, since that's who it's for.")),
            ("Practice: turn royalties into bonds",
             problem("How bad can it get before someone isn't paid?",
                     "Example with made-up numbers. A restaurant chain collects $60 million a year in franchise royalties. It sells $500 million of senior notes at 6% and $100 million of junior notes at 9%, both paid from those royalties. Look at interest only.",
                     [["Senior interest", "$500M × 6%", "$30M"],
                      ["Junior interest", "$100M × 9%", "$9M"],
                      ["Cushion today", "$60M ÷ $39M", "1.5 times covered"],
                      ["Royalties can fall this far before junior misses", "1 − 39 ÷ 60", "35%"],
                      ["And before senior misses", "1 − 30 ÷ 60", "50%"]],
                     "That gap between 35% and 50% is why junior notes pay 9% and senior notes pay 6%. It's the same company and the same burgers. Only the place in line is different. If you can explain that in thirty seconds, you're ready to list structured products first.")
             + p(f"For the restructuring group, use the {a('bankruptcy-recovery-waterfall', 'recovery waterfall')} instead.")),
            ("Three healthcare deals to know",
             p("A lot of the bank's recent announcements are healthcare deals. Naming one beats saying you like the sector.")
             + ul("<b>Forte Biosciences, sold to argenx for $2.2 billion</b> (July 2026). Guggenheim was the seller's only financial advisor.",
                  "<b>Soleno Therapeutics, sold to Neurocrine for about $2.9 billion</b> (April 2026). Guggenheim and Centerview were both advisors on the sale.",
                  "<b>Cencora's animal health business, merged with Covetrus at $3.5 billion</b> (February 2026). Guggenheim was lead advisor.")
             + p(f"Prepare one: who bought, why, and one thing that could go wrong. {a('what-is-mergers-and-acquisitions', 'M&A basics')} if you need them first.")),
            ("The next year, by class",
             tbl(["When", "Class", "What happens"], [
                 ["Now", "2029, about 19", "All eleven summer 2028 postings"],
                 ["Now", "2027, about 21", "One full-time analyst seat: Financial Sponsors Advisory, New York, posted December 14 at $110,000 and still up January 2. Degree by spring 2027"],
                 ["Now", "2028, about 20", f"No summer 2027 analyst seat was listed. The full-time seat above went up in December, so late openings happen here. Check each fall, and use {a('off-cycle-finance-internships', 'off-cycle options')} meanwhile"],
                 ["January 14, 2027", "2029", "Interview day promised to students in the Sophomore FOCUS program. Assume other interviews fall nearby"],
                 ["February to mid-March 2027", "2030, about 18", "Freshman Day on the Job. Last cycle it was announced February 2 and closed March 17, 2026. This year's dates aren't out"],
                 ["Early November 2027", "2030", "Sophomore FOCUS, if it repeats. This year it closed November 9 and came with a mentor and a guaranteed interview"],
                 ["Early 2028", "2031, about 17 today", "The first thing you could join is Freshman Day, in your first year of college. Nothing before that"],
             ])
             + p("Both early programs are aimed at people who've shown resilience in hard circumstances, personal, academic or professional. If that's you, say it plainly in the application.")),
            ("If healthcare is your first choice, add these",
             openings(cats=("IB",), firm="Leerink|TripleTree|Ziegler", limit=5)),
            ("Sources", sources(
                ("Guggenheim campus board", "https://guggenheim.wd1.myworkdayjobs.com/Guggenheim_Careers_Campus", "all eleven postings, checked January 2, 2027"),
                ("New York Generalist Program", GS + "/job/XMLNAME-2028-Guggenheim-Securities-Investment-Banking-Summer-Analyst---New-York-Generalist-Program_14974", "pay, dates, ranking questionnaire"),
                ("Structured Products Origination", GS + "/job/XMLNAME-2028-Guggenheim-Securities-Investment-Banking-Summer-Analyst---New-York-Structured-Products-Origination_14977", "asset types, $195 billion"),
                ("Capital Structure Advisory", GS + "/job/XMLNAME-2028-Guggenheim-Securities-Investment-Banking-Summer-Analyst---New-York-Capital-Structure-Advisory-Group--Restructuring-_14976-1", "recent clients"),
                ("Private Capital Solutions", GS + "/job/XMLNAME-2028-Guggenheim-Securities-Investment-Banking-Summer-Analyst---New-York-Private-Capital-Solutions_14975", "what the group does"),
                ("Richmond Healthcare", GS + "/job/XMLNAME-2028-Guggenheim-Securities-Investment-Banking-Summer-Analyst---Richmond-Healthcare_14979", "pharma services focus"),
                ("Financial Sponsors Advisory, full time 2027", GS + "/job/XMLNAME-2027-Guggenheim-Securities-Investment-Banking-Analyst---New-York-Financial-Sponsors-Advisory---FSA--_15015", "senior seat"),
                ("University of Rochester FOCUS notice", "https://careereducation.rochester.edu/blog/2026/11/03/guggenheim-securities-investment-banking-sophomore-focus-program/", "January 14 interviews, mentor"),
                ("Guggenheim on LinkedIn, Sophomore FOCUS", "https://www.linkedin.com/posts/guggenheim-securities_investmentbanking-activity-7523038820020359169-w9n-", "November 9 deadline, guaranteed interview"),
                ("Guggenheim on LinkedIn, Freshman Day", "https://www.linkedin.com/feed/update/urn:li:activity:7424107458723487746", "2026 dates"),
                ("Guggenheim careers", "https://www.guggenheimsecurities.com/careers", "early programs"),
                ("Harvard listing", "https://careerservices.fas.harvard.edu/jobs/guggenheim-partners-llc-2028-guggenheim-securities-ib-ny-generalist-summer-analyst/", "January 4 expiry"),
                ("Indiana Kelley listing", "https://careers.kelley.iu.edu/jobs/guggenheim-securities-2028-guggenheim-securities-investment-banking-summer-analyst-new-york-generalist-program/", "January 1 expiry"),
                ("argenx filing", "https://www.stocktitan.net/sec-filings/ARGX/6-k-argenx-se-current-report-foreign-issuer-b27eeb6cc6e5.html", "Forte deal"),
                ("Goodwin press release", "https://www.goodwinlaw.com/en/news-and-events/news/2026/04/announcements-lifesciences-ma-goodwin-advises-centerview-guggenheim-sale", "Soleno deal"),
                ("Guggenheim on LinkedIn, Covetrus", "https://www.linkedin.com/posts/guggenheim-securities_guggenheim-securities-llc-congratulates-activity-7430298919647096832-pVz_", "Cencora deal"))),
        ],
        faqs=[
            ("When is the Guggenheim internship deadline?", "The firm's summer 2028 postings don't show one. With interviews promised on January 14 for its sophomore program, apply in the first week of January."),
            ("What does a Guggenheim summer analyst earn?", "$110,000 on an annual rate, for 10 weeks. That's about $21,150 before tax."),
            ("Can I apply to several Guggenheim groups?", "The form asks if you'll apply to more jobs and then asks you to rank them, so yes. Rank only the ones you can defend."),
            ("Is there a Guggenheim internship for summer 2027?", "Not for undergraduates. In December the only summer 2027 roles were associate seats for MBA students, and we saw no analyst seat on January 2, 2027."),
            ("Is Guggenheim Securities the same as Guggenheim Investments?", "No. Both belong to Guggenheim Partners. Securities is the investment bank. Investments manages money. This page covers the bank."),
        ],
        related=["restructuring-internship", "centerview-internship", "william-blair-internship", "jefferies-internship", "finance-insight-programs", "finance-internships-atlanta", "finance-internships-boston", "investment-banking-internship-salary"],
        cta=("Train on the technicals your top-ranked group will ask.", "Start training", "#train"),
    ),

    # ------------------------------------------------------------------ William Blair
    dict(
        slug="william-blair-internship",
        parent="investment-banking-internship",
        h1="William Blair internship: nine postings and a 48-hour clock",
        title="William Blair Internship 2028: Deadline, Pay, Groups | M&A Prep",
        desc="The William Blair internship for summer 2028 closes January 3, 2027. Nine postings, $110,000 pay, the 48-hour Suited rule, and a 2027 tech job for freshmen up.",
        short="William Blair's summer 2028 internship applications close January 3, 2027, a Sunday. There are nine US investment banking postings across seven cities. The program runs 9 weeks at $110,000 annualized, about $19,000 before tax. Once the Suited link arrives you have 48 hours. A 3.5 GPA is preferred, not required.",
        lede=["The William Blair internship runs on a short fuse. You apply, an assessment link lands in your inbox, and you have 48 hours to finish it. The link can go to spam. Apply from an airport and you may lose your seat to a filter.",
              "The rest is friendlier than most banks. Every major is considered, the 3.5 GPA is a preference, and there's a summer 2027 job at the same firm that's easy to miss."],
        sections=[
            ("Nine postings, all due January 3",
             tbl(["Posting", "City", "In a sentence"], [
                 ["General program", "Atlanta, Boston, Charlotte, Chicago, Los Angeles, New York, San Francisco", "You join one industry team. Which one depends on the office"],
                 ["Life Sciences", "Chicago, New York", "Biotech and medical devices. Science background strongly preferred"],
                 ["Equity Capital Markets", "Chicago, New York", "IPOs and stock sales"],
                 ["Leveraged Finance", "Chicago", "Debt for buyouts and growth"],
                 ["Private Capital Markets", "Chicago", "Minority stakes and private raises for growing companies"],
                 ["Enterprise Value Debt Advisory", "New York, San Francisco", "Loans for young, fast-growing companies. This team came from Armentum Partners, which William Blair bought"],
                 ["Financial Sponsors Group", "New York", "Private equity firms as clients"],
                 ["Secondary Advisory", "New York", "Continuation funds and sales of fund stakes"],
                 ["Fund Placement", "New York", "Raising money for private funds"],
             ])
             + p("All nine opened November 30, 2026 and list $110,000. They want graduation between December 2028 and June 2029. None offers visa sponsorship, now or later, so international students should read " + a("finance-internships-for-international-students", "this first") + ".")),
            ("Plan around the 48 hours",
             ol("<b>Apply today if you can.</b> All nine were still open on January 2. Leveraged Finance says before January 3. The other eight say by January 3.",
                "<b>Finish everything else first.</b> Resume, city, posting. Only then apply.",
                "<b>Check spam</b> within the hour. The posting itself warns that the email may get caught there.",
                "<b>Take Suited the same evening,</b> rested. Answer as yourself. Part of it measures personality, and trying to game it can make your answers contradict each other.",
                "<b>Screenshot the completed page.</b>")
             + p("Waiting for the evening of January 3 leaves no room for anything to go wrong.")
             + p("<b>Missed it?</b> " + a("lazard-internship", "Lazard") + " takes summer 2028 applications through January 14, " + a("wells-fargo-internship", "Wells Fargo") + " through January 24 and " + a("citi-internship", "Citi") + " until February 1.")),
            ("Nine weeks changes the math",
             p("Moelis, PJT and Guggenheim run 10 weeks. This one runs 9. That's one less week of pay.")
             + tbl(["", "9 weeks here", "10 weeks elsewhere"], [
                 ["Weekly pay at $110,000", "$2,115", "$2,115"],
                 ["Whole summer, before tax", "About $19,040", "About $21,150"],
                 ["Time to earn an offer", "One less week", ""],
             ])
             + p(f"The money gap is small. The time isn't. Interns are being judged for full-time jobs from the first Monday, so learn the {a('how-to-get-a-return-offer', 'return offer basics')} before you arrive, not in week four.")),
            ("What partner-owned means for you",
             p("William Blair isn't on the stock market. Its postings say the firm is \"100% owned by active partners,\" the people still working there. It also does investment management and private wealth, not just banking. Use one of those facts and connect it to yourself.")
             + script_block("Example: why William Blair?", "\"I grew up around [my uncle's body shop], where the person who owned it was also the person fixing the car. You can tell the difference. William Blair is owned by the partners who do the work, and I'd like to learn from people with that much riding on it. I also want a team, not a pool, and here interns join one sector group from the start. I'd put [industrials] first because [I spent a summer in a parts warehouse].\"")
             + p(f"Keep the shape and lose the uncle, unless you have one. More help: {a('why-investment-banking-answer', 'why investment banking')}.")),
            ("The summer 2027 job that's easy to miss",
             p("The same careers page lists <b>Working in Technology, Agentic AI Development</b>, summer 2027, in Chicago. It pays $35 an hour for 12 weeks. At 40 hours a week that's $16,800. Interns build AI tools for people inside the firm.")
             + ul("It takes undergraduates graduating from December 2027 all the way to <b>June 2030</b>. So freshmen, sophomores and juniors all qualify.",
                  "You need to be in computer science, data science or a related major, and to know Python.",
                  "The posting says it's meant to promote tech careers for students from underrepresented backgrounds, including women.")
             + p("It isn't banking and won't turn into banking by itself. But a freshman who has built a tool people at a bank use has a better story than most juniors.")),
            ("A life sciences question to try",
             problem("Why does a biotech stock double overnight?",
                     "Example with made-up numbers. A company has one drug in trials. Today it has a 30% chance of reaching patients. If it does, it's worth $1.5 billion after adjusting for time. The company will spend $120 million on trials either way. It has 60 million shares.",
                     [["Expected value of the drug", "30% × $1,500M", "$450M"],
                      ["Take off trial costs", "$450M − $120M", "$330M"],
                      ["Per share", "$330M ÷ 60M", "$5.50"],
                      ["Good trial data: chance rises to 55%", "55% × $1,500M − $120M", "$705M"],
                      ["New price per share", "$705M ÷ 60M", "$11.75"]],
                     "Nothing about the drug's sales changed. Only the odds did, and the price more than doubled. That's also why biotechs often raise money right after good news. If you're a science major, this is the bridge between your degree and the job.")),
            ("Where each year stands",
             "<h3>Class of 2029 (sophomores)</h3>" + p("Apply by January 3, and by January 2 for Leveraged Finance. If you went to the firm's Chicago event on November 19 and 20, you may already be fast-tracked to final rounds. If you didn't, you're in the main pool with everyone else.")
             + "<h3>Class of 2028 (juniors)</h3>" + p(f"No US banking seat for summer 2027 was listed. The tech job was. If you don't code, start with {a('baird-internship', 'Baird')} and other mid-size banks.")
             + "<h3>Class of 2027 (seniors)</h3>" + p(f"The firm has a full-time analyst program that starts each July with four weeks of training, but no campus posting for it was up. The US banking analyst jobs on the board were marked experienced. Look at {a('full-time-investment-banking-recruiting', 'full-time recruiting')} and come back after a year somewhere else.")
             + "<h3>Class of 2030 (freshmen)</h3>" + p("Tech job if you code. If not, watch for next fall's fast-track event for sophomores. This year it was advertised on October 7.")
             + "<h3>Class of 2031 (high school seniors)</h3>" + p("Nothing here until you're enrolled in college. If anyone messages you offering a William Blair job on WhatsApp, Telegram or iMessage, it's a scam. The firm says it doesn't recruit that way.")),
            ("Similar banks for your list",
             openings(cats=("IB",), firm="Baird|Lincoln|Harris|Stifel|Raymond|Stephens|Piper", limit=8)),
            ("Sources", sources(
                ("2028 Investment Banking Summer Analyst", WB + "5279333007", "deadline, pay, 9 weeks, GPA, Suited, ownership"),
                ("Life Sciences posting", WB + "5279427007", "science preference"),
                ("Enterprise Value Debt Advisory posting", WB + "5280570007", "Armentum team"),
                ("Private Capital Markets posting", WB + "5280561007", "what the group does"),
                ("Secondary Advisory posting", WB + "5279425007", "what the group does"),
                ("Working in Technology, undergraduate", WB + "5242282007", "$35 an hour, 12 weeks, graduation window, scam warning"),
                ("William Blair job search", "https://www.williamblair.com/Careers/Job-Search", "the nine postings and the experienced roles, checked January 2, 2027"),
                ("Investment banking campus page", "https://www.williamblair.com/en/Careers/Campus-Recruiting/Investment-Banking", "groups, July full-time start, four weeks of training"),
                ("William Blair Investment Banking on LinkedIn", "https://www.linkedin.com/posts/william-blair-investment-banking_ready-to-accelerate-your-path-to-investment-activity-7513568988564455424-Bv5N", "November event and fast track"))),
        ],
        faqs=[
            ("When does the William Blair internship close?", "The nine summer 2028 postings say to apply by January 3. Leveraged Finance says before January 3, so treat January 2 as the last day for that one."),
            ("Can I get in with less than a 3.5?", "You can apply. The posting says 3.5 or above is preferred but open to all applicants. Below that, make sure something else on the page stands out."),
            ("What's the William Blair acceptance rate?", "Not published by the firm."),
            ("Where are the internships?", "Atlanta, Boston, Charlotte, Chicago, Los Angeles, New York and San Francisco for the general program. Chicago is home base. London and Frankfurt hire separately."),
            ("Does the internship lead to a full-time offer?", "It can. The firm says interns are evaluated for its full-time class, and it doesn't publish how many get offers."),
        ],
        related=["baird-internship", "houlihan-lokey-internship", "piper-sandler-internship", "finance-internships-chicago", "finance-internships-charlotte", "sophomore-finance-internships", "how-to-get-a-return-offer", "gpa-for-investment-banking"],
        cta=("Get an email when the next deadline is coming up.", "Track deadlines", "#recruit"),
    ),
]

#!/usr/bin/env python3
"""Cluster guides around the pages that get the most Google clicks (Dec 18, 2026).

Search clicks Nov 4 - Dec 18 (own visit tracker): IRR/MOIC cheat sheet 11, IB hours 8,
PE vs IB 4, Wells Fargo interview 4, Tell me about yourself 3. Each new page goes one
step deeper on one of those topics and links back to its parent, and the parent links
to it, so the cluster ranks as a set.

Rules followed: no invented facts, pay figures or quotes. Every number on these pages
is illustrative math that is labeled as such and can be checked by hand.

build.py is broken (see CLAUDE.md), so this builds finished pages directly, using the
IRR/MOIC page as the template for head, CSS and scripts. Safe to rerun: it rewrites
its own pages and only adds links/cards/sitemap rows that are missing.
Usage: python guides/_src/topclusters.py [--date YYYY-MM-DD]
"""
import datetime, html, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
G = ROOT / "guides"
TEMPLATE = G / "irr-moic-cheat-sheet" / "index.html"
SITE = "https://mnaprep.com"
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
DATE = sys.argv[sys.argv.index("--date") + 1] if "--date" in sys.argv else datetime.date.today().isoformat()

e = lambda s: html.escape(s, quote=True)
MARK = "<!-- built by guides/_src/topclusters.py -->"


def slugify(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower().replace("&", "and")).strip("-")


def tbl(head, rows):
    h = "".join(f"<th>{c}</th>" for c in head)
    b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tbl"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


def card(title, items=None, body=None, tag=None):
    t = f'<span class="tag">{tag}</span>' if tag else ""
    inner = f"<ul>{''.join(f'<li>{i}</li>' for i in items)}</ul>" if items else f"<p style=\"margin:0\">{body}</p>"
    return f'<div class="card">{t}<h3>{title}</h3>{inner}</div>'


def problem(title, setup, steps, answer):
    """A practice problem: the question is visible, the worked answer is behind a click."""
    rows = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in steps)
    return (f'<div class="card"><h3>{title}</h3><p style="margin:0 0 8px">{setup}</p>'
            f'<details style="margin:0;border:0;padding:0;background:none"><summary>Try it, then check the steps</summary>'
            f'<div class="tbl" style="margin-top:10px"><table><thead><tr><th>Step</th><th>Math</th><th>Result</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div><div class="ans">{answer}</div></details></div>')


def script_block(label, text):
    return (f'<div class="card" style="border-left:4px solid var(--c-green,#16A06A)"><span class="tag">{label}</span>'
            f'<p style="margin:0;font-style:italic">{text}</p></div>')


# ---------------------------------------------------------------- the guides
GUIDES = [
    # ---------------- IRR / MOIC cluster (parent: irr-moic-cheat-sheet)
    dict(
        slug="paper-lbo-practice-problems",
        parent="irr-moic-cheat-sheet",
        h1="Paper LBO practice: 5 problems with worked answers",
        title="Paper LBO Practice Problems (5 Worked Answers) | M&A Prep",
        desc="Five paper LBO problems from easy to hard, each with step-by-step answers. Practice IRR and MOIC math the way PE interviewers test it: no calculator.",
        short="A paper LBO is a 5 to 10 minute LBO done with a pen and no Excel. Practice the same four steps every time: entry price and equity, exit value, exit equity, then MOIC and IRR. The five problems below build from a simple case to solving backwards for the entry price.",
        lede=["The <a href=\"/guides/irr-moic-cheat-sheet/\">IRR and MOIC cheat sheet</a> gives you the anchors. This page is the practice. Each problem is a full paper LBO, sized so the math works in your head.",
              "All numbers are illustrative, made up for practice. Cover the steps, solve it on paper, then click to check."],
        sections=[
            ("The 4-step method", card("Use the same order every time", [
                "<b>1. Entry:</b> price = EBITDA × entry multiple. Equity = price − debt.",
                "<b>2. Exit value:</b> exit EBITDA × exit multiple.",
                "<b>3. Exit equity:</b> exit value − debt left at exit.",
                "<b>4. Returns:</b> MOIC = exit equity ÷ entry equity. IRR ≈ MOIC<sup>1/years</sup> − 1, using your anchors."])
             + "<p>Say each step out loud as you go. Interviewers care about the process as much as the final number.</p>"),
            ("Problem 1: the classic (easy)",
             problem("EBITDA growth plus debt paydown",
                     "Buy a company with $50M EBITDA at 8x. Fund it with 5x EBITDA of debt. Over 5 years EBITDA grows to $75M and debt is paid down to $150M. Exit at 8x. What are the MOIC and IRR?",
                     [("Entry price", "$50M × 8", "$400M"), ("Debt", "$50M × 5", "$250M"),
                      ("Entry equity", "$400M − $250M", "$150M"), ("Exit value", "$75M × 8", "$600M"),
                      ("Exit equity", "$600M − $150M", "$450M"), ("<b>MOIC</b>", "$450M ÷ $150M", "<b>3.0x</b>"),
                      ("<b>IRR</b>", "3.0x over 5 years", "<b>≈ 25%</b>")],
                     "3x in 5 years is one of the anchors: about 25% (exactly 24.6%).")),
            ("Problem 2: debt paydown only (easy)",
             problem("No growth, no multiple change",
                     "Buy at $100M EBITDA × 10x, with $600M of debt. EBITDA stays flat at $100M. The company uses its cash to repay $300M of debt over 5 years. Exit at 10x. MOIC and IRR?",
                     [("Entry equity", "$1,000M − $600M", "$400M"), ("Exit value", "$100M × 10", "$1,000M"),
                      ("Debt at exit", "$600M − $300M", "$300M"), ("Exit equity", "$1,000M − $300M", "$700M"),
                      ("<b>MOIC</b>", "$700M ÷ $400M", "<b>1.75x</b>"), ("<b>IRR</b>", "1.75x over 5 years", "<b>≈ 12%</b>")],
                     "2x in 5 years is about 15%, so 1.75x must be a bit lower: about 12% (exactly 11.8%). Debt paydown alone rarely gets a fund to its target.")),
            ("Problem 3: multiple expansion (medium)",
             problem("Buy at 6x, sell at 7x",
                     "Buy a company with $20M EBITDA at 6x, using 60% debt. EBITDA grows to $30M over 5 years, debt falls to $42M, and you sell at 7x. MOIC and IRR?",
                     [("Entry price", "$20M × 6", "$120M"), ("Debt (60%)", "$120M × 0.6", "$72M"),
                      ("Entry equity", "$120M − $72M", "$48M"), ("Exit value", "$30M × 7", "$210M"),
                      ("Exit equity", "$210M − $42M", "$168M"), ("<b>MOIC</b>", "$168M ÷ $48M", "<b>3.5x</b>"),
                      ("<b>IRR</b>", "3.5x over 5 years", "<b>≈ 28%</b>")],
                     "3x in 5 is 25% and 4x in 5 is about 32%, so 3.5x sits around 28% (exactly 28.5%).")),
            ("Problem 4: solve for the price (hard)",
             problem("What is the most you can pay?",
                     "Your fund needs a 20% IRR over 5 years. You expect $500M of exit equity, and the deal uses $300M of debt at entry. What is the highest purchase price that still hits 20%?",
                     [("MOIC needed", "1.2<sup>5</sup>", "≈ 2.5x"), ("Max entry equity", "$500M ÷ 2.5", "≈ $200M"),
                      ("Add the debt", "$200M + $300M", "≈ $500M"), ("<b>Max price</b>", "", "<b>≈ $500M</b>")],
                     "Work backwards: the target IRR gives a MOIC (20% for 5 years ≈ 2.5x), the MOIC gives the equity, and equity plus debt gives the price. This is how a PE firm sets its bid.")),
            ("Problem 5: a dividend in the middle (hard)",
             problem("Cash back in year 2",
                     "You invest $100M of equity. In year 2 the company pays you a $50M dividend. In year 5 you sell and receive $200M. What are the MOIC and IRR?",
                     [("Total cash back", "$50M + $200M", "$250M"), ("<b>MOIC</b>", "$250M ÷ $100M", "<b>2.5x</b>"),
                      ("IRR if all $250M came in year 5", "2.5x over 5 years", "≈ 20%"),
                      ("<b>IRR with the early dividend</b>", "cash came back sooner", "<b>≈ 24%</b>")],
                     "MOIC ignores timing, so it is 2.5x either way. IRR rewards the early $50M: about 24% versus 20%. See <a href=\"/guides/dividend-recap-explained/\">dividend recaps explained</a> for why funds do this.")),
            ("Mistakes that cost points", card("Watch for these", [
                "Using the purchase price instead of <b>equity</b> as the denominator of MOIC.",
                "Forgetting to subtract the <b>debt left at exit</b>.",
                "Mixing up years: a 5-year hold means the 5th root, not the 4th.",
                "Going silent. Say each step so the interviewer can follow, and correct you early.",
                "Giving false precision. \"About 25%\" is the right style of answer."])),
        ],
        faqs=[
            ("How long should a paper LBO take?", "Most interview paper LBOs are built to be solved in about 5 to 10 minutes with a pen and paper. The numbers are chosen so the math is easy to do by hand."),
            ("Do I need to calculate IRR exactly?", "No. Interviewers expect an estimate. Get the MOIC exactly, then use anchors like 2x in 5 years ≈ 15% and 3x in 5 years ≈ 25% to land within a point or two."),
            ("What are the three drivers of LBO returns?", "EBITDA growth, paying down debt and multiple expansion (selling at a higher multiple than you bought). The LBO returns bridge shows how much each one contributed."),
        ],
        related=["irr-moic-cheat-sheet", "lbo-value-creation-bridge", "dividend-recap-explained", "lbo-interview-questions", "what-is-an-lbo", "mental-math-finance-interviews", "private-equity-interview-questions"],
    ),
    dict(
        slug="lbo-value-creation-bridge",
        parent="irr-moic-cheat-sheet",
        h1="LBO returns bridge: where the money comes from",
        title="LBO Value Creation Bridge: EBITDA, Multiple, Debt | M&A Prep",
        desc="Split LBO returns into EBITDA growth, multiple expansion and debt paydown, with a worked example. A common PE interview follow-up after the paper LBO.",
        short="An LBO's equity gain comes from three places: EBITDA growth, multiple expansion and debt paydown. You can split the gain exactly: growth = ΔEBITDA × entry multiple, expansion = Δmultiple × exit EBITDA, paydown = debt repaid. The three add up to the total gain.",
        lede=["After you get the MOIC in a paper LBO, a common follow-up is: \"So where did the returns come from?\" This page shows how to answer with numbers, not just the three buzzwords.",
              "The example uses illustrative numbers. The method is what matters."],
        sections=[
            ("The worked example", "<p>Buy a company with $100M EBITDA at 10x ($1,000M) using $600M of debt and $400M of equity. After 5 years EBITDA is $150M, you sell at 11x ($1,650M), and debt is down to $350M.</p>"
             + tbl(["Step", "Math", "Result"], [["Entry equity", "$1,000M − $600M", "$400M"], ["Exit value", "$150M × 11", "$1,650M"],
                                              ["Exit equity", "$1,650M − $350M", "$1,300M"], ["Equity gain", "$1,300M − $400M", "$900M"],
                                              ["<b>MOIC</b>", "$1,300M ÷ $400M", "<b>3.25x</b>"], ["<b>IRR</b>", "3.25x over 5 years", "<b>≈ 27%</b>"]])),
            ("Splitting the $900M gain", tbl(["Driver", "Formula", "Math", "Gain", "Share"], [
                ["EBITDA growth", "ΔEBITDA × entry multiple", "$50M × 10", "$500M", "56%"],
                ["Multiple expansion", "Δmultiple × exit EBITDA", "1x × $150M", "$150M", "17%"],
                ["Debt paydown", "Debt repaid", "$600M − $350M", "$250M", "28%"],
                ["<b>Total</b>", "", "", "<b>$900M</b>", "100%"]])
             + "<p>Shares are rounded. Check: $500M + $150M + $250M = $900M, the same gain as exit equity minus entry equity. If your pieces don't add up, one of the formulas used the wrong multiple or EBITDA.</p>"),
            ("Why the order of the formulas matters", "<p>Growth is valued at the <b>entry</b> multiple and expansion is applied to the <b>exit</b> EBITDA. Using the same EBITDA or multiple in both double counts or misses the overlap. This split is one common convention. Some firms use other splits, so say which one you used.</p>"),
            ("Which driver is \"best\"", card("How investors usually see each one", [
                "<b>EBITDA growth</b> is the one the fund controls most: new customers, pricing, cost cuts, add-on acquisitions.",
                "<b>Debt paydown</b> is fairly predictable but slow. On its own it rarely reaches a fund's target return (see problem 2 in the <a href=\"/guides/paper-lbo-practice-problems/\">practice problems</a>).",
                "<b>Multiple expansion</b> depends on the market at exit, so many funds model the exit at the entry multiple to stay conservative."])),
            ("How to say it in an interview", script_block("Sample answer", "\"Equity went from $400 million to $1.3 billion, a $900 million gain. About $500 million came from growing EBITDA by $50 million at the 10x we paid, $250 million from paying down debt, and $150 million from selling at one turn higher. I'd be most comfortable with the growth and debt pieces. The multiple expansion depends on the market when we sell.\"")),
        ],
        faqs=[
            ("What are the three sources of LBO returns?", "EBITDA growth, debt paydown and multiple expansion. Some people add dividends or cash build-up as a separate piece."),
            ("Why do PE firms model exit at the entry multiple?", "Because the exit multiple depends on market conditions they can't control. Assuming no expansion keeps the case conservative, so the deal has to work on growth and paydown."),
            ("Is the split always the same?", "No. The split shown here (growth at the entry multiple, expansion on exit EBITDA) is a common convention, but firms differ. In an interview, state the method you used."),
        ],
        related=["irr-moic-cheat-sheet", "paper-lbo-practice-problems", "dividend-recap-explained", "lbo-interview-questions", "valuation-multiples", "private-equity-interview-questions", "what-is-ebitda"],
    ),
    dict(
        slug="dividend-recap-explained",
        parent="irr-moic-cheat-sheet",
        h1="Dividend recapitalization explained: why it raises IRR",
        title="Dividend Recap Explained (IRR vs MOIC Example) | M&A Prep",
        desc="What a dividend recap is, why PE firms use one, and a worked example showing why it lifts IRR more than MOIC. Plus the risks interviewers ask about.",
        short="In a dividend recap, a company owned by a PE firm takes on new debt and pays the money out to its owners as a dividend. It returns cash to the fund early, which raises IRR, while MOIC often barely moves. The cost is more debt and more risk for the company.",
        lede=["Dividend recaps come up in PE interviews because they test whether you really understand the difference between <a href=\"/guides/irr-moic-cheat-sheet/\">IRR and MOIC</a>.",
              "The example below is illustrative and simplified: it ignores the extra interest on the new debt so the timing effect is easy to see."],
        sections=[
            ("How a dividend recap works", card("Three steps", [
                "The company borrows new debt (or refinances existing debt into a bigger loan).",
                "It uses the proceeds to pay a one-time dividend to its shareholders, mostly the PE fund.",
                "The company now carries more debt, and the fund has some of its money back early."])),
            ("Worked example: same MOIC, higher IRR", "<p>A fund invests $400M of equity. Without a recap, it sells in year 5 and receives $1,000M. With a recap, the company borrows $200M in year 2 and pays it out. At exit the extra $200M of debt is still owed, so the fund receives $800M.</p>"
             + tbl(["", "No recap", "With recap"], [["Cash in, year 0", "$400M", "$400M"], ["Dividend, year 2", "—", "$200M"],
                                                    ["Exit proceeds, year 5", "$1,000M", "$800M"], ["Total cash back", "$1,000M", "$1,000M"],
                                                    ["<b>MOIC</b>", "<b>2.5x</b>", "<b>2.5x</b>"], ["<b>IRR</b>", "<b>≈ 20%</b>", "<b>≈ 24%</b>"]])
             + "<p>Total cash back is the same, so MOIC doesn't change. But $200M arrived three years early, so IRR rises by about 4 points. In real deals the extra interest would trim the exit proceeds a little, which is why MOIC often dips slightly while IRR still goes up.</p>"),
            ("Why funds do it", card("The reasons", [
                "<b>Higher IRR:</b> returning cash early is the most direct way to lift the annual return.",
                "<b>Locks in some gain:</b> the fund has cash in hand even if the exit later disappoints.",
                "<b>Cheap credit:</b> recaps are more common when lenders are willing to lend on good terms."])),
            ("The risks interviewers ask about", card("Be ready to name these", [
                "<b>More leverage:</b> higher interest costs and less room if earnings fall.",
                "<b>Less cash to reinvest</b> in the business.",
                "<b>Credit rating pressure</b> and tighter loan terms.",
                "<b>Lower exit equity:</b> the new debt has to be repaid out of the sale price."])),
            ("Sample interview answer", script_block("If asked \"Why would a PE firm do a dividend recap?\"", "\"To return cash to the fund before the exit. It raises IRR because the money comes back sooner, even if the total cash, and so the MOIC, is about the same. The tradeoff is more debt on the company, so it only makes sense when cash flows are steady enough to carry it.\"")),
        ],
        faqs=[
            ("Does a dividend recap increase MOIC?", "Usually not by much. Total cash back stays about the same, and extra interest can lower it slightly. The main effect is on IRR, because the cash arrives earlier."),
            ("Who pays for a dividend recap?", "The company, by taking on more debt. The dividend goes to its shareholders, so lenders and the company carry the added risk."),
            ("Is a dividend recap the same as a recapitalization?", "A recapitalization is any change to a company's mix of debt and equity. A dividend recap is one type: new debt used to pay a dividend."),
        ],
        related=["irr-moic-cheat-sheet", "paper-lbo-practice-problems", "lbo-value-creation-bridge", "lbo-interview-questions", "what-is-an-lbo", "private-equity-interview-questions", "free-cash-flow-explained"],
    ),
    # ---------------- Hours cluster (parent: investment-banking-hours)
    dict(
        slug="are-you-ok-with-long-hours-answer",
        parent="investment-banking-hours",
        h1="\"Are you OK with the long hours?\" How to answer in a finance interview",
        title="How to Answer \"Are You OK With Long Hours?\" (IB) | M&A Prep",
        desc="How to answer the long hours question in investment banking interviews: what they are really asking, a 3-part answer, sample scripts and what never to say.",
        short="When an interviewer asks if you're OK with the hours, they want proof you understand the job and won't burn out or quit. Give a calm yes, back it with a real example of sustained hard work, and show you've thought about how you'll manage it. Don't brag about never sleeping.",
        lede=["Banking hours are long and hard to predict (see <a href=\"/guides/investment-banking-hours/\">investment banking hours</a>). Interviewers know it, and they want to know that you know it.",
              "This question is short, but a weak answer can raise doubts about whether you'll stay. Here's how to make it a strength."],
        sections=[
            ("What they're really asking", card("Three things behind the question", [
                "Do you understand what the job is actually like?",
                "Have you done sustained hard work before, and kept quality high?",
                "Will you still be here in a year, or will you quit or burn out?"])),
            ("A 3-part answer", tbl(["Part", "What to say", "Length"], [
                ["1. Clear yes", "You know the hours are long and unpredictable, and you've thought about it.", "1 sentence"],
                ["2. Proof", "A real time you kept up a heavy workload: a job plus full course load, a season of a sport, a club project on deadline.", "2 to 3 sentences"],
                ["3. How you'll manage", "What you'll do to stay sharp: routines, staying organized, learning to work faster.", "1 to 2 sentences"]])),
            ("Sample answers", script_block("Student with a part-time job", "\"Yes. I've talked with a few analysts, so I know the hours are long and depend on live deals. Last year I worked about 20 hours a week while taking a full course load, and I kept my grades up by planning my week every Sunday. I'd bring that same habit to a deal team, and I know getting faster in Excel and PowerPoint is the best way to make the hours more manageable.\"")
             + script_block("Student athlete", "\"Yes. Being on the swim team meant early practices, travel weekends and classes on top, so I'm used to long, structured days. What I learned is that it only works if you protect sleep where you can and stay organized. The analysts I spoke with said the same about banking, so I'm going in with my eyes open.\"")
             + "<p>Use your own real experience. Never make up a story or a number of hours you didn't actually work.</p>"),
            ("What not to say", tbl(["Weak answer", "Why it hurts"], [
                ["\"I don't need sleep.\"", "Sounds naive and unrealistic. Tired analysts make mistakes."],
                ["\"I'm fine with it, it's only for two years.\"", "Signals you're already planning to leave."],
                ["\"Aren't there protected weekends now?\"", "Fair to ask later, but as your answer it sounds like hesitation."],
                ["A flat \"Yes\" and nothing else", "Gives no proof. Back it with an example."]])),
            ("Follow-ups to expect", card("Have short answers ready", [
                "\"What did you do the last time you were overwhelmed?\" (prepare a <a href=\"/guides/behavioral-interview-questions-finance/\">STAR story</a>).",
                "\"Why investment banking if the hours are this hard?\" (see the <a href=\"/guides/why-investment-banking-answer/\">why IB answer</a>).",
                "\"How do you stay organized under pressure?\""])),
        ],
        faqs=[
            ("Is it OK to ask about hours in an interview?", "Yes, but frame it as curiosity about the team, like how staffing works or what a busy week looks like. Avoid making it your answer to whether you can handle the job."),
            ("Should I say I'm OK with 100-hour weeks?", "Don't name a big number to impress them. Say you understand the hours are long and unpredictable, and show proof you can sustain hard work."),
            ("How long should my answer be?", "About 30 to 45 seconds: a clear yes, one real example, and one line on how you'll manage."),
        ],
        related=["investment-banking-hours", "what-do-investment-banking-analysts-do", "why-investment-banking-answer", "behavioral-interview-questions-finance", "tell-me-about-yourself-finance", "superday-guide", "investment-banking-interview-questions"],
    ),
    # ---------------- Tell me about yourself cluster
    dict(
        slug="walk-me-through-your-resume",
        parent="tell-me-about-yourself-finance",
        h1="\"Walk me through your resume\": a finance interview template",
        title="Walk Me Through Your Resume: Finance Template | M&A Prep",
        desc="How to walk through your resume in an investment banking or PE interview: how it differs from tell me about yourself, a line-by-line template and examples.",
        short="\"Walk me through your resume\" asks for your story in order, with a reason for every move. Go top to bottom in about 90 seconds: school, then each experience with one thing you did and what it taught you, then why that path leads to this job. Every step should explain the next one.",
        lede=["It sounds like <a href=\"/guides/tell-me-about-yourself-finance/\">tell me about yourself</a>, and many interviewers treat them the same. The difference: here they expect you to follow the page and explain the transitions.",
              "Below is a template you can fill in line by line, plus a full example."],
        sections=[
            ("How it differs from \"tell me about yourself\"", tbl(["", "Tell me about yourself", "Walk me through your resume"], [
                ["Order", "Past, present, future story", "Follows your resume, top to bottom"],
                ["Focus", "Who you are and why finance", "Why you made each move"],
                ["Length", "60 to 90 seconds", "About 90 seconds, up to 2 minutes"],
                ["The test", "Clear story", "Clear reasons for every transition"]])),
            ("The line-by-line template", card("Fill in each line", [
                "<b>School:</b> \"I'm a [year] at [school] studying [major]. I chose it because [one real reason].\"",
                "<b>First experience:</b> \"I joined/worked at [X], where I [one specific thing you did]. It showed me [what you learned or liked].\"",
                "<b>The transition:</b> \"That's why I [next move]...\" (this line is the one most people skip).",
                "<b>Most recent experience:</b> \"At [Y] I [specific task or result], which confirmed [interest in deals, markets, etc.].\"",
                "<b>Close:</b> \"That's why I'm interviewing for [role] here: [1 reason tied to the firm or group].\""])),
            ("Full example", script_block("Example (sophomore, finance major)", "\"I'm a sophomore at Ohio State studying finance. I picked finance after an intro accounting class where I liked figuring out what really drives a company's numbers. Freshman year I joined our investment club and built my first valuation for a stock pitch, which got me interested in how companies are priced. That's why I looked for something more deal-focused, and last summer I interned at a small advisory firm, where I helped put together comparable company analyses for two sell-side pitches. Seeing how those numbers fed into real conversations with business owners is what made me sure about investment banking, and it's why I'm excited about your middle-market team.\"")
             + "<p>This is a sample. Swap in your own real experiences and only claim work you actually did.</p>"),
            ("Common mistakes", card("Avoid these", [
                "Reading every bullet. Pick one thing per experience.",
                "No transitions: a list of jobs with no reasons sounds random.",
                "Going over 2 minutes. They'll ask follow-ups about anything interesting.",
                "Skipping a gap or a non-finance job. Give it one honest line and what you learned.",
                "Ending without a link to this role."])),
            ("Follow-ups that come next", card("Expect questions on whatever you mention", [
                "\"Tell me more about that valuation. What multiple did you use and why?\"",
                "\"Why did you leave [job]?\"",
                "\"What was the hardest part of that internship?\" (have a <a href=\"/guides/behavioral-interview-questions-finance/\">STAR story</a> ready)",
                "\"Why investment banking and not [other path]?\""])),
        ],
        faqs=[
            ("How long should walk me through your resume be?", "Around 90 seconds, and no more than 2 minutes. Give one point per experience and let the interviewer ask about details."),
            ("Should I memorize my resume walkthrough?", "Memorize the structure and the transitions, not every word. A word-for-word script tends to sound stiff."),
            ("What if my experience isn't in finance?", "Say what you did, what skill it built (like working with numbers, clients or deadlines) and why it pushed you toward finance. A clear reason matters more than the job title."),
        ],
        related=["tell-me-about-yourself-finance", "why-investment-banking-answer", "why-private-equity-answer", "behavioral-interview-questions-finance", "investment-banking-resume", "questions-to-ask-interviewer-finance", "superday-guide"],
    ),
    dict(
        slug="why-private-equity-answer",
        parent="tell-me-about-yourself-finance",
        h1="\"Why private equity?\" How to answer (with examples)",
        title="Why Private Equity? Interview Answer + Examples | M&A Prep",
        desc="How to answer \"Why private equity?\" in a PE interview: a 3-part structure, sample answers for bankers and students, and the reasons that sound weak.",
        short="A strong \"why private equity\" answer shows you want to be an investor, not an advisor. Name what draws you to the work (judging companies, owning outcomes, working with management), prove it with a deal or experience you had, and tie it to the firm's strategy. Avoid answers about pay or prestige.",
        lede=["This is the PE version of the <a href=\"/guides/why-investment-banking-answer/\">why investment banking answer</a>. The key difference is the shift from advising on deals to owning the result (see <a href=\"/guides/private-equity-vs-investment-banking/\">PE vs IB</a>).",
              "Here's a structure, two examples and the reasons to avoid."],
        sections=[
            ("The 3-part structure", tbl(["Part", "What to cover"], [
                ["1. The work", "What you like about investing: deciding if a company is worth buying, thinking long term, working with management to improve it."],
                ["2. The proof", "A real experience: a deal you worked on where you wondered if you'd buy it, an investment club pitch, a business you followed."],
                ["3. The fit", "Why this firm: its industry focus, deal size or how it creates value (growth, operations, add-ons)."]])),
            ("Sample answer: banking analyst", script_block("Recruiting from IB", "\"In banking I liked the deal work, but I kept wanting to answer the question after closing: was this a good investment? On a sale process last year I built the model for a software company, and what interested me most was how the buyers debated growth versus risk. In private equity I'd get to make that call and then help the business execute. Your focus on founder-owned businesses where you work closely with management is exactly the kind of investing I want to learn.\"")
             + "<p>Only describe deals and work you were actually part of, and keep client details confidential.</p>"),
            ("Sample answer: student", script_block("Undergrad applying to a PE internship", "\"In our investment club I pitched a consumer company, and the part I enjoyed most was arguing whether it was worth owning for the long run, not just whether the stock would move next quarter. Private equity takes that question much deeper, because you own the company and help it improve. I'm drawn to your firm because you invest in lower middle-market businesses, where a small team gets close to the company early on.\"")),
            ("Reasons that sound weak", tbl(["Weak", "Why", "Better"], [
                ["\"Better hours than banking.\"", "Sounds like you're escaping, not choosing.", "Talk about the work you want to do."],
                ["\"The pay is great.\"", "True for many jobs; says nothing about fit.", "Talk about owning outcomes."],
                ["\"It's the natural next step.\"", "Generic and passive.", "Name what you learned that points to investing."],
                ["\"I love finance.\"", "Too broad.", "Name the investing decisions you enjoy."]])),
            ("Follow-ups to expect", card("Be ready for", [
                "\"Why not hedge funds?\" (see <a href=\"/guides/private-equity-vs-hedge-fund/\">PE vs hedge funds</a>)",
                "\"Walk me through a deal you'd invest in.\"",
                "\"What makes a good LBO candidate?\" (see <a href=\"/guides/lbo-interview-questions/\">LBO interview questions</a>)",
                "A <a href=\"/guides/paper-lbo-practice-problems/\">paper LBO</a> right after."])),
        ],
        faqs=[
            ("How long should my why private equity answer be?", "About 45 to 60 seconds: what draws you to investing, one real example and why this firm."),
            ("Can I say I want better hours than banking?", "Avoid it. It sounds like you're leaving something rather than choosing PE. Focus on the investing work itself."),
            ("What makes a why PE answer stand out?", "A specific, real example where you thought like an investor, and a reason tied to this firm's strategy rather than PE in general."),
        ],
        related=["private-equity-vs-investment-banking", "why-investment-banking-answer", "private-equity-interview-questions", "walk-me-through-your-resume", "paper-lbo-practice-problems", "private-equity-recruiting-timeline", "tell-me-about-yourself-finance"],
    ),
    dict(
        slug="questions-to-ask-interviewer-finance",
        parent="tell-me-about-yourself-finance",
        h1="Questions to ask at the end of a finance interview",
        title="Questions to Ask at the End of a Finance Interview | M&A Prep",
        desc="Good questions to ask at the end of an investment banking or PE interview, sorted by who you're talking to (analyst, associate, VP, MD), plus what to avoid.",
        short="Have 2 or 3 questions ready, and match them to the person. Ask analysts about the day-to-day, associates and VPs about how the team works and how people grow, and MDs about strategy and the market. Make at least one question specific to the firm. Skip anything you could have found online.",
        lede=["\"Do you have any questions for me?\" is the last thing you'll hear in almost every interview. A thoughtful question leaves a good final impression. \"No, I think you covered everything\" doesn't.",
              "Below are questions sorted by who's interviewing you."],
        sections=[
            ("Match the question to the person", tbl(["Interviewer", "What they know best", "Ask about"], [
                ["Analyst", "The daily work", "Their day, what surprised them, what makes a strong first-year"],
                ["Associate", "Running workstreams, training analysts", "How analysts learn and get feedback"],
                ["VP / Director", "Managing deals and teams", "How deals are staffed, what separates top performers"],
                ["MD / Partner", "Clients, strategy, the market", "Where the group is focused next, trends in their sector"]])),
            ("Questions for analysts and associates", card("Day-to-day and growth", [
                "\"What does a typical week look like when you're on a live deal versus between deals?\"",
                "\"What surprised you most in your first few months?\"",
                "\"What do the strongest first-year analysts here do differently?\"",
                "\"How do you get feedback on your work?\""])),
            ("Questions for VPs and MDs", card("Team, strategy and the market", [
                "\"What separates analysts who get the most responsibility early?\"",
                "\"Where do you see the most deal activity in your sector over the next year?\"",
                "\"How has the group's focus changed since you joined?\"",
                "\"What do clients come to your team for that they can't get elsewhere?\""])),
            ("Make one question specific", "<p>The best question shows you did your homework. Mention something real: a recent deal the group announced, a sector it covers, or a conversation you had with someone there.</p>"
             + script_block("Example", "\"I read about the group's recent acquisition advisory work in healthcare services. Was that driven by a specific trend, and are you seeing more deals like it?\"")
             + "<p>Use only facts you've confirmed from the firm's own announcements or real conversations. Don't guess about deals.</p>"),
            ("Questions to avoid", tbl(["Avoid", "Why"], [
                ["Pay, bonus or vacation", "Save for after an offer or for HR."],
                ["Anything on the firm's website", "Shows you didn't prepare."],
                ["\"Did I get the job?\" / \"How did I do?\"", "Puts the interviewer on the spot."],
                ["A question they already answered", "Shows you weren't listening."],
                ["\"No questions.\"", "Wastes your last chance to stand out."]])),
        ],
        faqs=[
            ("How many questions should I ask at the end of an interview?", "Prepare 3 or 4 so you're covered if some get answered earlier, and usually ask 1 or 2. Watch the time: if the interviewer is running late, one good question is enough."),
            ("Can I ask the same question in every Superday interview?", "You can reuse a good question, but tailor it to each person's level. Asking different people the same question can also show you how views differ across the team."),
            ("Is it OK to ask about work-life balance?", "Yes, if it's framed around how the team works, like how staffing is handled during busy periods. Avoid making it sound like your main concern."),
        ],
        related=["superday-guide", "coffee-chat-questions", "how-to-prepare-for-a-coffee-chat", "tell-me-about-yourself-finance", "walk-me-through-your-resume", "behavioral-interview-questions-finance", "wells-fargo-investment-banking-interview"],
    ),
    # ---------------- PE vs IB cluster
    dict(
        slug="private-equity-vs-venture-capital",
        parent="private-equity-vs-investment-banking",
        h1="Private equity vs. venture capital: the real differences",
        title="Private Equity vs. Venture Capital Explained | M&A Prep",
        desc="Private equity vs. venture capital: company stage, ownership, use of debt, how returns work, worked fund math, and how recruiting differs for each.",
        short="Private equity usually buys control of mature, cash-producing companies, often with debt, and makes money by improving them. Venture capital buys minority stakes in young, fast-growing startups with no debt, expecting most to fail and a few big winners to pay for the fund.",
        lede=["Both invest private money in private companies. Almost everything else differs: the companies, the math and the skills.",
              "If you're comparing PE with banking, start with <a href=\"/guides/private-equity-vs-investment-banking/\">PE vs IB</a>."],
        sections=[
            ("Side by side", tbl(["", "Private equity", "Venture capital"], [
                ["Company stage", "Mature, profitable", "Early, high growth, often not profitable"],
                ["Ownership", "Usually majority / control", "Usually minority stakes"],
                ["Debt", "Often a lot (an <a href=\"/guides/what-is-an-lbo/\">LBO</a>)", "Rarely"],
                ["How value is created", "EBITDA growth, debt paydown, operations", "Rapid growth of the startup"],
                ["Outcomes", "Most deals return money; few total losses", "Many companies fail; a few big winners"],
                ["Key analysis", "LBO model, cash flows", "Market size, product, team"]])),
            ("Why the return math is different", "<p>Illustrative numbers. A PE fund might target a steady result on each deal, like the 2.5x to 3x outcomes in our <a href=\"/guides/paper-lbo-practice-problems/\">paper LBO problems</a>. A VC fund works differently:</p>"
             + tbl(["VC fund example", "Math", "Result"], [["Fund invests in 10 startups", "$1M each", "$10M in"],
                                                         ["8 fail", "$0 back", "$0"], ["1 returns its money", "1x", "$1M"],
                                                         ["1 big winner", "20x", "$20M"], ["<b>Fund MOIC</b>", "$21M ÷ $10M", "<b>2.1x</b>"]])
             + "<p>One winner carried the whole fund. That's why VCs ask \"could this be huge?\" while PE investors ask \"can this reliably produce cash?\"</p>"),
            ("Day-to-day work", tbl(["", "Private equity", "Venture capital"], [
                ["Finding deals", "Bankers' sale processes, outreach to owners", "Meeting founders, networks, demo days"],
                ["Diligence", "Detailed financials, debt capacity, LBO model", "Product, market, founders, early metrics"],
                ["After investing", "Board seats, operating changes, add-on deals", "Board seats or advice, help raising the next round"]])),
            ("How recruiting differs", card("Common patterns", [
                "<b>PE</b> often hires associates out of banking analyst programs, and the interviews test modeling (see <a href=\"/guides/private-equity-recruiting-timeline/\">PE recruiting timeline</a>).",
                "<b>VC</b> hiring is less structured, and backgrounds vary: banking, consulting, startups, engineering or product roles.",
                "<b>Growth equity</b> sits between the two: minority stakes in fast-growing companies that already have real revenue."])),
            ("Which fits you", card("Ask yourself", [
                "Do I enjoy building detailed models and finding value in cash flows? (PE)",
                "Do I enjoy new products and markets, and judging founders? (VC)",
                "Am I comfortable with most bets failing if a few win big? (VC)"])),
        ],
        faqs=[
            ("Is venture capital a type of private equity?", "Broadly, yes: both invest in private companies. In practice, \"private equity\" usually means buyouts of mature companies, and venture capital means minority investments in startups."),
            ("Does venture capital use debt?", "VC deals rarely use debt to buy stakes. Startups usually don't have the steady cash flow that lenders require. That's a key difference from PE buyouts."),
            ("Is it easier to get into PE or VC?", "Both are competitive. PE has a more structured path through banking. VC hiring is less predictable and often values startup or industry experience."),
        ],
        related=["private-equity-vs-investment-banking", "private-equity-vs-hedge-fund", "what-is-an-lbo", "paper-lbo-practice-problems", "private-equity-interview-questions", "investment-banking-vs-consulting", "private-equity-recruiting-timeline"],
    ),
    # ---------------- Hedge funds (batch 2: every career path)
    dict(
        slug="why-hedge-funds-answer",
        parent="hedge-fund-interview-questions-stock-pitch",
        h1="\"Why hedge funds?\" How to answer (with examples)",
        title="Why Hedge Funds? Interview Answer + Examples | M&A Prep",
        desc="How to answer \"Why hedge funds?\" in an interview: what they want to hear, a 3-part answer, sample answers and the reasons that make you sound like a tourist.",
        short="Hedge funds want people who already invest. A strong answer shows you follow markets on your own, explains what you like about being judged by your ideas, and proves it with a stock you've pitched. Expect them to ask about that stock right after.",
        lede=["This is the hedge fund version of the <a href=\"/guides/why-investment-banking-answer/\">why investment banking</a> and <a href=\"/guides/why-private-equity-answer/\">why private equity</a> answers. The difference: at a fund, your answer is only as good as the stock idea behind it.",
              "Here's a structure, two examples and what to avoid."],
        sections=[
            ("What they want to hear", card("Three signals", [
                "You invest or follow markets already, without being told to.",
                "You like being measured on whether your ideas are right.",
                "You can talk about a specific stock in depth (see <a href=\"/guides/how-to-pitch-a-stock-interview/\">how to pitch a stock</a>)."])),
            ("The 3-part answer", tbl(["Part", "What to cover"], [
                ["1. The spark", "When you started following markets, and what keeps you doing it."],
                ["2. The proof", "One idea you researched: what you thought, what happened, what you learned."],
                ["3. The fit", "Why this fund's style fits you: its strategy, holding period or sectors."]])),
            ("Sample answer: student", script_block("Undergrad", "\"I started reading company annual reports in high school, and in our investment club I've pitched three stocks. The one I learned the most from was a retailer I was bullish on. I was wrong on timing because I missed how fast its inventory was building, and I now check inventory and cash flow before anything else. What I like about hedge funds is that the work is the idea itself, and you find out if you were right. Your focus on consumer companies is the sector I've spent the most time on.\"")
             + "<p>Use your own real ideas and results. Don't claim returns or positions you didn't have.</p>"),
            ("Sample answer: banking analyst", script_block("Recruiting from IB", "\"In banking I liked valuing companies, but I always wanted to make the call on whether the stock was cheap, not just help a client sell. Outside work I keep a small list of stocks I follow and write a one-page view on each after earnings. A fund lets me do that full time and be judged on it. Your long-term, fundamental style is how I already think about my own ideas.\"")),
            ("Reasons that sound weak", tbl(["Weak", "Why it hurts"], [
                ["\"I want to make a lot of money.\"", "Says nothing about investing."],
                ["\"I like the fast pace.\"", "Vague. Trading desks are fast too."],
                ["\"I've always been interested in markets\" (and no example)", "Every candidate says it. Prove it."],
                ["Naming a stock you can't defend", "The follow-up questions will expose it."]])),
            ("Follow-ups to expect", card("Have these ready", [
                "\"Pitch me a stock.\" Then: \"What would make you wrong?\"",
                "\"What's a stock you'd short?\" (see <a href=\"/guides/long-short-equity-explained/\">long/short equity</a>)",
                "\"How do you follow the market day to day?\"",
                "\"Why not private equity?\" (see <a href=\"/guides/private-equity-vs-hedge-fund/\">PE vs hedge funds</a>)"])),
        ],
        faqs=[
            ("How long should my why hedge funds answer be?", "About 45 to 60 seconds. Leave room for the stock pitch they'll usually ask for next."),
            ("Do I need my own brokerage account?", "No, but you do need real ideas you've researched. A written pitch or a tracked watchlist shows the same interest."),
            ("Is it OK to admit a stock idea that went wrong?", "Yes, if you explain what you missed and what you changed. Funds care about how you learn from mistakes."),
        ],
        related=["hedge-fund-interview-questions-stock-pitch", "how-to-pitch-a-stock-interview", "long-short-equity-explained", "what-is-a-hedge-fund", "private-equity-vs-hedge-fund", "why-private-equity-answer", "tell-me-about-yourself-finance"],
    ),
    dict(
        slug="long-short-equity-explained",
        parent="what-is-a-hedge-fund",
        h1="Long/short equity explained: short selling, gross and net exposure",
        title="Long/Short Equity Explained (With Examples) | M&A Prep",
        desc="How long/short equity hedge funds work: short selling, gross vs. net exposure, and worked examples of how a long/short book makes money in up and down markets.",
        short="A long/short equity fund buys stocks it thinks will rise (longs) and sells short stocks it thinks will fall (shorts). Shorts reduce the fund's exposure to the overall market, so returns depend more on picking the right stocks. Gross exposure is longs plus shorts; net exposure is longs minus shorts.",
        lede=["Long/short equity is one of the most common hedge fund strategies (see <a href=\"/guides/what-is-a-hedge-fund/\">what is a hedge fund</a>). Interviewers expect you to explain short selling and exposure clearly.",
              "All numbers below are illustrative."],
        sections=[
            ("How short selling works", tbl(["Step", "What happens"], [
                ["1. Borrow", "You borrow shares from a broker and pay a borrowing fee."],
                ["2. Sell", "You sell the borrowed shares now, say at $50."],
                ["3. Buy back", "Later you buy the shares back. At $40, you keep $10 a share. At $75, you lose $25 a share."],
                ["4. Return", "You give the shares back to the lender."]])
             + "<p>A long can lose at most what you paid, but a short has no cap on losses, because a stock can keep rising. That's why funds size shorts carefully.</p>"),
            ("Gross and net exposure", tbl(["Book ($100 of capital)", "Longs", "Shorts", "Gross", "Net"], [
                ["Long only", "$100", "$0", "100%", "100%"],
                ["Classic long/short", "$100", "$60", "160%", "40%"],
                ["Market neutral", "$100", "$100", "200%", "0%"]])
             + "<p><b>Gross</b> = longs + shorts (how much is at work). <b>Net</b> = longs − shorts (how much the fund moves with the market).</p>"),
            ("Worked example: making money in a falling market", "<p>A market-neutral book: $100 long stock A, $100 short stock B. The market falls 10%.</p>"
             + tbl(["Position", "Stock move", "Profit"], [["Long A ($100)", "−5%", "−$5"], ["Short B ($100)", "−15%", "+$15"], ["<b>Total</b>", "", "<b>+$10 (+10%)</b>"]])
             + "<p>The fund made money while the market fell, because A held up better than B. If the market had risen and A beat B again (say A +15%, B +8%), the book would make +$15 − $8 = +$7. The bet is on <b>A versus B</b>, not on the market.</p>"),
            ("Risks interviewers ask about", card("Know these", [
                "<b>Short squeeze:</b> a heavily shorted stock jumps and shorts rush to buy back, pushing it higher.",
                "<b>Borrow costs</b> and shares being recalled by the lender.",
                "<b>Both legs going wrong:</b> your long falls and your short rises at the same time.",
                "<b>Crowding:</b> many funds in the same trades can all exit at once."])),
            ("How to talk about a short in an interview", script_block("Sample short idea structure", "\"I'd short [company] because [a specific problem: falling margins, a weak balance sheet, a product losing share]. The market hasn't priced it in because [reason]. I'd be wrong if [risk], and the catalyst I'm watching is [event].\"")
             + "<p>Use the same structure as a long pitch (see <a href=\"/guides/how-to-pitch-a-stock-interview/\">how to pitch a stock</a>), plus a clear answer on what could cause a squeeze.</p>"),
        ],
        faqs=[
            ("Why is short selling riskier than buying?", "When you buy, the most you can lose is what you paid. When you short, losses have no cap, because there's no limit on how high a stock can rise."),
            ("What does net long mean?", "The fund's longs are bigger than its shorts, so it gains more when the market rises. A fund with $100 long and $60 short is 40% net long."),
            ("Is market neutral the same as no risk?", "No. A market-neutral book still has stock-picking risk: if your longs fall and your shorts rise, you lose on both."),
        ],
        related=["what-is-a-hedge-fund", "hedge-fund-interview-questions-stock-pitch", "how-to-pitch-a-stock-interview", "why-hedge-funds-answer", "private-equity-vs-hedge-fund", "valuation-multiples", "equity-research-vs-investment-banking"],
    ),
    # ---------------- Sales and trading
    dict(
        slug="why-sales-and-trading-answer",
        parent="sales-and-trading-interview-questions",
        h1="\"Why sales and trading?\" How to answer (with examples)",
        title="Why Sales and Trading? Interview Answer + Examples | M&A Prep",
        desc="How to answer \"Why sales and trading?\" in an interview: sales vs. trading answers, a 3-part structure, sample answers and the market follow-ups that come next.",
        short="Show you love markets and want fast feedback. Say whether you're aiming for sales or trading and why, back it with how you follow markets day to day, and end with the desk or product that interests you. Be ready to talk about a market move from this week.",
        lede=["Sales and trading interviewers want to hear about markets, not deals. If you're also recruiting for banking, see <a href=\"/guides/investment-banking-vs-sales-and-trading/\">IB vs S&amp;T</a> so your answers don't blur together.",
              "Below: how sales and trading answers differ, a structure and two examples."],
        sections=[
            ("Sales or trading? Tailor it", tbl(["", "Sales", "Trading"], [
                ["The job", "Build client relationships and bring them trade ideas", "Make prices, manage risk and execute trades"],
                ["Stress on", "Communication, relationships, explaining ideas", "Quick math, decisions under pressure, risk"],
                ["Your proof", "Times you persuaded people or built relationships", "Times you made fast calls with numbers"]])),
            ("The 3-part answer", tbl(["Part", "What to cover"], [
                ["1. Markets", "How you got into markets and how you follow them now."],
                ["2. The role", "Why sales or trading specifically, with a real example of the skill it needs."],
                ["3. The desk", "A product or desk you're curious about: rates, credit, equities, FX, commodities."]])),
            ("Sample answer: trading", script_block("Aiming for a trading desk", "\"I've followed markets since I started a paper portfolio in high school, and now I read the rates and macro news every morning before class. What I like about trading is the immediate feedback: you make a call, and the market tells you if you were right. Playing competitive poker taught me to think in probabilities and size my bets, which is how I think about risk. I'm most interested in rates, because I've been following how Fed expectations move the yield curve.\"")
             + "<p>Swap in your own real experience. Never claim a track record you don't have.</p>"),
            ("Sample answer: sales", script_block("Aiming for a sales desk", "\"I like markets, but I'm happiest when I'm explaining an idea to someone and helping them act on it. As treasurer of our investment club I ran our weekly market recap, and the part I enjoyed was turning a lot of news into two or three points people could use. Sales is that every day, for clients. I'm most interested in credit, because I've been following how companies are refinancing their debt.\"")),
            ("Follow-ups to expect", card("Prepare short answers", [
                "\"What's happening in the market right now?\" Have one move from this week and why it happened.",
                "\"Pitch me a trade.\"",
                "Mental math (see <a href=\"/guides/mental-math-finance-interviews/\">mental math practice</a>) and <a href=\"/guides/bond-math-interview-questions/\">bond math</a>.",
                "\"Where do you think the 10-year yield goes next, and why?\""])),
        ],
        faqs=[
            ("Should I say sales or trading in my answer?", "Yes, if you have a preference, and give a reason. If you're open to both, say what draws you to each, so it doesn't sound like you haven't thought about it."),
            ("What market news should I know before an S&T interview?", "One or two current stories in the product you're interested in, what moved, and why. Depth on one topic beats a long list of headlines."),
            ("How is this answer different from why investment banking?", "Banking answers focus on deals and clients' big decisions. S&T answers focus on markets, fast feedback and managing risk day to day."),
        ],
        related=["sales-and-trading-interview-questions", "investment-banking-vs-sales-and-trading", "bond-math-interview-questions", "mental-math-finance-interviews", "brain-teasers-finance-interviews", "why-investment-banking-answer", "tell-me-about-yourself-finance"],
    ),
    dict(
        slug="bond-math-interview-questions",
        parent="sales-and-trading-interview-questions",
        h1="Bond math for interviews: price, yield and duration",
        title="Bond Math Interview Questions: Price, Yield, Duration | M&A Prep",
        desc="The bond math that comes up in sales and trading interviews: why prices fall when yields rise, zero-coupon pricing, current yield and duration, with practice.",
        short="Bond prices and yields move in opposite directions. When a bond's coupon is above the market yield it trades above par, and below par when the coupon is lower. Duration estimates how much the price moves: % price change ≈ −duration × change in yield.",
        lede=["Sales and trading interviews, especially for rates and credit desks, test whether you can reason about bonds quickly (see <a href=\"/guides/sales-and-trading-interview-questions/\">S&amp;T interview questions</a>).",
              "Every example below is illustrative and can be done with a pen."],
        sections=[
            ("Price and yield move opposite", "<p>A bond pays fixed coupons. If market yields rise, new bonds pay more, so an old bond with a lower coupon is worth less: its price falls until its yield matches the market.</p>"
             + tbl(["Coupon vs. market yield", "Price", "Called"], [["Coupon above yield", "Above $100", "Premium"], ["Coupon equals yield", "$100", "Par"], ["Coupon below yield", "Below $100", "Discount"]])),
            ("Zero-coupon pricing", "<p>A zero pays nothing until maturity. Its price is just the face value discounted back:</p>"
             + tbl(["Bond", "Math", "Price"], [["$100 face, 5 years, 5% yield", "$100 ÷ 1.05<sup>5</sup>", "≈ $78.35"]])
             + "<p>Shortcut: 1.05<sup>5</sup> is about 1.28, and 100 ÷ 1.28 is about 78.</p>"),
            ("Current yield", tbl(["Bond", "Math", "Current yield"], [["$5 annual coupon, price $90", "$5 ÷ $90", "≈ 5.6%"]])
             + "<p>Current yield only looks at this year's coupon. Yield to maturity also counts the $10 gain as the bond moves to $100 at maturity, so here it's higher than 5.6%.</p>"),
            ("Duration in one line", "<p>Duration measures how sensitive a bond's price is to yields. A handy rule:</p>"
             + tbl(["Duration", "Yield change", "Price change"], [["7", "+1%", "≈ −7%"], ["7", "−0.5%", "≈ +3.5%"], ["2", "+1%", "≈ −2%"]])
             + "<p>Longer maturity and lower coupons mean higher duration, so long bonds move more when rates change. The rule is an estimate: for big moves, the price gains a little more on the way down and loses a little less on the way up (convexity).</p>"),
            ("Quick practice", "".join(problem(t, s, st, a) for t, s, st, a in [
                ("Rates rise", "A bond has a duration of 5. Yields rise 0.4%. Roughly what happens to its price?", [("Rule", "−5 × 0.4%", "−2%")], "About a 2% price drop."),
                ("Premium or discount?", "A bond has a 3% coupon. Similar bonds now yield 4.5%. Does it trade above or below par?", [("Coupon vs. yield", "3% < 4.5%", "Below par")], "Below $100, a discount: buyers need a lower price to earn the market yield."),
                ("Which moves more?", "A 2-year bond and a 30-year bond both have 4% coupons. Yields fall 1%. Which price rises more?", [("Duration", "30-year has far higher duration", "30-year")], "The 30-year. Longer bonds have higher duration, so they're more sensitive to rate changes.")])),
        ],
        faqs=[
            ("Why do bond prices fall when interest rates rise?", "Because the bond's fixed coupons become less attractive than new bonds paying the higher rate. Its price drops until its yield matches the market."),
            ("What is duration in simple terms?", "A measure of how much a bond's price changes when yields move. A duration of 7 means about a 7% price change for a 1% change in yield."),
            ("Do I need to calculate yield to maturity in an interview?", "Usually not exactly. Know what it means, which way it moves and how it compares to the coupon and current yield."),
        ],
        related=["sales-and-trading-interview-questions", "why-sales-and-trading-answer", "mental-math-finance-interviews", "investment-banking-vs-sales-and-trading", "wacc-explained", "brain-teasers-finance-interviews", "restructuring-interview-questions"],
    ),
    # ---------------- Equity research
    dict(
        slug="why-equity-research-answer",
        parent="equity-research-interview-questions",
        h1="\"Why equity research?\" How to answer (with examples)",
        title="Why Equity Research? Interview Answer + Examples | M&A Prep",
        desc="How to answer \"Why equity research?\" in an interview: a 3-part answer, sample answers, the weak reasons to avoid and the stock and writing follow-ups next.",
        short="Equity research interviewers want to see that you enjoy going deep on companies and explaining your view in writing. Talk about a sector or stock you've studied closely, why you like the research and writing side, and why this team's coverage fits. Have a stock pitch ready.",
        lede=["Equity research analysts study a group of companies, build models, and publish ratings and reports. The <a href=\"/guides/equity-research-interview-questions/\">ER interview questions</a> guide covers the technicals; this page is the fit answer.",
              "Here's a structure, examples and what to avoid."],
        sections=[
            ("The 3-part answer", tbl(["Part", "What to cover"], [
                ["1. Depth", "A sector or company you've studied closely, and what you found."],
                ["2. Communication", "Why you like explaining a view in writing and defending it."],
                ["3. The team", "Why this team's coverage: a sector you follow, or the kind of companies it covers."]])),
            ("Sample answer", script_block("Undergrad", "\"I've followed the semiconductor industry for two years. I started because I wanted to understand why a few chip companies grew so fast, and I ended up building a simple model for one of them and writing it up for our investment club. The part I enjoyed most was the write-up: turning the model into a clear call and handling the questions people threw at it. Equity research is that work every day. Your team covers semis, which is where I've spent the most time.\"")
             + "<p>Use your own real work. If you write about a stock, keep your notes: interviewers may ask to see them.</p>"),
            ("Why ER and not something else", tbl(["They ask", "A good angle"], [
                ["\"Why not investment banking?\"", "You'd rather form your own view on a company than advise on a transaction (see <a href=\"/guides/equity-research-vs-investment-banking/\">ER vs IB</a>)."],
                ["\"Why not a hedge fund?\"", "You want to go deep on one sector and build expertise and a public voice before managing money."],
                ["\"Why sell-side?\"", "You like publishing, talking with investors and company management, and building a reputation on your calls."]])),
            ("Weak reasons to avoid", card("These hurt", [
                "\"It's a stepping stone to a hedge fund.\" (it may be true, but don't lead with it)",
                "\"The hours are better than banking.\"",
                "\"I like the stock market\" with no sector or company to back it up."])),
            ("Follow-ups to expect", card("Be ready for", [
                "\"Pitch me a stock in our coverage.\" (see <a href=\"/guides/how-to-pitch-a-stock-interview/\">how to pitch a stock</a>)",
                "\"What metrics matter most for this sector?\"",
                "A written test or model test: a short report on a company.",
                "\"How would you value this company?\" (see <a href=\"/guides/valuation-multiples/\">valuation multiples</a>)"])),
        ],
        faqs=[
            ("How long should my why equity research answer be?", "About 45 to 60 seconds, ending with the sector or team that interests you."),
            ("Do I need to know the team's coverage?", "Yes. Know which sector and roughly which companies the team covers, and have a view on at least one of them."),
            ("Is writing really tested in ER interviews?", "Often, yes. Many ER processes include a written exercise, so practice writing a one-page stock view."),
        ],
        related=["equity-research-interview-questions", "equity-research-vs-investment-banking", "how-to-pitch-a-stock-interview", "valuation-multiples", "why-hedge-funds-answer", "why-investment-banking-answer", "tell-me-about-yourself-finance"],
    ),
    dict(
        slug="equity-research-vs-investment-banking",
        parent="equity-research-interview-questions",
        h1="Equity research vs. investment banking: the differences",
        title="Equity Research vs. Investment Banking | M&A Prep",
        desc="Equity research vs. investment banking side by side: the job, clients, daily work, skills, interviews and where each leads, explained simply to help you choose.",
        short="Investment bankers advise companies on deals and get paid when deals close. Equity research analysts study public companies and publish ratings and reports for investors. Banking is about transactions; research is about forming and defending a view on stocks.",
        lede=["Both jobs sit at banks, use valuation and hire from similar schools, so students often mix them up.",
              "This page compares them side by side, like <a href=\"/guides/private-equity-vs-investment-banking/\">PE vs IB</a> does for investing."],
        sections=[
            ("Side by side", tbl(["", "Investment banking", "Equity research"], [
                ["Main job", "Advise companies on M&amp;A and raising money", "Analyze public companies and publish stock ratings"],
                ["Who you serve", "Companies (the bank's clients)", "Investors who read the research"],
                ["Main output", "Models, pitch books, deal documents", "Models, research reports, earnings notes"],
                ["Rhythm", "Set by deal deadlines", "Set by earnings season and company news"],
                ["Coverage", "A group's sector or product", "A list of specific companies in one sector"]])),
            ("A week in each seat", tbl(["", "Investment banking", "Equity research"], [
                ["Typical tasks", "Pitch materials, valuation, deal process work", "Updating models after earnings, writing notes, talking with investors"],
                ["Busiest times", "Live deals and pitches", "Earnings season"],
                ["Public work?", "No, deals are confidential until announced", "Yes, reports go out to clients under the analyst's name"]])),
            ("How the interviews differ", card("Investment banking", ["Accounting, valuation, DCF, LBO and merger questions (see <a href=\"/guides/investment-banking-interview-questions/\">IB interview questions</a>).", "Why banking, why this bank, behavioral stories."])
             + card("Equity research", ["A stock pitch, often in the team's sector (see <a href=\"/guides/how-to-pitch-a-stock-interview/\">how to pitch a stock</a>).", "Sector knowledge and key metrics, and often a written or modeling test.", "Why research (see <a href=\"/guides/why-equity-research-answer/\">the why ER answer</a>)."])),
            ("Where each one leads", "<p>Banking is a common route into <a href=\"/guides/private-equity-vs-investment-banking/\">private equity</a> and corporate development (see <a href=\"/guides/investment-banking-exit-opportunities/\">IB exit opportunities</a>). Research is a common route into hedge funds and asset management, because the daily work is close to investing. These are common patterns, not rules.</p>"),
            ("Questions to help you choose", card("Ask yourself", [
                "Do I want to work on transactions or form views on stocks?",
                "Do I enjoy writing and defending my opinion in public?",
                "Do I want to go deep on one sector for years?",
                "Is my long-term goal private equity or a hedge fund?"])),
        ],
        faqs=[
            ("Is equity research easier to get into than investment banking?", "It depends on the bank and year. Research teams are smaller, so there are fewer spots, but interviews lean more on sector knowledge and a stock pitch than on deal technicals."),
            ("Can you move from equity research to investment banking?", "It happens, and so does the reverse, but each move usually means recruiting for the new role. The modeling and valuation skills carry over."),
            ("Which job uses more valuation?", "Both use it daily. Bankers value companies for deals; research analysts value them to set a price target and rating."),
        ],
        related=["equity-research-interview-questions", "why-equity-research-answer", "private-equity-vs-investment-banking", "investment-banking-vs-sales-and-trading", "investment-banking-exit-opportunities", "how-to-pitch-a-stock-interview", "long-short-equity-explained"],
    ),
    # ---------------- Consulting
    dict(
        slug="why-consulting-answer",
        parent="consulting-case-interview",
        h1="\"Why consulting?\" How to answer (with examples)",
        title="Why Consulting? Interview Answer + Examples | M&A Prep",
        desc="How to answer \"Why consulting?\" and \"Why this firm?\" in consulting interviews: a 3-part answer, sample answers, weak reasons to avoid and follow-ups.",
        short="A good \"why consulting\" answer names what you like about the work (solving varied business problems, working in teams, learning fast), proves it with a real experience, and ties it to something specific about the firm. Keep it under a minute; the case is where you'll be judged most.",
        lede=["Consulting interviews pair a <a href=\"/guides/consulting-case-interview/\">case interview</a> with fit questions. \"Why consulting?\" and \"Why this firm?\" come up in almost every round.",
              "If you're also weighing banking, see <a href=\"/guides/investment-banking-vs-consulting/\">IB vs consulting</a>."],
        sections=[
            ("The 3-part answer", tbl(["Part", "What to cover"], [
                ["1. The work", "Solving different business problems, using data to make recommendations, learning many industries."],
                ["2. The proof", "A project where you broke down a messy problem and drove a decision."],
                ["3. The firm", "Something specific: a practice area, the way it staffs projects, people you've met."]])),
            ("Sample answer", script_block("Undergrad", "\"I like problems that don't have an obvious answer. Last year our student government asked my team why attendance at campus events had dropped. We surveyed students, found that timing clashed with exams, and recommended a new calendar that the student government adopted. Getting from a vague question to a clear recommendation is the part I enjoyed most, and that's what consulting is every week. I'm interested in your firm's operations practice, and when I spoke with a consultant there, she described how much responsibility analysts get with clients early on.\"")
             + "<p>Use your own projects and conversations, and only cite things you actually heard or read.</p>"),
            ("\"Why this firm?\" done right", tbl(["Weak", "Better"], [
                ["\"You're a top firm.\"", "Name a practice area or industry you want to work in."],
                ["\"I like your culture.\"", "Say what you learned about it, and from whom."],
                ["\"Great exit opportunities.\"", "Talk about what you want to learn in the job itself."]])),
            ("Weak reasons to avoid", card("These hurt", [
                "\"I don't know what I want to do yet, so consulting keeps options open.\" (true for many, but lead with the work)",
                "\"I like to travel.\"",
                "\"It's prestigious.\""])),
            ("Follow-ups to expect", card("Be ready for", [
                "\"Tell me about a time you led a team.\" (see <a href=\"/guides/behavioral-interview-questions-finance/\">behavioral questions</a>)",
                "\"Why not investment banking?\"",
                "A case right after, often with <a href=\"/guides/market-sizing-questions/\">market sizing</a> or a <a href=\"/guides/profitability-case-interview/\">profitability case</a>."])),
        ],
        faqs=[
            ("How long should my why consulting answer be?", "About 45 to 60 seconds. Interviewers want a clear reason and one example, then they'll move to the case."),
            ("Should I mention exit opportunities?", "Not as your main reason. Focus on the work itself and what you want to learn."),
            ("How do I answer why this firm if firms seem similar?", "Use specifics: a practice area, an industry focus, how projects are staffed, or a real conversation with someone there."),
        ],
        related=["consulting-case-interview", "profitability-case-interview", "market-sizing-questions", "investment-banking-vs-consulting", "behavioral-interview-questions-finance", "tell-me-about-yourself-finance", "questions-to-ask-interviewer-finance"],
    ),
    dict(
        slug="profitability-case-interview",
        parent="consulting-case-interview",
        h1="Profitability case interview: framework and worked example",
        title="Profitability Case Interview: Framework + Example | M&A Prep",
        desc="How to solve a profitability case: the revenue and cost framework, the questions to ask, and a fully worked example with numbers you can follow step by step.",
        short="A profitability case asks why profits fell, or how to raise them. Break profit into revenue (price × volume) and costs (fixed and variable), find which piece changed, dig into why, then recommend fixes. Do the math out loud and always end with a clear recommendation.",
        lede=["Profitability is one of the most common case types in <a href=\"/guides/consulting-case-interview/\">consulting interviews</a>. Learn this framework and you have a structure for many other cases too.",
              "The case below is made up for practice."],
        sections=[
            ("The framework", tbl(["Branch", "Breaks into", "Questions to ask"], [
                ["Revenue", "Price × units sold", "Did prices change? Did volume change? Which products or customers?"],
                ["Variable costs", "Cost per unit × units", "Did input costs, labor or shipping per unit go up?"],
                ["Fixed costs", "Rent, salaries, overhead", "Did any big fixed cost change?"]])
             + "<p>Profit = revenue − variable costs − fixed costs. Find which branch moved, then go one level deeper on that branch only.</p>"),
            ("Worked case: \"Our profits fell 42%\"", "<p>A snack company's profit fell from $20M to $11.6M in a year. Revenue went up. The interviewer gives you this data when you ask:</p>"
             + tbl(["", "Last year", "This year"], [["Units sold", "10.0M", "10.4M"], ["Price per unit", "$10", "$10"], ["Variable cost per unit", "$5", "$6"], ["Fixed costs", "$30M", "$30M"]])
             + tbl(["Step", "Math", "Result"], [["Revenue", "10.4M × $10", "$104M (up from $100M)"], ["Variable costs", "10.4M × $6", "$62.4M (up from $50M)"],
                                              ["Fixed costs", "flat", "$30M"], ["Profit", "$104M − $62.4M − $30M", "$11.6M (down from $20M)"],
                                              ["Driver", "Variable cost +$12.4M vs. revenue +$4M", "Cost per unit"]])),
            ("Digging into the driver", card("Next questions to ask", [
                "Which parts of the $1 increase per unit grew: ingredients, packaging, labor or shipping?",
                "Did it hit every product, or only some?",
                "Did competitors face the same cost increase? (If yes, there may be room to raise prices.)"])),
            ("The recommendation", script_block("Close the case like this", "\"Profit fell because variable cost per unit rose 20%, from $5 to $6, while prices stayed flat. I'd recommend three things: renegotiate or switch the supplier behind the biggest cost increase, test a small price increase on the best-selling products, and review whether smaller pack sizes can protect margins. Next steps would be confirming which input drove the increase and checking how customers react to a price change.\"")),
            ("Common mistakes", card("Avoid these", [
                "Jumping to ideas before finding what actually changed.",
                "Digging into every branch instead of the one that moved.",
                "Doing math silently. Say each step so the interviewer can follow.",
                "Ending without a clear recommendation and next steps."])),
        ],
        faqs=[
            ("What is the profitability framework?", "Profit = revenue − costs. Revenue splits into price and volume; costs split into fixed and variable. You find which piece changed, then dig into why."),
            ("How long does a profitability case take?", "Most cases run about 20 to 30 minutes of a typical interview, including the structure, math and recommendation."),
            ("Can I use the same framework for every case?", "It's a strong start for profit questions, but adapt it to the problem. Interviewers like structures built for the specific case."),
        ],
        related=["consulting-case-interview", "market-sizing-questions", "why-consulting-answer", "investment-banking-vs-consulting", "mental-math-finance-interviews", "brain-teasers-finance-interviews", "behavioral-interview-questions-finance"],
    ),
    # ---------------- Restructuring
    dict(
        slug="why-restructuring-answer",
        parent="restructuring-interview-questions",
        h1="\"Why restructuring?\" How to answer (with examples)",
        title="Why Restructuring? Interview Answer + Examples | M&A Prep",
        desc="How to answer \"Why restructuring?\" in a banking interview: what interviewers look for, a 3-part answer, sample answers and the follow-up questions to expect.",
        short="Restructuring bankers advise companies that can't pay their debts, or their lenders. A strong answer shows you're drawn to complex, high-stakes situations, understand the basics of how distressed deals work, and can name what makes this team's work interesting. Know the capital structure basics cold.",
        lede=["Restructuring (RX) groups are smaller and more technical than most banking groups (see <a href=\"/guides/what-is-restructuring-investment-banking/\">what is restructuring</a>). Interviewers want to know you chose it on purpose.",
              "Here's a structure, an example and the follow-ups."],
        sections=[
            ("What makes RX different", tbl(["", "M&amp;A", "Restructuring"], [
                ["Client situation", "Healthy company buying or selling", "Company that can't pay its debts, or its creditors"],
                ["Key question", "What is the company worth to a buyer?", "Who gets what when there isn't enough value for everyone?"],
                ["Core skills", "Valuation, deal process", "Valuation, debt terms, bankruptcy process, negotiation"]])),
            ("The 3-part answer", tbl(["Part", "What to cover"], [
                ["1. The situations", "What draws you: complex problems, high stakes, many parties negotiating."],
                ["2. The proof", "Something you learned or followed: a public bankruptcy case, a class, how debt terms work."],
                ["3. The team", "Why this group: debtor or creditor side, industries, or what you heard from people there."]])),
            ("Sample answer", script_block("Undergrad", "\"I got interested in restructuring in my corporate finance class, when we studied a retailer's bankruptcy. What stood out was that the hard part wasn't the valuation, it was working out who gets paid and how much when there isn't enough to go around. That mix of finance, legal detail and negotiation is what I want to learn. When I spoke with an analyst in your group, she said juniors get close to the capital structure work early, which is exactly why I'm applying here.\"")
             + "<p>Only cite cases, classes and conversations you actually had.</p>"),
            ("Know these basics before the interview", card("Expect questions on", [
                "The capital structure: secured debt, unsecured debt, subordinated debt, equity, and who gets paid first.",
                "Chapter 11 (reorganize) vs. Chapter 7 (liquidate) in the US.",
                "What a <a href=\"/guides/bankruptcy-recovery-waterfall/\">recovery waterfall</a> and a fulcrum security are.",
                "Why a company might restructure out of court instead of filing."])),
            ("Follow-ups to expect", card("Be ready for", [
                "\"Walk me through how a company ends up in bankruptcy.\"",
                "\"Would you rather advise the company or the creditors?\"",
                "\"How does a company's value change in distress?\" (see <a href=\"/guides/enterprise-value-vs-equity-value/\">EV vs equity value</a>)",
                "Standard technicals (see <a href=\"/guides/restructuring-interview-questions/\">RX interview questions</a>)."])),
        ],
        faqs=[
            ("Is restructuring harder to get into than other banking groups?", "RX groups are smaller and more technical, so interviews go deeper on debt and bankruptcy. Showing real knowledge of the basics helps a lot."),
            ("Do I need to know bankruptcy law?", "Not as a lawyer would, but you should know the basics: Chapter 11 vs. Chapter 7, the order creditors get paid, and what a fulcrum security is."),
            ("What's the difference between debtor-side and creditor-side RX?", "Debtor-side bankers advise the struggling company; creditor-side bankers advise lenders or bondholders. Some groups do mostly one side."),
        ],
        related=["restructuring-interview-questions", "what-is-restructuring-investment-banking", "bankruptcy-recovery-waterfall", "enterprise-value-vs-equity-value", "investment-banking-groups-explained", "why-investment-banking-answer", "tell-me-about-yourself-finance"],
    ),
    dict(
        slug="bankruptcy-recovery-waterfall",
        parent="restructuring-interview-questions",
        h1="Bankruptcy recovery waterfall: who gets paid, with an example",
        title="Recovery Waterfall & Fulcrum Security, Explained | M&A Prep",
        desc="How a bankruptcy recovery waterfall works: the order creditors are paid, how to find the fulcrum security, Chapter 11 vs. Chapter 7, and a worked example.",
        short="In bankruptcy, value is paid out in order of seniority: secured debt first, then unsecured debt, then subordinated debt, then equity. Each class is paid in full before the next gets anything. The fulcrum security is the first class that only gets partly paid; it usually ends up owning the reorganized company.",
        lede=["The waterfall is the core idea behind <a href=\"/guides/restructuring-interview-questions/\">restructuring interview questions</a>. Once you can run one by hand, most RX technicals make sense.",
              "The example uses illustrative numbers and a simplified order. Real cases add details like administrative claims and negotiated settlements."],
        sections=[
            ("Chapter 11 vs. Chapter 7", tbl(["", "Chapter 11", "Chapter 7"], [
                ["Goal", "Reorganize and keep operating", "Shut down and sell assets"],
                ["Who runs the company", "Usually existing management, under court oversight", "A trustee sells the assets"],
                ["Creditors receive", "Cash, new debt and/or equity in the reorganized company", "Cash from asset sales"]])),
            ("The order of payment", tbl(["Rank", "Class", "Notes"], [
                ["First", "Secured debt", "Backed by specific assets, like a bank loan"],
                ["Then", "Senior unsecured debt", "Bonds without collateral"],
                ["Then", "Subordinated debt", "Contractually paid after senior debt"],
                ["Last", "Equity", "Usually gets little or nothing in a bankruptcy"]])
             + "<p>This is the absolute priority rule: each class is paid in full before the next class gets anything, unless creditors agree otherwise in a settlement.</p>"),
            ("Worked example", "<p>A company in Chapter 11 is worth $500M as a reorganized business. Its claims:</p>"
             + tbl(["Class", "Claim", "Value left before", "Paid", "Recovery"], [
                ["Secured bank debt", "$300M", "$500M", "$300M", "100%"],
                ["Senior notes", "$250M", "$200M", "$200M", "80%"],
                ["Subordinated notes", "$100M", "$0", "$0", "0%"],
                ["Equity", "—", "$0", "$0", "0%"]])
             + "<p>The senior notes are the <b>fulcrum security</b>: the first class that isn't paid in full. In a reorganization they would usually receive most of the new equity, so the old noteholders become the new owners.</p>"),
            ("Practice", problem("Change the value", "Same claims, but the company is worth $620M instead of $500M. What does each class recover, and what is the fulcrum security?",
                                 [("Secured", "$300M of $300M", "100%"), ("Senior notes", "$250M of $250M", "100%"), ("Sub notes", "$70M of $100M", "70%"), ("Equity", "$0", "0%")],
                                 "Now the subordinated notes are the fulcrum security: they're the first class only partly paid ($70M of $100M).")),
            ("How to say it in an interview", script_block("If asked \"What's a fulcrum security?\"", "\"It's the most senior class of claims that doesn't get paid in full in a restructuring. Everyone above it is covered, everyone below it gets nothing, so it's the class that usually takes control of the company. You find it by running value down the waterfall in order of priority.\"")),
        ],
        faqs=[
            ("What is the absolute priority rule?", "In bankruptcy, each class of claims must be paid in full before a more junior class receives anything, unless the creditors agree to a different split."),
            ("What is a fulcrum security?", "The most senior class of debt that doesn't get fully repaid. It usually receives equity in the reorganized company."),
            ("Do shareholders get anything in bankruptcy?", "Often nothing, because they're paid last. Sometimes they receive a small amount as part of a negotiated deal."),
        ],
        related=["restructuring-interview-questions", "what-is-restructuring-investment-banking", "why-restructuring-answer", "enterprise-value-vs-equity-value", "what-is-an-lbo", "bond-math-interview-questions", "dividend-recap-explained"],
    ),
]


# ---------------------------------------------------------------- page assembly
def load_template():
    s = TEMPLATE.read_text(encoding="utf-8")
    style_start = s.index('<meta name="theme-color"')
    style_end = s.index('</style>', s.index('<style id="color-pop">')) + len('</style>')
    css = s[style_start:style_end]
    css = re.sub(r'<script type="application/ld\+json">.*?</script>', "", css, flags=re.S)
    css = re.sub(r'<style id="calc-css">.*?</style>', "", css, flags=re.S)
    return css


def titles():
    out = {}
    for d in G.iterdir():
        f = d / "index.html"
        if f.exists():
            m = re.search(r"<h1>(.*?)</h1>", f.read_text(encoding="utf-8"), re.S)
            if m:
                out[d.name] = re.sub(r"<[^>]+>", "", m.group(1))
    for g in GUIDES:
        out[g["slug"]] = g["h1"]
    return out


def build(g, css, T):
    url = f"{SITE}/guides/{g['slug']}/"
    og = f"{SITE}/img/og/{g['slug']}.jpg"
    y, m, d = map(int, DATE.split("-"))
    nice = f"{MON[m - 1]} {d}, {y}"
    ttl, desc, h1 = e(g["title"]), e(g["desc"]), g["h1"]
    h1t = re.sub(r"<[^>]+>", "", h1)
    assert len(g["desc"]) <= 160, (g["slug"], len(g["desc"]))
    art = {"@context": "https://schema.org", "@type": "Article", "headline": h1t, "description": g["desc"],
           "datePublished": DATE, "dateModified": DATE, "mainEntityOfPage": url,
           "publisher": {"@type": "Organization", "name": "M&A Prep", "url": SITE, "logo": {"@type": "ImageObject", "url": f"{SITE}/favicon-512.png", "width": 512, "height": 512}},
           "author": {"@type": "Organization", "name": "M&A Prep", "url": f"{SITE}/"}, "image": og}
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "M&A Prep", "item": f"{SITE}/"},
        {"@type": "ListItem", "position": 2, "name": "Guides", "item": f"{SITE}/guides/"},
        {"@type": "ListItem", "position": 3, "name": h1t, "item": url}]}
    strip = lambda t: re.sub(r"<[^>]+>", "", t)
    faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in g["faqs"]]}
    ld = lambda o: f'<script type="application/ld+json">{json.dumps(o, ensure_ascii=False)}</script>'
    head = (f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n'
            f'<title>{ttl}</title><meta property="og:image" content="{og}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
            f'<meta property="og:image:alt" content="{e(h1t)}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{og}">'
            '<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png">'
            '<link rel="manifest" href="/manifest.webmanifest"><meta name="robots" content="max-image-preview:large"><link rel="alternate" type="application/rss+xml" title="M&amp;A Prep guides" href="/feed.xml">'
            f'<meta name="description" content="{desc}"><link rel="canonical" href="{url}">\n'
            f'<meta property="og:title" content="{ttl}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{url}"><meta property="og:type" content="article"><meta property="og:site_name" content="M&amp;A Prep">\n'
            f'{css}{ld(art)}{ld(crumbs)}{ld(faq)}\n</head><body>\n')
    parent = g["parent"]
    body = ['<header class="top"><div class="wrap"><a class="brand" href="/">M<span>&amp;</span>A</a><a class="topcta" href="/">Start training</a></div></header>',
            f'<main class="wrap"><p class="crumb"><a href="/">M&amp;A Prep</a> › <a href="/guides/">Guides</a></p><h1>{h1}</h1>'
            f'<p class="upd" style="margin:-6px 0 14px;font-size:13px;color:#4A5672">Updated <time datetime="{DATE}">{nice}</time> · Written and reviewed by <a href="/about/">the M&amp;A Prep team</a></p>'
            f'<div class="lede">{"".join(f"<p>{p}</p>" for p in g["lede"])}</div>'
            f'<div class="card ans-top" style="border-left:4px solid #2448D8;margin:0 0 22px"><h3 style="margin:0 0 6px">Short answer</h3><p style="margin:0">{g["short"]}</p></div>']
    for h, content in g["sections"]:
        body.append(f'<h2 id="{slugify(h)}">{h}</h2>{content}')
    body.append('<h2 id="common-questions">Common questions</h2>' + "".join(
        f'<details><summary>{e(q)}</summary><div class="ans">{a}</div></details>' for q, a in g["faqs"]))
    body.append(f'<p style="margin:22px 0 0">Start with the main guide: <a href="/guides/{parent}/">{e(T[parent])}</a>.</p>')
    body.append('<div class="cta"><p>Practice these questions with instant feedback, free.</p><a href="/">Start training</a></div>')
    rel = "".join(f'<li><a href="/guides/{s}/">{e(T[s])}</a></li>' for s in g["related"] if s in T)
    body.append(f'<h2>More free guides</h2><ul class="more">{rel}</ul></main>')
    foot = ('<footer><div class="wrap"><a href="/">mnaprep</a> (M&amp;A Prep) is a free, game-style way to train for investment banking, private equity, hedge fund, restructuring and consulting interviews. <a href="/">Start training</a>.</div></footer>\n'
            '<script src="/js/hit.js" defer></script><script src="/js/grow.js" defer></script>\n<script src="/js/email.js" defer></script>\n</body></html>\n' + MARK + '\n')
    return head + "\n".join(body) + "\n" + foot


# ---------------------------------------------------------------- wiring into the site
def link_parents(T):
    """Put each child at the front of its parent's (and siblings') More free guides list."""
    n = 0
    kids = {}
    for g in GUIDES:
        kids.setdefault(g["parent"], []).append(g["slug"])
    for parent, slugs in kids.items():
        f = G / parent / "index.html"
        s = f.read_text(encoding="utf-8")
        add = "".join(f'<li><a href="/guides/{k}/">{e(T[k])}</a></li>' for k in slugs if f'href="/guides/{k}/"' not in s.split('<ul class="more">')[-1])
        if add and '<ul class="more">' in s:
            i = s.rindex('<ul class="more">') + len('<ul class="more">')
            s = s[:i] + add + s[i:]
            f.write_text(s, encoding="utf-8")
            n += 1
    return n


def wire_index(T):
    f = G / "index.html"
    s = f.read_text(encoding="utf-8")
    n = 0
    for g in GUIDES:
        if f'href="/guides/{g["slug"]}/"' in s:
            continue
        anchor = f'<a href="/guides/{g["parent"]}/">'
        i = s.index(anchor)
        end = s.index("</div>", i) + len("</div>")
        cardh = (f'<div class="card"><h3><a href="/guides/{g["slug"]}/">{e(T[g["slug"]])}</a></h3>'
                 f'<p style="margin:0;color:var(--ink-2);font-size:15px">{e(g["desc"])}</p></div>')
        s = s[:end] + cardh + s[end:]
        n += 1
    f.write_text(s, encoding="utf-8")
    return n


def wire_sitemap():
    f = ROOT / "sitemap.xml"
    s = f.read_text(encoding="utf-8")
    rows = "".join(f'  <url><loc>{SITE}/guides/{g["slug"]}/</loc><lastmod>{DATE}</lastmod><changefreq>monthly</changefreq><priority>0.8</priority></url>\n'
                   for g in GUIDES if f'/guides/{g["slug"]}/<' not in s)
    if rows:
        s = s.replace("</urlset>", rows + "</urlset>")
        f.write_text(s, encoding="utf-8")
    return rows.count("<url>")


def wire_feed(T):
    f = ROOT / "feed.xml"
    s = f.read_text(encoding="utf-8")
    y, m, d = map(int, DATE.split("-"))
    pub = datetime.date(y, m, d).strftime("%a, %d %b %Y") + " 12:00:00 +0000"
    items = "".join(f'<item><title>{e(T[g["slug"]])}</title><link>{SITE}/guides/{g["slug"]}/</link><guid>{SITE}/guides/{g["slug"]}/</guid>'
                    f'<pubDate>{pub}</pubDate><description>{e(g["desc"])}</description></item>'
                    for g in GUIDES if f'/guides/{g["slug"]}/</link>' not in s)
    if items:
        i = s.index("<item>")
        s = s[:i] + items + s[i:]
        f.write_text(s, encoding="utf-8")
    return items.count("<item>")


def main():
    css = load_template()
    T = titles()
    for g in GUIDES:
        for r in g["related"] + [g["parent"]]:
            assert r in T, f"{g['slug']}: unknown related guide {r}"
        d = G / g["slug"]
        f = d / "index.html"
        if f.exists() and MARK not in f.read_text(encoding="utf-8"):
            raise SystemExit(f"{g['slug']} already exists and was not made by this script; pick another slug")
        d.mkdir(exist_ok=True)
        (d / "index.html").write_text(build(g, css, T), encoding="utf-8")
    import subprocess
    subprocess.run([sys.executable, str(ROOT / "tools" / "guides_hub.py")], check=True)  # /guides/ hub lists every guide by path
    print(f"built {len(GUIDES)} guides; parents linked {link_parents(T)}; "
          f"sitemap rows {wire_sitemap()}; feed items {wire_feed(T)}")


if __name__ == "__main__":
    main()

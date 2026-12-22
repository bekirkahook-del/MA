#!/usr/bin/env python3
"""Link older guides that already get visits to the internship and search fund guides (Dec 22, 2026).

Adds one short in-text line above "Common questions" (or above "More free guides") on each page in LINKS.
Safe to rerun: the old line is replaced, never doubled. Run after career_build.py.
"""
import html, pathlib, re

G = pathlib.Path(__file__).resolve().parents[1]
A = lambda s, t: f'<a href="/guides/{s}/">{t}</a>'
BANKS = {"goldman-sachs": "Goldman Sachs", "jpmorgan": "JPMorgan", "morgan-stanley": "Morgan Stanley", "bank-of-america": "Bank of America", "citi": "Citi",
         "wells-fargo": "Wells Fargo", "evercore": "Evercore", "lazard": "Lazard", "jefferies": "Jefferies"}
LINKS = {f"{k}-investment-banking-interview": f"Not at the interview yet? See the {A(k + '-internship', f'{n} internship guide')} for dates, pay and what each class year can apply to."
         for k, n in BANKS.items()}
LINKS |= {
    "finance-internships-for-freshmen": f"Older now? Read {A('sophomore-finance-internships', 'sophomore finance internships')} or {A('junior-year-finance-internships', 'junior year finance internships')}. Not sure which job fits? {A('finance-internships', 'Compare every type of finance internship')}.",
    "investment-banking-internship-salary": f"Pay for other seats, from hedge funds to FP&amp;A, is on the {A('finance-internships', 'finance internships')} page. Already have the offer? Learn {A('how-to-get-a-return-offer', 'how to get a return offer')}.",
    "investment-banking-recruiting-timeline": f"Missed a window? {A('junior-year-finance-internships', 'Juniors: seats still open for this summer')}. {A('full-time-investment-banking-recruiting', 'Seniors: how full-time recruiting works')}.",
    "investment-banking-recruiting-sophomore-year": f"For programs and dates by firm, see {A('sophomore-finance-internships', 'sophomore finance internships')} and the {A('investment-banking-internship', 'investment banking internship guide')}.",
    "investment-banking-for-high-school-students": f"Looking for something to do this summer? See {A('high-school-finance-internships', 'finance internships for high school students')}.",
    "how-to-get-into-investment-banking": f"The usual door is the {A('investment-banking-internship', 'summer internship')}. No internship yet? Read {A('no-internship-junior-year-finance', 'what to do if junior year is slipping away')}.",
    "investment-banking-resume": f"Little or no experience? See the {A('finance-internship-resume', 'finance internship resume guide')}, sorted by age.",
    "non-target-investment-banking": f"One route few students use: a {A('search-fund-internship', 'search fund internship')}. Small team, real deals, far fewer applicants.",
    "cold-email-investment-banking": f"Cold email works best where few people send it. Try {A('search-fund-internship', 'search funds')} and {A('family-office-internship', 'family offices')}.",
    "private-equity-recruiting-timeline": f"Still in college? See the {A('private-equity-internship', 'private equity internship guide')}. Want to run a company, not just own it? Read {A('what-is-a-search-fund', 'what a search fund is')}.",
    "private-equity-vs-venture-capital": f"Students can test either one: {A('private-equity-internship', 'private equity internships')} and {A('venture-capital-internship', 'venture capital internships')}. There is also a third way in: {A('search-fund-vs-private-equity', 'search funds')}.",
    "private-equity-salary": f"Compare that with {A('search-fund-salary', 'what search fund CEOs earn')}.",
    "what-is-an-lbo": f"The smallest LBOs are done by one person with bank debt. See {A('search-fund-economics', 'search fund economics')}.",
    "irr-moic-cheat-sheet": f"To see IRR decide a real paycheck, try the {A('search-fund-economics', 'searcher payout calculator')}.",
    "what-is-a-hedge-fund": f"Want in as a student? See the {A('hedge-fund-internship', 'hedge fund internship guide')}.",
    "sales-and-trading-interview-questions": f"Applying now? See the {A('sales-and-trading-internship', 'sales and trading internship guide')}.",
    "equity-research-interview-questions": f"Applying now? See the {A('equity-research-internship', 'equity research internship guide')}.",
    "consulting-case-interview": f"Applying now? See the {A('consulting-internship', 'consulting internship guide')}, plus {A('mckinsey-internship', 'McKinsey')}, {A('bcg-internship', 'BCG')} and {A('bain-internship', 'Bain')}.",
    "what-is-restructuring-investment-banking": f"Students can start here: {A('restructuring-internship', 'restructuring internships')}.",
    "corporate-finance-vs-investment-banking": f"Many corporate finance seats hire later than banks. See {A('corporate-finance-internship', 'corporate finance internships')} and {A('finance-rotational-programs', 'finance rotational programs')}.",
    "corporate-banking-vs-investment-banking": f"See {A('corporate-banking-internship', 'corporate banking internships')} for pay, dates and how to get one.",
}
BLOCK = re.compile(r'<p class="careerlink"[^>]*>.*?</p>\n?', re.S)

n = 0
for slug, line in LINKS.items():
    for t in re.findall(r'/guides/([a-z0-9-]+)/', line):
        assert (G / t / "index.html").exists(), (slug, "links to missing guide", t)
    f = G / slug / "index.html"
    old = f.read_text(encoding="utf-8")
    s = BLOCK.sub("", old)
    m = re.search(r'<h2 id="common-questions"', s) or re.search(r"<h2>More free guides</h2>", s)
    assert m, slug
    s = s[:m.start()] + f'<p class="careerlink">{line}</p>\n' + s[m.start():]
    if s != old:
        f.write_text(s, encoding="utf-8")
        n += 1
print(f"career links: {n} pages changed of {len(LINKS)}")

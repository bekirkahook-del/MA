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
    "private-equity-vs-venture-capital": f"Students can test either one: {A('private-equity-internship', 'private equity internships')} and {A('venture-capital-internship', 'venture capital internships')}. Prefer buildings? See {A('real-estate-private-equity-internship', 'real estate private equity internships')}. There is also a third way in: {A('search-fund-vs-private-equity', 'search funds')}.",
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
# every firm guide gets links from the type pages its readers come from (only pages that exist)
N = {"jpmorgan": "JPMorgan", "pjt-partners": "PJT Partners", "perella-weinberg": "Perella Weinberg", "rbc": "RBC", "ubs": "UBS", "de-shaw": "D. E. Shaw", "imc": "IMC", "kkr": "KKR",
     "pimco": "PIMCO", "t-rowe-price": "T. Rowe Price", "pwc": "PwC", "ey": "EY", "kpmg": "KPMG", "rsm": "RSM", "bdo": "BDO", "lek": "L.E.K.", "pnc": "PNC", "us-bank": "U.S. Bank",
     "alvarez-and-marsal": "Alvarez and Marsal", "houlihan-lokey": "Houlihan Lokey", "blackrock": "BlackRock", "bank-of-america": "Bank of America", "mckinsey": "McKinsey", "bcg": "BCG", "federal-reserve": "Federal Reserve"}
FIRMS = {
    "investment-banking-internship": "houlihan-lokey moelis pjt-partners centerview perella-weinberg guggenheim william-blair rbc ubs barclays deutsche-bank baird raymond-james piper-sandler",
    "restructuring-internship": "houlihan-lokey pjt-partners moelis perella-weinberg guggenheim lazard evercore alvarez-and-marsal",
    "sophomore-finance-internships": "goldman-sachs jpmorgan centerview moelis guggenheim bridgewater bain-capital ares blue-owl",
    "private-equity-internship": "blackstone kkr apollo bain-capital carlyle ares blue-owl",
    "hedge-fund-internship": "citadel point72 bridgewater de-shaw two-sigma",
    "quant-internship": "jane-street de-shaw two-sigma hudson-river-trading optiver susquehanna imc",
    "sales-and-trading-internship": "goldman-sachs jpmorgan jane-street optiver susquehanna imc rbc barclays bloomberg",
    "asset-management-internship": "blackrock fidelity vanguard t-rowe-price pimco state-street northern-trust charles-schwab",
    "wealth-management-internship": "fidelity vanguard charles-schwab northern-trust raymond-james baird",
    "private-credit-internship": "ares blue-owl apollo blackstone carlyle bain-capital",
    "finance-internship-after-graduation": "accenture t-rowe-price pimco vanguard fidelity pnc bloomberg federal-reserve charles-schwab us-bank",
    "corporate-finance-internship": "capital-one american-express bloomberg state-street",
    "corporate-banking-internship": "pnc truist us-bank wells-fargo bank-of-america citi rbc",
    "risk-management-internship": "capital-one state-street federal-reserve truist american-express",
    "consulting-internship": "accenture oliver-wyman lek kearney alvarez-and-marsal grant-thornton rsm bdo",
    "accounting-internship": "deloitte pwc ey kpmg grant-thornton rsm bdo",
    "equity-research-internship": "rbc bloomberg truist ubs william-blair baird",
    "high-school-finance-internships": "federal-reserve",
    "finance-internships": "blackrock vanguard capital-one bridgewater pimco guggenheim hudson-river-trading",
}
for page, firms in FIRMS.items():
    have = [x for x in firms.split() if (G / f"{x}-internship" / "index.html").exists()]
    if have and (G / page / "index.html").exists() and page not in LINKS:
        LINKS[page] = "Guides by firm: " + ", ".join(A(x + "-internship", N.get(x, x.replace("-", " ").title())) for x in have) + "."
MORE = {
    "how-to-get-a-return-offer": ("Before day one", "how-to-prepare-for-investment-banking-internship", "how to prepare for an investment banking internship"),
    "superday-investment-banking": ("Got the offer?", "how-to-prepare-for-investment-banking-internship", "what to learn before the summer starts"),
    "what-do-investment-banking-analysts-do": ("Starting this summer?", "how-to-prepare-for-investment-banking-internship", "how to prepare before day one"),
    "finance-insight-programs": ("Also see", "finance-programs-for-women", "finance programs for women, with dates"),
    "freshman-finance-internships": ("Also see", "finance-programs-for-women", "finance programs for women"),
    "high-school-finance-internships": ("In college next year?", "finance-programs-for-women", "finance programs for women"),
}
for page, (lead, to, text) in MORE.items():
    if (G / page / "index.html").exists() and (G / to / "index.html").exists():
        LINKS[page] = (LINKS[page] + " " if page in LINKS else "") + f"{lead}{'' if lead.endswith('?') else ':'} {A(to, text)}."
if (G / "search-fund-europe" / "index.html").exists():
    LINKS["how-to-start-a-search-fund"] = f"Outside the US? See {A('search-fund-europe', 'search funds in Europe')}."
    LINKS["search-fund-returns"] = f"European funds have their own numbers: {A('search-fund-europe', 'search funds in Europe')}."
LINKS = {k: v for k, v in LINKS.items() if (G / k / "index.html").exists()}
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

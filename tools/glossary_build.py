#!/usr/bin/env python3
"""Build /guides/finance-glossary/: one short, quotable definition per term.

Why: "what is X" is the most common question people ask AI assistants, and a
page of self-contained definitions with stable #anchors is easy to quote and
link to. Each term links to the guide that explains it in full.

Page shell (head, styles, header, footer) comes from the
what-is-investment-banking guide, so the look stays in step with the site.
Rules: one or two sentences, true on its own, no invented numbers.
Safe to rerun. Then: guides_hub.py, guideidx.py, toc.py, seo_boost.py, llms_build.py.
"""
import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SLUG = "finance-glossary"
URL = f"https://mnaprep.com/guides/{SLUG}/"
PUBLISHED, MODIFIED, NICE = "2026-12-23", "2026-12-23", "Dec 23, 2026"
TITLE = "Finance Glossary: Interview Terms in Plain English | M&A Prep"
DESC = "Plain-English definitions of the finance terms that come up in investment banking, private equity and hedge fund interviews, each with a full guide."
H1 = "Finance glossary: interview terms in plain English"
e = lambda s: html.escape(s, quote=True)

# section -> [(term, also known as / "", definition, guide slug)]
TERMS = [
    ("Accounting", [
        ("Income statement", "", "The financial statement that shows a company's revenue, costs and profit over a period of time, such as a quarter or a year.", "accounting-interview-questions"),
        ("Balance sheet", "", "The financial statement that shows what a company owns (assets), what it owes (liabilities) and what is left for shareholders (equity) on one date. Assets always equal liabilities plus equity.", "accounting-interview-questions"),
        ("Cash flow statement", "", "The financial statement that shows how cash moved in and out of a company over a period, split into operating, investing and financing activities.", "accounting-interview-questions"),
        ("EBIT", "Earnings before interest and taxes", "Profit before interest and taxes are taken out. It is often close to operating income, but it can also include items below the operating line.", "what-is-ebitda"),
        ("EBITDA", "Earnings before interest, taxes, depreciation and amortization", "Net income with interest, taxes, depreciation and amortization added back. It is used to compare core profit across companies, but it is not cash flow because it ignores capital spending and working capital.", "what-is-ebitda"),
        ("Adjusted EBITDA", "", "EBITDA after a company also adds back items it calls one-time or non-cash, such as restructuring costs. Check each add-back, because they usually raise the number.", "what-is-ebitda"),
        ("Depreciation and amortization", "D&A", "The yearly expense for using up long-lived assets: depreciation for physical ones like equipment, amortization for intangible ones like patents. It lowers profit but is not a cash payment.", "accounting-interview-questions"),
        ("Capital expenditures", "CapEx", "Money a company spends to buy or improve long-lived assets such as buildings and equipment.", "free-cash-flow-explained"),
        ("Net working capital", "NWC", "Current assets minus current liabilities. In deals and DCFs it usually leaves out cash and debt, so it shows the money tied up in running the business day to day.", "net-working-capital-explained"),
        ("Goodwill", "", "The part of an acquisition price above the fair value of the target's identifiable net assets. It sits on the buyer's balance sheet as an intangible asset.", "pro-forma-balance-sheet"),
    ]),
    ("Valuation", [
        ("Enterprise value", "EV", "The value of a company's core business to everyone who funds it: equity value plus debt, preferred stock and noncontrolling interest, minus cash.", "enterprise-value-vs-equity-value"),
        ("Equity value", "Market capitalization, for a public company", "What the shareholders' stake is worth: share price times diluted shares.", "enterprise-value-vs-equity-value"),
        ("Net debt", "", "A company's total debt minus its cash. Subtract it from enterprise value on the way to equity value.", "enterprise-value-vs-equity-value"),
        ("Diluted shares", "", "The share count after including shares that options, warrants and convertible securities could create.", "enterprise-value-vs-equity-value"),
        ("Discounted cash flow", "DCF", "A valuation method that forecasts a company's future free cash flow and discounts it back to what it is worth today.", "dcf-interview-questions"),
        ("Free cash flow", "FCF", "The cash a business has left after paying to run and maintain itself. Unlevered free cash flow is before debt payments; levered free cash flow is after them.", "free-cash-flow-explained"),
        ("Weighted average cost of capital", "WACC", "The average return a company's lenders and shareholders require, weighted by how much of each the company uses. It is the discount rate for unlevered free cash flow.", "wacc-explained"),
        ("Cost of equity", "", "The return shareholders require for owning a stock. The usual estimate (CAPM) is the risk-free rate plus beta times the equity risk premium.", "wacc-explained"),
        ("Beta", "", "A measure of how much a stock tends to move with the overall market. A beta of 1 moves with the market; above 1 moves more.", "wacc-explained"),
        ("Terminal value", "", "The value in a DCF of all the years after the forecast ends, estimated with a perpetual growth rate or an exit multiple.", "terminal-value-dcf"),
        ("Valuation multiple", "", "A company's value divided by one of its numbers, such as EV/EBITDA or price/earnings. It lets you compare companies of different sizes.", "valuation-multiples"),
        ("EV/EBITDA", "", "Enterprise value divided by EBITDA. It is popular because both parts are before interest, so companies with different debt levels can be compared.", "valuation-multiples"),
        ("P/E ratio", "Price-to-earnings ratio", "Share price divided by earnings per share. Unlike EV/EBITDA, it is affected by how much debt a company has.", "valuation-multiples"),
        ("Comparable company analysis", "Trading comps", "Valuing a company from the multiples that similar public companies trade at today.", "valuation-methods-explained"),
        ("Precedent transactions", "Deal comps", "Valuing a company from the multiples buyers paid for similar companies in past deals. These often include a premium for control.", "valuation-methods-explained"),
        ("Dividend discount model", "DDM", "A model that values a stock as today's value of all the dividends it is expected to pay.", "dividend-discount-model"),
    ]),
    ("Mergers and acquisitions", [
        ("Mergers and acquisitions", "M&A", "The buying, selling and combining of companies.", "what-is-mergers-and-acquisitions"),
        ("Accretion and dilution", "", "Whether a deal raises (accretive) or lowers (dilutive) the buyer's earnings per share.", "merger-model-accretion-dilution"),
        ("Synergies", "", "Extra profit two companies expect from combining, through lower costs or higher sales.", "merger-model-accretion-dilution"),
        ("Pro forma", "", "Numbers that show what a company would look like as if a deal had already happened.", "pro-forma-balance-sheet"),
        ("Pitch book", "", "The presentation bankers use to win a client or suggest a deal, usually covering the bank, the market, a valuation and options.", "what-is-a-pitch-book"),
        ("Initial public offering", "IPO", "The first time a company sells its shares to the public.", "ipo-valuation-explained"),
    ]),
    ("Private equity and LBOs", [
        ("Private equity", "PE", "Investing in companies outside the public stock market, often by buying control, improving the business and selling it years later.", "what-is-private-equity"),
        ("Leveraged buyout", "LBO", "Buying a company with a large share of borrowed money, which the company's own cash flow then helps repay.", "what-is-an-lbo"),
        ("Paper LBO", "", "A simplified LBO worked out by hand in an interview, using round numbers to reach a money multiple and a return.", "paper-lbo-practice-problems"),
        ("Sources and uses", "", "A table that shows where the money for a deal comes from (sources) and what it pays for (uses). The two totals must match.", "lbo-interview-questions"),
        ("Multiple on invested capital", "MOIC", "Money returned divided by money invested. Turning $40M into $100M is a 2.5x MOIC, no matter how long it took.", "irr-moic-cheat-sheet"),
        ("Internal rate of return", "IRR", "The yearly return on an investment, taking into account when the cash went in and came out. The same MOIC means a higher IRR if it happens faster.", "irr-moic-cheat-sheet"),
        ("Dividend recapitalization", "Dividend recap", "When a company borrows money to pay its owners a dividend. It raises IRR by returning cash earlier, but adds debt.", "dividend-recap-explained"),
        ("Limited partners and general partners", "LPs and GPs", "In an investment fund, limited partners (such as pension funds) supply most of the money and general partners run the fund and pick the investments.", "what-is-private-equity"),
        ("Carried interest", "Carry", "The share of a fund's profits paid to its managers.", "what-is-private-equity"),
        ("Venture capital", "VC", "Investing in young companies with high growth potential, usually for a minority stake.", "private-equity-vs-venture-capital"),
    ]),
    ("Restructuring", [
        ("Restructuring", "RX", "Changing a struggling company's debts or operations so it can survive, or so creditors recover as much as possible.", "what-is-restructuring-investment-banking"),
        ("Chapter 11", "", "The part of US bankruptcy law that lets a company keep operating while it reorganizes its debts under court supervision.", "what-is-restructuring-investment-banking"),
        ("Chapter 7", "", "The part of US bankruptcy law in which a company stops operating and a trustee sells its assets to pay creditors.", "what-is-restructuring-investment-banking"),
        ("Absolute priority rule", "", "The bankruptcy principle that a senior class of claims is paid in full before a junior class gets anything, unless creditors agree otherwise.", "bankruptcy-recovery-waterfall"),
        ("Fulcrum security", "", "The class of debt where a bankrupt company's value runs out, so it is only partly covered. Its holders often end up owning the reorganized company.", "bankruptcy-recovery-waterfall"),
    ]),
    ("Markets and hedge funds", [
        ("Hedge fund", "", "A private investment fund for wealthy individuals and institutions that can use borrowing, short selling and other flexible strategies.", "what-is-a-hedge-fund"),
        ("Long/short equity", "", "A hedge fund strategy that buys stocks expected to rise and shorts stocks expected to fall.", "long-short-equity-explained"),
        ("Short selling", "", "Selling borrowed shares in the hope of buying them back cheaper. If the price rises instead, the loss has no fixed limit.", "long-short-equity-explained"),
        ("Stock pitch", "", "A short argument for buying or shorting a stock, with a reason it is mispriced, a valuation, catalysts and risks.", "how-to-pitch-a-stock-interview"),
        ("Duration", "", "A measure of how sensitive a bond's price is to interest rates. With a duration of 7, a one-point rise in rates lowers the price by roughly 7%.", "bond-math-interview-questions"),
        ("Sales and trading", "S&T", "The part of a bank that buys and sells stocks, bonds and other assets for large clients.", "investment-banking-vs-sales-and-trading"),
        ("Equity research", "ER", "The job of studying a group of public companies and publishing opinions on whether to buy, hold or sell their stocks.", "equity-research-interview-questions"),
    ]),
    ("Recruiting", [
        ("Superday", "", "The final round of investment banking recruiting: several back-to-back interviews, usually in one day.", "superday-guide"),
        ("Bulge bracket", "BB", "The largest global investment banks, which offer lending, trading and deal advice under one roof.", "bulge-bracket-vs-elite-boutique"),
        ("Elite boutique", "EB", "A smaller investment bank known mainly for advising on large deals rather than lending or trading.", "bulge-bracket-vs-elite-boutique"),
        ("Coverage group", "", "A bank team that focuses on one industry, such as healthcare or technology. Product groups focus on a type of deal instead.", "investment-banking-groups-explained"),
        ("Target school", "", "A college that banks recruit from heavily, with on-campus events and many alumni. Other schools are called non-targets.", "non-target-investment-banking"),
        ("Coffee chat", "", "A short, informal call or meeting with someone who works where you want to work, used to learn about the job and get known.", "coffee-chat-questions"),
    ]),
]
FAQS = [
    ("What finance terms should I know for an investment banking interview?",
     "Start with the three financial statements, EBITDA, enterprise value, equity value, free cash flow, WACC, DCF, valuation multiples, accretion and dilution, and LBO. Most technical questions are built from these."),
    ("What is the difference between enterprise value and equity value?",
     "Equity value is what the shareholders' stake is worth. Enterprise value is the whole core business to everyone who funds it: equity value plus debt, preferred stock and noncontrolling interest, minus cash."),
    ("What is the difference between IRR and MOIC?",
     "MOIC is how many times you got your money back. IRR is the yearly return, so it also depends on how long it took. A 2.0x MOIC is about a 26% IRR over 3 years but about 15% over 5 years."),
]


def tid(term):
    return re.sub(r"[^a-z0-9]+", "-", term.lower().replace("&", "and")).strip("-")


def main():
    shell = (ROOT / "guides/what-is-investment-banking/index.html").read_text(encoding="utf-8")
    ids, n = set(), 0
    body, nav, defs = [], [], []
    for sec, items in TERMS:
        sid = "terms-" + tid(sec)
        nav.append(f'<li><a href="#{sid}">{e(sec)}</a></li>')
        rows = []
        for term, aka, d, guide in sorted(items, key=lambda t: t[0].lower()):
            i = tid(term)
            assert i not in ids, f"duplicate id {i}"
            assert (ROOT / f"guides/{guide}/index.html").exists(), f"no guide {guide}"
            ids.add(i)
            n += 1
            a = f' <span class="aka">({e(aka)})</span>' if aka else ""
            rows.append(f'<div class="term" id="{i}"><dt><a class="anch" href="#{i}">{e(term)}</a>{a}</dt><dd>{e(d)} <a href="/guides/{guide}/">Full guide</a></dd></div>')
            t = {"@type": "DefinedTerm", "@id": f"{URL}#{i}", "name": term, "description": d, "url": f"{URL}#{i}", "inDefinedTermSet": f"{URL}#terms"}
            if aka:
                t["alternateName"] = aka
            defs.append(t)
        body.append(f'<h2 id="{sid}">{e(sec)}</h2><dl class="gloss">{"".join(rows)}</dl>')
    org = {"@type": "Organization", "name": "M&A Prep", "url": "https://mnaprep.com/"}
    ld = [
        {"@context": "https://schema.org", "@type": "Article", "headline": H1, "description": DESC, "mainEntityOfPage": URL,
         "datePublished": PUBLISHED, "dateModified": MODIFIED, "author": org},
        {"@context": "https://schema.org", "@type": "DefinedTermSet", "@id": f"{URL}#terms", "name": "M&A Prep finance glossary", "url": URL,
         "publisher": org, "hasDefinedTerm": defs},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQS]},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "M&A Prep", "item": "https://mnaprep.com/"},
            {"@type": "ListItem", "position": 2, "name": "Guides", "item": "https://mnaprep.com/guides/"},
            {"@type": "ListItem", "position": 3, "name": "Finance glossary", "item": URL}]},
    ]
    lds = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)
    css = ('<style id="gloss-css">.gloss{margin:0}.term{background:var(--sheet);border:1px solid var(--rule);border-radius:12px;padding:12px 16px;margin:0 0 10px;scroll-margin-top:72px}'
           '.term:target{border-color:var(--cobalt)}.gloss dt{font-weight:700}.gloss dt a{color:var(--ink);text-decoration:none}.gloss dt a:hover{text-decoration:underline}'
           '.gloss dd{margin:4px 0 0}.aka{font-weight:400;color:var(--ink-2);font-size:14.5px}</style>')
    faq = "".join(f'<details><summary>{e(q)}</summary><div class="ans">{e(a)}</div></details>' for q, a in FAQS)
    more = [("what-is-investment-banking", "What is investment banking?"), ("investment-banking-interview-questions", "Investment banking interview questions"),
            ("accounting-interview-questions", "Accounting interview questions"), ("valuation-multiples", "Valuation multiples explained"),
            ("what-is-an-lbo", "What is an LBO?"), ("what-is-private-equity", "What is private equity?")]
    mains = (f'<p class="crumb"><a href="/">M&amp;A Prep</a> › <a href="/guides/">Guides</a></p><h1>{e(H1)}</h1>'
             f'<p class="upd" style="margin:-6px 0 14px;font-size:13px;color:#4A5672">Updated <time datetime="{MODIFIED}">{NICE}</time> · Written and reviewed by <a href="/about/">the M&amp;A Prep team</a></p>'
             f'<p>This glossary defines {n} finance terms that come up in investment banking, private equity and hedge fund interviews. Each definition stands on its own, and each one links to a full guide with examples.</p>'
             f'<nav class="card toc" aria-label="On this page"><b>On this page</b><ul>{"".join(nav)}<li><a href="#common-questions">Common questions</a></li></ul></nav>'
             f'{"".join(body)}<h2 id="common-questions">Common questions</h2>{faq}'
             '<div class="cta"><p>Learn these in 5-minute levels and practice real interview questions, free to start.</p><a href="/">Start training →</a></div>\n'
             '<h2>More free guides</h2><ul class="more">' + "".join(f'<li><a href="/guides/{s}/">{e(t)}</a></li>' for s, t in more) + '</ul>')
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', "", shell, flags=re.S)
    s = re.sub(r"<title>.*?</title>", lambda m: f"<title>{e(TITLE)}</title>", s, flags=re.S)
    s = re.sub(r'<style id="(?:toc|calc)-css">.*?</style>', "", s, flags=re.S)
    s = s.replace("https://mnaprep.com/guides/what-is-investment-banking/", URL)
    s = s.replace("img/og/what-is-investment-banking.jpg", "img/og/home.jpg")
    s = re.sub(r'(<meta property="og:image:alt" content=")[^"]*', lambda m: m.group(1) + e(H1), s)
    s = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + e(DESC), s)
    s = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + e(TITLE), s)
    s = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + e(DESC), s)
    s = s.replace("</head>", css + lds + "</head>", 1)
    s = re.sub(r'(<main[^>]*>).*?(</main>)', lambda m: m.group(1) + mains + m.group(2), s, count=1, flags=re.S)
    out = ROOT / f"guides/{SLUG}/index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(s, encoding="utf-8", newline="\n")
    sm = ROOT / "sitemap.xml"
    x = sm.read_text(encoding="utf-8")
    if URL not in x:
        x = x.replace("</urlset>", f"  <url><loc>{URL}</loc><lastmod>{MODIFIED}</lastmod><changefreq>monthly</changefreq><priority>0.8</priority></url>\n</urlset>")
        sm.write_text(x, encoding="utf-8", newline="\n")
    print(f"glossary: {n} terms")


if __name__ == "__main__":
    main()

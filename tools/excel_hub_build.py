#!/usr/bin/env python3
"""Build /tools/excel-templates/: one page listing every free Excel model.
Shell (CSS, header, footer) is copied from /tools/lbo-template/. Rerun after
adding a template: python3 tools/excel_hub_build.py
Example results come from the files themselves (checked in LibreOffice)."""
import json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = (ROOT / "tools/lbo-template/index.html").read_text(encoding="utf-8")
CSS = re.search(r'<meta name="theme-color".*?</style>(?=\s*<script type="application/ld\+json">)', SRC, re.S).group(0)
URL = "https://mnaprep.com/tools/excel-templates/"
TITLE = "Free Excel Templates: DCF, LBO, Merger Model, Comps"
DESC = "Free Excel models for finance interviews: DCF, LBO, accretion/dilution, WACC, terminal value, IRR and more. Live formulas, no sign-up."

# (group, name, file, what it does, example result, guide to learn it)
T = [
    ("Valuation", "DCF model", "dcf-model-template.xlsx",
     "5-year build from revenue to unlevered free cash flow, terminal value, enterprise value and value per share.",
     "EV ≈ $1,892M, $31.83 per share, terminal value 76% of EV", ("dcf-interview-questions", "DCF interview questions")),
    ("Valuation", "Trading comps template", "comps-template.xlsx",
     "5 peers, EV/EBITDA and EV/Revenue, 25th/median/75th percentile, then implied value per share for your company.",
     "Median 10.0x → $20.00 per share, range $15.00 to $22.27", ("valuation-multiples", "Valuation multiples guide")),
    ("Valuation", "Terminal value template", "terminal-value-template.xlsx",
     "Perpetuity growth and exit multiple side by side, with the implied multiple and implied growth rate.",
     "TV $1,717M (growth) vs $1,600M (10x exit)", ("terminal-value-dcf", "Terminal value guide")),
    ("Valuation", "WACC calculator", "wacc-calculator.xlsx",
     "Cost of equity from CAPM, after-tax cost of debt and capital weights.",
     "WACC 8.35%", ("wacc-explained", "WACC explained")),
    ("Valuation", "3-statement model", "three-statement-model.xlsx",
     "Linked income statement, balance sheet and cash flow statement for 3 years. Cash comes from the cash flow statement and a check row proves it balances.",
     "Net income $116M in year 1, cash $100M → $164M, check = 0 every year", ("accounting-interview-questions", "Accounting interview questions")),
    ("Private equity", "LBO model (sources & uses, debt sweep)", "lbo-model-template.xlsx",
     "Sources and uses with fees, 5 years of EBITDA, interest, taxes and debt paydown, then exit, MOIC and IRR.",
     "$1,000M buyout at 10x → 2.56x MOIC, 20.6% IRR", ("lbo-interview-questions", "LBO interview questions")),
    ("Private equity", "Simple LBO template", "lbo-template.xlsx",
     "The beginner version: 9 inputs, debt paydown and a value creation bridge.",
     "$100M buyout → ~2.36x MOIC, ~18.7% IRR", ("what-is-an-lbo", "What is an LBO")),
    ("Private equity", "IRR and MOIC calculator", "irr-moic-calculator.xlsx",
     "Quick IRR from entry and exit equity, plus a cash-flow version using Excel's IRR().",
     "$400M → $1,100M in 5 years: 2.75x, 22.4%", ("irr-moic-cheat-sheet", "IRR and MOIC cheat sheet")),
    ("M&A", "Accretion / dilution model", "accretion-dilution-template.xlsx",
     "Stock vs debt mix, interest cost, synergies, pro forma EPS and the synergies needed to break even.",
     "$800M deal, half stock → +0.4% accretive", ("merger-model-accretion-dilution", "Merger model guide")),
    ("M&A", "Pro forma balance sheet", "pro-forma-balance-sheet.xlsx",
     "Combines buyer and target: cash and debt changes, asset write-up, goodwill and deferred tax, with a balance check.",
     "Both sides total $2,980M, check = 0", ("pro-forma-balance-sheet", "Pro forma balance sheet guide")),
    ("M&A", "Buyback accretion calculator", "buyback-accretion-calculator.xlsx",
     "EPS before and after a share buyback, earnings yield vs after-tax cost of cash.",
     "EPS $2.00 → $2.02 (+0.8%)", ("capital-allocation", "Capital allocation guide")),
]


def card(name, f, what, ex, g):
    ev = "dl_" + f.replace(".xlsx", "").replace("-", "_")
    return (f'<div class="card"><h3>{name}</h3><p style="margin:0 0 6px;color:var(--ink-2);font-size:15px">{what}</p>'
            f'<p class="muted" style="margin:0 0 4px">Example in the file: {ex}</p>'
            f'<a class="btn" style="margin-top:8px" href="/templates/{f}" download onclick="window.maEv&&maEv(\'{ev}\')">Download .xlsx</a> '
            f'<a class="btn ghost" style="margin-top:8px" href="/guides/{g[0]}/">{g[1]}</a></div>')


FAQ = [
    ("Are these templates really free?", "Yes. Every file downloads straight away. No account, no email, no paywall."),
    ("Do they work in Google Sheets?", "Yes. Upload the .xlsx file to Google Drive and open it with Google Sheets. The formulas carry over."),
    ("Are the numbers real companies?", "No. Every file comes filled in with a made-up example so you can see it work. Change the colored input cells to test your own cases."),
    ("Are these what banks and PE firms use?", "No. Real deal models are much bigger. These are kept small so you can learn the logic interviewers test, one model at a time."),
    ("Which one should I start with?", "If you are new, start with the IRR and MOIC calculator and the simple LBO template, then the DCF model. Each card links to the guide that explains it."),
]


def build():
    body, last = [], None
    for grp, *rest in T:
        if grp != last:
            body.append(f"<h2>{grp}</h2>")
            last = grp
        body.append(card(*rest))
    faq_html = "".join(f'<details><summary>{q}</summary><div class="ans">{a}</div></details>' for q, a in FAQ)
    ld = [
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "M&A Prep", "item": "https://mnaprep.com/"},
            {"@type": "ListItem", "position": 2, "name": "Free tools", "item": "https://mnaprep.com/tools/"},
            {"@type": "ListItem", "position": 3, "name": "Free Excel templates", "item": URL}]},
        {"@context": "https://schema.org", "@type": "ItemList", "name": "Free finance Excel templates",
         "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": t[1],
                              "url": f"https://mnaprep.com/templates/{t[2]}"} for i, t in enumerate(T)]},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
    ]
    lds = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)
    html = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{TITLE} | M&amp;A Prep</title><meta property="og:image" content="https://mnaprep.com/img/og/tools.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<meta name="description" content="{DESC}"><link rel="canonical" href="{URL}">
<meta property="og:title" content="{TITLE}"><meta property="og:description" content="{DESC}"><meta property="og:url" content="{URL}"><meta property="og:type" content="website"><meta property="og:site_name" content="M&amp;A Prep">
{CSS}
{lds}
</head>
<body>
<header class="top"><div class="wrap"><a class="brand" href="/">M<span>&amp;</span>A</a><a class="topcta" href="/">Start training</a></div></header>
<main class="wrap">
<p class="crumb"><a href="/">M&amp;A Prep</a> › <a href="/tools/">Free tools</a></p>
<h1>Free finance Excel templates</h1>
<div class="lede"><p>{len(T)} small Excel models for investment banking and private equity interviews: DCF, LBO, merger model and the building blocks behind them.</p>
<p>Every file has live formulas and a worked example. Input cells are color-coded. Free, no sign-up.</p></div>
{"".join(body)}
<h2>Common questions</h2>
{faq_html}
<div class="cta"><p>Practice real interview questions in 5-minute levels, free.</p><a href="/">Start training on M&amp;A Prep</a></div>
<h2>More free tools</h2>
<ul class="more"><li><a href="/tools/lbo-calculator/">LBO calculator</a></li><li><a href="/tools/networking-templates/">Networking tracker</a></li><li><a href="/tools/superday-readiness-test/">Superday readiness test</a></li><li><a href="/tools/recruiting-timeline-calculator/">Recruiting timeline calculator</a></li></ul>
</main>
<footer><div class="wrap"><a href="/">mnaprep</a> (M&amp;A Prep) is a free, game-style way to train for investment banking, private equity, hedge fund, restructuring and consulting interviews. <a href="/">Start training</a>.</div></footer>
<script src="/js/hit.js" defer></script><script src="/js/grow.js" defer></script>
<script src="/js/email.js" defer></script>
</body></html>
'''
    out = ROOT / "tools/excel-templates/index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(html, encoding="utf-8")
    for t in T:
        assert (ROOT / "templates" / t[2]).exists(), t[2]
        assert (ROOT / "guides" / t[5][0] / "index.html").exists(), t[5][0]
    print("built", out, len(DESC), "char desc")


if __name__ == "__main__":
    build()

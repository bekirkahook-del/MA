#!/usr/bin/env python3
"""Add a checked "Sources" list to concept guides, plus two sourced data tables.

Why: AI answer engines and careful readers want to see where a fact comes from.
81 of our 102 topic guides had no source at all (Dec 23, 2026 audit). Every link
below was opened and read; the note says exactly what it backs. Don't add a
source you haven't read, and don't cite one for something it doesn't say.

What it does, per slug in SOURCES:
- a <section class="srcs"> with the list, right before "More free guides"
- the same links as Article "citation" in the JSON-LD
- a "Sources" line in hand-made TOCs (toc.py handles the generated ones)
Plus DATA: industry tables for valuation-multiples and wacc-explained, and the
matching FAQ answer. Update the numbers each January when NYU Stern refreshes.

Safe to rerun: old blocks are removed and rebuilt. Then run tools/toc.py,
tools/seo_boost.py and tools/llms_build.py.
"""
import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
CHECKED = ("2026-12-23", "Dec 23, 2026")
e = lambda s: html.escape(s, quote=True)

INV = "https://www.investor.gov/introduction-investing/"
NYU = "https://pages.stern.nyu.edu/~adamodar/New_Home_Page/"
S = {
    "nongaap": ("https://www.sec.gov/rules-regulations/staff-guidance/corporation-finance-interpretations/non-gaap-financial-measures",
                "SEC staff guidance: Non-GAAP Financial Measures"),
    "fs": ("https://www.sec.gov/about/reports-publications/investorpubsbegfinstmtguide", "SEC: Beginners' Guide to Financial Statements"),
    "pe": (INV + "investing-basics/investment-products/private-investment-funds/private-equity", "SEC Investor.gov: Private Equity Funds"),
    "hf": (INV + "investing-basics/investment-products/private-investment-funds/hedge-funds", "SEC Investor.gov: Hedge Funds"),
    "short": (INV + "investing-basics/glossary/short-sales", "SEC Investor.gov: Short Sales"),
    "ipo": (INV + "investing-basics/glossary/initial-public-offering-ipo", "SEC Investor.gov: Initial Public Offering (IPO)"),
    "bondrates": (INV + "general-resources/news-alerts/alerts-bulletins/investor-bulletins-86", "SEC Investor Bulletin: When Interest Rates Go Up, Prices of Fixed-Rate Bonds Fall"),
    "duration": ("https://www.finra.org/investors/insights/bonds-interest-rate-changes-duration", "FINRA: Interest Rate Changes and Duration"),
    "defs": (NYU + "definitions.html", "Aswath Damodaran, NYU Stern: Financial Ratios and Measures"),
    "dcf": ("https://pages.stern.nyu.edu/~adamodar/pdfiles/eqnotes/dcfallOld.pdf", "Aswath Damodaran, NYU Stern: Discounted Cash Flow Valuation (PDF)"),
    "evdata": (NYU + "datafile/vebitda.html", "Aswath Damodaran, NYU Stern: Enterprise Value Multiples by Sector (US), January 2026"),
    "waccdata": (NYU + "datafile/wacc.html", "Aswath Damodaran, NYU Stern: Cost of Equity and Capital (US), January 2026"),
    "ch11": ("https://www.uscourts.gov/court-programs/bankruptcy/bankruptcy-basics/chapter-11-bankruptcy-basics", "United States Courts: Chapter 11 Bankruptcy Basics"),
    "s507": ("https://www.law.cornell.edu/uscode/text/11/507", "11 U.S. Code § 507 (Cornell Law School)"),
    "s1129": ("https://www.law.cornell.edu/uscode/text/11/1129", "11 U.S. Code § 1129 (Cornell Law School)"),
    "gao": ("https://www.gao.gov/assets/gao-08-885.pdf", "U.S. GAO: Private Equity, Recent Growth in Leveraged Buyouts (PDF)"),
    "nber": ("https://www.nber.org/papers/w14207", "Kaplan and Strömberg, NBER: Leveraged Buyouts and Private Equity"),
    "crs": ("https://www.congress.gov/crs-product/R47053", "Congressional Research Service: Private Equity and Capital Markets Policy"),
    "blsib": ("https://www.bls.gov/ooh/sales/securities-commodities-and-financial-services-sales-agents.htm",
              "U.S. Bureau of Labor Statistics: Securities, Commodities, and Financial Services Sales Agents"),
    "blsfa": ("https://www.bls.gov/ooh/business-and-financial/financial-analysts.htm", "U.S. Bureau of Labor Statistics: Financial Analysts"),
}
LBO = [("nber", "what an LBO is, and debt at 60 to 90 percent of a typical deal (2008 paper)"),
       ("gao", "how a buyout is financed; the average 2005 deal used 66 percent debt and 34 percent equity")]
SOURCES = {
    "what-is-ebitda": [("nongaap", "the definition of EBITDA, that “earnings” means net income, and why changed versions must be called Adjusted EBITDA"),
                       ("defs", "why EBITDA is only a rough stand-in for cash flow")],
    "enterprise-value-vs-equity-value": [("defs", "the enterprise value formula, including minority interests and cash")],
    "valuation-multiples": [("evdata", "the industry table on this page"), ("defs", "how EV/EBITDA is built and why cash is netted out")],
    "wacc-explained": [("waccdata", "the industry table on this page"), ("defs", "the cost of capital, cost of equity and after-tax cost of debt formulas")],
    "free-cash-flow-explained": [("defs", "free cash flow to the firm (before debt payments) and to equity (after them)")],
    "dcf-interview-questions": [("dcf", "discounting cash flow to the firm at WACC and cash flow to equity at the cost of equity")],
    "dividend-discount-model": [("dcf", "a stock's value as the present value of expected future dividends")],
    "accounting-interview-questions": [("fs", "what the balance sheet, income statement and cash flow statement each show")],
    "what-is-an-lbo": LBO,
    "lbo-interview-questions": LBO,
    "what-is-private-equity": [("pe", "what a private equity fund does, who can invest and why the money is tied up"), ("crs", "how buyouts use debt"), LBO[0]],
    "private-equity-vs-hedge-fund": [("pe", "private equity's long holding periods and controlling stakes"), ("hf", "hedge fund strategies, fees and lock-ups")],
    "private-equity-vs-venture-capital": [("nber", "buyout firms buy control of mature companies; venture firms back young ones and usually don't take control")],
    "what-is-a-hedge-fund": [("hf", "what hedge funds do, who can invest, and typical fees of 1 to 2 percent of assets plus 15 to 20 percent of profits")],
    "long-short-equity-explained": [("short", "how a short sale makes or loses money"), ("hf", "hedge funds' use of leverage and short selling")],
    "bond-math-interview-questions": [("bondrates", "why bond prices fall when rates rise, with worked prices"), ("duration", "the duration rule of thumb")],
    "bankruptcy-recovery-waterfall": [("s507", "the order in which priority claims are paid"), ("s1129", "what a court needs before it confirms a plan")],
    "restructuring-interview-questions": [("ch11", "how Chapter 11 works and who stays in control"), ("s1129", "what a court needs before it confirms a plan")],
    "what-is-restructuring-investment-banking": [("ch11", "how a Chapter 11 reorganization works")],
    "ipo-valuation-explained": [("ipo", "what an IPO is"), ("blsib", "bankers' job of estimating what the company is worth")],
    "what-is-investment-banking": [("blsib", "what investment bankers do on IPOs and mergers")],
    "equity-research-vs-investment-banking": [("blsfa", "what financial analysts do"), ("blsib", "what investment bankers do")],
}
# (industry label as published, figure). NYU Stern, January 2026.
EV = [("Semiconductor", 34.75), ("Software (System & Application)", 24.48), ("Aerospace/Defense", 21.58), ("Healthcare Products", 19.78),
      ("Restaurant/Dining", 17.49), ("Machinery", 16.22), ("Steel", 11.59), ("Trucking", 10.41), ("Retail (Grocery and Food)", 8.94),
      ("Telecom. Services", 6.54), ("Oil/Gas (Production and Exploration)", 5.15), ("Total Market (without financials)", 16.95)]
WACC = [("Semiconductor", 10.55), ("Software (System & Application)", 9.34), ("Drugs (Pharmaceutical)", 7.85), ("Machinery", 7.70),
        ("Aerospace/Defense", 7.60), ("Retail (Grocery and Food)", 7.24), ("Restaurant/Dining", 7.16), ("Oil/Gas (Production and Exploration)", 6.25),
        ("Telecom. Services", 5.39), ("Utility (General)", 4.36), ("Total Market (without financials)", 7.72)]


def table(hid, title, lead, head, rows, fmt, note):
    body = "".join(f"<tr><td>{'<b>' if n.startswith('Total') else ''}{e(n)}{'</b>' if n.startswith('Total') else ''}</td><td>{fmt(v)}</td></tr>" for n, v in rows)
    return (f'<section class="srcdata"><h2 id="{hid}">{title}</h2><p>{lead}</p><div class="tbl"><table><thead><tr><th>Industry (US)</th><th>{head}</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div><p style="font-size:14px">{note}</p></section>')


DATA = {
    "valuation-multiples": ('<h2 id="trading-comps-vs-precedent-transactions">', table(
        "ev-ebitda-by-industry", "EV/EBITDA multiples by industry",
        "In January 2026, US companies outside financials traded at about 17x EBITDA overall. Semiconductors were near 35x and oil and gas producers near 5x.",
        "EV/EBITDA", EV, lambda v: f"{v:.1f}x",
        f'Source: <a href="{S["evdata"][0]}" rel="noopener">Aswath Damodaran, NYU Stern</a>, data as of January 2026, companies with positive EBITDA only. Multiples move with the market, so check current comps before an interview.')),
    "wacc-explained": ('<h2 id="unlevering-and-relevering-beta-step-by-step">', table(
        "wacc-by-industry", "Typical WACC by industry",
        "In January 2026, the cost of capital for US companies outside financials was about 7.7% overall. Utilities were near 4.4% and semiconductors near 10.6%.",
        "Cost of capital", WACC, lambda v: f"{v:.2f}%",
        f'Source: <a href="{S["waccdata"][0]}" rel="noopener">Aswath Damodaran, NYU Stern</a>, data as of January 2026. These are industry averages; a single company\'s WACC depends on its own beta, debt and tax rate.')),
}
FAQ = {"valuation-multiples": (
    "A good EV/EBITDA multiple depends on the industry. Fast-growing tech companies trade at much higher multiples than slow-growing industries.",
    "It depends on the industry. In January 2026, US companies outside financials traded at about 17x overall, from about 5x for oil and gas producers to about 35x for semiconductors (NYU Stern data). Compare a company with its own peers, not the whole market.")}

LD = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)
MORE = "<h2>More free guides</h2>"


def section(items):
    li = "".join(f'<li><a href="{e(S[k][0])}" rel="noopener">{e(S[k][1])}</a>: {e(why)}</li>' for k, why in items)
    return (f'<section class="srcs"><h2 id="sources">Sources</h2><ul>{li}</ul><p style="font-size:14px">Links checked <time datetime="{CHECKED[0]}">{CHECKED[1]}</time>. '
            f'New to a term? See the <a href="/guides/finance-glossary/">finance glossary</a>.</p></section>\n')


def run(slug):
    p = ROOT / f"guides/{slug}/index.html"
    s = p.read_text(encoding="utf-8")
    s = re.sub(r'<section class="srcs">.*?</section>\n?', "", s, flags=re.S)
    s = re.sub(r'<section class="srcdata">.*?</section>', "", s, flags=re.S)
    assert s.count(MORE) == 1, f"{slug}: expected one 'More free guides'"
    assert 'id="sources"' not in s, f"{slug}: already has its own Sources heading"
    s = s.replace(MORE, section(SOURCES[slug]) + MORE)
    if slug in DATA:
        at, block = DATA[slug]
        assert s.count(at) == 1, f"{slug}: data anchor missing"
        s = s.replace(at, block + at)
    if slug in FAQ:
        old, new = FAQ[slug]
        assert old in s or new in s, f"{slug}: FAQ answer changed, update FAQ"
        s = s.replace(old, new)

    def ld(m):
        try:
            j = json.loads(m.group(2))
        except ValueError:
            return m.group(0)
        if not isinstance(j, dict) or j.get("@type") != "Article":
            return m.group(0)
        j["citation"] = [{"@type": "CreativeWork", "name": S[k][1], "url": S[k][0]} for k, _ in SOURCES[slug]]
        j["dateModified"] = max(j.get("dateModified", ""), CHECKED[0])
        return m.group(1) + json.dumps(j, ensure_ascii=False) + m.group(3)
    s = LD.sub(ld, s)
    s = re.sub(r'Updated <time datetime="(\d{4}-\d\d-\d\d)">[^<]*</time>',
               lambda m: m.group(0) if m.group(1) >= CHECKED[0] else f'Updated <time datetime="{CHECKED[0]}">{CHECKED[1]}</time>', s, count=1)
    # hand-made TOC: keep it in step (toc.py leaves those pages alone)
    nav = re.search(r'<nav class="(?!toc")[^"]*\btoc\b.*?</nav>', s, re.S)
    if nav:
        t = re.sub(r'<li><a href="#(?:sources|ev-ebitda-by-industry|wacc-by-industry)">.*?</li>', "", nav.group(0))
        add = '<li><a href="#sources">Sources</a></li>'
        if slug in DATA:
            i, h = re.search(r'<h2 id="([^"]+)">(.*?)</h2>', DATA[slug][1]).groups()
            nxt = re.search(r'id="([^"]+)"', DATA[slug][0]).group(1)
            t = t.replace(f'<li><a href="#{nxt}">', f'<li><a href="#{i}">{h}</a></li><li><a href="#{nxt}">')
        end = max(t.rfind("</ul>"), t.rfind("</ol>"))
        t = t[:end] + add + t[end:]
        s = s.replace(nav.group(0), t)
    p.write_text(s, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    for slug in SOURCES:
        run(slug)
    print(f"sources on {len(SOURCES)} guides, {len(DATA)} data tables")

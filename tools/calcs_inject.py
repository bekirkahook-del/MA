#!/usr/bin/env python3
"""Put small calculators and Excel template links into key guides.

Why: Gap Finder shows interactive inputs on 1% of our pages (wso, mi 100%)
and downloads on 3% (biws 81%). This adds both without making pages longer.
Markup is static (default numbers already filled in, so crawlers and no-JS
readers see a worked result); js/calc.js makes it live.

Safe to rerun: old blocks are removed and rebuilt. Run tools/toc.py after.
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
CSS = ('<style id="calc-css">.calc{display:grid;grid-template-columns:1fr 1fr;gap:10px 16px}'
       '.calc label{display:flex;flex-direction:column;justify-content:space-between;font-size:13px;color:var(--ink-2,#4A5672);gap:4px}'
       '.calc input{font:inherit;font-size:16px;padding:8px 10px;border:1px solid var(--rule,#D3D9E4);border-radius:10px;'
       'background:var(--paper,#EEF1F5);color:var(--ink,#13203B);width:100%}'
       '.calc .cout{grid-column:1/-1;border-top:1px solid var(--rule,#D3D9E4);padding-top:10px;display:grid;'
       'grid-template-columns:1fr auto;gap:4px 12px;font-size:15px}.calc .cout b{text-align:right;color:var(--cobalt,#2448D8)}'
       '.calcdl{font-size:14.5px;margin:4px 0 0}@media(max-width:340px){.calc{grid-template-columns:1fr}}</style>')
SCRIPT = '<script src="/js/calc.js" defer></script>'
BLOCK = re.compile(r'<section class="calcbox">.*?</section>', re.S)


def pct(x, d=1):
    return f"{x * 100:.{d}f}%"


def usd(x, d=2):
    return f"${x:,.{d}f}"


def irr_out(v):
    m = v["exit"] / v["entry"]
    return {"moic": f"{m:.2f}x", "irr": pct(m ** (1 / v["years"]) - 1)}


def tv_out(v):
    r, g = v["wacc"] / 100, v["g"] / 100
    df = 1 / (1 + r) ** v["years"]
    tvg = v["fcf"] * (1 + g) / (r - g)
    tvm = v["ebitda"] * v["mult"]
    return {"tvg": usd(tvg, 0) + "M", "pvg": usd(tvg * df, 0) + "M", "tvm": usd(tvm, 0) + "M",
            "pvm": usd(tvm * df, 0) + "M", "im": f"{tvg / v['ebitda']:.1f}x",
            "ig": pct((tvm * r - v["fcf"]) / (tvm + v["fcf"]))}


def wacc_out(v):
    e = v["eq"] / 100
    at = v["kd"] / 100 * (1 - v["tax"] / 100)
    return {"atkd": pct(at, 2), "wacc": pct(e * v["ke"] / 100 + (1 - e) * at, 2)}


def bb_out(v):
    bought = v["cash"] / v["price"]
    lost = v["cash"] * v["rate"] / 100 * (1 - v["tax"] / 100)
    e0 = v["ni"] / v["shares"]
    e1 = (v["ni"] - lost) / (v["shares"] - bought)
    return {"bought": f"{bought:,.1f}M", "eps0": usd(e0), "eps1": usd(e1), "chg": pct(e1 / e0 - 1),
            "ey": pct(v["ni"] / v["shares"] / v["price"]), "cost": pct(v["rate"] / 100 * (1 - v["tax"] / 100))}


def ddm_out(v):
    d1 = v["d0"] * (1 + v["g"] / 100)
    return {"d1": usd(d1), "price": usd(d1 / (v["r"] / 100 - v["g"] / 100))}


def ebitda_out(v):
    ebit = v["ni"] + v["int"] + v["tax"]
    return {"ebit": usd(ebit, 0) + "M", "ebitda": usd(ebit + v["da"], 0) + "M", "margin": pct((ebit + v["da"]) / v["rev"])}


def dcf_out(v):
    r, gr, g = v["wacc"] / 100, v["gr"] / 100, v["g"] / 100
    pv = f = 0
    for t in range(1, int(v["years"]) + 1):
        f = v["fcf"] * (1 + gr) ** (t - 1)
        pv += f / (1 + r) ** t
    pvtv = f * (1 + g) / (r - g) / (1 + r) ** v["years"]
    ev = pv + pvtv
    eq = ev - v["nd"]
    return {"pv": usd(pv, 0) + "M", "pvtv": usd(pvtv, 0) + "M", "ev": usd(ev, 0) + "M", "eq": usd(eq, 0) + "M",
            "ps": usd(eq / v["sh"]), "tvpct": pct(pvtv / ev, 0)}


def lbo_out(v):
    ev0 = v["e0"] * v["m0"]
    eq0 = ev0 * (1 - v["debt"] / 100)
    ev1 = v["e1"] * v["m1"]
    eq1 = ev1 - v["d1"]
    m = eq1 / eq0
    return {"ev0": usd(ev0, 0), "eq0": usd(eq0, 0), "ev1": usd(ev1, 0), "eq1": usd(eq1, 0),
            "moic": f"{m:.2f}x", "irr": pct(m ** (1 / v["years"]) - 1)}


def search_out(v):
    first = min(v["exit"], v["basis"] * (1 + v["pref"] / 100) ** v["years"])
    com, cap = v["exit"] - first, v["cap"] / 100
    sh = cap
    for _ in range(200):
        irr = ((first + com * (1 - sh)) / v["basis"]) ** (1 / v["years"]) - 1
        sh = 0.5 * sh + 0.5 * cap / 3 * (1 + min(v["years"] / 4, 1) + min(max((irr - 0.2) / 0.15, 0), 1))
    inv = first + com * (1 - sh)
    return {"first": usd(first) + "M", "com": usd(com) + "M", "sh": pct(sh), "you": usd(com * sh) + "M",
            "moic": f"{inv / v['basis']:.2f}x", "irr": pct((inv / v["basis"]) ** (1 / v["years"]) - 1)}


def ad_out(v):
    t = 1 - v["tax"] / 100
    newsh = v["pp"] * v["stock"] / 100 / v["ap"]
    cost = v["pp"] * (1 - v["stock"] / 100) * v["rate"] / 100 * t
    base = v["ani"] + v["tni"] - cost
    e0 = v["ani"] / v["ash"]
    sh = v["ash"] + newsh
    e1 = (base + v["syn"] * t) / sh
    return {"newsh": f"{newsh:,.1f}M", "eps0": usd(e0), "eps1": usd(e1), "chg": pct(e1 / e0 - 1),
            "be": usd(max(0, (e0 * sh - base) / t), 0) + "M"}



def walk_out(v):
    sg = lambda x: ("+" if x > 0 else "") + (usd(x, 1) if x >= 0 else "−" + usd(-x, 1))
    pti = v["rev"] - v["cexp"] - v["dep"]
    ni = pti * (1 - v["tax"] / 100)
    cash = ni + v["dep"]
    return {"pti": sg(pti), "ni": sg(ni), "cash": sg(cash), "ppe": sg(-v["dep"]), "assets": sg(cash - v["dep"]), "eq": sg(ni)}


def ev_out(v):
    eq = v["price"] * v["sh"]
    return {"eq": usd(eq, 0) + "M", "ev": usd(eq + v["debt"] + v["pref"] + v["nci"] - v["cash"], 0) + "M",
            "nd": usd(v["debt"] - v["cash"], 0) + "M"}


def comps_out(v):
    ps = lambda m: usd((v["ebitda"] * m - v["nd"]) / v["sh"])
    return {"evm": usd(v["ebitda"] * v["mid"], 0) + "M", "eqm": usd(v["ebitda"] * v["mid"] - v["nd"], 0) + "M",
            "lo": ps(v["lo"]), "mid": ps(v["mid"]), "hi": ps(v["hi"])}


def fcf_out(v):
    t = v["tax"] / 100
    u = v["ebit"] * (1 - t) + v["da"] - v["capex"] - v["nwc"]
    l = (v["ebit"] - v["int"]) * (1 - t) + v["da"] - v["capex"] - v["nwc"] - v["rep"]
    return {"ufcf": usd(u, 0), "lfcf": usd(l, 0), "ati": usd(v["int"] * (1 - t), 0)}


def nwc_out(v):
    dso, dio, dpo = v["ar"] / v["rev"] * 365, v["inv"] / v["cogs"] * 365, v["ap"] / v["cogs"] * 365
    d = lambda x: f"{int(x + 0.5)} days"
    return {"nwc": usd(v["ar"] + v["inv"] - v["ap"], 0) + "M", "dso": d(dso), "dio": d(dio), "dpo": d(dpo),
            "ccc": d(dso + dio - dpo)}

# slug: (title, calc type, [(name, label, default, step)], [(out key, label)], out fn, template or None)
CALCS = {
    "irr-moic-cheat-sheet": ("IRR and MOIC calculator", "irr",
        [("entry", "Equity invested", 400, 1), ("exit", "Equity at exit", 1100, 1), ("years", "Years held", 5, 0.5)],
        [("moic", "MOIC"), ("irr", "IRR")], irr_out, "irr-moic-calculator.xlsx"),
    "terminal-value-dcf": ("Terminal value calculator", "tv",
        [("fcf", "Final-year FCF ($M)", 100, 1), ("ebitda", "Final-year EBITDA ($M)", 160, 1), ("wacc", "WACC (%)", 9, 0.1),
         ("g", "Long-term growth (%)", 3, 0.1), ("mult", "Exit EV/EBITDA (x)", 10, 0.5), ("years", "Forecast years", 5, 1)],
        [("tvg", "TV, perpetuity growth"), ("pvg", "Present value"), ("im", "Implied EV/EBITDA"),
         ("tvm", "TV, exit multiple"), ("pvm", "Present value"), ("ig", "Implied growth")], tv_out, "terminal-value-template.xlsx"),
    "wacc-explained": ("WACC calculator", "wacc",
        [("eq", "Equity % of capital", 70, 1), ("ke", "Cost of equity (%)", 10, 0.1), ("kd", "Pre-tax cost of debt (%)", 6, 0.1),
         ("tax", "Tax rate (%)", 25, 1)],
        [("atkd", "After-tax cost of debt"), ("wacc", "WACC")], wacc_out, "wacc-calculator.xlsx"),
    "capital-allocation": ("Buyback accretion calculator", "buyback",
        [("ni", "Net income ($M)", 1000, 10), ("shares", "Shares (M)", 500, 1), ("price", "Share price ($)", 40, 0.5),
         ("cash", "Cash used ($M)", 400, 10), ("rate", "Interest earned on cash (%)", 4, 0.1), ("tax", "Tax rate (%)", 25, 1)],
        [("bought", "Shares bought back"), ("eps0", "EPS before"), ("eps1", "EPS after"), ("chg", "Accretion / (dilution)"),
         ("ey", "Earnings yield"), ("cost", "After-tax cost of cash")], bb_out, "buyback-accretion-calculator.xlsx"),
    "dividend-discount-model": ("Gordon growth calculator", "ddm",
        [("d0", "This year's dividend ($)", 2, 0.01), ("g", "Dividend growth (%)", 4, 0.1), ("r", "Cost of equity (%)", 9, 0.1)],
        [("d1", "Next year's dividend"), ("price", "Value per share")], ddm_out, None),
    "what-is-ebitda": ("EBITDA calculator", "ebitda",
        [("ni", "Net income ($M)", 50, 1), ("int", "Interest ($M)", 10, 1), ("tax", "Taxes ($M)", 15, 1),
         ("da", "D&amp;A ($M)", 25, 1), ("rev", "Revenue ($M)", 400, 1)],
        [("ebit", "EBIT"), ("ebitda", "EBITDA"), ("margin", "EBITDA margin")], ebitda_out, None),
    "dcf-interview-questions": ("DCF calculator", "dcf",
        [("fcf", "Year-1 free cash flow ($M)", 100, 1), ("gr", "FCF growth (%)", 5, 0.1), ("years", "Forecast years", 5, 1),
         ("wacc", "WACC (%)", 9, 0.1), ("g", "Terminal growth (%)", 3, 0.1), ("nd", "Net debt ($M)", 300, 10),
         ("sh", "Diluted shares (M)", 50, 1)],
        [("pv", "PV of forecast FCF"), ("pvtv", "PV of terminal value"), ("ev", "Enterprise value"),
         ("eq", "Equity value"), ("ps", "Value per share"), ("tvpct", "TV share of EV")], dcf_out, "dcf-model-template.xlsx"),
    "what-is-an-lbo": ("Paper LBO calculator", "lbo",
        [("e0", "Entry EBITDA", 10, 1), ("m0", "Entry multiple (x)", 10, 0.5), ("debt", "Debt % of price", 60, 1),
         ("e1", "Exit EBITDA", 13, 1), ("m1", "Exit multiple (x)", 10, 0.5), ("d1", "Debt left at exit", 30, 1),
         ("years", "Years held", 5, 0.5)],
        [("ev0", "Entry EV"), ("eq0", "Equity in"), ("ev1", "Exit EV"), ("eq1", "Equity out"), ("moic", "MOIC"), ("irr", "IRR")], lbo_out, "lbo-model-template.xlsx", '<h2 id="moic-and-irr">'),
    "lbo-interview-questions": ("Paper LBO calculator", "lbo",
        [("e0", "Entry EBITDA", 100, 1), ("m0", "Entry multiple (x)", 10, 0.5), ("debt", "Debt % of price", 60, 1),
         ("e1", "Exit EBITDA", 150, 1), ("m1", "Exit multiple (x)", 10, 0.5), ("d1", "Debt left at exit", 300, 1),
         ("years", "Years held", 5, 0.5)],
        [("ev0", "Entry EV"), ("eq0", "Equity in"), ("ev1", "Exit EV"), ("eq1", "Equity out"), ("moic", "MOIC"), ("irr", "IRR")], lbo_out, "lbo-model-template.xlsx", '<h2 id="irr-shortcuts-for-paper-lbos">'),
    "merger-model-accretion-dilution": ("Accretion / dilution calculator", "ad",
        [("ani", "Buyer net income ($M)", 500, 10), ("ash", "Buyer shares (M)", 100, 1), ("ap", "Buyer share price ($)", 50, 0.5),
         ("tni", "Target net income ($M)", 60, 1), ("pp", "Price paid for target ($M)", 800, 10),
         ("stock", "% paid in stock", 50, 5), ("rate", "Interest on new debt (%)", 6, 0.1), ("tax", "Tax rate (%)", 25, 1),
         ("syn", "Pre-tax synergies ($M)", 0, 1)],
        [("newsh", "New shares issued"), ("eps0", "Buyer EPS before"), ("eps1", "Pro forma EPS"),
         ("chg", "Accretion / (dilution)"), ("be", "Synergies to break even")], ad_out, "accretion-dilution-template.xlsx"),
    "accounting-interview-questions": ("3-statement walk calculator", "walk",
        [("rev", "Change in revenue ($)", 0, 1), ("cexp", "Change in cash expenses ($)", 0, 1),
         ("dep", "Change in depreciation ($)", 10, 1), ("tax", "Tax rate (%)", 40, 1)],
        [("pti", "Pre-tax income"), ("ni", "Net income (IS)"), ("cash", "Cash (CFS)"), ("ppe", "PP&amp;E (BS)"),
         ("assets", "Total assets"), ("eq", "Equity (retained earnings)")], walk_out, "three-statement-model.xlsx"),
    "enterprise-value-vs-equity-value": ("Enterprise value calculator", "ev",
        [("price", "Share price ($)", 20, 0.5), ("sh", "Diluted shares (M)", 50, 1), ("debt", "Debt ($M)", 300, 10),
         ("pref", "Preferred stock ($M)", 50, 5), ("nci", "Noncontrolling interest ($M)", 20, 5), ("cash", "Cash ($M)", 120, 10)],
        [("eq", "Equity value"), ("nd", "Net debt"), ("ev", "Enterprise value")], ev_out, None,
        '<h2 id="treasury-stock-method-worked">'),
    "valuation-multiples": ("Comps to share price calculator", "comps",
        [("ebitda", "Company EBITDA ($M)", 50, 1), ("lo", "Low peer EV/EBITDA (x)", 8, 0.5), ("mid", "Median EV/EBITDA (x)", 10, 0.5),
         ("hi", "High peer EV/EBITDA (x)", 12, 0.5), ("nd", "Net debt ($M)", 100, 10), ("sh", "Diluted shares (M)", 20, 1)],
        [("evm", "Implied EV (median)"), ("eqm", "Equity value (median)"), ("lo", "Per share, low"), ("mid", "Per share, median"),
         ("hi", "Per share, high")], comps_out, "comps-template.xlsx", '<h2 id="trailing-vs-forward-multiples">'),
    "free-cash-flow-explained": ("Free cash flow calculator", "fcf",
        [("ebit", "EBIT", 200, 1), ("int", "Interest", 40, 1), ("tax", "Tax rate (%)", 25, 1), ("da", "D&amp;A", 50, 1),
         ("capex", "Capex", 70, 1), ("nwc", "Increase in NWC", 10, 1), ("rep", "Required debt repayment", 20, 1)],
        [("ufcf", "Unlevered FCF"), ("ati", "After-tax interest"), ("lfcf", "Levered FCF")], fcf_out, None,
        '<h2 id="from-the-cash-flow-statement">'),
    "net-working-capital-explained": ("Working capital days calculator", "nwc",
        [("rev", "Revenue ($M)", 1000, 10), ("cogs", "COGS ($M)", 600, 10), ("ar", "Receivables ($M)", 120, 1),
         ("inv", "Inventory ($M)", 80, 1), ("ap", "Payables ($M)", 90, 1)],
        [("nwc", "Net working capital"), ("dso", "DSO"), ("dio", "DIO"), ("dpo", "DPO"), ("ccc", "Cash conversion cycle")],
        nwc_out, None, '<h2 id="negative-working-capital">'),
    "search-fund-economics": ("Searcher payout calculator", "search",
        [("basis", "Investor money in, stepped up ($M)", 9.04, 0.1), ("exit", "Sale proceeds to owners ($M)", 35.44, 0.5),
         ("years", "Years as CEO", 5, 1), ("pref", "Preferred return (%)", 8, 0.5), ("cap", "Max searcher equity (%)", 25, 1)],
        [("first", "Investors get first"), ("com", "Common equity left"), ("sh", "Your share of the common"), ("you", "You get"),
         ("moic", "Investor MOIC"), ("irr", "Investor IRR")], search_out, None, '<h2 id="what-moves-the-searcher-s-payout">'),
}
# Download link only (no calculator), placed before the FAQ section.
DOWNLOADS = {"pro-forma-balance-sheet": ("pro-forma-balance-sheet.xlsx", "the pro forma balance sheet template")}


def dl(fname, what="this Excel template"):
    ev = fname.replace(".xlsx", "").replace("-", "_")
    return (f'<p class="calcdl">📥 <a href="/templates/{fname}" download onclick="window.maEv&&maEv(\'dl_{ev}\')">'
            f'Download {what}</a> (free .xlsx, live formulas, no sign-up) · <a href="/tools/excel-templates/">All templates</a></p>')


def calc_html(slug):
    title, kind, ins, outs, fn, tpl = CALCS[slug][:6]
    vals = {n: d for n, _, d, _ in ins}
    res = fn(vals)
    i = "".join(f'<label>{lab}<input type="number" inputmode="decimal" name="{n}" value="{d}" step="{s}"></label>'
                for n, lab, d, s in ins)
    o = "".join(f'<span>{lab}</span><b data-out="{k}">{res[k]}</b>' for k, lab in outs)
    tail = dl(tpl) if tpl else ""
    return (f'<section class="calcbox"><h2 id="calculator">{title}</h2>'
            f'<form class="calc card" data-calc="{kind}">{i}<div class="cout" aria-live="polite">{o}</div></form>'
            f'{tail}</section>')


def first_h2(s):
    main = s.index("<main")
    for m in re.finditer(r"<h2[\s>]", s[main:]):
        return main + m.start()


def main():
    for slug in list(CALCS) + list(DOWNLOADS):
        p = ROOT / f"guides/{slug}/index.html"
        s = BLOCK.sub("", p.read_text(encoding="utf-8"))
        s = s.replace('<li><a href="#calculator">' , '<li data-x><a href="#calculator">')
        s = re.sub(r'<li data-x><a href="#calculator">.*?</li>', "", s)
        if slug in CALCS:
            block = calc_html(slug)
            before = CALCS[slug][6] if len(CALCS[slug]) > 6 else None
            at = s.index(before) if before else first_h2(s)
            s = s[:at] + block + s[at:]
            # hand-made TOC (class="card toc"): list the calculator first
            s = re.sub(r'(<nav class="card toc"[^>]*>.*?<ul[^>]*>)',
                       lambda m: m.group(1) + f'<li><a href="#calculator">{CALCS[slug][0]}</a></li>', s, count=1, flags=re.S)
        else:
            fname, what = DOWNLOADS[slug]
            anchor = '<h2 id="common-questions">'
            s = s.replace(anchor, f'<section class="calcbox">{dl(fname, what)}</section>' + anchor, 1)
        s = re.sub(r'<style id="calc-css">.*?</style>', "", s, flags=re.S)
        s = s.replace("</head>", CSS + "</head>", 1)
        if "/js/calc.js" not in s and slug in CALCS:
            s = s.replace("</body>", SCRIPT + "\n</body>", 1)
        p.write_text(s, encoding="utf-8")
        print("ok", slug)


if __name__ == "__main__":
    main()
    # the li strip above also drops toc.py's calculator entry; rebuild those TOCs
    import subprocess, sys
    subprocess.run([sys.executable, str(ROOT / "tools/toc.py")], check=True, stdout=subprocess.DEVNULL)

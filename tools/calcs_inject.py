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
       '.calc label{display:flex;flex-direction:column;font-size:13px;color:var(--ink-2,#4A5672);gap:4px}'
       '.calc input{font:inherit;font-size:16px;padding:8px 10px;border:1px solid var(--rule,#D3D9E4);border-radius:10px;'
       'background:var(--paper,#EEF1F5);color:var(--ink,#13203B);width:100%}'
       '.calc .cout{grid-column:1/-1;border-top:1px solid var(--rule,#D3D9E4);padding-top:10px;display:grid;'
       'grid-template-columns:1fr auto;gap:4px 12px;font-size:15px}.calc .cout b{text-align:right;color:var(--cobalt,#2448D8)}'
       '.calcdl{font-size:14.5px;margin:4px 0 0}@media(max-width:420px){.calc{grid-template-columns:1fr}}</style>')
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
}
# Download link only (no calculator), placed before the FAQ section.
DOWNLOADS = {"pro-forma-balance-sheet": ("pro-forma-balance-sheet.xlsx", "the pro forma balance sheet template")}


def dl(fname, what="this Excel template"):
    ev = fname.replace(".xlsx", "").replace("-", "_")
    return (f'<p class="calcdl">📥 <a href="/templates/{fname}" download onclick="window.maEv&&maEv(\'dl_{ev}\')">'
            f'Download {what}</a> (free .xlsx, live formulas, no sign-up)</p>')


def calc_html(slug):
    title, kind, ins, outs, fn, tpl = CALCS[slug]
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
            at = first_h2(s)
            s = s[:at] + block + s[at:]
            # hand-made TOC (class="card toc"): list the calculator first
            s = re.sub(r'(<nav class="card toc"[^>]*>.*?<ul[^>]*>)',
                       lambda m: m.group(1) + f'<li><a href="#calculator">{CALCS[slug][0]}</a></li>', s, count=1, flags=re.S)
        else:
            fname, what = DOWNLOADS[slug]
            anchor = '<h2 id="common-questions">'
            s = s.replace(anchor, f'<section class="calcbox">{dl(fname, what)}</section>' + anchor, 1)
        if 'id="calc-css"' not in s:
            s = s.replace("</head>", CSS + "</head>", 1)
        if "/js/calc.js" not in s and slug in CALCS:
            s = s.replace("</body>", SCRIPT + "\n</body>", 1)
        p.write_text(s, encoding="utf-8")
        print("ok", slug)


if __name__ == "__main__":
    main()

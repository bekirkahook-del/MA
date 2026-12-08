#!/usr/bin/env python3
"""Build the free Excel templates linked from guides (templates/*.xlsx).

Every output cell is a live Excel formula, so users can change the blue
inputs. Numbers are the same illustrative examples used in the guides.
Rerun after editing: python3 tools/templates_build.py
"""
import pathlib
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

OUT = pathlib.Path(__file__).resolve().parent.parent / "templates"
BLUE = Font(color="1F3FD1")
BOLD = Font(bold=True)
HEAD = PatternFill("solid", fgColor="E3E9FC")
NOTE = "Free template from mnaprep.com. Blue cells are inputs; black cells are formulas. Example numbers are illustrative."


def sheet(wb, title, rows, widths=(38, 16, 16, 16, 16)):
    ws = wb.active if wb.active.title == "Sheet" else wb.create_sheet()
    ws.title = title
    ws["A1"] = title
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"] = NOTE
    ws["A2"].font = Font(italic=True, color="666666")
    r = 4
    for row in rows:
        if row is None:
            r += 1
            continue
        kind, label, *vals = row
        ws.cell(r, 1, label)
        for j, v in enumerate(vals):
            c = ws.cell(r, 2 + j, v)
            if kind == "in":
                c.font = BLUE
            if kind == "head":
                c.font = BOLD
                c.fill = HEAD
            if kind == "total":
                c.font = BOLD
        if kind in ("head", "total"):
            ws.cell(r, 1).font = BOLD
        if kind == "head":
            ws.cell(r, 1).fill = HEAD
        r += 1
    for i, w in enumerate(widths):
        ws.column_dimensions["ABCDEFG"[i]].width = w
    return ws


def fmt(ws, cells, f):
    for ref in cells:
        ws[ref].number_format = f


def terminal_value():
    wb = Workbook()
    ws = sheet(wb, "Terminal value", [
        ("head", "Inputs", "Value"),
        ("in", "Final-year unlevered FCF ($M)", 100),            # B5
        ("in", "Final-year EBITDA ($M)", 160),                   # B6
        ("in", "WACC", 0.09),                                    # B7
        ("in", "Long-term growth rate (g)", 0.03),               # B8
        ("in", "Exit EV/EBITDA multiple", 10),                   # B9
        ("in", "Years in forecast (n)", 5),                      # B10
        None,
        ("head", "Perpetuity growth method", "Value"),           # 12
        ("", "Terminal value at year n", "=IF(B7>B8,B5*(1+B8)/(B7-B8),NA())"),  # B13
        ("", "Discount factor at year n", "=1/(1+B7)^B10"),     # B14
        ("total", "Present value of TV", "=B13*B14"),            # B15
        ("", "Implied EV/EBITDA multiple", "=B13/B6"),          # B16
        None,
        ("head", "Exit multiple method", "Value"),              # 18
        ("", "Terminal value at year n", "=B6*B9"),             # B19
        ("total", "Present value of TV", "=B19*B14"),            # B20
        ("", "Implied perpetual growth rate", "=(B19*B7-B5)/(B19+B5)"),  # B21
    ])
    fmt(ws, ["B7", "B8", "B21"], "0.0%")
    fmt(ws, ["B5", "B6", "B13", "B15", "B19", "B20"], "#,##0")
    fmt(ws, ["B9", "B16"], '0.0"x"')
    fmt(ws, ["B14"], "0.000")
    wb.save(OUT / "terminal-value-template.xlsx")


def irr_moic():
    wb = Workbook()
    ws = sheet(wb, "IRR and MOIC", [
        ("head", "Simple: one investment, one exit", "Value"),
        ("in", "Equity invested", 400),          # B5
        ("in", "Equity returned at exit", 1100), # B6
        ("in", "Years held", 5),                 # B7
        ("total", "MOIC", "=B6/B5"),             # B8
        ("total", "IRR", "=(B6/B5)^(1/B7)-1"),   # B9
        None,
        ("head", "With interim cash flows", "Cash flow"),  # 11
        ("in", "Year 0 (invest, negative)", -400),   # B12
        ("in", "Year 1", 0),
        ("in", "Year 2", 50),
        ("in", "Year 3", 0),
        ("in", "Year 4", 0),
        ("in", "Year 5", 1050),                      # B17
        ("total", "MOIC (cash in ÷ cash out)", "=SUM(B13:B17)/-B12"),
        ("total", "IRR", "=IRR(B12:B17)"),
    ])
    fmt(ws, ["B9", "B19"], "0.0%")
    fmt(ws, ["B8", "B18"], '0.00"x"')
    wb.save(OUT / "irr-moic-calculator.xlsx")


def wacc():
    wb = Workbook()
    ws = sheet(wb, "WACC", [
        ("head", "Inputs", "Value"),
        ("in", "Equity value", 700),       # B5
        ("in", "Debt value", 300),         # B6
        ("in", "Risk-free rate", 0.04),    # B7
        ("in", "Levered beta", 1.2),       # B8
        ("in", "Equity risk premium", 0.05),  # B9
        ("in", "Pre-tax cost of debt", 0.06),  # B10
        ("in", "Tax rate", 0.25),          # B11
        None,
        ("head", "Output", "Value"),
        ("", "Equity weight", "=B5/(B5+B6)"),     # B14
        ("", "Debt weight", "=B6/(B5+B6)"),       # B15
        ("", "Cost of equity (CAPM)", "=B7+B8*B9"),  # B16
        ("", "After-tax cost of debt", "=B10*(1-B11)"),  # B17
        ("total", "WACC", "=B14*B16+B15*B17"),
    ])
    fmt(ws, ["B7", "B9", "B10", "B11", "B14", "B15", "B16", "B17", "B18"], "0.00%")
    wb.save(OUT / "wacc-calculator.xlsx")


def buyback():
    wb = Workbook()
    ws = sheet(wb, "Buyback accretion", [
        ("head", "Inputs", "Value"),
        ("in", "Net income ($M)", 1000),         # B5
        ("in", "Shares outstanding (M)", 500),   # B6
        ("in", "Share price ($)", 40),           # B7
        ("in", "Cash used for buyback ($M)", 400),  # B8
        ("in", "Interest rate earned on that cash", 0.04),  # B9
        ("in", "Tax rate", 0.25),                # B10
        None,
        ("head", "Output", "Value"),
        ("", "Shares bought back (M)", "=B8/B7"),           # B13
        ("", "After-tax interest lost ($M)", "=B8*B9*(1-B10)"),  # B14
        ("", "EPS before", "=B5/B6"),                       # B15
        ("total", "EPS after", "=(B5-B14)/(B6-B13)"),       # B16
        ("total", "Accretion / (dilution)", "=B16/B15-1"),  # B17
        ("", "Earnings yield (1 ÷ P/E)", "=B5/B6/B7"),      # B18
        ("", "After-tax cost of cash", "=B9*(1-B10)"),      # B19
    ])
    fmt(ws, ["B9", "B10", "B17", "B18", "B19"], "0.0%")
    fmt(ws, ["B15", "B16"], "$0.00")
    fmt(ws, ["B13", "B14"], "#,##0.0")
    wb.save(OUT / "buyback-accretion-calculator.xlsx")


def pro_forma():
    wb = Workbook()
    ws = sheet(wb, "Pro forma balance sheet", [
        ("head", "Deal inputs ($M)", "Value"),
        ("in", "Purchase price for target equity", 900),   # B5
        ("in", "New debt raised", 600),                    # B6
        ("in", "Asset write-up to fair value", 200),       # B7
        ("in", "Tax rate", 0.25),                          # B8
        ("in", "Advisory fees (expensed, paid in cash)", 20),  # B9
        None,
        ("head", "Line", "Buyer", "Target", "Adjustments", "Pro forma"),  # 11
        ("in", "Cash", 500, 100, "=-(B5-B6)-B9", "=SUM(B12:D12)"),         # 12
        ("in", "Other assets", 1500, 700, "=B7", "=SUM(B13:D13)"),        # 13
        ("", "Goodwill", 0, 0, "=B5-(C18+B7-B7*B8)", "=SUM(B14:D14)"),    # 14
        ("total", "Total assets", "=SUM(B12:B14)", "=SUM(C12:C14)", "", "=SUM(E12:E14)"),  # 15
        ("in", "Debt", 600, 200, "=B6", "=SUM(B16:D16)"),                 # 16
        ("in", "Other liabilities", 400, 150, 0, "=SUM(B17:D17)"),        # 17
        ("in", "Shareholders' equity", 1000, 450, "=-C18-B9", "=SUM(B18:D18)"),  # 18
        ("", "Deferred tax liability", 0, 0, "=B7*B8", "=SUM(B19:D19)"),  # 19
        ("total", "Total liabilities + equity", "=SUM(B16:B19)", "=SUM(C16:C19)", "", "=SUM(E16:E19)"),  # 20
        None,
        ("total", "Check (should be 0)", "=B15-B20", "=C15-C20", "", "=E15-E20"),
    ], widths=(40, 14, 14, 16, 14))
    fmt(ws, ["B8"], "0%")
    wb.save(OUT / "pro-forma-balance-sheet.xlsx")


COLS = "BCDEFG"


def dcf():
    wb = Workbook()
    rows = [
        ("head", "Inputs", "Value"),
        ("in", "Revenue, last actual year ($M)", 1000),    # B5
        ("in", "Revenue growth per year", 0.06),           # B6
        ("in", "EBIT margin", 0.15),                       # B7
        ("in", "Tax rate", 0.25),                          # B8
        ("in", "D&A (% of revenue)", 0.04),                # B9
        ("in", "Capex (% of revenue)", 0.05),              # B10
        ("in", "Change in NWC (% of revenue change)", 0.10),  # B11
        ("in", "WACC", 0.09),                              # B12
        ("in", "Terminal growth rate", 0.03),              # B13
        ("in", "Net debt ($M)", 300),                      # B14
        ("in", "Diluted shares (M)", 50),                  # B15
        None,
        ("head", "Year", 1, 2, 3, 4, 5),                   # 17
    ]
    yrs = range(5)
    def line(kind, label, f):
        rows.append((kind, label, *[f(COLS[i], COLS[i - 1] if i else None) for i in yrs]))
    line("", "Revenue", lambda c, p: f"=$B$5*(1+$B$6)^{c}17")                    # 18
    line("", "EBIT", lambda c, p: f"={c}18*$B$7")                                # 19
    line("", "Taxes on EBIT", lambda c, p: f"=-{c}19*$B$8")                      # 20
    line("", "NOPAT", lambda c, p: f"={c}19+{c}20")                              # 21
    line("", "+ D&A", lambda c, p: f"={c}18*$B$9")                               # 22
    line("", "− Capex", lambda c, p: f"=-{c}18*$B$10")                           # 23
    line("", "− Increase in NWC", lambda c, p: f"=-({c}18-{p + '18' if p else '$B$5'})*$B$11")  # 24
    line("total", "Unlevered free cash flow", lambda c, p: f"={c}21+{c}22+{c}23+{c}24")  # 25
    line("", "Discount factor", lambda c, p: f"=1/(1+$B$12)^{c}17")             # 26
    line("", "PV of FCF", lambda c, p: f"={c}25*{c}26")                          # 27
    rows += [
        None,
        ("", "Sum of PV of FCF", "=SUM(B27:F27)"),                   # B29
        ("", "Terminal value (perpetuity growth)", "=F25*(1+B13)/(B12-B13)"),  # B30
        ("", "PV of terminal value", "=B30*F26"),                    # B31
        ("total", "Enterprise value", "=B29+B31"),                   # B32
        ("", "− Net debt", "=-B14"),                                 # B33
        ("total", "Equity value", "=B32+B33"),                       # B34
        ("total", "Value per share ($)", "=B34/B15"),                # B35
        ("", "Terminal value as % of EV", "=B31/B32"),               # B36
        ("", "Implied exit EV/EBITDA", "=B30/(F19+F22)"),            # B37
    ]
    ws = sheet(wb, "DCF", rows, widths=(38, 13, 13, 13, 13, 13))
    fmt(ws, ["B6", "B7", "B8", "B9", "B10", "B11", "B12", "B13", "B36"], "0.0%")
    fmt(ws, [f"{c}{r}" for c in "BCDEF" for r in range(18, 26)] + [f"{c}27" for c in "BCDEF"]
        + ["B29", "B30", "B31", "B32", "B33", "B34"], "#,##0.0")
    fmt(ws, [f"{c}26" for c in "BCDEF"], "0.000")
    fmt(ws, ["B35"], "$0.00")
    fmt(ws, ["B37"], '0.0"x"')
    wb.save(OUT / "dcf-model-template.xlsx")


def lbo():
    wb = Workbook()
    rows = [
        ("head", "Inputs", "Value"),
        ("in", "Entry EBITDA ($M)", 100),            # B5
        ("in", "Entry EV/EBITDA multiple", 10),      # B6
        ("in", "Debt raised (x EBITDA)", 6),         # B7
        ("in", "Fees (% of purchase price)", 0.02),  # B8
        ("in", "Interest rate on debt", 0.08),       # B9
        ("in", "EBITDA growth per year", 0.08),      # B10
        ("in", "Tax rate", 0.25),                    # B11
        ("in", "Capex (% of EBITDA)", 0.15),         # B12
        ("in", "D&A (% of EBITDA)", 0.10),           # B13
        ("in", "Increase in NWC (% of EBITDA)", 0.05),  # B14
        ("in", "Exit EV/EBITDA multiple", 10),       # B15
        None,
        ("head", "Uses", "$M"),                       # 17
        ("", "Purchase enterprise value", "=B5*B6"), # B18
        ("", "Fees", "=B18*B8"),                     # B19
        ("total", "Total uses", "=B18+B19"),         # B20
        ("head", "Sources", "$M"),                    # 21
        ("", "Debt", "=B5*B7"),                      # B22
        ("", "Sponsor equity", "=B20-B22"),          # B23
        ("total", "Total sources", "=B22+B23"),      # B24
        None,
        ("head", "Year", 0, 1, 2, 3, 4, 5),           # 26
    ]
    C = "BCDEFG"
    def line(kind, label, y0, f):
        rows.append((kind, label, y0, *[f(C[i], C[i - 1]) for i in range(1, 6)]))
    line("", "EBITDA", "=B5", lambda c, p: f"={p}27*(1+$B$10)")                      # 27
    line("", "− D&A", "", lambda c, p: f"={c}27*$B$13")                              # 28
    line("", "EBIT", "", lambda c, p: f"={c}27-{c}28")                               # 29
    line("", "− Interest (on opening debt)", "", lambda c, p: f"={p}35*$B$9")        # 30
    line("", "− Taxes", "", lambda c, p: f"=MAX(0,{c}29-{c}30)*$B$11")               # 31
    line("", "Net income", "", lambda c, p: f"={c}29-{c}30-{c}31")                   # 32
    line("", "Cash for debt paydown", "", lambda c, p: f"={c}32+{c}28-{c}27*$B$12-{c}27*$B$14")  # 33
    line("", "Debt repaid", "", lambda c, p: f"=MIN({p}35,{c}33)")                   # 34
    line("total", "Debt, end of year", "=B22", lambda c, p: f"={p}35-{c}34")         # 35
    rows += [
        None,
        ("", "Exit enterprise value", "=G27*B15"),   # B37
        ("", "− Debt at exit", "=-G35"),             # B38
        ("total", "Exit equity value", "=B37+B38"),  # B39
        ("total", "MOIC", "=B39/B23"),               # B40
        ("total", "IRR", "=B40^(1/5)-1"),            # B41
    ]
    ws = sheet(wb, "LBO", rows, widths=(36, 12, 12, 12, 12, 12, 12))
    fmt(ws, ["B8", "B9", "B10", "B11", "B12", "B13", "B14", "B41"], "0.0%")
    fmt(ws, ["B6", "B7", "B15"], '0.0"x"')
    fmt(ws, ["B40"], '0.00"x"')
    fmt(ws, [f"{c}{r}" for c in C for r in range(27, 36)] + ["B37", "B38", "B39"], "#,##0.0")
    wb.save(OUT / "lbo-model-template.xlsx")


def accretion():
    wb = Workbook()
    ws = sheet(wb, "Accretion dilution", [
        ("head", "Buyer", "Value"),
        ("in", "Buyer net income ($M)", 500),         # B5
        ("in", "Buyer shares (M)", 100),              # B6
        ("in", "Buyer share price ($)", 50),          # B7
        ("head", "Target and deal", "Value"),         # 8
        ("in", "Target net income ($M)", 60),         # B9
        ("in", "Purchase price for target equity ($M)", 800),  # B10
        ("in", "% paid in buyer stock", 0.5),         # B11
        ("in", "Interest rate on new debt", 0.06),    # B12
        ("in", "Tax rate", 0.25),                     # B13
        ("in", "Pre-tax synergies ($M)", 0),          # B14
        None,
        ("head", "Output", "Value"),                  # 16
        ("", "New shares issued (M)", "=B10*B11/B7"), # B17
        ("", "New debt ($M)", "=B10*(1-B11)"),        # B18
        ("", "After-tax interest cost ($M)", "=B18*B12*(1-B13)"),  # B19
        ("", "After-tax synergies ($M)", "=B14*(1-B13)"),          # B20
        ("", "Pro forma net income ($M)", "=B5+B9-B19+B20"),       # B21
        ("", "Buyer EPS before", "=B5/B6"),                         # B22
        ("total", "Pro forma EPS", "=B21/(B6+B17)"),                # B23
        ("total", "Accretion / (dilution)", "=B23/B22-1"),          # B24
        ("", "Pre-tax synergies to break even ($M)", "=MAX(0,(B22*(B6+B17)-(B5+B9-B19))/(1-B13))"),  # B25
        None,
        ("", "Buyer P/E", "=B7/B22"),                               # B27
        ("", "P/E paid for target", "=B10/B9"),                     # B28
    ], widths=(40, 16))
    fmt(ws, ["B11", "B12", "B13", "B24"], "0.0%")
    fmt(ws, ["B22", "B23"], "$0.00")
    fmt(ws, ["B17", "B18", "B19", "B20", "B21", "B25"], "#,##0.0")
    fmt(ws, ["B27", "B28"], '0.0"x"')
    wb.save(OUT / "accretion-dilution-template.xlsx")


def three_statement():
    wb = Workbook()
    rows = [
        ("head", "Inputs", "Value"),
        ("in", "Revenue growth per year", 0.08),        # B5
        ("in", "COGS (% of revenue)", 0.60),            # B6
        ("in", "SG&A (% of revenue)", 0.20),            # B7
        ("in", "D&A (% of revenue)", 0.04),             # B8
        ("in", "Capex (% of revenue)", 0.05),           # B9
        ("in", "Interest rate (on opening debt)", 0.06),  # B10
        ("in", "Tax rate", 0.25),                       # B11
        ("in", "Accounts receivable (% of revenue)", 0.10),  # B12
        ("in", "Inventory (% of revenue)", 0.12),       # B13
        ("in", "Accounts payable (% of revenue)", 0.08),  # B14
        ("in", "Debt repaid per year ($M)", 20),        # B15
        ("in", "Dividends per year ($M)", 10),          # B16
        None,
        ("head", "Income statement ($M)", "Year 0", "Year 1", "Year 2", "Year 3"),  # 18
    ]
    C = "BCDE"
    def line(kind, label, y0, f):
        rows.append((kind, label, y0, *[f(C[i], C[i - 1]) for i in range(1, 4)]))
    line("in", "Revenue", 1000, lambda c, p: f"={p}19*(1+$B$5)")          # 19
    line("", "− COGS", "", lambda c, p: f"=-{c}19*$B$6")                  # 20
    line("", "Gross profit", "", lambda c, p: f"={c}19+{c}20")            # 21
    line("", "− SG&A", "", lambda c, p: f"=-{c}19*$B$7")                  # 22
    line("", "− D&A", "", lambda c, p: f"=-{c}19*$B$8")                   # 23
    line("", "EBIT", "", lambda c, p: f"={c}21+{c}22+{c}23")              # 24
    line("", "− Interest", "", lambda c, p: f"=-{p}37*$B$10")             # 25
    line("", "Pre-tax income", "", lambda c, p: f"={c}24+{c}25")          # 26
    line("", "− Taxes", "", lambda c, p: f"=-{c}26*$B$11")                # 27
    line("total", "Net income", "", lambda c, p: f"={c}26+{c}27")         # 28
    rows += [None, ("head", "Balance sheet ($M)", "Year 0", "Year 1", "Year 2", "Year 3")]  # 30
    line("in", "Cash (from cash flow statement)", 100, lambda c, p: f"={c}55")     # 31
    line("in", "Accounts receivable", 100, lambda c, p: f"={c}19*$B$12")           # 32
    line("in", "Inventory", 120, lambda c, p: f"={c}19*$B$13")                     # 33
    line("in", "PP&E (+ capex − D&A)", 500, lambda c, p: f"={p}34-{c}49+{c}23")    # 34
    line("total", "Total assets", "=SUM(B31:B34)", lambda c, p: f"=SUM({c}31:{c}34)")  # 35
    line("in", "Accounts payable", 80, lambda c, p: f"={c}19*$B$14")               # 36
    line("in", "Debt", 300, lambda c, p: f"={p}37-$B$15")                          # 37
    line("", "Shareholders' equity (+ NI − dividends)", "=B35-B36-B37", lambda c, p: f"={p}38+{c}28-$B$16")  # 38
    line("total", "Total liabilities + equity", "=SUM(B36:B38)", lambda c, p: f"=SUM({c}36:{c}38)")  # 39
    line("total", "Check (should be 0)", "=B35-B39", lambda c, p: f"=ROUND({c}35-{c}39,6)")  # 40
    rows += [None, ("head", "Cash flow statement ($M)", "", "Year 1", "Year 2", "Year 3")]  # 42
    line("", "Net income", "", lambda c, p: f"={c}28")                     # 43
    line("", "+ D&A (non-cash)", "", lambda c, p: f"=-{c}23")              # 44
    line("", "− Increase in receivables", "", lambda c, p: f"={p}32-{c}32")  # 45
    line("", "− Increase in inventory", "", lambda c, p: f"={p}33-{c}33")  # 46
    line("", "+ Increase in payables", "", lambda c, p: f"={c}36-{p}36")   # 47
    line("total", "Cash from operations", "", lambda c, p: f"=SUM({c}43:{c}47)")  # 48
    line("", "Capex", "", lambda c, p: f"=-{c}19*$B$9")                    # 49
    line("total", "Cash from investing", "", lambda c, p: f"={c}49")       # 50
    line("", "Debt repaid", "", lambda c, p: "=-$B$15")                    # 51
    line("", "Dividends", "", lambda c, p: "=-$B$16")                      # 52
    line("total", "Cash from financing", "", lambda c, p: f"={c}51+{c}52")  # 53
    line("", "Net change in cash", "", lambda c, p: f"={c}48+{c}50+{c}53")  # 54
    line("total", "Ending cash", "", lambda c, p: f"={p}31+{c}54")         # 55
    ws = sheet(wb, "3-statement model", rows, widths=(40, 12, 12, 12, 12))
    fmt(ws, [f"B{r}" for r in range(5, 15)], "0.0%")
    fmt(ws, [f"{c}{r}" for c in C for r in range(19, 56) if r not in (30, 42)], "#,##0.0;(#,##0.0)")
    wb.save(OUT / "three-statement-model.xlsx")



def comps():
    wb = Workbook()
    peers = [("Peer A", 800, 100, 500), ("Peer B", 1200, 110, 650), ("Peer C", 900, 90, 600),
             ("Peer D", 1500, 125, 700), ("Peer E", 600, 75, 450)]
    rows = [("head", "Peer (made-up)", "EV ($M)", "EBITDA ($M)", "Revenue ($M)", "EV/EBITDA", "EV/Revenue")]  # 4
    for i, (n, ev, e, r) in enumerate(peers):
        k = 5 + i
        rows.append(("in", n, ev, e, r, f"=B{k}/C{k}", f"=B{k}/D{k}"))     # 5-9
    rows += [
        ("total", "25th percentile", "", "", "", "=QUARTILE(E5:E9,1)", "=QUARTILE(F5:F9,1)"),  # 10
        ("total", "Median", "", "", "", "=MEDIAN(E5:E9)", "=MEDIAN(F5:F9)"),                    # 11
        ("total", "75th percentile", "", "", "", "=QUARTILE(E5:E9,3)", "=QUARTILE(F5:F9,3)"),  # 12
        None,
        ("head", "Your company", "Value"),               # 14
        ("in", "EBITDA ($M)", 50),                        # B15
        ("in", "Net debt ($M)", 100),                     # B16
        ("in", "Diluted shares (M)", 20),                 # B17
        None,
        ("head", "Implied value (EV/EBITDA)", "25th pct", "Median", "75th pct"),  # 19
        ("", "Multiple", "=E10", "=E11", "=E12"),                                 # 20
        ("", "Enterprise value ($M)", "=$B$15*B20", "=$B$15*C20", "=$B$15*D20"),  # 21
        ("", "− Net debt", "=-$B$16", "=-$B$16", "=-$B$16"),                      # 22
        ("total", "Equity value ($M)", "=B21+B22", "=C21+C22", "=D21+D22"),       # 23
        ("total", "Value per share ($)", "=B23/$B$17", "=C23/$B$17", "=D23/$B$17"),  # 24
    ]
    ws = sheet(wb, "Trading comps", rows, widths=(30, 12, 13, 14, 12, 12))
    fmt(ws, [f"{c}{r}" for c in "EF" for r in range(5, 13)] + ["B20", "C20", "D20"], '0.0"x"')
    fmt(ws, ["B24", "C24", "D24"], "$0.00")
    fmt(ws, [f"{c}{r}" for c in "BCD" for r in (21, 22, 23)], "#,##0")
    wb.save(OUT / "comps-template.xlsx")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for f in (terminal_value, irr_moic, wacc, buyback, pro_forma, dcf, lbo, accretion, three_statement, comps):
        f()
    print("templates built")

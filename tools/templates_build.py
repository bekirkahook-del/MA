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


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for f in (terminal_value, irr_moic, wacc, buyback, pro_forma):
        f()
    print("templates built")

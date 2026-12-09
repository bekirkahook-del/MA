#!/usr/bin/env python3
"""Makes FAQ answers stand on their own (Nov 22, 2026): answers that opened with "It"/"They"/"That" now name
their subject, so an AI assistant quoting just the answer still makes sense. Only the opening words change; the
facts are untouched. Updates both the visible answer and the FAQPage JSON-LD. Safe to run again.
Run from the repo root: python3 guides/_src/faqfix.py"""
import glob, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ALL = "*"
FIX = [  # (slug or "*", old opening, new opening)
 (ALL, "They charge a management fee on the money they run", "Hedge funds charge a management fee on the money they run"),
 ("belmont-investment-banking", "It placed first against 26 other schools", "Belmont's investment club placed first against 26 other schools"),
 ("best-majors-for-investment-banking", "It can help, but it isn't required.", "A business minor can help, but it isn't required."),
 ("boston-college-investment-banking", "It's a strong semi-target.", "Boston College is a strong semi-target."),
 ("cincinnati-lindner-investment-banking", "They can. A 2025 UC story", "UC co-ops can help. A 2025 UC story"),
 ("corporate-finance-vs-investment-banking", "It's possible but harder than starting in banking.", "Moving from corporate finance to investment banking is possible but harder than starting in banking."),
 ("franklin-marshall-investment-banking", "It takes work, but F&M now funds", "Getting into investment banking from Franklin & Marshall takes work, but F&M now funds"),
 ("goldman-sachs-investment-banking-interview", "It's mostly about your resume", "Goldman's video interview is mostly about your resume"),
 ("hillsdale-investment-banking", "It takes extra networking from a small school", "Getting into banking from Hillsdale takes extra networking"),
 ("how-to-learn-excel-for-investment-banking", "They can help if you finish them", "Online modeling courses can help if you finish them"),
 ("how-to-network-for-investment-banking", "It still helps. Target schools", "Networking still helps at a target school. Target schools"),
 ("how-to-prepare-for-a-coffee-chat", "That's why you write more questions than you need.", "If a coffee chat stalls, use your extra questions: that's why you write more than you need."),
 ("investment-banking-exit-opportunities", "It can, especially for the biggest private equity firms", "The bank you start at can matter, especially for the biggest private equity firms"),
 ("investment-banking-vs-consulting", "It happens, but it is easier to switch early", "Switching between consulting and banking happens, but it is easier to switch early"),
 ("investment-banking-vs-sales-and-trading", "It depends on the group and the firm.", "Work-life balance in banking and sales and trading depends on the group and the firm."),
 ("loyola-marymount-investment-banking", "It has grown to more than $1 million", "LMU's Student Investment Fund has grown to more than $1 million"),
 ("lsu-ourso-investment-banking", "It was valued at $8.5 million", "LSU's Tiger Fund was valued at $8.5 million"),
 ("moelis-investment-banking-interview", "It is a program for select, high-achieving sophomores", "The Moelis Leadership Development Program is for select, high-achieving sophomores"),
 ("penn-state-investment-banking", "It gives you real investing experience", "The Nittany Lion Fund gives you real investing experience"),
 ("private-equity-recruiting-timeline", "It is uncommon at the largest firms", "Going straight into private equity from college is uncommon at the largest firms"),
 ("private-equity-recruiting-timeline", "It helps, because large funds recruit heavily", "A top bank helps, because large funds recruit heavily"),
 ("private-equity-vs-hedge-fund", "It happens, but the skills are different", "Switching between private equity and hedge funds happens, but the skills are different"),
 ("quinnipiac-investment-banking", "They cover three to six companies in a sector", "Quinnipiac portfolio analysts cover three to six companies in a sector"),
 ("rollins-investment-banking", "It takes extra networking, but Rollins business advising", "Getting into banking from Rollins takes extra networking, but Rollins business advising"),
 ("tcnj-investment-banking", "It grew from $120,000 to more than $850,000", "The TCNJ Student Investment Fund grew from $120,000 to more than $850,000"),
 ("uc-davis-investment-banking", "It has been active since 2007", "The UC Davis Finance & Investment Club has been active since 2007"),
 ("valuation-methods-explained", "It estimates how much a financial buyer could pay", "An LBO analysis estimates how much a financial buyer could pay"),
 ("valuation-multiples", "It depends on the industry.", "A good EV/EBITDA multiple depends on the industry."),
 ("washington-and-lee-investment-banking", "It manages nearly $29 million", "The Williams Investment Society manages nearly $29 million"),
 ("what-is-ebitda", "It's a simple way to compare the core profits", "EBITDA is a simple way to compare the core profits"),
 ("what-is-ebitda", "It ignores real costs like buying equipment", "EBITDA ignores real costs like buying equipment"),
 ("why-investment-banking-answer", "That's fine. Focus on what sparked the interest", "Not having a finance background is fine. Focus on what sparked the interest"),
 ("investment-banking-recruiting-timeline", "It's an easy first screen when banks sort many applicants.", "GPA is an easy first screen when banks sort many applicants."),
 ("citi-investment-banking-interview", "Usually 3 back-to-back rooms.", "Citi's Superday is usually 3 back-to-back interview rooms."),
]

def forms(t):
    """The same text as it can appear in the page: raw (JSON-LD) and HTML-escaped in either apostrophe style."""
    h = t.replace("&", "&amp;")
    return {t, h, h.replace("'", "&#x27;"), h.replace("'", "&#39;")}

n = 0
for p in glob.glob(os.path.join(ROOT, "guides", "*", "index.html")):
    slug = p.split(os.sep)[-2]; s = open(p, encoding="utf-8").read(); o = s
    for sl, old, new in FIX:
        if sl not in (ALL, slug): continue
        for of in forms(old):
            # rebuild the matching new form with the same escaping as the old one
            nf = new
            if "&amp;" in of or "&#x27;" in of or "&#39;" in of or of != old:
                nf = new.replace("&", "&amp;")
                if "&#x27;" in of: nf = nf.replace("'", "&#x27;")
                elif "&#39;" in of: nf = nf.replace("'", "&#39;")
            s = s.replace(">" + of, ">" + nf).replace('"text": "' + of, '"text": "' + nf)
    if s != o: open(p, "w", encoding="utf-8").write(s); n += 1
print("pages updated", n)

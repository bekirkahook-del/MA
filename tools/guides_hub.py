#!/usr/bin/env python3
"""Build /guides/ (guides/index.html): the guides hub, organized by career path.

Replaces the old flat wall of cards (Dec 18, 2026). Layout:
  hero + search  ->  career-path board (one row per path: what it is, guide count,
  where to start)  ->  most-searched guides  ->  one section per path, split into
  understand the job / technical questions / fit questions / getting hired  ->
  shared interview skills  ->  banks  ->  tools  ->  schools (A-Z, collapsible).

Every guide page stays linked from here (internal links matter for SEO). Topical
guides not placed in PATHS land in "More guides" and are listed in the output so
they can be placed. Safe to rerun; run after adding guides.
Usage: python tools/guides_hub.py
"""
import html, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
G = ROOT / "guides"
e = lambda s: html.escape(s, quote=True)
SUF = {"-investment-banking": "Investment banking"}  # the other four careers were cut Dec 29, 2026 (see _redirects)
STAGES = [("job", "Understand the job"), ("tech", "Technical questions"), ("fit", "Fit questions"), ("hired", "Getting hired"),
          ("age", "By age, 17 to 21"), ("type", "By type of job"), ("offer", "Offers and full-time jobs"), ("firm", "By firm"), ("city", "By city")]

# key, name, color, what the job is, start-here slug, {stage: [slugs]}
PATHS = [
    ("intern", "Internships", "#E0562B", "Every type, every big firm, and what to do at each age from 17 to 21.", "finance-internships", {
        "age": ["high-school-finance-internships", "finance-internships-for-freshmen", "sophomore-finance-internships", "junior-year-finance-internships",
                "no-internship-junior-year-finance", "finance-internship-after-graduation", "remote-finance-internships", "off-cycle-finance-internships"],
        "type": ["finance-internships", "investment-banking-internship", "private-equity-internship", "hedge-fund-internship", "venture-capital-internship",
                 "consulting-internship", "sales-and-trading-internship", "equity-research-internship", "quant-internship", "restructuring-internship",
                 "private-credit-internship", "asset-management-internship", "wealth-management-internship", "corporate-finance-internship",
                 "corporate-banking-internship", "accounting-internship", "real-estate-private-equity-internship", "family-office-internship",
                 "risk-management-internship", "search-fund-internship"],
        "offer": ["how-to-get-a-return-offer", "no-return-offer-finance", "full-time-investment-banking-recruiting", "finance-jobs-without-internship",
                  "finance-rotational-programs", "exploding-offer-finance", "finance-internship-interview-questions", "finance-internship-resume",
                  "?finance-internships-for-international-students", "?gpa-for-investment-banking", "?hirevue-investment-banking", "?finance-certifications-for-college-students", "?masters-in-finance-for-investment-banking", "?finance-insight-programs", "?finance-programs-for-women", "?how-to-prepare-for-investment-banking-internship", "?student-investment-fund", "?finance-internship-deadlines"],
        "firm": ["goldman-sachs-internship", "jpmorgan-internship", "morgan-stanley-internship", "bank-of-america-internship", "citi-internship",
                 "wells-fargo-internship", "evercore-internship", "lazard-internship", "jefferies-internship", "blackstone-internship", "kkr-internship",
                 "apollo-internship", "blackrock-internship", "citadel-internship", "jane-street-internship", "fidelity-internship", "mckinsey-internship",
                 "bcg-internship", "bain-internship", "deloitte-internship", "pwc-internship", "ey-internship", "kpmg-internship",
                 "?houlihan-lokey-internship", "?moelis-internship", "?pjt-partners-internship", "?centerview-internship", "?perella-weinberg-internship", "?guggenheim-internship", "?william-blair-internship", "?rbc-internship", "?ubs-internship", "?barclays-internship",
                 "?deutsche-bank-internship", "?baird-internship", "?raymond-james-internship", "?piper-sandler-internship", "?point72-internship",
                 "?de-shaw-internship", "?two-sigma-internship", "?bridgewater-internship", "?optiver-internship", "?susquehanna-internship",
                 "?hudson-river-trading-internship", "?imc-internship", "?bain-capital-internship", "?carlyle-internship", "?ares-internship", "?blue-owl-internship", "?vanguard-internship", "?t-rowe-price-internship", "?pimco-internship", "?state-street-internship", "?capital-one-internship", "?american-express-internship", "?pnc-internship", "?truist-internship", "?us-bank-internship", "?charles-schwab-internship", "?northern-trust-internship", "?federal-reserve-internship", "?bloomberg-internship", "?accenture-internship", "?oliver-wyman-internship", "?lek-internship", "?kearney-internship", "?alvarez-and-marsal-internship", "?grant-thornton-internship", "?rsm-internship", "?bdo-internship"],
        "city": ["?finance-internships-nyc", "?finance-internships-chicago", "?finance-internships-boston", "?finance-internships-charlotte",
                 "?finance-internships-dallas", "?finance-internships-houston", "?finance-internships-san-francisco", "?finance-internships-philadelphia", "?finance-internships-atlanta", "?finance-internships-los-angeles"]}),
    ("ib", "Investment banking", "#2448D8", "Advise companies on mergers, acquisitions and raising money.", "how-to-get-into-investment-banking", {
        "job": ["what-is-investment-banking", "what-do-investment-banking-analysts-do", "investment-banking-groups-explained", "bulge-bracket-vs-elite-boutique",
                "investment-banking-hours", "investment-banking-career-path", "investment-banking-exit-opportunities", "what-is-a-pitch-book",
                "what-is-mergers-and-acquisitions", "investment-banking-internship-salary"],
        "tech": ["investment-banking-interview-questions", "accounting-interview-questions", "enterprise-value-vs-equity-value", "valuation-methods-explained",
                 "valuation-multiples", "dcf-interview-questions", "terminal-value-dcf", "wacc-explained", "free-cash-flow-explained", "what-is-ebitda",
                 "net-working-capital-explained", "merger-model-accretion-dilution", "pro-forma-balance-sheet", "ipo-valuation-explained",
                 "dividend-discount-model", "capital-allocation"],
        "fit": ["why-investment-banking-answer", "are-you-ok-with-long-hours-answer", "superday-guide"],
        "hired": ["how-to-get-into-investment-banking", "investment-banking-recruiting-timeline", "investment-banking-recruiting-sophomore-year",
                  "investment-banking-resume", "investment-banking-cover-letter", "how-to-network-for-investment-banking", "cold-email-investment-banking",
                  "non-target-investment-banking", "best-majors-for-investment-banking", "finance-internships-for-freshmen",
                  "investment-banking-for-high-school-students", "how-to-learn-excel-for-investment-banking", "free-investment-banking-interview-prep"]}),
    ("pe", "Private equity", "#16A06A", "Buy companies, make them better and sell them years later.", "what-is-private-equity", {
        "job": ["what-is-private-equity", "private-equity-vs-investment-banking", "private-equity-vs-venture-capital", "private-equity-salary"],
        "tech": ["private-equity-interview-questions", "what-is-an-lbo", "lbo-interview-questions", "paper-lbo-practice-problems", "irr-moic-cheat-sheet",
                 "lbo-value-creation-bridge", "dividend-recap-explained"],
        "fit": ["why-private-equity-answer"],
        "hired": ["private-equity-recruiting-timeline"]}),
    ("hf", "Hedge funds", "#7357F6", "Invest in public markets, betting on stocks rising or falling.", "what-is-a-hedge-fund", {
        "job": ["what-is-a-hedge-fund", "long-short-equity-explained", "private-equity-vs-hedge-fund"],
        "tech": ["hedge-fund-interview-questions-stock-pitch", "how-to-pitch-a-stock-interview"],
        "fit": ["why-hedge-funds-answer"]}),
    ("st", "Sales and trading", "#C98300", "Trade stocks, bonds and other assets for the bank's clients.", "sales-and-trading-interview-questions", {
        "job": ["investment-banking-vs-sales-and-trading"],
        "tech": ["sales-and-trading-interview-questions", "bond-math-interview-questions", "mental-math-finance-interviews"],
        "fit": ["why-sales-and-trading-answer"]}),
    ("er", "Equity research", "#0E8FA8", "Study companies and publish stock ratings for investors.", "equity-research-interview-questions", {
        "job": ["equity-research-vs-investment-banking"],
        "tech": ["equity-research-interview-questions", "how-to-pitch-a-stock-interview", "valuation-multiples"],
        "fit": ["why-equity-research-answer"]}),
    ("co", "Consulting", "#D2477A", "Solve strategy and operations problems for company leaders.", "consulting-case-interview", {
        "job": ["investment-banking-vs-consulting"],
        "tech": ["consulting-case-interview", "profitability-case-interview", "market-sizing-questions"],
        "fit": ["why-consulting-answer"]}),
    ("rx", "Restructuring", "#9A5B22", "Advise companies that can't pay their debts.", "what-is-restructuring-investment-banking", {
        "job": ["what-is-restructuring-investment-banking"],
        "tech": ["restructuring-interview-questions", "bankruptcy-recovery-waterfall"],
        "fit": ["why-restructuring-answer"]}),
    ("sf", "Search funds", "#2E8B8B", "Raise money, buy one small company and run it as CEO.", "what-is-a-search-fund", {
        "job": ["what-is-a-search-fund", "entrepreneurship-through-acquisition", "search-fund-vs-private-equity", "search-fund-vs-independent-sponsor",
                "search-fund-salary"],
        "tech": ["search-fund-interview-questions", "search-fund-economics", "search-fund-returns", "?search-fund-model", "?quality-of-earnings-report", "?how-to-value-a-small-business"],
        "hired": ["search-fund-internship", "how-to-start-a-search-fund", "self-funded-search-fund", "search-fund-investors",
                  "?search-fund-jobs", "?search-fund-accelerators", "?how-to-find-a-business-to-buy", "?letter-of-intent-to-buy-a-business", "?sba-loan-to-buy-a-business", "?seller-financing-explained", "?search-fund-europe"]}),
    ("cf", "Corporate finance", "#5B6B8C", "Manage a company's money from the inside.", "corporate-finance-vs-investment-banking", {
        "job": ["corporate-finance-vs-investment-banking", "corporate-finance-vs-corporate-banking", "corporate-banking-vs-investment-banking",
                "corporate-finance-vs-m-and-a", "capital-allocation"]}),
]
SHARED = ["finance-glossary", "tell-me-about-yourself-finance", "walk-me-through-your-resume", "behavioral-interview-questions-finance", "questions-to-ask-interviewer-finance",
          "coffee-chat-questions", "how-to-prepare-for-a-coffee-chat", "mental-math-finance-interviews", "brain-teasers-finance-interviews", "where-business-grads-go", "finance-major-salary-by-school"]
# Google search clicks, Nov 4 - Dec 18, 2026 (own visit tracker). Refresh when the data moves.
MOST_SEARCHED = ["irr-moic-cheat-sheet", "investment-banking-hours", "private-equity-vs-investment-banking", "wells-fargo-investment-banking-interview",
                 "tell-me-about-yourself-finance", "how-to-get-into-investment-banking"]
TOOLS = ["recruiting-timeline-calculator", "superday-readiness-test", "investment-banking-pay", "finance-career-quiz", "mental-math-test",
         "lbo-calculator", "lbo-template", "excel-templates", "networking-email-generator", "networking-templates", "internship-alerts"]


def meta(f):
    s = f.read_text(encoding="utf-8")
    h1 = re.search(r"<h1>(.*?)</h1>", s, re.S)
    d = re.search(r'<meta name="description" content="([^"]*)"', s)
    clean = lambda t: html.unescape(re.sub(r"<[^>]+>", "", t)).strip()
    return {"t": clean(h1.group(1)) if h1 else f.parent.name, "d": html.unescape(d.group(1)) if d else "", "noindex": "noindex" in s[:4000]}


def load():
    cut = set(re.findall(r"^/guides/([a-z0-9-]+)/ \S+ 301!$", (ROOT / "_redirects").read_text(encoding="utf-8"), re.M))  # pages taken off the site
    pages = {d.name: meta(d / "index.html") for d in G.iterdir() if d.is_dir() and d.name != "_src" and d.name not in cut and (d / "index.html").exists()}
    schools = {l.split("|")[0].strip() for l in (G / "_src" / "scorecard_schools.txt").read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")}
    school_pages, banks, topical = {}, [], {}
    for n, m in pages.items():
        track = next((s for s in SUF if n.endswith(s) and n[:-len(s)] in schools), None)
        if track:
            school_pages.setdefault(track, []).append((n, m))
        elif n.endswith("-investment-banking-interview"):
            banks.append((n, m))
        else:
            topical[n] = m
    return pages, school_pages, banks, topical


def li(slug, m, desc=True):
    d = f'<span class="d">{e(m["d"])}</span>' if desc and m["d"] else ""
    return f'<li data-s><a href="/guides/{slug}/">{e(m["t"])}</a>{d}</li>'


def school_name(m):
    return re.sub(r"^How to get into [a-z ]+? from ", "", m["t"])


CSS = """<style>
:root{--paper:#EEF1F5;--sheet:#fff;--ink:#13203B;--ink-2:#4A5672;--rule:#D3D9E4;--cobalt:#2448D8;--soft:#E3E9FC}
@media (prefers-color-scheme:dark){:root{--paper:#0E1424;--sheet:#161E33;--ink:#E6EAF3;--ink-2:#9AA5BE;--rule:#2A3550;--cobalt:#7C97FF;--soft:#1E2A52}}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font-family:"IBM Plex Sans",system-ui,-apple-system,sans-serif;font-size:16px;line-height:1.55;font-variant-numeric:tabular-nums}
a{color:var(--cobalt)}a:focus-visible,summary:focus-visible,input:focus-visible{outline:3px solid var(--cobalt);outline-offset:2px;border-radius:4px}
.wrap{max-width:1040px;margin:0 auto;padding:0 20px}
header.top{border-bottom:1px solid var(--rule);background:var(--sheet)}header.top .wrap{display:flex;justify-content:space-between;align-items:center;height:60px}
.brand{font-family:Nunito,Archivo,Arial,sans-serif;font-weight:900;letter-spacing:.06em;font-size:26px;color:var(--ink);text-decoration:none}.brand span{color:var(--cobalt)}
.topcta{font-size:14px;font-weight:600;background:var(--cobalt);color:#fff;text-decoration:none;border-radius:99px;padding:8px 16px}
.crumb{font-size:13px;color:var(--ink-2);margin:28px 0 10px}.crumb a{color:var(--ink-2)}
h1{font-family:Archivo,"IBM Plex Sans",sans-serif;font-weight:800;font-size:clamp(34px,6vw,56px);line-height:1.02;letter-spacing:-.025em;margin:0 0 14px;max-width:14ch}
.intro{display:grid;grid-template-columns:1fr minmax(0,340px);gap:28px;align-items:end;margin-bottom:8px}
.intro p{color:var(--ink-2);margin:0 0 6px;max-width:52ch;font-size:17px}
.sheet{display:block;background:var(--ink);color:var(--paper);border-radius:14px;padding:16px 18px;text-decoration:none}
.sheet b{display:block;font-family:Archivo,sans-serif;font-size:18px;line-height:1.25;margin-bottom:4px}.sheet span{font-size:14px;opacity:.8}
.sheet:hover b{text-decoration:underline}
@media (prefers-color-scheme:dark){.sheet{background:var(--soft);color:var(--ink)}}
.gsearch{position:sticky;top:0;z-index:5;background:var(--paper);padding:14px 0 10px;margin:14px 0 6px}
.gsearch .box{position:relative}.gsearch input{width:100%;font:inherit;font-size:17px;color:var(--ink);background:var(--sheet);border:1.5px solid var(--rule);border-radius:12px;padding:13px 44px 13px 16px;outline:none}
.gsearch input:focus{border-color:var(--cobalt);box-shadow:0 0 0 3px var(--soft)}
.gsearch button{position:absolute;right:8px;top:50%;transform:translateY(-50%);border:0;background:none;color:var(--ink-2);font-size:22px;line-height:1;cursor:pointer;padding:6px 8px;display:none}
.gsearch small{display:block;color:var(--ink-2);font-size:13.5px;margin-top:6px;min-height:18px}
/* the path board: the one bold element on the page */
.board{list-style:none;margin:10px 0 0;padding:0;border-top:2px solid var(--ink)}
.board li{display:grid;grid-template-columns:10px minmax(0,1.1fr) minmax(0,1.6fr) 84px minmax(0,1.3fr);gap:0 18px;align-items:center;border-bottom:1px solid var(--rule);padding:14px 0}
.board .bar{align-self:stretch;background:var(--pc);border-radius:3px}
.board .nm{font-family:Archivo,sans-serif;font-weight:800;font-size:clamp(19px,2.4vw,24px);letter-spacing:-.01em;color:var(--ink);text-decoration:none;line-height:1.15}
.board .nm:hover{color:var(--pc)}
.board .what{color:var(--ink-2);font-size:15px}
.board .n{font-family:Archivo,sans-serif;font-weight:800;font-size:22px;text-align:right;line-height:1}.board .n small{display:block;font-family:"IBM Plex Sans",sans-serif;font-weight:400;font-size:12px;color:var(--ink-2);margin-top:3px}
.board .go{font-size:15px}
@media (max-width:760px){.intro{grid-template-columns:minmax(0,1fr)}.board li{grid-template-columns:8px 1fr auto;gap:2px 14px}.board .bar{grid-row:1/4}.board .what,.board .go{grid-column:2/4}.board .n{grid-row:1;grid-column:3}}
h2{font-family:Archivo,sans-serif;font-weight:800;font-size:clamp(24px,3.2vw,32px);letter-spacing:-.015em;line-height:1.1;margin:0 0 6px}
.sec{margin:56px 0 0;padding-top:22px;border-top:6px solid var(--pc,var(--ink))}
.sec>p{color:var(--ink-2);margin:0 0 18px;max-width:60ch}
.stages{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px 34px}
@media (max-width:700px){.stages{grid-template-columns:minmax(0,1fr)}}
h3{font-size:14px;font-weight:600;color:var(--ink-2);margin:0 0 4px;padding-bottom:6px;border-bottom:1px solid var(--rule)}
ul.gl{list-style:none;margin:0;padding:0}ul.gl li{padding:8px 0;border-bottom:1px solid var(--rule)}
ul.gl a{font-weight:600;text-decoration:none;color:var(--ink)}ul.gl a:hover{color:var(--cobalt);text-decoration:underline}
ul.gl .d{display:block;font-size:13.5px;color:var(--ink-2);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.hot{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0 34px}@media (max-width:760px){.hot{grid-template-columns:minmax(0,1fr)}}
.chips{display:flex;flex-wrap:wrap;gap:8px;list-style:none;margin:0;padding:0}
.chips a{display:block;background:var(--sheet);border:1px solid var(--rule);border-radius:8px;padding:8px 12px;text-decoration:none;color:var(--ink);font-weight:600;font-size:15px}
.chips a:hover{border-color:var(--cobalt);color:var(--cobalt)}
.cols{columns:4 180px;column-gap:24px;list-style:none;margin:0;padding:0;font-size:14.5px}
.cols li{break-inside:avoid;padding:3px 0}.cols li.L{font-family:Archivo,sans-serif;font-weight:800;color:var(--ink-2);padding-top:10px;font-size:15px}
.cols a{text-decoration:none}.cols a:hover{text-decoration:underline}
details.trk{border-top:1px solid var(--rule);padding:14px 0}details.trk summary{cursor:pointer;font-weight:600;font-size:17px}
details.trk summary span{color:var(--ink-2);font-weight:400;font-size:14px;margin-left:6px}
details.trk .cols{margin-top:12px}
.empty{color:var(--ink-2);font-size:14.5px;margin:6px 0 0}
footer{border-top:1px solid var(--rule);margin-top:56px;padding:22px 0 40px;font-size:13px;color:var(--ink-2)}
[hidden]{display:none!important}.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
</style>"""

SEARCH_JS = """<script>
(function(){var q=document.getElementById('gq'),x=document.getElementById('gx'),n=document.getElementById('gn');if(!q)return;
var items=[].slice.call(document.querySelectorAll('main [data-s]')).map(function(el){var d=el.closest('details'),k=d?d.querySelector('summary').textContent:'';return{el:el,t:(el.textContent+' '+k).toLowerCase()}});
var groups=[].slice.call(document.querySelectorAll('main [data-g]'));
function run(){var v=q.value.toLowerCase().trim(),w=v.split(/\\s+/).filter(Boolean),c=0,seen={};x.style.display=v?'block':'none';
items.forEach(function(i){var ok=!v||w.every(function(k){return i.t.indexOf(k)>-1});i.el.hidden=!ok;var a=i.el.querySelector('a');if(ok&&v&&a&&!seen[a.href]){seen[a.href]=1;c++}});
[].forEach.call(document.querySelectorAll('main li.L'),function(l){l.hidden=!!v});groups.forEach(function(g){var any=!!g.querySelector('[data-s]:not([hidden])');g.hidden=v?!any:false;if(g.tagName==='DETAILS'&&v&&any)g.open=true});
n.textContent=v?(c?c+' guide'+(c>1?'s':'')+' match':'No guides match. Try a school, a bank or a topic like DCF.'):''}
q.addEventListener('input',run);x.addEventListener('click',function(){q.value='';run();q.focus()});
var m=location.search.match(/[?&]q=([^&]*)/);if(m){q.value=decodeURIComponent(m[1].replace(/\\+/g,' '));run()}
})();
</script>"""

HEAD = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Free Finance Interview Guides: IB, PE, Hedge Funds &amp; Consulting</title><meta property="og:image" content="https://mnaprep.com/img/og/home.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="M&amp;A Prep free finance career guides"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="https://mnaprep.com/img/og/home.jpg"><link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="manifest" href="/manifest.webmanifest"><meta name="robots" content="max-image-preview:large"><link rel="alternate" type="application/rss+xml" title="M&amp;A Prep guides" href="/feed.xml"><meta name="description" content="Free guides to investment banking, private equity, hedge fund, restructuring and consulting interviews, sorted by career path, with real questions."><link rel="canonical" href="https://mnaprep.com/guides/">
<meta property="og:title" content="Free Finance Interview Guides: IB, PE, Hedge Funds &amp; Consulting"><meta property="og:description" content="Free guides to investment banking, private equity, hedge fund, restructuring and consulting interviews, sorted by career path, with real questions."><meta property="og:url" content="https://mnaprep.com/guides/"><meta property="og:type" content="article"><meta property="og:site_name" content="M&amp;A Prep">
<meta name="theme-color" content="#13203B">
<link rel="stylesheet" href="/fonts/fonts.css">
"""


def build():
    pages, school_pages, banks, topical = load()
    # "?slug" = list it only once the page exists
    for *_, stages in PATHS:
        for k, v in stages.items():
            stages[k] = [x.lstrip("?") for x in v if not x.startswith("?") or x[1:] in pages]
    placed = set(SHARED) | set(MOST_SEARCHED)
    for *_, stages in PATHS:
        for v in stages.values():
            placed |= set(v)
    missing = [s for _, _, _, _, st, stages in PATHS for v in stages.values() for s in v + [st] if s not in pages]
    missing += [s for s in SHARED + MOST_SEARCHED if s not in pages]
    if missing:
        raise SystemExit(f"unknown guides in PATHS: {sorted(set(missing))}")
    extra = sorted(s for s in topical if s not in placed)
    total = len(topical) + len(banks)

    ld = ('<script type="application/ld+json">{"@context": "https://schema.org", "@type": "CollectionPage", "name": "M&A Prep guides", '
          '"url": "https://mnaprep.com/guides/"}</script>')
    out = [HEAD + CSS + ld + "</head><body>",
           '<header class="top"><div class="wrap"><a class="brand" href="/">M<span>&amp;</span>A</a><a class="topcta" href="/">Start training</a></div></header>',
           '<main class="wrap"><p class="crumb"><a href="/">M&amp;A Prep</a> › Guides</p>',
           f'<div class="intro"><div><h1>Finance interview guides</h1><p>{total} free guides to the questions you\'ll get and the steps to get hired, '
           f'sorted by career path. Pick a path below or search everything, including {sum(len(v) for v in school_pages.values())} school pages.</p></div>'
           '<a class="sheet" href="/cheat-sheet/"><b>50 IB interview questions, answered</b><span>Free PDF cheat sheet to print or save</span></a></div>',
           '<div class="gsearch" role="search"><div class="box"><input id="gq" type="search" placeholder="Search guides, banks, schools or topics" '
           'aria-label="Search all guides" autocomplete="off"><button id="gx" type="button" aria-label="Clear search">&times;</button></div><small id="gn" aria-live="polite"></small></div>']

    # the board
    rows = []
    for key, name, color, what, start, stages in PATHS:
        uniq = {s for v in stages.values() for s in v}
        rows.append(f'<li style="--pc:{color}"><span class="bar"></span><a class="nm" href="#{key}">{name}</a><span class="what">{what}</span>'
                    f'<span class="n">{len(uniq)}<small>guide{"s" if len(uniq) != 1 else ""}</small></span>'
                    f'<span class="go">Start with <a href="/guides/{start}/">{e(pages[start]["t"])}</a></span></li>')
    out.append(f'<nav aria-label="Career paths" data-g><h2 class="sr">Career paths</h2><ul class="board">{"".join(rows)}</ul></nav>')

    # most searched
    hot = "".join(li(s, pages[s]) for s in MOST_SEARCHED)
    out.append(f'<section class="sec" id="popular" data-g><h2>What people search for most</h2><p>The guides that bring the most readers in from Google.</p>'
               f'<ul class="gl hot">{hot}</ul></section>')

    for key, name, color, what, start, stages in PATHS:
        cols = []
        for sk, sname in STAGES:
            if stages.get(sk):
                cols.append(f'<div data-g><h3>{sname}</h3><ul class="gl">{"".join(li(s, pages[s]) for s in stages[sk])}</ul></div>')
        out.append(f'<section class="sec" id="{key}" style="--pc:{color}" data-g><h2>{name}</h2><p>{what}</p><div class="stages">{"".join(cols)}</div></section>')

    out.append(f'<section class="sec" id="any-path" data-g><h2>For every path</h2><p>Fit questions, networking and interview skills that come up no matter which job you want.</p>'
               f'<ul class="gl hot">{"".join(li(s, pages[s]) for s in SHARED)}</ul></section>')
    if extra:
        out.append(f'<section class="sec" id="more" data-g><h2>More guides</h2><ul class="gl hot">{"".join(li(s, pages[s]) for s in extra)}</ul></section>')

    bank_items = "".join(f'<li data-s><a href="/guides/{s}/">{e(re.sub(" investment banking interview guide$", "", m["t"], flags=re.I))}</a></li>'
                         for s, m in sorted(banks, key=lambda x: x[1]["t"]))
    out.append(f'<section class="sec" id="banks" data-g><h2>Interview guides by bank</h2><p>How each bank interviews: the rounds, what they test and how to prepare.</p>'
               f'<ul class="chips">{bank_items}</ul></section>')

    tool_items = []
    for t in TOOLS:
        f = ROOT / "tools" / t / "index.html"
        if f.exists():
            tool_items.append(f'<li data-s><a href="/tools/{t}/">{e(meta(f)["t"])}</a></li>')
    out.append(f'<section class="sec" id="tools" data-g><h2>Free tools</h2><p>Calculators, tests and templates to use alongside the guides.</p>'
               f'<ul class="chips">{"".join(tool_items)}</ul></section>')

    def az(items):
        rows, last = [], ""
        for s, m in sorted(items, key=lambda x: school_name(x[1]).lower()):
            nm = school_name(m)
            if nm[:1].upper() != last:
                last = nm[:1].upper()
                rows.append(f'<li class="L" aria-hidden="true">{last}</li>')
            rows.append(f'<li data-s><a href="/guides/{s}/">{e(nm)}</a></li>')
        return "".join(rows)

    out.append('<section class="sec" id="schools" data-g><h2>Guides by school</h2><p>How students from each school get into investment banking: '
               'clubs, recruiting and what graduates earn.</p>')
    for sfx, label in SUF.items():
        items = school_pages.get(sfx, [])
        if not items:
            continue
        opn = " open" if sfx == "-investment-banking" else ""
        out.append(f'<details class="trk" data-g{opn}><summary>{label}<span>{len(items)} schools</span></summary><ul class="cols">{az(items)}</ul></details>')
    out.append("</section></main>")
    out.append('<footer><div class="wrap"><a href="/">mnaprep</a> (M&amp;A Prep) is a free, game-style way to train for investment banking, private equity, hedge fund, '
               'restructuring and consulting interviews. <a href="/">Start training</a>.</div></footer>')
    out.append(SEARCH_JS)
    out.append('<script src="/js/hit.js" defer></script><script src="/js/grow.js" defer></script>\n<script src="/js/email.js" defer></script>\n</body></html>\n')
    (G / "index.html").write_text("\n".join(out), encoding="utf-8")
    links = len(set(re.findall(r'href="/guides/([a-z0-9-]+)/"', "\n".join(out))))
    print(f"hub: {len(PATHS)} paths, {len(topical)} topical, {len(banks)} banks, {sum(len(v) for v in school_pages.values())} school pages, "
          f"{links} guides linked of {len(pages)}; unplaced -> More guides: {extra}")


SUF_NAME = SUF


def sfx_of(slug):
    return next(s for s in SUF if slug.endswith(s))


if __name__ == "__main__":
    build()

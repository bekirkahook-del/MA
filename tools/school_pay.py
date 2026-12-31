#!/usr/bin/env python3
"""Puts real graduate pay on every *-investment-banking school page and builds the ranking page.

Why (Dec 29, 2026): the school pages shared 11 blocks word for word and Google visits fell ~90%.
This swaps the copy-paste blocks for each school's own federal numbers. Every figure comes from
guides/_src/scorecard.json (tools/scorecard_extract.py); nothing is typed by hand or estimated.
A figure the government hides is shown as "not published", never filled in.

Per school page: a pay section (majors, US median, rank, nearby schools, admissions), the short
answer and meta description carry the headline number, and the generic timeline table and tips
become one linked line each. Safe to rerun: blocks sit between <!--pay--> markers.

Also builds /guides/finance-major-salary-by-school/ + its CSV, and the pay table on
/guides/best-majors-for-investment-banking/.

Usage: python3 tools/school_pay.py [--date YYYY-MM-DD]
Then:  python3 tools/toc.py && python3 tools/seo_boost.py && python3 tools/guides_hub.py &&
       python3 tools/guideidx.py && python3 tools/llms_build.py
"""
import csv, datetime, html, io, json, math, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
G = ROOT / "guides"
D = json.loads((G / "_src/scorecard.json").read_text(encoding="utf-8"))
S, NAT, CO = D["schools"], D["nat"], D["cohort"]
HUB = "finance-major-salary-by-school"
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
ORDER = ["Finance", "Economics", "Accounting", "Business administration", "General business", "Managerial economics",
         "Management science", "Math", "Applied math", "Statistics", "Computer science",
         "Computer and information science", "Political science", "History"]
BIZ = ("Business administration", "General business")
SAY = {"wharton": "Penn", "nyu-stern": "NYU", "indiana-kelley": "Indiana"}  # the data covers the whole university
PAYCSS = "<style>@media(max-width:520px){.pay th,.pay td{padding:9px 5px;font-size:13.5px}}</style>"
e = lambda s: html.escape(str(s), quote=False)
usd = lambda n: f"${n:,}"
TIMELINE = re.compile(r'<h2[^>]*>Your timeline at .*?(?=<h2)', re.S)  # said the same on every page: now two links in BASICS
TOOLS = re.compile(r'<h2[^>]*>Free tools</h2><ul class="more">.*?</ul>(?=<h2>More free guides)', re.S)  # merged into "More free guides"
STAND = re.compile(r"<h2[^>]*>How to stand out</h2>")
GENERIC_LI = [re.compile(r"<li>Nail the technicals: the three statements, enterprise value, DCF and a paper LBO\. Practice them out loud\.</li>"),
              re.compile(r"<li>Network early with alumni from your school at banks\. A warm intro often decides who gets the first interview\.</li>"),
              re.compile(r'<li>Have a tight 60-second story for "walk me through your resume" and "why investment banking\."</li>')]
NEEDLE = re.compile(r"<h3[^>]*>What actually moves the needle</h3>")  # said the same thing as the h2 right above it
BASICS = ('<!--basics--><p>Everyone needs: <a href="/guides/investment-banking-recruiting-timeline/">the timeline</a> '
          '(<a href="/tools/recruiting-timeline-calculator/">your dates</a>), <a href="/guides/investment-banking-interview-questions/">technicals</a>, '
          '<a href="/guides/how-to-network-for-investment-banking/">networking</a>, <a href="/guides/walk-me-through-your-resume/">your story</a>.</p><!--/basics-->')
BASICS_RE = re.compile(r"<!--basics-->.*?<!--/basics-->", re.S)
TAIL = re.compile(r",? ?(?:(?:the |a )?(?:recruiting )?timeline)?,? (?:and|plus) (?:how to stand out|tips to stand out|tips|the recruiting timeline)\.$")
PAYTAIL = re.compile(r", plus (?:real )?grad pay(?::| of) \$[\d,]+(?: (?:one year|five years) out)?\.$")
# "More free guides" used to be the same 8 links on all 210 pages. Rotate through the banking guides instead,
# so each page is different and every deep guide gets about 35 links.
# Short link text on purpose: the full guide titles were ~40 repeated words on every page.
POOL = {"accounting-interview-questions": "Accounting questions", "dcf-interview-questions": "DCF questions", "lbo-interview-questions": "LBO questions",
        "behavioral-interview-questions-finance": "Behavioral questions", "enterprise-value-vs-equity-value": "Enterprise vs equity value",
        "valuation-methods-explained": "Valuation methods", "valuation-multiples": "Valuation multiples", "terminal-value-dcf": "Terminal value",
        "wacc-explained": "WACC", "free-cash-flow-explained": "Free cash flow", "what-is-ebitda": "EBITDA",
        "net-working-capital-explained": "Net working capital", "merger-model-accretion-dilution": "Accretion and dilution",
        "paper-lbo-practice-problems": "Paper LBO practice", "why-investment-banking-answer": "“Why banking?”", "superday-guide": "Superday guide",
        "investment-banking-resume": "Banking resume", "investment-banking-cover-letter": "Cover letter", "cold-email-investment-banking": "Cold emails",
        "coffee-chat-questions": "Coffee chat questions", "investment-banking-hours": "Banker hours",
        "investment-banking-exit-opportunities": "Exit opportunities", "investment-banking-internship-salary": "Intern pay",
        "bulge-bracket-vs-elite-boutique": "Bulge bracket vs boutique"}
MORE = re.compile(r'<h2>More free guides</h2><ul class="more">.*?</ul>', re.S)


def lead(p):
    """The major to headline: finance, else the business degree, else economics (first with real data)."""
    if p.get("Finance", {}).get("y5"):
        return "Finance"
    b = [m for m in BIZ if p.get(m, {}).get("y1") and p[m]["y5"] and (p[m]["n5"] or 0) >= 30]
    if b:
        return max(b, key=lambda m: p[m]["n5"])
    for k in ("y5", "y1"):  # a one-year economics number beats a five-year math number on a banking page
        for m in ("Economics", "Finance", "Managerial economics", *BIZ):
            if p.get(m, {}).get(k):
                return m
    return next((m for m in ORDER if m in p), None)


LEAD = {s: lead(v["prog"]) for s, v in S.items()}
group = lambda m: "Business" if m in BIZ else m
low = lambda m: "business" if m in BIZ else m.lower()


def h1name(slug):
    t = (G / f"{slug}-investment-banking/index.html").read_text(encoding="utf-8")
    return re.search(r"<h1>How to get into investment banking from (.*?)</h1>", t).group(1)


NAME = {s: h1name(s) for s in S}  # already HTML-escaped
own = lambda n: n + ("’" if n.endswith("s") else "’s")
ordinal = lambda n: f"{n:,}" + ("th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th"))


def miles(a, b):
    la, lo, lb, lp = map(math.radians, (a["lat"], a["lon"], b["lat"], b["lon"]))
    h = math.sin((lb - la) / 2) ** 2 + math.cos(la) * math.cos(lb) * math.sin((lp - lo) / 2) ** 2
    return 3959 * 2 * math.asin(math.sqrt(h))


def when(p):
    return ("y5", "five years") if p["y5"] else ("y1", "one year")


def headline(s):
    """(plain sentence for the short answer, 'value when' for the meta description)"""
    m = LEAD[s]
    p, n = S[s]["prog"][m], SAY.get(s, NAME[s])
    k, w = when(p)
    rank = f", {ordinal(p['rk'])} of {p['of']:,} US schools" if k == "y5" else ""
    return (f"{n} {low(m)} grads earn a median <b>{usd(p[k])}</b> {w} after graduating{rank}, "
            f"per the US Department of Education.", f"{usd(p[k])} {w} out")


def section(s):
    v, m, n = S[s], LEAD[s], SAY.get(s, NAME[s])
    link = f'<a href="https://collegescorecard.ed.gov/school/?{v["id"]}" rel="nofollow">College Scorecard</a>'
    out = []
    if m:
        p = v["prog"][m]
        k, w = when(p)
        nat = NAT[m][k]
        gap = round((p[k] / nat - 1) * 100)
        vs = f"{abs(gap)}% {'above' if gap > 0 else 'below'}" if gap else "level with"
        out.append(f"<h2>How much do {n} {low(m)} grads make?</h2>")
        t = f"<b>{usd(p[k])}</b> is the median {w} after graduating. That is {vs} the US median for {low(m)} majors ({usd(nat)})"
        t += f" and ranks {ordinal(p['rk'])} of {p['of']:,} schools with data." if k == "y5" else "."
        out.append(f"<p>{t}</p>")
        rows = [m] + [x for x in ORDER if x != m and x in v["prog"]]
        cell = lambda x: usd(x) if x else "not published"
        out.append(PAYCSS + '<div class="tbl"><table class="pay"><thead><tr><th>Major</th><th>1 year out</th><th>5 years out</th><th>US, 5 years out</th></tr></thead><tbody>'
                   + "".join(f"<tr><td>{x}</td><td>{cell(v['prog'][x]['y1'])}</td><td>{cell(v['prog'][x]['y5'])}</td><td>{usd(NAT[x]['y5'])}</td></tr>" for x in rows[:6])
                   + "</tbody></table></div>")
        full = [(x, v["prog"][x]["y5"]) for x in rows[:6] if v["prog"][x]["y5"]]
        if len(full) > 1 and k == "y5":
            bx, by = max(full, key=lambda t: t[1])
            nx, ny = max((t for t in full if t[0] != m), key=lambda t: t[1])
            if bx == m:
                out.append(f"<p>{m} pays best of these at {n}: {usd(by - ny)} more a year than {low(nx) if group(nx) != group(m) else nx.lower()} at the five-year mark.</p>")
            else:
                out.append(f"<p>{bx} pays best of these at {n}: {usd(by - p['y5'])} more a year than {low(m) if group(bx) != group(m) else m.lower()} at the five-year mark.</p>")
        near = [(miles(v, S[o]), o) for o in S if o != s and LEAD[o] and group(LEAD[o]) == group(m) and S[o]["prog"][LEAD[o]][k]]
        near = [o for _, o in sorted(near)[:4]]
        if near:
            out.append(f'<h3 style="margin-top:22px">How {n} compares</h3>')
            tr = sorted([s] + near, key=lambda o: -S[o]["prog"][LEAD[o]][k])
            out.append(f'<div class="tbl"><table><thead><tr><th>School</th><th>{group(m)} grads, {"5 years" if k == "y5" else "1 year"} out</th></tr></thead><tbody>'
                       + "".join(f"<tr><td>{'<b>' + n + '</b>' if o == s else f'<a href=/guides/{o}-investment-banking/>{NAME[o]}</a>'.replace('=/', '=\"/').replace('/>', '/\">', 1)}</td><td>{usd(S[o]['prog'][LEAD[o]][k])}</td></tr>" for o in tr)
                       + "</tbody></table></div>")
    else:
        out.append(f"<h2>{n} by the numbers</h2>")
        out.append(f"<p>The federal data has no pay figure for {own(n)} finance, business or economics majors, so we don’t guess one.</p>")
    f = []
    if v["adm"] and v["ug"]:
        f.append(f"{n} admitted {round(v['adm'] * 100)}% of applicants in {CO['adm']} and has {v['ug']:,} undergrads.")
    if None not in v["sat"]:
        a, b, c, d = v["sat"]
        f.append(f"Of new students who sent SAT scores, the middle half got {a}–{b} in reading and {c}–{d} in math.")
    if v["net"]:
        f.append(f"After grants, {'in-state ' if v['pub'] else ''}students with federal aid paid {usd(v['net'])} on average in {CO['net']}, living costs included.")
    if v["grad"]:
        f.append(f"{round(v['grad'] * 100)}% of full-time freshmen finish within six years.")
    if f:
        # SAT, net price and graduation rate are college-admissions facts: only the pages with no pay data show them
        out.append(f"<p>{f[0]}</p>" if m else "<p><b>School facts:</b> " + " ".join(f) + "</p>")
    note = f"Source: {link}, {CO['release']}."
    if m:
        note += " Covers grads with federal aid, in any job."
        if v["shared"]:
            note += f" The pay data combines {own(n)} campuses."
    note += f' <a href="/guides/{HUB}/">Full ranking</a>.'
    out.append(f'<p style="font-size:13px;color:#4A5672">{note}</p>')
    return "<!--pay-->" + "".join(out) + "<!--/pay-->"


def more(s):
    i = sorted(S).index(s)
    P = list(POOL)
    pick = [P[(i + k * 5) % len(P)] for k in range(4)]
    return ('<h2>More free guides</h2><ul class="more">' + "".join(f'<li><a href="/guides/{g}/">{POOL[g]}</a></li>' for g in pick)
            + '<li><a href="/tools/superday-readiness-test/">Superday test</a></li><li><a href="/tools/investment-banking-pay/">Pay by level</a></li></ul>')


def stamp(t, date):
    y, mo, d = map(int, date.split("-"))
    t = re.sub(r'Updated <time datetime="[^"]*">[^<]*</time>', f'Updated <time datetime="{date}">{MON[mo - 1]} {d}, {y}</time>', t, count=1)
    return re.sub(r'("@type": "Article".*?"dateModified": ")[^"]*"', rf'\g<1>{date}"', t, count=1, flags=re.S)


def school_page(s, date):
    f = G / f"{s}-investment-banking/index.html"
    src = t = f.read_text(encoding="utf-8")
    n = NAME[s]
    t = re.sub(r"<!--pay-->.*?<!--/pay-->", "", t, flags=re.S)
    # keep the anchors stable across reruns: toc.py adds id="..." to the h2s afterwards
    t = TOOLS.sub("", TIMELINE.sub("", t))
    anchor = STAND.search(t)
    t = t[:anchor.start()] + section(s) + t[anchor.start():]
    t = NEEDLE.sub("", t)
    if "<!--basics-->" not in t:
        for r in GENERIC_LI:
            t = r.sub("", t)
        i = t.index("</ul>", STAND.search(t).end()) + 5
        t = t[:i] + BASICS + t[i:]
    t = BASICS_RE.sub(lambda _: BASICS, t, count=1)
    if LEAD[s]:
        line, short = headline(s)
        t = re.sub(r"<!--hl-->.*?<!--/hl-->|Recruiting for junior-summer internships starts about 1\.5–2 years ahead\.",
                   lambda _: f"<!--hl-->{line}<!--/hl-->", t, count=1, flags=re.S)
        desc = re.search(r'name="description" content="([^"]*)"', t).group(1)
        base = PAYTAIL.sub("", desc) if PAYTAIL.search(desc) else TAIL.sub("", desc) if TAIL.search(desc) else None
        if base:
            cash = short.split()[0]
            new = next((x for x in (f"{base}, plus real grad pay: {short}.", f"{base}, plus real grad pay: {cash}.", f"{base}, plus grad pay of {cash}.")
                        if len(html.unescape(x)) <= 160), None)
            if new:
                for a, b in ((desc, new), (html.unescape(desc), html.unescape(new))):
                    t = t.replace(a, b)
    assert MORE.search(t), s
    t = MORE.sub(lambda _: more(s), t, count=1)
    if t_nodate(t) != t_nodate(src):
        t = stamp(t, date)
        f.write_text(t, encoding="utf-8")
        return 1
    return 0


def t_nodate(t):
    """Page text without the bits other tools add (TOC, h2 ids), so a rerun with no news changes nothing."""
    return re.sub(r'<nav class="toc".*?</nav>|(?<=<h2) id="[^"]*"', "", t, flags=re.S)


def nice(name):
    name = re.sub(r"[- ]+(Main Campus|Pittsburgh Campus|Seattle Campus|Norman Campus|Campus Immersion)$", "", name)
    return re.sub(r"^The University", "University", name.replace("Texas A & M", "Texas A&M").replace(" in the City of New York", ""))


def rank_rows(m, limit=None, extra=True):
    """Ranked <tr>s. Tied pay shares a rank."""
    out, L = [], D["rank"][m]
    for i, r in enumerate(L):
        rk = next(j for j, q in enumerate(L) if q["y5"] == r["y5"]) + 1
        if limit and rk > limit:
            break
        nm = e(nice(r["name"])) + ("*" if r["multi"] else "")
        if r["slug"]:
            nm = f'<a href="/guides/{r["slug"]}-investment-banking/">{nm}</a>'
        out.append(f"<tr><td>{rk}</td><td>{nm}</td><td>{r['st']}</td><td>{usd(r['y1']) if r['y1'] else '–'}</td><td>{usd(r['y5'])}</td></tr>")
    return "".join(out)


CSS = ("<style>.rk td:nth-child(2),.rk th:nth-child(2){text-align:left}"
       "@media(max-width:520px){.rk th,.rk td{padding:9px 6px;font-size:14px}.rk th:nth-child(3),.rk td:nth-child(3){display:none}}</style>")
HEAD = "<thead><tr><th>Rank</th><th>School</th><th>State</th><th>1 year out</th><th>5 years out</th></tr></thead>"


def major_table():
    ms = sorted((m for m in NAT), key=lambda m: -NAT[m]["y5"])
    return (PAYCSS + '<div class="tbl"><table class="pay"><thead><tr><th>Major</th><th>1 year out</th><th>5 years out</th><th>Middle half, 5 years out</th></tr></thead><tbody>'
            + "".join(f"<tr><td>{m}</td><td>{usd(NAT[m]['y1'])}</td><td>{usd(NAT[m]['y5'])}</td><td>{usd(NAT[m]['lo'])}–{usd(NAT[m]['hi'])}</td></tr>" for m in ms)
            + "</tbody></table></div>")


def hub(date):
    F, E, B = (D["rank"][m] for m in ("Finance", "Economics", "Business administration"))
    n = len(F)
    fin, eco = NAT["Finance"], NAT["Economics"]
    top = [f"{nice(r['name'])} ({usd(r['y5'])})" for r in F[:3]]
    pub = [r for r in F if r["pub"]][:5]
    six = sum(1 for r in F if r["y5"] >= 100000)
    title = f"Finance Major Salary by School: {n} Colleges Ranked"
    h1 = f"Finance major salary by school: {n} colleges ranked"
    desc = f"What finance majors earn 1 and 5 years after graduating at {n} US colleges, from {CO['release']} federal data. Search your school, plus economics and business."
    assert len(desc) <= 160, len(desc)
    url = f"https://mnaprep.com/guides/{HUB}/"
    faqs = [
        ("Which college has the highest paid finance majors?",
         f"The {nice(F[0]['name'])}. Its finance grads earned a median {usd(F[0]['y5'])} five years after graduating, ahead of {nice(F[1]['name'])} at {usd(F[1]['y5'])}."),
        ("How much do finance majors make?",
         f"The US median is {usd(fin['y1'])} one year after a bachelor’s degree and {usd(fin['y5'])} five years after. At five years, the middle half earn {usd(fin['lo'])} to {usd(fin['hi'])}."),
        ("Which public university has the highest paid finance majors?",
         f"{nice(pub[0]['name'])}, at {usd(pub[0]['y5'])} five years out. Next are {nice(pub[1]['name'])} ({usd(pub[1]['y5'])}) and {nice(pub[2]['name'])} ({usd(pub[2]['y5'])})."),
        ("Do finance majors earn more than economics majors?",
         f"They are close. Finance grads earn a median {usd(fin['y5'])} five years out and economics grads {usd(eco['y5'])}. The school you attend moves the number far more than the choice between the two."),
        ("Why isn’t my school on the list?",
         "The government hides small groups to protect privacy, and some schools file finance under a general business degree. Michigan, Berkeley and NYU are examples: look for them in the business and economics tables."),
    ]
    main = f"""<main class="wrap"><p class="crumb"><a href="/">M&amp;A Prep</a> › <a href="/guides/">Guides</a></p><h1>{h1}</h1><p class="upd" style="margin:-6px 0 14px;font-size:13px;color:#4A5672">Updated <time datetime="{date}">x</time> · Written and reviewed by <a href="/about/">the M&amp;A Prep team</a></p><div class="card ans-top" style="border-left:4px solid #2448D8;margin:0 0 22px"><h3 style="margin:0 0 6px">Short answer</h3><p style="margin:0">The median US finance major earns <b>{usd(fin['y1'])}</b> one year after graduating and <b>{usd(fin['y5'])}</b> five years after. The highest-paid finance grads five years out come from {e(top[0])}, {e(top[1])} and {e(top[2])}.</p></div><div class="lede"><p>These are federal numbers built from tax records, not a survey. We ranked every US college with published five-year pay for finance majors.</p><ul><li>{six} of the {n} schools clear $100,000 at five years.</li><li>Highest-paid public schools: {", ".join(e(nice(r['name'])) + f" ({usd(r['y5'])})" for r in pub)}.</li><li>The middle half of all finance grads earn {usd(fin['lo'])} to {usd(fin['hi'])} at five years.</li></ul></div>
<h2>Finance major salary at {n} schools</h2><p><label for="fq">Find your school</label> <input id="fq" type="search" placeholder="Type a school or state (OH)" autocomplete="off" style="font:inherit;padding:10px 12px;border:1px solid var(--rule,#E3E7F0);border-radius:10px;width:100%;max-width:340px"> <span id="fc" role="status" style="font-size:13px;color:#4A5672"></span></p><div class="tbl" style="max-height:640px;overflow:auto" tabindex="0" role="region" aria-label="Finance major salary by school"><table id="ft" class="rk">{HEAD}<tbody>{rank_rows("Finance")}</tbody></table></div><p style="font-size:13px;color:#4A5672">Median pay. Linked schools have a guide on getting into investment banking from there. * = the data combines more than one campus. <a href="/guides/{HUB}/{HUB}.csv" download>Download the table (CSV)</a></p>
<h2>Best-paid economics majors</h2><p>Many top liberal arts and Ivy League schools have no finance major. Their future bankers often study economics, so compare those here. Top 50 of {len(E)} schools.</p><div class="tbl"><table class="rk">{HEAD}<tbody>{rank_rows("Economics", 50)}</tbody></table></div>
<h2>Best-paid business administration majors</h2><p>Some business schools give everyone one business degree instead of a finance major. Top 25 of {len(B):,} schools.</p><div class="tbl"><table class="rk">{HEAD}<tbody>{rank_rows("Business administration", 25)}</tbody></table></div>
<h2>Pay by major, all US schools</h2><p>Medians for bachelor’s grads nationwide, highest first.</p>{major_table()}
<h2>How to read these numbers</h2><div class="card"><ul><li><b>Who is counted:</b> grads who got federal student aid, were working and were not in school that year. Students who paid without federal aid are missing, and that share is large at some private schools.</li><li><b>Which classes:</b> “1 year out” is the classes of {CO['y1']}. “5 years out” is the classes of {CO['y5']}. They are different people, so don’t read the gap as one person’s raise.</li><li><b>What counts as pay:</b> wages, deferred pay and self-employment income from tax records, in {CO['dollars']} dollars.</li><li><b>Every job is included:</b> these are all finance grads, not just bankers. For banker pay, see <a href="/tools/investment-banking-pay/">investment banking pay by level</a>.</li><li><b>Ranking:</b> by five-year median. Campuses that share one federal ID are counted once.</li></ul></div>
<h2>Common questions</h2>{"".join(f'<details><summary>{e(q)}</summary><div class="ans">{e(a)}</div></details>' for q, a in faqs)}
<div class="cta"><p>Your school sets the starting line. Interview skill gets the offer. Practice real questions in 5-minute levels, free.</p><a href="/">Start training free →</a></div><p>Source: US Department of Education, <a href="https://collegescorecard.ed.gov/data/" rel="nofollow">College Scorecard</a>, field of study data, {CO['release']} release.</p>
<h2>More free guides</h2><ul class="more"><li><a href="/guides/where-business-grads-go/">Where business school grads go: placement and pay</a></li><li><a href="/guides/best-majors-for-investment-banking/">Best majors for investment banking</a></li><li><a href="/guides/non-target-investment-banking/">Investment banking from a non-target school</a></li><li><a href="/guides/how-to-get-into-investment-banking/">How to get into investment banking</a></li><li><a href="/guides/investment-banking-internship-salary/">Investment banking internship salary</a></li></ul></main>"""
    # shell (head styles, header, footer) comes from the sister data page
    t = (G / "where-business-grads-go/index.html").read_text(encoding="utf-8")
    t = t[:t.index("<main")] + main + t[t.index("</main>") + 7:]
    ld = lambda o: '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", **o}, ensure_ascii=False) + "</script>"
    org = {"@type": "Organization", "name": "M&A Prep", "alternateName": "mnaprep", "url": "https://mnaprep.com/"}
    og = f"https://mnaprep.com/img/og/{HUB}.jpg"
    schema = (ld({"@type": "Article", "headline": h1, "description": desc, "datePublished": "2026-12-29", "dateModified": date, "mainEntityOfPage": url,
                  "publisher": {**org, "logo": {"@type": "ImageObject", "url": "https://mnaprep.com/favicon-512.png", "width": 512, "height": 512}}, "author": org, "image": og})
              + ld({"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": a, "item": b} for i, (a, b) in enumerate(
                  (("M&A Prep", "https://mnaprep.com/"), ("Guides", "https://mnaprep.com/guides/"), (h1, url)))]})
              + ld({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]})
              + ld({"@type": "Dataset", "name": "Finance major salary by US college", "description": desc, "url": url, "creator": org, "dateModified": date, "isAccessibleForFree": True,
                    "isBasedOn": "https://collegescorecard.ed.gov/data/", "spatialCoverage": "United States",
                    "variableMeasured": ["Median earnings 1 year after a bachelor's degree", "Median earnings 5 years after a bachelor's degree"],
                    "distribution": [{"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": f"{url}{HUB}.csv"}]}))
    t = re.sub(r'<script type="application/ld\+json">.*?</script>', "", t, flags=re.S)
    t = t.replace("</head>", schema + CSS + "</head>", 1)
    t = re.sub(r"<title>.*?</title>", f"<title>{title} | M&amp;A Prep</title>", t)
    t = re.sub(r'https://mnaprep\.com/img/og/[a-z0-9-]+\.jpg"', og + '"', t)
    t = re.sub(r'(property="og:image:alt" content=")[^"]*', rf"\g<1>{h1}", t)
    t = re.sub(r'((?:name="description"|property="og:description") content=")[^"]*', lambda m: m.group(1) + html.escape(desc), t)
    t = re.sub(r'(property="og:title" content=")[^"]*', rf"\g<1>{title}", t)
    t = t.replace("https://mnaprep.com/guides/where-business-grads-go/\"", url + '"')
    t = t.replace("</body>", """<script>(function(){var q=document.getElementById("fq"),c=document.getElementById("fc"),r=[].slice.call(document.querySelectorAll("#ft tbody tr"));q.addEventListener("input",function(){var v=q.value.trim().toLowerCase(),n=0;r.forEach(function(t){var s=t.children[1].textContent.toLowerCase(),st=t.children[2].textContent.toLowerCase(),ok=!v||s.indexOf(v)>-1||st===v;t.hidden=!ok;if(ok)n++});c.textContent=v?(n?n+(n===1?" school":" schools"):"No match. Try the economics or business table below."):""})})();</script></body>""", 1)
    t = stamp(t, date)
    d = G / HUB
    d.mkdir(exist_ok=True)
    f = d / "index.html"
    undate = lambda x: re.sub(r'<script type="application/ld.json">.*?</script>|<style.*?</style>|<time.*?</time>', "", t_nodate(x), flags=re.S)
    if not f.exists() or undate(f.read_text(encoding="utf-8")) != undate(t):
        f.write_text(t, encoding="utf-8")
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["rank", "school", "state", "median_pay_1_year_out", "median_pay_5_years_out", "combines_campuses"])
    for r in F:
        w.writerow([next(j for j, q in enumerate(F) if q["y5"] == r["y5"]) + 1, nice(r["name"]), r["st"], r["y1"] or "", r["y5"], "yes" if r["multi"] else "no"])
    (d / f"{HUB}.csv").write_text(buf.getvalue(), encoding="utf-8")
    sm = ROOT / "sitemap.xml"
    x = sm.read_text(encoding="utf-8")
    if url not in x:
        x = x.replace("</urlset>", f"  <url><loc>{url}</loc><lastmod>{date}</lastmod><changefreq>monthly</changefreq><priority>0.8</priority></url>\n</urlset>")
        sm.write_text(x, encoding="utf-8")


def add_block(slug, before, block, date):
    f = G / slug / "index.html"
    src = f.read_text(encoding="utf-8")
    t = re.sub(r"<!--pay-->.*?<!--/pay-->", "", src, flags=re.S)
    i = re.search(before, t).start()
    t = t[:i] + f"<!--pay-->{block}<!--/pay-->" + t[i:]
    if t_nodate(t) != t_nodate(src):
        f.write_text(stamp(t, date), encoding="utf-8")


def main():
    date = sys.argv[sys.argv.index("--date") + 1] if "--date" in sys.argv else datetime.date.today().isoformat()
    n = sum(school_page(s, date) for s in S)
    hub(date)
    fin, eco, acc = (NAT[m]["y5"] for m in ("Finance", "Economics", "Accounting"))
    add_block("best-majors-for-investment-banking", r'<h2[^>]*>What matters more than the major',
              f"<h2>What each major earns</h2><p>Finance ({usd(fin)}) and economics ({usd(eco)}) grads earn almost the same five years out. Accounting trails at {usd(acc)}. "
              f"These cover all grads with federal aid, not just bankers.</p>{major_table()}"
              f'<p>Pay swings far more by school than by major: <a href="/guides/{HUB}/">see finance major salary at {len(D["rank"]["Finance"])} schools</a>. '
              f"Source: US Department of Education, College Scorecard, {CO['release']}.</p>", date)
    add_block("where-business-grads-go", r'<h2[^>]*>How to read these numbers',
              f'<p>School not here? <a href="/guides/{HUB}/">See finance major salary at {len(D["rank"]["Finance"])} schools</a>, ranked from federal data.</p>', date)
    print(f"{n} school pages updated, hub page + CSV built")


if __name__ == "__main__":
    main()

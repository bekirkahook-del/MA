#!/usr/bin/env python3
"""Makes the 210 *-investment-banking school pages stronger with sourced, school-only facts (Bekir, Dec 29, 2026).

Adds, between markers so it is safe to rerun:
  <!--out-->   who hires the grads      guides/_src/outcomes.json     (each school's own career report; quote + link kept)
  <!--near-->  banks near campus        guides/_src/bankoffices.json  (each bank's own site; miles to the city center)
  <!--size-->  size of the program      guides/_src/degrees.json      (US Dept. of Education, IPEDS completions 2023-24)
and swaps the short answer's shared opening line and the alphabetical school links for ones that fit the school.
No source, no sentence: a school without a fact simply does not get that block. Never type numbers in here.

Usage: python3 tools/school_deep.py [--date YYYY-MM-DD]
Run after tools/school_pay.py, then toc.py, seo_boost.py, guides_hub.py, guideidx.py, llms_build.py.
"""
import datetime, html, json, math, re, sys
import school_pay as P

G, S, NAME, LEAD, e = P.G, P.S, P.NAME, P.LEAD, P.e
load = lambda f: json.loads((G / "_src" / f).read_text(encoding="utf-8"))
OUT, BANKS, DEG = load("outcomes.json"), load("bankoffices.json"), load("degrees.json")
NEARBY, LISTED = 150, 4  # miles that count as near campus; banks named per city
WORD = {4: "Four", 5: "Five", 6: "Six", 7: "Seven", 8: "Eight", 9: "Nine"}
TIER = {"bulge bracket": 0, "elite boutique": 1, "middle market": 2, "regional": 3}
GUIDE = {"JPMorgan": "jpmorgan", "Goldman Sachs": "goldman-sachs", "Morgan Stanley": "morgan-stanley", "Bank of America": "bank-of-america",
         "BofA Securities": "bank-of-america", "Citi": "citi", "Wells Fargo": "wells-fargo", "Evercore": "evercore", "Lazard": "lazard",
         "Moelis": "moelis", "Moelis & Company": "moelis", "PJT Partners": "pjt-partners", "Centerview Partners": "centerview-partners",
         "Jefferies": "jefferies", "J.P. Morgan": "jpmorgan", "JPMorgan Chase": "jpmorgan"}
own = lambda n: n + ("’" if n.endswith("s") else "’s")
say = lambda s: P.SAY.get(s, NAME[s])
plural = lambda n, w: f"{n:,} {w}" + ("" if n == 1 else "s")
wrap = lambda k, h: f"<!--{k}-->{h}<!--/{k}-->"


def names(L):
    return L[0] if len(L) == 1 else ", ".join(L[:-1]) + " and " + L[-1]


def bank(b):
    b2 = e(b)
    return f'<a href="/guides/{GUIDE[b]}-investment-banking-interview/">{b2}</a>' if b in GUIDE else b2


# city -> banks, once
CITY = {}
for b in BANKS["banks"]:
    for k in {(o["city"], o["state"]) for o in b["offices"]}:
        if f"{k[0]}, {k[1]}" in BANKS["places"]:
            CITY.setdefault(k, []).append(b)
for v in CITY.values():
    # small cities: local firms first, they are the ones a student has not heard of. Hubs: best-known first.
    v.sort(key=(lambda b: (TIER[b["type"]], b["bank"])) if len(v) > LISTED else (lambda b: (len(b["offices"]), b["bank"])))


def cities(s):
    """[(miles, city, state, banks)] nearest first."""
    v = S[s]
    return sorted((P.miles(v, dict(zip(("lat", "lon"), BANKS["places"][f"{c}, {st}"]))), c, st, L) for (c, st), L in CITY.items())


def home(s, c, st):
    return (DEG["schools"][s]["city"], S[s]["st"]) == (c, st)


def rows_for(s, C):
    """Up to 5 cities, nearest first: each adds a new bank, and the biggest hub in reach is always there."""
    reach = [c for c in C if c[0] <= NEARBY or home(s, *c[1:3])]
    pick, seen = [], set()
    for c in reach:
        new = {b["bank"] for b in c[3]} - seen
        if new and len(pick) < 5:
            pick.append(c)
            seen |= new
    if reach:
        hub = max(reach, key=lambda c: len(c[3]))
        if hub not in pick:
            pick = pick[:4] + [hub]
    if not pick:
        pick = [C[0]]  # "the closest office we found" must be the closest, however small
    if len(pick) < 3:  # few offices around: add the closest real hubs, not far one-bank towns
        pick += [c for c in C if c not in pick and len(c[3]) >= 3][:3 - len(pick)]
    return sorted(pick, key=lambda c: c[0])


def near(s):
    n, C = say(s), cities(s)
    pick = rows_for(s, C)
    d, c, st, L = pick[0]
    within = {b["bank"] for m, _, _, bs in C if m <= 100 for b in bs}
    if home(s, c, st):
        first = (f"{names([bank(b['bank']) for b in L])} {'has an office' if len(L) == 1 else 'have offices'} right in {c}." if len(L) <= 3
                 else f"{WORD.get(len(L), len(L))} of the investment banks we checked have offices right in {c}.")
    else:
        first = f"The closest investment bank office we found is in {c}, {miles(d)} from campus."
    if len(within) > len(L):
        first += f" Within 100 miles there are {len(within)} banks."
    elif not within:
        first += " None of the banks we checked has an office within 100 miles."
    rows = ""
    for d, c, st, L in pick:
        more = len(L) - LISTED
        rows += f"<tr><td>{e(c)}, {st}</td><td>{'In town' if home(s, c, st) else miles(d).replace('about ', '')}</td><td>{', '.join(bank(b['bank']) for b in L[:LISTED])}{f' and {more} more' if more > 0 else ''}</td></tr>"
    use = "" if within else "Travel is the hard part from here, so ask for calls first and stack visits into one trip. "
    y, mo, dd = BANKS["checked"].split("-")
    return wrap("near", f"<h2>Which investment banks are near {n}?</h2><p>{first}</p>"
                '<style>.near td:nth-child(3),.near th:nth-child(3){text-align:left}@media(max-width:520px){.near th,.near td{padding:9px 5px;font-size:13.5px}}</style>'
                f'<div class="tbl"><table class="near"><thead><tr><th>City</th><th>From campus</th><th>Banks with an office</th></tr></thead><tbody>{rows}</tbody></table></div>'
                f'<p>{use}<a href="/guides/cold-email-investment-banking/">Copy the cold email</a></p>'
                f'<p style="font-size:13px;color:#4A5672">From {len(BANKS["banks"])} banks’ own websites or SEC records, checked {P.MON[int(mo) - 1]} {int(dd)}, {y}. Straight-line miles. Not every office hires interns.</p>')


def miles(d):
    return "about 1 mile" if d < 1.5 else f"about {round(d)} miles"


def size(s):
    n, d, m = say(s), DEG["schools"][s], LEAD[s]
    pct = lambda k: f"{k / d['all'] * 100:.0f}%" if k / d["all"] >= 0.01 else "under 1%"
    t = []
    if d["fin"] >= 10:
        rk = f"the most of any US college ({d['fin_of']} award them)" if d["fin_rk"] == 1 else f"{P.ordinal(d['fin_rk'])} most of the {d['fin_of']} US colleges that award them"
        t.append(f"{n} awarded <b>{d['fin']:,}</b> finance bachelor’s degrees in {DEG['year']}, {rk}.")
        if d["eco"] >= 10:
            t.append(f"Another {d['eco']:,} were in economics, so up to {d['fin'] + d['eco']:,} classmates a year could want the same jobs.")
    elif d["eco"] >= 10:
        t.append(f"{n} awarded <b>{d['eco']:,}</b> economics bachelor’s degrees in {DEG['year']}, {pct(d['eco'])} of its total, and {'none' if not d['fin'] else 'almost none'} under a finance code.")
        if d["bus"] >= 10:
            t.append(f"It also awarded {d['bus']:,} general business degrees, which is where a finance track would be counted.")
    elif d["bus"] >= 10:
        t.append(f"{n} awarded <b>{d['bus']:,}</b> business bachelor’s degrees in {DEG['year']}, {pct(d['bus'])} of its total. It files them under one business code, so finance has no count of its own.")
    if not t:
        return ""
    if d["ms"] >= 5:
        t.append(f"Its finance master’s program ({d['ms']:,} degrees that year) is a second way in if junior-year recruiting does not work out.")
    lead = "finance" if d["fin"] >= 10 else "economics" if d["eco"] >= 10 else "business"
    return wrap("size", f"<h2>How many {n} students compete for finance jobs?</h2><p>{' '.join(t)}</p>"
                f'<p style="font-size:13px;color:#4A5672">Source: US Department of Education, IPEDS completions, counting second majors. <a href="https://nces.ed.gov/collegenavigator/?id={S[s]["id"]}" rel="nofollow">College Navigator</a> shows the latest year and first majors only, so its numbers differ.</p>')


def bold(t):
    """Bold the first figure of a fact (money or percent)."""
    return re.sub(r"(\$[\d,]+(?:\.\d+)?|\d+(?:\.\d+)?%)", r"<b>\1</b>", t, count=1)


def fact(f):
    """Our sentence, plus the employer names when the sentence itself does not carry them."""
    t, L = f["text"], f.get("employers") or []
    if f["kind"] == "employers" and L and not any(x.split()[0].lower() in t.lower() for x in L):
        first, _, rest = t.partition(". ")
        t = f"{first.rstrip('.')}: {names(L).rstrip(chr(46))}." + (f" {rest}" if rest else "")
    return bold(e(t))


def out(s):
    o = OUT.get(s)
    if not o:
        return ""
    rank = {"employers": 0, "industry": 1, "salary": 2, "placement": 3}
    F = sorted(o["facts"], key=lambda f: rank[f["kind"]])
    urls = list(dict.fromkeys(f["url"] for f in F))
    label = e(o["source_label"])
    links = " · ".join(f'<a href="{html.escape(u)}" rel="nofollow">{label if i == 0 else "more"}</a>' for i, u in enumerate(urls))
    return wrap("out", f"<h2>Where {say(s)} graduates go</h2><ul>" + "".join(f"<li>{fact(f)}</li>" for f in F) + "</ul>"
                f'<p>Source (checked <time datetime="{o["checked"]}">{P.MON[int(o["checked"][5:7]) - 1]} {int(o["checked"][8:])}, {o["checked"][:4]}</time>): {links}</p>')


CLUB = {  # card titles that name two things or a class code: use the one a student can join
    "akron": "UA Investment Banking Club", "auburn-harbert": "Auburn Student Investment Fund", "babson": "Babson Finance Association",
    "boston-university-questrom": "BU Finance Club", "denison": "Investment Club", "florida-state": "Student Investment Fund",
    "hamilton": "", "john-carroll": "Dornam Fund", "marist": "Investment Center", "nc-state-poole": "Finance Club",
    "pace-lubin": "Student Managed Investment Portfolio", "temple-fox": "Owl Fund", "ut-austin": "Investment Banking Accelerator", "washu-olin": "",
}
OPEN = re.compile(r'(Short answer</h3><p[^>]*>)(.*?)(?=<!--hl-->|</p>)', re.S)
GROUP = re.compile(r"by joining groups like (.*?) early")


def opening(s, t):
    """The short answer's first line: this school's club, then its closest bank offices."""
    n = say(s)
    old = OPEN.search(t)[2]
    g = GROUP.search(old) or re.search(r"<!--g:(.*?)-->", old)
    g = g[1] if g else ""
    R = rows_for(s, cities(s))
    d, c, st, L = R[0]
    hub = None if d <= 100 else next((r for r in R if len(r[3]) >= 3), None)
    name = CLUB.get(s, g)
    club = f"aim early for the {re.sub('^[Tt]he ', '', name)}" if name else f"get into one of {own(n)} finance clubs or programs early"
    place = f"right in {c}" if home(s, c, st) else f"in {c}, {miles(d)} away"
    who = f"the closest banks: {names([e(b['bank']) for b in L[:2]])}, {place}" if len(L) > 1 else f"the closest bank we found: {e(L[0]['bank'])}, {place}"
    if hub:  # a lone office two hours away is not where a student from here starts
        who = f"banks in {hub[1]}, {miles(hub[0])} away, like {names([e(b['bank']) for b in hub[3][:2]])}"
    return OPEN.sub(lambda m: f"{m[1]}<!--g:{g}-->To get into investment banking from {n}, {club}, then email {who}. ", t, count=1)


ORDERED = sorted(S)
LINKS = re.compile(r'(<h2[^>]*>More school guides</h2><ul class="more">).*?</ul>', re.S)


def links(s):
    """Four closest schools + the next two in the alphabet (so every page keeps links coming in)."""
    near4 = [o for _, o in sorted((P.miles(S[s], S[o]), o) for o in S if o != s)][:4]
    i = ORDERED.index(s)
    for k in range(1, 5):
        o = ORDERED[(i + k) % len(ORDERED)]
        if o not in near4 and len(near4) < 6:
            near4.append(o)
    return "".join(f'<li><a href="/guides/{o}-investment-banking/">Investment banking from {NAME[o]}</a></li>' for o in near4)


def page(s, date):
    f = G / f"{s}-investment-banking/index.html"
    src = t = f.read_text(encoding="utf-8")
    for k in ("out", "near", "size"):
        t = re.sub(rf"<!--{k}-->.*?<!--/{k}-->", "", t, flags=re.S)
    t = opening(s, t)
    i = t.index("<!--pay-->")
    t = t[:i] + out(s) + near(s) + t[i:]
    j = t.index("<!--/pay-->") + len("<!--/pay-->")
    t = t[:j] + size(s) + t[j:]
    assert LINKS.search(t), s
    t = LINKS.sub(lambda m: m[1] + links(s) + "</ul>", t, count=1)
    if P.t_nodate(t) != P.t_nodate(src):
        f.write_text(P.stamp(t, date), encoding="utf-8")
        return 1
    return 0


if __name__ == "__main__":
    day = sys.argv[sys.argv.index("--date") + 1] if "--date" in sys.argv else datetime.date.today().isoformat()
    print(sum(page(s, day) for s in S), "school pages changed;", len(OUT), "with outcomes;", len(BANKS["banks"]), "banks in", len(CITY), "cities")

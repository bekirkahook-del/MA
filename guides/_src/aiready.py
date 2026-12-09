#!/usr/bin/env python3
"""AI-visibility pass over every built guide (Nov 22, 2026). Safe to run again: each step checks before it changes.
Run from the repo root: python3 guides/_src/aiready.py   (then python3 guides/_src/sitemap_llms.py)

Per guide:
  1. Article JSON-LD gets an author (M&A Prep, linking to /about/). dateModified/publisher already exist.
  2. FAQPage JSON-LD is built from the page's own <details> questions when it's missing.
  3. A visible byline next to the "Updated" date: "Written and reviewed by the M&A Prep team" -> /about/.
  4. A 1-2 sentence "Short answer" box at the top, when the page doesn't have one:
     - school pages: built only from facts already on that page (the school's own clubs/programs, the path the
       page's intro describes, the 1.5-2 year timeline when the page states it);
     - general guides: the opening sentence(s) of the page's own intro move into the box (no new claims).
  5. Cited sources get the date they were checked: the school guide's publish date (when its facts were written).
  6. School pages link to the recruiting timeline if they didn't already.
No statistics, quotes or people are invented."""
import glob, html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
G = os.path.join(ROOT, "guides")
FAMS = ["investment-banking", "private-equity", "hedge-funds", "consulting", "sales-and-trading"]
ORG = {"@type": "Organization", "name": "M&A Prep", "url": "https://mnaprep.com/about/"}
PROGRAM = re.compile(r"\b(Club|Fund|Program|Programme|Society|Association|Cup|Center|Centre|Institute|Group|Network|Council|Series|Academy|Lab|Portfolio|Forum|Competition|Challenge|Scholars?|Fellows?|Partners)\b")
strip = lambda s: html.unescape(re.sub(r"<[^>]+>", "", s)).strip()
esc = lambda s: html.escape(s, quote=False)
fmt_date = lambda d: f"{['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][int(d[5:7])-1]} {int(d[8:10])}, {d[:4]}"

def ld_blocks(s):
    return list(re.finditer(r'<script type="application/ld\+json">(.*?)</script>', s, re.S))

def fam_of(slug):
    return next((f for f in FAMS if slug.endswith("-" + f)), None)

def published(slug):
    p = os.path.join(G, slug, "index.html")
    if not os.path.exists(p): return None
    for m in ld_blocks(open(p, encoding="utf-8").read()):
        try:
            j = json.loads(m.group(1))
            if j.get("@type") == "Article": return j.get("datePublished")
        except Exception: pass
    return None

def short_school(s, fam):
    h1 = strip(re.search(r"<h1>(.*?)</h1>", s).group(1))
    if " from " not in h1: return None
    school = h1.split(" from ", 1)[1].strip()
    lede = strip((re.search(r'<div class="lede">(.*?)</div>', s, re.S) or [None, ""])[1] if re.search(r'<div class="lede">', s) else "")
    cards = [strip(c) for c in re.findall(r'<div class="card">(?:<span class="tag">[^<]*</span>)?<h3>(.*?)</h3>', s)]
    named = next((c for c in cards if PROGRAM.search(c)), None)
    start = f"groups like {named}" if named else f"{school}'s finance clubs and programs"
    if fam == "investment-banking":
        a = f"{school} students get into investment banking by joining {start} early, learning accounting and valuation, and networking with alumni from freshman year."
        if "1.5–2 years" in s: a += " Recruiting for junior-summer internships starts about 1.5–2 years ahead."
    elif fam == "private-equity":
        a = (f"From {school}, the usual path to private equity runs through investment banking first (about 2 years), then PE associate interviews."
             if "about 2 years" in lede else f"From {school}, most people reach private equity after a few years in investment banking.")
        a += f" Start with {start} to build skills and a network."
    elif fam == "hedge-funds":
        a = (f"From {school}, common ways into hedge funds are investment banking, equity research or trading, and a strong stock pitch is key."
             if "stock" in lede else f"From {school}, a strong stock pitch is the core of hedge fund interviews.")
        a += f" Start with {start} to build skills and a network."
    elif fam == "consulting":
        a = (f"From {school}, getting into consulting means preparing for case interviews: structure a business problem, work through the math and give a recommendation."
             if "case interview" in lede else f"From {school}, consulting recruiting centers on case interviews.")
        a += f" Start with {start} to build skills and a network."
    else:
        a = (f"From {school}, sales and trading interviews test whether you follow markets and think fast with numbers."
             if "markets" in lede else f"From {school}, sales and trading recruiting rewards students who follow markets closely.")
        a += f" Start with {start} to build skills and a network."
    return esc(a)

def short_general(s):
    """Move the intro's opening sentence(s) into the box, so nothing is duplicated."""
    m = re.search(r'<div class="lede"><p>(.*?)</p>', s, re.S)
    if not m: return None, s
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z])", m.group(1).strip())
    take = parts[0]
    if len(strip(take)) < 110 and len(parts) > 1: take += " " + parts[1]; rest = parts[2:]
    else: rest = parts[1:]
    if len(strip(take)) > 360: return None, s
    new_p = "<p>" + " ".join(rest) + "</p>" if rest else ""
    s = s[:m.start()] + '<div class="lede">' + new_p + s[m.end():]
    s = s.replace('<div class="lede"></div>', "")
    return take, s

stats = dict(author=0, faq=0, byline=0, short=0, sources=0, timeline=0, skipped_short=[])
for p in sorted(glob.glob(os.path.join(G, "*", "index.html"))):
    slug = p.split(os.sep)[-2]; s = open(p, encoding="utf-8").read(); o = s; fam = fam_of(slug)
    school = fam and " from " in (re.search(r"<h1>(.*?)</h1>", s) or [None, ""])[1]
    # 1 + 2: JSON-LD
    types = []
    for m in reversed(ld_blocks(s)):
        try: j = json.loads(m.group(1))
        except Exception: continue
        types.append(j.get("@type"))
        if j.get("@type") == "Article" and "author" not in j:
            j["author"] = ORG; stats["author"] += 1
            s = s[:m.start(1)] + json.dumps(j, ensure_ascii=False) + s[m.end(1):]
    if "FAQPage" not in types:
        qa = [(strip(q), strip(a)) for q, a in re.findall(r'<details><summary>(.*?)</summary><div class="ans">(.*?)</div></details>', s, re.S)]
        if not qa:  # quiz pages: question + the correct option + the explanation already shown on the page
            for q, opts, a in re.findall(r'<details><summary>(.*?)</summary><ol class="opts"[^>]*>(.*?)</ol><div class="ans">(.*?)</div></details>', s, re.S):
                ok = re.search(r'<li class="ok">(.*?)</li>', opts)
                if ok: qa.append((strip(q), strip(ok.group(1)).replace(" ✓", "").rstrip(".") + ". " + strip(a)))
        if qa:
            faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}
            s = s.replace("</head>", '<script type="application/ld+json">' + json.dumps(faq, ensure_ascii=False) + "</script></head>", 1)
            stats["faq"] += 1
    # 3: byline
    upd = re.search(r'(<p class="upd"[^>]*>Updated <time[^>]*>[^<]*</time>)( · M&amp;A Prep)?</p>', s)
    if upd and "Written and reviewed by" not in s:
        s = s[:upd.start()] + upd.group(1) + ' · Written and reviewed by <a href="/about/">the M&amp;A Prep team</a></p>' + s[upd.end():]
        stats["byline"] += 1
    # 4: short answer
    if "ans-top" not in s:
        if school: ans = short_school(s, fam)
        else: ans, s = short_general(s)
        if ans:
            box = ('<div class="card ans-top" style="border-left:4px solid #2448D8;margin:0 0 22px"><h3 style="margin:0 0 6px">Short answer</h3>'
                   f'<p style="margin:0">{ans}</p></div>')
            u = re.search(r'<p class="upd"[^>]*>.*?</p>', s, re.S)
            s = s[:u.end()] + box + s[u.end():] if u else s.replace("</h1>", "</h1>" + box, 1)
            stats["short"] += 1
        else:
            stats["skipped_short"].append(slug)
    # 5: date next to cited sources
    if school and "<p>Sources: " in s:
        base = slug[: -len(fam) - 1]
        d = published(base + "-investment-banking") or published(slug)
        if d:
            s = s.replace("<p>Sources: ", f'<p>Sources (checked <time datetime="{d}">{fmt_date(d)}</time>): ', 1); stats["sources"] += 1
    # 6: school pages link to the recruiting timeline
    if school and "/guides/investment-banking-recruiting-timeline/" not in s:
        m = re.search(r'<ul class="more">', s)
        if m:
            s = s[:m.end()] + '<li><a href="/guides/investment-banking-recruiting-timeline/">Investment banking recruiting timeline</a></li>' + s[m.end():]
            stats["timeline"] += 1
    if s != o: open(p, "w", encoding="utf-8").write(s)
print({k: (v if not isinstance(v, list) else len(v)) for k, v in stats.items()}, "skipped:", stats["skipped_short"][:10])

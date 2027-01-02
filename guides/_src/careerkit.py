#!/usr/bin/env python3
"""Shared helpers for the internship and search fund guides (Dec 22, 2026).

Reuses the page builder in topclusters.py and adds what these pages need:
  sources()   a numbered "Sources" list, so every pay figure and date can be checked
  openings()  a table of tracked openings from data/wire.json. It is written into the
              page at build time (works for crawlers), and js/openings.js refreshes it
              from the live file on GitHub, so it stays current without a deploy
  run()       build a set of guides, then wire hub, parents, sitemap and feed

Used by internships.py, firms.py and searchfunds.py. Not run on its own.
"""
import datetime, html, json, re

import topclusters as tc
from topclusters import tbl, card, problem, script_block, ROOT, G  # noqa: F401 (re-exported)

e = lambda s: html.escape(str(s), quote=True)
DATE = tc.DATE
WIRE = json.loads((ROOT / "data" / "wire.json").read_text(encoding="utf-8"))
# outside pages that came down after we read them (job posts mostly). Written by tools/career_linkcheck.py
_g = ROOT / "guides" / "_src" / "career_gone.json"
GONE = set(json.loads(_g.read_text(encoding="utf-8"))) if _g.exists() else set()


def drop_gone(slug, sections):
    """A source that came down keeps its name but loses the dead link, and says so.
    Anywhere else a dead link means a closed job sits in the page text: stop the build."""
    if not GONE:
        return sections
    out, bad = [], []
    for h, b in sections:
        def li(m):
            return m[0] if html.unescape(m[1]) not in GONE else (
                "<li>" + m[2] + m[3] + " (posting since taken down)</li>")
        b = re.sub(r'<li><a href="([^"]+)" rel="noopener">(.*?)</a>(.*?)</li>', li, b) if h.startswith("Sources") else b
        bad += [(h, u) for u in re.findall(r'href="(https?://[^"]+)"', b) if html.unescape(u) in GONE]
        out.append((h, b))
    assert not bad, (slug, "closed or dead links outside Sources", bad)
    return out


def p(*t):
    return "".join(f"<p>{x}</p>" for x in t)


def ul(*items):
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def ol(*items):
    return "<ol>" + "".join(f"<li>{i}</li>" for i in items) + "</ol>"


def a(slug, text):
    return f'<a href="/guides/{slug}/">{text}</a>'


def sources(*rows, note=""):
    """rows: (name, url) or (name, url, what it supports)"""
    li = "".join(f'<li><a href="{e(r[1])}" rel="noopener">{e(r[0])}</a>{": " + r[2] if len(r) > 2 else ""}</li>' for r in rows)
    n = note or "Checked in December 2026 and again in January 2027. Firms change dates and pay without notice, so confirm on the official page before you rely on a number."
    return f'<ol style="font-size:14.5px;padding-left:20px;margin:0 0 8px">{li}</ol><p style="font-size:14px;color:var(--ink-2,#4A5672)">{n}</p>'


def mail(subject, body):
    return (f'<div class="card" style="border-left:4px solid var(--c-green,#16A06A)"><span class="tag">Subject: {subject}</span>'
            + "".join(f'<p style="margin:0 0 8px">{x}</p>' for x in body.split("\n")) + "</div>")


def qa(rows):
    """Interview questions with answers behind a click."""
    return "".join(f'<details><summary>{q}</summary><div class="ans">{x}</div></details>' for q, x in rows)


# ------------------------------------------------------------- tracked openings
def _rows(cats=(), firm="", text=""):
    out = []
    for r in WIRE["APP_OPEN"]:
        name, prog, cat, status, when, label, dead = (r + [""] * 9)[:7]
        if cats and cat not in cats:
            continue
        if firm and not re.search(firm, name, re.I):
            continue
        if text and not re.search(text, f"{name} {prog}", re.I):
            continue
        if dead and dead < DATE:
            continue
        out.append((0 if status == "open" else 1, dead or "9999", when or "9999", name, prog, status, label, dead))
    out.sort()
    return out


def _nice(iso):
    y, m, d = map(int, iso.split("-"))
    return f"{tc.MON[m - 1]} {d}, {y}"


def _stat(st, label):
    """Same wording as stat() in js/openings.js"""
    w = "Open" if st == "open" else "Expected"
    return e(label) if label.startswith("Open") else w + (": " + e(label) if label else "")


def openings(cats=(), firm="", text="", limit=12, title="Openings we're tracking right now"):
    """Section body. Filters go in data- attributes so js/openings.js can redo the same query live."""
    rows = _rows(cats, firm, text)
    asof = WIRE.get("APP_OPEN_DATE", "")
    body = "".join(
        f'<tr><td>{e(n)}</td><td>{e(pr)}</td><td>{_stat(st, lb)}</td>'
        f'<td>{_nice(dd) if dd else "Not listed"}</td></tr>' for _, _, _, n, pr, st, lb, dd in rows[:limit])
    body = body.replace(" – ", " to ").replace("–", " to ")
    if not body:
        body = '<tr><td colspan="4">Nothing in this category is open or dated right now. Set an alert below and we\'ll email you when that changes.</td></tr>'
    return (f'<div class="tbl" data-openings data-cats="{e(",".join(cats))}" data-firm="{e(firm)}" data-text="{e(text)}" data-limit="{limit}">'
            f'<table><thead><tr><th>Firm</th><th>Program</th><th>Status</th><th>Deadline</th></tr></thead><tbody>{body}</tbody></table></div>'
            f'<p style="font-size:14px;color:var(--ink-2,#4A5672)" data-openings-note>From the M&amp;A Prep tracker, updated {e(asof)}. Many firms take a posting down at midnight before its end date, so apply a day early. '
            '"Expected" dates are estimates based on past cycles. Always confirm on the firm\'s own site.</p>'
            '<p><a href="/?utm_source=guide&amp;utm_campaign=openings#recruit"><b>See every tracked opening</b></a> or '
            '<a href="/tools/internship-alerts/"><b>get new ones by email</b></a>, free.</p>')


# ------------------------------------------------------------- build
def run(guides, mark, cta=None):
    """Build `guides` with topclusters' page assembly, then wire them into the site."""
    raw_titles, raw_build = tc.titles, tc.build

    def titles():
        return {k: html.unescape(v) for k, v in raw_titles().items()}

    def build(g, css, T):
        s = raw_build(g, css, T)
        c = g.get("cta") or cta
        if c:
            old = '<div class="cta"><p>Practice these questions with instant feedback, free.</p><a href="/">Start training</a></div>'
            assert old in s
            s = s.replace(old, f'<div class="cta"><p>{c[0]}</p><a href="/?utm_source=guide&amp;utm_campaign={g["slug"]}&amp;cta=end{c[2] if len(c) > 2 else ""}">{c[1]}</a></div>')
        # these tables hold sentences, not just numbers: left-aligned text reads better on a phone
        s = s.replace("</head>", '<style>main .tbl th,main .tbl td{text-align:left;vertical-align:top}'
                      '@media(max-width:560px){main .tbl th,main .tbl td{padding:9px 9px;font-size:14px;line-height:1.45}}</style></head>', 1)
        # the same sources as Article "citation", so AI search can see where a figure comes from
        src = [b for h, b in g["sections"] if h.startswith("Sources")]
        cites = [(html.unescape(re.sub(r"<[^>]+>", "", n)), html.unescape(u)) for b in src
                 for u, n in re.findall(r'<li><a href="(https?://[^"]+)"[^>]*>(.*?)</a>', b)]
        def cite(m):
            d = json.loads(m[1])
            for x in (d.get("@graph", [d]) if isinstance(d, dict) else d):
                if x.get("@type") == "Article" and cites:
                    x["citation"] = [{"@type": "CreativeWork", "name": n, "url": u} for n, u in cites[:20]]
            return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False).replace("</", "<\\/") + "</script>"
        s = re.sub(r'<script type="application/ld\+json">(.*?)</script>', cite, s, flags=re.S)
        if "data-openings" in s:
            s = s.replace("</body>", '<script src="/js/openings.js" defer></script>\n</body>', 1)
        return s

    raw_link = tc.link_parents

    def link_parents(T):
        """The pillar already links its children in tables, so only list children it does not mention."""
        keep = tc.GUIDES
        tc.GUIDES = [g for g in keep if f'href="/guides/{g["slug"]}/"' not in (G / g["parent"] / "index.html").read_text(encoding="utf-8")]
        try:
            return raw_link(T)
        finally:
            tc.GUIDES = keep

    tc.titles, tc.build, tc.link_parents, tc.GUIDES, tc.MARK = titles, build, link_parents, guides, mark
    words = {}
    for g in guides:
        g["sections"] = drop_gone(g["slug"], g["sections"])
        assert len(g["title"]) <= 65, (g["slug"], "title", len(g["title"]))
        t = " ".join([*g["lede"], g["short"], *(h + " " + c for h, c in g["sections"]), *(q + " " + x for q, x in g["faqs"])])
        words[g["slug"]] = len(re.sub(r"<[^>]+>", " ", t).split())
    tc.main()
    lo = sorted(words.items(), key=lambda x: x[1])
    print(f"words: min {lo[0]}, max {lo[-1]}, average {sum(words.values()) // len(words)}")

#!/usr/bin/env python3
"""Add an "On this page" table of contents to guide pages.

Why: Gap Finder (tools/bots/state/gaps/GAPS.md) shows 0% of our pages have a
TOC vs 37% avg at rivals. A TOC helps readers jump, and Google can show
"jump to" links in results.

What it does, per guides/*/index.html:
- finds content <h2>s (skips "More free guides" style footers)
- needs >= MIN_H2 of them, else skips the page
- gives each h2 a stable id (slug) if it has none
- puts <nav class="toc"> right before the first content h2
- adds one small <style id="toc-css"> in <head>

Safe to rerun: old TOC + style are removed and rebuilt. No text is invented;
the TOC only lists the page's own headings.

Usage:
  python3 tools/toc.py            # write changes
  python3 tools/toc.py --dry      # report only
  python3 tools/toc.py --check    # exit 1 if any page needs a TOC (for bots)
"""
import html
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
GUIDES = ROOT / "guides"
MIN_H2 = 3
SKIP_HEAD = re.compile(r"^(more free guides|related guides|keep reading|more guides)\b", re.I)

CSS = (
    '<style id="toc-css">'
    ".toc{background:var(--sheet,#fff);border:1px solid var(--rule,#E3E7F0);border-radius:14px;"
    "padding:12px 18px;margin:0 0 22px;font-size:15px}"
    ".toc>p{margin:0 0 6px;font-weight:700;font-size:13px;letter-spacing:.04em;text-transform:uppercase;"
    "color:var(--ink-2,#4A5672)}"
    ".toc ol{margin:0;padding-left:20px}.toc li{margin:3px 0}"
    ".toc a{color:var(--cobalt,#2448D8);text-decoration:none}.toc a:hover{text-decoration:underline}"
    "main h2[id]{scroll-margin-top:72px}"
    "@media print{.toc{display:none}}"
    "</style>"
)

OLD_NAV = re.compile(r'<nav class="toc"[^>]*>.*?</nav>', re.S)
# A TOC someone wrote by hand (e.g. class="card toc"): leave the page alone.
HAND_TOC = re.compile(r'<nav class="(?!toc")[^"]*\btoc\b')
OLD_CSS = re.compile(r'<style id="toc-css">.*?</style>', re.S)
H2 = re.compile(r"<h2(\s[^>]*)?>(.*?)</h2>", re.S)
TAG = re.compile(r"<[^>]+>")


def slug(text, used):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60].strip("-") or "section"
    base, n = s, 2
    while s in used:
        s = f"{base}-{n}"
        n += 1
    used.add(s)
    return s


def process(src):
    """Return (new_html, n_items) or (None, reason)."""
    if HAND_TOC.search(src):
        return None, "hand-made TOC"
    doc = OLD_CSS.sub("", OLD_NAV.sub("", src))
    m_main = re.search(r"<main\b[^>]*>", doc)
    if not m_main:
        return None, "no <main>"
    start = m_main.end()
    end = doc.find("</main>", start)
    end = len(doc) if end == -1 else end
    body = doc[start:end]

    used = set(re.findall(r'\sid="([^"]+)"', doc))
    items, out, pos, first_at = [], [], 0, None
    for m in H2.finditer(body):
        attrs, inner = m.group(1) or "", m.group(2)
        label = html.unescape(TAG.sub("", inner)).strip()
        if not label or SKIP_HEAD.match(label):
            continue
        idm = re.search(r'\sid="([^"]+)"', attrs)
        if idm:
            hid = idm.group(1)
            new_tag = m.group(0)
        else:
            hid = slug(label, used)
            new_tag = f'<h2{attrs} id="{hid}">{inner}</h2>'
        if first_at is None:
            first_at = len("".join(out)) + (m.start() - pos)
        out.append(body[pos:m.start()])
        out.append(new_tag)
        pos = m.end()
        items.append((hid, label))
    out.append(body[pos:])
    if len(items) < MIN_H2:
        return None, f"{len(items)} h2"

    new_body = "".join(out)
    lis = "".join(f'<li><a href="#{h}">{html.escape(t)}</a></li>' for h, t in items)
    nav = f'<nav class="toc" aria-label="On this page"><p>On this page</p><ol>{lis}</ol></nav>'
    new_body = new_body[:first_at] + nav + new_body[first_at:]
    doc = doc[:start] + new_body + doc[end:]
    doc = doc.replace("</head>", CSS + "</head>", 1) if "</head>" in doc else doc
    return doc, len(items)


def main():
    dry = "--dry" in sys.argv or "--check" in sys.argv
    changed = skipped = same = 0
    reasons = {}
    for f in sorted(GUIDES.glob("*/index.html")):
        if f.parent.name.startswith("_"):
            continue
        src = f.read_text(encoding="utf-8")
        new, info = process(src)
        if new is None:
            skipped += 1
            reasons[info] = reasons.get(info, 0) + 1
            continue
        if new == src:
            same += 1
            continue
        changed += 1
        if not dry:
            f.write_text(new, encoding="utf-8")
    verb = "need TOC" if dry else "updated"
    print(f"toc: {changed} {verb}, {same} already ok, {skipped} skipped {reasons}")
    if "--check" in sys.argv and changed:
        sys.exit(1)


if __name__ == "__main__":
    main()

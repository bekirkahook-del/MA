#!/usr/bin/env python3
"""Keep llms.txt complete and build llms-full.txt for AI answer engines.

llms.txt: hand-written entries are kept; any indexable guide or tool page that
is missing gets added to the right section from its own <title>/description.
Free Excel templates get their own section.
llms-full.txt: plain-text copy of every indexable guide (school pages excluded,
they are listed in llms.txt), so an AI crawler can read the whole library in
one fetch. Rerun after adding pages: python3 tools/llms_build.py
"""
import html, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://mnaprep.com"


def meta(s):
    t = re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S)
    t = html.unescape(re.sub(r"<[^>]+>", "", t.group(1))).strip() if t else ""
    d = re.search(r'name="description" content="([^"]*)"', s)
    return t, html.unescape(d.group(1)) if d else ""


def text(s):
    m = s[s.find("<main"):s.find("</main>")] if "<main" in s else s
    m = re.sub(r"<(script|style|nav|form|footer)\b.*?</\1>", " ", m, flags=re.S)
    m = re.sub(r'<section class="calcbox">.*?</section>', " ", m, flags=re.S)
    m = re.sub(r"<h2[^>]*>\s*(Quick quiz|More free guides).*", " ", m, flags=re.S)
    m = re.sub(r"</(p|h1|h2|h3|li|tr|summary|div)>", "\n", m)
    m = re.sub(r"<h2[^>]*>", "\n## ", m)
    m = re.sub(r"<h3[^>]*>", "\n### ", m)
    m = re.sub(r"<li[^>]*>", "- ", m)
    m = re.sub(r"</t[dh]>", " | ", m)
    m = html.unescape(re.sub(r"<[^>]+>", "", m))
    lines = [re.sub(r"[ \t]+", " ", l).strip() for l in m.splitlines()]
    out, prev = [], ""
    for l in lines:
        if l and l != prev:
            out.append(l)
        prev = l
    return "\n".join(out)


def indexable(p):
    s = p.read_text(encoding="utf-8")
    return None if re.search(r'name="robots"[^>]*noindex', s) else s


def main():
    llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
    guides, schools, tools = [], [], []
    for p in sorted(ROOT.glob("guides/*/index.html")):
        s = indexable(p)
        if s is None:
            continue
        slug = p.parent.name
        (schools if slug.endswith("-investment-banking") and "Investment banking from" in llms + meta(s)[0]
         or re.search(r"^How to get into investment banking from", meta(s)[0]) else guides).append((slug, s))
    for p in sorted(ROOT.glob("tools/*/index.html")):
        s = indexable(p)
        if s and "canonical" in s and p.parent.name not in ("embed",):
            tools.append((p.parent.name, s))

    def missing(items, prefix):
        rows = []
        for slug, s in items:
            url = f"{BASE}/{prefix}/{slug}/"
            if url not in llms:
                t, d = meta(s)
                rows.append(f"- [{t}]({url}): {d}")
        return rows

    def add(section_head, rows):
        nonlocal llms
        if not rows:
            return
        i = llms.index(section_head)
        j = llms.find("\n## ", i + len(section_head))
        j = len(llms) if j < 0 else j
        llms = llms[:j].rstrip("\n") + "\n" + "\n".join(rows) + "\n" + llms[j:]

    g_rows = missing(guides, "guides")
    if g_rows and "### More guides" not in llms:
        llms = llms.replace("\n## Free tools", "\n### More guides\n\n## Free tools", 1)
    add("### More guides", g_rows)
    add("## Free tools", missing(tools, "tools"))
    add("## Investment banking by school", missing(schools, "guides"))

    tpl = re.findall(r'\("([^"]+)", "([^"]+)", "([^"]+\.xlsx)",\s*"([^"]+)"',
                     (ROOT / "tools/excel_hub_build.py").read_text(encoding="utf-8"))
    sec = "## Free Excel templates\n" + f"All listed at {BASE}/tools/excel-templates/ . Free .xlsx files with live formulas, no sign-up.\n" + \
        "\n".join(f"- [{n}]({BASE}/templates/{f}): {w}" for _, n, f, w in tpl) + "\n"
    llms = re.sub(r"## Free Excel templates\n.*?(?=\n## )", "", llms, flags=re.S)
    llms = llms.replace("\n## Investment banking by school", "\n" + sec + "\n## Investment banking by school", 1)
    if "llms-full.txt" not in llms:
        llms = llms.rstrip("\n") + f"\n- [Full text of every guide]({BASE}/llms-full.txt): one plain-text file for AI tools\n"
    llms = re.sub(r"\n{3,}", "\n\n", llms)  # each run used to leave one more blank line
    (ROOT / "llms.txt").write_text(llms, encoding="utf-8")

    parts = ["# M&A Prep: full text of the guides\n", f"Source: {BASE}/ . Free finance interview prep. Each section is one guide; cite the URL given.\n"]
    for slug, s in guides:
        t, d = meta(s)
        parts.append(f"\n\n---\n\n# {t}\nURL: {BASE}/guides/{slug}/\n{d}\n\n{text(s)}")
    (ROOT / "llms-full.txt").write_text("".join(parts), encoding="utf-8")
    print(f"llms.txt: +{len(g_rows)} guides; llms-full.txt: {len(guides)} guides, {sum(len(p) for p in parts) // 1024} KB")


if __name__ == "__main__":
    main()

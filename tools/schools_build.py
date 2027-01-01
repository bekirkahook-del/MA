#!/usr/bin/env python3
"""Builds /schools/: one phone-first page where people from our school-list posts look up their school.

Why (Jan 1, 2027): the winning TikToks are school lists (112k, 54k, 48k views) and sent about 0 people to the site,
because nothing on the site matched what they had just watched. Every number comes from our own data files
(U.S. Dept. of Education College Scorecard); nothing is typed here. noindex: it is for social visitors, not Google.
Never add social/rankings/data/millions25.csv here before Jan 27, 2027: it is the answer to the nightly countdown.

Usage: python3 tools/schools_build.py   (rerun after any change to the csv files; tests/schoolspage.test.mjs checks it)
"""
import csv, json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
D = ROOT / "social/rankings/data"
rows = lambda f: list(csv.DictReader(open(D / f"{f}.csv", encoding="utf-8")))
n = lambda v: round(float(v)) if v not in ("", None) else None
pct = lambda v: round(float(v) * 100, 1) if v not in ("", None) else None
SC = json.loads((ROOT / "guides/_src/scorecard.json").read_text(encoding="utf-8"))["schools"]
# short names and guide links: the same list the "your plan" card uses, so ?plan=<name> always matches
line = re.search(r"const SCH=(\[.*?\]);\n", (ROOT / "js/schoolplan.js").read_text(encoding="utf-8"), re.S).group(1)
SHORT = {r[1]: r[0] for r in json.loads(line)}
BYID = {}
for slug, s in SC.items():
    BYID.setdefault(str(s["id"]), (slug, s))
clean = lambda s: re.sub(r"[- ](Main Campus|Campus)$", "", s).strip()

S = {}
def add(r):
    u = r["unitid"]
    slug, sc = BYID.get(u, (None, None))
    x = S.setdefault(u, {"n": SHORT.get(slug) or clean(r["name"]), "f": clean(r["name"]), "b": "Business majors"})
    for k, c, fn in (("p1", "pay_1yr", n), ("p5", "pay_5yr", n), ("sat", "sat_avg", n), ("adm", "admit_rate", pct), ("st", "state", str)):
        if r.get(c) and x.get(k) is None: x[k] = fn(r[c])
    if slug and slug in SHORT: x["g"] = slug
    if sc:
        x.setdefault("st", sc["st"])
        if x.get("adm") is None and sc.get("adm"): x["adm"] = pct(sc["adm"])
    return x
for r in rows("ourtop50"):
    x = add(r)
    if int(r["rank"]) <= 50: x["top"] = int(r["rank"])
for r in rows("confpay"):
    x = add(r); x["c"], x["cr"] = r["conference"], int(r["rank"])
for r in rows("bystate"): add(r)
for r in rows("openpay"): add(r)
# the other guide schools: one major's pay, named on the card so it is never read as all business majors
for u, (slug, s) in BYID.items():
    if u in S or slug not in SHORT: continue
    for m in ("Finance", "Business administration", "General business", "Economics"):
        p = s["prog"].get(m) or {}
        if p.get("y1") or p.get("y5"):
            S[u] = {"n": SHORT[slug], "f": clean(s["name"]), "b": m + " majors", "p1": p.get("y1"), "p5": p.get("y5"), "adm": pct(s.get("adm")), "st": s["st"], "g": slug}
            break
# federal data covers the whole university, so name the university; k keeps the name the plan card knows
SAY = {"wharton": "Penn", "nyu-stern": "NYU", "indiana-kelley": "Indiana"}
for x in S.values():
    if x.get("g") in SAY: x["k"], x["n"] = x["n"], SAY[x["g"]]
L = sorted(({k: v for k, v in x.items() if v is not None} for x in S.values()), key=lambda x: x["n"])
data = json.dumps(L, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
html = (ROOT / "tools/schools_page.html").read_text(encoding="utf-8")
(ROOT / "schools/index.html").write_text(html.replace("__DATA__", data).replace("__COUNT__", str(len(L))), encoding="utf-8", newline="\n")
print(len(L), "schools ->", "schools/index.html", len(html) + len(data), "bytes")

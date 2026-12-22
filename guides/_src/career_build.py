#!/usr/bin/env python3
"""Build every internship, firm, age and search fund guide in one pass (Dec 22, 2026).

The pages link to each other across files, so they are built together:
  searchfunds.py   search funds and buying a business
  int_front.py     internships by type: banking, PE, hedge funds, VC, quant, ...
  int_corp.py      internships by type: asset and wealth management, corporate, accounting, risk, ...
  int_age.py       by age 17 to 21: high school, sophomore, junior, no internship, remote, off-cycle
  int_offer.py     juniors and seniors: return offers, full-time, no offer, resume, interview questions
  firms_banks.py   firms_buyside.py   firms_consulting.py   one page per firm
  MORE             second batch: more firms, 10 cities, 10 how-to pages, 10 more search fund pages

Usage: python3 guides/_src/career_build.py [--date YYYY-MM-DD] [--partial]
  --first    only the first batch (MODULES)
  --partial  build what exists and drop links to pages that are not written yet (testing only)
Then run the steps in README "Career guides".
"""
import importlib, re, sys

import careerkit as ck

MODULES = ["searchfunds", "int_front", "int_corp", "int_age", "int_offer", "firms_banks", "firms_buyside", "firms_consulting"]
# second batch: built when the file is there
MORE = ["firms_banks2", "firms_banks3", "firms_buyside2", "firms_buyside3", "firms_corp", "firms_consulting2", "searchfunds2", "int_city", "int_more"]
MARK = "<!-- built by guides/_src/career_build.py -->"


def collect(partial):
    out = []
    for m in MODULES + [x for x in MORE if (ck.G / "_src" / f"{x}.py").exists() and "--first" not in sys.argv]:
        if not (ck.G / "_src" / f"{m}.py").exists():
            if partial:
                continue
            raise SystemExit(f"missing {m}.py")
        out += importlib.import_module(m).GUIDES
    slugs = [g["slug"] for g in out]
    dup = {s for s in slugs if slugs.count(s) > 1}
    assert not dup, dup
    if partial:
        have = set(slugs) | {d.name for d in ck.G.iterdir() if d.is_dir()}
        strip = lambda t: re.sub(r'<a href="/guides/([a-z0-9-]+)/">(.*?)</a>', lambda x: x[0] if x[1] in have else x[2], t)
        for g in out:
            g["related"] = [r for r in g["related"] if r in have]
            g["sections"] = [(h, strip(b)) for h, b in g["sections"]]
            g["faqs"] = [(q, strip(x)) for q, x in g["faqs"]]
            g["lede"] = [strip(x) for x in g["lede"]]
            if g["parent"] not in have:
                g["parent"] = "investment-banking-recruiting-timeline"
    # parents first, so a child never points at a page that is not on disk yet
    done, order = set(), []
    known = {g["slug"]: g for g in out}
    def add(g):
        if g["slug"] in done:
            return
        done.add(g["slug"])
        if g["parent"] in known:
            add(known[g["parent"]])
        order.append(g)
    for g in out:
        add(g)
    return order


if __name__ == "__main__":
    ck.run(collect("--partial" in sys.argv), MARK)

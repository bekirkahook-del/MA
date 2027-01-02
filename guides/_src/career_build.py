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

Usage: python3 guides/_src/career_build.py [--date YYYY-MM-DD] [--first]
  --first    only the first batch (MODULES)
Links to a planned page that is not written yet lose the link and keep the text; the build prints them.
First check the outside links (python3 tools/career_linkcheck.py): a closed job outside a Sources list stops the build.
Then run the steps in README "Career guides".
"""
import importlib, re, sys

import careerkit as ck

MODULES = ["searchfunds", "int_front", "int_corp", "int_age", "int_offer", "firms_banks", "firms_buyside", "firms_consulting"]
# second batch: built when the file is there
MORE = ["firms_banks2", "firms_banks3", "firms_buyside2", "firms_buyside3", "firms_corp", "firms_consulting2", "searchfunds2", "int_city", "int_more"]
MARK = "<!-- built by guides/_src/career_build.py -->"


def collect():
    out = []
    for m in MODULES + [x for x in MORE if (ck.G / "_src" / f"{x}.py").exists() and "--first" not in sys.argv]:
        out += importlib.import_module(m).GUIDES
    slugs = [g["slug"] for g in out]
    dup = {s for s in slugs if slugs.count(s) > 1}
    assert not dup, dup
    have = set(slugs) | {d.name for d in ck.G.iterdir() if (d / "index.html").exists()}
    gone = {}
    def strip(t, who):
        def one(x):
            if x[1] in have:
                return x[0]
            gone.setdefault(x[1], set()).add(who)
            return x[2]
        return re.sub(r'<a href="/guides/([a-z0-9-]+)/">(.*?)</a>', one, t)
    for g in out:
        w = g["slug"]
        g["related"] = [r for r in g["related"] if r in have or gone.setdefault(r, set()).add(w)]
        g["sections"] = [(h, strip(x, w)) for h, x in g["sections"]]
        g["faqs"] = [(q, strip(x, w)) for q, x in g["faqs"]]
        g["lede"] = [strip(x, w) for x in g["lede"]]
        assert g["parent"] in have, (w, "parent", g["parent"])
    if gone:
        print("links dropped, page not written yet:", {k: len(v) for k, v in sorted(gone.items())})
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
    ck.run(collect(), MARK)

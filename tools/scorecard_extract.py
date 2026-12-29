#!/usr/bin/env python3
"""Turn the US Dept. of Education College Scorecard files into guides/_src/scorecard.json.

Get the two "most recent" zips from https://collegescorecard.ed.gov/data/ and unzip them:
  Most-Recent-Cohorts-Institution.csv      (admissions, size, net price)
  Most-Recent-Cohorts-Field-of-Study.csv   (median pay by school and major)
Then:  python3 -I tools/scorecard_extract.py INSTITUTION.csv FIELD_OF_STUDY.csv
and :  python3 tools/school_pay.py

guides/_src/scorecard_schools.txt maps each guide slug to the exact federal school name
(hand-checked; a third column pins the state when two schools share a name).
Check the cohort years in the data dictionary at /files/ (NOT the old copy under /assets/)
and update COHORT below when a new release comes out.
"""
import collections, csv, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
COHORT = {"release": "October 2026", "y1": "2021 and 2022", "y5": "2017 and 2018", "dollars": 2024,
          "adm": "fall 2024", "net": "2024-25"}
CIP = {"5208": "Finance", "4506": "Economics", "5206": "Managerial economics", "5203": "Accounting",
       "5202": "Business administration", "5201": "General business", "5213": "Management science",
       "2701": "Math", "2703": "Applied math", "2705": "Statistics", "1107": "Computer science",
       "1101": "Computer and information science", "4510": "Political science", "5401": "History"}
LISTS = ("Finance", "Economics", "Business administration")


def num(v, f=int):
    try:
        return f(float(v))
    except (TypeError, ValueError):
        return None


def main(inst, fos):
    rows = list(csv.DictReader(open(inst, encoding="utf-8-sig", errors="replace")))
    info = {r["UNITID"]: r for r in rows}
    byname = collections.defaultdict(list)
    for r in rows:
        byname[r["INSTNM"].strip().lower()].append(r)
    S = {}
    for line in (ROOT / "guides/_src/scorecard_schools.txt").read_text(encoding="utf-8").splitlines():
        p = line.strip().split("|")
        hit = [r for r in byname[p[1].lower()] if len(p) < 3 or r["STABBR"] == p[2]]
        assert len(hit) == 1, f"{p}: {len(hit)} matches"
        S[p[0]] = hit[0]
    ids = {r["UNITID"]: s for s, r in S.items()}
    prog, nat = collections.defaultdict(dict), {}
    pay, campuses = collections.defaultdict(dict), collections.defaultdict(set)
    for x in csv.DictReader(open(fos, encoding="utf-8-sig", errors="replace")):
        campuses[x["OPEID6"]].add(x["UNITID"])
        if x["CREDLEV"] != "3" or x["CIPCODE"] not in CIP:
            continue
        m, y1, y5 = CIP[x["CIPCODE"]], num(x["EARN_MDN_1YR"]), num(x["EARN_MDN_5YR"])
        n = {"y1": num(x["EARN_MDN_1YR_NAT"]), "y5": num(x["EARN_MDN_5YR_NAT"]),
             "lo": num(x["EARN_P25_5YR_NAT"]), "hi": num(x["EARN_P75_5YR_NAT"])}
        if n["y5"]:
            assert nat.setdefault(m, n) == n, m
        if y5 or y1:
            # campuses that share one federal ID (OPEID6) carry one shared number: count them once
            o = pay[m].setdefault(x["OPEID6"], {"y1": y1, "y5": y5, "u": []})
            assert (o["y1"], o["y5"]) == (y1, y5), x["INSTNM"]
            o["u"].append((x["UNITID"], x["INSTNM"], num(x["IPEDSCOUNT2"]) or 0))
        if x["UNITID"] in ids:
            prog[ids[x["UNITID"]]][m] = {"y1": y1, "n1": num(x["EARN_COUNT_WNE_1YR"]), "y5": y5,
                                         "n5": num(x["EARN_COUNT_WNE_5YR"]), "op": x["OPEID6"]}
    out = {"cohort": COHORT, "nat": nat, "schools": {}, "rank": {}}
    order = {m: sorted((o["y5"] for o in d.values() if o["y5"]), reverse=True) for m, d in pay.items()}
    for s, r in S.items():
        ops = {p["op"] for p in prog[s].values()}
        shared = sum(1 for o in ops for u in campuses[o]
                     if u in info and u != r["UNITID"] and (num(info[u]["UGDS"]) or 0) > 0)
        ps = {}
        for m, p in prog[s].items():
            if not (p["y1"] or p["y5"]):
                continue
            p.pop("op")
            if p["y5"]:
                p["rk"], p["of"] = order[m].index(p["y5"]) + 1, len(order[m])
            ps[m] = p
        pub = r["CONTROL"] == "1"
        out["schools"][s] = {
            "id": int(r["UNITID"]), "name": r["INSTNM"], "st": r["STABBR"], "pub": pub,
            "lat": round(float(r["LATITUDE"]), 3), "lon": round(float(r["LONGITUDE"]), 3),
            "adm": num(r["ADM_RATE"], float), "ug": num(r["UGDS"]), "grad": num(r["C150_4"], float),
            "sat": [num(r[k]) for k in ("SATVR25", "SATVR75", "SATMT25", "SATMT75")],
            "net": num(r["NPT4_PUB"] if pub else r["NPT4_PRIV"]), "shared": shared, "prog": ps}
    for m in LISTS:
        L = []
        for o in pay[m].values():
            if not o["y5"]:
                continue
            u = max(o["u"], key=lambda t: (t[0] in ids, t[2]))
            L.append({"name": u[1], "st": info[u[0]]["STABBR"] if u[0] in info else "", "y1": o["y1"], "y5": o["y5"],
                      "slug": ids.get(u[0]), "multi": len({t[0] for t in o["u"]}) > 1,
                      "pub": u[0] in info and info[u[0]]["CONTROL"] == "1"})
        out["rank"][m] = sorted(L, key=lambda t: (-t["y5"], t["name"]))
    (ROOT / "guides/_src/scorecard.json").write_text(
        json.dumps(out, ensure_ascii=False, separators=(",", ":")).replace('},"', '},\n"').replace("},{", "},\n{") + "\n", encoding="utf-8")
    print(len(S), "schools;", {m: len(L) for m, L in out["rank"].items()})


if __name__ == "__main__":
    main(*sys.argv[1:3])

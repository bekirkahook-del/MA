#!/usr/bin/env python3
"""Builds the three data files behind tools/school_deep.py. Nothing in them is typed by hand.

  degrees.json      python3 -I tools/school_deep_data.py degrees C2024_a.csv HD2024.csv
                    (IPEDS "Completions" and campus city, https://nces.ed.gov/ipeds/datacenter/data/C2024_A.zip and HD2024.zip)
  bankoffices.json  python3 -I tools/school_deep_data.py banks banks.json 2025_Gaz_place_national.txt 2025_Gaz_cousubs_national.txt YYYY-MM-DD
                    (offices read off each bank's own site; head offices of Goldman Sachs, JPMorgan, Morgan Stanley, Citi, Houlihan Lokey,
                    PJT, Perella Weinberg and Raymond James from their SEC record, data.sec.gov/submissions; US Census place coordinates)
  outcomes.json     python3 -I tools/school_deep_data.py outcomes YYYY-MM-DD g1.json g2.json ...
                    (facts read off each school's own career report; "quote" is the proof, never shown on the site)
                    python3 -I tools/school_deep_data.py add YYYY-MM-DD g1.json ...  adds schools and keeps the rest
"""
import collections, csv, json, pathlib, re, sys

SRC = pathlib.Path(__file__).resolve().parent.parent / "guides/_src"
SCH = json.loads((SRC / "scorecard.json").read_text(encoding="utf-8"))["schools"]


def save(f, o):
    (SRC / f).write_text(json.dumps(o, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")


def degrees(path, header):
    ids = {str(v["id"]): s for s, v in SCH.items()}
    kinds = {"fin": r"52\.08\d\d$", "eco": r"45\.06\d\d$|52\.0601$", "bus": r"52\.0[12]\d\d$"}
    n, every = {s: collections.Counter() for s in SCH}, collections.Counter()
    for r in csv.DictReader(open(path, encoding="utf-8-sig", errors="replace")):
        r = {k.strip(): v.strip() for k, v in r.items()}
        c, k, lvl = r["CIPCODE"].strip("'"), int(r["CTOTALT"] or 0), r["AWLEVEL"]
        if lvl == "5" and re.match(kinds["fin"], c):
            every[r["UNITID"]] += k
        s = ids.get(r["UNITID"])
        if not s:
            continue
        if lvl == "5":
            for key, rx in kinds.items():
                if re.match(rx, c):
                    n[s][key] += k
            if c == "99" and r["MAJORNUM"] == "1":
                n[s]["all"] += k
        if lvl == "7" and re.match(kinds["fin"], c):
            n[s]["ms"] += k
    rank = sorted((v for v in every.values() if v), reverse=True)
    city = {ids[r["UNITID"]]: r["CITY"].strip() for r in csv.DictReader(open(header, encoding="utf-8-sig", errors="replace")) if r["UNITID"] in ids}
    out = {}
    for s in SCH:
        out[s] = {"city": city[s], **{k: n[s][k] for k in ("fin", "eco", "bus", "ms", "all")}}
        if out[s]["fin"]:
            out[s]["fin_rk"], out[s]["fin_of"] = rank.index(out[s]["fin"]) + 1, len(rank)
    save("degrees.json", {"year": "2023-24", "schools": out})
    print(len(out), "schools")


KIND = re.compile(r" (city|town|village|CDP|borough|township|municipality|urban county|consolidated government|unified government|metropolitan government|metro government)?( ?\(balance\))?$")
MERGED = {"Nashville, TN": "Nashville-Davidson", "Louisville, KY": "Louisville/Jefferson", "Lexington, KY": "Lexington-Fayette",
          "Boise, ID": "Boise City", "Augusta, GA": "Augusta-Richmond"}  # the Census files these under a joint name


def banks(path, places, townships, checked):
    P = {}
    for gaz in (places, townships):  # townships only fill names the places file does not have (Radnor, PA)
        for r in csv.DictReader(open(gaz, encoding="utf-8-sig"), delimiter="|"):
            r = {k.strip(): (v or "").strip() for k, v in r.items()}
            P.setdefault((KIND.sub("", r["NAME"]), r["USPS"]), [round(float(r["INTPTLAT"]), 3), round(float(r["INTPTLONG"]), 3)])
    L, use, miss = json.load(open(path, encoding="utf-8")), {}, set()
    for b in L:
        for o in b["offices"]:
            o["city"] = {"Coconut Grove": "Miami", "Tysons Corner": "Tysons"}.get(o["city"], o["city"])  # neighbourhood -> its city
            k = f"{o['city']}, {o['state']}"
            hit = P.get((o["city"], o["state"]))
            if k in MERGED:
                hit = next((v for (c, st), v in P.items() if st == o["state"] and c.startswith(MERGED[k])), hit)
            if hit:
                use[k] = hit
            else:
                miss.add(k)
    save("bankoffices.json", {"checked": checked, "places": dict(sorted(use.items())), "banks": L})
    print(len(L), "banks;", len(use), "cities; no coordinates:", sorted(miss))


def add(checked, *files):
    """Same input as outcomes, but keeps the schools already in the file."""
    outcomes(checked, *files, keep=json.loads((SRC / "outcomes.json").read_text(encoding="utf-8")))


def outcomes(checked, *files, keep=None):
    out = dict(keep or {})
    for f in files:
        for r in json.load(open(f, encoding="utf-8")):
            assert r["slug"] in SCH and r["slug"] not in out, r["slug"]
            if r.get("facts"):
                out[r["slug"]] = {"checked": checked, "source_label": r["source_label"], "facts": r["facts"]}
    save("outcomes.json", dict(sorted(out.items())))
    print(len(out), "schools;", sum(len(o["facts"]) for o in out.values()), "facts")


if __name__ == "__main__":
    {"degrees": degrees, "banks": banks, "outcomes": outcomes, "add": add}[sys.argv[1]](*sys.argv[2:])

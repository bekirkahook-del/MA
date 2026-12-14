#!/usr/bin/env python3
"""Freshman finance internship planner, Cleveland OH.

Read targets.csv + profile.json. Score each firm. Sort. Build weekly plan
and follow-up dates. Update targets.csv as you go (status, warmth, deadline).

  python3 plan.py              # ranked list + this week's plan
  python3 plan.py --weeks 8    # longer schedule
  python3 plan.py --json       # machine output

Columns in targets.csv:
  type        bank | boutique_ib | pe | corporate | wealth | family_office | public
  freshman_ok yes | maybe | no   (do they take freshmen? verify on their site)
  warmth      0 none, 1 alum found, 2 chatted, 3 referral promised
  deadline    YYYY-MM-DD or blank
  status      todo | chat_asked | chatted | applied | bumped | interview | offer | reject
"""
import csv, json, sys, datetime as dt
from pathlib import Path

HERE = Path(__file__).parent
TODAY = dt.date.today()

# How likely a freshman lands it (0-1). Small/local beats big/formal.
TYPE_ODDS = {"wealth": .9, "family_office": .85, "corporate": .5, "public": .45,
             "boutique_ib": .4, "bank": .35, "pe": .2}
FRESH_ODDS = {"yes": 1.0, "maybe": .6, "no": .25}
# How much it helps a junior-year IB/PE run (0-1).
TYPE_VALUE = {"boutique_ib": 1.0, "pe": .95, "bank": .9, "family_office": .75,
              "corporate": .65, "wealth": .55, "public": .6}
WARMTH_BOOST = [1.0, 1.25, 1.6, 2.2]          # referral ~2x your odds
DONE = {"offer", "reject"}
NEXT_STEP = {
    "todo": "find 2 alumni on LinkedIn, ask for 15-min chat",
    "chat_asked": "bump chat ask if no reply in 5 days",
    "chatted": "send thank-you, ask who else to talk to, then apply",
    "applied": "bump recruiter/contact 7 days after apply",
    "bumped": "wait; second bump at day 14, then move on",
    "interview": "prep: why finance, why Cleveland, 3 stories, basic accounting",
}
FOLLOW_DAYS = {"chat_asked": 5, "applied": 7, "bumped": 7}


def strength(p):
    """Profile score 0.6-1.2. GPA matters most freshman year."""
    s = 0.6 + max(0, min(p.get("gpa", 3.0), 4.0) - 3.0) * 0.4
    s += 0.1 * bool(p.get("has_finance_club"))
    s += 0.1 * bool(p.get("has_excel_skill"))
    s += 0.1 * bool(p.get("has_prior_job"))
    return round(min(s, 1.2), 2)


def urgency(deadline):
    if not deadline:
        return 1.0, None
    try:
        days = (dt.date.fromisoformat(deadline) - TODAY).days
    except ValueError:
        return 1.0, None
    if days < 0:
        return 0.0, days                      # missed: drop it
    return (1.6 if days <= 14 else 1.3 if days <= 30 else 1.0), days


def score(row, prof):
    t = row["type"].strip()
    odds = TYPE_ODDS.get(t, .4) * FRESH_ODDS.get(row["freshman_ok"].strip(), .6)
    w = int(row.get("warmth") or 0)
    odds = min(odds * WARMTH_BOOST[max(0, min(w, 3))] * strength(prof), 0.95)
    urg, days = urgency(row.get("deadline", "").strip())
    val = TYPE_VALUE.get(t, .5)
    # expected value = odds x value, pushed up by close deadline
    return round(odds * val * urg * 100, 1), round(odds, 2), days


def tier(odds):
    return "safety" if odds >= .5 else "target" if odds >= .25 else "reach"


def load():
    prof = json.loads((HERE / "profile.json").read_text())
    with open(HERE / "targets.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    return prof, rows


def plan(weeks=4):
    prof, rows = load()
    out = []
    for r in rows:
        if r["status"].strip() in DONE:
            continue
        sc, odds, days = score(r, prof)
        if sc == 0:
            continue
        out.append({"firm": r["firm"], "type": r["type"], "score": sc,
                    "odds": odds, "tier": tier(odds), "days_left": days,
                    "status": r["status"], "next": NEXT_STEP.get(r["status"].strip(), "update status")})
    out.sort(key=lambda x: -x["score"])

    # Mix rule: each week ~40% safety, 40% target, 20% reach.
    pools = {k: [x for x in out if x["tier"] == k] for k in ("safety", "target", "reach")}
    n = prof.get("apps_per_week", 5)
    quota = {"safety": round(n * .4), "target": round(n * .4)}
    quota["reach"] = max(n - quota["safety"] - quota["target"], 1)
    start = dt.date.fromisoformat(prof["start_date"]) if prof.get("start_date") else TODAY
    sched = []
    for wk in range(weeks):
        picks = []
        for k, q in quota.items():
            picks += [pools[k].pop(0)["firm"] for _ in range(q) if pools[k]]
        if not picks:
            break
        sched.append({"week_of": str(start + dt.timedelta(weeks=wk)), "firms": picks,
                      "coffee_chats": prof.get("chats_per_week", 3)})
    return {"profile_strength": strength(prof), "ranked": out, "schedule": sched}


def main():
    weeks = int(sys.argv[sys.argv.index("--weeks") + 1]) if "--weeks" in sys.argv else 4
    res = plan(weeks)
    if "--json" in sys.argv:
        print(json.dumps(res, indent=2)); return
    print(f"Profile strength: {res['profile_strength']} (1.0 = solid freshman)\n")
    print(f"{'#':>2} {'Firm':40} {'Score':>5} {'Odds':>5} {'Tier':7} {'Days':>4}  Next step")
    for i, x in enumerate(res["ranked"], 1):
        d = "" if x["days_left"] is None else x["days_left"]
        print(f"{i:>2} {x['firm'][:40]:40} {x['score']:>5} {x['odds']:>5} {x['tier']:7} {d!s:>4}  {x['next']}")
    print("\nSchedule")
    for w in res["schedule"]:
        print(f"  {w['week_of']}: {w['coffee_chats']} chats + " + "; ".join(w["firms"]))


if __name__ == "__main__":
    main()

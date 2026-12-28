"""Builds social/godsquad/YEARPLAN.csv: one row per day, Dec 14 2026 -> Dec 13 2027, one objective per endeavor.
Bots read today's row (America/New_York date) before their own job. Targets are goals, not facts.
Rerun after changing PHASES or CADENCE: python3 tools/yearplan.py"""
import csv, datetime as dt
START = dt.date(2026, 12, 14)
# (first day, phase name, mnaprep focus, dueback focus, video focus, store focus, targets at phase end)
PHASES = [
 (dt.date(2026,12,14),"P1 Prove the email","sign-up wall: visit->account 0.3% to 1%","first reply from new no-link emails","every video ends on one mnaprep CTA (gs- UTM)","passive: sells via mnaprep /shop/ only","mnaprep 1% sign-up; DueBack 1st reply"),
 (dt.date(2026,12,28),"P2 First money","$29 Season Pass leads every Pro prompt; interview practice for sophomores (Class of 2029, Summer 2028)","first reply, then first trial, from scored leads only (phone-booked groomers + partners)","winter break: 'start prep now' series","first organic sale or keep passive","Pro 5; DueBack 1 trial"),
 (dt.date(2027,1,11),"P3 Recruiting season push","creators + resource pages from the lead book; Rutgers follow-up; Superday practice before first rounds","3 paying shops (January = slowest month for shops, win-back pitch is strongest)","sophomore/junior recruiting timeline videos","Plutus kill gate on Mar 31","Pro 10 by Jan 31; DueBack 3 paid by Jan 31"),
 (dt.date(2027,2,1),"P4 Peak season","superdays + interview content; referral loop live; late March: freshmen (Class of 2030) become the buyer","10 paying shops; first case study from a real shop (with permission)","interview-question videos, RANKED schools","decide: kill or test one $5/day ad with a pixel","Pro 25 by Mar 31; DueBack 10 paid by Mar 31"),
 (dt.date(2027,4,1),"P5 Spring offers","offer-season content; annual plan push before summer","spring rush (proms, weddings): groomers/salons; texting live if A2P approved","internship-start and offer stories","only if Mar 31 gate passed","Pro 30 by Jun 30; DueBack 25 paid by Jun 30"),
 (dt.date(2027,5,15),"P6 Summer build","slow season: build features + SEO pages for fall","second vertical city (Cincinnati or Cleveland) by email","summer analyst life series","hold","SEO pages ready for August"),
 (dt.date(2027,8,1),"P7 Back to school","fall launch: club fairs, career-center listings, new freshmen","back-to-school rush for barbers/salons; referrals from shops","'freshman to IB' series","only with proof","Pro 60 by Sep 30; DueBack 50 paid by Sep 30"),
 (dt.date(2027,10,1),"P8 Scale what works","double the channel with the best cost per Pro member","double the channel with the best cost per shop","double the best format, drop the worst","hold or scale","Pro 100; DueBack 80 paid by Dec 13 2027"),
]
CADENCE = {  # weekday -> (mnaprep, dueback, video, store)
 0:("Mon: weekly goal set from Sunday numbers; DEMETER sourced page upgrade","Mon: ORION refill; scored leads only, up to 10 emails; APOLLO one page","2 videos (12 PM, 6 PM)","POSEIDON loop"),
 1:("Tue: scored leads only, up to 9 emails; NIKE loop fix","Tue: replies same day; scored leads, up to 10","2 videos","POSEIDON loop"),
 2:("Wed: ORION refill; HELIOS biggest leak fix; scored leads, up to 9","Wed: ATHENA trial check; scored leads, up to 10","2 videos","POSEIDON loop"),
 3:("Thu: DEMETER page; due bumps","Thu: bumps due; scored leads, up to 10","2 videos","POSEIDON loop"),
 4:("Fri: ORION refill + CLIO brief; NIKE loop; scored leads, up to 9; week log","Fri: THEMIS copy audit; scored leads, up to 10; week log","2 videos","POSEIDON loop"),
 5:("Sat: HELIOS fix only (no email)","Sat: no email; ORION's rules: 10+ sendable leads, never padded","2 videos","PLUTUS check"),
 6:("Sun: scoreboard: visits, accounts, Pro, MRR","Sun: scoreboard: replies/firsts, trials, paid, MRR","HERMES lessons; HEPHAESTUS upgrade","PLUTUS check"),
}
HOLIDAYS = {"2026-12-24","2026-12-25","2026-12-31","2027-01-01","2027-01-18","2027-02-15","2027-05-31","2027-07-05","2027-09-06","2027-11-25","2027-11-26"}
def phase(d): return [p for p in PHASES if p[0] <= d][-1]
rows = []
for i in range(365):
    d = START + dt.timedelta(days=i); p = phase(d); c = CADENCE[d.weekday()]
    review = ""
    if d.isoformat() in HOLIDAYS: c = ("HOLIDAY: no email; site fixes only", "HOLIDAY: no email; replies only", c[2], c[3])
    if (d + dt.timedelta(days=1)).day == 1: review = "MONTH-END REVIEW: compare to targets, apply kill rules, rewrite next month's focus"
    if d.month in (3,6,9,12) and review: review = "QUARTER REVIEW + " + review
    if d.weekday() == 6 and not review: review = "Weekly review"
    if d.isoformat() in ("2026-12-20","2027-01-03","2027-01-31","2027-03-31"): review = (review + "; " if review else "") + "MASTERPLAN checkpoint"
    rows.append({"date": d.isoformat(), "weekday": d.strftime("%a"), "week": i // 7 + 1, "phase": p[1],
      "mnaprep": f"{p[2]} | {c[0]}", "dueback": f"{p[3]} | {c[1]}", "videos": f"{p[4]} | {c[2]}",
      "store": f"{p[5]} | {c[3]}", "phase_targets": p[6], "review": review})
# Days already lived keep the plan they had: a replan never rewrites history.
today = dt.datetime.now(dt.timezone(dt.timedelta(hours=-5))).date().isoformat()
try: old = {r["date"]: r for r in csv.DictReader(open("social/godsquad/YEARPLAN.csv", newline=""))}
except FileNotFoundError: old = {}
rows = [old.get(r["date"], r) if r["date"] < today else r for r in rows]
with open("social/godsquad/YEARPLAN.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows), "days written")

#!/usr/bin/env python3
"""Show-don't-tell resume carousels (Bekir, Dec 22, 2026: "create a mock resume, fake person, all filled out,
and be like, you want to be more like this?"). Writes a render.js spec; render.js runs the hook gate first.

Templates
  mock   "Want your resume to look like this?"  a FICTIONAL, fully filled one-page finance resume + why each part works
  flags  "Does your resume have these red flags?"  red-flag line vs green-flag rewrite, one pair per slide

Usage
  python3 social/gen/resumedeck.py mock  DATE [--person person.json] [--key mock-resume]
  python3 social/gen/resumedeck.py flags DATE [--key resume-flags]
  CHROME=/usr/bin/google-chrome node social/gen/render.js social/DATE/<key>.spec.json   (H=1350 for Instagram 4:5)

Rules baked in (GROUNDRULES 3 hooks, 4 show-don't-tell):
  - the person, school and firms are fictional and every slide says so ("Fictional example");
  - no stats about the world (no "recruiters read for 6 seconds"), only what is on the example page;
  - slide 1 + caption line 1 pass copygate.carousel_hook or the build fails.
A person JSON has the same shape as PERSON below; swap it to make a new deck (IB, PE, S&T, consulting)."""
import sys, os, json, argparse, html
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'studio'))
from copygate import carousel_hook

PERSON = {
    "name": "Jordan Avery", "track": "investment banking",
    "contact": "Chicago, IL · (555) 010-0199 · jordan.avery@example.com",
    "education": [{"school": "Lakeview University (fictional)", "where": "Chicago, IL",
                   "degree": "B.S. Finance, minor in Accounting", "date": "May 2028",
                   "lines": ["GPA 3.7/4.0 · Dean's List (4 semesters)",
                             "Coursework: Corporate Finance, Financial Accounting, Valuation, Financial Modeling"]}],
    "experience": [
        {"org": "Northgate Partners (fictional boutique bank)", "where": "Chicago, IL", "role": "Investment Banking Summer Analyst", "date": "Jun 2027 - Aug 2027",
         "bullets": ["Built a 3-statement model and DCF for a $120M sell-side deal (packaging); output went into the CIM",
                     "Screened 40+ strategic and PE buyers; drafted 6 teaser pages reviewed by the VP",
                     "Ran trading comps on 12 public peers; updated weekly for the deal team"]},
        {"org": "Lakeview University Investment Fund", "where": "Chicago, IL", "role": "Analyst, Industrials Sector", "date": "Sep 2026 - Present",
         "bullets": ["Pitched a long on a mid-cap rail operator; fund bought a $15K position",
                     "Wrote 3 earnings recaps a quarter for a 25-member fund"]},
        {"org": "Corner Market Grocery", "where": "Evanston, IL", "role": "Shift Lead (part-time)", "date": "May 2024 - Aug 2026",
         "bullets": ["Trained 5 new hires; ran close-out cash counts on $8K daily sales"]}],
    "leadership": ["Finance Club, VP of Education: ran 8 technical workshops (accounting, DCF, LBO basics)",
                   "Case Competition, team captain: led a 4-person team through a 2-week M&A case"],
    "skills": "Excel (INDEX/MATCH, pivot tables, 3-statement models), PowerPoint, Capital IQ, Python (pandas)",
    "interests": "Chess, Chicago food spots, distance running",
}

PAPER = ('background:#fff;color:#111;border-radius:18px;padding:34px 38px;font-family:"Times New Roman",Georgia,serif;'
         'box-shadow:0 30px 90px rgba(0,0,0,.5);')
STAMP = '<div style="text-align:right;margin:-10px -8px 4px 0"><span style="font-family:Mono;font-size:20px;color:#B4232A;border:2px solid #B4232A;border-radius:8px;padding:3px 10px">FICTIONAL EXAMPLE</span></div>'
e = html.escape

def resume_html(p, scale=1.0):
    fs = lambda n: f'{round(n * scale)}px'
    sec = lambda t: f'<div style="font-size:{fs(19)};font-weight:700;letter-spacing:1px;border-bottom:1.5px solid #111;margin:{fs(12)} 0 {fs(5)}">{t}</div>'
    row = lambda a, b: f'<div style="display:flex;justify-content:space-between;font-size:{fs(17)}"><b>{e(a)}</b><span>{e(b)}</span></div>'
    row2 = lambda a, b: f'<div style="display:flex;justify-content:space-between;font-size:{fs(17)};font-style:italic">{e(a)}<span>{e(b)}</span></div>'
    ul = lambda xs: f'<ul style="margin:{fs(2)} 0 {fs(4)} {fs(22)};padding:0;font-size:{fs(16)};line-height:1.28">' + ''.join(f'<li>{e(x)}</li>' for x in xs) + '</ul>'
    h = [f'<div style="{PAPER}position:relative">{STAMP}',
         f'<div style="text-align:center;font-size:{fs(30)};font-weight:700">{e(p["name"])}</div>',
         f'<div style="text-align:center;font-size:{fs(15)}">{e(p["contact"])}</div>', sec('EDUCATION')]
    for ed in p['education']:
        h += [row(ed['school'], ed['where']), row2(ed['degree'], ed['date']), ul(ed['lines'])]
    h.append(sec('EXPERIENCE'))
    for x in p['experience']:
        h += [row(x['org'], x['where']), row2(x['role'], x['date']), ul(x['bullets'])]
    h += [sec('LEADERSHIP'), ul(p['leadership']), sec('SKILLS &amp; INTERESTS'),
          f'<div style="font-size:{fs(16)};line-height:1.3"><b>Skills:</b> {e(p["skills"])}<br><b>Interests:</b> {e(p["interests"])}</div></div>']
    return ''.join(h)

def mock(p):
    b0 = p['experience'][0]['bullets'][0]
    verb, rest = b0.split(' ', 1)
    slides = [
        '<div class="kicker">Fictional example · not a real person</div><h1>Want your resume to look <em>like this?</em></h1>'
        '<p class="lede">A one-page ' + e(p['track']) + ' resume, filled out top to bottom. Swipe to see it.</p>',
        '<div class="kicker">The whole page (fictional)</div>' + resume_html(p, 1.12),
        '<div class="kicker">Top of the page</div><h2>Education goes <em>first</em> while you\'re in school.</h2>'
        '<div class="list"><div class="li"><b>✓</b>School, degree, graduation month</div><div class="li"><b>✓</b>GPA on one line with honors</div>'
        '<div class="li"><b>✓</b>Coursework that matches the job</div></div>',
        '<div class="kicker">Anatomy of one bullet</div><div class="card"><p class="lede" style="color:#F2F4F9">"' + e(b0) + '"</p></div>'
        f'<div class="list"><div class="li"><b>1</b>Verb first: <em style="font-style:normal;color:#7C97FF">{e(verb)}</em></div>'
        '<div class="li"><b>2</b>What you made and for whom</div><div class="li"><b>3</b>A number: deal size, count or result</div></div>',
        '<div class="kicker">Not a bank intern yet?</div><h2>Every job counts if the bullet has a <em>number.</em></h2>'
        '<div class="card"><p class="lede" style="color:#F2F4F9">"' + e(p['experience'][-1]['bullets'][0]) + '"</p></div>'
        '<p class="lede">Student fund, club, part-time job: same verb + number format.</p>',
        '<div class="kicker">Copy the format</div><h2>Your checklist</h2><div class="list">'
        '<div class="li"><b>✓</b>One page, newest first</div><div class="li"><b>✓</b>3-4 bullets per role</div>'
        '<div class="li"><b>✓</b>Verb first, number in each</div><div class="li"><b>✓</b>Skills line names real tools</div></div>'
        '<p class="note">Jordan Avery, Lakeview University and Northgate Partners are fictional. Example only.</p>',
    ]
    caption = ("Want your resume to look like this? 👀\n"
               "A fictional, fully filled one-page IB resume: verb first, a number in every bullet.\n"
               "Comment PREP for the IB interview course details (free to start).\n"
               "Play Level 1 free: mnaprep.com/play (link in bio)\n"
               "bluechipfinancial / M&A Prep\nFictional example person. Educational only, not financial advice.\n"
               "#investmentbanking #resume #financecareers #college #mnaprep")
    return slides, caption, "Practice the interview <em>after</em> the resume", "Free to start: mnaprep.com/play"

PAIRS = [
    ("Responsible for helping with financial analysis.", "Built a DCF for a $40M acquisition target; walked the VP through it.", "Duties, not results"),
    ("Hard worker, team player, detail-oriented.", "Led a 4-person case team through a 2-week M&A case.", "Adjectives prove nothing"),
    ("Objective: to obtain a challenging position in finance.", "(cut it) Use the space for one more bullet with a number.", "Wasted top line"),
    ("Proficient in Microsoft Office.", "Excel (INDEX/MATCH, pivot tables, 3-statement models), PowerPoint, Capital IQ", "Vague skills"),
    ("Two pages for one internship.", "One page. Newest first. 3-4 bullets per role.", "Too long"),
]

def flag_slide(n, red, green, why):
    box = lambda c, bg, tag, t: (f'<div style="border:3px solid {c};background:{bg};border-radius:28px;padding:30px 36px">'
                                 f'<div style="font-family:Mono;font-size:30px;color:{c};margin-bottom:12px">{tag}</div>'
                                 f'<div style="font-size:44px;line-height:1.3;font-weight:600">{e(t)}</div></div>')
    return (f'<div class="kicker">Red flag {n} · {e(why)}</div>' + box('#F0616D', 'rgba(240,97,109,.12)', '🚩 RED FLAG', red)
            + box('#4FC48A', 'rgba(79,196,138,.12)', '✅ GREEN FLAG', green))

def flags():
    slides = ['<div class="kicker">Example lines · fictional</div><h1>Does your resume have these <em>red flags?</em></h1>'
              f'<p class="lede">{len(PAIRS)} lines to cut, and what to write instead. Swipe.</p>']
    slides += [flag_slide(i, *pr) for i, pr in enumerate(PAIRS, 1)]
    slides.append('<div class="kicker">Score yourself</div><h2>How many did <em>you</em> have?</h2>'
                  '<p class="lede">0 = send it. 1-2 = fix tonight. 3+ = rewrite every bullet: verb first, a number in each.</p>'
                  '<p class="note">All example lines are made up for this post.</p>')
    caption = ("Does your resume have these red flags? 🚩\n"
               "5 lines to cut and the green-flag rewrite for each. How many did you have?\n"
               "Comment PREP for the IB interview course details (free to start).\n"
               "Play Level 1 free: mnaprep.com/play (link in bio)\n"
               "bluechipfinancial / M&A Prep\nExample lines are fictional. Educational only, not financial advice.\n"
               "#investmentbanking #resume #financecareers #college #mnaprep")
    return slides, caption, "Fix the resume. Then <em>ace the interview.</em>", "Free to start: mnaprep.com/play"

def main(a=None):
    ap = argparse.ArgumentParser(); ap.add_argument('kind', choices=['mock', 'flags']); ap.add_argument('date')
    ap.add_argument('--person'); ap.add_argument('--key'); o = ap.parse_args(a)
    p = json.load(open(o.person)) if o.person else PERSON
    slides, caption, cta, sub = mock(p) if o.kind == 'mock' else flags()
    key = o.key or ('mock-resume' if o.kind == 'mock' else 'resume-flags')
    for label, t in (('slide 1', slides[0]), ('caption line 1', caption)):
        ok, why = carousel_hook(t)
        if not ok: print(f'HOOK GATE FAIL {label}: {"; ".join(why)}'); return 1
    spec = {"date": o.date, "decks": {key: {"guide": "https://mnaprep.com/play", "ctaHead": cta, "ctaSub": sub,
                                             "caption": caption, "slides": slides}}}
    out = os.path.join(os.path.dirname(__file__), '..', o.date); os.makedirs(out, exist_ok=True)
    f = os.path.join(out, key + '.spec.json'); json.dump(spec, open(f, 'w'), indent=1, ensure_ascii=False); print(os.path.normpath(f)); return 0

if __name__ == '__main__': sys.exit(main())

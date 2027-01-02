#!/usr/bin/env python3
"""VIRAL LOOP (Dec 27, 2026, Bekir: "always be looking at what makes us viral ... based off of the performance of other videos").
Every post we ever made, scored by format, so the numbers decide what gets made next. HERMES runs it nightly.

  python3 social/godsquad/viral.py add <tiktok|igreel|igpost|fbreel> <raw Metricool output file>   store / refresh posts
  python3 social/godsquad/viral.py report            rewrite the SCOREBOARD block in VIRAL.md and print it
  python3 social/godsquad/viral.py check             exit 1 if the numbers are over 3 days old

`add` takes getAnalyticsDataByMetrics output as is. Ask for these fields (split the dates if the tool says too large):
  tiktok TKPO02,05,07,08,09,10,22,23 | igreel IGRE02,03,07,10,12,21,23 | igpost IGPO02,03,08,13,15,27,28 | fbreel FBRE02,05,08,10
Only numbers the tool returns. Missing number = null, never 0.
"""
import sys, os, re, json, statistics as st
from datetime import datetime, timedelta, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.environ.get('VIRAL_DATA') or os.path.join(HERE, 'viral-data.json'); DOC = os.environ.get('VIRAL_DOC') or os.path.join(HERE, 'VIRAL.md')
COL = {  # Metricool field -> ours
 'TKPO02':'t','TKPO05':'cap','TKPO07':'views','TKPO08':'likes','TKPO09':'comments','TKPO10':'shares','TKPO22':'kind','TKPO23':'saves',
 'IGRE02':'t','IGRE03':'cap','IGRE07':'comments','IGRE10':'likes','IGRE12':'saves','IGRE21':'shares','IGRE23':'views',
 'IGPO02':'t','IGPO03':'cap','IGPO08':'comments','IGPO13':'likes','IGPO15':'saves','IGPO27':'shares','IGPO28':'views',
 'FBRE02':'t','FBRE05':'cap','FBRE08':'likes','FBRE10':'views'}
NETS = {'tiktok':'TikTok','igreel':'IG reels','igpost':'IG feed posts','fbreel':'FB reels'}
R = lambda p: re.compile(p, re.I)
SERIES = R(r'nature documentary|^part \d+ ·|jake-ep\d')
QUIZ = R(r'guess before|brain ?teaser|mental ?math|no calculator|in your head|\bEV\?|comment (your|my) (answer|score)|answer before|before you swipe|5 seconds|a, b, c or d|how many (of the|did you)')
AD = R(r'✅|❌|3-day trial|go check out mnaprep|deck due|study with us|four ready-to-edit|free to start\. link|website made by|m&a prep\'s [\w -]{0,30}(calculator|generator|templates|quiz|test)|m&a prep level|one email every')
SCHOOL = R(r'business ?school|every state|b-?school|u\.?s\.? news|big ?(10|ten|12|east)|\bsec\b|\bacc\b|ivy|schools? (for|in|that|aren)|best (public )?(schools|universities)|target school|top 10\?|\bmba|wharton|public schools?|patriot league|atlantic 10|harvard|share of applicants|acceptance rate|ranked')
SCHOOL_STRICT = R(SCHOOL.pattern.replace('|ranked', ''))  # 'ranked' alone does not make a pay ladder a school video
CAREER = R(r'at every level|\btop \d+ [a-z ]{0,30}(sites|firms|banks|jobs|programs)\b|internships?.{0,40}(hardest|toughest|challenging|difficult|only go to|2027|to land)|hardest .{0,40}internship|consulting recruiting|career ?path|consulting path|path to|wealth management|asset manage|titles soon')
PAY = R(r'\bpay|salary|bonus|\$\d+(\.\d+)?k|10x|worth|net worth|per employee|billionaire|ceo')
MARKET = R(r'nvidia|anthropic|openai|\bipo|(?<!retained )earnings|m&a(?! prep)|deals?\b|jpmorgan|goldman|blackrock|stock|hedge fund|trillion|billion')
DROPPED = {'jake analyst series', 'jake story video'}  # Bekir scrapped these Dec 27, 2026. No number brings them back.
LISTCAP = lambda c: 'mnaprep' not in c.lower() and len(re.sub(r'#\w+', '', c)) < 260

def fmt(p):
    """format of a post, from its type and caption"""
    c = p.get('cap') or ''; photo = (p.get('kind') or '').upper() == 'PHOTO' or p['net'] == 'igpost'; early = p['t'] < '20261101'
    if '#tiktokshopfinds' in c.lower(): return 'store post (BlueChip, not ours)'
    if SERIES.search(c): return 'jake analyst series'
    if AD.search(c): return 'ad / site pitch'
    if photo:
        if (SCHOOL.search(c) or CAREER.search(c)) and (early or LISTCAP(c)): return 'LIST photo post'
        if QUIZ.search(c): return 'quiz (photo)'
        if SCHOOL.search(c) or CAREER.search(c): return 'ranking carousel with a pitch'
        if PAY.search(c) or MARKET.search(c): return 'money / company carousel'
        return 'study-tip carousel' if not early else 'other photo'
    if QUIZ.search(c): return 'quiz video'
    if SCHOOL_STRICT.search(c): return 'school RANKED video'
    if PAY.search(c): return 'pay video'
    if SCHOOL.search(c): return 'school RANKED video'
    if MARKET.search(c): return 'market news video'
    if re.search(r'\bjake\b', c, re.I): return 'jake story video'
    return 'other video'

def load():
    return json.load(open(DATA, encoding='utf-8')) if os.path.exists(DATA) else {'updated': None, 'posts': []}

def save(d):
    with open(DATA, 'w', encoding='utf-8', newline='\n') as f:
        f.write('{"updated":%s,"posts":[\n' % json.dumps(d['updated'])); f.write(',\n'.join(json.dumps(p, ensure_ascii=False, separators=(',', ':')) for p in d['posts'])); f.write('\n]}\n')

def num(x):
    try: return int(float(x))
    except (TypeError, ValueError): return None

def add(net, path, now=None):
    if net not in NETS: raise SystemExit('network must be one of ' + ', '.join(NETS))
    t = open(path, encoding='utf-8', errors='replace').read(); i = t.find('{"headers"')
    if i < 0: raise SystemExit('no Metricool table in ' + path)
    d = json.JSONDecoder().raw_decode(t[i:])[0]; cols = d['headers'][0]['columns']; db = load(); by = {(p['net'], p['t']): p for p in db['posts']}; new = 0
    for r in d['rows']:
        q = {COL[c]: v for c, v in zip(cols, r) if c in COL}
        if not q.get('t'): continue
        k = (net, str(q['t'])); p = by.get(k) or {'net': net, 't': str(q['t'])}; new += k not in by
        for f in ('views', 'likes', 'comments', 'shares', 'saves'):
            v = num(q.get(f))
            if v is not None: p[f] = v
        if q.get('kind'): p['kind'] = q['kind']
        if q.get('cap'): p['cap'] = re.sub(r'\s+', ' ', q['cap'])[:420]
        by[k] = p
    db['posts'] = sorted(by.values(), key=lambda p: (p['net'], p['t']), reverse=True); db['updated'] = (now or datetime.now(timezone.utc)).strftime('%Y-%m-%dT%H:%MZ'); save(db)
    print(f'{net}: {len(d["rows"])} rows, {new} new, {len(db["posts"])} posts stored')

def score(posts, net, since):
    """rows (format, n, median, best, x) for one network; x = median vs the median of ALL posts there in the window"""
    q = [p for p in posts if p['net'] == net and p['t'] >= since and p.get('views') is not None]
    if not q: return 0, []
    base = st.median(p['views'] for p in q) or 1; g = {}
    for p in q: g.setdefault(fmt(p), []).append(p)
    rows = [(f, len(v), st.median(p['views'] for p in v), max(p['views'] for p in v), st.median(p['views'] for p in v) / base) for f, v in g.items()]
    return base, sorted(rows, key=lambda r: -r[2])

def verdict(n, x, f=''):
    if f in DROPPED: return 'SCRAPPED by Bekir, never again'
    if n < 4: return 'too few posts to call'
    return 'MAKE MORE' if x >= 1.5 else 'STOP' if x <= .75 else 'keep testing'

def report(now=None):
    db = load(); P = db['posts']; now = now or datetime.now(timezone.utc); s30 = (now - timedelta(days=30)).strftime('%Y%m%d'); s3 = (now - timedelta(days=3)).strftime('%Y%m%d%H%M%S'); s1 = (now - timedelta(days=1)).strftime('%Y%m%d%H%M%S'); o = []
    o.append(f'_Numbers pulled {db["updated"]}. {len(P)} posts since {min(p["t"] for p in P)[:8]}. Views only, straight from Metricool. "x" = against the typical post on that network._\n')
    tops = sorted((p for p in P if p.get('views')), key=lambda p: -p['views'])[:10]
    o.append('**Our 10 biggest posts ever: remix these first**\n\n| Views | Network | Date | Format | Caption |\n|---|---|---|---|---|')
    o += [f'| {p["views"]:,} | {NETS[p["net"]]} | {p["t"][:4]}-{p["t"][4:6]}-{p["t"][6:8]} | {fmt(p)} | {(p.get("cap") or "")[:70].replace("|", "/")} |' for p in tops]
    for net in NETS:
        b, all_ = score(P, net, '0'); base, r30 = score(P, net, s30); a = {r[0]: r for r in all_}
        if not all_: continue
        o.append(f'\n**{NETS[net]}** (typical post: {base:,.0f} views in the last 30 days, {b:,.0f} all time)\n\n| Format | Posts 30 d | Median 30 d | x | Best 30 d | All-time median (posts) | Call |\n|---|---|---|---|---|---|---|')
        seen = set()
        for f, n, m, best, x in r30:
            seen.add(f); o.append(f'| {f} | {n} | {m:,.0f} | {x:.1f}x | {best:,} | {a[f][2]:,.0f} ({a[f][1]}) | {verdict(n, x, f)} |')
        for f, n, m, best, x in all_:
            if f not in seen and n >= 4: o.append(f'| {f} | 0 | - | - | - | {m:,.0f} ({n}), best {best:,} | {verdict(n, x, f) if f in DROPPED else "BRING BACK" if x >= 1.5 else "stay off"} |')
    hot = []
    for net in NETS:
        base, _ = score(P, net, s30)
        hot += [(p['views'] / base, p) for p in P if base and p['net'] == net and s3 <= p['t'] <= s1 and p.get('views') and p['views'] >= max(3 * base, 500)]
    o.append('\n**Took off in the last 3 days (make a part 2 within 24 h)**\n'); o += [f'- {p["views"]:,} views, {x:.0f}x normal on {NETS[p["net"]]}: {fmt(p)}: {(p.get("cap") or "")[:90]}' for x, p in sorted(hot, key=lambda h: -h[0])[:6]] or ['- none']
    txt = '\n'.join(o); doc = open(DOC, encoding='utf-8').read(); A, B = '<!-- SCOREBOARD:START -->', '<!-- SCOREBOARD:END -->'
    if A not in doc or B not in doc: raise SystemExit('VIRAL.md lost its SCOREBOARD markers')
    with open(DOC, 'w', encoding='utf-8', newline='\n') as f: f.write(doc[:doc.index(A) + len(A)] + '\n' + txt + '\n' + doc[doc.index(B):])
    print(txt)

def check(now=None):
    u = load()['updated']; old = not u or (now or datetime.now(timezone.utc)) - datetime.strptime(u, '%Y-%m-%dT%H:%MZ').replace(tzinfo=timezone.utc) > timedelta(days=3)
    print(('STALE: ' if old else 'fresh: ') + str(u)); return int(old)

if __name__ == '__main__':
    a = sys.argv[1:]
    if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
    if len(a) == 3 and a[0] == 'add': add(a[1], a[2])
    elif a == ['report']: report()
    elif a == ['check']: sys.exit(check())
    else: print(__doc__); sys.exit(2)

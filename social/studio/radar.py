#!/usr/bin/env python3
"""Radar: M&A Prep's own short-form intelligence engine (replaces vidIQ; Bekir, Dec 7 2026).

Free public data only (yt-dlp). Facts and patterns only: never copy anyone's script, footage or wording.

  python3 social/studio/radar.py scan            # full scan -> social/radar/<date>.md (+ .json, stats.json)
  python3 social/studio/radar.py score "Title A" "Title B"   # grade titles/hooks vs what's winning now
  python3 social/studio/radar.py ideas           # our winning idea types x hooks breaking out now
  python3 social/studio/radar.py keywords "investment banking" "superday"   # demand: autocomplete + median views

What `scan` does (what vidIQ shows, plus what it doesn't):
  1. Channel pool = social/scout-accounts.json (youtube + radar_pool). Auto-discovery adds finance channels
     found by keyword search whose Shorts shelf is real (>= 10 Shorts, median >= 300 views). Pool grows every run.
  2. Reads each channel's last 40 Shorts. Outlier = views / that channel's median (vidIQ's core metric).
  3. Enriches the top outliers with upload date, likes, comments: views/day, like rate, comment rate and an
     age-adjusted score (a 3-day-old 4x beats a 90-day-old 4x). vidIQ doesn't age-adjust Shorts.
  4. Hook DNA: lift of each hook type (median outlier with the tag / overall median) and the openers that win.
  5. Spoken hooks: first words said in the top outliers (auto captions), because Shorts hooks are spoken,
     not titled. For pattern study only.
"""
import concurrent.futures as cf, datetime as dt, json, math, os, re, statistics, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
ACC = os.path.join(ROOT, 'social', 'scout-accounts.json')
OUT = os.path.join(ROOT, 'social', 'radar')
STATS = os.path.join(OUT, 'stats.json')
KEYWORDS = ["investment banking", "finance major", "finance internship", "wall street analyst", "private equity",
            "banking interview", "day in the life investment banker", "superday", "target school finance",
            "finance student", "stock market explained", "ipo explained", "hedge fund", "corporate finance career",
            "finance bro", "wall street salary"]
FIN = re.compile(r"financ|bank|wall st|invest|stock|market|equity|hedge|trader|trading|analyst|money|ipo|m&a|"
                 r"merger|valuation|dcf|lbo|vc\b|venture|consult|career|intern|salary|econ|wealth|cfa|cpa", re.I)
NOT_US = re.compile(r'₹|rupee|\brbi\b|\bsbi\b|sensex|nifty|crore|lakh|aadhaar|\bupi\b|zerodha', re.I)
TAGS = [
    ('number-first', r'^\W*(\$?\d|top \d|#\d)|\b\d{1,2}:\d\d\b'),
    ('money', r'\$\d|\d+k\b|million|billion|salary|paid|bonus|makes|earn|rich|broke'),
    ('hype', r'\b(insane|crazy|really|actually|secret|shocking|wild|unbelievable)\b|!'),
    ('emoji/CAPS', r'[\U0001F300-\U0001FAFF]|\b[A-Z]{4,}\b'),
    ('question', r'\?|^(why|how|what|which|would|can|is|do|does|who)\b'),
    ('conflict', r'\b(wrong|mistake|never|stop|lie|myth|truth|nobody|worst|fail|trap|scam|regret|hate|vs)\b'),
    ('list/rank', r'\b(top|rank|ranked|ranking|tier|best|worst)\b|\b\d+ (things|ways|reasons|mistakes|tips|jobs|questions|schools)\b'),
    ('you/POV', r'\b(you|your|pov)\b'),
    ('career moment', r'interview|superday|recruit|internship|intern\b|resume|first day|day in the life|analyst|offer|\bvp\b|\bmd\b|banker|banking|boss|weekend|all.?nighter|wall street|deal|pitch'),
    ('humor', r'😂|🤣|💀|\bfunny\b|\bmeme\b|\bwhen (your|you|the)\b|\bpov\b|\bbro\b|be like'),
    ('story', r'\b(i|my|he|she|this guy|this kid|jake)\b.*\b(was|got|quit|lost|made|turned|ruined|texts|asked|said|tried)\b'),
    ('school', r'harvard|wharton|stanford|ivy|ucla|nyu|stern|ross|michigan|college|university|school'),
]


def tags_of(t):
    return [n for n, p in TAGS if re.search(p, t if n == 'emoji/CAPS' else t.lower())]


def ytdlp(args, timeout=120):
    try:
        out = subprocess.run(["yt-dlp", "--no-warnings", "-j", *args], capture_output=True, text=True,
                             timeout=timeout).stdout
    except subprocess.TimeoutExpired:
        return []
    rows = []
    for ln in out.splitlines():
        try:
            rows.append(json.loads(ln))
        except json.JSONDecodeError:
            pass
    return rows


def load(p, d):
    try:
        return json.load(open(p))
    except Exception:
        return d


def chan_key(c):
    return c.get('id') or c.get('handle')


def chan_url(c):
    return f"https://www.youtube.com/channel/{c['id']}" if c.get('id') else f"https://www.youtube.com/@{c['handle']}"


def shorts_of(c, n=40):
    rows = ytdlp(["--flat-playlist", "--playlist-end", str(n), chan_url(c) + "/shorts"], timeout=90)
    return [{'id': r['id'], 'title': r.get('title') or '', 'views': r.get('view_count') or 0} for r in rows if r.get('id')]


def discover(pool_keys):
    def one(kw):
        return ytdlp(["--flat-playlist", "--playlist-end", "30", f"ytsearch30:{kw}"], timeout=90)
    found = {}
    with cf.ThreadPoolExecutor(4) as ex:
        for rows in ex.map(one, KEYWORDS):
            for r in rows:
                cid = r.get('channel_id')
                if cid and cid not in pool_keys and FIN.search((r.get('title') or '') + ' ' + (r.get('channel') or '')):
                    found[cid] = {'id': cid, 'handle': (r.get('uploader_id') or '').lstrip('@') or r.get('channel'),
                                  'name': r.get('channel')}
    return list(found.values())


def rss(cid):
    """Official YouTube RSS: last 15 uploads with publish date, views and likes (1 light request per channel)."""
    import urllib.request
    from xml.etree import ElementTree as ET
    ns = {'a': 'http://www.w3.org/2005/Atom', 'm': 'http://search.yahoo.com/mrss/', 'yt': 'http://www.youtube.com/xml/schemas/2015'}
    try:
        req = urllib.request.Request(f'https://www.youtube.com/feeds/videos.xml?channel_id={cid}', headers={'User-Agent': 'Mozilla/5.0'})
        root = ET.fromstring(urllib.request.urlopen(req, timeout=20).read())
    except Exception:
        return {}
    out = {}
    for e in root.findall('a:entry', ns):
        com = e.find('m:group/m:community', ns)
        st = com.find('m:statistics', ns) if com is not None else None
        sr = com.find('m:starRating', ns) if com is not None else None
        out[e.findtext('yt:videoId', '', ns)] = {'pub': e.findtext('a:published', '', ns)[:10],
                                                 'views': int(st.get('views', 0)) if st is not None else 0,
                                                 'likes': int(sr.get('count', 0)) if sr is not None else None}
    return out


def enrich(v, feed):
    f = feed.get(v['id'])
    if not f:
        return v
    if f['views']:
        v['views'] = f['views']
    age = max(1, (dt.date.today() - dt.date.fromisoformat(f['pub'])).days)
    v.update(upload=f['pub'], age=age, vpd=round(v['views'] / age), likes=f['likes'])
    v['adj'] = round(v['score'] * (max(1.0, (30 / age) ** 0.5) if age < 30 else (90 / age) ** 0.25 if age > 90 else 1.0), 1)
    if f['likes'] and v['views']:
        v['like_rate'] = round(100 * f['likes'] / v['views'], 2)
    return v


def spoken_hook(vid):
    tmp = f"/tmp/radar_{vid}"
    subprocess.run(["yt-dlp", "--no-warnings", "-q", "--js-runtimes", "node", "--skip-download", "--write-auto-subs", "--sub-langs", "en.*",
                    "--sub-format", "vtt", "-o", tmp, f"https://www.youtube.com/shorts/{vid}"],
                   capture_output=True, timeout=60)
    for f in os.listdir('/tmp'):
        if f.startswith(f"radar_{vid}") and f.endswith('.vtt'):
            txt = open('/tmp/' + f, errors='ignore').read()
            os.remove('/tmp/' + f)
            words, seen = [], set()
            for ln in txt.splitlines():
                ln = re.sub(r'<[^>]+>', '', ln).strip()
                if not ln or '-->' in ln or ln.startswith(('WEBVTT', 'Kind:', 'Language:')) or ln in seen:
                    continue
                seen.add(ln)
                words += ln.split()
                if len(words) >= 14:
                    break
            return ' '.join(words[:14])
    return ''


def scan(argv):
    acc = load(ACC, {'youtube': []})
    acc.setdefault('radar_pool', [])
    pool = acc['youtube'] + acc['radar_pool']
    keys = {chan_key(c) for c in pool}
    if '--no-discover' not in argv:
        new = discover(keys)
        print(f"discovery: {len(new)} candidate finance channels", file=sys.stderr)
    else:
        new = []
    cand = pool + new
    with cf.ThreadPoolExecutor(4) as ex:
        shelves = list(ex.map(shorts_of, cand))
    rows, kept_new = [], 0
    for c, sh in zip(cand, shelves):
        views = [s['views'] for s in sh if s['views']]
        if len(views) < 10:
            continue
        med = statistics.median(views)
        titles = [x['title'] for x in sh]
        fin = sum(bool(FIN.search(t)) for t in titles) / max(1, len(titles))
        latin = sum(ch.isascii() for t in titles for ch in t) / max(1, sum(len(t) for t in titles))
        if med < 300 or fin < 0.25 or latin < 0.85:
            if c in acc['radar_pool']:
                acc['radar_pool'].remove(c)
            continue
        if c in new:
            acc['radar_pool'].append({'id': c['id'], 'handle': c.get('handle'), 'name': c.get('name')})
            kept_new += 1
        name = c.get('name') or c.get('handle')
        for s in sh:
            t = s['title']
            if t and (sum(ch.isascii() for ch in t) / len(t) < 0.9 or NOT_US.search(t)):
                continue  # our audience is US students: skip non-English and India-market titles
            if s['views']:
                rows.append({**s, 'who': name, 'cid': c.get('id'), 'median': int(med), 'score': round(s['views'] / med, 2),
                             'tags': tags_of(s['title'])})
    json.dump(acc, open(ACC, 'w'), indent=1)
    if not rows:
        print("no data (YouTube blocked?)")
        return 1
    chans = len({r['who'] for r in rows})
    print(f"{len(rows)} shorts from {chans} channels (+{kept_new} new to pool)", file=sys.stderr)

    # hook DNA: lift per tag
    base = statistics.median(r['score'] for r in rows)
    base_hr = sum(r['score'] >= 3 for r in rows) / len(rows)
    lift = {}
    for name, _ in TAGS + [('plain', '')]:
        s = [r['score'] for r in rows if (name in r['tags'] if name != 'plain' else not r['tags'])]
        if len(s) >= 8:
            hr = sum(x >= 3 for x in s) / len(s)
            lift[name] = {'n': len(s), 'median': round(statistics.median(s), 2), 'hit_rate': round(100 * hr, 1),
                          'lift': round(hr / max(base_hr, 1e-6), 2)}
    hits = sorted([r for r in rows if r['score'] >= 3 and r['views'] >= 10000], key=lambda r: -r['score'])
    openers = {}
    for r in hits:
        o = ' '.join(re.sub(r'[^\w$# ]', '', r['title'].lower()).split()[:2])
        if o:
            openers[o] = openers.get(o, 0) + 1
    lens_hit = [len(r['title'].split()) for r in hits] or [0]
    lens_all = [len(r['title'].split()) for r in rows]

    top = hits[:120]
    cids = {r['cid'] for r in top if r.get('cid')}
    with cf.ThreadPoolExecutor(6) as ex:
        feeds = dict(zip(cids, ex.map(rss, cids)))
    top = [enrich(r, feeds.get(r.get('cid'), {})) for r in top]
    fresh = sorted([r for r in top if r.get('age', 999) <= 60], key=lambda r: -r.get('adj', r['score']))
    with cf.ThreadPoolExecutor(2) as ex:
        hooks = list(ex.map(spoken_hook, [r['id'] for r in fresh[:12]]))
    for r, h in zip(fresh[:12], hooks):
        r['spoken'] = h
    eng = [r['like_rate'] for r in top if r.get('like_rate')]

    stats = {'date': dt.date.today().isoformat(), 'base': base, 'lift': lift, 'len_hit': statistics.median(lens_hit),
             'len_all': statistics.median(lens_all), 'channels': chans, 'shorts': len(rows)}
    os.makedirs(OUT, exist_ok=True)
    json.dump(stats, open(STATS, 'w'), indent=1)
    day = stats['date']
    json.dump({'stats': stats, 'top': top, 'rows': rows}, open(os.path.join(OUT, f'{day}.json'), 'w'))

    L = [f"# Radar {day}", f"{len(rows):,} Shorts from {chans} finance channels (+{kept_new} new this run). "
         f"Outlier = views / channel's median Shorts views. {len(hits)} outliers >= 3x and >= 10K views.",
         "", "Patterns only. Never copy anyone's script, footage or wording.", "",
         "## 1. Breaking now (last 60 days, age-adjusted)",
         "| Adj score | Raw | Views | Views/day | Likes % | Age (d) | Channel | Title | Spoken hook (study only) | Link |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for r in fresh[:20]:
        L.append(f"| {r.get('adj', '')}x | {r['score']}x | {r['views']:,} | {r.get('vpd', 0):,} | {r.get('like_rate', '')} | "
                 f"{r.get('age', '')} | {r['who']} | {r['title'][:70].replace('|', '/')} | {r.get('spoken', '')[:80].replace('|', '/')} | "
                 f"youtube.com/shorts/{r['id']} |")
    L += ["", "## 2. Hook DNA (what lifts a Short above its channel's normal)",
          "| Hook type | Shorts | Median outlier | Lift (hit rate vs all) | Hit rate (>= 3x) |", "|---|---|---|---|---|"]
    for k, v in sorted(lift.items(), key=lambda x: -x[1]['lift']):
        L.append(f"| {k} | {v['n']} | {v['median']}x | {v['lift']}x | {v['hit_rate']}% |")
    L += ["", f"Title length: outliers median {stats['len_hit']} words vs {stats['len_all']} for all."
          + (f" Like rate on top outliers: median {statistics.median(eng)}%." if eng else ""),
          "", "**Winning openers (first 2 words of outlier titles):** " +
          ', '.join(f"\"{k}\" x{n}" for k, n in sorted(openers.items(), key=lambda x: -x[1])[:12] if n >= 2),
          "", "## 3. All-time outliers in the pool", "| Score | Views | Channel (median) | Title | Tags | Link |", "|---|---|---|---|---|---|"]
    for r in hits[:25]:
        L.append(f"| {r['score']}x | {r['views']:,} | {r['who']} ({r['median']:,}) | {r['title'][:70].replace('|', '/')} | "
                 f"{', '.join(r['tags']) or '-'} | youtube.com/shorts/{r['id']} |")
    L += ["", "## 4. Ideas for us", *ideas_lines(stats)]
    path = os.path.join(OUT, f'{day}.md')
    open(path, 'w').write('\n'.join(L) + '\n')
    print(path)
    return 0


def our_winners():
    try:
        txt = open(os.path.join(ROOT, 'social', 'winners.md')).read()
    except OSError:
        return []
    m = re.findall(r'\|\s*\d+\s*\|\s*\*\*(.+?)\*\*.*?\|\s*~?([\d,]+)', txt)
    return [(n.strip(), int(v.replace(',', ''))) for n, v in m]


def ideas_lines(stats):
    lift = stats.get('lift', {})
    hot = [k for k, v in sorted(lift.items(), key=lambda x: -x[1]['lift']) if v['lift'] > 1 and k != 'plain'][:4]
    ours = [n for n, _ in our_winners()][:3] or ['Jake character stories', 'RANKED schools', 'Live market news']
    out = []
    i = 0
    for o in ours:
        for h in hot[:2]:
            i += 1
            out.append(f"{i}. {o} + **{h}** hook (lift {lift[h]['lift']}x)")
    out.append(f"{i + 1}. Test slot: copy the FORMAT of the #1 'breaking now' outlier with our own facts and words.")
    return out


def score(titles):
    st = load(STATS, None)
    if not st:
        print("run `radar.py scan` first")
        return 1
    lift = st['lift']
    for t in titles:
        tg = tags_of(t)
        ls = [lift[x]['lift'] for x in tg if x in lift] or [lift.get('plain', {}).get('lift', 1.0)]
        mult = math.exp(sum(math.log(max(x, .05)) for x in ls) / len(ls))
        n = len(t.split())
        if abs(n - st['len_hit']) > 4:
            mult *= 0.85
        grade = max(0, min(100, round(50 + 35 * math.log2(max(mult, .01)))))
        missing = [k for k, v in sorted(lift.items(), key=lambda x: -x[1]['lift']) if k not in tg and v['lift'] > 1.1 and k != 'plain'][:3]
        print(f"{grade:>3}/100  x{mult:.2f}  \"{t}\"\n        tags: {', '.join(tg) or 'plain'}" +
              (f" | try adding: {', '.join(missing)}" if missing else '') + f" | length {n} words (winners ~{st['len_hit']:.0f})")
    return 0


def keywords(seeds):
    """Demand check (vidIQ's keyword tool, free): YouTube autocomplete = what people actually type.
    For each suggestion, the top 10 results' median views = how much demand the topic has."""
    import urllib.request, urllib.parse
    for seed in seeds:
        url = 'https://suggestqueries.google.com/complete/search?client=firefox&ds=yt&q=' + urllib.parse.quote(seed)
        try:
            sug = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=15).read().decode('utf-8', 'ignore'))[1][:8]
        except Exception as e:
            print(f"{seed}: autocomplete failed ({e})")
            continue
        def demand(q):
            v = [r.get('view_count') or 0 for r in ytdlp(["--flat-playlist", "--playlist-end", "10", f"ytsearch10:{q}"], timeout=60)]
            return int(statistics.median(v)) if v else 0
        with cf.ThreadPoolExecutor(4) as ex:
            dem = list(ex.map(demand, sug))
        print(f"\n{seed}")
        for i, (q, d) in enumerate(sorted(zip(sug, dem), key=lambda x: -x[1])):
            print(f"  {d:>12,}  {q}")
    return 0


if __name__ == '__main__':
    a = sys.argv[1:]
    cmd = a[0] if a else 'scan'
    if cmd == 'score':
        sys.exit(score(a[1:]))
    if cmd == 'keywords':
        sys.exit(keywords(a[1:]))
    if cmd == 'ideas':
        st = load(STATS, None)
        print('\n'.join(ideas_lines(st)) if st else "run `radar.py scan` first")
        sys.exit(0)
    sys.exit(scan(a[1:] if cmd == 'scan' else a))

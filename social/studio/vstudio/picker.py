"""Which format to make next, from our own view counts.

  python3 social/studio/vstudio pick v1          ranking for the 12 PM ad
  python3 social/studio/vstudio pick v2          ranking for the 6 PM rankings video

Views come from godsquad/SCOREBOARD.md, the format of each post from godsquad/formats.json. With 1-4 posts a format,
the plain average lies, so each one is pulled toward the slot's average until it has earned its own number (2 posts
worth of pull), on a log scale (one lucky post counts less). The pick is a weighted draw: the best format wins most days
and thin ones still get tried. Same date = same pick, so every bot that asks gets the same answer.
"""
import datetime, json, math, os, random, re

HERE = os.path.dirname(os.path.abspath(__file__))
SQUAD = os.path.normpath(os.path.join(HERE, '..', '..', 'godsquad'))
PULL = 2          # posts' worth of pull toward the slot average
MIN_SD = .18      # log10: about 1.5x either way, the spread between posts of one format


def views(board):
    """{slug: total views, newest reading}. Rows of one video on one day are added up; an 'all' row replaces them."""
    tot = {}
    for ln in board.splitlines():
        c = [x.strip().strip('*') for x in ln.strip().strip('|').split('|')]
        if len(c) < 5 or not re.match(r'\d{4}-\d\d-\d\d$', c[0]) or not c[4].replace(',', '').isdigit():
            continue
        slug = re.split(r'[ *(]', c[1])[0]
        n = int(c[4].replace(',', ''))
        day, val = tot.get(slug, ('', 0))
        if c[2] == 'all':
            tot[slug] = (c[0], n)
        elif day == c[0]:
            tot[slug] = (day, val + n)
        elif not day or c[0] > day:
            tot[slug] = (c[0], n)
    return {k: v for k, (_, v) in tot.items()}


def rank(slot, tags, seen, date=None):
    """[{format, n, avg, est, low, high, share}], best estimate first; share = how often the draw picks it."""
    fm = {f: [] for f in tags['formats'][slot]}
    for p in tags['posts']:
        if p['slot'] == slot and p['slug'] in seen and p['format'] in fm:
            fm[p['format']].append(math.log10(max(1, seen[p['slug']])))
    every = [x for v in fm.values() for x in v]
    if not every:
        return [], None
    # each format counts once, so four posts of a weak format don't drag down one never tried
    means = [sum(v) / len(v) for v in fm.values() if v]
    mu = sum(means) / len(means)
    dev = [(x - sum(v) / len(v)) ** 2 for v in fm.values() for x in v if len(v) > 1]
    free = sum(len(v) - 1 for v in fm.values() if len(v) > 1)
    sd = max(MIN_SD, math.sqrt(sum(dev) / free) if free else MIN_SD)
    between = max(sd, math.sqrt(sum((m - mu) ** 2 for m in means) / max(1, len(means) - 1)) if len(means) > 1 else sd)
    post = {f: ((mu * PULL + sum(v)) / (PULL + len(v)), between / math.sqrt(1 + len(v) * PULL / 2)) for f, v in fm.items()}
    rnd = random.Random(f'{slot}{date or datetime.date.today().isoformat()}')
    draw = lambda r: max(post, key=lambda f: r.gauss(*post[f]))
    pick = draw(rnd)
    r2 = random.Random(1)
    wins = [draw(r2) for _ in range(4000)]
    rows = [{'format': f, 'n': len(fm[f]), 'avg': round(10 ** (sum(fm[f]) / len(fm[f]))) if fm[f] else None,
             'est': round(10 ** m), 'low': round(10 ** (m - 1.28 * s)), 'high': round(10 ** (m + 1.28 * s)),
             'share': round(100 * wins.count(f) / len(wins))} for f, (m, s) in post.items()]
    return sorted(rows, key=lambda r: -r['est']), pick


def show(slot, date=None, log=print):
    tags = json.load(open(os.path.join(SQUAD, 'formats.json')))
    seen = views(open(os.path.join(SQUAD, 'SCOREBOARD.md')).read())
    rows, pick = rank(slot, tags, seen, date)
    if not rows:
        log(f'no numbers yet for {slot}'); return None
    log(f'{"format":<22}{"posts":>6}{"typical":>9}{"expect":>8}{"80% range":>14}{"picked":>8}')
    for r in rows:
        log(f'{r["format"]:<22}{r["n"]:>6}{r["avg"] or "-":>9}{r["est"]:>8}{str(r["low"]) + "-" + str(r["high"]):>14}{r["share"]:>7}%')
    log(f'\nmake today: {pick}  ({tags["formats"][slot][pick]})')
    n = sum(r['n'] for r in rows)
    if n < 20:
        log(f'only {n} posts behind this: a lean, not a law. A core EARLY trend or a real news peg can beat it')
    left = [k for k in seen if k.startswith('gs-') and k not in {p['slug'] for p in tags['posts']} | set(tags.get('not_ours', []))]
    if left:
        log('no format tag yet (add to formats.json): ' + ', '.join(left))
    return pick

"""The production line for one video: what is done, what is next, and the post / fix / hold decision.

  python3 social/studio/vstudio next  <social/godsquad/DATE/v1>          the one next step, with its command
  python3 social/studio/vstudio brief <.../v1>                           the blind judge's prompt (paste it into a subagent)
  python3 social/studio/vstudio judge <.../v1> '{"fails":[{"item":"C1","why":"...","t":4.2}]}'     save a judge's answer
  python3 social/studio/vstudio posted <.../v1> tiktok=123 instagram=456 facebook=789              mark it scheduled

Why: a worker that restarts mid-run lost the thread for 11-14 hours on Dec 10, 13, 14 and 21 and missed the slot. The
whole state is in the video's folder, so whoever picks it up runs `next`, does that one step, and repeats
until it says DONE. Nothing depends on what a session remembers.

The verdict is math, not mood. One blind judge swings by about 10 points on the same video (Dec 10-21: 63/81, 90/83,
95/92, 85/75), so a score near the bar gets a second blind judge and the two are averaged. Truth items (A1-A5) are
never averaged away: one judge flagging one costs its full points. The best build is the one that posts, not the last.
"""
import datetime, glob, hashlib, json, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [p for p in (HERE, os.path.dirname(HERE)) if p not in sys.path]
from preflight import GATE, POINTS  # noqa: E402

BAR = 80
GRAY = (68, 90)          # one judge in here is not enough evidence either way
MAX_BUILDS = 2           # first build + one fix round
SLOTS = {'v1': '12:00', 'v2': '18:00'}
ITEMS = '|'.join(POINTS)


def _load(p, default=None):
    try:
        with open(p) as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def paths(d):
    d = os.path.abspath(d if os.path.isdir(d) else os.path.dirname(d))
    spec = os.path.join(d, 'spec.json')
    s = _load(spec, {})
    out = os.path.normpath(os.path.join(d, s.get('out', 'out/video.mp4')))
    return d, spec, s, out


def build_id(d, spec):
    """Same spec + same voice = same build."""
    h = hashlib.sha1(json.dumps({k: v for k, v in spec.items() if k not in ('credits', 'title', 'own_brand', 'mna_prep')}, sort_keys=True).encode())   # posting-only keys stay out
    vo = os.path.normpath(os.path.join(d, (spec.get('voice') or {}).get('file') or 'vo.mp3'))
    if os.path.exists(vo):
        h.update(open(vo, 'rb').read())
    for sh in spec.get('shots', []):   # Dec 30: redrawn boards kept the old id and inherited the old judge's score
        for k in ('img', 'src'):
            f = os.path.normpath(os.path.join(d, sh[k])) if sh.get(k) else None
            if f and os.path.isfile(f):
                h.update(hashlib.sha1(open(f, 'rb').read()).digest())
    return h.hexdigest()[:8]


def keep_build(d, spec, out):
    """Called after each build: keep every version, so the best one can post even if the fix round made it worse."""
    b = build_id(d, spec)
    k = os.path.join(os.path.dirname(out), 'builds')
    os.makedirs(k, exist_ok=True)
    shutil.copy(out, os.path.join(k, b + '.mp4'))
    log = os.path.join(d, 'builds.json')
    bs = [x for x in _load(log, []) if x['id'] != b] + [{'id': b, 'at': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%MZ')}]
    json.dump(bs, open(log, 'w'), indent=1)
    shutil.copy(os.path.join(d, 'spec.json'), os.path.join(d, f'spec-{b}.json'))
    return b


# ---------------------------------------------------------------- verdict
def points(fails):
    return 100 - sum(POINTS.get(i, 0) for i in {f['item'] for f in fails})


def combine(judges):
    """[{'fails': [...]}, ...] -> average score, with any flagged truth item (A*) counted against every judge."""
    if not judges:
        return None
    truth = [f for j in judges for f in j.get('fails', []) if f['item'].startswith('A')]
    return round(sum(points(j.get('fails', []) + truth) for j in judges) / len(judges), 1)


def verdict(builds):
    """builds: [(id, [judge, ...]), ...] oldest first -> (action, build id, score, why)
    action: judge | judge again | fix | post | hold"""
    if not builds:
        return 'build', None, None, 'nothing built yet'
    b, js = builds[-1]
    if not js:
        return 'judge', b, None, 'no blind score yet'
    s = combine(js)
    if len(js) == 1 and GRAY[0] <= s < GRAY[1]:
        return 'judge again', b, s, f'{s} is inside the noise band {GRAY[0]}-{GRAY[1]}: get a second blind judge'
    scored = [(combine(j), k, i) for k, (i, j) in enumerate(builds) if j]
    best = max(scored)
    if best[0] >= BAR:
        return 'post', best[2], best[0], f'best build {best[2]} averages {best[0]} (bar {BAR})'
    if len(scored) < MAX_BUILDS:
        return 'fix', b, s, f'{s} is under {BAR}: one fix round'
    return 'hold', best[2], best[0], f'best of {len(scored)} judged builds is {best[0]}, under {BAR}'


def judges_of(d, b):
    return [_load(p, {}) for p in sorted(glob.glob(os.path.join(d, f'judge-{b}-*.json')))]


def save_judge(d, text):
    d, spec_p, spec, out = paths(d)
    j = json.loads(re.search(r'\{.*\}', text, re.S).group(0))
    fails = j.get('fails')
    if not isinstance(fails, list):
        raise SystemExit('judge answer needs a "fails" list (empty = a clean 100)')
    bad = [f.get('item') for f in fails if f.get('item') not in POINTS]
    if bad:
        raise SystemExit(f'unknown rubric item(s) {bad}: use {ITEMS}')
    b = build_id(d, spec)
    n = len(judges_of(d, b)) + 1
    json.dump(j, open(os.path.join(d, f'judge-{b}-{n}.json'), 'w'), indent=1, ensure_ascii=False)
    return b, n, points(fails)


BRIEF = '''You are a blind judge of one short vertical video. You did not make it. Do not read any other file in its folder
(no spec, no report, no other judge) and do not ask the maker anything.

Watch:  {mp4}
Sheet:  {sheet}   (frames every 0.5 s for 3 s, then every 2 s, with the words being said)
Post text: {caps}
Rubric: {rubric}

How: read the rubric, look at the sheet, pull extra full-size frames with ffmpeg wherever something looks off, and
transcribe the audio (faster-whisper small.en) to check every word. Score only what a viewer sees or hears. An item
fails only when you can point at the second and say what is wrong; taste is not a fail. Items about posting settings
(A4, B3, F3) are not visible here: leave them out.

Answer with JSON only:
{{"fails": [{{"item": "C1", "t": 4.2, "why": "rank card covers his mouth"}}], "best": "strongest moment", "worst": "weakest moment"}}
Allowed items: {items}. No fails = {{"fails": []}}.'''


def brief(d):
    d, _, _, out = paths(d)
    caps = ', '.join(sorted(glob.glob(os.path.join(d, 'caption-*.txt')))) or '(not written yet: skip F1/F2 post-text checks)'
    return BRIEF.format(mp4=out, sheet=os.path.splitext(out)[0] + '.sheet.jpg', caps=caps, items=ITEMS,
                        rubric=os.path.normpath(os.path.join(HERE, '..', '..', 'RUBRIC.md')))


# ---------------------------------------------------------------- state machine
def _clock_left(d, now=None):
    v = (re.match(r'v\d', os.path.basename(d)) or [''])[0]   # v2b / v1-math use their kind's slot
    m = re.search(r'(\d{4}-\d\d-\d\d)', d)
    if v not in SLOTS or not m:
        return ''
    try:
        from zoneinfo import ZoneInfo
        tz = ZoneInfo('America/New_York')
    except Exception:
        return ''
    slot = datetime.datetime.strptime(f'{m.group(1)} {SLOTS[v]}', '%Y-%m-%d %H:%M').replace(tzinfo=tz)
    left = (slot - (now or datetime.datetime.now(tz))).total_seconds() / 3600
    if left < 0:
        return f'{SLOTS[v]} ET slot passed {-left:.1f} h ago: use the next free window tonight or tomorrow (slots.py)'
    return f'{left:.1f} h to the {SLOTS[v]} ET slot'


def _slot_taker(d):
    """Another folder of the same day + kind (v2 vs v2-sat) already holds the slot on every network
    (Dec 31: ZEUS's v2 brief still read VOICE ~300 cr after v2-sat took 6 PM). Returns its name or ''."""
    import schedule
    base = os.path.basename(os.path.normpath(d))
    kind = (re.match(r'v\d', base) or [''])[0]
    if not kind:
        return ''
    par = os.path.dirname(os.path.normpath(d))
    for g in sorted(glob.glob(os.path.join(par, kind)) + glob.glob(os.path.join(par, kind + '-*'))):
        if os.path.normpath(g) == os.path.normpath(d):
            continue
        x = _load(os.path.join(g, 'posted.json'), {}) or {}
        if not x.get('moved_to') and all(x.get(k) for k in schedule.nets_of(g)):
            return os.path.basename(g)
    return ''


def status(d, analyze=None):
    """(stage, what to do, command)"""
    d, spec_p, spec, out = paths(d)
    me = 'python3 social/studio/vstudio'
    rel = os.path.relpath(d, os.path.normpath(os.path.join(HERE, '..', '..', '..')))
    ids = _load(os.path.join(d, 'posted.json'), {}) or {}
    import schedule
    if ids and all(ids.get(n) for n in schedule.nets_of(d)):
        return 'DONE', 'scheduled: ' + ', '.join(f'{k} {v}' for k, v in ids.items()), ''
    if ids:   # Dec 27: one id used to read as DONE, so a restart between creates left IG/FB unscheduled
        net, what = schedule.next_step(d)
        return 'POST', 'PART-SCHEDULED, finish it now: ' + what, f'{me} schedule {rel}'
    rep = os.path.join(d, 'report.md')
    if os.path.exists(rep) and re.search(r'\b(HELD|POSTED|SCHEDULED|DEFERRED)\b', open(rep).read()[:900]):
        return 'DONE', 'report.md closes this video', ''
    if not spec:
        return 'SPEC', 'no spec.json: write the script + spec (README "Story rules"; stills from one set)', f'{me} stills'
    vo = os.path.normpath(os.path.join(d, spec['voice']['file']))
    words = os.path.normpath(os.path.join(d, spec['voice'].get('words') or 'words.json'))
    b = build_id(d, spec)
    taker = '' if os.path.exists(os.path.join(d, 'builds.json')) else _slot_taker(d)
    if taker:   # spend nothing on a slot that is already filled
        return 'SLOT TAKEN', f'{taker} already holds this slot on every network. Buy no voice: park this spec for the next open slot (write BANK.md), or move it with schedule --date/--at once built', ''
    built = os.path.exists(out) and _load(os.path.splitext(out)[0] + '.report.json', {}).get('build') == b
    if not built:
        if analyze is None:
            from preflight import analyze
        r = analyze(spec_p)
        if r['score_max'] < GATE:
            return 'FIX SPEC', f'best possible score is {r["score_max"]} (need {GATE}+): ' + '; '.join(f'{f["item"]} {f["msg"]}' for f in r['fails'])[:900], f'{me} preflight {rel}/spec.json --fix'
        if not os.path.exists(vo):
            return 'VOICE', f'script passes preflight at {r["score_max"]}: buy ONE Liam take (about {r["voice_credits_est"]} credits), save {rel}/vo.mp3 + words.json (word timings), commit both right away', f'{me} hear {rel}/spec.json'
        if not os.path.exists(words):
            return 'WORDS', 'vo.mp3 has no word timings', f'{me} hear {rel}/spec.json --save'
        return 'BUILD', f'preflight {r["score_max"]}', f'{me} build {rel}/spec.json'
    bs = [x['id'] for x in _load(os.path.join(d, 'builds.json'), [])]
    act, bid, s, why = verdict([(i, judges_of(d, i)) for i in bs])
    if act in ('judge', 'judge again'):
        return 'JUDGE', why + ': start a fresh blind subagent with the brief, save its JSON', f"{me} brief {rel}   then   {me} judge {rel} '<json>'"
    if act == 'fix':
        fl = [f'{f["item"]} {f.get("t", "")}s {f.get("why", "")}' for j in judges_of(d, bid) for f in j.get('fails', [])]
        return 'FIX', why + '. Fix only these, touch nothing that passed: ' + '; '.join(fl)[:900], f'{me} build {rel}/spec.json'
    if act == 'post' and _load(os.path.join(d, 'schedule.json')):
        import schedule
        return 'POST', f'{why}. ' + schedule.next_step(d)[1], f'{me} schedule {rel}'
    if act == 'post':
        return 'POST', f'{why}. SCHEDULE NOW (Bekir, Dec 22: as soon as the judges pass, for the slot time; do not wait). File: {os.path.relpath(os.path.join(os.path.dirname(out), "builds", bid + ".mp4"), os.path.dirname(os.path.dirname(os.path.dirname(HERE))))}. AI labels on, cover at 1000 ms, first comment = the caption link. Host it, then {me} schedule {rel} --media <url> prints each call', f'{me} schedule {rel} --media <hosted url>'
    return 'HOLD', why + ': do not post. Write report.md with the word HELD and a REEVALUATIONS.md entry', ''


def show(d, log=print):
    st, what, cmd = status(d)
    left = '' if st == 'DONE' else _clock_left(os.path.abspath(d))
    log(f'{os.path.relpath(os.path.abspath(d))}: {st}' + (f'   ({left})' if left else ''))
    log('  ' + what)
    if cmd:
        log('  run: ' + cmd)
    return st


def posted(d, pairs):
    d = paths(d)[0]
    ids = dict(p.split('=', 1) for p in pairs)
    p = os.path.join(d, 'posted.json')
    json.dump({**_load(p, {}), **ids}, open(p, 'w'), indent=1)
    return ids




def ahead(root, start, days=3):
    """Which of the next `days` dates already have V1/V2 scheduled on all their networks (posted.json).
    Returns [(date, kind, 'done'|'part'|'built'|'brief'|'none')]. APOLLO/ATHENA read it first:
    'done' = skip; anything else = the next D-1 buffer to build (Dec 26: Dec 26+27 V1 were done, no build)."""
    import datetime as _dt, schedule
    d0 = _dt.date.fromisoformat(start)
    out = []
    for i in range(days):
        day = (d0 + _dt.timedelta(days=i)).isoformat()
        for kind in ('v1', 'v2'):
            f = os.path.join(root, day, kind)
            ids = _load(os.path.join(f, 'posted.json'), {})
            nets = schedule.nets_of(f)
            n = sum(1 for k in nets if ids.get(k))
            sib = [_load(os.path.join(g, 'posted.json'), {}) for g in sorted(glob.glob(f + '-*'))]   # Dec 27: two bots, one slot
            if any(all(x.get(k) for k in nets) and not x.get('moved_to') for x in sib): st = 'done'
            elif ids.get('moved_to'): st = 'moved->' + ids['moved_to']   # Dec 27: md-10x built for Dec 29, slot taken, posted Dec 30
            elif n == len(nets): st = 'done'
            elif n: st = 'part'
            elif os.path.exists(os.path.join(f, 'builds.json')): st = 'built'
            elif os.path.exists(os.path.join(root, day, 'brief.md')): st = 'brief'
            else: st = 'none'
            out.append((day, kind, st))
    return out

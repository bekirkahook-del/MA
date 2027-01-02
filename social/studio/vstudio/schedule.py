"""Restart-proof scheduling for vstudio (ATHENA, Dec 27, 2026).

Why: worker restarts land between the three createScheduledPost calls. Dec 23 the IG/FB posts slipped a day;
Dec 27 the Dec 29 V1 sat half-scheduled for 12 h. And `next` used to call a video DONE once posted.json held ANY id.

How: `vstudio schedule <folder> --media <hosted url>` writes schedule.json once: the hosted file and the exact
createScheduledPost arguments for every network (one per call, never in parallel). Every later call (or `next`)
prints only the first network with no id yet, plus the duplicate check, so a fresh session after a restart just
does the next printed step. `vstudio posted` fills the ids; the video is DONE only when all its networks have one.

Networks (Bekir, Dec 31, 2026): TikTok and Facebook get every video. Instagram only gets videos that tie to M&A Prep:
spec.json `"mna_prep": false` keeps a general finance or market video off it (copygate.networks also catches clear cases).

    python3 social/studio/vstudio schedule social/godsquad/2026-12-29/v1 --media https://... [--date 2026-12-29] [--at 12:00]
    python3 social/studio/vstudio schedule social/godsquad/2026-12-29/v1          # what is still pending
"""
import datetime, glob, json, os, re, subprocess, sys

sys.path.insert(1, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from copygate import networks  # noqa: E402
SLOTS = {'v1': '12:00', 'v2': '18:00'}
BRAND, TZ = '7259200', 'America/New_York'
GAP_MIN = 10                     # IG + FB go 10 minutes after TikTok (README "Posting")


def _load(p, default=None):
    try:
        return json.load(open(p))
    except (OSError, ValueError):
        return default


def nets_of(folder, title=None):
    """The networks this video goes to, from spec.json."""
    spec = _load(os.path.join(folder, 'spec.json'), {}) or {}
    return networks(title or spec.get('title') or '', spec.get('mna_prep'))


def _plus(hhmm, minutes):
    t = datetime.datetime.strptime(hhmm, '%H:%M') + datetime.timedelta(minutes=minutes)
    return t.strftime('%H:%M')


def _offset(day, hhmm):
    """-05:00 or -04:00 for that New York date and time."""
    try:
        from zoneinfo import ZoneInfo
        dt = datetime.datetime.strptime(f'{day} {hhmm}', '%Y-%m-%d %H:%M').replace(tzinfo=ZoneInfo(TZ))
        o = dt.utcoffset().total_seconds() / 3600
        return f'{"-" if o < 0 else "+"}{abs(int(o)):02d}:00'
    except Exception:
        return '-05:00'


def first_link(text):
    """The mnaprep.com link from the caption's last lines, without '(link in bio)'."""
    for line in reversed(text.strip().split('\n')):
        m = re.search(r'mnaprep\.com[^\s)]*', line)
        if m:
            return m.group(0).rstrip('.,')
    return 'mnaprep.com/play'


def build_plan(folder, media, day=None, at=None, title=None, caption=None):
    """Every network's createScheduledPost arguments, from caption.txt + spec title."""
    kind = (re.match(r'v\d', os.path.basename(os.path.normpath(folder))) or [''])[0]   # v2b, v1-math -> v2, v1 (Dec 28)
    day = day or re.search(r'(\d{4}-\d\d-\d\d)', os.path.abspath(folder)).group(1)
    at = at or SLOTS.get(kind, '12:00')
    caption = caption if caption is not None else open(os.path.join(folder, 'caption.txt')).read().strip()
    spec = _load(os.path.join(folder, 'spec.json'), {}) or {}
    title = (title or spec.get('title') or caption.split('\n')[0])[:90]
    link = first_link(caption)
    plan = {'media': media, 'day': day, 'brand': BRAND, 'calls': {}}
    for net in networks(title, spec.get('mna_prep')):
        hhmm = at if net == 'tiktok' else _plus(at, GAP_MIN)
        info = {'autoPublish': True, 'draft': False, 'descendants': [], 'hasNotReadNotes': False,
                'media': [media], 'mediaAltText': [], 'videoCoverMilliseconds': 1000, 'shortener': False,
                'providers': [{'network': net}], 'text': caption,
                'publicationDate': {'dateTime': f'{day}T{hhmm}:00', 'timezone': TZ},
                'firstCommentText': '' if net == 'tiktok' else link}
        if net == 'tiktok':
            info['tiktokData'] = {'privacyOption': 'PUBLIC_TO_EVERYONE', 'commercialContentOwnBrand': spec.get('own_brand', True),   # a pure ranking sells nothing (VIRAL.md)
                                 
                                  'title': title, 'isAigc': True}
        elif net == 'instagram':
            info['instagramData'] = {'type': 'REEL', 'showReelOnFeed': True, 'isAiGenerated': True}
        else:
            info['facebookData'] = {'type': 'REEL', 'title': title}   # Metricool has no FB AI field (sent true Dec 29-31, came back false): the label rides in the mp4 (engine.ai_tag)
        plan['calls'][net] = {'blogId': BRAND, 'date': f'{day}T{hhmm}:00{_offset(day, hhmm)}',
                              'info': json.dumps(info, ensure_ascii=False)}
    return plan


def plan_path(folder):
    return os.path.join(folder, 'schedule.json')


def write_plan(folder, media, **kw):
    """Write schedule.json once. A second call with another media URL is refused: the first upload is the one
    already in use (re-hosting after a restart is how a day ends up with two different files)."""
    p = plan_path(folder)
    old = _load(p)
    if old and old.get('media') != media:
        raise SystemExit(f'schedule.json already uses {old["media"]}; delete it only if no network has an id yet')
    if not old:
        json.dump(build_plan(folder, media, **kw), open(p, 'w'), indent=1, ensure_ascii=False)
    elif kw.get('day') or kw.get('at'):
        replan(folder, day=kw.get('day'), at=kw.get('at'))
    return _load(p)


def replan(folder, day=None, at=None):
    """New time for the networks with no id yet; the file and the ids already made stay (Dec 29: a missed slot
    used to mean deleting schedule.json by hand)."""
    p = plan_path(folder)
    old = _load(p)
    fresh = build_plan(folder, old['media'], day=day or old['day'], at=at)
    for net in pending(folder):
        old['calls'][net] = fresh['calls'][net]
    old['day'] = fresh['day']
    json.dump(old, open(p, 'w'), indent=1, ensure_ascii=False)
    return old


def when_of(plan, net):
    """The planned New York time of one network's post (aware datetime)."""
    from zoneinfo import ZoneInfo
    t = json.loads(plan['calls'][net]['info'])['publicationDate']['dateTime']
    return datetime.datetime.fromisoformat(t).replace(tzinfo=ZoneInfo(TZ))


def scan(root, today=None, days=3, now=None):
    """Every video folder from (today - days) on that passed its judges or holds a plan but lacks an id on some
    network. [(folder, what)] -- the list a restarted or fresh session finishes first (Dec 29)."""
    from zoneinfo import ZoneInfo
    now = now or datetime.datetime.now(ZoneInfo(TZ))
    today = today or now.date()
    out = []
    for d in sorted(os.listdir(root)) if os.path.isdir(root) else []:
        try:
            day = datetime.date.fromisoformat(d)
        except ValueError:
            continue
        if day < today - datetime.timedelta(days=days):
            continue
        for kind in sorted(os.listdir(os.path.join(root, d))):
            f = os.path.join(root, d, kind)
            if not (re.match(r'v\d', kind) and os.path.isdir(f)):
                continue
            ids = _load(os.path.join(f, 'posted.json'), {}) or {}
            if ids.get('moved_to') or ids.get('held') or all(ids.get(n) for n in nets_of(f)):
                continue
            plan = _load(plan_path(f))
            if not plan and not ids:
                try:
                    import pipeline
                    if pipeline.status(f)[0] != 'POST':
                        continue
                except Exception:
                    continue
                out.append((f, 'judged, not hosted: host it, then vstudio schedule <folder> --media <url>'))
                continue
            left = pending(f)
            if plan and when_of(plan, left[0]) <= now + datetime.timedelta(minutes=10):
                out.append((f, f'{", ".join(left)} missing and the planned time has passed: pick the next free window '
                               f'(getScheduledPosts, up to 9:20 PM ET, else tomorrow), then vstudio schedule <folder> --date D --at HH:MM'))
            else:
                out.append((f, next_step(f)[1]))
    return out


def pending(folder):
    ids = _load(os.path.join(folder, 'posted.json'), {}) or {}
    plan = _load(plan_path(folder))
    nets = nets_of(folder)
    if plan:   # the plan may have been written with its own --title
        nets = [n for n in nets if n in plan['calls']]
    return [n for n in nets if not ids.get(n)]


def next_step(folder):
    """(net or None, text): the one call to make now, with the duplicate check first."""
    plan = _load(plan_path(folder))
    left = pending(folder)
    if not left:
        return None, 'every network has an id: DONE'
    if not plan:
        return 'host', (f'missing on {", ".join(left)}. Host the judged build (Higgsfield media_upload -> curl PUT with '
                        f'If-None-Match: * -> media_confirm), then run: vstudio schedule {folder} --media <url>')
    net = left[0]
    c = plan['calls'][net]
    when = json.loads(c['info'])['publicationDate']['dateTime']
    check = (f'FIRST getScheduledPosts brandId {plan["brand"]} for {plan["day"]} (tz {TZ}): if a {net} post at {when} '
             f'with this media/caption already exists, a restart hit after the create: record its id, do not create again.')
    return net, (f'{len(left)} left ({", ".join(left)}). {check}\nTHEN createScheduledPost (only {net}, alone):\n'
                 + json.dumps(c, ensure_ascii=False, indent=1)
                 + f'\nTHEN at once: vstudio posted {folder} {net}=<id>')


# ---------------------------------------------------------------- saved before posted (Jan 1, 2027)
# Jan 1 the noon video passed at 95 and was hosted at 4:46 AM, then createScheduledPost stopped on a permission
# prompt nobody answered. Nothing had been pushed, so the hourly FINISHER (another session, reads main) saw
# "nothing pending" until the slot was gone. So the plan goes to main BEFORE the first create call is printed.

def save(folder, msg, run=subprocess.run):
    """Commit this video's folder and push it to main. (ok, text). Only main is pushed: other branches are left alone."""
    try:
        return _save(folder, msg, run)
    except (OSError, subprocess.TimeoutExpired) as e:   # no git, or a pull/push that hangs: say so, never crash the posting step
        try:
            run(['git', '-C', os.path.abspath(folder), 'rebase', '--abort'], capture_output=True, text=True, timeout=30)
        except (OSError, subprocess.TimeoutExpired):
            pass
        return False, f'git did not finish: {e}'[:300]


def _save(folder, msg, run):
    folder = os.path.abspath(folder)
    def git(*a):
        return run(['git', '-C', folder, *a], capture_output=True, text=True, timeout=120)
    b = git('rev-parse', '--abbrev-ref', 'HEAD')
    if b.returncode:
        return False, 'not a git folder'
    if b.stdout.strip() != 'main':
        return False, f'on branch {b.stdout.strip()}, not main'
    r = git('add', '--', '.')
    if r.returncode:
        return False, r.stderr.strip()[-300:]
    if git('diff', '--cached', '--quiet', '--', '.').returncode:
        r = git('commit', '-qm', msg, '--', '.')
        if r.returncode:
            return False, (r.stderr or r.stdout).strip()[-300:]
    for _ in range(4):
        r = git('pull', '-q', '--rebase', '--autostash', 'origin', 'main')
        if r.returncode:
            git('rebase', '--abort')
            continue
        r = git('push', '-q', 'origin', 'HEAD:main')
        if not r.returncode:
            return True, 'on main'
    return False, r.stderr.strip()[-300:]


# ---------------------------------------------------------------- was every slot filled? (Jan 1, 2027)
# A scheduled task says "succeeded" as soon as it wakes its session, even if the video never posts.
# This reads the folders instead and calls an empty slot what it is: FAILED.

def _why(folder):
    for name, text in (('schedule.json', 'passed and hosted, but the posts were never made'),
                       ('builds.json', 'built, never booked'), ('spec.json', 'written, never built (or the build was never pushed)')):
        if os.path.exists(os.path.join(folder, name)):
            return text
    return 'no script'


def slots(root, day, now=None, grace=30):
    """[(kind, 'ok'|'held'|'FAILED'|'later', text)] for the noon and 6 PM video of one New York day."""
    from zoneinfo import ZoneInfo
    now = now or datetime.datetime.now(ZoneInfo(TZ))
    d0 = datetime.date.fromisoformat(day)
    out = []
    for kind, at in SLOTS.items():
        slot = datetime.datetime.fromisoformat(f'{day}T{at}:00').replace(tzinfo=ZoneInfo(TZ))
        if now < slot + datetime.timedelta(minutes=grace):
            out.append((kind, 'later', f'{at} not due yet')); continue
        best, text = 'FAILED', ''
        for back in range(-7, 8):   # a video moved from another day can fill this slot
            d = (d0 + datetime.timedelta(days=back)).isoformat()
            for f in sorted(glob.glob(os.path.join(root, d, kind + '*'))):
                if not os.path.isdir(f):
                    continue
                ids = _load(os.path.join(f, 'posted.json'), {}) or {}
                plan = _load(plan_path(f)) or {}
                if (ids.get('moved_to') or plan.get('day') or d) != day:
                    continue
                if d != day and not ids.get('moved_to') and abs((when_of(plan, next(iter(plan['calls']))) - slot).total_seconds()) > 3600:
                    continue   # yesterday's late video at 3 PM does not fill today's noon
                left = [n for n in nets_of(f) if not ids.get(n)]
                rel = f'{d}/{os.path.basename(f)}'
                if not left:
                    best, text = 'ok', f'{rel} booked on every network'
                elif best == 'FAILED' and (ids.get('held') or _held(f)):
                    best, text = 'held', f'{rel} held on purpose'
                elif best == 'FAILED':
                    some = len(left) < len(nets_of(f))
                    text = f'{rel}: ' + (f'missing on {", ".join(left)}' if some else _why(f))
        out.append((kind, best, text or 'no video folder for this slot'))
    return out


def _held(folder):
    p = os.path.join(folder, 'report.md')
    if not os.path.exists(p):
        return False
    with open(p) as f:
        return bool(re.search(r'\bHELD\b', f.read(900)))


def log_failed(log, day, rows):
    """One FAILED line per empty slot in runs.log, once. Returns the new lines."""
    old = ''
    if os.path.exists(log):
        with open(log) as f:
            old = f.read()
    new = []
    for kind, st, text in rows:
        key = f'SLOT FAILED {day} {SLOTS[kind]}'
        if st == 'FAILED' and key not in old:
            new.append(f'{key} ET ({kind}): {text}')
    if new:
        with open(log, 'a') as f:
            f.write(('' if not old or old.endswith('\n') else '\n') + '\n'.join(new) + '\n')
    return new

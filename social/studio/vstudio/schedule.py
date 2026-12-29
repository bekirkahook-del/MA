"""Restart-proof scheduling for vstudio (ATHENA, Dec 27, 2026).

Why: worker restarts land between the three createScheduledPost calls. Dec 23 the IG/FB posts slipped a day;
Dec 27 the Dec 29 V1 sat half-scheduled for 12 h. And `next` used to call a video DONE once posted.json held ANY id.

How: `vstudio schedule <folder> --media <hosted url>` writes schedule.json once: the hosted file and the exact
createScheduledPost arguments for every network (one per call, never in parallel). Every later call (or `next`)
prints only the first network with no id yet, plus the duplicate check, so a fresh session after a restart just
does the next printed step. `vstudio posted` fills the ids; the video is DONE only when all three have one.

    python3 social/studio/vstudio schedule social/godsquad/2026-12-29/v1 --media https://... [--date 2026-12-29] [--at 12:00]
    python3 social/studio/vstudio schedule social/godsquad/2026-12-29/v1          # what is still pending
"""
import datetime, json, os, re

NETS = ('tiktok', 'instagram', 'facebook')
SLOTS = {'v1': '12:00', 'v2': '18:00'}
BRAND, TZ = '7259200', 'America/New_York'
GAP_MIN = 10                     # IG + FB go 10 minutes after TikTok (README "Posting")


def _load(p, default=None):
    try:
        return json.load(open(p))
    except (OSError, ValueError):
        return default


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
    for net in NETS:
        hhmm = at if net == 'tiktok' else _plus(at, GAP_MIN)
        info = {'autoPublish': True, 'draft': False, 'descendants': [], 'hasNotReadNotes': False,
                'media': [media], 'mediaAltText': [], 'videoCoverMilliseconds': 1000, 'shortener': False,
                'providers': [{'network': net}], 'text': caption,
                'publicationDate': {'dateTime': f'{day}T{hhmm}:00', 'timezone': TZ},
                'firstCommentText': '' if net == 'tiktok' else link}
        if net == 'tiktok':
            info['tiktokData'] = {'privacyOption': 'PUBLIC_TO_EVERYONE', 'commercialContentOwnBrand': True,
                                  'title': title, 'isAigc': True}
        elif net == 'instagram':
            info['instagramData'] = {'type': 'REEL', 'showReelOnFeed': True, 'isAiGenerated': True}
        else:
            info['facebookData'] = {'type': 'REEL', 'title': title, 'isAiGenerated': True}   # Dec 29: FB has its own AI flag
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
    return _load(p)


def pending(folder):
    ids = _load(os.path.join(folder, 'posted.json'), {}) or {}
    return [n for n in NETS if not ids.get(n)]


def next_step(folder):
    """(net or None, text): the one call to make now, with the duplicate check first."""
    plan = _load(plan_path(folder))
    left = pending(folder)
    if not left:
        return None, 'all 3 networks have an id: DONE'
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

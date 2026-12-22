"""acting: the director. Decides, for every still of Jake that has a rig, what he does during the shot and when.

He reacts to what the viewer hears and sees at that moment, never to a random clock:
  mood      from the spec ("act": "smug" | {"mood": ...}), else the mood written down for that still in faces.json
  the hit   his reaction lands on the shot's first stressed word (or on the spec's "punch")
  accents   later stressed words get a brow flash and a tiny nod
  looks     when a card pops up he looks at it, then back: his eyes go first, ~4 frames after the card appears
"act": false on a shot (or on the whole spec) = the old still2motion move.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.dirname(HERE)
sys.path[:0] = [HERE, STUDIO, os.path.join(STUDIO, 'jakerig')]
import layout

SEE = .13                 # s between a card appearing and his eyes leaving for it
W, H = 1080, 1920


def rigged(img):
    try:
        from rig import has_rig
    except ImportError:          # no OpenCV here (CI or a fresh container): treat as not rigged
        return False
    return bool(img) and os.path.exists(img) and has_rig(img)


def rig_file(img):
    from rig import rig_path
    return rig_path(img)


def rig_row(img):
    try:
        from rig import row
    except ImportError:          # same: without OpenCV there is no rig record to read
        return {}
    return row(img)


def _norm(w):
    return re.sub(r'[^a-z0-9$%]', '', w.lower())


SMALL = set('a an the and or but so to of in on at for is it its i im he she they we you your my me his her with that this then than as if '
            'be been was were are am do does did have has had just not no yes up out from by about into one'.split())


def stress(words, caps, t0, t1):
    """[(s after the cut, strength)]: words the voice leans on. Caption highlights first, else long content words."""
    out = []
    for w, s, e in [(w[0], float(w[1]), float(w[2])) for w in words]:
        if not t0 - .05 <= s < t1 - .10:
            continue
        n = _norm(w)
        if not n or n in SMALL:
            continue
        hl = any(cs - .05 <= s < ce and n and n in _norm(str(h)) for cs, ce, _, h in caps if h)
        a = 1.0 if hl or re.search(r'\d', w) else .55 if e - s > .30 else 0
        if a:
            out.append((round(max(0., s - t0) + .04, 2), a))       # the vowel sits a hair after the word starts
    return out


def direct(k, shot, t0, t1, cards, caps, words, before=None):
    """The act for one still shot, or None (no rig / switched off). before = the shot just before it."""
    a = shot.get('act', True)
    if a is False or not rigged(shot.get('img')):
        return None
    a = dict(mood=a) if isinstance(a, str) else dict(a) if isinstance(a, dict) else {}
    from act import MOODS, mood_of
    face = layout.info(shot) or {}
    dur = t1 - t0
    act = dict(mood=mood_of(a.get('mood') or rig_row(shot['img']).get('mood') or face.get('mood', '')), size=float(a.get('size', 1.0)), seed=str(a.get('seed', shot.get('at', k))))
    if before and before.get('img') and os.path.abspath(before['img']) == os.path.abspath(shot['img']):
        act['cont'] = True
    st = stress(words, caps, t0, t1)
    if 'hit' in a:
        act['hit'] = float(a['hit'])
    elif shot.get('punch_rel') is not None and shot['punch_rel'] > 0:
        act['hit'] = round(float(shot['punch_rel']), 2)
    else:
        lead = [t for t, w in st if .12 <= t <= min(.85, .5 * dur) and w == 1.0] or [t for t, w in st if .12 <= t <= min(.6, .45 * dur)]
        act['hit'] = lead[0] if lead else .16
    beats = []
    # cards: he looks where the viewer is looking
    box = layout.face_px(shot, 0, dur)
    if box and a.get('look_at_cards', True) and act['mood'] != 'sleep':
        fx, fy = (box[0] + box[2]) / 2, box[1] + .30 * (box[3] - box[1])
        last = -9.
        for s, e, kind, p in sorted(cards, key=lambda c: c[0]):
            r = s - t0 + SEE
            if not .20 <= r < dur - .30 or r - last < 1.0:
                continue
            b = layout.card_box(kind, p)
            if not b:
                continue
            dx, dy = ((b[0] + b[2]) / 2 - fx) / W, ((b[1] + b[3]) / 2 - fy) / H
            if abs(dy) > abs(dx) * .4:                 # cards sit centred above or below him: aim a little to the side he faces anyway
                dx *= .6
            gx, gy = max(-.34, min(.34, dx * 1.1)), max(-.26, min(.26, dy * .75))
            if abs(gx) + abs(gy) > .06:
                beats.append(dict(t=round(r, 2), kind='look', gaze=[round(gx, 3), round(gy, 3)], hold=round(min(.95, max(.45, .45 * (dur - r))), 2)))
                last = r
    n = 0
    for t, w in st:
        if t > act['hit'] + .45 and t < dur - .12 and w == 1.0 and all(abs(t - b['t']) > .5 for b in beats) and n < 1 + dur / 1.6:
            beats.append(dict(t=t, kind='accent', amp=round(.7 + .3 * w, 2))); n += 1
    beats += a.get('beats', [])
    act['beats'] = sorted(beats, key=lambda b: b['t'])
    return act

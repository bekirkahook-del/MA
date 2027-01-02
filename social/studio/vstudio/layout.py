"""Auto-layout: cards never cover Jake's face, never leave the safe zone, never get refused for a few pixels.

Why: "card over chin/mouth" (C1) and "text in the app UI band" (C2) cost points in 11 of 15 critic rounds up to
Dec 21. Both are geometry, so the engine solves them before the render instead of a critic finding them after it.

  fit_card()   moves a card up, then shrinks it, until it clears the app UI
  solve()      picks a tighter crop of the still (frame = [zoom, anchor]) so the face sits in the free band
  overlaps()   what is still covering a face, sampled over time (used by preflight C1)

Face boxes (brow to chin, ears out) live in vid/lib/jake/faces.json under "_faces". Add one for every new still:
  python3 social/studio/vstudio faces <still.jpg>     draws the box so you can check it by eye
"""
import json, os

import gfx

W, H = gfx.W, gfx.H
HERE = os.path.dirname(os.path.abspath(__file__))
FACES_JSON = os.path.normpath(os.path.join(HERE, '..', '..', 'vid', 'lib', 'jake', 'faces.json'))
UI_BOTTOM = 1430      # TikTok/Reels draw the username, caption and nav below this
CAP_BAND = {'lower': (1240, 1352), 'top': (205, 317), 'mid': (945, 1057)}


def cap_order(pref):
    """Where captions go, best place first. A shot can ask for its own ("cap_zone"): Ep 10, Dec 27, two faces in one
    frame, and the lower band ran across the sleeping one (judge C1)."""
    return (pref,) + tuple(z for z in ('lower', 'top') if z != pref)
CAPS_FREE_MAX = 1240  # a caps_free chip ends above the caption line
FACE_TOP = 100        # brow line never higher than this (eyes then sit well under the app's top bar)
MAX_FRAME = 1.4       # tightest re-crop of a still: 1536x2752 source stays sharp to about 1.42x
PAD = 14              # px of air between a face and a card
BROW = .16            # a caption up top may touch the forehead: only the face below this share of the box counts there
_db = None


def db(path=None):
    global _db
    if _db is None or path:
        try:
            _db = json.load(open(path or FACES_JSON))
        except (OSError, ValueError):
            _db = {}
    return _db


def info(shot):
    """Face record of the still on screen: {'box': [x0,y0,x1,y1], 'set', 'look', 'fit'} or None."""
    if shot.get('face') and len(shot['face']) == 4:
        return {'box': shot['face']}
    name = os.path.basename(shot.get('img') or shot.get('still') or '')
    rec = db().get('_faces', {}).get(name)
    return rec if rec and rec.get('box') else None


# ---------------------------------------------------------------- geometry
def apply_frame(box, frame):
    """Box (fractions) after the still is re-cropped: frame = [zoom, anchor_y] (0 = keep the top, 1 = keep the bottom)."""
    if not frame:
        return tuple(box)
    z, fy = frame
    x0, y0, x1, y1 = box
    return ((x0 - .5) * z + .5, y0 * z - fy * (z - 1), (x1 - .5) * z + .5, y1 * z - fy * (z - 1))


def move_scale(shot, t, dur):
    """Zoom about the centre that still2motion adds at time t (must mirror still2motion.py)."""
    if shot.get('type', 'still') != 'still':
        return 1.0
    e = min(1.0, max(0.0, t / max(dur, 1e-6)))
    e = e * e * (3 - 2 * e)
    mv = shot.get('move', 'push')
    z = {'push': 1 + .08 * e, 'pull': 1.08 - .08 * e, 'punch': 1 + .03 * e, 'pan-left': 1.04, 'pan-right': 1.04}.get(mv, 1.0)
    pr = shot.get('punch_rel')
    if pr is not None and t > pr:
        z *= 1.12
    return z


def zoom_state(zm, t):
    """(scale, anchor) of the composite zoom at t. zoom = [z0, z1, anchor, seconds]."""
    z0, z1, fy, secs = zm[:4]
    e = min(1.0, t / max(secs, 1e-6))
    e = e * e * (3 - 2 * e)
    return z0 + (z1 - z0) * e, fy


def face_px(shot, t, dur):
    """Face box on screen in px, t seconds into the shot."""
    rec = info(shot)
    if not rec:
        return None
    x0, y0, x1, y1 = apply_frame(rec['box'], shot.get('frame') if shot.get('type', 'still') == 'still' else None)
    m = move_scale(shot, t, dur)
    x0, y0, x1, y1 = [(v - .5) * m + .5 for v in (x0, y0, x1, y1)]
    if shot.get('zoom'):
        z, fy = zoom_state(shot['zoom'], t)
        x0, x1 = (x0 - .5) * z + .5, (x1 - .5) * z + .5
        y0, y1 = y0 * z - fy * (z - 1), y1 * z - fy * (z - 1)
    return (x0 * W, y0 * H, x1 * W, y1 * H)


# ---------------------------------------------------------------- cards
_bb = {}


def card_box(kind, params, age=1.0):
    """Solid box of a card in px, without its drop shadow. (The old lint measured the shadow: a panel ending at
    y 1419 was refused as 1446, and the Dec 21 video that had scored 92 stopped building.)"""
    p = {k: v for k, v in params.items() if k not in ('hide_captions', 'face_aware', 'lint_ok', 'caps_free', 'line_at')}
    key = json.dumps([kind, p, age], sort_keys=True, default=str)
    if key not in _bb:
        gfx.SHADOW = False
        try:
            a = gfx.CARDS[kind](age, **p).getchannel('A')
        finally:
            gfx.SHADOW = True
        _bb[key] = a.point(lambda v: 255 if v > 60 else 0).getbbox()
    return _bb[key]


def fit_card(kind, params):
    """Return (params, note). Moves the card up, then shrinks it, until it ends above the app UI."""
    if kind not in ('hook', 'text', 'title', 'suspense', 'rank') or params.get('zone') == 'under':
        return params, None
    limit = CAPS_FREE_MAX if params.get('caps_free') else UI_BOTTOM
    bb = card_box(kind, params)
    if not bb or bb[3] <= limit:
        return params, None
    p = dict(params)
    was = bb[3]
    if kind == 'rank':
        p['y_shift'] = int(p.get('y_shift', 0)) - (bb[3] - limit)
        return p, f'moved up {bb[3] - limit}px (ended at y={was})'
    for sc in (1.0, .94, .88, .82, .76, .7):
        q = dict(p, scale=sc) if sc < 1 else dict(p)
        q.pop('y', None)
        b = card_box(kind, q)
        q['y'] = b[1] - max(0, b[3] - limit)
        b = card_box(kind, q)
        if b[3] <= limit and (q['y'] >= 960 or b[1] >= bb[1] - 90):
            return q, f'moved to y={b[1]}-{b[3]}' + (f', scaled {sc:.2f}' if sc < 1 else '') + f' (ended at y={was})'
    return q, f'moved to y={b[1]}-{b[3]}, scaled {sc:.2f} (ended at y={was})'


def obstacles(t0, t1, cards, caps, cap_pref='lower'):
    """[(y0, y1, what, x0, x1, start, end)] for every card/caption visible for 0.25 s+ inside [t0, t1]."""
    out = []
    low_busy = []
    for s, e, kind, p in cards:
        a, b = max(s, t0), min(e, t1)
        if b - a < .25:
            continue
        bb = card_box(kind, p)
        if bb:
            out.append((bb[1], bb[3], f'{kind} card', bb[0], bb[2], a, b))
        if not p.get('caps_free') or kind == 'cta':
            low_busy.append((a, b, p.get('zone'), p.get('hide_captions', kind == 'hook') or kind == 'cta'))
    for s, e, *_ in caps:
        a, b = max(s, t0), min(e, t1)
        if b - a < .1:
            continue
        hid = any(x < b and y > a and h for x, y, z, h in low_busy)
        if hid:
            continue
        busy = {z for x, y, z, h in low_busy if x < b and y > a}
        busy |= {'lower'} if busy & {'low', 'under'} else set()
        order = cap_order(cap_pref)
        z = next((z for z in order if z not in busy and not (z == 'top' and 'center' in busy)), None)
        if z:
            y0, y1 = CAP_BAND[z]
            out.append((y0, y1, 'caption', 110, 930, a, b))
    return out


def overlaps(shot, t0, t1, obs, step=.1, frac=.05):
    """Seconds each obstacle covers more than `frac` of the face: {what: (seconds, worst fraction)}."""
    res = {}
    if not info(shot):
        return res
    n = max(1, int((t1 - t0) / step))
    for i in range(n):
        t = (i + .5) * (t1 - t0) / n
        f = face_px(shot, t, t1 - t0)
        area = max(1, (f[2] - f[0]) * (f[3] - f[1]))
        for y0, y1, what, x0, x1, a, b in obs:
            if not (a <= t0 + t < b):
                continue
            top = f[1] + BROW * (f[3] - f[1]) if y0 < H * .25 else f[1]
            ix = max(0, min(f[2], x1) - max(f[0], x0)); iy = max(0, min(f[3], y1) - max(top, y0))
            fr = ix * iy / area
            if fr > frac:
                s, w = res.get(what, (0, 0))
                res[what] = (round(s + (t1 - t0) / n, 2), round(max(w, fr), 2))
    return res


def _bands(obs, lo=FACE_TOP, hi=1500):
    """Free vertical bands between the obstacles, tallest first."""
    ys = sorted((y0, y1) for y0, y1, *_ in obs)
    out, y = [], lo
    for y0, y1 in ys:
        if y0 - y > 200:
            out.append((y, y0))
        y = max(y, y1)
    if hi - y > 200:
        out.append((y, hi))
    return sorted(out, key=lambda b: b[0] - b[1]) or [(lo, hi)]


def _frame_for(box, lo, hi, shot, dur):
    """Smallest [zoom, anchor] that puts the face between lo and hi for the whole move, or None."""
    m = max(move_scale(shot, t, dur) for t in (0, dur * .5, dur))
    inv = lambda y: (y - .5) / m + .5       # where a line must start so the camera move (about the centre) ends on y
    lo, hi = (lo + (PAD if lo > FACE_TOP else 0)) / H, (hi - PAD) / H
    lo, hi = (inv(lo) if lo < .5 else lo), (inv(hi) if hi > .5 else hi)
    x0, y0, x1, y1 = box
    y0 += BROW * (y1 - y0) if lo > .12 else 0
    if lo <= y0 and y1 <= hi:
        return [1.0, 0.0]
    z = 1.04
    while z <= MAX_FRAME + 1e-6:
        a = (y1 * z - hi) / (z - 1)          # anchor at least this (chin above the card)
        b = (y0 * z - lo) / (z - 1)          # anchor at most this (brow below the top band)
        a, b = max(0.0, a), min(1.0, b)
        if a <= b and (x1 - .5) * z * m + .5 <= 1.04 and (x0 - .5) * z * m + .5 >= -.04:
            return [round(z, 2), round(min(b, a + .15 * (b - a)), 3)]
        z += .02
    return None


def lower_cards(cards, t0, t1):
    """Slide the text cards seen in [t0, t1] down to the bottom of the safe zone: more room for the face."""
    moved = []
    for i, (s, e, kind, p) in enumerate(cards):
        if kind not in ('text', 'suspense') or p.get('zone') != 'lower' or p.get('caps_free') or min(e, t1) - max(s, t0) < .25:
            continue
        bb = card_box(kind, p)
        if bb and bb[3] < UI_BOTTOM - 24:
            cards[i] = (s, e, kind, dict(p, y=bb[1] + UI_BOTTOM - 10 - bb[3]))
            moved.append(i)
    return moved


def solve(shot, t0, t1, obs, first=False):
    """Fix one still shot in place. Returns a note for the log, or None when nothing had to change."""
    rec = info(shot)
    if not rec or shot.get('layout') == 'off':
        return None
    still = shot.get('type') == 'still'        # a clip or a talking shot is re-cropped by the compositor instead
    dur = t1 - t0
    if not overlaps(shot, t0, t1, obs) and not first:
        return None
    keep = {k: shot.get(k) for k in ('frame', 'zoom', 'move')}
    zoom = shot.get('zoom')
    hero = bool(zoom and zoom[0] > zoom[1] + .05)
    if zoom and (not hero or not still):       # a hand-set constant zoom was a manual version of this solver
        shot.pop('zoom')
        hero = hero and still
    if first and hero and not overlaps(shot, t0, t1, obs):
        return None
    # the spec's camera move first; if its 8% push eats the room, the gentler slide
    moves = [shot.get('move')] + (['pan-left'] if still and shot.get('move', 'push') in ('push', 'pull') else [])
    for mv, (lo, hi) in [(m, b) for m in moves for b in _bands(obs)]:
        if mv:
            shot['move'] = mv
        shot.pop('frame', None)
        fr = _frame_for(rec['box'], lo, hi, shot, dur)
        if not fr:
            continue
        if fr[0] > 1 and still:
            shot['frame'] = fr
        elif fr[0] > 1:
            shot['zoom'] = [fr[0], fr[0], fr[1], .1]
        if hero:                    # open on the face as big as the free band allows, then ease out
            x0, y0, x1, y1 = apply_frame(rec['box'], fr if fr[0] > 1 else None)
            z0 = min(zoom[0], (hi - lo - 2 * PAD) / H / (y1 - y0), 1.0 / (x1 - x0))
            if z0 < 1.06:
                shot.pop('zoom', None)
            else:
                cy = min((hi - PAD) / H - (y1 - y0) * z0 / 2, max((lo + PAD) / H + (y1 - y0) * z0 / 2, (lo + hi) / 2 / H))
                a = ((y0 + y1) / 2 * z0 - cy) / (z0 - 1)
                shot['zoom'] = [round(z0, 2), 1.0, round(min(1.0, max(0.0, a)), 3), zoom[3]]
        left = overlaps(shot, t0, t1, obs)
        if not left:
            return f'face kept clear: frame {fr}' + (f', open zoom {shot["zoom"]}' if hero and shot.get('zoom') else '')
    for k, v in keep.items():       # no crop clears it: put the spec's own framing back and let preflight report it
        if v is None:
            shot.pop(k, None)
        else:
            shot[k] = v
    return None


def auto(shots, bounds, cards, caps, cap_pref='lower'):
    """shots: spec shots in time order; bounds: [t0, t1, ...] seconds. cards: [(s, e, kind, params)] edited in place.
    Returns the list of notes (what was changed)."""
    notes = []
    for i, (s, e, kind, p) in enumerate(cards):
        q, n = fit_card(kind, p)
        if n:
            cards[i] = (s, e, kind, q)
            notes.append(f'{kind} card at {s:.2f}s {n}')
    for k, sh in enumerate(shots):
        obs = obstacles(bounds[k], bounds[k + 1], cards, caps, shots[k].get('cap_zone') or cap_pref)
        if info(sh) and overlaps(sh, bounds[k], bounds[k + 1], obs) and \
                lower_cards(cards, bounds[k], bounds[k + 1]):
            obs = obstacles(bounds[k], bounds[k + 1], cards, caps, shots[k].get('cap_zone') or cap_pref)
        n = solve(sh, bounds[k], bounds[k + 1], obs, first=k == 0)
        if n:
            notes.append(f'shot {k} ({os.path.basename(sh.get("img") or sh.get("src") or "")}) {n}')
    return notes

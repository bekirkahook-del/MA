"""Hold the still's light through the whole take. Cost: a few seconds of CPU per take, 0 credits.

Few-step video models let the light slide: contrast jumps on the second frame, and some takes sink or dip for a second
(Jake snow run, Dec 25, 2026: middle tones -30 to -58 of 255, while MiniMax H3 stays within 5 on the same still).

How: follow the same spots of the scene from frame to frame and look at how they changed. First undo what they all did
together (one tone curve, black stays black). Then a small colour table takes care of colours that turned on their own:
"spots of this colour drifted there, bring that colour back". Spots that get covered or leave the frame are thrown out.
Every STEP frames the last fixed frame becomes the new yardstick, so spots never have to be followed for long.

A story shot whose light really changes (sunrise, a shadow falls) must keep it: use raw colour there (`--raw-color`,
or `"light": "live"` on the shot in director.py).

Tried and dropped, all looked worse: matching averages per channel (purple suit), matching tones by rank (grey sky as
Jake grew in frame), a free 3x4 colour matrix (washed-out blacks, orange roses), one fix measured on the first frames
only (missed the slow slide after them), one saturation knob for everything (it alone made the roses rust brown).
"""
import numpy as np

W, H = 136, 240           # size for following spots; tall takes are 544x960
STEP = 8                  # frames until a fresh yardstick
KEEP = 0.6                # fit on the best-agreeing spots
FEW = 0.05                # fewer spots than this share: no trust, keep the last fix
LIMIT = np.array([[-0.65, -0.3], [2.0, 0.3]])                 # lift, white
LO, CELLS = np.array([0.0, -100, -100]), (14, 22, 22)       # colour table: Lab from black / -100 / -100 ...
SIZE = np.array([8.0, 10, 10])                              # ... in steps of this size
TRUST = 3.0               # a colour seen on fewer spots than this mostly keeps the plain fix
SMOOTH = 1.0              # frames; takes the jitter out of the fix
NONE = np.zeros(2)


def _lab(f):
    import cv2
    return cv2.cvtColor(f.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)


def bend(lab, fix):
    """Middle tones up by `lift`, everything brighter by `white`; colour itself is the table's job.
    The lift curve L(1+a)/(1+aL) keeps black and white in place and can never swap dark and light."""
    lift, white = fix
    out = lab.copy()
    out[..., 0] *= (1 + white) * (1 + lift) / (1 + lift * lab[..., 0] / 100)
    return out


def _corners(lab):
    """The 8 table cells around each colour and how much each counts."""
    at = np.clip((lab.reshape(-1, 3) - LO) / SIZE, 0, np.array(CELLS) - 1.001).astype(np.float32)
    low = at.astype(np.int32); part = at - low
    for c in range(8):
        step = np.array([c >> 2 & 1, c >> 1 & 1, c & 1], np.int32)
        i = low + step
        yield (i[:, 0] * CELLS[1] + i[:, 1]) * CELLS[2] + i[:, 2], np.abs(1 - step - part).prod(1)


def table(x, y):
    """Colour table from matched spots: what to add to a colour like `x` to land on `y`. Zero where nothing was seen."""
    x, y = x[::2], y[::2]                                      # half the spots say the same
    n, gap, ok, near = int(np.prod(CELLS)), y - x, np.ones(len(x)), list(_corners(x))

    def spread(v):                                             # soft neighbours, so the table has no steps
        v = v.reshape(*CELLS, -1)
        for ax in range(3):
            p = np.moveaxis(np.pad(v, [(1, 1) if a == ax else (0, 0) for a in range(4)]), ax, 0)
            v = np.moveaxis((p[:-2] + 4 * p[1:-1] + p[2:]) / 6, 0, ax)
        return v.reshape(n, -1)

    for loose in (24, 16, 10, 10):                             # vote loosely first, then tighten
        tot = np.zeros((n, 4))
        for i, w in near:
            for k, v in enumerate((gap[:, 0], gap[:, 1], gap[:, 2], 1.0)):
                tot[:, k] += np.bincount(i, w * ok * v, n)
        tot = spread(tot); tab = tot[:, :3] / (tot[:, 3:] + TRUST)
        miss = np.linalg.norm(gap - sum(tab[i] * w[:, None] for i, w in near), axis=1)
        ok = 1 / (1 + (miss / loose) ** 2) ** 2                # same colour, own story: counts for little
    return tab.astype(np.float32)


def look_up(tab, lab):
    return sum(tab[i] * w[:, None] for i, w in _corners(lab)).reshape(lab.shape)


def undo(frame, fix, tab=None):
    import cv2
    lab = bend(_lab(frame), fix).astype(np.float32)
    if tab is not None:                                    # looked up at half size: 4x faster, no visible difference
        h, w = lab.shape[:2]; half = cv2.resize(lab, (max(1, w // 2), max(1, h // 2)), interpolation=cv2.INTER_AREA)
        lab += cv2.resize(look_up(tab, half).astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
    lab[..., 0] = lab[..., 0].clip(0, 100)
    return (cv2.cvtColor(lab, cv2.COLOR_LAB2RGB).clip(0, 1) * 255).round().astype(np.uint8)


def fit(x, y):
    """The tone fix that brings Lab spots `x` back to `y`, judged on the spots that agree with each other."""
    x, y = x[:, 0], y[:, 0]; ok = np.ones(len(x), bool); fix = NONE
    for _ in range(8):
        a, b = x[ok], y[ok]
        # new + lift*old*new = (1+white)(1+lift)*old is a straight line in (gain, lift): plain least squares
        base = np.stack([a, -a * b / 100], 1)
        pinch = np.eye(2) * len(a)                             # a pinch of "no change", for flat scenes
        gain, lift = np.linalg.solve(base.T @ base + pinch, base.T @ b + pinch @ [1, 0])
        lift = np.clip(lift, *LIMIT[:, 0]); fix = np.clip([lift, gain / (1 + lift) - 1], *LIMIT)
        miss = np.abs(bend(x[:, None], fix)[:, 0] - y)
        ok = miss <= np.quantile(miss, KEEP)
    return fix


class Spots:
    """Where every spot of a start frame went, frame after frame."""

    def __init__(self, small):
        self.y, self.x = np.mgrid[0:H, 0:W].astype(np.float32)
        self.ok = np.ones((H, W), bool); self.last = self._shape(small)

    @staticmethod
    def _shape(small):
        """Local contrast only: following a spot must not depend on how bright the frame is."""
        import cv2
        return cv2.createCLAHE(3, (6, 10)).apply(cv2.cvtColor(small, cv2.COLOR_RGB2GRAY))

    def follow(self, small):
        import cv2
        flow = lambda a, b: cv2.calcOpticalFlowFarneback(a, b, None, 0.5, 4, 15, 3, 5, 1.2, 0)
        at = lambda f, x, y: [cv2.remap(f[..., k], x, y, cv2.INTER_LINEAR) for k in (0, 1)]
        new = self._shape(small)
        dx, dy = at(flow(self.last, new), self.x, self.y)
        x, y = self.x + dx, self.y + dy
        bx, by = at(flow(new, self.last), x, y)                # and back again: must land where it started
        self.ok &= (np.hypot(dx + bx, dy + by) < 0.7) & (x > 1) & (x < W - 2) & (y > 1) & (y < H - 2)
        self.x, self.y, self.last = x, y, new

    def pick(self, lab):
        import cv2
        return cv2.remap(lab, self.x, self.y, cv2.INTER_LINEAR)[self.ok]


def measure(frames):
    """One tone fix and one colour table per frame; frame 0 is the still and stays as it is."""
    import cv2
    small = [cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA) for f in frames]
    soft = [cv2.GaussianBlur(_lab(s), (0, 0), 1.5) for s in small]
    fixes, tabs = [NONE], [np.zeros((int(np.prod(CELLS)), 3), np.float32)]
    for i in range(1, len(frames)):
        if (i - 1) % STEP == 0:
            ref = bend(soft[i - 1], fixes[-1]).astype(np.float32); ref += look_up(tabs[-1], ref).astype(np.float32)
            spots = Spots(small[i - 1])
        spots.follow(small[i])
        if spots.ok.mean() < FEW:
            fixes.append(fixes[-1]); tabs.append(tabs[-1]); continue
        x, y = spots.pick(soft[i]), ref[spots.ok]
        fixes.append(fit(x, y)); tabs.append(table(bend(x, fixes[-1]), y))
    return np.array(fixes), np.array(tabs)


def steady(v):
    """Smooth over time, frame 0 left out."""
    out, t = v.copy(), np.arange(1, len(v))
    for i in t:
        w = np.exp(-0.5 * ((t - i) / SMOOTH) ** 2)
        out[i] = np.tensordot(w / w.sum(), v[1:], 1)
    return out


def hold(frames):
    """Frames (frame 0 = the still) with light and colour held. Returns a list of the same length."""
    frames = list(frames)
    if len(frames) < 2:
        return frames
    fixes, tabs = map(steady, measure(frames))
    return frames[:1] + [undo(*job) for job in zip(frames[1:], fixes[1:], tabs[1:])]

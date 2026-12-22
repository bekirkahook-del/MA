"""rig: draw one frame of a living Jake from his still + rig, at any pose. (Video time: numpy + OpenCV only.)

Every output frame is made in ONE resampling of the still's own pixels, so he stays as sharp as the still:
  eyes      repainted in place (lids slide, the iris rolls, the light on the eye stays put)
  face      skin follows the measured motion fields (head turn, nod, tilt, brows, smile, jaw)
  hair      trails the head
  body      breathing, leaning, shrugging, all fading out toward the desk, so hands and props stay planted
  set       a separate layer behind him: it never bends
"""
import json, math, os, sys
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE)]
import still2motion as s2m

W, H, FPS = s2m.W, s2m.H, 30
Q = 4                                  # motion is computed on a quarter-size grid, then scaled up smoothly
FIELDS = ['yaw', 'pitch', 'roll', 'brow', 'browin', 'smile', 'jaw']
UNIT = dict(yaw=-10, pitch=8, roll=8, brow=1, browin=1, smile=1, jaw=1)      # one unit of a field = this much pose
# everything a pose can hold. Angles in degrees (yaw + = his face turns to the right of the picture, pitch + = down...),
# lx/ly/hx/hy in face heights, gx/gy eye travel in half eye widths, lids 0 open .. 1 shut (below 0 = wider than drawn)
REST = dict(yaw=0., pitch=0., roll=0., browr=0., browl=0., browin=0., smile=0., jaw=0., lx=0., ly=0., push=0., breath=0., shrug=0.,
            hx=0., hy=0., gx=0., gy=0., lidr=0., lidl=0., squint=0., hand=0., wave=0., tap0=0., tap1=0., pupil=0., sq=0.)
sstep = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def rig_path(still):
    return os.path.join(s2m.LIB, 'rigs', s2m.matte_key(still) + '.npz')


def has_rig(still):
    return os.path.exists(rig_path(still))


_rows = None


def row(still):
    """What rigs.json says about this still. Hands, mood and anchor are read here at video time (no new bake needed)."""
    global _rows
    if _rows is None:
        with open(os.path.join(s2m.LIB, 'rigs.json')) as f:
            _rows = json.load(f)
    return _rows.get(os.path.basename(still), {})


def meta_of(z, still):
    m = json.loads(str(z['meta']))
    m.update({k: v for k, v in row(still).items() if k in ('hands', 'mood', 'anchor')})
    return m


def unpack(b):
    a = cv2.imdecode(b, cv2.IMREAD_UNCHANGED)
    return a if a.ndim == 2 else a[..., [2, 1, 0, 3]] if a.shape[2] == 4 else a[..., ::-1]


class Eye:
    def __init__(self, z, s, tex):
        g = lambda k: z[f'{s}_{k}']
        self.ox, self.oy, self.n = [int(v) for v in g('off')]
        self.x0, self.x1 = [int(v) for v in g('x')]
        self.up, self.lo, self.shut = g('up'), g('lo'), g('shut')
        self.el = g('iris_fit')
        self.ball = unpack(g('ball')).astype(np.float32)
        ir = unpack(g('iris')).astype(np.float32)
        a = ir[..., 3:] / 255
        self.iris = np.dstack([ir[..., :3] * a, a])                 # premultiplied
        self.glint = unpack(g('glint')).astype(np.float32)
        self.pupil = self.pupil_size()
        self.skin = unpack(g('skin'))
        n = self.n
        self.sl = (slice(self.oy, self.oy + n), slice(self.ox, self.ox + n))
        self.still = tex[self.sl].copy()
        self.yy, self.xx = np.mgrid[0:n, 0:n].astype(np.float32)
        self.h = float((self.lo - self.up)[self.x0:self.x1 + 1].max())
        self.w = float(self.x1 - self.x0 + 1)
        self.wide = float(np.clip(1.4 - .8 * self.h / self.w, .3, 1))             # a round eye has little room left to open
        self.mid = float(((self.lo + self.up) / 2)[self.x0:self.x1 + 1].mean())
        t = np.clip((np.arange(n) - self.x0) / max(1., self.x1 - self.x0), 0, 1)
        self.arc = np.float32(4 * t * (1 - t)) ** .6
        self.top = np.float32(self.up - max(.35 * self.h, .10 * n))
        self.bot = np.float32(self.lo + max(.22 * self.h, .07 * n))
        out = cv2.distanceTransform((self.open_mask(self.up, self.lo) < .5).astype(np.uint8), cv2.DIST_L2, 5)
        self.near = 1 - sstep(.045 * n, .15 * n, out)[..., None]          # the closed lid covers the whole rim, then melts into the skin
        x = np.arange(n); chord = np.interp(x, [self.x0, self.x1], [self.shut[self.x0], self.shut[self.x1]])
        self.shut = np.float32(self.shut - .22 * np.maximum(self.shut - chord, 0))        # a calm arc, not the bottom of a circle
        self.lid_skin(out)
        self.rest = None
        self.rest = self.still.astype(np.float32) - self.draw(0, 0, 0, 0)[0]
        self.err = float(np.abs(self.rest[self.open_mask(self.up, self.lo) > .5]).mean())
        self.last = None

    def lid_skin(self, out):
        """Clean skin where the eye was: his own skin from around the eye, carried smoothly across (no ring, no leftovers of the
        open eye). The shape of the lid is painted on it per frame (`form`), because it changes as the lid comes down."""
        n = self.n
        C = self.skin.astype(np.float32)
        L = C.mean(2)
        ring = (out > .075 * n) & (out < .26 * n)
        ok = ring & (L > .72 * np.median(L[ring])) if ring.any() else np.ones_like(ring)
        k = ok.astype(np.float32)
        acc, tot = np.zeros_like(C), np.zeros((n, n), np.float32)
        for sg, g in ((.05, 1.), (.10, .1), (.20, .01)):                    # near skin first, far skin only where there is no near skin
            acc += g * cv2.GaussianBlur(C * k[..., None], (0, 0), sg * n); tot += g * cv2.GaussianBlur(k, (0, 0), sg * n)
        M = cv2.GaussianBlur(acc / np.maximum(tot, 1e-6)[..., None], (0, 0), .03 * n)
        fine = C - cv2.GaussianBlur(C, (0, 0), .008 * n)                      # keep a breath of skin grain
        self.clean = M * np.float32([.985, .955, .95]) + np.clip(fine, -4, 4)
        x = np.arange(self.x0, self.x1 + 1)
        rim = np.concatenate([self.still[np.clip(np.round(self.up[x] + d).astype(int), 0, n - 1), x] for d in np.linspace(-.05 * n, .01 * n, 7)]).astype(np.float32)
        q = rim.mean(1)
        self.ink = np.minimum(np.median(rim[q <= np.percentile(q, 15)], 0), np.float32([92, 60, 50])) * .8       # his own lash colour

    def form(self, yu):
        """Light and shade of the lid at this moment: a crease on top, a soft bulge over the eyeball, turning under at the lashes."""
        u = np.abs(self.xx - (self.x0 + self.x1) / 2) / (.5 * self.w)
        win = 1 - sstep(.55, 1.05, u)
        top = self.up + .06 * (self.shut - self.up)
        v = (self.yy - top) / np.maximum(yu - top, .02 * self.n)
        far = np.clip((yu - self.up) / np.maximum(self.shut - self.up, 1), 0, 1)
        lid = .11 * np.exp(-((v - .45) / .27) ** 2) * (1 - .6 * u ** 2) - .20 * sstep(.60, 1.02, v) - .17 * np.exp(-(v / .11) ** 2)
        under = -.15 * np.exp(-np.maximum(self.yy - yu, 0) / (.045 * self.n))
        return 1 + win * far * np.where(self.yy <= yu, lid, under)

    def rho(self):
        c, s = math.cos(math.radians(self.el[4])), math.sin(math.radians(self.el[4]))
        yy, xx = np.mgrid[0:self.n, 0:self.n].astype(np.float32)
        X, Y = xx - self.el[0], yy - self.el[1]
        return X, Y, np.sqrt(((c * X + s * Y) / self.el[2]) ** 2 + ((c * Y - s * X) / self.el[3]) ** 2)

    def pupil_size(self):
        """Pupil edge as a share of the iris: where the ring average climbs half way from black to iris colour."""
        X, Y, r = self.rho()
        L = self.iris[..., :3].mean(2)
        m = [float(np.median(L[(r >= k / 20) & (r < (k + 1) / 20)])) if ((r >= k / 20) & (r < (k + 1) / 20)).any() else 0. for k in range(18)]
        lo, hi = min(m[:6]), max(m[8:17])
        k = next((i for i in range(3, 17) if m[i] > lo + .5 * (hi - lo)), 10)
        return float(np.clip(k / 20, .25, .72))

    def dilate(self, d):
        """The iris with its pupil d (share) bigger or smaller."""
        X, Y, r = self.rho()
        a, b = self.pupil, float(np.clip(self.pupil * (1 + d), .15, .82))
        q = np.where(r < b, r * a / b, a + (r - b) * (1 - a) / (1 - b))
        k = np.where(r < 1, q / np.maximum(r, 1e-3), 1.)
        return cv2.remap(self.iris, (self.el[0] + X * k).astype(np.float32), (self.el[1] + Y * k).astype(np.float32), cv2.INTER_LINEAR)

    def open_mask(self, yu, yl):
        x = np.arange(self.x0, self.x1 + 1)
        m = np.zeros((self.n, self.n), np.uint8)
        a, b = yu[x], np.maximum(yl[x], yu[x])
        if (b - a).max() < .35:
            return m.astype(np.float32)
        p = np.concatenate([np.stack([x, a], 1), np.stack([x, b - 1], 1)[::-1]])
        cv2.fillPoly(m, [np.round(p * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        return cv2.GaussianBlur(m, (0, 0), .7).astype(np.float32) / 255

    def reach(self, dx, dy):
        """Soft stop: the iris may tuck under a corner or a lid, but never leave the eye."""
        out = []
        for d, c, a, b, r in ((dx, self.el[0], self.x0, self.x1, self.el[2]), (dy, self.el[1], self.mid - self.h / 2, self.mid + self.h / 2, self.el[3])):
            lo, hi = min(-.02 * self.n, a + .55 * r - c), max(.02 * self.n, b - .55 * r - c)
            lim = hi if d > 0 else -lo
            out.append(math.copysign(lim * math.tanh(abs(d) / lim), d) if lim > 0 else 0.)
        return out

    def draw(self, gx, gy, lid, squint, pupil=0., share=(1., 1.)):
        """-> eye patch (float RGB), and how far from the drawn eye it is in px"""
        n = self.n
        p = max(0., lid)
        yu = self.up + p * (self.shut - self.up) if lid >= 0 else self.up + lid * self.wide * self.h * self.arc
        q = max(p, .30 * squint)
        yl = self.lo + q * (self.shut - self.lo)
        yl = np.maximum(yl, yu)
        dx, dy = self.reach(gx * self.w / 2, gy * self.w / 2)
        dx, dy = [math.copysign(min(abs(d), abs(g) * self.w / 2 * k), d) for d, g, k in ((dx, gx, share[0]), (dy, gy, share[1]))]
        # skin: the lid rolls out of its fold and slides down (up when he stares)
        t = np.clip((self.yy - self.top) / np.maximum(yu - self.top, 1), 0, 1) * (self.yy <= yu)
        b = np.clip((self.bot - self.yy) / np.maximum(self.bot - yl, 1), 0, 1) * (self.yy >= yl)
        y1 = self.yy + (self.up - yu) * t + (self.lo - yl) * b
        S = cv2.remap(self.still, self.xx, y1.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        w = float(sstep(0., .3, p))
        if w > 0:
            C = self.clean * self.form(yu)[..., None]
            v = self.near * w
            S = S * (1 - v) + C * v
            slope = np.sqrt(1 + np.gradient(cv2.GaussianBlur(yu[None].astype(np.float32), (0, 0), .01 * n)[0]) ** 2)
            r = max(1., .0125 * n)
            r = r * (.55 + .6 * self.arc[None])
            u = (self.yy - yu + .3 * r) / (r * slope)
            line = np.exp(-np.where(u > 0, (u / .7) ** 2, (u / 1.25) ** 2)) * self.arc[None] ** .5 * .86 * w       # lashes ride on the edge of the lid
            S = S * (1 - line[..., None]) + self.ink * line[..., None]
        m = self.open_mask(yu, yl)[..., None]
        if m.max() > 0:
            R = max(self.w, self.h) * .62
            cx0, cx1 = self.el[0] - (self.x0 + self.x1) / 2, self.el[0] - (self.x0 + self.x1) / 2 + dx
            fs = math.sqrt(max(.2, 1 - (cx1 / R) ** 2)) / math.sqrt(max(.2, 1 - (cx0 / R) ** 2))
            fs = min(1.12, max(.8, fs))
            A = np.float32([[fs, 0, self.el[0] * (1 - fs) + dx], [0, 1, dy]])
            I = cv2.warpAffine(self.dilate(pupil) if abs(pupil) > .01 else self.iris, A, (n, n), flags=cv2.INTER_LINEAR)
            g = cv2.warpAffine(self.glint, np.float32([[1, 0, .35 * dx], [0, 1, .35 * dy]]), (n, n), flags=cv2.INTER_LINEAR)
            ball = self.ball
            if lid < 0:                                                    # staring: the white stretches up with the lid
                c = (self.up + self.lo) / 2
                v = np.clip((c - self.yy) / np.maximum(c - yu, 1), 0, 1.2)
                ball = cv2.remap(ball, self.xx, (self.yy + (self.up - yu) * v).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            B = ball * (1 - I[..., 3:]) + I[..., :3] + g
            drop = np.maximum(yu - self.up, 0)
            if p > 0:
                sh = .42 * np.exp(-np.maximum(self.yy - yu, 0) / (.09 * self.h + 2)) * np.clip(drop / (.15 * self.h + 1), 0, 1)
                B = B * (1 - sh[..., None])
            S = S * (1 - m) + B * m
        return S, max(math.hypot(dx, dy), abs(lid) * self.h, .3 * abs(squint) * self.h)

    def paint(self, tex, gx, gy, lid, squint, pupil=0., share=(1., 1.)):
        k = tuple(round(v * 8) for v in (gx * self.w / 2, gy * self.w / 2, lid * self.h, squint * self.h * .3)) + (round(pupil, 2), round(share[0], 2), round(share[1], 2))      # to 1/8 px of the still
        if k == self.last:
            return
        self.last = k
        S, d = self.draw(gx, gy, lid, squint, pupil, share)
        S = S + self.rest * math.exp(-(d / 2.) ** 2)
        tex[self.sl] = np.clip(S + .5, 0, 255).astype(np.uint8)


class Rig:
    def __init__(self, still, frame=None, zoom=1.0):
        """frame = (zoom, anchor) re-crop like still2motion; zoom = the closest the camera gets (keeps close-ups sharp)."""
        from PIL import Image
        self.z = z = dict(np.load(rig_path(still), allow_pickle=False))
        self.meta = m = meta_of(z, still)
        im = s2m.cover_crop(Image.open(still).convert('RGB'))
        self.w, self.h = im.size
        self.rgb = np.asarray(im).copy()
        a = np.asarray(s2m.matte(still).resize(im.size, Image.BICUBIC))
        # framing: still px -> output px at zoom 1
        fz, fy = frame if frame and frame[0] > 1 else (1.0, 0.0)
        self.s0 = W / (self.w / fz)
        self.o0 = ((self.w - self.w / fz) / 2, fy * (self.h - self.h / fz))
        shrink = 1 / (self.s0 * zoom)
        self.pre = .35 * math.sqrt(max(0., shrink * shrink - 1))
        self.eyes = {s: Eye(z, s, self.rgb) for s in m['eyes']}
        k = self.w / 1536
        se = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * round(r * k) + 1,) * 2)
        soft = cv2.GaussianBlur(cv2.erode(a, se(3)), (0, 0), 1.6 * k)
        hard = cv2.dilate(a, se(13)) > 20
        fill = cv2.GaussianBlur(cv2.resize(unpack(z['room']), (self.w, self.h), interpolation=cv2.INTER_CUBIC), (0, 0), 1.5 * k)      # the room behind him
        g = cv2.GaussianBlur(hard.astype(np.float32), (0, 0), 4 * k)[..., None]
        self.plate = self.smooth((fill * g + self.rgb * (1 - g)).astype(np.uint8))
        self.alpha = soft
        self.alpha4 = cv2.resize(soft, (self.w // 4, self.h // 4), interpolation=cv2.INTER_AREA)
        self.fields = z['fields'].astype(np.float32) / 127 * z['fscale'][:, None, None, None]
        self.J = np.float32(z['M'][:2, :2])
        self.Mi = np.float32(np.linalg.inv(z['M'])[:2])
        self.chin, self.brow = np.float32(m['chin']), np.float32(m['brow'])
        self.mid, self.fs = np.float32(m['mid']), float(m['face'])
        self.anchor = float(m.get('anchor', 2.4))             # faces below the chin where the body stops moving
        self.tex = None
        self.sides()

    def sides(self):
        mx = float(self.Mi[0] @ np.float32([*self.mid, 1]))              # nose line on the face grid
        n = self.fields.shape[1]
        self.brow_side = np.float32(sstep(mx - 38, mx + 38, (np.arange(n) + .5) * 512 / n))[None, :, None]

    def smooth(self, a):
        return cv2.GaussianBlur(a, (0, 0), self.pre) if self.pre > .15 else a

    def texture(self, st):
        """The still with his eyes repainted, premultiplied by the cut-out."""
        ch = self.tex is None
        share = [1., 1.]                                                    # both eyes always look at the same thing: the one that runs out of
        big = max([e.w for e in self.eyes.values()], default=1)             # room first holds the other back (a sliver of a far eye does not count)
        for e in self.eyes.values():
            if e.w > .5 * big:
                for i, (g, d) in enumerate(zip((st['gx'], st['gy']), e.reach(st['gx'] * e.w / 2, st['gy'] * e.w / 2))):
                    if abs(g) > 1e-3: share[i] = min(share[i], abs(d) / (abs(g) * e.w / 2))
        for s, e in self.eyes.items():
            before = e.last
            e.paint(self.rgb, st['gx'], st['gy'], st['lid' + s], st['squint'], st['pupil'], share)
            ch |= before != e.last
        if self.tex is None:
            rgb = self.smooth(self.rgb)
            self.tex = np.dstack([(rgb * (self.alpha[..., None].astype(np.float32) / 255)).astype(np.uint8), self.alpha])
        elif ch:
            for e in self.eyes.values():
                r = int(3 * self.pre + 2)
                y0, x0 = max(0, e.oy - r), max(0, e.ox - r)
                a = self.smooth(self.rgb[y0:e.oy + e.n + r, x0:e.ox + e.n + r])
                h, w = a.shape[:2]
                A = self.alpha[y0:y0 + h, x0:x0 + w, None].astype(np.float32) / 255
                self.tex[y0:y0 + h, x0:x0 + w, :3] = (a * A).astype(np.uint8)
        return self.tex

    def sample(self, F, X, Y):
        """Field on the face grid at still px (X, Y) -> motion in still px."""
        k = F.shape[0] / 512
        cx = self.Mi[0, 0] * X + self.Mi[0, 1] * Y + self.Mi[0, 2]
        cy = self.Mi[1, 0] * X + self.Mi[1, 1] * Y + self.Mi[1, 2]
        f = cv2.remap(F, (cx + .5) * k - .5, (cy + .5) * k - .5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        return self.J[0, 0] * f[..., 0] + self.J[0, 1] * f[..., 1], self.J[1, 0] * f[..., 0] + self.J[1, 1] * f[..., 1]

    def mix(self, st, names):
        F = 0
        for n in names:
            u = st[n] / UNIT[n]
            if abs(u) > 1e-5:
                i = 2 * FIELDS.index(n)
                F = F + u * self.fields[i] + u * u * self.fields[i + 1]
        return None if isinstance(F, int) else F

    def warp(self, X, Y, st):
        """Output-side still px (X, Y) -> where that point sits on the still. Undone in order: body, head, hair, face."""
        fs, cx, cy = self.fs, self.chin[0], self.chin[1]
        s = (Y - cy) / fs
        r = 1 - sstep(.15, self.anchor, s)                                    # 1 = head and neck, 0 = planted
        x = (X - cx) / fs
        side = np.exp(-(x / 1.7) ** 2)                                        # far-out props and hands move less
        up = sstep(-3.1, -2.1, s)                                             # things high above his head are not him
        r = r * side * up
        rib = sstep(.1, .55, s) * (1 - sstep(.8, self.anchor, s))
        sh = sstep(.05, .4, s) * (1 - sstep(.75, 1.5, s)) * side
        br = st['breath']
        dx = st['lx'] * r * fs + br * .010 * fs * rib * x * side
        dy = st['ly'] * r * fs - br * .020 * fs * r * (1 - .35 * (s < .1)) - st['shrug'] * .09 * fs * sh
        if st['push']:
            k = st['push'] * r
            dx = dx + k * (X - cx); dy = dy + k * (Y - (cy + .8 * fs))
        if st['sq']:                                                          # squash and stretch of the head, standing on the chin
            q = st['sq'] * (1 - sstep(-.12, .30, s)) * side * up
            dx = dx - .55 * q * (X - cx); dy = dy + q * (Y - cy)
        for h in self.meta.get('hands', []):
            hx, hy, rad = h['at'][0] * self.w, h['at'][1] * self.h, h['r'] * self.w
            g = np.exp(-(((X - hx) ** 2 + (Y - hy) ** 2) / (rad * rad)) ** 1.5)
            u = st['hand']
            dx = dx + g * u * h.get('dx', 0) * fs
            dy = dy + g * (u * h.get('dy', 0) + (st[f"tap{h['tap'][0]}"] * h['tap'][1] if 'tap' in h else 0)) * fs
            if 'rub' in h:                                                         # rubbing his neck: small strokes along the skin
                dx = dx + g * st['wave'] * h['rub'][0] * fs; dy = dy + g * st['wave'] * h['rub'][1] * fs
            if 'rot' in h:
                th = math.radians(h['rot']) * (st['wave'] if h.get('wave') or h.get('wag') else u)
                px, py = X - h['piv'][0] * self.w, Y - h['piv'][1] * self.h
                dx = dx + g * ((1 - math.cos(th)) * px - math.sin(th) * py); dy = dy + g * (math.sin(th) * px + (1 - math.cos(th)) * py)
        X, Y = (X - dx).astype(np.float32), (Y - dy).astype(np.float32)
        if st['hx'] or st['hy']:
            c = self.mid - np.float32([0, .25 * fs])
            d = np.sqrt((X - c[0]) ** 2 + (Y - c[1]) ** 2) / fs
            g = sstep(.55, 1.15, d) * (1 - sstep(-.05, .45, (Y - self.brow[1]) / fs)) * (1 - sstep(1.5, 2.2, d))
            X, Y = X - g * st['hx'] * fs, Y - g * st['hy'] * fs
        F = self.mix(st, ('yaw', 'pitch', 'roll'))
        if F is not None:
            u, v = self.sample(F, X, Y); X, Y = X + u, Y + v
        F = self.mix(st, ('browin', 'smile', 'jaw'))
        g = self.brow_side
        a, b = st['browr'], st['browl']
        if abs(a) + abs(b) > 1e-5:                                        # each brow on its own
            A, B = self.fields[2 * FIELDS.index('brow')], self.fields[2 * FIELDS.index('brow') + 1]
            w = a * (1 - g) + b * g
            F = (0 if F is None else F) + w * A + w * w * B
        if F is not None:
            u, v = self.sample(F, X, Y); X, Y = X + u, Y + v
        return X, Y

    def maps(self, cam, st):
        """cam = (scale, tx, ty): output px = scale * framed px + t"""
        k = cam[0] * self.s0
        xs = (np.arange(W // Q, dtype=np.float32) + .5) * Q - .5
        ys = (np.arange(H // Q, dtype=np.float32) + .5) * Q - .5
        X = np.repeat(((xs - cam[1]) / k + self.o0[0])[None], H // Q, 0)
        Y = np.repeat(((ys - cam[2]) / k + self.o0[1])[:, None], W // Q, 1)
        return self.warp(X.astype(np.float32), Y.astype(np.float32), st)

    def frame(self, cams, states):
        """cams = [(set camera, his camera)], states = [pose], one per moment of the open shutter. -> 1080x1920 RGB"""
        cb = cams[len(cams) // 2][0]                           # the set moves under 1 px while the shutter is open: draw it once
        k = cb[0] * self.s0
        A = np.float32([[k, 0, cb[1] - k * self.o0[0]], [0, k, cb[2] - k * self.o0[1]]])
        b = cv2.warpAffine(self.plate, A, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        F, box = [], None
        for (_, cf), st in zip(cams, states):
            X, Y = self.maps(cf, st)
            if box is None:                                    # only the part of the frame he can be in
                a = cv2.remap(self.alpha4, X / 4, Y / 4, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) > 0
                ys, xs = np.where(a.any(1))[0], np.where(a.any(0))[0]
                if not len(ys):
                    return b
                box = [max(0, ys[0] - 5), min(H // Q, ys[-1] + 6), max(0, xs[0] - 5), min(W // Q, xs[-1] + 6)]
                y0, y1, x0, x1 = [int(v) * Q for v in box]
            X, Y = [cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)[y0:y1, x0:x1] for m in (X, Y)]
            F.append(cv2.remap(self.texture(st), X, Y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE))
        f = F[0]
        if len(F) > 1:
            s = F[0].astype(np.uint16)
            for g in F[1:]:
                s = cv2.add(s, g, dtype=cv2.CV_16U)
            f = cv2.convertScaleAbs(s, alpha=1 / len(F))
        inv = cv2.cvtColor(255 - f[..., 3], cv2.COLOR_GRAY2RGB)
        b[y0:y1, x0:x1] = cv2.add(cv2.cvtColor(f, cv2.COLOR_RGBA2RGB), cv2.multiply(b[y0:y1, x0:x1], inv, scale=1 / 255))
        return b

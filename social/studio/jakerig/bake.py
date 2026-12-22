#!/usr/bin/env python3
"""bake: stage 2. Turns a still + its measured poses into a rig: vid/lib/jake/rigs/<content hash>.npz (~150 KB).

  python3 social/studio/jakerig/bake.py [still.jpg ...] [--check out.jpg]     # seconds per still, no GPU, no torch

A rig holds no copy of the still, only what is needed to move it:
  fields   how every point of the face travels for a unit of head turn / nod / tilt / brow / smile / jaw (from neural.py)
  eyes     lid curves, eyeball without iris, whole iris, light on the eye, closed lid
  body     chin, brow, eye line and size of the face, so breathing, leaning and hair know where he is
rigs.json next to the stills holds the few hand corrections (an iris the fit gets wrong, hands that may move, ...).
"""
import io, json, math, os, sys
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import eyefit as E
from neural import CACHE

G = 128                       # the motion fields are smooth: a 128 grid over the 512 px face crop is plenty
FIELDS = ['yaw', 'pitch', 'roll', 'brow', 'browin', 'smile', 'jaw']


def png(a, q=95):
    ext, par = ('.webp', [cv2.IMWRITE_WEBP_QUALITY, q])
    a = a[..., [2, 1, 0, 3]] if a.ndim == 3 and a.shape[2] == 4 else a[..., ::-1] if a.ndim == 3 else a
    return np.frombuffer(cv2.imencode(ext, a, par)[1].tobytes(), np.uint8)


def flow(d, d0):
    """Backward motion: a point of the posed face d was at p + flow(p) on the neutral face d0."""
    g = lambda x: cv2.cvtColor(x, cv2.COLOR_RGB2GRAY)
    f = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    f.setFinestScale(0); f.setPatchSize(8); f.setPatchStride(3); f.setVariationalRefinementIterations(12)
    return f.calc(g(d), g(d0), None)


def extend(F, know, s):
    """Smooth a field where it was measured (know) and carry it on smoothly where it was not."""
    return E.fill(np.dstack([F, F[..., :1] * 0]).astype(np.float32), know, s)[..., :2]


def fields(z, fg, eyes_c, face_c, brow_x, soft=5.):
    """-> {name: (plus, minus)} smoothed 512-grid fields. fg/eyes_c/face_c = masks in crop px."""
    yy, xx = np.mgrid[0:512, 0:512].astype(np.float32)
    edge = np.clip(np.minimum(np.minimum(xx, 511 - xx), np.minimum(yy, 511 - yy)) / 40, 0, 1)
    edge = edge * edge * (3 - 2 * edge)
    know = (fg > .9) & ~eyes_c
    out = {}
    for k in FIELDS:
        rigid = k in ('yaw', 'pitch', 'roll')
        pair = []
        for sg in '+-':
            if 'r_' + k + sg not in z:
                pair.append(None); continue
            F = flow(z['r_' + k + sg], z['r_0'])
            F = np.dstack([cv2.medianBlur(F[..., i].copy(), 5) for i in (0, 1)])
            if k in ('brow', 'browin'):           # the soft render also repaints the eye: keep the brow's own motion only
                F = brow_field(F, *brow_x, k)
            else:
                F = extend(F, know, soft if rigid else 3.)
            m = edge if rigid else edge * cv2.GaussianBlur(face_c, (0, 0), 14)
            pair.append(tame(F * m[..., None]))
        out[k] = pair
    return out


def tame(F, lim=.42):
    """No fold, ever: wherever a field stretches skin by more than lim per unit, smooth it until it does not."""
    for s in (4, 7, 11, 17, 26):
        g = np.max([np.abs(np.gradient(F[..., i], axis=ax)) for i in (0, 1) for ax in (0, 1)], 0)
        bad = (g > lim).astype(np.float32)
        if bad.sum() < 4:
            break
        w = np.clip(cv2.GaussianBlur(cv2.dilate(bad, np.ones((9, 9))), (0, 0), 6) * 1.5, 0, 1)[..., None]
        F = F * (1 - w) + cv2.GaussianBlur(F, (0, 0), s) * w
    return F


def brow_field(F, lmk, Mi, k):
    """The soft render repaints lids and wrinkles when a brow moves; what we want is the brow itself. Its motion is one
    affine move per brow (robust fit on the brow hairs), carried by the forehead and dying out at eye, hairline, temple."""
    p = lmk @ np.float32(Mi[:2, :2]).T + np.float32(Mi[:2, 2])
    yy, xx = np.mgrid[0:512, 0:512].astype(np.float32)
    val, wei = np.zeros((512, 512, 2), np.float32), np.zeros((512, 512), np.float32)
    mv = []
    for b0, b1, e0 in ((145, 165, 0), (165, 185, 24)):
        br, e = p[b0:b1], p[e0:e0 + 24]
        m = cv2.fillConvexPoly(np.zeros((512, 512), np.uint8), cv2.convexHull(np.int32(br)), 1) > 0
        c, w = br.mean(0), max(12., float(np.ptp(br[:, 0])))
        P = np.stack([(xx[m] - c[0]) / w, (yy[m] - c[1]) / w, np.ones(m.sum())], 1); V = F[m]
        ok = np.ones(len(P), bool)
        for _ in range(4):
            q = np.linalg.lstsq(P[ok] * [1, .3, 1], V[ok], rcond=None)[0]
            r = np.hypot(*(P * [1, .3, 1] @ q - V).T); ok = r <= max(.4, np.percentile(r, 70))
        q[0] = np.clip(q[0], -.35 * w, .35 * w); mv.append(q[2])
        X, Y = (xx - c[0]) / w, (yy - c[1]) / w
        A = np.stack([X.clip(-.7, .7), Y.clip(-.3, .3) * .3, np.ones_like(X)], -1) @ q
        drop = max(.12, (e[:, 1].min() - br[:, 1].max()) / w + .10)                       # brow to lid
        t = Y - (np.interp(xx[0], np.sort(br[:, 0]), br[np.argsort(br[:, 0]), 1]) - c[1])[None] / w
        fall = np.exp(-np.maximum(np.abs(X) - .45, 0) ** 2 / .10) * np.where(t < 0, np.exp(-(t / .62) ** 2), np.exp(-(np.maximum(t - .10, 0) / drop) ** 2 * 1.6))
        g = np.exp(-(X ** 2 + Y ** 2) / .5)[..., None]
        val += A * fall[..., None] * g; wei += g[..., 0]
    return (val / np.maximum(wei, 1e-4)[..., None]).astype(np.float32)


def shut_line(C, x0, x1, up, lo):
    """Where the lids meet on the closed-eye picture: the darkest smooth ARC around the lower lid. (Three numbers describe it, so it
    can never wriggle, whatever the picture looks like.) -> (line in the picture, line where his lids will meet)"""
    L = cv2.cvtColor(C, cv2.COLOR_RGB2GRAY).astype(np.float32)
    n = x1 - x0 + 1
    h = max(4., float((lo - up).max()))
    s = max(1., .4 * h / 40 + .6 * n / 60)
    D = cv2.GaussianBlur(L, (0, 0), s) - cv2.GaussianBlur(L, (0, 0), 5 * s)
    x = np.arange(x0, x1 + 1, dtype=np.float32)
    u = np.linspace(-1, 1, n)
    g = max(h, .55 * n)                                              # a squinting eye still shuts like a normal one
    c0, c1, c2 = [q.ravel() for q in np.meshgrid(np.linspace(-.40, .24, 33), np.linspace(-.16, .16, 9), np.linspace(-.22, .16, 9), indexing='ij')]
    ys = lo[x0:x1 + 1][None] + g * (c0[:, None] + c1[:, None] * u + c2[:, None] * (u * u - 1 / 3))
    ys = np.maximum(ys, up[x0:x1 + 1][None] + .3 * (lo - up)[x0:x1 + 1][None])
    v = cv2.remap(D, np.repeat(x[None], len(ys), 0), ys.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    m = np.abs(D[int(max(0, up.min())):int(lo.max() + .3 * g) + 1, x0:x1 + 1]).max() + 1e-3
    w = 1 - .6 * np.abs(u) ** 4
    cost = (v / m * w).mean(1) + 2.5 * (c0 + .06) ** 2 + .7 * c1 ** 2 + .7 * c2 ** 2
    line, y = (up + lo) / 2, (up + lo) / 2
    line[x0:x1 + 1] = E.smooth_curve(ys[int(np.argmin(cost))].astype(float), 2 * s)
    y[x0:x1 + 1] = np.minimum(line, lo + .02 * n)[x0:x1 + 1]
    return line, y


def lift(C, line, y, x0, x1, k):
    """Slide the closed lid so its lash line sits where his lids meet (the net shuts squinting eyes lower than they are drawn)."""
    n = len(C)
    d = np.zeros(n); d[x0:x1 + 1] = (line - y)[x0:x1 + 1]
    d = cv2.GaussianBlur(np.float32(d)[None], (0, 0), 4 * k)[0]
    if np.abs(d).max() < .4:
        return C
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    w = np.exp(-((yy - y[None]) / (3.2 * np.abs(d).max() + 4 * k)) ** 2)
    return cv2.remap(C, xx, (yy + d[None] * w).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def clean_lid(C, x0, x1, up, lo, k, solid):
    """The net sometimes leaves a ghost of the iris or the white of the eye on the closed lid. A lid is skin: colour comes from the skin
    around the eye, light and dark may only differ a little from it."""
    n = len(C)
    lab = cv2.cvtColor(C.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
    yy, xx = np.arange(n)[:, None], np.arange(n)[None]
    inside = (yy > up[None] - 3 * k) & (yy < lo[None] + 5 * k) & (xx > x0 - 4 * k) & (xx < x1 + 4 * k)
    know = ~inside & solid
    know &= lab[..., 0] > .68 * np.median(lab[..., 0][know])                    # lashes and creases are not skin tone
    base = E.fill(lab, know, 5 * k)
    d = lab - base
    lim = np.float32([7, 4, 4])
    d = lim * np.tanh(d / lim)
    m = cv2.GaussianBlur(inside.astype(np.float32), (0, 0), 2.5 * k)[..., None]
    out = cv2.cvtColor(np.float32(base + d), cv2.COLOR_LAB2RGB) * 255
    return np.clip(out * m + C * (1 - m), 0, 255).astype(np.uint8)


def eye(im, z, side, over, other=None, alpha=None):
    """One eye taken apart, in px of the 9:16 crop. Returns (dict, iris fit in crop px) or (None, None)."""
    lmk, i = z['lmk'], E.EYES[side][0]
    A, span = E.patch_matrix(lmk, side, E.S)
    k = span / E.S
    q = cv2.warpAffine(im, A, (E.S, E.S), flags=cv2.INTER_AREA if k > 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    m = None
    if over.get('open'):                      # hand-drawn outline, 256 patch px
        m = cv2.fillPoly(np.zeros((E.S, E.S), np.uint8), [np.int32(over['open'])], 1)
    else:
        m = E.opening(q, lmk[i:i + 24] @ A[:, :2].T + A[:, 2])
    if m is None:
        return None, None
    if over.get('iris'):
        el = list(over['iris']) + [0.] * (5 - len(over['iris'])) + [1.]
    else:
        el = E.iris(q, m, [v / k for v in other[:4]] if other else None)
    if el is None:
        return None, None
    if not over.get('open'):
        m = E.lash_off(q, m, el)
    # native ROI with whole-pixel offset: the eye is pasted back without a second resampling
    n = int(math.ceil(span))
    ox, oy = int(round(-A[0, 2] * k)), int(round(-A[1, 2] * k))
    ox, oy = max(0, min(ox, im.shape[1] - n)), max(0, min(oy, im.shape[0] - n))
    src = im[oy:oy + n, ox:ox + n]
    kk = n / E.S
    ball, ir, gl = E.take_apart(src, m, el, kk)
    x0, x1, U, D = E.lids(m)
    xs = (np.arange(n) + .5) / kk - .5
    up, lo = [np.interp(xs, np.arange(E.S), c) * kk for c in (U, D)]
    X0, X1 = int(math.ceil(x0 * kk)), int(math.floor((x1 + 1) * kk)) - 1
    # closed lid: the neural picture, with the still's own light put back
    B = z['M'].astype(np.float64).copy(); B[0, 2] -= ox; B[1, 2] -= oy
    W = lambda a: cv2.warpAffine(a, np.float32(B[:2]), (n, n), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    N0, C = W(z['r_0']), W(z['r_shut'])
    yy = np.arange(n)[:, None]
    skin = (yy < up[None] - 5 * kk) | (yy > lo[None] + 5 * kk)
    solid = alpha[oy:oy + n, ox:ox + n] > .95
    if (skin & solid).mean() < .15:
        solid = np.ones_like(solid)
    C = np.clip(C + E.fill(src.astype(np.float32) - N0, skin & solid, 4 * kk), 0, 255).astype(np.uint8)
    line, y = shut_line(C, X0, X1, up, lo)
    C = clean_lid(lift(C, line, y, X0, X1, kk), X0, X1, up, lo, kk, solid)
    g = cv2.GaussianBlur(alpha[oy:oy + n, ox:ox + n].astype(np.float32), (0, 0), 1.2 * kk)[..., None]
    C = np.clip(C * g + src * (1 - g), 0, 255).astype(np.uint8)                   # behind his cheek is the room, not skin
    return dict(off=np.int32([ox, oy, n]), x=np.int32([X0, X1]), up=np.float32(up), lo=np.float32(lo), shut=np.float32(y),
                iris_fit=np.float32([v * kk for v in el[:4]] + [el[4]]), ball=png(ball), iris=png(ir), glint=png(gl), skin=png(C)), \
        [v * k for v in el[:4]] + el[4:]


def geometry(lmk):
    c = lmk[108:145]
    brow = lmk[145:185].mean(0)
    chin = c[np.argmax(((c - brow) ** 2).sum(1))]
    eyes = (lmk[0:24].mean(0) + lmk[24:48].mean(0)) / 2
    return dict(chin=chin.tolist(), brow=brow.tolist(), mid=eyes.tolist(), face=float(np.hypot(*(chin - brow))))


def bake(path, over=None, log=print):
    from PIL import Image
    import still2motion as s2m
    over = over or {}
    key = s2m.matte_key(path)
    p = os.path.join(CACHE, key + '.npz')
    z = dict(np.load(p)) if os.path.exists(p) else None
    im = np.asarray(s2m.cover_crop(Image.open(path).convert('RGB')))
    H, W = im.shape[:2]
    a = np.asarray(s2m.matte(path).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    out, meta = {}, dict(size=[W, H], eyes={})
    lmk = z['lmk']
    meta.update(geometry(lmk)); meta.update(over.get('geo', {}))
    meta['pose'] = [round(float(v), 1) for v in z['pose']]
    # eyes: the better-seen one first, its iris guides the other
    vis = {}
    for s in 'rl':
        o = over.get(s, {})
        vis[s] = (None, None) if o.get('off') or over.get('eyes') is False else eye(im, z, s, o, None, a)
    fit = {s: v[1] for s, v in vis.items() if v[1]}
    if len(fit) == 2:
        s0, s1 = ('r', 'l') if fit['r'][5] >= fit['l'][5] else ('l', 'r')
        if not over.get(s1, {}).get('iris'):
            vis[s1] = eye(im, z, s1, over.get(s1, {}), fit[s0], a)
    openings = np.zeros((H, W), np.uint8)
    for s, (d, _) in vis.items():
        if d is None:
            continue
        ox, oy, n = d['off']
        yy = np.arange(n)[:, None]
        openings[oy:oy + n, ox:ox + n] |= ((yy > d['up'][None] - n * .02) & (yy < d['lo'][None] + n * .02)).astype(np.uint8)
        meta['eyes'][s] = dict(seen=round(vis[s][1][5], 2))
        out.update({f'{s}_{k}': v for k, v in d.items()})
    Mi = np.linalg.inv(z['M'])
    crop = lambda x: cv2.warpAffine(x, np.float32(Mi[:2]), (512, 512), flags=cv2.INTER_LINEAR)
    hull = cv2.fillConvexPoly(np.zeros((H, W), np.uint8), cv2.convexHull(np.int32(lmk[108:185])), 1)
    f = fields(z, crop(a), cv2.dilate(crop(openings), np.ones((9, 9), np.uint8)) > 0, crop(hull).astype(np.float32), (lmk, Mi))
    pack = []
    for k in FIELDS:
        plus, minus = f[k]
        minus = -plus if minus is None else minus
        for F in ((plus - minus) / 2, (plus + minus) / 2):        # straight part and bend: F(u) = u*A + u^2*B
            F = cv2.resize(F, (G, G), interpolation=cv2.INTER_AREA)
            m = max(1e-3, float(np.abs(F).max()))
            pack.append((np.round(F / m * 127).astype(np.int8), m))
    out['fields'] = np.stack([q[0] for q in pack]); out['fscale'] = np.float32([q[1] for q in pack])
    out['M'] = z['M']; out['lmk'] = np.float32(lmk)
    if over.get('hands'): meta['hands'] = over['hands']
    for k in ('anchor', 'axis', 'still'):
        if k in over: meta[k] = over[k]
    out['meta'] = json.dumps(meta)
    d = os.path.join(s2m.LIB, 'rigs'); os.makedirs(d, exist_ok=True)
    dst = os.path.join(d, key + '.npz')
    np.savez_compressed(dst, **out)
    log(f"{os.path.basename(path):30} {os.path.getsize(dst) / 1024:4.0f} KB  eyes {meta['eyes']}")
    return dst


def main():
    import still2motion as s2m
    names = [os.path.basename(a) for a in sys.argv[1:] if not a.startswith('--')]
    op = os.path.join(s2m.LIB, 'rigs.json')
    over = json.load(open(op)) if os.path.exists(op) else {}
    if not names:
        faces = json.load(open(os.path.join(s2m.LIB, 'faces.json')))['_faces']
        names = [k for k in sorted(faces) if os.path.exists(os.path.join(CACHE, s2m.matte_key(os.path.join(s2m.LIB, k)) + '.npz'))]
    cv2.setNumThreads(1)
    from concurrent.futures import ProcessPoolExecutor
    todo = [(os.path.join(s2m.LIB, n), over.get(n, {})) for n in names if over.get(n, {}).get('rig', True)]
    with ProcessPoolExecutor(min(4, len(todo) or 1)) as ex:
        list(ex.map(_one, todo))


def _one(a):
    try:
        return bake(*a)
    except Exception as e:
        print(f'{os.path.basename(a[0])}: FAILED {type(e).__name__}: {e}')


if __name__ == '__main__':
    main()

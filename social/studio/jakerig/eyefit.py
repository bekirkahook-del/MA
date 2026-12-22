"""eyefit: take one of Jake's eyes apart on a still: lids, eyeball, iris, light. (Bake time only.)

Face-landmark nets are trained on people; on Jake's huge Pixar eyes their outline is off by up to half an eye, so the
landmarks only say where to look. The outline comes from the picture itself (skin vs. eyeball colours, GrabCut), the
iris is an ellipse fitted to its visible rim (the rim hidden behind a lid is ignored). Then:
  ball   the eyeball with the iris painted away (so the iris can move and nothing is left behind)
  iris   the whole iris, also the part the lid was hiding, without the light on it
  glint  the window/lamp reflection: it sits on the wet surface and must not travel with the iris
"""
import math
import numpy as np
import cv2

EYES = {'r': (0, 197), 'l': (24, 198)}       # first landmark of each 24-point outline (r = left side of the picture)
S = 256                                       # outlines are measured in a 256 px patch
sm = lambda x: x * x * (3 - 2 * x)


def patch_matrix(lmk, side, size, roll=0.):
    """2x3 matrix picture px -> patch px. The patch is upright in face space (roll = face tilt in degrees)."""
    e = lmk[EYES[side][0]:EYES[side][0] + 24]
    c, s = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    R = np.float32([[c, s], [-s, c]])
    q = e @ R.T
    ctr = (q.min(0) + q.max(0)) / 2
    r = max(np.ptp(q[:, 0]), np.ptp(q[:, 1])) * 1.15
    k = size / (2 * r)
    return np.float32(np.hstack([k * R, (size / 2 - k * ctr)[:, None]])), 2 * r


def opening(im, poly):
    """Mask of the visible eyeball. poly = landmark outline in patch px (rough)."""
    m = np.full((S, S), cv2.GC_BGD, np.uint8)
    c = poly.mean(0)
    grow = lambda s: np.round(c + (poly - c) * s).astype(np.int32)
    span = np.ptp(poly, axis=0)
    cv2.ellipse(m, (int(c[0]), int(c[1])), (int(span[0] * .78), int(max(span[1], span[0] * .62))), 0, 0, 360, cv2.GC_PR_BGD, -1)
    cv2.fillPoly(m, [grow(1.0)], cv2.GC_PR_FGD)
    cv2.fillPoly(m, [grow(.45)], cv2.GC_FGD)
    cv2.setRNGSeed(1)
    cv2.grabCut(cv2.bilateralFilter(im, 7, 30, 5), m, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    f = ((m == 1) | (m == 3)).astype(np.uint8)
    f = cv2.morphologyEx(f, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
    n, lb, st, _ = cv2.connectedComponentsWithStats(f)
    if n < 2:
        return None
    f = (lb == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8)
    h = cv2.convexHull(cv2.findContours(f, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0][0])
    return cv2.fillPoly(np.zeros_like(f), [h], 1)


def smooth_curve(y, s):
    """Gaussian smoothing that keeps the ends in place."""
    r = int(3 * s)
    p = np.concatenate([2 * y[0] - y[r:0:-1], y, 2 * y[-1] - y[-2:-r - 2:-1]]) if len(y) > r + 1 else y
    k = np.exp(-np.arange(-r, r + 1) ** 2 / (2 * s * s)); k /= k.sum()
    return np.convolve(p, k, 'valid') if len(p) > len(y) else y


def lids(mask):
    """Upper and lower lid as y for every patch column (outside the corners both run on, meeting at the corner)."""
    cols = np.where(mask.any(0))[0]
    x0, x1 = int(cols[0]), int(cols[-1])
    up = smooth_curve(np.array([np.argmax(mask[:, x]) for x in range(x0, x1 + 1)], float), 3)
    lo = smooth_curve(np.array([S - np.argmax(mask[::-1, x]) for x in range(x0, x1 + 1)], float), 3)
    a, b = (up[0] + lo[0]) / 2, (up[-1] + lo[-1]) / 2
    U, D = np.empty(S), np.empty(S)
    U[:x0], D[:x0], U[x1 + 1:], D[x1 + 1:] = a, a, b, b
    U[x0:x1 + 1], D[x0:x1 + 1] = up, lo
    return x0, x1, U, D


def lash_off(im, mask, el):
    """The dark lash line belongs to the lid, not to the eyeball (it has to ride on the lid): push the upper edge of the opening under it."""
    lum = cv2.GaussianBlur(im, (0, 0), .8).astype(np.float32).mean(2)
    x0, x1, U, D = lids(mask)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    c, s = math.cos(math.radians(el[4])), math.sin(math.radians(el[4]))
    rho = np.sqrt(((c * (xx - el[0]) + s * (yy - el[1])) / el[2]) ** 2 + ((c * (yy - el[1]) - s * (xx - el[0])) / el[3]) ** 2)
    core = (mask > 0) & (rho > 1.1)
    if core.sum() < 80:
        return mask
    white = np.percentile(lum[core], 75)
    h = float((D - U).max())
    off = np.full(S, np.nan)
    for x in range(x0 + 2, x1 - 1):
        y, y1 = int(round(U[x])), int(round(U[x] + min(.30 * h, .7 * (D[x] - U[x]))))
        if y1 - y < 3 or (rho[y:y1 + 3, x] < 1.12).any():
            continue
        dark = np.where(lum[y:y1, x] < .66 * white)[0]
        if len(dark) and dark[0] <= 4:
            run = dark[np.concatenate([[True], np.diff(dark) <= 2]).cumprod().astype(bool)]
            off[x] = run[-1] + 2
        else:
            off[x] = 0
    g = np.isfinite(off)
    if g.sum() < 8 or np.nanmax(off) < 1.5:
        return mask
    o = np.interp(np.arange(S), np.arange(S)[g], off[g])[x0:x1 + 1]
    o = smooth_curve(cv2.medianBlur(np.float32(o)[None], 5)[0].astype(float), 4)
    up = np.minimum(U[x0:x1 + 1] + o, D[x0:x1 + 1] - 1)
    x = np.arange(x0, x1 + 1)
    p = np.concatenate([np.stack([x, up], 1), np.stack([x, D[x0:x1 + 1] - 1], 1)[::-1]])
    m = cv2.fillPoly(np.zeros_like(mask), [np.round(p).astype(np.int32)], 1)
    return m if m.sum() > .5 * mask.sum() else mask


def iris(im, mask, other=None):
    """[cx, cy, rx, ry, tilt deg, seen] of the iris: the ellipse that best matches the dark disc inside the opening.
    Only what the lids leave visible is compared, so a half-hidden iris still gets its true size.
    other = the fit of the second eye, in this patch's px: Jake's two irises match, so it settles unclear cases."""
    from scipy.optimize import minimize
    lab = cv2.cvtColor(im, cv2.COLOR_RGB2LAB).astype(np.float32)
    ell = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r, r))
    core = cv2.erode(mask, ell(7)) > 0
    if core.sum() < 200:
        return None
    L = lab[..., 0]
    hi = np.percentile(L[core], 80)
    sc = np.median(lab[core & (L > hi - 14)], 0)
    d = np.sqrt((((lab - sc) * [1, 1.3, 1.3]) ** 2).sum(2))
    d[L > hi + 6] = 0
    t, _ = cv2.threshold(np.clip(d[core], 0, 255).astype(np.uint8), 0, 255, cv2.THRESH_OTSU)
    b = ((d > t) & core).astype(np.uint8)
    b = cv2.morphologyEx(cv2.morphologyEx(b, cv2.MORPH_CLOSE, ell(21)), cv2.MORPH_OPEN, ell(11)) * core
    n, lb, st, _ = cv2.connectedComponentsWithStats(b)
    if n < 2:
        return None
    b = lb == 1 + int(np.argmax(st[1:, 4]))
    yy, xx = np.nonzero(core)
    v = b[yy, xx].astype(np.float32)
    x, y, w, h = cv2.boundingRect(b.astype(np.uint8))
    r0 = max(w, h) / 2 if other is None else math.sqrt(other[2] * other[3])
    asp = 1.0 if other is None else other[2] / other[3]

    def cost(p):
        rx, ry = math.exp(p[2]), math.exp(p[3])
        c, s = math.cos(p[4]), math.sin(p[4])
        X, Y = xx - p[0], yy - p[1]
        rho = np.sqrt(((c * X + s * Y) / rx) ** 2 + ((c * Y - s * X) / ry) ** 2)
        e = 1 / (1 + np.exp((rho - 1) * min(rx, ry) / 1.5))
        iou = (e * v).sum() / (e + v - e * v).sum()
        k = .02 if other is None else .06
        return 1 - iou + k * ((p[2] - p[3] - math.log(asp)) / .12) ** 2 + (k * ((p[2] + p[3]) / 2 - math.log(r0)) ** 2 / .01 if other is not None else 0) + .3 * p[4] ** 2
    best = None
    for dy in (0, -.5, .5):
        for sc_ in (1, 1.25):
            r = minimize(cost, [x + w / 2, y + h / 2 + dy * r0, math.log(r0 * sc_), math.log(r0 * sc_), 0], method='Nelder-Mead',
                         options=dict(maxiter=400, initial_simplex=None, xatol=.02, fatol=1e-4))
            if best is None or r.fun < best.fun:
                best = r
    p = best.x
    el = [float(p[0]), float(p[1]), math.exp(p[2]), math.exp(p[3]), math.degrees(p[4])]
    return el + [float(v.sum() / (math.pi * el[2] * el[3]))]


def fill(img, know, sig):
    """Smooth picture through the known pixels (coarse to fine), known pixels unchanged apart from a soft seam."""
    out, acc = np.zeros_like(img, np.float32), np.zeros(img.shape[:2], np.float32)
    k = know.astype(np.float32)
    for s in (sig, sig * 2.5, sig * 7, sig * 20):
        w = cv2.GaussianBlur(k, (0, 0), s)
        v = cv2.GaussianBlur(img * k[..., None], (0, 0), s) / np.maximum(w, 1e-5)[..., None]
        g = np.clip(w * 6, 0, 1) * (1 - acc)
        out += v * g[..., None]; acc += g
    out += (1 - acc)[..., None] * (img * k[..., None]).sum((0, 1)) / max(k.sum(), 1)
    return out


def take_apart(im, mask, el, k):
    """im = eye patch at full resolution, mask/el measured in the 256 patch, k = full res / 256."""
    n = im.shape[0]
    f = im.astype(np.float32)
    M = cv2.resize(mask.astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC) > .5
    cx, cy, rx, ry = [v * k for v in el[:4]]
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    c, s = math.cos(math.radians(el[4])), math.sin(math.radians(el[4]))
    rho = np.sqrt(((c * (xx - cx) + s * (yy - cy)) / rx) ** 2 + ((c * (yy - cy) - s * (xx - cx)) / ry) ** 2)
    core = cv2.erode(M.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * max(1, round(2.2 * k)) + 1,) * 2)) > 0
    # eyeball without the iris
    know = cv2.erode(M.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * max(1, round(4 * k)) + 1,) * 2)) > 0
    know &= rho > 1.18
    if know.sum() < 60:
        know = core & (rho > 1.05)
    ball = fill(f, know, 3 * k)
    s = cv2.GaussianBlur(know.astype(np.float32), (0, 0), 1.6 * k)[..., None]
    s = np.clip((s - .5) * 2, 0, 1)
    ball = f * s + ball * (1 - s)
    # iris: light off, hidden part from the mirrored side, else the ring average
    lum = f.mean(2)
    ring = np.clip((rho * 40).astype(int), 0, 47)
    vis = core & (rho < 1.12)
    med = np.array([np.median(f[vis & (ring == i)], 0) if (vis & (ring == i)).sum() > 6 else [np.nan] * 3 for i in range(48)])
    for c in range(3):
        g = np.isfinite(med[:, c]); med[:, c] = np.interp(np.arange(48), np.arange(48)[g], med[g, c]) if g.any() else 0
    r40 = np.clip(rho * 40, 0, 46.99); i0 = r40.astype(int); w = (r40 - i0)[..., None]
    avg = (med[i0] * (1 - w) + med[i0 + 1] * w).astype(np.float32)
    white = np.percentile(lum[core], 90)      # light = nearly as bright as the white of the eye, and not coloured
    glint = (lum > .72 * white) & ((lum - avg.mean(2)) > 40) & (f.max(2) - f.min(2) < .45 * f.max(2)) & vis & (rho < .93)
    glint = cv2.morphologyEx(glint.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    gd = cv2.dilate(glint, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * max(1, round(2.5 * k)) + 1,) * 2)) > 0
    good = (vis & ~gd).astype(np.float32)
    mx, my = 2 * cx - xx, yy
    mir = cv2.remap(f, mx, my, cv2.INTER_LINEAR); mg = cv2.remap(good, mx, my, cv2.INTER_LINEAR)
    pnt = cv2.remap(f, mx, 2 * cy - yy, cv2.INTER_LINEAR); pg = cv2.remap(good, mx, 2 * cy - yy, cv2.INTER_LINEAR)
    b = lambda a, s: cv2.GaussianBlur(a, (0, 0), s * k)
    side = lambda a, g: (avg + (a - avg - b((a - avg) * g[..., None], 6) / np.maximum(b(g, 6), .05)[..., None]))   # texture only, not the light side
    hid = np.where(mg[..., None] > .98, side(mir, mg), np.where(pg[..., None] > .98, side(pnt, pg), avg))
    g = np.clip(b(good, 1.4) * 2 - 1, 0, 1)[..., None]
    spr = f * g + hid * (1 - g)
    a = np.clip((1.03 - rho) * min(rx, ry) / (1.6 * k) + .5, 0, 1)
    ga = np.clip(b(gd.astype(np.float32), 1.0), 0, 1) * (vis > 0)
    gl = np.clip(f - spr, 0, 255) * ga[..., None]
    q = lambda x: np.clip(np.round(x), 0, 255).astype(np.uint8)
    return q(ball), np.dstack([q(spr), q(a * 255)]), q(gl)

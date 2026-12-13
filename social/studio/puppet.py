#!/usr/bin/env python3
"""puppet: a talking, blinking, breathing Pixar-style Jake from 2-3 stills, locally, for 0 credits per second.

Why: an AI video clip costs ~2,181 credits for 6 s. A puppet costs the stills once (~300 each, reusable
for every video in that set) and then nothing per second, any length.

Inputs (same shot, same framing, made with "identical image, only change X" edits):
  --open    mouth open (talking)      required
  --closed  mouth closed              required
  --blink   eyes closed               optional
  --audio   voice line (wav/mp3)      drives the mouth from loudness

What it does per frame:
  1. aligns every variant to the open still (SIFT on the character, similarity fit), finds the face part that differs, feathers it
  2. mouth: optical-flow MORPH between closed and open (any amount 0..1, shapes move, no cross-fade ghost);
     openness from loudness (fast attack, quick close between words); width from voice brightness
     (ee/s = wider + flatter, oo/o = narrower + taller)
  3. head rig: tilts about the neck (alternating sides each beat), spring nod + squash on stressed words,
     eyebrow pop on stresses, idle drift; body below the neck stays put
  4. eyes: hard-cut blinks every 2-4.5 s (3 frames)
  5. body: cut out (rembg), breathing, background inpainted (2.5D parallax)
  6. camera: slow push + optional punch-in at a time
Out: 1080x1920 30 fps H.264 with the audio muxed.

Usage:
  python3 social/studio/puppet.py --open a.png --closed b.png --blink c.png --audio vo.wav out.mp4 \
      [--dur 3.0] [--lead 0.15] [--punch-at 1.4] [--debug-masks dir]
"""
import argparse, math, os, subprocess, sys, tempfile
import numpy as np
import cv2
from PIL import Image, ImageFilter

W, H, FPS = 1080, 1920, 30
M = 1.18  # work oversized so camera moves never show an edge


def cover(img, w, h):
    s = max(w / img.shape[1], h / img.shape[0])
    r = cv2.resize(img, (max(w, round(img.shape[1] * s)), max(h, round(img.shape[0] * s))), interpolation=cv2.INTER_AREA)
    y, x = (r.shape[0] - h) // 2, (r.shape[1] - w) // 2
    return r[y:y + h, x:x + w]


def load(p, w, h):
    return cover(cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB), w, h).astype(np.float32)


def raw(p):
    im = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB).astype(np.float32)
    if im.shape[1] < 2000:  # small edits: upscale so SIFT scales match better
        im = np.clip(cv2.resize(im, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC), 0, 255)
    return im


def align(base, var, roi=None):
    """Warp var onto base. Edit models often reframe (other aspect, zoom, outpaint), so match SIFT features
    on the character only, then fit a similarity (move/scale/rotate) with RANSAC."""
    g0 = cv2.cvtColor(base.astype(np.uint8), cv2.COLOR_RGB2GRAY)
    g1 = cv2.cvtColor(var.astype(np.uint8), cv2.COLOR_RGB2GRAY)
    sift = cv2.SIFT_create(6000)
    k0, d0 = sift.detectAndCompute(g0, roi)
    k1, d1 = sift.detectAndCompute(g1, None)
    m = cv2.BFMatcher().knnMatch(d1, d0, k=2)
    good = [a for a, b in m if a.distance < 0.72 * b.distance]
    if len(good) < 12:
        raise SystemExit(f'align: only {len(good)} matches, variant too different from base')
    src = np.float32([k1[g.queryIdx].pt for g in good]).reshape(-1, 1, 2)
    dst = np.float32([k0[g.trainIdx].pt for g in good]).reshape(-1, 1, 2)
    # similarity (move/scale/rotate) fitted on the head only: the face is what must line up
    A, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=3.0, maxIters=5000)
    print(f'align: {int(inl.sum())}/{len(good)} inliers')
    out = np.clip(cv2.warpAffine(var, A, (base.shape[1], base.shape[0]), flags=cv2.INTER_CUBIC,
                                 borderMode=cv2.BORDER_REPLICATE), 0, 255)
    sc = math.hypot(A[0, 0], A[0, 1])
    print(f'align: scale {sc:.3f}, shift {A[0, 2]:.0f},{A[1, 2]:.0f}')
    return out


def change_mask(base, var, region=None, grow=0.25):
    """Feathered mask of the one part that changed (mouth or eyes). Keeps only the biggest blob."""
    d = np.abs(base - var).mean(axis=2)
    d = cv2.GaussianBlur(d, (0, 0), 3)
    m = (d > 18).astype(np.uint8)
    if region is not None:
        m &= region
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m)
    if n <= 1:
        return np.zeros(m.shape, np.float32)
    keep = 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])
    x, y, w, h = stats[keep, :4]
    pad = int(max(w, h) * grow)
    box = np.zeros(m.shape, np.float32)
    box[max(0, y - pad):y + h + pad, max(0, x - pad):x + w + pad] = 1
    soft = cv2.GaussianBlur(box, (0, 0), max(5, pad * 0.3))
    return np.clip(soft * 1.8, 0, 1)[..., None]


def match_color(src, ref, mask):
    """Make the patch's colour match the base around it (edit models shift tone slightly)."""
    m = mask[..., 0] > 0.5
    if m.sum() < 50:
        return src
    out = src.copy()
    for c in range(3):
        a, b = src[..., c][m], ref[..., c][m]
        out[..., c] = (src[..., c] - a.mean()) * (b.std() / max(a.std(), 1e-3)) + b.mean()
    return np.clip(out, 0, 255)


def voice_features(audio, lead):
    """Per-frame loudness (dB), brightness (spectral centroid) and voicing from the voice track."""
    raw_ = subprocess.run(['ffmpeg', '-v', 'error', '-i', audio, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                          capture_output=True, check=True).stdout
    x = np.frombuffer(raw_, np.float32)
    x = np.concatenate([np.zeros(int(lead * 16000), np.float32), x])
    hop, win = 16000 // FPS, 1024
    nfr = len(x) // hop
    xp = np.pad(x, (win // 2, win))
    db, cen = np.zeros(nfr), np.zeros(nfr)
    fr = np.fft.rfftfreq(win, 1 / 16000)
    hann = np.hanning(win)
    for i in range(nfr):
        seg = xp[i * hop:i * hop + win] * hann
        sp = np.abs(np.fft.rfft(seg))
        db[i] = 20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9)
        band = (fr > 150) & (fr < 6000)
        cen[i] = (sp[band] * fr[band]).sum() / (sp[band].sum() + 1e-9)
    return {'db': db, 'cen': cen, 'len': len(x) / 16000 - lead}


def rig_tracks(f, n):
    """openness 0..1 (fast attack, slower release, closes between words), width -1..1, accent impulses."""
    opn, wid, acc = np.zeros(n), np.zeros(n), np.zeros(n)
    if f is None:
        return opn, wid, acc
    db = np.full(n, -120.0); cen = np.zeros(n)
    k = min(n, len(f['db'])); db[:k] = f['db'][:k]; cen[:k] = f['cen'][:k]
    top = np.percentile(db[db > -100], 95) if (db > -100).any() else -20
    lvl = np.clip((db - (top - 24)) / 22, 0, 1)
    voiced = lvl > 0.12
    tgt = np.where(voiced, 0.25 + 0.75 * lvl, 0.0)
    o = 0.0
    for i in range(n):  # attack 0.65, release 0.45 per frame: snappy opens, quick closes on consonants/pauses
        r = 0.65 if tgt[i] > o else 0.45
        o += (tgt[i] - o) * r
        opn[i] = o
    lc = np.log(cen + 1)
    if voiced.any():
        z = (lc - np.median(lc[voiced])) / (lc[voiced].std() + 1e-6)
        wid = np.where(voiced, np.clip(z * 0.6, -1, 1), 0)
        wid = np.convolve(wid, np.ones(3) / 3, 'same')
    # accents: loudness onsets (rise over ~3 frames), at least 0.3 s apart
    sm = np.convolve(db, np.ones(3) / 3, 'same')
    rise = np.maximum(0, sm - np.concatenate([[sm[0]] * 3, sm[:-3]]))
    thr = max(6.0, np.percentile(rise[voiced], 85) if voiced.any() else 6.0)
    last = -99
    for i in np.argsort(-rise):
        if rise[i] < thr:
            break
        if all(abs(i - j) >= 9 for j in np.where(acc > 0)[0]) and voiced[min(n - 1, i + 1)]:
            acc[i] = min(1.0, rise[i] / (2 * thr))
    return opn, wid, acc


def spring(impulses, k=0.1, c=0.3):
    """Damped spring kicked by impulses: overshoots and settles (secondary motion)."""
    x = v = 0.0
    out = np.zeros(len(impulses))
    for i, imp in enumerate(impulses):
        v += imp * 0.9 - k * x - c * v
        x += v
        out[i] = x
    return out


def spring_follow(target, k=0.06, c=0.38):
    x = v = 0.0
    out = np.zeros(len(target))
    for i, t in enumerate(target):
        v += k * (t - x) - c * v
        x += v
        out[i] = x
    return out


def prep_rig(open_p, closed_p, blink_p=None, face=None, cache=None):
    """Everything that depends only on the stills (alignment, masks, matte, flows). Cached to disk per set."""
    import hashlib, pickle
    key = None
    if cache:
        h = hashlib.sha1()
        for p in (open_p, closed_p, blink_p):
            if p:
                h.update(p.encode()); h.update(str(os.path.getmtime(p)).encode())
        h.update(str(face).encode()); h.update(b'v2')
        key = os.path.join(cache, f'rig-{h.hexdigest()[:12]}.pkl')
        if os.path.exists(key):
            return pickle.load(open(key, 'rb'))
    class A: pass
    a = A(); a.open, a.closed, a.blink, a.face = open_p, closed_p, blink_p, face
    WW, HH = round(W * M), round(H * M)
    base = load(a.open, WW, HH)
    # body matte first (rembg): it tells us where the head is
    from rembg import remove
    cut = np.asarray(remove(Image.fromarray(base.astype(np.uint8))))
    alpha = cut[..., 3].astype(np.float32) / 255
    head = np.zeros(base.shape[:2], np.uint8)
    if a.face:
        x0, y0, x1, y1 = [float(v) for v in a.face.split(',')]
        head[int(y0 * HH):int(y1 * HH), int(x0 * WW):int(x1 * WW)] = 1
    else:
        # head = from the top of the hair down ~1.3 head-widths, around the hair's centre column
        rows = np.where((alpha > 0.5).sum(1) > 20)[0]
        yt = rows.min()
        band = alpha[yt:yt + 60] > 0.5
        xc = np.where(band.any(0))[0].mean()
        hw = (alpha[yt + 120] > 0.5).sum() if yt + 120 < HH else WW // 5
        hw = int(np.clip(hw, WW * 0.12, WW * 0.4))
        head[yt:min(HH, yt + int(hw * 1.5)), max(0, int(xc - hw * 0.8)):int(xc + hw * 0.8)] = 1
    hy = np.where(head.any(1))[0]

    # match features on the character (hair, hoodie, jacket), never the crowd: edits regenerate the crowd
    roi = cv2.erode((alpha > 0.5).astype(np.uint8) * 255, np.ones((15, 15), np.uint8))
    closed = align(base, raw(a.closed), roi)
    eyes_m, blink = None, None
    split = int(hy.min() + 0.55 * (hy.max() - hy.min()))  # eyes above, mouth below (fallback)
    if a.blink:
        blink = align(base, raw(a.blink), roi)
        up = head.copy(); up[split:] = 0
        eyes_m = change_mask(base, blink, up)
        ey = np.where(eyes_m[..., 0] > 0.5)[0]
        if len(ey):
            split = int(ey.max())
        blink = match_color(blink, base, eyes_m)
    low = head.copy(); low[:split] = 0
    low[min(HH, hy.max() + int(0.15 * (hy.max() - hy.min()))):] = 0
    mouth_m = change_mask(base, closed, low, grow=0.45)  # big: open lip/chin must vanish fully
    closed = match_color(closed, base, mouth_m)  # tone-match inside the patch
    rig = dict(base=base.astype(np.uint8), closed=closed.astype(np.uint8),
               blink=None if blink is None else blink.astype(np.uint8), eyes_m=eyes_m, mouth_m=mouth_m,
               head=head, alpha=alpha)
    if key:
        os.makedirs(cache, exist_ok=True)
        pickle.dump(rig, open(key, 'wb'), protocol=4)
    return rig


def render(rig, out, audio=None, dur=None, lead=0.15, push=0.06, punch_at=None, seed=3, lipsync=True):
    """Render one talking shot. audio = the voice for exactly this shot (slice it first)."""
    class A: pass
    a = A(); a.audio, a.dur, a.lead, a.push, a.punch_at, a.seed, a.out = audio, dur, lead, push, punch_at, seed, out
    base = rig['base'].astype(np.float32); closed = rig['closed'].astype(np.float32)
    blink = None if rig['blink'] is None else rig['blink'].astype(np.float32)
    eyes_m, mouth_m, head, alpha = rig['eyes_m'], rig['mouth_m'], rig['head'], rig['alpha']
    HH, WW = base.shape[:2]
    hy = np.where(head.any(1))[0]
    # ---------- voice analysis: openness, mouth width, accents ----------
    if a.audio:
        feats = voice_features(a.audio, a.lead)
        dur = a.dur or (feats['len'] + a.lead + 0.35)
    else:
        feats = None
        dur = a.dur or 3.0
    n = round(dur * FPS)
    opn, wid, acc = rig_tracks(feats, n)
    if not lipsync:   # narrator mode: mouth stays in the closed smile, the voice only drives nods/brows
        acc = acc * 0.7
        opn_drive = opn.copy(); opn = np.zeros(n); wid = np.zeros(n)

    # blinks: every 2-4.5 s, 3 frames, hard cut (cartoon); one extra blink right after a big accent
    rng = np.random.default_rng(a.seed)
    eye = np.zeros(n)
    t = rng.uniform(0.6, 1.4)
    while t * FPS < n - 3:
        i0 = int(t * FPS)
        eye[i0:i0 + 3] = 1.0
        t += rng.uniform(2.0, 4.5)

    # ---------- mouth morph (optical flow between closed and open: shapes move, never cross-fade) ----------
    mm = mouth_m[..., 0]
    yy, xx = np.where(mm > 0.03)
    my0, my1, mx0, mx1 = yy.min(), yy.max() + 1, xx.min(), xx.max() + 1
    Cc, Oc = closed[my0:my1, mx0:mx1], base[my0:my1, mx0:mx1]
    gC = cv2.cvtColor(Cc.astype(np.uint8), cv2.COLOR_RGB2GRAY)
    gO = cv2.cvtColor(Oc.astype(np.uint8), cv2.COLOR_RGB2GRAY)
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_ULTRAFAST)
    dis.setFinestScale(0)
    F_co = dis.calc(gC, gO, None)   # closed(x) ~ open(x + F_co)
    F_oc = dis.calc(gO, gC, None)   # open(x)   ~ closed(x + F_oc)
    F_co = cv2.GaussianBlur(F_co, (0, 0), 3); F_oc = cv2.GaussianBlur(F_oc, (0, 0), 3)
    gy, gx = np.mgrid[0:my1 - my0, 0:mx1 - mx0].astype(np.float32)
    ys_, xs_ = np.where(mm[my0:my1, mx0:mx1] > 0.5)
    mcx, mcy = float(xs_.mean()), float(ys_.mean())
    mpatch = mouth_m[my0:my1, mx0:mx1]

    def mouth_at(o, w):
        """o: 0 closed .. 1 open; w: -1 round ('oo') .. +1 wide ('ee')."""
        o = float(np.clip(o, 0, 1))
        # forward-ish warp: sample closed at x - o*F_co, open at x - (1-o)*F_oc
        Ct = cv2.remap(Cc, (gx - o * F_co[..., 0]).astype(np.float32), (gy - o * F_co[..., 1]).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        Ot = cv2.remap(Oc, (gx - (1 - o) * F_oc[..., 0]).astype(np.float32), (gy - (1 - o) * F_oc[..., 1]).astype(np.float32), cv2.INTER_LINEAR,
                       borderMode=cv2.BORDER_REPLICATE)
        k = o * o * (3 - 2 * o)  # dissolve weight follows the shape, so the dark mouth inside grows with the jaw
        out = Ct * (1 - k) + Ot * k
        if abs(w) > 0.02:
            sx = 1 + 0.10 * w            # ee: wider, oo: narrower
            sy = 1 - 0.05 * w            # ee: flatter, oo: taller
            r = np.exp(-(((gx - mcx) / (0.55 * (mx1 - mx0))) ** 2 + ((gy - mcy) / (0.5 * (my1 - my0))) ** 2))
            out = cv2.remap(out, (gx - (gx - mcx) * (1 - 1 / sx) * r).astype(np.float32), (gy - (gy - mcy) * (1 - 1 / sy) * r).astype(np.float32),
                            cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return out

    # ---------- head rig: neck pivot, brows ----------
    hx = np.where(head.any(0))[0]
    hx0, hx1, hy0, hy1 = hx.min(), hx.max(), hy.min(), hy.max()
    hh = hy1 - hy0
    neck = (float((hx0 + hx1) / 2), float(hy1 + 0.05 * hh))
    Y, X = np.mgrid[0:HH, 0:WW].astype(np.float32)
    # weight 1 on the head, fading to 0 across the neck, and only near the head horizontally
    wv = np.clip((neck[1] + 0.10 * hh - Y) / (0.25 * hh), 0, 1)
    wh = np.clip(1 - (np.abs(X - neck[0]) - 0.75 * (hx1 - hx0)) / (0.35 * (hx1 - hx0)), 0, 1)
    whead = (wv * wv * (3 - 2 * wv)) * wh
    if eyes_m is not None:
        ey_, ex_ = np.where(eyes_m[..., 0] > 0.5)
        bcx, bcy = float(ex_.mean()), float(ey_.min() + 0.15 * (ey_.max() - ey_.min()))
        bw = 0.6 * (ex_.max() - ex_.min())
    else:
        bcx, bcy, bw = neck[0], hy0 + 0.35 * hh, 0.4 * (hx1 - hx0)
    wbrow = np.exp(-(((X - bcx) / bw) ** 2 + ((Y - bcy) / (0.18 * hh)) ** 2)).astype(np.float32)

    # spring-damped head motion driven by accents (stressed words) + slow idle drift
    pitch = spring(acc * 1.0, k=0.10, c=0.32)          # nod down on a stress, bounce back
    roll_t = np.zeros(n); side = 1
    for i0 in np.where(acc > 0)[0]:
        roll_t[i0:] = side * (1.2 + 0.8 * acc[i0]); side = -side   # tilt alternates sides each phrase beat
    roll = spring_follow(roll_t * (acc.max() > 0), k=0.06, c=0.38)
    idle_r = 0.5 * np.sin(2 * np.pi * np.arange(n) / FPS / 4.3) + 0.3 * np.sin(2 * np.pi * np.arange(n) / FPS / 2.1 + 1)
    idle_y = 2.0 * np.sin(2 * np.pi * np.arange(n) / FPS / 3.3)
    brow = spring(acc * 1.0, k=0.14, c=0.40)            # eyebrow pop on stresses
    pitch = pitch / max(1.0, np.abs(pitch).max())
    brow = np.clip(brow / max(1.0, np.abs(brow).max()), -0.3, 1)

    # ---------- body layer: cut out once, inpaint background ----------
    hard = (cv2.dilate((alpha > 0.08).astype(np.uint8), np.ones((25, 25), np.uint8)) * 255)
    sm = (WW // 3, HH // 3)
    bg = cv2.inpaint(cv2.resize(base.astype(np.uint8), sm), cv2.resize(hard, sm, interpolation=cv2.INTER_NEAREST),
                     9, cv2.INPAINT_TELEA)
    bg = cv2.GaussianBlur(cv2.resize(bg, (WW, HH), interpolation=cv2.INTER_CUBIC), (0, 0), 3).astype(np.float32)
    hm = cv2.GaussianBlur(hard.astype(np.float32) / 255, (0, 0), 6)[..., None]
    bg = bg * hm + base * (1 - hm)
    soft_a = cv2.GaussianBlur(cv2.erode(alpha, np.ones((5, 5), np.uint8)), (0, 0), 1.5)
    ys, xs = np.where(alpha > 0.5)
    pivot = (float(xs.mean()), float(ys.max())) if len(ys) else (WW / 2, HH)

    tmp = tempfile.mkdtemp()
    silent = os.path.join(tmp, 'v.mp4')
    proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                             '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16',
                             '-pix_fmt', 'yuv420p', silent], stdin=subprocess.PIPE)
    dx_n, dy_n = X - neck[0], Y - neck[1]
    for i in range(n):
        tt = i / FPS
        # face: morphed mouth + blink
        face = base.copy()
        mo = mouth_at(opn[i], wid[i])
        face[my0:my1, mx0:mx1] = face[my0:my1, mx0:mx1] * (1 - mpatch) + mo * mpatch
        if eyes_m is not None and eye[i] > 0:
            face = face * (1 - eyes_m) + blink * eyes_m
        # head deform (dest -> source map): tilt about the neck, nod (drop + squash), brow lift
        th = math.radians(roll[i] + idle_r[i])
        c_, s_ = math.cos(th), math.sin(th)
        rx = neck[0] + c_ * dx_n + s_ * dy_n - X
        ry = neck[1] - s_ * dx_n + c_ * dy_n - Y
        nod_px = 0.035 * hh * pitch[i] + idle_y[i]
        sq = 1 - 0.012 * pitch[i]                                   # tiny squash on the nod
        ry2 = ry - nod_px + (Y - neck[1]) * (1 / sq - 1)
        lift = 0.022 * hh * brow[i] * (1 + 0.15 * opn[i])
        mapx = X + whead * rx
        mapy = Y + whead * ry2 + wbrow * lift * whead
        mapx, mapy = mapx.astype(np.float32), mapy.astype(np.float32)
        face_d = cv2.remap(face, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        alpha_d = cv2.remap(soft_a, mapx, mapy, cv2.INTER_LINEAR)
        # body: breathing about the desk line
        breathe = 1 + 0.007 * math.sin(2 * math.pi * tt / 2.8)
        A = cv2.getRotationMatrix2D(pivot, 0.25 * math.sin(2 * math.pi * tt / 5.1), breathe)
        fg = cv2.warpAffine(face_d, A, (WW, HH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        fa = cv2.warpAffine(alpha_d, A, (WW, HH), flags=cv2.INTER_LINEAR)[..., None]
        e = (lambda x: x * x * (3 - 2 * x))(i / max(1, n - 1))
        Bm = cv2.getRotationMatrix2D((WW / 2, HH / 2), 0, 1 + a.push * 0.5 * e)
        bgf = cv2.warpAffine(bg, Bm, (WW, HH), borderMode=cv2.BORDER_REPLICATE)
        frame = bgf * (1 - fa) + fg * fa
        zoom = 1 + a.push * e
        if a.punch_at is not None:
            zoom *= 1 + 0.10 / (1 + math.exp(-6 * (tt - a.punch_at) / 0.12))
        Cm = cv2.getRotationMatrix2D((WW / 2, HH * 0.42), 0, zoom)
        frame = cv2.warpAffine(frame, Cm, (WW, HH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        y0, x0 = (HH - H) // 2, (WW - W) // 2
        proc.stdin.write(np.clip(frame[y0:y0 + H, x0:x0 + W], 0, 255).astype(np.uint8).tobytes())
    proc.stdin.close()
    if proc.wait():
        sys.exit('ffmpeg failed')
    if a.audio:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', silent, '-itsoffset', str(a.lead), '-i', a.audio,
                        '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                        '-af', 'apad', '-t', f'{dur:.3f}', a.out], check=True)
    else:
        os.replace(silent, a.out)
    print(f'{a.out}: {dur:.2f}s, mouth mean open {opn.mean():.2f}, accents {int((acc > 0).sum())}, '
          f'blinks {int((eye == 1).sum()) // 3}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--open', required=True); ap.add_argument('--closed', required=True)
    ap.add_argument('--blink'); ap.add_argument('--audio')
    ap.add_argument('--dur', type=float); ap.add_argument('--lead', type=float, default=0.15)
    ap.add_argument('--punch-at', type=float); ap.add_argument('--push', type=float, default=0.06)
    ap.add_argument('--face', help='x0,y0,x1,y1 fractions of the head box (auto if missing)')
    ap.add_argument('--seed', type=int, default=3); ap.add_argument('--debug-masks')
    a = ap.parse_args()
    rig = prep_rig(a.open, a.closed, a.blink, a.face, cache=os.path.expanduser('~/.cache/puppet'))
    render(rig, a.out, a.audio, a.dur, a.lead, a.push, a.punch_at, a.seed)


if __name__ == '__main__':
    main()


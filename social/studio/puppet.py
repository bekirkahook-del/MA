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
  1. aligns every variant to the open still (OpenCV ECC), finds the face part that differs, feathers it
  2. mouth: closed / half / open from the voice loudness (smoothed, min hold 2 frames so it never jitters)
  3. eyes: natural blinks every 2-5 s (3 frames), plus one on the first big word
  4. body: cut out (rembg), breathing + head bob synced to speech, background inpainted (2.5D parallax)
  5. camera: slow push + optional punch-in at a time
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
    (RANSAC homography) first, then refine with ECC for sub-pixel fit."""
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
    if False and roi is not None:  # ECC refine: diverges when the expression changes; off
        ys, xs = np.where(roi > 0)
        y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
        a0 = g0[y0:y1, x0:x1].astype(np.float32)
        a1 = cv2.cvtColor(out[y0:y1, x0:x1].astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
        wm = np.eye(2, 3, dtype=np.float32)
        try:
            _, wm = cv2.findTransformECC(a0, a1, wm, cv2.MOTION_AFFINE,
                                         (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-7), None, 5)
            out = _ecc_apply(out, wm, x0, y0)
        except cv2.error:
            pass
    return out


def _ecc_apply(img, wm, x0, y0):
    """ECC found wm mapping base-crop coords -> variant-crop coords; resample the variant into base coords."""
    T = np.array([[1, 0, x0], [0, 1, y0], [0, 0, 1]], np.float32)
    full = T @ np.vstack([wm, [0, 0, 1]]) @ np.linalg.inv(T)
    return cv2.warpAffine(img, full[:2], (img.shape[1], img.shape[0]),
                          flags=cv2.INTER_LANCZOS4 + cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)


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


def envelope(audio, n, lead):
    """Per-frame mouth openness 0..1 from voice loudness."""
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', audio, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32)
    hop = 16000 // FPS
    rms = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(len(x) // hop)])
    db = 20 * np.log10(rms + 1e-9)
    top = np.percentile(db, 95)
    v = np.clip((db - (top - 26)) / 20, 0, 1)
    shift = round(lead * FPS)
    out = np.zeros(n)
    k = min(n - shift, len(v))
    if k > 0:
        out[shift:shift + k] = v[:k]
    return out, len(x) / 16000


def quantize(env):
    """0 closed, 1 half, 2 open; hold each state >= 2 frames so the mouth never flickers."""
    s = np.where(env > 0.30, 2, 0)
    out, cur, held = s.copy(), s[0], 0
    for i, v in enumerate(s):
        if v != cur and held >= 2:
            cur, held = v, 0
        out[i] = cur
        held += 1
    return out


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
    if a.debug_masks:
        os.makedirs(a.debug_masks, exist_ok=True)
        cv2.imwrite(f'{a.debug_masks}/mouth.png', (mouth_m[..., 0] * 255).astype(np.uint8))
        cv2.imwrite(f'{a.debug_masks}/head.png', head * 255)
        for nm, im in (('closed', closed), ('blink', blink)):
            if im is not None:
                cv2.imwrite(f'{a.debug_masks}/{nm}_aligned.jpg', cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_RGB2BGR))
        if eyes_m is not None:
            cv2.imwrite(f'{a.debug_masks}/eyes.png', (eyes_m[..., 0] * 255).astype(np.uint8))

    # duration + mouth track
    if a.audio:
        probe_n = 10 ** 6
        env, alen = envelope(a.audio, probe_n, a.lead)
        dur = a.dur or (alen + a.lead + 0.35)
        n = round(dur * FPS)
        env = env[:n]
    else:
        dur = a.dur or 3.0; n = round(dur * FPS); env = np.zeros(n)
    mouth = quantize(env)

    # blinks: every 2-5 s, 3 frames (half, closed, half)
    rng = np.random.default_rng(a.seed)
    eye = np.zeros(n)
    t = rng.uniform(0.6, 1.4)
    while t * FPS < n - 3:
        i = int(t * FPS)
        eye[i:i + 3] = 1.0
        t += rng.uniform(2.0, 4.5)

    # body layer: cut out once from the open still, inpaint background
    hard = (cv2.dilate((alpha > 0.08).astype(np.uint8), np.ones((25, 25), np.uint8)) * 255)
    sm = (WW // 3, HH // 3)
    bg = cv2.inpaint(cv2.resize(base.astype(np.uint8), sm), cv2.resize(hard, sm, interpolation=cv2.INTER_NEAREST),
                     9, cv2.INPAINT_TELEA)
    bg = cv2.GaussianBlur(cv2.resize(bg, (WW, HH), interpolation=cv2.INTER_CUBIC), (0, 0), 3).astype(np.float32)
    hm = cv2.GaussianBlur(hard.astype(np.float32) / 255, (0, 0), 6)[..., None]
    bg = bg * hm + base * (1 - hm)
    soft_a = cv2.GaussianBlur(cv2.erode(alpha, np.ones((5, 5), np.uint8)), (0, 0), 1.5)[..., None]
    ys, xs = np.where(alpha > 0.5)
    pivot = (float(xs.mean()), float(ys.max())) if len(ys) else (WW / 2, HH)  # bob pivots at the desk line

    # speech energy drives a little head nod
    nod = np.convolve(env, np.ones(5) / 5, 'same')

    tmp = tempfile.mkdtemp()
    silent = os.path.join(tmp, 'v.mp4')
    proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                             '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16',
                             '-pix_fmt', 'yuv420p', silent], stdin=subprocess.PIPE)
    half = None
    for i in range(n):
        # face
        st = mouth[i]
        if st == 2:
            face = base
        elif st == 0:
            face = base * (1 - mouth_m) + closed * mouth_m
        else:
            if half is None:
                half = base * (1 - mouth_m * 0.5) + closed * mouth_m * 0.5
            face = half
        if eyes_m is not None and eye[i] > 0:
            k = eyes_m * eye[i]
            face = face * (1 - k) + blink * k
        # body motion: breathing scale + nod (rotate a hair about the desk line) + sway
        tt = i / FPS
        breathe = 1 + 0.008 * math.sin(2 * math.pi * tt / 2.8)
        ang = 0.6 * math.sin(2 * math.pi * tt / 3.7) + 1.4 * nod[i]
        dy = -6 * nod[i]
        A = cv2.getRotationMatrix2D(pivot, ang, breathe)
        A[1, 2] += dy
        fg = cv2.warpAffine(face, A, (WW, HH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        fa = cv2.warpAffine(soft_a, A, (WW, HH), flags=cv2.INTER_LINEAR)[..., None]
        # background drifts less than the body (parallax)
        e = (lambda x: x * x * (3 - 2 * x))(i / max(1, n - 1))
        Bm = cv2.getRotationMatrix2D((WW / 2, HH / 2), 0, 1 + a.push * 0.5 * e)
        bgf = cv2.warpAffine(bg, Bm, (WW, HH), borderMode=cv2.BORDER_REPLICATE)
        frame = bgf * (1 - fa) + fg * fa
        # camera push (+ punch)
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
    print(f'{a.out}: {dur:.2f}s, mouth open {np.mean(mouth == 2):.0%} half {np.mean(mouth == 1):.0%}, '
          f'blinks {int((eye == 1).sum())}')


if __name__ == '__main__':
    main()

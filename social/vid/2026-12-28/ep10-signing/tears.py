#!/usr/bin/env python3
"""Paint glossy cartoon tears on a close-up, glued to the face as it moves.
  python3 tears.py in.mp4 out.mp4
Why: the motion model draws tears as yellow slime (Ep 10 elevator). Here the take is cut before they start and the tears
are drawn: they well up on the lower lids, then two streams roll down the cheeks. Points are pixels of frame 0."""
import subprocess, sys
import cv2
import numpy as np

LIDS = [((392, 744), (520, 746)), ((668, 744), (806, 744))]
PATHS = [[(412, 750), (388, 820), (366, 910), (352, 1010), (358, 1095), (376, 1152)],
         [(786, 750), (814, 820), (838, 910), (848, 1010), (840, 1090), (822, 1146)]]
WELL, ROLL, DONE = 2, 6, 21        # frames: lids fill, streams start, streams reach the jaw


def read(p):
    c = cv2.VideoCapture(p); out = []
    while True:
        ok, f = c.read()
        if not ok:
            return out
        out.append(f)


def curve(pts, n=160):
    """Smooth line through the points."""
    p = np.array([pts[0]] + list(pts) + [pts[-1]], float); out = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, n // (len(p) - 3), endpoint=False):
            a, b, c, d = p[i - 1:i + 3]
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [p[-1]])


def follow(frames):
    """Similarity transform from frame 0 to every frame, from the eyes, brows and nose (never the moving mouth)."""
    g = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in frames]
    m = np.zeros_like(g[0]); m[420:950, 330:870] = 255
    p0 = cv2.goodFeaturesToTrack(g[0], 300, .005, 8, mask=m); p = p0.copy(); ok = np.ones(len(p), bool); T = [np.eye(2, 3)]
    for a, b in zip(g, g[1:]):
        q, st, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None, winSize=(41, 41), maxLevel=4)
        ok &= st[:, 0] == 1; p = q
        M, _ = cv2.estimateAffinePartial2D(p0[ok], p[ok], ransacReprojThreshold=6)
        T.append(M if M is not None else T[-1])
    T = np.array(T); k = np.array([.25, .5, .25])
    S = T.copy(); S[1:-1] = sum(w * T[i:len(T) - 2 + i] for i, w in enumerate(k))
    return S


def ease(x):
    x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def water(img, shape, light):
    """Turn a mask into water: bends what is behind it, blue tint, dark rim, soft shadow, white shine."""
    a = cv2.GaussianBlur(shape, (0, 0), 1.2)[..., None]
    if a.max() <= 0:
        return img
    rim = np.clip(a - cv2.GaussianBlur(cv2.erode(shape, np.ones((9, 9))), (0, 0), 2)[..., None], 0, 1)
    shadow = cv2.GaussianBlur(np.roll(shape, (5, 6), (0, 1)), (0, 0), 6)[..., None] * (1 - a)
    f = img * (1 - .22 * shadow)
    bent = np.roll(img, -16, 0)
    body = bent * .58 + np.array([255, 226, 188.]) * .42
    f = f * (1 - a) + body * a
    f = f * (1 - .5 * rim) + np.array([214, 150, 92.]) * .5 * rim
    s = cv2.GaussianBlur(light, (0, 0), 1.6)[..., None] * a
    return f * (1 - .95 * s) + 255 * .95 * s


def main(src, dst):
    F = read(src); T = follow(F); h, w = F[0].shape[:2]
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', '24', '-i', '-',
                            '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE)
    C = [curve(p) for p in PATHS]
    for k, f in enumerate(F):
        M = T[k]; at = lambda p: (np.asarray(p, float) @ M[:, :2].T + M[:, 2])
        shape, light = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
        dot = lambda m, p, r: cv2.circle(m, tuple(int(round(v * 16)) for v in p), int(round(r * 16)), 1.0, -1, cv2.LINE_AA, 4)
        up = ease((k - WELL) / 6)
        for (l, r) in LIDS:
            if up > 0:
                for t in np.linspace(0, 1, 60):
                    p = at((np.array(l) * (1 - t) + np.array(r) * t) + [0, -3])
                    dot(shape, p, 1 + 11 * up * np.sin(np.pi * t) ** .6)
                p = at(np.array(l) * .72 + np.array(r) * .28 + [0, -6]); dot(light, p, 4.5 * up)
        for j, c in enumerate(C):
            go = ease((k - ROLL - j * 1.5) / (DONE - ROLL))
            if go <= 0:
                continue
            n = max(2, int(go * (len(c) - 1)))
            for i in range(n + 1):
                r = 9 + 2.2 * np.sin(i * .16 - k * .7) + 8 * np.exp(-((n - i) / 7) ** 2)       # thin stream, fat drop at the tip
                dot(shape, at(c[i]), r)
                if 6 < i < n - 3 and (i // 13) % 3:
                    dot(light, at(c[i] + [-3.5, 0]), 1.9)
            dot(light, at(c[n] + [-5, -5]), 4.6)
        enc.stdin.write(np.clip(water(f.astype(np.float32), np.clip(shape, 0, 1), np.clip(light, 0, 1)), 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); assert enc.wait() == 0
    print(len(F), 'frames, drift', np.round(T[-1][:, 2], 1))


if __name__ == '__main__':
    main(*sys.argv[1:3])

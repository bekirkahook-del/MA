#!/usr/bin/env python3
"""eyefix: hold Jake's iris colour constant in every frame (Dec 10, Bekir: "lagged eyes??").

LTX re-paints the irises while it animates (Ep 2 s01: amber -> green -> amber in one take; s10: hazel -> icy blue),
and the paid stills themselves disagree (06 amber, 05 brown, 02 olive). One Jake needs one eye colour, every frame.

Per frame: insightface 5-point eye centres -> a disc around each eye -> iris = saturated mid-tone pixels (not the
white sclera, not the near-black pupil, not the lower-saturation skin) -> largest blob near the centre -> its hue and
saturation set to CANON with a soft edge. Value (shading, catch-lights, pupil) is untouched, so the eye keeps its
render; only the colour is held.

  ~/.venvs/jv/bin/python social/studio/eyefix.py in.mp4 out.mp4 [--debug dbg.jpg]     (cwd ~/.cache/talk/JoyVASA)
"""
import argparse, json, os, subprocess, sys
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
CANON = (17, 165)   # OpenCV hue/sat: Jake's amber-hazel (06-skyline / 01 / 04 NYC stills); see --measure


def iris_mask(bgr, fa):
    """Iris = the circle Hough finds near each eye centre (cartoon irises are crisp circles). Inside it, only pixels
    whose hue is NOT already Jake's (green/olive/blue: hue 20-130) and that carry colour (S > 25) are moved; the
    pupil (V < 45), catch-lights and everything outside the circle are untouched. No circle = eye left alone
    (squints, closed eyes). Dec 10 history: a blob finder grabbed eyelids; a hue-only disc stained eye whites."""
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    faces = fa.get(bgr, flag_do_landmark_2d_106=False, direction='large-small')
    m = np.zeros(bgr.shape[:2], np.float32)
    if not faces:
        return m, 0
    f = faces[0]
    l, r = np.array(f.kps[0]), np.array(f.kps[1]); d = float(np.linalg.norm(r - l))
    if d < 30:
        return m, 0
    # a face lit by a coloured light (phone glow): skin itself is blue -> hue logic is meaningless, leave it
    fx0, fy0, fx1, fy1 = [int(v) for v in f.bbox]
    skin = hsv[max(0, fy0):fy1, max(0, fx0):fx1]
    if skin.size and np.median(skin[..., 0]) > 60:
        return m, 0
    gray = cv2.GaussianBlur(cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY), (5, 5), 1.2)
    found = 0
    for c in (l, r):
        R = int(0.32 * d); x0, y0 = int(max(0, c[0] - R)), int(max(0, c[1] - R))
        roi = gray[y0:int(c[1] + R), x0:int(c[0] + R)]
        cs = None
        for p2 in (18, 14, 11):                      # looser until the iris is found (eye-twitch left eye needed 14)
            cs = cv2.HoughCircles(roi, cv2.HOUGH_GRADIENT, dp=1.2, minDist=d, param1=80, param2=p2,
                                  minRadius=int(0.07 * d), maxRadius=int((0.22 if p2 == 18 else 0.3) * d))
            if cs is not None:
                break
        if cs is None:
            continue
        cx, cy, cr = min(cs[0], key=lambda q: np.hypot(q[0] + x0 - c[0], q[1] + y0 - c[1]))
        if np.hypot(cx + x0 - c[0], cy + y0 - c[1]) > 0.2 * d:
            continue
        disc = np.zeros(bgr.shape[:2], np.uint8)
        cv2.circle(disc, (int(cx + x0), int(cy + y0)), int(cr * 0.9), 1, -1)
        H, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]
        white = (V > 165) & (S < 75)                     # eye white, even when shaded/tinted
        sel = (disc > 0) & (H >= 20) & (H <= 130) & (S > 25) & (V > 45) & ~white
        m = np.maximum(m, sel.astype(np.float32)); found += 1
    if found < 2:
        return np.zeros(bgr.shape[:2], np.float32), 0
    return cv2.GaussianBlur(m, (0, 0), 0.7), found


def offcolor(bgr, fa):
    """QA only (never edits): share of iris pixels that are green/blue, or None if both irises aren't visible.
    Used by shotscore to REJECT takes whose eyes drifted, instead of painting over them."""
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    m, found = iris_mask(bgr, fa)
    if found < 2:
        return None
    faces = fa.get(bgr, flag_do_landmark_2d_106=False, direction='large-small')
    l, r = np.array(faces[0].kps[0]), np.array(faces[0].kps[1]); d = float(np.linalg.norm(r - l))
    area = np.pi * (0.12 * d) ** 2                  # typical iris area at this face size
    # Dec 26: the eye that is less off counts. A drift paints both irises; on a turned head the far eye point can sit on
    # the wall behind him, and one green folder threw out a clean take.
    ys, xs = np.nonzero(m > 0.5); left = np.hypot(xs - l[0], ys - l[1]) < np.hypot(xs - r[0], ys - r[1])
    return round(float(min(left.sum(), (~left).sum())) / area, 3)


def recolor(bgr, m, hue, sat):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 0] = hsv[..., 0] * (1 - m) + hue * m
    hsv[..., 1] = hsv[..., 1] * (1 - m) + np.clip(hsv[..., 1] * 1.35, 95, sat) * m
    return cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('inp', nargs='?'); ap.add_argument('out', nargs='?')
    ap.add_argument('--debug', default=''); ap.add_argument('--measure', default='', help='still -> print its iris hue/sat')
    a = ap.parse_args()
    import jake_face as JF
    fa = JF.detector()
    if a.measure:
        bgr = cv2.imread(a.measure); m, _ = iris_mask(bgr, fa); hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
        sel = m > 0.5
        print(json.dumps(dict(hue=int(np.median(hsv[..., 0][sel])), sat=int(np.median(hsv[..., 1][sel])), px=int(sel.sum()))))
        return
    cap = cv2.VideoCapture(a.inp); fps = cap.get(cv2.CAP_PROP_FPS) or 24
    w, h = int(cap.get(3)), int(cap.get(4))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', str(fps),
                          '-i', '-', '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', a.out],
                         stdin=subprocess.PIPE)
    n = hit = 0; dbg = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        m, found = iris_mask(f, fa); hit += found; n += 1
        g = recolor(f, m, *CANON) if found else f
        if a.debug and n % 12 == 1:
            dbg.append(np.hstack([cv2.resize(f, (270, 480)), cv2.resize(g, (270, 480))]))
        p.stdin.write(g.tobytes())
    p.stdin.close(); p.wait()
    if dbg:
        cv2.imwrite(a.debug, np.vstack(dbg[:4]))
    print(json.dumps(dict(frames=n, eyes_found=hit)))


if __name__ == '__main__':
    main()

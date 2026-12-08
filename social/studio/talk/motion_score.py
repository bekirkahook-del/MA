#!/usr/bin/env python3
"""motion_score: is the talking head calm and smooth? (system python, no GPU)

  python3 social/studio/talk/motion_score.py video.mp4 [more.mp4 ...] [--box x,y,w,h]

Per video (face box tracked by phase correlation against the first frame):
  head_speed  mean px/frame the face moves      HeyGen reference: ~2.6   (Big East v8.2 bug: 9.5)
  head_jerk   mean change in that motion        HeyGen reference: ~3.5
  frozen_pct  % frames where motion drops to ~0 between moving frames = stutter (25->30 fps repeats)
              v8: ~20%  ->  v8.3: ~4%
Default box = the face of the Jake desk shot at 1080x1920 (x=330,y=380,420x420).
"""
import sys
import cv2
import numpy as np


def score(path, box=(330, 380, 420, 420)):
    x, y, w, h = box
    cap = cv2.VideoCapture(path)
    win = cv2.createHanningWindow((w, h), cv2.CV_32F)
    ref, prev, pts, diffs = None, None, [], []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        f = cv2.resize(f, (1080, 1920))
        g = cv2.cvtColor(f[y:y + h, x:x + w], cv2.COLOR_BGR2GRAY).astype(np.float32)
        small = cv2.cvtColor(cv2.resize(f, (270, 480)), cv2.COLOR_BGR2GRAY).astype(np.float32)
        if ref is None:
            ref = g
        (dx, dy), _ = cv2.phaseCorrelate(ref, g, win)
        pts.append((dx, dy))
        if prev is not None:
            diffs.append(np.abs(small - prev).mean())
        prev = small
    P = np.array(pts)
    v = np.diff(P, axis=0)
    d = np.array(diffs)
    med = np.median(d) if len(d) else 1
    return {'head_speed': round(float(np.linalg.norm(v, axis=1).mean()), 2),
            'head_jerk': round(float(np.linalg.norm(np.diff(v, axis=0), axis=1).mean()), 2),
            'frozen_pct': round(float((d < 0.15 * med).mean() * 100), 1), 'frames': len(pts)}


if __name__ == '__main__':
    args = sys.argv[1:]
    box = (330, 380, 420, 420)
    if '--box' in args:
        i = args.index('--box'); box = tuple(int(v) for v in args[i + 1].split(',')); del args[i:i + 2]
    for p in args:
        print(p.split('/')[-1], score(p, box))

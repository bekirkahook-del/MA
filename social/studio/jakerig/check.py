#!/usr/bin/env python3
"""check: every frame of every take, measured, before anything is drawn. (~0.02 s a frame, no picture needed.)

  python3 social/studio/jakerig/check.py                     # all rigged stills x their own mood x 2 lengths
  python3 social/studio/jakerig/check.py --moods all         # all stills x all 11 moods
  python3 social/studio/jakerig/check.py still.jpg --moods shock,smug

Fails a take when any frame has: a fold or smear (skin squeezed below 30% or stretched past 240%), a pop (a jump no spring
explains), a tremor nobody asked for, a frozen frame, eyes shut on the first frame, a blink longer or shorter than a real one,
or a head faster than a calm one.
"""
import argparse, json, math, os, sys
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import still2motion as s2m
import rig as R
from act import Take, MOODS, energy, mood_of

LIMIT = dict(squeeze=.30, stretch=2.4, gap=5.0, pop=26., head_mean=3.4, tremor=.9)
CAM = (1.0, 0.0, 0.0)


class Lite(R.Rig):
    """A rig without its pictures: geometry only."""

    def __init__(self, still):
        z = dict(np.load(R.rig_path(still)))
        m = self.meta = R.meta_of(z, still)
        self.w, self.h = m['size']
        self.s0, self.o0 = R.W / self.w, (0., 0.)
        self.fields = z['fields'].astype(np.float32) / 127 * z['fscale'][:, None, None, None]
        self.J, self.Mi = np.float32(z['M'][:2, :2]), np.float32(np.linalg.inv(z['M'])[:2])
        self.chin, self.brow, self.mid = [np.float32(m[k]) for k in ('chin', 'brow', 'mid')]
        self.fs, self.anchor = float(m['face']), float(m.get('anchor', 2.4))
        self.sides()
        a = np.asarray(s2m.matte(still).resize((R.W // R.Q, R.H // R.Q)))
        self.on = a > 128
        self.finger = np.zeros_like(self.on)                         # round the fingers: a crease may open there
        for G in self.hands:
            x0, x1, y0, y1 = [int(np.clip(v * self.s0 / R.Q, 0, 9999)) for v in G['box']]
            self.finger[y0:y1, x0:x1] = True


def analyze(r, take, dur, fps=30):
    n = round(dur * fps)
    P = []
    out = dict(squeeze=9., stretch=0., frames=n)
    on = r.on[1:, 1:] & r.on[:-1, 1:] & r.on[1:, :-1]
    q = R.Q / r.s0
    for i in range(n):
        X, Y = r.maps(CAM, take.at(i / fps))
        xx, xy = np.diff(X, axis=1)[1:] / q, np.diff(X, axis=0)[:, 1:] / q
        yx, yy = np.diff(Y, axis=1)[1:] / q, np.diff(Y, axis=0)[:, 1:] / q
        full = xx * yy - xy * yx
        det = full[on]; skin = full[on & ~r.finger[1:, 1:]]
        out['squeeze'] = min(out['squeeze'], 1 / max(1e-3, float(np.percentile(det, 99.95))), )
        out['stretch'] = max(out['stretch'], 1 / max(1e-3, float(np.percentile(skin, .05))))
        out['gap'] = max(out.get('gap', 0), 1 / max(1e-3, float(np.percentile(det, .05))))
        out['fold'] = min(out.get('fold', 9), float(det.min()))
        P.append((X * r.s0, Y * r.s0))
    d = np.array([np.sqrt((P[i][0] - P[i - 1][0]) ** 2 + (P[i][1] - P[i - 1][1]) ** 2)[r.on] for i in range(1, n)])
    mx = d.max(1)
    out['pop'] = float(mx.max()); out['frozen'] = int((mx < .015).sum())
    gx = int(r.mid[0] * r.s0 / R.Q); gy = int((r.mid[1] * .6 + r.chin[1] * .4) * r.s0 / R.Q)
    gx, gy = min(max(gx, 0), R.W // R.Q - 1), min(max(gy, 0), R.H // R.Q - 1)
    h = np.array([(p[0][gy, gx], p[1][gy, gx]) for p in P])
    v = np.diff(h, axis=0)
    out['head_mean'] = float(np.hypot(*v.T).mean()); out['head_top'] = float(np.hypot(*v.T).max())
    a = np.diff(v, axis=0)
    out['tremor'] = float(np.abs(np.diff(a, axis=0)).mean()) if len(a) > 2 else 0.   # change of acceleration, px/frame^3
    L = np.array([[take.at(i / fps)['lidr'], take.at(i / fps)['lidl']] for i in range(n)])
    out['shut_first'] = float(L[0].max()); out['shut_last'] = float(L[-1].max())
    out['blinks'] = len(getattr(take, 'blink_times', []))
    s, runs, k = L.max(1) > .55, [], 0
    for x in list(s) + [False]:
        if x: k += 1
        elif k: runs.append(k); k = 0
    out['blink_frames'] = runs
    return out


def problems(o, mood, eyes=True):
    p = []
    if o['fold'] <= .05 or o['squeeze'] < LIMIT['squeeze']: p.append(f"fold/smear (squeeze {o['squeeze']:.2f}, det {o['fold']:.2f})")
    if o['stretch'] > LIMIT['stretch']: p.append(f"stretch {o['stretch']:.2f}")
    if o['gap'] > LIMIT['gap']: p.append(f"fingers torn {o['gap']:.1f}")
    if o['pop'] > LIMIT['pop']: p.append(f"pop {o['pop']:.0f} px")
    if o['frozen']: p.append(f"{o['frozen']} frozen frames")
    if o['head_mean'] > LIMIT['head_mean']: p.append(f"head {o['head_mean']:.1f} px/frame")
    if o['tremor'] > LIMIT['tremor'] * (1.6 if MOODS[mood]['shiver'] else 1): p.append(f"tremor {o['tremor']:.2f}")
    if eyes and mood not in ('sleep',):
        if o['shut_first'] > .6: p.append('eyes shut on frame 1')
        if o['shut_last'] > .6: p.append('eyes shut on the last frame')
        if any(b > 13 for b in o['blink_frames']): p.append(f"blink of {max(o['blink_frames'])} frames")
    return p


def one(a):
    still, mood, dur = a
    r = Lite(still)
    t = Take(dur, mood, seed=os.path.basename(still), hit=min(.35, dur * .3), beats=[dict(t=dur * .62, kind='look', gaze=[.25, -.2], hold=.6)] if dur > 1.4 else [],
             size=energy(r.fs * r.s0), eyes=bool(r.meta['eyes']), **R.talents(r.meta))
    o = analyze(r, t, dur)
    return os.path.basename(still), mood, dur, o, problems(o, mood, bool(r.meta['eyes']))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('stills', nargs='*'); ap.add_argument('--moods', default='own'); ap.add_argument('--durs', default='1.2,2.4'); ap.add_argument('-v', action='store_true')
    a = ap.parse_args()
    faces = json.load(open(os.path.join(s2m.LIB, 'faces.json')))['_faces']
    names = [os.path.basename(s) for s in a.stills] or [k for k in sorted(faces) if R.has_rig(os.path.join(s2m.LIB, k))]
    todo = []
    for n in names:
        own = mood_of(R.row(n).get('mood') or faces[n].get('mood', ''))
        for m in ([own] if a.moods == 'own' else [k for k in MOODS if k != 'sleep'] if a.moods == 'all' else a.moods.split(',')):
            todo += [(os.path.join(s2m.LIB, n), m, float(d)) for d in a.durs.split(',')]
    cv2.setNumThreads(1)
    from concurrent.futures import ProcessPoolExecutor
    bad = 0; res = []
    with ProcessPoolExecutor(min(4, len(todo))) as ex:
        for n, m, d, o, p in ex.map(one, todo, chunksize=2):
            res.append(o); bad += bool(p)
            if p or a.v:
                print(f"{'FAIL' if p else 'ok  '} {n[:28]:28} {m:8} {d}s  head {o['head_mean']:.1f} (top {o['head_top']:.0f})  most {o['pop']:.0f} px  squeeze {o['squeeze']:.2f} stretch {o['stretch']:.2f} "
                      f"tremor {o['tremor']:.2f} blinks {o['blinks']} {o['blink_frames']}  {'; '.join(p)}")
    f = sum(o['frames'] for o in res)
    print(f"{len(res)} takes, {f} frames checked, {bad} takes with a problem. Head {np.mean([o['head_mean'] for o in res]):.2f} px/frame on average.")
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()

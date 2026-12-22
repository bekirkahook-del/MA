#!/usr/bin/env python3
"""sheet: look at a rig before it is used. One row per still: 12 poses of the face, then both eyes taken apart up close.

  python3 social/studio/jakerig/sheet.py out.jpg [stills ...]      # no stills = every rigged one
Poses: as drawn, half blink, shut, wide, look left, look right, look up, turn + chin up, turn back + tilt, brows + jaw, worry + smile,
one brow. Then per eye: outline found (green lids, red line where they meet), half shut, shut, wide, looking left.
"""
import json, os, sys
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import still2motion as s2m
import rig as R

P = 170
POSES = [{}, dict(lidr=.45, lidl=.45), dict(lidr=1, lidl=1), dict(lidr=-.2, lidl=-.2), dict(gx=-.25), dict(gx=.25), dict(gy=-.2), dict(yaw=4, pitch=-3),
         dict(yaw=-4, pitch=3, roll=4), dict(browr=1, browl=1, jaw=.7), dict(browin=1, smile=1), dict(browl=1, browr=-.5, smile=-.6)]


def row(name):
    cv2.setNumThreads(1)
    r = R.Rig(os.path.join(s2m.LIB, name))
    c, q = (r.mid - np.float32(r.o0)) * r.s0, max(60, int(r.fs * r.s0 * .62))
    x0, y0 = int(np.clip(c[0] - q, 0, R.W - 2 * q)), int(np.clip(c[1] - q * .8, 0, R.H - 2 * q))
    small = lambda a: cv2.resize(np.clip(a, 0, 255).astype(np.uint8), (P, P), interpolation=cv2.INTER_AREA).copy()
    out = [small(r.frame([((1, 0, 0),) * 2], [dict(R.REST, **k)])[y0:y0 + 2 * q, x0:x0 + 2 * q]) for k in POSES]
    for s in 'rl':
        if s not in r.eyes:
            out.append(np.zeros((P, 5 * P, 3), np.uint8)); continue
        e = r.eyes[s]; k = P / e.n; a = small(e.still)
        for y, col in ((e.up, (0, 255, 0)), (e.lo, (0, 255, 0)), (e.shut, (255, 0, 0))):
            for x in range(e.x0, e.x1):
                cv2.circle(a, (int(x * k), int(y[x] * k)), 0, col, -1)
        out += [a] + [small(e.draw(*v)[0]) for v in ((0, 0, .55, 0), (0, 0, 1, 0), (0, 0, -.2, 0), (-.25, .1, 0, 0))]
    out = np.hstack(out)
    cv2.putText(out, name, (3, P - 5), 0, .42, (255, 255, 0), 1, cv2.LINE_AA)
    return out


if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    names = [os.path.basename(n) for n in sys.argv[2:]] or [k for k in sorted(json.load(open(os.path.join(s2m.LIB, 'faces.json')))['_faces']) if R.has_rig(os.path.join(s2m.LIB, k))]
    with ProcessPoolExecutor(min(3, len(names))) as ex:
        cv2.imwrite(sys.argv[1], np.vstack(list(ex.map(row, names)))[..., ::-1], [1, 92])
    print(sys.argv[1])

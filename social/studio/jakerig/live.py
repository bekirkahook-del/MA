#!/usr/bin/env python3
"""live: one still of Jake -> a shot in which he is alive. Same options and same camera as still2motion.py, plus acting.

  python3 social/studio/jakerig/live.py still.jpg out.mp4 --dur 2.4 --move push [--act '{"mood": "shock", ...}']

--act (JSON, all optional): mood (free text or shock panic tired sad smug deadpan happy cringe awkward focus sleep),
  look (camera down side screen), hit (s when the reaction lands), beats ([{"t": .9, "kind": "look", "gaze": [gx, gy]},
  {"t": 1.2, "kind": "accent"}]), size (energy, 1 = normal), seed.
0 credits, CPU only, about 0.1 s a frame. Stills without a rig are refused (exit 3): vstudio then uses still2motion.
"""
import argparse, json, math, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import still2motion as s2m
from act import Take, energy
from rig import Rig, has_rig, W, H, FPS


def camera(i, n, a, opn):
    """still2motion's camera at (fractional) frame i -> ((scale, tx, ty) of the set, the same for him)."""
    i, n = i * FPS / a.fps, n * FPS / a.fps
    zoom, px = s2m.motion(i, n, a.move, a.punch_at)
    z, ty = 1.0, 0.0
    if opn:
        e = s2m.ease(min(1.0, i / max(1.0, opn[3] * FPS)))
        z = opn[0] + (opn[1] - opn[0]) * e
        ty = -opn[2] * H * (z - 1)
    sx = sy = 0.0
    if a.shake:
        t = i / FPS
        sx = 9 * a.shake * (math.sin(t * 31 + 1) + .6 * math.sin(t * 47 + 2)); sy = 9 * a.shake * (math.sin(t * 37) + .6 * math.sin(t * 53 + 4))

    def view(s, dx, dy):
        k = s * z
        return k, (W / 2 + dx - s * W / 2) * z + W / 2 * (1 - z), (H / 2 + dy - s * H / 2) * z + ty
    room = (zoom - 1) * W / 2                                     # never pan past the edge of the set
    return view(zoom, float(np.clip(px * .6 + sx, -room - .5, room + .5)) if zoom > 1 else 0., sy), view(zoom * 1.006, px * 1.15 + sx * 1.1, sy * 1.1)


EYE = ('gx', 'gy', 'lidr', 'lidl', 'squint', 'pupil')


def eye_speed(a, b):
    d = lambda c: abs(a[c] - b[c])
    return .17 * math.hypot(d('gx'), d('gy')) + .22 * max(d('lidr'), d('lidl'))


def speed(a, b, k):
    """How far (output px) the fastest part of him moves between two poses."""
    d = lambda c: abs(a[c] - b[c])
    head = math.hypot(d('yaw') * .0125 + d('lx') + d('roll') * .012, d('pitch') * .012 + d('ly') + .02 * d('breath')) + .1 * d('shrug') + .5 * d('push')
    face = .10 * max(d('browr'), d('browl')) + .05 * d('jaw')
    return k * max(head + face, eye_speed(a, b) + head)


def frames(r, take, dur, a, opn=None):
    """All frames of the shot, with a real 180 degree shutter where he moves fast."""
    FPS = getattr(a, 'fps', 30)
    n = round(dur * FPS)
    k = r.fs * r.s0
    for i in range(n):
        t = i / FPS
        p, q = take.at(t), take.at(t + .5 / FPS)
        c0, c1 = camera(i, n, a, opn)[1], camera(i + .5, n, a, opn)[1]
        v = max(speed(p, q, k * c0[0]), abs(c1[0] - c0[0]) * 700 + .5 * math.hypot(c1[1] - c0[1], c1[2] - c0[2]))
        m = int(np.clip(round(v / 3.2), 1, 5))
        st = [take.at(t + .5 * j / m / FPS) for j in range(m)]
        if m > 1 and eye_speed(p, q) * k * c0[0] < 1.2:                 # head moves, eyes do not: one eye drawing serves the frame
            for s_ in st[1:]:
                s_.update({e: st[0][e] for e in EYE})
        yield r.frame([camera(i + .5 * j / m, n, a, opn) for j in range(m)], st)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('src'); ap.add_argument('out')
    ap.add_argument('--dur', type=float, default=3.0)
    ap.add_argument('--move', default='push', choices=['push', 'pull', 'pan-left', 'pan-right', 'punch', 'still'])
    ap.add_argument('--shake', type=float, default=0.0)
    ap.add_argument('--punch-at', type=float, default=None)
    ap.add_argument('--frame'); ap.add_argument('--open')
    ap.add_argument('--fps', type=int, default=FPS)
    ap.add_argument('--act', default='{}')
    a = ap.parse_args()
    if not has_rig(a.src):
        print('no rig for ' + a.src, file=sys.stderr); sys.exit(3)
    import cv2
    cv2.setNumThreads(2)
    act = json.loads(a.act)
    frame = [float(x) for x in a.frame.split(',')] if a.frame else None
    opn = [float(x) for x in a.open.split(',')] if a.open else None
    faces = json.load(open(os.path.join(s2m.LIB, 'faces.json')))['_faces'].get(os.path.basename(a.src), {})
    r = Rig(a.src, frame, max([1.08] + (opn[:2] if opn else [])))
    take = Take(a.dur, act.get('mood') or r.meta.get('mood') or faces.get('mood', ''), act.get('look') or faces.get('look', 'camera'),
                seed=os.path.basename(a.src) + str(act.get('seed', '')), hit=act.get('hit'), beats=act.get('beats', []),
                size=float(act.get('size', 1.0)) * energy(r.fs * r.s0), eyes=bool(r.eyes), cont=bool(act.get('cont')),
                hands={k for h in r.meta.get('hands', []) for k in ('wave', 'wag', 'tap') if h.get(k)})
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(a.fps), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', a.out],
                         stdin=subprocess.PIPE)
    for f in frames(r, take, a.dur, a, opn):
        p.stdin.write(f.tobytes())
    p.stdin.close()
    sys.exit(p.wait())


if __name__ == '__main__':
    main()

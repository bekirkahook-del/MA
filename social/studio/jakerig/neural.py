#!/usr/bin/env python3
"""neural: stage 1 of the bake (slow, once per still, needs the talk venv).

Renders Jake's face in a dozen measured poses with LivePortrait and stores them in ~/.cache/jakerig/poses/. No pixel of
these soft 512 px renders is ever shown as a face: bake.py reads the MOTION out of them (where does each point of his
skin go when he turns, frowns, smiles) and moves the still's own sharp pixels with it. The one exception is the closed
eyelid, which the open-eyed still simply does not contain.

  ~/.venvs/jv/bin/python social/studio/jakerig/neural.py [still.jpg ...]      # default: the whole library
"""
import json, os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
CACHE = os.path.expanduser('~/.cache/jakerig/poses')
POSES = {'0': {}, 'yaw+': dict(yaw=10), 'yaw-': dict(yaw=-10), 'pitch+': dict(pitch=8), 'pitch-': dict(pitch=-8),
         'roll+': dict(roll=8), 'roll-': dict(roll=-8), 'brow+': dict(brow_up=30), 'brow-': dict(brow_up=-20),
         'browin+': dict(brow_in=25), 'smile+': dict(smile=.8), 'smile-': dict(smile=-.5), 'jaw+': dict(jaw=60),
         'jaw-': dict(jaw=-40), 'shut': dict(blink=1.)}


def main():
    from PIL import Image
    import still2motion as s2m
    import lp
    os.makedirs(CACHE, exist_ok=True)
    faces = json.load(open(os.path.join(s2m.LIB, 'faces.json')))['_faces']
    names = [os.path.basename(a) for a in sys.argv[1:]] or [k for k in sorted(faces) if faces[k].get('box')]
    f = None
    for n in names:
        out = os.path.join(CACHE, s2m.matte_key(os.path.join(s2m.LIB, n)) + '.npz')
        if os.path.exists(out):
            continue
        f = f or lp.Face()
        t = time.time()
        im = np.asarray(s2m.cover_crop(Image.open(os.path.join(s2m.LIB, n)).convert('RGB')))
        h, w = im.shape[:2]
        b = faces[n]['box']
        lmk = f.landmarks(im, [b[0] * w, b[1] * h, b[2] * w, b[3] * h])
        ci = f.source(im, lmk)
        np.savez(out[:-4] + '.tmp.npz', lmk=lmk, M=ci['M_c2o'], pose=np.float32([float(f.k[q]) for q in ('pitch', 'yaw', 'roll')]),
                 **{'r_' + k: f.render(**v) for k, v in POSES.items()})
        os.replace(out[:-4] + '.tmp.npz', out)
        print(f'{n}: {time.time() - t:.0f} s', flush=True)


if __name__ == '__main__':
    main()

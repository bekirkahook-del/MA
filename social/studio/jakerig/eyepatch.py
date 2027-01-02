"""Trace an eye by hand when bake.py can't find it (seen ~0.0: profiles, secondary characters, stylised eyes).

    python3 social/studio/jakerig/eyepatch.py <still.jpg> <l|r> out.jpg

Draws the eye's 256 px rig patch at 3x with a 16 px grid (labels in patch px). Read the lid outline and the iris off
the grid and put them in rigs.json for that still:
    "l": {"open": [[x, y], ...], "iris": [cx, cy, rx, ry, tilt]}, "r": {"off": true}
then bake.py + sheet.py + check.py. Needs the still's neural cache (add.sh step 1). KUBRICK, Dec 28, 2026: Chloe's
eye in the Ep 9 window two-shot was found at seen 0.0/0.01; traced here it bakes at seen 1.0 and blinks cleanly.
"""
import os
import sys

import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import bake                     # noqa: E402
import eyefit as E              # noqa: E402
import still2motion as s2m      # noqa: E402


def patch(path, side, scale=3):
    if not os.path.exists(path):
        path = os.path.join(HERE, '..', '..', 'vid', 'lib', 'jake', path)
    z = dict(np.load(os.path.join(bake.CACHE, s2m.matte_key(path) + '.npz')))
    im = np.asarray(s2m.cover_crop(Image.open(path).convert('RGB')))
    A, _ = E.patch_matrix(z['lmk'], side, E.S)
    q = cv2.warpAffine(im, A, (E.S, E.S), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    n = E.S * scale
    q = np.ascontiguousarray(cv2.resize(q, (n, n), interpolation=cv2.INTER_CUBIC))
    for v in range(0, E.S, 16):
        col = (0, 255, 0) if v % 64 == 0 else (90, 90, 90)
        cv2.line(q, (v * scale, 0), (v * scale, n - 1), col, 1)
        cv2.line(q, (0, v * scale), (n - 1, v * scale), col, 1)
        cv2.putText(q, str(v), (v * scale + 2, 12), 0, .35, (255, 255, 0), 1)
        cv2.putText(q, str(v), (2, v * scale + 12), 0, .35, (255, 255, 0), 1)
    return q


if __name__ == '__main__':
    if len(sys.argv) != 4 or sys.argv[2] not in ('l', 'r'):
        sys.exit(__doc__)
    Image.fromarray(patch(sys.argv[1], sys.argv[2])).save(sys.argv[3])
    print(sys.argv[3])

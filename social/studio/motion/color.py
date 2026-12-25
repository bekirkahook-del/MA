"""Hold the still's light. Few-step models push contrast and saturation up from the second frame on.

The first moments of a take show the same scene as the still, so an overall change there is the model's doing, not the
story's. Compare the same spots in the still and in those early frames, find one `lift` for the middle tones and one
`sat` for colour strength, and undo them in every frame. They are never re-measured later in the take, so a real change
(a door opens, he runs into shade) stays in.

Black and white are pinned and hue never turns. Tried and dropped on Dec 25, 2026 (Jake snow run), all looked worse:
matching averages per channel (purple suit), matching tones by rank (grey sky as Jake grew in frame), a free 3x4 colour
matrix (washed-out blacks, orange roses).
"""
import numpy as np

EARLY = (3, 9)            # frames that still look like the still, but already carry the model's push
CELL = 16                 # spots are CELL x CELL averages, so a pixel or two of movement does not matter
KEEP = 0.6                # fit on the best-agreeing spots; the rest moved (legs, flowers, traffic)
LIFT, SAT = (-0.6, 0.6), (0.6, 1.5)          # limits; inside them darker always stays darker
SAT_SHARE = 0.5           # undo half the saturation push: all of it left the navy suit grey


def _lab(f):
    import cv2
    return cv2.cvtColor(f.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)


def _spots(f):
    import cv2
    h, w = f.shape[:2]
    return cv2.resize(_lab(f), (w // CELL, h // CELL), interpolation=cv2.INTER_AREA).reshape(-1, 3)


def bend(lab, lift, sat):
    """Middle tones up by `lift` (0 and 100 stay put), colour strength times `sat`."""
    out = lab * np.array([1, sat, sat], lab.dtype)
    out[..., 0] += lift * lab[..., 0] * (100 - lab[..., 0]) / 100
    return out


def measure(still, early):
    """-> (lift, sat) that bring the early frames back to the still; spots that moved are thrown out."""
    x = np.concatenate([_spots(f) for f in early]).astype(np.float64)
    y = np.tile(_spots(still).astype(np.float64), (len(early), 1))
    ok = np.ones(len(x), bool); lift, sat = 0.0, 1.0
    for _ in range(8):
        a, b = x[ok], y[ok]
        hump = a[:, 0] * (100 - a[:, 0]) / 100
        lift = float(np.clip((hump * (b[:, 0] - a[:, 0])).sum() / max((hump ** 2).sum(), 1e-6), *LIFT))
        sat = float(np.clip((a[:, 1:] * b[:, 1:]).sum() / max((a[:, 1:] ** 2).sum(), 1e-6), *SAT))
        miss = np.linalg.norm(bend(x, lift, sat) - y, axis=1)
        ok = miss <= np.quantile(miss, KEEP)
    return lift, 1 + SAT_SHARE * (sat - 1)


def undo(frame, fix, amount=1.0):
    import cv2
    lift, sat = fix
    lab = bend(_lab(frame), amount * lift, 1 + amount * (sat - 1)).astype(np.float32)
    return (cv2.cvtColor(lab, cv2.COLOR_LAB2RGB).clip(0, 1) * 255).round().astype(np.uint8)


def hold(still, frames):
    """Yield frames with the push undone. Frame 0 is the still itself; the fix eases in over frames 1-4,
    in step with the model's own drift, so there is no visible jump."""
    head, fix = [], None
    for f in frames:
        if fix is not None:
            yield undo(f, fix)
            continue
        head.append(f)
        if len(head) == EARLY[1]:
            fix = measure(still, head[EARLY[0]:])
            yield from _eased(head, fix)
    if fix is None and head:                       # a very short take
        yield from _eased(head, measure(still, head[1:] or head))


def _eased(head, fix):
    for j, h in enumerate(head):
        yield h if j == 0 else undo(h, fix, min(1.0, j / 4))

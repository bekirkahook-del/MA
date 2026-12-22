#!/usr/bin/env python3
"""still2motion: turn one AI still (Pixar-style 3D frame) into a moving 1080x1920 shot, locally, for 0 credits.

Why: an AI video clip costs ~1,500-3,900 ElevenLabs credits; a still costs ~300. Most shots only need
camera motion + a living character, which we can do here. Save real AI video for 1-2 money shots.

What it does:
  - cuts the character out (local matte, cached) -> 2 layers: background (character inpainted away) and character
  - 2.5D parallax: background drifts slowly, character drifts more (depth)
  - camera move: push | pull | pan-left | pan-right | punch (fast zoom on a beat) | shake
  - character "life": slow breathing scale + tiny sway, so a still never looks frozen
  - renders 30 fps H.264, exact length, sub-pixel moves (the old version rounded every frame to whole pixels = jitter)

Usage:
  python3 social/studio/still2motion.py in.png out.mp4 --dur 3.0 --move push [--shake 0.4] [--punch-at 1.2]
          [--no-cutout | --cutout] [--frame 1.2,1.0]
  python3 social/studio/still2motion.py --mattes social/vid/lib/jake/*.jpg     # cache the cut-outs of new stills

--frame zoom,anchor re-crops the still from its full-resolution source (anchor 0 = keep the top, 1 = keep the bottom).
vstudio's auto-layout sets it so a card never lands on the face.

Mattes: the cut-out needs a big model (a gigabyte download and ~4 GB of memory per shot in a fresh container: 40-85 s
per still, 10 minutes per video). A still's matte never changes, so it is computed once and stored next to the library
(vid/lib/jake/mattes/<content hash>.png, ~50 KB). Known stills now need no model at all and can render in parallel.
Model = birefnet-general-lite (MIT; cleaner hands and hair than isnet in a side-by-side, 10 s a still). NOT rembg's
default: since 2.0.9x that is BRIA RMBG-2.0, whose license needs a paid agreement for commercial use, and our videos
are ads.
"""
import argparse, hashlib, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter

W, H, FPS = 1080, 1920, 30
M = 1.25                                  # work at 1.25x so moves never show an edge
MODEL = os.environ.get('MATTE_MODEL', 'birefnet-general-lite')
MATTE_W, MATTE_H = 810, 1440
LIB = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'vid', 'lib', 'jake'))
LIB_MATTES = os.path.join(LIB, 'mattes')
USER_MATTES = os.path.expanduser('~/.cache/vstudio/mattes')


def cover(img, w, h):
    s = max(w / img.width, h / img.height)
    img = img.resize((max(w, round(img.width * s)), max(h, round(img.height * s))), Image.LANCZOS)
    x, y = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))


def cover_crop(img):
    """The 9:16 part of the still at its own full resolution."""
    cw, ch = min(img.width, img.height * W / H), min(img.height, img.width * H / W)
    x, y = (img.width - cw) / 2, (img.height - ch) / 2
    return img.crop((round(x), round(y), round(x + cw), round(y + ch)))


def reframe(img, frame):
    if not frame or frame[0] <= 1.0:
        return img
    z, fy = frame
    w, h = img.width / z, img.height / z
    x, y = (img.width - w) / 2, fy * (img.height - h)
    return img.crop((round(x), round(y), round(x + w), round(y + h)))


def ease(t):
    return t * t * (3 - 2 * t)


def is_graphic(img):
    """Our own typed graphics (maps, tables, cards): flat fills, so cutting a 'character' out of them only blurs them."""
    a = np.asarray(img.convert('L').resize((540, 960)), np.int16)
    return float((np.abs(np.diff(a, axis=1)) <= 1).mean()) > 0.9


def matte_key(path):
    with open(path, 'rb') as f:
        return hashlib.sha1(f.read()).hexdigest()[:16]


_ses = None


def matte(path, log=print):
    """Character matte of the 9:16 crop as an 'L' image, from the cache or freshly cut. None = no subject found."""
    key = matte_key(path)
    for d in (LIB_MATTES, USER_MATTES):
        p = os.path.join(d, key + '.png')
        if os.path.exists(p):
            m = Image.open(p).convert('L')
            return m if np.asarray(m).mean() > 8 else None
    global _ses
    from rembg import remove, new_session
    if _ses is None:
        import onnxruntime as ort
        o = ort.SessionOptions()
        o.enable_cpu_mem_arena = False      # with the arena on, memory grew past 12 GB after four stills
        o.enable_mem_pattern = False
        _ses = new_session(MODEL, sess_opts=o)
    log(f'still2motion: cutting out {os.path.basename(path)} ({MODEL}); cached after this')
    im = cover_crop(Image.open(path).convert('RGB')).resize((MATTE_W, MATTE_H), Image.LANCZOS)
    m = remove(im, session=_ses, only_mask=True).convert('L')
    d = LIB_MATTES if os.path.dirname(os.path.abspath(path)) == LIB else USER_MATTES
    os.makedirs(d, exist_ok=True)
    m.save(os.path.join(d, key + '.png'), optimize=True)
    return m if np.asarray(m).mean() > 8 else None


def layers(path, cutout=None, frame=None, over=M):
    """(background RGB, premultiplied character RGBA or None) at `over` x frame size, as uint8 arrays."""
    import cv2
    size = (round(W * over), round(H * over))
    src = cover_crop(Image.open(path).convert('RGB'))
    if cutout is None:
        cutout = not is_graphic(src)
    m = matte(path) if cutout else None
    full = reframe(src, frame).resize(size, Image.LANCZOS)
    if m is None:
        return np.asarray(full), None
    alpha = reframe(m, frame).resize(size, Image.BICUBIC)
    # clean edge: shrink the matte 3 px and feather it so no halo line shows when layers move
    soft = np.asarray(alpha.filter(ImageFilter.MinFilter(7)).filter(ImageFilter.GaussianBlur(2)))
    # background: inpaint the subject away (OpenCV Telea) so parallax reveals set, not a ghost of him
    hard = np.asarray(alpha.filter(ImageFilter.MaxFilter(21))) > 20
    rgb = np.asarray(full)
    small = (size[0] // 3, size[1] // 3)
    filled = cv2.inpaint(cv2.resize(rgb, small, interpolation=cv2.INTER_AREA),
                         cv2.resize(hard.astype(np.uint8) * 255, small, interpolation=cv2.INTER_NEAREST), 9,
                         cv2.INPAINT_TELEA)
    filled = cv2.GaussianBlur(cv2.resize(filled, size, interpolation=cv2.INTER_CUBIC), (0, 0), 3)
    k = cv2.GaussianBlur(hard.astype(np.float32), (0, 0), 6)[..., None]
    bg = (filled * k + rgb * (1 - k)).astype(np.uint8)
    a = soft.astype(np.float32)[..., None] / 255
    return bg, np.dstack([(rgb * a).astype(np.uint8), soft])


def motion(i, n, move, punch_at=None):
    """Camera (zoom, pan px) at frame i. layout.move_scale() mirrors this: change both."""
    e = ease(i / max(1, n - 1))
    zoom, px = 1.0, 0.0
    if move == 'push': zoom = 1.0 + 0.08 * e
    elif move == 'pull': zoom = 1.08 - 0.08 * e
    elif move == 'pan-left': px = 60 - 120 * e; zoom = 1.04
    elif move == 'pan-right': px = -60 + 120 * e; zoom = 1.04
    elif move == 'punch': zoom = 1.0 + 0.03 * e
    if punch_at is not None:
        k = (i / FPS - punch_at) / 0.12
        zoom *= 1.0 + 0.12 * (1 / (1 + math.exp(max(-60, min(60, -6 * k)))))   # snap in at the beat and hold
    return zoom, px


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src', nargs='?'); ap.add_argument('out', nargs='?')
    ap.add_argument('--dur', type=float, default=3.0)
    ap.add_argument('--move', default='push', choices=['push', 'pull', 'pan-left', 'pan-right', 'punch', 'still'])
    ap.add_argument('--shake', type=float, default=0.0, help='0-1 camera shake strength')
    ap.add_argument('--punch-at', type=float, default=None, help='seconds: fast 12%% zoom-in hit (comedy beat)')
    ap.add_argument('--no-cutout', action='store_true', help='skip parallax (no character layer)')
    ap.add_argument('--cutout', action='store_true', help='force the character layer (default: on, except flat graphics)')
    ap.add_argument('--frame', help='zoom,anchor re-crop of the still')
    ap.add_argument('--open', help='z0,z1,anchor,seconds: start punched in on the face, ease out (hook shot)')
    ap.add_argument('--fps', type=int, default=FPS)
    ap.add_argument('--mattes', nargs='+', help='only compute and cache mattes for these stills')
    a = ap.parse_args()
    if a.mattes:
        for f in a.mattes:
            m = matte(f)
            print(os.path.basename(f), 'no subject' if m is None else f'subject {np.asarray(m).mean() / 255:.0%} of frame')
        return
    if not (a.src and a.out):
        ap.error('src and out are required')

    import cv2
    cv2.setNumThreads(2)
    frame = [float(x) for x in a.frame.split(',')] if a.frame else None
    opn = [float(x) for x in a.open.split(',')] if a.open else None
    over = 1.42 if (opn and max(opn[:2]) > 1.05) else M      # 1.42x = the stills' own 1536 px: keeps the hook close-up sharp
    bg, fg = layers(a.src, False if a.no_cutout else True if a.cutout else None, frame, over)
    bh, bw = bg.shape[:2]
    n = round(a.dur * a.fps)
    proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                             '-r', str(a.fps), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12',
                             '-pix_fmt', 'yuv420p', '-movflags', '+faststart', a.out], stdin=subprocess.PIPE)
    rng = np.random.default_rng(7)
    shake_x = np.convolve(rng.normal(0, 1, n + 20), np.ones(6) / 6, 'same')[:n]
    shake_y = np.convolve(rng.normal(0, 1, n + 20), np.ones(6) / 6, 'same')[:n]

    def warp(img, s, dx, dy, z, ty):
        A = np.float32([[s * z, 0, (W / 2 + dx - s * bw / 2) * z + W / 2 * (1 - z)],
                        [0, s * z, (H / 2 + dy - s * bh / 2) * z + ty]])
        return cv2.warpAffine(img, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

    for i in range(n):
        zoom, px = motion(i * FPS / a.fps, n * FPS / a.fps, a.move, a.punch_at)
        sx = sy = 0.0
        if a.shake:
            sx, sy = shake_x[i] * 14 * a.shake, shake_y[i] * 14 * a.shake
        s = zoom / over
        z, ty = 1.0, 0.0
        if opn:
            e = ease(min(1.0, i / max(1.0, opn[3] * a.fps)))
            z = opn[0] + (opn[1] - opn[0]) * e
            ty = -opn[2] * H * (z - 1)
        fr = warp(bg, s, px * 0.6 + sx, sy, z, ty)
        if fg is not None:
            sec = i / a.fps
            breathe = 1 + 0.012 * math.sin(2 * math.pi * sec / 2.6)
            sway = 3 * math.sin(2 * math.pi * sec / 4.1)
            f = warp(fg, s * 1.008 * breathe, px * 1.15 + sx * 1.1 + sway, sy * 1.1, z, ty)
            inv = cv2.cvtColor(255 - f[..., 3], cv2.COLOR_GRAY2RGB)
            fr = cv2.add(f[..., :3], cv2.multiply(fr, inv, scale=1 / 255))
        proc.stdin.write(fr.tobytes())
    proc.stdin.close()
    sys.exit(proc.wait())


if __name__ == '__main__':
    main()

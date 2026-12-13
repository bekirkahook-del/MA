#!/usr/bin/env python3
"""still2motion: turn one AI still (Pixar-style 3D frame) into a moving 1080x1920 shot, locally, for 0 credits.

Why: an AI video clip costs ~1,500-3,900 ElevenLabs credits; a still costs ~300. Most shots only need
camera motion + a living character, which we can do here. Save real AI video for 1-2 money shots.

What it does:
  - cuts the character out (rembg, local) -> 2 layers: background (character inpainted away by blur) and character
  - 2.5D parallax: background drifts slowly, character drifts more (depth)
  - camera move: push | pull | pan-left | pan-right | punch (fast zoom on a beat) | shake
  - character "life": slow breathing scale + tiny sway, so a still never looks frozen
  - renders 30 fps H.264, exact length

Usage:
  python3 social/studio/still2motion.py in.png out.mp4 --dur 3.0 --move push [--shake 0.4] [--punch-at 1.2] [--no-cutout]
"""
import argparse, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter

W, H, FPS = 1080, 1920, 30


def cover(img, w, h):
    s = max(w / img.width, h / img.height)
    img = img.resize((max(w, round(img.width * s)), max(h, round(img.height * s))), Image.LANCZOS)
    x, y = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))


def ease(t):
    return t * t * (3 - 2 * t)


def place(layer, scale, dx, dy, base):
    """Scale layer about the frame centre and offset by (dx, dy) px; returns RGBA canvas WxH."""
    lw, lh = round(base.width * scale), round(base.height * scale)
    l = layer.resize((lw, lh), Image.BICUBIC)
    canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    canvas.paste(l, (round((W - lw) / 2 + dx), round((H - lh) / 2 + dy)), l if l.mode == 'RGBA' else None)
    return canvas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('out')
    ap.add_argument('--dur', type=float, default=3.0)
    ap.add_argument('--move', default='push', choices=['push', 'pull', 'pan-left', 'pan-right', 'punch', 'still'])
    ap.add_argument('--shake', type=float, default=0.0, help='0-1 camera shake strength')
    ap.add_argument('--punch-at', type=float, default=None, help='seconds: fast 12%% zoom-in hit (comedy beat)')
    ap.add_argument('--no-cutout', action='store_true', help='skip parallax (no character layer)')
    a = ap.parse_args()

    # work at 1.25x so moves never show an edge
    M = 1.25
    src = Image.open(a.src).convert('RGB')
    bg_full = cover(src, round(W * M), round(H * M))
    fg = None
    if not a.no_cutout:
        from rembg import remove
        cut = remove(bg_full)                       # RGBA, character only
        alpha = cut.split()[-1]
        if np.asarray(alpha).mean() > 8:            # found a subject
            # clean edge: shrink the matte 3 px and feather it so no halo line shows when layers move
            soft = alpha.filter(ImageFilter.MinFilter(7)).filter(ImageFilter.GaussianBlur(2))
            cut.putalpha(soft)
            fg = cut
            # background: inpaint the subject away (OpenCV Telea) so parallax reveals set, not a ghost of him
            import cv2
            hard = np.asarray(alpha.filter(ImageFilter.MaxFilter(21))) > 20
            small = (bg_full.width // 3, bg_full.height // 3)
            img_s = cv2.resize(np.asarray(bg_full), small, interpolation=cv2.INTER_AREA)
            m_s = cv2.resize(hard.astype(np.uint8) * 255, small, interpolation=cv2.INTER_NEAREST)
            filled = cv2.inpaint(img_s, m_s, 9, cv2.INPAINT_TELEA)
            filled = cv2.GaussianBlur(cv2.resize(filled, bg_full.size, interpolation=cv2.INTER_CUBIC), (0, 0), 3)
            m = Image.fromarray((hard * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))
            bg_full = Image.composite(Image.fromarray(filled), bg_full, m)
    n = round(a.dur * FPS)
    proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                             '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16',
                             '-pix_fmt', 'yuv420p', '-movflags', '+faststart', a.out], stdin=subprocess.PIPE)
    rng = np.random.default_rng(7)
    shake_x = np.convolve(rng.normal(0, 1, n + 20), np.ones(6) / 6, 'same')[:n]
    shake_y = np.convolve(rng.normal(0, 1, n + 20), np.ones(6) / 6, 'same')[:n]
    for i in range(n):
        t = i / max(1, n - 1)
        e = ease(t)
        # camera
        zoom, px = 1.0, 0.0
        if a.move == 'push': zoom = 1.0 + 0.08 * e
        elif a.move == 'pull': zoom = 1.08 - 0.08 * e
        elif a.move == 'pan-left': px = 60 - 120 * e; zoom = 1.04
        elif a.move == 'pan-right': px = -60 + 120 * e; zoom = 1.04
        elif a.move == 'punch': zoom = 1.0 + 0.03 * e
        if a.punch_at is not None:
            k = (i / FPS - a.punch_at) / 0.12
            zoom *= 1.0 + 0.12 * (1 / (1 + math.exp(-6 * k)))   # snap in at the beat and hold
        sx = sy = 0.0
        if a.shake:
            sx, sy = shake_x[i] * 14 * a.shake, shake_y[i] * 14 * a.shake
        base_scale = 1 / M
        frame = place(bg_full, base_scale * zoom, px * 0.6 + sx, sy, bg_full)
        if fg is not None:
            breathe = 1 + 0.012 * math.sin(2 * math.pi * i / (FPS * 2.6))
            sway = 3 * math.sin(2 * math.pi * i / (FPS * 4.1))
            layer = place(fg, base_scale * zoom * 1.008 * breathe, px * 1.15 + sx * 1.1 + sway, sy * 1.1, fg)
            frame = Image.alpha_composite(frame, layer)
        proc.stdin.write(np.asarray(frame.convert('RGB'), dtype=np.uint8).tobytes())
    proc.stdin.close()
    sys.exit(proc.wait())


if __name__ == '__main__':
    main()

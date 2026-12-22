#!/usr/bin/env python3
"""pip: a phone video call in the corner of a shot (KUBRICK, Dec 22, Ep 5 "Christmas Eve": the family dinner plays on
FaceTime in the corner of the frame while Jake works). 0 credits: two clips we already own, composited on CPU.

  python3 social/studio/pip.py <base.mp4> <out.mp4> --inset a.mp4:1.6 --inset b.mp4 [--corner tr] [--w 0.34] [--dur 3.8]

Each --inset is a clip (optional :seconds it plays, the last one fills the rest), shown inside a rounded phone frame
with a black bezel, a soft shadow, a slow "propped phone" sway and a 0.3 s slide-in. The inset crop keeps the upper
middle of the clip (faces), so a 9:16 shot reads at ~1/3 width. Output: 1080x1920, 24 fps, H.264, no audio.
"""
import argparse, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, FPS = 1080, 1920, 24


def frames(path, w, h, n):
    """n frames of path scaled to cover w x h (center crop, upper third), last frame held if the clip is shorter."""
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-an', '-vf',
                        f'scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}:(iw-{w})/2:(ih-{h})*0.3,fps={FPS}',
                        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    a = np.frombuffer(p, np.uint8).reshape(-1, h, w, 3)
    if len(a) >= n:
        return a[:n]
    return np.concatenate([a, np.repeat(a[-1:], n - len(a), 0)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('base'); ap.add_argument('out')
    ap.add_argument('--inset', action='append', required=True)
    ap.add_argument('--corner', default='tr', choices=['tr', 'tl', 'br', 'bl'])
    ap.add_argument('--w', type=float, default=0.34, help='phone width as a share of the frame')
    ap.add_argument('--dur', type=float, default=0, help='seconds (default: the base clip)')
    ap.add_argument('--margin', type=int, default=48)
    ap.add_argument('--top', type=int, default=150, help='top margin for tr/tl (clear of the hook/notif zone)')
    a = ap.parse_args()
    pw = int(W * a.w) // 2 * 2
    ph = int(pw * 16 / 9) // 2 * 2
    bez = max(8, pw // 28)
    sw, sh = pw - 2 * bez, ph - 2 * bez
    base_n = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries',
                                 'stream=nb_read_frames', '-of', 'csv=p=0', a.base], capture_output=True, text=True).stdout.strip())
    n = int(round(a.dur * FPS)) if a.dur else base_n
    base = frames(a.base, W, H, n)
    parts, left = [], n
    for k, s in enumerate(a.inset):
        path, _, secs = s.partition(':')
        m = left if (k == len(a.inset) - 1 or not secs) else min(left, int(round(float(secs) * FPS)))
        parts.append(frames(path, sw, sh, m)); left -= m
        if left <= 0:
            break
    ins = np.concatenate(parts)[:n]
    # phone body: rounded black bezel + rounded screen mask + shadow
    r = pw // 9
    body = Image.new('L', (pw, ph), 0); ImageDraw.Draw(body).rounded_rectangle((0, 0, pw - 1, ph - 1), r, fill=255)
    scr = Image.new('L', (sw, sh), 0); ImageDraw.Draw(scr).rounded_rectangle((0, 0, sw - 1, sh - 1), r - bez, fill=255)
    pad = 40
    shadow = Image.new('L', (pw + 2 * pad, ph + 2 * pad), 0)
    shadow.paste(body, (pad, pad)); shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    x = W - pw - a.margin if a.corner in ('tr', 'br') else a.margin
    y = a.top if a.corner in ('tr', 'tl') else H - ph - 420   # bottom corners stay above the caption band
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                            '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', a.out],
                           stdin=subprocess.PIPE)
    for k in range(n):
        fr = Image.fromarray(base[k]).convert('RGBA')
        t = k / FPS
        slide = min(1.0, t / 0.3); slide = 1 - (1 - slide) ** 3
        dx = int((1 - slide) * (pw + a.margin + 40)) * (1 if a.corner in ('tr', 'br') else -1)
        ang = 1.2 * math.sin(2 * math.pi * t / 3.7)            # a phone propped on a monitor is never perfectly still
        ph_img = Image.new('RGBA', (pw, ph), (12, 12, 14, 255))
        ph_img.paste(Image.fromarray(ins[k]), (bez, bez), scr)
        ph_img.putalpha(body)
        sh_img = Image.new('RGBA', shadow.size, (0, 0, 0, 0)); sh_img.putalpha(shadow.point(lambda v: int(v * 0.55)))
        fr.alpha_composite(sh_img, (max(0, x + dx - pad + 10), max(0, y - pad + 16)))
        rot = ph_img.rotate(ang, resample=Image.BICUBIC, expand=True)
        fr.alpha_composite(rot, (x + dx - (rot.width - pw) // 2, y - (rot.height - ph) // 2))
        enc.stdin.write(fr.convert('RGB').tobytes())
    enc.stdin.close()
    if enc.wait():
        raise SystemExit('encode failed')


if __name__ == '__main__':
    main()

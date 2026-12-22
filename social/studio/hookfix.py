#!/usr/bin/env python3
"""Hook Fix: repaint the slide-1 headline of an already-rendered white "bluechipfinancial / M&A Prep" carousel slide
with a new hook (Bekir, Dec 22, 2026: carousels need hooks, not flat statements). Keeps everything else on the slide.
The new hook must pass the carousel hook gate (copygate.carousel_hook) or nothing is written.
Usage: python3 social/studio/hookfix.py IN.jpg OUT.jpg "Do you freeze at *“Why investment banking?”*" [--top 330 --bottom 900]
  *words* = blue accent. Text wraps to the box (x 90..990), font Inter Display Black, auto-sized 80..130 px."""
import sys, os, argparse
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from copygate import carousel_hook

NAVY, BLUE, WHITE = (8, 28, 91), (0, 80, 255), (255, 255, 255)
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"

def tokens(text):
    out, blue = [], False
    for part in text.split('*'):
        for w in part.split():
            out.append((w, blue))
        blue = not blue
    return out

def layout(draw, toks, size, width):
    f = ImageFont.truetype(FONT, size); sp = draw.textlength(' ', font=f); lines, cur, cw = [], [], 0
    for w, b in toks:
        wl = draw.textlength(w, font=f)
        if cur and cw + sp + wl > width: lines.append(cur); cur, cw = [], 0
        cw += (sp if cur else 0) + wl; cur.append((w, b, wl))
    if cur: lines.append(cur)
    return f, sp, lines

def main(a=None):
    ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('text')
    ap.add_argument('--top', type=int, default=330); ap.add_argument('--bottom', type=int, default=900)
    ap.add_argument('--left', type=int, default=90); ap.add_argument('--right', type=int, default=990)
    o = ap.parse_args(a)
    ok, why = carousel_hook(o.text.replace('*', ''))
    if not ok: print('HOOK GATE FAIL:', '; '.join(why)); return 1
    im = Image.open(o.src).convert('RGB'); d = ImageDraw.Draw(im)
    d.rectangle([o.left - 10, o.top, o.right + 30, o.bottom], fill=WHITE)
    toks, box_w, box_h = tokens(o.text), o.right - o.left, o.bottom - o.top
    for size in range(130, 78, -4):
        f, sp, lines = layout(d, toks, size, box_w); lh = int(size * 1.08)
        if lh * len(lines) <= box_h: break
    else: print('hook too long for the box'); return 1
    y = o.top + (box_h - lh * len(lines)) // 2
    for ln in lines:
        x = o.left
        for w, b, wl in ln:
            d.text((x, y), w, font=f, fill=BLUE if b else NAVY); x += wl + sp
        y += lh
    im.save(o.out, quality=92); print(o.out, f'{size}px', len(lines), 'lines'); return 0

if __name__ == '__main__': sys.exit(main())

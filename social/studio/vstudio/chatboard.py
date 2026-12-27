"""Group-chat graphic for vstudio (ATHENA, Dec 26, 2026).

Typed, never AI-drawn: a phone-style group chat with Jake's message bubble and a heart count,
rendered as a full 1080x1920 frame for a `still` shot. Inside the safe band (y 470-1190) like
rankboard boards, so it clears the fictional chip and the caption line.

    python3 social/studio/vstudio/chatboard.py out.jpg --title "the boys" --msg "MIT is only for engineers" \
        --msg "business? never" --hearts 4 [--left]
"""
import argparse
from PIL import Image, ImageDraw

from tilemap import W, H, font
from rankboard import _bg, SAFE_TOP, SAFE_BOT

BLUE, GREY_BUB, WHITE, MUTED, RED = (52, 120, 246), (60, 66, 92), (255, 255, 255), (170, 180, 210), (232, 72, 72)


def _wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    return lines + ([cur] if cur else [])


def render(title, msgs, hearts=0, left=False, note=None, out=None):
    img = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(img)
    _bg(d)
    x0, x1, y = 110, W - 110, SAFE_TOP
    # chat header
    d.rounded_rectangle((x0, y, x1, y + 96), 28, fill=(28, 36, 72))
    d.text((W / 2, y + 48), title, font=font(46), fill=WHITE, anchor='mm')
    y += 140
    f = font(48, 'Inter-Bold.otf')
    d.text((x1 - 10, y), 'Jake', font=font(32, 'Inter-Bold.otf'), fill=MUTED, anchor='rt')
    y += 48
    for m in msgs:   # Jake's own bubbles, right aligned, blue
        lines = _wrap(d, m, f, 640)
        bw = max(d.textlength(l, font=f) for l in lines) + 70
        bh = 62 * len(lines) + 46
        bx = x1 - bw
        d.rounded_rectangle((bx, y, x1, y + bh), 40, fill=BLUE)
        for i, l in enumerate(lines):
            d.text((bx + 35, y + 23 + 62 * i), l, font=f, fill=WHITE)
        y += bh + 18
    if hearts:   # heart reactions under the last bubble
        hf = font(44)
        txt = '\u2665 ' * hearts
        d.rounded_rectangle((x1 - 70 - 58 * hearts, y - 6, x1, y + 66), 34, fill=(40, 46, 80))
        d.text((x1 - 35, y + 30), txt.strip() + f'  {hearts}', font=hf, fill=RED, anchor='rm')
        y += 90
    if left:
        y += 30
        d.text((W / 2, y), 'Jake left the chat', font=font(40, 'Inter-Bold.otf'), fill=MUTED, anchor='mt')
        y += 60
    if note:
        d.text((W / 2, min(y + 30, SAFE_BOT - 40)), note, font=font(34, 'Inter-Bold.otf'), fill=MUTED, anchor='mt')
    if out:
        img.convert('RGB').save(out, quality=92)
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--title', default='group chat')
    ap.add_argument('--msg', action='append', default=[])
    ap.add_argument('--hearts', type=int, default=0)
    ap.add_argument('--left', action='store_true')
    ap.add_argument('--note')
    a = ap.parse_args()
    render(a.title, a.msg, a.hearts, a.left, a.note, a.out)


if __name__ == '__main__':
    main()

"""US tile map graphic for vstudio (ATHENA, Dec 21, 2026).

Typed, never AI-drawn: one square per state on the common 12-column tile grid, so a RANKED
video can light up states on the word that names them. Renders a full 1080x1920 frame that
vstudio uses as a `still` shot (push/punch moves still apply).

    python3 social/studio/vstudio/tilemap.py out.png --lit PA,NY,MA --hot OH --badge PA=x2,NY=x2
"""
import argparse
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
_D = '/usr/share/fonts/opentype/inter/'
GRID = {  # state: (col, row) on a 12 x 8 tile grid
    'AK': (0, 0), 'ME': (11, 0),
    'WI': (6, 1), 'VT': (10, 1), 'NH': (11, 1),
    'WA': (1, 2), 'ID': (2, 2), 'MT': (3, 2), 'ND': (4, 2), 'MN': (5, 2), 'IL': (6, 2), 'MI': (7, 2),
    'NY': (9, 2), 'MA': (10, 2),
    'OR': (1, 3), 'NV': (2, 3), 'WY': (3, 3), 'SD': (4, 3), 'IA': (5, 3), 'IN': (6, 3), 'OH': (7, 3),
    'PA': (8, 3), 'NJ': (9, 3), 'CT': (10, 3), 'RI': (11, 3),
    'CA': (1, 4), 'UT': (2, 4), 'CO': (3, 4), 'NE': (4, 4), 'MO': (5, 4), 'KY': (6, 4), 'WV': (7, 4),
    'VA': (8, 4), 'MD': (9, 4), 'DE': (10, 4),
    'AZ': (2, 5), 'NM': (3, 5), 'KS': (4, 5), 'AR': (5, 5), 'TN': (6, 5), 'NC': (7, 5), 'SC': (8, 5),
    'OK': (4, 6), 'LA': (5, 6), 'MS': (6, 6), 'AL': (7, 6), 'GA': (8, 6),
    'HI': (0, 7), 'TX': (4, 7), 'FL': (9, 7),
}
assert len(GRID) == 50

BG_TOP, BG_BOT = (16, 26, 70), (6, 10, 32)
GREY, GREY_TXT = (58, 70, 108), (170, 180, 210)
YEL, DARK = (255, 212, 0), (12, 18, 48)
HOT = (232, 72, 72)


def font(size, path='Inter-Black.otf'):
    return ImageFont.truetype(_D + path, size)


def render(lit=(), hot=(), badge=None, dim=False, top=450, out=None):  # 450: clear of the fictional chip on a push-in (Dec 25)
    """lit: states in yellow; hot: states filled red (e.g. 'close, not in'); dim: grey states brighter
    (the '42 with zero' beat); badge: {state: 'x2'} chip on a tile."""
    img = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):  # vertical gradient, no flat fill (frozen-frame QA)
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(BG_TOP, BG_BOT)))
    cell, gap, x0 = 920 // 12, 6, 80
    f_abbr, f_badge = font(30), font(26)
    for st, (c, r) in GRID.items():
        x, y = x0 + c * cell, top + r * cell
        box = (x, y, x + cell - gap, y + cell - gap)
        on = st in lit
        fill = YEL if on else HOT if st in hot else ((88, 102, 150) if dim else GREY)
        d.rounded_rectangle(box, 12, fill=fill)
        d.text(((box[0] + box[2]) / 2, (box[1] + box[3]) / 2), st, font=f_abbr,
               fill=DARK if on else (255, 255, 255) if st in hot or dim else GREY_TXT, anchor='mm')
        if badge and st in badge:
            bx, by = box[2] - 4, box[1] + 4
            bw = 22 + 16 * len(badge[st])
            d.rounded_rectangle((bx - bw, by - 22, bx + 10, by + 20), 14, fill=HOT if st not in hot else DARK)
            d.text((bx + 10 - (bw + 10) / 2, by - 1), badge[st], font=f_badge, fill=(255, 255, 255), anchor='mm')
    if out:
        img.save(out, quality=94)
    return img


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('out')
    p.add_argument('--lit', default='')
    p.add_argument('--hot', default='')
    p.add_argument('--badge', default='')
    p.add_argument('--dim', action='store_true')
    p.add_argument('--top', type=int, default=450)
    a = p.parse_args()
    sp = lambda s: [x for x in s.split(',') if x]
    render(sp(a.lit), sp(a.hot), dict(kv.split('=') for kv in sp(a.badge)), a.dim, top=a.top, out=a.out)

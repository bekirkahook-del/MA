"""Ranked list board for vstudio (ATHENA, Dec 22, 2026).

Typed, never AI-drawn. A full 1080x1920 frame with a title and ranked rows; rows can be
hidden ("?"), shown, gold (the #1) or hot (the row the joke is about). Render one board per
reveal step and use each as a `still` shot (push/punch moves keep the picture band moving,
which the vstudio "picture band moves" QA gate needs; a flat color shot fails it).

    python3 social/studio/vstudio/rankboard.py out.jpg --title "U.S. NEWS 2027" --sub "UNDERGRAD BUSINESS" \
        --row "#1|Wharton|Penn|gold" --row "#2|MIT Sloan|MIT" --row "#3|?" --source "U.S. News 2027 · ties share a rank"

Row = "rank|name|detail|style", style in show (default), gold, hot, dim; name "?" = hidden.
"""
import argparse
from PIL import Image, ImageDraw

from tilemap import W, H, BG_TOP, BG_BOT, GREY, GREY_TXT, YEL, DARK, HOT, font


def _bg(d):
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(BG_TOP, BG_BOT)))


def _fit(d, text, size, maxw, path='Inter-Black.otf'):
    while size > 24 and d.textlength(text, font=font(size, path)) > maxw:
        size -= 2
    return font(size, path)


SAFE_TOP, SAFE_BOT = 470, 1190   # under the "Jake is fictional" chip and above the 1250 caption line, with room for a punch-in


def fit(n_rows, sub=True, source=False, top=SAFE_TOP, rh=150):
    """Largest row height (and the top) that keeps the whole board inside the safe band.
    Dec 24 judge C1: a 6-row board at top 450 slid under the chip on every punch-in."""
    top = max(top, SAFE_TOP)
    head = 92 + (66 if sub else 0) + (60 if source else 0)
    while rh > 60 and top + head + n_rows * (rh + max(12, rh // 7)) > SAFE_BOT:
        rh -= 2
    return top, rh


def render(title, sub=None, rows=(), source=None, top=430, out=None, rh=150, safe=True):
    if safe:
        top, rh = fit(len(rows), bool(sub), bool(source), top, rh)
    img = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(img)
    _bg(d)
    y = top
    d.text((W / 2, y), title, font=_fit(d, title, 76, 840), fill=(255, 255, 255), anchor='mt')
    y += 92
    if sub:
        d.text((W / 2, y), sub, font=_fit(d, sub, 44, 840, 'Inter-Bold.otf'), fill=GREY_TXT, anchor='mt')
        y += 66
    gap, x0, x1 = max(12, rh // 7), 120, W - 120  # 120 px margin: survives a punch-in zoom without cropping
    big = rh >= 140
    for r in rows:
        rank, name, detail, style = (list(r) + [None, None, None])[:4]
        style = style or 'show'
        hidden = name in (None, '', '?')
        fill = {'gold': YEL, 'hot': HOT, 'dim': (40, 50, 86)}.get(style, GREY) if not hidden else (30, 40, 78)
        ink = DARK if style == 'gold' and not hidden else (255, 255, 255)
        d.rounded_rectangle((x0, y, x1, y + rh), 26, fill=fill)
        d.text((x0 + 40, y + rh / 2), rank, font=font(64 if big else 54), fill=ink, anchor='lm')
        nx = x0 + (230 if big else 190)
        if hidden:
            d.text((nx, y + rh / 2), '?', font=font(72), fill=GREY_TXT, anchor='lm')
        else:
            f = _fit(d, name, 66 if big else 46, x1 - nx - 30)
            if detail:
                d.text((nx, y + (30 if big else 10)), name, font=f, fill=ink, anchor='lt')
                d.text((nx, y + rh - (28 if big else 8)), detail, font=font(34 if big else 26, 'Inter-Bold.otf'),
                       fill=ink if style == 'gold' else (255, 222, 222) if style == 'hot' else GREY_TXT, anchor='lb')
            else:
                d.text((nx, y + rh / 2), name, font=f, fill=ink, anchor='lm')
        y += rh + gap
    if source:
        d.text((W / 2, y + 20), source, font=font(32, 'Inter-Bold.otf'), fill=GREY_TXT, anchor='mt')
    if out:
        img.convert('RGB').save(out, quality=92)
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--title', required=True)
    ap.add_argument('--sub')
    ap.add_argument('--row', action='append', default=[])
    ap.add_argument('--source')
    ap.add_argument('--top', type=int, default=430)
    ap.add_argument('--rh', type=int, default=150, help='row height; 112 fits 5 rows above the 1250 caption line')
    a = ap.parse_args()
    render(a.title, a.sub, [r.split('|') for r in a.row], a.source, a.top, a.out, a.rh)


if __name__ == '__main__':
    main()

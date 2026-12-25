"""Graphics: captions and broadcast cards, drawn with PIL as RGBA 1080x1920 layers.

Every card has a zone: 'top' | 'center' | 'lower'. The compositor moves captions out of the way of
whatever zone is busy, so text never sits on text.
"""
import math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

W, H = 1080, 1920
_D = '/usr/share/fonts/opentype/inter/'
FONT = _D + 'Inter-Black.otf'
FONT_XB = _D + 'Inter-ExtraBold.otf'
FONT_B = _D + 'Inter-Bold.otf'
if not os.path.exists(FONT):  # fallback so the service still runs on a box without Inter
    FONT = FONT_XB = FONT_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
YEL = (255, 212, 0, 255)
WHITE = (255, 255, 255, 255)
UP, DOWN = (40, 200, 90, 255), (235, 50, 60, 255)
NAVY_PANEL = (10, 20, 60)
_fc = {}

# caption y (top of text) per free zone. TikTok/Reels: top ~170 px and bottom ~380 px are covered by app UI.
CAP_Y = {'lower': 1250, 'top': 215}
CAP_MAXW = 820
SHADOW = True     # layout.card_box() turns it off to measure the solid part of a card
FIT_LOG = None    # preflight sets a list here to read the real rendered text sizes


def font(path, size):
    k = (path, int(size))
    if k not in _fc:
        _fc[k] = ImageFont.truetype(path, int(size))
    return _fc[k]


def rgb(c):
    if isinstance(c, str):
        c = c.lstrip('#')
        return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(c[:3])


def pop(age, dur=0.18):
    """overshoot scale-in 0 -> 1.08 -> 1"""
    if age >= dur:
        return 1.0
    x = max(0.0, age) / dur
    return max(0.01, 1 - (1 - x) ** 3 + 0.12 * math.sin(math.pi * x))


def scale_about(img, sc, c):
    if abs(sc - 1) < 1e-3:
        return img
    w2, h2 = max(1, int(W * sc)), max(1, int(H * sc))
    im = img.resize((w2, h2), Image.BICUBIC)
    out = Image.new('RGBA', (W, H))
    out.alpha_composite(im, (int(c[0] - c[0] * sc), int(c[1] - c[1] * sc)))
    return out


def fade(img, a):
    if a >= 1:
        return img
    r, g, b, al = img.split()
    al = al.point(lambda v: int(v * max(0, a)))
    return Image.merge('RGBA', (r, g, b, al))


def panel(img, box, r, fill, outline=None, width=0, shadow=True):
    if shadow and SHADOW:
        sh = Image.new('RGBA', (W, H))
        ImageDraw.Draw(sh).rounded_rectangle((box[0], box[1] + 14, box[2], box[3] + 14), r, fill=(0, 0, 0, 140))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22)))
    ImageDraw.Draw(img).rounded_rectangle(box, r, fill=fill, outline=outline, width=width)


def fit(d, text, path, size, maxw):
    f = font(path, size)
    while d.textlength(text, font=f) > maxw and f.size > 20:
        f = font(path, f.size - 3)
    if FIT_LOG is not None:
        FIT_LOG.append((text, f.size))
    return f


# ---------------------------------------------------------------- captions
def caption(txt, hl, age, y=1250, size=92):
    """Bold white captions, highlight word(s) yellow, quick pop-in."""
    img = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(img)
    f = font(FONT, size)
    words = txt.split(' ')
    # APOLLO Dec 25: the 7 px stroke on both sides ate the space when a long caption shrank its font
    # ("smallercheck", critic C4): every gap is a space + the stroke width.
    gap = lambda f_: d.textlength(' ', font=f_) + 8
    tw = lambda f_: sum(d.textlength(w, font=f_) for w in words) + gap(f_) * (len(words) - 1)
    # safe zone (APOLLO, Dec 10 critic): captions max 820 px wide and nudged 20 px left so they clear the
    # TikTok/Reels right-rail buttons (was 940 px centered = 93% of the width).
    if tw(f) > CAP_MAXW:
        f = font(FONT, int(size * CAP_MAXW / tw(f)))
    x = (W - tw(f)) / 2 - 20
    hls = set(hl if isinstance(hl, (list, tuple, set)) else [hl])
    for w in words:
        d.text((x, y), w, font=f, fill=YEL if w in hls else WHITE, stroke_width=7, stroke_fill=(0, 0, 0, 255))
        x += d.textlength(w, font=f) + gap(f)
    sc = 0.82 + 0.18 * min(1, age / 0.09) if age < 0.09 else 1.0
    return scale_about(img, sc, (W / 2, y + 50))


# ---------------------------------------------------------------- cards
def card_hook(age, lines, zone='lower', note=None, y=None, sizes=None, scale=1.0, **_):
    """Frame-1 hook (also the thumbnail): 1-2 big lines, second one yellow."""
    img = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(img)
    # 'low' (APOLLO, Dec 11): a 1-line hook sits on the table/desk line instead of over the hands (critic C1, Dec 10)
    hgt = 150 + 130 * (len(lines) - 1)
    y0 = {'lower': 1030, 'top': 230, 'low': 1330 - 130 * (len(lines) - 1)}.get(zone, 1030)
    if y is not None:   # explicit top of the box, placed under the chin from a face check (Dec 12 critic C1)
        y0 = int(y)
    if not sizes:
        panel(img, (40, y0, 950, y0 + hgt), 40, (0, 0, 0, 170), shadow=False)
    if sizes:
        sizes = [int(z * scale) for z in sizes]
    if sizes:   # hero-size hook (Dec 13 critic: the number in the hook must be >= 140 px tall)
        hgt = sum(int(z * 1.2) for z in sizes) + 50
        panel(img, (40, y0, 950, y0 + hgt), 40, (0, 0, 0, 170), shadow=False)
        yy = y0 + 25
        for k, (ln, z) in enumerate(zip(lines, sizes)):
            yy += int(z * 0.6)
            d.text((495, yy), ln, font=fit(d, ln, FONT, z, 840), fill=YEL if k else WHITE, anchor='mm',
                   stroke_width=7, stroke_fill=(0, 0, 0, 255))
            yy += int(z * 0.6)
        lines = []
    for k, ln in enumerate(lines):
        f = fit(d, ln, FONT, int((90 if k else 82) * scale), 840)   # 840 + 20 px left: clear of the TikTok right rail (Dec 11)
        d.text((495, y0 + 80 + 130 * k), ln, font=f, fill=YEL if k else WHITE, anchor='mm',
               stroke_width=6, stroke_fill=(0, 0, 0, 255))
    if note:   # small disclosure under the hook, e.g. 'Jake is fictional · AI-generated'
        d.text((495, y0 + hgt + 30), note, font=fit(d, note, FONT_B, 40, 880), fill=(255, 255, 255, 215),
               anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0, 255))
    return img


def card_title(age, lines, source=None, color=NAVY_PANEL, zone='center', y=None, scale=1.0, **_):
    """Big centered title stack: lines = [[text, size, 'yel'|'white'], ...]"""
    img = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(img)
    lines = [[t, int(sz * scale), c] for t, sz, c in lines]
    hgt = sum(int(sz * 1.25) for _, sz, _ in lines) + (90 if source else 40) + 60
    y0 = int(y) if y is not None else 300 if zone == 'center' else 1000
    panel(img, (80, y0, 1000, y0 + hgt), 50, rgb(color) + (238,), outline=WHITE, width=8)
    y = y0 + 50
    for t, sz, col in lines:
        f = fit(d, t, FONT, sz, 840)
        y += int(sz * 0.62)
        d.text((W / 2, y), t, font=f, fill=YEL if col == 'yel' else WHITE, anchor='mm')
        y += int(sz * 0.63)
    if source:
        d.text((W / 2, y0 + hgt - 50), source, font=fit(d, source, FONT_B, 32, 820), fill=(255, 255, 255, 190), anchor='mm')
    return scale_about(img, pop(age, 0.2), (W / 2, y0 + hgt / 2))


def _change_chip(d, img, cx, cy, change, size=54):
    up = change.startswith('+')
    n = change.lstrip('+-')
    txt = ('▲ ' if up else '▼ ') + n + (' spot' if n == '1' else ' spots')
    f = font(FONT, size)
    fw = d.textlength(txt, font=f)
    d.rounded_rectangle((cx - fw / 2 - 30, cy - size * 0.85, cx + fw / 2 + 30, cy + size * 0.85), int(size * 0.85),
                        fill=UP if up else DOWN)
    d.text((cx, cy), txt, font=f, fill=WHITE, anchor='mm')


def card_rank(age, rank, name, color=NAVY_PANEL, change=None, sub=None, source=None, header=None, zone='lower',
              opaque=False, stack=None, stack_n=None, y_shift=0, **_):
    """Rank card. zone='center': full broadcast card. zone='lower': compact lower third (keeps the face clear)."""
    img = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(img)
    col = rgb(color)
    if zone == 'center':
        x0, y0, x1, y1 = 80, 230, 1000, 1010
        panel(img, (x0, y0, x1, y1), 50, col + (245,), outline=WHITE, width=8)
        if header:
            d.text((W / 2, y0 + 70), header, font=font(FONT_XB, 36), fill=(255, 255, 255, 220), anchor='mm')
        d.text((W / 2, y0 + 290), rank, font=font(FONT, 300 if len(rank) <= 4 else 240), fill=YEL, anchor='mm',
               stroke_width=6, stroke_fill=(0, 0, 0, 120))
        d.text((W / 2, y0 + 520), name, font=fit(d, name, FONT, 84, 820), fill=WHITE, anchor='mm')
        if change:
            _change_chip(d, img, W / 2, y0 + 645, change)
        elif sub:
            d.text((W / 2, y0 + 645), sub, font=fit(d, sub, FONT_XB, 46, 820), fill=(255, 255, 255, 235), anchor='mm')
        if source:
            d.text((W / 2, y1 - 40), source, font=font(FONT_B, 30), fill=(255, 255, 255, 190), anchor='mm')
        return scale_about(img, pop(age, 0.2), (W / 2, (y0 + y1) / 2))
    if stack is not None:
        k = int(stack)
        if stack_n:   # top-down in spoken order: row 0 on top, the last row sits on the bottom band
            k = int(stack_n) - 1 - k
        return _rank_row(age, rank, name, rgb(color), k, sub=sub, source=source, opaque=opaque, y_shift=y_shift)
    # lower third: [ RANK | name / change ]  slides up from below
    # x1 940 (was 1020): keeps the card out of TikTok/Reels' right-side button column (critic, Dec 11)
    x0, y0, x1, y1 = 60, 1040 + int(y_shift), 940, 1430 + int(y_shift)   # y_shift: engine face_aware (below the chin)
    slide = (1 - min(1, age / 0.16)) ** 3 * 260
    lay = Image.new('RGBA', (W, H))
    panel(lay, (x0, y0, x1, y1), 44, col + (255 if opaque else 245,), outline=WHITE, width=7)
    dl = ImageDraw.Draw(lay)
    # rank box: a solid darker shade of the card color. (ImageDraw writes alpha, it does not blend, so the old
    # fill=(0,0,0,90) punched a 35%-opaque hole and the scene showed through: critic Dec 10, ATHENA fix Dec 11.)
    dl.rounded_rectangle((x0 + 22, y0 + 22, x0 + 372, y1 - 22), 32,
                         fill=tuple(int(v * 0.62) for v in col) + (255,))
    fr = fit(dl, rank, FONT, 190, 300)
    dl.text((x0 + 197, (y0 + y1) / 2 - 8), rank, font=fr, fill=YEL, anchor='mm', stroke_width=5,
            stroke_fill=(0, 0, 0, 120))
    nx = (x0 + 372 + x1) / 2
    if header:
        dl.text((nx, y0 + 62), header, font=fit(dl, header, FONT_XB, 30, 446), fill=(255, 255, 255, 210), anchor='mm')
    dl.text((nx, y0 + 165), name, font=fit(dl, name, FONT, 76, 436), fill=WHITE, anchor='mm')
    if change:
        _change_chip(dl, lay, nx, y0 + 275, change, 50)
    elif sub:
        dl.text((nx, y0 + 275), sub, font=fit(dl, sub, FONT_XB, 46, 436), fill=(255, 255, 255, 235), anchor='mm')
    if source:
        dl.text((nx, y1 - 42), source, font=fit(dl, source, FONT_B, 32, 450), fill=(255, 255, 255, 205), anchor='mm')
    img.alpha_composite(lay, (0, int(slide)))
    return fade(img, min(1, age / 0.08))


def _rank_row(age, rank, name, col, k, sub=None, source=None, opaque=True, y_shift=0):
    """Stacked compact rank row (ATHENA, Dec 12): `stack: 0, 1, 2` on lower rank cards piles rows upward from the
    bottom band so tied schools end on screen together (row 0 lowest). 200 px tall, clear of the right button column."""
    img = Image.new('RGBA', (W, H))
    x0, x1 = 60, 940
    y1 = 1430 + int(y_shift) - 254 * k
    y0 = y1 - 240   # 240 px rows, rank >= 140 px tall (critic Dec 12: 120 px read small)
    slide = (1 - min(1, age / 0.16)) ** 3 * 200
    lay = Image.new('RGBA', (W, H))
    panel(lay, (x0, y0, x1, y1), 36, col + (255 if opaque else 245,), outline=WHITE, width=6)
    dl = ImageDraw.Draw(lay)
    dl.rounded_rectangle((x0 + 16, y0 + 16, x0 + 300, y1 - 16), 26, fill=tuple(int(v * 0.62) for v in col) + (255,))
    dl.text((x0 + 158, (y0 + y1) / 2 - 4), rank, font=fit(dl, rank, FONT, 160, 260), fill=YEL, anchor='mm',
            stroke_width=4, stroke_fill=(0, 0, 0, 120))
    nx = (x0 + 300 + x1) / 2
    dl.text((nx, y0 + (95 if (sub or source) else 120)), name, font=fit(dl, name, FONT, 80, 510), fill=WHITE, anchor='mm')
    tail = sub or source
    if tail:
        dl.text((nx, y1 - 52), tail, font=fit(dl, tail, FONT_B, 34, 520), fill=(255, 255, 255, 215), anchor='mm')
    img.alpha_composite(lay, (int(slide), 0))
    return fade(img, min(1, age / 0.08))


def card_text(age, lines, color=NAVY_PANEL, outline=WHITE, zone='lower', opaque=False, source=None, y=None, scale=1.0, **_):
    """Generic panel: lines = [[text, size, 'yel'|'white'|'grey'], ...]"""
    if source:   # APOLLO Dec 21: the spec's `source` was swallowed by **_ and never shown (critic A1 "source on screen")
        lines = list(lines) + [[source if source.lower().startswith('source') else 'Source: ' + source, 34, 'grey']]
    lines = [[t, max(34, int(sz * scale)), c] for t, sz, c in lines]
    img = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(img)
    hgt = sum(int(sz * 1.3) for _, sz, _ in lines) + 80
    # 'low' (APOLLO, Dec 11): under a framed site capture (window ends ~1175), captions move to the top zone
    y0 = int(y) if y is not None else {'lower': 1040, 'center': 560, 'top': 240, 'low': 1195, 'under': 1385}[zone]
    # every card in the lower half ends at x 950: the like/comment/share buttons start at about x 960 (Dec 11-12 critics)
    x0, x1 = (110, 950) if zone in ('low', 'under') else (60, 950) if zone == 'lower' else (80, 1000)
    panel(img, (x0, y0, x1, y0 + hgt), 40, rgb(color) + (255 if opaque else 232,), outline=rgb(outline) + (255,),
          width=6)
    y = y0 + 40
    cols = {'yel': YEL, 'white': WHITE, 'grey': (210, 216, 232, 255)}
    for t, sz, c in lines:
        y += int(sz * 0.65)
        d.text(((x0 + x1) / 2, y), t, font=fit(d, t, FONT if sz >= 60 else FONT_XB, sz, x1 - x0 - 80),
               fill=cols.get(c, WHITE), anchor='mm')
        y += int(sz * 0.65)
    return scale_about(img, pop(age, 0.2), ((x0 + x1) / 2, y0 + hgt / 2))


def card_suspense(age, l1, l2, zone='lower', y=None, scale=1.0, **_):
    q = '?' * (1 + int(age / 0.4) % 3)
    return card_text(age, [[l1, 70, 'white'], [l2 + ' ' + q, 110, 'yel']], outline=YEL, zone=zone, y=y, scale=scale)


CTA_STEP = 0.45     # a line with no spoken anchor lands this long after the one before it
CTA_PULSE = 1.1     # once every line is in, the site line beats every 1.1 s so the end card is never a still frame


def cta_times(line_at=None):
    """When each of the 3 end-card lines lands. A spec with 1-2 lines still gets the default last line."""
    at = list(line_at or [0.0])[:3]
    while len(at) < 3:
        at.append(at[-1] + CTA_STEP)
    return at


def cta_state(age, line_at=None):
    """Which drawing of the end card to use at this age: a hashable key, equal while nothing on it moves."""
    at = cta_times(line_at)
    for t in at:
        if 0 <= age - t < 0.2:
            return ('in', round(age * 30))
    shown = sum(age >= t for t in at)
    if shown == len(at):
        ph = (age - max(at)) % CTA_PULSE
        if ph < 0.3:
            return ('beat', round(ph * 30))
    return ('hold', shown)


def card_cta(age, url='mnaprep.com/play', l1='Prep before it counts.', l3='Level 1 · 5 min · free to start', lines=None,
             line_at=None, **_):
    """End card. Each line pops in when the voice says it (`line_at`, seconds after the card starts, set by the
    engine), then the site line beats. The old card showed all three lines at once and sat still for 2-3 s, which
    critics docked as a frozen end card (E1) on Dec 11, 13, 15 and 16."""
    # spec 'lines' wins: [l1], [l1, url] or [l1, url, l3]. (ATHENA, Dec 10: lines were ignored and the old default
    # 'Get the job first.' printed a job promise, which the truth rules ban.)
    if lines:
        lines = [x[0] if isinstance(x, (list, tuple)) else x for x in lines]
        l1 = lines[0]
        url = lines[1] if len(lines) > 1 else url
        l3 = lines[2] if len(lines) > 2 else l3
    at = cta_times(line_at)
    img = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(img)
    x0, x1 = 70, 950
    cx = (x0 + x1) / 2
    panel(img, (x0, 1055, x1, 1420), 50, (12, 16, 32, 240))    # 365 px tall (was 440): Jake's face stays clear
    settled = age - max(at)
    beat = 0.0
    if settled >= 0.2:
        ph = settled % CTA_PULSE
        beat = 0.06 * math.sin(math.pi * ph / 0.3) if ph < 0.3 else 0.0
    rows = [(l1, FONT, 66, 1125, WHITE), (url, FONT, 104, 1238, YEL), (l3, FONT_B, 44, 1348, (200, 205, 220, 255))]
    for k, (t, path, size, y, col) in enumerate(rows):
        a = age - at[k]
        if a < 0 or not t:
            continue
        f = fit(d, t, path, size, x1 - x0 - 60)
        sc = pop(a, 0.2) * (1 + (beat if k == 1 else 0))
        if abs(sc - 1) > 1e-3:
            f = font(path, max(8, int(f.size * sc)))
        d.text((cx, y), t, font=f, fill=col, anchor='mm')
    return scale_about(img, pop(age, 0.2), (cx, 1238))


def card_doc(age, name, latin='', place='', zone='lower', **_):
    """Nature-documentary species caption (lower left): bold name, italic-style latin line, thin rule; fades in."""
    img = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(img)
    a = int(255 * min(1.0, age / 0.35))
    x, y = 70, {'lower': 1180, 'low': 1390}.get(zone, 300)
    # soft dark scrim under the text (Dec 10: on a busy subway close-up the bare text sat on Jake's mouth/suit)
    g = np.zeros((H, W), np.float32); y0, y1 = max(0, y - 120), min(H, y + 300)
    ramp = np.clip(np.minimum(np.arange(y0, y1) - y0, y1 - np.arange(y0, y1)) / 110.0, 0, 1)
    g[y0:y1, :] = (ramp * 0.55 * a)[:, None]
    img.putalpha(Image.fromarray(g.astype(np.uint8)))
    d = ImageDraw.Draw(img)
    sh = (0, 0, 0, int(a * 0.75))
    fn = fit(d, name, FONT, 64, W - 2 * x)          # Dec 10: "EP. 2: THE WEEKEND MIGRATION" ran off the right edge
    for dx, dy in ((3, 3), (2, 2)):
        d.text((x + dx, y + dy), name, font=fn, fill=sh)
    d.text((x, y), name, font=fn, fill=(255, 255, 255, a))
    w = d.textlength(name, font=fn)
    d.rectangle((x, y + 86, x + min(w, 760) * min(1.0, age / 0.5), y + 90), fill=(255, 212, 0, a))
    if latin:
        d.text((x + 2, y + 104), latin, font=font(FONT_B, 42), fill=(0, 0, 0, int(a * 0.7)))
        d.text((x, y + 102), latin, font=font(FONT_B, 42), fill=(235, 235, 235, a))
    if place:
        d.text((x, y + 160), place, font=font(FONT_B, 32), fill=(200, 205, 220, a))
    return img


CARDS = {'hook': card_hook, 'doc': card_doc, 'title': card_title, 'rank': card_rank, 'text': card_text,
         'suspense': card_suspense, 'cta': card_cta}

def card_notif(age, app='Messages', who='Maya', msg='', zone='top', **_):
    """Phone lock-screen notification banner (Dec 12, Ep 4: a generated phone screen can't show who is texting;
    the banner makes the sender and the message read in 1 s). Slides down from the top, iOS-style frosted panel."""
    img = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(img)
    slide = min(1.0, max(0.0, age) / 0.28)
    y0 = int({'top': 230, 'center': 760, 'lower': 1040}[zone] - (1 - slide) ** 2 * 260)
    x0, x1, hgt = 60, W - 60, 230
    panel(img, (x0, y0, x1, y0 + hgt), 46, (245, 245, 250, int(240 * slide)))
    # app icon: green rounded square with a white speech bubble
    ix, iy = x0 + 36, y0 + 36
    d.rounded_rectangle((ix, iy, ix + 64, iy + 64), 16, fill=(52, 199, 89, int(255 * slide)))
    d.ellipse((ix + 12, iy + 14, ix + 52, iy + 46), fill=(255, 255, 255, int(255 * slide)))
    d.polygon([(ix + 18, iy + 40), (ix + 14, iy + 54), (ix + 30, iy + 44)], fill=(255, 255, 255, int(255 * slide)))
    a = int(255 * slide)
    d.text((ix + 84, iy + 32), app.upper(), font=font(FONT_B, 30), fill=(110, 110, 118, a), anchor='lm')
    d.text((x1 - 40, iy + 32), 'now', font=font(FONT_B, 30), fill=(110, 110, 118, a), anchor='rm')
    name, heart = (who.replace('♥', '').strip(), '♥' in who)
    fn = fit(d, name, FONT, 50, x1 - x0 - 140)
    d.text((x0 + 36, y0 + 132), name, font=fn, fill=(15, 15, 20, a), anchor='lm')
    if heart:  # Inter has no heart glyph: DejaVu's, in red
        hx = x0 + 36 + d.textlength(name, font=fn) + 16
        d.text((hx, y0 + 134), '♥', font=font('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 46),
               fill=(255, 45, 85, a), anchor='lm')
    d.text((x0 + 36, y0 + 190), msg, font=fit(d, msg, FONT_B, 44, x1 - x0 - 80), fill=(40, 40, 48, a), anchor='lm')
    return img

ZONE_DEFAULT = {'hook': 'lower', 'doc': 'lower', 'title': 'center', 'rank': 'lower', 'text': 'lower', 'suspense': 'lower',
                'cta': 'lower', 'notif': 'top'}
CARDS['notif'] = card_notif

#!/usr/bin/env python3
"""Jake: "Quick question" (Dec 7, 2026). Composites shots + captions + cards, mixes audio. Run after shots.sh.
python3 build.py [--preview]   -> out/jake-quickq.mp4"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FONT = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
FONT_B = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
FONT_XB = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
YEL = (255, 212, 0, 255)
os.makedirs('out', exist_ok=True)

ORDER = ['s1', 's2', 's3', 's4', 's5', 's6', 's7', 's8', 's9', 's10', 's11', 's12a', 's12b']


def nframes(p):
    return int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-show_entries', 'stream=nb_read_frames',
                               '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip().split(',')[0])


counts = [nframes(f'shots/{s}.mp4') for s in ORDER]
starts = np.cumsum([0] + counts[:-1]) / FPS
T0 = 0.0
TOTAL = sum(counts)
cuts = list(starts[1:])
print('shots', dict(zip(ORDER, [round(c / FPS, 2) for c in counts])), 'total', TOTAL / FPS)

ww = json.load(open('words_whisper.json'))
t = lambda i: ww[i][1] + T0      # word start, absolute
te = lambda i: ww[i][2] + T0     # word end, absolute

# captions: (text, first word idx, last word idx, highlight token)
CAP = [("The Big East", 0, 2, "Big"), ("is a basketball", 3, 5, "basketball"), ("conference.", 6, 6, "conference."),
       ("But how good", 7, 9, "good"), ("are its", 10, 11, "are"), ("business schools?", 12, 13, "business"),
       ("Here\u2019s the new", 14, 16, "new"), ("U.S. News ranking.", 17, 20, "ranking."),
       ("St. John\u2019s fell", 21, 23, "fell"), ("20 spots", 24, 25, "20"), ("to 129.", 26, 27, "129."),
       ("Ouch.", 28, 28, "Ouch."), ("Seton Hall,", 29, 30, "Seton"), ("116.", 31, 31, "116."),
       ("Marquette and DePaul", 32, 34, "DePaul"), ("tied at 101.", 35, 37, "101."),
       ("Creighton climbs", 38, 39, "climbs"), ("5 spots", 40, 41, "5"), ("to 83.", 42, 43, "83."),
       ("Villanova and UConn?", 44, 46, "UConn?"), ("Tied at 58.", 47, 49, "58."),
       ("Rivals on the court.", 50, 53, "Rivals"), ("Twins in the", 54, 56, "Twins"), ("rankings.", 57, 57, "rankings."),
       ("And number one", 58, 60, "one"), ("in the Big East...", 61, 64, "East..."), ("Georgetown!", 65, 65, "Georgetown!"),
       ("15th in the", 66, 68, "15th"), ("whole country.", 69, 70, "country."),
       ("Is your school", 71, 73, "school"), ("on the list?", 74, 76, "list?"), ("Comment below.", 77, 78, "Comment"),
       ("And prep for", 79, 81, "prep"), ("your interviews", 82, 83, "interviews"), ("at mnaprep.com", 84, 86, "mnaprep.com")]
caps = []
for k, (txt, a, b, hl) in enumerate(CAP):
    s = t(a)
    e = t(CAP[k + 1][1]) if k + 1 < len(CAP) else TOTAL / FPS
    e = min(e, te(b) + 0.9)
    caps.append((s, e, txt, hl))

_fc = {}


def font(path, size):
    if (path, size) not in _fc:
        _fc[(path, size)] = ImageFont.truetype(path, size)
    return _fc[(path, size)]


def text_w(d, s, f):
    return d.textlength(s, font=f)


def caption_layer(txt, hl, age):
    """Bold captions, one yellow word, pop-in. Centered at y=1290 (clear of TikTok/Reels bottom UI)."""
    f = font(FONT, 92)
    img = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(img)
    words = txt.split(' ')
    space = text_w(d, ' ', f)
    total = sum(text_w(d, w_, f) for w_ in words) + space * (len(words) - 1)
    if total > 920:
        f = font(FONT, int(92 * 920 / total))
        space = text_w(d, ' ', f)
        total = sum(text_w(d, w_, f) for w_ in words) + space * (len(words) - 1)
    x = (W - total) / 2
    y = CAP_Y
    for w_ in words:
        col = YEL if w_ == hl else (255, 255, 255, 255)
        d.text((x, y), w_, font=f, fill=col, stroke_width=9, stroke_fill=(0, 0, 0, 255))
        x += text_w(d, w_, f) + space
    sc = 0.82 + 0.18 * min(1, age / 0.09) if age < 0.09 else 1.0
    if sc < 1:
        img = scale_about(img, sc, (W / 2, CAP_Y + 50))
    return img


def scale_about(img, sc, c):
    w2, h2 = int(W * sc), int(H * sc)
    im = img.resize((w2, h2), Image.BICUBIC)
    out = Image.new('RGBA', (W, H))
    out.alpha_composite(im, (int(c[0] - c[0] * sc), int(c[1] - c[1] * sc)))
    return out


def rounded(d, box, r, fill, outline=None, width=0):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)


def pop(age, dur=0.18):
    """overshoot scale-in 0->1.08->1"""
    if age >= dur:
        return 1.0
    x = age / dur
    return max(0.01, 1 - (1 - x) ** 3 + 0.12 * math.sin(math.pi * x))


def card_notification(age):
    img = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 70, 110, 1010, 330
    sh = Image.new('RGBA', (W, H)); ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 10, x1, y1 + 10), 44, fill=(0, 0, 0, 120))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    rounded(d, (x0, y0, x1, y1), 44, (248, 248, 250, 245))
    rounded(d, (x0 + 34, y0 + 40, x0 + 134, y0 + 140), 26, (52, 120, 246, 255))
    d.text((x0 + 84, y0 + 90), 'VP', font=font(FONT, 40), fill=(255, 255, 255, 255), anchor='mm')
    d.text((x0 + 162, y0 + 42), 'VP, Deal Team', font=font(FONT_XB, 44), fill=(20, 20, 24, 255))
    d.text((x1 - 40, y0 + 46), 'now', font=font(FONT_B, 34), fill=(130, 130, 138, 255), anchor='ra')
    d.text((x0 + 162, y0 + 106), 'Quick question?', font=font(FONT_B, 52), fill=(20, 20, 24, 255))
    # slide down from top
    off = int(-260 * (1 - min(1, age / 0.22)) ** 3)
    out = Image.new('RGBA', (W, H)); out.alpha_composite(img, (0, off))
    return out


def chip(txt, y, bg, fg, age):
    img = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(img)
    f = font(FONT, 70)
    tw = text_w(d, txt, f)
    x0 = (W - tw) / 2 - 44
    rounded(d, (x0, y, x0 + tw + 88, y + 118), 30, bg)
    d.text((W / 2, y + 59), txt, font=f, fill=fg, anchor='mm')
    return scale_about(img, pop(age), (W / 2, y + 59))


def stamp(txt, age):
    img = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(img)
    f = font(FONT, 112)
    tw = text_w(d, txt, f)
    cx, cy = W / 2, 1095
    d.rounded_rectangle((cx - tw / 2 - 34, cy - 82, cx + tw / 2 + 34, cy + 82), 24, outline=(230, 30, 40, 255), width=16,
                        fill=(255, 255, 255, 40))
    d.text((cx, cy), txt, font=f, fill=(230, 30, 40, 255), anchor='mm')
    img = img.rotate(-11, resample=Image.BICUBIC, center=(cx, cy))
    sc = 1.0 if age > 0.12 else 1.35 - 0.35 * (age / 0.12)   # slam down
    return scale_about(img, sc, (cx, cy))


def spinner(age):
    img = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(img)
    cx, cy, r = W / 2, 640, 95
    d.ellipse((cx - r - 26, cy - r - 26, cx + r + 26, cy + r + 26), fill=(0, 0, 0, 110))
    a0 = (age * 360 * 1.3) % 360
    d.arc((cx - r, cy - r, cx + r, cy + r), a0, a0 + 290, fill=(255, 255, 255, 240), width=22)
    return scale_about(img, pop(age, 0.15), (cx, cy))


def reply_bubble(age):
    img = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 70, 170, 1010, 460
    sh = Image.new('RGBA', (W, H)); ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 10, x1, y1 + 10), 44, fill=(0, 0, 0, 120))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    rounded(d, (x0, y0, x1, y1), 44, (248, 248, 250, 245))
    rounded(d, (x0 + 34, y0 + 40, x0 + 134, y0 + 140), 26, (52, 120, 246, 255))
    d.text((x0 + 84, y0 + 90), 'VP', font=font(FONT, 40), fill=(255, 255, 255, 255), anchor='mm')
    d.text((x0 + 162, y0 + 42), 'VP, Deal Team', font=font(FONT_XB, 44), fill=(20, 20, 24, 255))
    d.text((x1 - 40, y0 + 46), 'Mon 8:02 AM', font=font(FONT_B, 32), fill=(130, 130, 138, 255), anchor='ra')
    d.text((x0 + 162, y0 + 106), 'Thanks!' + (' Turns out we' if age >= T_TURNS else ''), font=font(FONT_B, 50), fill=(20, 20, 24, 255))
    if age >= T_TURNS:
        d.text((x0 + 162, y0 + 172), 'don’t need it anymore.', font=font(FONT_B, 50), fill=(20, 20, 24, 255))
    off = int(-300 * (1 - min(1, age / 0.22)) ** 3)
    out = Image.new('RGBA', (W, H)); out.alpha_composite(img, (0, off))
    return out


def hook(age):
    """Frame-1 hook: big, lit, readable as a thumbnail."""
    img = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(img)
    l1, l2 = 'Guess the 2 scariest', 'words in banking'
    f1, f2 = font(FONT, 92), font(FONT, 100)
    rounded(d, (60, 250, 1020, 560), 40, (0, 0, 0, 150))
    d.text((W / 2, 340), l1, font=f1, fill=(255, 255, 255, 255), anchor='mm', stroke_width=6, stroke_fill=(0, 0, 0, 255))
    d.text((W / 2, 468), l2, font=f2, fill=YEL, anchor='mm', stroke_width=7, stroke_fill=(0, 0, 0, 255))
    return img


def cta(age):
    img = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(img)
    rounded(d, (90, 990, 990, 1430), 50, (12, 16, 32, 232))
    d.text((W / 2, 1090), 'Get the job first.', font=font(FONT, 74), fill=(255, 255, 255, 255), anchor='mm')
    d.text((W / 2, 1225), 'mnaprep.com', font=font(FONT, 112), fill=YEL, anchor='mm')
    d.text((W / 2, 1350), 'Interview practice · free to start', font=font(FONT_B, 46), fill=(200, 205, 220, 255), anchor='mm')
    return scale_about(img, pop(age, 0.2), (W / 2, 1210))


SRC = 'U.S. News 2027 via Poets&Quants, Sept 2026'


def rank_card(rank, name, color, change, age, sub=None, accent=(255, 212, 0, 255)):
    """Broadcast-style rank card: huge rank number in school color panel."""
    img = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 80, 230, 1000, 1010
    sh = Image.new('RGBA', (W, H)); ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 14, x1, y1 + 14), 50, fill=(0, 0, 0, 140))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22)))
    rounded(d, (x0, y0, x1, y1), 50, color + (245,), outline=(255, 255, 255, 255), width=8)
    d.text((W / 2, y0 + 70), 'U.S. NEWS 2027 \u00b7 UNDERGRAD BUSINESS', font=font(FONT_XB, 36), fill=(255, 255, 255, 220), anchor='mm')
    d.text((W / 2, y0 + 290), rank, font=font(FONT, 300 if len(rank) <= 4 else 240), fill=accent, anchor='mm',
           stroke_width=6, stroke_fill=(0, 0, 0, 120))
    f = font(FONT, 84)
    while d.textlength(name, font=f) > 820:
        f = font(FONT, f.size - 4)
    d.text((W / 2, y0 + 520), name, font=f, fill=(255, 255, 255, 255), anchor='mm')
    if change:
        up = change.startswith('+')
        col = (40, 200, 90, 255) if up else (235, 50, 60, 255)
        txt = ('\u25b2 ' if up else '\u25bc ') + change.lstrip('+-') + (' spots' if change.lstrip('+-') != '0' else '')
        fw = d.textlength(txt, font=font(FONT, 56))
        rounded(d, (W / 2 - fw / 2 - 34, y0 + 600, W / 2 + fw / 2 + 34, y0 + 690), 45, col)
        d.text((W / 2, y0 + 645), txt, font=font(FONT, 56), fill=(255, 255, 255, 255), anchor='mm')
    if sub:
        d.text((W / 2, y0 + 645), sub, font=font(FONT_XB, 46), fill=(255, 255, 255, 235), anchor='mm')
    d.text((W / 2, y1 - 40), SRC, font=font(FONT_B, 30), fill=(255, 255, 255, 190), anchor='mm')
    return scale_about(img, pop(age, 0.2), (W / 2, (y0 + y1) / 2))


def title_card(age):
    img = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(img)
    rounded(d, (80, 300, 1000, 900), 50, (10, 20, 60, 235), outline=(255, 255, 255, 255), width=8)
    d.text((W / 2, 420), 'BIG EAST', font=font(FONT, 150), fill=(255, 212, 0, 255), anchor='mm')
    d.text((W / 2, 560), 'BUSINESS SCHOOLS', font=font(FONT, 86), fill=(255, 255, 255, 255), anchor='mm')
    d.text((W / 2, 680), 'RANKED', font=font(FONT, 120), fill=(255, 255, 255, 255), anchor='mm')
    d.text((W / 2, 840), SRC, font=font(FONT_B, 32), fill=(255, 255, 255, 190), anchor='mm')
    return scale_about(img, pop(age, 0.2), (W / 2, 600))


def suspense(age):
    img = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(img)
    rounded(d, (80, 330, 1000, 860), 50, (10, 20, 60, 235), outline=(255, 212, 0, 255), width=8)
    d.text((W / 2, 480), '#1 IN THE', font=font(FONT, 96), fill=(255, 255, 255, 255), anchor='mm')
    d.text((W / 2, 610), 'BIG EAST', font=font(FONT, 130), fill=(255, 212, 0, 255), anchor='mm')
    q = '?' * (1 + int(age / 0.5) % 3)
    d.text((W / 2, 760), q, font=font(FONT, 110), fill=(255, 255, 255, 255), anchor='mm')
    return img


def hook(age):
    img = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(img)
    rounded(d, (50, 230, 1030, 560), 40, (0, 0, 0, 160))
    d.text((W / 2, 320), 'Only 1 Big East school', font=font(FONT, 80), fill=(255, 255, 255, 255), anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0, 255))
    d.text((W / 2, 455), 'is top 50 in business', font=font(FONT, 86), fill=YEL, anchor='mm', stroke_width=6, stroke_fill=(0, 0, 0, 255))
    return img


def not_listed(age):
    img = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(img)
    rounded(d, (80, 300, 1000, 640), 40, (10, 20, 60, 230), outline=(255, 255, 255, 255), width=6)
    d.text((W / 2, 380), 'Not in the top 129:', font=font(FONT_XB, 54), fill=(255, 255, 255, 255), anchor='mm')
    d.text((W / 2, 470), 'Butler \u00b7 Providence \u00b7 Xavier', font=font(FONT, 62), fill=(255, 212, 0, 255), anchor='mm')
    d.text((W / 2, 575), 'Your school? Comment below \U0001F447'.replace('\U0001F447', ''), font=font(FONT_B, 44), fill=(220, 226, 240, 255), anchor='mm')
    return scale_about(img, pop(age, 0.2), (W / 2, 470))


NAVY = (4, 30, 66); RED = (186, 12, 47)
EVENTS = [  # (start, end, fn)
    (0.0, 2.9, hook),
    (cuts[0], cuts[1], title_card),
    (t(23), cuts[2], lambda a: rank_card('#129', "St. John\u2019s", RED, '-20', a)),
    (cuts[3], cuts[4], lambda a: rank_card('#116', 'Seton Hall', (0, 68, 136), '-7', a)),
    (cuts[4], cuts[5], lambda a: rank_card('T-101', 'Marquette & DePaul', (0, 51, 102), None, a, sub='Marquette \u25b28 \u00b7 DePaul \u25bc13')),
    (cuts[5], cuts[6], lambda a: rank_card('#83', 'Creighton', (0, 92, 169), '+5', a)),
    (cuts[6], cuts[7], lambda a: rank_card('T-58', 'Villanova & UConn', (0, 32, 91), None, a, sub='both \u25bc7')),
    (cuts[8], cuts[9], suspense),
    (cuts[9] + 0.05, cuts[10], lambda a: rank_card('#15', 'Georgetown', NAVY, None, a, sub='#15 in the whole U.S.')),
    (cuts[11], TOTAL / FPS - 1.5, not_listed),
    (TOTAL / FPS - 1.5, TOTAL / FPS + 1, cta),
]

SPECIAL_Y = {}


def cap_y(sec):
    k = int(np.searchsorted(starts, sec, side='right')) - 1
    return SPECIAL_Y.get(ORDER[k], 1250)


def overlay_at(sec):
    layer = Image.new('RGBA', (W, H))
    for s, e, fn in EVENTS:
        if s <= sec < e:
            layer.alpha_composite(fn(sec - s))
    cta_on = sec >= TOTAL / FPS - 1.5
    for s, e, txt, hl in caps:
        if s <= sec < e and not cta_on:
            global CAP_Y
            CAP_Y = cap_y(sec)
            layer.alpha_composite(caption_layer(txt, hl, sec - s))
    return layer


POSTER_MASK = Image.new('L', (W, H), 0)
ImageDraw.Draw(POSTER_MASK).rectangle((560, 0, W, 600), fill=255)
POSTER_MASK = POSTER_MASK.filter(ImageFilter.GaussianBlur(40))


def render_video(preview=False):
    lst = 'out/concat.txt'
    open(lst, 'w').write(''.join(f"file '../shots/{s}.mp4'\n" for s in ORDER))
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-f', 'rawvideo',
                            '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                            '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p',
                            'out/video_noaudio.mp4'], stdin=subprocess.PIPE)
    i = 0
    cache = {}
    while True:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        sec = i / FPS
        fr = Image.frombuffer('RGB', (W, H), buf).convert('RGBA')
        # flash-white 2 frames on each cut (punchy)
        ov = overlay_at(sec)
        fr.alpha_composite(ov)
        enc.stdin.write(fr.convert('RGB').tobytes())
        i += 1
    enc.stdin.close(); enc.wait()
    print('frames', i)


def mix_audio():
    D = TOTAL / FPS
    sfx = [('sfx/whoosh.mp3', c - 0.12, 0.5) for c in cuts]
    sfx += [('sfx/scratch.mp3', te(27) + 0.05, 0.8),        # "129." -> record scratch
            ('sfx/ooh.mp3', te(28) + 0.05, 0.6),            # Ouch
            ('sfx/rimshot.mp3', te(57) + 0.05, 0.85),       # twins in the rankings
            ('sfx/enter.mp3', t(65) - 0.02, 0.9),           # Georgetown reveal impact
            ('sfx/buzz.mp3', 0.0, 0.0)]
    inputs = ['-i', 'vo_final.wav', '-stream_loop', '-1', '-i', 'music.mp3']
    filt = [f'[0:a]adelay={int(T0 * 1000)}|{int(T0 * 1000)},apad,atrim=0:{D},volume=1.0,asplit=2[vo][sc]',
            f'[1:a]atrim=0:{D},volume=0.32,afade=t=out:st={D - 1.2}:d=1.2[mus]',
            '[mus][sc]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=350[duck]']
    labels = ['[vo]', '[duck]']
    for k, (f, at, g) in enumerate(sfx):
        inputs += ['-i', f]
        n = k + 2
        filt.append(f'[{n}:a]volume={g},adelay={int(max(0, at) * 1000)}|{int(max(0, at) * 1000)},apad,atrim=0:{D}[s{k}]')
        labels.append(f'[s{k}]')
    filt.append(''.join(labels) + f'amix=inputs={len(labels)}:normalize=0:dropout_transition=0,'
                f'loudnorm=I=-14:TP=-1.5:LRA=9,atrim=0:{D}[out]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(filt), '-map', '[out]',
                    '-ar', '48000', '-ac', '2', 'out/mix.wav'], check=True)


def boost_thanks():
    import soundfile as sf
    x, sr = sf.read('vo_tight.wav')
    a, b = int((ww[63][1] - 0.06) * sr), int((ww[63][2] + 0.08) * sr)
    g = np.ones(len(x)); ramp = int(0.03 * sr)
    g[a:b] = 10 ** (4 / 20)
    g[a - ramp:a] = np.linspace(1, 10 ** (4 / 20), ramp); g[b:b + ramp] = np.linspace(10 ** (4 / 20), 1, ramp)
    sf.write('vo_final.wav', x * g, sr)


if __name__ == '__main__':
    import shutil; shutil.copy('vo_tight.wav', 'vo_final.wav')
    if '--audio' not in sys.argv:
        render_video()
    mix_audio()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'out/video_noaudio.mp4', '-i', 'out/mix.wav', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', 'out/jake-quickq.mp4'], check=True)
    print('done out/jake-quickq.mp4')

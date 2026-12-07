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

ORDER = ['teaser', 'sh1a', 'sh1b', 'sh2', 'sh3', 'sh4', 'sh5a', 'sh5b', 'sh5c', 'sh6', 'sh7', 'sh7b', 'sh9', 'sh10']


def nframes(p):
    return int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-show_entries', 'stream=nb_read_frames',
                               '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip().split(',')[0])


counts = [nframes(f'shots/{s}.mp4') for s in ORDER]
starts = np.cumsum([0] + counts[:-1]) / FPS
T0 = counts[0] / FPS
TOTAL = sum(counts)
cuts = list(starts[1:])
print('shots', dict(zip(ORDER, [round(c / FPS, 2) for c in counts])), 'total', TOTAL / FPS)

ww = json.load(open('words_whisper.json'))
t = lambda i: ww[i][1] + T0      # word start, absolute
te = lambda i: ww[i][2] + T0     # word end, absolute

# captions: (text, first word idx, last word idx, highlight token)
CAP = [("Friday.", 0, 0, "Friday."), ("11:58 PM.", 1, 4, "11:58"), ("Jake finally", 5, 6, "finally"),
       ("closes his laptop.", 7, 9, "laptop."), ("Then his phone", 10, 12, "phone"), ("buzzes.", 13, 13, "buzzes."),
       ("Two words", 14, 15, "Two"), ("from his VP:", 16, 18, "VP:"), ("“Quick question?”", 19, 20, "question?”"),
       ("There is no", 21, 23, "no"), ("such thing as", 24, 26, "thing"), ("a quick question.", 27, 29, "quick"),
       ("The quick question", 30, 32, "question"), ("is a 40-page", 33, 36, "40-page"), ("pitch deck.", 37, 38, "deck."),
       ("Due Monday", 39, 40, "Monday"), ("at 8.", 41, 42, "8."), ("Weekend plans?", 43, 44, "Weekend"),
       ("Canceled.", 45, 45, "Canceled."), ("Dinner?", 46, 46, "Dinner?"), ("An energy drink.", 47, 49, "energy"),
       ("Sleep?", 50, 50, "Sleep?"), ("Buffering...", 51, 51, "Buffering..."), ("Monday,", 52, 52, "Monday,"),
       ("7:59 AM.", 53, 56, "7:59"), ("Jake hits send.", 57, 59, "send."), ("The VP replies:", 60, 62, "replies:"),
       ("“Thanks!", 63, 63, "“Thanks!"), ("Turns out we", 64, 66, "Turns"), ("don’t need it", 67, 69, "need"),
       ("anymore.”", 70, 70, "anymore.”"), ("Jake is fictional.", 71, 73, "fictional."), ("The pain is", 74, 76, "pain"),
       ("very real.", 77, 78, "real."), ("Get the job", 79, 81, "job"), ("first.", 82, 82, "first."),
       ("Practice at", 83, 84, "Practice"), ("mnaprep.com", 85, 86, "mnaprep.com")]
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


T_TURNS = t(64) - t(63)

EVENTS = [  # (start, end, fn)
    (0.0, 3.0, hook),
    (t(18), cuts[3], card_notification),                 # VP text arrives -> until shot 3
    (t(35), cuts[5], lambda a: chip('40 PAGES', 300, (255, 255, 255, 240), (20, 20, 24, 255), a)),
    (t(39), cuts[5], lambda a: chip('DUE MON 8:00 AM', 440, (230, 30, 40, 245), (255, 255, 255, 255), a)),
    (t(45), cuts[6], lambda a: stamp('CANCELED', a)),
    (t(51), cuts[8], spinner),
    (t(63), cuts[11], reply_bubble),
    (TOTAL / FPS - 1.5, TOTAL / FPS + 1, cta),
]


CAP_Y = 1250
SPECIAL_Y = {'sh2': 1335, 'sh3': 1335, 'sh7': 1130, 'sh5b': 1060, 'sh5c': 300}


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
        if cuts[10] <= sec < cuts[11]:
            # AI posters in the melt shots carry garbled fake text: soften that corner like a depth-of-field blur
            fr = Image.composite(fr.filter(ImageFilter.GaussianBlur(14)), fr, POSTER_MASK)
        # flash-white 2 frames on each cut (punchy)
        ov = overlay_at(sec)
        fr.alpha_composite(ov)
        enc.stdin.write(fr.convert('RGB').tobytes())
        i += 1
    enc.stdin.close(); enc.wait()
    print('frames', i)


def mix_audio():
    D = TOTAL / FPS
    sfx = [('sfx/whoosh.mp3', c - 0.12, 0.55) for c in cuts if c not in (cuts[10],)]   # whoosh on cuts (not into the melt clip)
    sfx += [('sfx/buzz.mp3', 0.05, 0.8),                       # teaser: phone buzz on the hook
            ('sfx/buzz.mp3', t(10) - 0.1, 0.9), ('sfx/buzz.mp3', t(18) - 0.25, 0.7),
            ('sfx/scratch.mp3', te(20) + 0.08, 0.9),
            ('sfx/rimshot.mp3', te(51) + 0.05, 0.85),
            ('sfx/enter.mp3', t(59) + 0.05, 0.95),
            ('sfx/slide.mp3', cuts[10] + 0.3, 0.85),
            ('sfx/ooh.mp3', te(70) + 0.15, 0.8)]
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
    boost_thanks()
    if '--audio' not in sys.argv:
        render_video()
    mix_audio()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'out/video_noaudio.mp4', '-i', 'out/mix.wav', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', 'out/jake-quickq.mp4'], check=True)
    print('done out/jake-quickq.mp4')

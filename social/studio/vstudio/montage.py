#!/usr/bin/env python3
"""montage: voice-less "what it must feel like..." reels. Clips cut to the beat, one typed caption on top, music,
seamless loop back to the first shot. The talking-video engine (engine.py) is built around a voice clock; this is
the no-voice mode.

  python3 social/studio/vstudio/montage.py spec.json

spec.json:
{
  "out": "out/nyc.mp4", "fps": 24,
  "caption": "what it must feel like being a first-year IB analyst in NYC",
  "music": "music.mp3", "music_start": 0.0, "bpm": 92,
  "clips": [ {"src": "a.mp4", "beats": 3, "in": 0.2}, ... ],     # length in beats (or "dur" in seconds)
  "loop": true                                                    # end on shot 1's opening frames
}
Rules baked in (from Bekir + the reference reel): hard cuts on the beat, 1.2-2 s per shot, caption types on in the
first 1 s and stays in the top safe zone, no voice, loudness -14 LUFS.
"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gfx

W, H = 1080, 1920


def caption_layer(text, n_chars):
    """TikTok-style caption: white rounded box, black bold text, centred in the top safe zone"""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = gfx.font(gfx.FONT_XB, 58)
    lines = []
    for para in text.split('\n'):          # a '\n' in the caption forces a line break
        cur = ''
        for w_ in para.split():
            t = (cur + ' ' + w_).strip()
            if d.textlength(t, font=f) > W - 200:
                lines.append(cur); cur = w_
            else:
                cur = t
        lines.append(cur)
    # type-on: show n_chars of the full text, but lay out with the final line breaks (no reflow jitter)
    shown, left = [], n_chars
    for ln in lines:
        shown.append(ln[:max(0, left)]); left -= len(ln) + 1
    lh = 74
    boxw = max(d.textlength(ln, font=f) for ln in lines) + 70
    y0 = 250
    x0 = (W - boxw) / 2
    d.rounded_rectangle((x0, y0, x0 + boxw, y0 + lh * len(lines) + 34), 22, fill=(255, 255, 255, 240))
    for i, ln in enumerate(shown):
        tw = d.textlength(lines[i], font=f)
        d.text(((W - tw) / 2, y0 + 16 + i * lh), ln, font=f, fill=(0, 0, 0, 255))
    return im


def main(spec_path):
    sp = json.load(open(spec_path))
    base = os.path.dirname(os.path.abspath(spec_path))
    P = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
    fps = sp.get('fps', 24)
    beat = 60.0 / sp['bpm'] if sp.get('bpm') else None
    out = P(sp['out']); os.makedirs(os.path.dirname(out), exist_ok=True)
    tmpd = out + '.parts'; os.makedirs(tmpd, exist_ok=True)
    clips = list(sp['clips'])
    if sp.get('loop'):
        clips.append(dict(clips[0], beats=None, dur=sp.get('loop_tail', 0.5), loop=True))
    parts, t = [], 0.0
    bounds = []
    for k, c in enumerate(clips):
        dur = c['dur'] if c.get('dur') else c['beats'] * beat
        n = int(round((t + dur) * fps)) - int(round(t * fps))       # frame-exact on the global clock
        o = os.path.join(tmpd, f'{k:02d}.mp4')
        # cover-fit, exact n frames from c['in']; no frame rate tricks (sources are already 24 fps)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(c.get('in', 0)), '-i', P(c['src']), '-an',
                        '-vf', f'scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},fps={fps},'
                               f'tpad=stop_mode=clone:stop_duration=5', '-frames:v', str(n),
                        '-c:v', 'libx264', '-crf', '12', '-pix_fmt', 'yuv420p', o], check=True)
        parts.append(o); bounds.append((t, t + dur)); t += dur
    total = t
    lst = os.path.join(tmpd, 'list.txt')
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    joined = os.path.join(tmpd, 'joined.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', joined], check=True)
    # caption frames: type-on over the first ~1 s, then a static layer (written as a PNG sequence of changes only)
    text = sp['caption']
    type_s = sp.get('type_s', 1.0)
    capd = os.path.join(tmpd, 'cap'); os.makedirs(capd, exist_ok=True)
    nf = int(round(total * fps))
    for i in range(nf):
        tt = i / fps
        # the loop tail repeats shot 1, where the caption is still typing: keep it full there (no flash)
        nch = len(text) if (type_s <= 0 or tt > type_s) else int(len(text) * tt / type_s)
        caption_layer(text, nch).save(os.path.join(capd, f'{i:05d}.png'))
    music = P(sp['music'])
    # film grade (Dec 9): medium-contrast curve + slight saturation + soft vignette. LAION aesthetic on NYC v3:
    # 5.72 -> 5.82 (a teal/orange split-tone measured 5.73, not worth it). Captions stay ungraded (overlay after).
    grade = {'film': 'curves=preset=medium_contrast,eq=saturation=1.08,vignette=PI/6,'}.get(sp.get('grade', 'film'), '')
    vf = f'[0:v]{grade}null[g];[g][1:v]overlay=0:0:format=auto,format=yuv420p[v]'
    fade = sp.get('music_fade', 0.4)
    af = (f'[2:a]atrim=start={sp.get("music_start", 0)},asetpts=PTS-STARTPTS,atrim=0:{total},'
          f'afade=t=in:d=0.05,afade=t=out:st={total - fade}:d={fade},loudnorm=I=-14:TP=-1.5:LRA=11,'
          f'aresample=48000[a]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', joined, '-framerate', str(fps), '-i', os.path.join(capd, '%05d.png'),
                    '-i', music, '-filter_complex', vf + ';' + af, '-map', '[v]', '-map', '[a]',
                    '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-r', str(fps), '-c:a', 'aac', '-b:a', '192k',
                    '-movflags', '+faststart', '-t', f'{total:.3f}', out], check=True)
    rep = dict(out=out, total=round(total, 3), fps=fps, shots=[dict(src=c['src'], t0=round(a, 3), t1=round(b, 3))
                                                                  for c, (a, b) in zip(clips, bounds)])
    json.dump(rep, open(out.replace('.mp4', '.report.json'), 'w'), indent=1)
    print(json.dumps(rep, indent=1))


if __name__ == '__main__':
    main(sys.argv[1])

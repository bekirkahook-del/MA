"""Automatic QA on the finished mp4. Every check returns pass/fail + the measured value."""
import json, re, subprocess
from concurrent.futures import ThreadPoolExecutor


def _probe(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', p],
                       capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def _filter_log(p, vf=None, af=None):
    cmd = ['ffmpeg', '-hide_banner', '-nostats', '-i', p]
    cmd += (['-vf', vf, '-an'] if vf else ['-af', af, '-vn'])
    cmd += ['-f', 'null', '-']
    return subprocess.run(cmd, capture_output=True, text=True).stderr


def check(p, expect_dur=None):
    info = _probe(p)
    v = next(s for s in info['streams'] if s['codec_type'] == 'video')
    a = next((s for s in info['streams'] if s['codec_type'] == 'audio'), None)
    dur = float(info['format']['duration'])
    fps = eval(v['r_frame_rate'])
    res = {}
    ok = lambda name, cond, val: res.__setitem__(name, {'pass': bool(cond), 'value': val})
    ok('resolution 1080x1920', (v['width'], v['height']) == (1080, 1920), f"{v['width']}x{v['height']}")
    ok('24 or 30 fps', min(abs(fps - 30), abs(fps - 24)) < 0.01, round(fps, 3))   # 24 = cinematic montage (no interpolation loss)
    ok('h264 + yuv420p', v['codec_name'] == 'h264' and v.get('pix_fmt') == 'yuv420p', f"{v['codec_name']}/{v.get('pix_fmt')}")
    ok('has audio (aac)', a is not None and a['codec_name'] == 'aac', a and a['codec_name'])
    ok('length 7-90 s', 7 <= dur <= 90, round(dur, 2))
    if expect_dur:
        ok('length matches timeline', abs(dur - expect_dur) < 0.15, f'{dur:.2f} vs {expect_dur:.2f}')
    with ThreadPoolExecutor(4) as ex:      # four full reads of the file: side by side, not one after the other
        log, bl, fz, fzb = ex.map(lambda k: _filter_log(p, **k), (
            {'af': 'ebur128=peak=true'}, {'vf': 'blackdetect=d=0.25:pix_th=0.08'}, {'vf': 'freezedetect=n=0.002:d=1.6'},
            # Captions changing over a frozen picture fooled the full-frame check (Dec 12 critic E1: capture still
            # for 4.6 s). Check the middle picture band alone, where captions and cards rarely sit.
            {'vf': 'crop=1080:640:0:640,freezedetect=n=0.003:d=1.8'}))
    I = re.findall(r'I:\s+(-?\d+\.\d) LUFS', log)
    TP = re.findall(r'Peak:\s+(-?\d+\.\d) dBFS', log)
    I = float(I[-1]) if I else None
    TP = float(TP[-1]) if TP else None
    ok('loudness -14 LUFS (+/-1)', I is not None and abs(I + 14) <= 1.0, I)
    ok('true peak <= -1 dBTP', TP is not None and TP <= -1.0, TP)
    blacks = re.findall(r'black_start:(\S+) black_end:(\S+)', bl)
    ok('no black frames', not blacks, blacks[:3])
    frozen = re.findall(r'freeze_start: (\S+)', fz)
    ok('nothing frozen > 1.6 s', not frozen, frozen[:3])
    band = re.findall(r'freeze_start: (\S+)', fzb)
    ok('picture band moves (no still > 1.8 s under captions)', not band, band[:3])
    sz = int(info['format']['size'])
    ok('file < 287 MB (TikTok)', sz < 287e6, f'{sz / 1e6:.1f} MB')
    res['_all_pass'] = all(x['pass'] for k, x in res.items() if not k.startswith('_'))
    return res


if __name__ == '__main__':
    import sys
    r = check(sys.argv[1])
    for k, x in r.items():
        print(k, x)

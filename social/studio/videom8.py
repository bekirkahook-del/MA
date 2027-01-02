#!/usr/bin/env python3
"""videom8: ALL of M&A Prep's video code in one file (Bekir, Dec 21, 2026).

  python3 social/studio/videom8.py build <spec.json>     same commands as vstudio: next, preflight, build, plan, hear, brief, judge, ...
  python3 social/studio/videom8.py jake <still> <out.mp4> [--dur 2.4] [--fps 30|60|120] [--act '{"mood": "shock"}']     one living Jake shot
  python3 social/studio/videom8.py list                  what is in here
  python3 social/studio/videom8.py unpack <empty folder> write every file back out, byte for byte
  python3 social/studio/videom8.py check                 is this file the same as the code in the folders? (exit 1 = no)
  python3 social/studio/videom8.py pack                  copy the newest code from the folders into this file

The folders (vstudio/, jakerig/, motion/, still2motion.py, ...) stay the place to edit; run `pack` after an edit. Everything under a `#@@ FILE`
line is that file as it is. The code needs the repo around it (Jake's stills and rigs in social/vid/lib/jake, fonts, sounds).
"""
import glob, os, subprocess, sys

ME = os.path.abspath(__file__)
HERE = os.path.dirname(ME)
MARK = '#@@ FILE '
FOLDERS = ('vstudio', 'jakerig', 'motion', '')                       # '' = the single tools next to this file; the retired ps2/ look is left out on purpose


def names():
    out = []
    for d in FOLDERS:
        out += [f for e in ('*.py', '*.sh') for f in sorted(glob.glob(os.path.join(HERE, d, e))) if os.path.abspath(f) != ME]
    return [os.path.relpath(f, HERE).replace(os.sep, '/') for f in out]


def parts(text):
    """-> (this top part, {file: its text})"""
    bits = text.split('\n' + MARK)
    files = {}
    for b in bits[1:]:
        name, body = b.split('\n', 1)
        name, _, kind = name.partition(' | ')
        if kind == 'shell':                                # not Python: carried in comment lines
            body = ''.join(l[2:] for l in body.splitlines(True))
        files[name] = body
    return bits[0], files


def packed(top):
    out = [top]
    for n in names():
        with open(os.path.join(HERE, n), encoding='utf-8') as f:
            body = f.read()
        if n.endswith('.sh'):
            out.append(f'{MARK}{n} | shell\n' + ''.join('# ' + l for l in body.splitlines(True)))
        else:
            out.append(f'{MARK}{n}\n' + body)
    return '\n'.join(out)


def main(argv):
    with open(ME, encoding='utf-8') as f:
        text = f.read()
    top, files = parts(text)
    cmd = argv[0] if argv else ''
    if cmd == 'pack':
        with open(ME, 'w', encoding='utf-8') as f:
            f.write(packed(top))
        print(f'packed {len(names())} files into {os.path.basename(ME)}'); return 0
    if cmd == 'check':
        now = parts(packed(top))[1]
        old = [n for n in sorted(set(now) | set(files)) if now.get(n) != files.get(n)]
        print('in step with the folders' if not old else 'out of date, run: python3 social/studio/videom8.py pack   (' + ', '.join(old) + ')')
        return 1 if old else 0
    if cmd == 'list':
        for n, b in files.items():
            print(f'{b.count(chr(10)):6} lines  {n}')
        print(f'{sum(b.count(chr(10)) for b in files.values()):6} lines  in {len(files)} files'); return 0
    if cmd == 'unpack' and len(argv) > 1:
        to = os.path.abspath(argv[1])
        if os.path.exists(to) and os.listdir(to):
            print('that folder is not empty: ' + to); return 2
        for n, b in files.items():
            p = os.path.join(to, n); os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, 'w', encoding='utf-8') as f:
                f.write(b)
        print(f'{len(files)} files written to {to}'); return 0
    if cmd == 'jake':
        return subprocess.call([sys.executable, os.path.join(HERE, 'jakerig', 'live.py'), *argv[1:]])
    if cmd in ('', 'unpack', '-h', '--help'):
        print(__doc__); return 2
    return subprocess.call([sys.executable, os.path.join(HERE, 'vstudio'), *argv])


if __name__ != '__main__':
    raise ImportError('videom8 is a program: run it, or import from vstudio/ and jakerig/')
sys.exit(main(sys.argv[1:]))

#@@ FILE vstudio/__main__.py
"""vstudio: M&A Prep's own video production service.

  python3 social/studio/vstudio next      <DATE/v1 folder>     the one next step for this video (start here, repeat until DONE)
  python3 social/studio/vstudio preflight <spec.json> [--fix]  score the spec against the rubric before paying for anything
  python3 social/studio/vstudio pick      v1|v2                which format to make next, from our own view counts
  python3 social/studio/vstudio stills    [set or mood]        Jake stills that belong together, least used first
  python3 social/studio/vstudio build     <spec.json> [--jobs 2] [--force]   -> mp4 + contact sheet + report
  python3 social/studio/vstudio plan      <spec.json>          timeline, shot list, layout changes, captions (no render)
  python3 social/studio/vstudio hear      <spec.json> [--save] transcribe the voice; --save writes words.json
  python3 social/studio/vstudio brief     <DATE/v1 folder>     the blind judge's prompt
  python3 social/studio/vstudio judge     <DATE/v1 folder> '<json>'          save a judge's answer, show the verdict
  python3 social/studio/vstudio schedule  <DATE/v1 folder> [--media <url>] [--at HH:MM] [--date D]  restart-proof posting: the next call to make
  python3 social/studio/vstudio pending   [--hook]             judged or half-scheduled videos still missing a network: finish these FIRST
  python3 social/studio/vstudio slots     [YYYY-MM-DD] [--log] did the noon and 6 PM videos get booked? empty slot = FAILED, exit 1
  python3 social/studio/vstudio posted    <DATE/v1 folder> tiktok=<id> ...   mark it scheduled
  python3 social/studio/vstudio faces     <still.jpg> [out.jpg]              draw a still's face box to check it by eye
  python3 social/studio/vstudio check     <video.mp4>          QA only
  python3 social/studio/vstudio ahead     <YYYY-MM-DD> [days]  which V1/V2 are already scheduled (done = skip the build)
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(1, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # studio/ (still2motion, jakerig): `vstudio faces` crashed without it (Dec 22)


def main(argv):
    cmds = ('next', 'pick', 'preflight', 'stills', 'build', 'plan', 'hear', 'brief', 'judge', 'posted', 'faces', 'check', 'ahead', 'schedule', 'pending', 'slots')
    if not argv or argv[0] not in cmds or (len(argv) < 2 and argv[0] not in ('stills', 'pending', 'slots')):
        print(__doc__); return 2
    cmd, args = argv[0], [a for a in argv[1:] if not a.startswith('--')]
    path = args[0] if args else None
    jobs = int(argv[argv.index('--jobs') + 1]) if '--jobs' in argv else 2
    if cmd == 'ahead':
        import pipeline
        root = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'godsquad')
        rows = pipeline.ahead(root, path, int(args[1]) if len(args) > 1 else 3)
        for r in rows:
            print(*r)
        return 0
    if cmd == 'pending':
        import schedule
        root = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'godsquad')
        rows = schedule.scan(root)
        if '--hook' in argv:
            if rows:
                print('UNFINISHED POSTS (finish these before anything else; Bekir: restarts must not lose a slot): '
                      + '; '.join(os.path.relpath(f, os.path.dirname(os.path.dirname(root))) for f, _ in rows)
                      + '. Run: python3 social/studio/vstudio pending')
            return 0
        for f, what in rows:
            print(os.path.relpath(f), '\n  ' + what.replace('\n', '\n  '))
        print(f'{len(rows)} unfinished' if rows else 'nothing pending')
        return 1 if rows else 0
    if cmd == 'schedule':
        import schedule
        opt = lambda k: argv[argv.index(k) + 1] if k in argv else None
        folder = os.path.normpath(path)
        if opt('--media'):
            schedule.write_plan(folder, opt('--media'), day=opt('--date'), at=opt('--at'))
        net, text = schedule.next_step(folder)
        if net and net != 'host' and '--no-save' not in argv:   # Jan 1: on main first, so another session can finish it
            ok, why = schedule.save(folder, f'{os.path.relpath(folder)}: judged, hosted, plan saved before posting')
            if not ok:
                print(f'NOT SAVED TO MAIN ({why}). Fix that and run this again: the create call is printed only once the plan '
                      f'is on main, because a create can stop on a permission prompt for hours. (--no-save skips this.)')
                return 4
        print(text)
        return 0
    if cmd == 'slots':
        import datetime, schedule
        from zoneinfo import ZoneInfo
        root = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'godsquad')
        day = path or datetime.datetime.now(ZoneInfo(schedule.TZ)).date().isoformat()
        rows = schedule.slots(root, day)
        for kind, st, what in rows:
            print(f'{day} {schedule.SLOTS[kind]} ET {kind}: {st}   {what}')
        if '--log' in argv:   # logs each empty slot once, but stays red while it is empty
            schedule.log_failed(os.path.join(root, 'runs.log'), day, rows)
        return 1 if any(st == 'FAILED' for _, st, _ in rows) else 0
    if cmd == 'check':
        import vqa
        r = vqa.check(path)
        for k, v in r.items():
            print(f'{k:28} {v}')
        return 0 if r['_all_pass'] else 1
    if cmd == 'pick':
        import picker
        return 0 if picker.show(path, args[1] if len(args) > 1 else None) else 1
    if cmd in ('next', 'brief', 'judge', 'posted'):
        import pipeline
        if cmd == 'next':
            return 0 if pipeline.show(path) else 1
        if cmd == 'brief':
            print(pipeline.brief(path)); return 0
        if cmd == 'posted':
            print('scheduled:', pipeline.posted(path, args[1:]))
            if '--no-save' not in argv:
                import schedule
                ok, why = schedule.save(path, f'{os.path.relpath(path)}: posted {" ".join(args[1:])}')
                print('saved to main' if ok else f'NOT SAVED TO MAIN ({why}): commit and push this folder now')
            return 0
        text = args[1] if len(args) > 1 else sys.stdin.read()
        b, n, pts = pipeline.save_judge(path, open(text).read() if os.path.exists(text) else text)
        print(f'judge {n} on build {b}: {pts}/100')
        pipeline.show(path)
        return 0
    if cmd == 'faces':
        import layout
        from PIL import Image, ImageDraw
        import still2motion
        rec = layout.info({'img': path})
        im = still2motion.cover(Image.open(path).convert('RGB'), 540, 960)
        d = ImageDraw.Draw(im)
        for i in range(1, 10):
            d.line((0, 96 * i, 540, 96 * i), fill=(255, 255, 0)); d.text((4, 96 * i + 2), f'.{i}', fill=(255, 255, 0))
            d.line((54 * i, 0, 54 * i, 960), fill=(0, 200, 255))
        if rec:
            x0, y0, x1, y1 = rec['box']
            d.rectangle((x0 * 540, y0 * 960, x1 * 540, y1 * 960), outline=(0, 255, 0), width=4)
        out = args[1] if len(args) > 1 else os.path.splitext(os.path.basename(path))[0] + '.face.jpg'
        im.save(out)
        print(f'{out}: ' + (f'box {rec["box"]} (green = brow to chin, must hug the face)' if rec else
                            'no box yet. Read left, top (brow), right, bottom (chin) off the grid and add the row to faces.json "_faces"'))
        return 0
    import preflight
    if cmd == 'stills':
        preflight.stills(path); return 0
    if cmd == 'preflight':
        r = preflight.run(path, do_fix='--fix' in argv)
        return 0 if r['score_max'] >= preflight.GATE else 3
    import engine
    if cmd == 'plan':
        engine.build(path, plan_only=True)
        return 0
    if cmd == 'hear':
        import voice
        s = engine.load_spec(path)
        f = s['voice']['file']
        cache = os.path.join(s['_base'], '.vstudio')
        os.makedirs(cache, exist_ok=True)
        if '--save' in argv:
            w = voice.whisper_words(f)
            json.dump(w, open(s['voice'].get('words') or os.path.join(s['_base'], 'words.json'), 'w'))
            print(f'{len(w)} words timed')
        ref = preflight.est_words(s.get('script', ''))
        miss = voice.hear(f, ref, cache)
        print('faster-whisper is not installed' if miss is None else 'every word is heard right' if not miss else
              '\n'.join(f'  "{a}" is heard as "{b or "(nothing)"}"' for a, b, *_ in miss))
        return 0
    if '--force' not in argv:
        r = preflight.run(path)
        if r['score_max'] < preflight.GATE:
            print(f'not built: the best this spec can score is {r["score_max"]}. Fix it (try preflight --fix), or build --force')
            return 3
    rep = engine.build(path, jobs=jobs)
    print(json.dumps({k: rep.get(k) for k in ('out', 'sheet', 'build', 'duration', 'shots', 'rendered', 'cached', 'segments_drawn', 'timings_s')}, indent=1))
    bad = [k for k, v in rep['qa'].items() if not k.startswith('_') and not v['pass']]
    print('QA:', 'ALL PASS' if not bad else 'FAIL ' + ', '.join(f"{k}={rep['qa'][k]['value']}" for k in bad))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

#@@ FILE vstudio/acting.py
"""acting: the director. Decides, for every still of Jake that has a rig, what he does during the shot and when.

He reacts to what the viewer hears and sees at that moment, never to a random clock:
  mood      from the spec ("act": "smug" | {"mood": ...}), else the mood written down for that still in faces.json
  the hit   his reaction lands on the shot's first stressed word (or on the spec's "punch")
  accents   later stressed words get a brow flash and a tiny nod
  looks     when a card pops up he looks at it, then back: his eyes go first, ~4 frames after the card appears
"act": false on a shot (or on the whole spec) = the old still2motion move.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.dirname(HERE)
sys.path[:0] = [HERE, STUDIO, os.path.join(STUDIO, 'jakerig')]
import layout

SEE = .13                 # s between a card appearing and his eyes leaving for it
W, H = 1080, 1920


def rigged(img):
    try:
        from rig import has_rig
    except ImportError:          # no OpenCV here (CI or a fresh container): treat as not rigged
        return False
    return bool(img) and os.path.exists(img) and has_rig(img)


def rig_file(img):
    from rig import rig_path
    return rig_path(img)


def rig_row(img):
    try:
        from rig import row
    except ImportError:          # same: without OpenCV there is no rig record to read
        return {}
    return row(img)


def _norm(w):
    return re.sub(r'[^a-z0-9$%]', '', w.lower())


SMALL = set('a an the and or but so to of in on at for is it its i im he she they we you your my me his her with that this then than as if '
            'be been was were are am do does did have has had just not no yes up out from by about into one'.split())


def stress(words, caps, t0, t1):
    """[(s after the cut, strength)]: words the voice leans on. Caption highlights first, else long content words."""
    out = []
    for w, s, e in [(w[0], float(w[1]), float(w[2])) for w in words]:
        if not t0 - .05 <= s < t1 - .10:
            continue
        n = _norm(w)
        if not n or n in SMALL:
            continue
        hl = any(cs - .05 <= s < ce and n and n in _norm(str(h)) for cs, ce, _, h in caps if h)
        a = 1.0 if hl or re.search(r'\d', w) else .55 if e - s > .30 else 0
        if a:
            out.append((round(max(0., s - t0) + .04, 2), a))       # the vowel sits a hair after the word starts
    return out


def direct(k, shot, t0, t1, cards, caps, words, before=None):
    """The act for one still shot, or None (no rig / switched off). before = the shot just before it."""
    a = shot.get('act', True)
    if a is False or not rigged(shot.get('img')):
        return None
    a = dict(mood=a) if isinstance(a, str) else dict(a) if isinstance(a, dict) else {}
    from act import MOODS, mood_of
    face = layout.info(shot) or {}
    dur = t1 - t0
    act = dict(mood=mood_of(a.get('mood') or rig_row(shot['img']).get('mood') or face.get('mood', '')), size=float(a.get('size', 1.0)), seed=str(a.get('seed', shot.get('at', k))))
    if before and before.get('img') and os.path.abspath(before['img']) == os.path.abspath(shot['img']):
        act['cont'] = True
    st = stress(words, caps, t0, t1)
    if 'hit' in a:
        act['hit'] = float(a['hit'])
    elif shot.get('punch_rel') is not None and shot['punch_rel'] > 0:
        act['hit'] = round(float(shot['punch_rel']), 2)
    else:
        lead = [t for t, w in st if .12 <= t <= min(.85, .5 * dur) and w == 1.0] or [t for t, w in st if .12 <= t <= min(.6, .45 * dur)]
        act['hit'] = lead[0] if lead else .16
    beats = []
    # cards: he looks where the viewer is looking
    box = layout.face_px(shot, 0, dur)
    if box and a.get('look_at_cards', True) and act['mood'] != 'sleep':
        fx, fy = (box[0] + box[2]) / 2, box[1] + .30 * (box[3] - box[1])
        last = -9.
        for s, e, kind, p in sorted(cards, key=lambda c: c[0]):
            r = s - t0 + SEE
            if not .20 <= r < dur - .30 or r - last < 1.0:
                continue
            b = layout.card_box(kind, p)
            if not b:
                continue
            dx, dy = ((b[0] + b[2]) / 2 - fx) / W, ((b[1] + b[3]) / 2 - fy) / H
            if abs(dy) > abs(dx) * .4:                 # cards sit centred above or below him: aim a little to the side he faces anyway
                dx *= .6
            gx, gy = max(-.34, min(.34, dx * 1.1)), max(-.26, min(.26, dy * .75))
            if abs(gx) + abs(gy) > .06:
                beats.append(dict(t=round(r, 2), kind='look', gaze=[round(gx, 3), round(gy, 3)], hold=round(min(.95, max(.45, .45 * (dur - r))), 2)))
                last = r
    n = 0
    for t, w in st:
        if t > act['hit'] + .45 and t < dur - .12 and w == 1.0 and all(abs(t - b['t']) > .5 for b in beats) and n < 1 + dur / 1.6:
            beats.append(dict(t=t, kind='accent', amp=round(.7 + .3 * w, 2))); n += 1
    beats += a.get('beats', [])
    act['beats'] = sorted(beats, key=lambda b: b['t'])
    return act

#@@ FILE vstudio/body.py
"""body: give a talking-head clip a living body (free, CPU).

Face engines (ours, JoyVASA) animate the face; the torso stays a still photo, which reads as fake next to HeyGen.
This adds body language driven by the same voice:
  - lean + sway of the whole character about the desk line (spring physics, kicked by stressed words)
  - breathing (slow scale), small shoulder rise on loud phrases
  - background filled in behind him once (inpaint), so nothing tears when he moves
Usage (system python):  body.apply(in_mp4, out_mp4, audio_wav, strength=1.0)
"""
import math, os, subprocess, sys
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))


def _frames(p):
    cap = cv2.VideoCapture(p)
    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    out = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        out.append(f)
    return out, fps


def apply(src, out, audio, strength=1.0):
    import puppet
    from rembg import remove
    from PIL import Image
    frames, fps = _frames(src)
    n = len(frames)
    H, W = frames[0].shape[:2]
    # matte + clean plate from the first frame
    a0 = np.asarray(remove(Image.fromarray(cv2.cvtColor(frames[0], cv2.COLOR_BGR2RGB))))[..., 3].astype(np.float32) / 255
    # desk line: first row below the head where the cut-out gets much wider than a torso. The desk must not move,
    # so the body matte fades out just above it and the body pivots there (he leans from the hips)
    rowsw = (a0 > 0.5).sum(1)
    ys, xs = np.where(a0 > 0.5)
    top = int(ys.min()) if len(ys) else 0
    wide = np.where((np.arange(H) > top + H * 0.12) & (rowsw > 0.62 * W))[0]
    desk = int(wide[0]) if len(wide) else int(ys.max() if len(ys) else H - 1)
    ramp = np.clip((desk - np.arange(H)) / 60.0, 0, 1)[:, None]
    pivot = (float(xs[ys < desk].mean()) if (ys < desk).any() else W / 2, float(desk))
    hard = cv2.dilate((a0 > 0.1).astype(np.uint8), np.ones((31, 31), np.uint8)) * 255
    hard[desk + 10:] = 0                       # never repaint the desk: below the line we keep the real frame
    sm = (W // 3, H // 3)
    bg = cv2.inpaint(cv2.resize(frames[0], sm), cv2.resize(hard, sm, interpolation=cv2.INTER_NEAREST), 9,
                     cv2.INPAINT_TELEA)
    bg = cv2.GaussianBlur(cv2.resize(bg, (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), 3).astype(np.float32)
    hm = cv2.GaussianBlur(hard.astype(np.float32) / 255, (0, 0), 6)[..., None]
    plate = bg * hm + frames[0].astype(np.float32) * (1 - hm)
    # slightly dilated matte: the face engine moves the head a few px, the matte must still cover it
    alpha = cv2.GaussianBlur(cv2.dilate(a0, np.ones((9, 9), np.uint8)), (0, 0), 3)
    alpha = alpha * ramp
    below = (1 - np.clip((desk + 10 - np.arange(H)) / 12.0, 0, 1))[:, None, None]   # 1 on/under the desk
    # voice -> accents -> springs (same physics as the head rig)
    puppet.FPS = int(round(fps))
    feats = puppet.voice_features(audio, 0.0)
    opn, wid, acc = puppet.rig_tracks(feats, n)
    lean = puppet.spring(acc, k=0.07, c=0.30)
    lean = lean / max(1.0, np.abs(lean).max())
    side = np.zeros(n); s = 1
    for i in np.where(acc > 0)[0]:
        side[i:] = s * (0.6 + 0.6 * acc[i]); s = -s
    sway = puppet.spring_follow(side, k=0.04, c=0.35)
    energy = np.convolve(opn, np.ones(15) / 15, 'same')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
                          '-r', str(fps), '-i', '-', '-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264',
                          '-crf', '15', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest', out], stdin=subprocess.PIPE)
    for i, f in enumerate(frames):
        t = i / fps
        ang = strength * (0.9 * sway[i] + 0.35 * math.sin(2 * math.pi * t / 4.7))          # degrees, side lean
        sc = 1 + strength * (0.006 * math.sin(2 * math.pi * t / 3.0) + 0.012 * lean[i])      # breathe + lean in
        dy = -strength * (4 * energy[i] + 6 * lean[i])                                       # shoulders rise
        M = cv2.getRotationMatrix2D(pivot, ang, sc)
        M[1, 2] += dy
        fg = cv2.warpAffine(f.astype(np.float32), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        # matte follows the face engine's frame (head moved), refreshed from this frame's own alpha estimate
        al = cv2.warpAffine(alpha, M, (W, H), flags=cv2.INTER_LINEAR)[..., None]
        comp = plate * (1 - al) + fg * al
        comp = comp * (1 - below) + f.astype(np.float32) * below
        p.stdin.write(np.clip(comp, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close()
    if p.wait():
        raise RuntimeError('body encode failed')

#@@ FILE vstudio/chatboard.py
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

#@@ FILE vstudio/engine.py
"""The build engine: spec -> timeline -> shots (parallel, cached) -> composite -> mix -> QA -> report."""
import hashlib, json, math, os, re, shutil, subprocess, sys, time
import multiprocessing
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, STUDIO)
import acting, gfx, layout, voice, vqa as qa  # noqa: E402

W, H, FPS = 1080, 1920, 30
CPUS = max(1, os.cpu_count() or 2)


# ---------------------------------------------------------------- time anchors
def _norm(w):
    return re.sub(r"[^a-z0-9]", '', w.lower().replace('’', "'"))


class Clock:
    """Resolves 'w:Georgetown', 'w:Georgetown#2.end+0.1', 'w:129', 'w:@12' (index), 'end-1.5', 3.2 to seconds."""

    def __init__(self, words, total):
        self.words, self.total = words, total

    def __call__(self, v):
        if v is None:
            return None
        if isinstance(v, (int, float)):
            return float(v)
        s = str(v).strip()
        m = re.fullmatch(r"(.+?)([+-]\d*\.?\d+)?", s)
        base, off = m.group(1), float(m.group(2) or 0)
        if base == 'end':
            return self.total + off
        if base.startswith('w:'):
            ref = base[2:]
            edge = 1
            if ref.endswith('.end'):
                ref, edge = ref[:-4], 2
            elif ref.endswith('.start'):
                ref = ref[:-6]
            occ = 1
            if '#' in ref:
                ref, occ = ref.split('#'); occ = int(occ)
            if ref.startswith('@'):      # w:@12 = the 13th word, by index
                return self.words[int(ref[1:])][edge] + off
            hits = [w for w in self.words if _norm(w[0]) == _norm(ref)]
            if len(hits) < occ:
                raise ValueError(f'anchor {v!r}: word "{ref}" found {len(hits)}x in the voice track')
            return hits[occ - 1][edge] + off
        return float(base) + off


# ---------------------------------------------------------------- captions
STOP = {'the', 'a', 'an', 'in', 'on', 'at', 'to', 'of', 'and', 'or', 'for', 'is', 'are', 'its', 'it', 'your', 'my',
        'but', 'how', 'heres', 'this', 'that', 'with', 'by', 'be', 'was', 'were', 'as', 'so', 'if', 'we', 'you'}
def merge_phrases(words, phrases):
    out, i = [], 0
    pl = [([_norm(t) for t in p.split()], rep) for p, rep in phrases]
    while i < len(words):
        for toks, rep in pl:
            seg = words[i:i + len(toks)]
            if len(seg) == len(toks) and [_norm(w[0]) for w in seg] == toks:
                tail = seg[-1][0][-1] if seg[-1][0][-1] in '.,!?' and not rep[-1] in '.,!?' else ''
                if tail == '.' and '.' in rep:   # "mnaprep.com." reads like a typo: drop the period after a URL
                    tail = ''
                out.append([rep + tail, seg[0][1], seg[-1][2]]); i += len(toks); break
        else:
            out.append(list(words[i])); i += 1
    return out


def chunk_captions(words, cfg, total, cuts=()):
    rep = {_norm(k): v for k, v in cfg.get('replace', {}).items()}
    ws = merge_phrases(words, cfg.get('phrases', []))
    def _rep(w):
        core = w.rstrip('.,!?:')
        r = rep.get(_norm(core))
        suf = w[len(core):]
        if len(suf) > 1 and suf[0] == '.' and '.' in core:   # "S.M.U.?" -> "SMU?" (abbreviation dot + real punctuation)
            suf = suf[1:]
        return r + suf if r and not r[-1:] in '.,!?' else (r or w)
    ws = [[_rep(w), s, e] for w, s, e in ws]
    maxc = cfg.get('max_chars', 20)
    prefer = {_norm(x) for x in cfg.get('highlight', [])}
    abbrev = {'st', 'mr', 'mrs', 'dr', 'vs', 'us', 'jr', 'sr', 'inc', 'co'}
    chunks, cur = [], []
    for k, w in enumerate(ws):
        cur.append(w)
        text = ' '.join(x[0] for x in cur)
        is_abbr = w[0].endswith('.') and (_norm(w[0]) in abbrev or w[0].count('.') > 1)
        bare = w[0].rstrip('"\'”’)]')   # 'Madam."' ends a sentence too (Dec 13 critic C4: orphan "To")
        end_punct = (bool(bare) and bare[-1] in '.?!,:' and not is_abbr) or bare.endswith('...')
        nxt = ws[k + 1] if k + 1 < len(ws) else None
        gap = (nxt[1] - w[2]) if nxt else 9
        full = len(cur) >= 4 or len(text) > maxc or (len(cur) >= 3 and len(text) >= 14)
        if end_punct or full or gap > 0.35 or nxt is None:
            # never end a chunk on a small word ("the", "a", "in") unless the sentence ends there
            if len(cur) > 1 and not end_punct and nxt is not None and (_norm(cur[-1][0]) in STOP or _norm(cur[-1][0]).isdigit()):
                chunks.append(cur[:-1]); cur = [cur[-1]]; continue
            chunks.append(cur); cur = []
    out = []
    for k, c in enumerate(chunks):
        txt = ' '.join(x[0] for x in c)
        toks = txt.split(' ')
        pref = [t for t in toks if _norm(t) in prefer]
        digit = [t for t in toks if any(ch.isdigit() for ch in t)]
        cand = [t for t in toks if _norm(t) not in STOP] or toks
        hl = pref[0] if pref else digit[0] if digit else max(cand, key=lambda t: len(_norm(t)))
        s = c[0][1]
        e = chunks[k + 1][0][1] if k + 1 < len(chunks) else total
        e = min(e, c[-1][2] + 0.9)
        # words that are over before a cut leave with it: the tail used to flash for 3 frames on the next shot, or
        # sit there on a face it was never placed for (Ep 10 judge, Dec 27)
        e = next((t for t in cuts if s + 0.5 <= t < e and c[-1][2] <= t + 0.08), e)
        out.append((s, e, txt, hl))
    return out


# ---------------------------------------------------------------- shots
def _hash(obj, files=()):
    h = hashlib.sha1(json.dumps(obj, sort_keys=True, default=str).encode())
    for f in files:
        if f and os.path.exists(f):
            if f.endswith('.wav'):          # regenerated every build: hash the content, not the timestamp
                h.update(hashlib.sha1(open(f, 'rb').read()).digest())
            else:
                h.update(f'{f}|{os.path.getmtime(f)}|{os.path.getsize(f)}'.encode())
    return h.hexdigest()[:14]


def clip_len(p):
    """Seconds of video in p (0 if unknown)."""
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


def nframes(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries',
                        'stream=nb_read_frames', '-of', 'csv=p=0', p], capture_output=True, text=True)
    return int(r.stdout.strip().split(',')[0])


def src_fps(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate',
                        '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip().split(',')[0]
    try:
        a, b = (r.split('/') + ['1'])[:2]
        return float(a) / float(b)
    except (ValueError, ZeroDivisionError):
        return FPS


def _fix_frames(src, out, n, interp=False):
    """Force exactly n frames at 30 fps, 1080x1920 (pad by cloning the last frame, or cut).
    interp: build real in-between frames (motion-compensated) instead of repeating frames: 25 fps talking-head
    renders otherwise stutter (every 5th frame shown twice)."""
    rate = (f'minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1' if interp else f'fps={FPS}')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-an', '-vf',
                    f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},{rate},'
                    f'tpad=stop_mode=clone:stop_duration=2', '-frames:v', str(n), '-c:v', 'libx264',
                    '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', out], check=True)


def render_shot(job):
    """Runs in a worker process. job: dict with type, n, out, vo, t0, t1, + type params."""
    global FPS
    FPS = job.get('fps', FPS)       # spec "fps": 24 for animated-clip films (no 24->30 frame repeats = no judder)
    t = time.time()
    n, out = job['n'], job['out']
    dur = n / FPS
    tmp = out + '.tmp.mp4'
    typ = job['type']
    if typ == 'puppet':
        import puppet
        d = job['set']
        pick = lambda *names: next((os.path.join(d, x) for x in names if os.path.exists(os.path.join(d, x))), None)
        rig = puppet.prep_rig(pick('open.png', 'open.jpg'), pick('closed.png', 'closed.jpg'),
                              pick('blink.png', 'blink.jpg'), job.get('face'),
                              cache=os.path.expanduser('~/.cache/puppet'))
        sl = out + '.vo.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f"{job['t0']:.3f}", '-t', f'{dur:.3f}', '-i', job['vo'],
                        '-ac', '1', sl], check=True)
        puppet.render(rig, tmp, audio=sl, dur=dur, lead=0.0, push=job.get('push', 0.05),
                      punch_at=job.get('punch_rel'), seed=job.get('seed', 3), lipsync=job.get('lipsync', True))
        os.remove(sl)
    elif typ == 'talk':
        # free local talking face: JoyVASA (audio -> face motion) + LivePortrait (renders it on the still), CPU
        home = os.environ.get('TALK_HOME', os.path.expanduser('~/.cache/talk'))
        repo, py = os.path.join(home, 'JoyVASA'), os.path.expanduser('~/.venvs/jv/bin/python')
        if not (os.path.isdir(repo) and os.path.exists(py)):
            raise RuntimeError('talk engine missing: run  bash social/studio/talk/setup.sh')
        wd = out + '.talk'
        os.makedirs(wd, exist_ok=True)
        sl = os.path.join(wd, 'vo.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f"{job['t0']:.3f}", '-t', f'{dur:.3f}', '-i', job['vo'],
                        '-ar', '16000', '-ac', '1', sl], check=True)
        if job.get('engine', 'lips') == 'lips':
            # our word-accurate engine: visemes from the script timing, learned from the character's own footage
            ws = [[w, round(s_ - job['t0'], 3), round(e_ - job['t0'], 3)] for w, s_, e_ in job['words']
                  if e_ > job['t0'] and s_ < job['t0'] + dur]
            ws = voice.real_ends(ws, sl)
            wj = os.path.join(wd, 'words.json'); json.dump(ws, open(wj, 'w'))
            lib = job.get('lib') or os.path.join(STUDIO, 'talk', 'train', 'jake-b1.visemes.npz')
            cmd = [py, os.path.join(STUDIO, 'talk', 'lips.py'), 'render', '--img', job['img'], '--audio', sl,
                   '--words', wj, '--lib', lib, '--out', os.path.join(wd, 'talk.mp4'),
                   ] + sum(([f'--{k}', str(job[k])] for k in ('lip', 'pose', 'brow') if k in job), []) \
                  + (['--face', ','.join(str(v) for v in job['speaker'])] if job.get('speaker') else [])
            # (no overrides by default: lips.py's own calm defaults apply; a spec may set lip/pose/brow per shot)
        else:   # plain JoyVASA
            cmd = [py, 'inference.py', '-r', job['img'], '-a', sl, '-o', wd, '--animation_mode', 'human',
                   '--flag_force_cpu', '--flag_do_crop', '--flag_pasteback', '--flag_stitching', '--source_max_dim',
                   '1920', '--cfg_scale', str(job.get('cfg', 2.0)), '--flag_relative_motion', '--driving_multiplier',
                   str(job.get('amp', 1.75))]
        r = subprocess.run(cmd, cwd=repo, capture_output=True, text=True)
        vids = [f for f in os.listdir(wd) if f.endswith('.mp4')]
        if r.returncode or not vids:
            raise RuntimeError('talk engine failed: ' + (r.stderr or r.stdout)[-800:])
        os.replace(os.path.join(wd, vids[0]), tmp)
        if job.get('body', 0.4):   # body language layer (lean/sway/breath from the same voice), free
            import body
            body.apply(tmp, tmp + '.body.mp4', sl, strength=float(job.get('body', 0.4)))
            os.replace(tmp + '.body.mp4', tmp)
        if job.get('latentsync', 1):   # redraw the mouth with LatentSync (diffusion, CPU): SyncNet 2.2 -> ~6.0
            vin = os.path.join(wd, 'ls_in.mp4')
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-an', '-c:v', 'libx264', '-crf', '12', vin], check=True)
            r2 = subprocess.run([py, os.path.join(STUDIO, 'talk', 'latentsync_cpu.py'), '--video', vin, '--audio', sl,
                                 '--out', tmp + '.ls.mp4', '--steps', str(job.get('ls_steps', 20))],
                                capture_output=True, text=True)
            if r2.returncode or not os.path.exists(tmp + '.ls.mp4'):
                raise RuntimeError('latentsync failed: ' + (r2.stderr or r2.stdout)[-800:])
            os.replace(tmp + '.ls.mp4', tmp)
        shutil.rmtree(wd, ignore_errors=True)
    elif typ == 'still':
        alive = isinstance(job.get('act'), dict)      # Jake with a rig acts (jakerig/live.py); anything else gets camera moves only
        cmd = [sys.executable, os.path.join(STUDIO, *(('jakerig', 'live.py') if alive else ('still2motion.py',))), job['img'], tmp,
               '--dur', f'{dur:.4f}', '--move', job.get('move', 'push'), '--fps', str(FPS)]
        if alive:
            cmd += ['--act', json.dumps(job['act'])]
        if job.get('frame'):
            cmd += ['--frame', ','.join(str(x) for x in job['frame'])]
        if job.get('open'):
            cmd += ['--open', ','.join(str(x) for x in job['open'])]
        if job.get('shake'):
            cmd += ['--shake', str(job['shake'])]
        if job.get('punch_rel') is not None:
            cmd += ['--punch-at', f"{job['punch_rel']:.3f}"]
        if job.get('cutout') is not None and not alive:     # unset = still2motion decides (flat graphics are never cut out)
            cmd += ['--cutout' if job['cutout'] else '--no-cutout']
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode and alive:            # never lose a video to the acting: fall back to the camera move and say so
            print(f"  acting failed on {os.path.basename(job['img'])}, camera move used instead: {(r.stderr or r.stdout)[-300:]}", flush=True)
            i = cmd.index('--act')
            alive, cmd = False, [cmd[0], os.path.join(STUDIO, 'still2motion.py')] + cmd[2:i] + cmd[i + 2:]
            r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode:                      # the old version threw the reason away
            raise RuntimeError(('live' if alive else 'still2motion') + ' failed on ' + job['img'] + ': ' + (r.stderr or r.stdout)[-800:])
    elif typ == 'clip':
        ss = job.get('start', 0)
        loop = ['-stream_loop', '-1'] if job.get('loop') else []   # default: hold the last frame, never restart
        # film grade (montage.py, LAION aesthetic 5.72 -> 5.82): contrast curve, +8% saturation, soft vignette
        vf = {'film': 'curves=preset=medium_contrast,eq=saturation=1.08,vignette=PI/6'}.get(job.get('grade'), '')
        # KUBRICK Dec 23 (Ep 6, ratchet frozen 7.3%): a clip shorter than its slot used to hold its last frame
        # (a 3.6 s library take in a 4.3 s slot froze 1 s). Up to 35% short, play it slower instead, with real
        # in-between frames (minterpolate in _fix_frames). `"fit": false` keeps the old hold.
        if not loop and job.get('fit', True):
            avail = clip_len(job['src']) - float(ss)
            if 0 < avail < dur + 0.04 and avail >= dur * 0.65:
                f = (dur + 0.1) / avail
                vf = ','.join(x for x in (f'setpts={f:.4f}*PTS', vf) if x)
                job['interp'] = True
        g = ['-vf', vf] if vf else []
        if job.get('interp') and 'setpts' in vf:
            g += ['-fps_mode', 'passthrough']   # keep the stretched timestamps; no duplicated frames before minterpolate
        subprocess.run(['ffmpeg', '-v', 'error', '-y', *loop, '-ss', str(ss), '-i', job['src'],
                        '-an', '-t', f'{dur + 0.2:.3f}', *g, '-c:v', 'libx264', '-crf', '14', tmp], check=True)
    elif typ == 'color':
        c = job.get('color', '#0a143c')
        if job.get('static'):
            src = f'color=c={c}:s={W}x{H}:r={FPS}'
        else:
            # living background (ATHENA, Dec 10): a flat fill under long card runs froze > 1.6 s and failed QA.
            # Slow drifting 2-tone gradient (base -> 35% lighter) keeps every frame moving at 0 credits.
            r, g, b = (int(c.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4))
            c2 = '0x%02x%02x%02x' % tuple(min(255, int(v + (255 - v) * 0.12 + v * 0.35)) for v in (r, g, b))
            src = (f"gradients=s={W}x{H}:c0=0x{c.lstrip('#')}:c1={c2}:x0=0:y0=0:x1={W}:y1={H}"
                   f":speed={job.get('drift', 0.02)}:r={FPS}")
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', src,
                        '-t', f'{dur:.3f}', '-c:v', 'libx264', '-crf', '14', tmp], check=True)
    else:
        raise ValueError(f'unknown shot type {typ}')
    got = nframes(tmp)
    if got != n or typ in ('clip', 'talk'):
        # clips not shot at 30 fps (HeyGen renders 25) get real in-between frames too (APOLLO, Dec 10: the Superday
        # hook clip showed every 5th frame twice, frozen 15% vs the 6% limit).
        interp = typ == 'talk' or (typ == 'clip' and job.get('interp', abs(src_fps(job['src']) - FPS) > 0.5))
        _fix_frames(tmp, out, n, interp=interp)
        os.remove(tmp)
    else:
        os.replace(tmp, out)
    return job['id'], round(time.time() - t, 1)


# ---------------------------------------------------------------- build
def load_spec(path):
    spec = json.load(open(path))
    base = os.path.dirname(os.path.abspath(path))
    R = lambda p: p if (p is None or os.path.isabs(p)) else os.path.normpath(os.path.join(base, p))
    spec['_base'] = base
    v = spec['voice']; v['file'] = R(v['file']); v['words'] = R(v.get('words'))
    for s in spec['shots']:
        for k in ('set', 'img', 'src'):
            if k in s:
                s[k] = R(s[k])
    for s in spec.get('sfx', []):
        s['file'] = R(s['file'])
    if spec.get('music'):
        spec['music']['file'] = R(spec['music']['file'])
    if spec.get('whoosh'):
        spec['whoosh'] = R(spec['whoosh'])
    spec['out'] = R(spec.get('out', 'out/video.mp4'))
    return spec


def cta_line_at(lines, words, s_, e_):
    """When each end-card line should land: the moment the voice says it, else CTA_STEP after the line before it."""
    said = [(_norm(w[0]), w[1] - s_) for w in words if s_ - .1 <= w[1] < e_]
    at = []
    for k, ln in enumerate((lines or ['', '', ''])[:3]):
        t = ln[0] if isinstance(ln, (list, tuple)) else ln
        toks = [x for x in (_norm(y) for y in re.split(r'[\s/·]+', t)) if x and x not in STOP]
        keys = {'mnaprepcom', 'mnaprep', 'mna'} if 'mnaprep' in _norm(t) else set(toks[:2])
        lo = at[-1] + .2 if at else 0.0
        hit = next((max(0.0, a) for w, a in said if w in keys and a >= lo - .05), None)
        t_ = 0.0 if k == 0 else hit if hit is not None else at[-1] + gfx.CTA_STEP
        if k:   # APOLLO Dec 23: "mnaprep" is spoken last, so its line waited ~3 s and the box sat half-empty (critic C4
            t_ = min(t_, at[-1] + gfx.CTA_STEP)   # Dec 22 + 23). A line lands at most one step after the line before it.
        at.append(round(min(t_, max(0.0, e_ - s_ - .4)), 3))
    return at


def resolve_cards(spec, clock, words, shots=None, starts=None):
    """Spec cards -> [(start, end, kind, params)] in seconds."""
    cards = []
    for c in spec.get('cards', []):
        c = dict(c)
        f_, t_ = c.pop('from'), c.pop('to')
        s_, e_ = clock(f_), clock(t_)
        if e_ <= s_:   # Dec 14: 'w:The' hit the first "the" (0.4 s); a card ending before it starts is always a wrong anchor
            raise ValueError(f'card {c.get("lines")!r}: to {t_!r}={e_:.2f}s is not after from {f_!r}={s_:.2f}s '
                             f'(an anchor word occurs earlier too: add #n)')
        kind = c.pop('kind')
        c.setdefault('zone', gfx.ZONE_DEFAULT[kind])
        if c.pop('face_aware', False) and kind == 'rank' and c['zone'] == 'lower' and not spec.get('auto_layout', True):
            c['y_shift'] = face_shift(shots, starts, s_)     # old way: push the card down. Auto-layout moves the picture up instead
        if kind == 'cta' and 'line_at' not in c:
            c['line_at'] = cta_line_at(c.get('lines'), words, s_, e_)
        cards.append((s_, e_, kind, c))
    # stacked rows that end together are one stack: give every row the same (largest) face shift, or they overlap
    groups = {}
    for s_, e_, kind, c in cards:
        if kind == 'rank' and c.get('stack') is not None and 'y_shift' in c:
            groups.setdefault(round(e_, 3), []).append(c)
    for g in groups.values():
        m = max(c['y_shift'] for c in g)
        for c in g:
            c['y_shift'] = m
    return cards


def build(spec_path, jobs=2, plan_only=False, log=print):
    T = {}
    t0 = time.time()
    spec = load_spec(spec_path)
    out = spec['out']
    os.makedirs(os.path.dirname(out), exist_ok=True)
    cache = os.path.join(spec['_base'], '.vstudio')
    os.makedirs(os.path.join(cache, 'shots'), exist_ok=True)

    global FPS
    FPS = spec.get('fps', 30)
    vo, words, vo_dur = voice.prepare(spec['voice'], cache)
    total = vo_dur + spec.get('tail', 0.5)
    # length gate before any render (ATHENA, Dec 15): pause tightening took a 27 s voice to 22.5 s and qa.py E2
    # (25-60 s) failed only after a 10-min build. Fail here in seconds instead; loosen voice.tighten or add tail.
    lo, hi = spec.get('length', [25, 60])
    if not (lo <= total <= hi):
        raise ValueError(f'length gate: timeline is {total:.1f}s, outside {lo}-{hi}s (qa.py E2). '
                         f'Loosen voice.tighten (max_gap/keep), add tail, or set "length" for a deliberate format.')
    # end-card gate (APOLLO, Dec 18): critics docked E1 (end card / silent tail > 1.5 s after the last word) on
    # Dec 13, 16 r1 and 16 r2. Refuse a timeline whose silent tail after the last spoken word passes 1.5 s.
    try:
        last_end = float(words[-1][2]) if isinstance(words[-1], (list, tuple)) else float(words[-1]['end'])
    except Exception:
        last_end = None
    if last_end is not None and total - last_end > spec.get('max_tail', 1.5) + 1e-6:
        raise ValueError(f'end-card gate: {total - last_end:.2f}s of silence after the last word (> {spec.get("max_tail", 1.5)}s, '
                         f'critic E1). Lower "tail", or set "max_tail" for a deliberate hold.')
    clock = Clock(words, total)
    T['voice'] = round(time.time() - t0, 1)

    # timeline: frame-exact shot boundaries
    # shots may be listed in any order (e.g. extra cut-ins appended to split long framings): sort by resolved time
    order = sorted(range(len(spec['shots'])), key=lambda i: clock(spec['shots'][i].get('at', 0)))
    shots = [spec['shots'][i] for i in order]
    starts = [clock(s.get('at', 0)) for s in shots]
    starts[0] = 0.0
    bounds = [round(x * FPS) for x in starts] + [round(total * FPS)]
    sec = [b_ / FPS for b_ in bounds]
    for k, s in enumerate(shots):
        n = bounds[k + 1] - bounds[k]
        if n < 6:
            raise ValueError(f"shot {k} ({s.get('type')} at {s.get('at')}) is only {n} frames: check anchors")
        if s.get('punch') is not None:
            s['punch_rel'] = clock(s['punch']) - sec[k]
    caps = chunk_captions(words, spec.get('captions', {}), total, sec[1:-1])
    cap_pref = spec.get('captions', {}).get('zone', 'lower')
    lint(spec, words)
    cards = resolve_cards(spec, clock, words, shots, starts)
    if spec.get('auto_layout', True):
        for note in layout.auto(shots, sec, cards, caps, cap_pref):
            log('  layout: ' + note)
    plan = []
    for k, s in enumerate(shots):
        n = bounds[k + 1] - bounds[k]
        job = {k_: v for k_, v in s.items() if k_ not in ('at', 'todo', 'still', 'face', 'layout')}
        job.update(id=k, n=n, t0=sec[k], t1=sec[k + 1], vo=vo, fps=FPS, grade=spec.get('grade'))
        if s.get('type') == 'talk':
            job['words'] = words
            rec = layout.info(s)           # whose mouth moves: the known Jake face of this still, never "the biggest face"
            if rec:
                job['speaker'] = list(rec['box'])
            job.setdefault('engine', 'lips')   # in the cache key, so switching engines re-renders
            job['talk_cmd_rev'] = 3   # bump when the talk command line changes (v2: no forced lip/pose overrides, v3: real word ends)
            job['engine_rev'] = hashlib.sha1(open(os.path.join(STUDIO, 'talk', 'lips.py'), 'rb').read() + open(os.path.join(HERE, 'body.py'), 'rb').read() + open(os.path.join(STUDIO, 'talk', 'latentsync_cpu.py'), 'rb').read()).hexdigest()[:8]
        if s.get('type') == 'clip':
            job['clip_rev'] = 3    # v2: a clip up to 35% short of its slot is slowed, not frozen on its last frame
        if s.get('type') == 'color':
            job['color_rev'] = 2   # v2: drifting gradient (cache key, so old flat fills re-render)
        if s.get('type') == 'still':
            job['still_rev'] = 3   # v3: cached mattes, sub-pixel moves, --frame
            job.pop('act', None)
            act = acting.direct(k, s, sec[k], sec[k + 1], cards, caps, words, shots[k - 1] if k else None) if spec.get('act', True) is not False else None
            if act:
                job['act'], job['act_rev'], job['rig_row'] = act, _act_rev(), acting.rig_row(s['img'])
                files_act = [acting.rig_file(s['img'])]
            if job.get('zoom'):    # drawn from the full-resolution still, not blown up from the finished 1080 px shot
                job['open'] = job.pop('zoom')
        files = [s.get('img'), s.get('src')] + (files_act if job.get('act') else []) + ([os.path.join(s['set'], f) for f in sorted(os.listdir(s['set']))]
                                               if s.get('type') == 'puppet' else [])
        # composite-only keys and the absolute start time stay out of the key: moving a shot must not re-render it
        skip = {'id', 'vo', 'zoom', 'cam_push', 'enter', 'punch', 'cap_zone'} | (set() if s['type'] in ('puppet', 'talk') else {'t0', 't1'})
        key = _hash({k_: v for k_, v in job.items() if k_ not in skip},
                    files + ([vo] if s['type'] in ('puppet', 'talk') else []))
        job['out'] = os.path.join(cache, 'shots', f"{s['type']}-{key}.mp4")
        plan.append(job)
    log(f"timeline: {total:.2f}s, {len(plan)} shots, {len(words)} words")
    for j in plan:
        log(f"  {j['id']:>2} {j['type']:<7} {j['t0']:6.2f}-{j['t1']:6.2f}  {j['n']:>3}f  "
            f"{os.path.basename(j.get('set') or j.get('img') or j.get('src') or '')}"
            f"{'  (cached)' if os.path.exists(j['out']) else ''}")
    if plan_only:
        for s, e, txt, hl in caps:
            log(f'  cap {s:6.2f}-{e:6.2f}  {txt}  [{hl}]')
        return {'plan': plan, 'captions': caps, 'cards': cards, 'words': words, 'total': total}

    # the mix (and the check that every word survives it) needs no pictures: run it beside the render
    mix = os.path.join(cache, 'mix.wav')
    side = ThreadPoolExecutor(1)
    heard = side.submit(clear_mix, spec, vo, total, [j['t0'] for j in plan[1:]], clock, mix, words, cache, log)

    # shots, in parallel, skipping cached ones
    t1 = time.time()
    todo = list({j['out']: j for j in plan if not os.path.exists(j['out'])}.values())
    times = {}
    if todo:
        # puppet shots first (slowest); puppet rig prep is cached on disk, so prep it once before fanning out
        pup = next((j for j in todo if j['type'] == 'puppet'), None)
        if pup:
            import puppet
            d = pup['set']
            pick = lambda *names: next((os.path.join(d, x) for x in names if os.path.exists(os.path.join(d, x))), None)
            puppet.prep_rig(pick('open.png', 'open.jpg'), pick('closed.png', 'closed.jpg'),
                            pick('blink.png', 'blink.jpg'), pup.get('face'), cache=os.path.expanduser('~/.cache/puppet'))
        # a new still needs its cut-out made first (one model load for all of them, ~4 GB); after that stills are
        # light and render one per core. Library stills ship with their mattes, so usually nothing runs here.
        import still2motion as s2m
        fresh = sorted({j['img'] for j in todo if j['type'] == 'still' and j.get('cutout') is not False
                        and not any(os.path.exists(os.path.join(d_, s2m.matte_key(j['img']) + '.png'))
                                    for d_ in (s2m.LIB_MATTES, s2m.USER_MATTES))
                        and (j.get('cutout') or not s2m.is_graphic(Image.open(j['img'])))})
        if fresh:
            log(f'  cutting out {len(fresh)} new still(s)')
            r = subprocess.run([sys.executable, os.path.join(STUDIO, 'still2motion.py'), '--mattes', *fresh],
                               capture_output=True, text=True)
            if r.returncode:
                raise RuntimeError('matte failed: ' + (r.stderr or r.stdout)[-800:])
        # memory: a puppet worker peaks ~3 GB and talk more, so those stay limited; everything else is one per core
        groups = [([j for j in todo if j['type'] == 'puppet'], jobs), ([j for j in todo if j['type'] == 'talk'], 1),
                  ([j for j in todo if j['type'] not in ('puppet', 'talk')], max(jobs, CPUS))]
        for grp, nw in groups:
            if not grp:
                continue
            grp.sort(key=lambda j: -j['n'])
            with workers(min(nw, len(grp)), max_tasks_per_child=1) as ex:
                for sid, secs in ex.map(render_shot, grp):
                    times[sid] = secs
                    log(f'  shot {sid} rendered in {secs}s')
    T['shots'] = round(time.time() - t1, 1)

    # composite
    t2 = time.time()
    silent = os.path.join(cache, 'video_noaudio.mp4')
    fresh_segs = composite(plan, caps, cards, spec, silent, cache)
    T['composite'] = round(time.time() - t2, 1)

    # audio
    t3 = time.time()
    heard = heard.result(); side.shutdown()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', silent, '-i', mix, '-c:v', 'copy', '-c:a', 'aac',
                    '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], check=True)
    ai_tag(out, log)
    T['audio+mux'] = round(time.time() - t3, 1)

    # QA
    report = qa.check(out, expect_dur=total)
    if heard.get('checked'):
        lost = heard['voice_misses'] + heard['mix_misses_left']
        report['every word is heard right'] = {'pass': not lost, 'value': [f'{a} -> {b or "(nothing)"} @{t}s' for a, b, t, _ in lost][:4]}
        report['_all_pass'] = report['_all_pass'] and not lost
    wrong = text_check(out, caps, cards, FPS, total, [(j['t0'], j['t1'], cap_zone(j, spec)) for j in plan])
    report['right text on screen'] = {'pass': not wrong, 'value': [f'"{t}" @{at}s ({share:.0%} off)' for at, t, share in wrong][:6]}
    report['_all_pass'] = report['_all_pass'] and not wrong
    T['total'] = round(time.time() - t0, 1)
    rep = {'out': out, 'duration': round(total, 2), 'shots': len(plan), 'rendered': len(todo),
           'cached': len(plan) - len(todo), 'segments_drawn': fresh_segs, 'timings_s': T, 'qa': report,
           'hearing': heard,
           'credits': spec.get('credits', {}), 'captions': [c[2] for c in caps]}
    rep['sheet'] = sheet(out, total, words)
    import pipeline
    raw = json.load(open(spec_path))
    if os.path.basename(spec_path) == 'spec.json':
        rep['build'] = pipeline.keep_build(spec['_base'], raw, out)
    json.dump(rep, open(os.path.splitext(out)[0] + '.report.json', 'w'), indent=1)
    shutil.copy(os.path.join(cache, 'words_final.json'), os.path.splitext(out)[0] + '.words.json')
    return rep


def workers(n, **kw):
    """Helper processes, always started fresh. The default on Linux copies this program as it is, threads and all, and the
    word check (Whisper) runs beside the render: a copy made at the wrong moment holds a lock nobody will ever open
    (Dec 27, Ep 10: 14 min at 0% CPU after the last shot)."""
    return ProcessPoolExecutor(max_workers=n, mp_context=multiprocessing.get_context('spawn'), **kw)


def cap_zone(shot, spec):
    """The caption height a shot wants: its own "cap_zone", else the spec's captions.zone."""
    return shot.get('cap_zone') or spec.get('captions', {}).get('zone', 'lower')


COMP_REV = 2     # bump when the compositor draws something differently


def _act_rev():
    """Changes when the acting or drawing code changes, so shots of Jake re-render and nothing else does."""
    d = os.path.join(STUDIO, 'jakerig')
    return hashlib.sha1(b''.join(open(os.path.join(d, f), 'rb').read() for f in ('act.py', 'rig.py', 'live.py'))).hexdigest()[:8]


def _gfx_rev():
    return hashlib.sha1(b''.join(open(os.path.join(HERE, f), 'rb').read() for f in ('gfx.py',))).hexdigest()[:10] + f'-{COMP_REV}-' + \
        hashlib.sha1(json.dumps(POP, sort_keys=True).encode()).hexdigest()[:6]   # a POP change redraws cached segments (Ep 11)


def composite(plan, caps, cards, spec, out, cache):
    """Draw captions + cards on every shot, one process per core, one file per shot, then join them without
    re-encoding. Each finished segment is cached by what is on it, so changing one card redraws one shot (seconds),
    not the whole video. Returns how many segments had to be drawn."""
    d = os.path.join(cache, 'segs')
    os.makedirs(d, exist_ok=True)
    rev = _gfx_rev()
    jobs = []
    for j in plan:
        near = lambda s, e: s < j['t1'] and e > j['t0']
        cs = [(round(s - j['t0'], 3), round(e - j['t0'], 3), k, p) for s, e, k, p in cards if near(s, e)]
        cp = [(round(s - j['t0'], 3), round(e - j['t0'], 3), t, h) for s, e, t, h in caps if near(s, e)]
        g = {'src': os.path.basename(j['out']), 'n': j['n'], 'fps': FPS, 'cards': cs, 'caps': cp, 'type': j['type'],
             'zoom': j.get('zoom'), 'cam_push': j.get('cam_push', spec.get('clip_push') if j['type'] == 'clip' else None), 'enter': j.get('enter'), 'first': j['id'] == 0,
             'cut_punch': spec.get('cut_punch', 0.06), 'pref': cap_zone(j, spec), 'rev': rev}
        g['key'] = _hash(g)
        g['in'], g['out'] = j['out'], os.path.join(d, g['key'] + '.mp4')
        jobs.append(g)
    todo = sorted({g['out']: g for g in jobs if not os.path.exists(g['out'])}.values(), key=lambda g: -g['n'])
    if todo:
        with workers(min(CPUS, len(todo))) as ex:
            list(ex.map(draw_segment, todo))
    lst = os.path.join(cache, 'segs.txt')
    with open(lst, 'w') as f:
        for g in jobs:
            f.write(f"file '{g['out']}'\nduration {g['n'] / FPS:.6f}\n")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy',
                    '-video_track_timescale', str(FPS * 512), out], check=True)
    want, got = sum(g['n'] for g in jobs), nframes(out)
    if got != want:
        raise RuntimeError(f'join lost frames: {got} of {want}')
    return len(todo)


def draw_segment(g):
    """One shot with everything on top of it -> one mp4 (worker process)."""
    import cv2
    cv2.setNumThreads(1)
    global CAP_PREF
    CAP_PREF = g['pref']
    fps, n = g['fps'], g['n']
    tmp = g['out'] + f'.{os.getpid()}.tmp.mp4'
    # colors: raw RGB -> BT.709 and tagged so. Untagged BT.601 (the old default) shows shifted skin and greens in every app.
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                            '-r', str(fps), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv',
                            '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-threads', '1', '-bf', '2',
                            '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc',
                            'bt709', '-video_track_timescale', str(fps * 512), tmp], stdin=subprocess.PIPE)
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-threads', '1', '-i', g['in'], '-an', '-f', 'rawvideo',
                            '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    size = W * H * 3
    for k in range(n):
        buf = dec.stdout.read(size)
        if len(buf) < size:
            raise RuntimeError(f"{g['src']} ended early at frame {k}/{n}")
        fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        sc, ty = camera(g, k)
        if sc > 1.0005:
            A = np.float32([[sc, 0, W / 2 * (1 - sc)], [0, sc, ty]])
            fr = cv2.warpAffine(fr, A, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        ov = overlay_at(k / fps, g['caps'], g['cards'])
        if ov is not None:
            x0, y0, x1, y1, rgb, inv = ov
            if not fr.flags.writeable:
                fr = fr.copy()
            fr[y0:y1, x0:x1] = cv2.add(rgb, cv2.multiply(fr[y0:y1, x0:x1], inv, scale=1 / 255))
        enc.stdin.write(fr.tobytes())
    dec.stdout.close(); dec.wait()
    enc.stdin.close()
    if enc.wait():
        raise RuntimeError('encode failed')
    os.replace(tmp, g['out'])


def camera(g, k):
    """Compositor camera at frame k: (scale, y offset px), always centred in x. Sub-pixel, so slow moves do not jitter."""
    fps, sc, ty = g['fps'], 1.0, 0.0

    def add(s, anchor, dy=0.0):      # zoom by s about a horizontal line `anchor` (0 top .. 1 bottom)
        nonlocal sc, ty
        off = min(0.0, max(H - H * s, -(anchor * (H * s - H) + dy)))
        sc, ty = sc * s, ty * s + off
    # cut punch: each new shot lands 6% zoomed and settles in 4 frames (energy on every cut)
    if g['cut_punch'] and not g['first'] and k < 4 and (g.get('enter') or 'punch') == 'punch':
        add(1 + g['cut_punch'] * (1 - k / 4) ** 2, .5)
    # face open (Dec 14, Bekir: "people like to see the video start with a view of jake"): shot starts
    # punched in on the face and eases out. zoom = [start_scale, end_scale, face_y_frac, seconds]
    if g.get('zoom'):
        add(*layout.zoom_state(g['zoom'], k / fps))
    # living camera on talking shots: slow push + tiny breathing drift (a locked-off frame reads as fake)
    # spec "clip_push" (KUBRICK, Dec 22): living camera on every clip shot too; LTX/library takes hold still for
    # 0.2-0.3 s at their ends, which ratchet counted as frozen (Ep 5 first cut 2.9% vs Ep 4's 0.7%)
    push = g['cam_push'] if g.get('cam_push') is not None else (0.03 if g['type'] == 'talk' else 0)
    if push:
        e = k / max(1, g['n'] - 1); e = e * e * (3 - 2 * e)
        add(1 + push * e + 0.0015 * math.sin(2 * math.pi * k / (fps * 3.1)), .42, 2 * math.sin(2 * math.pi * k / (fps * 4.3)))
    return sc, ty


def sheet(video, total, words):
    """Contact sheet for the judge: every 0.5 s for 3 s, then every 2 s, with the time and the words being said."""
    ts = [round(x * .5, 2) for x in range(6)] + [round(3 + 2 * x, 2) for x in range(int(max(0, total - 3) // 2) + 1)]
    ts = [t for t in ts if t < total - .05] + [round(total - .1, 2)]

    def grab(t):
        r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', video, '-frames:v', '1', '-vf',
                            'scale=360:640', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
        return Image.frombytes('RGB', (360, 640), r.stdout) if len(r.stdout) == 360 * 640 * 3 else None
    with ThreadPoolExecutor(CPUS) as ex:
        ims = list(ex.map(grab, ts))
    from PIL import ImageDraw
    cols = 6
    rows = -(-len(ts) // cols)
    out = Image.new('RGB', (cols * 370, rows * 690), 'white')
    d = ImageDraw.Draw(out)
    for i, (t, im) in enumerate(zip(ts, ims)):
        x, y = (i % cols) * 370, (i // cols) * 690
        if im:
            out.paste(im, (x, y + 44))
        said = ' '.join(w[0] for w in words if t - .6 <= w[1] <= t + .6)
        d.text((x + 4, y + 2), f'{t:.1f}s', fill='black', font=gfx.font(gfx.FONT_B, 20))
        d.text((x + 4, y + 24), said[:40], fill=(90, 90, 90), font=gfx.font(gfx.FONT_B, 15))
    p = os.path.splitext(video)[0] + '.sheet.jpg'
    out.save(p, quality=85)
    return p


_OV = {}
FACES = {}


def face_shift(shots, starts, t, card_top=1040, margin=140, cap=300):
    """face_aware cards (ATHENA, Dec 14): push a lower-third rank card below the chin of the still on screen when the
    card lands. Chin lines live in lib/jake/faces.json ({file: chin_y_fraction}); unknown stills -> no shift.
    The most common critic miss across 9 held videos was 'card covers Jake's chin/mouth' (C1)."""
    if not FACES:
        fp = os.path.join(STUDIO, '..', 'vid', 'lib', 'jake', 'faces.json')
        FACES.update(json.load(open(fp)) if os.path.exists(fp) else {'_': 0})
    k = max(i for i, s0 in enumerate(starts) if s0 <= t + 1e-6)
    img = os.path.basename(shots[k].get('img') or '')
    chin = FACES.get(img)
    if not chin:
        return 0
    return int(max(0, min(cap, chin * H + margin - card_top)))
CAP_PREF = 'lower'   # spec captions.zone: 'top' keeps captions in one place when lower-third cards come and go


POP = {'doc': 0.5, 'notif': 0.3}   # seconds a card animates in (0.25 for the rest). Dec 27: the title card was cached at 0.25 s of its 0.5 s,
                     # so its text stayed at 70% strength and its yellow line at 70% length in every episode.
                     # Dec 28 (Ep 11): a notif slides for 0.28 s; cached at 0.25 it sat 3 px low at 89% opacity for its whole
                     # life, and whichever worker drew it first decided the frame (QA "24% off" on a right card)


def overlay_at(sec, caps, cards):
    """Cards + captions for one frame: (x0, y0, x1, y1, premultiplied rgb, inverse alpha) or None when nothing is up.
    Layers are cached once their pop-in is over (most frames are static)."""
    active, busy, hide = [], set(), False
    for k, (s, e, kind, params) in enumerate(cards):
        if s <= sec < e:
            age = sec - s
            state = round(age * 30) if age < POP.get(kind, 0.25) else int(age / 0.4) % 3 if kind == 'suspense' else (
                gfx.cta_state(age, params.get('line_at')) if kind == 'cta' else
                # Ep 10: a group chat types its bubbles in one by one; caching it as 'static' froze the first bubble
                round(age * 12) if kind == 'chat' and age < len(params.get('msgs') or ()) * params.get('step', .75) + .3 else 'static')
            active.append(('card', k, state, age))
            if not params.get('caps_free'):   # APOLLO Dec 16: a chip that ends above the caption band (y 1250) leaves captions in place
                busy.add(params['zone'])
            if params['zone'] in ('low', 'under') and not params.get('caps_free'):   # a 'low' card fills the lower caption band too
                busy.add('lower')
            hide |= bool(params.get('hide_captions', kind == 'hook')) or kind == 'cta'   # hook card = the spoken words, so captions under it doubled the text (critic C1 Dec 16 + Dec 21); default hidden
    zone = None
    if not hide:
        order = layout.cap_order(CAP_PREF)
        zone = next((z for z in order if z not in busy and not (z == 'top' and 'center' in busy)), None)
        if zone:
            for k, (s, e, txt, hl) in enumerate(caps):
                if s <= sec < e:
                    age = sec - s
                    active.append(('cap', k, round(age * 30) if age < 0.1 else 'static', age))
    # keyed by what is drawn, never by list position: every segment brings its own list and one worker draws many
    key = (zone,) + tuple((typ, json.dumps(cards[k][2:] if typ == 'card' else caps[k][2:], sort_keys=True, default=str), state)
                          for typ, k, state, _ in active)
    if key in _OV:
        return _OV[key]
    if not active:
        return None
    layer = Image.new('RGBA', (W, H))
    for typ, k, state, age in active:
        if typ == 'card':
            s, e, kind, params = cards[k]
            layer.alpha_composite(gfx.CARDS[kind](age, **params))
        else:
            s, e, txt, hl = caps[k]
            layer.alpha_composite(gfx.caption(txt, hl, age, y=gfx.CAP_Y[zone]))
    bb = layer.getchannel('A').getbbox()
    res = None
    if bb:
        a = np.asarray(layer.crop(bb), np.uint16)
        al = a[..., 3:]
        res = (*bb, ((a[..., :3] * al + 127) // 255).astype(np.uint8), np.repeat(255 - al, 3, 2).astype(np.uint8))
    if len(_OV) > 40:       # ~6 MB each, and one cache per worker process
        _OV.clear()
    _OV[key] = res
    return res


def settled_frame(s, e, caps, cards, fps):
    """The frame to check an item at: its middle, moved later while a card is still popping in (first 0.25 s) or a
    caption still growing (first 0.1 s). Dec 25: the middle of a caption fell 0.16 s into a card's pop-in, where the
    built frame and the redrawn one differ by a frame of animation, and a right video failed as "33% off"."""
    busy = [(c[0], c[0] + POP.get(c[2], 0.25)) for c in cards] + [(c[0], c[0] + 0.1) for c in caps]
    n = int((s + e) / 2 * fps)
    while any(a <= n / fps < b for a, b in busy) and (n + 1) / fps < e - 0.05:
        n += 1
    return n


def text_check(path, caps, cards, fps, total, pref='lower'):
    """Does the finished video show the right words? At the middle of every caption and card, compare the solid text
    pixels of the real frame with what belongs there. Returns [(second, text, share wrong in the worst strip)].
    Why: Dec 21, a build drew "North Carolina" over "Michigan" and all 12 other checks passed."""
    import cv2
    global CAP_PREF          # the renderers run in their own processes, so this one has to be told too
    pref_at = lambda t: pref if isinstance(pref, str) else next((z for a, b, z in pref if a <= t + 1e-6 < b), 'lower')
    want = {}
    for s, e, txt, *_ in caps:
        want.setdefault(settled_frame(s, e, caps, cards, fps), txt)
    for s, e, kind, p in cards:
        want.setdefault(settled_frame(s, min(e, total), caps, cards, fps), f'{kind} card')
    last = int(total * fps) - 1
    want = {n: t for n, t in want.items() if 0 <= n <= last}
    _OV.clear()
    pick = '+'.join(f'eq(n\\,{n})' for n in sorted(want))
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-an', '-vf', f"select='{pick}',scale=in_color_matrix=bt709",
                          '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, check=True).stdout
    bad = []
    for i, n in enumerate(sorted(want)):
        fr = np.frombuffer(raw[i * W * H * 3:(i + 1) * W * H * 3], np.uint8)
        CAP_PREF = pref_at(n / fps)
        ov = overlay_at(n / fps, caps, cards)
        if ov is None or fr.size < W * H * 3:
            continue
        x0, y0, x1, y1, rgb, inv = ov
        solid = inv[..., 0] <= 2
        # 1 px off every edge: video stores color at half size, so the rim of a yellow letter on navy is always a mix.
        # A strip that caught only the top rims of "DEV, ROOMMATE" read 18% wrong on a perfect card (Ep 10, Dec 27)
        pic, k3 = np.clip(rgb, 0, 255).astype(np.uint8), np.ones((3, 3), np.uint8)
        solid &= cv2.subtract(cv2.dilate(pic, k3), cv2.erode(pic, k3)).max(axis=2) < 60
        off = (np.abs(fr.reshape(H, W, 3)[y0:y1, x0:x1].astype(np.int16) - rgb).max(axis=2) > 70) & solid
        # strip by strip: over the whole picture a big card hides a wrong caption (its panel is always right)
        worst = max((off[y:y + 50].sum() / solid[y:y + 50].sum() for y in range(0, y1 - y0, 50)
                     if solid[y:y + 50].sum() >= 400), default=0)
        if worst > .04:      # was .15 with the rims in: a right card now reads 0.00, "BEN" for "DEV" 0.07
            bad.append((round(n / fps, 2), want[n], round(float(worst), 2)))
    return bad


def lint(spec, words):
    """Pre-render checks for misses the blind critic kept finding (APOLLO reevaluation, Dec 15).
    1. A hook card must say what the voice says (Dec 14 D1/F1: card "Where do" vs voice "Where did the").
    2. No still from the _banned list in lib/jake/faces.json (stills with known artifacts)."""
    nrm = lambda t: re.sub(r"[^a-z0-9 ]", "", t.lower().replace("-", " ")).split()
    said = nrm(' '.join(w[0] for w in words))
    for c in spec.get('cards', []):
        if c.get('kind') == 'hook' and not c.get('lint_ok'):
            txt = nrm(' '.join(x if isinstance(x, str) else x[0] for x in c.get('lines', [])))
            if txt and ' '.join(txt) not in ' '.join(said):
                raise ValueError(f'lint: hook card {c.get("lines")!r} is not said in the voice; match the words '
                                 f'or set "lint_ok": true for a deliberate paraphrase')
    # 3. Safe zone (Dec 15 critic C2): layout.fit_card moves and shrinks cards out of the app UI band. Only a spec that
    #    turns auto_layout off is checked (and refused) here. Shadows no longer count.
    if not spec.get('auto_layout', True):
        for c in spec.get('cards', []):
            kind = c.get('kind')
            if kind not in ('hook', 'text') or c.get('lint_ok'):
                continue
            params = {k: v for k, v in c.items() if k not in ('kind', 'from', 'to')}
            params.setdefault('zone', gfx.ZONE_DEFAULT[kind])
            bb = layout.card_box(kind, params)
            top = layout.CAPS_FREE_MAX if params.get('caps_free') else layout.UI_BOTTOM
            if bb and bb[3] > top:
                raise ValueError(f'lint: {kind} card {c.get("lines")!r} reaches y={bb[3]} (> {top})')
    try:
        banned = json.load(open(os.path.join(STUDIO, '..', 'vid', 'lib', 'jake', 'faces.json'))).get('_banned', {})
    except (OSError, ValueError):
        banned = {}
    for sh in spec.get('shots', []):
        b = os.path.basename(sh.get('img', '') or '')
        if b in banned:
            raise ValueError(f'lint: still {b} is banned: {banned[b]}')


def mix_audio(spec, vo, D, cut_times, clock, out, dips=()):
    """voice + ducked music + whooshes + sound effects -> -14 LUFS. dips = [(start, end, gain)]: moments where
    everything under the voice steps back so a word stays clear (found by clear_mix)."""
    sfx = []
    if spec.get('whoosh'):
        sfx += [(spec['whoosh'], c - 0.12, spec.get('whoosh_gain', 0.45)) for c in cut_times]
    sfx += [(s['file'], clock(s['at']), s.get('gain', 0.8)) for s in spec.get('sfx', [])]
    inputs = ['-i', vo]
    filt = [f'[0:a]apad,atrim=0:{D:.3f},asplit=2[vo][sc]']
    labels = []
    n = 1
    if spec.get('music'):
        m = spec['music']
        # skip: seconds into the track, past a quiet intro (Dec 13 critic: no bed under the 0-4 s hook)
        inputs += ['-stream_loop', '-1'] + (['-ss', str(m['skip'])] if m.get('skip') else []) + ['-i', m['file']]
        filt += [f"[1:a]atrim=0:{D:.3f},volume={m.get('gain', 0.3)},afade=t=in:d=0.3,"
                 f"afade=t=out:st={max(0, D - 0.6):.3f}:d=0.6[mus]",
                 # duck ratio per spec (APOLLO, Dec 11 critic: ratio 6 left the gaps at about -49 dB, no audible bed)
                 "[mus]asplit=2[mus1][mus2]",
                 f"[mus1][sc]sidechaincompress=threshold=0.03:ratio={m.get('duck_ratio', 6)}:attack=15:release=350[duck0]",
                 # floor: an unducked copy ~14 dB under the bed, so gaps between lines never fall silent
                 # (Dec 13 critic: -41 to -51 dB holes; the duck never released in sub-second gaps)
                 f"[mus2]volume={m.get('floor', 0.2)}[flo]",
                 "[duck0][flo]amix=inputs=2:normalize=0[duck]"]
        labels.append('[duck]')
        n = 2
    else:
        filt[0] = f'[0:a]apad,atrim=0:{D:.3f}[vo]'
    for k, (f, at, g) in enumerate(sfx):
        inputs += ['-i', f]
        ms = int(max(0, at) * 1000)
        filt.append(f'[{n + k}:a]volume={g},adelay={ms}|{ms},apad,atrim=0:{D:.3f}[s{k}]')
        labels.append(f'[s{k}]')
    if labels:
        dip = ''.join(f",volume='if(between(t,{a:.3f},{b:.3f}),{g},1)':eval=frame" for a, b, g in dips)
        filt.append(''.join(labels) + f'amix=inputs={len(labels)}:normalize=0:dropout_transition=0{dip}[bed]')
        filt.append('[vo][bed]amix=inputs=2:normalize=0:dropout_transition=0[pre]')
    else:
        filt.append('[vo]anull[pre]')
    # Loudness: measure, then ONE fixed gain and a limiter. The old one-pass loudnorm rode the level up and down through
    # the voice, landed ~1 LU low and lifted the bed between words.
    raw = out + '.raw.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(filt), '-map', '[pre]',
                    '-ar', '48000', '-ac', '2', '-c:a', 'pcm_f32le', raw], check=True)
    gain = -14.0 - (lufs(raw) or -14.0)
    for _ in range(3):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af',
                        f'volume={gain:.2f}dB,alimiter=limit=0.75:attack=4:release=60:level=0,atrim=0:{D:.3f}',
                        '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s16le', out], check=True)
        got = lufs(out)
        if got is None or abs(got + 14) <= 0.3:
            break
        gain += -14 - got           # the limiter ate some of it: push once more
    os.remove(raw)
    return got



AI_SOURCE = 'http://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia'


def ai_tag(path, log=print):
    """Write the IPTC "made by AI" marker (XMP DigitalSourceType = trainedAlgorithmicMedia) into the mp4.

    Why (Bekir, Dec 31: "fix the facebook AI label"): Metricool has no AI field for Facebook. facebookData.isAiGenerated
    is dropped (Dec 29 and Dec 31 FB reels came back isAiGenerated false), so the only way to carry the label to
    Facebook is inside the file. Meta reads the IPTC/C2PA markers to show "AI info". Needs exiftool
    (apt-get install libimage-exiftool-perl); without it the build warns and still passes."""
    if not shutil.which('exiftool'):
        log('  AI tag skipped: apt-get install -y libimage-exiftool-perl')
        return False
    r = subprocess.run(['exiftool', '-q', '-overwrite_original', f'-XMP-iptcExt:DigitalSourceType={AI_SOURCE}',
                        '-XMP-dc:Description=AI-generated content (M&A Prep)', path], capture_output=True, text=True)
    return r.returncode == 0 and ai_tagged(path)


def ai_tagged(path):
    if not shutil.which('exiftool'):
        return None
    r = subprocess.run(['exiftool', '-s3', '-XMP-iptcExt:DigitalSourceType', path], capture_output=True, text=True)
    return r.stdout.strip() == AI_SOURCE

def lufs(path):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128', '-f', 'null', '-'],
                       stderr=subprocess.PIPE, text=True)
    m = re.findall(r'I:\s+(-?\d+\.\d) LUFS', r.stderr)
    return float(m[-1]) if m else None


def clear_mix(spec, vo, D, cut_times, clock, out, words, cache, log=print):
    """Mix, listen to it, and step the music/effects back wherever a word gets lost; listen again (3 rounds at most).

    Why: "elite" heard as "the lead" (Dec 21), "Biggest movers" as "David Hovers" (Dec 11) and a missing "One tab."
    (Dec 16) each cost 5 points (D1) and a held video or a new voice take. The voice files are clean: the same words
    transcribe right without the bed. The whoosh and music on top hid them, so the fix is free."""
    # spec "dips": [[start, end, gain]] = quiet spots you already know you need (a soft consonant under the beat)
    dips, first = [tuple(d) for d in spec.get('dips', [])], None
    clean = voice.hear(vo, words, cache)
    for rnd in range(4):
        got = mix_audio(spec, vo, D, cut_times, clock, out, dips)
        if clean is None:
            log('  hearing check skipped: pip install faster-whisper')
            return {'lufs': got, 'checked': False}
        key = lambda m: (m[0], m[2])
        # words "heard" after the voice has ended are made up from the music ("Thanks.", "Good work." over Ep 10's end
        # card, Dec 27). Nobody speaks there: the voice file on its own is checked in full, right to its end.
        done = max(w[2] for w in words) if words else 0
        miss = [m for m in voice.hear(out, words, cache) if key(m) not in {key(c) for c in clean}
                and not (not m[0] and m[2] >= done - .02)]
        first = miss if first is None else first
        if not miss or rnd == 3:
            break
        for said, heard, a, b in miss:
            log(f'  "{said}" is heard as "{heard}" at {a:.1f}s under the music: clearing it')
            dips = [d for d in dips if not (d[0] < b and d[1] > a)] + [(max(0, a - .35), b + .12, (.3, .1, 0)[rnd])]
    return {'lufs': got, 'checked': True, 'voice_misses': clean, 'mix_misses_first': first, 'mix_misses_left': miss,
            'dips': [[round(x, 2) for x in d] for d in dips]}

#@@ FILE vstudio/gfx.py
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
CAP_Y = {'lower': 1250, 'top': 215, 'mid': 955}   # mid: a shot asks for it ("cap_zone": "mid") when a second face lies in the lower band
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
    if zone in ('lower', 'low'):   # Ep 10: a full-width scrim reached the like/share rail (x > 960) in the lower zone
        g[:, 900:] *= np.clip((950 - np.arange(900, W)) / 50.0, 0, 1)[None, :]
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

def card_notif(age, app='Messages', who='Maya', msg='', zone='top', icon=(52, 199, 89), y=None, **_):
    """Phone lock-screen notification banner (Dec 12, Ep 4: a generated phone screen can't show who is texting;
    the banner makes the sender and the message read in 1 s). Slides down from the top, iOS-style frosted panel."""
    img = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(img)
    slide = min(1.0, max(0.0, age) / 0.28)
    y0 = int((y if y is not None else {'top': 230, 'center': 760, 'lower': 1040}[zone]) - (1 - slide) ** 2 * 260)
    x0, x1, hgt = 60, W - 60, 230
    panel(img, (x0, y0, x1, y0 + hgt), 46, (245, 245, 250, int(240 * slide)))
    # app icon: green rounded square with a white speech bubble
    ix, iy = x0 + 36, y0 + 36
    d.rounded_rectangle((ix, iy, ix + 64, iy + 64), 16, fill=rgb(icon) + (int(255 * slide),))   # Ep 10: BeReal = black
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

HAND = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'Caveat-Bold.ttf')   # OFL, handwriting


def card_chat(age, title='group chat', msgs=(), zone='top', step=0.75, y=None, x0=70, x1=950, size=46, **_):
    """Group chat overlay (KUBRICK Ep 10, Dec 27: VOICE.md "texts are punchlines"): a phone-style thread on top of a shot,
    one bubble every `step` s with a typing dot first, so the roast lands as a read-along beat.
    msgs = [[who, text], ...]; who 'Jake' (or 'me') = blue bubble on the right, anyone else = grey on the left with a name."""
    img = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(img)
    y0 = int(y) if y is not None else {'top': 200, 'center': 600, 'lower': 900}[zone]
    k_ = size / 46     # x0/x1/size: a narrow thread beside a face (Ep 10 car shot: face on the right half)
    fb, fn, fh = font(FONT_B, size), font(FONT_B, int(28 * k_)), font(FONT_XB, int(34 * k_))
    LH, PADV = int(62 * k_), int(46 * k_)
    shown = [m for i, m in enumerate(msgs) if age >= i * step]
    typing = len(shown) < len(msgs) and age - (len(shown) - 1) * step > step * .45
    rows = []
    for who, txt in shown:
        me = who.lower() in ('jake', 'me')
        lines = []
        for w in str(txt).split():
            t = (lines[-1] + ' ' + w) if lines else w
            if lines and d.textlength(t, font=fb) <= x1 - x0 - 140:
                lines[-1] = t
            else:
                lines.append(w)
        rows.append((who, me, lines))
    hgt = 96 + sum(LH * len(l) + PADV + (34 if not me else 0) + 16 for _, me, l in rows) + (80 if typing else 0) + 20
    panel(img, (x0, y0, x1, y0 + hgt), 44, (18, 22, 34, 236))
    d.text(((x0 + x1) / 2, y0 + 48), title, font=fh, fill=WHITE, anchor='mm')
    d.line((x0 + 30, y0 + 92, x1 - 30, y0 + 92), fill=(70, 76, 96, 255), width=2)
    yy = y0 + 112
    for i, (who, me, lines) in enumerate(rows):
        a = min(1.0, (age - i * step) / 0.15)
        bw = max(d.textlength(l, font=fb) for l in lines) + 64
        bh = LH * len(lines) + PADV
        if not me:
            d.text((x0 + 40, yy), who, font=fn, fill=(170, 180, 210, int(255 * a)))
            yy += 34
        bx0 = x1 - 30 - bw if me else x0 + 30
        d.rounded_rectangle((bx0, yy, bx0 + bw, yy + bh), 34,
                            fill=((52, 120, 246) if me else (58, 62, 80)) + (int(255 * a),))
        for k, l in enumerate(lines):
            d.text((bx0 + 32, yy + PADV // 2 + LH * k), l, font=fb, fill=(255, 255, 255, int(255 * a)))
        yy += bh + 16
    if typing:   # the next friend is typing...
        d.rounded_rectangle((x0 + 30, yy, x0 + 170, yy + 64), 32, fill=(58, 62, 80, 255))
        for k in range(3):
            on = int(age * 6) % 3 == k
            d.ellipse((x0 + 58 + 34 * k, yy + 22, x0 + 78 + 34 * k, yy + 42), fill=(230, 230, 240, 255 if on else 120))
    return scale_about(img, pop(age, 0.2), ((x0 + x1) / 2, y0 + 60))


def card_note(age, lines=(), sign='', zone='center', tilt=-3, y=None, size=104, x=None, **_):
    """Handwritten note on paper (KUBRICK Ep 10: Maya's note on the counter). Typed, never AI-drawn, so it always reads."""
    img = Image.new('RGBA', (W, H))
    pw, ph = int(760 * size / 104), int((150 + 118 * len(lines) + (110 if sign else 0)) * size / 104)
    note = Image.new('RGBA', (pw + 80, ph + 80))
    nd = ImageDraw.Draw(note)
    if SHADOW:
        nd.rectangle((48, 56, pw + 48, ph + 56), fill=(0, 0, 0, 110))
        note = note.filter(ImageFilter.GaussianBlur(14))
        nd = ImageDraw.Draw(note)
    nd.rectangle((40, 40, pw + 40, ph + 40), fill=(252, 249, 240, 255))
    nd.line((40, 40 + ph // 2, pw + 40, 40 + ph // 2), fill=(232, 226, 210, 255), width=3)   # the fold
    f = font(HAND if os.path.exists(HAND) else FONT_B, size)
    yy = 40 + int(90 * size / 104)
    for l in lines:
        nd.text((40 + 70, yy), l, font=fit(nd, l, HAND if os.path.exists(HAND) else FONT_B, size, pw - 120), fill=(48, 44, 70, 255))
        yy += int(118 * size / 104)
    if sign:
        nd.text((pw + 40 - 90, yy + 10), sign, font=f, fill=(48, 44, 70, 255), anchor='ra')
    note = note.rotate(tilt, expand=True, resample=Image.BICUBIC)
    cy = int(y) if y is not None else {'center': 760, 'top': 420, 'lower': 1000}[zone]
    cx = W / 2 if x is None else x
    img.alpha_composite(note, (int(cx - note.width / 2), int(cy - note.height / 2)))
    return fade(scale_about(img, pop(age, 0.25), (cx, cy)), min(1.0, age / 0.2))


ZONE_DEFAULT = {'hook': 'lower', 'doc': 'lower', 'title': 'center', 'rank': 'lower', 'text': 'lower', 'suspense': 'lower',
                'cta': 'lower', 'notif': 'top', 'chat': 'top', 'note': 'center'}
CARDS['notif'] = card_notif
CARDS['chat'] = card_chat
CARDS['note'] = card_note

#@@ FILE vstudio/layout.py
"""Auto-layout: cards never cover Jake's face, never leave the safe zone, never get refused for a few pixels.

Why: "card over chin/mouth" (C1) and "text in the app UI band" (C2) cost points in 11 of 15 critic rounds up to
Dec 21. Both are geometry, so the engine solves them before the render instead of a critic finding them after it.

  fit_card()   moves a card up, then shrinks it, until it clears the app UI
  solve()      picks a tighter crop of the still (frame = [zoom, anchor]) so the face sits in the free band
  overlaps()   what is still covering a face, sampled over time (used by preflight C1)

Face boxes (brow to chin, ears out) live in vid/lib/jake/faces.json under "_faces". Add one for every new still:
  python3 social/studio/vstudio faces <still.jpg>     draws the box so you can check it by eye
"""
import json, os

import gfx

W, H = gfx.W, gfx.H
HERE = os.path.dirname(os.path.abspath(__file__))
FACES_JSON = os.path.normpath(os.path.join(HERE, '..', '..', 'vid', 'lib', 'jake', 'faces.json'))
UI_BOTTOM = 1430      # TikTok/Reels draw the username, caption and nav below this
CAP_BAND = {'lower': (1240, 1352), 'top': (205, 317), 'mid': (945, 1057)}


def cap_order(pref):
    """Where captions go, best place first. A shot can ask for its own ("cap_zone"): Ep 10, Dec 27, two faces in one
    frame, and the lower band ran across the sleeping one (judge C1)."""
    return (pref,) + tuple(z for z in ('lower', 'top') if z != pref)
CAPS_FREE_MAX = 1240  # a caps_free chip ends above the caption line
FACE_TOP = 100        # brow line never higher than this (eyes then sit well under the app's top bar)
MAX_FRAME = 1.4       # tightest re-crop of a still: 1536x2752 source stays sharp to about 1.42x
PAD = 14              # px of air between a face and a card
BROW = .16            # a caption up top may touch the forehead: only the face below this share of the box counts there
_db = None


def db(path=None):
    global _db
    if _db is None or path:
        try:
            _db = json.load(open(path or FACES_JSON))
        except (OSError, ValueError):
            _db = {}
    return _db


def info(shot):
    """Face record of the still on screen: {'box': [x0,y0,x1,y1], 'set', 'look', 'fit'} or None."""
    if shot.get('face') and len(shot['face']) == 4:
        return {'box': shot['face']}
    name = os.path.basename(shot.get('img') or shot.get('still') or '')
    rec = db().get('_faces', {}).get(name)
    return rec if rec and rec.get('box') else None


# ---------------------------------------------------------------- geometry
def apply_frame(box, frame):
    """Box (fractions) after the still is re-cropped: frame = [zoom, anchor_y] (0 = keep the top, 1 = keep the bottom)."""
    if not frame:
        return tuple(box)
    z, fy = frame
    x0, y0, x1, y1 = box
    return ((x0 - .5) * z + .5, y0 * z - fy * (z - 1), (x1 - .5) * z + .5, y1 * z - fy * (z - 1))


def move_scale(shot, t, dur):
    """Zoom about the centre that still2motion adds at time t (must mirror still2motion.py)."""
    if shot.get('type', 'still') != 'still':
        return 1.0
    e = min(1.0, max(0.0, t / max(dur, 1e-6)))
    e = e * e * (3 - 2 * e)
    mv = shot.get('move', 'push')
    z = {'push': 1 + .08 * e, 'pull': 1.08 - .08 * e, 'punch': 1 + .03 * e, 'pan-left': 1.04, 'pan-right': 1.04}.get(mv, 1.0)
    pr = shot.get('punch_rel')
    if pr is not None and t > pr:
        z *= 1.12
    return z


def zoom_state(zm, t):
    """(scale, anchor) of the composite zoom at t. zoom = [z0, z1, anchor, seconds]."""
    z0, z1, fy, secs = zm[:4]
    e = min(1.0, t / max(secs, 1e-6))
    e = e * e * (3 - 2 * e)
    return z0 + (z1 - z0) * e, fy


def face_px(shot, t, dur):
    """Face box on screen in px, t seconds into the shot."""
    rec = info(shot)
    if not rec:
        return None
    x0, y0, x1, y1 = apply_frame(rec['box'], shot.get('frame') if shot.get('type', 'still') == 'still' else None)
    m = move_scale(shot, t, dur)
    x0, y0, x1, y1 = [(v - .5) * m + .5 for v in (x0, y0, x1, y1)]
    if shot.get('zoom'):
        z, fy = zoom_state(shot['zoom'], t)
        x0, x1 = (x0 - .5) * z + .5, (x1 - .5) * z + .5
        y0, y1 = y0 * z - fy * (z - 1), y1 * z - fy * (z - 1)
    return (x0 * W, y0 * H, x1 * W, y1 * H)


# ---------------------------------------------------------------- cards
_bb = {}


def card_box(kind, params, age=1.0):
    """Solid box of a card in px, without its drop shadow. (The old lint measured the shadow: a panel ending at
    y 1419 was refused as 1446, and the Dec 21 video that had scored 92 stopped building.)"""
    p = {k: v for k, v in params.items() if k not in ('hide_captions', 'face_aware', 'lint_ok', 'caps_free', 'line_at')}
    key = json.dumps([kind, p, age], sort_keys=True, default=str)
    if key not in _bb:
        gfx.SHADOW = False
        try:
            a = gfx.CARDS[kind](age, **p).getchannel('A')
        finally:
            gfx.SHADOW = True
        _bb[key] = a.point(lambda v: 255 if v > 60 else 0).getbbox()
    return _bb[key]


def fit_card(kind, params):
    """Return (params, note). Moves the card up, then shrinks it, until it ends above the app UI."""
    if kind not in ('hook', 'text', 'title', 'suspense', 'rank') or params.get('zone') == 'under':
        return params, None
    limit = CAPS_FREE_MAX if params.get('caps_free') else UI_BOTTOM
    bb = card_box(kind, params)
    if not bb or bb[3] <= limit:
        return params, None
    p = dict(params)
    was = bb[3]
    if kind == 'rank':
        p['y_shift'] = int(p.get('y_shift', 0)) - (bb[3] - limit)
        return p, f'moved up {bb[3] - limit}px (ended at y={was})'
    for sc in (1.0, .94, .88, .82, .76, .7):
        q = dict(p, scale=sc) if sc < 1 else dict(p)
        q.pop('y', None)
        b = card_box(kind, q)
        q['y'] = b[1] - max(0, b[3] - limit)
        b = card_box(kind, q)
        if b[3] <= limit and (q['y'] >= 960 or b[1] >= bb[1] - 90):
            return q, f'moved to y={b[1]}-{b[3]}' + (f', scaled {sc:.2f}' if sc < 1 else '') + f' (ended at y={was})'
    return q, f'moved to y={b[1]}-{b[3]}, scaled {sc:.2f} (ended at y={was})'


def obstacles(t0, t1, cards, caps, cap_pref='lower'):
    """[(y0, y1, what, x0, x1, start, end)] for every card/caption visible for 0.25 s+ inside [t0, t1]."""
    out = []
    low_busy = []
    for s, e, kind, p in cards:
        a, b = max(s, t0), min(e, t1)
        if b - a < .25:
            continue
        bb = card_box(kind, p)
        if bb:
            out.append((bb[1], bb[3], f'{kind} card', bb[0], bb[2], a, b))
        if not p.get('caps_free') or kind == 'cta':
            low_busy.append((a, b, p.get('zone'), p.get('hide_captions', kind == 'hook') or kind == 'cta'))
    for s, e, *_ in caps:
        a, b = max(s, t0), min(e, t1)
        if b - a < .1:
            continue
        hid = any(x < b and y > a and h for x, y, z, h in low_busy)
        if hid:
            continue
        busy = {z for x, y, z, h in low_busy if x < b and y > a}
        busy |= {'lower'} if busy & {'low', 'under'} else set()
        order = cap_order(cap_pref)
        z = next((z for z in order if z not in busy and not (z == 'top' and 'center' in busy)), None)
        if z:
            y0, y1 = CAP_BAND[z]
            out.append((y0, y1, 'caption', 110, 930, a, b))
    return out


def overlaps(shot, t0, t1, obs, step=.1, frac=.05):
    """Seconds each obstacle covers more than `frac` of the face: {what: (seconds, worst fraction)}."""
    res = {}
    if not info(shot):
        return res
    n = max(1, int((t1 - t0) / step))
    for i in range(n):
        t = (i + .5) * (t1 - t0) / n
        f = face_px(shot, t, t1 - t0)
        area = max(1, (f[2] - f[0]) * (f[3] - f[1]))
        for y0, y1, what, x0, x1, a, b in obs:
            if not (a <= t0 + t < b):
                continue
            top = f[1] + BROW * (f[3] - f[1]) if y0 < H * .25 else f[1]
            ix = max(0, min(f[2], x1) - max(f[0], x0)); iy = max(0, min(f[3], y1) - max(top, y0))
            fr = ix * iy / area
            if fr > frac:
                s, w = res.get(what, (0, 0))
                res[what] = (round(s + (t1 - t0) / n, 2), round(max(w, fr), 2))
    return res


def _bands(obs, lo=FACE_TOP, hi=1500):
    """Free vertical bands between the obstacles, tallest first."""
    ys = sorted((y0, y1) for y0, y1, *_ in obs)
    out, y = [], lo
    for y0, y1 in ys:
        if y0 - y > 200:
            out.append((y, y0))
        y = max(y, y1)
    if hi - y > 200:
        out.append((y, hi))
    return sorted(out, key=lambda b: b[0] - b[1]) or [(lo, hi)]


def _frame_for(box, lo, hi, shot, dur):
    """Smallest [zoom, anchor] that puts the face between lo and hi for the whole move, or None."""
    m = max(move_scale(shot, t, dur) for t in (0, dur * .5, dur))
    inv = lambda y: (y - .5) / m + .5       # where a line must start so the camera move (about the centre) ends on y
    lo, hi = (lo + (PAD if lo > FACE_TOP else 0)) / H, (hi - PAD) / H
    lo, hi = (inv(lo) if lo < .5 else lo), (inv(hi) if hi > .5 else hi)
    x0, y0, x1, y1 = box
    y0 += BROW * (y1 - y0) if lo > .12 else 0
    if lo <= y0 and y1 <= hi:
        return [1.0, 0.0]
    z = 1.04
    while z <= MAX_FRAME + 1e-6:
        a = (y1 * z - hi) / (z - 1)          # anchor at least this (chin above the card)
        b = (y0 * z - lo) / (z - 1)          # anchor at most this (brow below the top band)
        a, b = max(0.0, a), min(1.0, b)
        if a <= b and (x1 - .5) * z * m + .5 <= 1.04 and (x0 - .5) * z * m + .5 >= -.04:
            return [round(z, 2), round(min(b, a + .15 * (b - a)), 3)]
        z += .02
    return None


def lower_cards(cards, t0, t1):
    """Slide the text cards seen in [t0, t1] down to the bottom of the safe zone: more room for the face."""
    moved = []
    for i, (s, e, kind, p) in enumerate(cards):
        if kind not in ('text', 'suspense') or p.get('zone') != 'lower' or p.get('caps_free') or min(e, t1) - max(s, t0) < .25:
            continue
        bb = card_box(kind, p)
        if bb and bb[3] < UI_BOTTOM - 24:
            cards[i] = (s, e, kind, dict(p, y=bb[1] + UI_BOTTOM - 10 - bb[3]))
            moved.append(i)
    return moved


def solve(shot, t0, t1, obs, first=False):
    """Fix one still shot in place. Returns a note for the log, or None when nothing had to change."""
    rec = info(shot)
    if not rec or shot.get('layout') == 'off':
        return None
    still = shot.get('type') == 'still'        # a clip or a talking shot is re-cropped by the compositor instead
    dur = t1 - t0
    if not overlaps(shot, t0, t1, obs) and not first:
        return None
    keep = {k: shot.get(k) for k in ('frame', 'zoom', 'move')}
    zoom = shot.get('zoom')
    hero = bool(zoom and zoom[0] > zoom[1] + .05)
    if zoom and (not hero or not still):       # a hand-set constant zoom was a manual version of this solver
        shot.pop('zoom')
        hero = hero and still
    if first and hero and not overlaps(shot, t0, t1, obs):
        return None
    # the spec's camera move first; if its 8% push eats the room, the gentler slide
    moves = [shot.get('move')] + (['pan-left'] if still and shot.get('move', 'push') in ('push', 'pull') else [])
    for mv, (lo, hi) in [(m, b) for m in moves for b in _bands(obs)]:
        if mv:
            shot['move'] = mv
        shot.pop('frame', None)
        fr = _frame_for(rec['box'], lo, hi, shot, dur)
        if not fr:
            continue
        if fr[0] > 1 and still:
            shot['frame'] = fr
        elif fr[0] > 1:
            shot['zoom'] = [fr[0], fr[0], fr[1], .1]
        if hero:                    # open on the face as big as the free band allows, then ease out
            x0, y0, x1, y1 = apply_frame(rec['box'], fr if fr[0] > 1 else None)
            z0 = min(zoom[0], (hi - lo - 2 * PAD) / H / (y1 - y0), 1.0 / (x1 - x0))
            if z0 < 1.06:
                shot.pop('zoom', None)
            else:
                cy = min((hi - PAD) / H - (y1 - y0) * z0 / 2, max((lo + PAD) / H + (y1 - y0) * z0 / 2, (lo + hi) / 2 / H))
                a = ((y0 + y1) / 2 * z0 - cy) / (z0 - 1)
                shot['zoom'] = [round(z0, 2), 1.0, round(min(1.0, max(0.0, a)), 3), zoom[3]]
        left = overlaps(shot, t0, t1, obs)
        if not left:
            return f'face kept clear: frame {fr}' + (f', open zoom {shot["zoom"]}' if hero and shot.get('zoom') else '')
    for k, v in keep.items():       # no crop clears it: put the spec's own framing back and let preflight report it
        if v is None:
            shot.pop(k, None)
        else:
            shot[k] = v
    return None


def auto(shots, bounds, cards, caps, cap_pref='lower'):
    """shots: spec shots in time order; bounds: [t0, t1, ...] seconds. cards: [(s, e, kind, params)] edited in place.
    Returns the list of notes (what was changed)."""
    notes = []
    for i, (s, e, kind, p) in enumerate(cards):
        q, n = fit_card(kind, p)
        if n:
            cards[i] = (s, e, kind, q)
            notes.append(f'{kind} card at {s:.2f}s {n}')
    for k, sh in enumerate(shots):
        obs = obstacles(bounds[k], bounds[k + 1], cards, caps, shots[k].get('cap_zone') or cap_pref)
        if info(sh) and overlaps(sh, bounds[k], bounds[k + 1], obs) and \
                lower_cards(cards, bounds[k], bounds[k + 1]):
            obs = obstacles(bounds[k], bounds[k + 1], cards, caps, shots[k].get('cap_zone') or cap_pref)
        n = solve(sh, bounds[k], bounds[k + 1], obs, first=k == 0)
        if n:
            notes.append(f'shot {k} ({os.path.basename(sh.get("img") or sh.get("src") or "")}) {n}')
    return notes

#@@ FILE vstudio/montage.py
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

#@@ FILE vstudio/picker.py
"""Which format to make next, from our own view counts.

  python3 social/studio/vstudio pick v1          ranking for the 12 PM ad
  python3 social/studio/vstudio pick v2          ranking for the 6 PM rankings video

Views come from godsquad/SCOREBOARD.md, the format of each post from godsquad/formats.json. With 1-4 posts a format,
the plain average lies, so each one is pulled toward the slot's average until it has earned its own number (2 posts
worth of pull), on a log scale (one lucky post counts less). The pick is a weighted draw: the best format wins most days
and thin ones still get tried. Same date = same pick, so every bot that asks gets the same answer.
"""
import datetime, json, math, os, random, re

HERE = os.path.dirname(os.path.abspath(__file__))
SQUAD = os.path.normpath(os.path.join(HERE, '..', '..', 'godsquad'))
PULL = 2          # posts' worth of pull toward the slot average
MIN_SD = .18      # log10: about 1.5x either way, the spread between posts of one format


def views(board):
    """{slug: total views, newest reading}. Rows of one video on one day are added up; an 'all' row replaces them."""
    tot = {}
    for ln in board.splitlines():
        c = [x.strip().strip('*') for x in ln.strip().strip('|').split('|')]
        if len(c) < 5 or not re.match(r'\d{4}-\d\d-\d\d$', c[0]) or not c[4].replace(',', '').isdigit():
            continue
        slug = re.split(r'[ *(]', c[1])[0]
        n = int(c[4].replace(',', ''))
        day, val = tot.get(slug, ('', 0))
        if c[2] == 'all':
            tot[slug] = (c[0], n)
        elif day == c[0]:
            tot[slug] = (day, val + n)
        elif not day or c[0] > day:
            tot[slug] = (c[0], n)
    return {k: v for k, (_, v) in tot.items()}


def rank(slot, tags, seen, date=None):
    """[{format, n, avg, est, low, high, share}], best estimate first; share = how often the draw picks it."""
    fm = {f: [] for f in tags['formats'][slot]}
    for p in tags['posts']:
        if p['slot'] == slot and p['slug'] in seen and p['format'] in fm:
            fm[p['format']].append(math.log10(max(1, seen[p['slug']])))
    every = [x for v in fm.values() for x in v]
    if not every:
        return [], None
    # each format counts once, so four posts of a weak format don't drag down one never tried
    means = [sum(v) / len(v) for v in fm.values() if v]
    mu = sum(means) / len(means)
    dev = [(x - sum(v) / len(v)) ** 2 for v in fm.values() for x in v if len(v) > 1]
    free = sum(len(v) - 1 for v in fm.values() if len(v) > 1)
    sd = max(MIN_SD, math.sqrt(sum(dev) / free) if free else MIN_SD)
    between = max(sd, math.sqrt(sum((m - mu) ** 2 for m in means) / max(1, len(means) - 1)) if len(means) > 1 else sd)
    post = {f: ((mu * PULL + sum(v)) / (PULL + len(v)), between / math.sqrt(1 + len(v) * PULL / 2)) for f, v in fm.items()}
    rnd = random.Random(f'{slot}{date or datetime.date.today().isoformat()}')
    draw = lambda r: max(post, key=lambda f: r.gauss(*post[f]))
    pick = draw(rnd)
    r2 = random.Random(1)
    wins = [draw(r2) for _ in range(4000)]
    rows = [{'format': f, 'n': len(fm[f]), 'avg': round(10 ** (sum(fm[f]) / len(fm[f]))) if fm[f] else None,
             'est': round(10 ** m), 'low': round(10 ** (m - 1.28 * s)), 'high': round(10 ** (m + 1.28 * s)),
             'share': round(100 * wins.count(f) / len(wins))} for f, (m, s) in post.items()]
    return sorted(rows, key=lambda r: -r['est']), pick


def show(slot, date=None, log=print):
    tags = json.load(open(os.path.join(SQUAD, 'formats.json')))
    seen = views(open(os.path.join(SQUAD, 'SCOREBOARD.md')).read())
    rows, pick = rank(slot, tags, seen, date)
    if not rows:
        log(f'no numbers yet for {slot}'); return None
    log(f'{"format":<22}{"posts":>6}{"typical":>9}{"expect":>8}{"80% range":>14}{"picked":>8}')
    for r in rows:
        log(f'{r["format"]:<22}{r["n"]:>6}{r["avg"] or "-":>9}{r["est"]:>8}{str(r["low"]) + "-" + str(r["high"]):>14}{r["share"]:>7}%')
    log(f'\nmake today: {pick}  ({tags["formats"][slot][pick]})')
    n = sum(r['n'] for r in rows)
    if n < 20:
        log(f'only {n} posts behind this: a lean, not a law. A core EARLY trend or a real news peg can beat it')
    left = [k for k in seen if k.startswith('gs-') and k not in {p['slug'] for p in tags['posts']} | set(tags.get('not_ours', []))]
    if left:
        log('no format tag yet (add to formats.json): ' + ', '.join(left))
    return pick

#@@ FILE vstudio/pipeline.py
"""The production line for one video: what is done, what is next, and the post / fix / hold decision.

  python3 social/studio/vstudio next  <social/godsquad/DATE/v1>          the one next step, with its command
  python3 social/studio/vstudio brief <.../v1>                           the blind judge's prompt (paste it into a subagent)
  python3 social/studio/vstudio judge <.../v1> '{"fails":[{"item":"C1","why":"...","t":4.2}]}'     save a judge's answer
  python3 social/studio/vstudio posted <.../v1> tiktok=123 instagram=456 facebook=789              mark it scheduled

Why: a worker that restarts mid-run lost the thread for 11-14 hours on Dec 10, 13, 14 and 21 and missed the slot. The
whole state is in the video's folder, so whoever picks it up runs `next`, does that one step, and repeats
until it says DONE. Nothing depends on what a session remembers.

The verdict is math, not mood. One blind judge swings by about 10 points on the same video (Dec 10-21: 63/81, 90/83,
95/92, 85/75), so a score near the bar gets a second blind judge and the two are averaged. Truth items (A1-A5) are
never averaged away: one judge flagging one costs its full points. The best build is the one that posts, not the last.
"""
import datetime, glob, hashlib, json, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [p for p in (HERE, os.path.dirname(HERE)) if p not in sys.path]
from preflight import GATE, POINTS  # noqa: E402

BAR = 80
GRAY = (68, 90)          # one judge in here is not enough evidence either way
MAX_BUILDS = 2           # first build + one fix round
SLOTS = {'v1': '12:00', 'v2': '18:00'}
ITEMS = '|'.join(POINTS)


def _load(p, default=None):
    try:
        with open(p) as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def paths(d):
    d = os.path.abspath(d if os.path.isdir(d) else os.path.dirname(d))
    spec = os.path.join(d, 'spec.json')
    s = _load(spec, {})
    out = os.path.normpath(os.path.join(d, s.get('out', 'out/video.mp4')))
    return d, spec, s, out


def build_id(d, spec):
    """Same spec + same voice = same build."""
    h = hashlib.sha1(json.dumps({k: v for k, v in spec.items() if k not in ('credits', 'title', 'own_brand', 'mna_prep')}, sort_keys=True).encode())   # posting-only keys stay out
    vo = os.path.normpath(os.path.join(d, (spec.get('voice') or {}).get('file') or 'vo.mp3'))
    if os.path.exists(vo):
        h.update(open(vo, 'rb').read())
    for sh in spec.get('shots', []):   # Dec 30: redrawn boards kept the old id and inherited the old judge's score
        for k in ('img', 'src'):
            f = os.path.normpath(os.path.join(d, sh[k])) if sh.get(k) else None
            if f and os.path.isfile(f):
                h.update(hashlib.sha1(open(f, 'rb').read()).digest())
    return h.hexdigest()[:8]


def keep_build(d, spec, out):
    """Called after each build: keep every version, so the best one can post even if the fix round made it worse."""
    b = build_id(d, spec)
    k = os.path.join(os.path.dirname(out), 'builds')
    os.makedirs(k, exist_ok=True)
    shutil.copy(out, os.path.join(k, b + '.mp4'))
    log = os.path.join(d, 'builds.json')
    bs = [x for x in _load(log, []) if x['id'] != b] + [{'id': b, 'at': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%MZ')}]
    json.dump(bs, open(log, 'w'), indent=1)
    shutil.copy(os.path.join(d, 'spec.json'), os.path.join(d, f'spec-{b}.json'))
    return b


# ---------------------------------------------------------------- verdict
def points(fails):
    return 100 - sum(POINTS.get(i, 0) for i in {f['item'] for f in fails})


def combine(judges):
    """[{'fails': [...]}, ...] -> average score, with any flagged truth item (A*) counted against every judge."""
    if not judges:
        return None
    truth = [f for j in judges for f in j.get('fails', []) if f['item'].startswith('A')]
    return round(sum(points(j.get('fails', []) + truth) for j in judges) / len(judges), 1)


def verdict(builds):
    """builds: [(id, [judge, ...]), ...] oldest first -> (action, build id, score, why)
    action: judge | judge again | fix | post | hold"""
    if not builds:
        return 'build', None, None, 'nothing built yet'
    b, js = builds[-1]
    if not js:
        return 'judge', b, None, 'no blind score yet'
    s = combine(js)
    if len(js) == 1 and GRAY[0] <= s < GRAY[1]:
        return 'judge again', b, s, f'{s} is inside the noise band {GRAY[0]}-{GRAY[1]}: get a second blind judge'
    scored = [(combine(j), k, i) for k, (i, j) in enumerate(builds) if j]
    best = max(scored)
    if best[0] >= BAR:
        return 'post', best[2], best[0], f'best build {best[2]} averages {best[0]} (bar {BAR})'
    if len(scored) < MAX_BUILDS:
        return 'fix', b, s, f'{s} is under {BAR}: one fix round'
    return 'hold', best[2], best[0], f'best of {len(scored)} judged builds is {best[0]}, under {BAR}'


def judges_of(d, b):
    return [_load(p, {}) for p in sorted(glob.glob(os.path.join(d, f'judge-{b}-*.json')))]


def save_judge(d, text):
    d, spec_p, spec, out = paths(d)
    j = json.loads(re.search(r'\{.*\}', text, re.S).group(0))
    fails = j.get('fails')
    if not isinstance(fails, list):
        raise SystemExit('judge answer needs a "fails" list (empty = a clean 100)')
    bad = [f.get('item') for f in fails if f.get('item') not in POINTS]
    if bad:
        raise SystemExit(f'unknown rubric item(s) {bad}: use {ITEMS}')
    b = build_id(d, spec)
    n = len(judges_of(d, b)) + 1
    json.dump(j, open(os.path.join(d, f'judge-{b}-{n}.json'), 'w'), indent=1, ensure_ascii=False)
    return b, n, points(fails)


BRIEF = '''You are a blind judge of one short vertical video. You did not make it. Do not read any other file in its folder
(no spec, no report, no other judge) and do not ask the maker anything.

Watch:  {mp4}
Sheet:  {sheet}   (frames every 0.5 s for 3 s, then every 2 s, with the words being said)
Post text: {caps}
Rubric: {rubric}

How: read the rubric, look at the sheet, pull extra full-size frames with ffmpeg wherever something looks off, and
transcribe the audio (faster-whisper small.en) to check every word. Score only what a viewer sees or hears. An item
fails only when you can point at the second and say what is wrong; taste is not a fail. Items about posting settings
(A4, B3, F3) are not visible here: leave them out.

Answer with JSON only:
{{"fails": [{{"item": "C1", "t": 4.2, "why": "rank card covers his mouth"}}], "best": "strongest moment", "worst": "weakest moment"}}
Allowed items: {items}. No fails = {{"fails": []}}.'''


def brief(d):
    d, _, _, out = paths(d)
    caps = ', '.join(sorted(glob.glob(os.path.join(d, 'caption-*.txt')))) or '(not written yet: skip F1/F2 post-text checks)'
    return BRIEF.format(mp4=out, sheet=os.path.splitext(out)[0] + '.sheet.jpg', caps=caps, items=ITEMS,
                        rubric=os.path.normpath(os.path.join(HERE, '..', '..', 'RUBRIC.md')))


# ---------------------------------------------------------------- state machine
def _clock_left(d, now=None):
    v = (re.match(r'v\d', os.path.basename(d)) or [''])[0]   # v2b / v1-math use their kind's slot
    m = re.search(r'(\d{4}-\d\d-\d\d)', d)
    if v not in SLOTS or not m:
        return ''
    try:
        from zoneinfo import ZoneInfo
        tz = ZoneInfo('America/New_York')
    except Exception:
        return ''
    slot = datetime.datetime.strptime(f'{m.group(1)} {SLOTS[v]}', '%Y-%m-%d %H:%M').replace(tzinfo=tz)
    left = (slot - (now or datetime.datetime.now(tz))).total_seconds() / 3600
    if left < 0:
        return f'{SLOTS[v]} ET slot passed {-left:.1f} h ago: use the next free window tonight or tomorrow (slots.py)'
    return f'{left:.1f} h to the {SLOTS[v]} ET slot'


def _slot_taker(d):
    """Another folder of the same day + kind (v2 vs v2-sat) already holds the slot on every network
    (Dec 31: ZEUS's v2 brief still read VOICE ~300 cr after v2-sat took 6 PM). Returns its name or ''."""
    import schedule
    base = os.path.basename(os.path.normpath(d))
    kind = (re.match(r'v\d', base) or [''])[0]
    if not kind:
        return ''
    par = os.path.dirname(os.path.normpath(d))
    for g in sorted(glob.glob(os.path.join(par, kind)) + glob.glob(os.path.join(par, kind + '-*'))):
        if os.path.normpath(g) == os.path.normpath(d):
            continue
        x = _load(os.path.join(g, 'posted.json'), {}) or {}
        if not x.get('moved_to') and all(x.get(k) for k in schedule.nets_of(g)):
            return os.path.basename(g)
    return ''


def status(d, analyze=None):
    """(stage, what to do, command)"""
    d, spec_p, spec, out = paths(d)
    me = 'python3 social/studio/vstudio'
    rel = os.path.relpath(d, os.path.normpath(os.path.join(HERE, '..', '..', '..')))
    ids = _load(os.path.join(d, 'posted.json'), {}) or {}
    import schedule
    if ids and all(ids.get(n) for n in schedule.nets_of(d)):
        return 'DONE', 'scheduled: ' + ', '.join(f'{k} {v}' for k, v in ids.items()), ''
    if ids:   # Dec 27: one id used to read as DONE, so a restart between creates left IG/FB unscheduled
        net, what = schedule.next_step(d)
        return 'POST', 'PART-SCHEDULED, finish it now: ' + what, f'{me} schedule {rel}'
    rep = os.path.join(d, 'report.md')
    if os.path.exists(rep) and re.search(r'\b(HELD|POSTED|SCHEDULED|DEFERRED)\b', open(rep).read()[:900]):
        return 'DONE', 'report.md closes this video', ''
    if not spec:
        return 'SPEC', 'no spec.json: write the script + spec (README "Story rules"; stills from one set)', f'{me} stills'
    vo = os.path.normpath(os.path.join(d, spec['voice']['file']))
    words = os.path.normpath(os.path.join(d, spec['voice'].get('words') or 'words.json'))
    b = build_id(d, spec)
    taker = '' if os.path.exists(os.path.join(d, 'builds.json')) else _slot_taker(d)
    if taker:   # spend nothing on a slot that is already filled
        return 'SLOT TAKEN', f'{taker} already holds this slot on every network. Buy no voice: park this spec for the next open slot (write BANK.md), or move it with schedule --date/--at once built', ''
    built = os.path.exists(out) and _load(os.path.splitext(out)[0] + '.report.json', {}).get('build') == b
    if not built:
        if analyze is None:
            from preflight import analyze
        r = analyze(spec_p)
        if r['score_max'] < GATE:
            return 'FIX SPEC', f'best possible score is {r["score_max"]} (need {GATE}+): ' + '; '.join(f'{f["item"]} {f["msg"]}' for f in r['fails'])[:900], f'{me} preflight {rel}/spec.json --fix'
        if not os.path.exists(vo):
            return 'VOICE', f'script passes preflight at {r["score_max"]}: buy ONE Liam take (about {r["voice_credits_est"]} credits), save {rel}/vo.mp3 + words.json (word timings), commit both right away', f'{me} hear {rel}/spec.json'
        if not os.path.exists(words):
            return 'WORDS', 'vo.mp3 has no word timings', f'{me} hear {rel}/spec.json --save'
        return 'BUILD', f'preflight {r["score_max"]}', f'{me} build {rel}/spec.json'
    bs = [x['id'] for x in _load(os.path.join(d, 'builds.json'), [])]
    act, bid, s, why = verdict([(i, judges_of(d, i)) for i in bs])
    if act in ('judge', 'judge again'):
        return 'JUDGE', why + ': start a fresh blind subagent with the brief, save its JSON', f"{me} brief {rel}   then   {me} judge {rel} '<json>'"
    if act == 'fix':
        fl = [f'{f["item"]} {f.get("t", "")}s {f.get("why", "")}' for j in judges_of(d, bid) for f in j.get('fails', [])]
        return 'FIX', why + '. Fix only these, touch nothing that passed: ' + '; '.join(fl)[:900], f'{me} build {rel}/spec.json'
    if act == 'post' and _load(os.path.join(d, 'schedule.json')):
        import schedule
        return 'POST', f'{why}. ' + schedule.next_step(d)[1], f'{me} schedule {rel}'
    if act == 'post':
        return 'POST', f'{why}. SCHEDULE NOW (Bekir, Dec 22: as soon as the judges pass, for the slot time; do not wait). File: {os.path.relpath(os.path.join(os.path.dirname(out), "builds", bid + ".mp4"), os.path.dirname(os.path.dirname(os.path.dirname(HERE))))}. AI labels on, cover at 1000 ms, first comment = the caption link. Host it, then {me} schedule {rel} --media <url> prints each call', f'{me} schedule {rel} --media <hosted url>'
    return 'HOLD', why + ': do not post. Write report.md with the word HELD and a REEVALUATIONS.md entry', ''


def show(d, log=print):
    st, what, cmd = status(d)
    left = '' if st == 'DONE' else _clock_left(os.path.abspath(d))
    log(f'{os.path.relpath(os.path.abspath(d))}: {st}' + (f'   ({left})' if left else ''))
    log('  ' + what)
    if cmd:
        log('  run: ' + cmd)
    return st


def posted(d, pairs):
    d = paths(d)[0]
    ids = dict(p.split('=', 1) for p in pairs)
    p = os.path.join(d, 'posted.json')
    json.dump({**_load(p, {}), **ids}, open(p, 'w'), indent=1)
    return ids




def ahead(root, start, days=3):
    """Which of the next `days` dates already have V1/V2 scheduled on all their networks (posted.json).
    Returns [(date, kind, 'done'|'part'|'built'|'brief'|'none')]. APOLLO/ATHENA read it first:
    'done' = skip; anything else = the next D-1 buffer to build (Dec 26: Dec 26+27 V1 were done, no build)."""
    import datetime as _dt, schedule
    d0 = _dt.date.fromisoformat(start)
    out = []
    for i in range(days):
        day = (d0 + _dt.timedelta(days=i)).isoformat()
        for kind in ('v1', 'v2'):
            f = os.path.join(root, day, kind)
            ids = _load(os.path.join(f, 'posted.json'), {})
            nets = schedule.nets_of(f)
            n = sum(1 for k in nets if ids.get(k))
            sib = [_load(os.path.join(g, 'posted.json'), {}) for g in sorted(glob.glob(f + '-*'))]   # Dec 27: two bots, one slot
            if any(all(x.get(k) for k in nets) and not x.get('moved_to') for x in sib): st = 'done'
            elif ids.get('moved_to'): st = 'moved->' + ids['moved_to']   # Dec 27: md-10x built for Dec 29, slot taken, posted Dec 30
            elif n == len(nets): st = 'done'
            elif n: st = 'part'
            elif os.path.exists(os.path.join(f, 'builds.json')): st = 'built'
            elif os.path.exists(os.path.join(root, day, 'brief.md')): st = 'brief'
            else: st = 'none'
            out.append((day, kind, st))
    return out

#@@ FILE vstudio/preflight.py
"""Preflight: score a video against RUBRIC.md from its spec, before any credits or render time are spent.

Every check here is a miss a blind critic really docked on a past video (Dec 10-21, 2026); the note next to each says
which. It reports ALL problems at once with the points they cost, instead of stopping at the first one, and gives the
best score the video can still get. A script with no voice yet is checked with estimated word timings, so the
expensive step (the ElevenLabs take) happens after the script is right, not before.

  python3 social/studio/vstudio preflight <spec.json> [--fix]     draft or voiced spec -> score, problems, fixes
  python3 social/studio/vstudio stills [set or mood word]         which Jake stills fit together

--fix writes the safe repairs into the spec (fictional label, CTA wording, punch beats on long holds).
"""
import glob, json, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.dirname(HERE)
sys.path[:0] = [p for p in (HERE, STUDIO) if p not in sys.path]
import engine, gfx, layout, voice  # noqa: E402

POINTS = {**{k: 5 for k in 'A1 A2 A3 A4 A5 B1 B2 B3 C1 C2 C3 C4 C5 D1 D2 E1 E2 E3'.split()}, 'F1': 3, 'F2': 3, 'F3': 4}
GATE = 90        # build refuses under this: critics find ~10 more points on top of what a spec shows, and the bar is 80
JOKE_SFX = re.compile(r'rimshot|ooh|scratch|womp|boing|fail|buzzer|laugh|gasp|crickets|ding|pop|aww|bonk|sad', re.I)
CONFLICT = re.compile(r"\b(wrong|trap|mistake|never|stop|lie|myth|vs\.?|beats?|lost|crash|why|secret|guess|roast(ed)?|froze|quit|"
                      r"blank|ghosted|panic(ked)?|worst|best|top|only|zero|no|nobody|dropped|tied|fail(ed)?|broke|paid|vibes|"
                      r"negative|half|twice|hundred|thousand|million|billion|trillion)\b", re.I)
PROMISE = re.compile(r"\b(get the job|land (the|an|your) (job|offer|internship)|guarantee|you will get|real interview question|100% free|"
                     r"completely free|no paywall)\b", re.I)
# words that got lost under the bed before (engine.clear_mix now catches and fixes this after the mix)
MISHEARD = {'elite': '"the lead" (Dec 21)', 'movers': '"David Hovers" (Dec 11)'}


def est_words(script):
    """Word timings for a script nobody has voiced yet. Fitted on 637 Liam words after pause tightening (Dec 10-21)."""
    out, t = [], 0.05
    for w in script.split():
        core = re.sub(r'\W', '', w)
        d = .059 + .058 * max(1, len(core))
        out.append([w, round(t, 3), round(t + d, 3)])
        t += d + (.163 if w[-1] in '.!?' else .129 if w[-1] in ',:;' else .059)
    return out


def _prev_specs(path, days=4):
    me = os.path.abspath(path)
    root = os.path.dirname(os.path.dirname(os.path.dirname(me)))
    out = []
    for p in sorted(glob.glob(os.path.join(root, '20??-??-??', 'v?', 'spec.json')), reverse=True):
        if p != me and p < me:
            out.append(p)
    return out[:days * 2]


def _cap(s):
    return s.get('type') == 'clip' and bool(re.search(r'(^|/)cap/|capture|sitecap', str(s.get('src'))))


def _events(shots, sec, cards, total):
    """Times when something new hits the eye: cuts, punch-ins, cards landing, end-card lines and beats."""
    ev = [0.0, total]
    for k, s in enumerate(shots):
        ev.append(sec[k])
        if s.get('punch_rel') is not None:
            ev.append(sec[k] + s['punch_rel'])
        z = s.get('zoom')
        if z and abs(z[0] - z[1]) > .05:
            ev.append(sec[k] + z[3])
    for s, e, kind, p in cards:
        ev.append(s)
        if kind == 'cta':
            at = p.get('line_at') or [0]
            ev += [s + a for a in at]
            t = s + max(at) + gfx.CTA_PULSE
            while t < e:
                ev.append(t); t += gfx.CTA_PULSE
    return sorted({round(min(max(x, 0), total), 2) for x in ev})


def quiet_lines(x, words, sr, gap=0.6, db=10.0):
    """Lines (words split at pauses or sentence ends) whose RMS sits `db` or more under the median line.
    A multi-voice track is stitched by hand (narrator + Jake + Maya); one take can arrive 25 dB quieter (Ep 11)."""
    import numpy as np
    lines, cur = [], []
    for w in words:
        if cur and (w[1] - cur[-1][2] > gap or cur[-1][0].endswith(('.', '?', '!'))) and len(cur) >= 3:
            lines.append(cur); cur = []
        cur.append(w)
    if cur:
        lines.append(cur)
    lev = []
    for ln in lines:
        seg = np.asarray(x[int(ln[0][1] * sr):int(ln[-1][2] * sr)], dtype=np.float64)
        if len(seg) > sr // 10:
            lev.append((' '.join(w[0] for w in ln), 20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-9)))
    if len(lev) < 3:
        return []
    med = float(np.median([l for _, l in lev]))
    return sorted([(t, med - l) for t, l in lev if med - l >= db], key=lambda r: -r[1])


def analyze(path, auto=True, words=None):
    spec = engine.load_spec(path)
    fails, warns, notes = [], [], []
    F = lambda item, msg, fix='': fails.append({'item': item, 'msg': msg, 'fix': fix})
    Wn = lambda item, msg, fix='': warns.append({'item': item, 'msg': msg, 'fix': fix})
    # ---- voice or estimate
    v = spec['voice']
    draft = words is None and not (os.path.exists(v['file'] or '') and v.get('words') and os.path.exists(v['words']))
    script = spec.get('script', '')
    if words is not None:
        vo_dur = words[-1][2]
    elif draft:
        words = est_words(script)
        vo_dur = words[-1][2] if words else 0
    else:
        x = voice.decode(v['file'], 8000)
        t = v.get('tighten', {'max_gap': .32, 'keep': .2})
        words = voice.load_words(v['words'])
        if t:
            x, words = voice.tighten(x, words, t.get('max_gap', .32), t.get('keep', .2), sr=8000, hold=t.get('hold'))
        vo_dur = len(x) / 8000
        quiet = quiet_lines(x, words, 8000)
        if quiet:
            F('V1', f'"{quiet[0][0][:40]}" is {quiet[0][1]:.0f} dB under the rest of the voice (Whisper and viewers lose it)',
              'raise that take before mixing (KUBRICK Ep 11: Maya\'s line came back at -52 dB RMS, QA heard nothing)')
    total = vo_dur + spec.get('tail', .5)
    said = ' '.join(w[0] for w in words)
    clock = engine.Clock(words, total)
    # ---- timeline
    try:
        order = sorted(spec['shots'], key=lambda s: clock(s.get('at', 0)))
        starts = [clock(s.get('at', 0)) for s in order]
        cards = engine.resolve_cards(spec, clock, words, order, starts)
        for s in order:
            if s.get('punch') is not None:
                clock(s['punch'])
        for s in spec.get('sfx', []):
            clock(s['at'])
    except (ValueError, IndexError) as e:
        return {'spec': path, 'draft': draft, 'score_max': 0, 'fails': [{'item': 'BUILD', 'msg': str(e), 'fix': 'fix the anchor word'}],
                'warns': [], 'auto': [], 'length': round(total, 1), 'words': len(words)}
    # ---- anchors (ATHENA, Dec 23): "w:Public." also matched the "public" in the hook line and flashed the
    # answer board in second 1. A shot that resolves earlier than the shot listed before it is almost always
    # an unnumbered anchor hitting an earlier copy of its word.
    listed = spec['shots']
    for k in range(1, len(listed)):
        a, b = listed[k - 1].get('at', 0), listed[k].get('at', 0)
        ta, tb = clock(a), clock(b)
        if tb < ta:
            ref = str(b)
            word = ref[2:].split('#')[0].rstrip('+-0123456789.') if ref.startswith('w:') else ref
            n = sum(1 for w in words if engine._norm(w[0]) == engine._norm(word.split('-')[0])) if ref.startswith('w:') else 0
            Wn('ANCH', f'shot {k} ({ref}) lands at {tb:.1f}s, before shot {k - 1} ({a}) at {ta:.1f}s'
               + (f': "{word}" is said {n}x' if n > 1 else ''), 'number the anchor, e.g. w:Word#2, or reorder the shots')
    starts[0] = 0.0
    sec = [round(x * 30) / 30 for x in starts] + [round(total * 30) / 30]
    shots = order
    for k, s in enumerate(shots):
        if s.get('type') == 'color' and s.get('todo'):   # APOLLO Dec 29: 10 'todo' color shots = 12 s of blank screen
            F('E1', f'shot {k} is a color shot still marked todo ("{str(s["todo"])[:40]}"): nothing on screen', 'add the card it describes, then delete "todo"')
        if s.get('type') == 'color' and s.get('board') and sec[k + 1] - sec[k] > 1.8:
            # ATHENA Jan 1 + Jan 2: ZEUS rank reveals as flat color shots failed "picture band moves" at render time
            Wn('E1', f'shot {k} is a flat color board ("{str(s["board"])[:30]}") held {sec[k + 1] - sec[k]:.1f}s: the QA band gate will fail it',
               'draw it as a rankboard still with move push (see social/godsquad/2027-01-02/boards.py)')
        if s.get('punch') is not None:
            s['punch_rel'] = clock(s['punch']) - sec[k]
    caps = engine.chunk_captions(words, spec.get('captions', {}), total, sec[1:-1])
    pref = spec.get('captions', {}).get('zone', 'lower')
    if auto and spec.get('auto_layout', True):
        notes = layout.auto(shots, sec, cards, caps, pref)
    missing = sorted({s.get('img') or s.get('src') for s in shots if (s.get('img') or s.get('src')) and
                      not os.path.exists(s.get('img') or s.get('src'))})

    # ---- acting: a typo in a mood would quietly play him deadpan; a new still without a rig only gets a camera move
    import acting
    from act import KEYS, MOODS
    for k, s in enumerate(shots):
        if s.get('type') != 'still' or s.get('act') is False or spec.get('act') is False or not layout.info(s):
            continue
        a = s.get('act'); m = a if isinstance(a, str) else a.get('mood') if isinstance(a, dict) else None
        if m and m not in MOODS and not any(re.search(q, m.lower()) for _, q in KEYS):
            Wn('ACT', f'shot {k}: mood "{m}" is not one he can play', 'use one of: ' + ', '.join(MOODS))
        if os.path.exists(s.get('img') or '') and not acting.rigged(s['img']) and acting.rig_row(s['img']).get('rig') is not False:
            Wn('ACT', f'shot {k}: {os.path.basename(s["img"])} has no rig, so he only gets a camera move', 'bash social/studio/jakerig/add.sh ' + os.path.basename(s['img']))

    # ---- measure every card once
    meas = []
    for s, e, kind, p in cards:
        gfx.FIT_LOG = []
        bb = layout.card_box(kind, dict(p, _m=len(meas)), 3.0)
        sizes, gfx.FIT_LOG = gfx.FIT_LOG, None
        meas.append((s, e, kind, p, bb, sizes))
    text_of = lambda p, kind: ' '.join(str(t[0] if isinstance(t, (list, tuple)) else t) for t in p.get('lines') or []) + ' ' + \
        ' '.join(str(p.get(k) or '') for k in ('rank', 'name', 'sub', 'change', 'header', 'note', 'l1', 'l2'))
    all_text = ' '.join(text_of(p, k) for _, _, k, p in cards)

    # ================= A truth
    stats = [(s, k, p) for s, e, k, p in cards if k in ('text', 'rank', 'title') and re.search(r'\d', text_of(p, k))
             and not re.search(r'fictional|level 1|min\b', text_of(p, k), re.I)]
    if stats and not any(p.get('source') for _, _, p in stats):
        # a calculator result shown over the calculator is its own source; a survey, a rank or a pay figure is not
        hard = any(k != 'text' or re.search(r'median|average|survey|salary|pay\b|rank|#\d|T-\d|\bof \d+', text_of(p, k), re.I) for _, k, p in stats)
        (F if hard else Wn)('A1', f'{len(stats)} number card(s) and no source on screen', 'add "source": "..." to the first number card (Dec 21)')
    m = PROMISE.search(said + ' ' + script + ' ' + all_text)
    if m:
        F('A2', f'banned promise or claim: "{m.group(0)}"', 'say what the tool does, never the result')
    jake = [s for s in shots if s.get('type') in ('still', 'clip', 'talk', 'puppet') and (layout.info(s) or 'jake' in str(s).lower())]
    if (jake or 'jake' in said.lower()) and not re.search(r'fictional', all_text, re.I):
        F('A5', 'no "Jake is fictional" line on screen', 'hook card: "note": "Jake is fictional · AI-generated" (Dec 10, 16, 21)')

    # ================= B hook
    early = [x for x in meas if x[0] <= 1.0]
    ht = ' '.join(re.sub(r'\b(jake is fictional|ai-generated)\b', '', text_of(p, k), flags=re.I) for _, _, k, p, _, _ in early)
    big = max((sz for x in early for t, sz in x[5]), default=0)
    if not early:
        F('B2', 'no text on screen in the first second', 'hook card from 0 with the number or the conflict in it')
    else:
        if not re.search(r'[\d$%]', ht) and not CONFLICT.search(ht) and '?' not in ht:
            F('B2', f'hook text has no number, conflict or question: "{ht.strip()}"', 'put the number or the twist in the hook line (Dec 21: held at 72)')
        elif big < 56:
            F('B2', f'hook text renders at {big}px', 'max 16 characters a line, 2-3 lines, or "sizes": [110, 150] (Dec 15: ~50px was docked)')
        elif big < 80:
            Wn('B2', f'hook text renders at {big}px (aim for 80+)', 'shorter lines, or "sizes"')
        if early[0][0] > .1:
            Wn('B1', f'hook card lands at {early[0][0]:.1f}s, not on frame 1', '"from": 0')
    first = shots[0]
    if first['type'] in ('still', 'clip', 'talk') and first['type'] == 'still' and not layout.info(first):
        Wn('B1', 'first frame is not a known Jake face', 'open on a library still or add its face box to faces.json')

    # ================= C picture
    hair = {}
    for k, s in enumerate(shots):
        obs = layout.obstacles(sec[k], sec[k + 1], cards, caps, shots[k].get('cap_zone') or pref)
        for what, (secs, worst) in layout.overlaps(s, sec[k], sec[k + 1], obs).items():
            if secs >= .35 and worst >= .08:
                F('C1', f'{what} covers {worst:.0%} of his face for {secs:.1f}s in shot {k} ({os.path.basename(s.get("img") or s.get("src") or "")}, {sec[k]:.1f}s)',
                  'use a still with the face higher or smaller (vstudio stills), or shorten the card')
        # KUBRICK Ep 10 (Dec 27): Ep 9's doc card brushed the top of Jake's hair at 3 s and passed, because the face box starts
        # at the brow. HAIR = the band above the brow (45% of the face height); a card sitting in it for 0.3 s+ is flagged,
        # and so is a card over a second face in the still (faces.json "others": Priya, Dev, Chloe).
        rec = layout.info(s)
        if rec and s.get('type', 'still') in ('still', 'talk'):
            n = max(1, int((sec[k + 1] - sec[k]) / .1))
            for i in range(n):
                t = (i + .5) * (sec[k + 1] - sec[k]) / n
                f = layout.face_px(s, t, sec[k + 1] - sec[k])
                fh = f[3] - f[1]
                for y0, y1, what, x0, x1, a, b in obs:
                    if what == 'caption' or not (a <= sec[k] + t < b):
                        continue
                    if min(f[2], x1) - max(f[0], x0) > .2 * (f[2] - f[0]) and y1 > f[1] - .45 * fh and y0 < f[1]:
                        hair.setdefault((k, what), [0, sec[k] + t])[0] += (sec[k + 1] - sec[k]) / n
            for ob in rec.get('others') or []:
                sh = dict(s, face=ob)
                for what, (secs, worst) in layout.overlaps(sh, sec[k], sec[k + 1], obs).items():
                    if secs >= .35 and worst >= .15 and what != 'caption':
                        Wn('C1', f'{what} covers {worst:.0%} of the second face in shot {k} for {secs:.1f}s', 'move the card off Priya/Dev/Chloe too')
    for (k, what), (secs, at) in hair.items():
        if secs >= .3:
            Wn('C1', f'{what} sits on Jake\'s hair in shot {k} for {secs:.1f}s (from {at:.1f}s)', 'move the card up/down or start the shot tighter (Ep 9 doc card, Dec 25)')
    for i, a in enumerate(meas):
        for b in meas[i + 1:]:
            lap = min(a[1], b[1]) - max(a[0], b[0])
            if lap < .2 or not a[4] or not b[4]:
                continue
            ix = min(a[4][2], b[4][2]) - max(a[4][0], b[4][0]); iy = min(a[4][3], b[4][3]) - max(a[4][1], b[4][1])
            if ix > 0 and iy > 12:
                F('C1', f'{a[2]} card "{text_of(a[3], a[2]).strip()[:28]}" and {b[2]} card "{text_of(b[3], b[2]).strip()[:28]}" overlap {iy}px for {lap:.1f}s',
                  'different zones, or end one before the other starts')
        if a[2] == 'hook' and a[3].get('hide_captions') is False:
            F('C1', 'captions repeat the hook card under it', 'drop "hide_captions": false (Dec 16, 21)')
        # KUBRICK Ep 10: Ep 9 hid "Pencils down. He is free." under the associate's email (hide_captions on a notif)
        if a[2] not in ('hook', 'cta') and a[3].get('hide_captions'):
            lost = [c for c in caps if c[0] < a[1] - .1 and c[1] > a[0] + .1]
            if lost:
                Wn('C5', f'{a[2]} card at {a[0]:.1f}s hides {len(lost)} caption(s) of spoken words', 'drop "hide_captions" (captions move to the free band)')
    # KUBRICK Ep 10: "The car home." vanished: a text card held the lower band and the chat card the top band, so the
    # caption had nowhere to go (no card asked to hide it)
    for c in caps:
        mid = (c[0] + c[1]) / 2
        on = [(k_, p_) for s_, e_, k_, p_ in cards if s_ <= mid < e_]
        if any(p_.get('hide_captions', k_ == 'hook') or k_ == 'cta' for k_, p_ in on):
            continue
        busy = {p_.get('zone') for k_, p_ in on if not p_.get('caps_free')}
        busy |= {'lower'} if busy & {'low', 'under'} else set()
        if 'lower' in busy and ('top' in busy or 'center' in busy):
            Wn('C5', f'caption "{c[2]}" at {c[0]:.1f}s has no free band (cards fill top and lower)', 'end one card earlier')
    for s, e, kind, p, bb, sizes in meas:
        k = max(i for i, x in enumerate(sec[:-1]) if x <= s + .05)
        if _cap(shots[k]) and bb and kind in ('text', 'title', 'rank') and bb[1] < 1100 and bb[3] > 420 and not p.get('caps_free'):
            Wn('C1', f'{kind} card "{text_of(p, kind).strip()[:30]}" sits on the site capture and cuts its text', 'zone "low" (under the window) or a color shot behind it (Dec 10, 13)')
        if bb and bb[3] > layout.UI_BOTTOM + 4:
            F('C2', f'{kind} card "{text_of(p, kind).strip()[:30]}" ends at y={bb[3]}, under the app caption', 'shorter lines or fewer of them')
        if bb and bb[2] > 960 and bb[3] > 1100:
            F('C2', f'{kind} card "{text_of(p, kind).strip()[:30]}" reaches x={bb[2]}, under the like/share buttons', 'zone "lower"')
        small = [(t, z) for t, z in sizes if z < 34 and not str(t).lower().startswith('source') and t not in (p.get('source'), p.get('header'))]
        if small:
            F('C4', f'{kind} card text at {small[0][1]}px: "{small[0][0][:40]}"', 'shorter text or a bigger size (34px minimum)')
    _stills(shots, sec, words, said, path, F, Wn, series=bool(spec.get('series')))
    if spec.get('series'):
        _fresh(shots, path, F, Wn)
    for s, e, txt, hl in caps:
        bare = txt.strip()
        if engine._norm(bare) in engine.STOP and len(bare.split()) == 1:
            hidden = any(a <= s < b and (k in ('cta', 'hook')) for a, b, k, p in cards)
            if not hidden:
                F('C4', f'orphan caption "{bare}" at {s:.1f}s', 'add a "phrases" pair that keeps it with the next word (Dec 13)')

    # ================= D audio
    for w in words:
        if engine._norm(w[0]) in MISHEARD:
            Wn('D1', f'"{w[0]}" has been heard as {MISHEARD[engine._norm(w[0])]}', 'the build listens to the mix and clears it; an easier word is safer')
            break
    for q in spec.get('sfx', []):
        t = clock(q['at'])
        hit = next((w for w in words if w[1] - .06 <= t <= w[1] + .1), None)
        prev_end = max((w[2] for w in words if w[2] <= t + .02), default=0)
        if hit and q.get('gain', 1) >= .7 and t - prev_end < .25 and t > .3:
            Wn('D1', f'{os.path.basename(q["file"])} lands on the word "{hit[0]}" at {t:.1f}s and can mask it', 'anchor it to the end of the punchline word (Dec 11)')

    # ================= E pacing
    lo, hi = spec.get('length', [25, 60])
    if not lo <= total <= hi:
        (Wn if draft and lo - 1.5 <= total <= hi + 2 else F)('E2', f'{"about " if draft else ""}{total:.1f}s long, outside {lo}-{hi}s',
                                                            f'{"add" if total < lo else "cut"} about {abs((lo + 2 if total < lo else hi - 2) - total) * 2.3:.0f} words')
    silent = total - words[-1][2]
    if silent > spec.get('max_tail', 1.5) + 1e-6:
        F('E1', f'{silent:.1f}s of silence after the last word', '"tail": 0.8')
    ev = _events(shots, sec, cards, total)
    for a, b in zip(ev, ev[1:]):
        k = max(i for i, x in enumerate(sec[:-1]) if x <= a + 1e-6)
        moving = shots[k]['type'] in ('clip', 'talk')      # a recording or a talking shot moves by itself
        if b - a > (3.4 if moving else 2.6):
            (F if b - a > (4.8 if moving else 3.8) else Wn)('E1', f'nothing new on screen from {a:.1f}s to {b:.1f}s ({b - a:.1f}s, "{" ".join(w[0] for w in words if a <= w[1] < b)[:44]}")',
                                                         'add a cut or a "punch" on the key word in there')
    run, worst_run = 0.0, 0.0
    for k, s in enumerate(shots):
        run = run + sec[k + 1] - sec[k] if _cap(s) else 0.0
        worst_run = max(worst_run, round(run, 1))
    jokes = [q for q in spec.get('sfx', []) if JOKE_SFX.search(os.path.basename(q['file']))]
    if worst_run > 6.0:       # docked in 4 of the 10 ads that did it; the two with real jokes on both sides got away with it
        (F if len(jokes) < 2 else Wn)('E3', f'{worst_run}s of site screens in a row', 'cut to a Jake reaction inside it, 6 s at most (Dec 11, 16, 21)')
    if len(jokes) < 2:
        Wn('E3', f'{len(jokes)} joke beat(s)', 'two real jokes with a sound on each punchline (Dec 11: "one joke only")')

    # ================= F packaging
    nrm = lambda t: re.sub(r"[^a-z0-9 ]", '', t.lower().replace('-', ' ')).split()
    for s, e, kind, p in cards:
        if kind == 'hook':
            t = nrm(' '.join(x if isinstance(x, str) else x[0] for x in p.get('lines', [])))
            if t and ' '.join(t) not in ' '.join(nrm(said)):
                (Wn if p.get('lint_ok') else F)('F1', f'hook card "{" ".join(t)}" is not what the voice says', 'same words on screen and in the voice (Dec 14)')
    txt_all = said + ' ' + script
    if not re.search(r'm\s*-?\s*(n|and|&)\s*-?\s*a\s*-?\s*prep\s*(dot|\.)\s*com|mnaprep', txt_all, re.I):
        F('F2', 'the voice never says the site', 'last line: "Try Level 1 free, five minutes: mnaprep dot com slash play." (docked in all 3 rounds Dec 21)')
    ctas = [p for _, _, k, p in cards if k == 'cta']
    ct = ' '.join(text_of(p, 'cta') for p in ctas)
    if not ctas or 'mnaprep.com' not in ct or 'PREP' not in ct:
        F('F2', 'end card needs Comment "PREP" and mnaprep.com/play', '--fix writes it')
    for f in glob.glob(os.path.join(spec['_base'], 'caption-*.txt')):
        t = open(f).read()
        if 'mnaprep.com' not in t:
            F('F2', f'{os.path.basename(f)} has no mnaprep.com line', 'Play Level 1 free: mnaprep.com/play (link in bio)')
        elif 'PREP' not in t:
            Wn('F2', f'{os.path.basename(f)} does not ask for Comment PREP')

    items = {f['item'] for f in fails}
    score = 100 - sum(POINTS.get(i, 0) for i in items)
    if missing:
        warns.append({'item': 'FILES', 'msg': f'{len(missing)} file(s) not there yet: ' + ', '.join(os.path.basename(x) for x in missing[:6]), 'fix': ''})
    return {'spec': path, 'draft': draft, 'score_max': score, 'fails': fails, 'warns': warns, 'auto': notes,
            'length': round(total, 1), 'words': len(words), 'voice_credits_est': len(script) // 2 if draft else None}


def _stills(shots, sec, words, said, path, F, Wn, series=False):
    """C3: banned, repeated, mixed rooms/clothes, and Jake staring at us silently while "he" talks."""
    d = layout.db()
    banned, faces = d.get('_banned', {}), d.get('_faces', {})
    use = {}
    first_person = len(re.findall(r"\b(I|I'm|I've|my|me)\b", said)) >= 3
    for k, s in enumerate(shots):
        b = os.path.basename(s.get('img') or '')
        if b in banned:
            F('C3', f'{b} is banned: {banned[b]}', 'pick another (vstudio stills)')
        if b in faces:
            if not (use.get(b) and use[b][-1] == k - 1):      # two shots in a row on one still = one longer shot
                use.setdefault(b, []).append(k)
            else:
                use[b][-1] = k
            if faces[b].get('warn'):
                Wn('C3', f'{b}: {faces[b]["warn"]}')
            talk = sum(max(0, min(w[2], sec[k + 1]) - max(w[1], sec[k])) for w in words)
            if first_person and s['type'] == 'still' and faces[b]['look'] == 'camera' and talk > 1.6 and b not in banned:
                F('C3', f'Jake looks at us with a still mouth for {talk:.1f}s of his own line (shot {k}, {b})', 'a still where he looks at the phone/laptop, or a talking shot (Dec 10, 11, 21)')
        elif s['type'] == 'still' and s.get('img') and 'jake' in s['img'].lower():
            Wn('C3', f'{b} has no face box, so cards cannot avoid his face', 'vstudio faces <still>, then add it to faces.json')
    rep = sum(len(v) - 1 for v in use.values())
    if rep >= 2:
        F('C3', f'{rep} repeated shots ({", ".join(k for k, v in use.items() if len(v) > 1)})', 'one reaction per beat: vstudio stills lists unused ones in the same set (Dec 12-15)')
    elif rep:
        Wn('C3', f'{", ".join(k for k, v in use.items() if len(v) > 1)} is used twice')
    outfits = {faces[b]['outfit'] for b in use}
    sets = {}
    for b in use:
        sets.setdefault(faces[b]['set'], []).append(b)
    if series and (len(outfits) > 1 or len(sets) > 2):   # story episodes move through rooms on purpose (Bekir, Dec 23: "switch up the shots of jake")
        Wn('C3', f'{len(sets)} sets, {len(outfits)} outfit notes: check by eye that Jake wears the same clothes')
    elif len(outfits) > 1:
        F('C3', f'Jake changes clothes: {", ".join(sorted(outfits))}', 'one outfit per video (Dec 10, 11)')
    elif len(sets) > 2:
        F('C3', f'{len(sets)} different rooms/lights: ' + '; '.join(f'{k} ({", ".join(v)})' for k, v in sets.items()), 'stay in two sets at most (docked Dec 11, 14, 15, 21)')
    if use:
        hook = next(iter(use))
        for p in _prev_specs(path, 2)[:3]:
            try:
                s0 = json.load(open(p))['shots'][0]
            except (OSError, ValueError, KeyError, IndexError):
                continue
            if os.path.basename(s0.get('img') or '') == hook:
                Wn('B3', f'same opening still as {"/".join(p.split(os.sep)[-3:-1])} ({hook}): the covers look identical in the feed', 'open on another face')
                break


BRIGHT_MIN = 0.30   # mean luma of a series shot's still (0-1)


def _jake_media(spec_path):
    """every Jake still/clip an episode spec (and its shots.json) uses, by file name"""
    out, base = set(), os.path.dirname(spec_path)
    try:
        sp = json.load(open(spec_path))
    except (OSError, ValueError):
        return out
    for s in sp.get('shots', []):
        for k in ('img', 'src'):
            v = str(s.get(k) or '')
            if '/lib/jake' in v or ('/lib/shots/' in v and 'jake' in v):
                out.add(os.path.basename(v) if k == 'img' else v.split('/lib/shots/')[-1].split('/')[0])
    try:
        for s in json.load(open(os.path.join(base, 'shots.json'))).get('shots', []):
            v = str(s.get('direct') or s.get('init') or '')
            if s.get('jake', True) and '/lib/jake' in v:
                out.add(os.path.basename(v))
    except (OSError, ValueError):
        pass
    return out


def _fresh(shots, path, F, Wn):
    """FRESH (Bekir, Dec 23, on Ep 6: "u are using alot of the same shots ... switch up the shots of jake"):
    a series episode (spec "series": true) reuses no Jake still/clip of the last 3 episodes and shows >= 4 distinct Jake angles."""
    me = os.path.abspath(path)
    root = os.path.dirname(os.path.dirname(os.path.dirname(me)))
    prev = [p for p in sorted(glob.glob(os.path.join(root, '20??-??-??', 'ep*', 'spec.json'))) if p < me and p != me][-3:]
    mine = _jake_media(me)
    old = set().union(*[_jake_media(p) for p in prev]) if prev else set()
    again = sorted(mine & old)
    if again:
        F('C3', f'Jake shots reused from the last 3 episodes: {", ".join(again)}', 'new stills/angles (FRESH rule, kubrick.md)')
    jake = {os.path.basename(str(s.get('img'))) for s in shots if '/lib/jake' in str(s.get('img') or '')}
    jake |= {m for m in mine if not m.endswith(('.jpg', '.png'))}
    if len(jake | mine) < 4:
        F('C3', f'only {len(jake | mine)} distinct Jake angles (min 4)', 'add a low angle / over-the-shoulder / profile / wide (FRESH rule)')
    # BRIGHT: Ep 6's night stills sat at 0.20-0.32 mean luma (aes 4.87); Ep 7's lit sets 0.36-0.56
    from PIL import Image, ImageStat
    base = os.path.dirname(me)
    for k, s in enumerate(shots):
        f = s.get('img') or (os.path.join(os.path.dirname(str(s.get('src'))), 'still.png') if s.get('src') else '')
        f = f if os.path.isabs(f) else os.path.join(base, f)
        if not f or not os.path.exists(f):
            continue
        lum = ImageStat.Stat(Image.open(f).convert('L').resize((270, 480))).mean[0] / 255
        if lum < BRIGHT_MIN:
            F('C3', f'shot {k} is underexposed (mean luma {lum:.2f} < {BRIGHT_MIN})', 'lift the exposure or pick a lit set (BRIGHT rule, kubrick.md)')
    _warp_gate(shots, base, F, Wn)


def _clip_motion(path, n=72):
    """(warp, own) of one clip's first n frames: what flicker/morph is left after following the motion, and how much
    things really move (vjudge)."""
    import cv2
    import vjudge
    cap, fr = cv2.VideoCapture(path), []
    fps = cap.get(cv2.CAP_PROP_FPS) or 24
    while len(fr) < n:
        ok, f = cap.read()
        if not ok:
            break
        fr.append(f)
    cap.release()
    if len(fr) < 3:
        return 0.0, 0.0
    m = vjudge.motion(fr, fps)
    return m['warp_err'], m['own']


RIG_WARP = 2.0   # worst per-shot warp of a rigged Living Jake still (Ep 7 + Ep 8 measured 1.1-2.4, median ~1.7)


def _warp_gate(shots, base, F, Wn):
    """WARP (KUBRICK Dec 24; made fair Dec 25). A series clip that is messier than a rigged still FAILS before the build,
    but only when the mess is more than its own movement explains. The first version failed every clip over RIG_WARP, so
    it threw out real running and walking (MiniMax H3's clean run: warp 5.8, motion 6.1) and taught the bots to ship
    near-still shots."""
    from director import warp_limit
    for k, s in enumerate(shots):
        if s.get('type') != 'clip' or not s.get('src'):
            continue
        f = s['src'] if os.path.isabs(s['src']) else os.path.join(base, s['src'])
        if not os.path.exists(f):
            continue
        w, own = _clip_motion(f)
        most = warp_limit(own, RIG_WARP)
        if w > most:
            F('C3', f'shot {k} clip warps {w:.2f} (> {most:.2f} for how much it moves, {own:.2f}): {"/".join(f.split(os.sep)[-3:-1])}',
              'another take (next seed), or a rigged still + camera move')


# ---------------------------------------------------------------- repairs
def fix(path):
    """Write the repairs that need no judgement into the spec. Returns what changed."""
    raw = json.load(open(path))
    r = analyze(path)
    done = []
    items = {f['item'] for f in r['fails']}
    cards = raw.setdefault('cards', [])
    if 'A5' in items:
        h = next((c for c in cards if c['kind'] == 'hook'), None)
        if h:
            h['note'] = 'Jake is fictional · AI-generated'
            done.append('fictional label under the hook')
    if 'F2' in items:
        cta = next((c for c in cards if c['kind'] == 'cta'), None)
        want = ['Comment "PREP" for the course', 'mnaprep.com/play', 'Level 1 · 5 min · free to start']
        if cta is not None and cta.get('lines') != want:
            cta['lines'] = want
            done.append('end card wording')
    for c in cards:
        if c['kind'] == 'hook' and c.get('hide_captions') is False:
            c.pop('hide_captions'); done.append('captions hidden under the hook')
    # a hold with nothing happening: punch in on the longest word in the middle of it
    spec = engine.load_spec(path)
    v = spec['voice']
    if v.get('words') and os.path.exists(v['words']) and os.path.exists(v['file']):
        for f in [x for x in r['fails'] + r['warns'] if x['item'] == 'E1' and 'nothing new' in x['msg']]:
            a, b = map(float, re.search(r'from ([\d.]+)s to ([\d.]+)s', f['msg']).groups())
            x = voice.decode(v['file'], 8000)
            t = v.get('tighten', {'max_gap': .32, 'keep': .2})
            words = voice.load_words(v['words'])
            if t:
                x, words = voice.tighten(x, words, t.get('max_gap', .32), t.get('keep', .2), sr=8000, hold=t.get('hold'))
            clock = engine.Clock(words, len(x) / 8000 + raw.get('tail', .5))
            mid = [(len(engine._norm(w[0])), i) for i, w in enumerate(words) if a + .8 <= w[1] <= b - .6]
            sh = [s for s in raw['shots'] if clock(s.get('at', 0)) <= a + .02]
            if mid and sh:
                s = max(sh, key=lambda q: clock(q.get('at', 0)))
                if s.get('type') == 'still' and s.get('punch') is None:
                    i = max(mid)[1]
                    s['punch'] = f'w:@{i}'
                    done.append(f'punch-in on "{words[i][0]}" at {words[i][1]:.1f}s')
    if done:
        json.dump(raw, open(path, 'w'), indent=1, ensure_ascii=False)
    return done


def show(r, log=print):
    log(f"preflight {'(draft, estimated timing) ' if r['draft'] else ''}{r['length']}s, {r['words']} words: "
        f"best possible score {r['score_max']}/100" + ('' if r['score_max'] >= GATE else f'  << under {GATE}: fix before building'))
    for f in sorted(r['fails'], key=lambda f: f['item']):
        log(f"  FAIL {f['item']:<3} -{POINTS.get(f['item'], 0)}  {f['msg']}\n            fix: {f['fix']}")
    for f in sorted(r['warns'], key=lambda f: f['item']):
        log(f"  warn {f['item']:<3}     {f['msg']}" + (f"  ({f['fix']})" if f['fix'] else ''))
    for n in r['auto']:
        log(f'  auto      {n}')


def stills(q=None, log=print, root=None):
    """Library stills by set, freshest (least recently used) first."""
    d = layout.db()
    root = root or os.path.join(STUDIO, '..', 'godsquad')
    last = {}
    for p in sorted(glob.glob(os.path.join(root, '20??-??-??', 'v?', 'spec.json'))):
        day = p.split(os.sep)[-3]
        for s in json.load(open(p)).get('shots', []):
            if s.get('img'):
                last[os.path.basename(s['img'])] = day
    by = {}
    for n, r in d.get('_faces', {}).items():
        if n in d.get('_banned', {}) or (q and q.lower() not in json.dumps(r).lower() + n.lower()):
            continue
        by.setdefault((r['set'], r['outfit']), []).append((last.get(n, ''), n, r))
    for (st, of), v in sorted(by.items(), key=lambda kv: -len(kv[1])):
        log(f'{st} / {of}')
        for day, n, r in sorted(v, key=lambda x: (x[0], x[1])):
            log(f"  {n:<34} looks {r['look']:<7} {r['mood']:<44} last used {day or 'never'}")
    return by


def run(path, do_fix=False, log=print, auto=True):
    t = time.time()
    if do_fix:
        for _ in range(3):
            ch = fix(path)
            for c in ch:
                log('  fixed: ' + c)
            if not ch:
                break
    r = analyze(path, auto=auto)
    r['secs'] = round(time.time() - t, 1)
    show(r, log)
    json.dump({k: v for k, v in r.items() if k != 'spec'}, open(os.path.join(os.path.dirname(os.path.abspath(path)), 'preflight.json'), 'w'),
              indent=1, ensure_ascii=False)
    return r

#@@ FILE vstudio/rankboard.py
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

#@@ FILE vstudio/schedule.py
"""Restart-proof scheduling for vstudio (ATHENA, Dec 27, 2026).

Why: worker restarts land between the three createScheduledPost calls. Dec 23 the IG/FB posts slipped a day;
Dec 27 the Dec 29 V1 sat half-scheduled for 12 h. And `next` used to call a video DONE once posted.json held ANY id.

How: `vstudio schedule <folder> --media <hosted url>` writes schedule.json once: the hosted file and the exact
createScheduledPost arguments for every network (one per call, never in parallel). Every later call (or `next`)
prints only the first network with no id yet, plus the duplicate check, so a fresh session after a restart just
does the next printed step. `vstudio posted` fills the ids; the video is DONE only when all its networks have one.

Networks (Bekir, Dec 31, 2026): TikTok and Facebook get every video. Instagram only gets videos that tie to M&A Prep:
spec.json `"mna_prep": false` keeps a general finance or market video off it (copygate.networks also catches clear cases).

    python3 social/studio/vstudio schedule social/godsquad/2026-12-29/v1 --media https://... [--date 2026-12-29] [--at 12:00]
    python3 social/studio/vstudio schedule social/godsquad/2026-12-29/v1          # what is still pending
"""
import datetime, glob, json, os, re, subprocess, sys

sys.path.insert(1, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from copygate import networks  # noqa: E402
SLOTS = {'v1': '12:00', 'v2': '18:00'}
BRAND, TZ = '7259200', 'America/New_York'
GAP_MIN = 10                     # IG + FB go 10 minutes after TikTok (README "Posting")


def _load(p, default=None):
    try:
        return json.load(open(p))
    except (OSError, ValueError):
        return default


def nets_of(folder, title=None):
    """The networks this video goes to, from spec.json."""
    spec = _load(os.path.join(folder, 'spec.json'), {}) or {}
    return networks(title or spec.get('title') or '', spec.get('mna_prep'))


def _plus(hhmm, minutes):
    t = datetime.datetime.strptime(hhmm, '%H:%M') + datetime.timedelta(minutes=minutes)
    return t.strftime('%H:%M')


def _offset(day, hhmm):
    """-05:00 or -04:00 for that New York date and time."""
    try:
        from zoneinfo import ZoneInfo
        dt = datetime.datetime.strptime(f'{day} {hhmm}', '%Y-%m-%d %H:%M').replace(tzinfo=ZoneInfo(TZ))
        o = dt.utcoffset().total_seconds() / 3600
        return f'{"-" if o < 0 else "+"}{abs(int(o)):02d}:00'
    except Exception:
        return '-05:00'


def first_link(text):
    """The mnaprep.com link from the caption's last lines, without '(link in bio)'."""
    for line in reversed(text.strip().split('\n')):
        m = re.search(r'mnaprep\.com[^\s)]*', line)
        if m:
            return m.group(0).rstrip('.,')
    return 'mnaprep.com/play'


def build_plan(folder, media, day=None, at=None, title=None, caption=None):
    """Every network's createScheduledPost arguments, from caption.txt + spec title."""
    kind = (re.match(r'v\d', os.path.basename(os.path.normpath(folder))) or [''])[0]   # v2b, v1-math -> v2, v1 (Dec 28)
    day = day or re.search(r'(\d{4}-\d\d-\d\d)', os.path.abspath(folder)).group(1)
    at = at or SLOTS.get(kind, '12:00')
    caption = caption if caption is not None else open(os.path.join(folder, 'caption.txt')).read().strip()
    spec = _load(os.path.join(folder, 'spec.json'), {}) or {}
    title = (title or spec.get('title') or caption.split('\n')[0])[:90]
    link = first_link(caption)
    plan = {'media': media, 'day': day, 'brand': BRAND, 'calls': {}}
    for net in networks(title, spec.get('mna_prep')):
        hhmm = at if net == 'tiktok' else _plus(at, GAP_MIN)
        info = {'autoPublish': True, 'draft': False, 'descendants': [], 'hasNotReadNotes': False,
                'media': [media], 'mediaAltText': [], 'videoCoverMilliseconds': 1000, 'shortener': False,
                'providers': [{'network': net}], 'text': caption,
                'publicationDate': {'dateTime': f'{day}T{hhmm}:00', 'timezone': TZ},
                'firstCommentText': '' if net == 'tiktok' else link}
        if net == 'tiktok':
            info['tiktokData'] = {'privacyOption': 'PUBLIC_TO_EVERYONE', 'commercialContentOwnBrand': spec.get('own_brand', True),   # a pure ranking sells nothing (VIRAL.md)
                                 
                                  'title': title, 'isAigc': True}
        elif net == 'instagram':
            info['instagramData'] = {'type': 'REEL', 'showReelOnFeed': True, 'isAiGenerated': True}
        else:
            info['facebookData'] = {'type': 'REEL', 'title': title}   # Metricool has no FB AI field (sent true Dec 29-31, came back false): the label rides in the mp4 (engine.ai_tag)
        plan['calls'][net] = {'blogId': BRAND, 'date': f'{day}T{hhmm}:00{_offset(day, hhmm)}',
                              'info': json.dumps(info, ensure_ascii=False)}
    return plan


def plan_path(folder):
    return os.path.join(folder, 'schedule.json')


def write_plan(folder, media, **kw):
    """Write schedule.json once. A second call with another media URL is refused: the first upload is the one
    already in use (re-hosting after a restart is how a day ends up with two different files)."""
    p = plan_path(folder)
    old = _load(p)
    if old and old.get('media') != media:
        raise SystemExit(f'schedule.json already uses {old["media"]}; delete it only if no network has an id yet')
    if not old:
        json.dump(build_plan(folder, media, **kw), open(p, 'w'), indent=1, ensure_ascii=False)
    elif kw.get('day') or kw.get('at'):
        replan(folder, day=kw.get('day'), at=kw.get('at'))
    return _load(p)


def replan(folder, day=None, at=None):
    """New time for the networks with no id yet; the file and the ids already made stay (Dec 29: a missed slot
    used to mean deleting schedule.json by hand)."""
    p = plan_path(folder)
    old = _load(p)
    fresh = build_plan(folder, old['media'], day=day or old['day'], at=at)
    for net in pending(folder):
        old['calls'][net] = fresh['calls'][net]
    old['day'] = fresh['day']
    json.dump(old, open(p, 'w'), indent=1, ensure_ascii=False)
    return old


def when_of(plan, net):
    """The planned New York time of one network's post (aware datetime)."""
    from zoneinfo import ZoneInfo
    t = json.loads(plan['calls'][net]['info'])['publicationDate']['dateTime']
    return datetime.datetime.fromisoformat(t).replace(tzinfo=ZoneInfo(TZ))


def scan(root, today=None, days=3, now=None):
    """Every video folder from (today - days) on that passed its judges or holds a plan but lacks an id on some
    network. [(folder, what)] -- the list a restarted or fresh session finishes first (Dec 29)."""
    from zoneinfo import ZoneInfo
    now = now or datetime.datetime.now(ZoneInfo(TZ))
    today = today or now.date()
    out = []
    for d in sorted(os.listdir(root)) if os.path.isdir(root) else []:
        try:
            day = datetime.date.fromisoformat(d)
        except ValueError:
            continue
        if day < today - datetime.timedelta(days=days):
            continue
        for kind in sorted(os.listdir(os.path.join(root, d))):
            f = os.path.join(root, d, kind)
            if not (re.match(r'v\d', kind) and os.path.isdir(f)):
                continue
            ids = _load(os.path.join(f, 'posted.json'), {}) or {}
            if ids.get('moved_to') or ids.get('held') or all(ids.get(n) for n in nets_of(f)):
                continue
            plan = _load(plan_path(f))
            if not plan and not ids:
                try:
                    import pipeline
                    if pipeline.status(f)[0] != 'POST':
                        continue
                except Exception:
                    continue
                out.append((f, 'judged, not hosted: host it, then vstudio schedule <folder> --media <url>'))
                continue
            left = pending(f)
            if plan and when_of(plan, left[0]) <= now + datetime.timedelta(minutes=10):
                out.append((f, f'{", ".join(left)} missing and the planned time has passed: pick the next free window '
                               f'(getScheduledPosts, up to 9:20 PM ET, else tomorrow), then vstudio schedule <folder> --date D --at HH:MM'))
            else:
                out.append((f, next_step(f)[1]))
    return out


def pending(folder):
    ids = _load(os.path.join(folder, 'posted.json'), {}) or {}
    plan = _load(plan_path(folder))
    nets = nets_of(folder)
    if plan:   # the plan may have been written with its own --title
        nets = [n for n in nets if n in plan['calls']]
    return [n for n in nets if not ids.get(n)]


def next_step(folder):
    """(net or None, text): the one call to make now, with the duplicate check first."""
    plan = _load(plan_path(folder))
    left = pending(folder)
    if not left:
        return None, 'every network has an id: DONE'
    if not plan:
        return 'host', (f'missing on {", ".join(left)}. Host the judged build (Higgsfield media_upload -> curl PUT with '
                        f'If-None-Match: * -> media_confirm), then run: vstudio schedule {folder} --media <url>')
    net = left[0]
    c = plan['calls'][net]
    when = json.loads(c['info'])['publicationDate']['dateTime']
    check = (f'FIRST getScheduledPosts brandId {plan["brand"]} for {plan["day"]} (tz {TZ}): if a {net} post at {when} '
             f'with this media/caption already exists, a restart hit after the create: record its id, do not create again.')
    return net, (f'{len(left)} left ({", ".join(left)}). {check}\nTHEN createScheduledPost (only {net}, alone):\n'
                 + json.dumps(c, ensure_ascii=False, indent=1)
                 + f'\nTHEN at once: vstudio posted {folder} {net}=<id>')


# ---------------------------------------------------------------- saved before posted (Jan 1, 2027)
# Jan 1 the noon video passed at 95 and was hosted at 4:46 AM, then createScheduledPost stopped on a permission
# prompt nobody answered. Nothing had been pushed, so the hourly FINISHER (another session, reads main) saw
# "nothing pending" until the slot was gone. So the plan goes to main BEFORE the first create call is printed.

def save(folder, msg, run=subprocess.run):
    """Commit this video's folder and push it to main. (ok, text). Only main is pushed: other branches are left alone."""
    try:
        return _save(folder, msg, run)
    except (OSError, subprocess.TimeoutExpired) as e:   # no git, or a pull/push that hangs: say so, never crash the posting step
        try:
            run(['git', '-C', os.path.abspath(folder), 'rebase', '--abort'], capture_output=True, text=True, timeout=30)
        except (OSError, subprocess.TimeoutExpired):
            pass
        return False, f'git did not finish: {e}'[:300]


def _save(folder, msg, run):
    folder = os.path.abspath(folder)
    def git(*a):
        return run(['git', '-C', folder, *a], capture_output=True, text=True, timeout=120)
    b = git('rev-parse', '--abbrev-ref', 'HEAD')
    if b.returncode:
        return False, 'not a git folder'
    if b.stdout.strip() != 'main':
        return False, f'on branch {b.stdout.strip()}, not main'
    r = git('add', '--', '.')
    if r.returncode:
        return False, r.stderr.strip()[-300:]
    if git('diff', '--cached', '--quiet', '--', '.').returncode:
        r = git('commit', '-qm', msg, '--', '.')
        if r.returncode:
            return False, (r.stderr or r.stdout).strip()[-300:]
    for _ in range(4):
        r = git('pull', '-q', '--rebase', '--autostash', 'origin', 'main')
        if r.returncode:
            git('rebase', '--abort')
            continue
        r = git('push', '-q', 'origin', 'HEAD:main')
        if not r.returncode:
            return True, 'on main'
    return False, r.stderr.strip()[-300:]


# ---------------------------------------------------------------- was every slot filled? (Jan 1, 2027)
# A scheduled task says "succeeded" as soon as it wakes its session, even if the video never posts.
# This reads the folders instead and calls an empty slot what it is: FAILED.

def _why(folder):
    for name, text in (('schedule.json', 'passed and hosted, but the posts were never made'),
                       ('builds.json', 'built, never booked'), ('spec.json', 'written, never built (or the build was never pushed)')):
        if os.path.exists(os.path.join(folder, name)):
            return text
    return 'no script'


def slots(root, day, now=None, grace=30):
    """[(kind, 'ok'|'held'|'FAILED'|'later', text)] for the noon and 6 PM video of one New York day."""
    from zoneinfo import ZoneInfo
    now = now or datetime.datetime.now(ZoneInfo(TZ))
    d0 = datetime.date.fromisoformat(day)
    out = []
    for kind, at in SLOTS.items():
        slot = datetime.datetime.fromisoformat(f'{day}T{at}:00').replace(tzinfo=ZoneInfo(TZ))
        if now < slot + datetime.timedelta(minutes=grace):
            out.append((kind, 'later', f'{at} not due yet')); continue
        best, text = 'FAILED', ''
        for back in range(-7, 8):   # a video moved from another day can fill this slot
            d = (d0 + datetime.timedelta(days=back)).isoformat()
            for f in sorted(glob.glob(os.path.join(root, d, kind + '*'))):
                if not os.path.isdir(f):
                    continue
                ids = _load(os.path.join(f, 'posted.json'), {}) or {}
                plan = _load(plan_path(f)) or {}
                if (ids.get('moved_to') or plan.get('day') or d) != day:
                    continue
                if d != day and not ids.get('moved_to') and abs((when_of(plan, next(iter(plan['calls']))) - slot).total_seconds()) > 3600:
                    continue   # yesterday's late video at 3 PM does not fill today's noon
                left = [n for n in nets_of(f) if not ids.get(n)]
                rel = f'{d}/{os.path.basename(f)}'
                if not left:
                    best, text = 'ok', f'{rel} booked on every network'
                elif best == 'FAILED' and (ids.get('held') or _held(f)):
                    best, text = 'held', f'{rel} held on purpose'
                elif best == 'FAILED':
                    some = len(left) < len(nets_of(f))
                    text = f'{rel}: ' + (f'missing on {", ".join(left)}' if some else _why(f))
        out.append((kind, best, text or 'no video folder for this slot'))
    return out


def _held(folder):
    p = os.path.join(folder, 'report.md')
    if not os.path.exists(p):
        return False
    with open(p) as f:
        return bool(re.search(r'\bHELD\b', f.read(900)))


def log_failed(log, day, rows):
    """One FAILED line per empty slot in runs.log, once. Returns the new lines."""
    old = ''
    if os.path.exists(log):
        with open(log) as f:
            old = f.read()
    new = []
    for kind, st, text in rows:
        key = f'SLOT FAILED {day} {SLOTS[kind]}'
        if st == 'FAILED' and key not in old:
            new.append(f'{key} ET ({kind}): {text}')
    if new:
        with open(log, 'a') as f:
            f.write(('' if not old or old.endswith('\n') else '\n') + '\n'.join(new) + '\n')
    return new

#@@ FILE vstudio/test_vstudio.py
"""python3 social/studio/vstudio/test_vstudio.py     (about 15 s, no render, no network, no credits)"""
import importlib.util, json, os, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import engine, layout, picker, pipeline, preflight, voice  # noqa: E402

SQUAD = os.path.normpath(os.path.join(HERE, '..', '..', 'godsquad'))
F = lambda *items: {'fails': [{'item': i} for i in items]}


class Verdict(unittest.TestCase):
    def test_noise_band_asks_for_a_second_judge(self):
        self.assertEqual(pipeline.verdict([('a', [F('C1', 'C2', 'E1')])])[0], 'judge again')      # 85
        self.assertEqual(pipeline.verdict([('a', [F('C1')])])[0], 'post')                         # 95
        self.assertEqual(pipeline.verdict([('a', [F('A1', 'B2', 'C1', 'C2', 'C3', 'D1', 'E3')])])[0], 'fix')

    def test_truth_items_are_never_averaged_away(self):
        self.assertEqual(pipeline.combine([F('A1', 'C1'), F()]), 92.5)      # A1 counts for both, C1 for one
        self.assertEqual(pipeline.combine([F('C1'), F('C1')]), 95)

    def test_best_build_posts_even_if_the_fix_made_it_worse(self):
        a, b = [F('C1', 'C2', 'E1'), F('C1', 'C2', 'E1', 'E3')], [F('A1', 'B2', 'C2', 'D1', 'E3', 'C1', 'C3')]
        act, build, score, _ = pipeline.verdict([('first', a), ('second', b)])
        self.assertEqual((act, build, score), ('post', 'first', 82.5))

    def test_two_judged_builds_under_the_bar_hold(self):
        bad = [F('A1', 'B2', 'C2', 'D1', 'E3', 'C1', 'C3')]
        self.assertEqual(pipeline.verdict([('a', bad), ('b', bad)])[0], 'hold')
        self.assertEqual(pipeline.verdict([('a', bad), ('b', [])])[0], 'judge')

    def test_points_match_the_rubric(self):
        self.assertEqual(sum(preflight.POINTS.values()), 100)

    def test_judge_answers_are_checked(self):
        with tempfile.TemporaryDirectory() as d:
            json.dump({'voice': {'file': 'vo.mp3'}}, open(os.path.join(d, 'spec.json'), 'w'))
            with self.assertRaises(SystemExit):
                pipeline.save_judge(d, '{"fails": [{"item": "Z9"}]}')
            b, n, pts = pipeline.save_judge(d, 'Here you go: {"fails": [{"item": "C1", "why": "x"}]}')
            self.assertEqual((n, pts), (1, 95))
            self.assertEqual(len(pipeline.judges_of(d, b)), 1)


class Next(unittest.TestCase):
    """The line must be resumable from the folder alone."""
    def run_to(self, d, **k):
        return pipeline.status(d, analyze=lambda p: {'score_max': k.get('score', 97), 'fails': [], 'voice_credits_est': 300})[0]

    def test_every_stage_in_order(self):
        with tempfile.TemporaryDirectory() as d:
            put = lambda n, v='x': open(os.path.join(d, n), 'w').write(v)
            self.assertEqual(self.run_to(d), 'SPEC')
            put('spec.json', json.dumps({'voice': {'file': 'vo.mp3', 'words': 'words.json'}, 'out': 'out/v.mp4'}))
            self.assertEqual(self.run_to(d, score=80), 'FIX SPEC')
            self.assertEqual(self.run_to(d), 'VOICE')
            put('vo.mp3'); self.assertEqual(self.run_to(d), 'WORDS')
            put('words.json', '[]'); self.assertEqual(self.run_to(d), 'BUILD')
            os.makedirs(os.path.join(d, 'out')); put('out/v.mp4')
            spec = json.load(open(os.path.join(d, 'spec.json')))
            b = pipeline.keep_build(d, spec, os.path.join(d, 'out/v.mp4'))
            put('out/v.report.json', json.dumps({'build': b}))
            self.assertEqual(self.run_to(d), 'JUDGE')
            pipeline.save_judge(d, json.dumps(F('C1', 'C2', 'E1'))); self.assertEqual(self.run_to(d), 'JUDGE')
            pipeline.save_judge(d, json.dumps(F('C1'))); self.assertEqual(self.run_to(d), 'POST')
            spec['tail'] = 1; put('spec.json', json.dumps(spec))
            self.assertEqual(self.run_to(d), 'BUILD')            # an edited spec is a new build
            pipeline.posted(d, ['tiktok=1']); self.assertEqual(self.run_to(d), 'POST')   # Dec 27: half-scheduled is not done
            pipeline.posted(d, ['instagram=2', 'facebook=3']); self.assertEqual(self.run_to(d), 'DONE')


class Hearing(unittest.TestCase):
    W = staticmethod(lambda s: [[w, i, i + .5] for i, w in enumerate(s.split())])

    def test_real_misses_are_caught(self):
        self.assertEqual(voice.misheard(self.W('an elite boutique pays'), self.W('an the lead boutique pays'))[0][:2], ('elite', 'the lead'))
        self.assertTrue(voice.misheard(self.W('my DCF. One tab. Named final'), self.W('my DCF. Named final')))

    def test_same_sound_is_not_a_miss(self):
        for a, b in [('about a hundred sixty K', 'about $160K'), ('forty-two states', '42 states'), ('try M and A Prep dot com', 'try MNA prep.com'),
                     ('ten percent', '10%'), ('he checked it', 'he check it'), ('a dead pan face', 'a deadpan face'),
                     ('Twelve oh one. A photo', '12:01. A photo'), ('Twelve oh one.', '1201.'), ('Eleven forty p.m.', '11:40 p.m.')]:
            self.assertEqual(voice.misheard(self.W(a), self.W(b)), [], (a, b))

    def test_ratchet_hears_acronyms_and_bereal(self):
        """Ep 9 v2, Dec 28: a perfect read scored voice_match 0.953 because the script's "M D" and "Be Real" came back
        as Whisper's "MD" and "B Real"."""
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        import ratchet
        for a, b in [('the M D. Sir', 'the MD, sir'), ('His Be Real: the printer.', 'His B Real, the printer.'),
                     ('His Be Real:', 'his BeReal')]:
            self.assertEqual(ratchet._norm_words(a), ratchet._norm_words(b), (a, b))
        self.assertEqual(ratchet._norm_words('I am M and A'), ['i', 'am', 'm', 'and', 'a'])


class Layout(unittest.TestCase):
    def test_card_over_a_chin_is_solved_by_the_crop(self):
        shot = {'type': 'still', 'img': 'hopeful-phone-sunrise.jpg', 'move': 'push', 'face': [.18, .29, .87, .645]}
        obs = [(1055, 1421, 'cta card', 70, 951, 0, 3)]
        self.assertTrue(layout.overlaps(shot, 0, 3, obs))
        self.assertIn('kept clear', layout.solve(shot, 0, 3, obs))
        self.assertFalse(layout.overlaps(shot, 0, 3, obs))
        self.assertLessEqual(shot['frame'][0], layout.MAX_FRAME)

    def test_cards_end_above_the_app_ui(self):
        p, note = layout.fit_card('text', {'lines': [[w, 74, '#ffffff'] for w in ('one', 'two', 'three', 'four', 'five', 'six')], 'zone': 'lower'})
        self.assertLessEqual(layout.card_box('text', p)[3], layout.UI_BOTTOM)

    def test_every_library_still_has_a_sane_face(self):
        d = layout.db(); lib = os.path.dirname(layout.FACES_JSON)
        for f, r in d['_faces'].items():
            self.assertTrue(os.path.exists(os.path.join(lib, f)), f)
            if r.get('box'):
                x0, y0, x1, y1 = r['box']
                self.assertTrue(0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1, f)
        pics = {f for f in os.listdir(lib) if f.endswith(('.jpg', '.png'))}
        self.assertEqual(pics - set(d['_faces']), set(), 'new still without a face row: vstudio faces <still>')


class Overlay(unittest.TestCase):
    """Each segment passes its own short list of captions and cards, and one worker draws many segments. Dec 21: layers
    were cached by list position, so "Michigan" was drawn as "North Carolina" and every QA check still passed."""
    def test_one_worker_never_reuses_another_segments_text(self):
        import numpy as np
        cap = lambda t: [(0, 2, t, set())]
        card = lambda t: [(0, 2, 'text', {'lines': [[t, 96, 'yel']], 'zone': 'lower'})]
        a, b = engine.overlay_at(1, cap('Michigan'), []), engine.overlay_at(1, cap('Texas'), [])
        self.assertFalse(a[:4] == b[:4] and np.array_equal(a[4], b[4]), 'caption reused')
        a, b = engine.overlay_at(1, [], card('MI 5 of 8')), engine.overlay_at(1, [], card('NC 7 of 8'))
        self.assertFalse(a[:4] == b[:4] and np.array_equal(a[4], b[4]), 'card reused')
        self.assertIs(engine.overlay_at(1.1, [], card('NC 7 of 8')), b)         # same text is still cached


class Cards(unittest.TestCase):
    KINDS = [('cta', {'lines': ['Comment "PREP" for the course', 'mnaprep.com']}), ('cta', {'lines': ['a', 'mnaprep.com/play', 'c'], 'line_at': [0, .3]}),
             ('cta', {}), ('text', {'lines': [['42', 140, 'grey']], 'zone': 'lower'}), ('hook', {'lines': ['one', 'two']}),
             ('rank', {'rank': 'T-6', 'name': 'Cornell (Dyson)', 'zone': 'lower'}),
             ('chat', {'title': 'the boys', 'msgs': [['Jake', 'WE SIGNED'], ['Ryan', 'a lease??'], ['Marcus', 'bro is SO cooked']], 'step': .6}),
             ('note', {'lines': ["Let's talk", 'this weekend.'], 'sign': '- M', 'size': 50})]

    def test_chat_types_in_one_bubble_at_a_time(self):
        """Ep 10: the chat card was cached as 'static' after 0.25 s, so later bubbles never showed."""
        import numpy as np
        p = {'title': 't', 'msgs': [['Jake', 'a'], ['Ryan', 'b'], ['M', 'c']], 'step': .6, 'zone': 'top'}
        engine._OV.clear()
        f = [engine.overlay_at(t, [], [(0, 3, 'chat', p)]) for t in (0.4, 1.5)]
        self.assertGreater(f[1][3] - f[1][1], f[0][3] - f[0][1], 'the thread grows as bubbles arrive')

    def test_tighten_holds_a_pause_after_a_named_word(self):
        import numpy as np
        x = np.zeros(int(5 * voice.SR), np.float32)
        w = [['Good', 0, .3], ['Jake.', .4, .8], ['Six', 2.4, 2.8], ['a.m.', 4.0, 4.4]]
        _, out = voice.tighten(x, w, .45, .3, hold={'Jake.': 1.0})
        self.assertAlmostEqual(out[2][1] - out[1][2], 1.0, 2)      # held
        self.assertAlmostEqual(out[3][1] - out[2][2], 0.3, 2)      # the rest still tightened

    def test_a_cached_card_always_equals_a_fresh_one(self):
        """The 2-line end card froze its picture before the last line landed (found by text_check, Dec 21)."""
        import numpy as np
        for kind, p in self.KINDS:
            p = {**p, 'zone': p.get('zone') or engine.gfx.ZONE_DEFAULT[kind]}
            cards = [(0, 3, kind, p)]
            engine._OV.clear()
            for k in range(0, 75, 6):
                got = engine.overlay_at(k / 30, [], cards)
                keep = dict(engine._OV); engine._OV.clear()
                want = engine.overlay_at(k / 30, [], cards)
                engine._OV.clear(); engine._OV.update(keep)
                same = (got is None) == (want is None) and (got is None or (got[:4] == want[:4] and np.abs(got[4].astype(int) - want[4]).max() < 12))
                self.assertTrue(same, f'{kind} at {k / 30:.2f}s')

    def test_rank_names_keep_air_inside_the_card(self):
        import numpy as np
        for extra, top in (({}, 1090), ({'stack': 0}, 1236)):
            im = engine.gfx.card_rank(1, '#1', 'Penn (Wharton) School of Business', zone='lower', opaque=True, header='U.S. NEWS 2027 · UNDERGRAD BUSINESS LIST', source='via Poets&Quants, Sept 2026 · ties share a rank now', **extra)
            a = np.asarray(im.convert('RGB')).astype(int)
            self.assertFalse((a[top:1384, 912:930].min(axis=2) > 170).any(), f'text touches the border {extra}')


class Preflight(unittest.TestCase):
    """The specs the critics really scored: the checker must agree on the good one and the bad one."""
    def test_known_good_and_bad(self):
        good = preflight.analyze(os.path.join(SQUAD, '2026-12-21/v2/spec.json'))
        bad = preflight.analyze(os.path.join(SQUAD, '2026-12-21/v1/spec-r0.json'), auto=False)
        self.assertGreaterEqual(good['score_max'], preflight.GATE)              # critic: 92
        self.assertLessEqual(bad['score_max'], 80)                              # critic: 72
        self.assertLessEqual({'A5', 'C1', 'C3', 'E3', 'F2'}, {f['item'] for f in bad['fails']})


class TextOnScreen(unittest.TestCase):
    CARD = {'lines': [['DEV, ROOMMATE', 60, 'yel'], ['said "gym in 5" last night', 38, 'white']], 'zone': 'lower', 'hide_captions': False}

    def film(self, caps, cards, path):
        import numpy as np, subprocess
        W, H = engine.W, engine.H
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-',
                              '-vf', 'scale=out_color_matrix=bt709', '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '16', '-pix_fmt', 'yuv420p', path],
                             stdin=subprocess.PIPE)
        engine._OV.clear()
        for k in range(36):
            f = np.full((H, W, 3), 120, np.uint8); ov = engine.overlay_at(k / 24, caps, cards)
            if ov is not None:
                x0, y0, x1, y1, rgb, inv = ov
                f[y0:y1, x0:x1] = np.clip(rgb + f[y0:y1, x0:x1].astype(int) * inv / 255, 0, 255)
            p.stdin.write(f.tobytes())
        p.stdin.close(); p.wait(); engine._OV.clear()

    @unittest.skipUnless(importlib.util.find_spec('cv2'), 'needs OpenCV (cv2); skipped where it is not installed')
    def test_a_right_card_passes_and_a_wrong_word_fails(self):
        """Ep 10: the rims of yellow letters read as a wrong card. A really wrong name must still be caught."""
        import tempfile, os
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'a.mp4'); card = [(0, 1.5, 'text', self.CARD)]
            self.film([], card, p)
            self.assertEqual(engine.text_check(p, [], card, 24, 1.5), [])
            for name in ('TYLER, ROOMMATE', 'DEV, ROOMMATES', 'BEN, ROOMMATE', 'DEB, ROOMMATE'):
                other = [(0, 1.5, 'text', {**self.CARD, 'lines': [[name, 60, 'yel'], self.CARD['lines'][1]]})]
                self.assertTrue(engine.text_check(p, [], other, 24, 1.5), name)
            caps = [(0, 1.5, 'Nobody cares.', 'Nobody')]
            self.film(caps, [], p)
            self.assertEqual(engine.text_check(p, caps, [], 24, 1.5), [])
            self.assertTrue(engine.text_check(p, [(0, 1.5, 'Nobody knows.', 'Nobody')], [], 24, 1.5))


class Speaker(unittest.TestCase):
    def test_lips_stop_with_the_sound(self):
        import numpy as np, wave
        a = np.zeros(16000 * 2); a[4000:9600] = .2 * np.sin(np.arange(5600) * .1)      # sound from 0.25 to 0.60 s
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'v.wav')
            with wave.open(p, 'wb') as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes((a * 32767).astype(np.int16).tobytes())
            got = engine.voice.real_ends([['a', .25, .4], ['mouth.', .4, 1.1], ['x', 1.3, 1.5]], p)
        self.assertEqual(got[0], ['a', .25, .4])                      # sound to its very end: untouched
        self.assertTrue(.6 <= got[1][2] <= .66, got)                  # ran on into silence: pulled back
        self.assertEqual(got[2], ['x', 1.3, 1.5])                     # no sound found: leave it alone

    def test_the_named_face_talks_not_the_biggest(self):
        """Ep 10: sleeping Dev's face was bigger, so he said Jake's line. Three of four judges missed it."""
        import types
        sys.path.insert(0, os.path.join(engine.STUDIO, 'talk'))
        import lips
        face = lambda *b: types.SimpleNamespace(bbox=b)
        jake, dev = face(370, 285, 665, 440), face(150, 560, 640, 850)
        self.assertIs(lips.pick_face([dev, jake], [.37, .285, .665, .44], 1000, 1000), jake)
        with self.assertRaises(SystemExit):          # only the wrong face is seen: stop, never use it
            lips.pick_face([dev], [.37, .285, .665, .44], 1000, 1000)


class HearingTail(unittest.TestCase):
    def test_the_spec_can_ask_for_a_quiet_spot(self):
        """Ep 10: the h of "pen hovers" was lost under the beat in half of the builds."""
        got = []
        keep = engine.mix_audio, engine.voice.hear
        engine.mix_audio = lambda *a: got.append(list(a[6])) or -14.0
        engine.voice.hear = lambda path, words, cache: []
        try:
            r = engine.clear_mix({'dips': [[3.38, 4.6, .35]]}, 'v', 9, [], None, 'o', [['a', 0, 1]], '/tmp', log=lambda *_: None)
        finally:
            engine.mix_audio, engine.voice.hear = keep
        self.assertEqual(got, [[(3.38, 4.6, .35)]])
        self.assertEqual(r['dips'], [[3.38, 4.6, .35]])

    def test_words_heard_after_the_voice_ended_do_not_count(self):
        words, rounds = [['Four', 28.1, 28.4], ['words.', 28.5, 29.27]], []
        keep = engine.mix_audio, engine.voice.hear
        engine.mix_audio = lambda *a: rounds.append(1) or -14.0
        engine.voice.hear = lambda path, w, cache: [] if path == 'v' else [('', 'good work', 29.27, 29.27)]
        try:
            r = engine.clear_mix({}, 'v', 31, [], None, 'o', words, '/tmp', log=lambda *_: None)
            self.assertEqual((r['mix_misses_left'], len(rounds)), ([], 1))
            engine.voice.hear = lambda path, w, cache: [('', 'extra', 29.27, 29.27)]      # in the voice file itself: a real fault
            self.assertTrue(engine.clear_mix({}, 'v', 31, [], None, 'o', words, '/tmp', log=lambda *_: None)['voice_misses'])
        finally:
            engine.mix_audio, engine.voice.hear = keep

    def test_an_extra_word_after_the_voice_is_timed_after_it(self):
        words = [['Four', 28.1, 28.4], ['words.', 28.5, 29.27]]
        got = engine.voice.misheard(words, words + [['Good', 29.3, 29.8], ['work.', 29.8, 29.8]])
        self.assertEqual(got, [('', 'good work', 29.27, 29.27)])
        got = engine.voice.misheard(words, [words[0], ['big', 28.41, 28.45], words[1]])
        self.assertEqual(got[0][2], 28.5)       # an extra word in between still counts


class CaptionHeight(unittest.TestCase):
    def test_a_caption_does_not_leak_over_a_cut(self):
        """Ep 10: "all night for 3 words?" flashed for 3 frames on the next shot after the hook card left."""
        words = [['all', 1.0, 1.3], ['night?', 1.3, 2.0], ['Three', 2.7, 3.0], ['a.m.', 3.0, 3.6]]
        self.assertAlmostEqual(engine.chunk_captions(words, {}, 5.0)[0][1], 2.7)
        self.assertAlmostEqual(engine.chunk_captions(words, {}, 5.0, [2.5])[0][1], 2.5)
        self.assertAlmostEqual(engine.chunk_captions(words, {}, 5.0, [1.6])[0][1], 2.7)   # still being said: stays

    def test_a_shot_can_lift_its_captions_off_a_second_face(self):
        """Ep 10: "He tells his roommate." ran across the sleeping roommate's eyes."""
        self.assertEqual(engine.cap_zone({'cap_zone': 'mid'}, {}), 'mid')
        self.assertEqual(engine.cap_zone({}, {'captions': {'zone': 'top'}}), 'top')
        self.assertEqual(engine.cap_zone({}, {}), 'lower')
        self.assertEqual(layout.cap_order('mid'), ('mid', 'lower', 'top'))
        caps = [(0, 2, 'He tells his roommate.', [])]; box = {}
        for z in ('lower', 'mid'):
            engine.CAP_PREF = z; engine._OV.clear()
            box[z] = engine.overlay_at(1.0, caps, [])[1:4:2]
            y0, y1, *_ = layout.obstacles(0, 2, [], caps, z)[0]
            self.assertTrue(y0 - 12 <= box[z][0] and box[z][1] <= y1 + 12, (z, box[z], (y0, y1)))
        engine.CAP_PREF = 'lower'; engine._OV.clear()
        self.assertGreater(box['lower'][0] - box['mid'][1], 150)


class CardsFinish(unittest.TestCase):
    def test_every_card_is_cached_only_when_its_pop_in_is_over(self):
        """The title card used to freeze at 70% strength: cached at 0.25 s, animating until 0.5 s."""
        import numpy as np
        for kind, params in (('doc', dict(name='EP. 10', latin='Analysta', place='3 AM', zone='top')),
                             ('text', dict(lines=[['SIGNED.', 60, '#ffd400']], zone='top'))):
            engine._OV.clear()
            engine.overlay_at(engine.POP.get(kind, .25) + .01, [], [(0, 4, kind, params)])
            got = engine.overlay_at(2.0, [], [(0, 4, kind, params)])
            a = np.asarray(engine.gfx.CARDS[kind](2.0, **params)).astype(int)
            x0, y0, x1, y1, rgb, inv = got
            self.assertEqual(int(np.abs((255 - inv[..., 0].astype(int)) - a[y0:y1, x0:x1, 3]).max()), 0, kind)


class Workers(unittest.TestCase):
    def test_helpers_start_fresh_never_as_a_copy(self):
        """A forked helper next to the running word check froze the Ep 10 build for good."""
        with engine.workers(1) as ex:
            self.assertEqual(ex._mp_context.get_start_method(), 'spawn')
            self.assertEqual(ex.submit(abs, -3).result(timeout=60), 3)
        src = open(engine.__file__).read()
        self.assertEqual(src.count('ProcessPoolExecutor('), 1, 'use workers(), not a bare pool')


class WarpGate(unittest.TestCase):
    """Mess is judged next to movement: numbers are real clips measured on Dec 25, 2026."""

    def fails(self, warp, own):
        got = []; keep = preflight._clip_motion; preflight._clip_motion = lambda f: (warp, own)
        try:
            preflight._warp_gate([{'type': 'clip', 'src': os.path.abspath(__file__)}, {'type': 'still'}], '', lambda *a: got.append(a), None)
        finally:
            preflight._clip_motion = keep
        return len(got)

    def test_a_clean_run_passes(self):
        self.assertEqual(self.fails(5.84, 6.05), 0)          # MiniMax H3, real run cycle
        self.assertEqual(self.fails(3.11, 2.71), 0)          # our LTX run

    def test_mess_without_movement_fails(self):
        self.assertEqual(self.fails(2.37, 1.43), 1)          # md-shadow-falls
        self.assertEqual(self.fails(5.84, 1.0), 1)

    def test_calm_clips_pass(self):
        self.assertEqual(self.fails(1.6, 0.2), 0)


class Act(unittest.TestCase):
    def test_a_mood_he_cannot_play_is_flagged_and_a_real_one_is_not(self):
        src = os.path.join(SQUAD, '2026-12-21', 'v2', 'spec.json')
        spec = json.load(open(src)); d = os.path.dirname(src)
        for mood, flagged in (('smuggg', False), ('zzz', True), ('dead tired', False)):
            spec['shots'][0]['act'] = mood
            with tempfile.NamedTemporaryFile('w', suffix='.json', dir=d, delete=False) as f:
                json.dump(spec, f)
            try:
                r = preflight.analyze(f.name)
            finally:
                os.remove(f.name)
            self.assertEqual(any(w['item'] == 'ACT' and 'mood' in w['msg'] for w in r['warns']), flagged, mood)


class Picker(unittest.TestCase):
    TAGS = {'formats': {'v1': {'good': '', 'bad': '', 'new': ''}},
            'posts': [{'slug': f'g{i}', 'slot': 'v1', 'format': 'good'} for i in range(3)] + [{'slug': f'b{i}', 'slot': 'v1', 'format': 'bad'} for i in range(4)]}

    def test_reads_the_board(self):
        v = picker.views('| 2026-12-18 | **gs-x (APOLLO V1, critic 85)** | TikTok | t | 131 | 7 |\n| 2026-12-18 | **gs-x** | IG reel | t | 397 | 5 |\n'
                         '| 2026-12-19 | gs-x (update ~48 h) | all | t | 1294 | 2 |\n| date | video | n | p | views |')
        self.assertEqual(v, {'gs-x': 1294})

    def test_good_beats_bad_and_new_still_gets_tries(self):
        seen = {**{f'g{i}': 1500 + i for i in range(3)}, **{f'b{i}': 250 + i for i in range(4)}}
        rows, pick = picker.rank('v1', self.TAGS, seen, '2026-12-22')
        share = {r['format']: r['share'] for r in rows}
        self.assertEqual(rows[0]['format'], 'good')
        self.assertGreater(share['new'], 5); self.assertLess(share['bad'], 10)
        self.assertEqual(pick, picker.rank('v1', self.TAGS, seen, '2026-12-22')[1])       # same day, same answer


class Capture(unittest.TestCase):
    def test_window_edges_fall_between_rows(self):
        import sitecap
        from PIL import Image, ImageDraw
        im = Image.new('RGB', (1080, 3000), (238, 241, 246)); d = ImageDraw.Draw(im)
        for y in range(20, 2980, 90):
            for x in range(60, 1000, 24):
                d.rectangle((x, y, x + 12, y + 40), fill=(20, 30, 60))
        (a, b), h = sitecap.snap(im, [430, 1240], 1276)
        ok = sitecap.blank_rows(im)
        self.assertTrue(ok[a] and ok[b] and ok[a + h - 1] and ok[b + h - 1])
        self.assertLess(abs(a - 430) + abs(b - 1240), 120)



class Ahead(unittest.TestCase):
    def test_states(self):
        import tempfile, pipeline
        r = tempfile.mkdtemp()
        os.makedirs(os.path.join(r, '2026-01-01', 'v1')); os.makedirs(os.path.join(r, '2026-01-01', 'v2'))
        json.dump({'tiktok': '1', 'instagram': '2', 'facebook': '3'}, open(os.path.join(r, '2026-01-01', 'v1', 'posted.json'), 'w'))
        json.dump({'tiktok': '1'}, open(os.path.join(r, '2026-01-01', 'v2', 'posted.json'), 'w'))
        os.makedirs(os.path.join(r, '2026-01-02'))
        open(os.path.join(r, '2026-01-02', 'brief.md'), 'w').write('x')
        st = {(d, k): s for d, k, s in pipeline.ahead(r, '2026-01-01', 3)}
        self.assertEqual(st[('2026-01-01', 'v1')], 'done')
        self.assertEqual(st[('2026-01-01', 'v2')], 'part')
        self.assertEqual(st[('2026-01-02', 'v1')], 'brief')
        self.assertEqual(st[('2026-01-03', 'v2')], 'none')
        json.dump({'moved_to': '2026-01-03'}, open(os.path.join(r, '2026-01-01', 'v2', 'posted.json'), 'w'))
        self.assertEqual(dict(((d, k), s) for d, k, s in pipeline.ahead(r, '2026-01-01', 1))[('2026-01-01', 'v2')], 'moved->2026-01-03')

class Schedule(unittest.TestCase):
    """A restart between creates must leave the exact next call, never a silent half-post (Dec 23, Dec 27)."""
    def folder(self, root):
        d = os.path.join(root, '2026-12-29', 'v1'); os.makedirs(d)
        open(os.path.join(d, 'caption.txt'), 'w').write('Guess 17 x 24? \nline\nTry it free: mnaprep.com/math (link in bio)\n#a')
        json.dump({'title': 'T'}, open(os.path.join(d, 'spec.json'), 'w'))
        return d

    def test_resume_after_restart(self):
        import schedule
        with tempfile.TemporaryDirectory() as r:
            d = self.folder(r)
            self.assertEqual(schedule.next_step(d)[0], 'host')
            plan = schedule.write_plan(d, 'https://x/v.mp4')
            tt, ig = (json.loads(plan['calls'][n]['info']) for n in ('tiktok', 'instagram'))
            self.assertEqual(tt['publicationDate']['dateTime'], '2026-12-29T12:00:00')
            self.assertEqual(ig['publicationDate']['dateTime'], '2026-12-29T12:10:00')
            self.assertEqual(plan['calls']['tiktok']['date'], '2026-12-29T12:00:00-05:00')
            self.assertTrue(tt['tiktokData']['isAigc'] and ig['instagramData']['isAiGenerated'])
            self.assertNotIn('isAiGenerated', json.loads(plan['calls']['facebook']['info'])['facebookData'])   # FB label is in the file
            self.assertEqual(ig['firstCommentText'], 'mnaprep.com/math')
            self.assertEqual(tt['firstCommentText'], '')
            self.assertEqual(schedule.next_step(d)[0], 'tiktok')
            pipeline.posted(d, ['tiktok=1'])                    # ...worker restarts here...
            net, text = schedule.next_step(d)                   # a fresh session reads the folder alone
            self.assertEqual(net, 'instagram')
            self.assertIn('getScheduledPosts', text)            # duplicate check comes first
            with self.assertRaises(SystemExit):                 # no second upload of a different file
                schedule.write_plan(d, 'https://y/other.mp4')
            pipeline.posted(d, ['instagram=2', 'facebook=3'])
            self.assertIsNone(schedule.next_step(d)[0])

    def test_general_finance_skips_instagram(self):   # Bekir, Dec 31: IG = M&A Prep only, Facebook = everything
        import schedule
        with tempfile.TemporaryDirectory() as r:
            d = self.folder(r)
            json.dump({'title': 'Nvidia just had its worst day', 'mna_prep': False}, open(os.path.join(d, 'spec.json'), 'w'))
            self.assertEqual(list(schedule.write_plan(d, 'https://x/v.mp4')['calls']), ['tiktok', 'facebook'])
            pipeline.posted(d, ['tiktok=1'])
            self.assertEqual(schedule.next_step(d)[0], 'facebook')
            pipeline.posted(d, ['facebook=2'])
            self.assertIsNone(schedule.next_step(d)[0])
            self.assertEqual(pipeline.status(d)[0], 'DONE')
            self.assertEqual({k: s for _, k, s in pipeline.ahead(r, '2026-12-29', 1)}['v1'], 'done')

    def test_v2_slot(self):
        import schedule
        with tempfile.TemporaryDirectory() as r:
            d = os.path.join(r, '2026-12-29', 'v2'); os.makedirs(d)
            p = schedule.build_plan(d, 'u', caption='a\nmnaprep.com/play')
            self.assertEqual(json.loads(p['calls']['facebook']['info'])['publicationDate']['dateTime'], '2026-12-29T18:10:00')
            d2 = os.path.join(r, '2026-12-29', 'v2b'); os.makedirs(d2)   # Dec 28: a second V2 folder fell back to noon
            p = schedule.build_plan(d2, 'u', caption='a\nmnaprep.com/play')
            self.assertEqual(json.loads(p['calls']['tiktok']['info'])['publicationDate']['dateTime'], '2026-12-29T18:00:00')


class AheadSibling(unittest.TestCase):
    def test_extra_folder_counts(self):
        with tempfile.TemporaryDirectory() as r:
            a = os.path.join(r, '2026-01-01', 'v1'); b = a + '-math'
            os.makedirs(a); os.makedirs(b)
            json.dump({'tiktok': '1', 'instagram': '2', 'facebook': '3', 'moved_to': '2026-01-02'}, open(os.path.join(a, 'posted.json'), 'w'))
            json.dump({'tiktok': '4', 'instagram': '5', 'facebook': '6'}, open(os.path.join(b, 'posted.json'), 'w'))
            st = {(d, k): s for d, k, s in pipeline.ahead(r, '2026-01-01', 1)}
            self.assertEqual(st[('2026-01-01', 'v1')], 'done')



class SlotTaken(unittest.TestCase):
    """Dec 31: v2 brief read VOICE (~300 cr) though v2-sat already held 6 PM on all networks."""
    def test_sibling_holds_slot(self):
        with tempfile.TemporaryDirectory() as r:
            a = os.path.join(r, '2026-01-01', 'v2'); b = a + '-sat'
            os.makedirs(a); os.makedirs(b)
            json.dump({'tiktok': '4', 'instagram': '5', 'facebook': '6'}, open(os.path.join(b, 'posted.json'), 'w'))
            self.assertEqual(pipeline._slot_taker(a), 'v2-sat')
            self.assertEqual(pipeline._slot_taker(b), '')

    def test_moved_or_partial_does_not_hold(self):
        with tempfile.TemporaryDirectory() as r:
            a = os.path.join(r, '2026-01-01', 'v2'); b = a + '-x'
            os.makedirs(a); os.makedirs(b)
            json.dump({'tiktok': '4'}, open(os.path.join(b, 'posted.json'), 'w'))
            self.assertEqual(pipeline._slot_taker(a), '')


class Homophones(unittest.TestCase):
    """Jan 1: 'Champaign' voiced right, Whisper wrote 'champagne'; same sound is not a miss."""
    def test_same_sound_passes(self):
        import voice
        self.assertEqual(voice.misheard([['Urbana', 0, .5], ['Champaign,', .5, 1]], [['Urbana', 0, .5], ['champagne', .5, 1]]), [])
        self.assertTrue(voice.misheard([['Champaign', 0, 1]], [['chicago', 0, 1]]))


class RankboardFit(unittest.TestCase):
    """Dec 24 judge C1: a 6-row board slid under the fictional chip. Every board fits the safe band."""
    def test_fits_safe_band(self):
        import rankboard as r
        for n in range(1, 8):
            top, rh = r.fit(n)
            self.assertGreaterEqual(top, r.SAFE_TOP)
            self.assertLessEqual(top + 92 + 66 + n * (rh + max(12, rh // 7)), r.SAFE_BOT)


class TextCheckFrame(unittest.TestCase):
    """Dec 25: the on-screen text check sampled a caption's middle while a card was still popping in."""

    def test_skips_card_pop_in(self):
        import engine as E
        n = E.settled_frame(2.6, 4.6, [(2.6, 4.6, 'x', [])], [(3.44, 4.44, 'text', {})], 30)
        self.assertGreaterEqual(n / 30, 3.44 + 0.25)

    def test_middle_when_nothing_moves(self):
        import engine as E
        self.assertEqual(E.settled_frame(0, 2, [(0, 2, 'y', [])], [], 30), 30)


class QuietLine(unittest.TestCase):
    """KUBRICK Ep 11: Maya's take came back 25 dB under the narrator; QA only noticed after a full build."""
    def test_flags_the_quiet_speaker_only(self):
        import numpy as np
        import preflight
        sr = 8000
        rng = np.random.default_rng(0)
        x = np.concatenate([rng.normal(0, .1, sr * 2), np.zeros(sr), rng.normal(0, .005, sr * 2),
                            np.zeros(sr), rng.normal(0, .1, sr * 2), np.zeros(sr), rng.normal(0, .1, sr * 2)])
        w = lambda t, s: [[t + '.', s, s + 2]]
        words = [['Pencils', 0, .6], ['down,', .7, 1.3], ['noon.', 1.4, 2],
                 ['My', 3, 3.6], ['mom', 3.7, 4.3], ['her.', 4.4, 5],
                 ['He', 6, 6.6], ['promises', 6.7, 7.3], ['Sundays.', 7.4, 8],
                 ['It', 9, 9.6], ['is', 9.7, 10.3], ['not.', 10.4, 11]]
        q = preflight.quiet_lines(x, words, sr)
        self.assertEqual(len(q), 1)
        self.assertTrue(q[0][0].startswith('My mom'))
        self.assertGreater(q[0][1], 20)
        x[3 * sr:5 * sr] *= 20      # the fix: raise the take
        self.assertEqual(preflight.quiet_lines(x, words, sr), [])

class CardPop(unittest.TestCase):
    """Ep 11: a card is cached as 'static' once POP is over; it must be done animating by then."""
    def test_notif_is_still_when_cached(self):
        import numpy as np
        import engine as E, gfx
        t = E.POP.get('notif', 0.25)
        a = np.asarray(gfx.card_notif(t, who='x', msg='y'))
        b = np.asarray(gfx.card_notif(t + 1.0, who='x', msg='y'))
        self.assertTrue((a == b).all())


class SavedBeforePosted(unittest.TestCase):
    """Jan 1, 2027: a create call froze on a prompt and nothing was on main, so nobody could finish the noon video."""
    def write(self, p, text):
        with open(p, 'w') as f:
            f.write(text)

    def repo(self, r):
        import subprocess
        g = lambda *a: subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', *a], check=True, capture_output=True, text=True).stdout
        o, w = os.path.join(r, 'o.git'), os.path.join(r, 'w')
        g('init', '-q', '--bare', '-b', 'main', o); g('clone', '-q', o, w)
        g('-C', w, 'config', 'user.name', 't'); g('-C', w, 'config', 'user.email', 't@t')
        g('-C', w, 'checkout', '-q', '-B', 'main')
        self.write(os.path.join(w, 'other.txt'), 'a'); g('-C', w, 'add', '.'); g('-C', w, 'commit', '-qm', 'x'); g('-C', w, 'push', '-q', 'origin', 'main')
        d = os.path.join(w, '2026-12-29', 'v1'); os.makedirs(d)
        self.write(os.path.join(d, 'caption.txt'), 'a\nmnaprep.com/play')
        return g, o, w, d

    def test_plan_reaches_main(self):
        import schedule
        with tempfile.TemporaryDirectory() as r:
            g, o, w, d = self.repo(r)
            schedule.write_plan(d, 'https://x/v.mp4')
            self.write(os.path.join(w, 'other.txt'), 'mid-edit')       # someone else's unsaved work stays unsaved
            self.assertEqual(schedule.save(d, 'plan'), (True, 'on main'))
            files = g('-C', o, 'ls-tree', '-r', '--name-only', 'main')
            self.assertIn('2026-12-29/v1/schedule.json', files)
            self.assertEqual(g('-C', o, 'show', 'main:other.txt'), 'a')
            self.assertEqual(open(os.path.join(w, 'other.txt')).read(), 'mid-edit')

    def test_failed_push_or_branch_is_not_saved(self):
        import schedule, shutil
        with tempfile.TemporaryDirectory() as r:
            g, o, w, d = self.repo(r)
            shutil.move(o, o + '.gone')
            self.assertFalse(schedule.save(d, 'plan')[0])
            shutil.move(o + '.gone', o)
            g('-C', w, 'checkout', '-qb', 'claude/x')
            self.assertFalse(schedule.save(d, 'plan')[0])
            self.assertNotIn('claude/x', g('-C', o, 'branch'))

    def test_missing_or_hung_git_is_reported_not_raised(self):
        import schedule, subprocess
        def gone(*a, **k): raise FileNotFoundError('git')
        def hung(cmd, **k):
            if 'pull' in cmd: raise subprocess.TimeoutExpired(cmd, 120)
            return subprocess.CompletedProcess(cmd, 0, 'main\n', '')
        for run in (gone, hung):
            ok, why = schedule.save('/tmp', 'plan', run=run)
            self.assertFalse(ok); self.assertIn('git did not finish', why)

    def test_create_call_is_printed_only_after_saving(self):
        import contextlib, importlib.util, io, schedule
        from unittest import mock
        sp = importlib.util.spec_from_file_location('vs_main', os.path.join(os.path.dirname(os.path.abspath(__file__)), '__main__.py'))
        m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        with tempfile.TemporaryDirectory() as r:
            d = os.path.join(r, '2026-12-29', 'v1'); os.makedirs(d)
            self.write(os.path.join(d, 'caption.txt'), 'a\nmnaprep.com/play')
            for ok, code in ((False, 4), (True, 0)):
                out = io.StringIO()
                with mock.patch.object(schedule, 'save', return_value=(ok, 'x')), contextlib.redirect_stdout(out):
                    self.assertEqual(m.main(['schedule', d, '--media', 'https://x/v.mp4']), code)
                self.assertEqual('THEN createScheduledPost' in out.getvalue(), ok)


class Slots(unittest.TestCase):
    """An empty slot is FAILED, whatever the scheduled task says."""
    def at(self, h, mi=0):
        import datetime
        from zoneinfo import ZoneInfo
        return datetime.datetime(2027, 1, 1, h, mi, tzinfo=ZoneInfo('America/New_York'))

    def put(self, r, day, kind, **files):
        d = os.path.join(r, day, kind); os.makedirs(d, exist_ok=True)
        for k, v in files.items():
            json.dump(v, open(os.path.join(d, k + '.json'), 'w'))
        return d

    def st(self, r, now):
        import schedule
        return {k: (s, t) for k, s, t in schedule.slots(r, '2027-01-01', now=now)}

    ALL = {'tiktok': '1', 'instagram': '2', 'facebook': '3'}

    def test_empty_noon_fails_and_six_waits(self):
        with tempfile.TemporaryDirectory() as r:
            self.put(r, '2027-01-01', 'v1', spec={'title': 'T'})
            self.assertEqual(self.st(r, self.at(12, 10))['v1'][0], 'later')
            s = self.st(r, self.at(12, 45))
            self.assertEqual((s['v1'][0], s['v2'][0]), ('FAILED', 'later'))
            self.assertIn('never built', s['v1'][1])

    def test_booked_partial_sibling_moved(self):
        with tempfile.TemporaryDirectory() as r:
            self.put(r, '2027-01-01', 'v1', posted={'tiktok': '1'})
            self.put(r, '2027-01-01', 'v2')
            self.put(r, '2027-01-01', 'v2-sat', posted=self.ALL)
            s = self.st(r, self.at(19))
            self.assertEqual((s['v1'][0], s['v2'][0]), ('FAILED', 'ok'))
            self.assertIn('instagram, facebook', s['v1'][1])
            self.put(r, '2026-12-30', 'v1', posted={**self.ALL, 'moved_to': '2027-01-01'})
            self.assertEqual(self.st(r, self.at(19))['v1'][0], 'ok')
            self.put(r, '2026-12-30', 'v1', posted={**self.ALL, 'moved_to': '2027-01-02'})
            self.assertEqual(self.st(r, self.at(19))['v1'][0], 'FAILED')

    def test_late_video_from_yesterday_does_not_fill_noon(self):
        import schedule
        with tempfile.TemporaryDirectory() as r:
            d = self.put(r, '2026-12-31', 'v1', posted=self.ALL)
            for at, want in (('15:00', 'FAILED'), ('12:00', 'ok')):
                json.dump(schedule.build_plan(d, 'u', day='2027-01-01', at=at, caption='a'), open(os.path.join(d, 'schedule.json'), 'w'))
                self.assertEqual(self.st(r, self.at(13))['v1'][0], want)

    def test_log_stays_red_while_the_slot_is_empty(self):
        import contextlib, importlib.util, io, schedule
        from unittest import mock
        sp = importlib.util.spec_from_file_location('vs_main', os.path.join(os.path.dirname(os.path.abspath(__file__)), '__main__.py'))
        m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        for rows, code in (([('v1', 'FAILED', 'x')], 1), ([('v1', 'ok', 'x')], 0)):
            with mock.patch.object(schedule, 'slots', return_value=rows), mock.patch.object(schedule, 'log_failed', return_value=[]), \
                 contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(m.main(['slots', '2027-01-01', '--log']), code)

    def test_logged_once(self):
        import schedule
        with tempfile.TemporaryDirectory() as r:
            log = os.path.join(r, 'runs.log'); open(log, 'w').write('old')
            rows = schedule.slots(r, '2027-01-01', now=self.at(12, 45))
            self.assertEqual(len(schedule.log_failed(log, '2027-01-01', rows)), 1)
            self.assertEqual(schedule.log_failed(log, '2027-01-01', rows), [])
            self.assertTrue(open(log).read().startswith('old\nSLOT FAILED 2027-01-01 12:00 ET'))


class Pending(unittest.TestCase):
    """A restart must never leave a half-scheduled video unnoticed (Dec 29: two 6 PM slots lost)."""
    def setUp(self):
        import schedule, datetime
        from zoneinfo import ZoneInfo
        self.S, self.dt, self.tz = schedule, datetime, ZoneInfo('America/New_York')

    def make(self, r, kind='v2'):
        d = os.path.join(r, '2026-12-29', kind); os.makedirs(d)
        open(os.path.join(d, 'caption.txt'), 'w').write('Pay? \nx\nmnaprep.com/play (link in bio)')
        self.S.write_plan(d, 'https://x/v.mp4')
        return d

    def test_partial_shows_next_network(self):
        with tempfile.TemporaryDirectory() as r:
            d = self.make(r); pipeline.posted(d, ['tiktok=1'])
            now = self.dt.datetime(2026, 12, 29, 12, 0, tzinfo=self.tz)
            rows = self.S.scan(r, now=now)
            self.assertEqual(len(rows), 1); self.assertIn('only instagram', rows[0][1])

    def test_missed_slot_says_replan(self):
        with tempfile.TemporaryDirectory() as r:
            d = self.make(r)
            now = self.dt.datetime(2026, 12, 29, 18, 30, tzinfo=self.tz)
            self.assertIn('planned time has passed', self.S.scan(r, now=now)[0][1])

    def test_replan_keeps_file_and_made_ids(self):
        with tempfile.TemporaryDirectory() as r:
            d = self.make(r); pipeline.posted(d, ['tiktok=1'])
            tt = json.load(open(os.path.join(d, 'schedule.json')))['calls']['tiktok']
            self.S.write_plan(d, 'https://x/v.mp4', day='2026-12-29', at='20:00')
            p = json.load(open(os.path.join(d, 'schedule.json')))
            self.assertEqual(p['calls']['tiktok'], tt)              # made already: untouched
            self.assertIn('2026-12-29T20:10:00', p['calls']['instagram']['info'])
            self.assertEqual(p['media'], 'https://x/v.mp4')

    def test_done_moved_and_old_are_skipped(self):
        with tempfile.TemporaryDirectory() as r:
            d = self.make(r); pipeline.posted(d, ['tiktok=1', 'instagram=2', 'facebook=3'])
            e = self.make(r, 'v1'); json.dump({'moved_to': '2026-12-30', 'tiktok': '9'}, open(os.path.join(e, 'posted.json'), 'w'))
            now = self.dt.datetime(2026, 12, 29, 9, 0, tzinfo=self.tz)
            self.assertEqual(self.S.scan(r, now=now), [])
            self.assertEqual(self.S.scan(r, now=self.dt.datetime(2027, 1, 9, 9, 0, tzinfo=self.tz)), [])


class BuildIdArt(unittest.TestCase):
    def test_redrawn_image_is_a_new_build(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, 'boards'))
            open(os.path.join(d, 'boards', 'b.jpg'), 'wb').write(b'one')
            spec = {'voice': {'file': 'vo.mp3'}, 'shots': [{'type': 'still', 'img': 'boards/b.jpg'}]}
            a = pipeline.build_id(d, spec)
            open(os.path.join(d, 'boards', 'b.jpg'), 'wb').write(b'two')
            self.assertNotEqual(a, pipeline.build_id(d, spec))




class TestAiTag(unittest.TestCase):
    """Bekir, Dec 31: "fix the facebook AI label". The marker rides inside the mp4."""
    def test_tag_written(self):
        import shutil as _sh, subprocess as _sp, tempfile
        if not _sh.which('exiftool') or not _sh.which('ffmpeg'):
            self.skipTest('exiftool/ffmpeg missing')
        import engine
        d = tempfile.mkdtemp(); f = os.path.join(d, 'x.mp4')
        _sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=black:s=64x64:d=0.5', f], check=True)
        self.assertFalse(engine.ai_tagged(f))
        self.assertTrue(engine.ai_tag(f, log=lambda *a: None))
        self.assertTrue(engine.ai_tagged(f))

if __name__ == '__main__':
    unittest.main(verbosity=1, warnings='ignore')

#@@ FILE vstudio/tilemap.py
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

#@@ FILE vstudio/voice.py
"""Voice track: word timings (ElevenLabs alignment, or local faster-whisper) + pause tightening.

Words are always returned as [[text, start, end], ...] in seconds on the FINAL (tightened) track.
"""
import hashlib, json, os, subprocess
import numpy as np

SR = 48000


def decode(path, sr=SR):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def write_wav(path, x, sr=SR):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-',
                          '-c:a', 'pcm_s16le', path], stdin=subprocess.PIPE)
    p.stdin.write(x.astype(np.float32).tobytes()); p.stdin.close()
    if p.wait():
        raise RuntimeError('wav write failed')


def load_words(path):
    w = json.load(open(path))
    if isinstance(w, dict):  # ElevenLabs run-status / alignment shapes
        w = w.get('words') or w.get('alignment', {}).get('words') or []
    out = []
    for x in w:
        if isinstance(x, dict):
            if x.get('type', 'word') != 'word':
                continue
            out.append([x['text'].strip(), float(x['start']), float(x['end'])])
        else:
            out.append([str(x[0]).strip(), float(x[1]), float(x[2])])
    return [x for x in out if x[0]]


def whisper_words(path, model='small.en'):
    from faster_whisper import WhisperModel
    m = WhisperModel(model, device='cpu', compute_type='int8')
    audio = decode(path, 16000)
    segs, _ = m.transcribe(audio, word_timestamps=True, beam_size=5)
    return [[w.word.strip(), round(w.start, 3), round(w.end, 3)] for s in segs for w in s.words]


def tighten(x, words, max_gap=0.32, keep=0.2, lead_keep=0.05, sr=SR, hold=None):
    """Shorten every pause longer than max_gap down to `keep` seconds (cut from the middle, 10 ms crossfade).
    Also trims leading silence to lead_keep. Returns new audio + remapped words.
    hold = {"chat.": 1.2}: the pause after that word (first time it is said) keeps up to 1.2 s (KUBRICK Ep 10: a group
    chat needs reading time and a "Good work, Jake." needs a beat; the global tighten cut both to 0.3 s)."""
    hold = dict(hold or {})
    cuts = []  # (start, end) seconds removed
    if words and words[0][1] > lead_keep:
        cuts.append((0.0, words[0][1] - lead_keep))
    for a, b in zip(words, words[1:]):
        gap = b[1] - a[2]
        h = hold.pop(a[0], None)
        if h is not None:
            if gap > h:
                mid = (a[2] + b[1]) / 2
                cuts.append((mid - (gap - h) / 2, mid + (gap - h) / 2))
            continue
        if gap > max_gap:
            mid = (a[2] + b[1]) / 2
            cuts.append((mid - (gap - keep) / 2, mid + (gap - keep) / 2))
    if not cuts:
        return x, words
    fade = int(0.01 * sr)
    pieces, pos = [], 0
    for s, e in cuts:
        si, ei = int(s * sr), int(e * sr)
        seg = x[pos:si].copy()
        if len(seg) > 2 * fade and pos > 0:
            seg[:fade] *= np.linspace(0, 1, fade)
        if len(seg) > 2 * fade:
            seg[-fade:] *= np.linspace(1, 0, fade)
        pieces.append(seg)
        pos = ei
    tail = x[pos:].copy()
    if len(tail) > fade:
        tail[:fade] *= np.linspace(0, 1, fade)
    pieces.append(tail)

    def remap(t):
        sh = 0.0
        for s, e in cuts:
            if t >= e:
                sh += e - s
            elif t > s:
                sh += t - s
        return t - sh
    return np.concatenate(pieces), [[w, round(remap(s), 3), round(remap(e), 3)] for w, s, e in words]


def prepare(spec_voice, cache_dir):
    """spec_voice: {file, words?, tighten?: {max_gap, keep}, gain_db?} -> (wav_path, words, duration)"""
    src = spec_voice['file']
    words = load_words(spec_voice['words']) if spec_voice.get('words') else None
    if words is None:
        wcache = os.path.join(cache_dir, 'words-' + hashlib.sha1(f'{os.path.abspath(src)}|{os.path.getmtime(src)}'.encode()).hexdigest()[:12] + '.json')
        if os.path.exists(wcache):
            words = json.load(open(wcache))
        else:
            words = whisper_words(src)
            json.dump(words, open(wcache, 'w'))
    x = decode(src)
    t = spec_voice.get('tighten', {'max_gap': 0.32, 'keep': 0.2})
    if t:
        x, words = tighten(x, words, t.get('max_gap', 0.32), t.get('keep', 0.2), hold=t.get('hold'))
    g = spec_voice.get('gain_db', 0)
    if g:
        x = x * 10 ** (g / 20)
    out = os.path.join(cache_dir, 'vo_final.wav')
    write_wav(out, x)
    json.dump(words, open(os.path.join(cache_dir, 'words_final.json'), 'w'))
    return out, words, len(x) / SR


# ---------------------------------------------------------------- does it say what we wrote?
_NUM = dict(zero='0', one='1', two='2', three='3', four='4', five='5', six='6', seven='7', eight='8', nine='9', ten='10',
            eleven='11', twelve='12', thirteen='13', fourteen='14', fifteen='15', sixteen='16', seventeen='17', eighteen='18',
            nineteen='19', twenty='20', thirty='30', forty='40', fifty='50', sixty='60', seventy='70', eighty='80', ninety='90')


SPOKEN_AS = {'ee-leet': 'elite'}   # APOLLO Dec 24: phonetic spellings the scripts feed TTS; a listener hears the real word


def _tokens(words):
    """[[word, start, end], ...] -> [(token, start, end)] with numbers and the site name written one way, so
    "forty-two" = "42", "a hundred sixty K" = "160k" and "mnaprep.com" = "mnaprep dot com"."""
    import re
    out = []
    for w, a, b in words:
        t = SPOKEN_AS.get(w.lower().strip('.,!?:;'), w.lower()).replace('\u2019', "'").replace('.com', ' dot com').replace('/', ' slash ')
        t = re.sub(r'(\d),(\d)', r'\1\2', t).replace('%', ' percent').replace('$', '').replace('&', ' and ').replace("'", '')
        for x in re.sub(r'[^a-z0-9 ]', ' ', t).split():
            x = re.sub(r'^(\d+)(st|nd|rd|th)$', r'\1', x)     # KUBRICK Dec 24: Whisper writes "31st" for "thirty-first"
            p = out[-1] if out else None
            if x in _ORD and p and p[0].isdigit() and int(p[0]) in range(20, 100, 10):
                x = str(_ORD[x])                                 # "thirty first" -> 30 + 1 -> "31"
            x = _NUM.get(x, x)
            if x == 'hundred' and p and (p[0] == 'a' or p[0].isdigit()):
                out[-1] = (str((1 if p[0] == 'a' else int(p[0])) * 100), p[1], b)
            elif x.isdigit() and p and p[0].isdigit() and ((int(p[0]) in range(20, 100, 10) and 0 < int(x) < 10) or
                                                           (int(p[0]) % 100 == 0 and 0 < int(p[0]) < 1000 and 0 < int(x) < 100)):
                out[-1] = (str(int(p[0]) + int(x)), p[1], b)
            elif x in ('k', 'm', 'b') and p and p[0].isdigit():
                out[-1] = (p[0] + x, p[1], b)
            else:
                out.append((x, a, b))
    return _clock(out)


def _clock(out):
    """KUBRICK Dec 25: a clock time is written one way. "twelve oh one" (12 oh 1), "12:01" (12 01) and "1201" all -> "1201";
    "eleven forty" (11 40) and "11:40" -> "1140". Ep 9's perfect read failed QA as '12 oh 1 -> 1201'."""
    res, i = [], 0
    while i < len(out):
        t = out[i]
        if t[0].isdigit() and 1 <= int(t[0]) <= 12 and len(t[0]) <= 2 and i + 1 < len(out):
            n = out[i + 1]
            if n[0] == 'oh' and i + 2 < len(out) and out[i + 2][0].isdigit() and len(out[i + 2][0]) == 1:
                res.append((t[0] + '0' + out[i + 2][0], t[1], out[i + 2][2])); i += 3; continue
            if n[0].isdigit() and len(n[0]) == 2 and int(n[0]) < 60 and (n[0][0] == '0' or int(n[0]) % 10 == 0):
                res.append((t[0] + n[0], t[1], n[2])); i += 2; continue
        res.append(t); i += 1
    return res


_ORD = {'first': 1, 'second': 2, 'third': 3, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9}
SYMBOL_WORDS = {'dollar', 'dollars', 'percent', 'slash', 'dot', 'point'}
# Same sound, different spelling: no listener can hear a difference (Jan 1: Illinois 'Urbana-Champaign' voiced right,
# Whisper wrote 'champagne', and the QA gate failed a clean take).
HOMOPHONES = [{'champaign', 'champagne'}, {'wharton', 'warton'}]


def real_ends(words, wav, floor=-40.0):
    """Word ends pulled back to where the sound really stops. Whisper lets the last word of a phrase run on into the
    silence ("mouth." 24.37-25.07, sound over at 24.7), and the lips, planned on those times, opened after the voice
    (Ep 10 judge, Dec 27). wav: 16 kHz mono, same clock as words: [[word, start, end], ...]."""
    import wave
    import numpy as np
    with wave.open(wav) as w:
        sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    h = sr // 100; n = len(a) // h
    db = 20 * np.log10(np.sqrt((a[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-6) if n else np.zeros(0)
    out = []
    for t, s, e in words:
        i, j = max(0, int(s * 100)), min(n, int(e * 100 + .5))
        loud = np.where(db[i:j] > floor)[0]
        out.append([t, s, round(float(min(e, max(s + .08, (i + loud[-1] + 1) / 100 + .04))), 3) if len(loud) else e])
    return out


def misheard(words, heard):
    """What a listener gets wrong: [(said, heard, start, end)]. Both arguments are [[word, start, end], ...]."""
    import difflib
    a, b = _tokens(words), _tokens(heard)
    ta, tb = [x[0] for x in a], [x[0] for x in b]
    res = []
    for op, i0, i1, j0, j1 in difflib.SequenceMatcher(None, ta, tb, autojunk=False).get_opcodes():
        if op == 'equal':
            continue
        x, y = ''.join(ta[i0:i1]), ''.join(tb[j0:j1])
        if x.replace('and', 'n') == y.replace('and', 'n'):        # "dead pan", "M and A" / "MNA": same sound
            continue
        xs = ''.join(t for t in ta[i0:i1] if t not in SYMBOL_WORDS)   # APOLLO Dec 22: Whisper writes "$10", "40%",
        if xs == y:                                                     # "/play", so a unit word has no token of its own
            continue
        if any({x, y} <= h for h in HOMOPHONES):
            continue
        if xs == 'mnaprep' and y.endswith('prep') and len(y) <= 10:    # "miniprep" / "eminiprep": the brand, heard fine
            continue
        if x and y and i1 - i0 == j1 - j0 == 1 and (x.startswith(y) or y.startswith(x)) and abs(len(x) - len(y)) <= 2:
            continue                                              # "checked" / "check": nobody hears that
        if i1 > i0:
            t0, t1 = a[i0][1], a[i1 - 1][2]
        else:
            t0 = t1 = a[i0][1] if i0 < len(a) else a[-1][2]      # after the last word: when the voice ends
        res.append((' '.join(ta[i0:i1]), ' '.join(tb[j0:j1]), round(t0, 2), round(t1, 2)))
    return res


def hear(path, words, cache_dir):
    """Transcribe audio the way a viewer hears it and compare with the words it should say. Cached by content.
    Returns the misses, or None when faster-whisper is not installed."""
    import importlib.util
    if importlib.util.find_spec('faster_whisper') is None:
        return None
    os.makedirs(cache_dir, exist_ok=True)
    p = os.path.join(cache_dir, 'heard-' + hashlib.sha1(open(path, 'rb').read()).hexdigest()[:12] + '.json')
    if os.path.exists(p):
        got = json.load(open(p))
    else:
        got = whisper_words(path)
        json.dump(got, open(p, 'w'))
    return misheard(words, got)

#@@ FILE vstudio/vqa.py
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

#@@ FILE vstudio/setup.sh | shell
# #!/usr/bin/env bash
# # Everything a vstudio build needs on a fresh container, about a minute. No talking-head models: run
# # social/studio/talk/setup.sh only when the spec has a "talk" shot (1.4 GB).
# set -e
# need=""
# python3 -c "import numpy, PIL" 2>/dev/null || need="$need numpy pillow"
# python3 -c "import cv2" 2>/dev/null || need="$need opencv-python-headless"
# python3 -c "import faster_whisper" 2>/dev/null || need="$need faster-whisper"
# # rembg cuts out NEW stills only (library cut-outs are saved in social/vid/lib/jake/mattes)
# python3 -c "import rembg" 2>/dev/null || need="$need rembg onnxruntime"
# if [ -n "$need" ]; then
#   python3 -m pip install -q $need 2>/dev/null || python3 -m pip install -q --break-system-packages $need
# fi
# command -v ffmpeg >/dev/null || { echo "ffmpeg is missing"; exit 1; }
# # exiftool writes the "made by AI" marker into every mp4 (Facebook's AI label; Metricool has no FB AI field, Dec 31)
# command -v exiftool >/dev/null || apt-get install -y -q libimage-exiftool-perl >/dev/null 2>&1 || (apt-get update -q >/dev/null 2>&1 && apt-get install -y -q libimage-exiftool-perl >/dev/null 2>&1) || echo "exiftool missing: AI tag will be skipped"
# python3 - <<'P'
# from faster_whisper import WhisperModel
# WhisperModel('small.en', device='cpu', compute_type='int8')
# print('vstudio ready')
# P

#@@ FILE jakerig/act.py
"""act: the acting. Turns "this still, this mood, these words, a card pops there" into a performance.

What makes a character read as alive is not that he moves but the ORDER in which he moves, so that is what is modelled:
  a thought      eyes jump first (2 frames), a blink covers big jumps, brows next, the head follows ~80 ms later,
                 the body after that, the hair last. While the head catches up the eyes roll back to stay on target.
  a reaction     lands ON the word: a small wind-up the other way, a snap into the drawn pose, a hair past it, settle.
  squash, stretch  his head goes short in the wind-up and long on the hit, a few percent, and rings out like something soft
  staying alive  breathing (he gasps or sighs with the reaction), fixation jitter of the eyes, a head that is never quite still.
  a second thought  on a later stressed word: one more thing that fits the mood, then he lets go.
  nothing extra  between thoughts he holds. Holding is what keeps it calm and readable at phone size.
Everything is a chain of springs solved at 240 Hz and read out at any moment, so there are no steps, no loops and no
two takes alike (seeded by the shot, so a rebuild gives the same take).
"""
import math, re, zlib
import numpy as np

HZ = 240
PRE = 1.6                      # seconds simulated before the shot starts, so he is already mid-life on frame 1
VOR = .0217                    # eye travel that cancels one degree of head turn (eyeball radius = .62 eye widths)
CH = ['yaw', 'pitch', 'roll', 'browr', 'browl', 'browin', 'smile', 'jaw', 'lx', 'ly', 'push', 'shrug', 'squint', 'hand', 'pupil', 'sq']
#        how fast (rad/s), how springy (1 = no overshoot), how late (s) each part follows the thought
BODY = dict(yaw=(11, .82, .075), pitch=(11, .78, .075), roll=(8.5, .85, .10), browr=(21, .70, .02), browl=(21, .70, .035),
            browin=(17, .8, .02), smile=(12, .85, .05), jaw=(17, .75, .02), lx=(6.5, .85, .13), ly=(8, .75, .11), push=(6, .9, .12),
            shrug=(9.5, .72, .06), squint=(18, .85, .01), hand=(9, .6, .09), pupil=(5.5, .9, .10),
            sq=(15, .46, .03))

FAR = dict(yaw=9., pitch=8., roll=8., browr=1.25, browl=1.25, browin=1.2, smile=1.2, jaw=1.2, squint=1.2, shrug=1.6, sq=.08, hand=1.3)

# before = the pose he comes from (undone at the hit), over = how far past the drawn pose the hit throws him,
# hold = where he stays, drift = slow change over the whole shot
MOODS = {
    'shock': dict(before=dict(sq=-0.014, pitch=2.6, browr=-.55, browl=-.55, lid=.16, jaw=-1., ly=.022, push=-.010, hand=-.3),
                  over=dict(sq=0.014, pitch=-3.4, browr=.6, browl=.6, lid=-.16, jaw=.95, ly=-.020, push=.018, shrug=.62, hand=.8),
                  hold=dict(lid=-.04, browr=.12, browl=.12, shrug=.12, pupil=-.22, jaw=.18, hand=.25), drift=dict(push=.012, pitch=-.6),
                  breath=(1.9, 1.15), shiver=.16, gaze='dart', blink=(2.6, 'fast')),
    'panic': dict(before=dict(sq=-0.012, pitch=1.4, browr=-.35, browl=-.3, lid=.12, yaw=1.6, ly=.012, hand=-.2),
                  over=dict(sq=0.013, pitch=-1.8, browr=.4, browl=.4, lid=-.14, shrug=.80, ly=-.016, yaw=-1.0, hand=.9),
                  hold=dict(lid=-.04, shrug=.22, browin=.15, pupil=-.15, hand=.3), drift=dict(push=.014, shrug=.12),
                  breath=(1.45, 1.25), shiver=.12, gaze='dart', blink=(1.7, 'double')),
    'tired': dict(before=dict(sq=0.012, pitch=-2.0, browr=.18, browl=.18, lid=-.10, ly=-.014, hand=.4), over=dict(sq=-0.022, pitch=1.4, lid=.12, ly=.010, shrug=-.35, hand=-.7),
                  hold=dict(lid=.10, browin=.10, hand=-.35), drift=dict(pitch=2.4, ly=.016, lid=.10, roll=1.2, hand=-.35),
                  breath=(4.2, 1.35), shiver=0, gaze='heavy', blink=(2.7, 'slow')),
    'sad': dict(before=dict(sq=0.01, pitch=-1.8, browin=-.2, ly=-.012, lid=-.06, hand=.3), over=dict(sq=-0.018, pitch=1.2, browin=.35, shrug=-.3, ly=.008, hand=-.6),
                hold=dict(browin=.22, lid=.05, hand=-.3), drift=dict(pitch=2.0, ly=.014, roll=-1.0, hand=-.3),
                breath=(3.9, 1.2), shiver=0, gaze='avoid', blink=(2.6, 'slow')),
    'smug': dict(before=dict(sq=-0.01, pitch=1.6, roll=-1.2, browl=-.35, browr=-.2, smile=-.5, lid=-.06, hand=-.3), over=dict(sq=0.012, pitch=-1.8, roll=1.4, browl=.9, browr=-.1, smile=.45, lid=.08, hand=.6),
                 hold=dict(browl=.35, smile=.25, lid=.07, squint=.25, pupil=.08, hand=.18), drift=dict(roll=1.6, pitch=-.8, smile=.25),
                 breath=(3.6, .9), shiver=0, gaze='lock', blink=(3.2, 'slow')),
    'deadpan': dict(before=dict(sq=0.006, pitch=-.8, browr=.1, browl=.1), over=dict(sq=-0.008, pitch=.7, lid=.05, hand=.3), hold=dict(lid=.03), drift=dict(push=.010, pitch=.5),
                    breath=(3.8, .8), shiver=0, gaze='lock', blink=(2.4, 'slow')),
    'happy': dict(before=dict(sq=-0.04, pitch=2.8, smile=-.5, browr=-.3, browl=-.3, ly=.034, roll=-2.0, hand=-1.), over=dict(sq=0.046, pitch=-3.0, smile=.35, browr=.5, browl=.5, ly=-.042, roll=2.2, shrug=.5, hand=1.2),
                  hold=dict(smile=.15, pupil=.16), drift=dict(roll=.8), bounce=(1.9, .026), breath=(2.4, 1.1), shiver=0, gaze='lively', blink=(3.1, 'fast')),
    'cringe': dict(before=dict(sq=0.012, pitch=-1.0, yaw=1.5, browin=-.2, ly=-.006, hand=-.2), over=dict(sq=-0.034, pitch=1.4, yaw=-2.2, browin=.45, shrug=.9, squint=.6, lid=.12, ly=.006, hand=.9),
                   hold=dict(shrug=.4, squint=.35, browin=.2, hand=.4), drift=dict(yaw=-1.2, shrug=.15), breath=(2.3, 1.0), shiver=.10, gaze='avoid', blink=(2.5, 'hard')),
    'awkward': dict(before=dict(sq=-0.01, pitch=-.8, smile=-.35, browr=-.2, browl=-.2, hand=-.3), over=dict(sq=0.014, pitch=.8, smile=.35, browr=.35, browl=.35, shrug=.6, roll=1.2, hand=.95),
                    hold=dict(shrug=.15, hand=.3), drift=dict(roll=1.0, smile=-.2), breath=(2.7, 1.0), shiver=.05, gaze='avoid', blink=(2.4, 'double')),
    'focus': dict(before=dict(sq=0.006, pitch=-1.2, browin=-.15), over=dict(sq=-0.008, pitch=1.0, browin=.3, squint=.3, hand=.35), hold=dict(browin=.12, squint=.12), drift=dict(push=.018, pitch=.8),
                  breath=(3.4, .85), shiver=0, gaze='read', blink=(3.1, 'fast')),
    'sleep': dict(before={}, over={}, hold={}, drift=dict(pitch=.6), breath=(4.6, 1.9), shiver=0, gaze='none', blink=(99, 'slow')),
}
KEYS = [('sleep', 'asleep|sleep|dozing|passed out'), ('shock', 'shock|jaw|gasp|stunned|scream|horror|realiz|slam'),
        ('panic', 'panic|overwhelm|stress|sweat|nervous|search|terrif|freak|scared|worried|anx'), ('cringe', 'cringe|wince|flinch|facepalm|ouch|regret|embarrass'),
        ('happy', 'cheer|happy|joy|celebrat|relief|relieved|excited|laugh|proud|win|hopeful|friendly|grin|warm|confident'), ('smug', 'smug|sly|scheming|cocky|smirk|bold'),
        ('awkward', 'awkward|sheepish|fake|shrug|unsure|polite|guilty|confus'), ('tired', 'tired|exhaust|slump|drain|heavy|melt|dead|burn|blank'),
        ('sad', 'sad|defeat|ghost|lonely|down|disappoint|empty|hurt|gloom'), ('focus', 'focus|typing|working|reading|think|calm|practice'), ('deadpan', 'deadpan|flat|bored|stare|neutral')]


# after the reaction he does not just hold: on a later stressed word (or when the shot runs long) he does ONE more thing that fits the
# mood, holds it, lets go. hold = s; nod / shake = how many; gaze = where the eyes go while he does it
MORE = {
    'shock': [dict(shake=2, amp=2.5, browin=.45, lid=-.06, hand=.6, hold=.62), dict(pitch=-2.6, browin=.60, push=.018, lid=-.10, jaw=.25, hand=.7, hold=.65)],
    'panic': [dict(yaw=3.2, shrug=.45, browin=.35, gaze=(.22, .02), hand=.8, hold=.55), dict(shake=2, amp=2.3, browin=.4, hand=.6, hold=.60)],
    'tired': [dict(shrug=-.60, pitch=2.4, ly=.016, lid=.20, sq=-.012, hand=-.7, hold=.95), dict(roll=2.4, lid=.12, browr=.35, hand=-.4, hold=.8)],
    'sad': [dict(pitch=2.4, browin=.40, ly=.010, gaze=(.02, .20), hand=-.5, hold=.95), dict(roll=-2.2, browin=.45, shrug=-.35, hand=-.5, hold=.8)],
    'smug': [dict(browr=.95, browl=-.25, roll=-2.4, smile=.60, squint=.25, hand=.6, hold=.80), dict(nod=1, amp=2.6, smile=.35, lid=.10, hand=.5, hold=.70)],
    'deadpan': [dict(browl=.85, roll=1.6, lid=.04, hand=.4, hold=.70), dict(pitch=1.6, lid=.24, browr=-.2, browl=-.2, hand=-.3, hold=.60)],
    'happy': [dict(nod=2, amp=2.2, smile=.30, browr=.35, browl=.35, hand=.8, hold=.70), dict(roll=2.6, smile=.35, browr=.55, browl=.55, shrug=.50, sq=.014, hand=1, hold=.65)],
    'cringe': [dict(yaw=-2.6, roll=-1.8, squint=.70, shrug=.55, browin=.35, hand=.8, hold=.70), dict(shake=2, amp=1.3, squint=.5, hand=.5, hold=.60)],
    'awkward': [dict(smile=.50, browr=.45, browl=.45, shrug=.60, roll=1.4, hand=1, hold=.60), dict(roll=-2.0, yaw=2.0, gaze=(.20, -.06), smile=-.60, hand=.7, hold=.70)],
    'focus': [dict(pitch=1.8, browin=.45, squint=.35, push=.012, hand=.4, hold=.85), dict(nod=2, amp=1.6, browr=.3, browl=.3, hand=.35, hold=.65)],
    'sleep': [],
}


def mood_of(text):
    """Free text ("dead tired, blank") -> one of MOODS. First hit in reading order of the text wins."""
    if text in MOODS:
        return text
    best = None
    for name, pat in KEYS:
        m = re.search(pat, (text or '').lower())
        if m and (best is None or m.start() < best[0]):
            best = (m.start(), name)
    return best[1] if best else 'deadpan'


def energy(face_px):
    """Small in the picture = act bigger, close-up = act smaller. face_px = brow to chin on the 1080 px frame."""
    return float(np.clip((400 / max(face_px, 1)) ** .75, .55, 1.45))


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * t * (t * (6 * t - 15) + 10)


class Take:
    def __init__(self, dur, mood='deadpan', look='camera', seed='', hit=None, beats=(), size=1.0, eyes=True, hands=(), fingers=(), cont=False):
        """dur s; hit = s when the reaction lands;
        beats = [{'t': s, 'gaze': (gx, gy), 'kind': 'look'|'accent'}]; size = energy (1 = normal);
        hands = what the rig's hands can do ({'wave', 'wag', 'rub', 'tap'}); fingers = [(play, how many, thumb)] per hand (rig.talents); cont = the shot before showed the same still: he is
        already in the pose, so no second wind-up, just a smaller push on the word."""
        self.dur, self.m = dur, MOODS[mood_of(mood)]
        self.mood, self.look = mood_of(mood), look
        self.rng = np.random.default_rng(zlib.crc32(str(seed).encode()))
        self.n = int(round((dur + PRE) * HZ)) + HZ // 4
        self.t = np.arange(self.n) / HZ - PRE
        self.hit = min(max(.10, .16 if hit is None else hit), max(.12, dur - .25))
        self.E, self.hands, self.cont = size * min(1., .55 + .375 * dur), set(hands), cont      # a one-second shot gets a smaller move
        self.fingers = list(fingers)
        self.beats = sorted(beats, key=lambda b: b['t'])
        self.solve(eyes)

    # ---- targets
    def step(self, a, at, rise=.10):
        return a * smooth((self.t - at) / rise + .5)

    def solve(self, eyes):
        t, m, E, rng, H = self.t, self.m, self.E, self.rng, self.hit
        T = {c: np.zeros(self.n) for c in CH}
        lid = np.zeros(self.n)

        def add(ch, v):
            nonlocal lid
            if ch == 'lid': lid = lid + v
            else: T[ch] = T[ch] + v
        # the reaction: before -> (wind-up) -> over -> hold
        for ch, v in ({} if self.cont else m['before']).items():
            add(ch, E * v * (1 - smooth((t - H) / .09 + .5)))
            add(ch, E * .35 * v * np.exp(-((t - (H - .11)) / .055) ** 2))              # the wind-up goes further away first
        for ch, v in m['over'].items():
            e = smooth((t - H) / .09 + .5) * np.exp(-np.maximum(t - H - .05, 0) / .24)
            add(ch, E * v * e * (.55 if self.cont else 1))
        for ch, v in m['hold'].items():
            add(ch, E * v * (1 if self.cont else smooth((t - H) / .30 + .3)))
        u = np.clip(t / max(self.dur, 1.2), 0, 1)
        for ch, v in m['drift'].items():
            add(ch, E * v * u * u * (3 - 2 * u) * min(1., self.dur / 2.2))
        add('push', .009 * t / max(self.dur, 1.5))                                          # he always leans in a hair: no frame is ever a freeze
        if m.get('bounce'):
            f, a = m['bounce']; a *= min(1., self.dur / 1.6)                               # a short shot has no room for a big jump
            ph = np.maximum(t - H, 0) * f
            env = np.exp(-np.maximum(t - H, 0) / 1.6) * (t > H)
            add('ly', -E * a * np.abs(np.sin(math.pi * ph)) * env); add('roll', E * 1.1 * np.sin(math.pi * ph) * env)
            add('hand', E * .8 * np.abs(np.sin(math.pi * ph)) * env)
            add('sq', E * .030 * min(1., self.dur / 1.6) * (np.abs(np.sin(math.pi * ph)) - .5) * env)                # long in the air, short on landing
        self.more = self.plan_more()
        # thoughts: where the eyes go, when
        G = self.gaze_plan() if eyes else [(-PRE, (0., 0.))]
        gx, gy = np.zeros(self.n), np.zeros(self.n)
        self.jumps = []
        prev = np.zeros(2)
        for k, (at, g) in enumerate(G):
            g = np.asarray(g, float)
            d = float(np.hypot(*(g - prev)))
            if k == 0:
                gx += g[0]; gy += g[1]
            elif d > 0:
                rise = .030 + .055 * min(1, d / .5)                                       # bigger jumps take longer: 1-3 frames
                s = smooth((t - at) / rise)
                arc = .10 * d * np.sin(math.pi * np.clip((t - at) / rise, 0, 1))           # eyes travel on an arc, never a ruler line
                gx += s * (g[0] - prev[0]); gy += s * (g[1] - prev[1]) + arc * (1 if abs(g[0] - prev[0]) > abs(g[1] - prev[1]) else 0)
                if d > .10:
                    self.jumps.append((at, d))
            prev = g
            # the head takes over part of every real look
            if d > .06 and k:
                add('yaw', self.step((g[0] - (G[k - 1][1][0])) * 9.0, at + .03, .16))
                add('pitch', self.step((g[1] - (G[k - 1][1][1])) * 7.0, at + .03, .16))
                add('roll', self.step((g[0] - (G[k - 1][1][0])) * 2.2, at + .05, .20))
        for at, b in self.more:
            on = smooth((t - at) / .16 + .5) * (1 - smooth((t - at - b['hold']) / .26 + .5))
            for ch, v in b.items():
                if ch in T or ch == 'lid': add(ch, E * v * on)
            for key, ch in (('nod', 'pitch'), ('shake', 'yaw')):
                if key in b:
                    u = np.clip((t - at) / b['hold'], 0, 1)
                    add(ch, E * b['amp'] * np.sin(math.pi * 2 * b[key] * u) * np.sin(math.pi * u) ** .5 if ch == 'yaw' else E * b['amp'] * np.sin(math.pi * b[key] * u) ** 2)
        busy = [at for at, _ in self.more]
        for b in self.beats:                                                              # a stressed word: brow flash + tiny nod
            if b.get('kind', 'accent') == 'accent' and abs(b['t'] - H) > .28 and all(abs(b['t'] - x) > .15 for x in busy):
                a = b.get('amp', 1.) * E
                p = np.exp(-((t - b['t'] - .02) / .085) ** 2)
                add('hand', a * (.55 * np.exp(-((t - b['t'] + .10) / .085) ** 2) - .45 * np.exp(-((t - b['t'] - .02) / .075) ** 2)))      # hands beat time with the voice
                add('pitch', 1.1 * a * p); add('browr', .28 * a * np.exp(-((t - b['t'] + .02) / .11) ** 2)); add('browl', .30 * a * np.exp(-((t - b['t'] + .01) / .11) ** 2))
        # never quite still
        for ch, a, f in (('yaw', .34, .42), ('pitch', .26, .37), ('roll', .22, .31), ('lx', .0030, .23), ('browr', .035, .5), ('browl', .035, .53), ('smile', .15, .35), ('jaw', .13, .45), ('hand', .13, .40)):
            add(ch, a * self.noise(f))
        if m['shiver']:
            env = smooth((t - H) / .15) * (.55 + .45 * np.exp(-np.maximum(t - H, 0) / .8))
            add('jaw', m['shiver'] * .55 * self.noise(5.) * env)                              # the lip trembles
            add('yaw', E * m['shiver'] * 2.2 * self.noise(6.5) * env); add('ly', E * m['shiver'] * .006 * self.noise(7.5) * env)
        # springs, each part late by its own delay
        w = np.array([BODY[c][0] for c in CH]); z = np.array([BODY[c][1] for c in CH])
        X = np.stack([np.interp(t - BODY[c][2], t, T[c]) for c in CH], 1)
        x, v, dt = X[0].copy(), np.zeros(len(CH)), 1 / HZ
        out = np.empty_like(X)
        for i in range(self.n):
            v += dt * (w * w * (X[i] - x) - 2 * z * w * v)
            x += dt * v
            out[i] = x
        S = {c: out[:, i] for i, c in enumerate(CH)}
        for c, a in FAR.items():                                                             # a face only goes so far, however big the acting
            S[c] = a * np.tanh(S[c] / a)
        # breathing: in 40%, out 60%. A fright starts with a gasp (breath in on the hit), a letdown with a sigh (breath out)
        per, amp = m['breath']
        first = {'shock': .0, 'panic': .0, 'cringe': .0, 'happy': .05, 'tired': .38, 'sad': .38}.get(self.mood, rng.random())
        ph = ((t - H) / per + first) % 1.0
        br = np.where(ph < .4, .5 - .5 * np.cos(math.pi * ph / .4), .5 + .5 * np.cos(math.pi * (ph - .4) / .6))
        S['breath'] = amp * br
        S['jaw'] = S['jaw'] + .10 * S['breath']; S['smile'] = S['smile'] - .05 * S['breath']      # the mouth breathes too: no frozen lips
        S['pitch'] = S['pitch'] - .35 * amp * (br - .5)
        # hair: a loose spring hanging on the head
        hxt = .0105 * S['yaw'] + S['lx'] + .010 * S['roll']; hyt = -.0085 * S['pitch'] + S['ly'] - .02 * S['breath']
        S['hx'], S['hy'] = self.trail(hxt, 15., .26), self.trail(hyt, 17., .28)
        # lids: blinks + follow the gaze (looking down closes them) + brows pull them open
        k = VOR
        ex, ey = gx - k * S['yaw'], gy - k * S['pitch']
        for ax, a in ((0, .012), (1, .009)):                                              # fixation jitter: tiny jumps, not a wobble
            j = np.zeros(self.n); at = -PRE
            while at < self.dur + .2:
                j[t >= at] = a * rng.normal() * .8; at += rng.uniform(.28, .75)
            j = np.convolve(j, np.ones(7) / 7, 'same')
            if ax == 0: ex = ex + j
            else: ey = ey + j
        L = self.trail_follow(lid + .30 * np.maximum(gy, 0) + .16 * np.minimum(gy, 0), 24., .80)
        L = np.where(L < 0, .15 * np.tanh(L / .15), L)                                       # wide, never popping out
        L = L - .03 * np.clip((S['browr'] + S['browl']) / 2, -1, 1)
        br_, bl_ = self.blinks(eyes)
        S['lidr'] = L + (1 - np.clip(L, -.3, .95)) * br_; S['lidl'] = L + (1 - np.clip(L, -.3, .95)) * bl_
        S['browr'] = S['browr'] - .20 * br_; S['browl'] = S['browl'] - .20 * bl_                  # brows dip and cheeks lift with it
        S['squint'] = S['squint'] + .18 * br_; S['smile'] = S['smile'] + .12 * br_
        S['pitch'] = S['pitch'] + .22 * np.convolve(br_, np.ones(24) / 24, 'same')           # the head dips a hair with a blink
        S['gx'], S['gy'] = ex, ey + .10 * br_                                                  # eyes roll down under the closing lid
        # hands: a wave or a wagging finger after the hit; typing comes in bursts, one finger group at a time
        z = np.zeros(self.n)
        f = 2.1 if 'wave' in self.hands else 1.35 if 'rub' in self.hands else 2.6
        env = smooth((t - H) / .15 + .5) * (1 if 'wave' in self.hands else np.exp(-np.maximum(t - H - (1.5 if 'rub' in self.hands else .5), 0) / .45))
        S['wave'] = np.sin(2 * math.pi * f * (t - H)) * env if self.hands & {'wave', 'wag', 'rub'} else z
        S['handb'] = .86 * np.interp(t - .075, t, S['hand']) + .10 * self.noise(.37)
        self.play(S)
        for k in (0, 1):
            y = z.copy(); at = -PRE + .13 * k
            while 'tap' in self.hands and at < self.dur + .1:
                y = np.maximum(y, np.exp(-((t - at) / .036) ** 2) * rng.uniform(.5, 1))
                at += rng.uniform(.15, .26) if rng.random() < .86 else rng.uniform(.40, .80)
            S[f'tap{k}'] = y
        self.S = S

    def play(self, S):
        """The fingers. S['f0'..]: 1 = lifted or spread, 0 = as drawn, below 0 = pressing. What they do follows the mood and the moment:
        typing stops at the hit, a thumb scrolls until the news lands, nervous hands drum, open hands spread and follow through."""
        t, H, rng, D, m = self.t, self.hit, self.rng, self.dur, self.mood
        calm = m in ('tired', 'sad', 'sleep')
        nerves = m in ('panic', 'awkward', 'shock', 'cringe')
        react = smooth((t - H) / .10 + .5) * np.exp(-np.maximum(t - H - .10, 0) / .55)
        lift = lambda at, a, w=.050: a * np.exp(-((t - at + .055) / w) ** 2) - .30 * a * np.exp(-((t - at - .012) / .030) ** 2)       # up, down, a small press
        k0 = 0
        for h, (kind, n, thumb) in enumerate(self.fingers):
            F = [np.zeros(self.n) for _ in range(n)]
            if kind == 'type':
                at, last = -PRE + rng.uniform(0, .2), -1
                stop = H + (.9 if m in ('shock', 'panic', 'cringe') else -9)                 # bad news: the typing stops dead
                while at < D + .1:
                    k = int(rng.integers(0, n)); k = (k + 1) % n if k == last else k; last = k
                    if not H - .12 < at < stop: F[k] += lift(at, rng.uniform(.65, 1.05))
                    at += rng.uniform(.10, .19) if rng.random() < .85 else rng.uniform(.35, .75)
            elif kind in ('drum', 'grip'):
                at = H + rng.uniform(.30, .60) + .2 * h + (1.05 if kind == 'grip' else 0)
                gap, amp = (rng.uniform(.50, .85), 1.) if nerves else (rng.uniform(1.6, 2.4), .65) if calm else (rng.uniform(.9, 1.4), .9)
                if kind == 'grip': amp *= .75
                back = rng.random() < .5
                while at < D:
                    step = rng.uniform(.060, .085) * (1.8 if calm else 1)
                    for i in range(n):                                        # a roll: one finger after the other
                        k = i if back else n - 1 - i
                        if k != thumb: F[k] += lift(at + i * step, amp * rng.uniform(.9, 1.15), .062 * (1.7 if calm else 1))
                    at += n * step + gap * rng.uniform(.8, 1.25)
                if kind == 'grip':                                            # now and then he takes the phone again: fingers open one by one, stay, close
                    at = H + rng.uniform(.55, .95)
                    while at < D:
                        for k in range(n):
                            if k != thumb: F[k] += 1.05 * smooth((t - at - .045 * k) / .16) * (1 - smooth((t - at - .30 - .06 * k) / .22))
                        at += rng.uniform(1.2, 1.9)
                for k in range(n):                                            # and they grab tighter when it hits
                    F[k] += self.E * (-.35 if not calm else .30) * np.interp(t - .018 * k, t, react) + .24 * self.noise(.55)
                if thumb is not None:
                    at = -PRE + rng.uniform(0, .4)
                    while at < D:
                        if not H - .1 < at < H + (1.1 if nerves else .5):
                            F[thumb] += np.where(t < at, np.exp(-((t - at) / .11) ** 2), np.exp(-((t - at) / .07) ** 2)) * rng.uniform(.8, 1.15) * 1.1
                        at += rng.uniform(.38, .60) if nerves else rng.uniform(.65, 1.2)
            elif kind == 'steeple':                                            # the villain: fingertips part and meet, twice
                for at in (H + .45, H + .72, H + 2.0, H + 2.27, H + 3.6):
                    for k in range(n): F[k] += (1. if k < 2 else .28) * np.exp(-((t - at - .03 * k) / .075) ** 2)
                for k in range(n): F[k] += .10 * self.noise(.5)
            else:                                                              # open hand, pointing finger: the wrist leads, the fingers trail and spread
                v = np.gradient(S['handb' if h else 'hand'] + .6 * S['wave'], 1 / HZ)
                for k in range(n):
                    e = self.E * .75 * np.interp(t - .03 * k, t, react) + .30 * self.noise(.60) - np.clip(.055 * np.interp(t - .022 * k, t, v), -.7, .7)
                    F[k] = self.trail_follow(e * (.45 if kind == 'point' else 1), 19., .48)
            for k in range(n):
                if k0 + k < 10: S[f'f{k0 + k}'] = np.clip(F[k], -.6, 1.35)
            k0 += n
        for k in range(k0, 10): S[f'f{k}'] = np.zeros(self.n)

    def plan_more(self):
        """[(s, what)]: the later moments of the shot, on stressed words when there are any, about 2 s apart."""
        rng, H, D = self.rng, self.hit, self.dur
        menu = MORE[self.mood]
        words = [b['t'] for b in self.beats if b.get('kind', 'accent') == 'accent']
        looks = [(b['t'], b['t'] + b.get('hold', .7)) for b in self.beats if b.get('kind') == 'look']
        out, free, k = [], H + (.70 if self.cont else .95), int(rng.integers(0, 2))
        while menu:
            b = menu[k % len(menu)]
            at = next((w for w in words if free <= w <= free + 1.2), free + rng.uniform(.05, .45))
            for a, z in looks:                                            # never on top of a look at a card
                if a - .5 < at < z: at = z + .12
            if at + .42 > D:                                              # the cut may come while he still holds it, not before it reads
                break
            out.append((at, b)); k += 1
            free = at + b['hold'] + rng.uniform(.95, 1.4)
        return out

    def noise(self, f):
        """Smooth random wander, about -1..1, around f Hz."""
        n = max(4, int(math.ceil((self.dur + PRE + 1) * f * 2)) + 4)
        k = self.rng.normal(0, .6, n)
        x = (self.t + PRE) * f * 2 + 1.5
        i = np.floor(x).astype(int); u = x - i
        p = [k[np.clip(i + d, 0, n - 1)] for d in (-1, 0, 1, 2)]
        return ((-u ** 3 + 3 * u ** 2 - 3 * u + 1) * p[0] + (3 * u ** 3 - 6 * u ** 2 + 4) * p[1] + (-3 * u ** 3 + 3 * u ** 2 + 3 * u + 1) * p[2] + u ** 3 * p[3]) / 6 * 1.5

    def trail_follow(self, target, w, z):
        x, v, o = target[0], 0., np.empty(self.n)
        for i in range(self.n):
            v += (w * w * (target[i] - x) - 2 * z * w * v) / HZ; x += v / HZ; o[i] = x
        return o

    def trail(self, target, w, z):
        """How far something loose lags behind what it hangs on."""
        return self.trail_follow(target, w, z) - target

    def gaze_plan(self):
        """[(time, (gx, gy))]: the first entry is where he looks before the shot starts. (0, 0) = as drawn."""
        rng, H, D, style = self.rng, self.hit, self.dur, self.m['gaze']
        looks = [b for b in self.beats if b.get('kind') == 'look']
        P = [(-PRE, (0., 0.))]
        busy = lambda a: any(abs(a - b['t']) < .35 for b in looks) or any(abs(a - x) < .3 for x, _ in self.more)
        if style in ('dart', 'lively'):
            s = 1 if rng.random() < .5 else -1
            P = [(-PRE, (.10 * s, .05)), (H - .06, (0., 0.))]
            at = H + rng.uniform(.38, .6)
            while at < D - .15:
                if not busy(at):
                    P.append((at, (float(s * rng.uniform(.13, .26)), float(rng.normal(0, .05))))); s = -s
                    if rng.random() < .45:
                        P.append((at + rng.uniform(.22, .4), (0., 0.)))
                at += rng.uniform(.45, .95)
        elif style == 'read':
            at, x = -PRE, -.10
            P = [(-PRE, (x, 0.))]
            while at < D:
                at += rng.uniform(.20, .30); x += rng.uniform(.045, .07)
                if x > .10: x, at = -.10, at + .05
                if not busy(at): P.append((at, (x, float(rng.normal(0, .008)))))
        elif style == 'avoid':
            s = 1 if rng.random() < .5 else -1
            P = [(-PRE, (0., 0.)), (H + .06, (.16 * s, .10))]
            if D > 1.1: P.append((H + rng.uniform(.6, .85), (0., 0.)))
            if D > 2.2: P.append((H + rng.uniform(1.4, 1.8), (-.12 * s, .08)))
        elif style == 'heavy':
            P = [(-PRE, (0., -.04)), (H + .05, (0., .05))]
            if D > 1.6: P.append((H + rng.uniform(.9, 1.3), (float(rng.normal(0, .10)), .10)))
        looks = looks + [dict(t=at + .02, gaze=b['gaze'], hold=b['hold']) for at, b in self.more if 'gaze' in b]
        for b in looks:
            P = [p for p in P if not b['t'] - .15 < p[0] < b['t'] + b.get('hold', .7)]
            P.append((b['t'], tuple(b['gaze'])))
            if b['t'] + b.get('hold', .7) < D - .1:
                P.append((b['t'] + b.get('hold', .7), tuple(b.get('back', (0., 0.)))))
        P.sort(key=lambda p: p[0])
        return P

    def blinks(self, eyes):
        """Two tracks 0..1 (right, left). Blinks sit where people blink: with a big jump of the eyes, after the point has landed,
        never on the word itself."""
        z = np.zeros(self.n)
        if not eyes:
            return z, z
        every, kind = self.m['blink']
        rng, D, H = self.rng, self.dur, self.hit
        shape = dict(fast=(.070, .025, .175), slow=(.110, .045, .260), hard=(.075, .130, .230), double=(.070, .020, .185))[kind]
        at = []
        for a, d in self.jumps:
            if d > .24 and a > .05: at.append(a - .035)
        x = H + rng.uniform(.42, .70)
        while x < D - .12:
            at.append(x); x += every * rng.uniform(.75, 1.3)
        x = -rng.uniform(.35, 1.2)
        at.append(x)
        keep = []
        for a in sorted(at):
            if keep and a - keep[-1] < 1.0: continue                    # one blink, not a flutter
            if any(b.get('kind', 'accent') == 'accent' and -.10 < b['t'] - a < .16 for b in self.beats): a += .20
            if any(-.12 < x - a < .20 for x, _ in self.more): a += .30
            if -.24 < a < .02: continue                          # never start a shot with his eyes shut
            if a + sum(shape[:2]) + .7 * shape[2] > D: continue      # nor cut away from him with his eyes shut
            if H - .22 < a < H + .22: continue                  # nor hide the reaction
            keep.append(a)
        self.blink_times = [a for a in keep if a > 0]
        if kind == 'double' and D > 1.2 and rng.random() < .5:                          # nerves: sometimes one more right after
            keep += [a + .36 for a in [a for a in keep if a > 0][:1] if a + .7 < D]
        c, h, o = shape
        tr = []
        for lag in (0., 0.):
            y = z.copy()
            for a in keep:
                u = self.t - a - lag
                b = np.where(u < c, smooth(u / c), np.where(u < c + h, 1., 1 - smooth(np.clip((u - c - h) / o, 0, 1) ** .85)))
                y = np.maximum(y, np.where((u > 0) & (u < c + h + o), b, 0))
            tr.append(y)
        return tr[0], tr[1]

    def at(self, t):
        """Pose at second t of the shot."""
        x = (t + PRE) * HZ
        i = min(max(int(x), 0), self.n - 2); u = min(1., max(0., x - i))
        return {k: float(v[i] * (1 - u) + v[i + 1] * u) for k, v in self.S.items()}

#@@ FILE jakerig/bake.py
#!/usr/bin/env python3
"""bake: stage 2. Turns a still + its measured poses into a rig: vid/lib/jake/rigs/<content hash>.npz (~150 KB).

  python3 social/studio/jakerig/bake.py [still.jpg ...] [--check out.jpg]     # seconds per still, no GPU, no torch

A rig holds no copy of the still, only what is needed to move it:
  fields   how every point of the face travels for a unit of head turn / nod / tilt / brow / smile / jaw (from neural.py)
  eyes     lid curves, eyeball without iris, whole iris, light on the eye, closed lid
  body     chin, brow, eye line and size of the face, so breathing, leaning and hair know where he is
rigs.json next to the stills holds the few hand corrections (an iris the fit gets wrong, hands that may move, ...).
"""
import io, json, math, os, sys
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import eyefit as E
from neural import CACHE

G = 128                       # the motion fields are smooth: a 128 grid over the 512 px face crop is plenty
FIELDS = ['yaw', 'pitch', 'roll', 'brow', 'browin', 'smile', 'jaw']


def png(a, q=95):
    ext, par = ('.webp', [cv2.IMWRITE_WEBP_QUALITY, q])
    a = a[..., [2, 1, 0, 3]] if a.ndim == 3 and a.shape[2] == 4 else a[..., ::-1] if a.ndim == 3 else a
    return np.frombuffer(cv2.imencode(ext, a, par)[1].tobytes(), np.uint8)


def flow(d, d0):
    """Backward motion: a point of the posed face d was at p + flow(p) on the neutral face d0."""
    g = lambda x: cv2.cvtColor(x, cv2.COLOR_RGB2GRAY)
    f = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    f.setFinestScale(0); f.setPatchSize(8); f.setPatchStride(3); f.setVariationalRefinementIterations(12)
    return f.calc(g(d), g(d0), None)


def extend(F, know, s):
    """Smooth a field where it was measured (know) and carry it on smoothly where it was not."""
    return E.fill(np.dstack([F, F[..., :1] * 0]).astype(np.float32), know, s)[..., :2]


def fields(z, fg, eyes_c, face_c, brow_x, soft=5.):
    """-> {name: (plus, minus)} smoothed 512-grid fields. fg/eyes_c/face_c = masks in crop px."""
    yy, xx = np.mgrid[0:512, 0:512].astype(np.float32)
    edge = np.clip(np.minimum(np.minimum(xx, 511 - xx), np.minimum(yy, 511 - yy)) / 60, 0, 1)
    edge = edge * edge * (3 - 2 * edge)
    know = (fg > .9) & ~eyes_c
    out = {}
    for k in FIELDS:
        rigid = k in ('yaw', 'pitch', 'roll')
        pair = []
        for sg in '+-':
            if 'r_' + k + sg not in z:
                pair.append(None); continue
            F = flow(z['r_' + k + sg], z['r_0'])
            F = np.dstack([cv2.medianBlur(F[..., i].copy(), 5) for i in (0, 1)])
            if k in ('brow', 'browin'):           # the soft render also repaints the eye: keep the brow's own motion only
                F = brow_field(k, 1 if sg == '+' else -1, *brow_x, eyes_c)
            else:
                F = extend(F, know, soft if rigid else 3.)
            m = edge if rigid else edge * cv2.GaussianBlur(face_c, (0, 0), 14)
            pair.append(tame(F * m[..., None], .62 if k in ('brow', 'browin') else .42))
        out[k] = pair
    return out


def tame(F, lim=.42):
    """No fold, ever: wherever a field stretches skin by more than lim per unit, smooth it until it does not."""
    n = F.shape[0] - 1
    yy, xx = np.mgrid[0:n + 1, 0:n + 1].astype(np.float32)
    rim = np.clip(np.minimum(np.minimum(xx, n - xx), np.minimum(yy, n - yy)) / 24, 0, 1)[..., None]
    blur = lambda a, s: cv2.GaussianBlur(a, (0, 0), s, borderType=cv2.BORDER_CONSTANT)          # nothing moves outside the face crop
    for s in (4, 7, 11, 17, 26):
        g = np.max([np.abs(np.gradient(F[..., i], axis=ax)) for i in (0, 1) for ax in (0, 1)], 0)
        bad = (g > lim).astype(np.float32)
        if bad.sum() < 4:
            break
        w = np.clip(cv2.GaussianBlur(cv2.dilate(bad, np.ones((9, 9))), (0, 0), 6) * 1.5, 0, 1)[..., None]
        F = F * (1 - w) + blur(F, s) * w
    return F * rim


def brow_field(kind, sign, lmk, Mi, eyes):
    """Brows are drawn, not measured: the soft render tilts a worried brow when asked to raise it, and repaints lids and wrinkles.
    brow +: the whole brow goes up, its arch a little more (-: down). browin +: the inner ends rise (worry), -: they drop and close in
    (anger). Carried by the forehead, dying out at eye, hairline, temple."""
    p = lmk @ np.float32(Mi[:2, :2]).T + np.float32(Mi[:2, 2])
    yy, xx = np.mgrid[0:512, 0:512].astype(np.float32)
    val, wei = np.zeros((512, 512, 2), np.float32), np.zeros((512, 512), np.float32)
    keep = np.ones((512, 512), np.float32)
    mid = p[145:185, 0].mean()
    for b0, b1, e0 in ((145, 165, 0), (165, 185, 24)):
        br, e = p[b0:b1], p[e0:e0 + 24]
        m = cv2.fillConvexPoly(np.zeros((512, 512), np.uint8), cv2.convexHull(np.int32(br)), 1) > 0
        c, w = br.mean(0), max(12., float(np.ptp(br[:, 0])))
        X, Y = (xx - c[0]) / w, (yy - c[1]) / w
        inn = (X * (1 if mid > c[0] else -1)).clip(-.6, .6)                                # -.5 = temple end, +.5 = nose end
        if kind == 'brow':
            A = np.dstack([X * 0, sign * w * (.175 - .10 * inn ** 2 - (.03 * inn if sign > 0 else 0))])
        else:
            t = np.clip(.5 + inn, 0, 1.1) ** 1.3
            A = np.dstack([sign * (-.02 if sign > 0 else .05) * w * t * (1 if mid > c[0] else -1), sign * .17 * w * t])
        A = A.astype(np.float32)
        drop = max(.12, (e[:, 1].min() - br[:, 1].max()) / w + .10)                       # brow to lid
        t = Y - (np.interp(xx[0], np.sort(br[:, 0]), br[np.argsort(br[:, 0]), 1]) - c[1])[None] / w
        fall = np.exp(-np.maximum(np.abs(X) - .45, 0) ** 2 / .10) * np.where(t < 0, np.exp(-(t / .62) ** 2), np.exp(-(np.maximum(t - .10, 0) / drop) ** 2 * 1.6))
        g = np.exp(-(X ** 2 + Y ** 2) / .5)[..., None]
        # the eye itself never rides along with the brow: only the skin between lid and brow opens up, and no further than skin can
        eye = eyes.astype(np.uint8) if eyes.any() else cv2.fillConvexPoly(np.zeros((512, 512), np.uint8), cv2.convexHull(np.int32(np.round(e))), 1)
        d = cv2.distanceTransform(1 - eye, cv2.DIST_L2, 5)
        gap = float(np.clip(np.percentile(d[m], 15), .10 * w, .6 * w))
        amp = float(np.percentile(np.hypot(*(A[m]).T), 80))
        A = A * min(1., .50 * gap / max(amp, 1e-3))
        near = g[..., 0] > .02
        keep = np.where(near, np.minimum(keep, np.clip(d / gap, 0, 1)), keep)
        val += A * fall[..., None] * g; wei += g[..., 0]
    keep = cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 1.2) * np.clip(cv2.distanceTransform(1 - eyes.astype(np.uint8), cv2.DIST_L2, 5) / 3, 0, 1)
    return (val / np.maximum(wei, 1e-4)[..., None] * keep[..., None]).astype(np.float32)


def shut_line(C, x0, x1, up, lo):
    """Where the lids meet on the closed-eye picture: the darkest smooth ARC around the lower lid. (Three numbers describe it, so it
    can never wriggle, whatever the picture looks like.) -> (line in the picture, line where his lids will meet)"""
    L = cv2.cvtColor(C, cv2.COLOR_RGB2GRAY).astype(np.float32)
    n = x1 - x0 + 1
    h = max(4., float((lo - up).max()))
    s = max(1., .4 * h / 40 + .6 * n / 60)
    D = cv2.GaussianBlur(L, (0, 0), s) - cv2.GaussianBlur(L, (0, 0), 5 * s)
    x = np.arange(x0, x1 + 1, dtype=np.float32)
    u = np.linspace(-1, 1, n)
    g = max(h, .55 * n)                                              # a squinting eye still shuts like a normal one
    c0, c1, c2 = [q.ravel() for q in np.meshgrid(np.linspace(-.40, .24, 33), np.linspace(-.16, .16, 9), np.linspace(-.22, .16, 9), indexing='ij')]
    ys = lo[x0:x1 + 1][None] + g * (c0[:, None] + c1[:, None] * u + c2[:, None] * (u * u - 1 / 3))
    ys = np.maximum(ys, up[x0:x1 + 1][None] + .3 * (lo - up)[x0:x1 + 1][None])
    v = cv2.remap(D, np.repeat(x[None], len(ys), 0), ys.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    m = np.abs(D[int(max(0, up.min())):int(lo.max() + .3 * g) + 1, x0:x1 + 1]).max() + 1e-3
    w = 1 - .6 * np.abs(u) ** 4
    cost = (v / m * w).mean(1) + 2.5 * (c0 + .06) ** 2 + .7 * c1 ** 2 + .7 * c2 ** 2
    line, y = (up + lo) / 2, (up + lo) / 2
    line[x0:x1 + 1] = E.smooth_curve(ys[int(np.argmin(cost))].astype(float), 2 * s)
    y[x0:x1 + 1] = np.minimum(line, lo + .02 * n)[x0:x1 + 1]
    return line, y


def lift(C, line, y, x0, x1, k):
    """Slide the closed lid so its lash line sits where his lids meet (the net shuts squinting eyes lower than they are drawn)."""
    n = len(C)
    d = np.zeros(n); d[x0:x1 + 1] = (line - y)[x0:x1 + 1]
    d = cv2.GaussianBlur(np.float32(d)[None], (0, 0), 4 * k)[0]
    if np.abs(d).max() < .4:
        return C
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    w = np.exp(-((yy - y[None]) / (3.2 * np.abs(d).max() + 4 * k)) ** 2)
    return cv2.remap(C, xx, (yy + d[None] * w).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def clean_lid(C, x0, x1, up, lo, k, solid):
    """The net sometimes leaves a ghost of the iris or the white of the eye on the closed lid. A lid is skin: colour comes from the skin
    around the eye, light and dark may only differ a little from it."""
    n = len(C)
    lab = cv2.cvtColor(C.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
    yy, xx = np.arange(n)[:, None], np.arange(n)[None]
    inside = (yy > up[None] - 3 * k) & (yy < lo[None] + 5 * k) & (xx > x0 - 4 * k) & (xx < x1 + 4 * k)
    know = ~inside & solid
    know &= lab[..., 0] > .68 * np.median(lab[..., 0][know])                    # lashes and creases are not skin tone
    base = E.fill(lab, know, 5 * k)
    d = lab - base
    lim = np.float32([6, 2, 2])
    d = lim * np.tanh(d / lim)
    m = cv2.GaussianBlur(inside.astype(np.float32), (0, 0), 2.5 * k)[..., None]
    out = cv2.cvtColor(np.float32(base + d), cv2.COLOR_LAB2RGB) * 255
    return np.clip(out * m + C * (1 - m), 0, 255).astype(np.uint8)


def eye(im, z, side, over, other=None, alpha=None):
    """One eye taken apart, in px of the 9:16 crop. Returns (dict, iris fit in crop px) or (None, None)."""
    lmk, i = z['lmk'], E.EYES[side][0]
    A, span = E.patch_matrix(lmk, side, E.S)
    k = span / E.S
    q = cv2.warpAffine(im, A, (E.S, E.S), flags=cv2.INTER_AREA if k > 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    m = None
    if over.get('open'):                      # hand-drawn outline, 256 patch px
        m = cv2.fillPoly(np.zeros((E.S, E.S), np.uint8), [np.int32(over['open'])], 1)
    else:
        m = E.opening(q, lmk[i:i + 24] @ A[:, :2].T + A[:, 2])
    if m is None:
        return None, None
    if over.get('iris'):
        el = list(over['iris']) + [0.] * (5 - len(over['iris'])) + [1.]
    else:
        el = E.iris(q, m, [v / k for v in other[:4]] if other else None)
    if el is None:
        return None, None
    if not over.get('open'):
        m = E.lash_off(q, m, el)
    # native ROI with whole-pixel offset: the eye is pasted back without a second resampling
    n = int(math.ceil(span))
    ox, oy = int(round(-A[0, 2] * k)), int(round(-A[1, 2] * k))
    ox, oy = max(0, min(ox, im.shape[1] - n)), max(0, min(oy, im.shape[0] - n))
    src = im[oy:oy + n, ox:ox + n]
    kk = n / E.S
    ball, ir, gl = E.take_apart(src, m, el, kk)
    x0, x1, U, D = E.lids(m)
    xs = (np.arange(n) + .5) / kk - .5
    up, lo = [np.interp(xs, np.arange(E.S), c) * kk for c in (U, D)]
    X0, X1 = int(math.ceil(x0 * kk)), int(math.floor((x1 + 1) * kk)) - 1
    # closed lid: the neural picture, with the still's own light put back
    B = z['M'].astype(np.float64).copy(); B[0, 2] -= ox; B[1, 2] -= oy
    W = lambda a: cv2.warpAffine(a, np.float32(B[:2]), (n, n), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    N0, C = W(z['r_0']), W(z['r_shut'])
    yy = np.arange(n)[:, None]
    skin = (yy < up[None] - 5 * kk) | (yy > lo[None] + 5 * kk)
    solid = alpha[oy:oy + n, ox:ox + n] > .95
    if (skin & solid).mean() < .15:
        solid = np.ones_like(solid)
    C = np.clip(C + E.fill(src.astype(np.float32) - N0, skin & solid, 4 * kk), 0, 255).astype(np.uint8)
    line, y = shut_line(C, X0, X1, up, lo)
    C = clean_lid(lift(C, line, y, X0, X1, kk), X0, X1, up, lo, kk, solid)
    g = cv2.GaussianBlur(alpha[oy:oy + n, ox:ox + n].astype(np.float32), (0, 0), 1.2 * kk)[..., None]
    C = np.clip(C * g + src * (1 - g), 0, 255).astype(np.uint8)                   # behind his cheek is the room, not skin
    return dict(off=np.int32([ox, oy, n]), x=np.int32([X0, X1]), up=np.float32(up), lo=np.float32(lo), shut=np.float32(y),
                iris_fit=np.float32([v * kk for v in el[:4]] + [el[4]]), ball=png(ball), iris=png(ir), glint=png(gl), skin=png(C)), \
        [v * k for v in el[:4]] + el[4:]


def behind(im, hole, band=30, r=4, reach=80):
    """The room behind him, continued from what is around him (exemplar fill: window bars go on as window bars, books as books).
    Only the band he can ever uncover is built patch by patch; deeper in, nobody will ever look. im = small RGB, hole = bool."""
    h, w = hole.shape
    out = im.astype(np.float32).copy()
    todo = hole.copy()
    deep = cv2.distanceTransform(hole.astype(np.uint8), cv2.DIST_L2, 5) > band
    conf = (~hole).astype(np.float32)
    k = np.ones((3, 3), np.uint8)
    src = cv2.erode((~hole).astype(np.uint8), np.ones((2 * r + 1,) * 2, np.uint8), borderType=cv2.BORDER_CONSTANT, borderValue=0) > 0      # centres of whole patches of real room
    if not src.any():
        return cv2.inpaint(im, hole.astype(np.uint8) * 255, 7, cv2.INPAINT_TELEA)
    pad = lambda a, v=0: cv2.copyMakeBorder(a, r, r, r, r, cv2.BORDER_CONSTANT, value=v)
    out = cv2.copyMakeBorder(out, r, r, r, r, cv2.BORDER_REPLICATE)
    SY, SX = np.zeros(out.shape[:2], np.float32), np.zeros(out.shape[:2], np.float32)          # where every filled pixel was taken from
    room = out.copy()
    todo, deep, conf, srcp = [pad(a.astype(np.uint8)) > 0 if a.dtype == bool else pad(a) for a in (todo, deep, conf, src)]
    while True:
        edge = todo & ~deep & (cv2.dilate((~todo).astype(np.uint8), k) > 0)
        edge[:r] = edge[-r:] = False; edge[:, :r] = edge[:, -r:] = False
        ys, xs = np.nonzero(edge)
        if not len(ys):
            break
        g = cv2.GaussianBlur(np.where(todo[..., None], 0, out).mean(2), (0, 0), 1.2) / np.maximum(cv2.GaussianBlur((~todo).astype(np.float32), (0, 0), 1.2), .05)
        gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)
        m = cv2.GaussianBlur(todo.astype(np.float32), (0, 0), 2)
        nx, ny = cv2.Sobel(m, cv2.CV_32F, 1, 0), cv2.Sobel(m, cv2.CV_32F, 0, 1)
        nn = np.sqrt(nx ** 2 + ny ** 2) + 1e-5
        data = np.abs(-gy * nx + gx * ny) / nn / 255 + .02
        pr = cv2.blur(conf, (2 * r + 1,) * 2) * data
        order = np.argsort(-pr[ys, xs])
        used = np.zeros_like(todo)
        n = 0
        for j in order:                                                  # a few far-apart patches per round: same result, much faster
            y, x = int(ys[j]), int(xs[j])
            if used[max(0, y - 3 * r):y + 3 * r + 1, max(0, x - 3 * r):x + 3 * r + 1].any():
                continue
            used[y, x] = True; n += 1
            q = (slice(y - r, y + r + 1), slice(x - r, x + r + 1))
            ok = ~todo[q]
            y0, y1, x0, x1 = max(r, y - reach), min(h + r, y + reach + 1), max(r, x - reach), min(w + r, x + reach + 1)
            win = out[y0 - r:y1 + r, x0 - r:x1 + r]
            e = cv2.matchTemplate(win, out[q], cv2.TM_SQDIFF, mask=np.repeat(ok[..., None], 3, 2).astype(np.float32))
            yy, xx = np.mgrid[y0:y1, x0:x1]
            e = e / max(1, ok.sum()) + .02 * np.hypot(yy - y, xx - x)
            e[~srcp[y0:y1, x0:x1]] = np.inf
            if not np.isfinite(e).any():
                e = np.where(srcp[r:h + r, r:w + r], 0, np.inf); y0 = x0 = r
            a, b = np.unravel_index(np.argmin(e), e.shape); a += y0; b += x0
            v = ~ok
            c = conf[q][ok].sum() / (2 * r + 1) ** 2
            P = out[q]; P[v] = out[a - r:a + r + 1, b - r:b + r + 1][v]
            SY[q][v], SX[q][v] = a - y, b - x
            conf[q][v] = c; todo[q][v] = False
            if n >= 24:
                break
    done = (SY != 0) | (SX != 0)                                          # let neighbours vote, so no patch keeps a hard edge
    yy, xx = np.mgrid[:out.shape[0], :out.shape[1]].astype(np.float32)
    acc, tot = np.zeros_like(out), np.zeros(out.shape[:2], np.float32)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            M = np.float32([[1, 0, dx], [0, 1, dy]]); size = out.shape[1::-1]
            sy, sx, ok = [cv2.warpAffine(a, M, size, flags=cv2.INTER_NEAREST) for a in (SY, SX, (~todo).astype(np.float32))]
            w = ok * float(np.exp(-(dy * dy + dx * dx) / (2 * (r * .6) ** 2)))
            fine = cv2.remap(1 - pad(hole.astype(np.float32), 1.), xx + sx, yy + sy, cv2.INTER_NEAREST)
            w = w * (fine > .5)
            acc += w[..., None] * cv2.remap(room, xx + sx, yy + sy, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE); tot += w
    vote = done & (tot > 1e-3)
    out[vote] = (acc / np.maximum(tot, 1e-3)[..., None])[vote]
    out, todo = out[r:-r, r:-r], todo[r:-r, r:-r]
    return cv2.inpaint(np.clip(out, 0, 255).astype(np.uint8), todo.astype(np.uint8) * 255, 5, cv2.INPAINT_TELEA)


def geometry(lmk):
    c = lmk[108:145]
    brow = lmk[145:185].mean(0)
    chin = c[np.argmax(((c - brow) ** 2).sum(1))]
    eyes = (lmk[0:24].mean(0) + lmk[24:48].mean(0)) / 2
    return dict(chin=chin.tolist(), brow=brow.tolist(), mid=eyes.tolist(), face=float(np.hypot(*(chin - brow))))


def bake(path, over=None, log=print):
    from PIL import Image
    import still2motion as s2m
    over = over or {}
    key = s2m.matte_key(path)
    p = os.path.join(CACHE, key + '.npz')
    z = dict(np.load(p)) if os.path.exists(p) else None
    im = np.asarray(s2m.cover_crop(Image.open(path).convert('RGB')))
    H, W = im.shape[:2]
    a = np.asarray(s2m.matte(path).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    out, meta = {}, dict(size=[W, H], eyes={})
    lmk = z['lmk']
    meta.update(geometry(lmk)); meta.update(over.get('geo', {}))
    meta['pose'] = [round(float(v), 1) for v in z['pose']]
    # eyes: the better-seen one first, its iris guides the other
    vis = {}
    for s in 'rl':
        o = over.get(s, {})
        vis[s] = (None, None) if o.get('off') or over.get('eyes') is False else eye(im, z, s, o, None, a)
    fit = {s: v[1] for s, v in vis.items() if v[1]}
    if len(fit) == 2:
        s0, s1 = ('r', 'l') if fit['r'][5] >= fit['l'][5] else ('l', 'r')
        if not over.get(s1, {}).get('iris'):
            vis[s1] = eye(im, z, s1, over.get(s1, {}), fit[s0], a)
    openings = np.zeros((H, W), np.uint8)
    for s, (d, _) in vis.items():
        if d is None:
            continue
        ox, oy, n = d['off']
        yy = np.arange(n)[:, None]
        openings[oy:oy + n, ox:ox + n] |= ((yy > d['up'][None] - n * .02) & (yy < d['lo'][None] + n * .02)).astype(np.uint8)
        meta['eyes'][s] = dict(seen=round(vis[s][1][5], 2))
        out.update({f'{s}_{k}': v for k, v in d.items()})
    Mi = np.linalg.inv(z['M'])
    crop = lambda x: cv2.warpAffine(x, np.float32(Mi[:2]), (512, 512), flags=cv2.INTER_LINEAR)
    hull = cv2.fillConvexPoly(np.zeros((H, W), np.uint8), cv2.convexHull(np.int32(lmk[108:185])), 1)
    f = fields(z, crop(a), cv2.dilate(crop(openings), np.ones((9, 9), np.uint8)) > 0, crop(hull).astype(np.float32), (lmk, Mi))
    pack = []
    for k in FIELDS:
        plus, minus = f[k]
        minus = -plus if minus is None else minus
        for F in ((plus - minus) / 2, (plus + minus) / 2):        # straight part and bend: F(u) = u*A + u^2*B
            F = cv2.resize(F, (G, G), interpolation=cv2.INTER_AREA)
            m = max(1e-3, float(np.abs(F).max()))
            pack.append((np.round(F / m * 127).astype(np.int8), m))
    out['fields'] = np.stack([q[0] for q in pack]); out['fscale'] = np.float32([q[1] for q in pack])
    k = W / 1536
    hard = cv2.dilate(np.uint8(a * 255), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * round(13 * k) + 1,) * 2)) > 20
    sm = (W // 4, H // 4)
    out['room'] = png(behind(cv2.resize(im, sm, interpolation=cv2.INTER_AREA), cv2.resize(hard.astype(np.uint8), sm, interpolation=cv2.INTER_NEAREST) > 0), 88)
    out['M'] = z['M']; out['lmk'] = np.float32(lmk)
    if over.get('hands'): meta['hands'] = over['hands']
    for k in ('anchor', 'axis', 'still'):
        if k in over: meta[k] = over[k]
    out['meta'] = json.dumps(meta)
    d = os.path.join(s2m.LIB, 'rigs'); os.makedirs(d, exist_ok=True)
    dst = os.path.join(d, key + '.npz')
    np.savez_compressed(dst, **out)
    log(f"{os.path.basename(path):30} {os.path.getsize(dst) / 1024:4.0f} KB  eyes {meta['eyes']}")
    return dst


def main():
    import still2motion as s2m
    names = [os.path.basename(a) for a in sys.argv[1:] if not a.startswith('--')]
    op = os.path.join(s2m.LIB, 'rigs.json')
    over = json.load(open(op)) if os.path.exists(op) else {}
    if not names:
        faces = json.load(open(os.path.join(s2m.LIB, 'faces.json')))['_faces']
        names = [k for k in sorted(faces) if os.path.exists(os.path.join(CACHE, s2m.matte_key(os.path.join(s2m.LIB, k)) + '.npz'))]
    cv2.setNumThreads(1)
    from concurrent.futures import ProcessPoolExecutor
    todo = [(os.path.join(s2m.LIB, n), over.get(n, {})) for n in names if over.get(n, {}).get('rig', True)]
    with ProcessPoolExecutor(min(4, len(todo) or 1)) as ex:
        list(ex.map(_one, todo))


def _one(a):
    try:
        return bake(*a)
    except Exception as e:
        print(f'{os.path.basename(a[0])}: FAILED {type(e).__name__}: {e}')


if __name__ == '__main__':
    main()

#@@ FILE jakerig/check.py
#!/usr/bin/env python3
"""check: every frame of every take, measured, before anything is drawn. (~0.02 s a frame, no picture needed.)

  python3 social/studio/jakerig/check.py                     # all rigged stills x their own mood x 2 lengths
  python3 social/studio/jakerig/check.py --moods all         # all stills x all 11 moods
  python3 social/studio/jakerig/check.py still.jpg --moods shock,smug

Fails a take when any frame has: a fold or smear (skin squeezed below 30% or stretched past 240%), a pop (a jump no spring
explains), a tremor nobody asked for, a frozen frame, eyes shut on the first frame, a blink longer or shorter than a real one,
or a head faster than a calm one.
"""
import argparse, json, math, os, sys
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import still2motion as s2m
import rig as R
from act import Take, MOODS, energy, mood_of

LIMIT = dict(squeeze=.30, stretch=2.4, gap=5.0, pop=26., head_mean=3.4, tremor=.9)
CAM = (1.0, 0.0, 0.0)


class Lite(R.Rig):
    """A rig without its pictures: geometry only."""

    def __init__(self, still):
        z = dict(np.load(R.rig_path(still)))
        m = self.meta = R.meta_of(z, still)
        self.w, self.h = m['size']
        self.s0, self.o0 = R.W / self.w, (0., 0.)
        self.fields = z['fields'].astype(np.float32) / 127 * z['fscale'][:, None, None, None]
        self.J, self.Mi = np.float32(z['M'][:2, :2]), np.float32(np.linalg.inv(z['M'])[:2])
        self.chin, self.brow, self.mid = [np.float32(m[k]) for k in ('chin', 'brow', 'mid')]
        self.fs, self.anchor = float(m['face']), float(m.get('anchor', 2.4))
        self.sides()
        a = np.asarray(s2m.matte(still).resize((R.W // R.Q, R.H // R.Q)))
        self.on = a > 128
        self.finger = np.zeros_like(self.on)                         # round the fingers: a crease may open there
        for G in self.hands:
            x0, x1, y0, y1 = [int(np.clip(v * self.s0 / R.Q, 0, 9999)) for v in G['box']]
            self.finger[y0:y1, x0:x1] = True


def analyze(r, take, dur, fps=30):
    n = round(dur * fps)
    P = []
    out = dict(squeeze=9., stretch=0., frames=n)
    on = r.on[1:, 1:] & r.on[:-1, 1:] & r.on[1:, :-1]
    q = R.Q / r.s0
    for i in range(n):
        X, Y = r.maps(CAM, take.at(i / fps))
        xx, xy = np.diff(X, axis=1)[1:] / q, np.diff(X, axis=0)[:, 1:] / q
        yx, yy = np.diff(Y, axis=1)[1:] / q, np.diff(Y, axis=0)[:, 1:] / q
        full = xx * yy - xy * yx
        det = full[on]; skin = full[on & ~r.finger[1:, 1:]]
        out['squeeze'] = min(out['squeeze'], 1 / max(1e-3, float(np.percentile(det, 99.95))), )
        out['stretch'] = max(out['stretch'], 1 / max(1e-3, float(np.percentile(skin, .05))))
        out['gap'] = max(out.get('gap', 0), 1 / max(1e-3, float(np.percentile(det, .05))))
        out['fold'] = min(out.get('fold', 9), float(det.min()))
        P.append((X * r.s0, Y * r.s0))
    d = np.array([np.sqrt((P[i][0] - P[i - 1][0]) ** 2 + (P[i][1] - P[i - 1][1]) ** 2)[r.on] for i in range(1, n)])
    mx = d.max(1)
    out['pop'] = float(mx.max()); out['frozen'] = int((mx < .015).sum())
    gx = int(r.mid[0] * r.s0 / R.Q); gy = int((r.mid[1] * .6 + r.chin[1] * .4) * r.s0 / R.Q)
    gx, gy = min(max(gx, 0), R.W // R.Q - 1), min(max(gy, 0), R.H // R.Q - 1)
    h = np.array([(p[0][gy, gx], p[1][gy, gx]) for p in P])
    v = np.diff(h, axis=0)
    out['head_mean'] = float(np.hypot(*v.T).mean()); out['head_top'] = float(np.hypot(*v.T).max())
    a = np.diff(v, axis=0)
    out['tremor'] = float(np.abs(np.diff(a, axis=0)).mean()) if len(a) > 2 else 0.   # change of acceleration, px/frame^3
    L = np.array([[take.at(i / fps)['lidr'], take.at(i / fps)['lidl']] for i in range(n)])
    out['shut_first'] = float(L[0].max()); out['shut_last'] = float(L[-1].max())
    out['blinks'] = len(getattr(take, 'blink_times', []))
    s, runs, k = L.max(1) > .55, [], 0
    for x in list(s) + [False]:
        if x: k += 1
        elif k: runs.append(k); k = 0
    out['blink_frames'] = runs
    return out


def problems(o, mood, eyes=True):
    p = []
    if o['fold'] <= .05 or o['squeeze'] < LIMIT['squeeze']: p.append(f"fold/smear (squeeze {o['squeeze']:.2f}, det {o['fold']:.2f})")
    if o['stretch'] > LIMIT['stretch']: p.append(f"stretch {o['stretch']:.2f}")
    if o['gap'] > LIMIT['gap']: p.append(f"fingers torn {o['gap']:.1f}")
    if o['pop'] > LIMIT['pop']: p.append(f"pop {o['pop']:.0f} px")
    if o['frozen']: p.append(f"{o['frozen']} frozen frames")
    if o['head_mean'] > LIMIT['head_mean']: p.append(f"head {o['head_mean']:.1f} px/frame")
    if o['tremor'] > LIMIT['tremor'] * (1.6 if MOODS[mood]['shiver'] else 1): p.append(f"tremor {o['tremor']:.2f}")
    if eyes and mood not in ('sleep',):
        if o['shut_first'] > .6: p.append('eyes shut on frame 1')
        if o['shut_last'] > .6: p.append('eyes shut on the last frame')
        if any(b > 13 for b in o['blink_frames']): p.append(f"blink of {max(o['blink_frames'])} frames")
    return p


def one(a):
    still, mood, dur = a
    r = Lite(still)
    t = Take(dur, mood, seed=os.path.basename(still), hit=min(.35, dur * .3), beats=[dict(t=dur * .62, kind='look', gaze=[.25, -.2], hold=.6)] if dur > 1.4 else [],
             size=energy(r.fs * r.s0), eyes=bool(r.meta['eyes']), **R.talents(r.meta))
    o = analyze(r, t, dur)
    return os.path.basename(still), mood, dur, o, problems(o, mood, bool(r.meta['eyes']))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('stills', nargs='*'); ap.add_argument('--moods', default='own'); ap.add_argument('--durs', default='1.2,2.4'); ap.add_argument('-v', action='store_true')
    a = ap.parse_args()
    faces = json.load(open(os.path.join(s2m.LIB, 'faces.json')))['_faces']
    names = [os.path.basename(s) for s in a.stills] or [k for k in sorted(faces) if R.has_rig(os.path.join(s2m.LIB, k))]
    todo = []
    for n in names:
        own = mood_of(R.row(n).get('mood') or faces[n].get('mood', ''))
        for m in ([own] if a.moods == 'own' else [k for k in MOODS if k != 'sleep'] if a.moods == 'all' else a.moods.split(',')):
            todo += [(os.path.join(s2m.LIB, n), m, float(d)) for d in a.durs.split(',')]
    cv2.setNumThreads(1)
    from concurrent.futures import ProcessPoolExecutor
    bad = 0; res = []
    with ProcessPoolExecutor(min(4, len(todo))) as ex:
        for n, m, d, o, p in ex.map(one, todo, chunksize=2):
            res.append(o); bad += bool(p)
            if p or a.v:
                print(f"{'FAIL' if p else 'ok  '} {n[:28]:28} {m:8} {d}s  head {o['head_mean']:.1f} (top {o['head_top']:.0f})  most {o['pop']:.0f} px  squeeze {o['squeeze']:.2f} stretch {o['stretch']:.2f} "
                      f"tremor {o['tremor']:.2f} blinks {o['blinks']} {o['blink_frames']}  {'; '.join(p)}")
    f = sum(o['frames'] for o in res)
    print(f"{len(res)} takes, {f} frames checked, {bad} takes with a problem. Head {np.mean([o['head_mean'] for o in res]):.2f} px/frame on average.")
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()

#@@ FILE jakerig/eyefit.py
"""eyefit: take one of Jake's eyes apart on a still: lids, eyeball, iris, light. (Bake time only.)

Face-landmark nets are trained on people; on Jake's huge Pixar eyes their outline is off by up to half an eye, so the
landmarks only say where to look. The outline comes from the picture itself (skin vs. eyeball colours, GrabCut), the
iris is an ellipse fitted to its visible rim (the rim hidden behind a lid is ignored). Then:
  ball   the eyeball with the iris painted away (so the iris can move and nothing is left behind)
  iris   the whole iris, also the part the lid was hiding, without the light on it
  glint  the window/lamp reflection: it sits on the wet surface and must not travel with the iris
"""
import math
import numpy as np
import cv2

EYES = {'r': (0, 197), 'l': (24, 198)}       # first landmark of each 24-point outline (r = left side of the picture)
S = 256                                       # outlines are measured in a 256 px patch
sm = lambda x: x * x * (3 - 2 * x)


def patch_matrix(lmk, side, size, roll=0.):
    """2x3 matrix picture px -> patch px. The patch is upright in face space (roll = face tilt in degrees)."""
    e = lmk[EYES[side][0]:EYES[side][0] + 24]
    c, s = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    R = np.float32([[c, s], [-s, c]])
    q = e @ R.T
    ctr = (q.min(0) + q.max(0)) / 2
    r = max(np.ptp(q[:, 0]), np.ptp(q[:, 1])) * 1.15
    k = size / (2 * r)
    return np.float32(np.hstack([k * R, (size / 2 - k * ctr)[:, None]])), 2 * r


def opening(im, poly):
    """Mask of the visible eyeball. poly = landmark outline in patch px (rough)."""
    m = np.full((S, S), cv2.GC_BGD, np.uint8)
    c = poly.mean(0)
    grow = lambda s: np.round(c + (poly - c) * s).astype(np.int32)
    span = np.ptp(poly, axis=0)
    cv2.ellipse(m, (int(c[0]), int(c[1])), (int(span[0] * .78), int(max(span[1], span[0] * .62))), 0, 0, 360, cv2.GC_PR_BGD, -1)
    cv2.fillPoly(m, [grow(1.0)], cv2.GC_PR_FGD)
    cv2.fillPoly(m, [grow(.45)], cv2.GC_FGD)
    cv2.setRNGSeed(1)
    cv2.grabCut(cv2.bilateralFilter(im, 7, 30, 5), m, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    f = ((m == 1) | (m == 3)).astype(np.uint8)
    f = cv2.morphologyEx(f, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
    n, lb, st, _ = cv2.connectedComponentsWithStats(f)
    if n < 2:
        return None
    f = (lb == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8)
    h = cv2.convexHull(cv2.findContours(f, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0][0])
    return cv2.fillPoly(np.zeros_like(f), [h], 1)


def smooth_curve(y, s):
    """Gaussian smoothing that keeps the ends in place."""
    r = int(3 * s)
    p = np.concatenate([2 * y[0] - y[r:0:-1], y, 2 * y[-1] - y[-2:-r - 2:-1]]) if len(y) > r + 1 else y
    k = np.exp(-np.arange(-r, r + 1) ** 2 / (2 * s * s)); k /= k.sum()
    return np.convolve(p, k, 'valid') if len(p) > len(y) else y


def lids(mask):
    """Upper and lower lid as y for every patch column (outside the corners both run on, meeting at the corner)."""
    cols = np.where(mask.any(0))[0]
    x0, x1 = int(cols[0]), int(cols[-1])
    up = smooth_curve(np.array([np.argmax(mask[:, x]) for x in range(x0, x1 + 1)], float), 3)
    lo = smooth_curve(np.array([S - np.argmax(mask[::-1, x]) for x in range(x0, x1 + 1)], float), 3)
    a, b = (up[0] + lo[0]) / 2, (up[-1] + lo[-1]) / 2
    U, D = np.empty(S), np.empty(S)
    U[:x0], D[:x0], U[x1 + 1:], D[x1 + 1:] = a, a, b, b
    U[x0:x1 + 1], D[x0:x1 + 1] = up, lo
    return x0, x1, U, D


def lash_off(im, mask, el):
    """The dark lash line belongs to the lid, not to the eyeball (it has to ride on the lid): push the upper edge of the opening under it."""
    lum = cv2.GaussianBlur(im, (0, 0), .8).astype(np.float32).mean(2)
    x0, x1, U, D = lids(mask)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    c, s = math.cos(math.radians(el[4])), math.sin(math.radians(el[4]))
    rho = np.sqrt(((c * (xx - el[0]) + s * (yy - el[1])) / el[2]) ** 2 + ((c * (yy - el[1]) - s * (xx - el[0])) / el[3]) ** 2)
    core = (mask > 0) & (rho > 1.1)
    if core.sum() < 80:
        return mask
    white = np.percentile(lum[core], 75)
    h = float((D - U).max())
    off = np.full(S, np.nan)
    for x in range(x0 + 2, x1 - 1):
        y, y1 = int(round(U[x])), int(round(U[x] + min(.30 * h, .7 * (D[x] - U[x]))))
        if y1 - y < 3 or (rho[y:y1 + 3, x] < 1.12).any():
            continue
        dark = np.where(lum[y:y1, x] < .66 * white)[0]
        if len(dark) and dark[0] <= 4:
            run = dark[np.concatenate([[True], np.diff(dark) <= 2]).cumprod().astype(bool)]
            off[x] = run[-1] + 2
        else:
            off[x] = 0
    g = np.isfinite(off)
    if g.sum() < 8 or np.nanmax(off) < 1.5:
        return mask
    o = np.interp(np.arange(S), np.arange(S)[g], off[g])[x0:x1 + 1]
    o = smooth_curve(cv2.medianBlur(np.float32(o)[None], 5)[0].astype(float), 4)
    up = np.minimum(U[x0:x1 + 1] + o, D[x0:x1 + 1] - 1)
    x = np.arange(x0, x1 + 1)
    p = np.concatenate([np.stack([x, up], 1), np.stack([x, D[x0:x1 + 1] - 1], 1)[::-1]])
    m = cv2.fillPoly(np.zeros_like(mask), [np.round(p).astype(np.int32)], 1)
    return m if m.sum() > .5 * mask.sum() else mask


def iris(im, mask, other=None):
    """[cx, cy, rx, ry, tilt deg, seen] of the iris: the ellipse that best matches the dark disc inside the opening.
    Only what the lids leave visible is compared, so a half-hidden iris still gets its true size.
    other = the fit of the second eye, in this patch's px: Jake's two irises match, so it settles unclear cases."""
    from scipy.optimize import minimize
    lab = cv2.cvtColor(im, cv2.COLOR_RGB2LAB).astype(np.float32)
    ell = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r, r))
    core = cv2.erode(mask, ell(7)) > 0
    if core.sum() < 200:
        return None
    L = lab[..., 0]
    hi = np.percentile(L[core], 80)
    sc = np.median(lab[core & (L > hi - 14)], 0)
    d = np.sqrt((((lab - sc) * [1, 1.3, 1.3]) ** 2).sum(2))
    d[L > hi + 6] = 0
    t, _ = cv2.threshold(np.clip(d[core], 0, 255).astype(np.uint8), 0, 255, cv2.THRESH_OTSU)
    b = ((d > t) & core).astype(np.uint8)
    b = cv2.morphologyEx(cv2.morphologyEx(b, cv2.MORPH_CLOSE, ell(21)), cv2.MORPH_OPEN, ell(11)) * core
    n, lb, st, _ = cv2.connectedComponentsWithStats(b)
    if n < 2:
        return None
    b = lb == 1 + int(np.argmax(st[1:, 4]))
    yy, xx = np.nonzero(core)
    v = b[yy, xx].astype(np.float32)
    x, y, w, h = cv2.boundingRect(b.astype(np.uint8))
    r0 = max(w, h) / 2 if other is None else math.sqrt(other[2] * other[3])
    asp = 1.0 if other is None else other[2] / other[3]

    def cost(p):
        rx, ry = math.exp(p[2]), math.exp(p[3])
        c, s = math.cos(p[4]), math.sin(p[4])
        X, Y = xx - p[0], yy - p[1]
        rho = np.sqrt(((c * X + s * Y) / rx) ** 2 + ((c * Y - s * X) / ry) ** 2)
        e = 1 / (1 + np.exp((rho - 1) * min(rx, ry) / 1.5))
        iou = (e * v).sum() / (e + v - e * v).sum()
        k = .02 if other is None else .06
        return 1 - iou + k * ((p[2] - p[3] - math.log(asp)) / .12) ** 2 + (k * ((p[2] + p[3]) / 2 - math.log(r0)) ** 2 / .01 if other is not None else 0) + .3 * p[4] ** 2
    best = None
    for dy in (0, -.5, .5):
        for sc_ in (1, 1.25):
            r = minimize(cost, [x + w / 2, y + h / 2 + dy * r0, math.log(r0 * sc_), math.log(r0 * sc_), 0], method='Nelder-Mead',
                         options=dict(maxiter=400, initial_simplex=None, xatol=.02, fatol=1e-4))
            if best is None or r.fun < best.fun:
                best = r
    p = best.x
    el = [float(p[0]), float(p[1]), math.exp(p[2]), math.exp(p[3]), math.degrees(p[4])]
    return el + [float(v.sum() / (math.pi * el[2] * el[3]))]


def fill(img, know, sig):
    """Smooth picture through the known pixels (coarse to fine), known pixels unchanged apart from a soft seam."""
    out, acc = np.zeros_like(img, np.float32), np.zeros(img.shape[:2], np.float32)
    k = know.astype(np.float32)
    for s in (sig, sig * 2.5, sig * 7, sig * 20):
        w = cv2.GaussianBlur(k, (0, 0), s)
        v = cv2.GaussianBlur(img * k[..., None], (0, 0), s) / np.maximum(w, 1e-5)[..., None]
        g = np.clip(w * 6, 0, 1) * (1 - acc)
        out += v * g[..., None]; acc += g
    out += (1 - acc)[..., None] * (img * k[..., None]).sum((0, 1)) / max(k.sum(), 1)
    return out


def take_apart(im, mask, el, k):
    """im = eye patch at full resolution, mask/el measured in the 256 patch, k = full res / 256."""
    n = im.shape[0]
    f = im.astype(np.float32)
    M = cv2.resize(mask.astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC) > .5
    cx, cy, rx, ry = [v * k for v in el[:4]]
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    c, s = math.cos(math.radians(el[4])), math.sin(math.radians(el[4]))
    rho = np.sqrt(((c * (xx - cx) + s * (yy - cy)) / rx) ** 2 + ((c * (yy - cy) - s * (xx - cx)) / ry) ** 2)
    core = cv2.erode(M.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * max(1, round(2.2 * k)) + 1,) * 2)) > 0
    # eyeball without the iris
    know = cv2.erode(M.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * max(1, round(4 * k)) + 1,) * 2)) > 0
    know &= rho > 1.18
    if know.sum() < 60:
        know = core & (rho > 1.05)
    ball = fill(f, know, 3 * k)
    s = cv2.GaussianBlur(know.astype(np.float32), (0, 0), 1.6 * k)[..., None]
    s = np.clip((s - .5) * 2, 0, 1)
    ball = f * s + ball * (1 - s)
    # iris: light off, hidden part from the mirrored side, else the ring average
    lum = f.mean(2)
    ring = np.clip((rho * 40).astype(int), 0, 47)
    vis = core & (rho < 1.12)
    med = np.array([np.median(f[vis & (ring == i)], 0) if (vis & (ring == i)).sum() > 6 else [np.nan] * 3 for i in range(48)])
    for c in range(3):
        g = np.isfinite(med[:, c]); med[:, c] = np.interp(np.arange(48), np.arange(48)[g], med[g, c]) if g.any() else 0
    r40 = np.clip(rho * 40, 0, 46.99); i0 = r40.astype(int); w = (r40 - i0)[..., None]
    avg = (med[i0] * (1 - w) + med[i0 + 1] * w).astype(np.float32)
    white = np.percentile(lum[core], 90)      # light = nearly as bright as the white of the eye, and not coloured
    glint = (lum > .72 * white) & ((lum - avg.mean(2)) > 40) & (f.max(2) - f.min(2) < .45 * f.max(2)) & vis & (rho < .93)
    glint = cv2.morphologyEx(glint.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    gd = cv2.dilate(glint, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * max(1, round(2.5 * k)) + 1,) * 2)) > 0
    good = (vis & ~gd).astype(np.float32)
    mx, my = 2 * cx - xx, yy
    mir = cv2.remap(f, mx, my, cv2.INTER_LINEAR); mg = cv2.remap(good, mx, my, cv2.INTER_LINEAR)
    pnt = cv2.remap(f, mx, 2 * cy - yy, cv2.INTER_LINEAR); pg = cv2.remap(good, mx, 2 * cy - yy, cv2.INTER_LINEAR)
    b = lambda a, s: cv2.GaussianBlur(a, (0, 0), s * k)
    side = lambda a, g: (avg + (a - avg - b((a - avg) * g[..., None], 6) / np.maximum(b(g, 6), .05)[..., None]))   # texture only, not the light side
    hid = np.where(mg[..., None] > .98, side(mir, mg), np.where(pg[..., None] > .98, side(pnt, pg), avg))
    g = np.clip(b(good, 1.4) * 2 - 1, 0, 1)[..., None]
    spr = f * g + hid * (1 - g)
    a = np.clip((1.03 - rho) * min(rx, ry) / (1.6 * k) + .5, 0, 1)
    ga = np.clip(b(gd.astype(np.float32), 1.0), 0, 1) * (vis > 0)
    gl = np.clip(f - spr, 0, 255) * ga[..., None]
    q = lambda x: np.clip(np.round(x), 0, 255).astype(np.uint8)
    return q(ball), np.dstack([q(spr), q(a * 255)]), q(gl)

#@@ FILE jakerig/eyepatch.py
"""Trace an eye by hand when bake.py can't find it (seen ~0.0: profiles, secondary characters, stylised eyes).

    python3 social/studio/jakerig/eyepatch.py <still.jpg> <l|r> out.jpg

Draws the eye's 256 px rig patch at 3x with a 16 px grid (labels in patch px). Read the lid outline and the iris off
the grid and put them in rigs.json for that still:
    "l": {"open": [[x, y], ...], "iris": [cx, cy, rx, ry, tilt]}, "r": {"off": true}
then bake.py + sheet.py + check.py. Needs the still's neural cache (add.sh step 1). KUBRICK, Dec 28, 2026: Chloe's
eye in the Ep 9 window two-shot was found at seen 0.0/0.01; traced here it bakes at seen 1.0 and blinks cleanly.
"""
import os
import sys

import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import bake                     # noqa: E402
import eyefit as E              # noqa: E402
import still2motion as s2m      # noqa: E402


def patch(path, side, scale=3):
    if not os.path.exists(path):
        path = os.path.join(HERE, '..', '..', 'vid', 'lib', 'jake', path)
    z = dict(np.load(os.path.join(bake.CACHE, s2m.matte_key(path) + '.npz')))
    im = np.asarray(s2m.cover_crop(Image.open(path).convert('RGB')))
    A, _ = E.patch_matrix(z['lmk'], side, E.S)
    q = cv2.warpAffine(im, A, (E.S, E.S), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    n = E.S * scale
    q = np.ascontiguousarray(cv2.resize(q, (n, n), interpolation=cv2.INTER_CUBIC))
    for v in range(0, E.S, 16):
        col = (0, 255, 0) if v % 64 == 0 else (90, 90, 90)
        cv2.line(q, (v * scale, 0), (v * scale, n - 1), col, 1)
        cv2.line(q, (0, v * scale), (n - 1, v * scale), col, 1)
        cv2.putText(q, str(v), (v * scale + 2, 12), 0, .35, (255, 255, 0), 1)
        cv2.putText(q, str(v), (2, v * scale + 12), 0, .35, (255, 255, 0), 1)
    return q


if __name__ == '__main__':
    if len(sys.argv) != 4 or sys.argv[2] not in ('l', 'r'):
        sys.exit(__doc__)
    Image.fromarray(patch(sys.argv[1], sys.argv[2])).save(sys.argv[3])
    print(sys.argv[3])

#@@ FILE jakerig/live.py
#!/usr/bin/env python3
"""live: one still of Jake -> a shot in which he is alive. Same options and same camera as still2motion.py, plus acting.

  python3 social/studio/jakerig/live.py still.jpg out.mp4 --dur 2.4 --move push [--act '{"mood": "shock", ...}']

--act (JSON, all optional): mood (free text or shock panic tired sad smug deadpan happy cringe awkward focus sleep),
  look (camera down side screen), hit (s when the reaction lands), beats ([{"t": .9, "kind": "look", "gaze": [gx, gy]},
  {"t": 1.2, "kind": "accent"}]), size (energy, 1 = normal), seed.
0 credits, CPU only, about 0.1 s a frame. Stills without a rig are refused (exit 3): vstudio then uses still2motion.
"""
import argparse, json, math, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import still2motion as s2m
from act import Take, energy
from rig import Rig, has_rig, talents, W, H, FPS


def camera(i, n, a, opn):
    """still2motion's camera at (fractional) frame i -> ((scale, tx, ty) of the set, the same for him)."""
    i, n = i * FPS / a.fps, n * FPS / a.fps
    zoom, px = s2m.motion(i, n, a.move, a.punch_at)
    z, ty = 1.0, 0.0
    if opn:
        e = s2m.ease(min(1.0, i / max(1.0, opn[3] * FPS)))
        z = opn[0] + (opn[1] - opn[0]) * e
        ty = -opn[2] * H * (z - 1)
    sx = sy = 0.0
    if a.shake:
        t = i / FPS
        sx = 9 * a.shake * (math.sin(t * 31 + 1) + .6 * math.sin(t * 47 + 2)); sy = 9 * a.shake * (math.sin(t * 37) + .6 * math.sin(t * 53 + 4))

    def view(s, dx, dy):
        k = s * z
        return k, (W / 2 + dx - s * W / 2) * z + W / 2 * (1 - z), (H / 2 + dy - s * H / 2) * z + ty
    room = (zoom - 1) * W / 2                                     # never pan past the edge of the set
    return view(zoom, float(np.clip(px * .6 + sx, -room - .5, room + .5)) if zoom > 1 else 0., sy), view(zoom * 1.006, px * 1.15 + sx * 1.1, sy * 1.1)


EYE = ('gx', 'gy', 'lidr', 'lidl', 'squint', 'pupil')


def speed(a, b, k):
    """How far (output px) the fastest part of him moves between two poses."""
    d = lambda c: abs(a[c] - b[c])
    head = math.hypot(d('yaw') * .0125 + d('lx') + d('roll') * .012, d('pitch') * .012 + d('ly') + .02 * d('breath')) + .1 * d('shrug') + .5 * d('push') + .8 * d('sq')
    face = .10 * max(d('browr'), d('browl')) + .05 * d('jaw')
    hand = .09 * max(d('hand'), d('handb')) + .06 * max(d(f'f{i}') for i in range(10)) + .04 * d('wave')
    return k * (head + face + hand)


def frames(r, take, dur, a, opn=None):
    """All frames of the shot, with a real 180 degree shutter where he moves fast."""
    FPS = getattr(a, 'fps', 30)
    n = round(dur * FPS)
    k = r.fs * r.s0
    for i in range(n):
        t = i / FPS
        p, q = take.at(t), take.at(t + .5 / FPS)
        c0, c1 = camera(i, n, a, opn)[1], camera(i + .5, n, a, opn)[1]
        v = speed(p, q, k * c0[0]) + abs(c1[0] - c0[0]) * 700 + .5 * math.hypot(c1[1] - c0[1], c1[2] - c0[2])
        m = int(np.clip(round(v / 3.2), 1, 5))
        st = [take.at(t + .5 * j / m / FPS) for j in range(m)]
        for s_ in st[1:]:                                             # lids and irises stay crisp: a blurred blink reads as a ghost
            s_.update({e: st[0][e] for e in EYE})
        yield r.frame([camera(i + .5 * j / m, n, a, opn) for j in range(m)], st)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('src'); ap.add_argument('out')
    ap.add_argument('--dur', type=float, default=3.0)
    ap.add_argument('--move', default='push', choices=['push', 'pull', 'pan-left', 'pan-right', 'punch', 'still'])
    ap.add_argument('--shake', type=float, default=0.0)
    ap.add_argument('--punch-at', type=float, default=None)
    ap.add_argument('--frame'); ap.add_argument('--open')
    ap.add_argument('--fps', type=int, default=FPS)
    ap.add_argument('--act', default='{}')
    a = ap.parse_args()
    if not has_rig(a.src):
        print('no rig for ' + a.src, file=sys.stderr); sys.exit(3)
    import cv2
    cv2.setNumThreads(2)
    act = json.loads(a.act)
    frame = [float(x) for x in a.frame.split(',')] if a.frame else None
    opn = [float(x) for x in a.open.split(',')] if a.open else None
    faces = json.load(open(os.path.join(s2m.LIB, 'faces.json')))['_faces'].get(os.path.basename(a.src), {})
    r = Rig(a.src, frame, max([1.08] + (opn[:2] if opn else [])))
    take = Take(a.dur, act.get('mood') or r.meta.get('mood') or faces.get('mood', ''), act.get('look') or faces.get('look', 'camera'),
                seed=os.path.basename(a.src) + str(act.get('seed', '')), hit=act.get('hit'), beats=act.get('beats', []),
                size=float(act.get('size', 1.0)) * energy(r.fs * r.s0), eyes=bool(r.eyes), cont=bool(act.get('cont')),
                **talents(r.meta))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(a.fps), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', a.out],
                         stdin=subprocess.PIPE)
    for f in frames(r, take, a.dur, a, opn):
        p.stdin.write(f.tobytes())
    p.stdin.close()
    sys.exit(p.wait())


if __name__ == '__main__':
    main()

#@@ FILE jakerig/lp.py
"""lp: the neural face model (LivePortrait, MIT), loaded lean: no face detector, no audio model.

Only bake.py uses it, once per still. The InsightFace detector the stock pipeline needs is licensed for research only, so
it is never loaded here: Jake's face box comes from vid/lib/jake/faces.json and LivePortrait's own landmark net does the
rest. Run with the talk venv (~/.venvs/jv/bin/python); weights from `bash social/studio/talk/setup.sh`.
"""
import os, sys
import numpy as np
import cv2
import torch
import yaml

REPO = os.environ.get('JOYVASA', os.path.expanduser('~/.cache/talk/JoyVASA'))
WDIR = os.environ.get('LP_WEIGHTS', os.path.expanduser('~/.cache/talk/weights/liveportrait'))
sys.path.insert(0, REPO)
N = 512          # the model's picture size

# expression controls: (keypoint, axis, amount per unit). Same handles as LivePortrait's own retargeting sliders.
KEYS = {
    'brow_up': [(1, 1, .001), (2, 1, -.001)],
    'brow_in': [(1, 0, .001), (2, 0, -.001), (1, 1, -.0003), (2, 1, .0003)],
    'smile': [(20, 1, -.01), (14, 1, -.02), (17, 1, .0065), (17, 2, .003), (13, 1, -.00275), (16, 1, -.00275), (3, 1, -.0035), (7, 1, -.0035)],
    'jaw': [(19, 1, .001), (19, 2, .0001), (17, 1, -.0001)],
    'press': [(20, 2, -.001), (20, 1, -.001), (14, 1, -.001)],
    'pout': [(14, 1, .001), (3, 1, -.0005), (7, 1, -.0005), (17, 2, -.0005)],
}


class Face:
    def __init__(self, threads=None):
        from src.utils.helper import load_model
        from src.utils import crop as C, camera
        from src.utils.human_landmark_runner import LandmarkRunner
        torch.set_num_threads(threads or os.cpu_count() or 4)
        cfg = yaml.safe_load(open(os.path.join(REPO, 'src/config/models.yaml')))
        load = lambda f, t: load_model(os.path.join(WDIR, f), cfg, 'cpu', t)
        self.F = load('base_models/appearance_feature_extractor.pth', 'appearance_feature_extractor').eval()
        self.M = load('base_models/motion_extractor.pth', 'motion_extractor').eval()
        self.Wp = load('base_models/warping_module.pth', 'warping_module').eval()
        self.G = load('base_models/spade_generator.pth', 'spade_generator').eval()
        self.S = load('retargeting_models/stitching_retargeting_module.pth', 'stitching_retargeting_module')
        self.lmk = LandmarkRunner(ckpt_path=os.path.join(WDIR, 'landmark.onnx'), onnx_provider='cpu')
        self.C, self.cam = C, camera

    def landmarks(self, rgb, box):
        """203 face points in still px. box = brow-to-chin box in px."""
        x0, y0, x1, y1 = box
        cx, cy, r = (x0 + x1) / 2, (y0 + y1) / 2, max(x1 - x0, (y1 - y0) * 1.15) / 2 * 1.25
        s = 2 * r / 224
        Mi = np.float32([[1 / s, 0, -(cx - r) / s], [0, 1 / s, -(cy - r) / s]])
        crop = cv2.warpAffine(rgb, Mi, (224, 224), flags=cv2.INTER_AREA)
        p = self.lmk.run(crop) * s + np.float32([cx - r, cy - r])
        for _ in range(2):                    # the net wants an upright, centred face: refine twice
            p = self.lmk.run(rgb, p)
        return p

    def source(self, rgb, lmk, scale=2.3, vy=-.125, rot=True):
        ci = self.C.crop_image(rgb, lmk, dsize=N, scale=scale, vy_ratio=vy, flag_do_rot=rot)
        x = self.tensor(cv2.resize(ci['img_crop'], (256, 256), interpolation=cv2.INTER_AREA))
        with torch.no_grad():
            k = self.M(x)
            bs = 1
            for a in ('pitch', 'yaw', 'roll'):
                k[a] = self.cam.headpose_pred_to_degree(k[a])[:, None]
            k['kp'] = k['kp'].reshape(bs, -1, 3); k['exp'] = k['exp'].reshape(bs, -1, 3)
            f = self.F(x)
        self.k, self.f, self.ci = k, f, ci
        self.xs = self.points()
        return ci

    @staticmethod
    def tensor(rgb):
        return torch.from_numpy(rgb.astype(np.float32) / 255).permute(2, 0, 1)[None]

    def points(self, exp=None, pitch=0., yaw=0., roll=0.):
        k = self.k
        R = self.cam.get_rotation_matrix(k['pitch'] + pitch, k['yaw'] + yaw, k['roll'] + roll)
        p = k['kp'] @ R + (k['exp'] if exp is None else exp)
        p = p * k['scale'][..., None]
        p[:, :, :2] += k['t'][:, None, :2]
        return p

    def render(self, blink=0., gx=0., gy=0., pitch=0., yaw=0., roll=0., stitch=True, **expr):
        """One 512 px face. blink 0..1 (1 = shut), gx/gy = eye direction (-1..1, right/up +), others in slider units."""
        e = self.k['exp'].clone()
        for name, amt in expr.items():
            for kp, ax, c in KEYS[name]:
                e[0, kp, ax] += c * amt
        x, y = gx * 24, gy * 24
        e[0, 11, 0] += x * (.0007 if x > 0 else .001); e[0, 15, 0] += x * (.001 if x > 0 else .0007)
        e[0, 11, 1] -= y * .001; e[0, 15, 1] -= y * .001
        lid = -y / 2
        e[0, 11, 1] -= lid * .001; e[0, 13, 1] += lid * .0003; e[0, 15, 1] -= lid * .001; e[0, 16, 1] += lid * .0003
        d = self.points(e, pitch, yaw, roll)
        with torch.no_grad():
            if blink:
                from src.utils.retargeting_utils import calc_eye_close_ratio
                r0 = calc_eye_close_ratio(self.ci['pt_crop'][None])
                feat = torch.cat([self.xs.reshape(1, -1), torch.from_numpy(r0).float(), torch.tensor([[0.]])], 1)
                d = d + blink * self.S['eye'](feat)[:, :63].reshape(1, -1, 3)
            if stitch:
                q = self.S['stitching'](torch.cat([self.xs.reshape(1, -1), d.reshape(1, -1)], 1))
                d = d + q[:, :63].reshape(1, -1, 3); d[..., :2] += q[:, 63:65].reshape(1, 1, 2)
            with torch.autocast('cpu', dtype=torch.bfloat16):
                o = self.G(feature=self.Wp(self.f, kp_source=self.xs, kp_driving=d)['out'])
        return (o.float()[0].permute(1, 2, 0).clamp(0, 1).numpy() * 255).round().astype(np.uint8)

#@@ FILE jakerig/neural.py
#!/usr/bin/env python3
"""neural: stage 1 of the bake (slow, once per still, needs the talk venv).

Renders Jake's face in a dozen measured poses with LivePortrait and stores them in ~/.cache/jakerig/poses/. No pixel of
these soft 512 px renders is ever shown as a face: bake.py reads the MOTION out of them (where does each point of his
skin go when he turns, frowns, smiles) and moves the still's own sharp pixels with it. The one exception is the closed
eyelid, which the open-eyed still simply does not contain.

  ~/.venvs/jv/bin/python social/studio/jakerig/neural.py [still.jpg ...]      # default: the whole library
"""
import json, os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
CACHE = os.path.expanduser('~/.cache/jakerig/poses')
POSES = {'0': {}, 'yaw+': dict(yaw=10), 'yaw-': dict(yaw=-10), 'pitch+': dict(pitch=8), 'pitch-': dict(pitch=-8),
         'roll+': dict(roll=8), 'roll-': dict(roll=-8), 'brow+': dict(brow_up=30), 'brow-': dict(brow_up=-20),
         'browin+': dict(brow_in=25), 'smile+': dict(smile=.8), 'smile-': dict(smile=-.5), 'jaw+': dict(jaw=60),
         'jaw-': dict(jaw=-40), 'shut': dict(blink=1.)}


def main():
    from PIL import Image
    import still2motion as s2m
    import lp
    os.makedirs(CACHE, exist_ok=True)
    faces = json.load(open(os.path.join(s2m.LIB, 'faces.json')))['_faces']
    names = [os.path.basename(a) for a in sys.argv[1:]] or [k for k in sorted(faces) if faces[k].get('box')]
    f = None
    for n in names:
        out = os.path.join(CACHE, s2m.matte_key(os.path.join(s2m.LIB, n)) + '.npz')
        if os.path.exists(out):
            continue
        f = f or lp.Face()
        t = time.time()
        im = np.asarray(s2m.cover_crop(Image.open(os.path.join(s2m.LIB, n)).convert('RGB')))
        h, w = im.shape[:2]
        b = faces[n]['box']
        lmk = f.landmarks(im, [b[0] * w, b[1] * h, b[2] * w, b[3] * h])
        ci = f.source(im, lmk)
        np.savez(out[:-4] + '.tmp.npz', lmk=lmk, M=ci['M_c2o'], pose=np.float32([float(f.k[q]) for q in ('pitch', 'yaw', 'roll')]),
                 **{'r_' + k: f.render(**v) for k, v in POSES.items()})
        os.replace(out[:-4] + '.tmp.npz', out)
        print(f'{n}: {time.time() - t:.0f} s', flush=True)


if __name__ == '__main__':
    main()

#@@ FILE jakerig/rig.py
"""rig: draw one frame of a living Jake from his still + rig, at any pose. (Video time: numpy + OpenCV only.)

Every output frame is made in ONE resampling of the still's own pixels, so he stays as sharp as the still:
  eyes      repainted in place (lids slide, the iris rolls, the light on the eye stays put)
  face      skin follows the measured motion fields (head turn, nod, tilt, brows, smile, jaw)
  hair      trails the head
  body      breathing, leaning, shrugging, all fading out toward the desk, so hands and props stay planted
  set       a separate layer behind him: it never bends
"""
import json, math, os, sys
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE)]
import still2motion as s2m

W, H, FPS = s2m.W, s2m.H, 30
Q = 4                                  # motion is computed on a quarter-size grid, then scaled up smoothly
FIELDS = ['yaw', 'pitch', 'roll', 'brow', 'browin', 'smile', 'jaw']
UNIT = dict(yaw=-10, pitch=8, roll=8, brow=1, browin=1, smile=1, jaw=1)      # one unit of a field = this much pose
# everything a pose can hold. Angles in degrees (yaw + = his face turns to the right of the picture, pitch + = down...),
# lx/ly/hx/hy in face heights, gx/gy eye travel in half eye widths, lids 0 open .. 1 shut (below 0 = wider than drawn)
REST = dict(yaw=0., pitch=0., roll=0., browr=0., browl=0., browin=0., smile=0., jaw=0., lx=0., ly=0., push=0., breath=0., shrug=0.,
            hx=0., hy=0., gx=0., gy=0., lidr=0., lidl=0., squint=0., hand=0., handb=0., wave=0., tap0=0., tap1=0., pupil=0., sq=0.)
REST.update({f'f{k}': 0. for k in range(10)})                      # one per finger: 1 = lifted (or spread) all the way, below 0 = pressing
sstep = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def rig_path(still):
    return os.path.join(s2m.LIB, 'rigs', s2m.matte_key(still) + '.npz')


def has_rig(still):
    return os.path.exists(rig_path(still))


_rows = None


def row(still):
    """What rigs.json says about this still. Hands, mood and anchor are read here at video time (no new bake needed)."""
    global _rows
    if _rows is None:
        with open(os.path.join(s2m.LIB, 'rigs.json')) as f:
            _rows = json.load(f)
    return _rows.get(os.path.basename(still), {})


def meta_of(z, still):
    m = json.loads(str(z['meta']))
    m.update({k: v for k, v in row(still).items() if k in ('hands', 'mood', 'anchor')})
    return m


def talents(meta):
    """What the hands of this still can do, for act.Take: hands = {'wave', 'rub', ...}, fingers = [(play, how many, thumb)] per hand."""
    hs = meta.get('hands', [])
    return dict(hands={k for h in hs for k in ('wave', 'wag', 'rub', 'tap') if h.get(k)},
                fingers=[(h.get('play', 'grip'), len(h['fingers']), h.get('thumb')) for h in hs if h.get('fingers')])


def unpack(b):
    a = cv2.imdecode(b, cv2.IMREAD_UNCHANGED)
    return a if a.ndim == 2 else a[..., [2, 1, 0, 3]] if a.shape[2] == 4 else a[..., ::-1]


class Eye:
    def __init__(self, z, s, tex):
        g = lambda k: z[f'{s}_{k}']
        self.ox, self.oy, self.n = [int(v) for v in g('off')]
        self.x0, self.x1 = [int(v) for v in g('x')]
        self.up, self.lo, self.shut = g('up'), g('lo'), g('shut')
        self.el = g('iris_fit')
        self.ball = unpack(g('ball')).astype(np.float32)
        ir = unpack(g('iris')).astype(np.float32)
        a = ir[..., 3:] / 255
        self.iris = np.dstack([ir[..., :3] * a, a])                 # premultiplied
        self.glint = unpack(g('glint')).astype(np.float32)
        k = self.glint.sum(2); k = k * (k > .5 * k.max()) + 1e-6              # where the light on the eye sits
        self.gx = int(np.clip((k.sum(0) * np.arange(self.n)).sum() / k.sum(), 0, self.n - 1))
        self.gy = float(np.where(k.max(1) > 1)[0].min()) if k.max() > 1 else 1e9
        self.pupil = self.pupil_size()
        self.skin = unpack(g('skin'))
        n = self.n
        self.sl = (slice(self.oy, self.oy + n), slice(self.ox, self.ox + n))
        self.still = tex[self.sl].copy()
        self.yy, self.xx = np.mgrid[0:n, 0:n].astype(np.float32)
        self.h = float((self.lo - self.up)[self.x0:self.x1 + 1].max())
        self.w = float(self.x1 - self.x0 + 1)
        self.wide = float(np.clip(1.4 - .8 * self.h / self.w, .3, 1))             # a round eye has little room left to open
        self.mid = float(((self.lo + self.up) / 2)[self.x0:self.x1 + 1].mean())
        t = np.clip((np.arange(n) - self.x0) / max(1., self.x1 - self.x0), 0, 1)
        self.arc = np.float32(4 * t * (1 - t)) ** .6
        self.ends = np.float32(sstep(0, .17, np.minimum(t, 1 - t)))              # the lash line thins out into the corners, it is never cut off
        self.top = np.float32(self.up - max(.35 * self.h, .10 * n))
        self.bot = np.float32(self.lo + max(.22 * self.h, .07 * n))
        out = cv2.distanceTransform((self.open_mask(self.up, self.lo) < .5).astype(np.uint8), cv2.DIST_L2, 5)
        big = float(sstep(.50, .85, self.h / self.w))                     # a wide round eye has a thick rim that must go when it shuts
        self.big = big
        self.near = 1 - sstep((.045 + .03 * big) * n, (.15 + .05 * big) * n, out)[..., None]          # the closed lid covers the whole rim, then melts into the skin
        x = np.arange(n); chord = np.interp(x, [self.x0, self.x1], [self.shut[self.x0], self.shut[self.x1]])
        self.shut = np.float32(self.shut - .22 * np.maximum(self.shut - chord, 0))        # a calm arc, not the bottom of a circle
        b = np.minimum(np.arange(n), np.arange(n)[::-1])
        self.inside = np.float32(sstep(1, .10 * n, np.minimum(b[None], b[:, None])))[..., None]      # nothing painted reaches the border of the patch: no seam on his nose
        self.lid_skin(out)
        self.rest = None
        self.rest = self.still.astype(np.float32) - self.draw(0, 0, 0, 0)[0]
        self.err = float(np.abs(self.rest[self.open_mask(self.up, self.lo) > .5]).mean())
        self.last = None

    def lid_skin(self, out):
        """Clean skin where the eye was: his own skin from around the eye, carried smoothly across (no ring, no leftovers of the
        open eye). The shape of the lid is painted on it per frame (`form`), because it changes as the lid comes down."""
        n = self.n
        C = self.skin.astype(np.float32)
        L = C.mean(2)
        ring = (out > .075 * n) & (out < .26 * n)
        ok = ring & (L > .72 * np.median(L[ring])) if ring.any() else np.ones_like(ring)
        k = ok.astype(np.float32)
        acc, tot = np.zeros_like(C), np.zeros((n, n), np.float32)
        for sg, g in ((.05, 1.), (.10, .1), (.20, .01)):                    # near skin first, far skin only where there is no near skin
            acc += g * cv2.GaussianBlur(C * k[..., None], (0, 0), sg * n); tot += g * cv2.GaussianBlur(k, (0, 0), sg * n)
        M = cv2.GaussianBlur(acc / np.maximum(tot, 1e-6)[..., None], (0, 0), .03 * n)
        wide = cv2.GaussianBlur(C * k[..., None], (0, 0), .22 * n) / np.maximum(cv2.GaussianBlur(k, (0, 0), .22 * n), 1e-6)[..., None]
        M = .3 * M + .7 * M.mean(2, keepdims=True) * wide / wide.mean(2, keepdims=True)      # light from close by, colour from all around: no pink or purple patch
        fine = C - cv2.GaussianBlur(C, (0, 0), .008 * n)                      # keep a breath of skin grain
        self.clean = M * np.float32([1., .978, .966]) + np.clip(fine, -4, 4)       # lids are thin: a touch warmer than the skin around them
        x = np.arange(self.x0, self.x1 + 1)
        rim = np.concatenate([self.still[np.clip(np.round(self.up[x] + d).astype(int), 0, n - 1), x] for d in np.linspace(-.05 * n, .01 * n, 7)]).astype(np.float32)
        q = rim.mean(1)
        self.ink = np.minimum(np.median(rim[q <= np.percentile(q, 15)], 0), np.float32([88, 52, 40])) * np.float32([.72, .62, .56])       # his own lash colour, warm, never grey

    def form(self, yu):
        """Light and shade of the lid at this moment: a crease on top, a soft bulge over the eyeball, turning under at the lashes."""
        u = np.abs(self.xx - (self.x0 + self.x1) / 2) / (.5 * self.w)
        win = 1 - sstep(.35, 1.0, u)
        lift = (.10 + .10 * self.big) * self.h                              # the fold sits above where the open lid was, flatter than the eyeball
        top = self.up * (1 - .35 * self.big) + .35 * self.big * float(self.up[self.x0:self.x1 + 1].min()) - lift * .5 + .06 * (self.shut - self.up)
        v = (self.yy - top) / np.maximum(yu - top, .02 * self.n)
        far = np.clip((yu - self.up) / np.maximum(self.shut - self.up, 1), 0, 1)
        lid = .10 * np.exp(-((v - .52) / .26) ** 2) * (1 - .6 * u ** 2) - .13 * sstep(.68, 1.02, v) - .105 * np.exp(-(v / .13) ** 2)
        under = -.15 * np.exp(-np.maximum(self.yy - yu, 0) / (.045 * self.n))
        return 1 + win * far * np.where(self.yy <= yu, lid, under)

    def rho(self):
        c, s = math.cos(math.radians(self.el[4])), math.sin(math.radians(self.el[4]))
        yy, xx = np.mgrid[0:self.n, 0:self.n].astype(np.float32)
        X, Y = xx - self.el[0], yy - self.el[1]
        return X, Y, np.sqrt(((c * X + s * Y) / self.el[2]) ** 2 + ((c * Y - s * X) / self.el[3]) ** 2)

    def pupil_size(self):
        """Pupil edge as a share of the iris: where the ring average climbs half way from black to iris colour."""
        X, Y, r = self.rho()
        L = self.iris[..., :3].mean(2)
        m = [float(np.median(L[(r >= k / 20) & (r < (k + 1) / 20)])) if ((r >= k / 20) & (r < (k + 1) / 20)).any() else 0. for k in range(18)]
        lo, hi = min(m[:6]), max(m[8:17])
        k = next((i for i in range(3, 17) if m[i] > lo + .5 * (hi - lo)), 10)
        return float(np.clip(k / 20, .25, .72))

    def dilate(self, d):
        """The iris with its pupil d (share) bigger or smaller."""
        X, Y, r = self.rho()
        a, b = self.pupil, float(np.clip(self.pupil * (1 + d), .15, .82))
        q = np.where(r < b, r * a / b, a + (r - b) * (1 - a) / (1 - b))
        k = np.where(r < 1, q / np.maximum(r, 1e-3), 1.)
        return cv2.remap(self.iris, (self.el[0] + X * k).astype(np.float32), (self.el[1] + Y * k).astype(np.float32), cv2.INTER_LINEAR)

    def open_mask(self, yu, yl):
        x = np.arange(self.x0, self.x1 + 1)
        m = np.zeros((self.n, self.n), np.uint8)
        a, b = yu[x], np.maximum(yl[x], yu[x])
        if (b - a).max() < .35:
            return m.astype(np.float32)
        p = np.concatenate([np.stack([x, a], 1), np.stack([x, b - 1], 1)[::-1]])
        cv2.fillPoly(m, [np.round(p * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        return cv2.GaussianBlur(m, (0, 0), .7).astype(np.float32) / 255

    def slide(self, d):
        """How far the skin slides in each column: past the corners of the eye it dies out softly (a hard stop there is a line on his nose)."""
        x = np.arange(self.n)
        away = np.maximum(np.maximum(self.x0 - x, x - self.x1), 0) / (.07 * self.n)
        d = np.where(x < self.x0, d[self.x0], np.where(x > self.x1, d[self.x1], d))
        return np.float32(d * np.exp(-away ** 2))

    def reach(self, dx, dy):
        """Soft stop: the iris may tuck under a corner or a lid, but never leave the eye."""
        out = []
        for d, c, a, b, r in ((dx, self.el[0], self.x0, self.x1, self.el[2]), (dy, self.el[1], self.mid - self.h / 2, self.mid + self.h / 2, self.el[3])):
            lo, hi = min(-.02 * self.n, a + .55 * r - c), max(.02 * self.n, b - .55 * r - c)
            lim = hi if d > 0 else -lo
            out.append(math.copysign(lim * math.tanh(abs(d) / lim), d) if lim > 0 else 0.)
        return out

    def draw(self, gx, gy, lid, squint, pupil=0., share=(1., 1.)):
        """-> eye patch (float RGB), and how far from the drawn eye it is in px"""
        n = self.n
        p = max(0., lid); p = min(1., p + .22 * float(sstep(.50, .78, p)))      # the last bit shuts fast: no sliver of iris under a shut lid
        yu = self.up + p * (self.shut - self.up) if lid >= 0 else self.up + lid * self.wide * self.h * self.arc
        q = max(p, .30 * squint)
        yl = self.lo + q * (self.shut - self.lo)
        yl = np.maximum(yl, yu)
        dx, dy = self.reach(gx * self.w / 2, gy * self.w / 2)
        dx, dy = [math.copysign(min(abs(d), abs(g) * self.w / 2 * k), d) for d, g, k in ((dx, gx, share[0]), (dy, gy, share[1]))]
        # skin: the lid rolls out of its fold and slides down (up when he stares)
        yv, yw = self.up + self.slide(yu - self.up), self.lo + self.slide(yl - self.lo)
        t = np.clip((self.yy - self.top) / np.maximum(yv - self.top, 1), 0, 1) * (self.yy <= yv)
        b = np.clip((self.bot - self.yy) / np.maximum(self.bot - yw, 1), 0, 1) * (self.yy >= yw)
        y1 = self.yy + (self.up - yv) * t + (self.lo - yw) * b
        S = cv2.remap(self.still, self.xx, y1.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        w = float(sstep(0., .3, p))
        if w > 0:
            C = self.clean * self.form(yu)[..., None]
            v = self.near * w
            S = S * (1 - v) + C * v
            slope = np.sqrt(1 + np.gradient(cv2.GaussianBlur(yu[None].astype(np.float32), (0, 0), .01 * n)[0]) ** 2)
            r = max(1.1, (.0135 + .004 * self.big) * n)
            r = r * (.55 + .6 * self.arc[None])
            u = (self.yy - yu + .3 * r) / (r * slope)
            line = np.exp(-np.where(u > 0, (u / .7) ** 2, (u / 1.35) ** 2)) * self.ends[None] * .93 * w       # lashes ride on the edge of the lid
            S = S * (1 - line[..., None]) + self.ink * line[..., None]
        m = self.open_mask(yu, yl)[..., None]
        if m.max() > 0:
            R = max(self.w, self.h) * .62
            cx0, cx1 = self.el[0] - (self.x0 + self.x1) / 2, self.el[0] - (self.x0 + self.x1) / 2 + dx
            fs = math.sqrt(max(.2, 1 - (cx1 / R) ** 2)) / math.sqrt(max(.2, 1 - (cx0 / R) ** 2))
            fs = min(1.12, max(.8, fs))
            A = np.float32([[fs, 0, self.el[0] * (1 - fs) + dx], [0, 1, dy]])
            I = cv2.warpAffine(self.dilate(pupil) if abs(pupil) > .01 else self.iris, A, (n, n), flags=cv2.INTER_LINEAR)
            low = float(np.clip(yu[self.gx] + .07 * self.h - self.gy, 0, .5 * self.h)) if p > 0 else 0.      # the lid pushes the light down ahead of it: a half shut eye is never dead
            g = cv2.warpAffine(self.glint, np.float32([[1, 0, .35 * dx], [0, 1, .35 * dy + low]]), (n, n), flags=cv2.INTER_LINEAR)
            ball = self.ball
            if lid < 0:                                                    # staring: the white stretches up with the lid
                c = (self.up + self.lo) / 2
                v = np.clip((c - self.yy) / np.maximum(c - yu, 1), 0, 1.2)
                ball = cv2.remap(ball, self.xx, (self.yy + (self.up - yu) * v).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            if low > 0:                                                    # pushed down it stays on the iris, never a speck on the white
                g = g * (1 - min(1., low / (.10 * self.h)) * (1 - I[..., 3:]))
            B = ball * (1 - I[..., 3:]) + I[..., :3] + g
            drop = np.maximum(yu - self.up, 0)
            if p > 0:
                sh = .36 * np.exp(-np.maximum(self.yy - yu, 0) / (.075 * self.h + 2)) * np.clip(drop / (.15 * self.h + 1), 0, 1)
                B = B * (1 - sh[..., None] * np.float32([.80, 1., 1.12]))             # the lid's shadow is warm (light through skin), so the white never goes teal
            S = S * (1 - m) + B * m
        S = self.still + (S - self.still) * self.inside
        return S, max(math.hypot(dx, dy), abs(lid) * self.h, .3 * abs(squint) * self.h)

    def paint(self, gx, gy, lid, squint, pupil=0., share=(1., 1.)):
        """-> self.delta: what this eye changes on the still. The patches of the two eyes overlap on his nose, so they are added up, never pasted."""
        k = tuple(round(v * 8) for v in (gx * self.w / 2, gy * self.w / 2, lid * self.h, squint * self.h * .3)) + (round(pupil, 2), round(share[0], 2), round(share[1], 2))      # to 1/8 px of the still
        if k == self.last:
            return
        self.last = k
        S, d = self.draw(gx, gy, lid, squint, pupil, share)
        S = S + self.rest * math.exp(-(d / 2.) ** 2)
        self.delta = S - self.still


class Rig:
    def __init__(self, still, frame=None, zoom=1.0):
        """frame = (zoom, anchor) re-crop like still2motion; zoom = the closest the camera gets (keeps close-ups sharp)."""
        from PIL import Image
        self.z = z = dict(np.load(rig_path(still), allow_pickle=False))
        self.meta = m = meta_of(z, still)
        im = s2m.cover_crop(Image.open(still).convert('RGB'))
        self.w, self.h = im.size
        self.rgb = np.asarray(im).copy()
        a = np.asarray(s2m.matte(still).resize(im.size, Image.BICUBIC))
        # framing: still px -> output px at zoom 1
        fz, fy = frame if frame and frame[0] > 1 else (1.0, 0.0)
        self.s0 = W / (self.w / fz)
        self.o0 = ((self.w - self.w / fz) / 2, fy * (self.h - self.h / fz))
        shrink = 1 / (self.s0 * zoom)
        self.pre = .35 * math.sqrt(max(0., shrink * shrink - 1))
        self.eyes = {s: Eye(z, s, self.rgb) for s in m['eyes']}
        k = self.w / 1536
        se = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * round(r * k) + 1,) * 2)
        soft = cv2.GaussianBlur(cv2.erode(a, se(3)), (0, 0), 1.6 * k)
        hard = cv2.dilate(a, se(13)) > 20
        fill = cv2.GaussianBlur(cv2.resize(unpack(z['room']), (self.w, self.h), interpolation=cv2.INTER_CUBIC), (0, 0), 1.5 * k)      # the room behind him
        spots = np.float32(row(still).get('wipe', [])).reshape(-1, 3) * np.float32([self.w, self.h, self.w])
        if len(spots):                                                        # things the rebuilt room made up (a second lamp): gone, filled from around
            r = float(spots[:, 2].max()); lo, hi = (spots[:, :2].min(0) - 5 * r).clip(0).astype(int), (spots[:, :2].max(0) + 5 * r).astype(int)
            sl = (slice(lo[1], hi[1]), slice(lo[0], hi[0])); p = fill[sl].astype(np.float32); yy, xx = np.mgrid[lo[1]:lo[1] + p.shape[0], lo[0]:lo[0] + p.shape[1]]
            d = np.min([np.hypot(xx - x, (yy - y) * 1.1) / q for x, y, q in spots], 0); on = np.float32((d > 1.25) & hard[sl])
            away = cv2.GaussianBlur(p * on[..., None], (0, 0), 1.1 * r) / np.maximum(cv2.GaussianBlur(on, (0, 0), 1.1 * r), 1e-4)[..., None]
            f = np.float32(1 - sstep(.85, 1.35, d))[..., None]; fill[sl] = (p * (1 - f) + away * f).astype(fill.dtype)
        if row(still).get('edge', True):
            fill = self.edge(hard, fill, k)
        g = cv2.GaussianBlur(hard.astype(np.float32), (0, 0), 4 * k)[..., None]
        self.plate = self.smooth((fill * g + self.rgb * (1 - g)).astype(np.uint8))
        self.alpha = soft
        self.alpha4 = cv2.resize(soft, (self.w // 4, self.h // 4), interpolation=cv2.INTER_AREA)
        self.fields = z['fields'].astype(np.float32) / 127 * z['fscale'][:, None, None, None]
        self.J = np.float32(z['M'][:2, :2])
        self.Mi = np.float32(np.linalg.inv(z['M'])[:2])
        self.chin, self.brow = np.float32(m['chin']), np.float32(m['brow'])
        self.mid, self.fs = np.float32(m['mid']), float(m['face'])
        self.anchor = float(m.get('anchor', 2.4))             # faces below the chin where the body stops moving
        self.tex = None
        self.sides()

    def edge(self, hard, fill, k):
        """The first centimetre behind his outline is what a small move uncovers: there the room simply carries on in the colours right
        next to him (no strange patch beside a finger); deeper in, the rebuilt room takes over."""
        q = 4; h, w = hard.shape
        a = cv2.resize(self.rgb, (w // q, h // q), interpolation=cv2.INTER_AREA).astype(np.float32)
        m = (cv2.resize(hard.astype(np.uint8) * 255, (w // q, h // q), interpolation=cv2.INTER_AREA) < 3).astype(np.float32)
        acc, tot = np.zeros_like(a), np.zeros(m.shape, np.float32)
        for sg, g in ((1.6, 1.), (4., .04), (11., .0015), (30., .00005)):
            acc += g * cv2.GaussianBlur(a * m[..., None], (0, 0), sg * k); tot += g * cv2.GaussianBlur(m, (0, 0), sg * k)
        ext = acc / np.maximum(tot, 1e-7)[..., None]
        d = cv2.distanceTransform((m < .5).astype(np.uint8), cv2.DIST_L2, 5) / k
        rm = cv2.GaussianBlur(cv2.resize(fill, (w // q, h // q), interpolation=cv2.INTER_AREA).astype(np.float32), (0, 0), 1.6 * k)
        ring = ((d > 0) & (d < 3.5)).astype(np.float32)                        # does the rebuilt room meet the real one at his outline?
        off = cv2.GaussianBlur(np.abs(rm - ext).mean(2) * ring, (0, 0), 7 * k) / np.maximum(cv2.GaussianBlur(ring, (0, 0), 7 * k), 1e-4)
        bad = sstep(10, 19, off)                                               # yes: keep it (a table edge stays an edge); no: carry the colours on
        t = cv2.GaussianBlur((1 - bad * (1 - sstep(9, 26, d)) + (tot < 1e-6)).clip(0, 1).astype(np.float32), (0, 0), 1.5)
        up = lambda x: cv2.resize(x, (w, h), interpolation=cv2.INTER_LINEAR)
        t = up(t)[..., None]
        return up(ext) * (1 - t) + fill * t

    def sides(self):
        mx = float(self.Mi[0] @ np.float32([*self.mid, 1]))              # nose line on the face grid
        n = self.fields.shape[1]
        self.hands = []                                                       # fingers in still px: where they start, where they end, where a lift goes
        for h in self.meta.get('hands', []):
            F = np.float32(h.get('fingers', [])).reshape(-1, 4) * np.float32([self.w, self.h, self.w, self.h])
            if len(F):
                b, t = F[:, :2], F[:, 2:]
                L = np.linalg.norm(t - b, axis=1); ax = (t - b) / L[:, None]
                fan = h.get('play', 'grip') in ('open', 'steeple', 'point')
                if fan:       # an open hand spreads: each finger away from the middle one
                    pr = np.stack([-ax[:, 1], ax[:, 0]], 1); out = ((t - t.mean(0)) * pr).sum(1)
                    d = pr * np.clip(out / (np.abs(out).max() + 1e-6) * 1.6, -1, 1)[:, None] + .25 * ax
                    if len(F) == 1: d = pr
                else:
                    d = np.float32([[0, -1]] * len(F))                            # a hand on a phone, a desk or keys: fingers lift off it
                w = h.get('hw', .015) * self.w
                pad = 3.2 * w + .16 * self.fs
                d = np.float32(d) * L[:, None] * h.get('amp', .16)
                al = (d * ax).sum(1); sd = d - al[:, None] * ax; m = np.linalg.norm(sd, axis=1)      # never further than skin can follow without folding:
                sd *= np.minimum(1, (.46 if fan and len(F) > 1 else .62) * w / np.maximum(m, 1e-6))[:, None]      # sideways little, along the finger more
                d = sd + (np.clip(al, -.15 * w, .15 * w) if fan else np.clip(al, -w, w))[:, None] * ax
                self.hands.append(dict(b=b, ax=ax, L=L, d=np.float32(d), w=w, wide=1.8 + 1.4 * np.linalg.norm(sd, axis=1) / (.4 * w + np.linalg.norm(sd, axis=1)),
                                       box=(F[:, ::2].min() - pad, F[:, ::2].max() + pad, F[:, 1::2].min() - pad, F[:, 1::2].max() + pad)))
        self.brow_side = np.float32(sstep(mx - 38, mx + 38, (np.arange(n) + .5) * 512 / n))[None, :, None]

    def smooth(self, a):
        return cv2.GaussianBlur(a, (0, 0), self.pre) if self.pre > .15 else a

    def texture(self, st):
        """The still with his eyes repainted, premultiplied by the cut-out."""
        ch = self.tex is None
        share = [1., 1.]                                                    # both eyes always look at the same thing: the one that runs out of
        big = max([e.w for e in self.eyes.values()], default=1)             # room first holds the other back (a sliver of a far eye does not count)
        for e in self.eyes.values():
            if e.w > .5 * big:
                for i, (g, d) in enumerate(zip((st['gx'], st['gy']), e.reach(st['gx'] * e.w / 2, st['gy'] * e.w / 2))):
                    if abs(g) > 1e-3: share[i] = min(share[i], abs(d) / (abs(g) * e.w / 2))
        for s, e in self.eyes.items():
            before = e.last
            e.paint(st['gx'], st['gy'], st['lid' + s], st['squint'], st['pupil'], share)
            ch |= before != e.last
        if ch and self.eyes:
            E = list(self.eyes.values())
            y0, x0, y1, x1 = min(e.oy for e in E), min(e.ox for e in E), max(e.oy + e.n for e in E), max(e.ox + e.n for e in E)
            for e in E: self.rgb[e.sl] = e.still
            box = self.rgb[y0:y1, x0:x1].astype(np.float32)
            for e in E: box[e.oy - y0:e.oy - y0 + e.n, e.ox - x0:e.ox - x0 + e.n] += e.delta
            self.rgb[y0:y1, x0:x1] = np.clip(box + .5, 0, 255).astype(np.uint8)
        if self.tex is None:
            rgb = self.smooth(self.rgb)
            self.tex = np.dstack([(rgb * (self.alpha[..., None].astype(np.float32) / 255)).astype(np.uint8), self.alpha])
        elif ch:
            for e in self.eyes.values():
                r = int(3 * self.pre + 2)
                y0, x0 = max(0, e.oy - r), max(0, e.ox - r)
                a = self.smooth(self.rgb[y0:e.oy + e.n + r, x0:e.ox + e.n + r])
                h, w = a.shape[:2]
                A = self.alpha[y0:y0 + h, x0:x0 + w, None].astype(np.float32) / 255
                self.tex[y0:y0 + h, x0:x0 + w, :3] = (a * A).astype(np.uint8)
        return self.tex

    def sample(self, F, X, Y):
        """Field on the face grid at still px (X, Y) -> motion in still px."""
        k = F.shape[0] / 512
        cx = self.Mi[0, 0] * X + self.Mi[0, 1] * Y + self.Mi[0, 2]
        cy = self.Mi[1, 0] * X + self.Mi[1, 1] * Y + self.Mi[1, 2]
        f = cv2.remap(F, (cx + .5) * k - .5, (cy + .5) * k - .5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        return self.J[0, 0] * f[..., 0] + self.J[0, 1] * f[..., 1], self.J[1, 0] * f[..., 0] + self.J[1, 1] * f[..., 1]

    def mix(self, st, names):
        F = 0
        for n in names:
            u = st[n] / UNIT[n]
            if abs(u) > 1e-5:
                i = 2 * FIELDS.index(n)
                F = F + u * self.fields[i] + u * u * self.fields[i + 1]
        return None if isinstance(F, int) else F

    def warp(self, X, Y, st):
        """Output-side still px (X, Y) -> where that point sits on the still. Undone in order: body, head, hair, face."""
        fs, cx, cy = self.fs, self.chin[0], self.chin[1]
        s = (Y - cy) / fs
        r = 1 - sstep(.15, self.anchor, s)                                    # 1 = head and neck, 0 = planted
        x = (X - cx) / fs
        side = np.exp(-(x / 1.7) ** 2)                                        # far-out props and hands move less
        up = sstep(-3.1, -2.1, s)                                             # things high above his head are not him
        r = r * side * up
        rib = sstep(.1, .55, s) * (1 - sstep(.8, self.anchor, s))
        sh = sstep(.05, .4, s) * (1 - sstep(.75, 1.5, s)) * side
        br = st['breath']
        dx = st['lx'] * r * fs + br * .010 * fs * rib * x * side
        dy = st['ly'] * r * fs - br * .020 * fs * r * (1 - .35 * (s < .1)) - st['shrug'] * .09 * fs * sh
        if st['push']:
            k = st['push'] * r
            dx = dx + k * (X - cx); dy = dy + k * (Y - (cy + .8 * fs))
        if st['sq']:                                                          # squash and stretch of the head, standing on the chin
            q = st['sq'] * (1 - sstep(-.12, .30, s)) * side * up
            dx = dx - .55 * q * (X - cx); dy = dy + q * (Y - cy)
        for i, h in enumerate(self.meta.get('hands', [])):
            hx, hy, rad = h['at'][0] * self.w, h['at'][1] * self.h, h['r'] * self.w
            g = np.exp(-(((X - hx) ** 2 + (Y - hy) ** 2) / (rad * rad)) ** h.get('hard', 1.5))      # hard = a stiff hand: the fingertips turn with the wrist
            u = st['handb' if i else 'hand']                                      # the second hand is always a little late: no mirror twins
            dx = dx + g * u * h.get('dx', 0) * fs
            dy = dy + g * (u * h.get('dy', 0) + (st[f"tap{h['tap'][0]}"] * h['tap'][1] if 'tap' in h else 0)) * fs
            if 'rub' in h:                                                         # rubbing his neck: small strokes along the skin
                dx = dx + g * st['wave'] * h['rub'][0] * fs; dy = dy + g * st['wave'] * h['rub'][1] * fs
            if 'rot' in h:
                th = math.radians(h['rot']) * (st['wave'] if h.get('wave') or h.get('wag') else u)
                px, py = X - h['piv'][0] * self.w, Y - h['piv'][1] * self.h
                dx = dx + g * ((1 - math.cos(th)) * px - math.sin(th) * py); dy = dy + g * (math.sin(th) * px + (1 - math.cos(th)) * py)
        xs, ys = X[0], Y[:, 0]
        X, Y = (X - dx).astype(np.float32), (Y - dy).astype(np.float32)
        if self.hands:
            self.fingers(X, Y, xs, ys, st)
        if st['hx'] or st['hy']:
            c = self.mid - np.float32([0, .25 * fs])
            d = np.sqrt((X - c[0]) ** 2 + (Y - c[1]) ** 2) / fs
            g = sstep(.55, 1.15, d) * (1 - sstep(-.05, .45, (Y - self.brow[1]) / fs)) * (1 - sstep(1.5, 2.2, d))
            X, Y = X - g * st['hx'] * fs, Y - g * st['hy'] * fs
        F = self.mix(st, ('yaw', 'pitch', 'roll'))
        if F is not None:
            u, v = self.sample(F, X, Y); X, Y = X + u, Y + v
        F = self.mix(st, ('browin', 'smile', 'jaw'))
        g = self.brow_side
        a, b = st['browr'], st['browl']
        if abs(a) + abs(b) > 1e-5:                                        # each brow on its own
            A, B = self.fields[2 * FIELDS.index('brow')], self.fields[2 * FIELDS.index('brow') + 1]
            w = a * (1 - g) + b * g
            F = (0 if F is None else F) + w * A + w * w * B
        if F is not None:
            u, v = self.sample(F, X, Y); X, Y = X + u, Y + v
        return X, Y

    def fingers(self, X, Y, xs, ys, st):
        """Each finger bends from its knuckle: nothing at the base, all of it at the tip. A point belongs to the finger it is nearest to, so
        the creases between fingers stay creases. Changes X, Y in place, only around the hand."""
        k0 = 0
        for G in self.hands:
            n = len(G['L']); f = [st[f'f{k}'] for k in range(k0, min(10, k0 + n))]; k0 += n
            if not f or max(abs(v) for v in f) < 1e-3:
                continue
            x0, x1, y0, y1 = G['box']
            i, j = np.where((xs > x0) & (xs < x1))[0], np.where((ys > y0) & (ys < y1))[0]
            if not len(i) or not len(j):
                continue
            sl = (slice(j[0], j[-1] + 1), slice(i[0], i[-1] + 1))
            x, y = X[sl], Y[sl]
            q, ramp, env = [], [], []
            for b, a, L, e in zip(G['b'], G['ax'], G['L'], G['wide']):
                rx, ry = x - b[0], y - b[1]
                s = (rx * a[0] + ry * a[1]) / L
                c = np.clip(s, 0, 1) * L
                q.append(((rx - c * a[0]) ** 2 + (ry - c * a[1]) ** 2) / G['w'] ** 2); ramp.append(sstep(-.05, .85, s))
                env.append((1 - sstep(.95, e, np.abs(ry * a[0] - rx * a[1]) / G['w'])) * (1 - sstep(.6, 3.2, np.maximum(s - 1, 0) * L / G['w'])))
            q = np.stack(q); m = q.min(0)
            w = np.exp(-.7 * np.minimum(q - m, 40)); w = w / w.sum(0)
            for k, v in enumerate(f):
                g = v * w[k] * ramp[k] * env[k]
                x = x - g * G['d'][k, 0]; y = y - g * G['d'][k, 1]
            X[sl], Y[sl] = x, y

    def maps(self, cam, st):
        """cam = (scale, tx, ty): output px = scale * framed px + t"""
        k = cam[0] * self.s0
        xs = (np.arange(W // Q, dtype=np.float32) + .5) * Q - .5
        ys = (np.arange(H // Q, dtype=np.float32) + .5) * Q - .5
        X = np.repeat(((xs - cam[1]) / k + self.o0[0])[None], H // Q, 0)
        Y = np.repeat(((ys - cam[2]) / k + self.o0[1])[:, None], W // Q, 1)
        return self.warp(X.astype(np.float32), Y.astype(np.float32), st)

    def frame(self, cams, states):
        """cams = [(set camera, his camera)], states = [pose], one per moment of the open shutter. -> 1080x1920 RGB"""
        cb = cams[len(cams) // 2][0]                           # the set moves under 1 px while the shutter is open: draw it once
        k = cb[0] * self.s0
        A = np.float32([[k, 0, cb[1] - k * self.o0[0]], [0, k, cb[2] - k * self.o0[1]]])
        b = cv2.warpAffine(self.plate, A, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        F, box = [], None
        for (_, cf), st in zip(cams, states):
            X, Y = self.maps(cf, st)
            if box is None:                                    # only the part of the frame he can be in
                a = cv2.remap(self.alpha4, X / 4, Y / 4, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) > 0
                ys, xs = np.where(a.any(1))[0], np.where(a.any(0))[0]
                if not len(ys):
                    return b
                box = [max(0, ys[0] - 5), min(H // Q, ys[-1] + 6), max(0, xs[0] - 5), min(W // Q, xs[-1] + 6)]
                y0, y1, x0, x1 = [int(v) * Q for v in box]
            X, Y = [cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)[y0:y1, x0:x1] for m in (X, Y)]
            F.append(cv2.remap(self.texture(st), X, Y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE))
        f = F[0]
        if len(F) > 1:
            s = F[0].astype(np.uint16)
            for g in F[1:]:
                s = cv2.add(s, g, dtype=cv2.CV_16U)
            f = cv2.convertScaleAbs(s, alpha=1 / len(F))
        inv = cv2.cvtColor(255 - f[..., 3], cv2.COLOR_GRAY2RGB)
        b[y0:y1, x0:x1] = cv2.add(cv2.cvtColor(f, cv2.COLOR_RGBA2RGB), cv2.multiply(b[y0:y1, x0:x1], inv, scale=1 / 255))
        return b

#@@ FILE jakerig/sheet.py
#!/usr/bin/env python3
"""sheet: look at a rig before it is used. One row per still: 12 poses of the face, then both eyes taken apart up close.

  python3 social/studio/jakerig/sheet.py out.jpg [stills ...]      # no stills = every rigged one
Poses: as drawn, half blink, shut, wide, look left, look right, look up, turn + chin up, turn back + tilt, brows + jaw, worry + smile,
one brow. Then per eye: outline found (green lids, red line where they meet), half shut, shut, wide, looking left.
"""
import json, os, sys
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import still2motion as s2m
import rig as R

P = 170
POSES = [{}, dict(lidr=.45, lidl=.45), dict(lidr=1, lidl=1), dict(lidr=-.2, lidl=-.2), dict(gx=-.25), dict(gx=.25), dict(gy=-.2), dict(yaw=4, pitch=-3),
         dict(yaw=-4, pitch=3, roll=4), dict(browr=1, browl=1, jaw=.7), dict(browin=1, smile=1), dict(browl=1, browr=-.5, smile=-.6)]


def row(name):
    cv2.setNumThreads(1)
    r = R.Rig(os.path.join(s2m.LIB, name))
    c, q = (r.mid - np.float32(r.o0)) * r.s0, max(60, int(r.fs * r.s0 * .62))
    x0, y0 = int(np.clip(c[0] - q, 0, R.W - 2 * q)), int(np.clip(c[1] - q * .8, 0, R.H - 2 * q))
    small = lambda a: cv2.resize(np.clip(a, 0, 255).astype(np.uint8), (P, P), interpolation=cv2.INTER_AREA).copy()
    out = [small(r.frame([((1, 0, 0),) * 2], [dict(R.REST, **k)])[y0:y0 + 2 * q, x0:x0 + 2 * q]) for k in POSES]
    for s in 'rl':
        if s not in r.eyes:
            out.append(np.zeros((P, 5 * P, 3), np.uint8)); continue
        e = r.eyes[s]; k = P / e.n; a = small(e.still)
        for y, col in ((e.up, (0, 255, 0)), (e.lo, (0, 255, 0)), (e.shut, (255, 0, 0))):
            for x in range(e.x0, e.x1):
                cv2.circle(a, (int(x * k), int(y[x] * k)), 0, col, -1)
        out += [a] + [small(e.draw(*v)[0]) for v in ((0, 0, .55, 0), (0, 0, 1, 0), (0, 0, -.2, 0), (-.25, .1, 0, 0))]
    out = np.hstack(out)
    cv2.putText(out, name, (3, P - 5), 0, .42, (255, 255, 0), 1, cv2.LINE_AA)
    return out


if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    names = [os.path.basename(n) for n in sys.argv[2:]] or [k for k in sorted(json.load(open(os.path.join(s2m.LIB, 'faces.json')))['_faces']) if R.has_rig(os.path.join(s2m.LIB, k))]
    with ProcessPoolExecutor(min(3, len(names))) as ex:
        cv2.imwrite(sys.argv[1], np.vstack(list(ex.map(row, names)))[..., ::-1], [1, 92])
    print(sys.argv[1])

#@@ FILE jakerig/test_rig.py
#!/usr/bin/env python3
"""Tests of living Jake: python3 social/studio/jakerig/test_rig.py   (~20 s, no torch, no network)"""
import argparse, json, os, sys, unittest
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.join(os.path.dirname(HERE), 'vstudio')]
import still2motion as s2m
import act as A, rig as R, live, check
import acting

cv2.setNumThreads(2)
STILL = os.path.join(s2m.LIB, 'jaw-drop-phone-dorm.jpg')
CAM = [((1, 0, 0), (1, 0, 0))]
_rig = None


def rig():
    global _rig
    _rig = _rig or R.Rig(STILL)
    return _rig


def pose(**k):
    return rig().frame(CAM, [dict(R.REST, **k)]).astype(np.float32)


def face_box():
    r = rig(); c, q = r.mid * r.s0, int(r.fs * r.s0 * .6)
    return slice(int(c[1] - q), int(c[1] + q)), slice(int(c[0] - q), int(c[0] + q))


class Acting(unittest.TestCase):
    def test_eyes_lead_head_follows_body_last(self):
        t = A.Take(2.4, 'deadpan', seed='x', hit=.3, beats=[dict(t=1.2, kind='look', gaze=[.3, 0], hold=1.)])
        when = {}
        for c in ('gx', 'yaw'):
            v = np.array([t.at(x)[c] for x in np.arange(1.1, 1.75, 1 / 240)])
            when[c] = np.argmax(np.abs(v - v[0]) > .5 * np.abs(v - v[0]).max()) / 240
        self.assertLess(when['gx'] + .04, when['yaw'])
        for a, b in (('yaw', 'lx'), ('browr', 'pitch'), ('pitch', 'push')):
            self.assertLess(A.BODY[a][2], A.BODY[b][2])

    def test_eyes_stay_on_target_while_the_head_turns(self):
        t = A.Take(2.4, 'deadpan', seed='x', hit=.3, beats=[dict(t=1.2, kind='look', gaze=[.3, 0], hold=1.)])
        early, late = t.at(1.32), t.at(1.75)
        aim = lambda s: s['gx'] + A.VOR * s['yaw']
        self.assertLess(late['gx'], early['gx'] - .02)                     # eyes roll back ...
        self.assertAlmostEqual(aim(early), aim(late), delta=.05)           # ... so the line of sight does not move

    def test_reaction_lands_on_the_word(self):
        for hit in (.2, .5, .8):
            t = A.Take(2.4, 'shock', seed='x', hit=hit)
            x = np.arange(0, 1.4, 1 / 120); v = np.array([t.at(i)['browl'] for i in x])
            top = x[np.argmax(np.gradient(v))]
            self.assertAlmostEqual(top, hit + .04, delta=.07)
            self.assertLess(t.at(hit - .12)['browl'], t.at(hit + .15)['browl'] - .5)

    def test_same_shot_same_take_other_shot_other_take(self):
        a, b, c = [A.Take(2., 'panic', seed=s, hit=.3) for s in ('1', '1', '2')]
        self.assertEqual(a.at(1.1), b.at(1.1)); self.assertNotEqual(a.at(1.1), c.at(1.1))

    def test_eyes_open_on_the_first_frame_and_on_the_hit(self):
        for m in A.MOODS:
            if m == 'sleep': continue
            for s in range(12):
                for d in (.8, 1.5, 3.):
                    t = A.Take(d, m, seed=s, hit=.3)
                    for x in (0., .3):
                        self.assertLess(max(t.at(x)['lidr'], t.at(x)['lidl']), .6, (m, s, d, x))

    def test_second_shot_of_the_same_still_does_not_wind_up_again(self):
        a, b = A.Take(2., 'shock', seed='1', hit=.3), A.Take(2., 'shock', seed='1', hit=.3, cont=True)
        self.assertLess(a.at(.1)['browl'], -.3); self.assertGreater(b.at(.1)['browl'], -.15)

    def test_hands_act_in_every_mood(self):
        kit = R.talents(R.meta_of(np.load(R.rig_path(STILL), allow_pickle=False), STILL))
        self.assertTrue(kit['fingers'])
        for m in A.MOODS:
            t = A.Take(2.6, m, seed='h', hit=.5, **kit); P = [t.at(i / 30) for i in range(78)]
            self.assertGreater(np.ptp([p['hand'] for p in P]), .10, m)
            n = [k for k in R.REST if k[0] == 'f' and k[1:].isdigit() and np.ptp([p[k] for p in P]) > .15]
            self.assertGreaterEqual(len(n), 3, m)

    def test_no_joints_no_finger_acting(self):
        t = A.Take(1.5, 'panic', seed='h', hit=.4)
        self.assertEqual({t.at(i / 30)[f'f{k}'] for i in range(45) for k in range(10)}, {0.})

    def test_mood_words(self):
        for text, m in (('dead tired, blank', 'tired'), ('smug, scheming', 'smug'), ('shocked by the number', 'shock'), ('', 'deadpan'), ('sad, ghosted', 'sad')):
            self.assertEqual(A.mood_of(text), m)


class Drawing(unittest.TestCase):
    def test_rest_pose_is_the_still_itself(self):
        im = np.asarray(s2m.cover(__import__('PIL.Image').Image.open(STILL).convert('RGB'), R.W, R.H)).astype(np.float32)
        y, x = face_box()
        self.assertLess(np.abs(cv2.GaussianBlur(pose(), (0, 0), 1) - cv2.GaussianBlur(im, (0, 0), 1))[y, x].mean(), 2.0)

    def test_sharp_in_every_pose(self):
        y, x = face_box()
        sharp = lambda f: cv2.Laplacian(cv2.cvtColor(f[y, x].astype(np.uint8), cv2.COLOR_RGB2GRAY), cv2.CV_32F).std()
        base = sharp(pose())
        for k in (dict(yaw=5), dict(pitch=-4, roll=3), dict(browl=1, browr=-1), dict(smile=1, jaw=.6), dict(lx=.04, breath=1.)):
            self.assertGreater(sharp(pose(**k)), .86 * base, k)

    def test_the_set_does_not_bend(self):
        a, b = pose(), pose(yaw=6, pitch=-5, lx=.05, breath=1., shrug=1.)
        far = cv2.resize((cv2.dilate(rig().alpha, np.ones((221, 221))) == 0).astype(np.uint8), (R.W, R.H), interpolation=cv2.INTER_NEAREST) > 0
        self.assertGreater(far.mean(), .08); self.assertLess(np.abs(a - b)[far].max(), 1.01)

    def test_a_shut_eye_shows_no_iris(self):
        r = rig()
        for e in r.eyes.values():
            m = e.open_mask(e.up, e.lo) > .5
            S = e.draw(0, 0, 1., 0)[0]
            self.assertGreater(S[m].mean(1).min(), 25)                 # no black pupil left anywhere
            self.assertLess(S[m].std(0).mean(), .6 * e.still[m].astype(float).std(0).mean())

    def test_iris_never_leaves_the_eye(self):
        for e in rig().eyes.values():
            for gx, gy in ((3, 0), (-3, 0), (0, 3), (0, -3)):
                dx, dy = e.reach(gx * e.w / 2, gy * e.w / 2)
                self.assertTrue(e.x0 - 1 <= e.el[0] + dx <= e.x1 + 1)
                self.assertTrue(e.mid - e.h / 2 - e.el[3] * .6 <= e.el[1] + dy <= e.mid + e.h / 2 + e.el[3] * .6)

    def test_both_eyes_look_at_the_same_thing(self):
        r = rig(); moved = {}
        for g in (.6, -.6):
            r.texture(dict(R.REST, gx=g))
            for s, e in r.eyes.items():
                share = [k for k in e.last[-2:]]
                moved[s] = min(abs(e.reach(g * e.w / 2, 0)[0]), abs(g) * e.w / 2 * share[0]) / (abs(g) * e.w / 2)
            self.assertAlmostEqual(moved['r'], moved['l'], delta=.03)               # never cross-eyed, never wall-eyed
        r.texture(R.REST)

    def test_a_shut_lid_is_his_own_skin(self):
        for e in rig().eyes.values():
            near = e.still[:, :, :].reshape(-1, 3).astype(np.float32); lid = e.draw(0, 0, 1., 0)[0]
            c = lid[int(e.mid), (e.x0 + e.x1) // 2]
            self.assertLess(np.abs(c / c.sum() - np.median(near, 0) / np.median(near, 0).sum()).max(), .06)       # same hue, no white, no iris

    def test_shut_eyes_leave_no_line_on_his_nose(self):
        r = rig(); a = r.texture(R.REST)[..., :3].astype(np.float32).copy(); b = r.texture(dict(R.REST, lidr=1., lidl=1.))[..., :3].astype(np.float32)
        e, f = sorted(r.eyes.values(), key=lambda e: e.ox)
        x0, x1 = e.ox + e.x1 + int(.10 * e.n), f.ox + f.x0 - int(.10 * f.n); y = slice(max(e.oy, f.oy) + 4, min(e.oy + e.n, f.oy + f.n) - 4)
        step = np.abs(np.diff((b - a)[y, x0:x1].mean(2), axis=1)).mean(0)          # the change from open to shut may not jump from one column to the next
        self.assertLess(step.max(), 2.5); r.texture(R.REST)

    def test_no_iris_under_a_nearly_shut_lid(self):
        for e in rig().eyes.values():
            self.assertLess(e.open_mask(e.up, e.lo).sum() * .02 + 1, e.open_mask(e.up, e.lo).sum())
            a, b = e.draw(0, 0, .82, 0)[0], e.draw(0, 0, 1., 0)[0]
            self.assertLess(np.abs(a - b).mean(), 3.)                               # the last bit shuts fast, no green sliver is left

    def test_each_finger_moves_on_its_own(self):
        r = rig(); self.assertTrue(r.hands); a = pose(); x0, x1, y0, y1 = [int(v * r.s0) for v in r.hands[0]['box']]
        moved = []
        for k in range(len(r.hands[0]['L'])):
            d = np.abs(pose(**{f'f{k}': 1.}) - a).mean(2); moved.append(d)
            self.assertGreater(d[y0:y1, x0:x1].max(), 8, k)
            far = d.copy(); far[max(0, y0):y1, max(0, x0):x1] = 0
            self.assertLess(far.max(), 1.01)                                        # nothing outside the hand moves
        c = [np.argwhere(m > .5 * m.max()).mean(0) for m in moved]
        self.assertGreater(min(np.hypot(*(p - q)) for i, p in enumerate(c) for q in c[:i]), 6)          # every finger has its own place

    def test_camera_matches_still2motion(self):
        a = argparse.Namespace(move='push', punch_at=None, shake=0, fps=30)
        for i in (0, 20, 59):
            z, _ = s2m.motion(i, 60, 'push')
            self.assertAlmostEqual(live.camera(i, 60, a, None)[0][0], z, places=6)


class Directing(unittest.TestCase):
    WORDS = [['Then', 0., .2], ['he', .2, .3], ['checked', .35, .8], ['42', 1.5, 1.9], ['states', 1.9, 2.3], ['today', 3., 3.4]]

    def go(self, cards=(), before=None, **shot):
        s = dict(type='still', img=STILL, at='w:Then', **shot)
        return acting.direct(3, s, 0., 3.5, list(cards), [(0., 3.5, 'x', ['checked', '42'])], self.WORDS, before)

    def test_the_hit_is_a_stressed_word_and_later_ones_are_accents(self):
        a = self.go()
        self.assertAlmostEqual(a['hit'], .39, places=2)
        self.assertIn(1.54, [b['t'] for b in a['beats'] if b['kind'] == 'accent'])

    def test_he_looks_at_a_card_just_after_it_pops(self):
        a = self.go(cards=[(2., 3., 'rank', dict(rank='1', name='Penn'))])
        look = [b for b in a['beats'] if b['kind'] == 'look']
        self.assertEqual([b['t'] for b in look], [2.13]); self.assertGreater(look[0]['gaze'][1], .03)          # lower card = eyes go down

    def test_spec_words_win(self):
        self.assertIsNone(self.go(act=False))
        self.assertEqual(self.go(act='smug')['mood'], 'smug')
        self.assertEqual(self.go(act=dict(mood='happy', hit=1.))['hit'], 1.)
        self.assertTrue(self.go(before=dict(img=STILL))['cont']); self.assertNotIn('cont', self.go(before=dict(img='other.jpg')))

    def test_no_rig_no_acting(self):
        self.assertIsNone(acting.direct(0, dict(img=os.path.join(s2m.LIB, 'faces.json')), 0, 2, [], [], []))


class Everything(unittest.TestCase):
    def test_every_rig_is_whole_and_every_frame_passes(self):
        faces = json.load(open(os.path.join(s2m.LIB, 'faces.json')))['_faces']
        names = [k for k in sorted(faces) if R.has_rig(os.path.join(s2m.LIB, k))]
        self.assertGreaterEqual(len(names), 30)
        from concurrent.futures import ProcessPoolExecutor
        todo = [(os.path.join(s2m.LIB, n), A.mood_of(faces[n].get('mood', '')), 1.6) for n in names]
        with ProcessPoolExecutor(4) as ex:
            bad = [(n, m, p) for n, m, d, o, p in ex.map(check.one, todo, chunksize=2) if p]
        self.assertEqual(bad, [])


if __name__ == '__main__':
    unittest.main(warnings='ignore')

#@@ FILE jakerig/add.sh | shell
# #!/usr/bin/env bash
# # Bring a new still of Jake to life (once per still, ~1-2 min each, 0 credits, CPU):
# #   bash social/studio/jakerig/add.sh new-still.jpg [more.jpg ...]
# # Before: the still is in social/vid/lib/jake/, has a row in faces.json `_faces` (vstudio faces <still>) and a cut-out
# # (still2motion.py --mattes <still>). After: look at the sheet, fix a wrong eye in rigs.json, run check.py, commit rigs/ + rigs.json.
# set -e
# here=$(cd "$(dirname "$0")" && pwd)
# [ $# -gt 0 ] || { sed -n 2,6p "$0"; exit 1; }
# [ -x ~/.venvs/jv/bin/python ] && [ -d ~/.cache/talk/JoyVASA ] || bash "$here/../talk/setup.sh"
# python3 -c "import scipy" 2>/dev/null || python3 -m pip install -q scipy 2>/dev/null || python3 -m pip install -q --break-system-packages scipy
# (cd ~/.cache/talk/JoyVASA && ~/.venvs/jv/bin/python "$here/neural.py" "$@")
# python3 "$here/bake.py" "$@"
# out=$(mktemp -d)/sheet.jpg
# python3 "$here/sheet.py" "$out" "$@"
# python3 "$here/check.py" "$@"

#@@ FILE motion/__init__.py

#@@ FILE motion/__main__.py
"""One still + words -> a moving clip, on this box, 0 credits.

  cd social/studio && ~/.venvs/jv/bin/python -m motion still.png take.mp4 --prompt "..." [--frames 73] [--seeds 7,21]

Several seeds write take-7.mp4, take-21.mp4. Frames are rounded up to 4k+1 (17 to 121 = 0.7 to 5 s at 24 fps).
"""
import argparse
import os
import sys

from . import sampler

SETTLE = 7      # the soft background of a still turns crisp in these first frames (Ep 10, Dec 27)


def lengths(want, settle=None):
    """(frames to make, opening frames to throw away) so that `want` good frames are left; the longest take is 121."""
    settle = SETTLE if settle is None else settle
    make = sampler.fit_frames(want + settle)
    return make, max(0, min(settle, make - want))


def main(argv=None):
    ap = argparse.ArgumentParser(prog='motion', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('still'); ap.add_argument('out')
    ap.add_argument('--prompt', required=True)
    ap.add_argument('--frames', type=int, default=73)
    ap.add_argument('--seeds', default='7')
    ap.add_argument('--size', default='544x960', help='544x960 is what polish.py takes in; sides divide by 32')
    ap.add_argument('--raw-color', action='store_true', help="keep the model's own colours")
    ap.add_argument('--echo', type=int, default=0, help='how many extra times every frame looks at the still (keeps faces)')
    ap.add_argument('--settle', type=int, default=None, help='opening frames to make and throw away (default 7)')
    a = ap.parse_args(argv)
    width, height = map(int, a.size.lower().split('x'))
    frames, settle = lengths(a.frames, a.settle)
    sampler.grid(width, height, frames)                    # bad sizes fail here, not ten minutes in
    if not os.path.exists(a.still):
        sys.exit(f'motion: no such still: {a.still}')
    from . import wan
    if not wan.ready():
        sys.exit(f'motion: weights missing in {wan.HOME} (run social/studio/setup_film.sh)')
    wan.generate(a.still, a.prompt, a.out, width, height, frames, [int(s) for s in a.seeds.split(',')],
                 hold_color=not a.raw_color, echo=a.echo, settle=settle)


if __name__ == '__main__':
    main()

#@@ FILE motion/color.py
"""Hold the still's light through the whole take. Cost: a few seconds of CPU per take, 0 credits.

Few-step video models let the light slide: contrast jumps on the second frame, and some takes sink or dip for a second
(Jake snow run, Dec 25, 2026: middle tones -30 to -58 of 255, while MiniMax H3 stays within 5 on the same still).

How: follow the same spots of the scene from frame to frame and look at how they changed. First undo what they all did
together (one tone curve, black stays black). Then a small colour table takes care of colours that turned on their own:
"spots of this colour drifted there, bring that colour back". Spots that get covered or leave the frame are thrown out.
Every STEP frames the last fixed frame becomes the new yardstick, so spots never have to be followed for long.

A story shot whose light really changes (sunrise, a shadow falls) must keep it: use raw colour there (`--raw-color`,
or `"light": "live"` on the shot in director.py).

Tried and dropped, all looked worse: matching averages per channel (purple suit), matching tones by rank (grey sky as
Jake grew in frame), a free 3x4 colour matrix (washed-out blacks, orange roses), one fix measured on the first frames
only (missed the slow slide after them), one saturation knob for everything (it alone made the roses rust brown).
"""
import numpy as np

W, H = 136, 240           # size for following spots; tall takes are 544x960
STEP = 8                  # frames until a fresh yardstick
KEEP = 0.6                # fit on the best-agreeing spots
FEW = 0.05                # fewer spots than this share: no trust, keep the last fix
LIMIT = np.array([[-0.65, -0.3], [2.0, 0.3]])                 # lift, white
LO, CELLS = np.array([0.0, -100, -100]), (14, 22, 22)       # colour table: Lab from black / -100 / -100 ...
SIZE = np.array([8.0, 10, 10])                              # ... in steps of this size
TRUST = 3.0               # a colour seen on fewer spots than this mostly keeps the plain fix
SMOOTH = 1.0              # frames; takes the jitter out of the fix
NONE = np.zeros(2)


def _lab(f):
    import cv2
    return cv2.cvtColor(f.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)


def bend(lab, fix):
    """Middle tones up by `lift`, everything brighter by `white`; colour itself is the table's job.
    The lift curve L(1+a)/(1+aL) keeps black and white in place and can never swap dark and light."""
    lift, white = fix
    out = lab.copy()
    out[..., 0] *= (1 + white) * (1 + lift) / (1 + lift * lab[..., 0] / 100)
    return out


def _corners(lab):
    """The 8 table cells around each colour and how much each counts."""
    at = np.clip((lab.reshape(-1, 3) - LO) / SIZE, 0, np.array(CELLS) - 1.001).astype(np.float32)
    low = at.astype(np.int32); part = at - low
    for c in range(8):
        step = np.array([c >> 2 & 1, c >> 1 & 1, c & 1], np.int32)
        i = low + step
        yield (i[:, 0] * CELLS[1] + i[:, 1]) * CELLS[2] + i[:, 2], np.abs(1 - step - part).prod(1)


def table(x, y):
    """Colour table from matched spots: what to add to a colour like `x` to land on `y`. Zero where nothing was seen."""
    x, y = x[::2], y[::2]                                      # half the spots say the same
    n, gap, ok, near = int(np.prod(CELLS)), y - x, np.ones(len(x)), list(_corners(x))

    def spread(v):                                             # soft neighbours, so the table has no steps
        v = v.reshape(*CELLS, -1)
        for ax in range(3):
            p = np.moveaxis(np.pad(v, [(1, 1) if a == ax else (0, 0) for a in range(4)]), ax, 0)
            v = np.moveaxis((p[:-2] + 4 * p[1:-1] + p[2:]) / 6, 0, ax)
        return v.reshape(n, -1)

    for loose in (24, 16, 10, 10):                             # vote loosely first, then tighten
        tot = np.zeros((n, 4))
        for i, w in near:
            for k, v in enumerate((gap[:, 0], gap[:, 1], gap[:, 2], 1.0)):
                tot[:, k] += np.bincount(i, w * ok * v, n)
        tot = spread(tot); tab = tot[:, :3] / (tot[:, 3:] + TRUST)
        miss = np.linalg.norm(gap - sum(tab[i] * w[:, None] for i, w in near), axis=1)
        ok = 1 / (1 + (miss / loose) ** 2) ** 2                # same colour, own story: counts for little
    return tab.astype(np.float32)


def look_up(tab, lab):
    return sum(tab[i] * w[:, None] for i, w in _corners(lab)).reshape(lab.shape)


def undo(frame, fix, tab=None):
    import cv2
    lab = bend(_lab(frame), fix).astype(np.float32)
    if tab is not None:                                    # looked up at half size: 4x faster, no visible difference
        h, w = lab.shape[:2]; half = cv2.resize(lab, (max(1, w // 2), max(1, h // 2)), interpolation=cv2.INTER_AREA)
        lab += cv2.resize(look_up(tab, half).astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
    lab[..., 0] = lab[..., 0].clip(0, 100)
    return (cv2.cvtColor(lab, cv2.COLOR_LAB2RGB).clip(0, 1) * 255).round().astype(np.uint8)


def fit(x, y):
    """The tone fix that brings Lab spots `x` back to `y`, judged on the spots that agree with each other."""
    x, y = x[:, 0], y[:, 0]; ok = np.ones(len(x), bool); fix = NONE
    for _ in range(8):
        a, b = x[ok], y[ok]
        # new + lift*old*new = (1+white)(1+lift)*old is a straight line in (gain, lift): plain least squares
        base = np.stack([a, -a * b / 100], 1)
        pinch = np.eye(2) * len(a)                             # a pinch of "no change", for flat scenes
        gain, lift = np.linalg.solve(base.T @ base + pinch, base.T @ b + pinch @ [1, 0])
        lift = np.clip(lift, *LIMIT[:, 0]); fix = np.clip([lift, gain / (1 + lift) - 1], *LIMIT)
        miss = np.abs(bend(x[:, None], fix)[:, 0] - y)
        ok = miss <= np.quantile(miss, KEEP)
    return fix


class Spots:
    """Where every spot of a start frame went, frame after frame."""

    def __init__(self, small):
        self.y, self.x = np.mgrid[0:H, 0:W].astype(np.float32)
        self.ok = np.ones((H, W), bool); self.last = self._shape(small)

    @staticmethod
    def _shape(small):
        """Local contrast only: following a spot must not depend on how bright the frame is."""
        import cv2
        return cv2.createCLAHE(3, (6, 10)).apply(cv2.cvtColor(small, cv2.COLOR_RGB2GRAY))

    def follow(self, small):
        import cv2
        flow = lambda a, b: cv2.calcOpticalFlowFarneback(a, b, None, 0.5, 4, 15, 3, 5, 1.2, 0)
        at = lambda f, x, y: [cv2.remap(f[..., k], x, y, cv2.INTER_LINEAR) for k in (0, 1)]
        new = self._shape(small)
        dx, dy = at(flow(self.last, new), self.x, self.y)
        x, y = self.x + dx, self.y + dy
        bx, by = at(flow(new, self.last), x, y)                # and back again: must land where it started
        self.ok &= (np.hypot(dx + bx, dy + by) < 0.7) & (x > 1) & (x < W - 2) & (y > 1) & (y < H - 2)
        self.x, self.y, self.last = x, y, new

    def pick(self, lab):
        import cv2
        return cv2.remap(lab, self.x, self.y, cv2.INTER_LINEAR)[self.ok]


def measure(frames):
    """One tone fix and one colour table per frame; frame 0 is the still and stays as it is."""
    import cv2
    small = [cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA) for f in frames]
    soft = [cv2.GaussianBlur(_lab(s), (0, 0), 1.5) for s in small]
    fixes, tabs = [NONE], [np.zeros((int(np.prod(CELLS)), 3), np.float32)]
    for i in range(1, len(frames)):
        if (i - 1) % STEP == 0:
            ref = bend(soft[i - 1], fixes[-1]).astype(np.float32); ref += look_up(tabs[-1], ref).astype(np.float32)
            spots = Spots(small[i - 1])
        spots.follow(small[i])
        if spots.ok.mean() < FEW:
            fixes.append(fixes[-1]); tabs.append(tabs[-1]); continue
        x, y = spots.pick(soft[i]), ref[spots.ok]
        fixes.append(fit(x, y)); tabs.append(table(bend(x, fixes[-1]), y))
    return np.array(fixes), np.array(tabs)


def steady(v):
    """Smooth over time, frame 0 left out."""
    out, t = v.copy(), np.arange(1, len(v))
    for i in t:
        w = np.exp(-0.5 * ((t - i) / SMOOTH) ** 2)
        out[i] = np.tensordot(w / w.sum(), v[1:], 1)
    return out


def hold(frames):
    """Frames (frame 0 = the still) with light and colour held. Returns a list of the same length."""
    frames = list(frames)
    if len(frames) < 2:
        return frames
    fixes, tabs = map(steady, measure(frames))
    return frames[:1] + [undo(*job) for job in zip(frames[1:], fixes[1:], tabs[1:])]

#@@ FILE motion/echo.py
"""Keep the hero on model: every frame looks harder at the still.

In self-attention each patch of the clip gathers information from every other patch. Listing the still's patches n more
times gives them (1 + n) times the say, which is the same as adding log(1 + n) to their scores. No weights change, and
it costs a few percent of time. `where` limits the echo to some patches, such as the face.
"""
import torch
from diffusers.models.attention_dispatch import dispatch_attention_fn


def turn(x, cos, sin):
    """Rotary position code, same numbers as diffusers' WanAttnProcessor."""
    a, b = x.unflatten(-1, (-1, 2)).unbind(-1)
    c, s = cos[..., 0::2], sin[..., 1::2]
    return torch.stack((a * c - b * s, a * s + b * c), -1).flatten(-2).type_as(x)


class Echo:
    """Self-attention for a Wan block. where: still patch numbers to repeat; n = 0 gives the stock result."""
    _attention_backend = None
    _parallel_config = None

    def __init__(self, where, n):
        self.where, self.n = where, n

    def __call__(self, attn, hidden_states, encoder_hidden_states=None, attention_mask=None, rotary_emb=None):
        q = attn.norm_q(attn.to_q(hidden_states)).unflatten(2, (attn.heads, -1))
        k = attn.norm_k(attn.to_k(hidden_states)).unflatten(2, (attn.heads, -1))
        v = attn.to_v(hidden_states).unflatten(2, (attn.heads, -1))
        if rotary_emb is not None:
            q, k = turn(q, *rotary_emb), turn(k, *rotary_emb)
        if self.n:
            k = torch.cat([k] + [k[:, self.where]] * self.n, 1)
            v = torch.cat([v] + [v[:, self.where]] * self.n, 1)
        out = dispatch_attention_fn(q, k, v, attn_mask=attention_mask, dropout_p=0.0, is_causal=False)
        return attn.to_out[1](attn.to_out[0](out.flatten(2, 3).type_as(q)))


def patches(shape, box=None, patch=2):
    """Still patch numbers inside box (x0, y0, x1, y1 as shares of the picture); the whole still without one."""
    h, w = shape[1] // patch, shape[2] // patch
    grid = torch.arange(h * w).view(h, w)
    if box:
        x0, y0, x1, y1 = box
        grid = grid[int(y0 * h):max(int(y0 * h) + 1, -int(-y1 * h // 1)), int(x0 * w):max(int(x0 * w) + 1, -int(-x1 * w // 1))]
    return grid.reshape(-1)


def listen(net, where, n):
    for b in net.blocks:
        b.attn1.processor = Echo(where, n)

#@@ FILE motion/fastconv.py
"""Same maths, faster on this CPU: a causal 3D convolution done as one 2D convolution over stacked frames.

A (kt, kh, kw) kernel over time is the same sum as a (kh, kw) kernel whose input channels are the kt neighbouring
frames side by side. PyTorch runs the 2D form on the chip's AMX units; measured Dec 25, 2026 on the 4-core box, one
512-channel layer: 1234 ms -> 266 ms. The weights are not changed, only regrouped, so the picture is the same.
"""
import types

import torch
import torch.nn.functional as F


def stacked(x, weight, bias, pad_h, pad_w):
    """x (1, C, T+kt-1, H, W), weight (O, C, kt, kh, kw) -> (1, O, T, H, W); no padding in time."""
    o, c, kt, kh, kw = weight.shape
    t = x.shape[2] - kt + 1
    f = x[0].transpose(0, 1)                                       # frames first
    s = f if kt == 1 else torch.cat([f[i:i + t] for i in range(kt)], 1)
    w = weight.transpose(1, 2).reshape(o, kt * c, kh, kw)
    y = F.conv2d(s.contiguous(memory_format=torch.channels_last), w.contiguous(memory_format=torch.channels_last),
                 bias, padding=(pad_h, pad_w))
    return y.transpose(0, 1)[None]


def _forward(self, x, cache_x=None):
    left, right, top, bottom, before, _ = self._padding
    if cache_x is not None and before > 0:
        x = torch.cat([cache_x.to(x.device), x], 2)
        before -= cache_x.shape[2]
    if before > 0:
        x = F.pad(x, (0, 0, 0, 0, before, 0))
    return stacked(x, self.weight, self.bias, top, left)


def speed_up(vae):
    """Swap the slow layers of a diffusers Wan VAE in place. Returns how many were swapped."""
    from diffusers.models.autoencoders.autoencoder_kl_wan import WanCausalConv3d
    n = 0
    for m in vae.modules():
        if isinstance(m, WanCausalConv3d) and m.stride == (1, 1, 1) and m.dilation == (1, 1, 1) and m.groups == 1:
            m.forward = types.MethodType(_forward, m)
            n += 1
    return n

#@@ FILE motion/pixels.py
"""Latents -> frames for the Wan 2.2 VAE, laid out for a CPU.

Same weights and same maths as diffusers' WanDecoder3d (test_motion.py checks the two agree). What changes is memory:
frames stay (time, channels, height, width) in channels-last from the first layer to the last, so the chip spends its
time on the convolutions instead of on moving data around. Works on one latent frame at a time (1 frame out for the
first, 4 for each after it) and remembers the last two frames each layer saw, which is all a causal layer needs.
"""
import torch
import torch.nn.functional as F

CL = torch.channels_last


class Conv:
    """Causal 3D convolution as one 2D convolution over stacked neighbour frames."""

    def __init__(self, m, dtype):
        o, c, kt, kh, kw = m.weight.shape
        self.kt, self.pad = kt, (kh // 2, kw // 2)
        self.w = m.weight.transpose(1, 2).reshape(o, kt * c, kh, kw).to(dtype).contiguous(memory_format=CL)
        self.b = m.bias.to(dtype)
        self.past = None

    def __call__(self, x):
        n = self.kt - 1
        if n:
            if self.past is None:
                self.past = x.new_zeros((n, *x.shape[1:])).contiguous(memory_format=CL)
            f = torch.cat([self.past, x])
            self.past = f[-n:].clone(memory_format=CL)
            x = torch.cat([f[i:i + x.shape[0]] for i in range(self.kt)], 1)
        return F.conv2d(x, self.w, self.b, padding=self.pad)


class Norm:
    """Scale every pixel's channel vector to length one, then by a learned weight per channel."""

    def __init__(self, m, dtype):
        self.g = (m.gamma.float().flatten() * m.scale).to(dtype).view(1, -1, 1, 1)

    def __call__(self, x):
        n = torch.linalg.vector_norm(x, dim=1, keepdim=True, dtype=torch.float32).clamp_min(1e-12)
        return x.mul(n.reciprocal_().to(x.dtype)).mul_(self.g)


class Res:
    def __init__(self, m, dtype):
        self.n1, self.c1, self.n2, self.c2 = Norm(m.norm1, dtype), Conv(m.conv1, dtype), Norm(m.norm2, dtype), Conv(m.conv2, dtype)
        self.skip = Conv(m.conv_shortcut, dtype) if hasattr(m.conv_shortcut, 'weight') else None

    def __call__(self, x):
        y = self.c1(F.silu(self.n1(x), inplace=True))
        y = self.c2(F.silu(self.n2(y), inplace=True))
        return y.add_(self.skip(x) if self.skip else x)


class Attn:
    def __init__(self, m, dtype):
        self.n, self.m = Norm(m.norm, dtype), m.to(dtype)

    def __call__(self, x):
        t, c, h, w = x.shape
        q, k, v = self.m.to_qkv(self.n(x)).flatten(2).transpose(1, 2).contiguous().chunk(3, -1)
        y = F.scaled_dot_product_attention(q[:, None], k[:, None], v[:, None])[:, 0].transpose(1, 2).reshape(t, c, h, w)
        return self.m.proj(y).add_(x)


def weave(parts):
    """[first half-steps, second half-steps] -> one clip in time order."""
    return torch.stack(parts, 1).flatten(0, 1).contiguous(memory_format=CL)


class Up:
    """Residual blocks, then double the picture (and, in two of the three stages, the frame rate)."""

    def __init__(self, m, dtype):
        self.res = [Res(r, dtype) for r in m.resnets]
        self.up = m.upsampler
        if self.up is None:
            return
        s = m.avg_shortcut
        self.time = Conv(self.up.time_conv, dtype) if s.factor_t == 2 else None
        self.conv = self.up.resample[1].to(dtype).to(memory_format=CL)
        # which input channel feeds each output channel/row/column, per half-step (DupUp3D written as a lookup)
        o = torch.arange(s.out_channels * s.factor) // s.repeats
        o = o.view(s.out_channels, s.factor_t, s.factor_s ** 2)
        self.pick = [o[:, a].reshape(-1) for a in range(s.factor_t)]

    def shortcut(self, x, first):
        halves = [F.pixel_shuffle(x[:, p], 2) for p in (self.pick[-1:] if first else self.pick)]
        return halves[0] if len(halves) == 1 else weave(halves)

    def __call__(self, x, first):
        y = x
        for r in self.res:
            y = r(y)
        if self.up is None:
            return y
        if self.time is not None and not first:            # the very first frame is never doubled in time
            y = weave(self.time(y).chunk(2, 1))
        y = self.conv(F.interpolate(y, scale_factor=2, mode='nearest'))
        return y.add_(self.shortcut(x, first))


class Decoder:
    def __init__(self, vae, dtype=torch.bfloat16):
        d = vae.decoder
        self.dtype = dtype
        self.post, self.head = Conv(vae.post_quant_conv, dtype), Conv(d.conv_in, dtype)
        mid = d.mid_block
        self.mid = [Res(mid.resnets[0], dtype)]
        for a, r in zip(mid.attentions, mid.resnets[1:]):
            self.mid += [Attn(a, dtype), Res(r, dtype)]
        self.ups = [Up(u, dtype) for u in d.up_blocks]
        self.norm, self.tail = Norm(d.norm_out, dtype), Conv(d.conv_out, dtype)
        p = vae.config.patch_size or 1
        self.patch = p
        self.order = torch.tensor([c * p * p + col * p + row for c in range(3) for row in range(p) for col in range(p)])

    @torch.no_grad()
    def __call__(self, lat):
        """lat (1, C, T, h, w), already un-normalised -> yields float frames (3, H, W) in -1..1."""
        for c in self._convs():
            c.past = None
        for i in range(lat.shape[2]):
            x = lat[0, :, i:i + 1].transpose(0, 1).to(self.dtype).contiguous(memory_format=CL)
            x = self.head(self.post(x))
            for m in self.mid:
                x = m(x)
            for u in self.ups:
                x = u(x, i == 0)
            x = self.tail(F.silu(self.norm(x), inplace=True)).float()
            yield from F.pixel_shuffle(x[:, self.order], self.patch).clamp_(-1, 1)

    def _convs(self):
        todo = [self.post, self.head, self.tail]
        for r in [m for m in self.mid if isinstance(m, Res)] + [r for u in self.ups for r in u.res]:
            todo += [r.c1, r.c2] + ([r.skip] if r.skip else [])
        return todo + [u.time for u in self.ups if getattr(u, 'time', None) is not None]

#@@ FILE motion/sampler.py
"""Few-step sampler for FastWan 2.2 5B. Pure tensor math: no model files, so it is unit tested (test_motion.py).

The model was distilled (DMD) to jump straight to a clean clip at three noise levels. Each step: guess the clean clip,
then mix fresh noise back in at the next, lower level. The still is frame 1 and is never noised: it goes back in
before and after every step, and its tokens are told "time 0" (already clean). That is what keeps Jake on model.
"""
import torch

STEPS = (1000, 757, 522)          # the noise levels it was trained at (FastVideo model card)


def grid(width, height, frames, spatial=16, temporal=4):
    """Pixels -> latent size. Sides must divide by 32 (16x VAE, 2x2 patches); frames must be 4k+1."""
    if width % 32 or height % 32:
        raise ValueError(f'{width}x{height}: both sides must divide by 32')
    if (frames - 1) % temporal:
        raise ValueError(f'{frames} frames: must be 4k+1')
    return (frames - 1) // temporal + 1, height // spatial, width // spatial


def fit_frames(need, lo=17, hi=121):
    """Smallest 4k+1 count that covers `need`, inside what the model was trained on."""
    n = -(-(max(1, need) - 1) // 4) * 4 + 1
    return min(max(n, lo), hi)


def token_times(t, shape, patch=2):
    """One time per token: 0 for the still's tokens, t for every other frame."""
    f, h, w = shape
    per = (h // patch) * (w // patch)
    out = torch.full((1, f * per), float(t))
    out[:, :per] = 0
    return out


def sample(model, still, shape, generator, steps=STEPS, dtype=torch.float32, on_step=None):
    """model(x, times) -> velocity. still: (1, C, 1, h, w) clean latent. Returns the clean latent clip."""
    c = still.shape[1]
    f, h, w = shape

    def noise():
        return torch.randn((1, c, f, h, w), generator=generator, dtype=torch.float32)

    x = noise()
    for i, t in enumerate(steps):
        x[:, :, :1] = still
        v = model(x.to(dtype), token_times(t, shape)).float()
        clean = x - (t / 1000.0) * v
        clean[:, :, :1] = still
        if i + 1 < len(steps):
            s = steps[i + 1] / 1000.0
            x = (1 - s) * clean + s * noise()
        else:
            x = clean
        if on_step:
            on_step(i + 1, len(steps))
    return x

#@@ FILE motion/test_motion.py
"""python3 social/studio/motion/test_motion.py  -- no model files needed, runs in seconds."""
import os, sys, unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    import torch
except ImportError:
    print('SKIP needs torch'); sys.exit(0)
from motion import color as K, fastconv as C, sampler as S
import numpy as np


class Sampler(unittest.TestCase):
    def test_grid(self):
        self.assertEqual(S.grid(704, 1280, 121), (31, 80, 44))
        for bad in ((700, 1280, 121), (704, 1280, 120)):
            with self.assertRaises(ValueError):
                S.grid(*bad)

    def test_fit_frames(self):
        self.assertEqual([S.fit_frames(n) for n in (1, 17, 18, 72, 73, 500)], [17, 17, 21, 73, 73, 121])
        self.assertTrue(all(S.fit_frames(n) % 4 == 1 and S.fit_frames(n) >= n for n in range(1, 122)))

    def test_still_tokens_are_time_zero(self):
        t = S.token_times(757, (3, 8, 4))
        self.assertEqual(t.shape, (1, 24))
        self.assertTrue((t[0, :8] == 0).all() and (t[0, 8:] == 757).all())

    def test_perfect_model_gives_the_exact_clip(self):
        g = torch.Generator().manual_seed(1)
        target = torch.randn(1, 4, 3, 8, 4, generator=g); still = target[:, :, :1].clone(); seen = []

        def oracle(x, times):                       # velocity = noise - clean, read back from x at this time
            s = float(times[0, -1]) / 1000; seen.append(times[0, -1].item())
            self.assertTrue(torch.equal(x[:, :, :1], still))        # the still is never noised
            return (x - target) / s

        out = S.sample(oracle, still, (3, 8, 4), torch.Generator().manual_seed(2))
        self.assertTrue(torch.allclose(out, target, atol=1e-4))
        self.assertEqual(seen, [1000, 757, 522])

    def test_still_survives_a_bad_model(self):
        still = torch.ones(1, 4, 1, 8, 4)
        out = S.sample(lambda x, t: torch.randn_like(x) * 9, still, (3, 8, 4), torch.Generator().manual_seed(3))
        self.assertTrue(torch.equal(out[:, :, :1], still))

    def test_same_seed_same_clip(self):
        still = torch.zeros(1, 4, 1, 8, 4); f = lambda x, t: x * 0.5
        a, b, c = (S.sample(f, still, (3, 8, 4), torch.Generator().manual_seed(s)) for s in (5, 5, 6))
        self.assertTrue(torch.equal(a, b)); self.assertFalse(torch.equal(a, c))


class FastConv(unittest.TestCase):
    def test_same_numbers_as_conv3d(self):
        for k, p in (((3, 3, 3), 1), ((3, 1, 1), 0), ((1, 1, 1), 0), ((1, 3, 3), 1)):
            c = torch.nn.Conv3d(6, 5, k, padding=(0, p, p)); x = torch.randn(1, 6, 7, 10, 8)
            with torch.no_grad():
                self.assertTrue(torch.allclose(C.stacked(x, c.weight, c.bias, p, p), c(x), atol=1e-5), k)

    def test_real_layer_with_and_without_memory(self):
        try:
            from diffusers.models.autoencoders.autoencoder_kl_wan import WanCausalConv3d
        except ImportError:
            self.skipTest('needs diffusers')
        c = WanCausalConv3d(6, 5, 3, padding=1); x = torch.randn(1, 6, 4, 10, 8)
        with torch.no_grad():
            want = [c(x), c(x, x[:, :, :1]), c(x, x[:, :, :2])]
            self.assertEqual(C.speed_up(torch.nn.Sequential(c)), 1)
            got = [c(x), c(x, x[:, :, :1]), c(x, x[:, :, :2])]
        for a, b in zip(want, got):
            self.assertEqual(a.shape, b.shape); self.assertTrue(torch.allclose(a, b, atol=1e-5))


class Pixels(unittest.TestCase):
    def test_same_picture_as_diffusers(self):
        """Our CPU decoder against the original, on a tiny random network with the real one's layout."""
        try:
            from diffusers import AutoencoderKLWan
        except ImportError:
            self.skipTest('needs diffusers')
        from motion.pixels import Decoder
        torch.manual_seed(0)
        v = AutoencoderKLWan(base_dim=8, decoder_base_dim=8, z_dim=4, dim_mult=[1, 2, 4, 4], num_res_blocks=2,
                             temperal_downsample=[False, True, True], is_residual=True, in_channels=12, out_channels=12,
                             patch_size=2, scale_factor_temporal=4, scale_factor_spatial=16,
                             latents_mean=[0.] * 4, latents_std=[1.] * 4).eval()
        z = torch.randn(1, 4, 4, 6, 4)
        with torch.no_grad():
            want = v.decode(z, return_dict=False)[0][0].transpose(0, 1)
        d = Decoder(v, torch.float32)
        got = torch.stack(list(d(z)))
        self.assertEqual(got.shape, want.shape)                               # 1 + 4 x 3 frames
        self.assertLess((got - want).abs().max().item(), 1e-4)
        self.assertGreater(want.std().item(), 0.1)                            # not two blank clips agreeing
        self.assertTrue(torch.equal(torch.stack(list(d(z))), got))            # no memory left from the last clip


class StillEcho(unittest.TestCase):
    def setUp(self):
        try:
            from diffusers import WanTransformer3DModel
        except ImportError:
            self.skipTest('needs diffusers')
        torch.manual_seed(0)
        self.net = WanTransformer3DModel(patch_size=(1, 2, 2), num_attention_heads=2, attention_head_dim=12, in_channels=4,
                                         out_channels=4, text_dim=16, freq_dim=32, ffn_dim=32, num_layers=2).eval()
        self.shape = (3, 8, 4)
        x, words = torch.randn(1, 4, 3, 8, 4), torch.randn(1, 5, 16)

        def run():
            with torch.no_grad():
                return self.net(hidden_states=x, timestep=S.token_times(757, self.shape), encoder_hidden_states=words,
                                return_dict=False)[0]
        self.run_ = run

    def test_no_echo_is_the_stock_network(self):
        from motion import echo as E
        want = self.run_(); E.listen(self.net, E.patches(self.shape), 0)
        self.assertTrue(torch.allclose(self.run_(), want, atol=1e-5))

    def test_echo_equals_a_louder_still(self):
        """Listing the still's patches n more times must equal adding log(1 + n) to their attention scores."""
        from motion import echo as E
        plain = self.run_(); where = E.patches(self.shape)
        E.listen(self.net, where, 3); got = self.run_()

        class Biased(E.Echo):
            def __call__(self, attn, x, encoder_hidden_states=None, attention_mask=None, rotary_emb=None):
                m = torch.zeros(x.shape[1], x.shape[1]); m[:, where] = float(np.log(4))
                return super().__call__(attn, x, None, m, rotary_emb)
        for b in self.net.blocks:
            b.attn1.processor = Biased(where, 0)
        self.assertTrue(torch.allclose(got, self.run_(), atol=1e-5))
        self.assertFalse(torch.allclose(got, plain, atol=1e-3))

    def test_patches_in_a_box(self):
        from motion import echo as E
        self.assertEqual(E.patches((3, 8, 4)).tolist(), list(range(8)))                      # 4 rows x 2 columns
        self.assertEqual(E.patches((3, 8, 4), (0.5, 0.0, 1.0, 0.5)).tolist(), [1, 3])
        self.assertEqual(len(E.patches((3, 8, 4), (0.1, 0.1, 0.11, 0.11))), 1)               # never empty


class Color(unittest.TestCase):
    """A made-up street: blotchy backdrop that slowly slides, a dark coat that grows like someone running closer."""

    def setUp(self):
        try:
            import cv2
        except ImportError:
            self.skipTest('needs cv2')
        r = np.random.default_rng(0)
        wide = cv2.resize(r.integers(30, 230, (48, 40, 3), np.uint8), (640, 768), interpolation=cv2.INTER_CUBIC)

        def scene(i, n=30):
            f = wide[10:490, 10 + i:282 + i].copy(); k = 30 + 3 * i
            f[240 - k:240 + 2 * k, 136 - k // 2:136 + k // 2] = (20, 24, 40)
            return f
        self.clip = [scene(i) for i in range(30)]
        self.err = lambda a, b: float(np.abs(a.astype(float) - b.astype(float)).mean())

    @staticmethod
    def dim(f, k):
        return (255 * (f / 255.0) ** (1 + k)).round().astype(np.uint8)

    def worst(self, bad):
        out = K.hold(bad); self.assertEqual(len(out), len(bad)); self.assertTrue(np.array_equal(out[0], self.clip[0]))
        return max(self.err(o, c) for o, c in zip(out, self.clip)), max(self.err(o, c) for o, c in zip(bad, self.clip))

    def test_slow_slide_is_undone(self):
        got, was = self.worst([self.dim(f, 0.6 * i / 29) for i, f in enumerate(self.clip)])
        self.assertGreater(was, 20); self.assertLess(got, 0.35 * was)

    def test_jump_on_frame_two_is_undone(self):
        got, was = self.worst([self.clip[0]] + [self.dim(f, 0.5) for f in self.clip[1:]])
        self.assertLess(got, 0.35 * was)

    def test_dip_and_back_is_undone(self):
        got, was = self.worst([self.dim(f, 0.7 * np.exp(-((i - 14) / 5) ** 2)) for i, f in enumerate(self.clip)])
        self.assertLess(got, 0.35 * was)

    def test_clean_take_with_a_growing_dark_coat_stays(self):
        self.assertLess(self.worst(self.clip)[0], 2.0)

    def test_black_and_hue_stay_and_darker_stays_darker(self):
        ramp = np.repeat(np.arange(256, dtype=np.uint8)[None, :, None], 3, 2)
        for fix in K.LIMIT:
            out = K.undo(ramp, fix)[0, :, 0].astype(int)
            self.assertEqual(out[0], 0); self.assertTrue((np.diff(out) >= 0).all())
        red = np.full((4, 4, 3), (190, 30, 40), np.uint8); lab = K._lab(red)[0, 0]
        new = K._lab(K.undo(red, (0.1, 0)))[0, 0]
        self.assertAlmostEqual(np.arctan2(*lab[1:]), np.arctan2(*new[1:]), delta=0.05)

    def test_one_colour_that_turned_comes_back(self):
        import cv2
        def paint(f, i, rgb):
            f = f.copy(); cv2.circle(f, (60, 90 + i), 34, rgb, -1); return f       # a red ball, no other red around
        good = [paint(f, i, (200, 25, 40)) for i, f in enumerate(self.clip)]
        bad = good[:1] + [paint(f, i + 1, (165, 60, 20)) for i, f in enumerate(self.clip[1:])]
        out = K.hold(bad)
        for i in (3, 15, 29):
            self.assertLess(self.err(out[i][70 + i:110 + i, 40:80], good[i][70 + i:110 + i, 40:80]), 15)      # was 30
        self.assertLess(self.err(out[29][300:], good[29][300:]), 3.0)              # and the rest is left alone

    def test_nothing_left_to_follow_keeps_the_last_fix(self):
        r = np.random.default_rng(1); noise = [r.integers(0, 255, self.clip[0].shape, np.uint8) for _ in range(4)]
        self.assertEqual(len(K.hold(self.clip[:3] + noise)), 7)

    def test_short_takes(self):
        self.assertEqual([len(K.hold(self.clip[:n])) for n in (0, 1, 2, 3)], [0, 1, 2, 3])


class Command(unittest.TestCase):
    def test_the_unsettled_opening_is_made_and_thrown_away(self):
        from motion.__main__ import lengths
        for want in (17, 37, 41, 77):
            make, drop = lengths(want)
            self.assertEqual((make - 1) % 4, 0); self.assertEqual(drop, 7); self.assertGreaterEqual(make - drop, want)
        self.assertEqual(lengths(121), (121, 0))                 # already the longest take: nothing to spare
        self.assertEqual(lengths(118), (121, 3))
        self.assertEqual(lengths(41, 0), (41, 0))

    def test_bad_input_fails_before_any_weights_load(self):
        from motion.__main__ import main
        with self.assertRaises(ValueError):
            main(['x.png', 'y.mp4', '--prompt', 'p', '--size', '540x960'])
        with self.assertRaises(SystemExit):
            main(['/no/such.png', 'y.mp4', '--prompt', 'p'])


if __name__ == '__main__':
    unittest.main()

#@@ FILE motion/wan.py
"""FastWan 2.2 TI2V 5B on a plain CPU: one still + words in, a moving clip out. Apache 2.0, 0 credits.

Three stages, one big net in memory at a time (15 GB box): words (11 GB) -> motion (10 GB) -> pixels (3 GB).
"""
import gc, hashlib, os, time

import numpy as np
import torch

from . import color, fastconv, pixels, sampler

HOME = os.path.expanduser(os.environ.get('WAN5_DIR', '~/.cache/wan5'))
FPS = 24


def log(msg):
    print(msg, flush=True)


def words(prompt):
    """Text -> embeddings, cached on disk by prompt, so a second seed never reloads the 11 GB text net."""
    path = os.path.join(HOME, 'emb', hashlib.sha1(prompt.encode()).hexdigest() + '.pt')
    if os.path.exists(path):
        try:
            return torch.load(path)
        except Exception:
            os.remove(path)                        # half-written by a killed run
    from transformers import AutoTokenizer, UMT5EncoderModel
    tok = AutoTokenizer.from_pretrained(os.path.join(HOME, 'tokenizer'))
    net = UMT5EncoderModel.from_pretrained(os.path.join(HOME, 'text_encoder'), dtype=torch.bfloat16).eval()
    t = tok([prompt], padding='max_length', max_length=512, truncation=True, return_tensors='pt')
    n = int(t.attention_mask.sum())
    with torch.no_grad():
        e = net(t.input_ids[:, :n], attention_mask=t.attention_mask[:, :n])[0]
    out = torch.zeros(1, 512, e.shape[-1], dtype=torch.bfloat16)
    out[:, :n] = e
    del net
    gc.collect()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    torch.save(out, path + '.tmp')
    os.replace(path + '.tmp', path)
    return out


def load_vae(dtype=torch.bfloat16):
    from diffusers import AutoencoderKLWan
    vae = AutoencoderKLWan.from_pretrained(os.path.join(HOME, 'vae'), torch_dtype=dtype).eval()
    fastconv.speed_up(vae)
    return vae


def stats(vae):
    m = torch.tensor(vae.config.latents_mean).view(1, -1, 1, 1, 1)
    s = torch.tensor(vae.config.latents_std).view(1, -1, 1, 1, 1)
    return m, s


def cover(path, width, height):
    """Open a still and crop it to fill the frame (never stretch)."""
    from PIL import Image
    im = Image.open(path).convert('RGB')
    k = max(width / im.width, height / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x, y = (im.width - width) // 2, (im.height - height) // 2
    return im.crop((x, y, x + width, y + height))


def encode(vae, image):
    px = torch.from_numpy(np.asarray(image).copy()).permute(2, 0, 1)[None, :, None].float() / 127.5 - 1
    m, s = stats(vae)
    with torch.no_grad():
        return (vae.encode(px.to(vae.dtype)).latent_dist.mode().float() - m) / s


def decode(vae, lat):
    """Latent clip -> frames, yielded as they are made, so a long clip never sits in memory."""
    m, s = stats(vae)
    for f in pixels.Decoder(vae)(lat * s + m):
        yield ((f + 1) * 127.5).round().byte().permute(1, 2, 0).numpy()


def write(path, frames):
    """Near-lossless mp4, under a temporary name until it is whole: a killed run never leaves half a take behind."""
    import imageio.v2 as imageio
    tmp = os.path.splitext(path)[0] + '.part.mp4'
    with imageio.get_writer(tmp, fps=FPS, codec='libx264', macro_block_size=1,
                            output_params=['-crf', '10', '-pix_fmt', 'yuv420p']) as w:
        for f in frames:
            w.append_data(f)
    os.replace(tmp, path)


def ready():
    """Are the weights on this box?"""
    need = ('tokenizer', 'text_encoder/config.json', 'vae/diffusion_pytorch_model.safetensors',
            'transformer/diffusion_pytorch_model.safetensors')
    return all(os.path.exists(os.path.join(HOME, n)) for n in need)


def load_motion():
    from diffusers import WanTransformer3DModel
    return WanTransformer3DModel.from_pretrained(os.path.join(HOME, 'transformer'), torch_dtype=torch.bfloat16).eval()


def generate(still, prompt, out, width=544, height=960, frames=73, seeds=(7,), keep_latents=False, hold_color=True,
             echo=0, settle=0):
    """One still, one prompt, any number of seeds (the big nets load once). Returns the clips written.
    `settle`: that many opening frames are left out of the clip (light and colour are still matched to the picture)."""
    shape = sampler.grid(width, height, frames)
    torch.set_num_threads(os.cpu_count() or 4)
    t0 = time.time()
    emb = words(prompt); log(f'words {time.time() - t0:.0f}s')
    t = time.time()
    picture = cover(still, width, height)
    vae = load_vae(); first = encode(vae, picture); del vae; gc.collect()
    log(f'still {time.time() - t:.0f}s')
    t = time.time(); net = load_motion(); log(f'load {time.time() - t:.0f}s')
    if echo:
        from . import echo as still_echo
        still_echo.listen(net, still_echo.patches(shape), echo)

    def model(x, times):
        with torch.no_grad():
            return net(hidden_states=x, timestep=times, encoder_hidden_states=emb, return_dict=False)[0]

    lats = []
    for seed in seeds:
        t = time.time()
        g = torch.Generator().manual_seed(seed)
        lats.append(sampler.sample(model, first, shape, g, dtype=torch.bfloat16,
                                   on_step=lambda i, n: log(f'  seed {seed} step {i}/{n} {time.time() - t:.0f}s')))
        if keep_latents:
            torch.save(lats[-1], f'{os.path.splitext(out)[0]}-{seed}.lat.pt')
    del net, model
    gc.collect()
    vae = load_vae(); made = []
    for seed, lat in zip(seeds, lats):
        t = time.time()
        path = out if len(seeds) == 1 else f'{os.path.splitext(out)[0]}-{seed}.mp4'
        shots = decode(vae, lat)
        write(path, (color.hold(shots) if hold_color else shots)[settle:])
        made.append(path)
        log(f'pixels {time.time() - t:.0f}s -> {path}')
    log(f'total {time.time() - t0:.0f}s')
    return made

#@@ FILE animate.py
#!/usr/bin/env python3
"""animate: our own image-to-video engine. One AI still -> a living, moving 1080x1920 shot, on CPU, 0 credits.

Bekir (Dec 8): "u eventually figured out mouth shape and movement figure out animation" and "dont come back until
u beat any other video producer". Same recipe as the lip-sync work: copy what real footage does, then measure.

Layers (all driven from one clock, 30 fps):
  1. faces   every face in the still comes alive with LivePortrait: head motion + blinks + brows copied from the
             HeyGen Jake motion bank (talk/train/jake-b1.visemes.npz), a different slice per face. The main face keeps
             its mouth; crowd faces can 'chat' (mouth from the bank). Rendered at 15 fps, crossfaded to 30.
  2. depth   Depth-Anything-V2 (small) depth map -> true 3D camera: parallax pans, dolly zoom (near things grow
             faster than far ones), handheld micro-drift, rumble, walk bob.
  3. body    breathing (chest/shoulders rise) + idle sway on the near layer, inside the same warp.
  4. fx      light flicker/glow (lamps, monitors, phones), city-light twinkle, steam, sleep Zs, impact shake/punch.
  5. finish  grain, vignette, x264 crf 16.

Run with the talk venv:
  ~/.venvs/jv/bin/python social/studio/animate.py in.png out.mp4 --dur 2.5 --cam push --fx "glow:0.6,0.62,0.12"
Cameras: still push pull pan-l pan-r rise orbit walk rumble   (--amt scales the move)
FX (comma args are fractions of the frame): glow:x,y,r  flicker:x,y,r  twinkle:x,y,w,h  steam:x,y
                                            zzz:x,y  punch:t  shake:t
"""
import argparse, math, os, subprocess, sys, time
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'talk'))
sys.path.insert(0, os.environ.get('JOYVASA', os.path.expanduser('~/.cache/talk/JoyVASA')))
W, H, FPS = 1080, 1920, 30
OVER = 1.14                      # overscan so camera moves never show an edge
LIB = os.path.join(HERE, 'talk', 'train', 'jake-b1.visemes.npz')


def smooth(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def cover(rgb, w, h):
    s = max(w / rgb.shape[1], h / rgb.shape[0])
    r = cv2.resize(rgb, (max(w, round(rgb.shape[1] * s)), max(h, round(rgb.shape[0] * s))), interpolation=cv2.INTER_AREA)
    y, x = (r.shape[0] - h) // 2, (r.shape[1] - w) // 2
    return np.ascontiguousarray(r[y:y + h, x:x + w])


def vnoise(t, seed, hz=1.0):
    """smooth 1-D value noise in [-1,1]"""
    rng = np.random.default_rng(seed)
    k = rng.uniform(-1, 1, 4096)
    x = t * hz
    i = int(math.floor(x)); f = x - i
    f = f * f * (3 - 2 * f)
    return k[i % 4096] * (1 - f) + k[(i + 1) % 4096] * f


# ------------------------------------------------------------------ 1. faces (LivePortrait + HeyGen motion bank)
def animate_faces(base, n, mode, max_faces=6, seed=11, talk_bg=False, log=print):
    """Returns n frames (uint8 RGB, base size) with every detected face moving. mode: all | main | none"""
    if mode == 'none':
        return None
    import torch
    from lips import Engine, bank_sequence, LIP
    from src.utils.crop import crop_image, prepare_paste_back, paste_back
    eng = Engine(); P, Wr, cr = eng.P, eng.W, eng.crop
    lib = dict(np.load(LIB))
    E, PYR, Tt, SC = lib['bank_exp'], lib['bank_pyr'], lib['bank_t'], lib['bank_scale']
    Em, PYRm, Tm, SCm = E.mean(0), PYR.mean(0), Tt.mean(0), SC.mean()
    bgr = cv2.cvtColor(base, cv2.COLOR_RGB2BGR)
    faces = cr.face_analysis_wrapper.get(bgr, flag_do_landmark_2d_106=True, direction='large-small')
    faces = [f for f in faces if (f.bbox[2] - f.bbox[0]) >= 48][: (1 if mode == 'main' else max_faces)]
    log(f'faces: {len(faces)}')
    if not faces:
        return None
    cc = cr.crop_cfg
    rigs = []
    for j, f in enumerate(faces):
        ci = crop_image(base, f.landmark_2d_106, dsize=cc.dsize, scale=cc.scale, vx_ratio=cc.vx_ratio,
                        vy_ratio=cc.vy_ratio, flag_do_rot=cc.flag_do_rot)
        ci['img_crop_256x256'] = cv2.resize(ci['img_crop'], (256, 256), interpolation=cv2.INTER_AREA)
        info = Wr.get_kp_info(Wr.prepare_source(ci['img_crop_256x256']))
        rigs.append(dict(ci=ci, info=info, f_s=Wr.extract_feature_3d(Wr.prepare_source(ci['img_crop_256x256'])),
                         x_s=Wr.transform_keypoint(info), main=(j == 0),
                         mask=prepare_paste_back(Wr.inference_cfg.mask_crop, ci['M_c2o'], (base.shape[1], base.shape[0])),
                         bbox=[float(v) for v in f.bbox]))
    # render at 15 fps (bank is 25 fps footage, play it at real speed), crossfade up to 30
    n15 = n // 2 + 2
    crops = []
    for j, r in enumerate(rigs):
        seq = bank_sequence(lib, int(n15 * 25 / 15) + 2, seed + 7 * j)
        s = r['info']; pose = 0.45 if r['main'] else 0.7
        out = []
        for i in range(n15):
            k = seq[int(round(i * 25 / 15))]
            w = k - math.floor(k); k0 = int(math.floor(k)); k1 = min(k0 + 1, len(E) - 1)
            lerp = lambda X: X[k0] * (1 - w) + X[k1] * w
            dp = (lerp(PYR) - PYRm) * pose
            R = P.get_rotation_matrix(s['pitch'] + float(dp[0]), s['yaw'] + float(dp[1]), s['roll'] + float(dp[2]))
            delta = s['exp'] + torch.from_numpy(lerp(E) - Em).float()[None]
            if r['main'] or not talk_bg:
                delta[:, LIP, :] = s['exp'][:, LIP, :]          # mouth stays as drawn
            scale = s['scale'] * float(lerp(SC) / SCm)
            t = s['t'] + pose * torch.from_numpy(lerp(Tt) - Tm).float()[None]
            t[..., 2] = 0
            x_d = Wr.stitching(r['x_s'], scale * (s['kp'] @ R + delta) + t)
            with torch.no_grad(), torch.autocast('cpu', dtype=torch.bfloat16):
                o = Wr.spade_generator(feature=Wr.warping_module(r['f_s'], kp_source=r['x_s'], kp_driving=x_d)['out'])
            out.append(Wr.parse_output(o.float())[0])
        crops.append(np.stack(out))
        log(f'  face {j + 1}/{len(rigs)} done')
    return dict(crops=np.stack(crops), M=np.stack([r['ci']['M_c2o'] for r in rigs]),
                masks=np.stack([r['mask'] for r in rigs]).astype(np.float16),
                src=np.stack([r['ci']['img_crop'] for r in rigs]), boxes=np.array([r['bbox'] for r in rigs]))


def composite(base, n, R, detail=True):
    """rig data -> n frames at 30 fps (15-fps renders crossfaded), with the still's detail put back"""
    from src.utils.crop import paste_back
    crops = R['crops']
    if detail:
        crops = np.stack([[detail_transfer(c, R['src'][j]) for c in crops[j]] for j in range(len(crops))])
    frames = []
    for i in range(n):
        a = i / 2.0; i0 = int(a); wgt = a - i0
        fr = base
        for j in range(len(crops)):
            out = crops[j]
            c = out[min(i0, len(out) - 1)].astype(np.float32) * (1 - wgt) + out[min(i0 + 1, len(out) - 1)].astype(np.float32) * wgt
            fr = paste_back(c.astype(np.uint8), R['M'][j], fr, R['masks'][j].astype(np.float32))
        frames.append(fr)
    return frames


def detail_transfer(lp, src):
    """LivePortrait redraws the face from a 256-px feature volume, so it comes out soft (TOPIQ 0.54 -> 0.48 on the
    subway shot). Keep its motion (low frequencies: head turn, blink) and put back the still's own fine detail,
    warped onto the new pose with optical flow. Where the warp disagrees (eyelids closing) LP's own pixels stay."""
    a = cv2.cvtColor(lp, cv2.COLOR_RGB2GRAY); b = cv2.cvtColor(src, cv2.COLOR_RGB2GRAY)
    fl = cv2.calcOpticalFlowFarneback(a, b, None, 0.5, 4, 21, 3, 5, 1.2, 0)
    h, w = a.shape
    xs, ys = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    ws = cv2.remap(src, xs + fl[..., 0], ys + fl[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    c = lp.astype(np.float32)
    bl = lambda x: cv2.GaussianBlur(x, (0, 0), 2.2)
    err = np.abs(bl(ws) - bl(c)).mean(2, keepdims=True)
    wgt = np.exp(-err / 10.0)
    out = bl(c) + wgt * (ws - bl(ws)) + (1 - wgt) * (c - bl(c))
    return np.clip(out, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ 2. depth
def depth_map(rgb):
    import torch
    from transformers import pipeline
    from PIL import Image
    p = pipeline('depth-estimation', model='depth-anything/Depth-Anything-V2-Small-hf', device='cpu')
    d = p(Image.fromarray(rgb))['predicted_depth'].float().numpy()
    d = cv2.resize(d, (rgb.shape[1], rgb.shape[0]), interpolation=cv2.INTER_CUBIC)
    lo, hi = np.percentile(d, 1), np.percentile(d, 99)
    d = np.clip((d - lo) / (hi - lo + 1e-6), 0, 1)                   # 1 = near
    return cv2.GaussianBlur(d, (0, 0), 6).astype(np.float32)          # soft edges = no tearing


# ------------------------------------------------------------------ 3. camera + body warp
def cam_state(kind, t, dur, amt):
    """-> zoom, dolly (extra zoom for near things), shift x/y px (at depth 1), roll deg, breath gain"""
    u = smooth(t / dur)
    z, dol, sx, sy, roll = 1.0, 0.0, 0.0, 0.0, 0.0
    if kind == 'push':
        z, dol = 1.0 + 0.05 * amt * u, 0.06 * amt * u
    elif kind == 'pull':
        z, dol = 1.05 - 0.05 * amt * u, 0.06 * amt * (1 - u)
    elif kind in ('pan-l', 'pan-r'):
        sx = (1 if kind == 'pan-l' else -1) * 46 * amt * (u - 0.5); z = 1.03
    elif kind == 'rise':
        sy = 40 * amt * (u - 0.5); z = 1.03; dol = 0.03 * amt * u
    elif kind == 'orbit':
        sx = 40 * amt * math.sin(math.pi * (u - 0.5)); z = 1.02 + 0.03 * amt * u; dol = 0.03 * amt * u
    elif kind == 'walk':             # camera tracks backwards in front of someone walking at it
        step = 2.0 * t               # 2 steps a second
        sy = 7 * amt * abs(math.sin(math.pi * step)) - 3.5 * amt
        sx = 3 * amt * math.sin(math.pi * step / 2)
        roll = 0.35 * amt * math.sin(math.pi * step / 2)
        z, dol = 1.0 + 0.02 * u, 0.07 * amt * u
    elif kind == 'rumble':           # subway car: low shake + sway on curves
        sx = 2.5 * amt * vnoise(t, 1, 9) + 7 * amt * math.sin(2 * math.pi * 0.35 * t)
        sy = 2.0 * amt * vnoise(t, 2, 11)
        roll = 0.25 * amt * math.sin(2 * math.pi * 0.35 * t + 1)
        z, dol = 1.02 + 0.02 * u, 0.025 * amt * u
    # handheld micro drift on every camera (a locked-off CG camera reads as a still)
    sx += 1.6 * vnoise(t, 5, 0.7); sy += 1.3 * vnoise(t, 6, 0.6); roll += 0.08 * vnoise(t, 7, 0.5)
    return z, dol, sx, sy, roll


def build_warp(depth, focus, t, dur, args, body_box, impulses):
    h, w = depth.shape
    z, dol, sx, sy, roll = cam_state(args.cam, t, dur, args.amt)
    # impacts: punch zoom + decaying shake
    for kind, t0 in impulses:
        dt = t - t0
        if dt < 0:
            continue
        if kind == 'punch':
            z *= 1.0 + 0.07 * math.exp(-dt * 7) * min(1, dt * 30)
        if kind == 'shake':
            e = math.exp(-dt * 6)
            sx += 14 * e * math.sin(dt * 55); sy += 10 * e * math.sin(dt * 47 + 1)
    cx, cy = w / 2, h / 2
    xs, ys = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    # output coords -> centred, undo roll
    X, Y = xs - W / 2, ys - H / 2
    c, s = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    X, Y = c * X + s * Y, -s * X + c * Y
    # fixed-point: depth at the sample point
    X, Y = X.astype(np.float32), Y.astype(np.float32)
    mx, my = (cx + X / z).astype(np.float32), (cy + Y / z).astype(np.float32)
    for _ in range(2):
        d = cv2.remap(depth, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        p = d - focus
        ze = z * (1 + dol * p)
        mx = (cx + X / ze - sx * p * 1.0 - sx * 0.15).astype(np.float32)
        my = (cy + Y / ze - sy * p * 1.0 - sy * 0.15).astype(np.float32)
    # breathing + sway on the main body (near layer under the main face)
    if body_box is not None and args.breath > 0:
        x0, y0, x1, y1 = body_box
        near = np.clip((d - (focus - 0.12)) / 0.12, 0, 1)
        fx = np.clip(1 - np.abs((mx - (x0 + x1) / 2) / ((x1 - x0) * 1.6)), 0, 1)
        top, bot = y0, min(h, y1 + (y1 - y0) * 3.0)
        fy = np.clip((my - top) / max(1, bot - top), 0, 1) * (my < bot)
        b = args.breath * (0.5 - 0.5 * math.cos(2 * math.pi * t / 3.6))           # ~17 breaths/min
        sw = args.breath * 0.6 * math.sin(2 * math.pi * t / 5.1)
        m = near * fx
        my = my + m * (1 - fy) * 4.0 * b * (bot - top) / 400          # shoulders rise, waist anchored
        mx = mx + m * (1 - fy) * 2.5 * sw
    return mx.astype(np.float32), my.astype(np.float32)


# ------------------------------------------------------------------ 4. fx
class FX:
    def __init__(self, specs, base, dur, seed=3):
        self.items, self.rng = [], np.random.default_rng(seed)
        h, w = base.shape[:2]
        for sp in specs:
            k, v = sp.split(':', 1)
            a = [float(x) for x in v.split(',')]
            if k in ('glow', 'flicker'):
                x, y, r = a[0] * w, a[1] * h, a[2] * w
                g = np.exp(-(((np.arange(w)[None] - x) ** 2 + (np.arange(h)[:, None] - y) ** 2) / (2 * r * r)))
                self.items.append((k, g.astype(np.float32)[..., None], self.rng.integers(1e6)))
            elif k == 'twinkle':
                x0, y0, bw, bh = int(a[0] * w), int(a[1] * h), int(a[2] * w), int(a[3] * h)
                hsv = cv2.cvtColor(base, cv2.COLOR_RGB2HSV)[..., 2]
                m = np.zeros((h, w), np.uint8); roi = hsv[y0:y0 + bh, x0:x0 + bw]
                m[y0:y0 + bh, x0:x0 + bw] = (roi > np.percentile(roi, 96)).astype(np.uint8)
                nlab, lab = cv2.connectedComponents(m)
                phase = self.rng.uniform(0, 2 * np.pi, nlab).astype(np.float32)
                speed = self.rng.uniform(1.5, 4.5, nlab).astype(np.float32)
                self.items.append((k, (lab, phase, speed, cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2)[..., None]), 0))
            elif k == 'steam':
                self.items.append((k, (a[0] * w, a[1] * h, self.rng.uniform(0, 1, (40, 3))), 0))
            elif k == 'zzz':
                self.items.append((k, (a[0] * w, a[1] * h), 0))

    def apply(self, fr, t):
        f = fr.astype(np.float32)
        for k, d, sd in self.items:
            if k == 'glow':
                f = f * (1 + d * (0.10 * math.sin(2 * math.pi * 0.9 * t) + 0.06 * vnoise(t, sd, 6)))
            elif k == 'flicker':
                f = f * (1 + d * (0.16 * vnoise(t, sd, 14) + 0.05))
            elif k == 'twinkle':
                lab, ph, sp, m = d
                a = 0.5 + 0.5 * np.sin(ph[lab] + sp[lab] * t * 2 * np.pi)
                f = f * (1 + m * (0.55 * a[..., None] - 0.25))
            elif k == 'steam':
                x, y, P = d
                layer = np.zeros(f.shape[:2], np.float32)
                for px, py, ph in P:
                    life = (t * 0.45 + ph) % 1.0
                    yy = y - life * 260; xx = x + (px - 0.5) * 30 + 22 * math.sin(life * 6 + py * 6)
                    cv2.circle(layer, (int(xx), int(yy)), int(10 + 40 * life), float(0.20 * math.sin(math.pi * life)), -1)
                layer = cv2.GaussianBlur(layer, (0, 0), 16)[..., None]
                f = f * (1 - layer) + 235 * layer
            elif k == 'zzz':
                x, y = d
                for j in range(3):
                    life = (t * 0.5 + j / 3) % 1.0
                    a = math.sin(math.pi * life)
                    sz = 1.2 + 1.8 * life
                    org = (int(x + 60 * life + 18 * math.sin(life * 7)), int(y - 230 * life))
                    ov = f.copy()
                    cv2.putText(ov, 'z', org, cv2.FONT_HERSHEY_DUPLEX, sz, (255, 255, 255), max(2, int(sz * 3)), cv2.LINE_AA)
                    f = f * (1 - 0.85 * a) + ov * 0.85 * a
        return np.clip(f, 0, 255)


def finish(f, t, vig, grain):
    if grain > 0:
        f = f + np.random.default_rng(int(t * 1000)).normal(0, grain, f.shape[:2]).astype(np.float32)[..., None]
    return np.clip(f * vig, 0, 255).astype(np.uint8)


def cached_faces(a, base, n):
    """face pass is the slow part (~1.6 s per face per 15-fps frame): cache the raw renders, composite every run"""
    import hashlib, json
    key = hashlib.sha1(base.tobytes()[::997] + json.dumps([n, a.faces, a.seed, a.talk_bg, 4]).encode()).hexdigest()[:16]
    cdir = os.path.expanduser('~/.cache/animate'); os.makedirs(cdir, exist_ok=True)
    f = os.path.join(cdir, key + '.npz')
    if os.path.exists(f):
        print('faces: cached'); R = dict(np.load(f))
    else:
        R = animate_faces(base, n, a.faces, seed=a.seed, talk_bg=a.talk_bg)
        if R is None:
            return None, []
        np.savez(f, **R)
    if 'crops' not in R:
        return None, []
    return composite(base, n, R, detail=a.detail), R['boxes'].tolist()


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('img'); ap.add_argument('out')
    ap.add_argument('--dur', type=float, default=2.5)
    ap.add_argument('--fps', type=int, default=30)
    ap.add_argument('--cam', default='push'); ap.add_argument('--amt', type=float, default=1.0)
    ap.add_argument('--faces', default='all'); ap.add_argument('--talk-bg', action='store_true')
    ap.add_argument('--breath', type=float, default=1.0)
    ap.add_argument('--fx', default='', help='space-separated fx specs')
    ap.add_argument('--seed', type=int, default=11)
    ap.add_argument('--detail', type=int, default=1)
    ap.add_argument('--grain', type=float, default=0.0); ap.add_argument('--vig', type=float, default=0.0)
    a = ap.parse_args()
    global FPS
    FPS = a.fps
    t0 = time.time()
    import torch
    torch.set_num_threads(os.cpu_count() or 4)
    src = cv2.cvtColor(cv2.imread(a.img), cv2.COLOR_BGR2RGB)
    base = cover(src, int(W * OVER), int(H * OVER))
    n = int(round(a.dur * FPS))
    frames, boxes = cached_faces(a, base, n)
    t1 = time.time()
    depth = depth_map(base)
    if boxes:
        x0, y0, x1, y1 = [int(v) for v in boxes[0]]
        focus = float(np.median(depth[y0:y1, x0:x1]))
        body = boxes[0]
    else:
        focus, body = float(np.percentile(depth, 70)), None
    impulses = []
    fx_specs = []
    for sp in a.fx.split():
        if sp.startswith(('punch:', 'shake:')):
            k, v = sp.split(':'); impulses.append((k, float(v)))
        elif sp:
            fx_specs.append(sp)
    fx = FX(fx_specs, base, a.dur)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    vig = (1 - a.vig * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.4)[..., None]
    tmp = a.out + '.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '16', '-preset', 'slow',
                          '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
    for i in range(n):
        t = i / FPS
        fr = frames[i] if frames else base
        fr = fx.apply(fr, t)
        mx, my = build_warp(depth, focus, t, a.dur, a, body, impulses)
        o = cv2.remap(fr, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        p.stdin.write(finish(o, t, vig, a.grain).tobytes())
    p.stdin.close(); p.wait()
    os.replace(tmp, a.out)
    print(f'{a.out}: {n} frames, faces {len(boxes)} in {t1 - t0:.0f}s, total {time.time() - t0:.0f}s')


if __name__ == '__main__':
    main()

#@@ FILE copygate.py
#!/usr/bin/env python3
"""Copy Gate: scores post text BEFORE scheduling. Catches the text fails that hit the gate most (Nov 27-28):
  F2  no mnaprep.com in the post text, no first comment on IG/FB/YT, Pinterest link not mnaprep.com
  A2  unsourced crowd claims ("almost everyone says", "most people", "real interview question")
  A4  the AI label, no gray area (Bekir, Dec 31, 2026): every video post says "ai": true or false and "aiLabel" matches it.
      AI voice, AI picture or AI clip = true, always. Silent code-drawn graphics or a screen recording = false.
  N1  a general finance or trading post on Instagram (@mnaprep = M&A Prep topics only; Facebook takes everything)
  B2  hook score 0-5 on the first line / slide-1 headline (number, conflict, curiosity, short, no slow opener)
  H1  CAROUSEL HOOK GATE (Bekir, Dec 22, 2026: "they don't have any hooks. They just say your resume is 2 pages long"):
      for every carousel/slide post (format "carousel" or a "slide1" field), slide 1 text AND caption line 1 must be
      a question, conflict or curiosity aimed at the viewer, <= 10 words, never a flat statement.
      Scored 5/5 or nothing renders (slide1_score); ranked lists have their own 5 points, see there.
      Fail: "Your resume is 2 pages long."  Pass: "Is your resume too long?", "Want your resume to look like this?"
Input: JSON file, one post or a list:
  {"platform":"tiktok|instagram|facebook|youtube|pinterest","text":"...","hook":"slide 1 / cold-open text",
   "firstComment":"...","link":"...","ai":true,"aiLabel":true,"source":"P&Q Sept 2026","mna_prep":true}
Usage: python3 social/studio/copygate.py posts.json   (exit 1 if any post fails)
       python3 social/studio/copygate.py --carousel spec.json   (render.js / tabledeck spec: slide 1 + caption of every deck)
       python3 social/studio/copygate.py --list spec.json       (listpost.js spec: ranked list photo post, the only carousel without an H1 hook)
       python3 social/studio/copygate.py --hook "Is your resume too long?"   (one line)"""
import sys, re, json

SLOW = re.compile(r"^(meet|remember|hey|so[, ]|today|in this video|let'?s talk|welcome|did you know that)", re.I)
CROWD = re.compile(r"\b(almost everyone|everyone (says|gets|thinks)|most people|nobody knows|90% of|99% of|"
                   r"real interview question|bankers (always|never)|recruiters (love|hate))\b", re.I)
CONFLICT = re.compile(r"\b(wrong|trap|mistake|never|stop|lie|myth|vs\.?|beat|lost|crash|why|secret|actually|guess)\b", re.I)

def hook_score(h):
    h = (h or '').strip().split('\n')[0]
    words = h.split()
    s = []
    if re.search(r'\d|\$', h): s.append('number')
    if CONFLICT.search(h): s.append('conflict')
    if '?' in h or re.search(r'\b(guess|which|can you|would you)\b', h, re.I): s.append('curiosity')
    if 0 < len(words) <= 10: s.append('short')
    if h and not SLOW.match(h): s.append('fast open')
    return len(s), s

# ---- H1 carousel hook gate -------------------------------------------------------------------------------
VIEWER = re.compile(r"\b(you|your|you'?re|you'?d|you'?ve|yours|yourself|u|ur)\b", re.I)
IMPERATIVE = re.compile(r"^[\"'“]?(guess|spot|pick|name|find|fix|stop|try|test|swipe|rate|compare|which|want|can|could|would|do|does|did|is|are|was|has|have|still|ever)\b", re.I)
QSTART = re.compile(r"^[\"'“]?(do|does|did|is|are|was|has|have|can|could|would|will|want|still|ever|which|what|who|how|why|where|when)\b", re.I)
TRIGGER = re.compile(r"\b(wrong|trap|mistake|never|stop|lie|myth|vs\.?|beat|lost|crash|why|secret|actually|guess|which|"
                     r"kill\w*|ruin\w*|reject\w*|ding\w*|fail\w*|red flags?|green flags?|too (long|short|much|late)|not good enough|"
                     r"criticiz\w*|worse|costs? you|losing|looks? like this|like this|nobody|before you)\b", re.I)

def strip_html(h):
    h = h or ''
    m = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S | re.I) or re.search(r'<h2[^>]*>(.*?)</h2>', h, re.S | re.I)
    if m: h = m.group(1)
    else: h = re.sub(r'<div class="kicker">.*?</div>', ' ', h, flags=re.S)
    h = re.sub(r'<[^>]+>', ' ', h).replace('&amp;', '&').replace('&nbsp;', ' ')
    return re.sub(r'\s+', ' ', h).strip()

def slide1_score(h, spec=None):
    """Slide 1 of any carousel, scored out of 5. Under 5/5 nothing renders. -> (points, what is missing)
    Not the B2 score above: B2 wants a number AND a conflict, so Bekir's own "Is your resume too long?" gets 3/5 there.
      normal carousel (H1 rules):  has text, <= 10 words, no slow opener, question or conflict, aimed at the viewer
      ranked list (spec format "list"):  ALL CAPS, <= 8 words, no slow opener, says what is ranked, no site name or pitch
        Bekir's approved covers and our 112K / 92K / 22K posts are plain ALL CAPS titles, so a list never needs a question."""
    h = strip_html(h) if '<' in (h or '') else (h or '').strip().split('\n')[0].strip()
    if spec and spec.get('format') == 'list':
        n = len(h.split())
        t = [(bool(h) and h == h.upper(), 'cover title must be ALL CAPS'),
             (0 < n <= 8 or bool(n and spec.get('askedHook')), f'cover title is {n} words (max 8)'),          # askedHook = Bekir typed this exact title himself
             (bool(h) and not SLOW.match(h), 'slow opener'),
             (bool(LISTY.search(h)), 'cover title must say what is ranked (BEST, TOP 50, HARDEST, HIGHEST PAID, PATH...)'),
             (bool(h) and not PITCH.search(h), 'cover title has a site name or a pitch')]
    else:
        core = re.sub(r'[^\w\s?\'’“”"$%&/-]', ' ', h)          # emoji off
        n = len([w for w in core.split() if re.search(r'\w', w)])
        bare = re.sub(r'["“][^"”]*["”]', ' ', h)                 # a quoted question ("Why IB?") is not the hook's question
        q = '?' in bare or ('?' in h and bool(QSTART.match(h)))
        aimed = bool(VIEWER.search(bare) or IMPERATIVE.match(bare))
        t = [(n > 0, 'empty hook'), (n <= 10, f'{n} words (max 10)'), (n > 0 and not SLOW.match(h), 'slow opener'),
             (q or (aimed and bool(TRIGGER.search(bare))), 'flat statement: ask the viewer a question ("Is your resume too long?") or add conflict/curiosity aimed at them'),
             (q or aimed, 'not aimed at the viewer (use you/your or a question)')]
    return sum(ok for ok, _ in t), [m for ok, m in t if not ok]

def carousel_hook(h):
    """True/False + reasons. Slide 1 or caption line 1 of a carousel: question / conflict / curiosity aimed at the viewer."""
    pts, why = slide1_score(h)
    return pts == 5, why

def gate_spec(spec):
    """render.js / tabledeck / list-of-posts spec -> list of (where, text, ok, why)."""
    out = []
    decks = spec.get('decks') if isinstance(spec, dict) and 'decks' in spec else None
    items = list(decks.items()) if decks else ([(spec.get('key', 'deck'), spec)] if isinstance(spec, dict) else [(d.get('key', f'#{i}'), d) for i, d in enumerate(spec, 1)])
    for key, d in items:
        s1 = (d.get('slides') or [None])[0] if d.get('slides') else (d.get('hook') or d.get('slide1') or d.get('question'))
        ok, why = carousel_hook(s1); out.append((f'{key} slide 1', strip_html(s1) if s1 and '<' in s1 else s1, ok, why))
        if d.get('caption'):
            ok, why = carousel_hook(d['caption']); out.append((f'{key} caption line 1', d['caption'].split('\n')[0], ok, why))
    return out

# ---- LIST gate (Dec 27, 2026, social/godsquad/VIRAL.md) ---------------------------------------------------
# Our biggest TikToks (112K, 92K, 48K, 42K, 32K views) opened on a plain ALL-CAPS list title, not a question. Only real ranked
# lists get this lane: 8+ rows, a source link, no pitch in the caption. Every other carousel still needs an H1 hook.
PITCH = re.compile(r"mnaprep|m&a prep|https?://|link in bio|comment prep|free to start|\.com\b", re.I)
LISTY = re.compile(r"\b(best|top|hardest|harder|easiest|biggest|highest|lowest|cheapest|richest|most|least|ranked|path|paid)\b", re.I)

def list_gate(d):
    why = []; h = strip_html(d.get('hook') or ''); cap = (d.get('caption') or '').strip()
    if d.get('format') != 'list': why.append('spec needs "format":"list"')
    why += slide1_score(h, d)[1]
    school = d.get('layout') == 'school'  # one post per school, 25 to 1 (Bekir, Dec 28, 2026): one row, but its rank, place on every stat and the full field must be in the spec
    if school and not (d.get('school') and len(d.get('axes') or []) >= 8 and d.get('of', 0) >= 20): why.append('a school post needs school, 8+ axes and "of" (how many schools it is placed against)')
    need = 1 if school else 5 if d.get('askedTop5') else 8  # askedTop5 = Bekir asked for a top 5 by name
    if len(d.get('rows') or []) < need: why.append(f'a list needs {need}+ rows: people look for their own school or firm')
    ours = any(re.search(r'M&A Prep|mnaprep', str(r.get('name')), re.I) for r in d.get('rows') or [])
    if ours and not (d.get('ownBrand') and d.get('handle') == '@mnaprep'): why.append('M&A Prep is on the list: sign it "handle":"@mnaprep" and set ownBrand (TikTok promo label on), so viewers know who made it')
    if not re.search(r'https?://', d.get('source') or ''): why.append('source needs a link')
    if not d.get('sourceLine'): why.append('sourceLine (printed on the list) is missing')
    if not cap: why.append('caption missing')
    line = 'Look up your school: mnaprep.com/schools'  # the one allowed site line, school posts only, while the VIRAL.md test runs (Jan 2, 2027)
    if d.get('siteLine') is True: cap = cap.replace(line, '', 1)
    if re.search(r'mnaprep|link in bio|https?://|free to start|comment prep', cap, re.I): why.append('caption has a link or a pitch: the winners had none')
    tags = len(re.findall(r'#\w+', cap))
    if cap and not 3 <= tags <= 5: why.append(f'{tags} hashtags (use 3-5)')
    if len(re.sub(r'#\w+', '', cap)) > 220: why.append('caption over 220 characters before hashtags')
    for r in d.get('rows') or []:
        if re.search(r'\best\.|\b(elite|very strong|strong placement|solid placement|estimated?)\b', ' '.join(map(str, r.get('cells') or [])), re.I):
            why.append(f'"{r.get("name")}" has filler or an estimate in a cell: only real sourced numbers'); break
    return not why, why

# ---- N1 networks (Bekir, Dec 31, 2026) ----------------------------------------------------------------------
# Instagram (@mnaprep) = only posts that tie to M&A Prep. TikTok = both kinds. Facebook = "just literally post everything".
NETS = ('tiktok', 'instagram', 'facebook')
MARKET = re.compile(r"\b(stock charts?|chart (terms?|patterns?|reading)|candle(s|sticks?)?|support and resistance|day ?trad(e|er|ers|ing)|"
                    r"swing trading|technical analysis|penny stocks?|options trading|crypto|bitcoin|forex|stock market|stock picks?|"
                    r"stocks to (buy|watch)|dividend stocks?|index funds?|budgeting|credit cards?|credit score)\b", re.I)
CAREER = re.compile(r"\b(interviews?|superday|analysts?|associates?|intern(s|ships?)?|bankers?|investment banking|private equity|careers?|jobs?|"
                    r"salary|salaries|base pay|get paid|recruit(ing|ers?)|resumes?|majors?|schools?|colleges?|universit(y|ies)|excel|"
                    r"valuation|dcf|lbo|m&a|mergers?|acquisitions?|buyouts?)\b", re.I)

def networks(topic, mna_prep=None):
    """Which networks a post goes to. mna_prep = the spec's own "mna_prep": true/false and always wins.
    Without it, `topic` (title or hook, NOT the caption's site line) decides: general market talk with no career or
    interview tie stays off Instagram."""
    ig = mna_prep if isinstance(mna_prep, bool) else not (MARKET.search(topic or '') and not CAREER.search(topic or ''))
    return tuple(n for n in NETS if n != 'instagram' or ig)

# ---- A4 AI label (Bekir, Dec 31, 2026: "make sure all videos are either tagged as AI generated or not") ------------
PHOTO = ('carousel', 'slides', 'slide', 'list', 'photo', 'image', 'pin')

def ai_label(p):
    """Every video says yes or no. 8 TikToks from Nov 11 to Dec 3 had an AI voice and no label because nothing asked."""
    ai, lab = p.get('ai'), p.get('aiLabel')
    photo = (p.get('format') or '').lower() in PHOTO or bool(p.get('slide1')) or p.get('platform', '').lower() == 'pinterest'
    if not isinstance(ai, bool):
        return [] if photo and not ai else ['A4 say if AI made it: "ai": true (AI voice, picture or clip) or false (silent code-drawn graphics, screen recording)']
    if not ai and p.get('aiVoice'): return ['A4 an AI voice is AI content: set "ai": true and turn the label on']
    if ai and lab is not True: return ['A4 AI content but no AI label']
    if not ai and lab: return ['A4 AI label is on but "ai" is false: make them match the truth']
    return []

def check(p):
    plat = p.get('platform', '').lower(); text = p.get('text', '') or ''; fails, warns = [], []
    if plat == 'pinterest':
        if 'mnaprep.com' not in (p.get('link') or ''): fails.append('F2 pin link is not mnaprep.com')
    else:
        tail = '\n'.join(text.strip().split('\n')[-3:])
        if 'mnaprep.com' not in tail.lower(): fails.append('F2 mnaprep.com missing from last 3 lines of post text')
        if plat in ('instagram', 'facebook', 'youtube') and 'mnaprep.com' not in (p.get('firstComment') or '').lower():
            fails.append('F2 first comment with mnaprep.com missing')
    if plat == 'instagram' and 'instagram' not in networks(p.get('hook') or text.split('\n')[0], p.get('mna_prep')):
        fails.append('N1 general finance post on Instagram: @mnaprep takes only posts that tie to M&A Prep. Post it on TikTok and Facebook')
    blob = ' '.join([text, p.get('hook', '') or ''])
    m = CROWD.search(blob)
    if m and not p.get('source'): fails.append(f'A2 unsourced crowd claim "{m.group(0)}": cut it or add a source')
    fails += ai_label(p)
    sc, why = hook_score(p.get('hook') or text)
    if sc < 3: fails.append(f'B2 hook {sc}/5 ({", ".join(why) or "nothing"}): add a number or conflict, cut to <=10 words')
    elif sc < 4: warns.append(f'B2 hook {sc}/5 ({", ".join(why)}): good, could be sharper')
    if (p.get('format') or '').lower() in ('carousel', 'slides', 'slide') or p.get('slide1'):
        for label, t in (('slide 1', p.get('slide1') or p.get('hook')), ('caption line 1', text)):
            ok, why = carousel_hook(t)
            if not ok: fails.append(f'H1 carousel {label} is not a hook ({"; ".join(why)}): {(t or "")[:60]!r}')
    if plat == 'tiktok' and len(text) > 2200: fails.append('F1 TikTok text over 2,200 chars')
    return sc, fails, warns

def main(a):
    if not a: print(__doc__); return 2
    if a[0] == '--hook':
        ok, why = carousel_hook(' '.join(a[1:])); print(('PASS' if ok else 'FAIL') + '  ' + '; '.join(why)); return 0 if ok else 1
    if a[0] == '--list':
        spec = json.load(open(a[1], encoding='utf-8')); ok, why = list_gate(spec)
        topic = ' '.join(str(spec.get(k) or '') for k in ('hook', 'title', 'subtitle')).replace('<em>', '').replace('</em>', '')
        print(f"SLIDE 1 HOOK: {slide1_score(spec.get('hook'), spec)[0]}/5")
        print('NETWORKS: ' + ', '.join(networks(topic, spec.get('mna_prep')))); print('LIST GATE: ' + ('PASS' if ok else 'FAIL -> ' + '; '.join(why))); return 0 if ok else 1
    if a[0] == '--carousel':
        rows = gate_spec(json.load(open(a[1]))); bad = 0
        for where, t, ok, why in rows:
            bad += not ok; print(f"{'PASS' if ok else 'FAIL'}  {where:28} {slide1_score(t)[0]}/5 {(t or '')[:60]!r}" + ('' if ok else '  -> ' + '; '.join(why)))
        print('CAROUSEL HOOK GATE: ' + ('ALL PASS' if not bad else f'{bad} FAIL -> rewrite slide 1 / caption line 1 as a hook'))
        return 1 if bad else 0
    d = json.load(open(a[0])); posts = d if isinstance(d, list) else [d]; bad = 0
    for i, p in enumerate(posts, 1):
        sc, fails, warns = check(p); bad += bool(fails)
        print(f"{'PASS' if not fails else 'FAIL'}  #{i} {p.get('platform','?'):9} hook {sc}/5  {(p.get('hook') or p.get('text',''))[:50]!r}")
        for x in fails: print('   FAIL', x)
        for x in warns: print('   WARN', x)
    print('COPY GATE: ' + ('ALL PASS' if not bad else f'{bad} post(s) FAIL -> fix before scheduling'))
    return 1 if bad else 0

if __name__ == '__main__': sys.exit(main(sys.argv[1:]))

#@@ FILE director.py
#!/usr/bin/env python3
"""director: shot list in, flawless shots out. The algorithm Bekir asked for on Dec 10 ("code out an algorithm that
makes our videos better than anyone elses ... no flaws ... pixar style").

  python3 social/studio/director.py <project>/shots.json [--only s05]

For every shot (each heavy step its own process; 15 GB box):
  1. STILLS   candidates = FLUX (img2img from an owned paid still, or from scratch) at several strengths/seeds
              -> jake_face.py   only Jake's face redrawn on-model, lit like the scene
              -> flawcheck.py --fix   fake signage found by Florence-2 OCR and painted out; faces that came out
                                      photoreal next to cartoon Jake = reject
              HARD GATES: no text left, <=30% photoreal faces, Jake id >= 0.78 (if Jake is in the shot)
              -> shotscore.py ranks survivors (aesthetic + scene match + Jake id + dupes)
              no survivor -> 2 more seeds; still nothing -> stop and report (never ship a flawed still)
  2. MOTION   ltx: a generated take. FastWan 2.2 5B first (motion/: real walking, running, reaching), then LTX 2B,
                   then the rig. Each take -> shotscore --video -> passes(): Jake on model, eyes, blobs, and warp
                   judged against how much the shot really moves; fail -> next seed, then next animator
                   "engine": "wan"|"ltx" picks one; an "end" picture needs LTX
              rig: animate.py (faces alive + depth camera; nothing can morph). Used for holds and close-ups.
  3. FINISH   polish.py: Real-ESRGAN x4 -> 1080x1920, 24 fps, exact frame count
Writes <project>/shots/<id>/{still.png, take.mp4, final.mp4, report.json} and a review sheet per shot.

shots.json: {"shots": [{"id","kind":"ltx|rig","frames":N,"jake":true,"prompt","init","strengths":[..],
              "motion","cam":"push","fx":"","engine":""}...]}   (kind "ltx" = any generated take; old name kept)
"""
import argparse, re, glob, json, math, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PY = os.path.expanduser('~/.venvs/jv/bin/python')
JV = os.path.expanduser('~/.cache/talk/JoyVASA')
LTX_MAX = 97   # frames (~4 s); longer takes are stretched in finish()
TAIL = 4       # spare frames every take carries past the cut
SEEDS = {'wan': [7, 21], 'ltx': [7, 21, 42]}
SAME, SAME_SURE, KEEPS = 0.885, 0.91, 0.80     # shotscore `same`: strangers 0.85-0.87, Jake 0.90-0.97; `keeps`: 0.91+
JAKE_STILL, JAKE_TAKE = 0.86, 0.84   # vs canonical refs: owned stills 0.96+, student set 0.82-0.90, off-model 0.78-0.84


def sh(args, log, cwd=None):
    with open(log, 'a') as f:
        f.write('\n$ ' + ' '.join(map(str, args)) + '\n'); f.flush()
        r = subprocess.run([str(a) for a in args], stdout=subprocess.PIPE, stderr=f, stdin=subprocess.DEVNULL,
                           cwd=cwd, text=True)
        f.write(r.stdout)
    return r


def last_json(text):
    for line in reversed((text or '').strip().splitlines()):
        line = line.strip()
        if line.startswith('BEST '):
            line = line[5:]
        if line.startswith('{'):
            try:
                return json.loads(line)
            except Exception:
                pass
    return {}


def make_still(sh_, d, log, rep):
    out = os.path.join(d, 'still.png')
    if os.path.exists(out):
        return out
    if sh_.get('direct'):
        # an owned, already-approved still (the paid NYC set Bekir liked): no regeneration = no new flaws.
        # Optional crop = a real close-up from the 2752-px original (no upscaling needed at 1080 wide).
        from PIL import Image
        im = Image.open(sh_['direct']).convert('RGB')
        if sh_.get('init_crop'):
            x0, y0, x1, y1 = sh_['init_crop']
            im = im.crop((int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height)))
        W, H = 1080, 1920
        s_ = max(W / im.width, H / im.height)
        im = im.resize((round(im.width * s_), round(im.height * s_)), Image.LANCZOS)
        x, y = (im.width - W) // 2, (im.height - H) // 2
        raw = os.path.join(d, 'direct-raw.png'); fx = os.path.join(d, 'direct-fixed.png')
        im.crop((x, y, x + W, y + H)).save(raw)
        # owned stills carry signage too (01-alarm: a "...STER" poster): same OCR gate + inpaint as generated stills
        fr = last_json(sh([PY, f'{HERE}/flawcheck.py', raw, fx, '--fix'], log, cwd=JV).stdout)
        use = fx if fr.get('fixed') and os.path.exists(fx) else raw
        shutil.copy(use, out)
        rep['still_pick'] = {'direct': sh_['direct'], 'crop': sh_.get('init_crop'), 'text_left': fr.get('text'),
                             'fixed': use == fx}
        return out
    cand = os.path.join(d, 'cand'); os.makedirs(cand, exist_ok=True)
    strengths = sh_.get('strengths', [0.7, 0.8, 0.9])
    tries = [(s, k + 1) for k, s in enumerate(strengths)] + [(strengths[len(strengths) // 2], 10 + k) for k in range(2)]
    ok = []
    # one FLUX load for all first-round candidates (saves ~2.5 min each)
    many = ','.join(f"{os.path.join(cand, f'c{i}raw.png')}:{st}:{seed}" for i, (st, seed) in enumerate(tries[:len(strengths)])
                    if not os.path.exists(os.path.join(cand, f'c{i}raw.png')))
    if many:
        a = [PY, f'{HERE}/flux_stills.py', os.path.join(cand, 'x.png'), '--prompt', sh_['prompt'], '--many', many,
             '--jake', int(sh_.get('jake', True))]
        if sh_.get('init'):
            a += ['--init', sh_['init'], '--strength', strengths[0]]
            if sh_.get('init_crop'):
                a += ['--init-crop', ','.join(map(str, sh_['init_crop']))]
        sh(a, log)
    for i, (st, seed) in enumerate(tries):
        if i >= len(strengths) and ok:
            break                                    # extra seeds only if nothing passed
        raw, jf, fx = [os.path.join(cand, f'c{i}{x}.png') for x in ('raw', 'jake', '')]
        if not os.path.exists(raw):
            a = [PY, f'{HERE}/flux_stills.py', raw, '--prompt', sh_['prompt'], '--seed', seed, '--jake', int(sh_.get('jake', True))]
            if sh_.get('init'):
                a += ['--init', sh_['init'], '--strength', st]
                if sh_.get('init_crop'):
                    a += ['--init-crop', ','.join(map(str, sh_['init_crop']))]
            sh(a, log)
        if not os.path.exists(raw):
            continue
        src = raw
        r = {}
        if sh_.get('jake', True):
            if not os.path.exists(jf):
                r = last_json(sh([PY, f'{HERE}/jake_face.py', raw, jf, '--strength', 0.35], log, cwd=JV).stdout)
            src = jf if os.path.exists(jf) else raw
        if not os.path.exists(fx) or not os.path.exists(fx + '.json'):
            fr = last_json(sh([PY, f'{HERE}/flawcheck.py', src, fx, '--fix'], log, cwd=JV).stdout)
            json.dump(fr, open(fx + '.json', 'w'))
        fr = json.load(open(fx + '.json'))
        real_ratio = fr.get('real_faces', 0) / max(1, fr.get('faces', 0))
        gate = dict(cand=os.path.basename(fx), strength=st, seed=seed, text=fr.get('text'), real_ratio=round(real_ratio, 2),
                    jake_face=r, caption=fr.get('caption', '')[:160])
        gate['pass'] = (not fr.get('text')) and real_ratio <= 0.3
        rep.setdefault('stills', []).append(gate)
        if gate['pass'] and os.path.exists(fx):
            ok.append(fx)
    if not ok:
        return None
    sc = sh([PY, f'{HERE}/shotscore.py', '--prompt', sh_['prompt'], *ok], log, cwd=JV).stdout
    rows = [json.loads(l) for l in sc.splitlines() if l.startswith('{')]
    if sh_.get('jake', True):
        # Gate RELATIVE to the owned init still (Dec 11, Ep 3 s02): the face-id net scores an owned still with closed
        # eyes ~0.85, so img2img copies of it (same Jake, 0.840-0.848) failed the absolute 0.86 bar. A copy may lose at
        # most 0.02 vs its own source; the absolute bar still applies to stills drawn without an owned init.
        gate = JAKE_STILL
        if sh_.get('init'):
            src = sh([PY, f'{HERE}/shotscore.py', '--prompt', sh_['prompt'], sh_['init']], log, cwd=JV).stdout
            srow = [json.loads(l) for l in src.splitlines() if l.startswith('{')]
            if srow and srow[0].get('jake'):
                gate = min(JAKE_STILL, srow[0]['jake'] - 0.02); rep['still_gate'] = {'init_jake': srow[0]['jake'], 'gate': gate}
        good = [r for r in rows if r['jake'] >= gate]   # Dec 10: no fallback to off-model Jakes
        if not good:
            rep['still_scores'] = rows
            return None
    else:
        good = rows
    best = max(good, key=lambda r: r['score'])
    rep['still_scores'] = rows; rep['still_pick'] = best
    shutil.copy(os.path.join(cand, best['file']), out)
    return out


# Few-step video models paint the face they know best unless told otherwise (Dec 25, 2026: without this Jake turned into
# a stranger by frame 2; "big round red nose" turned him into a clown). Say what he looks like, in plain shapes.
JAKE_LOOK = ('The young man has a long oval face, a very large bulbous rounded nose with a soft pink tip, big ears that '
             'stick out, thick straight dark eyebrows, big round eyes with amber-brown irises, a few freckles and messy '
             'tousled dark-brown hair. ')


CAMERA = re.compile(r'(?:^|(?<=[.!?])\s+)[^.!?]*\bcamera\b[^.!?]*[.!?]?', re.I)
PUSH = re.compile(r'\b(push|dolly|dollies|zoom|move|moves|creep|creeps)\w*\b', re.I)


def hold_camera(motion):
    """(motion without its camera sentence, was a push-in asked for?). `echo` ties every frame to the still's layout, so
    a moving camera leaves a see-through copy of the still behind (Ep 10 Dec 27: double hair on the note shot). The
    model gets a locked camera; finish() does the push on the finished frames, where nothing can ghost."""
    said = ' '.join(CAMERA.findall(motion))
    return CAMERA.sub('', motion).strip().rstrip('.') + '. The camera holds still', bool(PUSH.search(said))


def wan_take(sh_, still, raw, need, seed, log):
    """FastWan 2.2 5B (motion/): real body movement, 0 credits. No end pin, so nothing to cut off at the end.
    `echo` makes every frame listen to the still a bit more: better likeness, same movement (Dec 25). `"light": "live"`
    is for shots where the light itself is the story (sunrise, a shadow falls); all others hold the still's light."""
    sh([PY, '-m', 'motion', still, raw, '--frames', need + TAIL, '--seeds', seed, '--echo', sh_.get('echo', 2),
        *(['--raw-color'] if sh_.get('light') == 'live' else []), '--prompt',
        f"3D animated film, soft cinematic lighting. "
        f"{JAKE_LOOK if sh_.get('jake', True) else ''}{sh_['prompt']}. {hold_camera(sh_['motion'])[0]}. Natural soft colors."], log, cwd=HERE)


def ltx_take(sh_, still, raw, need, seed, log):
    """LTX-Video 2B: gentler and closer to the still. Kept as the second choice, and for shots with an end picture."""
    # pinned takes snap back to the end keyframe in their last ~10 frames (Bekir, Dec 10: "lagged eyes??"):
    # render ~35% longer and keep only the first frames (polish --max), so the snap-back is cut off
    end = sh_.get('end', 'same')
    over = 1.35 if end else 1.0
    nf = min(int(math.ceil((need * over + 4 - 1) / 8.0)) * 8 + 1, LTX_MAX)   # 113-frame takes restarted the box twice
    # Dec 10 A/B (Ep 2 s01, same seed): the 1024-px refine pass = ~13 of ~20 min per take; after polish the
    # base-only take is only a bit softer. Refine kept for Jake shots (close scrutiny), skipped for the rest.
    jk = sh_.get('jake', True)
    sh([PY, f'{HERE}/ltx_i2v.py', still, raw, '--frames', nf, '--seed', seed, '--end', end,
        '--refine', sh_.get('refine', 1 if jk else 0),
        '--neg-extra', 'blue eyes, green eyes, changing eye color' if jk else '', '--prompt',
        f"Pixar 3D animated feature film shot, every character is a Pixar cartoon character. {sh_['prompt']}"
        f"{', Jake has warm amber-brown eyes' if jk else ''}. "
        f"{sh_['motion']}. Smooth natural motion, consistent character, cinematic."], log)


WEIGHTS = {'wan': '~/.cache/wan5/transformer/diffusion_pytorch_model.safetensors',
           'ltx': '~/.cache/ltx/ltxv-2b-0.9.8-distilled.safetensors'}
TAKE = {'wan': wan_take, 'ltx': ltx_take}


def installed():
    return [e for e in TAKE if os.path.exists(os.path.expanduser(WEIGHTS[e]))]


def engines(sh_, have):
    """Which animators to try for a shot, best first. A shot can name one ("engine": "ltx")."""
    if sh_.get('engine'):
        return [e for e in [sh_['engine']] if e in have]
    if sh_.get('end', 'same') not in ('same', ''):       # it must land on a given picture: only LTX can do that
        return [e for e in ('ltx',) if e in have]
    return [e for e in ('wan', 'ltx') if e in have]


MESS = 1.2     # leftover change allowed per unit of real motion (clean library shots 0.46-1.28, H3's real run 0.97)


def warp_limit(own, floor=4.0):
    """How much leftover change is fine for a shot that moves this much. Shared with vstudio's preflight."""
    return max(floor, MESS * own)


def passes(s, sh_):
    """Hard gates on one scored take."""
    if sh_.get('jake', True):
        on_model = s['same'] >= SAME and s.get('keeps', 1) >= KEEPS if 'same' in s else s.get('jake', 1) >= sh_.get('jake_gate', JAKE_TAKE)
        if not on_model or s.get('eyes', 0) > 0.2:
            return False
    # drift is noisy with light changes (stairs 32.8 clean, walk 8.4 jeans): scored, reviewed by eye, not gated
    return s.get('warp', 0) <= warp_limit(s.get('own', 0)) and s.get('drift', 0) <= 99 and s.get('blob', 0) <= 0.07


def likeness(s):
    return s.get('same', s.get('jake', 0))


def score_takes(sh_, d, still, files, log):
    """Score raw takes (and face-locked ones; the lock is not always better: big head turns, backlight), best first.
    Only the frames the cut keeps are judged: an LTX take runs longer on purpose and its tail is thrown away."""
    out = sh([PY, f'{HERE}/shotscore.py', '--video', '--use', int(sh_['frames']) + TAIL, '--prompt', sh_['prompt'],
              *(['--still', still] if sh_.get('jake', True) else []), *files], log, cwd=JV).stdout
    rows = [json.loads(l) for l in out.splitlines() if l.startswith('{')]
    for r in rows:
        r['file'] = os.path.join(d, r['file'])
    return sorted(rows, key=lambda r: -(r['score'] + (3 * likeness(r) if sh_.get('jake', True) else 0)))


def make_motion(sh_, d, still, log, rep):
    out = os.path.join(d, 'take.mp4')
    if os.path.exists(out):
        return out
    need, jake = int(sh_['frames']), sh_.get('jake', True)
    for old in ('takes', 'take_pick', 'fallback'):           # a rerun must not carry the last run's verdict
        rep.pop(old, None)
    if sh_.get('kind', 'ltx') != 'rig':
        rep['takes'] = takes = []
        for name in engines(sh_, installed()):
            for seed in sh_.get('seeds', SEEDS[name] if jake else SEEDS[name][:2]):
                raw = os.path.join(d, f'take-{name}-{seed}.raw.mp4'); lk = os.path.join(d, f'take-{name}-{seed}.mp4')
                if not os.path.exists(raw):
                    TAKE[name](sh_, still, raw, need, seed, log)
                if not os.path.exists(raw):
                    continue
                if jake and sh_.get('lock') and not os.path.exists(lk):   # idlock off by default: Bekir saw the pasted face lag
                    sh([PY, f'{HERE}/idlock.py', still, raw, lk], log, cwd=JV)
                rows = score_takes(sh_, d, still, [v for v in (raw, lk) if os.path.exists(v)], log)
                if not rows:
                    continue
                s = {**rows[0], 'engine': name, 'seed': seed}
                s['pass'] = passes(s, sh_)
                takes.append(s)
                # early stop vs the shot's OWN still (Dec 11): student-set stills score ~0.85, so the absolute 0.86 bar
                # forced all 3 seeds (~17 min each) on every student-Jake shot even when take 1 matched its still
                stop_at = min(sh_.get('jake_gate', JAKE_STILL), (rep.get('still_pick') or {}).get('jake', 1.0) - 0.03)
                if s['pass'] and (not jake or likeness(s) >= (SAME_SURE if 'same' in s else stop_at)):
                    break                            # clearly good take (or no Jake to drift): save ~15 min
            good = [t for t in takes if t['pass']]
            if good:                                 # a better animator passed: never spend time on the next one
                best = max(good, key=lambda t: t['score'])
                shutil.copy(best['file'], out); rep['take_pick'] = best
                return out
        rep['fallback'] = 'rig (no generated take passed)'
    dur = need / 24.0 + 0.2
    sh([PY, f'{HERE}/animate.py', still, out, '--dur', f'{dur:.2f}', '--fps', 24, '--cam', sh_.get('cam', 'push'),
        '--amt', sh_.get('amt', 1.0), '--fx', sh_.get('fx', ''), '--faces', sh_.get('faces', 'none')],
       log, cwd=JV)
    return out if os.path.exists(out) else None


def stretch(take, need, log):
    """Take shorter than the shot (LTX capped at LTX_MAX frames)? Slow it a little with motion-compensated
    interpolation instead of freezing the last frame. Up to ~20% reads as natural slow motion."""
    import cv2
    cap = cv2.VideoCapture(take); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); cap.release()
    if n <= 0 or n >= need:
        return take
    k = need / n
    st = take.replace('.mp4', '.st.mp4')
    sh(['ffmpeg', '-v', 'error', '-y', '-i', take, '-vf',
        f'setpts={k:.4f}*PTS,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:vsbmc=1', '-frames:v', need,
        '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', st], log)
    return st if os.path.exists(st) else take


def stillness(path):
    """share of frame steps with ~no change (pinned takes can sit nearly still: Ep 2 s07 34/37 frames frozen)"""
    import cv2, numpy as np
    cap = cv2.VideoCapture(path); prev, fz, n = None, 0, 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        g = cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (108, 192)).astype(np.float32)
        if prev is not None:
            n += 1; fz += float(np.abs(g - prev).mean()) < 0.15
        prev = g
    return fz / max(1, n)


def camera_push(take, log, amt=0.07):
    """Slow eased push-in (1.0 -> 1+amt) so a near-still take still moves (house rule: motion every 1.5 s).
    Pure 2D zoom on the whole frame: nothing can morph."""
    import cv2
    cap = cv2.VideoCapture(take); w, h = int(cap.get(3)), int(cap.get(4)); n = cap.get(7) or 1; cap.release()
    D = n / 24.0; out = take.replace('.mp4', '.push.mp4')
    z = f"(1+{amt}*(1-cos(PI*min(t/{D:.3f},1)))/2)"
    sh(['ffmpeg', '-v', 'error', '-y', '-i', take, '-vf',
        f"scale=w='trunc({w}*{z}/2)*2':h=-2:eval=frame:flags=lanczos,crop={w}:{h}", '-c:v', 'libx264', '-crf', '14',
        '-preset', 'veryfast', out], log)
    return out if os.path.exists(out) else take


def tone_curve(ref, got, lo=0.6, hi=1.7):
    """One 256-step curve per color channel that gives `got` (first frames of a take) the tones of `ref` (its still).
    Slope is held between lo and hi, so no banding and no crushed blacks."""
    import numpy as np
    q = np.linspace(1, 99, 25)
    lut = np.zeros((1, 256, 3), np.uint8)
    for c in range(3):
        x, y = np.percentile(got[..., c], q), np.percentile(ref[..., c], q)
        x, keep = np.unique(x.round(2), return_index=True)
        if len(x) < 3:
            lut[0, :, c] = np.arange(256); continue
        f = np.interp(np.arange(256), np.r_[0, x, 255], np.r_[0, y[keep], 255])
        f = np.convolve(np.pad(f, 12, mode='reflect', reflect_type='odd'), np.ones(25) / 25, 'valid')
        f = f[0] + np.r_[0, np.cumsum(np.clip(np.diff(f), lo, hi))]
        lut[0, :, c] = np.clip(f + np.median(np.interp(x, np.arange(256), f) * -1 + y[keep]), 0, 255).round()
    return lut


def tone_match(still, clip, log, out=None, ref_clip=None):
    """Give a finished take the light of its still. The motion model darkens shadows and pushes contrast (Dec 27, Ep 10:
    brightness 0.38 against 0.44 in the still), so a cut from a still to its own take looked like a lamp going out.
    One fixed curve for the whole take: it can never flicker. ref_clip: measure on that clip (for a crop of a take)."""
    import cv2
    import numpy as np
    cap = cv2.VideoCapture(ref_clip or clip)
    first = [f for ok, f in (cap.read() for _ in range(3)) if ok]; cap.release()
    ref = cv2.imread(still)
    if ref is None or not first:
        return clip
    small = lambda f: cv2.resize(f, (270, 480), interpolation=cv2.INTER_AREA)
    lut = tone_curve(small(ref), np.concatenate([small(f) for f in first]))
    cap = cv2.VideoCapture(clip); w, h, fps = int(cap.get(3)), int(cap.get(4)), cap.get(5) or 24
    out = out or clip; tmp = out + '.tone.mp4'
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', str(fps),
                            '-i', '-', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    while True:
        ok, f = cap.read()
        if not ok:
            break
        enc.stdin.write(cv2.LUT(f, lut).tobytes())
    enc.stdin.close(); cap.release()
    if enc.wait() == 0:
        os.replace(tmp, out)
        with open(log, 'a') as g:
            g.write(f'\ntone match: {os.path.basename(out)} -> {os.path.basename(still)}\n')
    return out


def finish(sh_, d, take, log):
    out = os.path.join(d, 'final.mp4')
    if not os.path.exists(out):
        take = stretch(take, int(sh_['frames']) + 4, log)
        if sh_.get('push', stillness(take) > 0.3 or hold_camera(sh_.get('motion', ''))[1]):
            take = camera_push(take, log, sh_.get('push_amt', 0.07))
        sh([PY, f'{HERE}/polish.py', take, out, '--sr', 'anime', '--grain', 0, '--fps', 24, '--max', int(sh_['frames']) + 4,
            '--pre', 540], log)
        still = os.path.join(d, 'still.png')
        if os.path.exists(out) and os.path.exists(still) and sh_.get('tone', True):
            tone_match(still, out, log)
    return out if os.path.exists(out) else None


def from_lib(sh_, d, log):
    """Reuse a reviewed library shot: trim to the frames the line needs, or stretch <= 20% (motion-compensated)."""
    import shotlib
    out = os.path.join(d, 'final.mp4')
    if os.path.exists(out):
        return out
    need = int(sh_['frames']) + 4
    src = os.path.join(d, 'lib.mp4'); shutil.copy(shotlib.path(sh_['lib']), src)
    n = shotlib.frames(src)
    if n < need and need / max(1, n) > 1.2:
        sh(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', 'reverse', '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast',
            os.path.join(d, 'lib-rev.mp4')], log)   # too short to stretch: play it forward then back (ping-pong hold)
        sh(['ffmpeg', '-v', 'error', '-y', '-i', src, '-i', os.path.join(d, 'lib-rev.mp4'), '-filter_complex',
            '[0:v][1:v]concat=n=2:v=1[v]', '-map', '[v]', '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast',
            os.path.join(d, 'lib-pp.mp4')], log)
        src = os.path.join(d, 'lib-pp.mp4')
    src = stretch(src, need, log)
    sh(['ffmpeg', '-v', 'error', '-y', '-i', src, '-frames:v', need, '-r', 24, '-c:v', 'libx264', '-crf', '14',
        '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-an', out + '.tmp.mp4'], log)
    if os.path.exists(out + '.tmp.mp4'):
        os.replace(out + '.tmp.mp4', out)
    return out if os.path.exists(out) else None


def sheet(d, final):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', final, '-vf', "select='not(mod(n\\,8))',scale=200:-1,tile=6x2",
                    '-frames:v', '1', os.path.join(d, 'sheet.jpg')])


def preflight():
    """Fail in 1 s, not 15 min in (Dec 11: a fresh box lacked cv2 and the first shot died at finish())."""
    missing = []
    for m in ('cv2', 'numpy', 'PIL'):
        try:
            __import__(m)
        except ImportError:
            missing.append(m)
    if not os.path.exists(PY):
        missing.append(PY)
    if not installed():                              # one animator is enough to work; the rig needs no weights
        missing.append('an animator (' + ' or '.join(WEIGHTS.values()) + ')')
    if shutil.which('ffmpeg') is None:
        missing.append('ffmpeg')
    if missing:
        sys.exit('director preflight: missing ' + ', '.join(missing) + ' (run social/studio/setup_film.sh)')


def main():
    preflight()
    ap = argparse.ArgumentParser()
    ap.add_argument('shots'); ap.add_argument('--only', default='')
    a = ap.parse_args()
    cfg = json.load(open(a.shots))
    proj = os.path.dirname(os.path.abspath(a.shots))
    for sh_ in cfg['shots']:
        if a.only and sh_['id'] not in a.only.split(','):
            continue
        d = os.path.join(proj, 'shots', sh_['id']); os.makedirs(d, exist_ok=True)
        log = os.path.join(d, 'log.txt'); rp = os.path.join(d, 'report.json')
        rep = json.load(open(rp)) if os.path.exists(rp) else {}
        if sh_.get('lib'):                       # approved shot from the library (shotlib.py): 0 render time
            fin = from_lib(sh_, d, log)
            print(f"[{sh_['id']}] {'done lib ' + sh_['lib'] if fin else 'FAIL lib ' + sh_['lib']}", flush=True)
            if fin:
                sheet(d, fin)
            continue
        print(f"[{sh_['id']}] still", flush=True)
        still = make_still(sh_, d, log, rep); json.dump(rep, open(rp, 'w'), indent=1)
        if not still:
            print(f"[{sh_['id']}] FAIL no still passed the gates", flush=True); continue
        print(f"[{sh_['id']}] motion", flush=True)
        take = make_motion(sh_, d, still, log, rep); json.dump(rep, open(rp, 'w'), indent=1)
        if not take:
            print(f"[{sh_['id']}] FAIL motion", flush=True); continue
        fin = finish(sh_, d, take, log)
        if not fin:
            print(f"[{sh_['id']}] FAIL finish", flush=True); continue
        sheet(d, fin)
        print(f"[{sh_['id']}] done {json.dumps(likeness(rep['take_pick']) if rep.get('take_pick') else rep.get('fallback', 'rig'))}", flush=True)
    print('ALLDONE', flush=True)


if __name__ == '__main__':
    main()

#@@ FILE episode.py
#!/usr/bin/env python3
"""episode: one plan file in -> director shot list + vstudio edit spec out (Dec 10, "make them faster to produce").

  python3 social/studio/episode.py <project>/plan.json        # writes shots.json + spec.json, prints the shot table
  python3 social/studio/director.py <project>/shots.json      # makes every shot
  python3 social/studio/vstudio build <project>/spec.json     # cuts the film

plan.json:
  {"title", "voice": {"file", "words", "tighten"}, "music": {...}, "hook": ["line 1", "line 2"],
   "doc": {"at": "w:first-year", "to": "w:migrate.", "name", "latin", "place"},
   "captions": {"replace": {}, "highlight": []}, "sfx": [{"file", "at", "gain"}],
   "shots": [{"id": "s01", "at": 0 | "w:word[#n][+/-sec]", ...any director.py shot field...}]}

Each shot's frame count is worked out from the tightened voice track (the gap to the next shot's anchor + 4 frames
of handle), so the director renders exactly what the edit needs and no more. Before this, frames were hand-counted.

Rules baked in (from Dec 10, Bekir: "u use two different jakes", "his face is always lagging"):
  - every Jake shot must name an owned still ("direct" or "init" <= 0.6); the plan is rejected otherwise
  - no face paste (idlock) and no LivePortrait faces unless a shot asks for them
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'vstudio'))
import voice  # noqa: E402
from engine import Clock  # noqa: E402

FPS, HANDLE = 24, 4
OWNED = ('/vid/lib/jake-nyc/', '/vid/lib/jake/', '/vid/lib/jake-amber/')   # jake-amber: owned stills, irises set to Jake's amber (eyefix.py)


def screen_clip(s, dur):
    """shots/<id>/final.mp4 from a tall 1080-wide screenshot: eased scroll by s['scroll'] px (default 500) + 4% push."""
    import subprocess
    d = os.path.join('shots', s['id']); os.makedirs(d, exist_ok=True)
    out = os.path.join(d, 'final.mp4')
    S, D = s.get('scroll', 500), dur
    y = f"{S}*(1-cos(PI*min(t/{D:.3f},1)))/2"
    vf = (f"crop=1080:1920:0:'{y}',scale=w='trunc(1080*(1+0.04*t/{D:.3f})/2)*2':h=-2:eval=frame,"
          f"crop=1080:1920,format=yuv420p")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-r', str(FPS), '-i', s['png'], '-t', f'{D:.3f}',
                    '-vf', vf, '-r', str(FPS), '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', out], check=True)


def main():
    plan_path = os.path.abspath(sys.argv[1])
    proj = os.path.dirname(plan_path)
    os.chdir(proj)
    P = json.load(open(plan_path))
    v = P['voice']
    words = voice.load_words(v['words'])
    x = voice.decode(v['file'])
    t = v.get('tighten', {'max_gap': 0.32, 'keep': 0.2})
    x, words = voice.tighten(x, words, t.get('max_gap', 0.32), t.get('keep', 0.2), hold=t.get('hold'))
    total = len(x) / voice.SR + P.get('tail', 0.6)
    clock = Clock(words, total)

    shots, clips, errors = [], [], []
    ats = [clock(s['at']) for s in P['shots']]
    bad = [P['shots'][i]['id'] for i in range(1, len(ats)) if ats[i] <= ats[i - 1]]
    if bad:   # anchors match case-insensitively: 'The#2' also counts 'the'
        sys.exit(f'PLAN ERROR shots out of order at {bad}: check w:word#n anchors (case-insensitive)')
    for i, s in enumerate(P['shots']):
        end = ats[i + 1] if i + 1 < len(ats) else total
        dur = end - ats[i]
        s = dict(s)
        s['frames'] = int(math.ceil(dur * FPS)) + HANDLE
        if s.get('lib'):                   # reviewed library shot (shotlib.py): Jake in it was already gated
            import shotlib
            shotlib.path(s['lib'])
        elif s.get('jake', True) and s.get('kind') != 'screen':
            src = s.get('direct') or s.get('init') or ''
            if not any(o in src for o in OWNED):
                errors.append(f"{s['id']}: Jake shot without an owned still (direct/init from lib/jake*)")
            if s.get('init') and not s.get('direct') and max(s.get('strengths', [0.7])) > 0.6:
                errors.append(f"{s['id']}: Jake img2img strength > 0.6 redraws Jake (off-model risk)")
        clips.append({'type': 'clip', 'src': f"shots/{s['id']}/final.mp4", 'at': s['at'], 'enter': 'cut'})
        if s.get('kind') == 'screen':      # real site screen (sitecap.mjs png): eased scroll, no AI render
            screen_clip(s, dur + HANDLE / FPS)
            print(f"{s['id']}  {ats[i]:6.2f}s  {dur:5.2f}s  screen  {s['png']}")
            continue
        print(f"{s['id']}  {ats[i]:6.2f}s  {dur:5.2f}s  {s['frames']:3d}f  {s.get('kind', 'ltx'):4s}  "
              f"{'JAKE' if s.get('jake', True) else '    '}  {('lib:' + s['lib']) if s.get('lib') else (s.get('direct') or s.get('init') or 'txt2img')}")
        s.pop('at')
        if s.get('kind') != 'screen':
            shots.append(s)
    if errors:
        print('\n'.join('PLAN ERROR ' + e for e in errors))
        sys.exit(1)
    json.dump({'shots': shots}, open('shots.json', 'w'), indent=1)

    cards = []
    if P.get('hook'):
        cards.append({'kind': 'hook', 'from': 0, 'to': P['shots'][1]['at'] if len(P['shots']) > 1 else 2.5,
                      'lines': P['hook'], 'zone': 'top'})
    if P.get('doc'):
        d = P['doc']
        cards.append({'kind': 'doc', 'from': d['at'], 'to': d['to'], 'name': d['name'], 'latin': d.get('latin', ''),
                      'place': d.get('place', ''), 'zone': 'low', 'hide_captions': True})
    cards += P.get('cards_extra', [])   # e.g. {"kind": "cta", "from": "w:Free", "to": "end", "l1": "..."}
    spec = {'title': P['title'], 'out': P.get('out', 'out/film.mp4'), 'fps': FPS, 'grade': 'film',
            'voice': v, 'tail': P.get('tail', 0.6), 'music': P.get('music'), 'whoosh': P.get('whoosh'),
            'whoosh_gain': P.get('whoosh_gain', 0.12), 'sfx': P.get('sfx', []), 'shots': clips, 'cards': cards,
            'captions': P.get('captions', {}), 'cut_punch': 0}
    json.dump(spec, open('spec.json', 'w'), indent=1)
    print(f"total {total:.2f}s, {len(shots)} shots -> shots.json, spec.json")


if __name__ == '__main__':
    main()

#@@ FILE eyefix.py
#!/usr/bin/env python3
"""eyefix: hold Jake's iris colour constant in every frame (Dec 10, Bekir: "lagged eyes??").

LTX re-paints the irises while it animates (Ep 2 s01: amber -> green -> amber in one take; s10: hazel -> icy blue),
and the paid stills themselves disagree (06 amber, 05 brown, 02 olive). One Jake needs one eye colour, every frame.

Per frame: insightface 5-point eye centres -> a disc around each eye -> iris = saturated mid-tone pixels (not the
white sclera, not the near-black pupil, not the lower-saturation skin) -> largest blob near the centre -> its hue and
saturation set to CANON with a soft edge. Value (shading, catch-lights, pupil) is untouched, so the eye keeps its
render; only the colour is held.

  ~/.venvs/jv/bin/python social/studio/eyefix.py in.mp4 out.mp4 [--debug dbg.jpg]     (cwd ~/.cache/talk/JoyVASA)
"""
import argparse, json, os, subprocess, sys
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
CANON = (17, 165)   # OpenCV hue/sat: Jake's amber-hazel (06-skyline / 01 / 04 NYC stills); see --measure


def iris_mask(bgr, fa):
    """Iris = the circle Hough finds near each eye centre (cartoon irises are crisp circles). Inside it, only pixels
    whose hue is NOT already Jake's (green/olive/blue: hue 20-130) and that carry colour (S > 25) are moved; the
    pupil (V < 45), catch-lights and everything outside the circle are untouched. No circle = eye left alone
    (squints, closed eyes). Dec 10 history: a blob finder grabbed eyelids; a hue-only disc stained eye whites."""
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    faces = fa.get(bgr, flag_do_landmark_2d_106=False, direction='large-small')
    m = np.zeros(bgr.shape[:2], np.float32)
    if not faces:
        return m, 0
    f = faces[0]
    l, r = np.array(f.kps[0]), np.array(f.kps[1]); d = float(np.linalg.norm(r - l))
    if d < 30:
        return m, 0
    # a face lit by a coloured light (phone glow): skin itself is blue -> hue logic is meaningless, leave it
    fx0, fy0, fx1, fy1 = [int(v) for v in f.bbox]
    skin = hsv[max(0, fy0):fy1, max(0, fx0):fx1]
    if skin.size and np.median(skin[..., 0]) > 60:
        return m, 0
    gray = cv2.GaussianBlur(cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY), (5, 5), 1.2)
    found = 0
    for c in (l, r):
        R = int(0.32 * d); x0, y0 = int(max(0, c[0] - R)), int(max(0, c[1] - R))
        roi = gray[y0:int(c[1] + R), x0:int(c[0] + R)]
        cs = None
        for p2 in (18, 14, 11):                      # looser until the iris is found (eye-twitch left eye needed 14)
            cs = cv2.HoughCircles(roi, cv2.HOUGH_GRADIENT, dp=1.2, minDist=d, param1=80, param2=p2,
                                  minRadius=int(0.07 * d), maxRadius=int((0.22 if p2 == 18 else 0.3) * d))
            if cs is not None:
                break
        if cs is None:
            continue
        cx, cy, cr = min(cs[0], key=lambda q: np.hypot(q[0] + x0 - c[0], q[1] + y0 - c[1]))
        if np.hypot(cx + x0 - c[0], cy + y0 - c[1]) > 0.2 * d:
            continue
        disc = np.zeros(bgr.shape[:2], np.uint8)
        cv2.circle(disc, (int(cx + x0), int(cy + y0)), int(cr * 0.9), 1, -1)
        H, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]
        white = (V > 165) & (S < 75)                     # eye white, even when shaded/tinted
        sel = (disc > 0) & (H >= 20) & (H <= 130) & (S > 25) & (V > 45) & ~white
        m = np.maximum(m, sel.astype(np.float32)); found += 1
    if found < 2:
        return np.zeros(bgr.shape[:2], np.float32), 0
    return cv2.GaussianBlur(m, (0, 0), 0.7), found


def offcolor(bgr, fa):
    """QA only (never edits): share of iris pixels that are green/blue, or None if both irises aren't visible.
    Used by shotscore to REJECT takes whose eyes drifted, instead of painting over them."""
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    m, found = iris_mask(bgr, fa)
    if found < 2:
        return None
    faces = fa.get(bgr, flag_do_landmark_2d_106=False, direction='large-small')
    l, r = np.array(faces[0].kps[0]), np.array(faces[0].kps[1]); d = float(np.linalg.norm(r - l))
    area = np.pi * (0.12 * d) ** 2                  # typical iris area at this face size
    # Dec 26: the eye that is less off counts. A drift paints both irises; on a turned head the far eye point can sit on
    # the wall behind him, and one green folder threw out a clean take.
    ys, xs = np.nonzero(m > 0.5); left = np.hypot(xs - l[0], ys - l[1]) < np.hypot(xs - r[0], ys - r[1])
    return round(float(min(left.sum(), (~left).sum())) / area, 3)


def recolor(bgr, m, hue, sat):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 0] = hsv[..., 0] * (1 - m) + hue * m
    hsv[..., 1] = hsv[..., 1] * (1 - m) + np.clip(hsv[..., 1] * 1.35, 95, sat) * m
    return cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('inp', nargs='?'); ap.add_argument('out', nargs='?')
    ap.add_argument('--debug', default=''); ap.add_argument('--measure', default='', help='still -> print its iris hue/sat')
    a = ap.parse_args()
    import jake_face as JF
    fa = JF.detector()
    if a.measure:
        bgr = cv2.imread(a.measure); m, _ = iris_mask(bgr, fa); hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
        sel = m > 0.5
        print(json.dumps(dict(hue=int(np.median(hsv[..., 0][sel])), sat=int(np.median(hsv[..., 1][sel])), px=int(sel.sum()))))
        return
    cap = cv2.VideoCapture(a.inp); fps = cap.get(cv2.CAP_PROP_FPS) or 24
    w, h = int(cap.get(3)), int(cap.get(4))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', str(fps),
                          '-i', '-', '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', a.out],
                         stdin=subprocess.PIPE)
    n = hit = 0; dbg = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        m, found = iris_mask(f, fa); hit += found; n += 1
        g = recolor(f, m, *CANON) if found else f
        if a.debug and n % 12 == 1:
            dbg.append(np.hstack([cv2.resize(f, (270, 480)), cv2.resize(g, (270, 480))]))
        p.stdin.write(g.tobytes())
    p.stdin.close(); p.wait()
    if dbg:
        cv2.imwrite(a.debug, np.vstack(dbg[:4]))
    print(json.dumps(dict(frames=n, eyes_found=hit)))


if __name__ == '__main__':
    main()

#@@ FILE fix.py
#!/usr/bin/env python3
"""Fix Bot: auto-fixes the robot items that fail the 100/100 gate most, BEFORE scheduling.
Fixes (writes <name>.fixed.mp4, original untouched):
  D2  loudness -> two-pass loudnorm to -14 LUFS, true peak -1.5 dBTP (failed Nov 28: -22.6, -19.9, -18 LUFS)
  B1  dark/fade-in start -> trims dark lead-in frames (failed Nov 28: Pac-12 0.7 s fade)
Flags (can't fix by filter, rebuild needed):
  C5  not 1080x1920 (Jake/Chad 540x960: upscaling = blurry, rebuild from source)
Warns (never blocks; punch videos only, since presenter punch-ins don't register as cuts):
  R1  pacing: first cut after 2.5 s, or a >3.5 s stretch with no cut in the first 10 s (retention)
Safe zone (C2) stays a human check on the contact sheet: pixel tests gave false alarms on 100/100 videos.
Then runs qa.py on the result.
Usage: python3 social/studio/fix.py video.mp4 [--kind story|punch] [--dry]"""
import sys, os, re, json, subprocess, io
sys.path.insert(0, os.path.dirname(__file__))
import qa

def run(c): return subprocess.run(c, capture_output=True, text=True)

def dark_lead(f, max_s=1.5):
    """Seconds of dark lead-in (mean luma < 25 and nothing brighter than 200), sampled at 10 fps."""
    from PIL import Image, ImageStat
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-t', str(max_s), '-i', f, '-vf', 'fps=10,scale=108:192',
                          '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
    t = 0.0
    for chunk in raw.split(b'\x89PNG')[1:]:
        st = ImageStat.Stat(Image.open(io.BytesIO(b'\x89PNG' + chunk)).convert('L'))
        if st.mean[0] >= 25 or st.extrema[0][1] >= 200: return t  # truly dark = fade/black, not a dark design
        t += 0.1
    return t

def cuts(f, upto=10):
    e = run(['ffmpeg', '-hide_banner', '-nostats', '-t', str(upto), '-i', f, '-vf',
             "select='gt(scene,0.05)',showinfo", '-f', 'null', '-']).stderr
    return [round(float(x), 2) for x in re.findall(r'pts_time:([\d.]+)', e)]

def loudnorm(src, dst, start=0.0):
    ss = ['-ss', f'{start:.2f}'] if start > 0 else []
    e = run(['ffmpeg', '-hide_banner', '-nostats', *ss, '-i', src, '-af',
             'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-']).stderr
    m = json.loads(e[e.rindex('{'):e.rindex('}') + 1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    vc = ['-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p'] if start > 0 else ['-c:v', 'copy']
    r = run(['ffmpeg', '-v', 'error', '-y', *ss, '-i', src, '-af', af, '-ar', '48000', *vc, '-c:a', 'aac', '-b:a', '192k',
             '-movflags', '+faststart', dst])
    return r.returncode == 0

def main(a):
    if not a: print(__doc__); return 2
    f = a[0]; kind = a[a.index('--kind') + 1] if '--kind' in a else 'story'; dry = '--dry' in a
    dur, w, h, has_a = qa.probe(f)
    notes, fixes = [], []
    if (w, h) != (1080, 1920): notes.append(f'FLAG C5 {w}x{h}: rebuild at 1080x1920 (no upscaling)')
    r = qa.fps(f)
    if r < 29: notes.append(f'FLAG C6 {r:.0f} fps: re-render at 30 fps (TikTok rejects < 23; low fps looks choppy)')
    lead = dark_lead(f)
    if lead > 0: fixes.append(f'B1 trim {lead:.1f}s dark lead-in')
    I, P = qa.loudness(f) if has_a else (None, None)
    if has_a and not (I is not None and -15.5 <= I <= -12.5 and P is not None and P <= -1.0):
        fixes.append(f'D2 loudnorm {I} LUFS / {P} dBFS -> -14 / -1.5')
    if kind == 'punch':
        c = [x - lead for x in cuts(f) if x > lead + 0.2]
        gaps = [b - a_ for a_, b in zip([0] + c, c + [min(10, dur) - lead])]
        if not c or c[0] > 2.5: notes.append(f'WARN R1 first cut at {c[0] if c else "none"}s: show a change by 2.5 s')
        elif max(gaps) > 3.5: notes.append(f'WARN R1 {max(gaps):.1f}s with no cut in first 10 s: add a beat every ~3 s')
    out = f
    if fixes and not dry:
        out = re.sub(r'\.mp4$', '', f) + '.fixed.mp4'
        if not loudnorm(f, out, lead): print('FIX FAILED: ffmpeg error'); return 1
    for x in fixes: print(('WOULD FIX ' if dry else 'FIXED ') + x)
    for x in notes: print(x)
    if not fixes and not notes: print('NOTHING TO FIX')
    print(f'OUT {out}')
    r = qa.video(out, kind)
    for name, ok, info in r: print(f"{'PASS' if ok else 'FAIL'}  {name:28} {info}")
    bad = sum(1 for _, ok, _ in r if not ok) + sum(1 for x in notes if 'C5' in x or 'C6' in x)
    print('FIX BOT: ' + ('READY for human score' if not bad else f'{bad} FAIL -> not postable') + (f', {len(notes)} flag(s)' if notes else ''))
    return 1 if bad else 0

if __name__ == '__main__': sys.exit(main(sys.argv[1:]))

#@@ FILE flawcheck.py
#!/usr/bin/env python3
"""flawcheck: find (and fix) the flaws Bekir keeps catching, before he sees them.

  ~/.venvs/jv/bin/python social/studio/flawcheck.py in.png [out.png] [--fix]

  text    Florence-2-large OCR (MIT licence, open weights). FLUX paints fake signage ("Diet", "BUSTER", "FAR");
          tesseract cannot read it, Florence-2 can. With --fix every text box is inpainted away (SDXL inpaint,
          "plain surface, no letters"), then re-checked.
  style   every face is checked with CLIP ViT-L/14: Pixar 3D character vs photo of a real person. FLUX img2img
          turned the subway crowd photoreal next to a cartoon Jake (Dec 10 "quality is terrible"). Not fixable
          here -> the candidate is rejected.
  caption Florence-2 detailed caption, saved for the review sheet (does it describe the scene we asked for?)
Prints JSON: {"text": [...], "real_faces": n, "faces": n, "caption": "...", "fixed": bool}
"""
import argparse, json, os, sys
import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SD = os.path.expanduser('~/.cache/sdxl')


def florence():
    from transformers import AutoProcessor, Florence2ForConditionalGeneration
    m = Florence2ForConditionalGeneration.from_pretrained('florence-community/Florence-2-large', torch_dtype=torch.float32).eval()
    return m, AutoProcessor.from_pretrained('florence-community/Florence-2-large')


def run(fl, im, task):
    m, p = fl
    inp = p(text=task, images=im, return_tensors='pt')
    with torch.no_grad():
        g = m.generate(**inp, max_new_tokens=256, num_beams=3)
    return p.post_process_generation(p.batch_decode(g, skip_special_tokens=False)[0], task=task, image_size=im.size)[task]


def text_boxes(fl, im):
    r = run(fl, im, '<OCR_WITH_REGION>')
    out = []
    for lab, q in zip(r['labels'], r['quad_boxes']):
        s = ''.join(ch for ch in lab if ch.isalnum())
        if len(s) >= 2 and any(ch.isalpha() for ch in s):
            xs, ys = q[0::2], q[1::2]
            out.append(dict(text=lab, box=[min(xs), min(ys), max(xs), max(ys)]))
    return out


def inpaint_text(im, boxes):
    from PIL import Image, ImageDraw, ImageFilter
    from diffusers import StableDiffusionXLInpaintPipeline
    W, H = im.size
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    for b in boxes:
        x0, y0, x1, y1 = b['box']; px, py = (x1 - x0) * 0.25 + 6, (y1 - y0) * 0.35 + 6
        d.rectangle((x0 - px, y0 - py, x1 + px, y1 + py), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(6))
    p = StableDiffusionXLInpaintPipeline.from_single_file(os.path.join(SD, 'sd_xl_base_1.0.safetensors'), torch_dtype=torch.bfloat16)
    p.vae.enable_tiling()
    S = (768, 1344) if H > W else (1344, 768)
    out = p(prompt='plain blank surface, same colors and lighting as the surroundings, no letters, Pixar 3D film still',
            negative_prompt='text, letters, words, numbers, logo, sign, watermark', image=im.resize(S), mask_image=m.resize(S),
            strength=0.99, num_inference_steps=25, guidance_scale=6.0, generator=torch.Generator().manual_seed(1),
            width=S[0], height=S[1]).images[0].resize((W, H), Image.LANCZOS)
    return Image.composite(out, im, m)


def face_styles(im):
    import cv2
    import jake_face as JF
    from pyiqa.archs import clip_api
    rgb = np.asarray(im)
    fa = JF.detector()
    faces = [f for f in fa.get(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), flag_do_landmark_2d_106=False, direction='large-small')
             if f.bbox[2] - f.bbox[0] >= 28]
    cm, pre = clip_api.load('ViT-L/14', device='cpu'); cm.eval()
    with torch.no_grad():
        tt = torch.nn.functional.normalize(cm.encode_text(clip_api.tokenize(
            ['a 3D animated Pixar cartoon character face', 'a photograph of a real human face'])).float(), dim=-1)
    from PIL import Image
    real = 0
    for f in faces:
        c, _ = JF.crop_face(rgb, f.bbox, 0.8)
        with torch.no_grad():
            e = torch.nn.functional.normalize(cm.encode_image(pre(Image.fromarray(c))[None]).float(), dim=-1)
        if float(torch.softmax(100 * (e @ tt.T), -1)[0, 1]) > 0.6:
            real += 1
    return len(faces), real


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('inp'); ap.add_argument('out', nargs='?'); ap.add_argument('--fix', action='store_true')
    a = ap.parse_args()
    torch.set_num_threads(os.cpu_count() or 4)
    from PIL import Image
    im = Image.open(a.inp).convert('RGB')
    fl = florence()
    boxes = text_boxes(fl, im)
    cap = run(fl, im, '<MORE_DETAILED_CAPTION>')
    fixed = False
    if boxes and a.fix:
        del fl
        im = inpaint_text(im, boxes); fixed = True
        fl = florence()
        boxes = text_boxes(fl, im)
    n, real = face_styles(im)
    if a.out:
        im.save(a.out)
    print(json.dumps(dict(text=[b['text'] for b in boxes], faces=n, real_faces=real, caption=cap[:400], fixed=fixed)))


if __name__ == '__main__':
    main()

#@@ FILE flux_stills.py
#!/usr/bin/env python3
"""flux_stills: film-quality scene stills on our own CPU, 0 credits.

Bekir Dec 8: "this looks very bad and needs reworked make this a priotity film level content". The SDXL stills were the
weak link (flat daytime light, Jake's face pasted onto other people, ghost duplicates). FLUX.1-schnell is a far
stronger open model (Apache-2.0, commercial use OK): real lighting, composition and prompt following in 4 steps.

  ~/.venvs/jv/bin/python social/studio/flux_stills.py out.png --prompt "..." [--seed 1] [--w 768 --h 1344]

  transformer  FLUX.1-schnell GGUF Q5_K_S (city96), dequantized on the fly, bf16 compute (~8.5 GB RAM)
  text         T5-XXL bf16 (shared with ltx_i2v, freed after encoding) + CLIP-L
  vae          FLUX autoencoder (Apache-2.0 copy from ostris/Flex.1-alpha)
Jake: described in words (JAKE below, fixed every shot) -> identity pass in jake_face.py (SDXL IP-Adapter face, inpaint
only on his face) -> Real-ESRGAN x4.
"""
import argparse, gc, json, os, sys, time
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
C = os.path.expanduser('~/.cache/flux')
T5 = os.path.expanduser('~/.cache/ltx/t5')
JAKE = ('Jake, a 22-year-old Pixar-style 3D animated young man: messy dark-brown hair, big round red nose, '
        'light freckles, big expressive hazel eyes, thick dark eyebrows, slim build, no glasses')
STYLE = ('Pixar 3D animated feature film still, cinematic lighting, shallow depth of field, rich color grading, '
         'highly detailed, vertical 9:16 frame, no text, no logos, no brand names')
TCFG = dict(_class_name='FluxTransformer2DModel', patch_size=1, in_channels=64, out_channels=None, num_layers=19,
            num_single_layers=38, attention_head_dim=128, num_attention_heads=24, joint_attention_dim=4096,
            pooled_projection_dim=768, guidance_embeds=False, axes_dims_rope=[16, 56, 56])


def encode(prompt):
    from transformers import T5EncoderModel, T5TokenizerFast, CLIPTextModel, CLIPTokenizer
    tok = T5TokenizerFast.from_pretrained(T5)
    enc = T5EncoderModel.from_pretrained(T5, torch_dtype=torch.bfloat16, low_cpu_mem_usage=True).eval()
    t = tok(prompt, padding='max_length', max_length=256, truncation=True, return_tensors='pt')
    with torch.no_grad():
        pe = enc(t.input_ids)[0].to(torch.bfloat16)
    del enc; gc.collect()
    ct = CLIPTokenizer.from_pretrained(os.path.join(C, 'tokenizer'))
    ce = CLIPTextModel.from_pretrained(os.path.join(C, 'text_encoder'), torch_dtype=torch.bfloat16).eval()
    c = ct(prompt, padding='max_length', max_length=77, truncation=True, return_tensors='pt')
    with torch.no_grad():
        pooled = ce(c.input_ids).pooler_output.to(torch.bfloat16)
    del ce; gc.collect()
    return pe, pooled


def pipe(img2img=False):
    from diffusers import FluxPipeline, FluxImg2ImgPipeline, FluxTransformer2DModel, AutoencoderKL, FlowMatchEulerDiscreteScheduler, GGUFQuantizationConfig
    cdir = os.path.join(C, 'transformer'); os.makedirs(cdir, exist_ok=True)
    json.dump(TCFG, open(os.path.join(cdir, 'config.json'), 'w'))
    tr = FluxTransformer2DModel.from_single_file(os.path.join(C, 'flux1-schnell-Q5_K_S.gguf'), config=cdir,
                                                 quantization_config=GGUFQuantizationConfig(compute_dtype=torch.bfloat16),
                                                 torch_dtype=torch.bfloat16)
    vae = AutoencoderKL.from_pretrained(os.path.join(C, 'vae'), torch_dtype=torch.bfloat16)
    sch = FlowMatchEulerDiscreteScheduler(num_train_timesteps=1000, shift=1.0, use_dynamic_shifting=False)
    P = FluxImg2ImgPipeline if img2img else FluxPipeline
    p = P(scheduler=sch, vae=vae, transformer=tr, text_encoder=None, tokenizer=None,
                     text_encoder_2=None, tokenizer_2=None)
    p.vae.enable_tiling()
    return p


def batch(tsv, w, h, steps, seed):
    """many stills, one model load: encode every prompt with T5 first (then free it), load FLUX once.
    tsv rows: out<TAB>prompt<TAB>init-or-empty<TAB>strength. Saves ~2.5 min per still."""
    from PIL import Image
    rows = [l.rstrip('\n').split('\t') for l in open(tsv) if l.strip()]
    rows = [r + [''] * (4 - len(r)) for r in rows]
    rows = [r for r in rows if not os.path.exists(r[0])]
    if not rows:
        return
    t0 = time.time()
    embs = []
    from transformers import T5EncoderModel, T5TokenizerFast, CLIPTextModel, CLIPTokenizer
    tok = T5TokenizerFast.from_pretrained(T5)
    enc = T5EncoderModel.from_pretrained(T5, torch_dtype=torch.bfloat16, low_cpu_mem_usage=True).eval()
    ct = CLIPTokenizer.from_pretrained(os.path.join(C, 'tokenizer'))
    ce = CLIPTextModel.from_pretrained(os.path.join(C, 'text_encoder'), torch_dtype=torch.bfloat16).eval()
    for r in rows:
        full = f'{JAKE}. {r[1]}. {STYLE}'
        with torch.no_grad():
            pe = enc(tok(full, padding='max_length', max_length=256, truncation=True, return_tensors='pt').input_ids)[0]
            pooled = ce(ct(full, padding='max_length', max_length=77, truncation=True, return_tensors='pt').input_ids).pooler_output
        embs.append((pe.to(torch.bfloat16), pooled.to(torch.bfloat16)))
    del enc, ce; gc.collect()
    print(f'text x{len(rows)} {time.time() - t0:.0f}s', flush=True)
    pt, pi = None, None
    for (out, prompt, init, strength), (pe, pooled) in zip(rows, embs):
        kw = {}
        if init:
            if pi is None:
                pt = None; gc.collect(); pi = pipe(img2img=True)
            p = pi
            st = float(strength or 0.7)
            im0 = Image.open(init).convert('RGB')
            s_ = max(w / im0.width, h / im0.height)
            im0 = im0.resize((round(im0.width * s_), round(im0.height * s_)), Image.LANCZOS)
            x_, y_ = (im0.width - w) // 2, (im0.height - h) // 2
            kw = dict(image=im0.crop((x_, y_, x_ + w, y_ + h)), strength=st)
            n = max(steps, int(round(steps / st)))
        else:
            if pt is None:
                pi = None; gc.collect(); pt = pipe()
            p = pt; n = steps
        with torch.no_grad():
            im = p(prompt_embeds=pe, pooled_prompt_embeds=pooled, width=w, height=h, num_inference_steps=n,
                   guidance_scale=0.0, generator=torch.Generator().manual_seed(seed), max_sequence_length=256, **kw).images[0]
        im.save(out)
        print(f'{out} {time.time() - t0:.0f}s', flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out', nargs='?'); ap.add_argument('--prompt')
    ap.add_argument('--batch', help='tsv: out, prompt, init, strength (one model load for all)')
    ap.add_argument('--jake', type=int, default=1, help='prepend the fixed Jake description')
    ap.add_argument('--w', type=int, default=768); ap.add_argument('--h', type=int, default=1344)
    ap.add_argument('--steps', type=int, default=4); ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--n', type=int, default=1)
    ap.add_argument('--init', help='start from this still (img2img): keeps a paid still\'s look/lighting/Jake, new scene')
    ap.add_argument('--strength', type=float, default=0.7)
    ap.add_argument('--init-crop', default='', help='x0,y0,x1,y1 (fractions): crop the init still first = a close-up '
                    'of the paid still (img2img keeps composition, so "close-up" in words alone does nothing)')
    ap.add_argument('--many', default='', help='"out1.png:0.7:1,out2.png:0.8:2" = several img2img candidates, one model load')
    a = ap.parse_args()
    torch.set_num_threads(os.cpu_count() or 4)
    if a.batch:
        return batch(a.batch, a.w, a.h, a.steps, a.seed)
    t0 = time.time()
    full = (f'{JAKE}. ' if a.jake else '') + f'{a.prompt}. {STYLE}'
    pe, pooled = encode(full)
    print(f'text {time.time() - t0:.0f}s', flush=True)
    p = pipe(img2img=bool(a.init))
    kw = {}
    if a.init:
        from PIL import Image
        im0 = Image.open(a.init).convert('RGB')
        if a.init_crop:
            x0, y0, x1, y1 = [float(v) for v in a.init_crop.split(',')]
            im0 = im0.crop((int(x0 * im0.width), int(y0 * im0.height), int(x1 * im0.width), int(y1 * im0.height)))
        s_ = max(a.w / im0.width, a.h / im0.height)
        im0 = im0.resize((round(im0.width * s_), round(im0.height * s_)), Image.LANCZOS)
        x_, y_ = (im0.width - a.w) // 2, (im0.height - a.h) // 2
        kw = dict(image=im0.crop((x_, y_, x_ + a.w, y_ + a.h)), strength=a.strength)
    print(f'load {time.time() - t0:.0f}s', flush=True)
    if a.many:
        for item in a.many.split(','):
            o, st, sd = item.split(':')
            if os.path.exists(o):
                continue
            kw2 = dict(kw); n = a.steps
            if a.init:
                kw2['strength'] = float(st); n = max(a.steps, int(round(a.steps / float(st))))
            with torch.no_grad():
                im = p(prompt_embeds=pe, pooled_prompt_embeds=pooled, width=a.w, height=a.h, num_inference_steps=n,
                       guidance_scale=0.0, generator=torch.Generator().manual_seed(int(sd)), max_sequence_length=256,
                       **kw2).images[0]
            im.save(o); print(f'{o} {time.time() - t0:.0f}s', flush=True)
        return
    for k in range(a.n):
        g = torch.Generator().manual_seed(a.seed + k)
        with torch.no_grad():
            im = p(prompt_embeds=pe, pooled_prompt_embeds=pooled, width=a.w, height=a.h,
                   num_inference_steps=a.steps if not a.init else max(a.steps, int(round(a.steps / a.strength))),
                   guidance_scale=0.0, generator=g, max_sequence_length=256, **kw).images[0]
        o = a.out if a.n == 1 else a.out.replace('.png', f'-{k}.png')
        im.save(o)
        print(f'{o} {time.time() - t0:.0f}s', flush=True)


if __name__ == '__main__':
    main()

#@@ FILE hookfix.py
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

#@@ FILE idlock.py
#!/usr/bin/env python3
"""idlock: lock Jake's face to the approved still for every frame of an animated take.

  ~/.venvs/jv/bin/python social/studio/idlock.py still.png take.mp4 out.mp4      (run from the JoyVASA dir)

Why: the generative animator (LTX) redraws Jake's face every frame and it drifts (Dec 10: red nose gone, eyes change
colour mid-shot). The still was already checked (jake_face.py + flawcheck.py), so its face is the on-model one.

How (LivePortrait, already in the talk stack):
  1. track Jake's face through the take (nearest face to where he was last frame)
  2. read the take's head pose + expression per frame (pitch, yaw, expression keypoints), relative to frame 0
  3. render the STILL's face with that motion (identity from the still, acting from the take)
  4. paste it back onto the take at the tracked face position, lighting matched per frame, soft oval mask
Body, hands, background and camera stay exactly as the take animated them.
"""
import json, os, subprocess, sys
import numpy as np
import cv2
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'talk'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.environ.get('JOYVASA', os.path.expanduser('~/.cache/talk/JoyVASA')))


def read(path):
    cap = cv2.VideoCapture(path); fps = cap.get(cv2.CAP_PROP_FPS) or 24; fr = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        fr.append(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
    return fr, fps


def main():
    still, take, out = sys.argv[1:4]
    torch.set_num_threads(os.cpu_count() or 4)
    from lips import Engine
    from src.utils.crop import crop_image, prepare_paste_back, paste_back
    from jake_face import match_light
    eng = Engine(); P, W, cr = eng.P, eng.W, eng.crop
    cc = cr.crop_cfg
    frames, fps = read(take)
    h, w = frames[0].shape[:2]
    src = cv2.resize(cv2.cvtColor(cv2.imread(still), cv2.COLOR_BGR2RGB), (w, h), interpolation=cv2.INTER_AREA)
    fa = cr.face_analysis_wrapper

    def faces_of(img):
        return [f for f in fa.get(cv2.cvtColor(img, cv2.COLOR_RGB2BGR), flag_do_landmark_2d_106=True, direction='large-small')
                if f.bbox[2] - f.bbox[0] >= 40]

    def crop(img, f):
        ci = crop_image(img, f.landmark_2d_106, dsize=cc.dsize, scale=cc.scale, vx_ratio=cc.vx_ratio,
                        vy_ratio=cc.vy_ratio, flag_do_rot=cc.flag_do_rot)
        ci['img_crop_256x256'] = cv2.resize(ci['img_crop'], (256, 256), interpolation=cv2.INTER_AREA)
        return ci

    sf = faces_of(src)
    if not sf:
        print(json.dumps(dict(locked=0, note='no face in still'))); subprocess.run(['cp', take, out]); return
    jake = sf[0]                                   # jake_face.py already made the main face Jake
    s_ci = crop(src, jake)
    s = W.get_kp_info(W.prepare_source(s_ci['img_crop_256x256']))
    f_s = W.extract_feature_3d(W.prepare_source(s_ci['img_crop_256x256']))
    x_s = W.transform_keypoint(s)
    prev = np.array([(jake.bbox[0] + jake.bbox[2]) / 2, (jake.bbox[1] + jake.bbox[3]) / 2])
    size0 = jake.bbox[2] - jake.bbox[0]
    d0, outf, locked = None, [], 0
    for fr in frames:
        fs = faces_of(fr)
        if fs:
            c = np.array([[(f.bbox[0] + f.bbox[2]) / 2, (f.bbox[1] + f.bbox[3]) / 2] for f in fs])
            k = int(np.argmin(np.linalg.norm(c - prev, axis=1)))
            if np.linalg.norm(c[k] - prev) > size0 * 0.8:          # lost him (cut away / occluded): leave frame
                fs = []
        if not fs:
            outf.append(fr); continue
        f = fs[k]; prev = c[k]
        ci = crop(fr, f)
        d = W.get_kp_info(W.prepare_source(ci['img_crop_256x256']))
        if d0 is None:
            d0 = d
        dy, dp = float(d['yaw'] - d0['yaw']), float(d['pitch'] - d0['pitch'])
        # LivePortrait breaks on big head turns (Dec 10, stairs shot: bruise-like blotches around the eyes in 3/4
        # profile). Full lock up to 8 deg of turn, fade out by 20 deg; past that the take's own face stays.
        wgt = float(np.clip(1 - (max(abs(dy), abs(dp)) - 8) / 12, 0, 1))
        if wgt <= 0:
            outf.append(fr); continue
        R = P.get_rotation_matrix(s['pitch'] + dp, s['yaw'] + dy, s['roll'])
        exp = s['exp'] + (d['exp'] - d0['exp'])
        x_d = s['scale'] * (s['kp'] @ R + exp) + s['t']
        x_d = W.stitching(x_s, x_d)
        with torch.no_grad(), torch.autocast('cpu', dtype=torch.bfloat16):
            o = W.spade_generator(feature=W.warping_module(f_s, kp_source=x_s, kp_driving=x_d)['out'])
        I = W.parse_output(o.float())[0]
        # paste ONLY the face: LivePortrait's own mask also covers hair + background of the still, which shows when the
        # take's camera has moved (first test: the still's background ghosted in at frame 30). Hull of the 106
        # landmarks, raised a little for the forehead, feathered.
        lm = f.landmark_2d_106.astype(np.float32)
        hull = cv2.convexHull(lm)
        mk = np.zeros((h, w), np.float32)
        cv2.fillConvexPoly(mk, hull.astype(np.int32), 1.0)
        fh = int((f.bbox[3] - f.bbox[1]) * 0.08)
        mk = cv2.erode(mk, np.ones((5, 5), np.uint8), iterations=max(1, fh // 6))
        mk = cv2.GaussianBlur(mk, (0, 0), max(3, fh / 2))
        mask = mk[..., None] * wgt
        # match the take's lighting on this frame (the scene may get darker/brighter during the shot)
        m2 = cv2.resize(W.inference_cfg.mask_crop[..., 0] if W.inference_cfg.mask_crop.ndim == 3 else W.inference_cfg.mask_crop,
                        (I.shape[1], I.shape[0])).astype(np.float32) / 255.0
        I = match_light(I.astype(np.float32), ci['img_crop'].astype(np.float32), m2).astype(np.uint8)
        outf.append(paste_back(I, ci['M_c2o'], fr, mask)); locked += 1
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(fps),
                          '-i', '-', '-c:v', 'libx264', '-crf', '12', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for f in outf:
        p.stdin.write(np.ascontiguousarray(f).tobytes())
    p.stdin.close(); p.wait()
    print(json.dumps(dict(locked=locked, frames=len(frames))))


if __name__ == '__main__':
    main()

#@@ FILE jake_face.py
#!/usr/bin/env python3
"""jake_face: keep Jake looking like Jake in every still, and only Jake.

  ~/.venvs/jv/bin/python social/studio/jake_face.py in.png out.png [--strength 0.45] [--check-only]

1. find every face (InsightFace detector from the LivePortrait stack)
2. score each face against Jake's reference faces (lib/jake-face) with the CLIP ViT-H image encoder -> id score
3. the best-matching face = Jake. Redraw ONLY that face region with SDXL inpainting + IP-Adapter Plus-Face (his refs),
   so his look is locked while the rest of the film-quality frame is untouched. Other people are never touched
   (fixes "the banker has Jake's face").
4. report: jake id before/after, and 'dupes' = other faces that also look like Jake (ghost/duplicate check)
"""
import argparse, glob, json, os, sys
import numpy as np
import cv2
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'talk'))
sys.path.insert(0, os.environ.get('JOYVASA', os.path.expanduser('~/.cache/talk/JoyVASA')))
FACES = os.path.join(HERE, '..', 'vid', 'lib', 'jake-face')
# Canonical Jake = the 8 paid NYC stills (analyst Jake). Dec 10: a mixed ref set let off-model Jakes pass
# (s12 0.81, s14 0.78 vs 0.96+ for shots cut from owned stills); Bekir: "u use two different jakes".
PICK = ['00-', '01-', '02-', '03-', '04-', '05-', '06-', '07-']
SD = os.path.expanduser('~/.cache/sdxl')


def detector():
    from src.utils.face_analysis_diy import FaceAnalysisDIY
    from src.config.crop_config import CropConfig
    fa = FaceAnalysisDIY(name='buffalo_l', root=CropConfig().insightface_root, providers=['CPUExecutionProvider'])
    fa.prepare(ctx_id=-1, det_size=(512, 512), det_thresh=0.3)
    return fa


def clip_embedder():
    from transformers import CLIPVisionModelWithProjection, CLIPImageProcessor
    m = CLIPVisionModelWithProjection.from_pretrained(os.path.join(SD, 'ip/models/image_encoder'), torch_dtype=torch.float32).eval()
    pr = CLIPImageProcessor()
    def emb(imgs_rgb):
        with torch.no_grad():
            e = m(**pr(images=imgs_rgb, return_tensors='pt')).image_embeds
        return torch.nn.functional.normalize(e, dim=-1).numpy()
    return emb


def crop_face(rgb, bbox, k=0.9):
    x0, y0, x1, y1 = bbox; w = x1 - x0; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; r = w * k
    X0, Y0, X1, Y1 = int(max(0, cx - r)), int(max(0, cy - r)), int(min(rgb.shape[1], cx + r)), int(min(rgb.shape[0], cy + r))
    return rgb[Y0:Y1, X0:X1], (X0, Y0, X1, Y1)


def analyze(rgb, fa, emb, ref):
    faces = fa.get(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), flag_do_landmark_2d_106=False, direction='large-small')
    out = []
    for f in faces:
        if f.bbox[2] - f.bbox[0] < 40:
            continue
        c, box = crop_face(rgb, f.bbox)
        s = float((emb([c]) @ ref.T).max())
        out.append(dict(bbox=[float(v) for v in f.bbox], box=box, id=round(s, 3)))
    out.sort(key=lambda d: -d['id'])
    return out


def match_light(new, old, m):
    """keep the scene's lighting: shift the redrawn face's LAB mean/std to the original face's (a blue laptop glow
    stays blue). First redraw came out warm-pink under a blue light."""
    w = (m > 0.5)
    if w.sum() < 50:
        return new
    a = cv2.cvtColor(np.clip(new, 0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
    b = cv2.cvtColor(np.clip(old, 0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
    for c in range(3):
        ma, sa = a[..., c][w].mean(), a[..., c][w].std() + 1e-3
        mb, sb = b[..., c][w].mean(), b[..., c][w].std() + 1e-3
        k = 1.0                                   # shift only (Dec 10: rescaling contrast drew dark rings in backlight)
        a[..., c] = (a[..., c] - ma) * k + mb
    return cv2.cvtColor(np.clip(a, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB).astype(np.float32)


def redraw_face(rgb, box, strength, prompt):
    from PIL import Image
    from diffusers import StableDiffusionXLInpaintPipeline, LCMScheduler
    p = StableDiffusionXLInpaintPipeline.from_single_file(os.path.join(SD, 'sd_xl_base_1.0.safetensors'), torch_dtype=torch.bfloat16)
    p.scheduler = LCMScheduler.from_config(p.scheduler.config)
    p.load_lora_weights(os.path.join(SD, 'lcm-lora-sdxl.safetensors')); p.fuse_lora()
    p.load_ip_adapter(os.path.join(SD, 'ip'), subfolder='sdxl_models', weight_name='ip-adapter-plus-face_sdxl_vit-h.safetensors',
                      image_encoder_folder='models/image_encoder', torch_dtype=torch.bfloat16)
    p.set_ip_adapter_scale(0.75)
    refs = [Image.open(f).convert('RGB') for f in sorted(glob.glob(os.path.join(FACES, '*.jpg'))) if os.path.basename(f)[:3] in PICK]
    X0, Y0, X1, Y1 = box
    # work on a square region 1.6x the face crop, at 1024 px, then paste back with a feathered oval mask
    cx, cy, r = (X0 + X1) / 2, (Y0 + Y1) / 2, max(X1 - X0, Y1 - Y0) * 0.8
    R0, R1 = int(max(0, cx - r)), int(min(rgb.shape[1], cx + r)); C0, C1 = int(max(0, cy - r)), int(min(rgb.shape[0], cy + r))
    reg = rgb[C0:C1, R0:R1]
    S = 1024
    regS = cv2.resize(reg, (S, S), interpolation=cv2.INTER_CUBIC)
    m = np.zeros((S, S), np.float32)
    fx0, fy0 = (X0 - R0) / reg.shape[1] * S, (Y0 - C0) / reg.shape[0] * S
    fx1, fy1 = (X1 - R0) / reg.shape[1] * S, (Y1 - C0) / reg.shape[0] * S
    cv2.ellipse(m, (int((fx0 + fx1) / 2), int((fy0 + fy1) / 2)), (int((fx1 - fx0) * 0.42), int((fy1 - fy0) * 0.5)), 0, 0, 360, 1.0, -1)
    m = cv2.GaussianBlur(m, (0, 0), 18)
    g = torch.Generator().manual_seed(5)
    with torch.no_grad():
        out = p(prompt=prompt, negative_prompt='glasses, deformed, blurry, extra eyes, photo', image=Image.fromarray(regS),
                mask_image=Image.fromarray((m * 255).astype(np.uint8)), ip_adapter_image=[refs], strength=strength,
                num_inference_steps=int(round(4 / strength)), guidance_scale=1.5, generator=g, width=S, height=S).images[0]
    o = cv2.resize(np.asarray(out), (reg.shape[1], reg.shape[0]), interpolation=cv2.INTER_AREA).astype(np.float32)
    mm = cv2.resize(m, (reg.shape[1], reg.shape[0]))[..., None]
    o = match_light(o, reg.astype(np.float32), mm[..., 0])
    res = rgb.copy().astype(np.float32)
    res[C0:C1, R0:R1] = reg * (1 - mm) + o * mm
    return np.clip(res, 0, 255).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('inp'); ap.add_argument('out', nargs='?')
    ap.add_argument('--strength', type=float, default=0.45)
    ap.add_argument('--check-only', action='store_true')
    ap.add_argument('--prompt', default='Pixar 3D animated young man Jake, messy chestnut-brown hair, big round rosy nose, freckles, no glasses')
    a = ap.parse_args()
    torch.set_num_threads(os.cpu_count() or 4)
    from PIL import Image
    rgb = np.asarray(Image.open(a.inp).convert('RGB'))
    fa, emb = detector(), clip_embedder()
    ref = emb([np.asarray(Image.open(f).convert('RGB')) for f in sorted(glob.glob(os.path.join(FACES, '*.jpg')))
               if os.path.basename(f)[:3] in PICK])
    faces = analyze(rgb, fa, emb, ref)
    rep = dict(faces=len(faces), jake_id_before=faces[0]['id'] if faces else None,
               dupes=[f['id'] for f in faces[1:] if f['id'] > 0.80])
    if faces and not a.check_only:
        new = redraw_face(rgb, faces[0]['box'], a.strength, a.prompt)
        f2 = analyze(new, fa, emb, ref)
        rep['jake_id_after'] = f2[0]['id'] if f2 else None
        Image.fromarray(new).save(a.out or a.inp)
    print(json.dumps(rep))


if __name__ == '__main__':
    main()

#@@ FILE ltx_i2v.py
#!/usr/bin/env python3
"""ltx_i2v: free generative image-to-video on CPU (LTX-Video 2B 0.9.8 distilled, open weights, Apache-style
licence from Lightricks). Real motion (arms, people, objects) from one still -- the thing depth/face rigs can't do.

  ~/.venvs/jv/bin/python social/studio/ltx_i2v.py still.png out.mp4 --prompt "..." [--frames 49] [--h 896 --w 512]

Memory plan for a 15 GB box: T5-XXL (bf16, 9.5 GB) encodes the prompt alone and is freed, then the 2B transformer +
VAE run in bf16. Distilled = 8 steps, no CFG (one pass per step). Output 24 fps at 512x896; run polish.py after it
(super-resolution to 1080x1920 + 30 fps).
"""
import argparse, gc, os, time
import numpy as np
import torch

C = os.path.expanduser('~/.cache/ltx')
CKPT = os.path.join(C, 'ltxv-2b-0.9.8-distilled.safetensors')
NEG = 'worst quality, inconsistent motion, blurry, jittery, distorted, morphing face, extra limbs, text, watermark'


def encode(prompt, neg):
    """T5-XXL embeddings, cached on disk by prompt hash (Dec 11): every seed/retake of a shot re-sent the same prompt and
    re-loaded the 9.5 GB encoder for it. Cache hit = no T5 load at all."""
    import hashlib
    key = hashlib.sha1(f'{prompt}\x00{neg}\x00128'.encode()).hexdigest()
    cp = os.path.join(C, 'emb', key + '.pt')
    if os.path.exists(cp):
        try:
            return torch.load(cp)
        except Exception:
            pass                                   # torn/old file: re-encode and overwrite
    out = _encode(prompt, neg)
    os.makedirs(os.path.dirname(cp), exist_ok=True)
    torch.save(out, cp + '.tmp'); os.replace(cp + '.tmp', cp)   # atomic: a killed run never leaves half a cache file
    return out


def _encode(prompt, neg):
    from transformers import T5EncoderModel, T5TokenizerFast
    tok = T5TokenizerFast.from_pretrained(os.path.join(C, 't5'))
    enc = T5EncoderModel.from_pretrained(os.path.join(C, 't5'), torch_dtype=torch.bfloat16, low_cpu_mem_usage=True).eval()
    out = []
    for p in (prompt, neg):
        t = tok(p, padding='max_length', max_length=128, truncation=True, return_tensors='pt')
        with torch.no_grad():
            e = enc(t.input_ids, attention_mask=t.attention_mask)[0]
        out += [e.to(torch.bfloat16), t.attention_mask]
    del enc; gc.collect()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('img'); ap.add_argument('out')
    ap.add_argument('--prompt', required=True)
    ap.add_argument('--frames', type=int, default=33)   # 1.4 s: the montage uses 1.3 s per shot (49 = 2 s for a hook shot)
    ap.add_argument('--w', type=int, default=512); ap.add_argument('--h', type=int, default=896)
    ap.add_argument('--seed', type=int, default=7)
    ap.add_argument('--refine', type=int, default=1, help='latent x2 upscaler + a few refine steps (official recipe)')
    ap.add_argument('--strength', type=float, default=0.3)
    ap.add_argument('--neg-extra', default='', help='extra negative prompt words (Jake shots: "blue eyes")')
    ap.add_argument('--end', default='', help="keyframe for the LAST frame: a path, or 'same' = the input still again. "
                    "Dec 10: pins Jake's owned still at both ends so his face can't drift mid-take (no face paste = no lag)")   # 3 refine steps instead of 4
    a = ap.parse_args()
    torch.set_num_threads(os.cpu_count() or 4)
    t0 = time.time()
    pe, pm, ne, nm = encode(a.prompt, NEG + (', ' + a.neg_extra if a.neg_extra else ''))
    t1 = time.time(); print(f'text {t1 - t0:.0f}s', flush=True)
    from diffusers import LTXConditionPipeline, LTXVideoTransformer3DModel, AutoencoderKLLTXVideo
    from diffusers.pipelines.ltx.pipeline_ltx_condition import LTXVideoCondition
    from diffusers.utils import export_to_video, load_image
    tr = LTXVideoTransformer3DModel.from_single_file(CKPT, torch_dtype=torch.bfloat16)
    vae = AutoencoderKLLTXVideo.from_single_file(CKPT, torch_dtype=torch.bfloat16)
    pipe = LTXConditionPipeline.from_pretrained('Lightricks/LTX-Video-0.9.7-distilled', transformer=tr, vae=vae,
                                                text_encoder=None, tokenizer=None, torch_dtype=torch.bfloat16)
    pipe.vae.enable_tiling()
    from PIL import Image
    im = Image.open(a.img).convert('RGB')
    s = max(a.w / im.width, a.h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - a.w) // 2, (im.height - a.h) // 2
    im = im.crop((x, y, x + a.w, y + a.h))
    def fit(path, W, H):
        q = Image.open(path).convert('RGB'); k = max(W / q.width, H / q.height)
        q = q.resize((round(q.width * k), round(q.height * k)), Image.LANCZOS)
        u, v = (q.width - W) // 2, (q.height - H) // 2
        return q.crop((u, v, u + W, v + H))
    endp = a.img if a.end == 'same' else a.end
    last = (a.frames - 1) // 8 * 8                     # keyframes sit on latent boundaries (frames = 8k+1)
    def conds(W, H, first):
        c = [LTXVideoCondition(image=first, frame_index=0)]
        if endp:
            c.append(LTXVideoCondition(image=fit(endp, W, H), frame_index=last))
        return c
    cond = conds(a.w, a.h, im)
    g = torch.Generator().manual_seed(a.seed)
    t2 = time.time(); print(f'load {t2 - t1:.0f}s', flush=True)
    kw = dict(prompt_embeds=pe, prompt_attention_mask=pm, negative_prompt_embeds=ne,
              negative_prompt_attention_mask=nm, num_frames=a.frames, guidance_scale=1.0,
              decode_timestep=0.05, decode_noise_scale=0.025, generator=g)
    with torch.no_grad():
        if not a.refine:
            fr = pipe(conditions=cond, width=a.w, height=a.h, timesteps=[1000, 993, 987, 981, 975, 909, 725, 0.03],
                      image_cond_noise_scale=0.0, output_type='pil', **kw).frames[0]
        else:
            lat = pipe(conditions=cond, width=a.w, height=a.h, timesteps=[1000, 993, 987, 981, 975, 909, 725, 0.03],
                       image_cond_noise_scale=0.0, output_type='latent', **kw).frames
            print(f'base {time.time() - t2:.0f}s', flush=True)
            from diffusers import LTXLatentUpsamplePipeline
            up = LTXLatentUpsamplePipeline.from_pretrained('Lightricks/ltxv-spatial-upscaler-0.9.7', vae=pipe.vae,
                                                            torch_dtype=torch.bfloat16)
            lat = up(latents=lat, output_type='latent').frames
            del up; gc.collect()
            W2, H2 = a.w * 2, a.h * 2
            im2 = Image.open(a.img).convert('RGB')
            s2 = max(W2 / im2.width, H2 / im2.height)
            im2 = im2.resize((round(im2.width * s2), round(im2.height * s2)), Image.LANCZOS)
            x2, y2 = (im2.width - W2) // 2, (im2.height - H2) // 2
            cond2 = conds(W2, H2, im2.crop((x2, y2, x2 + W2, y2 + H2)))
            fr = pipe(conditions=cond2, width=W2, height=H2, latents=lat, denoise_strength=a.strength,
                      num_inference_steps=10, image_cond_noise_scale=0.025, output_type='pil', **kw).frames[0]
    export_to_video(fr, a.out, fps=24)
    print(f'{a.out}: {len(fr)} frames, gen {time.time() - t2:.0f}s, total {time.time() - t0:.0f}s')


if __name__ == '__main__':
    main()

#@@ FILE pip.py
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

#@@ FILE polish.py
#!/usr/bin/env python3
"""polish: make any AI clip (Veo, Kling, HeyGen, ours) better than it came out, on CPU, 0 credits.

  ~/.venvs/jv/bin/python social/studio/polish.py in.mp4 out.mp4 [--sr anime|general|none] [--fps 30]

  1. super-resolution: Real-ESRGAN compact net (realesr-animevideov3, built for animation; weights from the
     official Real-ESRGAN release, network re-written here, ~30 lines) x4, then area-downscaled to 1080x1920.
     720p AI video -> crisp 1080p (supersampled).
  2. true 30 fps: motion-compensated interpolation from 24 fps (no repeated frames = no judder).
  3. light grain so flat CG areas don't band after the platforms re-encode.
"""
import argparse, os, subprocess, sys
import numpy as np
import cv2
import torch
import torch.nn as nn
import torch.nn.functional as F

WDIR = os.path.expanduser('~/.cache/animate/w')
URL = 'https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/'


class SRVGG(nn.Module):
    def __init__(self, num_conv, up=4, ch=64):
        super().__init__()
        self.up = up
        b = [nn.Conv2d(3, ch, 3, 1, 1), nn.PReLU(ch)]
        for _ in range(num_conv):
            b += [nn.Conv2d(ch, ch, 3, 1, 1), nn.PReLU(ch)]
        b += [nn.Conv2d(ch, 3 * up * up, 3, 1, 1)]
        self.body = nn.Sequential(*b)

    def forward(self, x):
        return F.pixel_shuffle(self.body(x), self.up) + F.interpolate(x, scale_factor=self.up, mode='nearest')


def load_sr(kind):
    name, nc = {'anime': ('realesr-animevideov3.pth', 16), 'general': ('realesr-general-x4v3.pth', 32)}[kind]
    p = os.path.join(WDIR, name)
    if not os.path.exists(p):
        os.makedirs(WDIR, exist_ok=True)
        subprocess.run(['curl', '-sfL', '-o', p, URL + name], check=True)
    m = SRVGG(nc)
    m.load_state_dict(torch.load(p, map_location='cpu', weights_only=True)['params'])
    return m.eval()


def detail_from_ref(f, ref, prev_flow=None):
    """Generative video loses the still's fine texture (hair strands, fabric, skin). The first frame IS the still,
    so warp the still onto each frame with optical flow and add back its high frequencies wherever the warp agrees
    with the frame (moved/new content keeps the model's own pixels). BGR uint8, same size."""
    a = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY); b = cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY)
    sc = 0.5
    a2, b2 = cv2.resize(a, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA), cv2.resize(b, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
    fl = cv2.calcOpticalFlowFarneback(a2, b2, prev_flow, 0.5, 5, 25, 4, 7, 1.5,
                                      cv2.OPTFLOW_USE_INITIAL_FLOW if prev_flow is not None else 0)
    flu = cv2.resize(fl, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR) / sc
    h, w = a.shape
    xs, ys = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    ws = cv2.remap(ref, xs + flu[..., 0], ys + flu[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    c = f.astype(np.float32)
    bl = lambda x: cv2.GaussianBlur(x, (0, 0), 1.8)
    err = cv2.GaussianBlur(np.abs(bl(ws) - bl(c)).mean(2), (0, 0), 3)[..., None]
    wgt = np.exp(-err / 8.0)
    out = bl(c) + wgt * (ws - bl(ws)) + (1 - wgt) * (c - bl(c))
    return np.clip(out, 0, 255).astype(np.uint8), fl


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('inp'); ap.add_argument('out')
    ap.add_argument('--sr', default='anime'); ap.add_argument('--fps', type=int, default=30)
    ap.add_argument('--grain', type=float, default=2.5)
    ap.add_argument('--max', type=int, default=0, help='only the first N frames (what the edit uses)')
    ap.add_argument('--pre', type=int, default=0, help='downscale input to this width before x4 SR (speed)')
    ap.add_argument('--ref', help='the still the clip started from: put its fine detail back (detail transfer)')
    a = ap.parse_args()
    torch.set_num_threads(os.cpu_count() or 4)
    cap = cv2.VideoCapture(a.inp)
    fps = cap.get(cv2.CAP_PROP_FPS) or 24
    mid = a.out + '.sr.mp4'
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920',
                            '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-crf', '10', '-preset', 'fast',
                            '-pix_fmt', 'yuv444p', mid], stdin=subprocess.PIPE)
    m = load_sr(a.sr) if a.sr != 'none' else None
    i = 0
    refimg, pflow = None, None
    if a.ref:
        r = cv2.imread(a.ref)
        s_ = max(1080 / r.shape[1], 1920 / r.shape[0])
        r = cv2.resize(r, (round(r.shape[1] * s_), round(r.shape[0] * s_)), interpolation=cv2.INTER_AREA)
        oy_, ox_ = (r.shape[0] - 1920) // 2, (r.shape[1] - 1080) // 2
        refimg = np.ascontiguousarray(r[oy_:oy_ + 1920, ox_:ox_ + 1080])
    while True:
        ok, f = cap.read()
        if not ok or (a.max and i >= a.max):
            break
        if m is not None and a.pre and f.shape[1] > a.pre:
            f = cv2.resize(f, (a.pre, round(f.shape[0] * a.pre / f.shape[1] / 2) * 2), interpolation=cv2.INTER_AREA)
        if m is not None:
            x = torch.from_numpy(f[..., ::-1].copy()).permute(2, 0, 1)[None].float() / 255
            with torch.no_grad(), torch.autocast('cpu', dtype=torch.bfloat16):
                y = m(x)
            y = (y.float().clamp(0, 1)[0].permute(1, 2, 0).numpy()[..., ::-1] * 255).astype(np.uint8)
            # cover-fit to 9:16 1080x1920, area downscale = supersampled detail
            s = max(1080 / y.shape[1], 1920 / y.shape[0])
            y = cv2.resize(y, (round(y.shape[1] * s), round(y.shape[0] * s)), interpolation=cv2.INTER_AREA)
        else:
            s = max(1080 / f.shape[1], 1920 / f.shape[0])
            y = cv2.resize(f, (round(f.shape[1] * s), round(f.shape[0] * s)), interpolation=cv2.INTER_LANCZOS4)
        oy, ox = (y.shape[0] - 1920) // 2, (y.shape[1] - 1080) // 2
        y = np.ascontiguousarray(y[oy:oy + 1920, ox:ox + 1080])
        if refimg is not None:
            y, pflow = detail_from_ref(y, refimg, pflow)
        enc.stdin.write(y.tobytes())
        i += 1
    enc.stdin.close(); enc.wait()
    vf = []
    if abs(fps - a.fps) > 0.5:
        vf.append(f'minterpolate=fps={a.fps}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1')
    if a.grain > 0:
        vf.append(f'noise=alls={a.grain:g}:allf=t')
    cmd = ['ffmpeg', '-v', 'error', '-y', '-i', mid]
    if vf:
        cmd += ['-vf', ','.join(vf)]
    cmd += ['-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-an', a.out]
    subprocess.run(cmd, check=True)
    os.remove(mid)
    print(f'{a.out}: {i} frames in, {a.sr} SR, {a.fps} fps')


if __name__ == '__main__':
    main()

#@@ FILE puppet.py
#!/usr/bin/env python3
"""puppet: a talking, blinking, breathing Pixar-style Jake from 2-3 stills, locally, for 0 credits per second.

Why: an AI video clip costs ~2,181 credits for 6 s. A puppet costs the stills once (~300 each, reusable
for every video in that set) and then nothing per second, any length.

Inputs (same shot, same framing, made with "identical image, only change X" edits):
  --open    mouth open (talking)      required
  --closed  mouth closed              required
  --blink   eyes closed               optional
  --audio   voice line (wav/mp3)      drives the mouth from loudness

What it does per frame:
  1. aligns every variant to the open still (SIFT on the character, similarity fit), finds the face part that differs, feathers it
  2. mouth: optical-flow MORPH between closed and open (any amount 0..1, shapes move, no cross-fade ghost);
     openness from loudness (fast attack, quick close between words); width from voice brightness
     (ee/s = wider + flatter, oo/o = narrower + taller)
  3. head rig: tilts about the neck (alternating sides each beat), spring nod + squash on stressed words,
     eyebrow pop on stresses, idle drift; body below the neck stays put
  4. eyes: hard-cut blinks every 2-4.5 s (3 frames)
  5. body: cut out (rembg), breathing, background inpainted (2.5D parallax)
  6. camera: slow push + optional punch-in at a time
Out: 1080x1920 30 fps H.264 with the audio muxed.

Usage:
  python3 social/studio/puppet.py --open a.png --closed b.png --blink c.png --audio vo.wav out.mp4 \
      [--dur 3.0] [--lead 0.15] [--punch-at 1.4] [--debug-masks dir]
"""
import argparse, math, os, subprocess, sys, tempfile
import numpy as np
import cv2
from PIL import Image, ImageFilter

W, H, FPS = 1080, 1920, 30
M = 1.18  # work oversized so camera moves never show an edge


def cover(img, w, h):
    s = max(w / img.shape[1], h / img.shape[0])
    r = cv2.resize(img, (max(w, round(img.shape[1] * s)), max(h, round(img.shape[0] * s))), interpolation=cv2.INTER_AREA)
    y, x = (r.shape[0] - h) // 2, (r.shape[1] - w) // 2
    return r[y:y + h, x:x + w]


def load(p, w, h):
    return cover(cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB), w, h).astype(np.float32)


def raw(p):
    im = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB).astype(np.float32)
    if im.shape[1] < 2000:  # small edits: upscale so SIFT scales match better
        im = np.clip(cv2.resize(im, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC), 0, 255)
    return im


def align(base, var, roi=None):
    """Warp var onto base. Edit models often reframe (other aspect, zoom, outpaint), so match SIFT features
    on the character only, then fit a similarity (move/scale/rotate) with RANSAC."""
    g0 = cv2.cvtColor(base.astype(np.uint8), cv2.COLOR_RGB2GRAY)
    g1 = cv2.cvtColor(var.astype(np.uint8), cv2.COLOR_RGB2GRAY)
    sift = cv2.SIFT_create(6000)
    k0, d0 = sift.detectAndCompute(g0, roi)
    k1, d1 = sift.detectAndCompute(g1, None)
    m = cv2.BFMatcher().knnMatch(d1, d0, k=2)
    good = [a for a, b in m if a.distance < 0.72 * b.distance]
    if len(good) < 12:
        raise SystemExit(f'align: only {len(good)} matches, variant too different from base')
    src = np.float32([k1[g.queryIdx].pt for g in good]).reshape(-1, 1, 2)
    dst = np.float32([k0[g.trainIdx].pt for g in good]).reshape(-1, 1, 2)
    # similarity (move/scale/rotate) fitted on the head only: the face is what must line up
    A, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=3.0, maxIters=5000)
    print(f'align: {int(inl.sum())}/{len(good)} inliers')
    out = np.clip(cv2.warpAffine(var, A, (base.shape[1], base.shape[0]), flags=cv2.INTER_CUBIC,
                                 borderMode=cv2.BORDER_REPLICATE), 0, 255)
    sc = math.hypot(A[0, 0], A[0, 1])
    print(f'align: scale {sc:.3f}, shift {A[0, 2]:.0f},{A[1, 2]:.0f}')
    return out


def change_mask(base, var, region=None, grow=0.25):
    """Feathered mask of the one part that changed (mouth or eyes). Keeps only the biggest blob."""
    d = np.abs(base - var).mean(axis=2)
    d = cv2.GaussianBlur(d, (0, 0), 3)
    m = (d > 18).astype(np.uint8)
    if region is not None:
        m &= region
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m)
    if n <= 1:
        return np.zeros(m.shape, np.float32)
    keep = 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])
    x, y, w, h = stats[keep, :4]
    pad = int(max(w, h) * grow)
    box = np.zeros(m.shape, np.float32)
    box[max(0, y - pad):y + h + pad, max(0, x - pad):x + w + pad] = 1
    soft = cv2.GaussianBlur(box, (0, 0), max(5, pad * 0.3))
    return np.clip(soft * 1.8, 0, 1)[..., None]


def match_color(src, ref, mask):
    """Make the patch's colour match the base around it (edit models shift tone slightly)."""
    m = mask[..., 0] > 0.5
    if m.sum() < 50:
        return src
    out = src.copy()
    for c in range(3):
        a, b = src[..., c][m], ref[..., c][m]
        out[..., c] = (src[..., c] - a.mean()) * (b.std() / max(a.std(), 1e-3)) + b.mean()
    return np.clip(out, 0, 255)


def voice_features(audio, lead):
    """Per-frame loudness (dB), brightness (spectral centroid) and voicing from the voice track."""
    raw_ = subprocess.run(['ffmpeg', '-v', 'error', '-i', audio, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                          capture_output=True, check=True).stdout
    x = np.frombuffer(raw_, np.float32)
    x = np.concatenate([np.zeros(int(lead * 16000), np.float32), x])
    hop, win = 16000 // FPS, 1024
    nfr = len(x) // hop
    xp = np.pad(x, (win // 2, win))
    db, cen = np.zeros(nfr), np.zeros(nfr)
    fr = np.fft.rfftfreq(win, 1 / 16000)
    hann = np.hanning(win)
    for i in range(nfr):
        seg = xp[i * hop:i * hop + win] * hann
        sp = np.abs(np.fft.rfft(seg))
        db[i] = 20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9)
        band = (fr > 150) & (fr < 6000)
        cen[i] = (sp[band] * fr[band]).sum() / (sp[band].sum() + 1e-9)
    return {'db': db, 'cen': cen, 'len': len(x) / 16000 - lead}


def rig_tracks(f, n):
    """openness 0..1 (fast attack, slower release, closes between words), width -1..1, accent impulses."""
    opn, wid, acc = np.zeros(n), np.zeros(n), np.zeros(n)
    if f is None:
        return opn, wid, acc
    db = np.full(n, -120.0); cen = np.zeros(n)
    k = min(n, len(f['db'])); db[:k] = f['db'][:k]; cen[:k] = f['cen'][:k]
    top = np.percentile(db[db > -100], 95) if (db > -100).any() else -20
    lvl = np.clip((db - (top - 24)) / 22, 0, 1)
    voiced = lvl > 0.12
    tgt = np.where(voiced, 0.25 + 0.75 * lvl, 0.0)
    o = 0.0
    for i in range(n):  # attack 0.65, release 0.45 per frame: snappy opens, quick closes on consonants/pauses
        r = 0.65 if tgt[i] > o else 0.45
        o += (tgt[i] - o) * r
        opn[i] = o
    lc = np.log(cen + 1)
    if voiced.any():
        z = (lc - np.median(lc[voiced])) / (lc[voiced].std() + 1e-6)
        wid = np.where(voiced, np.clip(z * 0.6, -1, 1), 0)
        wid = np.convolve(wid, np.ones(3) / 3, 'same')
    # accents: loudness onsets (rise over ~3 frames), at least 0.3 s apart
    sm = np.convolve(db, np.ones(3) / 3, 'same')
    rise = np.maximum(0, sm - np.concatenate([[sm[0]] * 3, sm[:-3]]))
    thr = max(6.0, np.percentile(rise[voiced], 85) if voiced.any() else 6.0)
    last = -99
    for i in np.argsort(-rise):
        if rise[i] < thr:
            break
        if all(abs(i - j) >= 9 for j in np.where(acc > 0)[0]) and voiced[min(n - 1, i + 1)]:
            acc[i] = min(1.0, rise[i] / (2 * thr))
    return opn, wid, acc


def spring(impulses, k=0.1, c=0.3):
    """Damped spring kicked by impulses: overshoots and settles (secondary motion)."""
    x = v = 0.0
    out = np.zeros(len(impulses))
    for i, imp in enumerate(impulses):
        v += imp * 0.9 - k * x - c * v
        x += v
        out[i] = x
    return out


def spring_follow(target, k=0.06, c=0.38):
    x = v = 0.0
    out = np.zeros(len(target))
    for i, t in enumerate(target):
        v += k * (t - x) - c * v
        x += v
        out[i] = x
    return out


def prep_rig(open_p, closed_p, blink_p=None, face=None, cache=None):
    """Everything that depends only on the stills (alignment, masks, matte, flows). Cached to disk per set."""
    import hashlib, pickle
    key = None
    if cache:
        h = hashlib.sha1()
        for p in (open_p, closed_p, blink_p):
            if p:
                h.update(p.encode()); h.update(str(os.path.getmtime(p)).encode())
        h.update(str(face).encode()); h.update(b'v2')
        key = os.path.join(cache, f'rig-{h.hexdigest()[:12]}.pkl')
        if os.path.exists(key):
            return pickle.load(open(key, 'rb'))
    class A: pass
    a = A(); a.open, a.closed, a.blink, a.face = open_p, closed_p, blink_p, face
    WW, HH = round(W * M), round(H * M)
    base = load(a.open, WW, HH)
    # body matte first (rembg): it tells us where the head is
    from rembg import remove
    cut = np.asarray(remove(Image.fromarray(base.astype(np.uint8))))
    alpha = cut[..., 3].astype(np.float32) / 255
    head = np.zeros(base.shape[:2], np.uint8)
    if a.face:
        x0, y0, x1, y1 = [float(v) for v in a.face.split(',')]
        head[int(y0 * HH):int(y1 * HH), int(x0 * WW):int(x1 * WW)] = 1
    else:
        # head = from the top of the hair down ~1.3 head-widths, around the hair's centre column
        rows = np.where((alpha > 0.5).sum(1) > 20)[0]
        yt = rows.min()
        band = alpha[yt:yt + 60] > 0.5
        xc = np.where(band.any(0))[0].mean()
        hw = (alpha[yt + 120] > 0.5).sum() if yt + 120 < HH else WW // 5
        hw = int(np.clip(hw, WW * 0.12, WW * 0.4))
        head[yt:min(HH, yt + int(hw * 1.5)), max(0, int(xc - hw * 0.8)):int(xc + hw * 0.8)] = 1
    hy = np.where(head.any(1))[0]

    # match features on the character (hair, hoodie, jacket), never the crowd: edits regenerate the crowd
    roi = cv2.erode((alpha > 0.5).astype(np.uint8) * 255, np.ones((15, 15), np.uint8))
    closed = align(base, raw(a.closed), roi)
    eyes_m, blink = None, None
    split = int(hy.min() + 0.55 * (hy.max() - hy.min()))  # eyes above, mouth below (fallback)
    if a.blink:
        blink = align(base, raw(a.blink), roi)
        up = head.copy(); up[split:] = 0
        eyes_m = change_mask(base, blink, up)
        ey = np.where(eyes_m[..., 0] > 0.5)[0]
        if len(ey):
            split = int(ey.max())
        blink = match_color(blink, base, eyes_m)
    low = head.copy(); low[:split] = 0
    low[min(HH, hy.max() + int(0.15 * (hy.max() - hy.min()))):] = 0
    mouth_m = change_mask(base, closed, low, grow=0.45)  # big: open lip/chin must vanish fully
    closed = match_color(closed, base, mouth_m)  # tone-match inside the patch
    rig = dict(base=base.astype(np.uint8), closed=closed.astype(np.uint8),
               blink=None if blink is None else blink.astype(np.uint8), eyes_m=eyes_m, mouth_m=mouth_m,
               head=head, alpha=alpha)
    if key:
        os.makedirs(cache, exist_ok=True)
        pickle.dump(rig, open(key, 'wb'), protocol=4)
    return rig


def render(rig, out, audio=None, dur=None, lead=0.15, push=0.06, punch_at=None, seed=3, lipsync=True):
    """Render one talking shot. audio = the voice for exactly this shot (slice it first)."""
    class A: pass
    a = A(); a.audio, a.dur, a.lead, a.push, a.punch_at, a.seed, a.out = audio, dur, lead, push, punch_at, seed, out
    base = rig['base'].astype(np.float32); closed = rig['closed'].astype(np.float32)
    blink = None if rig['blink'] is None else rig['blink'].astype(np.float32)
    eyes_m, mouth_m, head, alpha = rig['eyes_m'], rig['mouth_m'], rig['head'], rig['alpha']
    HH, WW = base.shape[:2]
    hy = np.where(head.any(1))[0]
    # ---------- voice analysis: openness, mouth width, accents ----------
    if a.audio:
        feats = voice_features(a.audio, a.lead)
        dur = a.dur or (feats['len'] + a.lead + 0.35)
    else:
        feats = None
        dur = a.dur or 3.0
    n = round(dur * FPS)
    opn, wid, acc = rig_tracks(feats, n)
    if not lipsync:   # narrator mode: mouth stays in the closed smile, the voice only drives nods/brows
        acc = acc * 0.7
        opn_drive = opn.copy(); opn = np.zeros(n); wid = np.zeros(n)

    # blinks: every 2-4.5 s, 3 frames, hard cut (cartoon); one extra blink right after a big accent
    rng = np.random.default_rng(a.seed)
    eye = np.zeros(n)
    t = rng.uniform(0.6, 1.4)
    while t * FPS < n - 3:
        i0 = int(t * FPS)
        eye[i0:i0 + 3] = 1.0
        t += rng.uniform(2.0, 4.5)

    # ---------- mouth morph (optical flow between closed and open: shapes move, never cross-fade) ----------
    mm = mouth_m[..., 0]
    yy, xx = np.where(mm > 0.03)
    my0, my1, mx0, mx1 = yy.min(), yy.max() + 1, xx.min(), xx.max() + 1
    Cc, Oc = closed[my0:my1, mx0:mx1], base[my0:my1, mx0:mx1]
    gC = cv2.cvtColor(Cc.astype(np.uint8), cv2.COLOR_RGB2GRAY)
    gO = cv2.cvtColor(Oc.astype(np.uint8), cv2.COLOR_RGB2GRAY)
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_ULTRAFAST)
    dis.setFinestScale(0)
    F_co = dis.calc(gC, gO, None)   # closed(x) ~ open(x + F_co)
    F_oc = dis.calc(gO, gC, None)   # open(x)   ~ closed(x + F_oc)
    F_co = cv2.GaussianBlur(F_co, (0, 0), 3); F_oc = cv2.GaussianBlur(F_oc, (0, 0), 3)
    gy, gx = np.mgrid[0:my1 - my0, 0:mx1 - mx0].astype(np.float32)
    ys_, xs_ = np.where(mm[my0:my1, mx0:mx1] > 0.5)
    mcx, mcy = float(xs_.mean()), float(ys_.mean())
    mpatch = mouth_m[my0:my1, mx0:mx1]

    def mouth_at(o, w):
        """o: 0 closed .. 1 open; w: -1 round ('oo') .. +1 wide ('ee')."""
        o = float(np.clip(o, 0, 1))
        # forward-ish warp: sample closed at x - o*F_co, open at x - (1-o)*F_oc
        Ct = cv2.remap(Cc, (gx - o * F_co[..., 0]).astype(np.float32), (gy - o * F_co[..., 1]).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        Ot = cv2.remap(Oc, (gx - (1 - o) * F_oc[..., 0]).astype(np.float32), (gy - (1 - o) * F_oc[..., 1]).astype(np.float32), cv2.INTER_LINEAR,
                       borderMode=cv2.BORDER_REPLICATE)
        k = o * o * (3 - 2 * o)  # dissolve weight follows the shape, so the dark mouth inside grows with the jaw
        out = Ct * (1 - k) + Ot * k
        if abs(w) > 0.02:
            sx = 1 + 0.10 * w            # ee: wider, oo: narrower
            sy = 1 - 0.05 * w            # ee: flatter, oo: taller
            r = np.exp(-(((gx - mcx) / (0.55 * (mx1 - mx0))) ** 2 + ((gy - mcy) / (0.5 * (my1 - my0))) ** 2))
            out = cv2.remap(out, (gx - (gx - mcx) * (1 - 1 / sx) * r).astype(np.float32), (gy - (gy - mcy) * (1 - 1 / sy) * r).astype(np.float32),
                            cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return out

    # ---------- head rig: neck pivot, brows ----------
    hx = np.where(head.any(0))[0]
    hx0, hx1, hy0, hy1 = hx.min(), hx.max(), hy.min(), hy.max()
    hh = hy1 - hy0
    neck = (float((hx0 + hx1) / 2), float(hy1 + 0.05 * hh))
    Y, X = np.mgrid[0:HH, 0:WW].astype(np.float32)
    # weight 1 on the head, fading to 0 across the neck, and only near the head horizontally
    wv = np.clip((neck[1] + 0.10 * hh - Y) / (0.25 * hh), 0, 1)
    wh = np.clip(1 - (np.abs(X - neck[0]) - 0.75 * (hx1 - hx0)) / (0.35 * (hx1 - hx0)), 0, 1)
    whead = (wv * wv * (3 - 2 * wv)) * wh
    if eyes_m is not None:
        ey_, ex_ = np.where(eyes_m[..., 0] > 0.5)
        bcx, bcy = float(ex_.mean()), float(ey_.min() + 0.15 * (ey_.max() - ey_.min()))
        bw = 0.6 * (ex_.max() - ex_.min())
    else:
        bcx, bcy, bw = neck[0], hy0 + 0.35 * hh, 0.4 * (hx1 - hx0)
    wbrow = np.exp(-(((X - bcx) / bw) ** 2 + ((Y - bcy) / (0.18 * hh)) ** 2)).astype(np.float32)

    # spring-damped head motion driven by accents (stressed words) + slow idle drift
    pitch = spring(acc * 1.0, k=0.10, c=0.32)          # nod down on a stress, bounce back
    roll_t = np.zeros(n); side = 1
    for i0 in np.where(acc > 0)[0]:
        roll_t[i0:] = side * (1.2 + 0.8 * acc[i0]); side = -side   # tilt alternates sides each phrase beat
    roll = spring_follow(roll_t * (acc.max() > 0), k=0.06, c=0.38)
    idle_r = 0.5 * np.sin(2 * np.pi * np.arange(n) / FPS / 4.3) + 0.3 * np.sin(2 * np.pi * np.arange(n) / FPS / 2.1 + 1)
    idle_y = 2.0 * np.sin(2 * np.pi * np.arange(n) / FPS / 3.3)
    brow = spring(acc * 1.0, k=0.14, c=0.40)            # eyebrow pop on stresses
    pitch = pitch / max(1.0, np.abs(pitch).max())
    brow = np.clip(brow / max(1.0, np.abs(brow).max()), -0.3, 1)

    # ---------- body layer: cut out once, inpaint background ----------
    hard = (cv2.dilate((alpha > 0.08).astype(np.uint8), np.ones((25, 25), np.uint8)) * 255)
    sm = (WW // 3, HH // 3)
    bg = cv2.inpaint(cv2.resize(base.astype(np.uint8), sm), cv2.resize(hard, sm, interpolation=cv2.INTER_NEAREST),
                     9, cv2.INPAINT_TELEA)
    bg = cv2.GaussianBlur(cv2.resize(bg, (WW, HH), interpolation=cv2.INTER_CUBIC), (0, 0), 3).astype(np.float32)
    hm = cv2.GaussianBlur(hard.astype(np.float32) / 255, (0, 0), 6)[..., None]
    bg = bg * hm + base * (1 - hm)
    soft_a = cv2.GaussianBlur(cv2.erode(alpha, np.ones((5, 5), np.uint8)), (0, 0), 1.5)
    ys, xs = np.where(alpha > 0.5)
    pivot = (float(xs.mean()), float(ys.max())) if len(ys) else (WW / 2, HH)

    tmp = tempfile.mkdtemp()
    silent = os.path.join(tmp, 'v.mp4')
    proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                             '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16',
                             '-pix_fmt', 'yuv420p', silent], stdin=subprocess.PIPE)
    dx_n, dy_n = X - neck[0], Y - neck[1]
    for i in range(n):
        tt = i / FPS
        # face: morphed mouth + blink
        face = base.copy()
        mo = mouth_at(opn[i], wid[i])
        face[my0:my1, mx0:mx1] = face[my0:my1, mx0:mx1] * (1 - mpatch) + mo * mpatch
        if eyes_m is not None and eye[i] > 0:
            face = face * (1 - eyes_m) + blink * eyes_m
        # head deform (dest -> source map): tilt about the neck, nod (drop + squash), brow lift
        th = math.radians(roll[i] + idle_r[i])
        c_, s_ = math.cos(th), math.sin(th)
        rx = neck[0] + c_ * dx_n + s_ * dy_n - X
        ry = neck[1] - s_ * dx_n + c_ * dy_n - Y
        nod_px = 0.035 * hh * pitch[i] + idle_y[i]
        sq = 1 - 0.012 * pitch[i]                                   # tiny squash on the nod
        ry2 = ry - nod_px + (Y - neck[1]) * (1 / sq - 1)
        lift = 0.022 * hh * brow[i] * (1 + 0.15 * opn[i])
        mapx = X + whead * rx
        mapy = Y + whead * ry2 + wbrow * lift * whead
        mapx, mapy = mapx.astype(np.float32), mapy.astype(np.float32)
        face_d = cv2.remap(face, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        alpha_d = cv2.remap(soft_a, mapx, mapy, cv2.INTER_LINEAR)
        # body: breathing about the desk line
        breathe = 1 + 0.007 * math.sin(2 * math.pi * tt / 2.8)
        A = cv2.getRotationMatrix2D(pivot, 0.25 * math.sin(2 * math.pi * tt / 5.1), breathe)
        fg = cv2.warpAffine(face_d, A, (WW, HH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        fa = cv2.warpAffine(alpha_d, A, (WW, HH), flags=cv2.INTER_LINEAR)[..., None]
        e = (lambda x: x * x * (3 - 2 * x))(i / max(1, n - 1))
        Bm = cv2.getRotationMatrix2D((WW / 2, HH / 2), 0, 1 + a.push * 0.5 * e)
        bgf = cv2.warpAffine(bg, Bm, (WW, HH), borderMode=cv2.BORDER_REPLICATE)
        frame = bgf * (1 - fa) + fg * fa
        zoom = 1 + a.push * e
        if a.punch_at is not None:
            zoom *= 1 + 0.10 / (1 + math.exp(-6 * (tt - a.punch_at) / 0.12))
        Cm = cv2.getRotationMatrix2D((WW / 2, HH * 0.42), 0, zoom)
        frame = cv2.warpAffine(frame, Cm, (WW, HH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        y0, x0 = (HH - H) // 2, (WW - W) // 2
        proc.stdin.write(np.clip(frame[y0:y0 + H, x0:x0 + W], 0, 255).astype(np.uint8).tobytes())
    proc.stdin.close()
    if proc.wait():
        sys.exit('ffmpeg failed')
    if a.audio:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', silent, '-itsoffset', str(a.lead), '-i', a.audio,
                        '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                        '-af', 'apad', '-t', f'{dur:.3f}', a.out], check=True)
    else:
        os.replace(silent, a.out)
    print(f'{a.out}: {dur:.2f}s, mouth mean open {opn.mean():.2f}, accents {int((acc > 0).sum())}, '
          f'blinks {int((eye == 1).sum()) // 3}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--open', required=True); ap.add_argument('--closed', required=True)
    ap.add_argument('--blink'); ap.add_argument('--audio')
    ap.add_argument('--dur', type=float); ap.add_argument('--lead', type=float, default=0.15)
    ap.add_argument('--punch-at', type=float); ap.add_argument('--push', type=float, default=0.06)
    ap.add_argument('--face', help='x0,y0,x1,y1 fractions of the head box (auto if missing)')
    ap.add_argument('--seed', type=int, default=3); ap.add_argument('--debug-masks')
    a = ap.parse_args()
    rig = prep_rig(a.open, a.closed, a.blink, a.face, cache=os.path.expanduser('~/.cache/puppet'))
    render(rig, a.out, a.audio, a.dur, a.lead, a.push, a.punch_at, a.seed)


if __name__ == '__main__':
    main()


#@@ FILE qa.py
#!/usr/bin/env python3
"""Automated part of social/RUBRIC.md (the robot items: B1, C5, C6, D2, E1, E2).
Usage:
  python3 qa.py video.mp4 [--kind story|punch] [--sheet out.jpg]
  python3 qa.py --slides tiktok|instagram|pinterest img1.jpg img2.jpg ...
Prints PASS/FAIL per item and exits 1 if anything fails. --sheet writes a 2 s contact sheet
for the human/visual items (C1-C4, E3). Needs ffmpeg/ffprobe and Pillow."""
import sys, json, subprocess, re

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)

def fps(f):
    o = json.loads(run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=avg_frame_rate', '-of', 'json', f]).stdout)
    n, d = (o['streams'][0]['avg_frame_rate'] + '/1').split('/')[:2]
    return float(n) / float(d or 1) if float(d or 1) else 0.0

def probe(f):
    o = json.loads(run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=width,height,codec_type', '-of', 'json', f]).stdout)
    v = [s for s in o['streams'] if s['codec_type'] == 'video'][0]
    return float(o['format']['duration']), v['width'], v['height'], any(s['codec_type'] == 'audio' for s in o['streams'])

def first_frame_brightness(f):
    from PIL import Image, ImageStat
    import io
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '0.05', '-i', f, '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
    im = Image.open(io.BytesIO(raw)).convert('L'); st = ImageStat.Stat(im)
    return st.mean[0], st.stddev[0], st.extrema[0][1]

def loudness(f):
    e = run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-']).stderr
    i = re.findall(r'I:\s+(-?[\d.]+) LUFS', e); p = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)
    return (float(i[-1]) if i else None), (float(p[-1]) if p else None)

def frozen(f, dur):
    e = run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-vf', 'freezedetect=n=0.002:d=2.5', '-map', '0:v', '-f', 'null', '-']).stderr
    starts = [float(x) for x in re.findall(r'freeze_start: ([\d.]+)', e)]
    ends = [float(x) for x in re.findall(r'freeze_end: ([\d.]+)', e)]
    out = []
    for k, s in enumerate(starts):
        en = ends[k] if k < len(ends) else dur
        out.append((round(s, 2), round(en, 2)))
    return out

def video(f, kind='story', sheet=None):
    res = []
    dur, w, h, has_a = probe(f)
    res.append(('C5 size 1080x1920', (w, h) == (1080, 1920), f'{w}x{h}'))
    r = fps(f)  # TikTok rejects < 23 fps (7 uploads failed Dec 2, 2026 at 15-20 fps); 15 fps also looks choppy
    res.append(('C6 frame rate 29-60 fps', 29 <= r <= 60, f'{r:.2f} fps'))
    lo, hi = (25, 60) if kind == 'story' else (8, 30)
    res.append((f'E2 length {lo}-{hi}s', lo <= dur <= hi, f'{dur:.1f}s'))
    m, sd, mx = first_frame_brightness(f)
    # lit = bright overall, OR a deliberate dark design with crisp bright text (fade-ins/black frames fail both)
    res.append(('B1 first frame lit', m >= 25 or (sd >= 30 and mx >= 240), f'mean {m:.0f}, contrast {sd:.0f}, max {mx}'))
    fr = frozen(f, dur)
    # a short end card (<=1.5 s) at the very end is allowed; any other freeze of 2.5 s+ fails
    bad = [x for x in fr if not (x[1] >= dur - 0.1 and x[1] - x[0] <= 1.5)]
    res.append(('E1 no dead air >2.5s', not bad, 'none' if not bad else ', '.join(f'{a}-{b}s' for a, b in bad)))
    if has_a:
        I, P = loudness(f)
        ok = I is not None and -18 <= I <= -10 and P is not None and P <= -0.5
        res.append(('D2 loudness/peak', ok, f'{I} LUFS, peak {P} dBFS'))
    else:
        res.append(('D2 loudness/peak', False, 'no audio track'))
    if sheet:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-vf', 'fps=0.5,scale=216:384,tile=8x4', '-frames:v', '1', sheet])
    return res

def slides(platform, files):
    from PIL import Image
    want = {'tiktok': (1080, 1920), 'instagram': (1080, 1350), 'pinterest': (1000, 1500)}[platform]
    res = []
    for f in files:
        s = Image.open(f).size
        res.append((f'C5 {f.split("/")[-1]} {want[0]}x{want[1]}', s == want, f'{s[0]}x{s[1]}'))
    n = len(files)
    if platform != 'pinterest':
        res.append(('E2 carousel 3-10 slides', 3 <= n <= 10, f'{n} slides'))
    return res

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        print(__doc__); sys.exit(2)
    if a[0] == '--slides':
        r = slides(a[1], a[2:])
    else:
        kind = a[a.index('--kind') + 1] if '--kind' in a else 'story'
        sheet = a[a.index('--sheet') + 1] if '--sheet' in a else None
        r = video(a[0], kind, sheet)
    for name, ok, info in r:
        print(f"{'PASS' if ok else 'FAIL'}  {name:28} {info}")
    fails = sum(1 for _, ok, _ in r if not ok)
    print('AUTO CHECKS: ' + ('ALL PASS (now score the visual/human items)' if not fails else f'{fails} FAIL -> not postable'))
    sys.exit(1 if fails else 0)

#@@ FILE radar.py
#!/usr/bin/env python3
"""Radar: M&A Prep's own short-form intelligence engine (replaces vidIQ; Bekir, Dec 7 2026).

Free public data only (yt-dlp). Facts and patterns only: never copy anyone's script, footage or wording.

  python3 social/studio/radar.py scan            # full scan -> social/radar/<date>.md (+ .json, stats.json)
  python3 social/studio/radar.py score "Title A" "Title B"   # grade titles/hooks vs what's winning now
  python3 social/studio/radar.py ideas           # our winning idea types x hooks breaking out now
  python3 social/studio/radar.py keywords "investment banking" "superday"   # demand: autocomplete + median views
  python3 social/studio/radar.py creator @handle [@handle ...]   # TikTok creators as leads (free, no vidIQ): followers, email (bio or link page),
                                                 # last post, median views, most-saved clips of 60 days, paid deals, rival deals (--json for data)

What `scan` does (what vidIQ shows, plus what it doesn't):
  1. Channel pool = social/scout-accounts.json (youtube + radar_pool). Auto-discovery adds finance channels
     found by keyword search whose Shorts shelf is real (>= 10 Shorts, median >= 300 views). Pool grows every run.
  2. Reads each channel's last 40 Shorts. Outlier = views / that channel's median (vidIQ's core metric).
  3. Enriches the top outliers with upload date, likes, comments: views/day, like rate, comment rate and an
     age-adjusted score (a 3-day-old 4x beats a 90-day-old 4x). vidIQ doesn't age-adjust Shorts.
  4. Hook DNA: lift of each hook type (median outlier with the tag / overall median) and the openers that win.
  5. Spoken hooks: first words said in the top outliers (auto captions), because Shorts hooks are spoken,
     not titled. For pattern study only.
"""
import concurrent.futures as cf, datetime as dt, json, math, os, re, shutil, statistics, subprocess, sys, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
ACC = os.path.join(ROOT, 'social', 'scout-accounts.json')
OUT = os.path.join(ROOT, 'social', 'radar')
STATS = os.path.join(OUT, 'stats.json')
KEYWORDS = ["investment banking", "finance major", "finance internship", "wall street analyst", "private equity",
            "banking interview", "day in the life investment banker", "superday", "target school finance",
            "finance student", "stock market explained", "ipo explained", "hedge fund", "corporate finance career",
            "finance bro", "wall street salary"]
FIN = re.compile(r"financ|bank|wall st|invest|stock|market|equity|hedge|trader|trading|analyst|money|ipo|m&a|"
                 r"merger|valuation|dcf|lbo|vc\b|venture|consult|career|intern|salary|econ|wealth|cfa|cpa", re.I)
NOT_US = re.compile(r'₹|rupee|\brbi\b|\bsbi\b|sensex|nifty|crore|lakh|aadhaar|\bupi\b|zerodha', re.I)
TAGS = [
    ('number-first', r'^\W*(\$?\d|top \d|#\d)|\b\d{1,2}:\d\d\b'),
    ('money', r'\$\d|\d+k\b|million|billion|salary|paid|bonus|makes|earn|rich|broke'),
    ('hype', r'\b(insane|crazy|really|actually|secret|shocking|wild|unbelievable)\b|!'),
    ('emoji/CAPS', r'[\U0001F300-\U0001FAFF]|\b[A-Z]{4,}\b'),
    ('question', r'\?|^(why|how|what|which|would|can|is|do|does|who)\b'),
    ('conflict', r'\b(wrong|mistake|never|stop|lie|myth|truth|nobody|worst|fail|trap|scam|regret|hate|vs)\b'),
    ('list/rank', r'\b(top|rank|ranked|ranking|tier|best|worst)\b|\b\d+ (things|ways|reasons|mistakes|tips|jobs|questions|schools)\b'),
    ('you/POV', r'\b(you|your|pov)\b'),
    ('career moment', r'interview|superday|recruit|internship|intern\b|resume|first day|day in the life|analyst|offer|\bvp\b|\bmd\b|banker|banking|boss|weekend|all.?nighter|wall street|deal|pitch'),
    ('humor', r'😂|🤣|💀|\bfunny\b|\bmeme\b|\bwhen (your|you|the)\b|\bpov\b|\bbro\b|be like'),
    ('story', r'\b(i|my|he|she|this guy|this kid|jake)\b.*\b(was|got|quit|lost|made|turned|ruined|texts|asked|said|tried)\b'),
    ('school', r'harvard|wharton|stanford|ivy|ucla|nyu|stern|ross|michigan|college|university|school'),
]


def tags_of(t):
    return [n for n, p in TAGS if re.search(p, t if n == 'emoji/CAPS' else t.lower())]


def ytdlp(args, timeout=120):
    if not shutil.which('yt-dlp'):   # fresh cloud containers do not have it
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'yt-dlp'], capture_output=True)
    try:
        out = subprocess.run(["yt-dlp", "--no-warnings", "-j", *args], capture_output=True, text=True,
                             timeout=timeout).stdout
    except subprocess.TimeoutExpired:
        return []
    rows = []
    for ln in out.splitlines():
        try:
            rows.append(json.loads(ln))
        except json.JSONDecodeError:
            pass
    return rows


# Tools that sell what M&A Prep sells. A creator already paid by one of these is not a partner lead.
RIVALS = re.compile(r"wall ?street ?oasis|\bwso\b|wall ?street ?prep|breaking ?into ?wall ?street|\bbiws\b|\brareliquid\b|"
                    r"peak ?frameworks|training ?the ?street|wall ?street ?mastermind|ib ?vine|corporate ?finance ?institute|\bcfi\b|"
                    r"10x ?ebitda|leland|superday ?ai|wallstreetguide", re.I)
PAID = re.compile(r"#ad\b|#sponsored|partner\b|partner(ed|ing|ship)? with|paid partnership|% off|link in (my )?bio|use (my )?code", re.I)
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")


def creator_facts(handle, bio, followers, clips, today):
    """Pure: one TikTok creator as a lead. clips = [{id, title, view_count, save_count}], newest first."""
    rows = []
    for c in clips:
        d = dt.datetime.fromtimestamp(int(c['id']) >> 32, dt.timezone.utc).date()   # TikTok ids carry the post time
        rows.append({'date': str(d), 'age': (today - d).days, 'views': c.get('view_count') or 0, 'saves': c.get('save_count') or 0,
                     'text': (c.get('title') or '').replace('\n', ' '), 'url': f"https://www.tiktok.com/@{handle}/video/{c['id']}"})
    rows.sort(key=lambda r: r['date'], reverse=True)
    recent = [r for r in rows if r['age'] <= 60]
    email = EMAIL.search(bio or '')
    return {'handle': handle, 'followers': followers, 'bio': bio, 'email': email.group(0) if email else '',
            'last_post': rows[0]['date'] if rows else '', 'median_views': int(statistics.median([r['views'] for r in rows])) if rows else 0,
            'top_saved': sorted(recent, key=lambda r: r['saves'], reverse=True)[:3],
            'paid': [r for r in recent if PAID.search(r['text'])][:4],
            'rivals': [r for r in rows if r['age'] <= 120 and RIVALS.search(r['text'])]}


NOT_THEIRS = re.compile(r"linktr\.?ee|beacons|stan\.store|sentry|example\.|wixpress|godaddy|squarespace|shopify|\.(png|jpe?g|webp|gif|svg|js|css)$|^(support|help|privacy|legal|abuse|noreply|no-reply|you|your|name|email|user|yourname|your\.?email)@|@(school|university|college|domain|email|yourschool)\.", re.I)


def page_email(html):
    """Pure: the address a creator shows on their own link page ('' when none). mailto: links first, then plain text."""
    page = (html or '').replace('\\u0040', '@').replace('%40', '@').replace('&#64;', '@')
    for found in (re.findall(r'mailto:([^"\'?&<>\\\s]+)', page, re.I), EMAIL.findall(re.sub(r'(?is)<(script|style).*?</\1>', ' ', page))):
        for e in found:
            m = EMAIL.fullmatch(e.strip())
            if m and not NOT_THEIRS.search(e):
                return e.strip()
    return ''


def creator(handles, n=40, need_email=False):
    """need_email: do not read the clips of someone who shows no address (most of them), so a big search takes minutes, not an hour."""
    def one(h):
        h = h.strip().lstrip('@').split('?')[0].rstrip('/').split('@')[-1].split('/')[0]
        ua = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
        get = lambda u: subprocess.run(['curl', '-sL', '-m', '25', '-A', ua, '--', u], capture_output=True, text=True, errors='ignore').stdout
        bio, fol, link = '', 0, ''
        for path in (f'@{h}', f'embed/@{h}', f'@{h}', f'embed/@{h}'):   # public pages: bio + follower count. TikTok sometimes answers empty, so try again
            page = get(f'https://www.tiktok.com/{path}')
            m = re.search(r'"signature":("(?:[^"\\]|\\.)*")', page); bio = json.loads(m.group(1)) if m else bio
            m = re.search(r'"followerCount":(\d+)', page); fol = int(m.group(1)) if m else fol
            m = re.search(r'"bioLink":\{"link":("(?:[^"\\]|\\.)*")', page); link = json.loads(m.group(1)) if m else link
            if bio or fol:
                break
            time.sleep(1.5)
        # Their link page says who already pays them (Dec 27: a creator with a clean feed had "15% off Wall Street Prep" there)
        if link and not re.match(r'https?://', link):
            link = 'https://' + link
        lp = get(link) if link else ''
        seen = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', re.sub(r'(?is)<(script|style).*?</\1>', ' ', lp)))
        hit = RIVALS.search(seen); page_says = seen[max(0, hit.start() - 40):hit.end() + 40].strip() if hit else ''
        in_bio = EMAIL.search(bio or ''); on_page = '' if in_bio else page_email(lp)
        def done(f):
            f['email'] = f['email'] or on_page
            f['email_url'] = '' if not f['email'] else f'https://www.tiktok.com/@{h}' if in_bio else link
            f['link'], f['link_read'] = link, len(seen.strip()) > 200 and 'you have been blocked' not in seen.lower()
            if page_says:
                f['rivals'].insert(0, {'date': 'link page', 'text': page_says, 'url': link})
            return f
        if need_email and not in_bio and not on_page:
            return done(creator_facts(h, bio, fol, [], dt.date.today()))
        clips = ytdlp(['--flat-playlist', '--playlist-end', str(n), f'https://www.tiktok.com/@{h}'], 90)
        f = creator_facts(h, bio, fol, clips, dt.date.today())
        # list titles are cut short: read the full caption of the clips that matter (newest 6 + most saved)
        want = {c['id'] for c in clips[:6]} | {r['url'].rsplit('/', 1)[1] for r in f['top_saved']}
        for c in clips:
            if c['id'] in want and (c.get('title') or '').endswith('...'):
                full = ytdlp([f"https://www.tiktok.com/@{h}/video/{c['id']}"], 60)
                if full and full[0].get('description'):
                    c['title'] = full[0]['description']
        return done(creator_facts(h, bio, fol, clips, dt.date.today()))
    with cf.ThreadPoolExecutor(5) as ex:
        return list(ex.map(one, handles))


def load(p, d):
    try:
        return json.load(open(p))
    except Exception:
        return d


def chan_key(c):
    return c.get('id') or c.get('handle')


def chan_url(c):
    return f"https://www.youtube.com/channel/{c['id']}" if c.get('id') else f"https://www.youtube.com/@{c['handle']}"


def shorts_of(c, n=40):
    rows = ytdlp(["--flat-playlist", "--playlist-end", str(n), chan_url(c) + "/shorts"], timeout=90)
    return [{'id': r['id'], 'title': r.get('title') or '', 'views': r.get('view_count') or 0} for r in rows if r.get('id')]


def discover(pool_keys):
    def one(kw):
        return ytdlp(["--flat-playlist", "--playlist-end", "30", f"ytsearch30:{kw}"], timeout=90)
    found = {}
    with cf.ThreadPoolExecutor(4) as ex:
        for rows in ex.map(one, KEYWORDS):
            for r in rows:
                cid = r.get('channel_id')
                if cid and cid not in pool_keys and FIN.search((r.get('title') or '') + ' ' + (r.get('channel') or '')):
                    found[cid] = {'id': cid, 'handle': (r.get('uploader_id') or '').lstrip('@') or r.get('channel'),
                                  'name': r.get('channel')}
    return list(found.values())


def rss(cid):
    """Official YouTube RSS: last 15 uploads with publish date, views and likes (1 light request per channel)."""
    import urllib.request
    from xml.etree import ElementTree as ET
    ns = {'a': 'http://www.w3.org/2005/Atom', 'm': 'http://search.yahoo.com/mrss/', 'yt': 'http://www.youtube.com/xml/schemas/2015'}
    try:
        req = urllib.request.Request(f'https://www.youtube.com/feeds/videos.xml?channel_id={cid}', headers={'User-Agent': 'Mozilla/5.0'})
        root = ET.fromstring(urllib.request.urlopen(req, timeout=20).read())
    except Exception:
        return {}
    out = {}
    for e in root.findall('a:entry', ns):
        com = e.find('m:group/m:community', ns)
        st = com.find('m:statistics', ns) if com is not None else None
        sr = com.find('m:starRating', ns) if com is not None else None
        out[e.findtext('yt:videoId', '', ns)] = {'pub': e.findtext('a:published', '', ns)[:10],
                                                 'views': int(st.get('views', 0)) if st is not None else 0,
                                                 'likes': int(sr.get('count', 0)) if sr is not None else None}
    return out


def enrich(v, feed):
    f = feed.get(v['id'])
    if not f:
        return v
    if f['views']:
        v['views'] = f['views']
    age = max(1, (dt.date.today() - dt.date.fromisoformat(f['pub'])).days)
    v.update(upload=f['pub'], age=age, vpd=round(v['views'] / age), likes=f['likes'])
    v['adj'] = round(v['score'] * (max(1.0, (30 / age) ** 0.5) if age < 30 else (90 / age) ** 0.25 if age > 90 else 1.0), 1)
    if f['likes'] and v['views']:
        v['like_rate'] = round(100 * f['likes'] / v['views'], 2)
    return v


def spoken_hook(vid):
    tmp = f"/tmp/radar_{vid}"
    subprocess.run(["yt-dlp", "--no-warnings", "-q", "--js-runtimes", "node", "--skip-download", "--write-auto-subs", "--sub-langs", "en.*",
                    "--sub-format", "vtt", "-o", tmp, f"https://www.youtube.com/shorts/{vid}"],
                   capture_output=True, timeout=60)
    for f in os.listdir('/tmp'):
        if f.startswith(f"radar_{vid}") and f.endswith('.vtt'):
            txt = open('/tmp/' + f, errors='ignore').read()
            os.remove('/tmp/' + f)
            words, seen = [], set()
            for ln in txt.splitlines():
                ln = re.sub(r'<[^>]+>', '', ln).strip()
                if not ln or '-->' in ln or ln.startswith(('WEBVTT', 'Kind:', 'Language:')) or ln in seen:
                    continue
                seen.add(ln)
                words += ln.split()
                if len(words) >= 14:
                    break
            return ' '.join(words[:14])
    return ''


def scan(argv):
    acc = load(ACC, {'youtube': []})
    acc.setdefault('radar_pool', [])
    pool = acc['youtube'] + acc['radar_pool']
    keys = {chan_key(c) for c in pool}
    if '--no-discover' not in argv:
        new = discover(keys)
        print(f"discovery: {len(new)} candidate finance channels", file=sys.stderr)
    else:
        new = []
    cand = pool + new
    with cf.ThreadPoolExecutor(4) as ex:
        shelves = list(ex.map(shorts_of, cand))
    rows, kept_new = [], 0
    for c, sh in zip(cand, shelves):
        views = [s['views'] for s in sh if s['views']]
        if len(views) < 10:
            continue
        med = statistics.median(views)
        titles = [x['title'] for x in sh]
        fin = sum(bool(FIN.search(t)) for t in titles) / max(1, len(titles))
        latin = sum(ch.isascii() for t in titles for ch in t) / max(1, sum(len(t) for t in titles))
        if med < 300 or fin < 0.25 or latin < 0.85:
            if c in acc['radar_pool']:
                acc['radar_pool'].remove(c)
            continue
        if c in new:
            acc['radar_pool'].append({'id': c['id'], 'handle': c.get('handle'), 'name': c.get('name')})
            kept_new += 1
        name = c.get('name') or c.get('handle')
        for s in sh:
            t = s['title']
            if t and (sum(ch.isascii() for ch in t) / len(t) < 0.9 or NOT_US.search(t)):
                continue  # our audience is US students: skip non-English and India-market titles
            if s['views']:
                rows.append({**s, 'who': name, 'cid': c.get('id'), 'median': int(med), 'score': round(s['views'] / med, 2),
                             'tags': tags_of(s['title'])})
    json.dump(acc, open(ACC, 'w'), indent=1)
    if not rows:
        print("no data (YouTube blocked?)")
        return 1
    chans = len({r['who'] for r in rows})
    print(f"{len(rows)} shorts from {chans} channels (+{kept_new} new to pool)", file=sys.stderr)

    # hook DNA: lift per tag
    base = statistics.median(r['score'] for r in rows)
    base_hr = sum(r['score'] >= 3 for r in rows) / len(rows)
    lift = {}
    for name, _ in TAGS + [('plain', '')]:
        s = [r['score'] for r in rows if (name in r['tags'] if name != 'plain' else not r['tags'])]
        if len(s) >= 8:
            hr = sum(x >= 3 for x in s) / len(s)
            lift[name] = {'n': len(s), 'median': round(statistics.median(s), 2), 'hit_rate': round(100 * hr, 1),
                          'lift': round(hr / max(base_hr, 1e-6), 2)}
    hits = sorted([r for r in rows if r['score'] >= 3 and r['views'] >= 10000], key=lambda r: -r['score'])
    openers = {}
    for r in hits:
        o = ' '.join(re.sub(r'[^\w$# ]', '', r['title'].lower()).split()[:2])
        if o:
            openers[o] = openers.get(o, 0) + 1
    lens_hit = [len(r['title'].split()) for r in hits] or [0]
    lens_all = [len(r['title'].split()) for r in rows]

    top = hits[:120]
    cids = {r['cid'] for r in top if r.get('cid')}
    with cf.ThreadPoolExecutor(6) as ex:
        feeds = dict(zip(cids, ex.map(rss, cids)))
    top = [enrich(r, feeds.get(r.get('cid'), {})) for r in top]
    fresh = sorted([r for r in top if r.get('age', 999) <= 60], key=lambda r: -r.get('adj', r['score']))
    with cf.ThreadPoolExecutor(2) as ex:
        hooks = list(ex.map(spoken_hook, [r['id'] for r in fresh[:12]]))
    for r, h in zip(fresh[:12], hooks):
        r['spoken'] = h
    eng = [r['like_rate'] for r in top if r.get('like_rate')]

    stats = {'date': dt.date.today().isoformat(), 'base': base, 'lift': lift, 'len_hit': statistics.median(lens_hit),
             'len_all': statistics.median(lens_all), 'channels': chans, 'shorts': len(rows)}
    os.makedirs(OUT, exist_ok=True)
    json.dump(stats, open(STATS, 'w'), indent=1)
    day = stats['date']
    json.dump({'stats': stats, 'top': top, 'rows': rows}, open(os.path.join(OUT, f'{day}.json'), 'w'))

    L = [f"# Radar {day}", f"{len(rows):,} Shorts from {chans} finance channels (+{kept_new} new this run). "
         f"Outlier = views / channel's median Shorts views. {len(hits)} outliers >= 3x and >= 10K views.",
         "", "Patterns only. Never copy anyone's script, footage or wording.", "",
         "## 1. Breaking now (last 60 days, age-adjusted)",
         "| Adj score | Raw | Views | Views/day | Likes % | Age (d) | Channel | Title | Spoken hook (study only) | Link |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for r in fresh[:20]:
        L.append(f"| {r.get('adj', '')}x | {r['score']}x | {r['views']:,} | {r.get('vpd', 0):,} | {r.get('like_rate', '')} | "
                 f"{r.get('age', '')} | {r['who']} | {r['title'][:70].replace('|', '/')} | {r.get('spoken', '')[:80].replace('|', '/')} | "
                 f"youtube.com/shorts/{r['id']} |")
    L += ["", "## 2. Hook DNA (what lifts a Short above its channel's normal)",
          "| Hook type | Shorts | Median outlier | Lift (hit rate vs all) | Hit rate (>= 3x) |", "|---|---|---|---|---|"]
    for k, v in sorted(lift.items(), key=lambda x: -x[1]['lift']):
        L.append(f"| {k} | {v['n']} | {v['median']}x | {v['lift']}x | {v['hit_rate']}% |")
    L += ["", f"Title length: outliers median {stats['len_hit']} words vs {stats['len_all']} for all."
          + (f" Like rate on top outliers: median {statistics.median(eng)}%." if eng else ""),
          "", "**Winning openers (first 2 words of outlier titles):** " +
          ', '.join(f"\"{k}\" x{n}" for k, n in sorted(openers.items(), key=lambda x: -x[1])[:12] if n >= 2),
          "", "## 3. All-time outliers in the pool", "| Score | Views | Channel (median) | Title | Tags | Link |", "|---|---|---|---|---|---|"]
    for r in hits[:25]:
        L.append(f"| {r['score']}x | {r['views']:,} | {r['who']} ({r['median']:,}) | {r['title'][:70].replace('|', '/')} | "
                 f"{', '.join(r['tags']) or '-'} | youtube.com/shorts/{r['id']} |")
    L += ["", "## 4. Ideas for us", *ideas_lines(stats)]
    path = os.path.join(OUT, f'{day}.md')
    open(path, 'w').write('\n'.join(L) + '\n')
    print(path)
    return 0


def our_winners():
    try:
        txt = open(os.path.join(ROOT, 'social', 'winners.md')).read()
    except OSError:
        return []
    m = re.findall(r'\|\s*\d+\s*\|\s*\*\*(.+?)\*\*.*?\|\s*~?([\d,]+)', txt)
    return [(n.strip(), int(v.replace(',', ''))) for n, v in m]


def ideas_lines(stats):
    lift = stats.get('lift', {})
    hot = [k for k, v in sorted(lift.items(), key=lambda x: -x[1]['lift']) if v['lift'] > 1 and k != 'plain'][:4]
    ours = [n for n, _ in our_winners()][:3] or ['Jake character stories', 'RANKED schools', 'Live market news']
    out = []
    i = 0
    for o in ours:
        for h in hot[:2]:
            i += 1
            out.append(f"{i}. {o} + **{h}** hook (lift {lift[h]['lift']}x)")
    out.append(f"{i + 1}. Test slot: copy the FORMAT of the #1 'breaking now' outlier with our own facts and words.")
    return out


def score(titles):
    st = load(STATS, None)
    if not st:
        print("run `radar.py scan` first")
        return 1
    lift = st['lift']
    for t in titles:
        tg = tags_of(t)
        ls = [lift[x]['lift'] for x in tg if x in lift] or [lift.get('plain', {}).get('lift', 1.0)]
        mult = math.exp(sum(math.log(max(x, .05)) for x in ls) / len(ls))
        n = len(t.split())
        if abs(n - st['len_hit']) > 4:
            mult *= 0.85
        grade = max(0, min(100, round(50 + 35 * math.log2(max(mult, .01)))))
        missing = [k for k, v in sorted(lift.items(), key=lambda x: -x[1]['lift']) if k not in tg and v['lift'] > 1.1 and k != 'plain'][:3]
        print(f"{grade:>3}/100  x{mult:.2f}  \"{t}\"\n        tags: {', '.join(tg) or 'plain'}" +
              (f" | try adding: {', '.join(missing)}" if missing else '') + f" | length {n} words (winners ~{st['len_hit']:.0f})")
    return 0


def keywords(seeds):
    """Demand check (vidIQ's keyword tool, free): YouTube autocomplete = what people actually type.
    For each suggestion, the top 10 results' median views = how much demand the topic has."""
    import urllib.request, urllib.parse
    for seed in seeds:
        url = 'https://suggestqueries.google.com/complete/search?client=firefox&ds=yt&q=' + urllib.parse.quote(seed)
        try:
            sug = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=15).read().decode('utf-8', 'ignore'))[1][:8]
        except Exception as e:
            print(f"{seed}: autocomplete failed ({e})")
            continue
        def demand(q):
            v = [r.get('view_count') or 0 for r in ytdlp(["--flat-playlist", "--playlist-end", "10", f"ytsearch10:{q}"], timeout=60)]
            return int(statistics.median(v)) if v else 0
        with cf.ThreadPoolExecutor(4) as ex:
            dem = list(ex.map(demand, sug))
        print(f"\n{seed}")
        for i, (q, d) in enumerate(sorted(zip(sug, dem), key=lambda x: -x[1])):
            print(f"  {d:>12,}  {q}")
    return 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'creator':
        out = creator([x for x in a[1:] if not x.startswith('--')], need_email='--need-email' in a)
        if '--json' in a:
            print(json.dumps(out, ensure_ascii=False, indent=1)); sys.exit()
        for f in out:
            print(f"\n@{f['handle']}  {f['followers']:,} followers | median {f['median_views']:,} views | last post {f['last_post'] or 'none seen'} | {f['email'] or 'no email shown'}")
            print('  bio:', ' / '.join(f['bio'].split('\n')), '| link:', f['link'] or 'none', '' if f['link_read'] or not f['link'] else '(would not open: read it by hand)')
            for r in f['top_saved']: print(f"  saved {r['saves']:,}  views {r['views']:,}  {r['date']}  {r['text'][:150]}  {r['url']}")
            for r in f['paid']: print(f"  PAID {r['date']}  {r['text'][:170]}")
            for r in f['rivals']: print(f"  RIVAL DEAL {r['date']}  {r['text'][:170]}")
        sys.exit()
    cmd = a[0] if a else 'scan'
    if cmd == 'score':
        sys.exit(score(a[1:]))
    if cmd == 'keywords':
        sys.exit(keywords(a[1:]))
    if cmd == 'ideas':
        st = load(STATS, None)
        print('\n'.join(ideas_lines(st)) if st else "run `radar.py scan` first")
        sys.exit(0)
    sys.exit(scan(a[1:] if cmd == 'scan' else a))

#@@ FILE ratchet.py
#!/usr/bin/env python3
"""ratchet: every video is scored out of 100 against the LAST video, and then becomes the new bar.
Bekir, Dec 11: "you're going to score it out of 100 ... after that you reset your standards. So an 84 would become a
60 ... no matter what, you reset to 60 from whatever you do the next time. So you're always getting better."

  python3 social/studio/ratchet.py measure <final.mp4> --script <vo/script.txt> --review <review.json> [--out m.json]
  python3 social/studio/ratchet.py score   <m.json>          # score vs the current bar (prints the table + total)
  python3 social/studio/ratchet.py accept  <m.json> --name ep3  # this video becomes the bar (per metric: the better one)
  python3 social/studio/ratchet.py show                         # the current bar + history

How a score works (per metric):
  equal to the bar                    -> 60
  better than the bar by one STEP     -> 100   (STEP = what "clearly better" means for that metric, below)
  worse by one STEP                   -> 20    (linear, clamped 0..100)
  total = weighted mean. Matching the last video is always 60: to score higher, this video has to beat it.
After accept, the bar takes the better value of each metric, so it can only go up.

Machine metrics (measured on the delivered mp4, 1080x1920):
  aes          LAION aesthetic, mean of 8 frames (Bekir's eye matched it on Dec 9)          higher, step 0.15
  mess         flicker / morph per unit of real motion (vjudge; plain `warp` until Dec 25)   lower,  step 10%
  alive        % of frame moving on its own (not just a camera move) (vjudge)               higher, step 10%
  frozen       % of frame steps with ~no change (vjudge)                                    lower,  step 2 pts
  first_move   seconds until the picture first changes (hook: motion inside 1.5 s)         lower,  step 0.25 s
  longest_still longest run of near-still frames, seconds (house rule: motion every 1.5 s)  lower,  step 0.25 s
  voice_match  faster-whisper transcript vs the locked script (pronunciation / clipped words) higher, step 0.02
  loud_err     |integrated LUFS + 14|                                                       lower,  step 0.3
Eye review (review.json, filled in by the director after looking at every frame; pass/fail):
  one_jake, framing (no edge-cut faces/hands, subject 40-60%), time_of_day, no_morph, story_clear, jokes_land (2),
  hook_1_5s, end_card, grammar_pronunciation, captions_clean.  eye = % passed. higher, step 10 pts.
Weights: eye 40%, aes 15%, mess 10%, alive 8%, frozen 5%, first_move 6%, longest_still 6%, voice_match 7%, loud_err 3%.
"""
import argparse, json, os, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, 'ratchet')
BAR = os.path.join(STATE, 'bar.json')
HIST = os.path.join(STATE, 'history.jsonl')
PY = os.path.expanduser('~/.venvs/jv/bin/python')

#            weight, direction (+1 higher is better), step, kind ('rel' = step is a fraction of the bar, 'abs')
SPEC = {
    'eye':           (0.40, +1, 10.0, 'abs'),
    'aes':           (0.15, +1, 0.15, 'abs'),
    'mess':          (0.10, -1, 0.10, 'rel'),
    'alive':         (0.08, +1, 0.10, 'rel'),
    'frozen':        (0.05, -1, 2.0, 'abs'),
    'first_move':    (0.06, -1, 0.25, 'abs'),
    'longest_still': (0.06, -1, 0.25, 'abs'),
    'voice_match':   (0.07, +1, 0.02, 'abs'),
    'loud_err':      (0.03, -1, 0.3, 'abs'),
}
EYE_ITEMS = ['one_jake', 'framing', 'time_of_day', 'no_morph', 'story_clear', 'jokes_land', 'hook_1_5s', 'end_card',
             'grammar_pronunciation', 'captions_clean',
             # Bekir, Dec 12: Ep 3 "sucked ... not about banking at all"; earlier: "no one is shown talking to each other"
             'banking_first', 'characters_talk']


_ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen ' \
        'seventeen eighteen nineteen'.split()
_TENS = 'x x twenty thirty forty fifty sixty seventy eighty ninety'.split()


def _num_words(n):
    n = int(n)
    if n < 20:
        return _ONES[n]
    if n < 100:
        return _TENS[n // 10] + ('' if n % 10 == 0 else ' ' + _ONES[n % 10])
    return str(n)


_ORD = {'one': 'first', 'two': 'second', 'three': 'third', 'five': 'fifth', 'eight': 'eighth', 'nine': 'ninth',
        'twelve': 'twelfth'}


def _ord_words(n):
    """31 -> "thirty first", 12 -> "twelfth", 20 -> "twentieth" (spoken ordinal of a day of the month)"""
    w = _num_words(n).split()
    last = w[-1]
    w[-1] = _ORD.get(last) or (last[:-1] + 'ieth' if last.endswith('ty') else last + 'th')
    return ' '.join(w)


def _norm_words(s):
    """Spoken-form words, so Whisper's "47", "8 p m" match a script's "forty-seven", "Eight p.m."
    (Dec 12: Ep 4 scored 0.917 on a perfect read purely on digit/abbreviation spelling)."""
    s = s.lower().replace('-', ' ')
    s = re.sub(r'\b([ap])\.? ?m\b\.?', r'\1m', s)
    s = re.sub(r'(\d)([ap]m)\b', r'\1 \2', s)                      # Dec 25 (Ep 9): Whisper's "9pm", "40pm"
    s = re.sub(r'\b(1[0-2]|0?[1-9])[:.]?([0-5]\d)\b', lambda m: _num_words(m.group(1)) + ' ' +
               ('oh ' + _ONES[int(m.group(2))] if m.group(2)[0] == '0' else _num_words(m.group(2))), s)   # "12:01"/"1201" = "twelve oh one"
    s = re.sub(r'\b(\d{1,2})(st|nd|rd|th)\b', lambda m: _ord_words(m.group(1)), s)   # Dec 24: Whisper's "31st" = "thirty-first"
    s = re.sub(r'\b\d{1,2}\b', lambda m: _num_words(m.group()), s)
    s = re.sub(r'\bb ?real\b|\bbereal\b', 'be real', s)        # Dec 28 (Ep 9 v2): Whisper writes the app "Be Real" as "B Real"/"BeReal"
    out, run = [], False                                         # Dec 28: a spoken acronym is one word on both sides:
    for w in re.findall(r"[a-z0-9']+", s):                       # script "M D" = Whisper "MD"
        letter = len(w) == 1 and w not in 'ai'
        if letter and run:
            out[-1] += w
        else:
            out.append(w)
        run = letter
    return out


def voice_match(mp4, script):
    """Word-level match ratio between what Whisper hears and the locked script (difflib on words)."""
    import difflib
    from faster_whisper import WhisperModel
    m = WhisperModel('small.en', device='cpu', compute_type='int8')
    # decode with ffmpeg ourselves: this venv's PyAV is newer than faster-whisper's decode_audio expects
    import numpy as np
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', mp4, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    segs, _ = m.transcribe(np.frombuffer(raw, np.float32).copy(), language='en', vad_filter=False)
    heard = _norm_words(' '.join(s.text for s in segs))
    want = _norm_words(open(script).read())
    return round(difflib.SequenceMatcher(None, want, heard).ratio(), 3), ' '.join(heard)


def stills(mp4, fps):
    """first_move: s until mean abs frame diff first exceeds a small threshold; longest_still: longest run below it."""
    import cv2, numpy as np
    cap = cv2.VideoCapture(mp4); prev = None; d = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        g = cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (108, 192)).astype(np.float32)
        if prev is not None:
            d.append(float(np.abs(g - prev).mean()))
        prev = g
    th = 0.25                                     # same scale as director.stillness (0.15) but a touch looser
    first = next((i for i, x in enumerate(d) if x > th), len(d)) / fps
    run = best = 0
    for x in d:
        run = run + 1 if x <= th else 0
        best = max(best, run)
    return round(first, 2), round(best / fps, 2)


def measure(a):
    sys.path.insert(0, HERE)
    import vjudge as VJ
    from vstudio import vqa
    fr, fps = VJ.frames_of(a.mp4)
    m = {'file': os.path.relpath(a.mp4, os.path.dirname(HERE)), 'measured': time.strftime('%Y-%m-%d %H:%M')}
    import torch, pyiqa
    torch.set_num_threads(4)
    lm = pyiqa.create_metric('laion_aes', device='cpu')
    import numpy as np, cv2
    v = []
    for i in np.linspace(0, len(fr) - 1, 8).astype(int):
        rgb = cv2.cvtColor(fr[i], cv2.COLOR_BGR2RGB)[420:1500]
        with torch.no_grad():
            v.append(float(lm(torch.from_numpy(rgb).permute(2, 0, 1)[None].float() / 255)))
    m['aes'] = round(float(np.mean(v)), 3)
    del lm
    mo = VJ.motion(fr, fps)
    m['mess'], m['alive'], m['frozen'] = mo['mess'], mo['alive%'], mo['frozen%']
    m['warp'] = mo['warp_err']                    # kept for the record; not scored: it charged a video for moving
    del fr
    m['first_move'], m['longest_still'] = stills(a.mp4, fps)
    q = vqa.check(a.mp4)
    lu = q.get('loudness -14 LUFS (+/-1)', {}).get('value')
    m['loud_err'] = round(abs(lu + 14), 2) if lu is not None else 9.9
    m['voice_match'], m['heard'] = voice_match(a.mp4, a.script) if a.script else (None, '')
    rv = json.load(open(a.review)) if a.review else {}
    m['review'] = {k: bool(rv.get(k, False)) for k in EYE_ITEMS}
    m['review_notes'] = rv.get('notes', '')
    m['eye'] = round(100.0 * sum(m['review'].values()) / len(EYE_ITEMS), 1)
    out = a.out or os.path.splitext(a.mp4)[0] + '.ratchet.json'
    json.dump(m, open(out, 'w'), indent=1)
    print(json.dumps({k: m[k] for k in SPEC}, indent=1)); print('->', out)
    return m


def metric_score(k, val, bar):
    w, sign, step, kind = SPEC[k]
    if val is None or bar is None:
        return None
    s = step * abs(bar) if kind == 'rel' else step
    if s == 0:
        s = step
    r = sign * (val - bar) / s
    return max(0.0, min(100.0, 60.0 + 40.0 * r))


def score_of(m, bar):
    rows, tot, wsum = [], 0.0, 0.0
    for k, (w, *_rest) in SPEC.items():
        sc = metric_score(k, m.get(k), bar.get(k))
        rows.append((k, m.get(k), bar.get(k), sc, w))
        if sc is not None:
            tot += w * sc; wsum += w
    return (round(tot / wsum, 1) if wsum else None), rows


def score(a):
    m = json.load(open(a.m))
    bar = json.load(open(BAR)) if os.path.exists(BAR) else {}
    if not bar:
        print('no bar yet: this video sets it (= 60 by definition). Run accept.'); return
    total, rows = score_of(m, bar['metrics'])
    print(f"vs bar '{bar['name']}' (= 60):")
    print(f"{'metric':14s} {'this':>8s} {'bar':>8s} {'score':>6s} {'weight':>6s}")
    for k, v, b, sc, w in rows:
        print(f"{k:14s} {v!s:>8s} {b!s:>8s} {('%.0f' % sc) if sc is not None else '-':>6s} {w:>6.2f}")
    fails = [k for k, ok in m.get('review', {}).items() if not ok]
    print(f"TOTAL {total}/100   eye-review misses: {', '.join(fails) or 'none'}")
    m['score'] = {'total': total, 'vs': bar['name'], 'per_metric': {r[0]: r[3] for r in rows}}
    json.dump(m, open(a.m, 'w'), indent=1)


def accept(a):
    m = json.load(open(a.m))
    os.makedirs(STATE, exist_ok=True)
    bar = json.load(open(BAR)) if os.path.exists(BAR) else {'metrics': {}}
    new = {}
    for k, (w, sign, *_r) in SPEC.items():
        v, b = m.get(k), bar['metrics'].get(k)
        if v is None:
            new[k] = b
        elif b is None:
            new[k] = v
        else:
            new[k] = max(v, b) if sign > 0 else min(v, b)    # the bar only moves up
    json.dump({'name': a.name, 'set': time.strftime('%Y-%m-%d %H:%M'), 'metrics': new}, open(BAR, 'w'), indent=1)
    with open(HIST, 'a') as f:
        f.write(json.dumps({'name': a.name, 'score': (m.get('score') or {}).get('total'),
                            'vs': (m.get('score') or {}).get('vs'), 'metrics': {k: m.get(k) for k in SPEC},
                            'review_misses': [k for k, ok in m.get('review', {}).items() if not ok],
                            'notes': m.get('review_notes', '')}) + '\n')
    print(f"bar is now '{a.name}' (per metric, the better of it and the old bar): {json.dumps(new)}")


def show(_):
    if os.path.exists(BAR):
        print(open(BAR).read())
    if os.path.exists(HIST):
        for l in open(HIST):
            h = json.loads(l); print(f"{h['name']:12s} score {h['score']} vs {h['vs']}  misses {h['review_misses']}")


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
    p = sp.add_parser('measure'); p.add_argument('mp4'); p.add_argument('--script', default='')
    p.add_argument('--review', default=''); p.add_argument('--out', default=''); p.set_defaults(f=measure)
    p = sp.add_parser('score'); p.add_argument('m'); p.set_defaults(f=score)
    p = sp.add_parser('accept'); p.add_argument('m'); p.add_argument('--name', required=True); p.set_defaults(f=accept)
    p = sp.add_parser('show'); p.set_defaults(f=show)
    a = ap.parse_args(); a.f(a)

#@@ FILE scout.py
#!/usr/bin/env python3
"""Scout Bot (free, no vidIQ): weekly ranked idea list from competitor outliers + our own winners.
1. Competitor outliers: public YouTube RSS feeds (official, free, no key) of finance/IB channels in
   social/scout-accounts.json. Outlier score = views / that channel's own median (vidIQ-style), with a
   view floor and video-age boost (newer videos had less time, so their score is age-normalized).
   Shorts creators post the same clips to TikTok/IG, so YT outliers are a fair proxy for all three.
2. Hook patterns: each outlier title is tagged (number-first, money, hype, emoji/CAPS, question, conflict, vs, list, you/POV, interview, time).
3. Our own winners: social/winners.md post log (avg views per idea type) + Metricool weekly totals.
4. Output: ranked ideas = our winning idea types x the hook patterns that are breaking out right now.
Facts and patterns only: titles are used for tagging, never copied into our posts.
Usage: python3 social/studio/scout.py [--write]   (--write prepends this week to social/trends.md)
Cost: 1 HTTP GET per channel (~15 total), cached 3 days in tools/bots/state/scout-cache.json."""
import sys, os, re, json, time, statistics, urllib.request, datetime as dt
from xml.etree import ElementTree as ET

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
ACC = os.path.join(ROOT, 'social', 'scout-accounts.json')
CACHE = os.path.join(ROOT, 'social', 'studio', '.scout-cache.json')
NS = {'a': 'http://www.w3.org/2005/Atom', 'm': 'http://search.yahoo.com/mrss/', 'yt': 'http://www.youtube.com/xml/schemas/2015'}
UA = {'User-Agent': 'Mozilla/5.0 (scout bot)'}

PATTERNS = [
    ('number-first', r'^\W*(\$?\d|top \d|#\d)'),
    ('money', r'\$\d|\d+k\b|million|billion|salary|paid|bonus|makes|earn'),
    ('hype', r'\b(insane|crazy|really|actually|secret|shocking|wild)\b|!'),
    ('emoji/CAPS', r'[\U0001F300-\U0001FAFF]|\b[A-Z]{4,}\b'),
    ('question', r'\?|^(why|how|what|which|would|can|is|do|does)\b'),
    ('conflict', r'\b(wrong|mistake|never|stop|lie|myth|truth|nobody|worst|fail|trap|scam|regret|hate)\b'),
    ('vs', r'\bvs\.?\b|\bversus\b|\bor\b.*\?'),
    ('list', r'\b(\d+) (things|ways|reasons|mistakes|tips|jobs|questions|steps)\b'),
    ('you/POV', r'\b(you|your|pov)\b'),
    ('interview', r'\binterview|superday|recruit|internship|resume\b'),
    ('time/speed', r'\b(\d+ (seconds|minutes|sec|min)|in \d+)\b'),
]

def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as r: return r.read().decode('utf-8', 'replace')

def tags(t):
    return [n for n, p in PATTERNS if re.search(p, t if n == 'emoji/CAPS' else t.lower())]

def channel_id(handle):
    m = re.search(r'"externalId":"(UC[\w-]{22})"', get(f'https://www.youtube.com/@{handle}'))
    return m.group(1) if m else None

def feed(cid):
    root = ET.fromstring(get(f'https://www.youtube.com/feeds/videos.xml?channel_id={cid}'))
    out = []
    for e in root.findall('a:entry', NS):
        st = e.find('m:group/m:community/m:statistics', NS)
        out.append({'title': e.findtext('a:title', '', NS), 'id': e.findtext('yt:videoId', '', NS),
                    'pub': e.findtext('a:published', '', NS)[:10], 'views': int(st.get('views', 0)) if st is not None else 0})
    return out

def load_json(p, d):
    try: return json.load(open(p))
    except Exception: return d

def competitors():
    acc = load_json(ACC, {'youtube': []}); cache = load_json(CACHE, {})
    fresh = cache.get('t', 0) > time.time() - 3 * 86400
    rows, changed = [], False
    for a in acc['youtube']:
        if not a.get('id'):
            try: a['id'] = channel_id(a['handle']); changed = True
            except Exception: a['id'] = None
            if not a['id']: print(f"skip @{a['handle']}: no channel id"); continue
        if fresh and a['id'] in cache.get('feeds', {}): vids = cache['feeds'][a['id']]
        else:
            try: vids = feed(a['id'])
            except Exception as e: print(f"skip @{a['handle']}: {e}"); continue
            cache.setdefault('feeds', {})[a['id']] = vids
        if len(vids) < 5: continue
        med = statistics.median(v['views'] for v in vids) or 1
        today = dt.date.today()
        for v in vids:
            age = max(1, (today - dt.date.fromisoformat(v['pub'])).days)
            boost = 1.0 if age >= 14 else (14 / age) ** 0.5   # young videos still climbing
            rows.append({**v, 'who': a['handle'], 'median': int(med), 'score': round(v['views'] / med * boost, 1)})
    if changed: json.dump(acc, open(ACC, 'w'), indent=1)
    if not fresh: cache['t'] = time.time()
    json.dump(cache, open(CACHE, 'w'))
    since = (dt.date.today() - dt.timedelta(days=45)).isoformat()
    return [r for r in rows if r['score'] >= 2.5 and r['views'] >= 5000 and r['pub'] >= since]

def our_winners():
    txt = open(os.path.join(ROOT, 'social', 'winners.md')).read()
    log = txt[txt.find('## Post log'):]
    by = {}
    for ln in log.split('\n'):
        c = [x.strip() for x in ln.split('|')]
        if len(c) < 6 or not re.match(r'\d\d-\d\d', c[1]): continue
        v = sum(int(x.replace(',', '')) for x in (c[4], c[5]) if re.fullmatch(r'[\d,]+', x))
        if v: by.setdefault(c[3], []).append(v)
    return sorted(((k, round(statistics.mean(v)), len(v)) for k, v in by.items() if len(v) >= 2), key=lambda x: -x[1])  # 1 post = noise

def metricool():
    d = load_json(os.path.join(ROOT, 'tools', 'bots', 'state', 'metricool', 'snapshot.json'), {})
    out = []
    for p, m in d.get('platforms', {}).items():
        v = m.get('views', {})
        if v.get('prev'): out.append(f"{p} {v['now']:,} views ({(v['now'] / v['prev'] - 1) * 100:+.0f}% wk/wk)")
    return out, d.get('pulled', '?')

def main(a):
    outl = sorted(competitors(), key=lambda r: -r['score'])
    pat = {}
    for r in outl:
        for t in tags(r['title']): pat[t] = pat.get(t, 0) + r['score']
    pats = sorted(pat.items(), key=lambda x: -x[1])
    wins = our_winners(); mc, pulled = metricool()
    L = [f"## Week of {dt.date.today().isoformat()} (scout.py)", '',
         f"**Competitor outliers** (YouTube RSS, score = views / channel median, age-adjusted; {len(outl)} found):",
         '| Score | Views | Channel | Title (for tagging only, never copy) | Tags | Link |', '|---|---|---|---|---|---|']
    for r in outl[:10]:
        L.append(f"| {r['score']}x | {r['views']:,} | @{r['who']} (median {r['median']:,}) | {r['title'][:60].replace('|', '/')} | {', '.join(tags(r['title'])) or '-'} | youtu.be/{r['id']} |")
    L += ['', '**Hook patterns breaking out** (sum of outlier scores): ' + (', '.join(f"{k} {v:.0f}" for k, v in pats[:6]) or 'none'),
          '', '**Our idea types** (winners.md log, avg IG+TT views): ' + '; '.join(f"{k} {v:,} ({n})" for k, v, n in wins[:5]),
          f"**Metricool** ({pulled}): " + ('; '.join(mc) or 'no snapshot'), '', '**Ranked ideas this week** (our top idea type x top hook pattern):']
    top_p = [k for k, _ in pats[:3]] or ['number-first', 'conflict', 'question']
    n = 0
    for k, v, _ in wins[:3]:
        for p in top_p[:2]:
            n += 1; L.append(f"{n}. {k} + {p} hook (ours avg {v:,})")
    L.append(f"{n + 1}. TEST slot: best competitor outlier's format, our own numbers and words")
    out = '\n'.join(L)
    print(out)
    if '--write' in a:
        p = os.path.join(ROOT, 'social', 'trends.md'); s = open(p).read()
        head, _, rest = s.partition('\n## ')
        open(p, 'w').write(head + '\n' + out + '\n\n## ' + rest if rest else s + '\n' + out + '\n')
    return 0

if __name__ == '__main__': sys.exit(main(sys.argv[1:]))

#@@ FILE shotlib.py
#!/usr/bin/env python3
"""shotlib: every approved shot is saved once and reused forever (Dec 11, Bekir: "once you have it down pat ... needs to
be saved so that we don't need to spend 5 hours on every video"). Rendering is the 5 hours (4-core CPU); a reused shot
costs 0 render time. Only shots that passed the by-eye review go in.

  python3 social/studio/shotlib.py add <project>/shots/<id> <name> --tags "holiday,dinner,grandma" [--jake] [--note ".."]
  python3 social/studio/shotlib.py find holiday dinner          # best matches first
  python3 social/studio/shotlib.py list
In a plan.json shot: {"id": "s04", "at": ..., "lib": "<name>", "jake": false}  -> director copies it (trim / <=20%
slow-mo stretch to the frames the line needs), no still, no LTX.

Library: social/vid/lib/shots/<name>/{final.mp4, still.png, sheet.jpg, meta.json}
"""
import argparse, json, os, shutil, subprocess, sys, time

LIB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'vid', 'lib', 'shots')


def frames(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries',
                        'stream=nb_read_frames', '-of', 'csv=p=0', path], capture_output=True, text=True)
    return int((r.stdout.strip() or '0').split(',')[0])


def add(a):
    src = os.path.abspath(a.shotdir)
    fin = os.path.join(src, 'final.mp4')
    if not os.path.exists(fin):
        sys.exit(f'shotlib: {fin} missing (only finished, reviewed shots go in)')
    d = os.path.join(LIB, a.name)
    if os.path.exists(d) and not a.force:
        sys.exit(f'shotlib: {a.name} exists (use --force to replace)')
    os.makedirs(d, exist_ok=True)
    for f in ('final.mp4', 'still.png', 'sheet.jpg'):
        if os.path.exists(os.path.join(src, f)):
            shutil.copy(os.path.join(src, f), os.path.join(d, f))
    rep = {}
    rp = os.path.join(src, 'report.json')
    if os.path.exists(rp):
        rep = json.load(open(rp))
    shots = os.path.join(os.path.dirname(os.path.dirname(src)), 'shots.json')
    spec = {}
    if os.path.exists(shots):
        spec = next((s for s in json.load(open(shots))['shots'] if s['id'] == os.path.basename(src)), {})
    pick = rep.get('take_pick') or {}
    meta = dict(name=a.name, tags=[t.strip().lower() for t in a.tags.split(',') if t.strip()], jake=a.jake,
                note=a.note, frames=frames(os.path.join(d, 'final.mp4')), source=os.path.relpath(src, os.path.dirname(LIB)),
                prompt=spec.get('prompt', ''), motion=spec.get('motion', ''), kind=spec.get('kind', 'ltx'),
                jake_id=pick.get('same', pick.get('jake')), engine=pick.get('engine', ''), added=time.strftime('%Y-%m-%d'))
    json.dump(meta, open(os.path.join(d, 'meta.json'), 'w'), indent=1)
    print(f"shotlib: added {a.name} ({meta['frames']} frames, tags {', '.join(meta['tags'])})")


def load():
    out = []
    if os.path.isdir(LIB):
        for n in sorted(os.listdir(LIB)):
            m = os.path.join(LIB, n, 'meta.json')
            if os.path.exists(m):
                out.append(json.load(open(m)))
    return out


def find(a):
    words = [w.lower() for w in a.words]
    rows = []
    for m in load():
        hay = ' '.join(m['tags'] + [m['prompt'].lower(), m['note'].lower(), m['name']])
        sc = sum(3 if w in m['tags'] else (1 if w in hay else 0) for w in words)
        if sc:
            rows.append((sc, m))
    for sc, m in sorted(rows, key=lambda r: -r[0]):
        print(f"{m['name']:28s} {m['frames']:4d}f  {'JAKE ' if m['jake'] else '     '}{','.join(m['tags'])}  | {m['note'][:60]}")


def lst(_):
    for m in load():
        print(f"{m['name']:28s} {m['frames']:4d}f  {'JAKE ' if m['jake'] else '     '}{','.join(m['tags'])}")


def path(name):
    p = os.path.join(LIB, name, 'final.mp4')
    if not os.path.exists(p):
        raise FileNotFoundError(f'shotlib: no shot named {name!r} (python3 social/studio/shotlib.py list)')
    return p


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
    p = sp.add_parser('add'); p.add_argument('shotdir'); p.add_argument('name'); p.add_argument('--tags', required=True)
    p.add_argument('--jake', action='store_true'); p.add_argument('--note', default=''); p.add_argument('--force', action='store_true')
    p.set_defaults(f=add)
    p = sp.add_parser('find'); p.add_argument('words', nargs='+'); p.set_defaults(f=find)
    p = sp.add_parser('list'); p.set_defaults(f=lst)
    a = ap.parse_args(); a.f(a)

#@@ FILE shotscore.py
#!/usr/bin/env python3
"""shotscore: rank candidate stills or animated takes so the worst never reach Bekir.

  ~/.venvs/jv/bin/python social/studio/shotscore.py --prompt "scene text" a.png b.png ...      (stills)
  ~/.venvs/jv/bin/python social/studio/shotscore.py --prompt "scene text" --video a.mp4 b.mp4  (takes)

Per candidate (all standard, open models, CPU):
  aes     LAION aesthetic (pyiqa laion_aes, 1-10). Matched Bekir's eye on Dec 9; MUSIQ/TOPIQ did not.
  clip    CLIP ViT-L/14 image-text match to the scene prompt (did it draw the scene we asked for?)
  text    CLIP zero-shot "has written words/letters" on 4 tiles, max prob (FLUX loves fake signage)
  jake    best face match to Jake's reference faces (jake_face.py); videos: the MIN over 3 frames, so
          a take where his face drifts loses
  same    (--still) is it the SAME face as in the shot's own still? Every face is cropped alike and made equally soft
          first, so size and blur do not count. Dec 25, 2026: `jake` gave a stranger 0.746 and true Jake 0.700 at
          544x960, and the still itself only 0.769; `same` reads strangers 0.85-0.87, true Jake 0.90-0.97.
  keeps   (--still) and does that face last to the end? A turned head is fine, a swapped one is not (see same_face)
  dupes   other faces that also look like Jake (ghost/duplicate)
  warp    (videos) flicker/morph error from vjudge; own = how much things really move (read warp next to it)
  eyes    (videos) worst share of green/blue iris pixels over sampled frames (eyefix.offcolor); Jake's are amber
  blob    (videos) biggest featureless object that swallows detail mid-take (Dec 10, s13 copier: a sheet of paper
          grew to a quarter of the frame and parked over the copier; warp read 3.2 and passed). Share of the frame
          that was textured in frame 0 and is now flat AND a different colour. Clean shots 0.00-0.05, that one 0.107.
score = aes + 12*clip - 3*text + 6*(jake-0.8) - 2*dupes - 0.3*max(0, warp-own) - 20*max(0, blob-0.05)   (JSON, best first)
        with --still, 6*(same-0.89) takes the place of 6*(jake-0.8). Only warp ABOVE the real motion costs points:
        over 25 library shots clean movement leaves about as much warp as there is motion, so a flat fee on warp
        always picked the take that moved least.
"""
import argparse, glob, json, os, sys
import numpy as np
import cv2
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def frames(path, n=3, use=0):
    """n frames spread over the clip, and all of them. `use`: read only the first `use` frames (the part the cut keeps)."""
    cap = cv2.VideoCapture(path); fr = []
    while not use or len(fr) < use:
        ok, f = cap.read()
        if not ok:
            break
        fr.append(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
    idx = np.linspace(0, len(fr) - 1, n).astype(int)     # whole take (shots now run 2-4 s)
    return [fr[i] for i in idx], fr


def blob(allf, W=135, H=240):
    """Largest connected region that had texture in frame 0 and is flat + recoloured later (a morph blob)."""
    def tex(f):
        f = cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA)
        g = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY).astype(np.float32)
        m = cv2.blur(g, (7, 7))
        return np.sqrt(np.maximum(cv2.blur(g * g, (7, 7)) - m * m, 0)), cv2.cvtColor(f, cv2.COLOR_RGB2LAB).astype(np.float32)
    sd0, lab0 = tex(allf[0]); tex0 = sd0 > 6; best = 0.0
    for f in allf[1:]:
        sd, lab = tex(f)
        lost = (tex0 & (sd < 3) & (np.linalg.norm(lab - lab0, axis=2) > 18)).astype(np.uint8)
        lost = cv2.morphologyEx(lost, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        n, _, st, _ = cv2.connectedComponentsWithStats(lost)
        if n > 1:
            best = max(best, st[1:, cv2.CC_STAT_AREA].max() / lost.size)
    return round(float(best), 3)


def soft_faces(rgb, fa, k=0.9, small=96):
    """Every face with its hair and ears, biggest first, squeezed to `small` px and back up: all end up equally soft.
    Crop 0.9 measured Dec 25 on whole takes: strangers 0.84-0.85, Jake 0.89-0.93 (0.6 let them overlap)."""
    out = []
    for f in sorted(fa.get(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), flag_do_landmark_2d_106=False, direction='large-small'),
                    key=lambda f: f.bbox[0] - f.bbox[2]):
        x0, y0, x1, y1 = f.bbox
        cx, cy, r = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) * k
        c = rgb[int(max(0, cy - r)):int(cy + r), int(max(0, cx - r)):int(cx + r)]
        if min(c.shape[:2]) >= 24:
            out.append(cv2.resize(cv2.resize(c, (small, small), interpolation=cv2.INTER_AREA), (224, 224),
                                  interpolation=cv2.INTER_CUBIC))
    return out


def same_face(allf, still, fa, emb):
    """Does the still's main face stay itself? -> (same, keeps), 0-1 each; None when the still or the take has no face.

    same   likeness to the still in frames 3-9. A few-step model that turns someone into a stranger does it at once,
           before the pose has changed; later a mere turn of the head scores like a stranger (Dec 26: a clean two-person
           take fell from 0.98 to 0.78 as Jake turned to profile). Strangers 0.85-0.87, true takes 0.90-0.97.
    keeps  worst later frame against the closest face seen so far in the take. A turn builds up in steps and stays high
           (0.91+); a swap halfway is a jump.
    In every frame the closest face counts, so a second person in the shot is no problem."""
    ref = soft_faces(still, fa)[:1]
    if not ref:
        return None
    seen = [np.asarray(emb(ref))[0]]

    def near(i, known):
        faces = soft_faces(allf[i], fa)
        if not faces:
            return None, None
        e = np.asarray(emb(faces)); like = (e @ np.stack(known).T).max(1); j = int(like.argmax())
        return float(like[j]), e[j]
    early = [x for x in (near(i, seen[:1])[0] for i in range(3, min(10, len(allf)), 2)) if x is not None]
    if not early:
        return None
    keeps = 1.0
    for i in range(4, len(allf), 4):
        like, e = near(i, seen)
        if like is not None:
            keeps = min(keeps, like); seen.append(e)
    return round(float(np.mean(early)), 3), round(keeps, 3)


def wardrobe_drift(ims, fa, emb, ref, JF):
    """Did his clothes change during the take? (Dec 10, walk shot: navy suit trousers turned into light-blue jeans.)
    Region under Jake's face (2x face width, 4x face height), mean Lab colour per frame, max delta-E vs frame 0."""
    cols = []
    for im in ims:
        faces = JF.analyze(im, fa, emb, ref)
        if not faces:
            continue
        x0, y0, x1, y1 = faces[0]['bbox']; fw, fh = x1 - x0, y1 - y0; cx = (x0 + x1) / 2
        X0, X1 = int(max(0, cx - 0.7 * fw)), int(min(im.shape[1], cx + 0.7 * fw))
        regs = []
        for a_, b_ in ((0.3, 2.5), (2.5, 6.0)):              # torso, legs (the jeans were on the legs)
            Y0, Y1 = int(min(im.shape[0] - 2, y1 + a_ * fh)), int(min(im.shape[0], y1 + b_ * fh))
            if Y1 - Y0 < 10 or X1 - X0 < 10:
                regs.append(None); continue
            regs.append(cv2.cvtColor(im[Y0:Y1, X0:X1], cv2.COLOR_RGB2LAB).reshape(-1, 3).astype(np.float32).mean(0))
        cols.append(regs)
    if len(cols) < 2:
        return 0.0
    d = [float(np.linalg.norm(c[k] - cols[0][k])) for c in cols[1:] for k in range(2)
         if c[k] is not None and cols[0][k] is not None]
    return round(max(d), 1) if d else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('files', nargs='+'); ap.add_argument('--prompt', required=True)
    ap.add_argument('--video', action='store_true')
    ap.add_argument('--use', type=int, default=0, help='takes: judge only the first N frames, the part the cut keeps')
    ap.add_argument('--still', default='', help="the shot's still: adds `same`")
    a = ap.parse_args()
    torch.set_num_threads(os.cpu_count() or 4)
    import pyiqa
    from pyiqa.archs import clip_api
    from PIL import Image
    aes = pyiqa.create_metric('laion_aes', device='cpu')
    cm, pre = clip_api.load('ViT-L/14', device='cpu')
    cm.eval()
    with torch.no_grad():
        tt = cm.encode_text(clip_api.tokenize([a.prompt[:300], 'a picture with written words, letters, a sign with text',
                                               'a picture with no text at all'], truncate=True)).float()
    tt = torch.nn.functional.normalize(tt, dim=-1)
    import jake_face as JF
    fa, emb = JF.detector(), JF.clip_embedder()
    ref = emb([np.asarray(Image.open(f).convert('RGB')) for f in sorted(glob.glob(os.path.join(JF.FACES, '*.jpg')))
               if os.path.basename(f)[:3] in JF.PICK])
    vj = None
    if a.video:
        import vjudge as vj
    rows = []
    for f in a.files:
        ims, allf = frames(f, use=a.use) if a.video else ([np.asarray(Image.open(f).convert('RGB'))], [])
        A, Cl, T, J, D = [], [], [], [], []
        for im in ims:
            x = torch.from_numpy(im).permute(2, 0, 1)[None].float() / 255
            with torch.no_grad():
                A.append(float(aes(x)))
                pil = Image.fromarray(im)
                e = torch.nn.functional.normalize(cm.encode_image(pre(pil)[None]).float(), dim=-1)
                Cl.append(float(e @ tt[0]))
                h, w = im.shape[:2]
                tiles = [im[:h // 2, :w // 2], im[:h // 2, w // 2:], im[h // 2:, :w // 2], im[h // 2:, w // 2:]]
                tp = []
                for t in tiles:
                    et = torch.nn.functional.normalize(cm.encode_image(pre(Image.fromarray(t))[None]).float(), dim=-1)
                    p = torch.softmax(100 * (et @ tt[1:].T), dim=-1)[0, 0]
                    tp.append(float(p))
                T.append(max(tp))
            faces = JF.analyze(im, fa, emb, ref)
            J.append(faces[0]['id'] if faces else 0.0)
            D.append(len([g for g in faces[1:] if g['id'] > 0.80]))
        r = dict(file=os.path.basename(f), aes=round(np.mean(A), 3), clip=round(np.mean(Cl), 3), text=round(max(T), 2),
                 jake=round(min(J), 3), dupes=int(max(D)))
        if a.video:
            mo = vj.motion(allf, 24)
            r['warp'], r['own'] = mo['warp_err'], mo['own']
            if a.still:
                same = same_face(allf, np.asarray(Image.open(a.still).convert('RGB')), fa, emb)
                if same is not None:
                    r['same'], r['keeps'] = same
            r['drift'] = wardrobe_drift(ims, fa, emb, ref, JF)
            r['blob'] = blob(allf)
            import eyefix as EF                        # Dec 10 "lagged eyes??": blue/green iris drift = reject the take
            ev = [EF.offcolor(cv2.cvtColor(f_, cv2.COLOR_RGB2BGR), fa) for f_ in allf[::6]]
            ev = [x for x in ev if x is not None]
            # drift vs the take's own pinned ends (= the still's irises), not an absolute: a still's own tint is fine
            r['eyes'] = round(max(ev) - min(ev[0], ev[-1]), 3) if len(ev) >= 2 else 0.0
        who = 6 * (r['same'] - 0.89) if 'same' in r else 6 * (r['jake'] - 0.8)
        r['score'] = round(r['aes'] + 12 * r['clip'] - 3 * r['text'] + who - 2 * r['dupes']
                           - 0.3 * max(0, r.get('warp', 0) - r.get('own', 0)) - 0.15 * max(0, r.get('drift', 0) - 6)
                           - 20 * max(0, r.get('blob', 0) - 0.05), 3)
        rows.append(r)
        print(json.dumps(r), flush=True)
    rows.sort(key=lambda r: -r['score'])
    print('BEST ' + json.dumps(rows[0]))


if __name__ == '__main__':
    main()

#@@ FILE sitecap.py
#!/usr/bin/env python3
"""sitecap: real mnaprep.com captures for ad videos, 0 credits (APOLLO, Dec 10 2026).

Takes a phone-size full-page screenshot of a live page (1080 px wide), with the sign-up
wall overlay, blur and floating nudges removed (the capture shows what a signed-in user
sees), runs optional JS steps between shots, then turns tall screenshots into smooth
1080x1920 30 fps scroll clips (eased, with holds) for vstudio `clip` shots.

  python3 social/studio/sitecap.py shot <url> <out.png> [--js "code run before the shot"]...
  python3 social/studio/sitecap.py pan <tall.png> <out.mp4> --y0 0 --y1 700 --t 7 [--hold 0.6] [--framed]
  python3 social/studio/sitecap.py find <tall.png> --red|--green   # rows with feedback colors
  python3 social/studio/sitecap.py rec <url> <out.mp4> --steps steps.json --t 14 [--vh 326] [--scroll-to '#mode'] [--pre pre.json]
      steps.json = [{"t": 4.8, "tap": "[data-m=pct]"}, {"t": 7.6, "type": "54\n"}, {"t": 9, "js": "..."}]
      Real interactive screen recording (Dec 12 critic: a passive screenshot is not a demo): high-res
      viewport frames ~8-12 fps, a visible tap ripple on every tap, typed keys, assembled to 30 fps.
      Then frame it like a pan: `sitecap.py frame <rec.mp4> <out.mp4> --wy 440 --wh 735 --url ...`

Lessons baked in (Dec 10 Superday ad):
- `networkidle` never settles on mnaprep.com (analytics pings): wait for `load` + 2.5 s.
- Playwright clicks land on the tool wall (.tw-ov) even with force:true; click via JS
  (`el.click()`) instead, and accept confirm() dialogs.
- grow.js blurs `main,.wrap` behind the wall (body.tw-on): remove the class + filter.
"""
import argparse, json, os, subprocess, tempfile

SCALE = 1080 / 390  # iPhone-ish 390 css px -> 1080 px
CLEAN = r"""async () => {
  const st = document.createElement('style');
  st.textContent = '.tw-ov,#mkPlan,.auth-ov,.gw-sbar{display:none!important} html,body{overflow:auto!important} main,.wrap{filter:none!important;pointer-events:auto!important}';
  document.head.appendChild(st);
  document.body.classList.remove('tw-on');
  for (const e of document.querySelectorAll('body *')) {
    const cs = getComputedStyle(e);
    if ((cs.position === 'fixed' || cs.position === 'sticky') && e.offsetHeight < 600 &&
        !/M&A|Train free/.test(e.textContent.slice(0, 40)) &&
        !e.closest('[role=dialog]') && !e.querySelector('[role=dialog]')) e.style.display = 'none';   // keep open dialogs (the Level 1 panel), Dec 25
  }
}"""

NODE = r"""
const {chromium} = require('playwright');
const [url, out, steps] = [process.argv[2], process.argv[3], JSON.parse(process.argv[4])];
(async () => {
  const b = await chromium.launch();
  const c = await b.newContext({viewport: {width: 390, height: 693}, deviceScaleFactor: %f,
    isMobile: true, hasTouch: true,
    userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'});
  await c.addInitScript(() => { try { localStorage.setItem('ma-notrack', '1'); localStorage.setItem('ma-notice', '1'); } catch (e) {} });   // captures never count as visits (Dec 25)
  const p = await c.newPage();
  p.on('dialog', d => d.accept());
  await p.goto(url, {waitUntil: 'load', timeout: 60000});
  await p.waitForTimeout(2500);
  const clean = %s;
  await p.evaluate(clean);
  for (const s of steps) { await p.evaluate(s); await p.waitForTimeout(600); await p.evaluate(clean); }
  await p.screenshot({path: out, fullPage: true});
  await b.close();
})();
""" % (SCALE, CLEAN)


def shot(url, out, steps):
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False) as f:
        f.write(NODE)
    try:
        subprocess.run(['node', f.name, url, os.path.abspath(out), json.dumps(steps)], check=True)
    finally:
        os.unlink(f.name)


# framed layout (APOLLO, Dec 10 critic: captions on top of page text were unreadable): the page scrolls inside a
# window (WX, WY, WW x WH) on a navy backdrop, so the caption zone (y >= 1250) and TikTok's top tabs stay clear.
WX, WY, WW, WH = 100, 170, 880, 1040
BG = '0x0a143c'


def blank_rows(im, pad=9):
    """True for rows an edge can sit on without cutting anything: within `pad` px the row is only page or card
    background (the picture's few most common colours), so no text, button or chart is sliced."""
    import numpy as np
    px = np.asarray(im.convert('RGB')).astype(np.int16)
    q = (px[::3, ::3] >> 3).reshape(-1, 3)
    code, n = np.unique(q[:, 0] * 1024 + q[:, 1] * 32 + q[:, 2], return_counts=True)
    base = [c for c, k in sorted(zip(code, n), key=lambda x: -x[1])[:4] if k > .06 * len(q)] or [code[n.argmax()]]
    near = np.zeros(px.shape[:2], bool)
    for c in base:
        rgb = np.array([(c >> 10 & 31) * 8 + 4, (c >> 5 & 31) * 8 + 4, (c & 31) * 8 + 4])
        near |= (np.abs(px - rgb) <= 9).all(axis=2)
    busy = near.mean(axis=1) < .982            # a card's two side borders are under 2% of the row
    return ~(np.convolve(busy, np.ones(2 * pad + 1), 'same') > 0)


def snap(im, tops, vh, reach=90, shrink=170):
    """Move the window's stops (and trim its height) so both edges fall between rows at every hold.
    Why: half a table row at the window edge cost C2 on Dec 11, Dec 13 and Dec 21. Returns (tops, vh)."""
    ok = blank_rows(im)
    H = im.height
    best = None
    for dv in range(0, shrink, 2):
        h, cost, got = vh - dv, dv * .6, []
        for y in tops:
            c = [y + d for k in range(0, reach) for d in ((k, -k) if k else (0,))]
            hit = next((q for q in c if q >= 0 and q + h <= H and (q == 0 or ok[q]) and (q + h == H or ok[q + h - 1])), None)
            if hit is None:
                break
            cost += abs(hit - y); got.append(hit)
        if len(got) == len(tops) and (best is None or cost < best[0]):
            best = (cost, got, h)
        if best and dv * .6 > best[0]:
            break
    return (best[1], best[2]) if best else (list(tops), vh)


def pan(src, out, y0, y1, t, hold=0.6, fps=30, framed=False, wy=None, wh=None, url=None, whole_rows=True):
    """y0/y1 = top of the visible area in screenshot px. framed: show 1276 px of page (880 px wide window)."""
    from PIL import Image, ImageDraw, ImageFont
    WY_, WH_ = wy or WY, wh or WH
    im = Image.open(src)
    vh = int(WH_ * 1080 / WW) if framed else 1920
    if framed and whole_rows:
        (n0, n1), nv = snap(im, [y0, y1], vh)
        if (n0, n1, nv) != (y0, y1, vh):
            print(f'whole rows: stops {y0},{y1} -> {n0},{n1}, window {WH_} -> {round(nv * WW / 1080)} px')
        y0, y1, vh = n0, n1, nv
        WH_ = round(vh * WW / 1080)
    top = max(0, min(y0, y1)); bot = min(im.height, max(y0, y1) + vh)
    tmp = out + '.crop.png'
    c = im.crop((0, top, 1080, bot))
    k = WW / 1080 if framed else 1
    if framed:
        c = c.resize((WW, round(c.height * k)), Image.LANCZOS)
    c.save(tmp)
    a, b, m = (y0 - top) * k, (y1 - top) * k, max(0.01, t - 2 * hold)
    u = f"clip((t-{hold})/{m},0,1)"
    y = f"{a:.1f}+({b - a:.1f})*({u}*{u}*(3-2*{u}))"  # smoothstep ease in/out
    if framed:
        # chrome (APOLLO, Dec 11 critic: lines sliced at the window edges, no sign it is mnaprep.com): soft white fades
        # on the window's top/bottom 70 px + an optional browser-style address pill above the window.
        ov = Image.new('RGBA', (1080, 1920))
        d = ImageDraw.Draw(ov)
        fade = 14 if whole_rows else 70      # clean edges need no long fade: it greyed out whole lines
        for i in range(fade):
            a = int(255 * (1 - i / fade) ** 1.6)
            d.line([(WX, WY_ + i), (WX + WW - 1, WY_ + i)], fill=(255, 255, 255, a))
            d.line([(WX, WY_ + WH_ - 1 - i), (WX + WW - 1, WY_ + WH_ - 1 - i)], fill=(255, 255, 255, a))
        if url:
            d.rounded_rectangle((WX, WY_ - 78, WX + WW, WY_ - 14), 30, fill=(255, 255, 255, 235))
            try:
                f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
            except OSError:
                f = ImageFont.load_default()
            d.text((WX + WW / 2, WY_ - 46), url, font=f, fill=(20, 32, 70, 255), anchor='mm')
        chrome = out + '.chrome.png'
        ov.save(chrome)
        vf = (f"[1:v]crop={WW}:{WH_}:0:'{y}'[w];[0:v][w]overlay={WX}:{WY_}[b];[b][2:v]overlay=0:0,"
              f"drawbox=x={WX - 6}:y={WY_ - 6}:w={WW + 12}:h={WH_ + 12}:color=white@0.9:t=6,format=yuv420p")
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i',
               f"gradients=s=1080x1920:c0={BG}:c1=0x1b2a66:x0=0:y0=0:x1=1080:y1=1920:speed=0.02:r={fps}",
               '-loop', '1', '-framerate', str(fps), '-i', tmp, '-loop', '1', '-i', chrome, '-filter_complex', vf]
    else:
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-framerate', str(fps), '-i', tmp,
               '-vf', f"crop=1080:1920:0:'{y}',format=yuv420p"]
    subprocess.run(cmd + ['-t', str(t), '-r', str(fps), '-c:v', 'libx264', '-crf', '16', out], check=True)
    os.unlink(tmp)
    if framed:
        os.unlink(chrome)


REC_NODE = r"""
const {chromium} = require('playwright');
const fs = require('fs');
const [url, dir, steps, T, VH, scrollTo] = [process.argv[2], process.argv[3], JSON.parse(process.argv[4]),
  parseFloat(process.argv[5]), parseInt(process.argv[6]), process.argv[7]];
const PRE = process.argv[8] ? JSON.parse(process.argv[8]) : null;   // {js: [...], until: 'expr', tries: 40}: set up off camera (Dec 25)
(async () => {
  const b = await chromium.launch();
  const c = await b.newContext({viewport: {width: 390, height: VH}, deviceScaleFactor: %f, isMobile: true, hasTouch: true,
    userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'});
  await c.addInitScript(() => { try { localStorage.setItem('ma-notrack', '1'); localStorage.setItem('ma-notice', '1'); } catch (e) {} });   // captures never count as visits (Dec 25)
  const p = await c.newPage();
  p.on('dialog', d => d.accept());
  await p.goto(url, {waitUntil: 'load', timeout: 60000});
  await p.waitForTimeout(2500);
  const clean = %s;
  await p.evaluate(clean);
  if (PRE) {   // random content (Level 1 draws its questions from a pool): reload until the screen we want is up
    let ok = false;
    for (let k = 0; k < (PRE.tries || 40) && !ok; k++) {
      if (k) { await p.goto(url, {waitUntil: 'load', timeout: 60000}); await p.waitForTimeout(2500); await p.evaluate(clean); }
      for (const j of PRE.js || []) { try { await p.evaluate(j); } catch (e) {} await p.waitForTimeout(PRE.wait || 900); }
      ok = !PRE.until || await p.evaluate(PRE.until).catch(() => false);
    }
    if (!ok) { console.error('pre: screen never came up'); process.exit(3); }
    await p.evaluate(clean);
  }
  await p.evaluate(() => { window.__tap = sel => { const e = document.querySelector(sel); if (!e) return;
    const r = e.getBoundingClientRect(), d = document.createElement('div');
    d.style.cssText = `position:fixed;left:${r.left + r.width / 2 - 22}px;top:${r.top + r.height / 2 - 22}px;width:44px;height:44px;border-radius:50%%;background:rgba(255,200,0,.55);border:3px solid #ffb700;z-index:99999;pointer-events:none;transition:transform .45s,opacity .45s`;
    document.body.appendChild(d); requestAnimationFrame(() => { d.style.transform = 'scale(1.8)'; d.style.opacity = '0'; });
    setTimeout(() => d.remove(), 600); e.click(); }; });
  if (scrollTo) await p.evaluate(s => { const e = document.querySelector(s); if (e) window.scrollTo(0, e.getBoundingClientRect().top + scrollY - 12); }, scrollTo);
  await p.waitForTimeout(300);
  const t0 = Date.now(); const stamps = []; let i = 0, k = 0, running = true;
  const act = (async () => { for (const s of steps) {
      const wait = s.t * 1000 - (Date.now() - t0); if (wait > 0) await new Promise(r => setTimeout(r, wait));
      if (s.tap) await p.evaluate(sel => window.__tap(sel), s.tap);
      if (s.js) await p.evaluate(s.js);
      if (s.answer) { const a = await p.evaluate(() => (typeof cur !== 'undefined' && cur) ? cur.a : null);
        if (a !== null) s.type = String(s.answer === 'wrong' ? a + 7 : a) + '\n'; }
      if (s.type) { for (const ch of s.type) { if (ch === '\n') await p.keyboard.press('Enter'); else await p.keyboard.type(ch); await new Promise(r => setTimeout(r, s.delay || 140)); } }
      if (s.scroll) await p.evaluate(dy => window.scrollBy({top: dy, behavior: 'smooth'}), s.scroll);
    } })();
  while (Date.now() - t0 < T * 1000) {
    const f = `${dir}/f${String(i).padStart(5, '0')}.jpg`;
    if (i %% 10 === 0) await p.evaluate(clean);   // nudges pop in later (Dec 12): keep cleaning
    await p.screenshot({path: f, type: 'jpeg', quality: 92});
    stamps.push([f, (Date.now() - t0) / 1000]); i++;
  }
  await act;
  fs.writeFileSync(`${dir}/stamps.json`, JSON.stringify(stamps));
  await b.close();
})();
""" % (SCALE, CLEAN)


def rec(url, out, steps, t, vh=326, scroll_to='', pre=None):
    d = tempfile.mkdtemp(prefix='sitecap-rec-')
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False) as f:
        f.write(REC_NODE)
    try:
        subprocess.run(['node', f.name, url, d, json.dumps(steps), str(t), str(vh), scroll_to or '', json.dumps(pre) if pre else ''], check=True)
    finally:
        os.unlink(f.name)
    stamps = json.load(open(os.path.join(d, 'stamps.json')))
    lst = os.path.join(d, 'list.txt')
    with open(lst, 'w') as fh:
        for k, (fp, ts) in enumerate(stamps):
            nxt = stamps[k + 1][1] if k + 1 < len(stamps) else t
            fh.write(f"file '{fp}'\nduration {max(0.01, nxt - ts):.3f}\n")
        fh.write(f"file '{stamps[-1][0]}'\n")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst,
                    '-vf', 'fps=30,scale=trunc(iw/2)*2:trunc(ih/2)*2,format=yuv420p', '-t', str(t),
                    '-c:v', 'libx264', '-crf', '16', out], check=True)
    print(f'{len(stamps)} frames in {t:.1f} s = {len(stamps) / t:.1f} fps captured')


def frame(src, out, wy=None, wh=None, url=None, fps=30, push=1.0, whole_rows=True):
    """Place a recording into the framed layout (same chrome as pan --framed).
    push > 1: slow zoom-in over the clip (e.g. 1.06) so the picture never sits still between taps
    (Dec 12 critic E1: captions moving over a frozen capture still count as static)."""
    from PIL import Image, ImageDraw, ImageFont
    WY_, WH_ = wy or WY, wh or WH
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src],
                               capture_output=True, text=True).stdout)
    if whole_rows:      # trim the window to a gap that stays free of text through the whole recording
        import numpy as np
        ok = None
        for k in range(8):
            tmp = out + '.probe.png'
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{dur * (k + .5) / 8:.2f}', '-i', src,
                            '-frames:v', '1', '-vf', f'scale={WW}:-2', tmp], check=True)
            r = blank_rows(Image.open(tmp)); os.unlink(tmp)
            ok = r if ok is None else ok & r
        WH_ = min(WH_, len(ok))
        cut = np.where(ok[max(0, WH_ - 170):WH_])[0]
        if WH_ < len(ok) and len(cut):
            new = max(0, WH_ - 170) + int(cut[-1]) + 1
            if new != WH_:
                print(f'whole rows: window {WH_} -> {new} px')
            WH_ = new
    ov = Image.new('RGBA', (1080, 1920))
    d = ImageDraw.Draw(ov)
    fade = 14 if whole_rows else 70
    for i in range(fade):   # soft edge fades so no text line is sliced at the window edges (Dec 12 critic C2)
        a = int(255 * (1 - i / fade) ** 1.6)
        d.line([(WX, WY_ + i), (WX + WW - 1, WY_ + i)], fill=(255, 255, 255, a))
        d.line([(WX, WY_ + WH_ - 1 - i), (WX + WW - 1, WY_ + WH_ - 1 - i)], fill=(255, 255, 255, a))
    if url:
        d.rounded_rectangle((WX, WY_ - 78, WX + WW, WY_ - 14), 30, fill=(255, 255, 255, 235))
        try:
            fnt = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
        except OSError:
            fnt = ImageFont.load_default()
        d.text((WX + WW / 2, WY_ - 46), url, font=fnt, fill=(20, 32, 70, 255), anchor='mm')
    chrome = out + '.chrome.png'
    ov.save(chrome)
    zw = f"'{WW}*(1+{push - 1:.4f}*t/{dur:.3f})'" if push > 1 else str(WW)
    vf = (f"[1:v]scale=w={zw}:h=-2:eval=frame,crop={WW}:min(ih\\,{WH_}):(iw-{WW})/2:0[w];[0:v][w]overlay={WX}:{WY_}[b];[b][2:v]overlay=0:0,"
          f"drawbox=x={WX - 6}:y={WY_ - 6}:w={WW + 12}:h={WH_ + 12}:color=white@0.9:t=6,format=yuv420p")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i',
                    f"gradients=s=1080x1920:c0={BG}:c1=0x1b2a66:x0=0:y0=0:x1=1080:y1=1920:speed=0.02:r={fps}",
                    '-i', src, '-loop', '1', '-i', chrome, '-filter_complex', vf, '-t', f'{dur:.3f}', '-r', str(fps),
                    '-c:v', 'libx264', '-crf', '16', out], check=True)
    os.unlink(chrome)


def find(src, color):
    import numpy as np
    from PIL import Image
    c = np.asarray(Image.open(src).convert('RGB')).astype(int)
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    m = ((r > 180) & (g < 120) & (b < 120)) if color == 'red' else ((g > 140) & (r < 120) & (b < 150))
    rows = np.where(m.sum(1) > 50)[0]
    runs = []
    for y in rows:
        if runs and y - runs[-1][1] <= 40:
            runs[-1][1] = int(y)
        else:
            runs.append([int(y), int(y)])
    print(json.dumps(runs))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    s = sp.add_parser('shot'); s.add_argument('url'); s.add_argument('out'); s.add_argument('--js', action='append', default=[])
    q = sp.add_parser('pan'); q.add_argument('src'); q.add_argument('out')
    q.add_argument('--y0', type=int, required=True); q.add_argument('--y1', type=int, required=True)
    q.add_argument('--t', type=float, required=True); q.add_argument('--hold', type=float, default=0.6); q.add_argument('--framed', action='store_true'); q.add_argument('--wy', type=int); q.add_argument('--wh', type=int); q.add_argument('--url')
    f = sp.add_parser('find'); f.add_argument('src'); g = f.add_mutually_exclusive_group(required=True)
    g.add_argument('--red', action='store_true'); g.add_argument('--green', action='store_true')
    r = sp.add_parser('rec'); r.add_argument('url'); r.add_argument('out'); r.add_argument('--steps', required=True)
    r.add_argument('--t', type=float, required=True); r.add_argument('--vh', type=int, default=326); r.add_argument('--scroll-to', default='')
    r.add_argument('--pre', default='', help='JSON file {js: [...], until: expr, tries: n}: off-camera setup, reload until until() is true')
    fr = sp.add_parser('frame'); fr.add_argument('src'); fr.add_argument('out'); fr.add_argument('--wy', type=int); fr.add_argument('--wh', type=int); fr.add_argument('--url'); fr.add_argument('--push', type=float, default=1.0)
    for x in (q, fr):
        x.add_argument('--cut-rows', action='store_true', help='keep the exact window even if it slices a row')
    a = ap.parse_args()
    if a.cmd == 'shot':
        shot(a.url, a.out, [f"() => {{ {j} }}" for j in a.js])
    elif a.cmd == 'pan':
        pan(a.src, a.out, a.y0, a.y1, a.t, hold=a.hold, framed=a.framed, wy=a.wy, wh=a.wh, url=a.url, whole_rows=not a.cut_rows)
    elif a.cmd == 'rec':
        rec(a.url, a.out, json.load(open(a.steps)), a.t, a.vh, a.scroll_to, json.load(open(a.pre)) if a.pre else None)
    elif a.cmd == 'frame':
        frame(a.src, a.out, a.wy, a.wh, a.url, push=a.push, whole_rows=not a.cut_rows)
    else:
        find(a.src, 'red' if a.red else 'green')

#@@ FILE slots.py
#!/usr/bin/env python3
"""Slot Bot: checks one day's plan BEFORE scheduling (F3 + the daily cap).
  - at most 8 posts on TikTok, all businesses together (Bekir Dec 29: "MAKE THE CAP 8"); 6 elsewhere; no minimum
  - same platform: >= 2 h apart (F3); 12:00-23:00 ET only
  - videos get the best hours first (winners.md: 10 AM / 6 PM ET), so it suggests a fix
Input: text file, one post per line: "<platform> <HH:MM> <video|slides> [name]"
Usage: python3 social/studio/slots.py plan.txt   (exit 1 if anything fails)"""
import sys, collections

CAP = {'tiktok': 8, 'tt': 8}  # every other platform: 6
def mins(t): h, m = t.split(':'); return int(h) * 60 + int(m)

def main(a):
    if not a: print(__doc__); return 2
    by = collections.defaultdict(list)
    for ln in open(a[0]):
        x = ln.split()
        if len(x) >= 3 and not ln.startswith('#'): by[x[0].lower()].append((mins(x[1]), x[1], x[2], ' '.join(x[3:])))
    bad = 0
    for plat, ps in sorted(by.items()):
        ps.sort(); err = []
        cap = CAP.get(plat, 6)
        if len(ps) > cap: err.append(f'{len(ps)} posts (cap is {cap})')
        for p in ps:
            if not 12 * 60 <= p[0] <= 23 * 60: err.append(f'{p[1]} outside 12:00-23:00 ET')
        for p, q in zip(ps, ps[1:]):
            if q[0] - p[0] < 120: err.append(f'{p[1]} -> {q[1]} only {q[0]-p[0]} min apart (need 120)')
        vids = [p for p in ps if p[2].startswith('vid')]
        if vids and not any(abs(p[0] - 18 * 60) <= 30 for p in vids): err.append('no video near 6 PM ET (best slot)')
        bad += bool(err)
        print(f"{'PASS' if not err else 'FAIL'}  {plat:9} {len(ps)} posts: " + ', '.join(p[1] for p in ps))
        for e in err: print('   FAIL', e)
    print('SLOT BOT: ' + ('ALL PASS' if not bad else f'{bad} platform(s) FAIL -> respace before scheduling'))
    print('   tip: 6 slots 2 h apart fit 12:00, 14:00, 16:00, 18:00 (video), 20:00, 22:00')
    return 1 if bad else 0

if __name__ == '__main__': sys.exit(main(sys.argv[1:]))

#@@ FILE still2motion.py
#!/usr/bin/env python3
"""still2motion: turn one AI still (Pixar-style 3D frame) into a moving 1080x1920 shot, locally, for 0 credits.

Why: an AI video clip costs ~1,500-3,900 ElevenLabs credits; a still costs ~300. Most shots only need
camera motion + a living character, which we can do here. Save real AI video for 1-2 money shots.

What it does:
  - cuts the character out (local matte, cached) -> 2 layers: background (character inpainted away) and character
  - 2.5D parallax: background drifts slowly, character drifts more (depth)
  - camera move: push | pull | pan-left | pan-right | punch (fast zoom on a beat) | shake
  - character "life": slow breathing scale + tiny sway, so a still never looks frozen
  - renders 30 fps H.264, exact length, sub-pixel moves (the old version rounded every frame to whole pixels = jitter)

Usage:
  python3 social/studio/still2motion.py in.png out.mp4 --dur 3.0 --move push [--shake 0.4] [--punch-at 1.2]
          [--no-cutout | --cutout] [--frame 1.2,1.0]
  python3 social/studio/still2motion.py --mattes social/vid/lib/jake/*.jpg     # cache the cut-outs of new stills

--frame zoom,anchor re-crops the still from its full-resolution source (anchor 0 = keep the top, 1 = keep the bottom).
vstudio's auto-layout sets it so a card never lands on the face.

Mattes: the cut-out needs a big model (a gigabyte download and ~4 GB of memory per shot in a fresh container: 40-85 s
per still, 10 minutes per video). A still's matte never changes, so it is computed once and stored next to the library
(vid/lib/jake/mattes/<content hash>.png, ~50 KB). Known stills now need no model at all and can render in parallel.
Model = birefnet-general-lite (MIT; cleaner hands and hair than isnet in a side-by-side, 10 s a still). NOT rembg's
default: since 2.0.9x that is BRIA RMBG-2.0, whose license needs a paid agreement for commercial use, and our videos
are ads.
"""
import argparse, hashlib, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter

W, H, FPS = 1080, 1920, 30
M = 1.25                                  # work at 1.25x so moves never show an edge
MODEL = os.environ.get('MATTE_MODEL', 'birefnet-general-lite')
MATTE_W, MATTE_H = 810, 1440
LIB = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'vid', 'lib', 'jake'))
LIB_MATTES = os.path.join(LIB, 'mattes')
USER_MATTES = os.path.expanduser('~/.cache/vstudio/mattes')


def cover(img, w, h):
    s = max(w / img.width, h / img.height)
    img = img.resize((max(w, round(img.width * s)), max(h, round(img.height * s))), Image.LANCZOS)
    x, y = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))


def cover_crop(img):
    """The 9:16 part of the still at its own full resolution."""
    cw, ch = min(img.width, img.height * W / H), min(img.height, img.width * H / W)
    x, y = (img.width - cw) / 2, (img.height - ch) / 2
    return img.crop((round(x), round(y), round(x + cw), round(y + ch)))


def reframe(img, frame):
    if not frame or frame[0] <= 1.0:
        return img
    z, fy = frame
    w, h = img.width / z, img.height / z
    x, y = (img.width - w) / 2, fy * (img.height - h)
    return img.crop((round(x), round(y), round(x + w), round(y + h)))


def ease(t):
    return t * t * (3 - 2 * t)


def is_graphic(img):
    """Our own typed graphics (maps, tables, cards): flat fills, so cutting a 'character' out of them only blurs them."""
    a = np.asarray(img.convert('L').resize((540, 960)), np.int16)
    return float((np.abs(np.diff(a, axis=1)) <= 1).mean()) > 0.9


def matte_key(path):
    with open(path, 'rb') as f:
        return hashlib.sha1(f.read()).hexdigest()[:16]


_ses = None


def matte(path, log=print):
    """Character matte of the 9:16 crop as an 'L' image, from the cache or freshly cut. None = no subject found."""
    key = matte_key(path)
    for d in (LIB_MATTES, USER_MATTES):
        p = os.path.join(d, key + '.png')
        if os.path.exists(p):
            m = Image.open(p).convert('L')
            return m if np.asarray(m).mean() > 8 else None
    global _ses
    from rembg import remove, new_session
    if _ses is None:
        import onnxruntime as ort
        o = ort.SessionOptions()
        o.enable_cpu_mem_arena = False      # with the arena on, memory grew past 12 GB after four stills
        o.enable_mem_pattern = False
        _ses = new_session(MODEL, sess_opts=o)
    log(f'still2motion: cutting out {os.path.basename(path)} ({MODEL}); cached after this')
    im = cover_crop(Image.open(path).convert('RGB')).resize((MATTE_W, MATTE_H), Image.LANCZOS)
    m = remove(im, session=_ses, only_mask=True).convert('L')
    d = LIB_MATTES if os.path.dirname(os.path.abspath(path)) == LIB else USER_MATTES
    os.makedirs(d, exist_ok=True)
    m.save(os.path.join(d, key + '.png'), optimize=True)
    return m if np.asarray(m).mean() > 8 else None


def layers(path, cutout=None, frame=None, over=M):
    """(background RGB, premultiplied character RGBA or None) at `over` x frame size, as uint8 arrays."""
    import cv2
    size = (round(W * over), round(H * over))
    src = cover_crop(Image.open(path).convert('RGB'))
    if cutout is None:
        cutout = not is_graphic(src)
    m = matte(path) if cutout else None
    full = reframe(src, frame).resize(size, Image.LANCZOS)
    if m is None:
        return np.asarray(full), None
    alpha = reframe(m, frame).resize(size, Image.BICUBIC)
    # clean edge: shrink the matte 3 px and feather it so no halo line shows when layers move
    soft = np.asarray(alpha.filter(ImageFilter.MinFilter(7)).filter(ImageFilter.GaussianBlur(2)))
    # background: inpaint the subject away (OpenCV Telea) so parallax reveals set, not a ghost of him
    hard = np.asarray(alpha.filter(ImageFilter.MaxFilter(21))) > 20
    rgb = np.asarray(full)
    small = (size[0] // 3, size[1] // 3)
    filled = cv2.inpaint(cv2.resize(rgb, small, interpolation=cv2.INTER_AREA),
                         cv2.resize(hard.astype(np.uint8) * 255, small, interpolation=cv2.INTER_NEAREST), 9,
                         cv2.INPAINT_TELEA)
    filled = cv2.GaussianBlur(cv2.resize(filled, size, interpolation=cv2.INTER_CUBIC), (0, 0), 3)
    k = cv2.GaussianBlur(hard.astype(np.float32), (0, 0), 6)[..., None]
    bg = (filled * k + rgb * (1 - k)).astype(np.uint8)
    a = soft.astype(np.float32)[..., None] / 255
    return bg, np.dstack([(rgb * a).astype(np.uint8), soft])


def motion(i, n, move, punch_at=None):
    """Camera (zoom, pan px) at frame i. layout.move_scale() mirrors this: change both."""
    e = ease(i / max(1, n - 1))
    zoom, px = 1.0, 0.0
    if move == 'push': zoom = 1.0 + 0.08 * e
    elif move == 'pull': zoom = 1.08 - 0.08 * e
    elif move == 'pan-left': px = 60 - 120 * e; zoom = 1.04
    elif move == 'pan-right': px = -60 + 120 * e; zoom = 1.04
    elif move == 'punch': zoom = 1.0 + 0.03 * e
    if punch_at is not None:
        k = (i / FPS - punch_at) / 0.12
        zoom *= 1.0 + 0.12 * (1 / (1 + math.exp(max(-60, min(60, -6 * k)))))   # snap in at the beat and hold
    return zoom, px


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src', nargs='?'); ap.add_argument('out', nargs='?')
    ap.add_argument('--dur', type=float, default=3.0)
    ap.add_argument('--move', default='push', choices=['push', 'pull', 'pan-left', 'pan-right', 'punch', 'still'])
    ap.add_argument('--shake', type=float, default=0.0, help='0-1 camera shake strength')
    ap.add_argument('--punch-at', type=float, default=None, help='seconds: fast 12%% zoom-in hit (comedy beat)')
    ap.add_argument('--no-cutout', action='store_true', help='skip parallax (no character layer)')
    ap.add_argument('--cutout', action='store_true', help='force the character layer (default: on, except flat graphics)')
    ap.add_argument('--frame', help='zoom,anchor re-crop of the still')
    ap.add_argument('--open', help='z0,z1,anchor,seconds: start punched in on the face, ease out (hook shot)')
    ap.add_argument('--fps', type=int, default=FPS)
    ap.add_argument('--mattes', nargs='+', help='only compute and cache mattes for these stills')
    a = ap.parse_args()
    if a.mattes:
        for f in a.mattes:
            m = matte(f)
            print(os.path.basename(f), 'no subject' if m is None else f'subject {np.asarray(m).mean() / 255:.0%} of frame')
        return
    if not (a.src and a.out):
        ap.error('src and out are required')

    import cv2
    cv2.setNumThreads(2)
    frame = [float(x) for x in a.frame.split(',')] if a.frame else None
    opn = [float(x) for x in a.open.split(',')] if a.open else None
    over = 1.42 if (opn and max(opn[:2]) > 1.05) else M      # 1.42x = the stills' own 1536 px: keeps the hook close-up sharp
    bg, fg = layers(a.src, False if a.no_cutout else True if a.cutout else None, frame, over)
    bh, bw = bg.shape[:2]
    n = round(a.dur * a.fps)
    proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                             '-r', str(a.fps), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12',
                             '-pix_fmt', 'yuv420p', '-movflags', '+faststart', a.out], stdin=subprocess.PIPE)
    rng = np.random.default_rng(7)
    shake_x = np.convolve(rng.normal(0, 1, n + 20), np.ones(6) / 6, 'same')[:n]
    shake_y = np.convolve(rng.normal(0, 1, n + 20), np.ones(6) / 6, 'same')[:n]

    def warp(img, s, dx, dy, z, ty):
        A = np.float32([[s * z, 0, (W / 2 + dx - s * bw / 2) * z + W / 2 * (1 - z)],
                        [0, s * z, (H / 2 + dy - s * bh / 2) * z + ty]])
        return cv2.warpAffine(img, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

    for i in range(n):
        zoom, px = motion(i * FPS / a.fps, n * FPS / a.fps, a.move, a.punch_at)
        sx = sy = 0.0
        if a.shake:
            sx, sy = shake_x[i] * 14 * a.shake, shake_y[i] * 14 * a.shake
        s = zoom / over
        z, ty = 1.0, 0.0
        if opn:
            e = ease(min(1.0, i / max(1.0, opn[3] * a.fps)))
            z = opn[0] + (opn[1] - opn[0]) * e
            ty = -opn[2] * H * (z - 1)
        fr = warp(bg, s, px * 0.6 + sx, sy, z, ty)
        if fg is not None:
            sec = i / a.fps
            breathe = 1 + 0.012 * math.sin(2 * math.pi * sec / 2.6)
            sway = 3 * math.sin(2 * math.pi * sec / 4.1)
            f = warp(fg, s * 1.008 * breathe, px * 1.15 + sx * 1.1 + sway, sy * 1.1, z, ty)
            inv = cv2.cvtColor(255 - f[..., 3], cv2.COLOR_GRAY2RGB)
            fr = cv2.add(f[..., :3], cv2.multiply(fr, inv, scale=1 / 255))
        proc.stdin.write(fr.tobytes())
    proc.stdin.close()
    sys.exit(proc.wait())


if __name__ == '__main__':
    main()

#@@ FILE stills.py
#!/usr/bin/env python3
"""stills: our own scene-still generator, 0 credits (Bekir Dec 8: "use no money or outside credits build out the code urself").

  ~/.venvs/jv/bin/python social/studio/stills.py out.png --prompt "Jake in a subway car..." [--ref a.jpg,b.jpg] [--seed 3]

  model     SDXL 1.0 base (open weights, CreativeML OpenRAIL++-M: commercial use allowed)
  speed     LCM-LoRA -> 8 steps instead of 30-50 (CPU, bf16)
  identity  IP-Adapter Plus (ViT-H) fed with Jake's existing stills, so the same Pixar-style character shows up
  output    768x1344 (SDXL's native 9:16 bucket), then polish.py's Real-ESRGAN x4 -> 1080x1920+ for animation

Weights in ~/.cache/sdxl (see setup at the bottom of VIDEO-PLAYBOOK.md section 6).
"""
import argparse, glob, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import torch

C = os.path.expanduser('~/.cache/sdxl')
JAKE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'vid', 'lib', 'jake')
STYLE = ('Pixar-style 3D animated film still, Disney Pixar character design, soft cinematic lighting, '
         'high detail, vertical composition')
NEG = ('photo, photorealistic, text, letters, watermark, logo, signature, deformed, extra fingers, extra limbs, '
       'blurry, lowres, jpeg artifacts, ugly, duplicate face')


FACES = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'vid', 'lib', 'jake-face')
FACE_PICK = ['00-', '01-', '02-', '04-', '05-', '08-', '11-', '13-', '16-']   # awake, front-ish Jake faces


def load(ip=True, face=True):
    from diffusers import StableDiffusionXLPipeline, LCMScheduler
    p = StableDiffusionXLPipeline.from_single_file(os.path.join(C, 'sd_xl_base_1.0.safetensors'), torch_dtype=torch.bfloat16)
    p.scheduler = LCMScheduler.from_config(p.scheduler.config)
    p.load_lora_weights(os.path.join(C, 'lcm-lora-sdxl.safetensors'))
    p.fuse_lora()
    if ip:
        w = ['ip-adapter-plus_sdxl_vit-h.safetensors'] + (['ip-adapter-plus-face_sdxl_vit-h.safetensors'] if face else [])
        p.load_ip_adapter(os.path.join(C, 'ip'), subfolder=['sdxl_models'] * len(w), weight_name=w,
                          image_encoder_folder='models/image_encoder', torch_dtype=torch.bfloat16)
    p.vae.enable_tiling()
    return p


def sr_x4(im):
    """Real-ESRGAN animevideov3 x4 (polish.py's net)"""
    import numpy as np
    from PIL import Image
    from polish import load_sr
    if not hasattr(sr_x4, 'm'):
        sr_x4.m = load_sr('anime')
    x = torch.from_numpy(np.asarray(im, dtype=np.float32) / 255).permute(2, 0, 1)[None]
    with torch.no_grad(), torch.autocast('cpu', dtype=torch.bfloat16):
        y = sr_x4.m(x)
    return Image.fromarray((y.float().clamp(0, 1)[0].permute(1, 2, 0).numpy() * 255).astype('uint8'))


def hires_only(path, prompt, strength, steps, cfg, seed):
    """'hires fix' in its own process (with the IP-Adapter loaded, the 1.25x pass ran past 15 GB): Real-ESRGAN x4,
    resize to 960x1680, SDXL img2img at low strength redraws fine detail. Text encoders are freed after encoding."""
    import gc
    from PIL import Image
    from diffusers import StableDiffusionXLImg2ImgPipeline, LCMScheduler
    p = StableDiffusionXLImg2ImgPipeline.from_single_file(os.path.join(C, 'sd_xl_base_1.0.safetensors'), torch_dtype=torch.bfloat16)
    p.scheduler = LCMScheduler.from_config(p.scheduler.config)
    p.load_lora_weights(os.path.join(C, 'lcm-lora-sdxl.safetensors')); p.fuse_lora()
    p.vae.enable_tiling()
    with torch.no_grad():
        pe, npe, ppe, nppe = p.encode_prompt(f'{prompt}. {STYLE}', negative_prompt=NEG, do_classifier_free_guidance=cfg > 1)
    p.text_encoder = p.text_encoder_2 = None; gc.collect()
    big = sr_x4(Image.open(path).convert('RGB')).resize((960, 1680), Image.LANCZOS)
    g = torch.Generator().manual_seed(seed)
    with torch.no_grad():
        im = p(prompt_embeds=pe, negative_prompt_embeds=npe, pooled_prompt_embeds=ppe, negative_pooled_prompt_embeds=nppe,
               image=big, strength=strength, num_inference_steps=max(steps, int(round(3 / strength))), guidance_scale=cfg,
               generator=g).images[0]
    im.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out'); ap.add_argument('--prompt', required=True)
    ap.add_argument('--ref', default='', help='comma list of Jake reference images (default: lib/jake/*.jpg)')
    ap.add_argument('--ip', type=float, default=0.45, help='how strongly to copy the reference scenes/style')
    ap.add_argument('--face', type=float, default=0.6, help='how strongly to copy Jake\'s face (lib/jake-face)')
    ap.add_argument('--steps', type=int, default=8); ap.add_argument('--cfg', type=float, default=1.5)
    ap.add_argument('--w', type=int, default=768); ap.add_argument('--h', type=int, default=1344)
    ap.add_argument('--seed', type=int, default=3); ap.add_argument('--n', type=int, default=1)
    ap.add_argument('--hires', type=float, default=0.0, help='hires pass (off: measured worse than SR alone, TOPIQ 0.488 vs 0.533)')
    ap.add_argument('--sr', type=int, default=1, help='Real-ESRGAN x4 then area-down to 1536x2688 (TOPIQ 0.42 -> 0.53)')
    ap.add_argument('--hires-only', type=float, default=0)
    a = ap.parse_args()
    torch.set_num_threads(os.cpu_count() or 4)
    if a.hires_only:
        return hires_only(a.out, a.prompt, a.hires_only, a.steps, a.cfg, a.seed)
    from PIL import Image
    t0 = time.time()
    refs = [r for r in a.ref.split(',') if r] or sorted(glob.glob(os.path.join(JAKE, '*.jpg')))[:4]
    use_ip = a.ip > 0 and refs
    faces = [f for f in sorted(glob.glob(os.path.join(FACES, '*.jpg'))) if os.path.basename(f)[:3] in FACE_PICK]
    use_face = bool(use_ip) and a.face > 0 and bool(faces)
    p = load(ip=bool(use_ip), face=use_face)
    kw = {}
    if use_ip:
        imgs = [[Image.open(r).convert('RGB') for r in refs]]
        if use_face:
            p.set_ip_adapter_scale([a.ip, a.face]); imgs.append([Image.open(f).convert('RGB') for f in faces])
        else:
            p.set_ip_adapter_scale(a.ip)
        kw['ip_adapter_image'] = imgs
    print(f'load {time.time() - t0:.0f}s, refs {len(refs) if use_ip else 0}', flush=True)
    outs = []
    for k in range(a.n):
        g = torch.Generator().manual_seed(a.seed + k)
        with torch.no_grad():
            im = p(prompt=f'{a.prompt}. {STYLE}', negative_prompt=NEG, width=a.w, height=a.h,
                   num_inference_steps=a.steps, guidance_scale=a.cfg, generator=g, **kw).images[0]
        o = a.out if a.n == 1 else a.out.replace('.png', f'-{k}.png')
        if a.sr:
            from PIL import Image as _I
            im = sr_x4(im).resize((1536, 2688), _I.LANCZOS)
        im.save(o)
        outs.append(o)
        print(f'{o} {time.time() - t0:.0f}s', flush=True)
    return outs


if __name__ == '__main__':
    # each heavy stage runs in its own process so memory is fully given back between them (15 GB box):
    # 1) base images with IP-Adapter, 2) hires pass per image
    import subprocess
    argv = sys.argv[1:]
    if '--hires-only' in argv or '--base' in argv:
        if '--base' in argv:
            argv.remove('--base'); sys.argv = [sys.argv[0]] + argv
        main()
    else:
        r = subprocess.run([sys.executable, os.path.abspath(__file__), '--base'] + argv, check=True)
        ns = argparse.ArgumentParser(add_help=False)
        ns.add_argument('out'); ns.add_argument('--prompt'); ns.add_argument('--n', type=int, default=1)
        ns.add_argument('--hires', type=float, default=0.0); ns.add_argument('--seed', type=int, default=3)
        ns.add_argument('--steps', type=int, default=8); ns.add_argument('--cfg', type=float, default=1.5)
        a, _ = ns.parse_known_args(argv)
        if a.hires > 0:
            for k in range(a.n):
                o = a.out if a.n == 1 else a.out.replace('.png', f'-{k}.png')
                subprocess.run([sys.executable, os.path.abspath(__file__), o, '--prompt', a.prompt, '--hires-only', str(a.hires),
                                '--steps', str(a.steps), '--cfg', str(a.cfg), '--seed', str(a.seed + k)], check=True)
                print(f'{o} hires done', flush=True)

#@@ FILE t5_fetch.py
#!/usr/bin/env python3
"""t5_fetch: LTX's T5-XXL text encoder for ltx_i2v.py, as bf16 shards in ~/.cache/ltx/t5 (~9.5 GB instead of 19 GB fp32).
HF only ships it as 4 fp32 shards now (model.safetensors 404s), so each shard is downloaded, cast to bf16, rewritten and
the fp32 file deleted before the next one: peak extra disk ~5 GB. Idempotent."""
import json, os, subprocess
import torch
from safetensors.torch import load_file, save_file
D = os.path.expanduser('~/.cache/ltx/t5'); os.makedirs(D, exist_ok=True)
U = 'https://huggingface.co/Lightricks/LTX-Video-0.9.7-distilled/resolve/main/text_encoder/'
idx = os.path.join(D, 'model.safetensors.index.json')
subprocess.run(['curl', '-sfL', '--retry', '4', '-o', idx, U + 'model.safetensors.index.json'], check=True)
for f in sorted(set(json.load(open(idx))['weight_map'].values())):
    out = os.path.join(D, f)
    if os.path.exists(out + '.bf16ok'):
        continue
    subprocess.run(['curl', '-sfL', '--retry', '4', '-o', out, U + f], check=True)
    sd = {k: v.to(torch.bfloat16) for k, v in load_file(out).items()}
    save_file(sd, out + '.tmp', metadata={'format': 'pt'}); os.replace(out + '.tmp', out)
    open(out + '.bf16ok', 'w').close(); print('bf16', f, flush=True)
c = os.path.join(D, 'config.json'); cfg = json.load(open(c)); cfg['torch_dtype'] = 'bfloat16'; json.dump(cfg, open(c, 'w'), indent=1)
print('t5 ok')

#@@ FILE test_director.py
"""python3 social/studio/test_director.py  -- the director's choices, with every heavy tool faked. Runs in a second."""
import importlib.util, json, os, shutil, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import director as D


def write(path, text):
    with open(path, 'w') as f:
        f.write(text)


def read(path):
    with open(path) as f:
        return f.read()


GOOD = dict(score=5.0, jake=0.9, eyes=0.0, warp=2.0, own=3.0, blob=0.0, drift=1.0)


class Engines(unittest.TestCase):
    def test_order(self):
        both = ['wan', 'ltx']
        self.assertEqual(D.engines({}, both), ['wan', 'ltx'])
        self.assertEqual(D.engines({'end': 'same'}, both), ['wan', 'ltx'])       # the old default pin is not a picture
        self.assertEqual(D.engines({'end': ''}, both), ['wan', 'ltx'])
        self.assertEqual(D.engines({'end': '/x/end.png'}, both), ['ltx'])        # must land on a picture
        self.assertEqual(D.engines({'engine': 'ltx'}, both), ['ltx'])
        self.assertEqual(D.engines({}, ['ltx']), ['ltx'])                        # box without the new weights
        self.assertEqual(D.engines({'engine': 'wan'}, ['ltx']), [])


class Gates(unittest.TestCase):
    def test_each_gate(self):
        self.assertTrue(D.passes(GOOD, {}))
        for bad in ({'jake': 0.5}, {'eyes': 0.5}, {'blob': 0.2}, {'warp': 9.0}, {'drift': 120}):
            self.assertFalse(D.passes({**GOOD, **bad}, {}), bad)

    def test_same_face_beats_the_old_absolute_score(self):
        """Dec 25: at 544x960 true Jake read jake 0.70 / same 0.92, a stranger jake 0.75 / same 0.86."""
        self.assertTrue(D.passes({**GOOD, 'jake': 0.70, 'same': 0.92}, {}))
        self.assertFalse(D.passes({**GOOD, 'jake': 0.95, 'same': 0.86}, {}))
        self.assertTrue(D.passes({**GOOD, 'same': 0.966, 'keeps': 0.91}, {}))    # turns to profile, still Jake (Dec 26)
        self.assertFalse(D.passes({**GOOD, 'same': 0.966, 'keeps': 0.70}, {}))   # someone else halfway through

    @unittest.skipUnless(importlib.util.find_spec('cv2'), 'needs OpenCV (cv2); skipped where it is not installed')
    def test_tone_match_gives_a_take_the_light_of_its_still(self):
        """Dec 27: the motion model darkens shadows; a cut from the still to its take looked like a lamp going out."""
        import cv2
        import numpy as np
        d = tempfile.mkdtemp()
        try:
            y, x = np.mgrid[0:480, 0:270]
            still = np.dstack([(40 + x * .6), (60 + y * .35), (50 + (x + y) * .25)]).astype(np.uint8)
            dark = np.clip((still.astype(float) - 128) * 1.25 + 100, 0, 255).astype(np.uint8)
            cv2.imwrite(d + '/still.png', still)
            v = cv2.VideoWriter(d + '/final.mp4', cv2.VideoWriter_fourcc(*'mp4v'), 24, (270, 480))
            for _ in range(8):
                v.write(dark)
            v.release()
            D.tone_match(d + '/still.png', d + '/final.mp4', d + '/log.txt')
            cap = cv2.VideoCapture(d + '/final.mp4'); got = [f for ok, f in (cap.read() for _ in range(20)) if ok]
            self.assertEqual(len(got), 8)
            self.assertGreater(abs(float(dark.mean()) - float(still.mean())), 15)
            self.assertLess(abs(float(got[5].mean()) - float(still.mean())), 5)
        finally:
            shutil.rmtree(d)

    def test_tone_curve_never_bands_or_folds(self):
        import numpy as np
        r = np.random.RandomState(1)
        lut = D.tone_curve(r.randint(0, 255, (50, 50, 3)), r.randint(90, 110, (50, 50, 3))).astype(int)[0]
        self.assertTrue((np.diff(lut, axis=0) >= 0).all())
        self.assertLessEqual(int(np.diff(lut, axis=0).max()), 2)

    def test_no_jake_no_face_gate(self):
        self.assertTrue(D.passes({**GOOD, 'jake': 0.0, 'eyes': 1.0}, {'jake': False}))

    def test_real_running_is_not_mess(self):
        self.assertTrue(D.passes({**GOOD, 'warp': 6.15, 'own': 6.77}, {}))       # H3's real run, Dec 25
        self.assertFalse(D.passes({**GOOD, 'warp': 6.15, 'own': 1.0}, {}))       # same mess, nothing moving


class Words(unittest.TestCase):
    def test_camera_moves_go_to_the_finish_not_the_model(self):
        """Ep 10: 'the camera slowly pushes in' + echo = ghost hair. The model never hears a camera move."""
        self.assertEqual(D.hold_camera('He reads. The camera slowly pushes in to his face'), ('He reads. The camera holds still', True))
        self.assertEqual(D.hold_camera('He runs. The camera holds still'), ('He runs. The camera holds still', False))
        self.assertEqual(D.hold_camera('He runs fast'), ('He runs fast. The camera holds still', False))
        self.assertEqual(D.hold_camera('The camera zooms in. He gasps.'), ('He gasps. The camera holds still', True))

    def test_jake_is_described_only_when_he_is_there(self):
        got = []; keep = D.sh; D.sh = lambda args, log, cwd=None: got.append(list(map(str, args)))
        try:
            shot = {'prompt': 'a street', 'motion': 'he runs'}
            D.wan_take(shot, 's.png', 'o.mp4', 48, 7, 'log'); D.wan_take({**shot, 'jake': False}, 's.png', 'o.mp4', 48, 7, 'log')
        finally:
            D.sh = keep
        self.assertIn('bulbous', got[0][-1]); self.assertNotIn('bulbous', got[1][-1])
        self.assertIn('a street. he runs.', got[1][-1]); self.assertEqual(got[0][got[0].index('--frames') + 1], '52')


    def test_light_is_held_unless_the_story_is_the_light(self):
        got = []; keep = D.sh; D.sh = lambda args, log, cwd=None: got.append(list(map(str, args)))
        try:
            shot = {'prompt': 'a desk', 'motion': 'the sun comes up'}
            D.wan_take(shot, 's.png', 'o.mp4', 48, 7, 'log'); D.wan_take({**shot, 'light': 'live'}, 's.png', 'o.mp4', 48, 7, 'log')
        finally:
            D.sh = keep
        self.assertEqual(['--raw-color' in g for g in got], [False, True])
        self.assertEqual(got[0][got[0].index('--echo') + 1], '2')

    def test_only_the_frames_the_cut_keeps_are_judged(self):
        got = []; keep = D.sh
        class Out: stdout = 'noise\n{"file": "a.mp4", "score": 1.0}\n{"file": "b.mp4", "score": 2.0}\nBEST {}'
        D.sh = lambda args, log, cwd=None: got.append(list(map(str, args))) or Out
        try:
            rows = D.score_takes({'prompt': 'p', 'frames': 40, 'jake': False}, '/d', 's.png', ['/d/a.mp4', '/d/b.mp4'], 'log')
        finally:
            D.sh = keep
        self.assertEqual([r['file'] for r in rows], ['/d/b.mp4', '/d/a.mp4'])
        self.assertEqual(got[0][got[0].index('--use') + 1], '44'); self.assertNotIn('--still', got[0])


class Motion(unittest.TestCase):
    """make_motion with fake animators and a fake judge."""

    def setUp(self):
        self.d = tempfile.mkdtemp(); self.made = []; self.scores = {}
        self.keep = (D.TAKE, D.installed, D.score_takes, D.sh)

        def animator(name):
            def take(sh_, still, raw, need, seed, log):
                self.made.append((name, seed))
                if self.scores.get((name, seed), GOOD) is not None:
                    write(raw, f'{name}{seed}')
            return take

        def judge(sh_, d, still, files, log):
            _, name, seed = os.path.basename(files[0]).split('.')[0].split('-')
            return [{**GOOD, **(self.scores.get((name, int(seed))) or {}), 'file': files[0]}]

        def tool(args, log, cwd=None):
            if 'animate.py' in str(args[1]):
                self.made.append('rig'); write(args[3], 'rig')

        D.TAKE = {'wan': animator('wan'), 'ltx': animator('ltx')}
        D.installed, D.score_takes, D.sh = (lambda: ['wan', 'ltx']), judge, tool

    def tearDown(self):
        D.TAKE, D.installed, D.score_takes, D.sh = self.keep
        shutil.rmtree(self.d)

    def run_(self, **shot):
        self.rep = {}
        out = D.make_motion({'id': 's', 'frames': 48, 'prompt': 'p', 'motion': 'm', **shot}, self.d, 's.png', 'log', self.rep)
        json.dumps(self.rep)                                                    # the report must stay writable
        return read(out)

    def test_first_clean_take_wins(self):
        self.assertEqual(self.run_(), 'wan7'); self.assertEqual(self.made, [('wan', 7)])
        self.assertEqual(self.rep['take_pick']['engine'], 'wan')

    def test_bad_take_tries_next_seed_then_next_animator_then_rig(self):
        bad = {'jake': 0.3}
        self.scores = {('wan', 7): bad}
        self.assertEqual(self.run_(), 'wan21')
        shutil.rmtree(self.d); os.makedirs(self.d); self.made.clear()
        self.scores = {('wan', 7): bad, ('wan', 21): None}                      # None = the animator crashed
        self.assertEqual(self.run_(), 'ltx7')
        shutil.rmtree(self.d); os.makedirs(self.d); self.made.clear()
        self.scores = {(e, s): bad for e in ('wan', 'ltx') for s in (7, 21, 42)}
        self.assertEqual(self.run_(), 'rig'); self.assertIn('fallback', self.rep); self.assertEqual(len(self.made), 6)

    def test_passing_but_off_model_keeps_looking_and_takes_the_best(self):
        self.scores = {('wan', 7): {'jake': 0.845, 'score': 3.0}, ('wan', 21): {'jake': 0.85, 'score': 4.0}}
        self.assertEqual(self.run_(), 'wan21'); self.assertNotIn(('ltx', 7), self.made)

    def test_unsure_likeness_tries_once_more(self):
        self.scores = {('wan', 7): {'same': 0.89, 'score': 3.0}, ('wan', 21): {'same': 0.93, 'score': 4.0}}
        self.assertEqual(self.run_(), 'wan21')

    def test_a_rerun_forgets_the_old_verdict(self):
        rep = {'fallback': 'rig (no generated take passed)', 'take_pick': {'seed': 1}}
        D.make_motion({'id': 's', 'frames': 48, 'prompt': 'p', 'motion': 'm'}, self.d, 's.png', 'log', rep)
        self.assertNotIn('fallback', rep); self.assertEqual(rep['take_pick']['seed'], 7)

    def test_rig_shot_never_wakes_an_animator(self):
        self.assertEqual(self.run_(kind='rig'), 'rig'); self.assertEqual(self.made, ['rig'])

    def test_second_run_costs_nothing(self):
        self.run_(); self.made.clear(); self.run_(); self.assertEqual(self.made, [])


if __name__ == '__main__':
    unittest.main()

#@@ FILE test_shotscore.py
"""Checks for shotscore's likeness rule with made-up faces (no weights). Run: ~/.venvs/jv/bin/python social/studio/test_shotscore.py"""
import os, sys, unittest
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import shotscore as S
except ImportError as e:                                   # the judge needs torch; a plain machine has none
    print('skipped: needs', e.name); sys.exit(0)


def unit(deg):
    """A face as a direction: the further apart two directions, the less alike the faces."""
    return np.array([np.cos(np.radians(deg)), np.sin(np.radians(deg))])


class SameFace(unittest.TestCase):
    """A frame here is just the list of face directions in it."""

    def setUp(self):
        self.keep = S.soft_faces; S.soft_faces = lambda frame, fa: list(frame)

    def tearDown(self):
        S.soft_faces = self.keep

    def look(self, frames, still=(0,)):
        return S.same_face(frames, still, None, lambda faces: np.stack([unit(d) for d in faces]))

    def test_same_person(self):
        self.assertEqual(self.look([[0]] * 48), (1.0, 1.0))

    def test_stranger_from_the_first_frames(self):
        same, keeps = self.look([[0], [15]] + [[30]] * 46)
        self.assertLess(same, 0.88)

    def test_slow_turn_of_the_head_is_fine(self):
        same, keeps = self.look([[max(0, i - 12)] for i in range(48)])          # ends 35 degrees off: 0.82 to the still
        self.assertGreater(same, 0.99); self.assertGreater(keeps, 0.95)

    def test_swap_halfway_is_caught(self):
        same, keeps = self.look([[0]] * 24 + [[50]] * 24)
        self.assertGreater(same, 0.99); self.assertLess(keeps, 0.7)

    def test_second_person_and_missing_faces_do_not_matter(self):
        self.assertEqual(self.look([[0, 80]] * 5 + [[80, 0]] * 20 + [[]] * 10), (1.0, 1.0))
        self.assertIsNone(self.look([[]] * 20)); self.assertIsNone(self.look([[0]] * 20, still=()))

    def test_short_take(self):
        self.assertEqual(self.look([[0]] * 5), (1.0, 1.0)); self.assertIsNone(self.look([[0]] * 2))


class EyeColour(unittest.TestCase):
    """A drawn cartoon face; the fake detector says where the eyes are."""

    def face(self, iris, far_eye=(120, 100)):
        import cv2
        im = np.full((300, 300, 3), (150, 180, 225), np.uint8)                 # skin, BGR
        im[:, :70] = (90, 200, 90)                                             # a green folder on the wall
        for x in (120, 200):
            cv2.circle(im, (x, 100), 24, (245, 245, 245), -1); cv2.circle(im, (x, 100), 13, iris, -1)
            cv2.circle(im, (x, 100), 6, (10, 10, 10), -1)
        face = type('Face', (), dict(kps=[far_eye, (200, 100)], bbox=(70, 20, 270, 260)))
        return im, type('Finder', (), dict(get=lambda self, *a, **k: [face]))()

    def share(self, *a):
        import eyefix
        return eyefix.offcolor(*self.face(*a))

    def test_amber_is_fine_green_and_blue_are_caught(self):
        self.assertLess(self.share((30, 100, 190)), 0.05)
        self.assertGreater(self.share((60, 170, 60)), 0.25); self.assertGreater(self.share((200, 120, 40)), 0.25)

    def test_far_eye_point_on_the_wall_is_no_eye(self):
        self.assertIn(self.share((30, 100, 190), (45, 100)), (None, 0.0))


class UsedFrames(unittest.TestCase):
    def test_only_the_first_frames_are_read(self):
        import cv2, tempfile
        with tempfile.TemporaryDirectory() as d:
            w = cv2.VideoWriter(d + '/a.mp4', cv2.VideoWriter_fourcc(*'mp4v'), 24, (64, 64))
            for i in range(20):
                w.write(np.full((64, 64, 3), i * 10, np.uint8))
            w.release()
            self.assertEqual(len(S.frames(d + '/a.mp4', use=8)[1]), 8); self.assertEqual(len(S.frames(d + '/a.mp4')[1]), 20)


if __name__ == '__main__':
    unittest.main()

#@@ FILE vjudge.py
#!/usr/bin/env python3
"""vjudge: score any short video clip the same way, so "better" is measured, not claimed.

  ~/.venvs/jv/bin/python social/studio/vjudge.py a.mp4 b.mp4 ...

Every clip is first scaled to delivery size (1080x1920, as the viewer sees it on a phone), then:
  look     pyiqa no-reference image quality, mean of 8 frames: MUSIQ (0-100) and TOPIQ-NR (0-1) = technical
           (they punish dark night scenes); LAION aesthetic (1-10) = does it look good. Bekir's eye matched LAION, not
           MUSIQ, on Dec 9: recruiting v2 (bright, "looks very bad") 5.45 < film rework 5.67 ~ NYC (paid stills) 5.72.
  motion   optical flow (Farneback) at 30 fps-equivalent, in 1080-px units:
             move      mean px/frame of everything
             own       px/frame NOT explained by one camera move (homography residual) = things that move by
                       themselves (arms, people, faces). A camera move over a still scores ~0 here.
             alive%    % of the frame with own-motion > 0.3 px/frame
  steady   warp_err   mean abs colour error after flow-warping frame i to i+1 (flicker / boiling / morphing; lower =
                       cleaner)
           frozen%    % of frame steps with ~no change (stutter / repeated frames)
"""
import sys, math
import numpy as np
import cv2


def frames_of(path):
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    out = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        out.append(f)
    return out, fps


def look(frames):
    import torch, pyiqa
    torch.set_num_threads(4)
    if not hasattr(look, 'm'):
        look.m = {k: pyiqa.create_metric(k, device='cpu') for k in ('musiq', 'topiq_nr', 'laion_aes')}
    idx = np.linspace(0, len(frames) - 1, 8).astype(int)
    res = {}
    for k, m in look.m.items():
        v = []
        for i in idx:
            rgb = cv2.cvtColor(cv2.resize(frames[i], (1080, 1920), interpolation=cv2.INTER_AREA if frames[i].shape[0] > 1920 else cv2.INTER_CUBIC), cv2.COLOR_BGR2RGB)
            # judge the centre 1080x1080 at full res (the part a viewer looks at) -- keeps CPU memory sane
            c = rgb[420:1500]
            t = torch.from_numpy(c).permute(2, 0, 1)[None].float() / 255
            with torch.no_grad():
                v.append(float(m(t)))
        res[k] = round(float(np.mean(v)), 3)
    return res


def motion(frames, fps):
    sm = [cv2.cvtColor(cv2.resize(f, (270, 480), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for f in frames]
    col = [cv2.resize(f, (270, 480), interpolation=cv2.INTER_AREA).astype(np.float32) for f in frames]
    k = 1080 / 270 * fps / 30.0          # -> 1080-px units per 30-fps frame
    mv, own, alive, werr, diffs = [], [], [], [], []
    ys, xs = np.mgrid[0:480, 0:270].astype(np.float32)
    for i in range(len(sm) - 1):
        fl = cv2.calcOpticalFlowFarneback(sm[i], sm[i + 1], None, 0.5, 4, 15, 3, 5, 1.2, 0)
        mag = np.linalg.norm(fl, axis=2)
        mv.append(mag.mean() * k)
        src = np.stack([xs.ravel(), ys.ravel()], 1)[::7]
        dst = src + fl.reshape(-1, 2)[::7]
        Hm, _ = cv2.findHomography(src, dst, cv2.RANSAC, 1.0)
        if Hm is not None:
            pts = cv2.perspectiveTransform(np.stack([xs, ys], 2).reshape(-1, 1, 2), Hm).reshape(480, 270, 2)
            res = np.linalg.norm((np.stack([xs, ys], 2) + fl) - pts, axis=2) * k
        else:
            res = mag * k
        own.append(res.mean()); alive.append((res > 0.3).mean() * 100)
        # warp frame i+1 back onto i with the flow: what is left is flicker / morphing
        wb = cv2.remap(col[i + 1], xs + fl[..., 0], ys + fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        werr.append(np.abs(wb - col[i])[8:-8, 8:-8].mean())
        diffs.append(np.abs(col[i + 1] - col[i]).mean())
    d = np.array(diffs); med = np.median(d) if len(d) else 1
    # KUBRICK Dec 23: a hard cut is not flicker. Flow cannot warp one shot onto the next, so every cut scored
    # 48-68 here (Ep 5: 9 cuts = 1.47 -> 2.14 mean, the whole "warp got worse"). Steps whose plain frame
    # difference is a cut (>= 15 and >= 8x the median) are left out of warp_err and counted in `cuts`.
    w = np.array(werr); cut = (d >= 15) & (d >= 8 * med) if len(d) else np.zeros(0, bool)
    steps = ~cut if (~cut).any() else np.ones(len(w), bool)
    keep, real = w[steps], np.array(own)[steps]
    # Dec 25: warp alone punishes movement. Over 25 library shots clean motion leaves about as much warp as there is
    # motion (0.46-1.28 per unit, MiniMax H3's real run 0.97), so `mess` reads it per unit of real motion. Below one
    # unit it is plain warp: flicker on a still picture has no excuse.
    mess = float(np.mean(keep)) / max(1.0, float(np.mean(real))) if len(keep) else 0.0
    return {'move': round(float(np.mean(mv)), 2), 'own': round(float(np.mean(own)), 2),
            'alive%': round(float(np.mean(alive)), 1), 'warp_err': round(float(np.mean(keep)), 2), 'mess': round(mess, 2),
            'cuts': int(cut.sum()), 'frozen%': round(float((d < 0.15 * med).mean() * 100), 1)}


def judge(path):
    fr, fps = frames_of(path)
    r = {'clip': path.split('/')[-1], 'res': f'{fr[0].shape[1]}x{fr[0].shape[0]}@{fps:.0f}'}
    r.update(look(fr)); r.update(motion(fr, fps))
    return r


if __name__ == '__main__':
    rows = [judge(p) for p in sys.argv[1:]]
    keys = list(rows[0])
    print(' | '.join(keys))
    for r in rows:
        print(' | '.join(str(r[k]) for k in keys))

#@@ FILE bestof.sh | shell
# #!/bin/bash
# # bestof: every shot gets N stills and K animated takes; shotscore.py keeps the best, the rest are thrown away.
# #   bash social/studio/bestof.sh <project_dir> <shots.tsv>
# # shots.tsv: name <TAB> still prompt <TAB> init still (or empty) <TAB> strengths "0.65,0.75,0.85" <TAB> motion prompt
# # Each heavy step is its own process (15 GB box). Output: stills/<name>.png, ltx/<name>.mp4, ltx/<name>-pol.mp4,
# # scores in <name>.scores.json. Takes: ~20 min of stills + ~15 min of takes per shot.
# cd "$1" || exit 1
# PY=~/.venvs/jv/bin/python; S=/home/user/MA/social/studio; JV=~/.cache/talk/JoyVASA
# mkdir -p stills ltx cand
# while IFS=$'\t' read -r n prompt init strengths motion <&3; do
#   [ -z "$n" ] && continue
#   if [ ! -f stills/$n.png ]; then
#     k=0; c=()
#     for st in ${strengths//,/ }; do
#       k=$((k+1)); raw=cand/$n-s$k.raw.png; out=cand/$n-s$k.png
#       if [ ! -f $out ]; then
#         if [ -n "$init" ]; then
#           $PY $S/flux_stills.py $raw --prompt "$prompt" --init "$init" --strength $st --seed $k < /dev/null > cand/$n-s$k.log 2>&1
#         else
#           $PY $S/flux_stills.py $raw --prompt "$prompt" --seed $k < /dev/null > cand/$n-s$k.log 2>&1
#         fi
#         (cd $JV && $PY $S/jake_face.py $OLDPWD/$raw $OLDPWD/$out --strength 0.35 < /dev/null 2>/dev/null | tail -1) >> cand/$n-s$k.log
#       fi
#       [ -f $out ] && c+=($PWD/$out)
#     done
#     best=$(cd $JV && $PY $S/shotscore.py --prompt "$prompt" "${c[@]}" < /dev/null 2>/dev/null | tee $OLDPWD/$n.stills.scores | grep '^BEST' | sed 's/^BEST //' | $PY -c "import json,sys; print(json.load(sys.stdin)['file'])")
#     [ -n "$best" ] && cp cand/$best stills/$n.png && echo "still $n <- $best" || echo "FAIL still $n"
#   fi
#   if [ ! -f ltx/$n.mp4 ]; then
#     t=()
#     for seed in 7 21; do
#       o=cand/$n-t$seed.mp4
#       [ -f $o ] || $PY $S/ltx_i2v.py stills/$n.png $o --seed $seed --prompt "Pixar 3D animated feature film shot in New York. $prompt. $motion. Smooth natural motion, consistent character, cinematic." < /dev/null > cand/$n-t$seed.log 2>&1
#       [ -f $o ] && t+=($PWD/$o)
#     done
#     best=$(cd $JV && $PY $S/shotscore.py --video --prompt "$prompt" "${t[@]}" < /dev/null 2>/dev/null | tee $OLDPWD/$n.takes.scores | grep '^BEST' | sed 's/^BEST //' | $PY -c "import json,sys; print(json.load(sys.stdin)['file'])")
#     [ -n "$best" ] && cp cand/$best ltx/$n.mp4 && echo "take $n <- $best" || echo "FAIL take $n"
#   fi
#   [ -f ltx/$n-pol.mp4 ] || $PY $S/polish.py ltx/$n.mp4 ltx/$n-pol.mp4 --sr anime --grain 0 --fps 24 --max 33 < /dev/null > /dev/null 2>&1 || echo "FAIL pol $n"
#   echo "done $n"
# done 3< "$2"
# echo ALLDONE

#@@ FILE queue.sh | shell
# #!/bin/bash
# # queue.sh: run director.py over projects one after another, detached from any tool time limit.
# #   setsid nohup bash social/studio/queue.sh <projdir> [<projdir> ...] >/dev/null 2>&1 &
# for d in "$@"; do
#   cd "$d" || continue
#   echo "START $d $(date +%T)" >> director.log
#   python3 /home/user/MA/social/studio/director.py shots.json >> director.log 2>&1
#   echo "END $d $(date +%T)" >> director.log
# done
# echo "QUEUE_DONE $(date +%T)" >> $HOME/queue.log

#@@ FILE setup.sh | shell
# #!/bin/sh
# # Rebuild the M&A Prep video studio in a fresh container (idempotent).
# # Usage: sh social/studio/setup.sh            (from the repo root)
# # Puts the code where the pipelines expect it:
# #   /home/user/jake2/eng   PS2 character engine (three.js + Playwright)   build: python build.py <story>
# #   /home/user/voicelab    narrator voice (Chatterbox clone + Whisper check)
# #   /home/user/ranked-big12 RANKED series template
# # The narrator's voice sample (narrator_ref.wav) is Bekir's real voice: it is NOT in this public repo.
# # Put it at /home/user/voicelab/refs/narrator_ref.wav yourself (ask Bekir where he keeps it).
# set -e
# R=$(cd "$(dirname "$0")" && pwd)
# mkdir -p /home/user/jake2/eng /home/user/voicelab/refs /home/user/ranked-big12/refs
# cp -n "$R"/ps2/*.js "$R"/ps2/*.html "$R"/ps2/*.png "$R"/ps2/package.json /home/user/jake2/eng/ 2>/dev/null || true
# cp "$R"/ps2/engine.html "$R"/ps2/common.js "$R"/ps2/dlcommon.js "$R"/ps2/render.js /home/user/jake2/eng/
# cp "$R"/ps2/build.py /home/user/jake2/build.py
# cp "$R"/voice/*.py "$R"/voice/README_voice.md /home/user/voicelab/
# cp -n "$R"/ranked/* /home/user/ranked-big12/ 2>/dev/null || true
# # Python env for voice + Whisper checks (large: ~6 GB). Skip if it already exists.
# if [ ! -x /home/user/cb-env/bin/python ]; then
#   python3 -m venv /home/user/cb-env
#   /home/user/cb-env/bin/pip install -q chatterbox-tts faster-whisper jiwer num2words soundfile numpy
# fi
# # Kokoro voices (Echo/George): separate env
# if [ ! -x /home/user/tts-env/bin/python ]; then
#   python3 -m venv /home/user/tts-env && /home/user/tts-env/bin/pip install -q kokoro misaki soundfile numpy num2words
# fi
# # Slide/video renderers
# (cd "$R/../gen" && npm install --no-audit --no-fund >/dev/null 2>&1) || true
# pip install -q qrcode --break-system-packages 2>/dev/null || true
# [ -f /home/user/voicelab/refs/narrator_ref.wav ] || echo "NOTE: narrator_ref.wav missing: voice lines can't be recorded until it's added (see header)."
# echo "studio ready"

#@@ FILE setup_film.sh | shell
# #!/bin/bash
# # setup_film.sh: rebuild the zero-credit film pipeline's model caches on a fresh container. Run from the repo root.
# #
# #   bash social/studio/setup_film.sh            what the director needs to animate stills we own (~40 GB)
# #   bash social/studio/setup_film.sh stills     + FLUX, to draw new stills here (18 GB more)
# #   bash social/studio/setup_film.sh ltx        + LTX-Video, for shots with an "end" picture (15 GB more, 6 with stills)
# #
# # Take only the parts the episode needs: a cloud box holds about 70 GB, so everything at once does not fit (Dec 25).
# # If a link 404s, the comment in the code that loads the file names what it needs. Every step skips what exists.
# set -e
# for part in "$@"; do case "$part" in stills|ltx) ;; *) echo "setup_film: no part called '$part' (stills, ltx)"; exit 2 ;; esac; done
# HF="https://huggingface.co"
# get() { [ -s "$2" ] || { mkdir -p "$(dirname "$2")"; curl -fL --retry 4 -o "$2.part" "$1" && mv "$2.part" "$2"; }; }
# 
# # 0. talk venv + JoyVASA/LivePortrait + insightface (also the ~/.venvs/jv python every studio script uses)
# bash social/studio/talk/setup.sh
# ~/.venvs/jv/bin/pip install -q "diffusers>=0.36" transformers accelerate gguf sentencepiece pyiqa open_clip_torch timm einops \
#   opencv-python-headless imageio imageio-ffmpeg faster-whisper
# 
# # director.py itself runs on the system python3 (stretch/stillness/camera_push use cv2)
# pip install -q opencv-python-headless numpy pillow
# 
# # 1. FastWan 2.2 TI2V 5B (motion/): the animator. Apache 2.0, 23 GB. Pinned to the commit it was tested on.
# W5="$HF/FastVideo/FastWan2.2-TI2V-5B-FullAttn-Diffusers/resolve/3e187042a324f6f5fb68fd22110a78725253de8f"
# for f in tokenizer/special_tokens_map.json tokenizer/spiece.model tokenizer/tokenizer.json tokenizer/tokenizer_config.json \
#          text_encoder/config.json text_encoder/model.safetensors.index.json \
#          text_encoder/model-0000{1,2,3}-of-00003.safetensors \
#          vae/config.json vae/diffusion_pytorch_model.safetensors \
#          transformer/config.json transformer/diffusion_pytorch_model.safetensors; do
#   get "$W5/$f" ~/.cache/wan5/$f
# done
# ~/.venvs/jv/bin/python social/studio/motion/test_motion.py
# 
# # 2. The checks: sign finder (flawcheck.py), depth (animate.py), Jake's face (jake_face.py), look + scene match (shotscore.py)
# ~/.venvs/jv/bin/python - <<'EOF'
# from huggingface_hub import snapshot_download as s
# s('florence-community/Florence-2-large')
# s('depth-anything/Depth-Anything-V2-Small-hf')
# EOF
# for f in config.json model.safetensors; do
#   get "$HF/h94/IP-Adapter/resolve/main/models/image_encoder/$f" ~/.cache/sdxl/ip/models/image_encoder/$f
# done
# get "https://openaipublic.azureedge.net/clip/models/b8cca3fd41ae0c99ba7e8951adf17d267cdb84cd88be6f7c2e0eca1737a03836/ViT-L-14.pt" ~/.cache/clip/ViT-L-14.pt
# 
# # 3. SDXL base + LCM LoRA + IP-Adapter plus-face ViT-H (jake_face.py redraw, flawcheck.py paint-out)
# get "$HF/stabilityai/stable-diffusion-xl-base-1.0/resolve/main/sd_xl_base_1.0.safetensors" ~/.cache/sdxl/sd_xl_base_1.0.safetensors
# get "$HF/latent-consistency/lcm-lora-sdxl/resolve/main/pytorch_lora_weights.safetensors" ~/.cache/sdxl/lcm-lora-sdxl.safetensors
# get "$HF/h94/IP-Adapter/resolve/main/sdxl_models/ip-adapter-plus-face_sdxl_vit-h.safetensors" ~/.cache/sdxl/ip/sdxl_models/ip-adapter-plus-face_sdxl_vit-h.safetensors
# 
# # 4. Real-ESRGAN compact nets (polish.py)
# get "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-animevideov3.pth" ~/.cache/animate/w/realesr-animevideov3.pth
# get "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-general-x4v3.pth" ~/.cache/animate/w/realesr-general-x4v3.pth
# 
# # --- extra parts, by name ---------------------------------------------------------------------------------------------
# t5() {   # T5-XXL text encoder, shared by FLUX stills and LTX (9.5 GB as bf16)
#   get "$HF/Lightricks/LTX-Video-0.9.7-distilled/resolve/main/text_encoder/config.json" ~/.cache/ltx/t5/config.json
#   ~/.venvs/jv/bin/python social/studio/t5_fetch.py   # HF ships 4 fp32 shards now (single file 404s): fetched + cast to bf16
#   for f in spiece.model tokenizer_config.json special_tokens_map.json; do
#     get "$HF/Lightricks/LTX-Video-0.9.7-distilled/resolve/main/tokenizer/$f" ~/.cache/ltx/t5/$f || true
#   done
# }
# 
# flux() {   # FLUX.1-schnell GGUF Q5_K_S (flux_stills.py) + CLIP-L/VAE/scheduler configs (ostris/Flex.1-alpha layout)
#   get "$HF/city96/FLUX.1-schnell-gguf/resolve/main/flux1-schnell-Q5_K_S.gguf" ~/.cache/flux/flux1-schnell-Q5_K_S.gguf
#   for f in text_encoder/config.json text_encoder/model.safetensors vae/config.json vae/diffusion_pytorch_model.safetensors \
#            scheduler/scheduler_config.json tokenizer/tokenizer_config.json tokenizer/special_tokens_map.json \
#            tokenizer/vocab.json tokenizer/merges.txt transformer/config.json; do
#     get "$HF/ostris/Flex.1-alpha/resolve/main/$f" ~/.cache/flux/$f || true
#   done
# }
# 
# ltx() {   # LTX-Video 2B 0.9.8 distilled (ltx_i2v.py): second-choice animator, the only one that lands on an "end" picture
#   get "$HF/Lightricks/LTX-Video/resolve/main/ltxv-2b-0.9.8-distilled.safetensors" ~/.cache/ltx/ltxv-2b-0.9.8-distilled.safetensors
#   ~/.venvs/jv/bin/python - <<'EOF'
# from huggingface_hub import snapshot_download as s
# s('Lightricks/LTX-Video-0.9.7-distilled', allow_patterns=['*.json', '*.txt'])
# s('Lightricks/ltxv-spatial-upscaler-0.9.7')
# EOF
# }
# 
# for part in "$@"; do
#   t5
#   case "$part" in stills) flux ;; ltx) ltx ;; esac
# done
# 
# # pyiqa (laion_aes, musiq, topiq) downloads its own weights on first use into ~/.cache/torch/hub/pyiqa
# echo "setup_film: done. Smoke test: python3 social/studio/director.py <proj>/shots.json --only s01"

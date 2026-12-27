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

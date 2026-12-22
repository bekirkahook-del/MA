"""The build engine: spec -> timeline -> shots (parallel, cached) -> composite -> mix -> QA -> report."""
import hashlib, json, math, os, re, shutil, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, STUDIO)
import gfx, voice, vqa as qa  # noqa: E402

W, H, FPS = 1080, 1920, 30


# ---------------------------------------------------------------- time anchors
def _norm(w):
    return re.sub(r"[^a-z0-9]", '', w.lower().replace('’', "'"))



def is_graphic(path):
    """APOLLO Dec 22: the subject cutout (parallax) on a flat graphic (tier board, chart, map) tore thin text apart
    ("in o der of impor tance", critic C4). Flat graphics are mostly smooth: share of pixels whose neighbours differ
    by < 2 grey levels (boards/maps 0.80-0.89, Pixar Jake stills 0.08-0.42). >= 0.65 -> no cutout. Spec `cutout` wins."""
    try:
        a = np.asarray(Image.open(path).convert('L').resize((270, 480)), dtype=np.float32)
        gx, gy = np.abs(np.diff(a, axis=1)), np.abs(np.diff(a, axis=0))
        return float(((gx[:-1, :] < 2) & (gy[:, :-1] < 2)).mean()) >= 0.65
    except Exception:
        return False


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


def chunk_captions(words, cfg, total):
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
            wj = os.path.join(wd, 'words.json'); json.dump(ws, open(wj, 'w'))
            lib = job.get('lib') or os.path.join(STUDIO, 'talk', 'train', 'jake-b1.visemes.npz')
            cmd = [py, os.path.join(STUDIO, 'talk', 'lips.py'), 'render', '--img', job['img'], '--audio', sl,
                   '--words', wj, '--lib', lib, '--out', os.path.join(wd, 'talk.mp4'),
                   ] + sum(([f'--{k}', str(job[k])] for k in ('lip', 'pose', 'brow') if k in job), [])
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
        cmd = [sys.executable, os.path.join(STUDIO, 'still2motion.py'), job['img'], tmp, '--dur', f'{dur:.4f}',
               '--move', job.get('move', 'push')]
        if job.get('shake'):
            cmd += ['--shake', str(job['shake'])]
        if job.get('punch_rel') is not None:
            cmd += ['--punch-at', f"{job['punch_rel']:.3f}"]
        if not job.get('cutout', not is_graphic(job['img'])):
            cmd += ['--no-cutout']
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    elif typ == 'clip':
        ss = job.get('start', 0)
        loop = ['-stream_loop', '-1'] if job.get('loop') else []   # default: hold the last frame, never restart
        # film grade (montage.py, LAION aesthetic 5.72 -> 5.82): contrast curve, +8% saturation, soft vignette
        g = {'film': ['-vf', 'curves=preset=medium_contrast,eq=saturation=1.08,vignette=PI/6']}.get(job.get('grade'), [])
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
    plan = []
    for k, s in enumerate(shots):
        n = bounds[k + 1] - bounds[k]
        if n < 6:
            raise ValueError(f"shot {k} ({s.get('type')} at {s.get('at')}) is only {n} frames: check anchors")
        job = {k_: v for k_, v in s.items() if k_ not in ('at',)}
        job.update(id=k, n=n, t0=bounds[k] / FPS, t1=bounds[k + 1] / FPS, vo=vo, fps=FPS, grade=spec.get('grade'))
        if s.get('type') == 'talk':
            job['words'] = words
            job.setdefault('engine', 'lips')   # in the cache key, so switching engines re-renders
            job['talk_cmd_rev'] = 2   # bump when the talk command line changes (v2: no forced lip/pose overrides)
            job['engine_rev'] = hashlib.sha1(open(os.path.join(STUDIO, 'talk', 'lips.py'), 'rb').read() + open(os.path.join(HERE, 'body.py'), 'rb').read() + open(os.path.join(STUDIO, 'talk', 'latentsync_cpu.py'), 'rb').read()).hexdigest()[:8]
        if s.get('type') == 'color':
            job['color_rev'] = 2   # v2: drifting gradient (cache key, so old flat fills re-render)
        if s.get('punch') is not None:
            job['punch_rel'] = clock(s['punch']) - job['t0']
        files = [s.get('img'), s.get('src')] + ([os.path.join(s['set'], f) for f in sorted(os.listdir(s['set']))]
                                               if s.get('type') == 'puppet' else [])
        key = _hash({k_: v for k_, v in job.items() if k_ not in ('id', 'vo', 'zoom', 'cam_push', 'enter')},  # composite-only keys stay out of the cache key
                    files + ([vo] if s['type'] in ('puppet', 'talk') else []))
        job['out'] = os.path.join(cache, 'shots', f"{k:02d}-{s['type']}-{key}.mp4")
        plan.append(job)
    log(f"timeline: {total:.2f}s, {len(plan)} shots, {len(words)} words")
    for j in plan:
        log(f"  {j['id']:>2} {j['type']:<7} {j['t0']:6.2f}-{j['t1']:6.2f}  {j['n']:>3}f  "
            f"{os.path.basename(j.get('set') or j.get('img') or j.get('src') or '')}"
            f"{'  (cached)' if os.path.exists(j['out']) else ''}")
    caps = chunk_captions(words, spec.get('captions', {}), total)
    global CAP_PREF
    CAP_PREF = spec.get('captions', {}).get('zone', 'lower')
    _OV.clear()
    lint(spec, words)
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
        if c.pop('face_aware', False) and kind == 'rank' and c['zone'] == 'lower':
            c['y_shift'] = face_shift(shots, starts, s_)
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
    if plan_only:
        for s, e, txt, hl in caps:
            log(f'  cap {s:6.2f}-{e:6.2f}  {txt}  [{hl}]')
        return {'plan': plan, 'captions': caps}

    # shots, in parallel, skipping cached ones
    t1 = time.time()
    todo = [j for j in plan if not os.path.exists(j['out'])]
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
        # memory: a puppet worker peaks ~3 GB, a still (rembg) ~4 GB. Puppets fan out; stills run one at a time.
        groups = [[j for j in todo if j['type'] == 'puppet'], [j for j in todo if j['type'] != 'puppet']]  # talk+still: 1 at a time
        for grp, nw in ((groups[0], jobs), (groups[1], 1)):
            if not grp:
                continue
            grp.sort(key=lambda j: -j['n'])
            with ProcessPoolExecutor(max_workers=min(nw, len(grp)), max_tasks_per_child=1) as ex:
                for sid, secs in ex.map(render_shot, grp):
                    times[sid] = secs
                    log(f'  shot {sid} rendered in {secs}s')
    T['shots'] = round(time.time() - t1, 1)

    # composite
    t2 = time.time()
    silent = os.path.join(cache, 'video_noaudio.mp4')
    composite(plan, caps, cards, spec, silent, total)
    T['composite'] = round(time.time() - t2, 1)

    # audio
    t3 = time.time()
    mix = os.path.join(cache, 'mix.wav')
    cut_times = [j['t0'] for j in plan[1:]]
    mix_audio(spec, vo, total, cut_times, clock, mix)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', silent, '-i', mix, '-c:v', 'copy', '-c:a', 'aac',
                    '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], check=True)
    T['audio+mux'] = round(time.time() - t3, 1)

    # QA
    report = qa.check(out, expect_dur=total)
    T['total'] = round(time.time() - t0, 1)
    rep = {'out': out, 'duration': round(total, 2), 'shots': len(plan), 'rendered': len(todo),
           'cached': len(plan) - len(todo), 'timings_s': T, 'qa': report,
           'credits': spec.get('credits', {}), 'captions': [c[2] for c in caps]}
    json.dump(rep, open(os.path.splitext(out)[0] + '.report.json', 'w'), indent=1)
    shutil.copy(os.path.join(cache, 'words_final.json'), os.path.splitext(out)[0] + '.words.json')
    return rep


def composite(plan, caps, cards, spec, out, total):
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                            '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17',
                            '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    cut_punch = spec.get('cut_punch', 0.06)
    i = 0
    for j in plan:
        dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', j['out'], '-an', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                                '-'], stdout=subprocess.PIPE)
        for k in range(j['n']):
            buf = dec.stdout.read(W * H * 3)
            if len(buf) < W * H * 3:
                raise RuntimeError(f"shot {j['id']} ended early at frame {k}/{j['n']}")
            sec = i / FPS
            fr = Image.frombuffer('RGB', (W, H), buf)
            # cut punch: each new shot lands 6% zoomed and settles in 4 frames (energy on every cut)
            if cut_punch and j['id'] > 0 and k < 4 and j.get('enter', 'punch') == 'punch':
                sc = 1 + cut_punch * (1 - k / 4) ** 2
                w2, h2 = int(W * sc), int(H * sc)
                fr = fr.resize((w2, h2), Image.BILINEAR).crop(((w2 - W) // 2, (h2 - H) // 2,
                                                                (w2 - W) // 2 + W, (h2 - H) // 2 + H))
            # face open (Dec 14, Bekir: "people like to see the video start with a view of jake"): shot starts
            # punched in on the face and eases out. zoom = [start_scale, end_scale, face_y_frac, seconds]
            zm = j.get('zoom')
            if zm:
                z0, z1, fy, zs = zm
                e = min(1.0, k / max(1, zs * FPS)); e = e * e * (3 - 2 * e)
                sc = z0 + (z1 - z0) * e
                if sc > 1.001:
                    w2, h2 = int(W * sc), int(H * sc)
                    big = fr.resize((w2, h2), Image.BICUBIC)
                    cy = int(fy * h2 - fy * H)
                    cx = (w2 - W) // 2
                    fr = big.crop((cx, max(0, min(h2 - H, cy)), cx + W, max(0, min(h2 - H, cy)) + H))
            # living camera on talking shots: slow push + tiny breathing drift (a locked-off frame reads as fake)
            push = j.get('cam_push', 0.03 if j['type'] == 'talk' else 0)
            if push:
                e = (k / max(1, j['n'] - 1)); e = e * e * (3 - 2 * e)
                sc = 1 + push * e + 0.0015 * math.sin(2 * math.pi * k / (FPS * 3.1))
                dy = 2 * math.sin(2 * math.pi * k / (FPS * 4.3))
                w2, h2 = int(W * sc), int(H * sc)
                big = fr.resize((w2, h2), Image.BICUBIC)
                cx, cy = (w2 - W) // 2, int((h2 - H) * 0.42 + dy)
                fr = big.crop((cx, max(0, min(h2 - H, cy)), cx + W, max(0, min(h2 - H, cy)) + H))
            fr = fr.convert('RGBA')
            fr.alpha_composite(overlay_at(sec, caps, cards))
            enc.stdin.write(fr.convert('RGB').tobytes())
            i += 1
        dec.stdout.close(); dec.wait()
    enc.stdin.close()
    if enc.wait():
        raise RuntimeError('encode failed')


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


def overlay_at(sec, caps, cards):
    """Cards + captions for one frame. Layers are cached once their pop-in is over (most frames are static)."""
    active, busy, hide = [], set(), False
    for k, (s, e, kind, params) in enumerate(cards):
        if s <= sec < e:
            age = sec - s
            state = int(age / 0.4) % 3 if kind == 'suspense' else (round(age * 30) if age < 0.25 else 'static')
            active.append(('card', k, state, age))
            if not params.get('caps_free'):   # APOLLO Dec 16: a chip that ends above the caption band (y 1250) leaves captions in place
                busy.add(params['zone'])
            if params['zone'] in ('low', 'under') and not params.get('caps_free'):   # a 'low' card fills the lower caption band too
                busy.add('lower')
            hide |= bool(params.get('hide_captions', kind == 'hook')) or kind == 'cta'   # hook card = the spoken words, so captions under it doubled the text (critic C1 Dec 16 + Dec 21); default hidden
    zone = None
    if not hide:
        order = ('top', 'lower') if CAP_PREF == 'top' else ('lower', 'top')
        zone = next((z for z in order if z not in busy and not (z == 'top' and 'center' in busy)), None)
        if zone:
            for k, (s, e, txt, hl) in enumerate(caps):
                if s <= sec < e:
                    age = sec - s
                    active.append(('cap', k, round(age * 30) if age < 0.1 else 'static', age))
    key = (zone,) + tuple(a[:3] for a in active)
    if key in _OV:
        return _OV[key]
    layer = Image.new('RGBA', (W, H))
    for typ, k, state, age in active:
        if typ == 'card':
            s, e, kind, params = cards[k]
            layer.alpha_composite(gfx.CARDS[kind](age, **params))
        else:
            s, e, txt, hl = caps[k]
            layer.alpha_composite(gfx.caption(txt, hl, age, y=gfx.CAP_Y[zone]))
    if len(_OV) > 200:
        _OV.clear()
    _OV[key] = layer
    return layer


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
    # 3. Safe zone (Dec 15 critic C2): TikTok/Reels draw the username + caption over the bottom ~450 px.
    #    Render each text/hook card once; nothing opaque may reach below y=1430 (the CTA card is exempt: own layout).
    for c in spec.get('cards', []):
        kind = c.get('kind')
        if kind not in ('hook', 'text') or c.get('lint_ok'):
            continue
        params = {k: v for k, v in c.items() if k not in ('kind', 'from', 'to', 'hide_captions', 'face_aware', 'lint_ok')}
        params.setdefault('zone', gfx.ZONE_DEFAULT[kind])
        bb = gfx.CARDS[kind](1.0, **params).getchannel('A').point(lambda a: 255 if a > 40 else 0).getbbox()
        if bb and params.get('caps_free') and bb[3] > 1240:   # caps_free chips must clear the caption band (y 1250)
            raise ValueError(f'lint: caps_free {kind} card {c.get("lines")!r} reaches y={bb[3]} (> 1240, captions start at 1250)')
        if bb and bb[3] > 1430:
            raise ValueError(f'lint: {kind} card {c.get("lines")!r} reaches y={bb[3]} (> 1430, the app UI band)')
    try:
        banned = json.load(open(os.path.join(STUDIO, '..', 'vid', 'lib', 'jake', 'faces.json'))).get('_banned', {})
    except (OSError, ValueError):
        banned = {}
    for sh in spec.get('shots', []):
        b = os.path.basename(sh.get('img', '') or '')
        if b in banned:
            raise ValueError(f'lint: still {b} is banned: {banned[b]}')


def mix_audio(spec, vo, D, cut_times, clock, out):
    sfx = []
    if spec.get('whoosh'):
        sfx += [(spec['whoosh'], c - 0.12, spec.get('whoosh_gain', 0.45)) for c in cut_times]
    sfx += [(s['file'], clock(s['at']), s.get('gain', 0.8)) for s in spec.get('sfx', [])]
    inputs = ['-i', vo]
    filt = [f'[0:a]apad,atrim=0:{D:.3f},asplit=2[vo][sc]']
    labels = ['[vo]']
    n = 1
    if spec.get('music'):
        m = spec['music']
        # skip: seconds into the track, past a quiet intro (Dec 13 critic: no bed under the 0-4 s hook)
        inputs += ['-stream_loop', '-1'] + (['-ss', str(m['skip'])] if m.get('skip') else []) + ['-i', m['file']]
        filt += [f"[1:a]atrim=0:{D:.3f},volume={m.get('gain', 0.3)},afade=t=in:d=0.3,"
                 f"afade=t=out:st={max(0, D - 0.6):.3f}:d=0.6[mus]",
                 # duck ratio per spec (APOLLO, Dec 11 critic: ratio 6 left the gaps at about -49 dB, no audible bed)
                 f"[mus]asplit=2[mus1][mus2]",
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
    filt.append(''.join(labels) + f'amix=inputs={len(labels)}:normalize=0:dropout_transition=0,'
                f'loudnorm=I=-14:TP=-2.5:LRA=9,alimiter=limit=0.82,atrim=0:{D:.3f}[out]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(filt), '-map', '[out]',
                    '-ar', '48000', '-ac', '2', out], check=True)
    # one-pass loudnorm + limiter lands ~1 LU low on short VO mixes (Dec 10 film: -15.1). Measure, then trim to -14.
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', out, '-af', 'ebur128', '-f', 'null', '-'],
                       stderr=subprocess.PIPE, text=True)
    m = re.findall(r'I:\s+(-?\d+\.\d) LUFS', r.stderr)
    if m and abs(float(m[-1]) + 14) > 0.3:
        g = -14 - float(m[-1]); tmp = out + '.lv.wav'
        print(f'loudness trim: measured {m[-1]} LUFS, gain {g:+.2f} dB', flush=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out, '-af', f'volume={g:.2f}dB,alimiter=limit=0.89:level=0',
                        '-ar', '48000', '-ac', '2', tmp], check=True)
        os.replace(tmp, out)

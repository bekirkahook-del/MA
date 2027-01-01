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

#!/usr/bin/env python3
"""lips: word-accurate lip-sync for a still character (our own service, built on the LivePortrait renderer).

Why it beats JoyVASA alone: JoyVASA guesses the mouth from the sound (a Chinese-HuBERT motion model), so lips
often stay open on B/M/P and shapes are generic. We KNOW every word and its timing (ElevenLabs alignment), so:
  1. learn   : measure the character's real mouth shapes per viseme from footage of that character talking
               (e.g. a HeyGen clip) -> a viseme library in LivePortrait's expression space
  2. render  : words -> phonemes (CMUdict) -> visemes per frame, coarticulated, lips pressed shut on B/M/P,
               amplitude from loudness; JoyVASA kept only for head pose / brows / eyes; LivePortrait renders
  3. eval    : measure lip opening on any video (landmarks) and score it against the words:
               B/M/P closure contrast, loudness correlation, open-vowel opening

Run with the talk venv:  ~/.venvs/jv/bin/python social/studio/talk/lips.py <cmd> ...
  learn  --video jake_talking.mp4[,more.mp4] --out lib.npz
  render --img still.png --audio vo.wav --words words.json --lib lib.npz --out out.mp4 [--pose 1.6] [--lip 1.0]
  eval   --video any.mp4 --words words.json [--audio vo.wav] [--offset 0]
words.json: [[word, start, end], ...] or ElevenLabs [{text,start,end}] in seconds, same clock as the audio.
"""
import argparse, json, math, os, re, subprocess, sys, tempfile, time
import numpy as np

REPO = os.environ.get('JOYVASA', os.path.expanduser('~/.cache/talk/JoyVASA'))
sys.path.insert(0, REPO)
FPS = 25
LIP = [6, 12, 14, 17, 19, 20]          # LivePortrait implicit keypoints that move the lips

# ------------------------------------------------------------------ words -> phonemes -> visemes
VIS = {}
for ph, v in [('M B P', 'closed'), ('F V', 'fv'), ('TH DH', 'th'), ('W UW UH OW OY', 'round'),
              ('IY IH EY Y', 'wide'), ('AA AE AH AO AW AY', 'open'), ('EH ER R', 'mid'), ('CH JH SH ZH', 'sh')]:
    for p in ph.split():
        VIS[p] = v
VOWELS = set('AA AE AH AO AW AY EH ER EY IH IY OW OY UH UW'.split())
CLASSES = ['rest', 'closed', 'fv', 'th', 'round', 'wide', 'open', 'mid', 'sh', 'cons']
LETTER = dict(a='AE', b='B', c='K', d='D', e='EH', f='F', g='G', h='HH', i='IH', j='JH', k='K', l='L', m='M', n='N',
              o='AA', p='P', q='K', r='R', s='S', t='T', u='AH', v='V', w='W', x='K S', y='IY', z='Z')
NAME = dict(a='EY', e='IY', i='AY', o='OW', u='Y UW', y='W AY', h='EY CH', w='D AH B AH L Y UW', r='AA R',
            b='B IY', c='S IY', d='D IY', g='JH IY', p='P IY', t='T IY', v='V IY', z='Z IY', j='JH EY', k='K EY',
            f='EH F', l='EH L', m='EH M', n='EH N', s='EH S', x='EH K S', q='K Y UW')
SPECIAL = {'st': 'saint', 'vs': 'versus', 'mr': 'mister', 'dr': 'doctor', 'ib': 'i b', 'pe': 'p e', 'mna': 'm n a'}
_CMU = None


def cmu():
    global _CMU
    if _CMU is None:
        import cmudict
        _CMU = cmudict.dict()
    return _CMU


def phones(word):
    """ARPAbet phones (no stress digits) for one spoken token, with number + abbreviation handling."""
    from num2words import num2words
    t = word.lower().replace('’', "'").strip(' .,!?:;"()…')
    if not t:
        return []
    poss = t.endswith("'s") and re.fullmatch(r'(\w\.)+', t[:-2])  # A.C.C.'s -> a c c + Z
    if poss:
        t = t[:-2].rstrip('.')
    if re.fullmatch(r'(\w\.)+\w?', t + '.') and '.' in t:        # U.S. -> u s (letter names: "a" says EY)
        out = []
        for ch in t.replace('.', ''):
            out += NAME.get(ch, LETTER.get(ch, '')).split()
        return out + (['Z'] if poss else [])
    m = re.fullmatch(r'(\d+)(st|nd|rd|th)?', t)
    if m:
        t = num2words(int(m.group(1)), to='ordinal' if m.group(2) else 'cardinal')
    t = SPECIAL.get(t, t)
    out = []
    for tok in re.split(r"[\s\-]+", t):
        tok = re.sub(r"[^a-z']", '', tok)
        if not tok:
            continue
        d = cmu()
        if tok in d:
            out += d[tok][0]
        elif tok.endswith("'s") and tok[:-2] in d:
            out += d[tok[:-2]][0] + ['Z']
        else:
            for ch in tok:
                out += LETTER.get(ch, '').split()
    return [re.sub(r'\d', '', p) for p in out]


def load_words(path):
    w = json.load(open(path))
    if isinstance(w, dict):
        w = w.get('words', [])
    out = []
    for x in w:
        if isinstance(x, dict):
            if x.get('type', 'word') == 'word':
                out.append([x['text'], float(x['start']), float(x['end'])])
        else:
            out.append([x[0], float(x[1]), float(x[2])])
    return out


def viseme_track(words, n, offset=0.0, lead=0.04):
    """Per-frame viseme labels. Phone durations: vowels x2.2, closures x1.2. `lead`: mouth moves slightly
    before the sound (how real speech looks)."""
    segs = []
    for w, s, e in words:
        ph = phones(w)
        if not ph:
            continue
        e = max(e, s + 0.06)
        wts = np.array([2.2 if p in VOWELS else 1.2 if VIS.get(p) == 'closed' else 1.0 for p in ph])
        edges = s + np.concatenate([[0], np.cumsum(wts)]) / wts.sum() * (e - s)
        for k, p in enumerate(ph):
            segs.append((edges[k] + offset, edges[k + 1] + offset, VIS.get(p, 'cons'), p))
    lab = ['rest'] * n
    for i in range(n):
        t = i / FPS + lead
        for s, e, v, p in segs:
            if s <= t < e:
                lab[i] = v
                break
    # a B/M/P shorter than a frame would vanish: force at least 2 closed frames at its centre
    for s, e, v, p in segs:
        if v == 'closed':
            c = int(round(((s + e) / 2 - lead) * FPS))
            for i in (c - 1, c):
                if 0 <= i < n:
                    lab[i] = 'closed'
    return lab, segs


def loudness(audio, n):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', audio, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32)
    hop = int(round(16000 / FPS))
    x = np.concatenate([x, np.zeros(max(0, n * hop - len(x)), np.float32)])   # motion model pads past the audio
    db = np.array([20 * np.log10(np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2) + 1e-12) + 1e-9) for i in range(n)])
    top = np.percentile(db, 95)
    return np.clip((db - (top - 30)) / 30, 0, 1)


# dominance per viseme: (strength, time constant s). Lips sealing for B/M/P and lip-teeth F/V dominate their
# neighbours; tongue consonants barely pull the lips (Cohen & Massaro 1993 coarticulation model).
AMP = {'open': 1.35, 'round': 1.2, 'wide': 1.05}   # vowel emphasis (talking-head models exaggerate vowels)
DOM = {'closed': (5.0, 0.04), 'fv': (3.0, 0.045), 'round': (0.8, 0.08), 'sh': (0.75, 0.07), 'wide': (0.6, 0.07),
       'open': (0.65, 0.07), 'mid': (0.5, 0.07), 'th': (0.45, 0.05), 'cons': (0.2, 0.05), 'rest': (0.7, 0.09)}


def plan_lips(segs, n, lib, lvl, lead=0.04, sharp=1.0):
    """Smooth, natural lip trajectory: every phoneme pulls the lips toward its viseme with a dominance that rises
    and decays around its centre; the frame shape is the dominance-weighted mean. Pauses add a 'rest' pull."""
    rest = lib['rest']
    ev = [(0.5 * (s + e), v, e - s) for s, e, v, p in segs]
    # pauses > 120 ms: mouth relaxes
    srt = sorted(segs)
    for (s0, e0, *_), (s1, e1, *_) in zip(srt, srt[1:]):
        if s1 - e0 > 0.12:
            ev.append((0.5 * (e0 + s1), 'rest', s1 - e0))
    if srt:
        ev.append((srt[0][0] - 0.2, 'rest', 0.3)); ev.append((srt[-1][1] + 0.2, 'rest', 0.3))
    tc = np.array([x[0] for x in ev]) - lead
    T = np.stack([rest + (lib[x[1]] - rest) * AMP.get(x[1], 1.0) for x in ev])
    al = np.array([DOM[x[1]][0] for x in ev]); tau = np.array([DOM[x[1]][1] for x in ev])
    dur = np.array([x[2] for x in ev])
    out = np.zeros((n,) + rest.shape)
    for i in range(n):
        t = i / FPS
        # plateau over the phoneme's own duration, exponential fall-off outside it
        d = np.maximum(0, np.abs(t - tc) - 0.35 * dur)
        D = al * np.exp(-(d / tau) ** sharp)
        D[D < 1e-4] = 0
        if D.sum() < 1e-6:
            out[i] = rest
        else:
            out[i] = (D[:, None, None] * T).sum(0) / D.sum()
    g = np.clip(0.7 + 0.55 * lvl, 0.65, 1.25)[:, None, None]
    return rest + (out - rest) * g


# ------------------------------------------------------------------ LivePortrait engine
class Engine:
    def __init__(self):
        import torch
        torch.set_num_threads(os.cpu_count() or 4)
        from src.config.argument_config import ArgumentConfig
        from src.config.inference_config import InferenceConfig
        from src.config.crop_config import CropConfig
        from src import live_portrait_wmg_pipeline as P
        self.P, self.torch = P, torch
        a = ArgumentConfig(animation_mode='human', flag_force_cpu=True, flag_do_crop=True, flag_pasteback=True,
                           flag_stitching=True, flag_relative_motion=True, source_max_dim=1920, cfg_scale=2.0)
        pick = lambda cls: cls(**{k: v for k, v in a.__dict__.items() if hasattr(cls, k)})
        self.args = a
        self.pipe = P.LivePortraitPipeline(inference_cfg=pick(InferenceConfig), crop_cfg=pick(CropConfig))
        self.W, self.crop = self.pipe.live_portrait_wrapper, self.pipe.cropper

    def only(self, box):
        """From now on every crop is the face in `box`, whatever else is in the picture."""
        fa = self.crop.face_analysis_wrapper; get = fa.get
        def one(img, **k):
            k['max_face_num'] = 0
            return [pick_face(get(img, **k), box, img.shape[1], img.shape[0])]
        fa.get = one

    def frame_info(self, rgb):
        ci = self.crop.crop_source_image(rgb, self.crop.crop_cfg)
        if ci is None:
            return None, None
        info = self.W.get_kp_info(self.W.prepare_source(ci['img_crop_256x256']))
        return info, ci

    def joyvasa_motion(self, audio):
        self.args.audio = audio
        return self.W.gen_motion_sequence(self.args)


def pick_face(faces, box, w, h):
    """The detected face that is really the speaker: the one overlapping `box` (fractions) most. The cropper takes the
    BIGGEST face, and in Ep 10 that was the sleeping roommate: he said Jake's line in his sleep (judge, Dec 27)."""
    X0, Y0, X1, Y1 = box[0] * w, box[1] * h, box[2] * w, box[3] * h
    def share(f):
        x0, y0, x1, y1 = (float(v) for v in f.bbox)
        inter = max(0, min(x1, X1) - max(x0, X0)) * max(0, min(y1, Y1) - max(y0, Y0))
        return inter / max(1e-6, (x1 - x0) * (y1 - y0) + (X1 - X0) * (Y1 - Y0) - inter)
    best = max(faces, key=share, default=None)
    if best is None or share(best) < .2:
        raise SystemExit(f'the speaker has no detectable face in box {[round(v, 2) for v in box]} ({len(faces)} face(s) seen elsewhere)')
    return best


def read_frames(video):
    import cv2
    cap = cv2.VideoCapture(video)
    fps = cap.get(cv2.CAP_PROP_FPS) or FPS
    fr = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        fr.append(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
    return fr, fps


# ------------------------------------------------------------------ commands
def cmd_learn(a):
    """Library from GEOMETRY, not labels: per frame measure real mouth opening + width (landmarks), then each
    viseme = mean expression of frames that really have that shape. Word labels from footage are too noisy
    (talking-head models lead/lag the sound), geometry is exact."""
    eng = Engine()
    rows = []
    bank = {'exp': [], 'pyr': [], 't': [], 'scale': [], 'clip': []}
    for ci_, vid in enumerate(a.video.split(',')):
        frames, fps = read_frames(vid)
        for f in frames:
            info, ci = eng.frame_info(f)
            if info is None:
                continue
            L = ci['lmk_crop']
            op = float(np.linalg.norm(L[90] - L[102])); wd = float(np.linalg.norm(L[48] - L[66]))
            rows.append((info['exp'][0, LIP].cpu().numpy(), op, wd))
            bank['exp'].append(info['exp'][0].cpu().numpy())
            bank['pyr'].append([float(info['pitch']), float(info['yaw']), float(info['roll'])])
            bank['t'].append(info['t'][0].cpu().numpy()); bank['scale'].append(float(info['scale']))
            bank['clip'].append(ci_)
    E = np.stack([r[0] for r in rows]); op = np.array([r[1] for r in rows]); wd = np.array([r[2] for r in rows])
    q = lambda x, p: np.percentile(x, p)
    sel = {'closed': op <= q(op, 15), 'open': op >= q(op, 80)}
    mid = (op > q(op, 30)) & (op < q(op, 80))
    sel['wide'] = mid & (wd >= q(wd[mid], 65))
    sel['round'] = mid & (wd <= q(wd[mid], 35))
    sel['mid'] = mid & ~sel['wide'] & ~sel['round']
    lib = {k: E[m].mean(0) for k, m in sel.items() if m.any()}
    lib['rest'] = lib['closed']
    lib['cons'] = 0.55 * lib['mid'] + 0.45 * lib['closed']
    lib['fv'] = 0.6 * lib['closed'] + 0.4 * lib['wide']
    lib['th'] = 0.5 * lib['mid'] + 0.5 * lib['cons']
    lib['sh'] = 0.7 * lib['round'] + 0.3 * lib['cons']
    # how well does the expression space explain the opening? (sanity: should be strongly correlated)
    dist = np.linalg.norm((E - lib['closed']).reshape(len(E), -1), axis=1)
    corr = float(np.corrcoef(dist, op)[0, 1])
    meta = {'frames': len(rows), 'counts': {k: int(m.sum()) for k, m in sel.items()}, 'exp_vs_opening_corr': round(corr, 3),
            'opening_px': [round(float(q(op, 5)), 1), round(float(q(op, 95)), 1)]}
    np.savez(a.out, **lib, _meta=json.dumps(meta), **{'bank_' + k: np.array(v) for k, v in bank.items()})
    print('viseme library:', a.out, json.dumps(meta))
    for c in CLASSES:
        print(f'  {c:7} dist-from-rest {np.linalg.norm(lib[c] - lib["rest"]):.4f}')


def bank_sequence(lib, n, seed=3):
    """Frame indices into the motion bank: start at a random point of a random clip, play forward, bounce at
    clip ends (ping-pong), never crossing between clips, so motion is continuous and every shot differs."""
    clip = lib['bank_clip']
    rng = np.random.default_rng(seed)
    cid = int(rng.choice(np.unique(clip)))
    idx = np.where(clip == cid)[0]
    lo, hi = int(idx.min()), int(idx.max())
    k, step, out = float(rng.integers(lo, hi)), 1.0, []
    for _ in range(n):
        out.append(k)
        if not lo <= k + step <= hi:
            step = -step
        k += step
    # ease the turnarounds: a hard ping-pong reversal snaps the head; a 15-frame moving average slows into and
    # out of each bounce (head decelerates, pauses, comes back) like a real person
    o = np.array(out, float)
    if len(o) > 15:
        pad = np.concatenate([np.full(7, o[0]), o, np.full(7, o[-1])])
        o = np.convolve(pad, np.ones(15) / 15, 'valid')
    return list(np.clip(o, lo, hi))


def cmd_render(a):
    import cv2, torch
    from scipy.spatial.transform import Rotation as Rot
    t0 = time.time()
    eng = Engine(); P, W = eng.P, eng.W
    lib = dict(np.load(a.lib))
    rgb = P.load_image_rgb(a.img)
    rgb = P.resize_to_limit(rgb, 1920, 2)
    if a.face:
        eng.only([float(v) for v in a.face.split(',')])
    s_info, ci = eng.frame_info(rgb)
    x_c_s = s_info['kp']
    R_s = P.get_rotation_matrix(s_info['pitch'], s_info['yaw'], s_info['roll'])
    f_s = W.extract_feature_3d(W.prepare_source(ci['img_crop_256x256']))
    x_s = W.transform_keypoint(s_info)
    mask = P.prepare_paste_back(W.inference_cfg.mask_crop, ci['M_c2o'], dsize=(rgb.shape[1], rgb.shape[0]))

    if a.motion == 'joyvasa' or 'bank_exp' not in lib:
        mo = eng.joyvasa_motion(a.audio)          # head pose, eyes, brows from JoyVASA
        n = mo['n_frames']
    else:
        mo = None
        dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0',
                                    a.audio], capture_output=True, text=True).stdout.strip())
        n = int(math.ceil(dur * FPS))
        seq = bank_sequence(lib, n, a.seed)
    t1 = time.time()
    words = load_words(a.words)
    lab, segs = viseme_track(words, n, a.offset)
    lvl = loudness(a.audio, n)
    rest = lib['rest']
    if a.planner == 'dominance':
        lips = plan_lips(segs, n, lib, lvl)
    else:   # v1 frame-label planner (kept for A/B)
        gain = np.where(np.array(lab) == 'closed', 1.0, np.clip(0.65 + 0.6 * lvl, 0.6, 1.25))
        tgt = np.zeros((n,) + rest.shape); prev = rest
        for i, c in enumerate(lab):
            if c == 'cons':
                tgt[i] = 0.65 * prev + 0.35 * lib['cons']
            else:
                tgt[i] = lib[c]
                prev = lib[c] if c not in ('rest', 'closed') else (rest if c == 'rest' else prev)
        tgt = rest + (tgt - rest) * gain[:, None, None]
        k5 = np.array([0.1, 0.2, 0.4, 0.2, 0.1])
        pad = np.concatenate([tgt[:1], tgt[:1], tgt, tgt[-1:], tgt[-1:]])
        lips = sum(k5[j_] * pad[j_:j_ + n] for j_ in range(5))
        hard = np.array(lab) == 'closed'
        lips[hard] = 0.25 * lips[hard] + 0.75 * tgt[hard]

    if mo is not None:
        d0 = P.dct2device(mo['motion'][0], 'cpu')
        R0 = (d0['R'] if 'R' in d0 else d0['R_d'])
    else:
        E, PYR, Tt, SC = lib['bank_exp'], lib['bank_pyr'], lib['bank_t'], lib['bank_scale']
        Em, PYRm, Tm, SCm = E.mean(0), PYR.mean(0), Tt.mean(0), SC.mean()
    rest_abs = torch.from_numpy(lib['rest']).float()[None]
    out_frames = []
    for i in range(n):
        if mo is not None:
            d = P.dct2device(mo['motion'][i], 'cpu')
            Rd = d['R'] if 'R' in d else d['R_d']
            rel = (Rd @ R0.permute(0, 2, 1))[0].numpy()
            rv = Rot.from_matrix(rel).as_rotvec() * a.pose
            R_new = torch.from_numpy(Rot.from_rotvec(rv).as_matrix()).float()[None] @ R_s
            delta = s_info['exp'] + a.brow * (d['exp'] - d0['exp'])
            scale = s_info['scale'] * (d['scale'] / d0['scale'])
            t_new = s_info['t'] + a.pose * (d['t'] - d0['t'])
        else:
            # copy HeyGen's own eyes/brows/head motion (recorded from Jake's footage), relative to its average
            k = seq[i]
            w = k - math.floor(k); k0 = int(math.floor(k)); k1 = min(k0 + 1, len(E) - 1)
            lerp = lambda X: X[k0] * (1 - w) + X[k1] * w
            dp = (lerp(PYR) - PYRm) * a.pose
            R_new = P.get_rotation_matrix(s_info['pitch'] + float(dp[0]), s_info['yaw'] + float(dp[1]),
                                          s_info['roll'] + float(dp[2]))
            delta = s_info['exp'] + a.brow * torch.from_numpy(lerp(E) - Em).float()[None]
            scale = s_info['scale'] * float(lerp(SC) / SCm)
            t_new = s_info['t'] + a.pose * torch.from_numpy(lerp(Tt) - Tm).float()[None]
        if a.lipmode == 'abs':   # HeyGen's measured mouth shapes as-is (not layered on top of the still's smile)
            delta[:, LIP, :] = rest_abs + a.lip * torch.from_numpy(lips[i] - rest).float()[None]
        else:
            delta[:, LIP, :] = s_info['exp'][:, LIP, :] + a.lip * torch.from_numpy(lips[i] - rest).float()[None]
        t_new[..., 2] = 0
        x_d = scale * (x_c_s @ R_new + delta) + t_new
        x_d = W.stitching(x_s, x_d)
        if a.bf16:   # AMX/AVX-512 bf16: ~2x faster on this CPU, mean pixel change 0.1%
            with torch.no_grad(), torch.autocast('cpu', dtype=torch.bfloat16):   # call the nets directly:
                o = W.spade_generator(feature=W.warping_module(f_s, kp_source=x_s, kp_driving=x_d)['out'])
                # (W.warp_decode wraps them in a disabled autocast that would switch bf16 back off)
            I = W.parse_output(o.float())[0]
        else:
            I = W.parse_output(W.warp_decode(f_s, x_s, x_d)['out'])[0]
        if i == 0 and not np.isfinite(lips).all():
            raise RuntimeError('non-finite lip track')
        out_frames.append(P.paste_back(I, ci['M_c2o'], rgb, mask))
    t2 = time.time()
    tmp = a.out + '.silent.mp4'
    h, w = out_frames[0].shape[:2]
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}',
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', tmp],
                         stdin=subprocess.PIPE)
    for f in out_frames:
        p.stdin.write(np.ascontiguousarray(f).tobytes())
    p.stdin.close(); p.wait()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', a.audio, '-c:v', 'copy', '-c:a', 'aac',
                    '-shortest', a.out], check=True)
    os.remove(tmp)
    vis = {c: lab.count(c) for c in CLASSES if lab.count(c)}
    print(f'{a.out}: {n} frames, motion {t1 - t0:.0f}s, render {t2 - t1:.0f}s ({(t2 - t1) / max(1, n) * FPS:.0f}s per video-second)')
    print('visemes:', vis)


def lip_ratio_series(eng, video):
    from src.utils.retargeting_utils import calc_lip_close_ratio
    frames, fps = read_frames(video)
    r = []
    for f in frames:
        _, ci = eng.frame_info(f)
        r.append(np.nan if ci is None else float(calc_lip_close_ratio(ci['lmk_crop'][None])[0][0]))
    return np.array(r), fps


def cmd_eval(a):
    global FPS
    eng = Engine()
    r, fps = lip_ratio_series(eng, a.video)
    FPS = fps
    words = load_words(a.words)
    lab, segs = viseme_track(words, len(r), a.offset, lead=0.0)
    lab = np.array(lab)
    ok = ~np.isnan(r)
    closed = r[(lab == 'closed') & ok]
    opened = r[np.isin(lab, ['open']) & ok]
    res = {'frames': int(len(r)), 'fps': fps}
    if len(closed) and len(opened):
        res['bmp_closure_contrast'] = round(float((opened.mean() - closed.mean()) / (opened.mean() + 1e-6)), 3)
        thr = np.percentile(r[ok], 25)
        res['bmp_frames_closed_pct'] = round(float((closed <= thr).mean() * 100), 1)
    res['open_vowel_mean'] = round(float(opened.mean()), 4) if len(opened) else None
    if a.audio:
        FPS_k = FPS
        lv = loudness(a.audio, len(r))
        m = ok & ~np.isnan(lv)
        res['loudness_corr'] = round(float(np.corrcoef(np.convolve(r[m], np.ones(3) / 3, 'same'),
                                                       np.convolve(lv[m], np.ones(3) / 3, 'same'))[0, 1]), 3)
    # sync: lag (frames) where mouth opening best matches loudness; + = mouth late, - = mouth early
    if a.audio:
        best = max(range(-6, 7), key=lambda k: np.corrcoef(np.roll(lv[m], k), r[m])[0, 1] if k else np.corrcoef(lv[m], r[m])[0, 1])
        res['sync_lag_frames'] = int(best)
        res['corr_at_best_lag'] = round(float(np.corrcoef(np.roll(lv[m], best), r[m])[0, 1]), 3)
    # how much the mouth actually moves (std of opening) and how jittery it is
    rr = r[ok]
    res['mouth_motion_std'] = round(float(rr.std()), 4)
    res['jitter'] = round(float(np.abs(np.diff(rr, 2)).mean()), 4)
    print(json.dumps(res))
    return res


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    l = sp.add_parser('learn'); l.add_argument('--video', required=True); l.add_argument('--words')
    l.add_argument('--out', required=True); l.add_argument('--offset', type=float, default=0.0)
    r = sp.add_parser('render')
    for k in ('img', 'audio', 'words', 'lib', 'out'):
        r.add_argument('--' + k, required=True)
    r.add_argument('--offset', type=float, default=0.0); r.add_argument('--pose', type=float, default=0.45)
    r.add_argument('--brow', type=float, default=1.0); r.add_argument('--lip', type=float, default=1.5)
    r.add_argument('--motion', default='bank'); r.add_argument('--lipmode', default='abs'); r.add_argument('--seed', type=int, default=3)
    r.add_argument('--face', default='', help='x0,y0,x1,y1 fractions: the speaker (else the biggest face)')
    r.add_argument('--bf16', type=int, default=1); r.add_argument('--planner', default='dominance')
    e = sp.add_parser('eval'); e.add_argument('--video', required=True); e.add_argument('--words', required=True)
    e.add_argument('--audio'); e.add_argument('--offset', type=float, default=0.0)
    a = ap.parse_args()
    {'learn': cmd_learn, 'render': cmd_render, 'eval': cmd_eval}[a.cmd](a)


if __name__ == '__main__':
    main()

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
  A4  AI voice/visuals but no AI label
  B2  hook score 0-5 on the first line / slide-1 headline (number, conflict, curiosity, short, no slow opener)
  H1  CAROUSEL HOOK GATE (Bekir, Dec 22, 2026: "they don't have any hooks. They just say your resume is 2 pages long"):
      for every carousel/slide post (format "carousel" or a "slide1" field), slide 1 text AND caption line 1 must be
      a question, conflict or curiosity aimed at the viewer, <= 10 words, never a flat statement.
      Fail: "Your resume is 2 pages long."  Pass: "Is your resume too long?", "Want your resume to look like this?"
Input: JSON file, one post or a list:
  {"platform":"tiktok|instagram|facebook|youtube|pinterest","text":"...","hook":"slide 1 / cold-open text",
   "firstComment":"...","link":"...","ai":true,"aiLabel":true,"source":"P&Q Sept 2026"}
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

def carousel_hook(h):
    """True/False + reasons. Slide 1 or caption line 1 of a carousel: question / conflict / curiosity aimed at the viewer."""
    h = strip_html(h) if '<' in (h or '') else (h or '').strip().split('\n')[0].strip()
    core = re.sub(r'[^\w\s?\'’“”"$%&/-]', ' ', h)          # emoji off
    words = [w for w in core.split() if re.search(r'\w', w)]
    why = []
    if not words: return False, ['empty hook']
    if len(words) > 10: why.append(f'{len(words)} words (max 10)')
    if SLOW.match(h): why.append('slow opener')
    bare = re.sub(r'["“][^"”]*["”]', ' ', h)                 # a quoted question ("Why IB?") is not the hook's question
    q = '?' in bare or ('?' in h and bool(QSTART.match(h)))
    aimed = bool(VIEWER.search(bare) or IMPERATIVE.match(bare))
    trig = bool(TRIGGER.search(bare))
    if not (q or (aimed and trig)):
        why.append('flat statement: ask the viewer a question ("Is your resume too long?") or add conflict/curiosity aimed at them')
    elif not aimed and not q:
        why.append('not aimed at the viewer (use you/your or a question)')
    return not why, why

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
LISTY = re.compile(r"\b(best|top|hardest|harder|easiest|biggest|highest|lowest|cheapest|richest|most|least|ranked|path|paid)\b", re.I)

def list_gate(d):
    why = []; h = strip_html(d.get('hook') or ''); cap = (d.get('caption') or '').strip()
    if d.get('format') != 'list': why.append('spec needs "format":"list"')
    if not h or h != h.upper(): why.append('cover title must be ALL CAPS')
    if len(h.split()) > 8: why.append(f'cover title is {len(h.split())} words (max 8)')
    if not LISTY.search(h): why.append('cover title must say what is ranked (BEST, TOP 50, HARDEST, HIGHEST PAID, PATH...)')
    if len(d.get('rows') or []) < 8: why.append('a list needs 8+ rows: people look for their own school or firm')
    if not re.search(r'https?://', d.get('source') or ''): why.append('source needs a link')
    if not d.get('sourceLine'): why.append('sourceLine (printed on the list) is missing')
    if not cap: why.append('caption missing')
    if re.search(r'mnaprep|link in bio|https?://|free to start|comment prep', cap, re.I): why.append('caption has a link or a pitch: the winners had none')
    tags = len(re.findall(r'#\w+', cap))
    if cap and not 3 <= tags <= 5: why.append(f'{tags} hashtags (use 3-5)')
    if len(re.sub(r'#\w+', '', cap)) > 220: why.append('caption over 220 characters before hashtags')
    for r in d.get('rows') or []:
        if re.search(r'\best\.|\b(elite|very strong|strong placement|solid placement|estimated?)\b', ' '.join(map(str, r.get('cells') or [])), re.I):
            why.append(f'"{r.get("name")}" has filler or an estimate in a cell: only real sourced numbers'); break
    return not why, why

def check(p):
    plat = p.get('platform', '').lower(); text = p.get('text', '') or ''; fails, warns = [], []
    if plat == 'pinterest':
        if 'mnaprep.com' not in (p.get('link') or ''): fails.append('F2 pin link is not mnaprep.com')
    else:
        tail = '\n'.join(text.strip().split('\n')[-3:])
        if 'mnaprep.com' not in tail.lower(): fails.append('F2 mnaprep.com missing from last 3 lines of post text')
        if plat in ('instagram', 'facebook', 'youtube') and 'mnaprep.com' not in (p.get('firstComment') or '').lower():
            fails.append('F2 first comment with mnaprep.com missing')
    blob = ' '.join([text, p.get('hook', '') or ''])
    m = CROWD.search(blob)
    if m and not p.get('source'): fails.append(f'A2 unsourced crowd claim "{m.group(0)}": cut it or add a source')
    if p.get('ai') and not p.get('aiLabel'): fails.append('A4 AI content but no AI label')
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
        ok, why = list_gate(json.load(open(a[1], encoding='utf-8'))); print('LIST GATE: ' + ('PASS' if ok else 'FAIL -> ' + '; '.join(why))); return 0 if ok else 1
    if a[0] == '--carousel':
        rows = gate_spec(json.load(open(a[1]))); bad = 0
        for where, t, ok, why in rows:
            bad += not ok; print(f"{'PASS' if ok else 'FAIL'}  {where:28} {(t or '')[:60]!r}" + ('' if ok else '  -> ' + '; '.join(why)))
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
import concurrent.futures as cf, datetime as dt, json, math, os, re, statistics, subprocess, sys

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
"""Slot Bot: checks one day's plan BEFORE scheduling (F3 + the 6/day rule).
  - exactly 6 posts per platform (min and max, Bekir Nov 28)
  - same platform: >= 2 h apart (F3); 12:00-23:00 ET only
  - videos get the best hours first (winners.md: 10 AM / 6 PM ET), so it suggests a fix
Input: text file, one post per line: "<platform> <HH:MM> <video|slides> [name]"
Usage: python3 social/studio/slots.py plan.txt   (exit 1 if anything fails)"""
import sys, collections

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
        if len(ps) != 6: err.append(f'{len(ps)} posts (need exactly 6)')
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
import json, os, shutil, sys, tempfile, unittest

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

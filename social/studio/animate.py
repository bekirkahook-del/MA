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

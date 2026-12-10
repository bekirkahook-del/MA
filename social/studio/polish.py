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

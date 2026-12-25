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

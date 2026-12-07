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

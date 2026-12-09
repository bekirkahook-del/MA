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

"""lp: the neural face model (LivePortrait, MIT), loaded lean: no face detector, no audio model.

Only bake.py uses it, once per still. The InsightFace detector the stock pipeline needs is licensed for research only, so
it is never loaded here: Jake's face box comes from vid/lib/jake/faces.json and LivePortrait's own landmark net does the
rest. Run with the talk venv (~/.venvs/jv/bin/python); weights from `bash social/studio/talk/setup.sh`.
"""
import os, sys
import numpy as np
import cv2
import torch
import yaml

REPO = os.environ.get('JOYVASA', os.path.expanduser('~/.cache/talk/JoyVASA'))
WDIR = os.environ.get('LP_WEIGHTS', os.path.expanduser('~/.cache/talk/weights/liveportrait'))
sys.path.insert(0, REPO)
N = 512          # the model's picture size

# expression controls: (keypoint, axis, amount per unit). Same handles as LivePortrait's own retargeting sliders.
KEYS = {
    'brow_up': [(1, 1, .001), (2, 1, -.001)],
    'brow_in': [(1, 0, .001), (2, 0, -.001), (1, 1, -.0003), (2, 1, .0003)],
    'smile': [(20, 1, -.01), (14, 1, -.02), (17, 1, .0065), (17, 2, .003), (13, 1, -.00275), (16, 1, -.00275), (3, 1, -.0035), (7, 1, -.0035)],
    'jaw': [(19, 1, .001), (19, 2, .0001), (17, 1, -.0001)],
    'press': [(20, 2, -.001), (20, 1, -.001), (14, 1, -.001)],
    'pout': [(14, 1, .001), (3, 1, -.0005), (7, 1, -.0005), (17, 2, -.0005)],
}


class Face:
    def __init__(self, threads=None):
        from src.utils.helper import load_model
        from src.utils import crop as C, camera
        from src.utils.human_landmark_runner import LandmarkRunner
        torch.set_num_threads(threads or os.cpu_count() or 4)
        cfg = yaml.safe_load(open(os.path.join(REPO, 'src/config/models.yaml')))
        load = lambda f, t: load_model(os.path.join(WDIR, f), cfg, 'cpu', t)
        self.F = load('base_models/appearance_feature_extractor.pth', 'appearance_feature_extractor').eval()
        self.M = load('base_models/motion_extractor.pth', 'motion_extractor').eval()
        self.Wp = load('base_models/warping_module.pth', 'warping_module').eval()
        self.G = load('base_models/spade_generator.pth', 'spade_generator').eval()
        self.S = load('retargeting_models/stitching_retargeting_module.pth', 'stitching_retargeting_module')
        self.lmk = LandmarkRunner(ckpt_path=os.path.join(WDIR, 'landmark.onnx'), onnx_provider='cpu')
        self.C, self.cam = C, camera

    def landmarks(self, rgb, box):
        """203 face points in still px. box = brow-to-chin box in px."""
        x0, y0, x1, y1 = box
        cx, cy, r = (x0 + x1) / 2, (y0 + y1) / 2, max(x1 - x0, (y1 - y0) * 1.15) / 2 * 1.25
        s = 2 * r / 224
        Mi = np.float32([[1 / s, 0, -(cx - r) / s], [0, 1 / s, -(cy - r) / s]])
        crop = cv2.warpAffine(rgb, Mi, (224, 224), flags=cv2.INTER_AREA)
        p = self.lmk.run(crop) * s + np.float32([cx - r, cy - r])
        for _ in range(2):                    # the net wants an upright, centred face: refine twice
            p = self.lmk.run(rgb, p)
        return p

    def source(self, rgb, lmk, scale=2.3, vy=-.125, rot=True):
        ci = self.C.crop_image(rgb, lmk, dsize=N, scale=scale, vy_ratio=vy, flag_do_rot=rot)
        x = self.tensor(cv2.resize(ci['img_crop'], (256, 256), interpolation=cv2.INTER_AREA))
        with torch.no_grad():
            k = self.M(x)
            bs = 1
            for a in ('pitch', 'yaw', 'roll'):
                k[a] = self.cam.headpose_pred_to_degree(k[a])[:, None]
            k['kp'] = k['kp'].reshape(bs, -1, 3); k['exp'] = k['exp'].reshape(bs, -1, 3)
            f = self.F(x)
        self.k, self.f, self.ci = k, f, ci
        self.xs = self.points()
        return ci

    @staticmethod
    def tensor(rgb):
        return torch.from_numpy(rgb.astype(np.float32) / 255).permute(2, 0, 1)[None]

    def points(self, exp=None, pitch=0., yaw=0., roll=0.):
        k = self.k
        R = self.cam.get_rotation_matrix(k['pitch'] + pitch, k['yaw'] + yaw, k['roll'] + roll)
        p = k['kp'] @ R + (k['exp'] if exp is None else exp)
        p = p * k['scale'][..., None]
        p[:, :, :2] += k['t'][:, None, :2]
        return p

    def render(self, blink=0., gx=0., gy=0., pitch=0., yaw=0., roll=0., stitch=True, **expr):
        """One 512 px face. blink 0..1 (1 = shut), gx/gy = eye direction (-1..1, right/up +), others in slider units."""
        e = self.k['exp'].clone()
        for name, amt in expr.items():
            for kp, ax, c in KEYS[name]:
                e[0, kp, ax] += c * amt
        x, y = gx * 24, gy * 24
        e[0, 11, 0] += x * (.0007 if x > 0 else .001); e[0, 15, 0] += x * (.001 if x > 0 else .0007)
        e[0, 11, 1] -= y * .001; e[0, 15, 1] -= y * .001
        lid = -y / 2
        e[0, 11, 1] -= lid * .001; e[0, 13, 1] += lid * .0003; e[0, 15, 1] -= lid * .001; e[0, 16, 1] += lid * .0003
        d = self.points(e, pitch, yaw, roll)
        with torch.no_grad():
            if blink:
                from src.utils.retargeting_utils import calc_eye_close_ratio
                r0 = calc_eye_close_ratio(self.ci['pt_crop'][None])
                feat = torch.cat([self.xs.reshape(1, -1), torch.from_numpy(r0).float(), torch.tensor([[0.]])], 1)
                d = d + blink * self.S['eye'](feat)[:, :63].reshape(1, -1, 3)
            if stitch:
                q = self.S['stitching'](torch.cat([self.xs.reshape(1, -1), d.reshape(1, -1)], 1))
                d = d + q[:, :63].reshape(1, -1, 3); d[..., :2] += q[:, 63:65].reshape(1, 1, 2)
            with torch.autocast('cpu', dtype=torch.bfloat16):
                o = self.G(feature=self.Wp(self.f, kp_source=self.xs, kp_driving=d)['out'])
        return (o.float()[0].permute(1, 2, 0).clamp(0, 1).numpy() * 255).round().astype(np.uint8)

"""Shim: LatentSync imports `insightface.app.FaceAnalysis`; the pip package won't build on Python 3.13. The JoyVASA
repo bundles the same insightface detector code (CPU, onnxruntime) and the same buffalo_l models, so route to it."""
import os, sys
JV = os.environ.get('JOYVASA', os.path.expanduser('~/.cache/talk/JoyVASA'))
if JV not in sys.path:
    sys.path.append(JV)
from src.utils.face_analysis_diy import FaceAnalysisDIY  # noqa: E402

ROOT = os.path.join(JV, 'pretrained_weights', 'insightface')


class FaceAnalysis(FaceAnalysisDIY):
    def __init__(self, allowed_modules=None, root=None, providers=None, **kw):
        super().__init__(name='buffalo_l', root=ROOT, allowed_modules=allowed_modules,
                         providers=['CPUExecutionProvider'])

    def prepare(self, ctx_id=0, det_size=(512, 512), **kw):
        return super().prepare(ctx_id=-1, det_size=det_size)

    def get(self, img, **kw):
        return super().get(img, flag_do_landmark_2d_106=True)

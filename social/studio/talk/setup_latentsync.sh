#!/usr/bin/env bash
# Installs LatentSync 1.5 for CPU (needs setup.sh first: the talk venv + JoyVASA's insightface models).
# Pins commit a229c39 and applies 2 CPU patches (image processor device, ONNX provider). ~5.6 GB of weights.
set -euo pipefail
ROOT="$HOME/.cache/latentsync"; VENV="$HOME/.venvs/jv"
mkdir -p "$ROOT"
"$VENV/bin/pip" install -q diffusers accelerate python_speech_features kornia ffmpeg-python DeepCache more_itertools soundfile decord
if [ ! -d "$ROOT/LatentSync/.git" ]; then
  git clone -q https://github.com/bytedance/LatentSync.git "$ROOT/LatentSync"
  git -C "$ROOT/LatentSync" checkout -q a229c3948406bc2cf6eaf4873e662e70c6a04746
  sed -i 's/ImageProcessor(height, device="cuda", mask_image=mask_image)/ImageProcessor(height, device="cpu", mask_image=mask_image)/' \
    "$ROOT/LatentSync/latentsync/pipelines/lipsync_pipeline.py"
  sed -i 's/    if cuda_str == "cuda":/    if cuda_str in ("cuda", "cpu"):/; s/providers=\["CUDAExecutionProvider"\],/providers=["CPUExecutionProvider"],/' \
    "$ROOT/LatentSync/latentsync/utils/face_detector.py"
  python3 - "$ROOT/LatentSync/latentsync/utils/image_processor.py" <<'PY'
import sys; p = sys.argv[1]; s = open(p).read()
s = s.replace('        if device == "cpu":\n            self.face_detector = None\n        else:\n            self.face_detector = FaceDetector(device=device)',
              '        self.face_detector = FaceDetector(device=device)')
open(p, 'w').write(s)
PY
fi
python3 - "$ROOT" <<'PY'
import os, sys, urllib.request
R = sys.argv[1]
J = [('ByteDance/LatentSync-1.5', f, 'ckpt/' + f) for f in
     ['latentsync_unet.pt', 'whisper/tiny.pt', 'auxiliary/syncnet_v2.model', 'auxiliary/sfd_face.pth', 'config.json']]
J += [('stabilityai/sd-vae-ft-mse', f, 'sd-vae-ft-mse/' + f) for f in ['config.json', 'diffusion_pytorch_model.safetensors']]
for repo, f, dst in J:
    dst = os.path.join(R, dst)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if not os.path.exists(dst):
        urllib.request.urlretrieve(f'https://huggingface.co/{repo}/resolve/main/{f}', dst + '.part')
        os.replace(dst + '.part', dst)
print('weights ok')
PY
ln -sfn "$ROOT/ckpt" "$ROOT/LatentSync/checkpoints"
echo "latentsync ready: $ROOT/LatentSync"

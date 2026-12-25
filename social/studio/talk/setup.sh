#!/usr/bin/env bash
# Installs the free local talking-face engine (JoyVASA motion + LivePortrait renderer, CPU only).
# Safe loading: torch weights_only=True (only argparse.Namespace + PosixPath allowlisted), motion template
# read with a numpy-only unpickler. Idempotent: rerun any time (new containers start empty).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="${TALK_HOME:-$HOME/.cache/talk}"
VENV="$HOME/.venvs/jv"
mkdir -p "$ROOT"
if [ ! -x "$VENV/bin/python" ]; then
  python3 -m venv "$VENV"
  "$VENV/bin/pip" install -q --upgrade pip
  # Pinned Dec 25, 2026: torch 2.16 dropped torch.jit.load, and shotscore's judge (pyiqa laion_aes, CLIP) needs it.
  "$VENV/bin/pip" install -q torch==2.8.0 torchvision==0.23.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cpu
  "$VENV/bin/pip" install -q num2words cmudict transformers librosa omegaconf tyro rich pykalman imageio imageio-ffmpeg \
    scikit-image scipy pyyaml tqdm opencv-python-headless onnxruntime onnx einops matplotlib moviepy
fi
# System python deps vstudio/qa need (APOLLO 2026-12-10 lost time installing these by hand). HERMES fix.
python3 -c "import rembg, cv2, faster_whisper" 2>/dev/null || \
  python3 -m pip install -q rembg opencv-python-headless faster-whisper 2>/dev/null || \
  python3 -m pip install -q --break-system-packages rembg opencv-python-headless faster-whisper || true
if [ ! -d "$ROOT/JoyVASA/.git" ]; then
  git clone -q https://github.com/jdh-algo/JoyVASA.git "$ROOT/JoyVASA"
  git -C "$ROOT/JoyVASA" checkout -q 916a90f8de490e8648fee460c1200bd5d9a795af
  git -C "$ROOT/JoyVASA" apply "$HERE/joyvasa-cpu-safe.patch"
  cp "$HERE/safe_pickle.py" "$ROOT/JoyVASA/src/utils/safe_pickle.py"
fi
W="$ROOT/weights"
python3 - "$W" <<'PY'
import json, os, sys, urllib.request, concurrent.futures as cf
W = sys.argv[1]
def files(repo):
    return [s['rfilename'] for s in json.load(urllib.request.urlopen(f'https://huggingface.co/api/models/{repo}'))['siblings']]
jobs = [('KwaiVGI/LivePortrait', f, f) for f in files('KwaiVGI/LivePortrait')
        if f.startswith(('liveportrait/', 'insightface/')) and 'animals' not in f]
jobs += [('jdh-algo/JoyVASA', f, 'JoyVASA/' + f) for f in files('jdh-algo/JoyVASA') if f.endswith(('.pt', '.pkl', '.json'))]
jobs += [('TencentGameMate/chinese-hubert-base', f, 'chinese-hubert-base/' + f)
         for f in files('TencentGameMate/chinese-hubert-base') if f.endswith(('.json', '.bin'))]
def dl(j):
    repo, f, dst = j; dst = os.path.join(W, dst)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if not os.path.exists(dst):
        urllib.request.urlretrieve(f'https://huggingface.co/{repo}/resolve/main/{f}', dst + '.part'); os.replace(dst + '.part', dst)
with cf.ThreadPoolExecutor(6) as ex:
    list(ex.map(dl, jobs))
print('weights ok:', len(jobs), 'files')
PY
P="$ROOT/JoyVASA/pretrained_weights"; mkdir -p "$P"
for d in insightface liveportrait JoyVASA chinese-hubert-base; do ln -sfn "$W/$d" "$P/$d"; done
ln -sfn "$W/chinese-hubert-base" "$P/TencentGameMate:chinese-hubert-base"
echo "talk engine ready: $ROOT/JoyVASA"

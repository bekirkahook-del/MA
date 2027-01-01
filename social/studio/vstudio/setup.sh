#!/usr/bin/env bash
# Everything a vstudio build needs on a fresh container, about a minute. No talking-head models: run
# social/studio/talk/setup.sh only when the spec has a "talk" shot (1.4 GB).
set -e
need=""
python3 -c "import numpy, PIL" 2>/dev/null || need="$need numpy pillow"
python3 -c "import cv2" 2>/dev/null || need="$need opencv-python-headless"
python3 -c "import faster_whisper" 2>/dev/null || need="$need faster-whisper"
# rembg cuts out NEW stills only (library cut-outs are saved in social/vid/lib/jake/mattes)
python3 -c "import rembg" 2>/dev/null || need="$need rembg onnxruntime"
if [ -n "$need" ]; then
  python3 -m pip install -q $need 2>/dev/null || python3 -m pip install -q --break-system-packages $need
fi
command -v ffmpeg >/dev/null || { echo "ffmpeg is missing"; exit 1; }
# exiftool writes the "made by AI" marker into every mp4 (Facebook's AI label; Metricool has no FB AI field, Dec 31)
command -v exiftool >/dev/null || apt-get install -y -q libimage-exiftool-perl >/dev/null 2>&1 || (apt-get update -q >/dev/null 2>&1 && apt-get install -y -q libimage-exiftool-perl >/dev/null 2>&1) || echo "exiftool missing: AI tag will be skipped"
python3 - <<'P'
from faster_whisper import WhisperModel
WhisperModel('small.en', device='cpu', compute_type='int8')
print('vstudio ready')
P

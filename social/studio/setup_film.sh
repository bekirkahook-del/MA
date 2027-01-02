#!/bin/bash
# setup_film.sh: rebuild the zero-credit film pipeline's model caches on a fresh container. Run from the repo root.
#
#   bash social/studio/setup_film.sh            what the director needs to animate stills we own (~40 GB)
#   bash social/studio/setup_film.sh stills     + FLUX, to draw new stills here (18 GB more)
#   bash social/studio/setup_film.sh ltx        + LTX-Video, for shots with an "end" picture (15 GB more, 6 with stills)
#
# Take only the parts the episode needs: a cloud box holds about 70 GB, so everything at once does not fit (Dec 25).
# If a link 404s, the comment in the code that loads the file names what it needs. Every step skips what exists.
set -e
for part in "$@"; do case "$part" in stills|ltx) ;; *) echo "setup_film: no part called '$part' (stills, ltx)"; exit 2 ;; esac; done
HF="https://huggingface.co"
get() { [ -s "$2" ] || { mkdir -p "$(dirname "$2")"; curl -fL --retry 4 -o "$2.part" "$1" && mv "$2.part" "$2"; }; }

# 0. talk venv + JoyVASA/LivePortrait + insightface (also the ~/.venvs/jv python every studio script uses)
bash social/studio/talk/setup.sh
~/.venvs/jv/bin/pip install -q "diffusers>=0.36" transformers accelerate gguf sentencepiece pyiqa open_clip_torch timm einops \
  opencv-python-headless imageio imageio-ffmpeg faster-whisper

# director.py itself runs on the system python3 (stretch/stillness/camera_push use cv2)
pip install -q opencv-python-headless numpy pillow

# 1. FastWan 2.2 TI2V 5B (motion/): the animator. Apache 2.0, 23 GB. Pinned to the commit it was tested on.
W5="$HF/FastVideo/FastWan2.2-TI2V-5B-FullAttn-Diffusers/resolve/3e187042a324f6f5fb68fd22110a78725253de8f"
for f in tokenizer/special_tokens_map.json tokenizer/spiece.model tokenizer/tokenizer.json tokenizer/tokenizer_config.json \
         text_encoder/config.json text_encoder/model.safetensors.index.json \
         text_encoder/model-0000{1,2,3}-of-00003.safetensors \
         vae/config.json vae/diffusion_pytorch_model.safetensors \
         transformer/config.json transformer/diffusion_pytorch_model.safetensors; do
  get "$W5/$f" ~/.cache/wan5/$f
done
~/.venvs/jv/bin/python social/studio/motion/test_motion.py

# 2. The checks: sign finder (flawcheck.py), depth (animate.py), Jake's face (jake_face.py), look + scene match (shotscore.py)
~/.venvs/jv/bin/python - <<'EOF'
from huggingface_hub import snapshot_download as s
s('florence-community/Florence-2-large')
s('depth-anything/Depth-Anything-V2-Small-hf')
EOF
for f in config.json model.safetensors; do
  get "$HF/h94/IP-Adapter/resolve/main/models/image_encoder/$f" ~/.cache/sdxl/ip/models/image_encoder/$f
done
get "https://openaipublic.azureedge.net/clip/models/b8cca3fd41ae0c99ba7e8951adf17d267cdb84cd88be6f7c2e0eca1737a03836/ViT-L-14.pt" ~/.cache/clip/ViT-L-14.pt

# 3. SDXL base + LCM LoRA + IP-Adapter plus-face ViT-H (jake_face.py redraw, flawcheck.py paint-out)
get "$HF/stabilityai/stable-diffusion-xl-base-1.0/resolve/main/sd_xl_base_1.0.safetensors" ~/.cache/sdxl/sd_xl_base_1.0.safetensors
get "$HF/latent-consistency/lcm-lora-sdxl/resolve/main/pytorch_lora_weights.safetensors" ~/.cache/sdxl/lcm-lora-sdxl.safetensors
get "$HF/h94/IP-Adapter/resolve/main/sdxl_models/ip-adapter-plus-face_sdxl_vit-h.safetensors" ~/.cache/sdxl/ip/sdxl_models/ip-adapter-plus-face_sdxl_vit-h.safetensors

# 4. Real-ESRGAN compact nets (polish.py)
get "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-animevideov3.pth" ~/.cache/animate/w/realesr-animevideov3.pth
get "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-general-x4v3.pth" ~/.cache/animate/w/realesr-general-x4v3.pth

# --- extra parts, by name ---------------------------------------------------------------------------------------------
t5() {   # T5-XXL text encoder, shared by FLUX stills and LTX (9.5 GB as bf16)
  get "$HF/Lightricks/LTX-Video-0.9.7-distilled/resolve/main/text_encoder/config.json" ~/.cache/ltx/t5/config.json
  ~/.venvs/jv/bin/python social/studio/t5_fetch.py   # HF ships 4 fp32 shards now (single file 404s): fetched + cast to bf16
  for f in spiece.model tokenizer_config.json special_tokens_map.json; do
    get "$HF/Lightricks/LTX-Video-0.9.7-distilled/resolve/main/tokenizer/$f" ~/.cache/ltx/t5/$f || true
  done
}

flux() {   # FLUX.1-schnell GGUF Q5_K_S (flux_stills.py) + CLIP-L/VAE/scheduler configs (ostris/Flex.1-alpha layout)
  get "$HF/city96/FLUX.1-schnell-gguf/resolve/main/flux1-schnell-Q5_K_S.gguf" ~/.cache/flux/flux1-schnell-Q5_K_S.gguf
  for f in text_encoder/config.json text_encoder/model.safetensors vae/config.json vae/diffusion_pytorch_model.safetensors \
           scheduler/scheduler_config.json tokenizer/tokenizer_config.json tokenizer/special_tokens_map.json \
           tokenizer/vocab.json tokenizer/merges.txt transformer/config.json; do
    get "$HF/ostris/Flex.1-alpha/resolve/main/$f" ~/.cache/flux/$f || true
  done
}

ltx() {   # LTX-Video 2B 0.9.8 distilled (ltx_i2v.py): second-choice animator, the only one that lands on an "end" picture
  get "$HF/Lightricks/LTX-Video/resolve/main/ltxv-2b-0.9.8-distilled.safetensors" ~/.cache/ltx/ltxv-2b-0.9.8-distilled.safetensors
  ~/.venvs/jv/bin/python - <<'EOF'
from huggingface_hub import snapshot_download as s
s('Lightricks/LTX-Video-0.9.7-distilled', allow_patterns=['*.json', '*.txt'])
s('Lightricks/ltxv-spatial-upscaler-0.9.7')
EOF
}

for part in "$@"; do
  t5
  case "$part" in stills) flux ;; ltx) ltx ;; esac
done

# pyiqa (laion_aes, musiq, topiq) downloads its own weights on first use into ~/.cache/torch/hub/pyiqa
echo "setup_film: done. Smoke test: python3 social/studio/director.py <proj>/shots.json --only s01"

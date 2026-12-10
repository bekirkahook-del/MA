#!/usr/bin/env python3
"""t5_fetch: LTX's T5-XXL text encoder for ltx_i2v.py, as bf16 shards in ~/.cache/ltx/t5 (~9.5 GB instead of 19 GB fp32).
HF only ships it as 4 fp32 shards now (model.safetensors 404s), so each shard is downloaded, cast to bf16, rewritten and
the fp32 file deleted before the next one: peak extra disk ~5 GB. Idempotent."""
import json, os, subprocess
import torch
from safetensors.torch import load_file, save_file
D = os.path.expanduser('~/.cache/ltx/t5'); os.makedirs(D, exist_ok=True)
U = 'https://huggingface.co/Lightricks/LTX-Video-0.9.7-distilled/resolve/main/text_encoder/'
idx = os.path.join(D, 'model.safetensors.index.json')
subprocess.run(['curl', '-sfL', '--retry', '4', '-o', idx, U + 'model.safetensors.index.json'], check=True)
for f in sorted(set(json.load(open(idx))['weight_map'].values())):
    out = os.path.join(D, f)
    if os.path.exists(out + '.bf16ok'):
        continue
    subprocess.run(['curl', '-sfL', '--retry', '4', '-o', out, U + f], check=True)
    sd = {k: v.to(torch.bfloat16) for k, v in load_file(out).items()}
    save_file(sd, out + '.tmp', metadata={'format': 'pt'}); os.replace(out + '.tmp', out)
    open(out + '.bf16ok', 'w').close(); print('bf16', f, flush=True)
c = os.path.join(D, 'config.json'); cfg = json.load(open(c)); cfg['torch_dtype'] = 'bfloat16'; json.dump(cfg, open(c, 'w'), indent=1)
print('t5 ok')

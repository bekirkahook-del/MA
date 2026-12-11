#!/usr/bin/env python3
"""ltx_i2v: free generative image-to-video on CPU (LTX-Video 2B 0.9.8 distilled, open weights, Apache-style
licence from Lightricks). Real motion (arms, people, objects) from one still -- the thing depth/face rigs can't do.

  ~/.venvs/jv/bin/python social/studio/ltx_i2v.py still.png out.mp4 --prompt "..." [--frames 49] [--h 896 --w 512]

Memory plan for a 15 GB box: T5-XXL (bf16, 9.5 GB) encodes the prompt alone and is freed, then the 2B transformer +
VAE run in bf16. Distilled = 8 steps, no CFG (one pass per step). Output 24 fps at 512x896; run polish.py after it
(super-resolution to 1080x1920 + 30 fps).
"""
import argparse, gc, os, time
import numpy as np
import torch

C = os.path.expanduser('~/.cache/ltx')
CKPT = os.path.join(C, 'ltxv-2b-0.9.8-distilled.safetensors')
NEG = 'worst quality, inconsistent motion, blurry, jittery, distorted, morphing face, extra limbs, text, watermark'


def encode(prompt, neg):
    """T5-XXL embeddings, cached on disk by prompt hash (Dec 11): every seed/retake of a shot re-sent the same prompt and
    re-loaded the 9.5 GB encoder for it. Cache hit = no T5 load at all."""
    import hashlib
    key = hashlib.sha1(f'{prompt}\x00{neg}\x00128'.encode()).hexdigest()
    cp = os.path.join(C, 'emb', key + '.pt')
    if os.path.exists(cp):
        try:
            return torch.load(cp)
        except Exception:
            pass                                   # torn/old file: re-encode and overwrite
    out = _encode(prompt, neg)
    os.makedirs(os.path.dirname(cp), exist_ok=True)
    torch.save(out, cp + '.tmp'); os.replace(cp + '.tmp', cp)   # atomic: a killed run never leaves half a cache file
    return out


def _encode(prompt, neg):
    from transformers import T5EncoderModel, T5TokenizerFast
    tok = T5TokenizerFast.from_pretrained(os.path.join(C, 't5'))
    enc = T5EncoderModel.from_pretrained(os.path.join(C, 't5'), torch_dtype=torch.bfloat16, low_cpu_mem_usage=True).eval()
    out = []
    for p in (prompt, neg):
        t = tok(p, padding='max_length', max_length=128, truncation=True, return_tensors='pt')
        with torch.no_grad():
            e = enc(t.input_ids, attention_mask=t.attention_mask)[0]
        out += [e.to(torch.bfloat16), t.attention_mask]
    del enc; gc.collect()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('img'); ap.add_argument('out')
    ap.add_argument('--prompt', required=True)
    ap.add_argument('--frames', type=int, default=33)   # 1.4 s: the montage uses 1.3 s per shot (49 = 2 s for a hook shot)
    ap.add_argument('--w', type=int, default=512); ap.add_argument('--h', type=int, default=896)
    ap.add_argument('--seed', type=int, default=7)
    ap.add_argument('--refine', type=int, default=1, help='latent x2 upscaler + a few refine steps (official recipe)')
    ap.add_argument('--strength', type=float, default=0.3)
    ap.add_argument('--neg-extra', default='', help='extra negative prompt words (Jake shots: "blue eyes")')
    ap.add_argument('--end', default='', help="keyframe for the LAST frame: a path, or 'same' = the input still again. "
                    "Dec 10: pins Jake's owned still at both ends so his face can't drift mid-take (no face paste = no lag)")   # 3 refine steps instead of 4
    a = ap.parse_args()
    torch.set_num_threads(os.cpu_count() or 4)
    t0 = time.time()
    pe, pm, ne, nm = encode(a.prompt, NEG + (', ' + a.neg_extra if a.neg_extra else ''))
    t1 = time.time(); print(f'text {t1 - t0:.0f}s', flush=True)
    from diffusers import LTXConditionPipeline, LTXVideoTransformer3DModel, AutoencoderKLLTXVideo
    from diffusers.pipelines.ltx.pipeline_ltx_condition import LTXVideoCondition
    from diffusers.utils import export_to_video, load_image
    tr = LTXVideoTransformer3DModel.from_single_file(CKPT, torch_dtype=torch.bfloat16)
    vae = AutoencoderKLLTXVideo.from_single_file(CKPT, torch_dtype=torch.bfloat16)
    pipe = LTXConditionPipeline.from_pretrained('Lightricks/LTX-Video-0.9.7-distilled', transformer=tr, vae=vae,
                                                text_encoder=None, tokenizer=None, torch_dtype=torch.bfloat16)
    pipe.vae.enable_tiling()
    from PIL import Image
    im = Image.open(a.img).convert('RGB')
    s = max(a.w / im.width, a.h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - a.w) // 2, (im.height - a.h) // 2
    im = im.crop((x, y, x + a.w, y + a.h))
    def fit(path, W, H):
        q = Image.open(path).convert('RGB'); k = max(W / q.width, H / q.height)
        q = q.resize((round(q.width * k), round(q.height * k)), Image.LANCZOS)
        u, v = (q.width - W) // 2, (q.height - H) // 2
        return q.crop((u, v, u + W, v + H))
    endp = a.img if a.end == 'same' else a.end
    last = (a.frames - 1) // 8 * 8                     # keyframes sit on latent boundaries (frames = 8k+1)
    def conds(W, H, first):
        c = [LTXVideoCondition(image=first, frame_index=0)]
        if endp:
            c.append(LTXVideoCondition(image=fit(endp, W, H), frame_index=last))
        return c
    cond = conds(a.w, a.h, im)
    g = torch.Generator().manual_seed(a.seed)
    t2 = time.time(); print(f'load {t2 - t1:.0f}s', flush=True)
    kw = dict(prompt_embeds=pe, prompt_attention_mask=pm, negative_prompt_embeds=ne,
              negative_prompt_attention_mask=nm, num_frames=a.frames, guidance_scale=1.0,
              decode_timestep=0.05, decode_noise_scale=0.025, generator=g)
    with torch.no_grad():
        if not a.refine:
            fr = pipe(conditions=cond, width=a.w, height=a.h, timesteps=[1000, 993, 987, 981, 975, 909, 725, 0.03],
                      image_cond_noise_scale=0.0, output_type='pil', **kw).frames[0]
        else:
            lat = pipe(conditions=cond, width=a.w, height=a.h, timesteps=[1000, 993, 987, 981, 975, 909, 725, 0.03],
                       image_cond_noise_scale=0.0, output_type='latent', **kw).frames
            print(f'base {time.time() - t2:.0f}s', flush=True)
            from diffusers import LTXLatentUpsamplePipeline
            up = LTXLatentUpsamplePipeline.from_pretrained('Lightricks/ltxv-spatial-upscaler-0.9.7', vae=pipe.vae,
                                                            torch_dtype=torch.bfloat16)
            lat = up(latents=lat, output_type='latent').frames
            del up; gc.collect()
            W2, H2 = a.w * 2, a.h * 2
            im2 = Image.open(a.img).convert('RGB')
            s2 = max(W2 / im2.width, H2 / im2.height)
            im2 = im2.resize((round(im2.width * s2), round(im2.height * s2)), Image.LANCZOS)
            x2, y2 = (im2.width - W2) // 2, (im2.height - H2) // 2
            cond2 = conds(W2, H2, im2.crop((x2, y2, x2 + W2, y2 + H2)))
            fr = pipe(conditions=cond2, width=W2, height=H2, latents=lat, denoise_strength=a.strength,
                      num_inference_steps=10, image_cond_noise_scale=0.025, output_type='pil', **kw).frames[0]
    export_to_video(fr, a.out, fps=24)
    print(f'{a.out}: {len(fr)} frames, gen {time.time() - t2:.0f}s, total {time.time() - t0:.0f}s')


if __name__ == '__main__':
    main()

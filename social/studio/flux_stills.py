#!/usr/bin/env python3
"""flux_stills: film-quality scene stills on our own CPU, 0 credits.

Bekir Dec 8: "this looks very bad and needs reworked make this a priotity film level content". The SDXL stills were the
weak link (flat daytime light, Jake's face pasted onto other people, ghost duplicates). FLUX.1-schnell is a far
stronger open model (Apache-2.0, commercial use OK): real lighting, composition and prompt following in 4 steps.

  ~/.venvs/jv/bin/python social/studio/flux_stills.py out.png --prompt "..." [--seed 1] [--w 768 --h 1344]

  transformer  FLUX.1-schnell GGUF Q5_K_S (city96), dequantized on the fly, bf16 compute (~8.5 GB RAM)
  text         T5-XXL bf16 (shared with ltx_i2v, freed after encoding) + CLIP-L
  vae          FLUX autoencoder (Apache-2.0 copy from ostris/Flex.1-alpha)
Jake: described in words (JAKE below, fixed every shot) -> identity pass in jake_face.py (SDXL IP-Adapter face, inpaint
only on his face) -> Real-ESRGAN x4.
"""
import argparse, gc, json, os, sys, time
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
C = os.path.expanduser('~/.cache/flux')
T5 = os.path.expanduser('~/.cache/ltx/t5')
JAKE = ('Jake, a 22-year-old Pixar-style 3D animated young man: messy dark-brown hair, big round red nose, '
        'light freckles, big expressive hazel eyes, thick dark eyebrows, slim build, no glasses')
STYLE = ('Pixar 3D animated feature film still, cinematic lighting, shallow depth of field, rich color grading, '
         'highly detailed, vertical 9:16 frame, no text, no logos, no brand names')
TCFG = dict(_class_name='FluxTransformer2DModel', patch_size=1, in_channels=64, out_channels=None, num_layers=19,
            num_single_layers=38, attention_head_dim=128, num_attention_heads=24, joint_attention_dim=4096,
            pooled_projection_dim=768, guidance_embeds=False, axes_dims_rope=[16, 56, 56])


def encode(prompt):
    from transformers import T5EncoderModel, T5TokenizerFast, CLIPTextModel, CLIPTokenizer
    tok = T5TokenizerFast.from_pretrained(T5)
    enc = T5EncoderModel.from_pretrained(T5, torch_dtype=torch.bfloat16, low_cpu_mem_usage=True).eval()
    t = tok(prompt, padding='max_length', max_length=256, truncation=True, return_tensors='pt')
    with torch.no_grad():
        pe = enc(t.input_ids)[0].to(torch.bfloat16)
    del enc; gc.collect()
    ct = CLIPTokenizer.from_pretrained(os.path.join(C, 'tokenizer'))
    ce = CLIPTextModel.from_pretrained(os.path.join(C, 'text_encoder'), torch_dtype=torch.bfloat16).eval()
    c = ct(prompt, padding='max_length', max_length=77, truncation=True, return_tensors='pt')
    with torch.no_grad():
        pooled = ce(c.input_ids).pooler_output.to(torch.bfloat16)
    del ce; gc.collect()
    return pe, pooled


def pipe(img2img=False):
    from diffusers import FluxPipeline, FluxImg2ImgPipeline, FluxTransformer2DModel, AutoencoderKL, FlowMatchEulerDiscreteScheduler, GGUFQuantizationConfig
    cdir = os.path.join(C, 'transformer'); os.makedirs(cdir, exist_ok=True)
    json.dump(TCFG, open(os.path.join(cdir, 'config.json'), 'w'))
    tr = FluxTransformer2DModel.from_single_file(os.path.join(C, 'flux1-schnell-Q5_K_S.gguf'), config=cdir,
                                                 quantization_config=GGUFQuantizationConfig(compute_dtype=torch.bfloat16),
                                                 torch_dtype=torch.bfloat16)
    vae = AutoencoderKL.from_pretrained(os.path.join(C, 'vae'), torch_dtype=torch.bfloat16)
    sch = FlowMatchEulerDiscreteScheduler(num_train_timesteps=1000, shift=1.0, use_dynamic_shifting=False)
    P = FluxImg2ImgPipeline if img2img else FluxPipeline
    p = P(scheduler=sch, vae=vae, transformer=tr, text_encoder=None, tokenizer=None,
                     text_encoder_2=None, tokenizer_2=None)
    p.vae.enable_tiling()
    return p


def batch(tsv, w, h, steps, seed):
    """many stills, one model load: encode every prompt with T5 first (then free it), load FLUX once.
    tsv rows: out<TAB>prompt<TAB>init-or-empty<TAB>strength. Saves ~2.5 min per still."""
    from PIL import Image
    rows = [l.rstrip('\n').split('\t') for l in open(tsv) if l.strip()]
    rows = [r + [''] * (4 - len(r)) for r in rows]
    rows = [r for r in rows if not os.path.exists(r[0])]
    if not rows:
        return
    t0 = time.time()
    embs = []
    from transformers import T5EncoderModel, T5TokenizerFast, CLIPTextModel, CLIPTokenizer
    tok = T5TokenizerFast.from_pretrained(T5)
    enc = T5EncoderModel.from_pretrained(T5, torch_dtype=torch.bfloat16, low_cpu_mem_usage=True).eval()
    ct = CLIPTokenizer.from_pretrained(os.path.join(C, 'tokenizer'))
    ce = CLIPTextModel.from_pretrained(os.path.join(C, 'text_encoder'), torch_dtype=torch.bfloat16).eval()
    for r in rows:
        full = f'{JAKE}. {r[1]}. {STYLE}'
        with torch.no_grad():
            pe = enc(tok(full, padding='max_length', max_length=256, truncation=True, return_tensors='pt').input_ids)[0]
            pooled = ce(ct(full, padding='max_length', max_length=77, truncation=True, return_tensors='pt').input_ids).pooler_output
        embs.append((pe.to(torch.bfloat16), pooled.to(torch.bfloat16)))
    del enc, ce; gc.collect()
    print(f'text x{len(rows)} {time.time() - t0:.0f}s', flush=True)
    pt, pi = None, None
    for (out, prompt, init, strength), (pe, pooled) in zip(rows, embs):
        kw = {}
        if init:
            if pi is None:
                pt = None; gc.collect(); pi = pipe(img2img=True)
            p = pi
            st = float(strength or 0.7)
            im0 = Image.open(init).convert('RGB')
            s_ = max(w / im0.width, h / im0.height)
            im0 = im0.resize((round(im0.width * s_), round(im0.height * s_)), Image.LANCZOS)
            x_, y_ = (im0.width - w) // 2, (im0.height - h) // 2
            kw = dict(image=im0.crop((x_, y_, x_ + w, y_ + h)), strength=st)
            n = max(steps, int(round(steps / st)))
        else:
            if pt is None:
                pi = None; gc.collect(); pt = pipe()
            p = pt; n = steps
        with torch.no_grad():
            im = p(prompt_embeds=pe, pooled_prompt_embeds=pooled, width=w, height=h, num_inference_steps=n,
                   guidance_scale=0.0, generator=torch.Generator().manual_seed(seed), max_sequence_length=256, **kw).images[0]
        im.save(out)
        print(f'{out} {time.time() - t0:.0f}s', flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out', nargs='?'); ap.add_argument('--prompt')
    ap.add_argument('--batch', help='tsv: out, prompt, init, strength (one model load for all)')
    ap.add_argument('--jake', type=int, default=1, help='prepend the fixed Jake description')
    ap.add_argument('--w', type=int, default=768); ap.add_argument('--h', type=int, default=1344)
    ap.add_argument('--steps', type=int, default=4); ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--n', type=int, default=1)
    ap.add_argument('--init', help='start from this still (img2img): keeps a paid still\'s look/lighting/Jake, new scene')
    ap.add_argument('--strength', type=float, default=0.7)
    ap.add_argument('--init-crop', default='', help='x0,y0,x1,y1 (fractions): crop the init still first = a close-up '
                    'of the paid still (img2img keeps composition, so "close-up" in words alone does nothing)')
    ap.add_argument('--many', default='', help='"out1.png:0.7:1,out2.png:0.8:2" = several img2img candidates, one model load')
    a = ap.parse_args()
    torch.set_num_threads(os.cpu_count() or 4)
    if a.batch:
        return batch(a.batch, a.w, a.h, a.steps, a.seed)
    t0 = time.time()
    full = (f'{JAKE}. ' if a.jake else '') + f'{a.prompt}. {STYLE}'
    pe, pooled = encode(full)
    print(f'text {time.time() - t0:.0f}s', flush=True)
    p = pipe(img2img=bool(a.init))
    kw = {}
    if a.init:
        from PIL import Image
        im0 = Image.open(a.init).convert('RGB')
        if a.init_crop:
            x0, y0, x1, y1 = [float(v) for v in a.init_crop.split(',')]
            im0 = im0.crop((int(x0 * im0.width), int(y0 * im0.height), int(x1 * im0.width), int(y1 * im0.height)))
        s_ = max(a.w / im0.width, a.h / im0.height)
        im0 = im0.resize((round(im0.width * s_), round(im0.height * s_)), Image.LANCZOS)
        x_, y_ = (im0.width - a.w) // 2, (im0.height - a.h) // 2
        kw = dict(image=im0.crop((x_, y_, x_ + a.w, y_ + a.h)), strength=a.strength)
    print(f'load {time.time() - t0:.0f}s', flush=True)
    if a.many:
        for item in a.many.split(','):
            o, st, sd = item.split(':')
            if os.path.exists(o):
                continue
            kw2 = dict(kw); n = a.steps
            if a.init:
                kw2['strength'] = float(st); n = max(a.steps, int(round(a.steps / float(st))))
            with torch.no_grad():
                im = p(prompt_embeds=pe, pooled_prompt_embeds=pooled, width=a.w, height=a.h, num_inference_steps=n,
                       guidance_scale=0.0, generator=torch.Generator().manual_seed(int(sd)), max_sequence_length=256,
                       **kw2).images[0]
            im.save(o); print(f'{o} {time.time() - t0:.0f}s', flush=True)
        return
    for k in range(a.n):
        g = torch.Generator().manual_seed(a.seed + k)
        with torch.no_grad():
            im = p(prompt_embeds=pe, pooled_prompt_embeds=pooled, width=a.w, height=a.h,
                   num_inference_steps=a.steps if not a.init else max(a.steps, int(round(a.steps / a.strength))),
                   guidance_scale=0.0, generator=g, max_sequence_length=256, **kw).images[0]
        o = a.out if a.n == 1 else a.out.replace('.png', f'-{k}.png')
        im.save(o)
        print(f'{o} {time.time() - t0:.0f}s', flush=True)


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""stills: our own scene-still generator, 0 credits (Bekir Dec 8: "use no money or outside credits build out the code urself").

  ~/.venvs/jv/bin/python social/studio/stills.py out.png --prompt "Jake in a subway car..." [--ref a.jpg,b.jpg] [--seed 3]

  model     SDXL 1.0 base (open weights, CreativeML OpenRAIL++-M: commercial use allowed)
  speed     LCM-LoRA -> 8 steps instead of 30-50 (CPU, bf16)
  identity  IP-Adapter Plus (ViT-H) fed with Jake's existing stills, so the same Pixar-style character shows up
  output    768x1344 (SDXL's native 9:16 bucket), then polish.py's Real-ESRGAN x4 -> 1080x1920+ for animation

Weights in ~/.cache/sdxl (see setup at the bottom of VIDEO-PLAYBOOK.md section 6).
"""
import argparse, glob, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import torch

C = os.path.expanduser('~/.cache/sdxl')
JAKE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'vid', 'lib', 'jake')
STYLE = ('Pixar-style 3D animated film still, Disney Pixar character design, soft cinematic lighting, '
         'high detail, vertical composition')
NEG = ('photo, photorealistic, text, letters, watermark, logo, signature, deformed, extra fingers, extra limbs, '
       'blurry, lowres, jpeg artifacts, ugly, duplicate face')


FACES = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'vid', 'lib', 'jake-face')
FACE_PICK = ['00-', '01-', '02-', '04-', '05-', '08-', '11-', '13-', '16-']   # awake, front-ish Jake faces


def load(ip=True, face=True):
    from diffusers import StableDiffusionXLPipeline, LCMScheduler
    p = StableDiffusionXLPipeline.from_single_file(os.path.join(C, 'sd_xl_base_1.0.safetensors'), torch_dtype=torch.bfloat16)
    p.scheduler = LCMScheduler.from_config(p.scheduler.config)
    p.load_lora_weights(os.path.join(C, 'lcm-lora-sdxl.safetensors'))
    p.fuse_lora()
    if ip:
        w = ['ip-adapter-plus_sdxl_vit-h.safetensors'] + (['ip-adapter-plus-face_sdxl_vit-h.safetensors'] if face else [])
        p.load_ip_adapter(os.path.join(C, 'ip'), subfolder=['sdxl_models'] * len(w), weight_name=w,
                          image_encoder_folder='models/image_encoder', torch_dtype=torch.bfloat16)
    p.vae.enable_tiling()
    return p


def sr_x4(im):
    """Real-ESRGAN animevideov3 x4 (polish.py's net)"""
    import numpy as np
    from PIL import Image
    from polish import load_sr
    if not hasattr(sr_x4, 'm'):
        sr_x4.m = load_sr('anime')
    x = torch.from_numpy(np.asarray(im, dtype=np.float32) / 255).permute(2, 0, 1)[None]
    with torch.no_grad(), torch.autocast('cpu', dtype=torch.bfloat16):
        y = sr_x4.m(x)
    return Image.fromarray((y.float().clamp(0, 1)[0].permute(1, 2, 0).numpy() * 255).astype('uint8'))


def hires_only(path, prompt, strength, steps, cfg, seed):
    """'hires fix' in its own process (with the IP-Adapter loaded, the 1.25x pass ran past 15 GB): Real-ESRGAN x4,
    resize to 960x1680, SDXL img2img at low strength redraws fine detail. Text encoders are freed after encoding."""
    import gc
    from PIL import Image
    from diffusers import StableDiffusionXLImg2ImgPipeline, LCMScheduler
    p = StableDiffusionXLImg2ImgPipeline.from_single_file(os.path.join(C, 'sd_xl_base_1.0.safetensors'), torch_dtype=torch.bfloat16)
    p.scheduler = LCMScheduler.from_config(p.scheduler.config)
    p.load_lora_weights(os.path.join(C, 'lcm-lora-sdxl.safetensors')); p.fuse_lora()
    p.vae.enable_tiling()
    with torch.no_grad():
        pe, npe, ppe, nppe = p.encode_prompt(f'{prompt}. {STYLE}', negative_prompt=NEG, do_classifier_free_guidance=cfg > 1)
    p.text_encoder = p.text_encoder_2 = None; gc.collect()
    big = sr_x4(Image.open(path).convert('RGB')).resize((960, 1680), Image.LANCZOS)
    g = torch.Generator().manual_seed(seed)
    with torch.no_grad():
        im = p(prompt_embeds=pe, negative_prompt_embeds=npe, pooled_prompt_embeds=ppe, negative_pooled_prompt_embeds=nppe,
               image=big, strength=strength, num_inference_steps=max(steps, int(round(3 / strength))), guidance_scale=cfg,
               generator=g).images[0]
    im.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out'); ap.add_argument('--prompt', required=True)
    ap.add_argument('--ref', default='', help='comma list of Jake reference images (default: lib/jake/*.jpg)')
    ap.add_argument('--ip', type=float, default=0.45, help='how strongly to copy the reference scenes/style')
    ap.add_argument('--face', type=float, default=0.6, help='how strongly to copy Jake\'s face (lib/jake-face)')
    ap.add_argument('--steps', type=int, default=8); ap.add_argument('--cfg', type=float, default=1.5)
    ap.add_argument('--w', type=int, default=768); ap.add_argument('--h', type=int, default=1344)
    ap.add_argument('--seed', type=int, default=3); ap.add_argument('--n', type=int, default=1)
    ap.add_argument('--hires', type=float, default=0.0, help='hires pass (off: measured worse than SR alone, TOPIQ 0.488 vs 0.533)')
    ap.add_argument('--sr', type=int, default=1, help='Real-ESRGAN x4 then area-down to 1536x2688 (TOPIQ 0.42 -> 0.53)')
    ap.add_argument('--hires-only', type=float, default=0)
    a = ap.parse_args()
    torch.set_num_threads(os.cpu_count() or 4)
    if a.hires_only:
        return hires_only(a.out, a.prompt, a.hires_only, a.steps, a.cfg, a.seed)
    from PIL import Image
    t0 = time.time()
    refs = [r for r in a.ref.split(',') if r] or sorted(glob.glob(os.path.join(JAKE, '*.jpg')))[:4]
    use_ip = a.ip > 0 and refs
    faces = [f for f in sorted(glob.glob(os.path.join(FACES, '*.jpg'))) if os.path.basename(f)[:3] in FACE_PICK]
    use_face = bool(use_ip) and a.face > 0 and bool(faces)
    p = load(ip=bool(use_ip), face=use_face)
    kw = {}
    if use_ip:
        imgs = [[Image.open(r).convert('RGB') for r in refs]]
        if use_face:
            p.set_ip_adapter_scale([a.ip, a.face]); imgs.append([Image.open(f).convert('RGB') for f in faces])
        else:
            p.set_ip_adapter_scale(a.ip)
        kw['ip_adapter_image'] = imgs
    print(f'load {time.time() - t0:.0f}s, refs {len(refs) if use_ip else 0}', flush=True)
    outs = []
    for k in range(a.n):
        g = torch.Generator().manual_seed(a.seed + k)
        with torch.no_grad():
            im = p(prompt=f'{a.prompt}. {STYLE}', negative_prompt=NEG, width=a.w, height=a.h,
                   num_inference_steps=a.steps, guidance_scale=a.cfg, generator=g, **kw).images[0]
        o = a.out if a.n == 1 else a.out.replace('.png', f'-{k}.png')
        if a.sr:
            from PIL import Image as _I
            im = sr_x4(im).resize((1536, 2688), _I.LANCZOS)
        im.save(o)
        outs.append(o)
        print(f'{o} {time.time() - t0:.0f}s', flush=True)
    return outs


if __name__ == '__main__':
    # each heavy stage runs in its own process so memory is fully given back between them (15 GB box):
    # 1) base images with IP-Adapter, 2) hires pass per image
    import subprocess
    argv = sys.argv[1:]
    if '--hires-only' in argv or '--base' in argv:
        if '--base' in argv:
            argv.remove('--base'); sys.argv = [sys.argv[0]] + argv
        main()
    else:
        r = subprocess.run([sys.executable, os.path.abspath(__file__), '--base'] + argv, check=True)
        ns = argparse.ArgumentParser(add_help=False)
        ns.add_argument('out'); ns.add_argument('--prompt'); ns.add_argument('--n', type=int, default=1)
        ns.add_argument('--hires', type=float, default=0.0); ns.add_argument('--seed', type=int, default=3)
        ns.add_argument('--steps', type=int, default=8); ns.add_argument('--cfg', type=float, default=1.5)
        a, _ = ns.parse_known_args(argv)
        if a.hires > 0:
            for k in range(a.n):
                o = a.out if a.n == 1 else a.out.replace('.png', f'-{k}.png')
                subprocess.run([sys.executable, os.path.abspath(__file__), o, '--prompt', a.prompt, '--hires-only', str(a.hires),
                                '--steps', str(a.steps), '--cfg', str(a.cfg), '--seed', str(a.seed + k)], check=True)
                print(f'{o} hires done', flush=True)

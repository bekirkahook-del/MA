#!/usr/bin/env python3
"""jake_face: keep Jake looking like Jake in every still, and only Jake.

  ~/.venvs/jv/bin/python social/studio/jake_face.py in.png out.png [--strength 0.45] [--check-only]

1. find every face (InsightFace detector from the LivePortrait stack)
2. score each face against Jake's reference faces (lib/jake-face) with the CLIP ViT-H image encoder -> id score
3. the best-matching face = Jake. Redraw ONLY that face region with SDXL inpainting + IP-Adapter Plus-Face (his refs),
   so his look is locked while the rest of the film-quality frame is untouched. Other people are never touched
   (fixes "the banker has Jake's face").
4. report: jake id before/after, and 'dupes' = other faces that also look like Jake (ghost/duplicate check)
"""
import argparse, glob, json, os, sys
import numpy as np
import cv2
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'talk'))
sys.path.insert(0, os.environ.get('JOYVASA', os.path.expanduser('~/.cache/talk/JoyVASA')))
FACES = os.path.join(HERE, '..', 'vid', 'lib', 'jake-face')
# Canonical Jake = the 8 paid NYC stills (analyst Jake). Dec 10: a mixed ref set let off-model Jakes pass
# (s12 0.81, s14 0.78 vs 0.96+ for shots cut from owned stills); Bekir: "u use two different jakes".
PICK = ['00-', '01-', '02-', '03-', '04-', '05-', '06-', '07-']
SD = os.path.expanduser('~/.cache/sdxl')


def detector():
    from src.utils.face_analysis_diy import FaceAnalysisDIY
    from src.config.crop_config import CropConfig
    fa = FaceAnalysisDIY(name='buffalo_l', root=CropConfig().insightface_root, providers=['CPUExecutionProvider'])
    fa.prepare(ctx_id=-1, det_size=(512, 512), det_thresh=0.3)
    return fa


def clip_embedder():
    from transformers import CLIPVisionModelWithProjection, CLIPImageProcessor
    m = CLIPVisionModelWithProjection.from_pretrained(os.path.join(SD, 'ip/models/image_encoder'), torch_dtype=torch.float32).eval()
    pr = CLIPImageProcessor()
    def emb(imgs_rgb):
        with torch.no_grad():
            e = m(**pr(images=imgs_rgb, return_tensors='pt')).image_embeds
        return torch.nn.functional.normalize(e, dim=-1).numpy()
    return emb


def crop_face(rgb, bbox, k=0.9):
    x0, y0, x1, y1 = bbox; w = x1 - x0; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; r = w * k
    X0, Y0, X1, Y1 = int(max(0, cx - r)), int(max(0, cy - r)), int(min(rgb.shape[1], cx + r)), int(min(rgb.shape[0], cy + r))
    return rgb[Y0:Y1, X0:X1], (X0, Y0, X1, Y1)


def analyze(rgb, fa, emb, ref):
    faces = fa.get(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), flag_do_landmark_2d_106=False, direction='large-small')
    out = []
    for f in faces:
        if f.bbox[2] - f.bbox[0] < 40:
            continue
        c, box = crop_face(rgb, f.bbox)
        s = float((emb([c]) @ ref.T).max())
        out.append(dict(bbox=[float(v) for v in f.bbox], box=box, id=round(s, 3)))
    out.sort(key=lambda d: -d['id'])
    return out


def match_light(new, old, m):
    """keep the scene's lighting: shift the redrawn face's LAB mean/std to the original face's (a blue laptop glow
    stays blue). First redraw came out warm-pink under a blue light."""
    w = (m > 0.5)
    if w.sum() < 50:
        return new
    a = cv2.cvtColor(np.clip(new, 0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
    b = cv2.cvtColor(np.clip(old, 0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
    for c in range(3):
        ma, sa = a[..., c][w].mean(), a[..., c][w].std() + 1e-3
        mb, sb = b[..., c][w].mean(), b[..., c][w].std() + 1e-3
        k = 1.0                                   # shift only (Dec 10: rescaling contrast drew dark rings in backlight)
        a[..., c] = (a[..., c] - ma) * k + mb
    return cv2.cvtColor(np.clip(a, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB).astype(np.float32)


def redraw_face(rgb, box, strength, prompt):
    from PIL import Image
    from diffusers import StableDiffusionXLInpaintPipeline, LCMScheduler
    p = StableDiffusionXLInpaintPipeline.from_single_file(os.path.join(SD, 'sd_xl_base_1.0.safetensors'), torch_dtype=torch.bfloat16)
    p.scheduler = LCMScheduler.from_config(p.scheduler.config)
    p.load_lora_weights(os.path.join(SD, 'lcm-lora-sdxl.safetensors')); p.fuse_lora()
    p.load_ip_adapter(os.path.join(SD, 'ip'), subfolder='sdxl_models', weight_name='ip-adapter-plus-face_sdxl_vit-h.safetensors',
                      image_encoder_folder='models/image_encoder', torch_dtype=torch.bfloat16)
    p.set_ip_adapter_scale(0.75)
    refs = [Image.open(f).convert('RGB') for f in sorted(glob.glob(os.path.join(FACES, '*.jpg'))) if os.path.basename(f)[:3] in PICK]
    X0, Y0, X1, Y1 = box
    # work on a square region 1.6x the face crop, at 1024 px, then paste back with a feathered oval mask
    cx, cy, r = (X0 + X1) / 2, (Y0 + Y1) / 2, max(X1 - X0, Y1 - Y0) * 0.8
    R0, R1 = int(max(0, cx - r)), int(min(rgb.shape[1], cx + r)); C0, C1 = int(max(0, cy - r)), int(min(rgb.shape[0], cy + r))
    reg = rgb[C0:C1, R0:R1]
    S = 1024
    regS = cv2.resize(reg, (S, S), interpolation=cv2.INTER_CUBIC)
    m = np.zeros((S, S), np.float32)
    fx0, fy0 = (X0 - R0) / reg.shape[1] * S, (Y0 - C0) / reg.shape[0] * S
    fx1, fy1 = (X1 - R0) / reg.shape[1] * S, (Y1 - C0) / reg.shape[0] * S
    cv2.ellipse(m, (int((fx0 + fx1) / 2), int((fy0 + fy1) / 2)), (int((fx1 - fx0) * 0.42), int((fy1 - fy0) * 0.5)), 0, 0, 360, 1.0, -1)
    m = cv2.GaussianBlur(m, (0, 0), 18)
    g = torch.Generator().manual_seed(5)
    with torch.no_grad():
        out = p(prompt=prompt, negative_prompt='glasses, deformed, blurry, extra eyes, photo', image=Image.fromarray(regS),
                mask_image=Image.fromarray((m * 255).astype(np.uint8)), ip_adapter_image=[refs], strength=strength,
                num_inference_steps=int(round(4 / strength)), guidance_scale=1.5, generator=g, width=S, height=S).images[0]
    o = cv2.resize(np.asarray(out), (reg.shape[1], reg.shape[0]), interpolation=cv2.INTER_AREA).astype(np.float32)
    mm = cv2.resize(m, (reg.shape[1], reg.shape[0]))[..., None]
    o = match_light(o, reg.astype(np.float32), mm[..., 0])
    res = rgb.copy().astype(np.float32)
    res[C0:C1, R0:R1] = reg * (1 - mm) + o * mm
    return np.clip(res, 0, 255).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('inp'); ap.add_argument('out', nargs='?')
    ap.add_argument('--strength', type=float, default=0.45)
    ap.add_argument('--check-only', action='store_true')
    ap.add_argument('--prompt', default='Pixar 3D animated young man Jake, messy chestnut-brown hair, big round rosy nose, freckles, no glasses')
    a = ap.parse_args()
    torch.set_num_threads(os.cpu_count() or 4)
    from PIL import Image
    rgb = np.asarray(Image.open(a.inp).convert('RGB'))
    fa, emb = detector(), clip_embedder()
    ref = emb([np.asarray(Image.open(f).convert('RGB')) for f in sorted(glob.glob(os.path.join(FACES, '*.jpg')))
               if os.path.basename(f)[:3] in PICK])
    faces = analyze(rgb, fa, emb, ref)
    rep = dict(faces=len(faces), jake_id_before=faces[0]['id'] if faces else None,
               dupes=[f['id'] for f in faces[1:] if f['id'] > 0.80])
    if faces and not a.check_only:
        new = redraw_face(rgb, faces[0]['box'], a.strength, a.prompt)
        f2 = analyze(new, fa, emb, ref)
        rep['jake_id_after'] = f2[0]['id'] if f2 else None
        Image.fromarray(new).save(a.out or a.inp)
    print(json.dumps(rep))


if __name__ == '__main__':
    main()

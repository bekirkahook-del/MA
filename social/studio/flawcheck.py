#!/usr/bin/env python3
"""flawcheck: find (and fix) the flaws Bekir keeps catching, before he sees them.

  ~/.venvs/jv/bin/python social/studio/flawcheck.py in.png [out.png] [--fix]

  text    Florence-2-large OCR (MIT licence, open weights). FLUX paints fake signage ("Diet", "BUSTER", "FAR");
          tesseract cannot read it, Florence-2 can. With --fix every text box is inpainted away (SDXL inpaint,
          "plain surface, no letters"), then re-checked.
  style   every face is checked with CLIP ViT-L/14: Pixar 3D character vs photo of a real person. FLUX img2img
          turned the subway crowd photoreal next to a cartoon Jake (Dec 10 "quality is terrible"). Not fixable
          here -> the candidate is rejected.
  caption Florence-2 detailed caption, saved for the review sheet (does it describe the scene we asked for?)
Prints JSON: {"text": [...], "real_faces": n, "faces": n, "caption": "...", "fixed": bool}
"""
import argparse, json, os, sys
import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SD = os.path.expanduser('~/.cache/sdxl')


def florence():
    from transformers import AutoProcessor, Florence2ForConditionalGeneration
    m = Florence2ForConditionalGeneration.from_pretrained('florence-community/Florence-2-large', torch_dtype=torch.float32).eval()
    return m, AutoProcessor.from_pretrained('florence-community/Florence-2-large')


def run(fl, im, task):
    m, p = fl
    inp = p(text=task, images=im, return_tensors='pt')
    with torch.no_grad():
        g = m.generate(**inp, max_new_tokens=256, num_beams=3)
    return p.post_process_generation(p.batch_decode(g, skip_special_tokens=False)[0], task=task, image_size=im.size)[task]


def text_boxes(fl, im):
    r = run(fl, im, '<OCR_WITH_REGION>')
    out = []
    for lab, q in zip(r['labels'], r['quad_boxes']):
        s = ''.join(ch for ch in lab if ch.isalnum())
        if len(s) >= 2 and any(ch.isalpha() for ch in s):
            xs, ys = q[0::2], q[1::2]
            out.append(dict(text=lab, box=[min(xs), min(ys), max(xs), max(ys)]))
    return out


def inpaint_text(im, boxes):
    from PIL import Image, ImageDraw, ImageFilter
    from diffusers import StableDiffusionXLInpaintPipeline
    W, H = im.size
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    for b in boxes:
        x0, y0, x1, y1 = b['box']; px, py = (x1 - x0) * 0.25 + 6, (y1 - y0) * 0.35 + 6
        d.rectangle((x0 - px, y0 - py, x1 + px, y1 + py), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(6))
    p = StableDiffusionXLInpaintPipeline.from_single_file(os.path.join(SD, 'sd_xl_base_1.0.safetensors'), torch_dtype=torch.bfloat16)
    p.vae.enable_tiling()
    S = (768, 1344) if H > W else (1344, 768)
    out = p(prompt='plain blank surface, same colors and lighting as the surroundings, no letters, Pixar 3D film still',
            negative_prompt='text, letters, words, numbers, logo, sign, watermark', image=im.resize(S), mask_image=m.resize(S),
            strength=0.99, num_inference_steps=25, guidance_scale=6.0, generator=torch.Generator().manual_seed(1),
            width=S[0], height=S[1]).images[0].resize((W, H), Image.LANCZOS)
    return Image.composite(out, im, m)


def face_styles(im):
    import cv2
    import jake_face as JF
    from pyiqa.archs import clip_api
    rgb = np.asarray(im)
    fa = JF.detector()
    faces = [f for f in fa.get(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), flag_do_landmark_2d_106=False, direction='large-small')
             if f.bbox[2] - f.bbox[0] >= 28]
    cm, pre = clip_api.load('ViT-L/14', device='cpu'); cm.eval()
    with torch.no_grad():
        tt = torch.nn.functional.normalize(cm.encode_text(clip_api.tokenize(
            ['a 3D animated Pixar cartoon character face', 'a photograph of a real human face'])).float(), dim=-1)
    from PIL import Image
    real = 0
    for f in faces:
        c, _ = JF.crop_face(rgb, f.bbox, 0.8)
        with torch.no_grad():
            e = torch.nn.functional.normalize(cm.encode_image(pre(Image.fromarray(c))[None]).float(), dim=-1)
        if float(torch.softmax(100 * (e @ tt.T), -1)[0, 1]) > 0.6:
            real += 1
    return len(faces), real


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('inp'); ap.add_argument('out', nargs='?'); ap.add_argument('--fix', action='store_true')
    a = ap.parse_args()
    torch.set_num_threads(os.cpu_count() or 4)
    from PIL import Image
    im = Image.open(a.inp).convert('RGB')
    fl = florence()
    boxes = text_boxes(fl, im)
    cap = run(fl, im, '<MORE_DETAILED_CAPTION>')
    fixed = False
    if boxes and a.fix:
        del fl
        im = inpaint_text(im, boxes); fixed = True
        fl = florence()
        boxes = text_boxes(fl, im)
    n, real = face_styles(im)
    if a.out:
        im.save(a.out)
    print(json.dumps(dict(text=[b['text'] for b in boxes], faces=n, real_faces=real, caption=cap[:400], fixed=fixed)))


if __name__ == '__main__':
    main()

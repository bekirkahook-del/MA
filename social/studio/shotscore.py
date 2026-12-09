#!/usr/bin/env python3
"""shotscore: rank candidate stills or animated takes so the worst never reach Bekir.

  ~/.venvs/jv/bin/python social/studio/shotscore.py --prompt "scene text" a.png b.png ...      (stills)
  ~/.venvs/jv/bin/python social/studio/shotscore.py --prompt "scene text" --video a.mp4 b.mp4  (takes)

Per candidate (all standard, open models, CPU):
  aes     LAION aesthetic (pyiqa laion_aes, 1-10). Matched Bekir's eye on Dec 9; MUSIQ/TOPIQ did not.
  clip    CLIP ViT-L/14 image-text match to the scene prompt (did it draw the scene we asked for?)
  text    CLIP zero-shot "has written words/letters" on 4 tiles, max prob (FLUX loves fake signage)
  jake    best face match to Jake's reference faces (jake_face.py); videos: the MIN over 3 frames, so
          a take where his face drifts loses
  dupes   other faces that also look like Jake (ghost/duplicate)
  warp    (videos) flicker/morph error from vjudge
score = aes + 12*clip - 3*text + 6*(jake-0.8) - 2*dupes - 0.3*warp   (prints JSON, best first)
"""
import argparse, glob, json, os, sys
import numpy as np
import cv2
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def frames(path, n=3):
    cap = cv2.VideoCapture(path); fr = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        fr.append(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
    idx = np.linspace(0, min(len(fr), 31) - 1, n).astype(int)     # the part the edit uses (first 1.3 s)
    return [fr[i] for i in idx], fr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('files', nargs='+'); ap.add_argument('--prompt', required=True)
    ap.add_argument('--video', action='store_true')
    a = ap.parse_args()
    torch.set_num_threads(os.cpu_count() or 4)
    import pyiqa
    from pyiqa.archs import clip_api
    from PIL import Image
    aes = pyiqa.create_metric('laion_aes', device='cpu')
    cm, pre = clip_api.load('ViT-L/14', device='cpu')
    cm.eval()
    with torch.no_grad():
        tt = cm.encode_text(clip_api.tokenize([a.prompt[:300], 'a picture with written words, letters, a sign with text',
                                               'a picture with no text at all'], truncate=True)).float()
    tt = torch.nn.functional.normalize(tt, dim=-1)
    import jake_face as JF
    fa, emb = JF.detector(), JF.clip_embedder()
    ref = emb([np.asarray(Image.open(f).convert('RGB')) for f in sorted(glob.glob(os.path.join(JF.FACES, '*.jpg')))
               if os.path.basename(f)[:3] in JF.PICK])
    vj = None
    if a.video:
        import vjudge as vj
    rows = []
    for f in a.files:
        ims = frames(f)[0] if a.video else [np.asarray(Image.open(f).convert('RGB'))]
        A, Cl, T, J, D = [], [], [], [], []
        for im in ims:
            x = torch.from_numpy(im).permute(2, 0, 1)[None].float() / 255
            with torch.no_grad():
                A.append(float(aes(x)))
                pil = Image.fromarray(im)
                e = torch.nn.functional.normalize(cm.encode_image(pre(pil)[None]).float(), dim=-1)
                Cl.append(float(e @ tt[0]))
                h, w = im.shape[:2]
                tiles = [im[:h // 2, :w // 2], im[:h // 2, w // 2:], im[h // 2:, :w // 2], im[h // 2:, w // 2:]]
                tp = []
                for t in tiles:
                    et = torch.nn.functional.normalize(cm.encode_image(pre(Image.fromarray(t))[None]).float(), dim=-1)
                    p = torch.softmax(100 * (et @ tt[1:].T), dim=-1)[0, 0]
                    tp.append(float(p))
                T.append(max(tp))
            faces = JF.analyze(im, fa, emb, ref)
            J.append(faces[0]['id'] if faces else 0.0)
            D.append(len([g for g in faces[1:] if g['id'] > 0.80]))
        r = dict(file=os.path.basename(f), aes=round(np.mean(A), 3), clip=round(np.mean(Cl), 3), text=round(max(T), 2),
                 jake=round(min(J), 3), dupes=int(max(D)))
        if a.video:
            fr, allf = frames(f)
            r['warp'] = vj.motion(allf[:33], 24)['warp_err']
        r['score'] = round(r['aes'] + 12 * r['clip'] - 3 * r['text'] + 6 * (r['jake'] - 0.8) - 2 * r['dupes']
                           - 0.3 * r.get('warp', 0), 3)
        rows.append(r)
        print(json.dumps(r), flush=True)
    rows.sort(key=lambda r: -r['score'])
    print('BEST ' + json.dumps(rows[0]))


if __name__ == '__main__':
    main()

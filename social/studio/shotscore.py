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
  same    (--still) is it the SAME face as in the shot's own still? Every face is cropped alike and made equally soft
          first, so size and blur do not count. Dec 25, 2026: `jake` gave a stranger 0.746 and true Jake 0.700 at
          544x960, and the still itself only 0.769; `same` reads strangers 0.85-0.87, true Jake 0.90-0.97.
  keeps   (--still) and does that face last to the end? A turned head is fine, a swapped one is not (see same_face)
  dupes   other faces that also look like Jake (ghost/duplicate)
  warp    (videos) flicker/morph error from vjudge; own = how much things really move (read warp next to it)
  eyes    (videos) worst share of green/blue iris pixels over sampled frames (eyefix.offcolor); Jake's are amber
  blob    (videos) biggest featureless object that swallows detail mid-take (Dec 10, s13 copier: a sheet of paper
          grew to a quarter of the frame and parked over the copier; warp read 3.2 and passed). Share of the frame
          that was textured in frame 0 and is now flat AND a different colour. Clean shots 0.00-0.05, that one 0.107.
score = aes + 12*clip - 3*text + 6*(jake-0.8) - 2*dupes - 0.3*max(0, warp-own) - 20*max(0, blob-0.05)   (JSON, best first)
        with --still, 6*(same-0.89) takes the place of 6*(jake-0.8). Only warp ABOVE the real motion costs points:
        over 25 library shots clean movement leaves about as much warp as there is motion, so a flat fee on warp
        always picked the take that moved least.
"""
import argparse, glob, json, os, sys
import numpy as np
import cv2
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def frames(path, n=3, use=0):
    """n frames spread over the clip, and all of them. `use`: read only the first `use` frames (the part the cut keeps)."""
    cap = cv2.VideoCapture(path); fr = []
    while not use or len(fr) < use:
        ok, f = cap.read()
        if not ok:
            break
        fr.append(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
    idx = np.linspace(0, len(fr) - 1, n).astype(int)     # whole take (shots now run 2-4 s)
    return [fr[i] for i in idx], fr


def blob(allf, W=135, H=240):
    """Largest connected region that had texture in frame 0 and is flat + recoloured later (a morph blob)."""
    def tex(f):
        f = cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA)
        g = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY).astype(np.float32)
        m = cv2.blur(g, (7, 7))
        return np.sqrt(np.maximum(cv2.blur(g * g, (7, 7)) - m * m, 0)), cv2.cvtColor(f, cv2.COLOR_RGB2LAB).astype(np.float32)
    sd0, lab0 = tex(allf[0]); tex0 = sd0 > 6; best = 0.0
    for f in allf[1:]:
        sd, lab = tex(f)
        lost = (tex0 & (sd < 3) & (np.linalg.norm(lab - lab0, axis=2) > 18)).astype(np.uint8)
        lost = cv2.morphologyEx(lost, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        n, _, st, _ = cv2.connectedComponentsWithStats(lost)
        if n > 1:
            best = max(best, st[1:, cv2.CC_STAT_AREA].max() / lost.size)
    return round(float(best), 3)


def soft_faces(rgb, fa, k=0.9, small=96):
    """Every face with its hair and ears, biggest first, squeezed to `small` px and back up: all end up equally soft.
    Crop 0.9 measured Dec 25 on whole takes: strangers 0.84-0.85, Jake 0.89-0.93 (0.6 let them overlap)."""
    out = []
    for f in sorted(fa.get(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), flag_do_landmark_2d_106=False, direction='large-small'),
                    key=lambda f: f.bbox[0] - f.bbox[2]):
        x0, y0, x1, y1 = f.bbox
        cx, cy, r = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) * k
        c = rgb[int(max(0, cy - r)):int(cy + r), int(max(0, cx - r)):int(cx + r)]
        if min(c.shape[:2]) >= 24:
            out.append(cv2.resize(cv2.resize(c, (small, small), interpolation=cv2.INTER_AREA), (224, 224),
                                  interpolation=cv2.INTER_CUBIC))
    return out


def same_face(allf, still, fa, emb):
    """Does the still's main face stay itself? -> (same, keeps), 0-1 each; None when the still or the take has no face.

    same   likeness to the still in frames 3-9. A few-step model that turns someone into a stranger does it at once,
           before the pose has changed; later a mere turn of the head scores like a stranger (Dec 26: a clean two-person
           take fell from 0.98 to 0.78 as Jake turned to profile). Strangers 0.85-0.87, true takes 0.90-0.97.
    keeps  worst later frame against the closest face seen so far in the take. A turn builds up in steps and stays high
           (0.91+); a swap halfway is a jump.
    In every frame the closest face counts, so a second person in the shot is no problem."""
    ref = soft_faces(still, fa)[:1]
    if not ref:
        return None
    seen = [np.asarray(emb(ref))[0]]

    def near(i, known):
        faces = soft_faces(allf[i], fa)
        if not faces:
            return None, None
        e = np.asarray(emb(faces)); like = (e @ np.stack(known).T).max(1); j = int(like.argmax())
        return float(like[j]), e[j]
    early = [x for x in (near(i, seen[:1])[0] for i in range(3, min(10, len(allf)), 2)) if x is not None]
    if not early:
        return None
    keeps = 1.0
    for i in range(4, len(allf), 4):
        like, e = near(i, seen)
        if like is not None:
            keeps = min(keeps, like); seen.append(e)
    return round(float(np.mean(early)), 3), round(keeps, 3)


def wardrobe_drift(ims, fa, emb, ref, JF):
    """Did his clothes change during the take? (Dec 10, walk shot: navy suit trousers turned into light-blue jeans.)
    Region under Jake's face (2x face width, 4x face height), mean Lab colour per frame, max delta-E vs frame 0."""
    cols = []
    for im in ims:
        faces = JF.analyze(im, fa, emb, ref)
        if not faces:
            continue
        x0, y0, x1, y1 = faces[0]['bbox']; fw, fh = x1 - x0, y1 - y0; cx = (x0 + x1) / 2
        X0, X1 = int(max(0, cx - 0.7 * fw)), int(min(im.shape[1], cx + 0.7 * fw))
        regs = []
        for a_, b_ in ((0.3, 2.5), (2.5, 6.0)):              # torso, legs (the jeans were on the legs)
            Y0, Y1 = int(min(im.shape[0] - 2, y1 + a_ * fh)), int(min(im.shape[0], y1 + b_ * fh))
            if Y1 - Y0 < 10 or X1 - X0 < 10:
                regs.append(None); continue
            regs.append(cv2.cvtColor(im[Y0:Y1, X0:X1], cv2.COLOR_RGB2LAB).reshape(-1, 3).astype(np.float32).mean(0))
        cols.append(regs)
    if len(cols) < 2:
        return 0.0
    d = [float(np.linalg.norm(c[k] - cols[0][k])) for c in cols[1:] for k in range(2)
         if c[k] is not None and cols[0][k] is not None]
    return round(max(d), 1) if d else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('files', nargs='+'); ap.add_argument('--prompt', required=True)
    ap.add_argument('--video', action='store_true')
    ap.add_argument('--use', type=int, default=0, help='takes: judge only the first N frames, the part the cut keeps')
    ap.add_argument('--still', default='', help="the shot's still: adds `same`")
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
        ims, allf = frames(f, use=a.use) if a.video else ([np.asarray(Image.open(f).convert('RGB'))], [])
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
            mo = vj.motion(allf, 24)
            r['warp'], r['own'] = mo['warp_err'], mo['own']
            if a.still:
                same = same_face(allf, np.asarray(Image.open(a.still).convert('RGB')), fa, emb)
                if same is not None:
                    r['same'], r['keeps'] = same
            r['drift'] = wardrobe_drift(ims, fa, emb, ref, JF)
            r['blob'] = blob(allf)
            import eyefix as EF                        # Dec 10 "lagged eyes??": blue/green iris drift = reject the take
            ev = [EF.offcolor(cv2.cvtColor(f_, cv2.COLOR_RGB2BGR), fa) for f_ in allf[::6]]
            ev = [x for x in ev if x is not None]
            # drift vs the take's own pinned ends (= the still's irises), not an absolute: a still's own tint is fine
            r['eyes'] = round(max(ev) - min(ev[0], ev[-1]), 3) if len(ev) >= 2 else 0.0
        who = 6 * (r['same'] - 0.89) if 'same' in r else 6 * (r['jake'] - 0.8)
        r['score'] = round(r['aes'] + 12 * r['clip'] - 3 * r['text'] + who - 2 * r['dupes']
                           - 0.3 * max(0, r.get('warp', 0) - r.get('own', 0)) - 0.15 * max(0, r.get('drift', 0) - 6)
                           - 20 * max(0, r.get('blob', 0) - 0.05), 3)
        rows.append(r)
        print(json.dumps(r), flush=True)
    rows.sort(key=lambda r: -r['score'])
    print('BEST ' + json.dumps(rows[0]))


if __name__ == '__main__':
    main()

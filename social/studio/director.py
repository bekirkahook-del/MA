#!/usr/bin/env python3
"""director: shot list in, flawless shots out. The algorithm Bekir asked for on Dec 10 ("code out an algorithm that
makes our videos better than anyone elses ... no flaws ... pixar style").

  python3 social/studio/director.py <project>/shots.json [--only s05]

For every shot (each heavy step its own process; 15 GB box):
  1. STILLS   candidates = FLUX (img2img from an owned paid still, or from scratch) at several strengths/seeds
              -> jake_face.py   only Jake's face redrawn on-model, lit like the scene
              -> flawcheck.py --fix   fake signage found by Florence-2 OCR and painted out; faces that came out
                                      photoreal next to cartoon Jake = reject
              HARD GATES: no text left, <=30% photoreal faces, Jake id >= 0.78 (if Jake is in the shot)
              -> shotscore.py ranks survivors (aesthetic + scene match + Jake id + dupes)
              no survivor -> 2 more seeds; still nothing -> stop and report (never ship a flawed still)
  2. MOTION   ltx: LTX take (frames to cover the narration line) -> idlock.py (Jake's face locked to the still,
                   acting from the take) -> shotscore --video; gate Jake id >= 0.74 and flicker <= 4.0;
                   fail -> second take; both fail -> rig
              rig: animate.py (faces alive + depth camera; nothing can morph). Used for holds and close-ups.
  3. FINISH   polish.py: Real-ESRGAN x4 -> 1080x1920, 24 fps, exact frame count
Writes <project>/shots/<id>/{still.png, take.mp4, final.mp4, report.json} and a review sheet per shot.

shots.json: {"shots": [{"id","kind":"ltx|rig","frames":N,"jake":true,"prompt","init","strengths":[..],
              "motion","cam":"push","fx":""}...]}
"""
import argparse, glob, json, math, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PY = os.path.expanduser('~/.venvs/jv/bin/python')
JV = os.path.expanduser('~/.cache/talk/JoyVASA')
LTX_MAX = 97   # frames (~4 s); longer takes are stretched in finish()
JAKE_STILL, JAKE_TAKE = 0.86, 0.84   # vs canonical refs: owned stills 0.96+, student set 0.82-0.90, off-model 0.78-0.84


def sh(args, log, cwd=None):
    with open(log, 'a') as f:
        f.write('\n$ ' + ' '.join(map(str, args)) + '\n'); f.flush()
        r = subprocess.run([str(a) for a in args], stdout=subprocess.PIPE, stderr=f, stdin=subprocess.DEVNULL,
                           cwd=cwd, text=True)
        f.write(r.stdout)
    return r


def last_json(text):
    for line in reversed((text or '').strip().splitlines()):
        line = line.strip()
        if line.startswith('BEST '):
            line = line[5:]
        if line.startswith('{'):
            try:
                return json.loads(line)
            except Exception:
                pass
    return {}


def make_still(sh_, d, log, rep):
    out = os.path.join(d, 'still.png')
    if os.path.exists(out):
        return out
    if sh_.get('direct'):
        # an owned, already-approved still (the paid NYC set Bekir liked): no regeneration = no new flaws.
        # Optional crop = a real close-up from the 2752-px original (no upscaling needed at 1080 wide).
        from PIL import Image
        im = Image.open(sh_['direct']).convert('RGB')
        if sh_.get('init_crop'):
            x0, y0, x1, y1 = sh_['init_crop']
            im = im.crop((int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height)))
        W, H = 1080, 1920
        s_ = max(W / im.width, H / im.height)
        im = im.resize((round(im.width * s_), round(im.height * s_)), Image.LANCZOS)
        x, y = (im.width - W) // 2, (im.height - H) // 2
        raw = os.path.join(d, 'direct-raw.png'); fx = os.path.join(d, 'direct-fixed.png')
        im.crop((x, y, x + W, y + H)).save(raw)
        # owned stills carry signage too (01-alarm: a "...STER" poster): same OCR gate + inpaint as generated stills
        fr = last_json(sh([PY, f'{HERE}/flawcheck.py', raw, fx, '--fix'], log, cwd=JV).stdout)
        use = fx if fr.get('fixed') and os.path.exists(fx) else raw
        shutil.copy(use, out)
        rep['still_pick'] = {'direct': sh_['direct'], 'crop': sh_.get('init_crop'), 'text_left': fr.get('text'),
                             'fixed': use == fx}
        return out
    cand = os.path.join(d, 'cand'); os.makedirs(cand, exist_ok=True)
    strengths = sh_.get('strengths', [0.7, 0.8, 0.9])
    tries = [(s, k + 1) for k, s in enumerate(strengths)] + [(strengths[len(strengths) // 2], 10 + k) for k in range(2)]
    ok = []
    # one FLUX load for all first-round candidates (saves ~2.5 min each)
    many = ','.join(f"{os.path.join(cand, f'c{i}raw.png')}:{st}:{seed}" for i, (st, seed) in enumerate(tries[:len(strengths)])
                    if not os.path.exists(os.path.join(cand, f'c{i}raw.png')))
    if many:
        a = [PY, f'{HERE}/flux_stills.py', os.path.join(cand, 'x.png'), '--prompt', sh_['prompt'], '--many', many,
             '--jake', int(sh_.get('jake', True))]
        if sh_.get('init'):
            a += ['--init', sh_['init'], '--strength', strengths[0]]
            if sh_.get('init_crop'):
                a += ['--init-crop', ','.join(map(str, sh_['init_crop']))]
        sh(a, log)
    for i, (st, seed) in enumerate(tries):
        if i >= len(strengths) and ok:
            break                                    # extra seeds only if nothing passed
        raw, jf, fx = [os.path.join(cand, f'c{i}{x}.png') for x in ('raw', 'jake', '')]
        if not os.path.exists(raw):
            a = [PY, f'{HERE}/flux_stills.py', raw, '--prompt', sh_['prompt'], '--seed', seed, '--jake', int(sh_.get('jake', True))]
            if sh_.get('init'):
                a += ['--init', sh_['init'], '--strength', st]
                if sh_.get('init_crop'):
                    a += ['--init-crop', ','.join(map(str, sh_['init_crop']))]
            sh(a, log)
        if not os.path.exists(raw):
            continue
        src = raw
        r = {}
        if sh_.get('jake', True):
            if not os.path.exists(jf):
                r = last_json(sh([PY, f'{HERE}/jake_face.py', raw, jf, '--strength', 0.35], log, cwd=JV).stdout)
            src = jf if os.path.exists(jf) else raw
        if not os.path.exists(fx) or not os.path.exists(fx + '.json'):
            fr = last_json(sh([PY, f'{HERE}/flawcheck.py', src, fx, '--fix'], log, cwd=JV).stdout)
            json.dump(fr, open(fx + '.json', 'w'))
        fr = json.load(open(fx + '.json'))
        real_ratio = fr.get('real_faces', 0) / max(1, fr.get('faces', 0))
        gate = dict(cand=os.path.basename(fx), strength=st, seed=seed, text=fr.get('text'), real_ratio=round(real_ratio, 2),
                    jake_face=r, caption=fr.get('caption', '')[:160])
        gate['pass'] = (not fr.get('text')) and real_ratio <= 0.3
        rep.setdefault('stills', []).append(gate)
        if gate['pass'] and os.path.exists(fx):
            ok.append(fx)
    if not ok:
        return None
    sc = sh([PY, f'{HERE}/shotscore.py', '--prompt', sh_['prompt'], *ok], log, cwd=JV).stdout
    rows = [json.loads(l) for l in sc.splitlines() if l.startswith('{')]
    if sh_.get('jake', True):
        # Gate RELATIVE to the owned init still (Dec 11, Ep 3 s02): the face-id net scores an owned still with closed
        # eyes ~0.85, so img2img copies of it (same Jake, 0.840-0.848) failed the absolute 0.86 bar. A copy may lose at
        # most 0.02 vs its own source; the absolute bar still applies to stills drawn without an owned init.
        gate = JAKE_STILL
        if sh_.get('init'):
            src = sh([PY, f'{HERE}/shotscore.py', '--prompt', sh_['prompt'], sh_['init']], log, cwd=JV).stdout
            srow = [json.loads(l) for l in src.splitlines() if l.startswith('{')]
            if srow and srow[0].get('jake'):
                gate = min(JAKE_STILL, srow[0]['jake'] - 0.02); rep['still_gate'] = {'init_jake': srow[0]['jake'], 'gate': gate}
        good = [r for r in rows if r['jake'] >= gate]   # Dec 10: no fallback to off-model Jakes
        if not good:
            rep['still_scores'] = rows
            return None
    else:
        good = rows
    best = max(good, key=lambda r: r['score'])
    rep['still_scores'] = rows; rep['still_pick'] = best
    shutil.copy(os.path.join(cand, best['file']), out)
    return out


def make_motion(sh_, d, still, log, rep):
    out = os.path.join(d, 'take.mp4')
    if os.path.exists(out):
        return out
    need = int(sh_['frames'])
    if sh_.get('kind', 'ltx') == 'ltx':
        # pinned takes snap back to the end keyframe in their last ~10 frames (Bekir, Dec 10: "lagged eyes??"):
        # render ~35% longer and keep only the first frames (polish --max), so the snap-back is cut off
        over = 1.35 if sh_.get('end', 'same') else 1.0
        nf = min(int(math.ceil((need * over + 4 - 1) / 8.0)) * 8 + 1, LTX_MAX)   # 113-frame takes restarted the box twice
        # Dec 12: 97-frame takes with the 1024-px refine pass ran the 15 GB box out of RAM 3x in a row at the start of
        # the refine (the VM rebooted each time = the "worker restarts"). Refine takes are capped at 81 frames; the
        # shortfall is covered by stretch() (<= ~20% slow-mo) in finish().
        if sh_.get('refine', 1 if sh_.get('jake', True) else 0):
            nf = min(nf, sh_.get('refine_max', 81))
        takes = []
        for seed in sh_.get('seeds', [7, 21, 42] if sh_.get('jake', True) else [7, 21]):
            raw = os.path.join(d, f'take-{seed}.raw.mp4'); lk = os.path.join(d, f'take-{seed}.mp4')
            if not os.path.exists(raw):
                # pin the still at both ends by default (Dec 10: unpinned takes lost Jake's face, the MD's folder and
                # the crowd's hands); action shots that must END somewhere else set "end": "" or an end keyframe path
                endk = sh_.get('end', 'same')
                # Dec 10 A/B (Ep 2 s01, same seed): the 1024-px refine pass = ~13 of ~20 min per take; after polish the
                # base-only take is only a bit softer. Refine kept for Jake shots (close scrutiny), skipped for the rest.
                rf = sh_.get('refine', 1 if sh_.get('jake', True) else 0)
                jk = sh_.get('jake', True)
                sh([PY, f'{HERE}/ltx_i2v.py', still, raw, '--frames', nf, '--seed', seed, '--end', endk, '--refine', rf,
                    '--neg-extra', 'blue eyes, green eyes, changing eye color' if jk else '', '--prompt',
                    f"Pixar 3D animated feature film shot, every character is a Pixar cartoon character. {sh_['prompt']}"
                    f"{', Jake has warm amber-brown eyes' if jk else ''}. "
                    f"{sh_['motion']}. Smooth natural motion, consistent character, cinematic."], log)
            if not os.path.exists(raw):
                continue
            if sh_.get('jake', True) and sh_.get('lock') and not os.path.exists(lk):   # idlock off by default: Bekir saw the pasted face lag
                sh([PY, f'{HERE}/idlock.py', still, raw, lk], log, cwd=JV)
            # score the raw take AND the face-locked one; the lock is not always better (big head turns, backlight)
            vs = [v for v in (raw, lk) if os.path.exists(v)]
            sc = sh([PY, f'{HERE}/shotscore.py', '--video', '--prompt', sh_['prompt'], *vs], log, cwd=JV).stdout
            rows = [json.loads(l) for l in sc.splitlines() if l.startswith('{')]
            for r_ in rows:
                r_['file'] = os.path.join(d, r_['file'])
            s = max(rows, key=lambda r_: r_['score'] + (3 * r_['jake'] if sh_.get('jake', True) else 0)) if rows else {}
            src = s.get('file', raw)
            s['pass'] = ((s.get('jake', 1) >= sh_.get('jake_gate', JAKE_TAKE) or not sh_.get('jake', True)) and s.get('warp', 0) <= 4.0
                         and s.get('drift', 0) <= 99 and s.get('blob', 0) <= 0.07
                         and (s.get('eyes', 0) <= 0.2 or not sh_.get('jake', True)))   # drift is noisy with light changes (stairs 32.8 clean, walk 8.4 jeans): scored, reviewed by eye, not gated
            takes.append(s)
            # early stop vs the shot's OWN still (Dec 11): student-set stills score ~0.85, so the absolute 0.86 bar
            # forced all 3 seeds (~17 min each) on every student-Jake shot even when take 1 matched its still
            stop_at = min(sh_.get('jake_gate', JAKE_STILL), (rep.get('still_pick') or {}).get('jake', 1.0) - 0.03)
            if s['pass'] and (not sh_.get('jake', True) or s.get('jake', 0) >= stop_at):   # anchored takes don't drift: first clean pass wins
                break                                # clearly good first take (or no Jake to drift): save ~15 min
        rep['takes'] = takes
        good = [t for t in takes if t['pass']]
        if good:
            best = max(good, key=lambda t: t['score'])
            shutil.copy(best['file'], out); rep['take_pick'] = best
            return out
        rep['fallback'] = 'rig (no LTX take passed)'
    dur = need / 24.0 + 0.2
    sh([PY, f'{HERE}/animate.py', still, out, '--dur', f'{dur:.2f}', '--fps', 24, '--cam', sh_.get('cam', 'push'),
        '--amt', sh_.get('amt', 1.0), '--fx', sh_.get('fx', ''), '--faces', sh_.get('faces', 'none')],
       log, cwd=JV)
    return out if os.path.exists(out) else None


def stretch(take, need, log):
    """Take shorter than the shot (LTX capped at LTX_MAX frames)? Slow it a little with motion-compensated
    interpolation instead of freezing the last frame. Up to ~20% reads as natural slow motion."""
    import cv2
    cap = cv2.VideoCapture(take); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); cap.release()
    if n <= 0 or n >= need:
        return take
    k = need / n
    st = take.replace('.mp4', '.st.mp4')
    sh(['ffmpeg', '-v', 'error', '-y', '-i', take, '-vf',
        f'setpts={k:.4f}*PTS,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:vsbmc=1', '-frames:v', need,
        '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', st], log)
    return st if os.path.exists(st) else take


def stillness(path):
    """share of frame steps with ~no change (pinned takes can sit nearly still: Ep 2 s07 34/37 frames frozen)"""
    import cv2, numpy as np
    cap = cv2.VideoCapture(path); prev, fz, n = None, 0, 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        g = cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (108, 192)).astype(np.float32)
        if prev is not None:
            n += 1; fz += float(np.abs(g - prev).mean()) < 0.15
        prev = g
    return fz / max(1, n)


def camera_push(take, log, amt=0.07):
    """Slow eased push-in (1.0 -> 1+amt) so a near-still take still moves (house rule: motion every 1.5 s).
    Pure 2D zoom on the whole frame: nothing can morph."""
    import cv2
    cap = cv2.VideoCapture(take); w, h = int(cap.get(3)), int(cap.get(4)); n = cap.get(7) or 1; cap.release()
    D = n / 24.0; out = take.replace('.mp4', '.push.mp4')
    z = f"(1+{amt}*(1-cos(PI*min(t/{D:.3f},1)))/2)"
    sh(['ffmpeg', '-v', 'error', '-y', '-i', take, '-vf',
        f"scale=w='trunc({w}*{z}/2)*2':h=-2:eval=frame:flags=lanczos,crop={w}:{h}", '-c:v', 'libx264', '-crf', '14',
        '-preset', 'veryfast', out], log)
    return out if os.path.exists(out) else take


def finish(sh_, d, take, log):
    out = os.path.join(d, 'final.mp4')
    if not os.path.exists(out):
        take = stretch(take, int(sh_['frames']) + 4, log)
        if sh_.get('push', stillness(take) > 0.3):
            take = camera_push(take, log, sh_.get('push_amt', 0.07))
        sh([PY, f'{HERE}/polish.py', take, out, '--sr', 'anime', '--grain', 0, '--fps', 24, '--max', int(sh_['frames']) + 4,
            '--pre', 540], log)
    return out if os.path.exists(out) else None


def from_lib(sh_, d, log):
    """Reuse a reviewed library shot: trim to the frames the line needs, or stretch <= 20% (motion-compensated)."""
    import shotlib
    out = os.path.join(d, 'final.mp4')
    if os.path.exists(out):
        return out
    need = int(sh_['frames']) + 4
    src = os.path.join(d, 'lib.mp4'); shutil.copy(shotlib.path(sh_['lib']), src)
    n = shotlib.frames(src)
    if n < need and need / max(1, n) > 1.2:
        sh(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', 'reverse', '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast',
            os.path.join(d, 'lib-rev.mp4')], log)   # too short to stretch: play it forward then back (ping-pong hold)
        sh(['ffmpeg', '-v', 'error', '-y', '-i', src, '-i', os.path.join(d, 'lib-rev.mp4'), '-filter_complex',
            '[0:v][1:v]concat=n=2:v=1[v]', '-map', '[v]', '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast',
            os.path.join(d, 'lib-pp.mp4')], log)
        src = os.path.join(d, 'lib-pp.mp4')
    src = stretch(src, need, log)
    sh(['ffmpeg', '-v', 'error', '-y', '-i', src, '-frames:v', need, '-r', 24, '-c:v', 'libx264', '-crf', '14',
        '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-an', out + '.tmp.mp4'], log)
    if os.path.exists(out + '.tmp.mp4'):
        os.replace(out + '.tmp.mp4', out)
    return out if os.path.exists(out) else None


def sheet(d, final):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', final, '-vf', "select='not(mod(n\\,8))',scale=200:-1,tile=6x2",
                    '-frames:v', '1', os.path.join(d, 'sheet.jpg')])


def preflight():
    """Fail in 1 s, not 15 min in (Dec 11: a fresh box lacked cv2 and the first shot died at finish())."""
    missing = []
    for m in ('cv2', 'numpy', 'PIL'):
        try:
            __import__(m)
        except ImportError:
            missing.append(m)
    for f in (PY, os.path.join(HERE, 'ltx_i2v.py'), os.path.expanduser('~/.cache/ltx/ltxv-2b-0.9.8-distilled.safetensors')):
        if not os.path.exists(f):
            missing.append(f)
    if shutil.which('ffmpeg') is None:
        missing.append('ffmpeg')
    if missing:
        sys.exit('director preflight: missing ' + ', '.join(missing) + ' (run social/studio/setup_film.sh)')


def main():
    preflight()
    ap = argparse.ArgumentParser()
    ap.add_argument('shots'); ap.add_argument('--only', default='')
    a = ap.parse_args()
    cfg = json.load(open(a.shots))
    proj = os.path.dirname(os.path.abspath(a.shots))
    for sh_ in cfg['shots']:
        if a.only and sh_['id'] not in a.only.split(','):
            continue
        d = os.path.join(proj, 'shots', sh_['id']); os.makedirs(d, exist_ok=True)
        log = os.path.join(d, 'log.txt'); rp = os.path.join(d, 'report.json')
        rep = json.load(open(rp)) if os.path.exists(rp) else {}
        if sh_.get('lib'):                       # approved shot from the library (shotlib.py): 0 render time
            fin = from_lib(sh_, d, log)
            print(f"[{sh_['id']}] {'done lib ' + sh_['lib'] if fin else 'FAIL lib ' + sh_['lib']}", flush=True)
            if fin:
                sheet(d, fin)
            continue
        print(f"[{sh_['id']}] still", flush=True)
        still = make_still(sh_, d, log, rep); json.dump(rep, open(rp, 'w'), indent=1)
        if not still:
            print(f"[{sh_['id']}] FAIL no still passed the gates", flush=True); continue
        print(f"[{sh_['id']}] motion", flush=True)
        take = make_motion(sh_, d, still, log, rep); json.dump(rep, open(rp, 'w'), indent=1)
        if not take:
            print(f"[{sh_['id']}] FAIL motion", flush=True); continue
        fin = finish(sh_, d, take, log)
        if not fin:
            print(f"[{sh_['id']}] FAIL finish", flush=True); continue
        sheet(d, fin)
        print(f"[{sh_['id']}] done {json.dumps(rep.get('take_pick', {}).get('jake', rep.get('fallback', 'rig')))}", flush=True)
    print('ALLDONE', flush=True)


if __name__ == '__main__':
    main()

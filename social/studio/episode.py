#!/usr/bin/env python3
"""episode: one plan file in -> director shot list + vstudio edit spec out (Dec 10, "make them faster to produce").

  python3 social/studio/episode.py <project>/plan.json        # writes shots.json + spec.json, prints the shot table
  python3 social/studio/director.py <project>/shots.json      # makes every shot
  python3 social/studio/vstudio build <project>/spec.json     # cuts the film

plan.json:
  {"title", "voice": {"file", "words", "tighten"}, "music": {...}, "hook": ["line 1", "line 2"],
   "doc": {"at": "w:first-year", "to": "w:migrate.", "name", "latin", "place"},
   "captions": {"replace": {}, "highlight": []}, "sfx": [{"file", "at", "gain"}],
   "shots": [{"id": "s01", "at": 0 | "w:word[#n][+/-sec]", ...any director.py shot field...}]}

Each shot's frame count is worked out from the tightened voice track (the gap to the next shot's anchor + 4 frames
of handle), so the director renders exactly what the edit needs and no more. Before this, frames were hand-counted.

Rules baked in (from Dec 10, Bekir: "u use two different jakes", "his face is always lagging"):
  - every Jake shot must name an owned still ("direct" or "init" <= 0.6); the plan is rejected otherwise
  - no face paste (idlock) and no LivePortrait faces unless a shot asks for them
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'vstudio'))
import voice  # noqa: E402
from engine import Clock  # noqa: E402

FPS, HANDLE = 24, 4
OWNED = ('/vid/lib/jake-nyc/', '/vid/lib/jake/', '/vid/lib/jake-amber/')   # jake-amber: owned stills, irises set to Jake's amber (eyefix.py)


def screen_clip(s, dur):
    """shots/<id>/final.mp4 from a tall 1080-wide screenshot: eased scroll by s['scroll'] px (default 500) + 4% push."""
    import subprocess
    d = os.path.join('shots', s['id']); os.makedirs(d, exist_ok=True)
    out = os.path.join(d, 'final.mp4')
    S, D = s.get('scroll', 500), dur
    y = f"{S}*(1-cos(PI*min(t/{D:.3f},1)))/2"
    vf = (f"crop=1080:1920:0:'{y}',scale=w='trunc(1080*(1+0.04*t/{D:.3f})/2)*2':h=-2:eval=frame,"
          f"crop=1080:1920,format=yuv420p")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-r', str(FPS), '-i', s['png'], '-t', f'{D:.3f}',
                    '-vf', vf, '-r', str(FPS), '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', out], check=True)


def main():
    plan_path = os.path.abspath(sys.argv[1])
    proj = os.path.dirname(plan_path)
    os.chdir(proj)
    P = json.load(open(plan_path))
    v = P['voice']
    words = voice.load_words(v['words'])
    x = voice.decode(v['file'])
    t = v.get('tighten', {'max_gap': 0.32, 'keep': 0.2})
    x, words = voice.tighten(x, words, t.get('max_gap', 0.32), t.get('keep', 0.2), hold=t.get('hold'))
    total = len(x) / voice.SR + P.get('tail', 0.6)
    clock = Clock(words, total)

    shots, clips, errors = [], [], []
    ats = [clock(s['at']) for s in P['shots']]
    bad = [P['shots'][i]['id'] for i in range(1, len(ats)) if ats[i] <= ats[i - 1]]
    if bad:   # anchors match case-insensitively: 'The#2' also counts 'the'
        sys.exit(f'PLAN ERROR shots out of order at {bad}: check w:word#n anchors (case-insensitive)')
    for i, s in enumerate(P['shots']):
        end = ats[i + 1] if i + 1 < len(ats) else total
        dur = end - ats[i]
        s = dict(s)
        s['frames'] = int(math.ceil(dur * FPS)) + HANDLE
        if s.get('lib'):                   # reviewed library shot (shotlib.py): Jake in it was already gated
            import shotlib
            shotlib.path(s['lib'])
        elif s.get('jake', True) and s.get('kind') != 'screen':
            src = s.get('direct') or s.get('init') or ''
            if not any(o in src for o in OWNED):
                errors.append(f"{s['id']}: Jake shot without an owned still (direct/init from lib/jake*)")
            if s.get('init') and not s.get('direct') and max(s.get('strengths', [0.7])) > 0.6:
                errors.append(f"{s['id']}: Jake img2img strength > 0.6 redraws Jake (off-model risk)")
        clips.append({'type': 'clip', 'src': f"shots/{s['id']}/final.mp4", 'at': s['at'], 'enter': 'cut'})
        if s.get('kind') == 'screen':      # real site screen (sitecap.mjs png): eased scroll, no AI render
            screen_clip(s, dur + HANDLE / FPS)
            print(f"{s['id']}  {ats[i]:6.2f}s  {dur:5.2f}s  screen  {s['png']}")
            continue
        print(f"{s['id']}  {ats[i]:6.2f}s  {dur:5.2f}s  {s['frames']:3d}f  {s.get('kind', 'ltx'):4s}  "
              f"{'JAKE' if s.get('jake', True) else '    '}  {('lib:' + s['lib']) if s.get('lib') else (s.get('direct') or s.get('init') or 'txt2img')}")
        s.pop('at')
        if s.get('kind') != 'screen':
            shots.append(s)
    if errors:
        print('\n'.join('PLAN ERROR ' + e for e in errors))
        sys.exit(1)
    json.dump({'shots': shots}, open('shots.json', 'w'), indent=1)

    cards = []
    if P.get('hook'):
        cards.append({'kind': 'hook', 'from': 0, 'to': P['shots'][1]['at'] if len(P['shots']) > 1 else 2.5,
                      'lines': P['hook'], 'zone': 'top'})
    if P.get('doc'):
        d = P['doc']
        cards.append({'kind': 'doc', 'from': d['at'], 'to': d['to'], 'name': d['name'], 'latin': d.get('latin', ''),
                      'place': d.get('place', ''), 'zone': 'low', 'hide_captions': True})
    cards += P.get('cards_extra', [])   # e.g. {"kind": "cta", "from": "w:Free", "to": "end", "l1": "..."}
    spec = {'title': P['title'], 'out': P.get('out', 'out/film.mp4'), 'fps': FPS, 'grade': 'film',
            'voice': v, 'tail': P.get('tail', 0.6), 'music': P.get('music'), 'whoosh': P.get('whoosh'),
            'whoosh_gain': P.get('whoosh_gain', 0.12), 'sfx': P.get('sfx', []), 'shots': clips, 'cards': cards,
            'captions': P.get('captions', {}), 'cut_punch': 0}
    json.dump(spec, open('spec.json', 'w'), indent=1)
    print(f"total {total:.2f}s, {len(shots)} shots -> shots.json, spec.json")


if __name__ == '__main__':
    main()

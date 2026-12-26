#!/usr/bin/env python3
"""shotlib: every approved shot is saved once and reused forever (Dec 11, Bekir: "once you have it down pat ... needs to
be saved so that we don't need to spend 5 hours on every video"). Rendering is the 5 hours (4-core CPU); a reused shot
costs 0 render time. Only shots that passed the by-eye review go in.

  python3 social/studio/shotlib.py add <project>/shots/<id> <name> --tags "holiday,dinner,grandma" [--jake] [--note ".."]
  python3 social/studio/shotlib.py find holiday dinner          # best matches first
  python3 social/studio/shotlib.py list
In a plan.json shot: {"id": "s04", "at": ..., "lib": "<name>", "jake": false}  -> director copies it (trim / <=20%
slow-mo stretch to the frames the line needs), no still, no LTX.

Library: social/vid/lib/shots/<name>/{final.mp4, still.png, sheet.jpg, meta.json}
"""
import argparse, json, os, shutil, subprocess, sys, time

LIB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'vid', 'lib', 'shots')


def frames(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries',
                        'stream=nb_read_frames', '-of', 'csv=p=0', path], capture_output=True, text=True)
    return int((r.stdout.strip() or '0').split(',')[0])


def add(a):
    src = os.path.abspath(a.shotdir)
    fin = os.path.join(src, 'final.mp4')
    if not os.path.exists(fin):
        sys.exit(f'shotlib: {fin} missing (only finished, reviewed shots go in)')
    d = os.path.join(LIB, a.name)
    if os.path.exists(d) and not a.force:
        sys.exit(f'shotlib: {a.name} exists (use --force to replace)')
    os.makedirs(d, exist_ok=True)
    for f in ('final.mp4', 'still.png', 'sheet.jpg'):
        if os.path.exists(os.path.join(src, f)):
            shutil.copy(os.path.join(src, f), os.path.join(d, f))
    rep = {}
    rp = os.path.join(src, 'report.json')
    if os.path.exists(rp):
        rep = json.load(open(rp))
    shots = os.path.join(os.path.dirname(os.path.dirname(src)), 'shots.json')
    spec = {}
    if os.path.exists(shots):
        spec = next((s for s in json.load(open(shots))['shots'] if s['id'] == os.path.basename(src)), {})
    pick = rep.get('take_pick') or {}
    meta = dict(name=a.name, tags=[t.strip().lower() for t in a.tags.split(',') if t.strip()], jake=a.jake,
                note=a.note, frames=frames(os.path.join(d, 'final.mp4')), source=os.path.relpath(src, os.path.dirname(LIB)),
                prompt=spec.get('prompt', ''), motion=spec.get('motion', ''), kind=spec.get('kind', 'ltx'),
                jake_id=pick.get('same', pick.get('jake')), engine=pick.get('engine', ''), added=time.strftime('%Y-%m-%d'))
    json.dump(meta, open(os.path.join(d, 'meta.json'), 'w'), indent=1)
    print(f"shotlib: added {a.name} ({meta['frames']} frames, tags {', '.join(meta['tags'])})")


def load():
    out = []
    if os.path.isdir(LIB):
        for n in sorted(os.listdir(LIB)):
            m = os.path.join(LIB, n, 'meta.json')
            if os.path.exists(m):
                out.append(json.load(open(m)))
    return out


def find(a):
    words = [w.lower() for w in a.words]
    rows = []
    for m in load():
        hay = ' '.join(m['tags'] + [m['prompt'].lower(), m['note'].lower(), m['name']])
        sc = sum(3 if w in m['tags'] else (1 if w in hay else 0) for w in words)
        if sc:
            rows.append((sc, m))
    for sc, m in sorted(rows, key=lambda r: -r[0]):
        print(f"{m['name']:28s} {m['frames']:4d}f  {'JAKE ' if m['jake'] else '     '}{','.join(m['tags'])}  | {m['note'][:60]}")


def lst(_):
    for m in load():
        print(f"{m['name']:28s} {m['frames']:4d}f  {'JAKE ' if m['jake'] else '     '}{','.join(m['tags'])}")


def path(name):
    p = os.path.join(LIB, name, 'final.mp4')
    if not os.path.exists(p):
        raise FileNotFoundError(f'shotlib: no shot named {name!r} (python3 social/studio/shotlib.py list)')
    return p


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
    p = sp.add_parser('add'); p.add_argument('shotdir'); p.add_argument('name'); p.add_argument('--tags', required=True)
    p.add_argument('--jake', action='store_true'); p.add_argument('--note', default=''); p.add_argument('--force', action='store_true')
    p.set_defaults(f=add)
    p = sp.add_parser('find'); p.add_argument('words', nargs='+'); p.set_defaults(f=find)
    p = sp.add_parser('list'); p.set_defaults(f=lst)
    a = ap.parse_args(); a.f(a)

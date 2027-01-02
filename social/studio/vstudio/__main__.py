"""vstudio: M&A Prep's own video production service.

  python3 social/studio/vstudio next      <DATE/v1 folder>     the one next step for this video (start here, repeat until DONE)
  python3 social/studio/vstudio preflight <spec.json> [--fix]  score the spec against the rubric before paying for anything
  python3 social/studio/vstudio pick      v1|v2                which format to make next, from our own view counts
  python3 social/studio/vstudio stills    [set or mood]        Jake stills that belong together, least used first
  python3 social/studio/vstudio build     <spec.json> [--jobs 2] [--force]   -> mp4 + contact sheet + report
  python3 social/studio/vstudio plan      <spec.json>          timeline, shot list, layout changes, captions (no render)
  python3 social/studio/vstudio hear      <spec.json> [--save] transcribe the voice; --save writes words.json
  python3 social/studio/vstudio brief     <DATE/v1 folder>     the blind judge's prompt
  python3 social/studio/vstudio judge     <DATE/v1 folder> '<json>'          save a judge's answer, show the verdict
  python3 social/studio/vstudio schedule  <DATE/v1 folder> [--media <url>] [--at HH:MM] [--date D]  restart-proof posting: the next call to make
  python3 social/studio/vstudio pending   [--hook]             judged or half-scheduled videos still missing a network: finish these FIRST
  python3 social/studio/vstudio slots     [YYYY-MM-DD] [--log] did the noon and 6 PM videos get booked? empty slot = FAILED, exit 1
  python3 social/studio/vstudio posted    <DATE/v1 folder> tiktok=<id> ...   mark it scheduled
  python3 social/studio/vstudio faces     <still.jpg> [out.jpg]              draw a still's face box to check it by eye
  python3 social/studio/vstudio check     <video.mp4>          QA only
  python3 social/studio/vstudio ahead     <YYYY-MM-DD> [days]  which V1/V2 are already scheduled (done = skip the build)
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(1, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # studio/ (still2motion, jakerig): `vstudio faces` crashed without it (Dec 22)


def main(argv):
    cmds = ('next', 'pick', 'preflight', 'stills', 'build', 'plan', 'hear', 'brief', 'judge', 'posted', 'faces', 'check', 'ahead', 'schedule', 'pending', 'slots')
    if not argv or argv[0] not in cmds or (len(argv) < 2 and argv[0] not in ('stills', 'pending', 'slots')):
        print(__doc__); return 2
    cmd, args = argv[0], [a for a in argv[1:] if not a.startswith('--')]
    path = args[0] if args else None
    jobs = int(argv[argv.index('--jobs') + 1]) if '--jobs' in argv else 2
    if cmd == 'ahead':
        import pipeline
        root = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'godsquad')
        rows = pipeline.ahead(root, path, int(args[1]) if len(args) > 1 else 3)
        for r in rows:
            print(*r)
        return 0
    if cmd == 'pending':
        import schedule
        root = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'godsquad')
        rows = schedule.scan(root)
        if '--hook' in argv:
            if rows:
                print('UNFINISHED POSTS (finish these before anything else; Bekir: restarts must not lose a slot): '
                      + '; '.join(os.path.relpath(f, os.path.dirname(os.path.dirname(root))) for f, _ in rows)
                      + '. Run: python3 social/studio/vstudio pending')
            return 0
        for f, what in rows:
            print(os.path.relpath(f), '\n  ' + what.replace('\n', '\n  '))
        print(f'{len(rows)} unfinished' if rows else 'nothing pending')
        return 1 if rows else 0
    if cmd == 'schedule':
        import schedule
        opt = lambda k: argv[argv.index(k) + 1] if k in argv else None
        folder = os.path.normpath(path)
        if opt('--media'):
            schedule.write_plan(folder, opt('--media'), day=opt('--date'), at=opt('--at'))
        net, text = schedule.next_step(folder)
        if net and net != 'host' and '--no-save' not in argv:   # Jan 1: on main first, so another session can finish it
            ok, why = schedule.save(folder, f'{os.path.relpath(folder)}: judged, hosted, plan saved before posting')
            if not ok:
                print(f'NOT SAVED TO MAIN ({why}). Fix that and run this again: the create call is printed only once the plan '
                      f'is on main, because a create can stop on a permission prompt for hours. (--no-save skips this.)')
                return 4
        print(text)
        return 0
    if cmd == 'slots':
        import datetime, schedule
        from zoneinfo import ZoneInfo
        root = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'godsquad')
        day = path or datetime.datetime.now(ZoneInfo(schedule.TZ)).date().isoformat()
        rows = schedule.slots(root, day)
        for kind, st, what in rows:
            print(f'{day} {schedule.SLOTS[kind]} ET {kind}: {st}   {what}')
        if '--log' in argv:   # logs each empty slot once, but stays red while it is empty
            schedule.log_failed(os.path.join(root, 'runs.log'), day, rows)
        return 1 if any(st == 'FAILED' for _, st, _ in rows) else 0
    if cmd == 'check':
        import vqa
        r = vqa.check(path)
        for k, v in r.items():
            print(f'{k:28} {v}')
        return 0 if r['_all_pass'] else 1
    if cmd == 'pick':
        import picker
        return 0 if picker.show(path, args[1] if len(args) > 1 else None) else 1
    if cmd in ('next', 'brief', 'judge', 'posted'):
        import pipeline
        if cmd == 'next':
            return 0 if pipeline.show(path) else 1
        if cmd == 'brief':
            print(pipeline.brief(path)); return 0
        if cmd == 'posted':
            print('scheduled:', pipeline.posted(path, args[1:]))
            if '--no-save' not in argv:
                import schedule
                ok, why = schedule.save(path, f'{os.path.relpath(path)}: posted {" ".join(args[1:])}')
                print('saved to main' if ok else f'NOT SAVED TO MAIN ({why}): commit and push this folder now')
            return 0
        text = args[1] if len(args) > 1 else sys.stdin.read()
        b, n, pts = pipeline.save_judge(path, open(text).read() if os.path.exists(text) else text)
        print(f'judge {n} on build {b}: {pts}/100')
        pipeline.show(path)
        return 0
    if cmd == 'faces':
        import layout
        from PIL import Image, ImageDraw
        import still2motion
        rec = layout.info({'img': path})
        im = still2motion.cover(Image.open(path).convert('RGB'), 540, 960)
        d = ImageDraw.Draw(im)
        for i in range(1, 10):
            d.line((0, 96 * i, 540, 96 * i), fill=(255, 255, 0)); d.text((4, 96 * i + 2), f'.{i}', fill=(255, 255, 0))
            d.line((54 * i, 0, 54 * i, 960), fill=(0, 200, 255))
        if rec:
            x0, y0, x1, y1 = rec['box']
            d.rectangle((x0 * 540, y0 * 960, x1 * 540, y1 * 960), outline=(0, 255, 0), width=4)
        out = args[1] if len(args) > 1 else os.path.splitext(os.path.basename(path))[0] + '.face.jpg'
        im.save(out)
        print(f'{out}: ' + (f'box {rec["box"]} (green = brow to chin, must hug the face)' if rec else
                            'no box yet. Read left, top (brow), right, bottom (chin) off the grid and add the row to faces.json "_faces"'))
        return 0
    import preflight
    if cmd == 'stills':
        preflight.stills(path); return 0
    if cmd == 'preflight':
        r = preflight.run(path, do_fix='--fix' in argv)
        return 0 if r['score_max'] >= preflight.GATE else 3
    import engine
    if cmd == 'plan':
        engine.build(path, plan_only=True)
        return 0
    if cmd == 'hear':
        import voice
        s = engine.load_spec(path)
        f = s['voice']['file']
        cache = os.path.join(s['_base'], '.vstudio')
        os.makedirs(cache, exist_ok=True)
        if '--save' in argv:
            w = voice.whisper_words(f)
            json.dump(w, open(s['voice'].get('words') or os.path.join(s['_base'], 'words.json'), 'w'))
            print(f'{len(w)} words timed')
        ref = preflight.est_words(s.get('script', ''))
        miss = voice.hear(f, ref, cache)
        print('faster-whisper is not installed' if miss is None else 'every word is heard right' if not miss else
              '\n'.join(f'  "{a}" is heard as "{b or "(nothing)"}"' for a, b, *_ in miss))
        return 0
    if '--force' not in argv:
        r = preflight.run(path)
        if r['score_max'] < preflight.GATE:
            print(f'not built: the best this spec can score is {r["score_max"]}. Fix it (try preflight --fix), or build --force')
            return 3
    rep = engine.build(path, jobs=jobs)
    print(json.dumps({k: rep.get(k) for k in ('out', 'sheet', 'build', 'duration', 'shots', 'rendered', 'cached', 'segments_drawn', 'timings_s')}, indent=1))
    bad = [k for k, v in rep['qa'].items() if not k.startswith('_') and not v['pass']]
    print('QA:', 'ALL PASS' if not bad else 'FAIL ' + ', '.join(f"{k}={rep['qa'][k]['value']}" for k in bad))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

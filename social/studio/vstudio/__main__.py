"""vstudio: M&A Prep's own video production service.

  python3 social/studio/vstudio build  <spec.json> [--jobs 2]   -> finished mp4 + .report.json + .words.json
  python3 social/studio/vstudio plan   <spec.json>              -> timeline, shot list, captions (no render)
  python3 social/studio/vstudio check  <video.mp4>              -> QA only
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine, vqa as qa  # noqa: E402


def main(argv):
    if len(argv) < 2 or argv[0] not in ('build', 'plan', 'check'):
        print(__doc__); return 2
    cmd, path = argv[0], argv[1]
    jobs = int(argv[argv.index('--jobs') + 1]) if '--jobs' in argv else 2
    if cmd == 'check':
        r = qa.check(path)
        for k, v in r.items():
            print(f'{k:28} {v}')
        return 0 if r['_all_pass'] else 1
    if cmd == 'plan':
        engine.build(path, plan_only=True)
        return 0
    rep = engine.build(path, jobs=jobs)
    print(json.dumps({k: rep[k] for k in ('out', 'duration', 'shots', 'rendered', 'cached', 'timings_s')}, indent=1))
    bad = [k for k, v in rep['qa'].items() if not k.startswith('_') and not v['pass']]
    print('QA:', 'ALL PASS' if not bad else 'FAIL ' + ', '.join(f"{k}={rep['qa'][k]['value']}" for k in bad))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

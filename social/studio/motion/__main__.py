"""One still + words -> a moving clip, on this box, 0 credits.

  cd social/studio && ~/.venvs/jv/bin/python -m motion still.png take.mp4 --prompt "..." [--frames 73] [--seeds 7,21]

Several seeds write take-7.mp4, take-21.mp4. Frames are rounded up to 4k+1 (17 to 121 = 0.7 to 5 s at 24 fps).
"""
import argparse
import os
import sys

from . import sampler


def main(argv=None):
    ap = argparse.ArgumentParser(prog='motion', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('still'); ap.add_argument('out')
    ap.add_argument('--prompt', required=True)
    ap.add_argument('--frames', type=int, default=73)
    ap.add_argument('--seeds', default='7')
    ap.add_argument('--size', default='544x960', help='544x960 is what polish.py takes in; sides divide by 32')
    ap.add_argument('--raw-color', action='store_true', help="keep the model's own colours")
    ap.add_argument('--echo', type=int, default=0, help='how many extra times every frame looks at the still (keeps faces)')
    a = ap.parse_args(argv)
    width, height = map(int, a.size.lower().split('x'))
    frames = sampler.fit_frames(a.frames)
    sampler.grid(width, height, frames)                    # bad sizes fail here, not ten minutes in
    if not os.path.exists(a.still):
        sys.exit(f'motion: no such still: {a.still}')
    from . import wan
    if not wan.ready():
        sys.exit(f'motion: weights missing in {wan.HOME} (run social/studio/setup_film.sh)')
    wan.generate(a.still, a.prompt, a.out, width, height, frames, [int(s) for s in a.seeds.split(',')],
                 hold_color=not a.raw_color, echo=a.echo)


if __name__ == '__main__':
    main()

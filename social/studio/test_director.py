"""python3 social/studio/test_director.py  -- the director's choices, with every heavy tool faked. Runs in a second."""
import importlib.util, json, os, shutil, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import director as D


def write(path, text):
    with open(path, 'w') as f:
        f.write(text)


def read(path):
    with open(path) as f:
        return f.read()


GOOD = dict(score=5.0, jake=0.9, eyes=0.0, warp=2.0, own=3.0, blob=0.0, drift=1.0)


class Engines(unittest.TestCase):
    def test_order(self):
        both = ['wan', 'ltx']
        self.assertEqual(D.engines({}, both), ['wan', 'ltx'])
        self.assertEqual(D.engines({'end': 'same'}, both), ['wan', 'ltx'])       # the old default pin is not a picture
        self.assertEqual(D.engines({'end': ''}, both), ['wan', 'ltx'])
        self.assertEqual(D.engines({'end': '/x/end.png'}, both), ['ltx'])        # must land on a picture
        self.assertEqual(D.engines({'engine': 'ltx'}, both), ['ltx'])
        self.assertEqual(D.engines({}, ['ltx']), ['ltx'])                        # box without the new weights
        self.assertEqual(D.engines({'engine': 'wan'}, ['ltx']), [])


class Gates(unittest.TestCase):
    def test_each_gate(self):
        self.assertTrue(D.passes(GOOD, {}))
        for bad in ({'jake': 0.5}, {'eyes': 0.5}, {'blob': 0.2}, {'warp': 9.0}, {'drift': 120}):
            self.assertFalse(D.passes({**GOOD, **bad}, {}), bad)

    def test_same_face_beats_the_old_absolute_score(self):
        """Dec 25: at 544x960 true Jake read jake 0.70 / same 0.92, a stranger jake 0.75 / same 0.86."""
        self.assertTrue(D.passes({**GOOD, 'jake': 0.70, 'same': 0.92}, {}))
        self.assertFalse(D.passes({**GOOD, 'jake': 0.95, 'same': 0.86}, {}))
        self.assertTrue(D.passes({**GOOD, 'same': 0.966, 'keeps': 0.91}, {}))    # turns to profile, still Jake (Dec 26)
        self.assertFalse(D.passes({**GOOD, 'same': 0.966, 'keeps': 0.70}, {}))   # someone else halfway through

    @unittest.skipUnless(importlib.util.find_spec('cv2'), 'needs OpenCV (cv2); skipped where it is not installed')
    def test_tone_match_gives_a_take_the_light_of_its_still(self):
        """Dec 27: the motion model darkens shadows; a cut from the still to its take looked like a lamp going out."""
        import cv2
        import numpy as np
        d = tempfile.mkdtemp()
        try:
            y, x = np.mgrid[0:480, 0:270]
            still = np.dstack([(40 + x * .6), (60 + y * .35), (50 + (x + y) * .25)]).astype(np.uint8)
            dark = np.clip((still.astype(float) - 128) * 1.25 + 100, 0, 255).astype(np.uint8)
            cv2.imwrite(d + '/still.png', still)
            v = cv2.VideoWriter(d + '/final.mp4', cv2.VideoWriter_fourcc(*'mp4v'), 24, (270, 480))
            for _ in range(8):
                v.write(dark)
            v.release()
            D.tone_match(d + '/still.png', d + '/final.mp4', d + '/log.txt')
            cap = cv2.VideoCapture(d + '/final.mp4'); got = [f for ok, f in (cap.read() for _ in range(20)) if ok]
            self.assertEqual(len(got), 8)
            self.assertGreater(abs(float(dark.mean()) - float(still.mean())), 15)
            self.assertLess(abs(float(got[5].mean()) - float(still.mean())), 5)
        finally:
            shutil.rmtree(d)

    def test_tone_curve_never_bands_or_folds(self):
        import numpy as np
        r = np.random.RandomState(1)
        lut = D.tone_curve(r.randint(0, 255, (50, 50, 3)), r.randint(90, 110, (50, 50, 3))).astype(int)[0]
        self.assertTrue((np.diff(lut, axis=0) >= 0).all())
        self.assertLessEqual(int(np.diff(lut, axis=0).max()), 2)

    def test_no_jake_no_face_gate(self):
        self.assertTrue(D.passes({**GOOD, 'jake': 0.0, 'eyes': 1.0}, {'jake': False}))

    def test_real_running_is_not_mess(self):
        self.assertTrue(D.passes({**GOOD, 'warp': 6.15, 'own': 6.77}, {}))       # H3's real run, Dec 25
        self.assertFalse(D.passes({**GOOD, 'warp': 6.15, 'own': 1.0}, {}))       # same mess, nothing moving


class Words(unittest.TestCase):
    def test_camera_moves_go_to_the_finish_not_the_model(self):
        """Ep 10: 'the camera slowly pushes in' + echo = ghost hair. The model never hears a camera move."""
        self.assertEqual(D.hold_camera('He reads. The camera slowly pushes in to his face'), ('He reads. The camera holds still', True))
        self.assertEqual(D.hold_camera('He runs. The camera holds still'), ('He runs. The camera holds still', False))
        self.assertEqual(D.hold_camera('He runs fast'), ('He runs fast. The camera holds still', False))
        self.assertEqual(D.hold_camera('The camera zooms in. He gasps.'), ('He gasps. The camera holds still', True))

    def test_jake_is_described_only_when_he_is_there(self):
        got = []; keep = D.sh; D.sh = lambda args, log, cwd=None: got.append(list(map(str, args)))
        try:
            shot = {'prompt': 'a street', 'motion': 'he runs'}
            D.wan_take(shot, 's.png', 'o.mp4', 48, 7, 'log'); D.wan_take({**shot, 'jake': False}, 's.png', 'o.mp4', 48, 7, 'log')
        finally:
            D.sh = keep
        self.assertIn('bulbous', got[0][-1]); self.assertNotIn('bulbous', got[1][-1])
        self.assertIn('a street. he runs.', got[1][-1]); self.assertEqual(got[0][got[0].index('--frames') + 1], '52')


    def test_light_is_held_unless_the_story_is_the_light(self):
        got = []; keep = D.sh; D.sh = lambda args, log, cwd=None: got.append(list(map(str, args)))
        try:
            shot = {'prompt': 'a desk', 'motion': 'the sun comes up'}
            D.wan_take(shot, 's.png', 'o.mp4', 48, 7, 'log'); D.wan_take({**shot, 'light': 'live'}, 's.png', 'o.mp4', 48, 7, 'log')
        finally:
            D.sh = keep
        self.assertEqual(['--raw-color' in g for g in got], [False, True])
        self.assertEqual(got[0][got[0].index('--echo') + 1], '2')

    def test_only_the_frames_the_cut_keeps_are_judged(self):
        got = []; keep = D.sh
        class Out: stdout = 'noise\n{"file": "a.mp4", "score": 1.0}\n{"file": "b.mp4", "score": 2.0}\nBEST {}'
        D.sh = lambda args, log, cwd=None: got.append(list(map(str, args))) or Out
        try:
            rows = D.score_takes({'prompt': 'p', 'frames': 40, 'jake': False}, '/d', 's.png', ['/d/a.mp4', '/d/b.mp4'], 'log')
        finally:
            D.sh = keep
        self.assertEqual([r['file'] for r in rows], ['/d/b.mp4', '/d/a.mp4'])
        self.assertEqual(got[0][got[0].index('--use') + 1], '44'); self.assertNotIn('--still', got[0])


class Motion(unittest.TestCase):
    """make_motion with fake animators and a fake judge."""

    def setUp(self):
        self.d = tempfile.mkdtemp(); self.made = []; self.scores = {}
        self.keep = (D.TAKE, D.installed, D.score_takes, D.sh)

        def animator(name):
            def take(sh_, still, raw, need, seed, log):
                self.made.append((name, seed))
                if self.scores.get((name, seed), GOOD) is not None:
                    write(raw, f'{name}{seed}')
            return take

        def judge(sh_, d, still, files, log):
            _, name, seed = os.path.basename(files[0]).split('.')[0].split('-')
            return [{**GOOD, **(self.scores.get((name, int(seed))) or {}), 'file': files[0]}]

        def tool(args, log, cwd=None):
            if 'animate.py' in str(args[1]):
                self.made.append('rig'); write(args[3], 'rig')

        D.TAKE = {'wan': animator('wan'), 'ltx': animator('ltx')}
        D.installed, D.score_takes, D.sh = (lambda: ['wan', 'ltx']), judge, tool

    def tearDown(self):
        D.TAKE, D.installed, D.score_takes, D.sh = self.keep
        shutil.rmtree(self.d)

    def run_(self, **shot):
        self.rep = {}
        out = D.make_motion({'id': 's', 'frames': 48, 'prompt': 'p', 'motion': 'm', **shot}, self.d, 's.png', 'log', self.rep)
        json.dumps(self.rep)                                                    # the report must stay writable
        return read(out)

    def test_first_clean_take_wins(self):
        self.assertEqual(self.run_(), 'wan7'); self.assertEqual(self.made, [('wan', 7)])
        self.assertEqual(self.rep['take_pick']['engine'], 'wan')

    def test_bad_take_tries_next_seed_then_next_animator_then_rig(self):
        bad = {'jake': 0.3}
        self.scores = {('wan', 7): bad}
        self.assertEqual(self.run_(), 'wan21')
        shutil.rmtree(self.d); os.makedirs(self.d); self.made.clear()
        self.scores = {('wan', 7): bad, ('wan', 21): None}                      # None = the animator crashed
        self.assertEqual(self.run_(), 'ltx7')
        shutil.rmtree(self.d); os.makedirs(self.d); self.made.clear()
        self.scores = {(e, s): bad for e in ('wan', 'ltx') for s in (7, 21, 42)}
        self.assertEqual(self.run_(), 'rig'); self.assertIn('fallback', self.rep); self.assertEqual(len(self.made), 6)

    def test_passing_but_off_model_keeps_looking_and_takes_the_best(self):
        self.scores = {('wan', 7): {'jake': 0.845, 'score': 3.0}, ('wan', 21): {'jake': 0.85, 'score': 4.0}}
        self.assertEqual(self.run_(), 'wan21'); self.assertNotIn(('ltx', 7), self.made)

    def test_unsure_likeness_tries_once_more(self):
        self.scores = {('wan', 7): {'same': 0.89, 'score': 3.0}, ('wan', 21): {'same': 0.93, 'score': 4.0}}
        self.assertEqual(self.run_(), 'wan21')

    def test_a_rerun_forgets_the_old_verdict(self):
        rep = {'fallback': 'rig (no generated take passed)', 'take_pick': {'seed': 1}}
        D.make_motion({'id': 's', 'frames': 48, 'prompt': 'p', 'motion': 'm'}, self.d, 's.png', 'log', rep)
        self.assertNotIn('fallback', rep); self.assertEqual(rep['take_pick']['seed'], 7)

    def test_rig_shot_never_wakes_an_animator(self):
        self.assertEqual(self.run_(kind='rig'), 'rig'); self.assertEqual(self.made, ['rig'])

    def test_second_run_costs_nothing(self):
        self.run_(); self.made.clear(); self.run_(); self.assertEqual(self.made, [])


if __name__ == '__main__':
    unittest.main()

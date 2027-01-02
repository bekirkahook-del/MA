#!/usr/bin/env python3
"""Tests of living Jake: python3 social/studio/jakerig/test_rig.py   (~20 s, no torch, no network)"""
import argparse, json, os, sys, unittest
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.join(os.path.dirname(HERE), 'vstudio')]
import still2motion as s2m
import act as A, rig as R, live, check
import acting

cv2.setNumThreads(2)
STILL = os.path.join(s2m.LIB, 'jaw-drop-phone-dorm.jpg')
CAM = [((1, 0, 0), (1, 0, 0))]
_rig = None


def rig():
    global _rig
    _rig = _rig or R.Rig(STILL)
    return _rig


def pose(**k):
    return rig().frame(CAM, [dict(R.REST, **k)]).astype(np.float32)


def face_box():
    r = rig(); c, q = r.mid * r.s0, int(r.fs * r.s0 * .6)
    return slice(int(c[1] - q), int(c[1] + q)), slice(int(c[0] - q), int(c[0] + q))


class Acting(unittest.TestCase):
    def test_eyes_lead_head_follows_body_last(self):
        t = A.Take(2.4, 'deadpan', seed='x', hit=.3, beats=[dict(t=1.2, kind='look', gaze=[.3, 0], hold=1.)])
        when = {}
        for c in ('gx', 'yaw'):
            v = np.array([t.at(x)[c] for x in np.arange(1.1, 1.75, 1 / 240)])
            when[c] = np.argmax(np.abs(v - v[0]) > .5 * np.abs(v - v[0]).max()) / 240
        self.assertLess(when['gx'] + .04, when['yaw'])
        for a, b in (('yaw', 'lx'), ('browr', 'pitch'), ('pitch', 'push')):
            self.assertLess(A.BODY[a][2], A.BODY[b][2])

    def test_eyes_stay_on_target_while_the_head_turns(self):
        t = A.Take(2.4, 'deadpan', seed='x', hit=.3, beats=[dict(t=1.2, kind='look', gaze=[.3, 0], hold=1.)])
        early, late = t.at(1.32), t.at(1.75)
        aim = lambda s: s['gx'] + A.VOR * s['yaw']
        self.assertLess(late['gx'], early['gx'] - .02)                     # eyes roll back ...
        self.assertAlmostEqual(aim(early), aim(late), delta=.05)           # ... so the line of sight does not move

    def test_reaction_lands_on_the_word(self):
        for hit in (.2, .5, .8):
            t = A.Take(2.4, 'shock', seed='x', hit=hit)
            x = np.arange(0, 1.4, 1 / 120); v = np.array([t.at(i)['browl'] for i in x])
            top = x[np.argmax(np.gradient(v))]
            self.assertAlmostEqual(top, hit + .04, delta=.07)
            self.assertLess(t.at(hit - .12)['browl'], t.at(hit + .15)['browl'] - .5)

    def test_same_shot_same_take_other_shot_other_take(self):
        a, b, c = [A.Take(2., 'panic', seed=s, hit=.3) for s in ('1', '1', '2')]
        self.assertEqual(a.at(1.1), b.at(1.1)); self.assertNotEqual(a.at(1.1), c.at(1.1))

    def test_eyes_open_on_the_first_frame_and_on_the_hit(self):
        for m in A.MOODS:
            if m == 'sleep': continue
            for s in range(12):
                for d in (.8, 1.5, 3.):
                    t = A.Take(d, m, seed=s, hit=.3)
                    for x in (0., .3):
                        self.assertLess(max(t.at(x)['lidr'], t.at(x)['lidl']), .6, (m, s, d, x))

    def test_second_shot_of_the_same_still_does_not_wind_up_again(self):
        a, b = A.Take(2., 'shock', seed='1', hit=.3), A.Take(2., 'shock', seed='1', hit=.3, cont=True)
        self.assertLess(a.at(.1)['browl'], -.3); self.assertGreater(b.at(.1)['browl'], -.15)

    def test_hands_act_in_every_mood(self):
        kit = R.talents(R.meta_of(np.load(R.rig_path(STILL), allow_pickle=False), STILL))
        self.assertTrue(kit['fingers'])
        for m in A.MOODS:
            t = A.Take(2.6, m, seed='h', hit=.5, **kit); P = [t.at(i / 30) for i in range(78)]
            self.assertGreater(np.ptp([p['hand'] for p in P]), .10, m)
            n = [k for k in R.REST if k[0] == 'f' and k[1:].isdigit() and np.ptp([p[k] for p in P]) > .15]
            self.assertGreaterEqual(len(n), 3, m)

    def test_no_joints_no_finger_acting(self):
        t = A.Take(1.5, 'panic', seed='h', hit=.4)
        self.assertEqual({t.at(i / 30)[f'f{k}'] for i in range(45) for k in range(10)}, {0.})

    def test_mood_words(self):
        for text, m in (('dead tired, blank', 'tired'), ('smug, scheming', 'smug'), ('shocked by the number', 'shock'), ('', 'deadpan'), ('sad, ghosted', 'sad')):
            self.assertEqual(A.mood_of(text), m)


class Drawing(unittest.TestCase):
    def test_rest_pose_is_the_still_itself(self):
        im = np.asarray(s2m.cover(__import__('PIL.Image').Image.open(STILL).convert('RGB'), R.W, R.H)).astype(np.float32)
        y, x = face_box()
        self.assertLess(np.abs(cv2.GaussianBlur(pose(), (0, 0), 1) - cv2.GaussianBlur(im, (0, 0), 1))[y, x].mean(), 2.0)

    def test_sharp_in_every_pose(self):
        y, x = face_box()
        sharp = lambda f: cv2.Laplacian(cv2.cvtColor(f[y, x].astype(np.uint8), cv2.COLOR_RGB2GRAY), cv2.CV_32F).std()
        base = sharp(pose())
        for k in (dict(yaw=5), dict(pitch=-4, roll=3), dict(browl=1, browr=-1), dict(smile=1, jaw=.6), dict(lx=.04, breath=1.)):
            self.assertGreater(sharp(pose(**k)), .86 * base, k)

    def test_the_set_does_not_bend(self):
        a, b = pose(), pose(yaw=6, pitch=-5, lx=.05, breath=1., shrug=1.)
        far = cv2.resize((cv2.dilate(rig().alpha, np.ones((221, 221))) == 0).astype(np.uint8), (R.W, R.H), interpolation=cv2.INTER_NEAREST) > 0
        self.assertGreater(far.mean(), .08); self.assertLess(np.abs(a - b)[far].max(), 1.01)

    def test_a_shut_eye_shows_no_iris(self):
        r = rig()
        for e in r.eyes.values():
            m = e.open_mask(e.up, e.lo) > .5
            S = e.draw(0, 0, 1., 0)[0]
            self.assertGreater(S[m].mean(1).min(), 25)                 # no black pupil left anywhere
            self.assertLess(S[m].std(0).mean(), .6 * e.still[m].astype(float).std(0).mean())

    def test_iris_never_leaves_the_eye(self):
        for e in rig().eyes.values():
            for gx, gy in ((3, 0), (-3, 0), (0, 3), (0, -3)):
                dx, dy = e.reach(gx * e.w / 2, gy * e.w / 2)
                self.assertTrue(e.x0 - 1 <= e.el[0] + dx <= e.x1 + 1)
                self.assertTrue(e.mid - e.h / 2 - e.el[3] * .6 <= e.el[1] + dy <= e.mid + e.h / 2 + e.el[3] * .6)

    def test_both_eyes_look_at_the_same_thing(self):
        r = rig(); moved = {}
        for g in (.6, -.6):
            r.texture(dict(R.REST, gx=g))
            for s, e in r.eyes.items():
                share = [k for k in e.last[-2:]]
                moved[s] = min(abs(e.reach(g * e.w / 2, 0)[0]), abs(g) * e.w / 2 * share[0]) / (abs(g) * e.w / 2)
            self.assertAlmostEqual(moved['r'], moved['l'], delta=.03)               # never cross-eyed, never wall-eyed
        r.texture(R.REST)

    def test_a_shut_lid_is_his_own_skin(self):
        for e in rig().eyes.values():
            near = e.still[:, :, :].reshape(-1, 3).astype(np.float32); lid = e.draw(0, 0, 1., 0)[0]
            c = lid[int(e.mid), (e.x0 + e.x1) // 2]
            self.assertLess(np.abs(c / c.sum() - np.median(near, 0) / np.median(near, 0).sum()).max(), .06)       # same hue, no white, no iris

    def test_shut_eyes_leave_no_line_on_his_nose(self):
        r = rig(); a = r.texture(R.REST)[..., :3].astype(np.float32).copy(); b = r.texture(dict(R.REST, lidr=1., lidl=1.))[..., :3].astype(np.float32)
        e, f = sorted(r.eyes.values(), key=lambda e: e.ox)
        x0, x1 = e.ox + e.x1 + int(.10 * e.n), f.ox + f.x0 - int(.10 * f.n); y = slice(max(e.oy, f.oy) + 4, min(e.oy + e.n, f.oy + f.n) - 4)
        step = np.abs(np.diff((b - a)[y, x0:x1].mean(2), axis=1)).mean(0)          # the change from open to shut may not jump from one column to the next
        self.assertLess(step.max(), 2.5); r.texture(R.REST)

    def test_no_iris_under_a_nearly_shut_lid(self):
        for e in rig().eyes.values():
            self.assertLess(e.open_mask(e.up, e.lo).sum() * .02 + 1, e.open_mask(e.up, e.lo).sum())
            a, b = e.draw(0, 0, .82, 0)[0], e.draw(0, 0, 1., 0)[0]
            self.assertLess(np.abs(a - b).mean(), 3.)                               # the last bit shuts fast, no green sliver is left

    def test_each_finger_moves_on_its_own(self):
        r = rig(); self.assertTrue(r.hands); a = pose(); x0, x1, y0, y1 = [int(v * r.s0) for v in r.hands[0]['box']]
        moved = []
        for k in range(len(r.hands[0]['L'])):
            d = np.abs(pose(**{f'f{k}': 1.}) - a).mean(2); moved.append(d)
            self.assertGreater(d[y0:y1, x0:x1].max(), 8, k)
            far = d.copy(); far[max(0, y0):y1, max(0, x0):x1] = 0
            self.assertLess(far.max(), 1.01)                                        # nothing outside the hand moves
        c = [np.argwhere(m > .5 * m.max()).mean(0) for m in moved]
        self.assertGreater(min(np.hypot(*(p - q)) for i, p in enumerate(c) for q in c[:i]), 6)          # every finger has its own place

    def test_camera_matches_still2motion(self):
        a = argparse.Namespace(move='push', punch_at=None, shake=0, fps=30)
        for i in (0, 20, 59):
            z, _ = s2m.motion(i, 60, 'push')
            self.assertAlmostEqual(live.camera(i, 60, a, None)[0][0], z, places=6)


class Directing(unittest.TestCase):
    WORDS = [['Then', 0., .2], ['he', .2, .3], ['checked', .35, .8], ['42', 1.5, 1.9], ['states', 1.9, 2.3], ['today', 3., 3.4]]

    def go(self, cards=(), before=None, **shot):
        s = dict(type='still', img=STILL, at='w:Then', **shot)
        return acting.direct(3, s, 0., 3.5, list(cards), [(0., 3.5, 'x', ['checked', '42'])], self.WORDS, before)

    def test_the_hit_is_a_stressed_word_and_later_ones_are_accents(self):
        a = self.go()
        self.assertAlmostEqual(a['hit'], .39, places=2)
        self.assertIn(1.54, [b['t'] for b in a['beats'] if b['kind'] == 'accent'])

    def test_he_looks_at_a_card_just_after_it_pops(self):
        a = self.go(cards=[(2., 3., 'rank', dict(rank='1', name='Penn'))])
        look = [b for b in a['beats'] if b['kind'] == 'look']
        self.assertEqual([b['t'] for b in look], [2.13]); self.assertGreater(look[0]['gaze'][1], .03)          # lower card = eyes go down

    def test_spec_words_win(self):
        self.assertIsNone(self.go(act=False))
        self.assertEqual(self.go(act='smug')['mood'], 'smug')
        self.assertEqual(self.go(act=dict(mood='happy', hit=1.))['hit'], 1.)
        self.assertTrue(self.go(before=dict(img=STILL))['cont']); self.assertNotIn('cont', self.go(before=dict(img='other.jpg')))

    def test_no_rig_no_acting(self):
        self.assertIsNone(acting.direct(0, dict(img=os.path.join(s2m.LIB, 'faces.json')), 0, 2, [], [], []))


class Everything(unittest.TestCase):
    def test_every_rig_is_whole_and_every_frame_passes(self):
        faces = json.load(open(os.path.join(s2m.LIB, 'faces.json')))['_faces']
        names = [k for k in sorted(faces) if R.has_rig(os.path.join(s2m.LIB, k))]
        self.assertGreaterEqual(len(names), 30)
        from concurrent.futures import ProcessPoolExecutor
        todo = [(os.path.join(s2m.LIB, n), A.mood_of(faces[n].get('mood', '')), 1.6) for n in names]
        with ProcessPoolExecutor(4) as ex:
            bad = [(n, m, p) for n, m, d, o, p in ex.map(check.one, todo, chunksize=2) if p]
        self.assertEqual(bad, [])


if __name__ == '__main__':
    unittest.main(warnings='ignore')

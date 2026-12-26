"""Checks for shotscore's likeness rule with made-up faces (no weights). Run: ~/.venvs/jv/bin/python social/studio/test_shotscore.py"""
import os, sys, unittest
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import shotscore as S
except ImportError as e:                                   # the judge needs torch; a plain machine has none
    print('skipped: needs', e.name); sys.exit(0)


def unit(deg):
    """A face as a direction: the further apart two directions, the less alike the faces."""
    return np.array([np.cos(np.radians(deg)), np.sin(np.radians(deg))])


class SameFace(unittest.TestCase):
    """A frame here is just the list of face directions in it."""

    def setUp(self):
        self.keep = S.soft_faces; S.soft_faces = lambda frame, fa: list(frame)

    def tearDown(self):
        S.soft_faces = self.keep

    def look(self, frames, still=(0,)):
        return S.same_face(frames, still, None, lambda faces: np.stack([unit(d) for d in faces]))

    def test_same_person(self):
        self.assertEqual(self.look([[0]] * 48), (1.0, 1.0))

    def test_stranger_from_the_first_frames(self):
        same, keeps = self.look([[0], [15]] + [[30]] * 46)
        self.assertLess(same, 0.88)

    def test_slow_turn_of_the_head_is_fine(self):
        same, keeps = self.look([[max(0, i - 12)] for i in range(48)])          # ends 35 degrees off: 0.82 to the still
        self.assertGreater(same, 0.99); self.assertGreater(keeps, 0.95)

    def test_swap_halfway_is_caught(self):
        same, keeps = self.look([[0]] * 24 + [[50]] * 24)
        self.assertGreater(same, 0.99); self.assertLess(keeps, 0.7)

    def test_second_person_and_missing_faces_do_not_matter(self):
        self.assertEqual(self.look([[0, 80]] * 5 + [[80, 0]] * 20 + [[]] * 10), (1.0, 1.0))
        self.assertIsNone(self.look([[]] * 20)); self.assertIsNone(self.look([[0]] * 20, still=()))

    def test_short_take(self):
        self.assertEqual(self.look([[0]] * 5), (1.0, 1.0)); self.assertIsNone(self.look([[0]] * 2))


class EyeColour(unittest.TestCase):
    """A drawn cartoon face; the fake detector says where the eyes are."""

    def face(self, iris, far_eye=(120, 100)):
        import cv2
        im = np.full((300, 300, 3), (150, 180, 225), np.uint8)                 # skin, BGR
        im[:, :70] = (90, 200, 90)                                             # a green folder on the wall
        for x in (120, 200):
            cv2.circle(im, (x, 100), 24, (245, 245, 245), -1); cv2.circle(im, (x, 100), 13, iris, -1)
            cv2.circle(im, (x, 100), 6, (10, 10, 10), -1)
        face = type('Face', (), dict(kps=[far_eye, (200, 100)], bbox=(70, 20, 270, 260)))
        return im, type('Finder', (), dict(get=lambda self, *a, **k: [face]))()

    def share(self, *a):
        import eyefix
        return eyefix.offcolor(*self.face(*a))

    def test_amber_is_fine_green_and_blue_are_caught(self):
        self.assertLess(self.share((30, 100, 190)), 0.05)
        self.assertGreater(self.share((60, 170, 60)), 0.25); self.assertGreater(self.share((200, 120, 40)), 0.25)

    def test_far_eye_point_on_the_wall_is_no_eye(self):
        self.assertIn(self.share((30, 100, 190), (45, 100)), (None, 0.0))


class UsedFrames(unittest.TestCase):
    def test_only_the_first_frames_are_read(self):
        import cv2, tempfile
        with tempfile.TemporaryDirectory() as d:
            w = cv2.VideoWriter(d + '/a.mp4', cv2.VideoWriter_fourcc(*'mp4v'), 24, (64, 64))
            for i in range(20):
                w.write(np.full((64, 64, 3), i * 10, np.uint8))
            w.release()
            self.assertEqual(len(S.frames(d + '/a.mp4', use=8)[1]), 8); self.assertEqual(len(S.frames(d + '/a.mp4')[1]), 20)


if __name__ == '__main__':
    unittest.main()

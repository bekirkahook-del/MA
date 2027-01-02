"""python3 social/studio/motion/test_motion.py  -- no model files needed, runs in seconds."""
import os, sys, unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    import torch
except ImportError:
    print('SKIP needs torch'); sys.exit(0)
from motion import color as K, fastconv as C, sampler as S
import numpy as np


class Sampler(unittest.TestCase):
    def test_grid(self):
        self.assertEqual(S.grid(704, 1280, 121), (31, 80, 44))
        for bad in ((700, 1280, 121), (704, 1280, 120)):
            with self.assertRaises(ValueError):
                S.grid(*bad)

    def test_fit_frames(self):
        self.assertEqual([S.fit_frames(n) for n in (1, 17, 18, 72, 73, 500)], [17, 17, 21, 73, 73, 121])
        self.assertTrue(all(S.fit_frames(n) % 4 == 1 and S.fit_frames(n) >= n for n in range(1, 122)))

    def test_still_tokens_are_time_zero(self):
        t = S.token_times(757, (3, 8, 4))
        self.assertEqual(t.shape, (1, 24))
        self.assertTrue((t[0, :8] == 0).all() and (t[0, 8:] == 757).all())

    def test_perfect_model_gives_the_exact_clip(self):
        g = torch.Generator().manual_seed(1)
        target = torch.randn(1, 4, 3, 8, 4, generator=g); still = target[:, :, :1].clone(); seen = []

        def oracle(x, times):                       # velocity = noise - clean, read back from x at this time
            s = float(times[0, -1]) / 1000; seen.append(times[0, -1].item())
            self.assertTrue(torch.equal(x[:, :, :1], still))        # the still is never noised
            return (x - target) / s

        out = S.sample(oracle, still, (3, 8, 4), torch.Generator().manual_seed(2))
        self.assertTrue(torch.allclose(out, target, atol=1e-4))
        self.assertEqual(seen, [1000, 757, 522])

    def test_still_survives_a_bad_model(self):
        still = torch.ones(1, 4, 1, 8, 4)
        out = S.sample(lambda x, t: torch.randn_like(x) * 9, still, (3, 8, 4), torch.Generator().manual_seed(3))
        self.assertTrue(torch.equal(out[:, :, :1], still))

    def test_same_seed_same_clip(self):
        still = torch.zeros(1, 4, 1, 8, 4); f = lambda x, t: x * 0.5
        a, b, c = (S.sample(f, still, (3, 8, 4), torch.Generator().manual_seed(s)) for s in (5, 5, 6))
        self.assertTrue(torch.equal(a, b)); self.assertFalse(torch.equal(a, c))


class FastConv(unittest.TestCase):
    def test_same_numbers_as_conv3d(self):
        for k, p in (((3, 3, 3), 1), ((3, 1, 1), 0), ((1, 1, 1), 0), ((1, 3, 3), 1)):
            c = torch.nn.Conv3d(6, 5, k, padding=(0, p, p)); x = torch.randn(1, 6, 7, 10, 8)
            with torch.no_grad():
                self.assertTrue(torch.allclose(C.stacked(x, c.weight, c.bias, p, p), c(x), atol=1e-5), k)

    def test_real_layer_with_and_without_memory(self):
        try:
            from diffusers.models.autoencoders.autoencoder_kl_wan import WanCausalConv3d
        except ImportError:
            self.skipTest('needs diffusers')
        c = WanCausalConv3d(6, 5, 3, padding=1); x = torch.randn(1, 6, 4, 10, 8)
        with torch.no_grad():
            want = [c(x), c(x, x[:, :, :1]), c(x, x[:, :, :2])]
            self.assertEqual(C.speed_up(torch.nn.Sequential(c)), 1)
            got = [c(x), c(x, x[:, :, :1]), c(x, x[:, :, :2])]
        for a, b in zip(want, got):
            self.assertEqual(a.shape, b.shape); self.assertTrue(torch.allclose(a, b, atol=1e-5))


class Pixels(unittest.TestCase):
    def test_same_picture_as_diffusers(self):
        """Our CPU decoder against the original, on a tiny random network with the real one's layout."""
        try:
            from diffusers import AutoencoderKLWan
        except ImportError:
            self.skipTest('needs diffusers')
        from motion.pixels import Decoder
        torch.manual_seed(0)
        v = AutoencoderKLWan(base_dim=8, decoder_base_dim=8, z_dim=4, dim_mult=[1, 2, 4, 4], num_res_blocks=2,
                             temperal_downsample=[False, True, True], is_residual=True, in_channels=12, out_channels=12,
                             patch_size=2, scale_factor_temporal=4, scale_factor_spatial=16,
                             latents_mean=[0.] * 4, latents_std=[1.] * 4).eval()
        z = torch.randn(1, 4, 4, 6, 4)
        with torch.no_grad():
            want = v.decode(z, return_dict=False)[0][0].transpose(0, 1)
        d = Decoder(v, torch.float32)
        got = torch.stack(list(d(z)))
        self.assertEqual(got.shape, want.shape)                               # 1 + 4 x 3 frames
        self.assertLess((got - want).abs().max().item(), 1e-4)
        self.assertGreater(want.std().item(), 0.1)                            # not two blank clips agreeing
        self.assertTrue(torch.equal(torch.stack(list(d(z))), got))            # no memory left from the last clip


class StillEcho(unittest.TestCase):
    def setUp(self):
        try:
            from diffusers import WanTransformer3DModel
        except ImportError:
            self.skipTest('needs diffusers')
        torch.manual_seed(0)
        self.net = WanTransformer3DModel(patch_size=(1, 2, 2), num_attention_heads=2, attention_head_dim=12, in_channels=4,
                                         out_channels=4, text_dim=16, freq_dim=32, ffn_dim=32, num_layers=2).eval()
        self.shape = (3, 8, 4)
        x, words = torch.randn(1, 4, 3, 8, 4), torch.randn(1, 5, 16)

        def run():
            with torch.no_grad():
                return self.net(hidden_states=x, timestep=S.token_times(757, self.shape), encoder_hidden_states=words,
                                return_dict=False)[0]
        self.run_ = run

    def test_no_echo_is_the_stock_network(self):
        from motion import echo as E
        want = self.run_(); E.listen(self.net, E.patches(self.shape), 0)
        self.assertTrue(torch.allclose(self.run_(), want, atol=1e-5))

    def test_echo_equals_a_louder_still(self):
        """Listing the still's patches n more times must equal adding log(1 + n) to their attention scores."""
        from motion import echo as E
        plain = self.run_(); where = E.patches(self.shape)
        E.listen(self.net, where, 3); got = self.run_()

        class Biased(E.Echo):
            def __call__(self, attn, x, encoder_hidden_states=None, attention_mask=None, rotary_emb=None):
                m = torch.zeros(x.shape[1], x.shape[1]); m[:, where] = float(np.log(4))
                return super().__call__(attn, x, None, m, rotary_emb)
        for b in self.net.blocks:
            b.attn1.processor = Biased(where, 0)
        self.assertTrue(torch.allclose(got, self.run_(), atol=1e-5))
        self.assertFalse(torch.allclose(got, plain, atol=1e-3))

    def test_patches_in_a_box(self):
        from motion import echo as E
        self.assertEqual(E.patches((3, 8, 4)).tolist(), list(range(8)))                      # 4 rows x 2 columns
        self.assertEqual(E.patches((3, 8, 4), (0.5, 0.0, 1.0, 0.5)).tolist(), [1, 3])
        self.assertEqual(len(E.patches((3, 8, 4), (0.1, 0.1, 0.11, 0.11))), 1)               # never empty


class Color(unittest.TestCase):
    """A made-up street: blotchy backdrop that slowly slides, a dark coat that grows like someone running closer."""

    def setUp(self):
        try:
            import cv2
        except ImportError:
            self.skipTest('needs cv2')
        r = np.random.default_rng(0)
        wide = cv2.resize(r.integers(30, 230, (48, 40, 3), np.uint8), (640, 768), interpolation=cv2.INTER_CUBIC)

        def scene(i, n=30):
            f = wide[10:490, 10 + i:282 + i].copy(); k = 30 + 3 * i
            f[240 - k:240 + 2 * k, 136 - k // 2:136 + k // 2] = (20, 24, 40)
            return f
        self.clip = [scene(i) for i in range(30)]
        self.err = lambda a, b: float(np.abs(a.astype(float) - b.astype(float)).mean())

    @staticmethod
    def dim(f, k):
        return (255 * (f / 255.0) ** (1 + k)).round().astype(np.uint8)

    def worst(self, bad):
        out = K.hold(bad); self.assertEqual(len(out), len(bad)); self.assertTrue(np.array_equal(out[0], self.clip[0]))
        return max(self.err(o, c) for o, c in zip(out, self.clip)), max(self.err(o, c) for o, c in zip(bad, self.clip))

    def test_slow_slide_is_undone(self):
        got, was = self.worst([self.dim(f, 0.6 * i / 29) for i, f in enumerate(self.clip)])
        self.assertGreater(was, 20); self.assertLess(got, 0.35 * was)

    def test_jump_on_frame_two_is_undone(self):
        got, was = self.worst([self.clip[0]] + [self.dim(f, 0.5) for f in self.clip[1:]])
        self.assertLess(got, 0.35 * was)

    def test_dip_and_back_is_undone(self):
        got, was = self.worst([self.dim(f, 0.7 * np.exp(-((i - 14) / 5) ** 2)) for i, f in enumerate(self.clip)])
        self.assertLess(got, 0.35 * was)

    def test_clean_take_with_a_growing_dark_coat_stays(self):
        self.assertLess(self.worst(self.clip)[0], 2.0)

    def test_black_and_hue_stay_and_darker_stays_darker(self):
        ramp = np.repeat(np.arange(256, dtype=np.uint8)[None, :, None], 3, 2)
        for fix in K.LIMIT:
            out = K.undo(ramp, fix)[0, :, 0].astype(int)
            self.assertEqual(out[0], 0); self.assertTrue((np.diff(out) >= 0).all())
        red = np.full((4, 4, 3), (190, 30, 40), np.uint8); lab = K._lab(red)[0, 0]
        new = K._lab(K.undo(red, (0.1, 0)))[0, 0]
        self.assertAlmostEqual(np.arctan2(*lab[1:]), np.arctan2(*new[1:]), delta=0.05)

    def test_one_colour_that_turned_comes_back(self):
        import cv2
        def paint(f, i, rgb):
            f = f.copy(); cv2.circle(f, (60, 90 + i), 34, rgb, -1); return f       # a red ball, no other red around
        good = [paint(f, i, (200, 25, 40)) for i, f in enumerate(self.clip)]
        bad = good[:1] + [paint(f, i + 1, (165, 60, 20)) for i, f in enumerate(self.clip[1:])]
        out = K.hold(bad)
        for i in (3, 15, 29):
            self.assertLess(self.err(out[i][70 + i:110 + i, 40:80], good[i][70 + i:110 + i, 40:80]), 15)      # was 30
        self.assertLess(self.err(out[29][300:], good[29][300:]), 3.0)              # and the rest is left alone

    def test_nothing_left_to_follow_keeps_the_last_fix(self):
        r = np.random.default_rng(1); noise = [r.integers(0, 255, self.clip[0].shape, np.uint8) for _ in range(4)]
        self.assertEqual(len(K.hold(self.clip[:3] + noise)), 7)

    def test_short_takes(self):
        self.assertEqual([len(K.hold(self.clip[:n])) for n in (0, 1, 2, 3)], [0, 1, 2, 3])


class Command(unittest.TestCase):
    def test_the_unsettled_opening_is_made_and_thrown_away(self):
        from motion.__main__ import lengths
        for want in (17, 37, 41, 77):
            make, drop = lengths(want)
            self.assertEqual((make - 1) % 4, 0); self.assertEqual(drop, 7); self.assertGreaterEqual(make - drop, want)
        self.assertEqual(lengths(121), (121, 0))                 # already the longest take: nothing to spare
        self.assertEqual(lengths(118), (121, 3))
        self.assertEqual(lengths(41, 0), (41, 0))

    def test_bad_input_fails_before_any_weights_load(self):
        from motion.__main__ import main
        with self.assertRaises(ValueError):
            main(['x.png', 'y.mp4', '--prompt', 'p', '--size', '540x960'])
        with self.assertRaises(SystemExit):
            main(['/no/such.png', 'y.mp4', '--prompt', 'p'])


if __name__ == '__main__':
    unittest.main()

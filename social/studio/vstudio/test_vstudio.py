"""python3 social/studio/vstudio/test_vstudio.py     (about 15 s, no render, no network, no credits)"""
import importlib.util, json, os, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import engine, layout, picker, pipeline, preflight, voice  # noqa: E402

SQUAD = os.path.normpath(os.path.join(HERE, '..', '..', 'godsquad'))
F = lambda *items: {'fails': [{'item': i} for i in items]}


class Verdict(unittest.TestCase):
    def test_noise_band_asks_for_a_second_judge(self):
        self.assertEqual(pipeline.verdict([('a', [F('C1', 'C2', 'E1')])])[0], 'judge again')      # 85
        self.assertEqual(pipeline.verdict([('a', [F('C1')])])[0], 'post')                         # 95
        self.assertEqual(pipeline.verdict([('a', [F('A1', 'B2', 'C1', 'C2', 'C3', 'D1', 'E3')])])[0], 'fix')

    def test_truth_items_are_never_averaged_away(self):
        self.assertEqual(pipeline.combine([F('A1', 'C1'), F()]), 92.5)      # A1 counts for both, C1 for one
        self.assertEqual(pipeline.combine([F('C1'), F('C1')]), 95)

    def test_best_build_posts_even_if_the_fix_made_it_worse(self):
        a, b = [F('C1', 'C2', 'E1'), F('C1', 'C2', 'E1', 'E3')], [F('A1', 'B2', 'C2', 'D1', 'E3', 'C1', 'C3')]
        act, build, score, _ = pipeline.verdict([('first', a), ('second', b)])
        self.assertEqual((act, build, score), ('post', 'first', 82.5))

    def test_two_judged_builds_under_the_bar_hold(self):
        bad = [F('A1', 'B2', 'C2', 'D1', 'E3', 'C1', 'C3')]
        self.assertEqual(pipeline.verdict([('a', bad), ('b', bad)])[0], 'hold')
        self.assertEqual(pipeline.verdict([('a', bad), ('b', [])])[0], 'judge')

    def test_points_match_the_rubric(self):
        self.assertEqual(sum(preflight.POINTS.values()), 100)

    def test_judge_answers_are_checked(self):
        with tempfile.TemporaryDirectory() as d:
            json.dump({'voice': {'file': 'vo.mp3'}}, open(os.path.join(d, 'spec.json'), 'w'))
            with self.assertRaises(SystemExit):
                pipeline.save_judge(d, '{"fails": [{"item": "Z9"}]}')
            b, n, pts = pipeline.save_judge(d, 'Here you go: {"fails": [{"item": "C1", "why": "x"}]}')
            self.assertEqual((n, pts), (1, 95))
            self.assertEqual(len(pipeline.judges_of(d, b)), 1)


class Next(unittest.TestCase):
    """The line must be resumable from the folder alone."""
    def run_to(self, d, **k):
        return pipeline.status(d, analyze=lambda p: {'score_max': k.get('score', 97), 'fails': [], 'voice_credits_est': 300})[0]

    def test_every_stage_in_order(self):
        with tempfile.TemporaryDirectory() as d:
            put = lambda n, v='x': open(os.path.join(d, n), 'w').write(v)
            self.assertEqual(self.run_to(d), 'SPEC')
            put('spec.json', json.dumps({'voice': {'file': 'vo.mp3', 'words': 'words.json'}, 'out': 'out/v.mp4'}))
            self.assertEqual(self.run_to(d, score=80), 'FIX SPEC')
            self.assertEqual(self.run_to(d), 'VOICE')
            put('vo.mp3'); self.assertEqual(self.run_to(d), 'WORDS')
            put('words.json', '[]'); self.assertEqual(self.run_to(d), 'BUILD')
            os.makedirs(os.path.join(d, 'out')); put('out/v.mp4')
            spec = json.load(open(os.path.join(d, 'spec.json')))
            b = pipeline.keep_build(d, spec, os.path.join(d, 'out/v.mp4'))
            put('out/v.report.json', json.dumps({'build': b}))
            self.assertEqual(self.run_to(d), 'JUDGE')
            pipeline.save_judge(d, json.dumps(F('C1', 'C2', 'E1'))); self.assertEqual(self.run_to(d), 'JUDGE')
            pipeline.save_judge(d, json.dumps(F('C1'))); self.assertEqual(self.run_to(d), 'POST')
            spec['tail'] = 1; put('spec.json', json.dumps(spec))
            self.assertEqual(self.run_to(d), 'BUILD')            # an edited spec is a new build
            pipeline.posted(d, ['tiktok=1']); self.assertEqual(self.run_to(d), 'POST')   # Dec 27: half-scheduled is not done
            pipeline.posted(d, ['instagram=2', 'facebook=3']); self.assertEqual(self.run_to(d), 'DONE')


class Hearing(unittest.TestCase):
    W = staticmethod(lambda s: [[w, i, i + .5] for i, w in enumerate(s.split())])

    def test_real_misses_are_caught(self):
        self.assertEqual(voice.misheard(self.W('an elite boutique pays'), self.W('an the lead boutique pays'))[0][:2], ('elite', 'the lead'))
        self.assertTrue(voice.misheard(self.W('my DCF. One tab. Named final'), self.W('my DCF. Named final')))

    def test_same_sound_is_not_a_miss(self):
        for a, b in [('about a hundred sixty K', 'about $160K'), ('forty-two states', '42 states'), ('try M and A Prep dot com', 'try MNA prep.com'),
                     ('ten percent', '10%'), ('he checked it', 'he check it'), ('a dead pan face', 'a deadpan face'),
                     ('Twelve oh one. A photo', '12:01. A photo'), ('Twelve oh one.', '1201.'), ('Eleven forty p.m.', '11:40 p.m.')]:
            self.assertEqual(voice.misheard(self.W(a), self.W(b)), [], (a, b))

    def test_ratchet_hears_acronyms_and_bereal(self):
        """Ep 9 v2, Dec 28: a perfect read scored voice_match 0.953 because the script's "M D" and "Be Real" came back
        as Whisper's "MD" and "B Real"."""
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        import ratchet
        for a, b in [('the M D. Sir', 'the MD, sir'), ('His Be Real: the printer.', 'His B Real, the printer.'),
                     ('His Be Real:', 'his BeReal')]:
            self.assertEqual(ratchet._norm_words(a), ratchet._norm_words(b), (a, b))
        self.assertEqual(ratchet._norm_words('I am M and A'), ['i', 'am', 'm', 'and', 'a'])


class Layout(unittest.TestCase):
    def test_card_over_a_chin_is_solved_by_the_crop(self):
        shot = {'type': 'still', 'img': 'hopeful-phone-sunrise.jpg', 'move': 'push', 'face': [.18, .29, .87, .645]}
        obs = [(1055, 1421, 'cta card', 70, 951, 0, 3)]
        self.assertTrue(layout.overlaps(shot, 0, 3, obs))
        self.assertIn('kept clear', layout.solve(shot, 0, 3, obs))
        self.assertFalse(layout.overlaps(shot, 0, 3, obs))
        self.assertLessEqual(shot['frame'][0], layout.MAX_FRAME)

    def test_cards_end_above_the_app_ui(self):
        p, note = layout.fit_card('text', {'lines': [[w, 74, '#ffffff'] for w in ('one', 'two', 'three', 'four', 'five', 'six')], 'zone': 'lower'})
        self.assertLessEqual(layout.card_box('text', p)[3], layout.UI_BOTTOM)

    def test_every_library_still_has_a_sane_face(self):
        d = layout.db(); lib = os.path.dirname(layout.FACES_JSON)
        for f, r in d['_faces'].items():
            self.assertTrue(os.path.exists(os.path.join(lib, f)), f)
            if r.get('box'):
                x0, y0, x1, y1 = r['box']
                self.assertTrue(0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1, f)
        pics = {f for f in os.listdir(lib) if f.endswith(('.jpg', '.png'))}
        self.assertEqual(pics - set(d['_faces']), set(), 'new still without a face row: vstudio faces <still>')


class Overlay(unittest.TestCase):
    """Each segment passes its own short list of captions and cards, and one worker draws many segments. Dec 21: layers
    were cached by list position, so "Michigan" was drawn as "North Carolina" and every QA check still passed."""
    def test_one_worker_never_reuses_another_segments_text(self):
        import numpy as np
        cap = lambda t: [(0, 2, t, set())]
        card = lambda t: [(0, 2, 'text', {'lines': [[t, 96, 'yel']], 'zone': 'lower'})]
        a, b = engine.overlay_at(1, cap('Michigan'), []), engine.overlay_at(1, cap('Texas'), [])
        self.assertFalse(a[:4] == b[:4] and np.array_equal(a[4], b[4]), 'caption reused')
        a, b = engine.overlay_at(1, [], card('MI 5 of 8')), engine.overlay_at(1, [], card('NC 7 of 8'))
        self.assertFalse(a[:4] == b[:4] and np.array_equal(a[4], b[4]), 'card reused')
        self.assertIs(engine.overlay_at(1.1, [], card('NC 7 of 8')), b)         # same text is still cached


class Cards(unittest.TestCase):
    KINDS = [('cta', {'lines': ['Comment "PREP" for the course', 'mnaprep.com']}), ('cta', {'lines': ['a', 'mnaprep.com/play', 'c'], 'line_at': [0, .3]}),
             ('cta', {}), ('text', {'lines': [['42', 140, 'grey']], 'zone': 'lower'}), ('hook', {'lines': ['one', 'two']}),
             ('rank', {'rank': 'T-6', 'name': 'Cornell (Dyson)', 'zone': 'lower'}),
             ('chat', {'title': 'the boys', 'msgs': [['Jake', 'WE SIGNED'], ['Ryan', 'a lease??'], ['Marcus', 'bro is SO cooked']], 'step': .6}),
             ('note', {'lines': ["Let's talk", 'this weekend.'], 'sign': '- M', 'size': 50})]

    def test_chat_types_in_one_bubble_at_a_time(self):
        """Ep 10: the chat card was cached as 'static' after 0.25 s, so later bubbles never showed."""
        import numpy as np
        p = {'title': 't', 'msgs': [['Jake', 'a'], ['Ryan', 'b'], ['M', 'c']], 'step': .6, 'zone': 'top'}
        engine._OV.clear()
        f = [engine.overlay_at(t, [], [(0, 3, 'chat', p)]) for t in (0.4, 1.5)]
        self.assertGreater(f[1][3] - f[1][1], f[0][3] - f[0][1], 'the thread grows as bubbles arrive')

    def test_tighten_holds_a_pause_after_a_named_word(self):
        import numpy as np
        x = np.zeros(int(5 * voice.SR), np.float32)
        w = [['Good', 0, .3], ['Jake.', .4, .8], ['Six', 2.4, 2.8], ['a.m.', 4.0, 4.4]]
        _, out = voice.tighten(x, w, .45, .3, hold={'Jake.': 1.0})
        self.assertAlmostEqual(out[2][1] - out[1][2], 1.0, 2)      # held
        self.assertAlmostEqual(out[3][1] - out[2][2], 0.3, 2)      # the rest still tightened

    def test_a_cached_card_always_equals_a_fresh_one(self):
        """The 2-line end card froze its picture before the last line landed (found by text_check, Dec 21)."""
        import numpy as np
        for kind, p in self.KINDS:
            p = {**p, 'zone': p.get('zone') or engine.gfx.ZONE_DEFAULT[kind]}
            cards = [(0, 3, kind, p)]
            engine._OV.clear()
            for k in range(0, 75, 6):
                got = engine.overlay_at(k / 30, [], cards)
                keep = dict(engine._OV); engine._OV.clear()
                want = engine.overlay_at(k / 30, [], cards)
                engine._OV.clear(); engine._OV.update(keep)
                same = (got is None) == (want is None) and (got is None or (got[:4] == want[:4] and np.abs(got[4].astype(int) - want[4]).max() < 12))
                self.assertTrue(same, f'{kind} at {k / 30:.2f}s')

    def test_rank_names_keep_air_inside_the_card(self):
        import numpy as np
        for extra, top in (({}, 1090), ({'stack': 0}, 1236)):
            im = engine.gfx.card_rank(1, '#1', 'Penn (Wharton) School of Business', zone='lower', opaque=True, header='U.S. NEWS 2027 · UNDERGRAD BUSINESS LIST', source='via Poets&Quants, Sept 2026 · ties share a rank now', **extra)
            a = np.asarray(im.convert('RGB')).astype(int)
            self.assertFalse((a[top:1384, 912:930].min(axis=2) > 170).any(), f'text touches the border {extra}')


class Preflight(unittest.TestCase):
    """The specs the critics really scored: the checker must agree on the good one and the bad one."""
    def test_known_good_and_bad(self):
        good = preflight.analyze(os.path.join(SQUAD, '2026-12-21/v2/spec.json'))
        bad = preflight.analyze(os.path.join(SQUAD, '2026-12-21/v1/spec-r0.json'), auto=False)
        self.assertGreaterEqual(good['score_max'], preflight.GATE)              # critic: 92
        self.assertLessEqual(bad['score_max'], 80)                              # critic: 72
        self.assertLessEqual({'A5', 'C1', 'C3', 'E3', 'F2'}, {f['item'] for f in bad['fails']})


class TextOnScreen(unittest.TestCase):
    CARD = {'lines': [['DEV, ROOMMATE', 60, 'yel'], ['said "gym in 5" last night', 38, 'white']], 'zone': 'lower', 'hide_captions': False}

    def film(self, caps, cards, path):
        import numpy as np, subprocess
        W, H = engine.W, engine.H
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-',
                              '-vf', 'scale=out_color_matrix=bt709', '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '16', '-pix_fmt', 'yuv420p', path],
                             stdin=subprocess.PIPE)
        engine._OV.clear()
        for k in range(36):
            f = np.full((H, W, 3), 120, np.uint8); ov = engine.overlay_at(k / 24, caps, cards)
            if ov is not None:
                x0, y0, x1, y1, rgb, inv = ov
                f[y0:y1, x0:x1] = np.clip(rgb + f[y0:y1, x0:x1].astype(int) * inv / 255, 0, 255)
            p.stdin.write(f.tobytes())
        p.stdin.close(); p.wait(); engine._OV.clear()

    @unittest.skipUnless(importlib.util.find_spec('cv2'), 'needs OpenCV (cv2); skipped where it is not installed')
    def test_a_right_card_passes_and_a_wrong_word_fails(self):
        """Ep 10: the rims of yellow letters read as a wrong card. A really wrong name must still be caught."""
        import tempfile, os
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'a.mp4'); card = [(0, 1.5, 'text', self.CARD)]
            self.film([], card, p)
            self.assertEqual(engine.text_check(p, [], card, 24, 1.5), [])
            for name in ('TYLER, ROOMMATE', 'DEV, ROOMMATES', 'BEN, ROOMMATE', 'DEB, ROOMMATE'):
                other = [(0, 1.5, 'text', {**self.CARD, 'lines': [[name, 60, 'yel'], self.CARD['lines'][1]]})]
                self.assertTrue(engine.text_check(p, [], other, 24, 1.5), name)
            caps = [(0, 1.5, 'Nobody cares.', 'Nobody')]
            self.film(caps, [], p)
            self.assertEqual(engine.text_check(p, caps, [], 24, 1.5), [])
            self.assertTrue(engine.text_check(p, [(0, 1.5, 'Nobody knows.', 'Nobody')], [], 24, 1.5))


class Speaker(unittest.TestCase):
    def test_lips_stop_with_the_sound(self):
        import numpy as np, wave
        a = np.zeros(16000 * 2); a[4000:9600] = .2 * np.sin(np.arange(5600) * .1)      # sound from 0.25 to 0.60 s
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'v.wav')
            with wave.open(p, 'wb') as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes((a * 32767).astype(np.int16).tobytes())
            got = engine.voice.real_ends([['a', .25, .4], ['mouth.', .4, 1.1], ['x', 1.3, 1.5]], p)
        self.assertEqual(got[0], ['a', .25, .4])                      # sound to its very end: untouched
        self.assertTrue(.6 <= got[1][2] <= .66, got)                  # ran on into silence: pulled back
        self.assertEqual(got[2], ['x', 1.3, 1.5])                     # no sound found: leave it alone

    def test_the_named_face_talks_not_the_biggest(self):
        """Ep 10: sleeping Dev's face was bigger, so he said Jake's line. Three of four judges missed it."""
        import types
        sys.path.insert(0, os.path.join(engine.STUDIO, 'talk'))
        import lips
        face = lambda *b: types.SimpleNamespace(bbox=b)
        jake, dev = face(370, 285, 665, 440), face(150, 560, 640, 850)
        self.assertIs(lips.pick_face([dev, jake], [.37, .285, .665, .44], 1000, 1000), jake)
        with self.assertRaises(SystemExit):          # only the wrong face is seen: stop, never use it
            lips.pick_face([dev], [.37, .285, .665, .44], 1000, 1000)


class HearingTail(unittest.TestCase):
    def test_the_spec_can_ask_for_a_quiet_spot(self):
        """Ep 10: the h of "pen hovers" was lost under the beat in half of the builds."""
        got = []
        keep = engine.mix_audio, engine.voice.hear
        engine.mix_audio = lambda *a: got.append(list(a[6])) or -14.0
        engine.voice.hear = lambda path, words, cache: []
        try:
            r = engine.clear_mix({'dips': [[3.38, 4.6, .35]]}, 'v', 9, [], None, 'o', [['a', 0, 1]], '/tmp', log=lambda *_: None)
        finally:
            engine.mix_audio, engine.voice.hear = keep
        self.assertEqual(got, [[(3.38, 4.6, .35)]])
        self.assertEqual(r['dips'], [[3.38, 4.6, .35]])

    def test_words_heard_after_the_voice_ended_do_not_count(self):
        words, rounds = [['Four', 28.1, 28.4], ['words.', 28.5, 29.27]], []
        keep = engine.mix_audio, engine.voice.hear
        engine.mix_audio = lambda *a: rounds.append(1) or -14.0
        engine.voice.hear = lambda path, w, cache: [] if path == 'v' else [('', 'good work', 29.27, 29.27)]
        try:
            r = engine.clear_mix({}, 'v', 31, [], None, 'o', words, '/tmp', log=lambda *_: None)
            self.assertEqual((r['mix_misses_left'], len(rounds)), ([], 1))
            engine.voice.hear = lambda path, w, cache: [('', 'extra', 29.27, 29.27)]      # in the voice file itself: a real fault
            self.assertTrue(engine.clear_mix({}, 'v', 31, [], None, 'o', words, '/tmp', log=lambda *_: None)['voice_misses'])
        finally:
            engine.mix_audio, engine.voice.hear = keep

    def test_an_extra_word_after_the_voice_is_timed_after_it(self):
        words = [['Four', 28.1, 28.4], ['words.', 28.5, 29.27]]
        got = engine.voice.misheard(words, words + [['Good', 29.3, 29.8], ['work.', 29.8, 29.8]])
        self.assertEqual(got, [('', 'good work', 29.27, 29.27)])
        got = engine.voice.misheard(words, [words[0], ['big', 28.41, 28.45], words[1]])
        self.assertEqual(got[0][2], 28.5)       # an extra word in between still counts


class CaptionHeight(unittest.TestCase):
    def test_a_caption_does_not_leak_over_a_cut(self):
        """Ep 10: "all night for 3 words?" flashed for 3 frames on the next shot after the hook card left."""
        words = [['all', 1.0, 1.3], ['night?', 1.3, 2.0], ['Three', 2.7, 3.0], ['a.m.', 3.0, 3.6]]
        self.assertAlmostEqual(engine.chunk_captions(words, {}, 5.0)[0][1], 2.7)
        self.assertAlmostEqual(engine.chunk_captions(words, {}, 5.0, [2.5])[0][1], 2.5)
        self.assertAlmostEqual(engine.chunk_captions(words, {}, 5.0, [1.6])[0][1], 2.7)   # still being said: stays

    def test_a_shot_can_lift_its_captions_off_a_second_face(self):
        """Ep 10: "He tells his roommate." ran across the sleeping roommate's eyes."""
        self.assertEqual(engine.cap_zone({'cap_zone': 'mid'}, {}), 'mid')
        self.assertEqual(engine.cap_zone({}, {'captions': {'zone': 'top'}}), 'top')
        self.assertEqual(engine.cap_zone({}, {}), 'lower')
        self.assertEqual(layout.cap_order('mid'), ('mid', 'lower', 'top'))
        caps = [(0, 2, 'He tells his roommate.', [])]; box = {}
        for z in ('lower', 'mid'):
            engine.CAP_PREF = z; engine._OV.clear()
            box[z] = engine.overlay_at(1.0, caps, [])[1:4:2]
            y0, y1, *_ = layout.obstacles(0, 2, [], caps, z)[0]
            self.assertTrue(y0 - 12 <= box[z][0] and box[z][1] <= y1 + 12, (z, box[z], (y0, y1)))
        engine.CAP_PREF = 'lower'; engine._OV.clear()
        self.assertGreater(box['lower'][0] - box['mid'][1], 150)


class CardsFinish(unittest.TestCase):
    def test_every_card_is_cached_only_when_its_pop_in_is_over(self):
        """The title card used to freeze at 70% strength: cached at 0.25 s, animating until 0.5 s."""
        import numpy as np
        for kind, params in (('doc', dict(name='EP. 10', latin='Analysta', place='3 AM', zone='top')),
                             ('text', dict(lines=[['SIGNED.', 60, '#ffd400']], zone='top'))):
            engine._OV.clear()
            engine.overlay_at(engine.POP.get(kind, .25) + .01, [], [(0, 4, kind, params)])
            got = engine.overlay_at(2.0, [], [(0, 4, kind, params)])
            a = np.asarray(engine.gfx.CARDS[kind](2.0, **params)).astype(int)
            x0, y0, x1, y1, rgb, inv = got
            self.assertEqual(int(np.abs((255 - inv[..., 0].astype(int)) - a[y0:y1, x0:x1, 3]).max()), 0, kind)


class Workers(unittest.TestCase):
    def test_helpers_start_fresh_never_as_a_copy(self):
        """A forked helper next to the running word check froze the Ep 10 build for good."""
        with engine.workers(1) as ex:
            self.assertEqual(ex._mp_context.get_start_method(), 'spawn')
            self.assertEqual(ex.submit(abs, -3).result(timeout=60), 3)
        src = open(engine.__file__).read()
        self.assertEqual(src.count('ProcessPoolExecutor('), 1, 'use workers(), not a bare pool')


class WarpGate(unittest.TestCase):
    """Mess is judged next to movement: numbers are real clips measured on Dec 25, 2026."""

    def fails(self, warp, own):
        got = []; keep = preflight._clip_motion; preflight._clip_motion = lambda f: (warp, own)
        try:
            preflight._warp_gate([{'type': 'clip', 'src': os.path.abspath(__file__)}, {'type': 'still'}], '', lambda *a: got.append(a), None)
        finally:
            preflight._clip_motion = keep
        return len(got)

    def test_a_clean_run_passes(self):
        self.assertEqual(self.fails(5.84, 6.05), 0)          # MiniMax H3, real run cycle
        self.assertEqual(self.fails(3.11, 2.71), 0)          # our LTX run

    def test_mess_without_movement_fails(self):
        self.assertEqual(self.fails(2.37, 1.43), 1)          # md-shadow-falls
        self.assertEqual(self.fails(5.84, 1.0), 1)

    def test_calm_clips_pass(self):
        self.assertEqual(self.fails(1.6, 0.2), 0)


class Act(unittest.TestCase):
    def test_a_mood_he_cannot_play_is_flagged_and_a_real_one_is_not(self):
        src = os.path.join(SQUAD, '2026-12-21', 'v2', 'spec.json')
        spec = json.load(open(src)); d = os.path.dirname(src)
        for mood, flagged in (('smuggg', False), ('zzz', True), ('dead tired', False)):
            spec['shots'][0]['act'] = mood
            with tempfile.NamedTemporaryFile('w', suffix='.json', dir=d, delete=False) as f:
                json.dump(spec, f)
            try:
                r = preflight.analyze(f.name)
            finally:
                os.remove(f.name)
            self.assertEqual(any(w['item'] == 'ACT' and 'mood' in w['msg'] for w in r['warns']), flagged, mood)


class Picker(unittest.TestCase):
    TAGS = {'formats': {'v1': {'good': '', 'bad': '', 'new': ''}},
            'posts': [{'slug': f'g{i}', 'slot': 'v1', 'format': 'good'} for i in range(3)] + [{'slug': f'b{i}', 'slot': 'v1', 'format': 'bad'} for i in range(4)]}

    def test_reads_the_board(self):
        v = picker.views('| 2026-12-18 | **gs-x (APOLLO V1, critic 85)** | TikTok | t | 131 | 7 |\n| 2026-12-18 | **gs-x** | IG reel | t | 397 | 5 |\n'
                         '| 2026-12-19 | gs-x (update ~48 h) | all | t | 1294 | 2 |\n| date | video | n | p | views |')
        self.assertEqual(v, {'gs-x': 1294})

    def test_good_beats_bad_and_new_still_gets_tries(self):
        seen = {**{f'g{i}': 1500 + i for i in range(3)}, **{f'b{i}': 250 + i for i in range(4)}}
        rows, pick = picker.rank('v1', self.TAGS, seen, '2026-12-22')
        share = {r['format']: r['share'] for r in rows}
        self.assertEqual(rows[0]['format'], 'good')
        self.assertGreater(share['new'], 5); self.assertLess(share['bad'], 10)
        self.assertEqual(pick, picker.rank('v1', self.TAGS, seen, '2026-12-22')[1])       # same day, same answer


class Capture(unittest.TestCase):
    def test_window_edges_fall_between_rows(self):
        import sitecap
        from PIL import Image, ImageDraw
        im = Image.new('RGB', (1080, 3000), (238, 241, 246)); d = ImageDraw.Draw(im)
        for y in range(20, 2980, 90):
            for x in range(60, 1000, 24):
                d.rectangle((x, y, x + 12, y + 40), fill=(20, 30, 60))
        (a, b), h = sitecap.snap(im, [430, 1240], 1276)
        ok = sitecap.blank_rows(im)
        self.assertTrue(ok[a] and ok[b] and ok[a + h - 1] and ok[b + h - 1])
        self.assertLess(abs(a - 430) + abs(b - 1240), 120)



class Ahead(unittest.TestCase):
    def test_states(self):
        import tempfile, pipeline
        r = tempfile.mkdtemp()
        os.makedirs(os.path.join(r, '2026-01-01', 'v1')); os.makedirs(os.path.join(r, '2026-01-01', 'v2'))
        json.dump({'tiktok': '1', 'instagram': '2', 'facebook': '3'}, open(os.path.join(r, '2026-01-01', 'v1', 'posted.json'), 'w'))
        json.dump({'tiktok': '1'}, open(os.path.join(r, '2026-01-01', 'v2', 'posted.json'), 'w'))
        os.makedirs(os.path.join(r, '2026-01-02'))
        open(os.path.join(r, '2026-01-02', 'brief.md'), 'w').write('x')
        st = {(d, k): s for d, k, s in pipeline.ahead(r, '2026-01-01', 3)}
        self.assertEqual(st[('2026-01-01', 'v1')], 'done')
        self.assertEqual(st[('2026-01-01', 'v2')], 'part')
        self.assertEqual(st[('2026-01-02', 'v1')], 'brief')
        self.assertEqual(st[('2026-01-03', 'v2')], 'none')
        json.dump({'moved_to': '2026-01-03'}, open(os.path.join(r, '2026-01-01', 'v2', 'posted.json'), 'w'))
        self.assertEqual(dict(((d, k), s) for d, k, s in pipeline.ahead(r, '2026-01-01', 1))[('2026-01-01', 'v2')], 'moved->2026-01-03')

class Schedule(unittest.TestCase):
    """A restart between creates must leave the exact next call, never a silent half-post (Dec 23, Dec 27)."""
    def folder(self, root):
        d = os.path.join(root, '2026-12-29', 'v1'); os.makedirs(d)
        open(os.path.join(d, 'caption.txt'), 'w').write('Guess 17 x 24? \nline\nTry it free: mnaprep.com/math (link in bio)\n#a')
        json.dump({'title': 'T'}, open(os.path.join(d, 'spec.json'), 'w'))
        return d

    def test_resume_after_restart(self):
        import schedule
        with tempfile.TemporaryDirectory() as r:
            d = self.folder(r)
            self.assertEqual(schedule.next_step(d)[0], 'host')
            plan = schedule.write_plan(d, 'https://x/v.mp4')
            tt, ig = (json.loads(plan['calls'][n]['info']) for n in ('tiktok', 'instagram'))
            self.assertEqual(tt['publicationDate']['dateTime'], '2026-12-29T12:00:00')
            self.assertEqual(ig['publicationDate']['dateTime'], '2026-12-29T12:10:00')
            self.assertEqual(plan['calls']['tiktok']['date'], '2026-12-29T12:00:00-05:00')
            self.assertTrue(tt['tiktokData']['isAigc'] and ig['instagramData']['isAiGenerated'])
            self.assertNotIn('isAiGenerated', json.loads(plan['calls']['facebook']['info'])['facebookData'])   # FB label is in the file
            self.assertEqual(ig['firstCommentText'], 'mnaprep.com/math')
            self.assertEqual(tt['firstCommentText'], '')
            self.assertEqual(schedule.next_step(d)[0], 'tiktok')
            pipeline.posted(d, ['tiktok=1'])                    # ...worker restarts here...
            net, text = schedule.next_step(d)                   # a fresh session reads the folder alone
            self.assertEqual(net, 'instagram')
            self.assertIn('getScheduledPosts', text)            # duplicate check comes first
            with self.assertRaises(SystemExit):                 # no second upload of a different file
                schedule.write_plan(d, 'https://y/other.mp4')
            pipeline.posted(d, ['instagram=2', 'facebook=3'])
            self.assertIsNone(schedule.next_step(d)[0])

    def test_general_finance_skips_instagram(self):   # Bekir, Dec 31: IG = M&A Prep only, Facebook = everything
        import schedule
        with tempfile.TemporaryDirectory() as r:
            d = self.folder(r)
            json.dump({'title': 'Nvidia just had its worst day', 'mna_prep': False}, open(os.path.join(d, 'spec.json'), 'w'))
            self.assertEqual(list(schedule.write_plan(d, 'https://x/v.mp4')['calls']), ['tiktok', 'facebook'])
            pipeline.posted(d, ['tiktok=1'])
            self.assertEqual(schedule.next_step(d)[0], 'facebook')
            pipeline.posted(d, ['facebook=2'])
            self.assertIsNone(schedule.next_step(d)[0])
            self.assertEqual(pipeline.status(d)[0], 'DONE')
            self.assertEqual({k: s for _, k, s in pipeline.ahead(r, '2026-12-29', 1)}['v1'], 'done')

    def test_v2_slot(self):
        import schedule
        with tempfile.TemporaryDirectory() as r:
            d = os.path.join(r, '2026-12-29', 'v2'); os.makedirs(d)
            p = schedule.build_plan(d, 'u', caption='a\nmnaprep.com/play')
            self.assertEqual(json.loads(p['calls']['facebook']['info'])['publicationDate']['dateTime'], '2026-12-29T18:10:00')
            d2 = os.path.join(r, '2026-12-29', 'v2b'); os.makedirs(d2)   # Dec 28: a second V2 folder fell back to noon
            p = schedule.build_plan(d2, 'u', caption='a\nmnaprep.com/play')
            self.assertEqual(json.loads(p['calls']['tiktok']['info'])['publicationDate']['dateTime'], '2026-12-29T18:00:00')


class AheadSibling(unittest.TestCase):
    def test_extra_folder_counts(self):
        with tempfile.TemporaryDirectory() as r:
            a = os.path.join(r, '2026-01-01', 'v1'); b = a + '-math'
            os.makedirs(a); os.makedirs(b)
            json.dump({'tiktok': '1', 'instagram': '2', 'facebook': '3', 'moved_to': '2026-01-02'}, open(os.path.join(a, 'posted.json'), 'w'))
            json.dump({'tiktok': '4', 'instagram': '5', 'facebook': '6'}, open(os.path.join(b, 'posted.json'), 'w'))
            st = {(d, k): s for d, k, s in pipeline.ahead(r, '2026-01-01', 1)}
            self.assertEqual(st[('2026-01-01', 'v1')], 'done')



class SlotTaken(unittest.TestCase):
    """Dec 31: v2 brief read VOICE (~300 cr) though v2-sat already held 6 PM on all networks."""
    def test_sibling_holds_slot(self):
        with tempfile.TemporaryDirectory() as r:
            a = os.path.join(r, '2026-01-01', 'v2'); b = a + '-sat'
            os.makedirs(a); os.makedirs(b)
            json.dump({'tiktok': '4', 'instagram': '5', 'facebook': '6'}, open(os.path.join(b, 'posted.json'), 'w'))
            self.assertEqual(pipeline._slot_taker(a), 'v2-sat')
            self.assertEqual(pipeline._slot_taker(b), '')

    def test_moved_or_partial_does_not_hold(self):
        with tempfile.TemporaryDirectory() as r:
            a = os.path.join(r, '2026-01-01', 'v2'); b = a + '-x'
            os.makedirs(a); os.makedirs(b)
            json.dump({'tiktok': '4'}, open(os.path.join(b, 'posted.json'), 'w'))
            self.assertEqual(pipeline._slot_taker(a), '')


class Homophones(unittest.TestCase):
    """Jan 1: 'Champaign' voiced right, Whisper wrote 'champagne'; same sound is not a miss."""
    def test_same_sound_passes(self):
        import voice
        self.assertEqual(voice.misheard([['Urbana', 0, .5], ['Champaign,', .5, 1]], [['Urbana', 0, .5], ['champagne', .5, 1]]), [])
        self.assertTrue(voice.misheard([['Champaign', 0, 1]], [['chicago', 0, 1]]))


class RankboardFit(unittest.TestCase):
    """Dec 24 judge C1: a 6-row board slid under the fictional chip. Every board fits the safe band."""
    def test_fits_safe_band(self):
        import rankboard as r
        for n in range(1, 8):
            top, rh = r.fit(n)
            self.assertGreaterEqual(top, r.SAFE_TOP)
            self.assertLessEqual(top + 92 + 66 + n * (rh + max(12, rh // 7)), r.SAFE_BOT)


class TextCheckFrame(unittest.TestCase):
    """Dec 25: the on-screen text check sampled a caption's middle while a card was still popping in."""

    def test_skips_card_pop_in(self):
        import engine as E
        n = E.settled_frame(2.6, 4.6, [(2.6, 4.6, 'x', [])], [(3.44, 4.44, 'text', {})], 30)
        self.assertGreaterEqual(n / 30, 3.44 + 0.25)

    def test_middle_when_nothing_moves(self):
        import engine as E
        self.assertEqual(E.settled_frame(0, 2, [(0, 2, 'y', [])], [], 30), 30)


class QuietLine(unittest.TestCase):
    """KUBRICK Ep 11: Maya's take came back 25 dB under the narrator; QA only noticed after a full build."""
    def test_flags_the_quiet_speaker_only(self):
        import numpy as np
        import preflight
        sr = 8000
        rng = np.random.default_rng(0)
        x = np.concatenate([rng.normal(0, .1, sr * 2), np.zeros(sr), rng.normal(0, .005, sr * 2),
                            np.zeros(sr), rng.normal(0, .1, sr * 2), np.zeros(sr), rng.normal(0, .1, sr * 2)])
        w = lambda t, s: [[t + '.', s, s + 2]]
        words = [['Pencils', 0, .6], ['down,', .7, 1.3], ['noon.', 1.4, 2],
                 ['My', 3, 3.6], ['mom', 3.7, 4.3], ['her.', 4.4, 5],
                 ['He', 6, 6.6], ['promises', 6.7, 7.3], ['Sundays.', 7.4, 8],
                 ['It', 9, 9.6], ['is', 9.7, 10.3], ['not.', 10.4, 11]]
        q = preflight.quiet_lines(x, words, sr)
        self.assertEqual(len(q), 1)
        self.assertTrue(q[0][0].startswith('My mom'))
        self.assertGreater(q[0][1], 20)
        x[3 * sr:5 * sr] *= 20      # the fix: raise the take
        self.assertEqual(preflight.quiet_lines(x, words, sr), [])

class CardPop(unittest.TestCase):
    """Ep 11: a card is cached as 'static' once POP is over; it must be done animating by then."""
    def test_notif_is_still_when_cached(self):
        import numpy as np
        import engine as E, gfx
        t = E.POP.get('notif', 0.25)
        a = np.asarray(gfx.card_notif(t, who='x', msg='y'))
        b = np.asarray(gfx.card_notif(t + 1.0, who='x', msg='y'))
        self.assertTrue((a == b).all())


class SavedBeforePosted(unittest.TestCase):
    """Jan 1, 2027: a create call froze on a prompt and nothing was on main, so nobody could finish the noon video."""
    def write(self, p, text):
        with open(p, 'w') as f:
            f.write(text)

    def repo(self, r):
        import subprocess
        g = lambda *a: subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', *a], check=True, capture_output=True, text=True).stdout
        o, w = os.path.join(r, 'o.git'), os.path.join(r, 'w')
        g('init', '-q', '--bare', '-b', 'main', o); g('clone', '-q', o, w)
        g('-C', w, 'config', 'user.name', 't'); g('-C', w, 'config', 'user.email', 't@t')
        g('-C', w, 'checkout', '-q', '-B', 'main')
        self.write(os.path.join(w, 'other.txt'), 'a'); g('-C', w, 'add', '.'); g('-C', w, 'commit', '-qm', 'x'); g('-C', w, 'push', '-q', 'origin', 'main')
        d = os.path.join(w, '2026-12-29', 'v1'); os.makedirs(d)
        self.write(os.path.join(d, 'caption.txt'), 'a\nmnaprep.com/play')
        return g, o, w, d

    def test_plan_reaches_main(self):
        import schedule
        with tempfile.TemporaryDirectory() as r:
            g, o, w, d = self.repo(r)
            schedule.write_plan(d, 'https://x/v.mp4')
            self.write(os.path.join(w, 'other.txt'), 'mid-edit')       # someone else's unsaved work stays unsaved
            self.assertEqual(schedule.save(d, 'plan'), (True, 'on main'))
            files = g('-C', o, 'ls-tree', '-r', '--name-only', 'main')
            self.assertIn('2026-12-29/v1/schedule.json', files)
            self.assertEqual(g('-C', o, 'show', 'main:other.txt'), 'a')
            self.assertEqual(open(os.path.join(w, 'other.txt')).read(), 'mid-edit')

    def test_failed_push_or_branch_is_not_saved(self):
        import schedule, shutil
        with tempfile.TemporaryDirectory() as r:
            g, o, w, d = self.repo(r)
            shutil.move(o, o + '.gone')
            self.assertFalse(schedule.save(d, 'plan')[0])
            shutil.move(o + '.gone', o)
            g('-C', w, 'checkout', '-qb', 'claude/x')
            self.assertFalse(schedule.save(d, 'plan')[0])
            self.assertNotIn('claude/x', g('-C', o, 'branch'))

    def test_missing_or_hung_git_is_reported_not_raised(self):
        import schedule, subprocess
        def gone(*a, **k): raise FileNotFoundError('git')
        def hung(cmd, **k):
            if 'pull' in cmd: raise subprocess.TimeoutExpired(cmd, 120)
            return subprocess.CompletedProcess(cmd, 0, 'main\n', '')
        for run in (gone, hung):
            ok, why = schedule.save('/tmp', 'plan', run=run)
            self.assertFalse(ok); self.assertIn('git did not finish', why)

    def test_create_call_is_printed_only_after_saving(self):
        import contextlib, importlib.util, io, schedule
        from unittest import mock
        sp = importlib.util.spec_from_file_location('vs_main', os.path.join(os.path.dirname(os.path.abspath(__file__)), '__main__.py'))
        m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        with tempfile.TemporaryDirectory() as r:
            d = os.path.join(r, '2026-12-29', 'v1'); os.makedirs(d)
            self.write(os.path.join(d, 'caption.txt'), 'a\nmnaprep.com/play')
            for ok, code in ((False, 4), (True, 0)):
                out = io.StringIO()
                with mock.patch.object(schedule, 'save', return_value=(ok, 'x')), contextlib.redirect_stdout(out):
                    self.assertEqual(m.main(['schedule', d, '--media', 'https://x/v.mp4']), code)
                self.assertEqual('THEN createScheduledPost' in out.getvalue(), ok)


class Slots(unittest.TestCase):
    """An empty slot is FAILED, whatever the scheduled task says."""
    def at(self, h, mi=0):
        import datetime
        from zoneinfo import ZoneInfo
        return datetime.datetime(2027, 1, 1, h, mi, tzinfo=ZoneInfo('America/New_York'))

    def put(self, r, day, kind, **files):
        d = os.path.join(r, day, kind); os.makedirs(d, exist_ok=True)
        for k, v in files.items():
            json.dump(v, open(os.path.join(d, k + '.json'), 'w'))
        return d

    def st(self, r, now):
        import schedule
        return {k: (s, t) for k, s, t in schedule.slots(r, '2027-01-01', now=now)}

    ALL = {'tiktok': '1', 'instagram': '2', 'facebook': '3'}

    def test_empty_noon_fails_and_six_waits(self):
        with tempfile.TemporaryDirectory() as r:
            self.put(r, '2027-01-01', 'v1', spec={'title': 'T'})
            self.assertEqual(self.st(r, self.at(12, 10))['v1'][0], 'later')
            s = self.st(r, self.at(12, 45))
            self.assertEqual((s['v1'][0], s['v2'][0]), ('FAILED', 'later'))
            self.assertIn('never built', s['v1'][1])

    def test_booked_partial_sibling_moved(self):
        with tempfile.TemporaryDirectory() as r:
            self.put(r, '2027-01-01', 'v1', posted={'tiktok': '1'})
            self.put(r, '2027-01-01', 'v2')
            self.put(r, '2027-01-01', 'v2-sat', posted=self.ALL)
            s = self.st(r, self.at(19))
            self.assertEqual((s['v1'][0], s['v2'][0]), ('FAILED', 'ok'))
            self.assertIn('instagram, facebook', s['v1'][1])
            self.put(r, '2026-12-30', 'v1', posted={**self.ALL, 'moved_to': '2027-01-01'})
            self.assertEqual(self.st(r, self.at(19))['v1'][0], 'ok')
            self.put(r, '2026-12-30', 'v1', posted={**self.ALL, 'moved_to': '2027-01-02'})
            self.assertEqual(self.st(r, self.at(19))['v1'][0], 'FAILED')

    def test_late_video_from_yesterday_does_not_fill_noon(self):
        import schedule
        with tempfile.TemporaryDirectory() as r:
            d = self.put(r, '2026-12-31', 'v1', posted=self.ALL)
            for at, want in (('15:00', 'FAILED'), ('12:00', 'ok')):
                json.dump(schedule.build_plan(d, 'u', day='2027-01-01', at=at, caption='a'), open(os.path.join(d, 'schedule.json'), 'w'))
                self.assertEqual(self.st(r, self.at(13))['v1'][0], want)

    def test_log_stays_red_while_the_slot_is_empty(self):
        import contextlib, importlib.util, io, schedule
        from unittest import mock
        sp = importlib.util.spec_from_file_location('vs_main', os.path.join(os.path.dirname(os.path.abspath(__file__)), '__main__.py'))
        m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        for rows, code in (([('v1', 'FAILED', 'x')], 1), ([('v1', 'ok', 'x')], 0)):
            with mock.patch.object(schedule, 'slots', return_value=rows), mock.patch.object(schedule, 'log_failed', return_value=[]), \
                 contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(m.main(['slots', '2027-01-01', '--log']), code)

    def test_logged_once(self):
        import schedule
        with tempfile.TemporaryDirectory() as r:
            log = os.path.join(r, 'runs.log'); open(log, 'w').write('old')
            rows = schedule.slots(r, '2027-01-01', now=self.at(12, 45))
            self.assertEqual(len(schedule.log_failed(log, '2027-01-01', rows)), 1)
            self.assertEqual(schedule.log_failed(log, '2027-01-01', rows), [])
            self.assertTrue(open(log).read().startswith('old\nSLOT FAILED 2027-01-01 12:00 ET'))


class Pending(unittest.TestCase):
    """A restart must never leave a half-scheduled video unnoticed (Dec 29: two 6 PM slots lost)."""
    def setUp(self):
        import schedule, datetime
        from zoneinfo import ZoneInfo
        self.S, self.dt, self.tz = schedule, datetime, ZoneInfo('America/New_York')

    def make(self, r, kind='v2'):
        d = os.path.join(r, '2026-12-29', kind); os.makedirs(d)
        open(os.path.join(d, 'caption.txt'), 'w').write('Pay? \nx\nmnaprep.com/play (link in bio)')
        self.S.write_plan(d, 'https://x/v.mp4')
        return d

    def test_partial_shows_next_network(self):
        with tempfile.TemporaryDirectory() as r:
            d = self.make(r); pipeline.posted(d, ['tiktok=1'])
            now = self.dt.datetime(2026, 12, 29, 12, 0, tzinfo=self.tz)
            rows = self.S.scan(r, now=now)
            self.assertEqual(len(rows), 1); self.assertIn('only instagram', rows[0][1])

    def test_missed_slot_says_replan(self):
        with tempfile.TemporaryDirectory() as r:
            d = self.make(r)
            now = self.dt.datetime(2026, 12, 29, 18, 30, tzinfo=self.tz)
            self.assertIn('planned time has passed', self.S.scan(r, now=now)[0][1])

    def test_replan_keeps_file_and_made_ids(self):
        with tempfile.TemporaryDirectory() as r:
            d = self.make(r); pipeline.posted(d, ['tiktok=1'])
            tt = json.load(open(os.path.join(d, 'schedule.json')))['calls']['tiktok']
            self.S.write_plan(d, 'https://x/v.mp4', day='2026-12-29', at='20:00')
            p = json.load(open(os.path.join(d, 'schedule.json')))
            self.assertEqual(p['calls']['tiktok'], tt)              # made already: untouched
            self.assertIn('2026-12-29T20:10:00', p['calls']['instagram']['info'])
            self.assertEqual(p['media'], 'https://x/v.mp4')

    def test_done_moved_and_old_are_skipped(self):
        with tempfile.TemporaryDirectory() as r:
            d = self.make(r); pipeline.posted(d, ['tiktok=1', 'instagram=2', 'facebook=3'])
            e = self.make(r, 'v1'); json.dump({'moved_to': '2026-12-30', 'tiktok': '9'}, open(os.path.join(e, 'posted.json'), 'w'))
            now = self.dt.datetime(2026, 12, 29, 9, 0, tzinfo=self.tz)
            self.assertEqual(self.S.scan(r, now=now), [])
            self.assertEqual(self.S.scan(r, now=self.dt.datetime(2027, 1, 9, 9, 0, tzinfo=self.tz)), [])


class BuildIdArt(unittest.TestCase):
    def test_redrawn_image_is_a_new_build(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, 'boards'))
            open(os.path.join(d, 'boards', 'b.jpg'), 'wb').write(b'one')
            spec = {'voice': {'file': 'vo.mp3'}, 'shots': [{'type': 'still', 'img': 'boards/b.jpg'}]}
            a = pipeline.build_id(d, spec)
            open(os.path.join(d, 'boards', 'b.jpg'), 'wb').write(b'two')
            self.assertNotEqual(a, pipeline.build_id(d, spec))




class TestAiTag(unittest.TestCase):
    """Bekir, Dec 31: "fix the facebook AI label". The marker rides inside the mp4."""
    def test_tag_written(self):
        import shutil as _sh, subprocess as _sp, tempfile
        if not _sh.which('exiftool') or not _sh.which('ffmpeg'):
            self.skipTest('exiftool/ffmpeg missing')
        import engine
        d = tempfile.mkdtemp(); f = os.path.join(d, 'x.mp4')
        _sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=black:s=64x64:d=0.5', f], check=True)
        self.assertFalse(engine.ai_tagged(f))
        self.assertTrue(engine.ai_tag(f, log=lambda *a: None))
        self.assertTrue(engine.ai_tagged(f))

if __name__ == '__main__':
    unittest.main(verbosity=1, warnings='ignore')

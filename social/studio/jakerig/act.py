"""act: the acting. Turns "this still, this mood, these words, a card pops there" into a performance.

What makes a character read as alive is not that he moves but the ORDER in which he moves, so that is what is modelled:
  a thought      eyes jump first (2 frames), a blink covers big jumps, brows next, the head follows ~80 ms later,
                 the body after that, the hair last. While the head catches up the eyes roll back to stay on target.
  a reaction     lands ON the word: a small wind-up the other way, a snap into the drawn pose, a hair past it, settle.
  squash, stretch  his head goes short in the wind-up and long on the hit, a few percent, and rings out like something soft
  staying alive  breathing (he gasps or sighs with the reaction), fixation jitter of the eyes, a head that is never quite still.
  a second thought  on a later stressed word: one more thing that fits the mood, then he lets go.
  nothing extra  between thoughts he holds. Holding is what keeps it calm and readable at phone size.
Everything is a chain of springs solved at 240 Hz and read out at any moment, so there are no steps, no loops and no
two takes alike (seeded by the shot, so a rebuild gives the same take).
"""
import math, re, zlib
import numpy as np

HZ = 240
PRE = 1.6                      # seconds simulated before the shot starts, so he is already mid-life on frame 1
VOR = .0217                    # eye travel that cancels one degree of head turn (eyeball radius = .62 eye widths)
CH = ['yaw', 'pitch', 'roll', 'browr', 'browl', 'browin', 'smile', 'jaw', 'lx', 'ly', 'push', 'shrug', 'squint', 'hand', 'pupil', 'sq']
#        how fast (rad/s), how springy (1 = no overshoot), how late (s) each part follows the thought
BODY = dict(yaw=(11, .82, .075), pitch=(11, .78, .075), roll=(8.5, .85, .10), browr=(21, .70, .02), browl=(21, .70, .035),
            browin=(17, .8, .02), smile=(12, .85, .05), jaw=(17, .75, .02), lx=(6.5, .85, .13), ly=(8, .75, .11), push=(6, .9, .12),
            shrug=(9.5, .72, .06), squint=(18, .85, .01), hand=(9, .6, .09), pupil=(5.5, .9, .10),
            sq=(15, .46, .03))

FAR = dict(yaw=9., pitch=8., roll=8., browr=1.25, browl=1.25, browin=1.2, smile=1.2, jaw=1.2, squint=1.2, shrug=1.6, sq=.08, hand=1.3)

# before = the pose he comes from (undone at the hit), over = how far past the drawn pose the hit throws him,
# hold = where he stays, drift = slow change over the whole shot
MOODS = {
    'shock': dict(before=dict(sq=-0.014, pitch=2.6, browr=-.55, browl=-.55, lid=.16, jaw=-1., ly=.022, push=-.010, hand=-.3),
                  over=dict(sq=0.014, pitch=-3.4, browr=.6, browl=.6, lid=-.16, jaw=.95, ly=-.020, push=.018, shrug=.62, hand=.8),
                  hold=dict(lid=-.04, browr=.12, browl=.12, shrug=.12, pupil=-.22, jaw=.18, hand=.25), drift=dict(push=.012, pitch=-.6),
                  breath=(1.9, 1.15), shiver=.16, gaze='dart', blink=(2.6, 'fast')),
    'panic': dict(before=dict(sq=-0.012, pitch=1.4, browr=-.35, browl=-.3, lid=.12, yaw=1.6, ly=.012, hand=-.2),
                  over=dict(sq=0.013, pitch=-1.8, browr=.4, browl=.4, lid=-.14, shrug=.80, ly=-.016, yaw=-1.0, hand=.9),
                  hold=dict(lid=-.04, shrug=.22, browin=.15, pupil=-.15, hand=.3), drift=dict(push=.014, shrug=.12),
                  breath=(1.45, 1.25), shiver=.12, gaze='dart', blink=(1.7, 'double')),
    'tired': dict(before=dict(sq=0.012, pitch=-2.0, browr=.18, browl=.18, lid=-.10, ly=-.014, hand=.4), over=dict(sq=-0.022, pitch=1.4, lid=.12, ly=.010, shrug=-.35, hand=-.7),
                  hold=dict(lid=.10, browin=.10, hand=-.35), drift=dict(pitch=2.4, ly=.016, lid=.10, roll=1.2, hand=-.35),
                  breath=(4.2, 1.35), shiver=0, gaze='heavy', blink=(2.7, 'slow')),
    'sad': dict(before=dict(sq=0.01, pitch=-1.8, browin=-.2, ly=-.012, lid=-.06, hand=.3), over=dict(sq=-0.018, pitch=1.2, browin=.35, shrug=-.3, ly=.008, hand=-.6),
                hold=dict(browin=.22, lid=.05, hand=-.3), drift=dict(pitch=2.0, ly=.014, roll=-1.0, hand=-.3),
                breath=(3.9, 1.2), shiver=0, gaze='avoid', blink=(2.6, 'slow')),
    'smug': dict(before=dict(sq=-0.01, pitch=1.6, roll=-1.2, browl=-.35, browr=-.2, smile=-.5, lid=-.06, hand=-.3), over=dict(sq=0.012, pitch=-1.8, roll=1.4, browl=.9, browr=-.1, smile=.45, lid=.08, hand=.6),
                 hold=dict(browl=.35, smile=.25, lid=.07, squint=.25, pupil=.08, hand=.18), drift=dict(roll=1.6, pitch=-.8, smile=.25),
                 breath=(3.6, .9), shiver=0, gaze='lock', blink=(3.2, 'slow')),
    'deadpan': dict(before=dict(sq=0.006, pitch=-.8, browr=.1, browl=.1), over=dict(sq=-0.008, pitch=.7, lid=.05, hand=.3), hold=dict(lid=.03), drift=dict(push=.010, pitch=.5),
                    breath=(3.8, .8), shiver=0, gaze='lock', blink=(2.4, 'slow')),
    'happy': dict(before=dict(sq=-0.04, pitch=2.8, smile=-.5, browr=-.3, browl=-.3, ly=.034, roll=-2.0, hand=-1.), over=dict(sq=0.046, pitch=-3.0, smile=.35, browr=.5, browl=.5, ly=-.042, roll=2.2, shrug=.5, hand=1.2),
                  hold=dict(smile=.15, pupil=.16), drift=dict(roll=.8), bounce=(1.9, .026), breath=(2.4, 1.1), shiver=0, gaze='lively', blink=(3.1, 'fast')),
    'cringe': dict(before=dict(sq=0.012, pitch=-1.0, yaw=1.5, browin=-.2, ly=-.006, hand=-.2), over=dict(sq=-0.034, pitch=1.4, yaw=-2.2, browin=.45, shrug=.9, squint=.6, lid=.12, ly=.006, hand=.9),
                   hold=dict(shrug=.4, squint=.35, browin=.2, hand=.4), drift=dict(yaw=-1.2, shrug=.15), breath=(2.3, 1.0), shiver=.10, gaze='avoid', blink=(2.5, 'hard')),
    'awkward': dict(before=dict(sq=-0.01, pitch=-.8, smile=-.35, browr=-.2, browl=-.2, hand=-.3), over=dict(sq=0.014, pitch=.8, smile=.35, browr=.35, browl=.35, shrug=.6, roll=1.2, hand=.95),
                    hold=dict(shrug=.15, hand=.3), drift=dict(roll=1.0, smile=-.2), breath=(2.7, 1.0), shiver=.05, gaze='avoid', blink=(2.4, 'double')),
    'focus': dict(before=dict(sq=0.006, pitch=-1.2, browin=-.15), over=dict(sq=-0.008, pitch=1.0, browin=.3, squint=.3, hand=.35), hold=dict(browin=.12, squint=.12), drift=dict(push=.018, pitch=.8),
                  breath=(3.4, .85), shiver=0, gaze='read', blink=(3.1, 'fast')),
    'sleep': dict(before={}, over={}, hold={}, drift=dict(pitch=.6), breath=(4.6, 1.9), shiver=0, gaze='none', blink=(99, 'slow')),
}
KEYS = [('sleep', 'asleep|sleep|dozing|passed out'), ('shock', 'shock|jaw|gasp|stunned|scream|horror|realiz|slam'),
        ('panic', 'panic|overwhelm|stress|sweat|nervous|search|terrif|freak|scared|worried|anx'), ('cringe', 'cringe|wince|flinch|facepalm|ouch|regret|embarrass'),
        ('happy', 'cheer|happy|joy|celebrat|relief|relieved|excited|laugh|proud|win|hopeful|friendly|grin|warm|confident'), ('smug', 'smug|sly|scheming|cocky|smirk|bold'),
        ('awkward', 'awkward|sheepish|fake|shrug|unsure|polite|guilty|confus'), ('tired', 'tired|exhaust|slump|drain|heavy|melt|dead|burn|blank'),
        ('sad', 'sad|defeat|ghost|lonely|down|disappoint|empty|hurt|gloom'), ('focus', 'focus|typing|working|reading|think|calm|practice'), ('deadpan', 'deadpan|flat|bored|stare|neutral')]


# after the reaction he does not just hold: on a later stressed word (or when the shot runs long) he does ONE more thing that fits the
# mood, holds it, lets go. hold = s; nod / shake = how many; gaze = where the eyes go while he does it
MORE = {
    'shock': [dict(shake=2, amp=2.5, browin=.45, lid=-.06, hand=.6, hold=.62), dict(pitch=-2.6, browin=.60, push=.018, lid=-.10, jaw=.25, hand=.7, hold=.65)],
    'panic': [dict(yaw=3.2, shrug=.45, browin=.35, gaze=(.22, .02), hand=.8, hold=.55), dict(shake=2, amp=2.3, browin=.4, hand=.6, hold=.60)],
    'tired': [dict(shrug=-.60, pitch=2.4, ly=.016, lid=.20, sq=-.012, hand=-.7, hold=.95), dict(roll=2.4, lid=.12, browr=.35, hand=-.4, hold=.8)],
    'sad': [dict(pitch=2.4, browin=.40, ly=.010, gaze=(.02, .20), hand=-.5, hold=.95), dict(roll=-2.2, browin=.45, shrug=-.35, hand=-.5, hold=.8)],
    'smug': [dict(browr=.95, browl=-.25, roll=-2.4, smile=.60, squint=.25, hand=.6, hold=.80), dict(nod=1, amp=2.6, smile=.35, lid=.10, hand=.5, hold=.70)],
    'deadpan': [dict(browl=.85, roll=1.6, lid=.04, hand=.4, hold=.70), dict(pitch=1.6, lid=.24, browr=-.2, browl=-.2, hand=-.3, hold=.60)],
    'happy': [dict(nod=2, amp=2.2, smile=.30, browr=.35, browl=.35, hand=.8, hold=.70), dict(roll=2.6, smile=.35, browr=.55, browl=.55, shrug=.50, sq=.014, hand=1, hold=.65)],
    'cringe': [dict(yaw=-2.6, roll=-1.8, squint=.70, shrug=.55, browin=.35, hand=.8, hold=.70), dict(shake=2, amp=1.3, squint=.5, hand=.5, hold=.60)],
    'awkward': [dict(smile=.50, browr=.45, browl=.45, shrug=.60, roll=1.4, hand=1, hold=.60), dict(roll=-2.0, yaw=2.0, gaze=(.20, -.06), smile=-.60, hand=.7, hold=.70)],
    'focus': [dict(pitch=1.8, browin=.45, squint=.35, push=.012, hand=.4, hold=.85), dict(nod=2, amp=1.6, browr=.3, browl=.3, hand=.35, hold=.65)],
    'sleep': [],
}


def mood_of(text):
    """Free text ("dead tired, blank") -> one of MOODS. First hit in reading order of the text wins."""
    if text in MOODS:
        return text
    best = None
    for name, pat in KEYS:
        m = re.search(pat, (text or '').lower())
        if m and (best is None or m.start() < best[0]):
            best = (m.start(), name)
    return best[1] if best else 'deadpan'


def energy(face_px):
    """Small in the picture = act bigger, close-up = act smaller. face_px = brow to chin on the 1080 px frame."""
    return float(np.clip((400 / max(face_px, 1)) ** .75, .55, 1.45))


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * t * (t * (6 * t - 15) + 10)


class Take:
    def __init__(self, dur, mood='deadpan', look='camera', seed='', hit=None, beats=(), size=1.0, eyes=True, hands=(), fingers=(), cont=False):
        """dur s; hit = s when the reaction lands;
        beats = [{'t': s, 'gaze': (gx, gy), 'kind': 'look'|'accent'}]; size = energy (1 = normal);
        hands = what the rig's hands can do ({'wave', 'wag', 'rub', 'tap'}); fingers = [(play, how many, thumb)] per hand (rig.talents); cont = the shot before showed the same still: he is
        already in the pose, so no second wind-up, just a smaller push on the word."""
        self.dur, self.m = dur, MOODS[mood_of(mood)]
        self.mood, self.look = mood_of(mood), look
        self.rng = np.random.default_rng(zlib.crc32(str(seed).encode()))
        self.n = int(round((dur + PRE) * HZ)) + HZ // 4
        self.t = np.arange(self.n) / HZ - PRE
        self.hit = min(max(.10, .16 if hit is None else hit), max(.12, dur - .25))
        self.E, self.hands, self.cont = size * min(1., .55 + .375 * dur), set(hands), cont      # a one-second shot gets a smaller move
        self.fingers = list(fingers)
        self.beats = sorted(beats, key=lambda b: b['t'])
        self.solve(eyes)

    # ---- targets
    def step(self, a, at, rise=.10):
        return a * smooth((self.t - at) / rise + .5)

    def solve(self, eyes):
        t, m, E, rng, H = self.t, self.m, self.E, self.rng, self.hit
        T = {c: np.zeros(self.n) for c in CH}
        lid = np.zeros(self.n)

        def add(ch, v):
            nonlocal lid
            if ch == 'lid': lid = lid + v
            else: T[ch] = T[ch] + v
        # the reaction: before -> (wind-up) -> over -> hold
        for ch, v in ({} if self.cont else m['before']).items():
            add(ch, E * v * (1 - smooth((t - H) / .09 + .5)))
            add(ch, E * .35 * v * np.exp(-((t - (H - .11)) / .055) ** 2))              # the wind-up goes further away first
        for ch, v in m['over'].items():
            e = smooth((t - H) / .09 + .5) * np.exp(-np.maximum(t - H - .05, 0) / .24)
            add(ch, E * v * e * (.55 if self.cont else 1))
        for ch, v in m['hold'].items():
            add(ch, E * v * (1 if self.cont else smooth((t - H) / .30 + .3)))
        u = np.clip(t / max(self.dur, 1.2), 0, 1)
        for ch, v in m['drift'].items():
            add(ch, E * v * u * u * (3 - 2 * u) * min(1., self.dur / 2.2))
        add('push', .009 * t / max(self.dur, 1.5))                                          # he always leans in a hair: no frame is ever a freeze
        if m.get('bounce'):
            f, a = m['bounce']; a *= min(1., self.dur / 1.6)                               # a short shot has no room for a big jump
            ph = np.maximum(t - H, 0) * f
            env = np.exp(-np.maximum(t - H, 0) / 1.6) * (t > H)
            add('ly', -E * a * np.abs(np.sin(math.pi * ph)) * env); add('roll', E * 1.1 * np.sin(math.pi * ph) * env)
            add('hand', E * .8 * np.abs(np.sin(math.pi * ph)) * env)
            add('sq', E * .030 * min(1., self.dur / 1.6) * (np.abs(np.sin(math.pi * ph)) - .5) * env)                # long in the air, short on landing
        self.more = self.plan_more()
        # thoughts: where the eyes go, when
        G = self.gaze_plan() if eyes else [(-PRE, (0., 0.))]
        gx, gy = np.zeros(self.n), np.zeros(self.n)
        self.jumps = []
        prev = np.zeros(2)
        for k, (at, g) in enumerate(G):
            g = np.asarray(g, float)
            d = float(np.hypot(*(g - prev)))
            if k == 0:
                gx += g[0]; gy += g[1]
            elif d > 0:
                rise = .030 + .055 * min(1, d / .5)                                       # bigger jumps take longer: 1-3 frames
                s = smooth((t - at) / rise)
                arc = .10 * d * np.sin(math.pi * np.clip((t - at) / rise, 0, 1))           # eyes travel on an arc, never a ruler line
                gx += s * (g[0] - prev[0]); gy += s * (g[1] - prev[1]) + arc * (1 if abs(g[0] - prev[0]) > abs(g[1] - prev[1]) else 0)
                if d > .10:
                    self.jumps.append((at, d))
            prev = g
            # the head takes over part of every real look
            if d > .06 and k:
                add('yaw', self.step((g[0] - (G[k - 1][1][0])) * 9.0, at + .03, .16))
                add('pitch', self.step((g[1] - (G[k - 1][1][1])) * 7.0, at + .03, .16))
                add('roll', self.step((g[0] - (G[k - 1][1][0])) * 2.2, at + .05, .20))
        for at, b in self.more:
            on = smooth((t - at) / .16 + .5) * (1 - smooth((t - at - b['hold']) / .26 + .5))
            for ch, v in b.items():
                if ch in T or ch == 'lid': add(ch, E * v * on)
            for key, ch in (('nod', 'pitch'), ('shake', 'yaw')):
                if key in b:
                    u = np.clip((t - at) / b['hold'], 0, 1)
                    add(ch, E * b['amp'] * np.sin(math.pi * 2 * b[key] * u) * np.sin(math.pi * u) ** .5 if ch == 'yaw' else E * b['amp'] * np.sin(math.pi * b[key] * u) ** 2)
        busy = [at for at, _ in self.more]
        for b in self.beats:                                                              # a stressed word: brow flash + tiny nod
            if b.get('kind', 'accent') == 'accent' and abs(b['t'] - H) > .28 and all(abs(b['t'] - x) > .15 for x in busy):
                a = b.get('amp', 1.) * E
                p = np.exp(-((t - b['t'] - .02) / .085) ** 2)
                add('hand', a * (.55 * np.exp(-((t - b['t'] + .10) / .085) ** 2) - .45 * np.exp(-((t - b['t'] - .02) / .075) ** 2)))      # hands beat time with the voice
                add('pitch', 1.1 * a * p); add('browr', .28 * a * np.exp(-((t - b['t'] + .02) / .11) ** 2)); add('browl', .30 * a * np.exp(-((t - b['t'] + .01) / .11) ** 2))
        # never quite still
        for ch, a, f in (('yaw', .34, .42), ('pitch', .26, .37), ('roll', .22, .31), ('lx', .0030, .23), ('browr', .035, .5), ('browl', .035, .53), ('smile', .15, .35), ('jaw', .13, .45), ('hand', .13, .40)):
            add(ch, a * self.noise(f))
        if m['shiver']:
            env = smooth((t - H) / .15) * (.55 + .45 * np.exp(-np.maximum(t - H, 0) / .8))
            add('jaw', m['shiver'] * .55 * self.noise(5.) * env)                              # the lip trembles
            add('yaw', E * m['shiver'] * 2.2 * self.noise(6.5) * env); add('ly', E * m['shiver'] * .006 * self.noise(7.5) * env)
        # springs, each part late by its own delay
        w = np.array([BODY[c][0] for c in CH]); z = np.array([BODY[c][1] for c in CH])
        X = np.stack([np.interp(t - BODY[c][2], t, T[c]) for c in CH], 1)
        x, v, dt = X[0].copy(), np.zeros(len(CH)), 1 / HZ
        out = np.empty_like(X)
        for i in range(self.n):
            v += dt * (w * w * (X[i] - x) - 2 * z * w * v)
            x += dt * v
            out[i] = x
        S = {c: out[:, i] for i, c in enumerate(CH)}
        for c, a in FAR.items():                                                             # a face only goes so far, however big the acting
            S[c] = a * np.tanh(S[c] / a)
        # breathing: in 40%, out 60%. A fright starts with a gasp (breath in on the hit), a letdown with a sigh (breath out)
        per, amp = m['breath']
        first = {'shock': .0, 'panic': .0, 'cringe': .0, 'happy': .05, 'tired': .38, 'sad': .38}.get(self.mood, rng.random())
        ph = ((t - H) / per + first) % 1.0
        br = np.where(ph < .4, .5 - .5 * np.cos(math.pi * ph / .4), .5 + .5 * np.cos(math.pi * (ph - .4) / .6))
        S['breath'] = amp * br
        S['jaw'] = S['jaw'] + .10 * S['breath']; S['smile'] = S['smile'] - .05 * S['breath']      # the mouth breathes too: no frozen lips
        S['pitch'] = S['pitch'] - .35 * amp * (br - .5)
        # hair: a loose spring hanging on the head
        hxt = .0105 * S['yaw'] + S['lx'] + .010 * S['roll']; hyt = -.0085 * S['pitch'] + S['ly'] - .02 * S['breath']
        S['hx'], S['hy'] = self.trail(hxt, 15., .26), self.trail(hyt, 17., .28)
        # lids: blinks + follow the gaze (looking down closes them) + brows pull them open
        k = VOR
        ex, ey = gx - k * S['yaw'], gy - k * S['pitch']
        for ax, a in ((0, .012), (1, .009)):                                              # fixation jitter: tiny jumps, not a wobble
            j = np.zeros(self.n); at = -PRE
            while at < self.dur + .2:
                j[t >= at] = a * rng.normal() * .8; at += rng.uniform(.28, .75)
            j = np.convolve(j, np.ones(7) / 7, 'same')
            if ax == 0: ex = ex + j
            else: ey = ey + j
        L = self.trail_follow(lid + .30 * np.maximum(gy, 0) + .16 * np.minimum(gy, 0), 24., .80)
        L = np.where(L < 0, .15 * np.tanh(L / .15), L)                                       # wide, never popping out
        L = L - .03 * np.clip((S['browr'] + S['browl']) / 2, -1, 1)
        br_, bl_ = self.blinks(eyes)
        S['lidr'] = L + (1 - np.clip(L, -.3, .95)) * br_; S['lidl'] = L + (1 - np.clip(L, -.3, .95)) * bl_
        S['browr'] = S['browr'] - .20 * br_; S['browl'] = S['browl'] - .20 * bl_                  # brows dip and cheeks lift with it
        S['squint'] = S['squint'] + .18 * br_; S['smile'] = S['smile'] + .12 * br_
        S['pitch'] = S['pitch'] + .22 * np.convolve(br_, np.ones(24) / 24, 'same')           # the head dips a hair with a blink
        S['gx'], S['gy'] = ex, ey + .10 * br_                                                  # eyes roll down under the closing lid
        # hands: a wave or a wagging finger after the hit; typing comes in bursts, one finger group at a time
        z = np.zeros(self.n)
        f = 2.1 if 'wave' in self.hands else 1.35 if 'rub' in self.hands else 2.6
        env = smooth((t - H) / .15 + .5) * (1 if 'wave' in self.hands else np.exp(-np.maximum(t - H - (1.5 if 'rub' in self.hands else .5), 0) / .45))
        S['wave'] = np.sin(2 * math.pi * f * (t - H)) * env if self.hands & {'wave', 'wag', 'rub'} else z
        S['handb'] = .86 * np.interp(t - .075, t, S['hand']) + .10 * self.noise(.37)
        self.play(S)
        for k in (0, 1):
            y = z.copy(); at = -PRE + .13 * k
            while 'tap' in self.hands and at < self.dur + .1:
                y = np.maximum(y, np.exp(-((t - at) / .036) ** 2) * rng.uniform(.5, 1))
                at += rng.uniform(.15, .26) if rng.random() < .86 else rng.uniform(.40, .80)
            S[f'tap{k}'] = y
        self.S = S

    def play(self, S):
        """The fingers. S['f0'..]: 1 = lifted or spread, 0 = as drawn, below 0 = pressing. What they do follows the mood and the moment:
        typing stops at the hit, a thumb scrolls until the news lands, nervous hands drum, open hands spread and follow through."""
        t, H, rng, D, m = self.t, self.hit, self.rng, self.dur, self.mood
        calm = m in ('tired', 'sad', 'sleep')
        nerves = m in ('panic', 'awkward', 'shock', 'cringe')
        react = smooth((t - H) / .10 + .5) * np.exp(-np.maximum(t - H - .10, 0) / .55)
        lift = lambda at, a, w=.050: a * np.exp(-((t - at + .055) / w) ** 2) - .30 * a * np.exp(-((t - at - .012) / .030) ** 2)       # up, down, a small press
        k0 = 0
        for h, (kind, n, thumb) in enumerate(self.fingers):
            F = [np.zeros(self.n) for _ in range(n)]
            if kind == 'type':
                at, last = -PRE + rng.uniform(0, .2), -1
                stop = H + (.9 if m in ('shock', 'panic', 'cringe') else -9)                 # bad news: the typing stops dead
                while at < D + .1:
                    k = int(rng.integers(0, n)); k = (k + 1) % n if k == last else k; last = k
                    if not H - .12 < at < stop: F[k] += lift(at, rng.uniform(.65, 1.05))
                    at += rng.uniform(.10, .19) if rng.random() < .85 else rng.uniform(.35, .75)
            elif kind in ('drum', 'grip'):
                at = H + rng.uniform(.30, .60) + .2 * h + (1.05 if kind == 'grip' else 0)
                gap, amp = (rng.uniform(.50, .85), 1.) if nerves else (rng.uniform(1.6, 2.4), .65) if calm else (rng.uniform(.9, 1.4), .9)
                if kind == 'grip': amp *= .75
                back = rng.random() < .5
                while at < D:
                    step = rng.uniform(.060, .085) * (1.8 if calm else 1)
                    for i in range(n):                                        # a roll: one finger after the other
                        k = i if back else n - 1 - i
                        if k != thumb: F[k] += lift(at + i * step, amp * rng.uniform(.9, 1.15), .062 * (1.7 if calm else 1))
                    at += n * step + gap * rng.uniform(.8, 1.25)
                if kind == 'grip':                                            # now and then he takes the phone again: fingers open one by one, stay, close
                    at = H + rng.uniform(.55, .95)
                    while at < D:
                        for k in range(n):
                            if k != thumb: F[k] += 1.05 * smooth((t - at - .045 * k) / .16) * (1 - smooth((t - at - .30 - .06 * k) / .22))
                        at += rng.uniform(1.2, 1.9)
                for k in range(n):                                            # and they grab tighter when it hits
                    F[k] += self.E * (-.35 if not calm else .30) * np.interp(t - .018 * k, t, react) + .24 * self.noise(.55)
                if thumb is not None:
                    at = -PRE + rng.uniform(0, .4)
                    while at < D:
                        if not H - .1 < at < H + (1.1 if nerves else .5):
                            F[thumb] += np.where(t < at, np.exp(-((t - at) / .11) ** 2), np.exp(-((t - at) / .07) ** 2)) * rng.uniform(.8, 1.15) * 1.1
                        at += rng.uniform(.38, .60) if nerves else rng.uniform(.65, 1.2)
            elif kind == 'steeple':                                            # the villain: fingertips part and meet, twice
                for at in (H + .45, H + .72, H + 2.0, H + 2.27, H + 3.6):
                    for k in range(n): F[k] += (1. if k < 2 else .28) * np.exp(-((t - at - .03 * k) / .075) ** 2)
                for k in range(n): F[k] += .10 * self.noise(.5)
            else:                                                              # open hand, pointing finger: the wrist leads, the fingers trail and spread
                v = np.gradient(S['handb' if h else 'hand'] + .6 * S['wave'], 1 / HZ)
                for k in range(n):
                    e = self.E * .75 * np.interp(t - .03 * k, t, react) + .30 * self.noise(.60) - np.clip(.055 * np.interp(t - .022 * k, t, v), -.7, .7)
                    F[k] = self.trail_follow(e * (.45 if kind == 'point' else 1), 19., .48)
            for k in range(n):
                if k0 + k < 10: S[f'f{k0 + k}'] = np.clip(F[k], -.6, 1.35)
            k0 += n
        for k in range(k0, 10): S[f'f{k}'] = np.zeros(self.n)

    def plan_more(self):
        """[(s, what)]: the later moments of the shot, on stressed words when there are any, about 2 s apart."""
        rng, H, D = self.rng, self.hit, self.dur
        menu = MORE[self.mood]
        words = [b['t'] for b in self.beats if b.get('kind', 'accent') == 'accent']
        looks = [(b['t'], b['t'] + b.get('hold', .7)) for b in self.beats if b.get('kind') == 'look']
        out, free, k = [], H + (.70 if self.cont else .95), int(rng.integers(0, 2))
        while menu:
            b = menu[k % len(menu)]
            at = next((w for w in words if free <= w <= free + 1.2), free + rng.uniform(.05, .45))
            for a, z in looks:                                            # never on top of a look at a card
                if a - .5 < at < z: at = z + .12
            if at + .42 > D:                                              # the cut may come while he still holds it, not before it reads
                break
            out.append((at, b)); k += 1
            free = at + b['hold'] + rng.uniform(.95, 1.4)
        return out

    def noise(self, f):
        """Smooth random wander, about -1..1, around f Hz."""
        n = max(4, int(math.ceil((self.dur + PRE + 1) * f * 2)) + 4)
        k = self.rng.normal(0, .6, n)
        x = (self.t + PRE) * f * 2 + 1.5
        i = np.floor(x).astype(int); u = x - i
        p = [k[np.clip(i + d, 0, n - 1)] for d in (-1, 0, 1, 2)]
        return ((-u ** 3 + 3 * u ** 2 - 3 * u + 1) * p[0] + (3 * u ** 3 - 6 * u ** 2 + 4) * p[1] + (-3 * u ** 3 + 3 * u ** 2 + 3 * u + 1) * p[2] + u ** 3 * p[3]) / 6 * 1.5

    def trail_follow(self, target, w, z):
        x, v, o = target[0], 0., np.empty(self.n)
        for i in range(self.n):
            v += (w * w * (target[i] - x) - 2 * z * w * v) / HZ; x += v / HZ; o[i] = x
        return o

    def trail(self, target, w, z):
        """How far something loose lags behind what it hangs on."""
        return self.trail_follow(target, w, z) - target

    def gaze_plan(self):
        """[(time, (gx, gy))]: the first entry is where he looks before the shot starts. (0, 0) = as drawn."""
        rng, H, D, style = self.rng, self.hit, self.dur, self.m['gaze']
        looks = [b for b in self.beats if b.get('kind') == 'look']
        P = [(-PRE, (0., 0.))]
        busy = lambda a: any(abs(a - b['t']) < .35 for b in looks) or any(abs(a - x) < .3 for x, _ in self.more)
        if style in ('dart', 'lively'):
            s = 1 if rng.random() < .5 else -1
            P = [(-PRE, (.10 * s, .05)), (H - .06, (0., 0.))]
            at = H + rng.uniform(.38, .6)
            while at < D - .15:
                if not busy(at):
                    P.append((at, (float(s * rng.uniform(.13, .26)), float(rng.normal(0, .05))))); s = -s
                    if rng.random() < .45:
                        P.append((at + rng.uniform(.22, .4), (0., 0.)))
                at += rng.uniform(.45, .95)
        elif style == 'read':
            at, x = -PRE, -.10
            P = [(-PRE, (x, 0.))]
            while at < D:
                at += rng.uniform(.20, .30); x += rng.uniform(.045, .07)
                if x > .10: x, at = -.10, at + .05
                if not busy(at): P.append((at, (x, float(rng.normal(0, .008)))))
        elif style == 'avoid':
            s = 1 if rng.random() < .5 else -1
            P = [(-PRE, (0., 0.)), (H + .06, (.16 * s, .10))]
            if D > 1.1: P.append((H + rng.uniform(.6, .85), (0., 0.)))
            if D > 2.2: P.append((H + rng.uniform(1.4, 1.8), (-.12 * s, .08)))
        elif style == 'heavy':
            P = [(-PRE, (0., -.04)), (H + .05, (0., .05))]
            if D > 1.6: P.append((H + rng.uniform(.9, 1.3), (float(rng.normal(0, .10)), .10)))
        looks = looks + [dict(t=at + .02, gaze=b['gaze'], hold=b['hold']) for at, b in self.more if 'gaze' in b]
        for b in looks:
            P = [p for p in P if not b['t'] - .15 < p[0] < b['t'] + b.get('hold', .7)]
            P.append((b['t'], tuple(b['gaze'])))
            if b['t'] + b.get('hold', .7) < D - .1:
                P.append((b['t'] + b.get('hold', .7), tuple(b.get('back', (0., 0.)))))
        P.sort(key=lambda p: p[0])
        return P

    def blinks(self, eyes):
        """Two tracks 0..1 (right, left). Blinks sit where people blink: with a big jump of the eyes, after the point has landed,
        never on the word itself."""
        z = np.zeros(self.n)
        if not eyes:
            return z, z
        every, kind = self.m['blink']
        rng, D, H = self.rng, self.dur, self.hit
        shape = dict(fast=(.070, .025, .175), slow=(.110, .045, .260), hard=(.075, .130, .230), double=(.070, .020, .185))[kind]
        at = []
        for a, d in self.jumps:
            if d > .24 and a > .05: at.append(a - .035)
        x = H + rng.uniform(.42, .70)
        while x < D - .12:
            at.append(x); x += every * rng.uniform(.75, 1.3)
        x = -rng.uniform(.35, 1.2)
        at.append(x)
        keep = []
        for a in sorted(at):
            if keep and a - keep[-1] < 1.0: continue                    # one blink, not a flutter
            if any(b.get('kind', 'accent') == 'accent' and -.10 < b['t'] - a < .16 for b in self.beats): a += .20
            if any(-.12 < x - a < .20 for x, _ in self.more): a += .30
            if -.24 < a < .02: continue                          # never start a shot with his eyes shut
            if a + sum(shape[:2]) + .7 * shape[2] > D: continue      # nor cut away from him with his eyes shut
            if H - .22 < a < H + .22: continue                  # nor hide the reaction
            keep.append(a)
        self.blink_times = [a for a in keep if a > 0]
        if kind == 'double' and D > 1.2 and rng.random() < .5:                          # nerves: sometimes one more right after
            keep += [a + .36 for a in [a for a in keep if a > 0][:1] if a + .7 < D]
        c, h, o = shape
        tr = []
        for lag in (0., 0.):
            y = z.copy()
            for a in keep:
                u = self.t - a - lag
                b = np.where(u < c, smooth(u / c), np.where(u < c + h, 1., 1 - smooth(np.clip((u - c - h) / o, 0, 1) ** .85)))
                y = np.maximum(y, np.where((u > 0) & (u < c + h + o), b, 0))
            tr.append(y)
        return tr[0], tr[1]

    def at(self, t):
        """Pose at second t of the shot."""
        x = (t + PRE) * HZ
        i = min(max(int(x), 0), self.n - 2); u = min(1., max(0., x - i))
        return {k: float(v[i] * (1 - u) + v[i + 1] * u) for k, v in self.S.items()}

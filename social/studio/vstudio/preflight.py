"""Preflight: score a video against RUBRIC.md from its spec, before any credits or render time are spent.

Every check here is a miss a blind critic really docked on a past video (Dec 10-21, 2026); the note next to each says
which. It reports ALL problems at once with the points they cost, instead of stopping at the first one, and gives the
best score the video can still get. A script with no voice yet is checked with estimated word timings, so the
expensive step (the ElevenLabs take) happens after the script is right, not before.

  python3 social/studio/vstudio preflight <spec.json> [--fix]     draft or voiced spec -> score, problems, fixes
  python3 social/studio/vstudio stills [set or mood word]         which Jake stills fit together

--fix writes the safe repairs into the spec (fictional label, CTA wording, punch beats on long holds).
"""
import glob, json, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.dirname(HERE)
sys.path[:0] = [p for p in (HERE, STUDIO) if p not in sys.path]
import engine, gfx, layout, voice  # noqa: E402

POINTS = {**{k: 5 for k in 'A1 A2 A3 A4 A5 B1 B2 B3 C1 C2 C3 C4 C5 D1 D2 E1 E2 E3'.split()}, 'F1': 3, 'F2': 3, 'F3': 4}
GATE = 90        # build refuses under this: critics find ~10 more points on top of what a spec shows, and the bar is 80
JOKE_SFX = re.compile(r'rimshot|ooh|scratch|womp|boing|fail|buzzer|laugh|gasp|crickets|ding|pop|aww|bonk|sad', re.I)
CONFLICT = re.compile(r"\b(wrong|trap|mistake|never|stop|lie|myth|vs\.?|beats?|lost|crash|why|secret|guess|roast(ed)?|froze|quit|"
                      r"blank|ghosted|panic(ked)?|worst|best|top|only|zero|no|nobody|dropped|tied|fail(ed)?|broke|paid|vibes|"
                      r"negative|half|twice|hundred|thousand|million|billion|trillion)\b", re.I)
PROMISE = re.compile(r"\b(get the job|land (the|an|your) (job|offer|internship)|guarantee|you will get|real interview question|100% free|"
                     r"completely free|no paywall)\b", re.I)
# words that got lost under the bed before (engine.clear_mix now catches and fixes this after the mix)
MISHEARD = {'elite': '"the lead" (Dec 21)', 'movers': '"David Hovers" (Dec 11)'}


def est_words(script):
    """Word timings for a script nobody has voiced yet. Fitted on 637 Liam words after pause tightening (Dec 10-21)."""
    out, t = [], 0.05
    for w in script.split():
        core = re.sub(r'\W', '', w)
        d = .059 + .058 * max(1, len(core))
        out.append([w, round(t, 3), round(t + d, 3)])
        t += d + (.163 if w[-1] in '.!?' else .129 if w[-1] in ',:;' else .059)
    return out


def _prev_specs(path, days=4):
    me = os.path.abspath(path)
    root = os.path.dirname(os.path.dirname(os.path.dirname(me)))
    out = []
    for p in sorted(glob.glob(os.path.join(root, '20??-??-??', 'v?', 'spec.json')), reverse=True):
        if p != me and p < me:
            out.append(p)
    return out[:days * 2]


def _cap(s):
    return s.get('type') == 'clip' and bool(re.search(r'(^|/)cap/|capture|sitecap', str(s.get('src'))))


def _events(shots, sec, cards, total):
    """Times when something new hits the eye: cuts, punch-ins, cards landing, end-card lines and beats."""
    ev = [0.0, total]
    for k, s in enumerate(shots):
        ev.append(sec[k])
        if s.get('punch_rel') is not None:
            ev.append(sec[k] + s['punch_rel'])
        z = s.get('zoom')
        if z and abs(z[0] - z[1]) > .05:
            ev.append(sec[k] + z[3])
    for s, e, kind, p in cards:
        ev.append(s)
        if kind == 'cta':
            at = p.get('line_at') or [0]
            ev += [s + a for a in at]
            t = s + max(at) + gfx.CTA_PULSE
            while t < e:
                ev.append(t); t += gfx.CTA_PULSE
    return sorted({round(min(max(x, 0), total), 2) for x in ev})


def quiet_lines(x, words, sr, gap=0.6, db=10.0):
    """Lines (words split at pauses or sentence ends) whose RMS sits `db` or more under the median line.
    A multi-voice track is stitched by hand (narrator + Jake + Maya); one take can arrive 25 dB quieter (Ep 11)."""
    import numpy as np
    lines, cur = [], []
    for w in words:
        if cur and (w[1] - cur[-1][2] > gap or cur[-1][0].endswith(('.', '?', '!'))) and len(cur) >= 3:
            lines.append(cur); cur = []
        cur.append(w)
    if cur:
        lines.append(cur)
    lev = []
    for ln in lines:
        seg = np.asarray(x[int(ln[0][1] * sr):int(ln[-1][2] * sr)], dtype=np.float64)
        if len(seg) > sr // 10:
            lev.append((' '.join(w[0] for w in ln), 20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-9)))
    if len(lev) < 3:
        return []
    med = float(np.median([l for _, l in lev]))
    return sorted([(t, med - l) for t, l in lev if med - l >= db], key=lambda r: -r[1])


def analyze(path, auto=True, words=None):
    spec = engine.load_spec(path)
    fails, warns, notes = [], [], []
    F = lambda item, msg, fix='': fails.append({'item': item, 'msg': msg, 'fix': fix})
    Wn = lambda item, msg, fix='': warns.append({'item': item, 'msg': msg, 'fix': fix})
    # ---- voice or estimate
    v = spec['voice']
    draft = words is None and not (os.path.exists(v['file'] or '') and v.get('words') and os.path.exists(v['words']))
    script = spec.get('script', '')
    if words is not None:
        vo_dur = words[-1][2]
    elif draft:
        words = est_words(script)
        vo_dur = words[-1][2] if words else 0
    else:
        x = voice.decode(v['file'], 8000)
        t = v.get('tighten', {'max_gap': .32, 'keep': .2})
        words = voice.load_words(v['words'])
        if t:
            x, words = voice.tighten(x, words, t.get('max_gap', .32), t.get('keep', .2), sr=8000, hold=t.get('hold'))
        vo_dur = len(x) / 8000
        quiet = quiet_lines(x, words, 8000)
        if quiet:
            F('V1', f'"{quiet[0][0][:40]}" is {quiet[0][1]:.0f} dB under the rest of the voice (Whisper and viewers lose it)',
              'raise that take before mixing (KUBRICK Ep 11: Maya\'s line came back at -52 dB RMS, QA heard nothing)')
    total = vo_dur + spec.get('tail', .5)
    said = ' '.join(w[0] for w in words)
    clock = engine.Clock(words, total)
    # ---- timeline
    try:
        order = sorted(spec['shots'], key=lambda s: clock(s.get('at', 0)))
        starts = [clock(s.get('at', 0)) for s in order]
        cards = engine.resolve_cards(spec, clock, words, order, starts)
        for s in order:
            if s.get('punch') is not None:
                clock(s['punch'])
        for s in spec.get('sfx', []):
            clock(s['at'])
    except (ValueError, IndexError) as e:
        return {'spec': path, 'draft': draft, 'score_max': 0, 'fails': [{'item': 'BUILD', 'msg': str(e), 'fix': 'fix the anchor word'}],
                'warns': [], 'auto': [], 'length': round(total, 1), 'words': len(words)}
    # ---- anchors (ATHENA, Dec 23): "w:Public." also matched the "public" in the hook line and flashed the
    # answer board in second 1. A shot that resolves earlier than the shot listed before it is almost always
    # an unnumbered anchor hitting an earlier copy of its word.
    listed = spec['shots']
    for k in range(1, len(listed)):
        a, b = listed[k - 1].get('at', 0), listed[k].get('at', 0)
        ta, tb = clock(a), clock(b)
        if tb < ta:
            ref = str(b)
            word = ref[2:].split('#')[0].rstrip('+-0123456789.') if ref.startswith('w:') else ref
            n = sum(1 for w in words if engine._norm(w[0]) == engine._norm(word.split('-')[0])) if ref.startswith('w:') else 0
            Wn('ANCH', f'shot {k} ({ref}) lands at {tb:.1f}s, before shot {k - 1} ({a}) at {ta:.1f}s'
               + (f': "{word}" is said {n}x' if n > 1 else ''), 'number the anchor, e.g. w:Word#2, or reorder the shots')
    starts[0] = 0.0
    sec = [round(x * 30) / 30 for x in starts] + [round(total * 30) / 30]
    shots = order
    for k, s in enumerate(shots):
        if s.get('type') == 'color' and s.get('todo'):   # APOLLO Dec 29: 10 'todo' color shots = 12 s of blank screen
            F('E1', f'shot {k} is a color shot still marked todo ("{str(s["todo"])[:40]}"): nothing on screen', 'add the card it describes, then delete "todo"')
        if s.get('type') == 'color' and s.get('board') and sec[k + 1] - sec[k] > 1.8:
            # ATHENA Jan 1 + Jan 2: ZEUS rank reveals as flat color shots failed "picture band moves" at render time
            Wn('E1', f'shot {k} is a flat color board ("{str(s["board"])[:30]}") held {sec[k + 1] - sec[k]:.1f}s: the QA band gate will fail it',
               'draw it as a rankboard still with move push (see social/godsquad/2027-01-02/boards.py)')
        if s.get('punch') is not None:
            s['punch_rel'] = clock(s['punch']) - sec[k]
    caps = engine.chunk_captions(words, spec.get('captions', {}), total, sec[1:-1])
    pref = spec.get('captions', {}).get('zone', 'lower')
    if auto and spec.get('auto_layout', True):
        notes = layout.auto(shots, sec, cards, caps, pref)
    missing = sorted({s.get('img') or s.get('src') for s in shots if (s.get('img') or s.get('src')) and
                      not os.path.exists(s.get('img') or s.get('src'))})

    # ---- acting: a typo in a mood would quietly play him deadpan; a new still without a rig only gets a camera move
    import acting
    from act import KEYS, MOODS
    for k, s in enumerate(shots):
        if s.get('type') != 'still' or s.get('act') is False or spec.get('act') is False or not layout.info(s):
            continue
        a = s.get('act'); m = a if isinstance(a, str) else a.get('mood') if isinstance(a, dict) else None
        if m and m not in MOODS and not any(re.search(q, m.lower()) for _, q in KEYS):
            Wn('ACT', f'shot {k}: mood "{m}" is not one he can play', 'use one of: ' + ', '.join(MOODS))
        if os.path.exists(s.get('img') or '') and not acting.rigged(s['img']) and acting.rig_row(s['img']).get('rig') is not False:
            Wn('ACT', f'shot {k}: {os.path.basename(s["img"])} has no rig, so he only gets a camera move', 'bash social/studio/jakerig/add.sh ' + os.path.basename(s['img']))

    # ---- measure every card once
    meas = []
    for s, e, kind, p in cards:
        gfx.FIT_LOG = []
        bb = layout.card_box(kind, dict(p, _m=len(meas)), 3.0)
        sizes, gfx.FIT_LOG = gfx.FIT_LOG, None
        meas.append((s, e, kind, p, bb, sizes))
    text_of = lambda p, kind: ' '.join(str(t[0] if isinstance(t, (list, tuple)) else t) for t in p.get('lines') or []) + ' ' + \
        ' '.join(str(p.get(k) or '') for k in ('rank', 'name', 'sub', 'change', 'header', 'note', 'l1', 'l2'))
    all_text = ' '.join(text_of(p, k) for _, _, k, p in cards)

    # ================= A truth
    stats = [(s, k, p) for s, e, k, p in cards if k in ('text', 'rank', 'title') and re.search(r'\d', text_of(p, k))
             and not re.search(r'fictional|level 1|min\b', text_of(p, k), re.I)]
    if stats and not any(p.get('source') for _, _, p in stats):
        # a calculator result shown over the calculator is its own source; a survey, a rank or a pay figure is not
        hard = any(k != 'text' or re.search(r'median|average|survey|salary|pay\b|rank|#\d|T-\d|\bof \d+', text_of(p, k), re.I) for _, k, p in stats)
        (F if hard else Wn)('A1', f'{len(stats)} number card(s) and no source on screen', 'add "source": "..." to the first number card (Dec 21)')
    m = PROMISE.search(said + ' ' + script + ' ' + all_text)
    if m:
        F('A2', f'banned promise or claim: "{m.group(0)}"', 'say what the tool does, never the result')
    jake = [s for s in shots if s.get('type') in ('still', 'clip', 'talk', 'puppet') and (layout.info(s) or 'jake' in str(s).lower())]
    if (jake or 'jake' in said.lower()) and not re.search(r'fictional', all_text, re.I):
        F('A5', 'no "Jake is fictional" line on screen', 'hook card: "note": "Jake is fictional · AI-generated" (Dec 10, 16, 21)')

    # ================= B hook
    early = [x for x in meas if x[0] <= 1.0]
    ht = ' '.join(re.sub(r'\b(jake is fictional|ai-generated)\b', '', text_of(p, k), flags=re.I) for _, _, k, p, _, _ in early)
    big = max((sz for x in early for t, sz in x[5]), default=0)
    if not early:
        F('B2', 'no text on screen in the first second', 'hook card from 0 with the number or the conflict in it')
    else:
        if not re.search(r'[\d$%]', ht) and not CONFLICT.search(ht) and '?' not in ht:
            F('B2', f'hook text has no number, conflict or question: "{ht.strip()}"', 'put the number or the twist in the hook line (Dec 21: held at 72)')
        elif big < 56:
            F('B2', f'hook text renders at {big}px', 'max 16 characters a line, 2-3 lines, or "sizes": [110, 150] (Dec 15: ~50px was docked)')
        elif big < 80:
            Wn('B2', f'hook text renders at {big}px (aim for 80+)', 'shorter lines, or "sizes"')
        if early[0][0] > .1:
            Wn('B1', f'hook card lands at {early[0][0]:.1f}s, not on frame 1', '"from": 0')
    first = shots[0]
    if first['type'] in ('still', 'clip', 'talk') and first['type'] == 'still' and not layout.info(first):
        Wn('B1', 'first frame is not a known Jake face', 'open on a library still or add its face box to faces.json')

    # ================= C picture
    hair = {}
    for k, s in enumerate(shots):
        obs = layout.obstacles(sec[k], sec[k + 1], cards, caps, shots[k].get('cap_zone') or pref)
        for what, (secs, worst) in layout.overlaps(s, sec[k], sec[k + 1], obs).items():
            if secs >= .35 and worst >= .08:
                F('C1', f'{what} covers {worst:.0%} of his face for {secs:.1f}s in shot {k} ({os.path.basename(s.get("img") or s.get("src") or "")}, {sec[k]:.1f}s)',
                  'use a still with the face higher or smaller (vstudio stills), or shorten the card')
        # KUBRICK Ep 10 (Dec 27): Ep 9's doc card brushed the top of Jake's hair at 3 s and passed, because the face box starts
        # at the brow. HAIR = the band above the brow (45% of the face height); a card sitting in it for 0.3 s+ is flagged,
        # and so is a card over a second face in the still (faces.json "others": Priya, Dev, Chloe).
        rec = layout.info(s)
        if rec and s.get('type', 'still') in ('still', 'talk'):
            n = max(1, int((sec[k + 1] - sec[k]) / .1))
            for i in range(n):
                t = (i + .5) * (sec[k + 1] - sec[k]) / n
                f = layout.face_px(s, t, sec[k + 1] - sec[k])
                fh = f[3] - f[1]
                for y0, y1, what, x0, x1, a, b in obs:
                    if what == 'caption' or not (a <= sec[k] + t < b):
                        continue
                    if min(f[2], x1) - max(f[0], x0) > .2 * (f[2] - f[0]) and y1 > f[1] - .45 * fh and y0 < f[1]:
                        hair.setdefault((k, what), [0, sec[k] + t])[0] += (sec[k + 1] - sec[k]) / n
            for ob in rec.get('others') or []:
                sh = dict(s, face=ob)
                for what, (secs, worst) in layout.overlaps(sh, sec[k], sec[k + 1], obs).items():
                    if secs >= .35 and worst >= .15 and what != 'caption':
                        Wn('C1', f'{what} covers {worst:.0%} of the second face in shot {k} for {secs:.1f}s', 'move the card off Priya/Dev/Chloe too')
    for (k, what), (secs, at) in hair.items():
        if secs >= .3:
            Wn('C1', f'{what} sits on Jake\'s hair in shot {k} for {secs:.1f}s (from {at:.1f}s)', 'move the card up/down or start the shot tighter (Ep 9 doc card, Dec 25)')
    for i, a in enumerate(meas):
        for b in meas[i + 1:]:
            lap = min(a[1], b[1]) - max(a[0], b[0])
            if lap < .2 or not a[4] or not b[4]:
                continue
            ix = min(a[4][2], b[4][2]) - max(a[4][0], b[4][0]); iy = min(a[4][3], b[4][3]) - max(a[4][1], b[4][1])
            if ix > 0 and iy > 12:
                F('C1', f'{a[2]} card "{text_of(a[3], a[2]).strip()[:28]}" and {b[2]} card "{text_of(b[3], b[2]).strip()[:28]}" overlap {iy}px for {lap:.1f}s',
                  'different zones, or end one before the other starts')
        if a[2] == 'hook' and a[3].get('hide_captions') is False:
            F('C1', 'captions repeat the hook card under it', 'drop "hide_captions": false (Dec 16, 21)')
        # KUBRICK Ep 10: Ep 9 hid "Pencils down. He is free." under the associate's email (hide_captions on a notif)
        if a[2] not in ('hook', 'cta') and a[3].get('hide_captions'):
            lost = [c for c in caps if c[0] < a[1] - .1 and c[1] > a[0] + .1]
            if lost:
                Wn('C5', f'{a[2]} card at {a[0]:.1f}s hides {len(lost)} caption(s) of spoken words', 'drop "hide_captions" (captions move to the free band)')
    # KUBRICK Ep 10: "The car home." vanished: a text card held the lower band and the chat card the top band, so the
    # caption had nowhere to go (no card asked to hide it)
    for c in caps:
        mid = (c[0] + c[1]) / 2
        on = [(k_, p_) for s_, e_, k_, p_ in cards if s_ <= mid < e_]
        if any(p_.get('hide_captions', k_ == 'hook') or k_ == 'cta' for k_, p_ in on):
            continue
        busy = {p_.get('zone') for k_, p_ in on if not p_.get('caps_free')}
        busy |= {'lower'} if busy & {'low', 'under'} else set()
        if 'lower' in busy and ('top' in busy or 'center' in busy):
            Wn('C5', f'caption "{c[2]}" at {c[0]:.1f}s has no free band (cards fill top and lower)', 'end one card earlier')
    for s, e, kind, p, bb, sizes in meas:
        k = max(i for i, x in enumerate(sec[:-1]) if x <= s + .05)
        if _cap(shots[k]) and bb and kind in ('text', 'title', 'rank') and bb[1] < 1100 and bb[3] > 420 and not p.get('caps_free'):
            Wn('C1', f'{kind} card "{text_of(p, kind).strip()[:30]}" sits on the site capture and cuts its text', 'zone "low" (under the window) or a color shot behind it (Dec 10, 13)')
        if bb and bb[3] > layout.UI_BOTTOM + 4:
            F('C2', f'{kind} card "{text_of(p, kind).strip()[:30]}" ends at y={bb[3]}, under the app caption', 'shorter lines or fewer of them')
        if bb and bb[2] > 960 and bb[3] > 1100:
            F('C2', f'{kind} card "{text_of(p, kind).strip()[:30]}" reaches x={bb[2]}, under the like/share buttons', 'zone "lower"')
        small = [(t, z) for t, z in sizes if z < 34 and not str(t).lower().startswith('source') and t not in (p.get('source'), p.get('header'))]
        if small:
            F('C4', f'{kind} card text at {small[0][1]}px: "{small[0][0][:40]}"', 'shorter text or a bigger size (34px minimum)')
    _stills(shots, sec, words, said, path, F, Wn, series=bool(spec.get('series')))
    if spec.get('series'):
        _fresh(shots, path, F, Wn)
    for s, e, txt, hl in caps:
        bare = txt.strip()
        if engine._norm(bare) in engine.STOP and len(bare.split()) == 1:
            hidden = any(a <= s < b and (k in ('cta', 'hook')) for a, b, k, p in cards)
            if not hidden:
                F('C4', f'orphan caption "{bare}" at {s:.1f}s', 'add a "phrases" pair that keeps it with the next word (Dec 13)')

    # ================= D audio
    for w in words:
        if engine._norm(w[0]) in MISHEARD:
            Wn('D1', f'"{w[0]}" has been heard as {MISHEARD[engine._norm(w[0])]}', 'the build listens to the mix and clears it; an easier word is safer')
            break
    for q in spec.get('sfx', []):
        t = clock(q['at'])
        hit = next((w for w in words if w[1] - .06 <= t <= w[1] + .1), None)
        prev_end = max((w[2] for w in words if w[2] <= t + .02), default=0)
        if hit and q.get('gain', 1) >= .7 and t - prev_end < .25 and t > .3:
            Wn('D1', f'{os.path.basename(q["file"])} lands on the word "{hit[0]}" at {t:.1f}s and can mask it', 'anchor it to the end of the punchline word (Dec 11)')

    # ================= E pacing
    lo, hi = spec.get('length', [25, 60])
    if not lo <= total <= hi:
        (Wn if draft and lo - 1.5 <= total <= hi + 2 else F)('E2', f'{"about " if draft else ""}{total:.1f}s long, outside {lo}-{hi}s',
                                                            f'{"add" if total < lo else "cut"} about {abs((lo + 2 if total < lo else hi - 2) - total) * 2.3:.0f} words')
    silent = total - words[-1][2]
    if silent > spec.get('max_tail', 1.5) + 1e-6:
        F('E1', f'{silent:.1f}s of silence after the last word', '"tail": 0.8')
    ev = _events(shots, sec, cards, total)
    for a, b in zip(ev, ev[1:]):
        k = max(i for i, x in enumerate(sec[:-1]) if x <= a + 1e-6)
        moving = shots[k]['type'] in ('clip', 'talk')      # a recording or a talking shot moves by itself
        if b - a > (3.4 if moving else 2.6):
            (F if b - a > (4.8 if moving else 3.8) else Wn)('E1', f'nothing new on screen from {a:.1f}s to {b:.1f}s ({b - a:.1f}s, "{" ".join(w[0] for w in words if a <= w[1] < b)[:44]}")',
                                                         'add a cut or a "punch" on the key word in there')
    run, worst_run = 0.0, 0.0
    for k, s in enumerate(shots):
        run = run + sec[k + 1] - sec[k] if _cap(s) else 0.0
        worst_run = max(worst_run, round(run, 1))
    jokes = [q for q in spec.get('sfx', []) if JOKE_SFX.search(os.path.basename(q['file']))]
    if worst_run > 6.0:       # docked in 4 of the 10 ads that did it; the two with real jokes on both sides got away with it
        (F if len(jokes) < 2 else Wn)('E3', f'{worst_run}s of site screens in a row', 'cut to a Jake reaction inside it, 6 s at most (Dec 11, 16, 21)')
    if len(jokes) < 2:
        Wn('E3', f'{len(jokes)} joke beat(s)', 'two real jokes with a sound on each punchline (Dec 11: "one joke only")')

    # ================= F packaging
    nrm = lambda t: re.sub(r"[^a-z0-9 ]", '', t.lower().replace('-', ' ')).split()
    for s, e, kind, p in cards:
        if kind == 'hook':
            t = nrm(' '.join(x if isinstance(x, str) else x[0] for x in p.get('lines', [])))
            if t and ' '.join(t) not in ' '.join(nrm(said)):
                (Wn if p.get('lint_ok') else F)('F1', f'hook card "{" ".join(t)}" is not what the voice says', 'same words on screen and in the voice (Dec 14)')
    txt_all = said + ' ' + script
    if not re.search(r'm\s*-?\s*(n|and|&)\s*-?\s*a\s*-?\s*prep\s*(dot|\.)\s*com|mnaprep', txt_all, re.I):
        F('F2', 'the voice never says the site', 'last line: "Try Level 1 free, five minutes: mnaprep dot com slash play." (docked in all 3 rounds Dec 21)')
    ctas = [p for _, _, k, p in cards if k == 'cta']
    ct = ' '.join(text_of(p, 'cta') for p in ctas)
    if not ctas or 'mnaprep.com' not in ct or 'PREP' not in ct:
        F('F2', 'end card needs Comment "PREP" and mnaprep.com/play', '--fix writes it')
    for f in glob.glob(os.path.join(spec['_base'], 'caption-*.txt')):
        t = open(f).read()
        if 'mnaprep.com' not in t:
            F('F2', f'{os.path.basename(f)} has no mnaprep.com line', 'Play Level 1 free: mnaprep.com/play (link in bio)')
        elif 'PREP' not in t:
            Wn('F2', f'{os.path.basename(f)} does not ask for Comment PREP')

    items = {f['item'] for f in fails}
    score = 100 - sum(POINTS.get(i, 0) for i in items)
    if missing:
        warns.append({'item': 'FILES', 'msg': f'{len(missing)} file(s) not there yet: ' + ', '.join(os.path.basename(x) for x in missing[:6]), 'fix': ''})
    return {'spec': path, 'draft': draft, 'score_max': score, 'fails': fails, 'warns': warns, 'auto': notes,
            'length': round(total, 1), 'words': len(words), 'voice_credits_est': len(script) // 2 if draft else None}


def _stills(shots, sec, words, said, path, F, Wn, series=False):
    """C3: banned, repeated, mixed rooms/clothes, and Jake staring at us silently while "he" talks."""
    d = layout.db()
    banned, faces = d.get('_banned', {}), d.get('_faces', {})
    use = {}
    first_person = len(re.findall(r"\b(I|I'm|I've|my|me)\b", said)) >= 3
    for k, s in enumerate(shots):
        b = os.path.basename(s.get('img') or '')
        if b in banned:
            F('C3', f'{b} is banned: {banned[b]}', 'pick another (vstudio stills)')
        if b in faces:
            if not (use.get(b) and use[b][-1] == k - 1):      # two shots in a row on one still = one longer shot
                use.setdefault(b, []).append(k)
            else:
                use[b][-1] = k
            if faces[b].get('warn'):
                Wn('C3', f'{b}: {faces[b]["warn"]}')
            talk = sum(max(0, min(w[2], sec[k + 1]) - max(w[1], sec[k])) for w in words)
            if first_person and s['type'] == 'still' and faces[b]['look'] == 'camera' and talk > 1.6 and b not in banned:
                F('C3', f'Jake looks at us with a still mouth for {talk:.1f}s of his own line (shot {k}, {b})', 'a still where he looks at the phone/laptop, or a talking shot (Dec 10, 11, 21)')
        elif s['type'] == 'still' and s.get('img') and 'jake' in s['img'].lower():
            Wn('C3', f'{b} has no face box, so cards cannot avoid his face', 'vstudio faces <still>, then add it to faces.json')
    rep = sum(len(v) - 1 for v in use.values())
    if rep >= 2:
        F('C3', f'{rep} repeated shots ({", ".join(k for k, v in use.items() if len(v) > 1)})', 'one reaction per beat: vstudio stills lists unused ones in the same set (Dec 12-15)')
    elif rep:
        Wn('C3', f'{", ".join(k for k, v in use.items() if len(v) > 1)} is used twice')
    outfits = {faces[b]['outfit'] for b in use}
    sets = {}
    for b in use:
        sets.setdefault(faces[b]['set'], []).append(b)
    if series and (len(outfits) > 1 or len(sets) > 2):   # story episodes move through rooms on purpose (Bekir, Dec 23: "switch up the shots of jake")
        Wn('C3', f'{len(sets)} sets, {len(outfits)} outfit notes: check by eye that Jake wears the same clothes')
    elif len(outfits) > 1:
        F('C3', f'Jake changes clothes: {", ".join(sorted(outfits))}', 'one outfit per video (Dec 10, 11)')
    elif len(sets) > 2:
        F('C3', f'{len(sets)} different rooms/lights: ' + '; '.join(f'{k} ({", ".join(v)})' for k, v in sets.items()), 'stay in two sets at most (docked Dec 11, 14, 15, 21)')
    if use:
        hook = next(iter(use))
        for p in _prev_specs(path, 2)[:3]:
            try:
                s0 = json.load(open(p))['shots'][0]
            except (OSError, ValueError, KeyError, IndexError):
                continue
            if os.path.basename(s0.get('img') or '') == hook:
                Wn('B3', f'same opening still as {"/".join(p.split(os.sep)[-3:-1])} ({hook}): the covers look identical in the feed', 'open on another face')
                break


BRIGHT_MIN = 0.30   # mean luma of a series shot's still (0-1)


def _jake_media(spec_path):
    """every Jake still/clip an episode spec (and its shots.json) uses, by file name"""
    out, base = set(), os.path.dirname(spec_path)
    try:
        sp = json.load(open(spec_path))
    except (OSError, ValueError):
        return out
    for s in sp.get('shots', []):
        for k in ('img', 'src'):
            v = str(s.get(k) or '')
            if '/lib/jake' in v or ('/lib/shots/' in v and 'jake' in v):
                out.add(os.path.basename(v) if k == 'img' else v.split('/lib/shots/')[-1].split('/')[0])
    try:
        for s in json.load(open(os.path.join(base, 'shots.json'))).get('shots', []):
            v = str(s.get('direct') or s.get('init') or '')
            if s.get('jake', True) and '/lib/jake' in v:
                out.add(os.path.basename(v))
    except (OSError, ValueError):
        pass
    return out


def _fresh(shots, path, F, Wn):
    """FRESH (Bekir, Dec 23, on Ep 6: "u are using alot of the same shots ... switch up the shots of jake"):
    a series episode (spec "series": true) reuses no Jake still/clip of the last 3 episodes and shows >= 4 distinct Jake angles."""
    me = os.path.abspath(path)
    root = os.path.dirname(os.path.dirname(os.path.dirname(me)))
    prev = [p for p in sorted(glob.glob(os.path.join(root, '20??-??-??', 'ep*', 'spec.json'))) if p < me and p != me][-3:]
    mine = _jake_media(me)
    old = set().union(*[_jake_media(p) for p in prev]) if prev else set()
    again = sorted(mine & old)
    if again:
        F('C3', f'Jake shots reused from the last 3 episodes: {", ".join(again)}', 'new stills/angles (FRESH rule, kubrick.md)')
    jake = {os.path.basename(str(s.get('img'))) for s in shots if '/lib/jake' in str(s.get('img') or '')}
    jake |= {m for m in mine if not m.endswith(('.jpg', '.png'))}
    if len(jake | mine) < 4:
        F('C3', f'only {len(jake | mine)} distinct Jake angles (min 4)', 'add a low angle / over-the-shoulder / profile / wide (FRESH rule)')
    # BRIGHT: Ep 6's night stills sat at 0.20-0.32 mean luma (aes 4.87); Ep 7's lit sets 0.36-0.56
    from PIL import Image, ImageStat
    base = os.path.dirname(me)
    for k, s in enumerate(shots):
        f = s.get('img') or (os.path.join(os.path.dirname(str(s.get('src'))), 'still.png') if s.get('src') else '')
        f = f if os.path.isabs(f) else os.path.join(base, f)
        if not f or not os.path.exists(f):
            continue
        lum = ImageStat.Stat(Image.open(f).convert('L').resize((270, 480))).mean[0] / 255
        if lum < BRIGHT_MIN:
            F('C3', f'shot {k} is underexposed (mean luma {lum:.2f} < {BRIGHT_MIN})', 'lift the exposure or pick a lit set (BRIGHT rule, kubrick.md)')
    _warp_gate(shots, base, F, Wn)


def _clip_motion(path, n=72):
    """(warp, own) of one clip's first n frames: what flicker/morph is left after following the motion, and how much
    things really move (vjudge)."""
    import cv2
    import vjudge
    cap, fr = cv2.VideoCapture(path), []
    fps = cap.get(cv2.CAP_PROP_FPS) or 24
    while len(fr) < n:
        ok, f = cap.read()
        if not ok:
            break
        fr.append(f)
    cap.release()
    if len(fr) < 3:
        return 0.0, 0.0
    m = vjudge.motion(fr, fps)
    return m['warp_err'], m['own']


RIG_WARP = 2.0   # worst per-shot warp of a rigged Living Jake still (Ep 7 + Ep 8 measured 1.1-2.4, median ~1.7)


def _warp_gate(shots, base, F, Wn):
    """WARP (KUBRICK Dec 24; made fair Dec 25). A series clip that is messier than a rigged still FAILS before the build,
    but only when the mess is more than its own movement explains. The first version failed every clip over RIG_WARP, so
    it threw out real running and walking (MiniMax H3's clean run: warp 5.8, motion 6.1) and taught the bots to ship
    near-still shots."""
    from director import warp_limit
    for k, s in enumerate(shots):
        if s.get('type') != 'clip' or not s.get('src'):
            continue
        f = s['src'] if os.path.isabs(s['src']) else os.path.join(base, s['src'])
        if not os.path.exists(f):
            continue
        w, own = _clip_motion(f)
        most = warp_limit(own, RIG_WARP)
        if w > most:
            F('C3', f'shot {k} clip warps {w:.2f} (> {most:.2f} for how much it moves, {own:.2f}): {"/".join(f.split(os.sep)[-3:-1])}',
              'another take (next seed), or a rigged still + camera move')


# ---------------------------------------------------------------- repairs
def fix(path):
    """Write the repairs that need no judgement into the spec. Returns what changed."""
    raw = json.load(open(path))
    r = analyze(path)
    done = []
    items = {f['item'] for f in r['fails']}
    cards = raw.setdefault('cards', [])
    if 'A5' in items:
        h = next((c for c in cards if c['kind'] == 'hook'), None)
        if h:
            h['note'] = 'Jake is fictional · AI-generated'
            done.append('fictional label under the hook')
    if 'F2' in items:
        cta = next((c for c in cards if c['kind'] == 'cta'), None)
        want = ['Comment "PREP" for the course', 'mnaprep.com/play', 'Level 1 · 5 min · free to start']
        if cta is not None and cta.get('lines') != want:
            cta['lines'] = want
            done.append('end card wording')
    for c in cards:
        if c['kind'] == 'hook' and c.get('hide_captions') is False:
            c.pop('hide_captions'); done.append('captions hidden under the hook')
    # a hold with nothing happening: punch in on the longest word in the middle of it
    spec = engine.load_spec(path)
    v = spec['voice']
    if v.get('words') and os.path.exists(v['words']) and os.path.exists(v['file']):
        for f in [x for x in r['fails'] + r['warns'] if x['item'] == 'E1' and 'nothing new' in x['msg']]:
            a, b = map(float, re.search(r'from ([\d.]+)s to ([\d.]+)s', f['msg']).groups())
            x = voice.decode(v['file'], 8000)
            t = v.get('tighten', {'max_gap': .32, 'keep': .2})
            words = voice.load_words(v['words'])
            if t:
                x, words = voice.tighten(x, words, t.get('max_gap', .32), t.get('keep', .2), sr=8000, hold=t.get('hold'))
            clock = engine.Clock(words, len(x) / 8000 + raw.get('tail', .5))
            mid = [(len(engine._norm(w[0])), i) for i, w in enumerate(words) if a + .8 <= w[1] <= b - .6]
            sh = [s for s in raw['shots'] if clock(s.get('at', 0)) <= a + .02]
            if mid and sh:
                s = max(sh, key=lambda q: clock(q.get('at', 0)))
                if s.get('type') == 'still' and s.get('punch') is None:
                    i = max(mid)[1]
                    s['punch'] = f'w:@{i}'
                    done.append(f'punch-in on "{words[i][0]}" at {words[i][1]:.1f}s')
    if done:
        json.dump(raw, open(path, 'w'), indent=1, ensure_ascii=False)
    return done


def show(r, log=print):
    log(f"preflight {'(draft, estimated timing) ' if r['draft'] else ''}{r['length']}s, {r['words']} words: "
        f"best possible score {r['score_max']}/100" + ('' if r['score_max'] >= GATE else f'  << under {GATE}: fix before building'))
    for f in sorted(r['fails'], key=lambda f: f['item']):
        log(f"  FAIL {f['item']:<3} -{POINTS.get(f['item'], 0)}  {f['msg']}\n            fix: {f['fix']}")
    for f in sorted(r['warns'], key=lambda f: f['item']):
        log(f"  warn {f['item']:<3}     {f['msg']}" + (f"  ({f['fix']})" if f['fix'] else ''))
    for n in r['auto']:
        log(f'  auto      {n}')


def stills(q=None, log=print, root=None):
    """Library stills by set, freshest (least recently used) first."""
    d = layout.db()
    root = root or os.path.join(STUDIO, '..', 'godsquad')
    last = {}
    for p in sorted(glob.glob(os.path.join(root, '20??-??-??', 'v?', 'spec.json'))):
        day = p.split(os.sep)[-3]
        for s in json.load(open(p)).get('shots', []):
            if s.get('img'):
                last[os.path.basename(s['img'])] = day
    by = {}
    for n, r in d.get('_faces', {}).items():
        if n in d.get('_banned', {}) or (q and q.lower() not in json.dumps(r).lower() + n.lower()):
            continue
        by.setdefault((r['set'], r['outfit']), []).append((last.get(n, ''), n, r))
    for (st, of), v in sorted(by.items(), key=lambda kv: -len(kv[1])):
        log(f'{st} / {of}')
        for day, n, r in sorted(v, key=lambda x: (x[0], x[1])):
            log(f"  {n:<34} looks {r['look']:<7} {r['mood']:<44} last used {day or 'never'}")
    return by


def run(path, do_fix=False, log=print, auto=True):
    t = time.time()
    if do_fix:
        for _ in range(3):
            ch = fix(path)
            for c in ch:
                log('  fixed: ' + c)
            if not ch:
                break
    r = analyze(path, auto=auto)
    r['secs'] = round(time.time() - t, 1)
    show(r, log)
    json.dump({k: v for k, v in r.items() if k != 'spec'}, open(os.path.join(os.path.dirname(os.path.abspath(path)), 'preflight.json'), 'w'),
              indent=1, ensure_ascii=False)
    return r

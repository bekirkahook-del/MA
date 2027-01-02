#!/usr/bin/env python3
"""ratchet: every video is scored out of 100 against the LAST video, and then becomes the new bar.
Bekir, Dec 11: "you're going to score it out of 100 ... after that you reset your standards. So an 84 would become a
60 ... no matter what, you reset to 60 from whatever you do the next time. So you're always getting better."

  python3 social/studio/ratchet.py measure <final.mp4> --script <vo/script.txt> --review <review.json> [--out m.json]
  python3 social/studio/ratchet.py score   <m.json>          # score vs the current bar (prints the table + total)
  python3 social/studio/ratchet.py accept  <m.json> --name ep3  # this video becomes the bar (per metric: the better one)
  python3 social/studio/ratchet.py show                         # the current bar + history

How a score works (per metric):
  equal to the bar                    -> 60
  better than the bar by one STEP     -> 100   (STEP = what "clearly better" means for that metric, below)
  worse by one STEP                   -> 20    (linear, clamped 0..100)
  total = weighted mean. Matching the last video is always 60: to score higher, this video has to beat it.
After accept, the bar takes the better value of each metric, so it can only go up.

Machine metrics (measured on the delivered mp4, 1080x1920):
  aes          LAION aesthetic, mean of 8 frames (Bekir's eye matched it on Dec 9)          higher, step 0.15
  mess         flicker / morph per unit of real motion (vjudge; plain `warp` until Dec 25)   lower,  step 10%
  alive        % of frame moving on its own (not just a camera move) (vjudge)               higher, step 10%
  frozen       % of frame steps with ~no change (vjudge)                                    lower,  step 2 pts
  first_move   seconds until the picture first changes (hook: motion inside 1.5 s)         lower,  step 0.25 s
  longest_still longest run of near-still frames, seconds (house rule: motion every 1.5 s)  lower,  step 0.25 s
  voice_match  faster-whisper transcript vs the locked script (pronunciation / clipped words) higher, step 0.02
  loud_err     |integrated LUFS + 14|                                                       lower,  step 0.3
Eye review (review.json, filled in by the director after looking at every frame; pass/fail):
  one_jake, framing (no edge-cut faces/hands, subject 40-60%), time_of_day, no_morph, story_clear, jokes_land (2),
  hook_1_5s, end_card, grammar_pronunciation, captions_clean.  eye = % passed. higher, step 10 pts.
Weights: eye 40%, aes 15%, mess 10%, alive 8%, frozen 5%, first_move 6%, longest_still 6%, voice_match 7%, loud_err 3%.
"""
import argparse, json, os, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, 'ratchet')
BAR = os.path.join(STATE, 'bar.json')
HIST = os.path.join(STATE, 'history.jsonl')
PY = os.path.expanduser('~/.venvs/jv/bin/python')

#            weight, direction (+1 higher is better), step, kind ('rel' = step is a fraction of the bar, 'abs')
SPEC = {
    'eye':           (0.40, +1, 10.0, 'abs'),
    'aes':           (0.15, +1, 0.15, 'abs'),
    'mess':          (0.10, -1, 0.10, 'rel'),
    'alive':         (0.08, +1, 0.10, 'rel'),
    'frozen':        (0.05, -1, 2.0, 'abs'),
    'first_move':    (0.06, -1, 0.25, 'abs'),
    'longest_still': (0.06, -1, 0.25, 'abs'),
    'voice_match':   (0.07, +1, 0.02, 'abs'),
    'loud_err':      (0.03, -1, 0.3, 'abs'),
}
EYE_ITEMS = ['one_jake', 'framing', 'time_of_day', 'no_morph', 'story_clear', 'jokes_land', 'hook_1_5s', 'end_card',
             'grammar_pronunciation', 'captions_clean',
             # Bekir, Dec 12: Ep 3 "sucked ... not about banking at all"; earlier: "no one is shown talking to each other"
             'banking_first', 'characters_talk']


_ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen ' \
        'seventeen eighteen nineteen'.split()
_TENS = 'x x twenty thirty forty fifty sixty seventy eighty ninety'.split()


def _num_words(n):
    n = int(n)
    if n < 20:
        return _ONES[n]
    if n < 100:
        return _TENS[n // 10] + ('' if n % 10 == 0 else ' ' + _ONES[n % 10])
    return str(n)


_ORD = {'one': 'first', 'two': 'second', 'three': 'third', 'five': 'fifth', 'eight': 'eighth', 'nine': 'ninth',
        'twelve': 'twelfth'}


def _ord_words(n):
    """31 -> "thirty first", 12 -> "twelfth", 20 -> "twentieth" (spoken ordinal of a day of the month)"""
    w = _num_words(n).split()
    last = w[-1]
    w[-1] = _ORD.get(last) or (last[:-1] + 'ieth' if last.endswith('ty') else last + 'th')
    return ' '.join(w)


def _norm_words(s):
    """Spoken-form words, so Whisper's "47", "8 p m" match a script's "forty-seven", "Eight p.m."
    (Dec 12: Ep 4 scored 0.917 on a perfect read purely on digit/abbreviation spelling)."""
    s = s.lower().replace('-', ' ')
    s = re.sub(r'\b([ap])\.? ?m\b\.?', r'\1m', s)
    s = re.sub(r'(\d)([ap]m)\b', r'\1 \2', s)                      # Dec 25 (Ep 9): Whisper's "9pm", "40pm"
    s = re.sub(r'\b(1[0-2]|0?[1-9])[:.]?([0-5]\d)\b', lambda m: _num_words(m.group(1)) + ' ' +
               ('oh ' + _ONES[int(m.group(2))] if m.group(2)[0] == '0' else _num_words(m.group(2))), s)   # "12:01"/"1201" = "twelve oh one"
    s = re.sub(r'\b(\d{1,2})(st|nd|rd|th)\b', lambda m: _ord_words(m.group(1)), s)   # Dec 24: Whisper's "31st" = "thirty-first"
    s = re.sub(r'\b\d{1,2}\b', lambda m: _num_words(m.group()), s)
    s = re.sub(r'\bb ?real\b|\bbereal\b', 'be real', s)        # Dec 28 (Ep 9 v2): Whisper writes the app "Be Real" as "B Real"/"BeReal"
    out, run = [], False                                         # Dec 28: a spoken acronym is one word on both sides:
    for w in re.findall(r"[a-z0-9']+", s):                       # script "M D" = Whisper "MD"
        letter = len(w) == 1 and w not in 'ai'
        if letter and run:
            out[-1] += w
        else:
            out.append(w)
        run = letter
    return out


def voice_match(mp4, script):
    """Word-level match ratio between what Whisper hears and the locked script (difflib on words)."""
    import difflib
    from faster_whisper import WhisperModel
    m = WhisperModel('small.en', device='cpu', compute_type='int8')
    # decode with ffmpeg ourselves: this venv's PyAV is newer than faster-whisper's decode_audio expects
    import numpy as np
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', mp4, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    segs, _ = m.transcribe(np.frombuffer(raw, np.float32).copy(), language='en', vad_filter=False)
    heard = _norm_words(' '.join(s.text for s in segs))
    want = _norm_words(open(script).read())
    return round(difflib.SequenceMatcher(None, want, heard).ratio(), 3), ' '.join(heard)


def stills(mp4, fps):
    """first_move: s until mean abs frame diff first exceeds a small threshold; longest_still: longest run below it."""
    import cv2, numpy as np
    cap = cv2.VideoCapture(mp4); prev = None; d = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        g = cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (108, 192)).astype(np.float32)
        if prev is not None:
            d.append(float(np.abs(g - prev).mean()))
        prev = g
    th = 0.25                                     # same scale as director.stillness (0.15) but a touch looser
    first = next((i for i, x in enumerate(d) if x > th), len(d)) / fps
    run = best = 0
    for x in d:
        run = run + 1 if x <= th else 0
        best = max(best, run)
    return round(first, 2), round(best / fps, 2)


def measure(a):
    sys.path.insert(0, HERE)
    import vjudge as VJ
    from vstudio import vqa
    fr, fps = VJ.frames_of(a.mp4)
    m = {'file': os.path.relpath(a.mp4, os.path.dirname(HERE)), 'measured': time.strftime('%Y-%m-%d %H:%M')}
    import torch, pyiqa
    torch.set_num_threads(4)
    lm = pyiqa.create_metric('laion_aes', device='cpu')
    import numpy as np, cv2
    v = []
    for i in np.linspace(0, len(fr) - 1, 8).astype(int):
        rgb = cv2.cvtColor(fr[i], cv2.COLOR_BGR2RGB)[420:1500]
        with torch.no_grad():
            v.append(float(lm(torch.from_numpy(rgb).permute(2, 0, 1)[None].float() / 255)))
    m['aes'] = round(float(np.mean(v)), 3)
    del lm
    mo = VJ.motion(fr, fps)
    m['mess'], m['alive'], m['frozen'] = mo['mess'], mo['alive%'], mo['frozen%']
    m['warp'] = mo['warp_err']                    # kept for the record; not scored: it charged a video for moving
    del fr
    m['first_move'], m['longest_still'] = stills(a.mp4, fps)
    q = vqa.check(a.mp4)
    lu = q.get('loudness -14 LUFS (+/-1)', {}).get('value')
    m['loud_err'] = round(abs(lu + 14), 2) if lu is not None else 9.9
    m['voice_match'], m['heard'] = voice_match(a.mp4, a.script) if a.script else (None, '')
    rv = json.load(open(a.review)) if a.review else {}
    m['review'] = {k: bool(rv.get(k, False)) for k in EYE_ITEMS}
    m['review_notes'] = rv.get('notes', '')
    m['eye'] = round(100.0 * sum(m['review'].values()) / len(EYE_ITEMS), 1)
    out = a.out or os.path.splitext(a.mp4)[0] + '.ratchet.json'
    json.dump(m, open(out, 'w'), indent=1)
    print(json.dumps({k: m[k] for k in SPEC}, indent=1)); print('->', out)
    return m


def metric_score(k, val, bar):
    w, sign, step, kind = SPEC[k]
    if val is None or bar is None:
        return None
    s = step * abs(bar) if kind == 'rel' else step
    if s == 0:
        s = step
    r = sign * (val - bar) / s
    return max(0.0, min(100.0, 60.0 + 40.0 * r))


def score_of(m, bar):
    rows, tot, wsum = [], 0.0, 0.0
    for k, (w, *_rest) in SPEC.items():
        sc = metric_score(k, m.get(k), bar.get(k))
        rows.append((k, m.get(k), bar.get(k), sc, w))
        if sc is not None:
            tot += w * sc; wsum += w
    return (round(tot / wsum, 1) if wsum else None), rows


def score(a):
    m = json.load(open(a.m))
    bar = json.load(open(BAR)) if os.path.exists(BAR) else {}
    if not bar:
        print('no bar yet: this video sets it (= 60 by definition). Run accept.'); return
    total, rows = score_of(m, bar['metrics'])
    print(f"vs bar '{bar['name']}' (= 60):")
    print(f"{'metric':14s} {'this':>8s} {'bar':>8s} {'score':>6s} {'weight':>6s}")
    for k, v, b, sc, w in rows:
        print(f"{k:14s} {v!s:>8s} {b!s:>8s} {('%.0f' % sc) if sc is not None else '-':>6s} {w:>6.2f}")
    fails = [k for k, ok in m.get('review', {}).items() if not ok]
    print(f"TOTAL {total}/100   eye-review misses: {', '.join(fails) or 'none'}")
    m['score'] = {'total': total, 'vs': bar['name'], 'per_metric': {r[0]: r[3] for r in rows}}
    json.dump(m, open(a.m, 'w'), indent=1)


def accept(a):
    m = json.load(open(a.m))
    os.makedirs(STATE, exist_ok=True)
    bar = json.load(open(BAR)) if os.path.exists(BAR) else {'metrics': {}}
    new = {}
    for k, (w, sign, *_r) in SPEC.items():
        v, b = m.get(k), bar['metrics'].get(k)
        if v is None:
            new[k] = b
        elif b is None:
            new[k] = v
        else:
            new[k] = max(v, b) if sign > 0 else min(v, b)    # the bar only moves up
    json.dump({'name': a.name, 'set': time.strftime('%Y-%m-%d %H:%M'), 'metrics': new}, open(BAR, 'w'), indent=1)
    with open(HIST, 'a') as f:
        f.write(json.dumps({'name': a.name, 'score': (m.get('score') or {}).get('total'),
                            'vs': (m.get('score') or {}).get('vs'), 'metrics': {k: m.get(k) for k in SPEC},
                            'review_misses': [k for k, ok in m.get('review', {}).items() if not ok],
                            'notes': m.get('review_notes', '')}) + '\n')
    print(f"bar is now '{a.name}' (per metric, the better of it and the old bar): {json.dumps(new)}")


def show(_):
    if os.path.exists(BAR):
        print(open(BAR).read())
    if os.path.exists(HIST):
        for l in open(HIST):
            h = json.loads(l); print(f"{h['name']:12s} score {h['score']} vs {h['vs']}  misses {h['review_misses']}")


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
    p = sp.add_parser('measure'); p.add_argument('mp4'); p.add_argument('--script', default='')
    p.add_argument('--review', default=''); p.add_argument('--out', default=''); p.set_defaults(f=measure)
    p = sp.add_parser('score'); p.add_argument('m'); p.set_defaults(f=score)
    p = sp.add_parser('accept'); p.add_argument('m'); p.add_argument('--name', required=True); p.set_defaults(f=accept)
    p = sp.add_parser('show'); p.set_defaults(f=show)
    a = ap.parse_args(); a.f(a)

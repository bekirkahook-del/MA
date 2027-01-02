"""Voice track: word timings (ElevenLabs alignment, or local faster-whisper) + pause tightening.

Words are always returned as [[text, start, end], ...] in seconds on the FINAL (tightened) track.
"""
import hashlib, json, os, subprocess
import numpy as np

SR = 48000


def decode(path, sr=SR):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def write_wav(path, x, sr=SR):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-',
                          '-c:a', 'pcm_s16le', path], stdin=subprocess.PIPE)
    p.stdin.write(x.astype(np.float32).tobytes()); p.stdin.close()
    if p.wait():
        raise RuntimeError('wav write failed')


def load_words(path):
    w = json.load(open(path))
    if isinstance(w, dict):  # ElevenLabs run-status / alignment shapes
        w = w.get('words') or w.get('alignment', {}).get('words') or []
    out = []
    for x in w:
        if isinstance(x, dict):
            if x.get('type', 'word') != 'word':
                continue
            out.append([x['text'].strip(), float(x['start']), float(x['end'])])
        else:
            out.append([str(x[0]).strip(), float(x[1]), float(x[2])])
    return [x for x in out if x[0]]


def whisper_words(path, model='small.en'):
    from faster_whisper import WhisperModel
    m = WhisperModel(model, device='cpu', compute_type='int8')
    audio = decode(path, 16000)
    segs, _ = m.transcribe(audio, word_timestamps=True, beam_size=5)
    return [[w.word.strip(), round(w.start, 3), round(w.end, 3)] for s in segs for w in s.words]


def tighten(x, words, max_gap=0.32, keep=0.2, lead_keep=0.05, sr=SR, hold=None):
    """Shorten every pause longer than max_gap down to `keep` seconds (cut from the middle, 10 ms crossfade).
    Also trims leading silence to lead_keep. Returns new audio + remapped words.
    hold = {"chat.": 1.2}: the pause after that word (first time it is said) keeps up to 1.2 s (KUBRICK Ep 10: a group
    chat needs reading time and a "Good work, Jake." needs a beat; the global tighten cut both to 0.3 s)."""
    hold = dict(hold or {})
    cuts = []  # (start, end) seconds removed
    if words and words[0][1] > lead_keep:
        cuts.append((0.0, words[0][1] - lead_keep))
    for a, b in zip(words, words[1:]):
        gap = b[1] - a[2]
        h = hold.pop(a[0], None)
        if h is not None:
            if gap > h:
                mid = (a[2] + b[1]) / 2
                cuts.append((mid - (gap - h) / 2, mid + (gap - h) / 2))
            continue
        if gap > max_gap:
            mid = (a[2] + b[1]) / 2
            cuts.append((mid - (gap - keep) / 2, mid + (gap - keep) / 2))
    if not cuts:
        return x, words
    fade = int(0.01 * sr)
    pieces, pos = [], 0
    for s, e in cuts:
        si, ei = int(s * sr), int(e * sr)
        seg = x[pos:si].copy()
        if len(seg) > 2 * fade and pos > 0:
            seg[:fade] *= np.linspace(0, 1, fade)
        if len(seg) > 2 * fade:
            seg[-fade:] *= np.linspace(1, 0, fade)
        pieces.append(seg)
        pos = ei
    tail = x[pos:].copy()
    if len(tail) > fade:
        tail[:fade] *= np.linspace(0, 1, fade)
    pieces.append(tail)

    def remap(t):
        sh = 0.0
        for s, e in cuts:
            if t >= e:
                sh += e - s
            elif t > s:
                sh += t - s
        return t - sh
    return np.concatenate(pieces), [[w, round(remap(s), 3), round(remap(e), 3)] for w, s, e in words]


def prepare(spec_voice, cache_dir):
    """spec_voice: {file, words?, tighten?: {max_gap, keep}, gain_db?} -> (wav_path, words, duration)"""
    src = spec_voice['file']
    words = load_words(spec_voice['words']) if spec_voice.get('words') else None
    if words is None:
        wcache = os.path.join(cache_dir, 'words-' + hashlib.sha1(f'{os.path.abspath(src)}|{os.path.getmtime(src)}'.encode()).hexdigest()[:12] + '.json')
        if os.path.exists(wcache):
            words = json.load(open(wcache))
        else:
            words = whisper_words(src)
            json.dump(words, open(wcache, 'w'))
    x = decode(src)
    t = spec_voice.get('tighten', {'max_gap': 0.32, 'keep': 0.2})
    if t:
        x, words = tighten(x, words, t.get('max_gap', 0.32), t.get('keep', 0.2), hold=t.get('hold'))
    g = spec_voice.get('gain_db', 0)
    if g:
        x = x * 10 ** (g / 20)
    out = os.path.join(cache_dir, 'vo_final.wav')
    write_wav(out, x)
    json.dump(words, open(os.path.join(cache_dir, 'words_final.json'), 'w'))
    return out, words, len(x) / SR


# ---------------------------------------------------------------- does it say what we wrote?
_NUM = dict(zero='0', one='1', two='2', three='3', four='4', five='5', six='6', seven='7', eight='8', nine='9', ten='10',
            eleven='11', twelve='12', thirteen='13', fourteen='14', fifteen='15', sixteen='16', seventeen='17', eighteen='18',
            nineteen='19', twenty='20', thirty='30', forty='40', fifty='50', sixty='60', seventy='70', eighty='80', ninety='90')


SPOKEN_AS = {'ee-leet': 'elite'}   # APOLLO Dec 24: phonetic spellings the scripts feed TTS; a listener hears the real word


def _tokens(words):
    """[[word, start, end], ...] -> [(token, start, end)] with numbers and the site name written one way, so
    "forty-two" = "42", "a hundred sixty K" = "160k" and "mnaprep.com" = "mnaprep dot com"."""
    import re
    out = []
    for w, a, b in words:
        t = SPOKEN_AS.get(w.lower().strip('.,!?:;'), w.lower()).replace('\u2019', "'").replace('.com', ' dot com').replace('/', ' slash ')
        t = re.sub(r'(\d),(\d)', r'\1\2', t).replace('%', ' percent').replace('$', '').replace('&', ' and ').replace("'", '')
        for x in re.sub(r'[^a-z0-9 ]', ' ', t).split():
            x = re.sub(r'^(\d+)(st|nd|rd|th)$', r'\1', x)     # KUBRICK Dec 24: Whisper writes "31st" for "thirty-first"
            p = out[-1] if out else None
            if x in _ORD and p and p[0].isdigit() and int(p[0]) in range(20, 100, 10):
                x = str(_ORD[x])                                 # "thirty first" -> 30 + 1 -> "31"
            x = _NUM.get(x, x)
            if x == 'hundred' and p and (p[0] == 'a' or p[0].isdigit()):
                out[-1] = (str((1 if p[0] == 'a' else int(p[0])) * 100), p[1], b)
            elif x.isdigit() and p and p[0].isdigit() and ((int(p[0]) in range(20, 100, 10) and 0 < int(x) < 10) or
                                                           (int(p[0]) % 100 == 0 and 0 < int(p[0]) < 1000 and 0 < int(x) < 100)):
                out[-1] = (str(int(p[0]) + int(x)), p[1], b)
            elif x in ('k', 'm', 'b') and p and p[0].isdigit():
                out[-1] = (p[0] + x, p[1], b)
            else:
                out.append((x, a, b))
    return _clock(out)


def _clock(out):
    """KUBRICK Dec 25: a clock time is written one way. "twelve oh one" (12 oh 1), "12:01" (12 01) and "1201" all -> "1201";
    "eleven forty" (11 40) and "11:40" -> "1140". Ep 9's perfect read failed QA as '12 oh 1 -> 1201'."""
    res, i = [], 0
    while i < len(out):
        t = out[i]
        if t[0].isdigit() and 1 <= int(t[0]) <= 12 and len(t[0]) <= 2 and i + 1 < len(out):
            n = out[i + 1]
            if n[0] == 'oh' and i + 2 < len(out) and out[i + 2][0].isdigit() and len(out[i + 2][0]) == 1:
                res.append((t[0] + '0' + out[i + 2][0], t[1], out[i + 2][2])); i += 3; continue
            if n[0].isdigit() and len(n[0]) == 2 and int(n[0]) < 60 and (n[0][0] == '0' or int(n[0]) % 10 == 0):
                res.append((t[0] + n[0], t[1], n[2])); i += 2; continue
        res.append(t); i += 1
    return res


_ORD = {'first': 1, 'second': 2, 'third': 3, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9}
SYMBOL_WORDS = {'dollar', 'dollars', 'percent', 'slash', 'dot', 'point'}
# Same sound, different spelling: no listener can hear a difference (Jan 1: Illinois 'Urbana-Champaign' voiced right,
# Whisper wrote 'champagne', and the QA gate failed a clean take).
HOMOPHONES = [{'champaign', 'champagne'}, {'wharton', 'warton'}]


def real_ends(words, wav, floor=-40.0):
    """Word ends pulled back to where the sound really stops. Whisper lets the last word of a phrase run on into the
    silence ("mouth." 24.37-25.07, sound over at 24.7), and the lips, planned on those times, opened after the voice
    (Ep 10 judge, Dec 27). wav: 16 kHz mono, same clock as words: [[word, start, end], ...]."""
    import wave
    import numpy as np
    with wave.open(wav) as w:
        sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    h = sr // 100; n = len(a) // h
    db = 20 * np.log10(np.sqrt((a[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-6) if n else np.zeros(0)
    out = []
    for t, s, e in words:
        i, j = max(0, int(s * 100)), min(n, int(e * 100 + .5))
        loud = np.where(db[i:j] > floor)[0]
        out.append([t, s, round(float(min(e, max(s + .08, (i + loud[-1] + 1) / 100 + .04))), 3) if len(loud) else e])
    return out


def misheard(words, heard):
    """What a listener gets wrong: [(said, heard, start, end)]. Both arguments are [[word, start, end], ...]."""
    import difflib
    a, b = _tokens(words), _tokens(heard)
    ta, tb = [x[0] for x in a], [x[0] for x in b]
    res = []
    for op, i0, i1, j0, j1 in difflib.SequenceMatcher(None, ta, tb, autojunk=False).get_opcodes():
        if op == 'equal':
            continue
        x, y = ''.join(ta[i0:i1]), ''.join(tb[j0:j1])
        if x.replace('and', 'n') == y.replace('and', 'n'):        # "dead pan", "M and A" / "MNA": same sound
            continue
        xs = ''.join(t for t in ta[i0:i1] if t not in SYMBOL_WORDS)   # APOLLO Dec 22: Whisper writes "$10", "40%",
        if xs == y:                                                     # "/play", so a unit word has no token of its own
            continue
        if any({x, y} <= h for h in HOMOPHONES):
            continue
        if xs == 'mnaprep' and y.endswith('prep') and len(y) <= 10:    # "miniprep" / "eminiprep": the brand, heard fine
            continue
        if x and y and i1 - i0 == j1 - j0 == 1 and (x.startswith(y) or y.startswith(x)) and abs(len(x) - len(y)) <= 2:
            continue                                              # "checked" / "check": nobody hears that
        if i1 > i0:
            t0, t1 = a[i0][1], a[i1 - 1][2]
        else:
            t0 = t1 = a[i0][1] if i0 < len(a) else a[-1][2]      # after the last word: when the voice ends
        res.append((' '.join(ta[i0:i1]), ' '.join(tb[j0:j1]), round(t0, 2), round(t1, 2)))
    return res


def hear(path, words, cache_dir):
    """Transcribe audio the way a viewer hears it and compare with the words it should say. Cached by content.
    Returns the misses, or None when faster-whisper is not installed."""
    import importlib.util
    if importlib.util.find_spec('faster_whisper') is None:
        return None
    os.makedirs(cache_dir, exist_ok=True)
    p = os.path.join(cache_dir, 'heard-' + hashlib.sha1(open(path, 'rb').read()).hexdigest()[:12] + '.json')
    if os.path.exists(p):
        got = json.load(open(p))
    else:
        got = whisper_words(path)
        json.dump(got, open(p, 'w'))
    return misheard(words, got)

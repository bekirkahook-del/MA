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


def tighten(x, words, max_gap=0.32, keep=0.2, lead_keep=0.05, sr=SR):
    """Shorten every pause longer than max_gap down to `keep` seconds (cut from the middle, 10 ms crossfade).
    Also trims leading silence to lead_keep. Returns new audio + remapped words."""
    cuts = []  # (start, end) seconds removed
    if words and words[0][1] > lead_keep:
        cuts.append((0.0, words[0][1] - lead_keep))
    for a, b in zip(words, words[1:]):
        gap = b[1] - a[2]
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
        x, words = tighten(x, words, t.get('max_gap', 0.32), t.get('keep', 0.2))
    g = spec_voice.get('gain_db', 0)
    if g:
        x = x * 10 ** (g / 20)
    out = os.path.join(cache_dir, 'vo_final.wav')
    write_wav(out, x)
    json.dump(words, open(os.path.join(cache_dir, 'words_final.json'), 'w'))
    return out, words, len(x) / SR

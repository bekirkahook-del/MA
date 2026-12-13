"""Squeeze long silences in the VO; keep comedic beats. Writes vo_tight.wav + words.json (retimed)."""
import json, re, subprocess, numpy as np, soundfile as sf
x, sr = sf.read('voA.wav')
log = subprocess.run(['ffmpeg', '-i', 'voA.wav', '-af', 'silencedetect=noise=-38dB:d=0.18', '-f', 'null', '-'],
                     capture_output=True, text=True).stderr
st = [float(v) for v in re.findall(r'silence_start: ([\d.]+)', log)]
en = [float(v) for v in re.findall(r'silence_end: ([\d.]+)', log)]
sil = list(zip(st, en))
# beats: silence that starts right after these words keeps a longer gap
words = []
beat_after = {'question."': 0.75, 'Sleep?': 0.55, 'Buffering.': 0.45, 'anymore."': 1.0, 'send.': 0.35, 'eight.': 0.3, 'real.': 0.3}
def gap_for(s):
    beats = {(9.9, 10.9): 0.6, (22.5, 23.3): 0.5, (23.8, 24.8): 0.4, (28.6, 29.4): 0.35, (33.0, 33.6): 0.7}
    for (a, b), g in beats.items():
        if a <= s <= b: return g
    best = None
    for w, a, b in words:
        if abs(b - s) < 0.45 and w in beat_after:
            best = beat_after[w]
    return best or 0.26
segs, cur = [], 0.0
keep = []  # (orig_start, orig_end, new_start)
out, t_new = [], 0.0
pad = 0.05
for s, e in sil:
    a, b = cur, s + pad
    keep.append((a, b, t_new)); out.append(x[int(a * sr):int(b * sr)]); t_new += b - a
    g = gap_for(s)
    out.append(np.zeros(int(g * sr))); t_new += g
    cur = max(e - pad, s + pad)
keep.append((cur, len(x) / sr, t_new)); out.append(x[int(cur * sr):]); t_new += len(x) / sr - cur
y = np.concatenate(out)
sf.write('vo_tight.wav', y, sr)
def remap(t):
    for a, b, n in keep:
        if a - 1e-6 <= t <= b + 1e-6:
            return n + (t - a)
    # inside a squeezed silence: snap to next kept segment start
    for a, b, n in keep:
        if t < a:
            return n
    return t_new
print(f"orig {len(x)/sr:.2f}s -> {len(y)/sr:.2f}s")

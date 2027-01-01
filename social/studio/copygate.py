#!/usr/bin/env python3
"""Copy Gate: scores post text BEFORE scheduling. Catches the text fails that hit the gate most (Nov 27-28):
  F2  no mnaprep.com in the post text, no first comment on IG/FB/YT, Pinterest link not mnaprep.com
  A2  unsourced crowd claims ("almost everyone says", "most people", "real interview question")
  A4  the AI label, no gray area (Bekir, Dec 31, 2026): every video post says "ai": true or false and "aiLabel" matches it.
      AI voice, AI picture or AI clip = true, always. Silent code-drawn graphics or a screen recording = false.
  N1  a general finance or trading post on Instagram (@mnaprep = M&A Prep topics only; Facebook takes everything)
  B2  hook score 0-5 on the first line / slide-1 headline (number, conflict, curiosity, short, no slow opener)
  H1  CAROUSEL HOOK GATE (Bekir, Dec 22, 2026: "they don't have any hooks. They just say your resume is 2 pages long"):
      for every carousel/slide post (format "carousel" or a "slide1" field), slide 1 text AND caption line 1 must be
      a question, conflict or curiosity aimed at the viewer, <= 10 words, never a flat statement.
      Scored 5/5 or nothing renders (slide1_score); ranked lists have their own 5 points, see there.
      Fail: "Your resume is 2 pages long."  Pass: "Is your resume too long?", "Want your resume to look like this?"
Input: JSON file, one post or a list:
  {"platform":"tiktok|instagram|facebook|youtube|pinterest","text":"...","hook":"slide 1 / cold-open text",
   "firstComment":"...","link":"...","ai":true,"aiLabel":true,"source":"P&Q Sept 2026","mna_prep":true}
Usage: python3 social/studio/copygate.py posts.json   (exit 1 if any post fails)
       python3 social/studio/copygate.py --carousel spec.json   (render.js / tabledeck spec: slide 1 + caption of every deck)
       python3 social/studio/copygate.py --list spec.json       (listpost.js spec: ranked list photo post, the only carousel without an H1 hook)
       python3 social/studio/copygate.py --hook "Is your resume too long?"   (one line)"""
import sys, re, json

SLOW = re.compile(r"^(meet|remember|hey|so[, ]|today|in this video|let'?s talk|welcome|did you know that)", re.I)
CROWD = re.compile(r"\b(almost everyone|everyone (says|gets|thinks)|most people|nobody knows|90% of|99% of|"
                   r"real interview question|bankers (always|never)|recruiters (love|hate))\b", re.I)
CONFLICT = re.compile(r"\b(wrong|trap|mistake|never|stop|lie|myth|vs\.?|beat|lost|crash|why|secret|actually|guess)\b", re.I)

def hook_score(h):
    h = (h or '').strip().split('\n')[0]
    words = h.split()
    s = []
    if re.search(r'\d|\$', h): s.append('number')
    if CONFLICT.search(h): s.append('conflict')
    if '?' in h or re.search(r'\b(guess|which|can you|would you)\b', h, re.I): s.append('curiosity')
    if 0 < len(words) <= 10: s.append('short')
    if h and not SLOW.match(h): s.append('fast open')
    return len(s), s

# ---- H1 carousel hook gate -------------------------------------------------------------------------------
VIEWER = re.compile(r"\b(you|your|you'?re|you'?d|you'?ve|yours|yourself|u|ur)\b", re.I)
IMPERATIVE = re.compile(r"^[\"'“]?(guess|spot|pick|name|find|fix|stop|try|test|swipe|rate|compare|which|want|can|could|would|do|does|did|is|are|was|has|have|still|ever)\b", re.I)
QSTART = re.compile(r"^[\"'“]?(do|does|did|is|are|was|has|have|can|could|would|will|want|still|ever|which|what|who|how|why|where|when)\b", re.I)
TRIGGER = re.compile(r"\b(wrong|trap|mistake|never|stop|lie|myth|vs\.?|beat|lost|crash|why|secret|actually|guess|which|"
                     r"kill\w*|ruin\w*|reject\w*|ding\w*|fail\w*|red flags?|green flags?|too (long|short|much|late)|not good enough|"
                     r"criticiz\w*|worse|costs? you|losing|looks? like this|like this|nobody|before you)\b", re.I)

def strip_html(h):
    h = h or ''
    m = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S | re.I) or re.search(r'<h2[^>]*>(.*?)</h2>', h, re.S | re.I)
    if m: h = m.group(1)
    else: h = re.sub(r'<div class="kicker">.*?</div>', ' ', h, flags=re.S)
    h = re.sub(r'<[^>]+>', ' ', h).replace('&amp;', '&').replace('&nbsp;', ' ')
    return re.sub(r'\s+', ' ', h).strip()

def slide1_score(h, spec=None):
    """Slide 1 of any carousel, scored out of 5. Under 5/5 nothing renders. -> (points, what is missing)
    Not the B2 score above: B2 wants a number AND a conflict, so Bekir's own "Is your resume too long?" gets 3/5 there.
      normal carousel (H1 rules):  has text, <= 10 words, no slow opener, question or conflict, aimed at the viewer
      ranked list (spec format "list"):  ALL CAPS, <= 8 words, no slow opener, says what is ranked, no site name or pitch
        Bekir's approved covers and our 112K / 92K / 22K posts are plain ALL CAPS titles, so a list never needs a question."""
    h = strip_html(h) if '<' in (h or '') else (h or '').strip().split('\n')[0].strip()
    if spec and spec.get('format') == 'list':
        n = len(h.split())
        t = [(bool(h) and h == h.upper(), 'cover title must be ALL CAPS'),
             (0 < n <= 8 or bool(n and spec.get('askedHook')), f'cover title is {n} words (max 8)'),          # askedHook = Bekir typed this exact title himself
             (bool(h) and not SLOW.match(h), 'slow opener'),
             (bool(LISTY.search(h)), 'cover title must say what is ranked (BEST, TOP 50, HARDEST, HIGHEST PAID, PATH...)'),
             (bool(h) and not PITCH.search(h), 'cover title has a site name or a pitch')]
    else:
        core = re.sub(r'[^\w\s?\'’“”"$%&/-]', ' ', h)          # emoji off
        n = len([w for w in core.split() if re.search(r'\w', w)])
        bare = re.sub(r'["“][^"”]*["”]', ' ', h)                 # a quoted question ("Why IB?") is not the hook's question
        q = '?' in bare or ('?' in h and bool(QSTART.match(h)))
        aimed = bool(VIEWER.search(bare) or IMPERATIVE.match(bare))
        t = [(n > 0, 'empty hook'), (n <= 10, f'{n} words (max 10)'), (n > 0 and not SLOW.match(h), 'slow opener'),
             (q or (aimed and bool(TRIGGER.search(bare))), 'flat statement: ask the viewer a question ("Is your resume too long?") or add conflict/curiosity aimed at them'),
             (q or aimed, 'not aimed at the viewer (use you/your or a question)')]
    return sum(ok for ok, _ in t), [m for ok, m in t if not ok]

def carousel_hook(h):
    """True/False + reasons. Slide 1 or caption line 1 of a carousel: question / conflict / curiosity aimed at the viewer."""
    pts, why = slide1_score(h)
    return pts == 5, why

def gate_spec(spec):
    """render.js / tabledeck / list-of-posts spec -> list of (where, text, ok, why)."""
    out = []
    decks = spec.get('decks') if isinstance(spec, dict) and 'decks' in spec else None
    items = list(decks.items()) if decks else ([(spec.get('key', 'deck'), spec)] if isinstance(spec, dict) else [(d.get('key', f'#{i}'), d) for i, d in enumerate(spec, 1)])
    for key, d in items:
        s1 = (d.get('slides') or [None])[0] if d.get('slides') else (d.get('hook') or d.get('slide1') or d.get('question'))
        ok, why = carousel_hook(s1); out.append((f'{key} slide 1', strip_html(s1) if s1 and '<' in s1 else s1, ok, why))
        if d.get('caption'):
            ok, why = carousel_hook(d['caption']); out.append((f'{key} caption line 1', d['caption'].split('\n')[0], ok, why))
    return out

# ---- LIST gate (Dec 27, 2026, social/godsquad/VIRAL.md) ---------------------------------------------------
# Our biggest TikToks (112K, 92K, 48K, 42K, 32K views) opened on a plain ALL-CAPS list title, not a question. Only real ranked
# lists get this lane: 8+ rows, a source link, no pitch in the caption. Every other carousel still needs an H1 hook.
PITCH = re.compile(r"mnaprep|m&a prep|https?://|link in bio|comment prep|free to start|\.com\b", re.I)
LISTY = re.compile(r"\b(best|top|hardest|harder|easiest|biggest|highest|lowest|cheapest|richest|most|least|ranked|path|paid)\b", re.I)

def list_gate(d):
    why = []; h = strip_html(d.get('hook') or ''); cap = (d.get('caption') or '').strip()
    if d.get('format') != 'list': why.append('spec needs "format":"list"')
    why += slide1_score(h, d)[1]
    school = d.get('layout') == 'school'  # one post per school, 25 to 1 (Bekir, Dec 28, 2026): one row, but its rank, place on every stat and the full field must be in the spec
    if school and not (d.get('school') and len(d.get('axes') or []) >= 8 and d.get('of', 0) >= 20): why.append('a school post needs school, 8+ axes and "of" (how many schools it is placed against)')
    need = 1 if school else 5 if d.get('askedTop5') else 8  # askedTop5 = Bekir asked for a top 5 by name
    if len(d.get('rows') or []) < need: why.append(f'a list needs {need}+ rows: people look for their own school or firm')
    ours = any(re.search(r'M&A Prep|mnaprep', str(r.get('name')), re.I) for r in d.get('rows') or [])
    if ours and not (d.get('ownBrand') and d.get('handle') == '@mnaprep'): why.append('M&A Prep is on the list: sign it "handle":"@mnaprep" and set ownBrand (TikTok promo label on), so viewers know who made it')
    if not re.search(r'https?://', d.get('source') or ''): why.append('source needs a link')
    if not d.get('sourceLine'): why.append('sourceLine (printed on the list) is missing')
    if not cap: why.append('caption missing')
    line = 'Look up your school: mnaprep.com/schools'  # the one allowed site line, school posts only, while the VIRAL.md test runs (Jan 2, 2027)
    if d.get('siteLine') is True: cap = cap.replace(line, '', 1)
    if re.search(r'mnaprep|link in bio|https?://|free to start|comment prep', cap, re.I): why.append('caption has a link or a pitch: the winners had none')
    tags = len(re.findall(r'#\w+', cap))
    if cap and not 3 <= tags <= 5: why.append(f'{tags} hashtags (use 3-5)')
    if len(re.sub(r'#\w+', '', cap)) > 220: why.append('caption over 220 characters before hashtags')
    for r in d.get('rows') or []:
        if re.search(r'\best\.|\b(elite|very strong|strong placement|solid placement|estimated?)\b', ' '.join(map(str, r.get('cells') or [])), re.I):
            why.append(f'"{r.get("name")}" has filler or an estimate in a cell: only real sourced numbers'); break
    return not why, why

# ---- N1 networks (Bekir, Dec 31, 2026) ----------------------------------------------------------------------
# Instagram (@mnaprep) = only posts that tie to M&A Prep. TikTok = both kinds. Facebook = "just literally post everything".
NETS = ('tiktok', 'instagram', 'facebook')
MARKET = re.compile(r"\b(stock charts?|chart (terms?|patterns?|reading)|candle(s|sticks?)?|support and resistance|day ?trad(e|er|ers|ing)|"
                    r"swing trading|technical analysis|penny stocks?|options trading|crypto|bitcoin|forex|stock market|stock picks?|"
                    r"stocks to (buy|watch)|dividend stocks?|index funds?|budgeting|credit cards?|credit score)\b", re.I)
CAREER = re.compile(r"\b(interviews?|superday|analysts?|associates?|intern(s|ships?)?|bankers?|investment banking|private equity|careers?|jobs?|"
                    r"salary|salaries|base pay|get paid|recruit(ing|ers?)|resumes?|majors?|schools?|colleges?|universit(y|ies)|excel|"
                    r"valuation|dcf|lbo|m&a|mergers?|acquisitions?|buyouts?)\b", re.I)

def networks(topic, mna_prep=None):
    """Which networks a post goes to. mna_prep = the spec's own "mna_prep": true/false and always wins.
    Without it, `topic` (title or hook, NOT the caption's site line) decides: general market talk with no career or
    interview tie stays off Instagram."""
    ig = mna_prep if isinstance(mna_prep, bool) else not (MARKET.search(topic or '') and not CAREER.search(topic or ''))
    return tuple(n for n in NETS if n != 'instagram' or ig)

# ---- A4 AI label (Bekir, Dec 31, 2026: "make sure all videos are either tagged as AI generated or not") ------------
PHOTO = ('carousel', 'slides', 'slide', 'list', 'photo', 'image', 'pin')

def ai_label(p):
    """Every video says yes or no. 8 TikToks from Nov 11 to Dec 3 had an AI voice and no label because nothing asked."""
    ai, lab = p.get('ai'), p.get('aiLabel')
    photo = (p.get('format') or '').lower() in PHOTO or bool(p.get('slide1')) or p.get('platform', '').lower() == 'pinterest'
    if not isinstance(ai, bool):
        return [] if photo and not ai else ['A4 say if AI made it: "ai": true (AI voice, picture or clip) or false (silent code-drawn graphics, screen recording)']
    if not ai and p.get('aiVoice'): return ['A4 an AI voice is AI content: set "ai": true and turn the label on']
    if ai and lab is not True: return ['A4 AI content but no AI label']
    if not ai and lab: return ['A4 AI label is on but "ai" is false: make them match the truth']
    return []

def check(p):
    plat = p.get('platform', '').lower(); text = p.get('text', '') or ''; fails, warns = [], []
    if plat == 'pinterest':
        if 'mnaprep.com' not in (p.get('link') or ''): fails.append('F2 pin link is not mnaprep.com')
    else:
        tail = '\n'.join(text.strip().split('\n')[-3:])
        if 'mnaprep.com' not in tail.lower(): fails.append('F2 mnaprep.com missing from last 3 lines of post text')
        if plat in ('instagram', 'facebook', 'youtube') and 'mnaprep.com' not in (p.get('firstComment') or '').lower():
            fails.append('F2 first comment with mnaprep.com missing')
    if plat == 'instagram' and 'instagram' not in networks(p.get('hook') or text.split('\n')[0], p.get('mna_prep')):
        fails.append('N1 general finance post on Instagram: @mnaprep takes only posts that tie to M&A Prep. Post it on TikTok and Facebook')
    blob = ' '.join([text, p.get('hook', '') or ''])
    m = CROWD.search(blob)
    if m and not p.get('source'): fails.append(f'A2 unsourced crowd claim "{m.group(0)}": cut it or add a source')
    fails += ai_label(p)
    sc, why = hook_score(p.get('hook') or text)
    if sc < 3: fails.append(f'B2 hook {sc}/5 ({", ".join(why) or "nothing"}): add a number or conflict, cut to <=10 words')
    elif sc < 4: warns.append(f'B2 hook {sc}/5 ({", ".join(why)}): good, could be sharper')
    if (p.get('format') or '').lower() in ('carousel', 'slides', 'slide') or p.get('slide1'):
        for label, t in (('slide 1', p.get('slide1') or p.get('hook')), ('caption line 1', text)):
            ok, why = carousel_hook(t)
            if not ok: fails.append(f'H1 carousel {label} is not a hook ({"; ".join(why)}): {(t or "")[:60]!r}')
    if plat == 'tiktok' and len(text) > 2200: fails.append('F1 TikTok text over 2,200 chars')
    return sc, fails, warns

def main(a):
    if not a: print(__doc__); return 2
    if a[0] == '--hook':
        ok, why = carousel_hook(' '.join(a[1:])); print(('PASS' if ok else 'FAIL') + '  ' + '; '.join(why)); return 0 if ok else 1
    if a[0] == '--list':
        spec = json.load(open(a[1], encoding='utf-8')); ok, why = list_gate(spec)
        topic = ' '.join(str(spec.get(k) or '') for k in ('hook', 'title', 'subtitle')).replace('<em>', '').replace('</em>', '')
        print(f"SLIDE 1 HOOK: {slide1_score(spec.get('hook'), spec)[0]}/5")
        print('NETWORKS: ' + ', '.join(networks(topic, spec.get('mna_prep')))); print('LIST GATE: ' + ('PASS' if ok else 'FAIL -> ' + '; '.join(why))); return 0 if ok else 1
    if a[0] == '--carousel':
        rows = gate_spec(json.load(open(a[1]))); bad = 0
        for where, t, ok, why in rows:
            bad += not ok; print(f"{'PASS' if ok else 'FAIL'}  {where:28} {slide1_score(t)[0]}/5 {(t or '')[:60]!r}" + ('' if ok else '  -> ' + '; '.join(why)))
        print('CAROUSEL HOOK GATE: ' + ('ALL PASS' if not bad else f'{bad} FAIL -> rewrite slide 1 / caption line 1 as a hook'))
        return 1 if bad else 0
    d = json.load(open(a[0])); posts = d if isinstance(d, list) else [d]; bad = 0
    for i, p in enumerate(posts, 1):
        sc, fails, warns = check(p); bad += bool(fails)
        print(f"{'PASS' if not fails else 'FAIL'}  #{i} {p.get('platform','?'):9} hook {sc}/5  {(p.get('hook') or p.get('text',''))[:50]!r}")
        for x in fails: print('   FAIL', x)
        for x in warns: print('   WARN', x)
    print('COPY GATE: ' + ('ALL PASS' if not bad else f'{bad} post(s) FAIL -> fix before scheduling'))
    return 1 if bad else 0

if __name__ == '__main__': sys.exit(main(sys.argv[1:]))

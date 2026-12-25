#!/usr/bin/env python3
"""sitecap: real mnaprep.com captures for ad videos, 0 credits (APOLLO, Dec 10 2026).

Takes a phone-size full-page screenshot of a live page (1080 px wide), with the sign-up
wall overlay, blur and floating nudges removed (the capture shows what a signed-in user
sees), runs optional JS steps between shots, then turns tall screenshots into smooth
1080x1920 30 fps scroll clips (eased, with holds) for vstudio `clip` shots.

  python3 social/studio/sitecap.py shot <url> <out.png> [--js "code run before the shot"]...
  python3 social/studio/sitecap.py pan <tall.png> <out.mp4> --y0 0 --y1 700 --t 7 [--hold 0.6] [--framed]
  python3 social/studio/sitecap.py find <tall.png> --red|--green   # rows with feedback colors
  python3 social/studio/sitecap.py rec <url> <out.mp4> --steps steps.json --t 14 [--vh 326] [--scroll-to '#mode'] [--pre pre.json]
      steps.json = [{"t": 4.8, "tap": "[data-m=pct]"}, {"t": 7.6, "type": "54\n"}, {"t": 9, "js": "..."}]
      Real interactive screen recording (Dec 12 critic: a passive screenshot is not a demo): high-res
      viewport frames ~8-12 fps, a visible tap ripple on every tap, typed keys, assembled to 30 fps.
      Then frame it like a pan: `sitecap.py frame <rec.mp4> <out.mp4> --wy 440 --wh 735 --url ...`

Lessons baked in (Dec 10 Superday ad):
- `networkidle` never settles on mnaprep.com (analytics pings): wait for `load` + 2.5 s.
- Playwright clicks land on the tool wall (.tw-ov) even with force:true; click via JS
  (`el.click()`) instead, and accept confirm() dialogs.
- grow.js blurs `main,.wrap` behind the wall (body.tw-on): remove the class + filter.
"""
import argparse, json, os, subprocess, tempfile

SCALE = 1080 / 390  # iPhone-ish 390 css px -> 1080 px
CLEAN = r"""async () => {
  const st = document.createElement('style');
  st.textContent = '.tw-ov,#mkPlan,.auth-ov,.gw-sbar{display:none!important} html,body{overflow:auto!important} main,.wrap{filter:none!important;pointer-events:auto!important}';
  document.head.appendChild(st);
  document.body.classList.remove('tw-on');
  for (const e of document.querySelectorAll('body *')) {
    const cs = getComputedStyle(e);
    if ((cs.position === 'fixed' || cs.position === 'sticky') && e.offsetHeight < 600 &&
        !/M&A|Train free/.test(e.textContent.slice(0, 40)) &&
        !e.closest('[role=dialog]') && !e.querySelector('[role=dialog]')) e.style.display = 'none';   // keep open dialogs (the Level 1 panel), Dec 25
  }
}"""

NODE = r"""
const {chromium} = require('playwright');
const [url, out, steps] = [process.argv[2], process.argv[3], JSON.parse(process.argv[4])];
(async () => {
  const b = await chromium.launch();
  const c = await b.newContext({viewport: {width: 390, height: 693}, deviceScaleFactor: %f,
    isMobile: true, hasTouch: true,
    userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'});
  await c.addInitScript(() => { try { localStorage.setItem('ma-notrack', '1'); localStorage.setItem('ma-notice', '1'); } catch (e) {} });   // captures never count as visits (Dec 25)
  const p = await c.newPage();
  p.on('dialog', d => d.accept());
  await p.goto(url, {waitUntil: 'load', timeout: 60000});
  await p.waitForTimeout(2500);
  const clean = %s;
  await p.evaluate(clean);
  for (const s of steps) { await p.evaluate(s); await p.waitForTimeout(600); await p.evaluate(clean); }
  await p.screenshot({path: out, fullPage: true});
  await b.close();
})();
""" % (SCALE, CLEAN)


def shot(url, out, steps):
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False) as f:
        f.write(NODE)
    try:
        subprocess.run(['node', f.name, url, os.path.abspath(out), json.dumps(steps)], check=True)
    finally:
        os.unlink(f.name)


# framed layout (APOLLO, Dec 10 critic: captions on top of page text were unreadable): the page scrolls inside a
# window (WX, WY, WW x WH) on a navy backdrop, so the caption zone (y >= 1250) and TikTok's top tabs stay clear.
WX, WY, WW, WH = 100, 170, 880, 1040
BG = '0x0a143c'


def blank_rows(im, pad=9):
    """True for rows an edge can sit on without cutting anything: within `pad` px the row is only page or card
    background (the picture's few most common colours), so no text, button or chart is sliced."""
    import numpy as np
    px = np.asarray(im.convert('RGB')).astype(np.int16)
    q = (px[::3, ::3] >> 3).reshape(-1, 3)
    code, n = np.unique(q[:, 0] * 1024 + q[:, 1] * 32 + q[:, 2], return_counts=True)
    base = [c for c, k in sorted(zip(code, n), key=lambda x: -x[1])[:4] if k > .06 * len(q)] or [code[n.argmax()]]
    near = np.zeros(px.shape[:2], bool)
    for c in base:
        rgb = np.array([(c >> 10 & 31) * 8 + 4, (c >> 5 & 31) * 8 + 4, (c & 31) * 8 + 4])
        near |= (np.abs(px - rgb) <= 9).all(axis=2)
    busy = near.mean(axis=1) < .982            # a card's two side borders are under 2% of the row
    return ~(np.convolve(busy, np.ones(2 * pad + 1), 'same') > 0)


def snap(im, tops, vh, reach=90, shrink=170):
    """Move the window's stops (and trim its height) so both edges fall between rows at every hold.
    Why: half a table row at the window edge cost C2 on Dec 11, Dec 13 and Dec 21. Returns (tops, vh)."""
    ok = blank_rows(im)
    H = im.height
    best = None
    for dv in range(0, shrink, 2):
        h, cost, got = vh - dv, dv * .6, []
        for y in tops:
            c = [y + d for k in range(0, reach) for d in ((k, -k) if k else (0,))]
            hit = next((q for q in c if q >= 0 and q + h <= H and (q == 0 or ok[q]) and (q + h == H or ok[q + h - 1])), None)
            if hit is None:
                break
            cost += abs(hit - y); got.append(hit)
        if len(got) == len(tops) and (best is None or cost < best[0]):
            best = (cost, got, h)
        if best and dv * .6 > best[0]:
            break
    return (best[1], best[2]) if best else (list(tops), vh)


def pan(src, out, y0, y1, t, hold=0.6, fps=30, framed=False, wy=None, wh=None, url=None, whole_rows=True):
    """y0/y1 = top of the visible area in screenshot px. framed: show 1276 px of page (880 px wide window)."""
    from PIL import Image, ImageDraw, ImageFont
    WY_, WH_ = wy or WY, wh or WH
    im = Image.open(src)
    vh = int(WH_ * 1080 / WW) if framed else 1920
    if framed and whole_rows:
        (n0, n1), nv = snap(im, [y0, y1], vh)
        if (n0, n1, nv) != (y0, y1, vh):
            print(f'whole rows: stops {y0},{y1} -> {n0},{n1}, window {WH_} -> {round(nv * WW / 1080)} px')
        y0, y1, vh = n0, n1, nv
        WH_ = round(vh * WW / 1080)
    top = max(0, min(y0, y1)); bot = min(im.height, max(y0, y1) + vh)
    tmp = out + '.crop.png'
    c = im.crop((0, top, 1080, bot))
    k = WW / 1080 if framed else 1
    if framed:
        c = c.resize((WW, round(c.height * k)), Image.LANCZOS)
    c.save(tmp)
    a, b, m = (y0 - top) * k, (y1 - top) * k, max(0.01, t - 2 * hold)
    u = f"clip((t-{hold})/{m},0,1)"
    y = f"{a:.1f}+({b - a:.1f})*({u}*{u}*(3-2*{u}))"  # smoothstep ease in/out
    if framed:
        # chrome (APOLLO, Dec 11 critic: lines sliced at the window edges, no sign it is mnaprep.com): soft white fades
        # on the window's top/bottom 70 px + an optional browser-style address pill above the window.
        ov = Image.new('RGBA', (1080, 1920))
        d = ImageDraw.Draw(ov)
        fade = 14 if whole_rows else 70      # clean edges need no long fade: it greyed out whole lines
        for i in range(fade):
            a = int(255 * (1 - i / fade) ** 1.6)
            d.line([(WX, WY_ + i), (WX + WW - 1, WY_ + i)], fill=(255, 255, 255, a))
            d.line([(WX, WY_ + WH_ - 1 - i), (WX + WW - 1, WY_ + WH_ - 1 - i)], fill=(255, 255, 255, a))
        if url:
            d.rounded_rectangle((WX, WY_ - 78, WX + WW, WY_ - 14), 30, fill=(255, 255, 255, 235))
            try:
                f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
            except OSError:
                f = ImageFont.load_default()
            d.text((WX + WW / 2, WY_ - 46), url, font=f, fill=(20, 32, 70, 255), anchor='mm')
        chrome = out + '.chrome.png'
        ov.save(chrome)
        vf = (f"[1:v]crop={WW}:{WH_}:0:'{y}'[w];[0:v][w]overlay={WX}:{WY_}[b];[b][2:v]overlay=0:0,"
              f"drawbox=x={WX - 6}:y={WY_ - 6}:w={WW + 12}:h={WH_ + 12}:color=white@0.9:t=6,format=yuv420p")
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i',
               f"gradients=s=1080x1920:c0={BG}:c1=0x1b2a66:x0=0:y0=0:x1=1080:y1=1920:speed=0.02:r={fps}",
               '-loop', '1', '-framerate', str(fps), '-i', tmp, '-loop', '1', '-i', chrome, '-filter_complex', vf]
    else:
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-framerate', str(fps), '-i', tmp,
               '-vf', f"crop=1080:1920:0:'{y}',format=yuv420p"]
    subprocess.run(cmd + ['-t', str(t), '-r', str(fps), '-c:v', 'libx264', '-crf', '16', out], check=True)
    os.unlink(tmp)
    if framed:
        os.unlink(chrome)


REC_NODE = r"""
const {chromium} = require('playwright');
const fs = require('fs');
const [url, dir, steps, T, VH, scrollTo] = [process.argv[2], process.argv[3], JSON.parse(process.argv[4]),
  parseFloat(process.argv[5]), parseInt(process.argv[6]), process.argv[7]];
const PRE = process.argv[8] ? JSON.parse(process.argv[8]) : null;   // {js: [...], until: 'expr', tries: 40}: set up off camera (Dec 25)
(async () => {
  const b = await chromium.launch();
  const c = await b.newContext({viewport: {width: 390, height: VH}, deviceScaleFactor: %f, isMobile: true, hasTouch: true,
    userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'});
  await c.addInitScript(() => { try { localStorage.setItem('ma-notrack', '1'); localStorage.setItem('ma-notice', '1'); } catch (e) {} });   // captures never count as visits (Dec 25)
  const p = await c.newPage();
  p.on('dialog', d => d.accept());
  await p.goto(url, {waitUntil: 'load', timeout: 60000});
  await p.waitForTimeout(2500);
  const clean = %s;
  await p.evaluate(clean);
  if (PRE) {   // random content (Level 1 draws its questions from a pool): reload until the screen we want is up
    let ok = false;
    for (let k = 0; k < (PRE.tries || 40) && !ok; k++) {
      if (k) { await p.goto(url, {waitUntil: 'load', timeout: 60000}); await p.waitForTimeout(2500); await p.evaluate(clean); }
      for (const j of PRE.js || []) { try { await p.evaluate(j); } catch (e) {} await p.waitForTimeout(PRE.wait || 900); }
      ok = !PRE.until || await p.evaluate(PRE.until).catch(() => false);
    }
    if (!ok) { console.error('pre: screen never came up'); process.exit(3); }
    await p.evaluate(clean);
  }
  await p.evaluate(() => { window.__tap = sel => { const e = document.querySelector(sel); if (!e) return;
    const r = e.getBoundingClientRect(), d = document.createElement('div');
    d.style.cssText = `position:fixed;left:${r.left + r.width / 2 - 22}px;top:${r.top + r.height / 2 - 22}px;width:44px;height:44px;border-radius:50%%;background:rgba(255,200,0,.55);border:3px solid #ffb700;z-index:99999;pointer-events:none;transition:transform .45s,opacity .45s`;
    document.body.appendChild(d); requestAnimationFrame(() => { d.style.transform = 'scale(1.8)'; d.style.opacity = '0'; });
    setTimeout(() => d.remove(), 600); e.click(); }; });
  if (scrollTo) await p.evaluate(s => { const e = document.querySelector(s); if (e) window.scrollTo(0, e.getBoundingClientRect().top + scrollY - 12); }, scrollTo);
  await p.waitForTimeout(300);
  const t0 = Date.now(); const stamps = []; let i = 0, k = 0, running = true;
  const act = (async () => { for (const s of steps) {
      const wait = s.t * 1000 - (Date.now() - t0); if (wait > 0) await new Promise(r => setTimeout(r, wait));
      if (s.tap) await p.evaluate(sel => window.__tap(sel), s.tap);
      if (s.js) await p.evaluate(s.js);
      if (s.answer) { const a = await p.evaluate(() => (typeof cur !== 'undefined' && cur) ? cur.a : null);
        if (a !== null) s.type = String(s.answer === 'wrong' ? a + 7 : a) + '\n'; }
      if (s.type) { for (const ch of s.type) { if (ch === '\n') await p.keyboard.press('Enter'); else await p.keyboard.type(ch); await new Promise(r => setTimeout(r, s.delay || 140)); } }
      if (s.scroll) await p.evaluate(dy => window.scrollBy({top: dy, behavior: 'smooth'}), s.scroll);
    } })();
  while (Date.now() - t0 < T * 1000) {
    const f = `${dir}/f${String(i).padStart(5, '0')}.jpg`;
    if (i %% 10 === 0) await p.evaluate(clean);   // nudges pop in later (Dec 12): keep cleaning
    await p.screenshot({path: f, type: 'jpeg', quality: 92});
    stamps.push([f, (Date.now() - t0) / 1000]); i++;
  }
  await act;
  fs.writeFileSync(`${dir}/stamps.json`, JSON.stringify(stamps));
  await b.close();
})();
""" % (SCALE, CLEAN)


def rec(url, out, steps, t, vh=326, scroll_to='', pre=None):
    d = tempfile.mkdtemp(prefix='sitecap-rec-')
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False) as f:
        f.write(REC_NODE)
    try:
        subprocess.run(['node', f.name, url, d, json.dumps(steps), str(t), str(vh), scroll_to or '', json.dumps(pre) if pre else ''], check=True)
    finally:
        os.unlink(f.name)
    stamps = json.load(open(os.path.join(d, 'stamps.json')))
    lst = os.path.join(d, 'list.txt')
    with open(lst, 'w') as fh:
        for k, (fp, ts) in enumerate(stamps):
            nxt = stamps[k + 1][1] if k + 1 < len(stamps) else t
            fh.write(f"file '{fp}'\nduration {max(0.01, nxt - ts):.3f}\n")
        fh.write(f"file '{stamps[-1][0]}'\n")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst,
                    '-vf', 'fps=30,scale=trunc(iw/2)*2:trunc(ih/2)*2,format=yuv420p', '-t', str(t),
                    '-c:v', 'libx264', '-crf', '16', out], check=True)
    print(f'{len(stamps)} frames in {t:.1f} s = {len(stamps) / t:.1f} fps captured')


def frame(src, out, wy=None, wh=None, url=None, fps=30, push=1.0, whole_rows=True):
    """Place a recording into the framed layout (same chrome as pan --framed).
    push > 1: slow zoom-in over the clip (e.g. 1.06) so the picture never sits still between taps
    (Dec 12 critic E1: captions moving over a frozen capture still count as static)."""
    from PIL import Image, ImageDraw, ImageFont
    WY_, WH_ = wy or WY, wh or WH
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src],
                               capture_output=True, text=True).stdout)
    if whole_rows:      # trim the window to a gap that stays free of text through the whole recording
        import numpy as np
        ok = None
        for k in range(8):
            tmp = out + '.probe.png'
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{dur * (k + .5) / 8:.2f}', '-i', src,
                            '-frames:v', '1', '-vf', f'scale={WW}:-2', tmp], check=True)
            r = blank_rows(Image.open(tmp)); os.unlink(tmp)
            ok = r if ok is None else ok & r
        WH_ = min(WH_, len(ok))
        cut = np.where(ok[max(0, WH_ - 170):WH_])[0]
        if WH_ < len(ok) and len(cut):
            new = max(0, WH_ - 170) + int(cut[-1]) + 1
            if new != WH_:
                print(f'whole rows: window {WH_} -> {new} px')
            WH_ = new
    ov = Image.new('RGBA', (1080, 1920))
    d = ImageDraw.Draw(ov)
    fade = 14 if whole_rows else 70
    for i in range(fade):   # soft edge fades so no text line is sliced at the window edges (Dec 12 critic C2)
        a = int(255 * (1 - i / fade) ** 1.6)
        d.line([(WX, WY_ + i), (WX + WW - 1, WY_ + i)], fill=(255, 255, 255, a))
        d.line([(WX, WY_ + WH_ - 1 - i), (WX + WW - 1, WY_ + WH_ - 1 - i)], fill=(255, 255, 255, a))
    if url:
        d.rounded_rectangle((WX, WY_ - 78, WX + WW, WY_ - 14), 30, fill=(255, 255, 255, 235))
        try:
            fnt = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
        except OSError:
            fnt = ImageFont.load_default()
        d.text((WX + WW / 2, WY_ - 46), url, font=fnt, fill=(20, 32, 70, 255), anchor='mm')
    chrome = out + '.chrome.png'
    ov.save(chrome)
    zw = f"'{WW}*(1+{push - 1:.4f}*t/{dur:.3f})'" if push > 1 else str(WW)
    vf = (f"[1:v]scale=w={zw}:h=-2:eval=frame,crop={WW}:min(ih\\,{WH_}):(iw-{WW})/2:0[w];[0:v][w]overlay={WX}:{WY_}[b];[b][2:v]overlay=0:0,"
          f"drawbox=x={WX - 6}:y={WY_ - 6}:w={WW + 12}:h={WH_ + 12}:color=white@0.9:t=6,format=yuv420p")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i',
                    f"gradients=s=1080x1920:c0={BG}:c1=0x1b2a66:x0=0:y0=0:x1=1080:y1=1920:speed=0.02:r={fps}",
                    '-i', src, '-loop', '1', '-i', chrome, '-filter_complex', vf, '-t', f'{dur:.3f}', '-r', str(fps),
                    '-c:v', 'libx264', '-crf', '16', out], check=True)
    os.unlink(chrome)


def find(src, color):
    import numpy as np
    from PIL import Image
    c = np.asarray(Image.open(src).convert('RGB')).astype(int)
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    m = ((r > 180) & (g < 120) & (b < 120)) if color == 'red' else ((g > 140) & (r < 120) & (b < 150))
    rows = np.where(m.sum(1) > 50)[0]
    runs = []
    for y in rows:
        if runs and y - runs[-1][1] <= 40:
            runs[-1][1] = int(y)
        else:
            runs.append([int(y), int(y)])
    print(json.dumps(runs))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    s = sp.add_parser('shot'); s.add_argument('url'); s.add_argument('out'); s.add_argument('--js', action='append', default=[])
    q = sp.add_parser('pan'); q.add_argument('src'); q.add_argument('out')
    q.add_argument('--y0', type=int, required=True); q.add_argument('--y1', type=int, required=True)
    q.add_argument('--t', type=float, required=True); q.add_argument('--hold', type=float, default=0.6); q.add_argument('--framed', action='store_true'); q.add_argument('--wy', type=int); q.add_argument('--wh', type=int); q.add_argument('--url')
    f = sp.add_parser('find'); f.add_argument('src'); g = f.add_mutually_exclusive_group(required=True)
    g.add_argument('--red', action='store_true'); g.add_argument('--green', action='store_true')
    r = sp.add_parser('rec'); r.add_argument('url'); r.add_argument('out'); r.add_argument('--steps', required=True)
    r.add_argument('--t', type=float, required=True); r.add_argument('--vh', type=int, default=326); r.add_argument('--scroll-to', default='')
    r.add_argument('--pre', default='', help='JSON file {js: [...], until: expr, tries: n}: off-camera setup, reload until until() is true')
    fr = sp.add_parser('frame'); fr.add_argument('src'); fr.add_argument('out'); fr.add_argument('--wy', type=int); fr.add_argument('--wh', type=int); fr.add_argument('--url'); fr.add_argument('--push', type=float, default=1.0)
    for x in (q, fr):
        x.add_argument('--cut-rows', action='store_true', help='keep the exact window even if it slices a row')
    a = ap.parse_args()
    if a.cmd == 'shot':
        shot(a.url, a.out, [f"() => {{ {j} }}" for j in a.js])
    elif a.cmd == 'pan':
        pan(a.src, a.out, a.y0, a.y1, a.t, hold=a.hold, framed=a.framed, wy=a.wy, wh=a.wh, url=a.url, whole_rows=not a.cut_rows)
    elif a.cmd == 'rec':
        rec(a.url, a.out, json.load(open(a.steps)), a.t, a.vh, a.scroll_to, json.load(open(a.pre)) if a.pre else None)
    elif a.cmd == 'frame':
        frame(a.src, a.out, a.wy, a.wh, a.url, push=a.push, whole_rows=not a.cut_rows)
    else:
        find(a.src, 'red' if a.red else 'green')

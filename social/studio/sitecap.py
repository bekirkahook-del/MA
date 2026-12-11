#!/usr/bin/env python3
"""sitecap: real mnaprep.com captures for ad videos, 0 credits (APOLLO, Dec 10 2026).

Takes a phone-size full-page screenshot of a live page (1080 px wide), with the sign-up
wall overlay, blur and floating nudges removed (the capture shows what a signed-in user
sees), runs optional JS steps between shots, then turns tall screenshots into smooth
1080x1920 30 fps scroll clips (eased, with holds) for vstudio `clip` shots.

  python3 social/studio/sitecap.py shot <url> <out.png> [--js "code run before the shot"]...
  python3 social/studio/sitecap.py pan <tall.png> <out.mp4> --y0 0 --y1 700 --t 7 [--hold 0.6] [--framed]
  python3 social/studio/sitecap.py find <tall.png> --red|--green   # rows with feedback colors

Lessons baked in (Dec 10 Superday ad):
- `networkidle` never settles on mnaprep.com (analytics pings): wait for `load` + 2.5 s.
- Playwright clicks land on the tool wall (.tw-ov) even with force:true; click via JS
  (`el.click()`) instead, and accept confirm() dialogs.
- grow.js blurs `main,.wrap` behind the wall (body.tw-on): remove the class + filter.
"""
import argparse, json, os, subprocess, sys, tempfile

SCALE = 1080 / 390  # iPhone-ish 390 css px -> 1080 px
CLEAN = r"""async () => {
  const st = document.createElement('style');
  st.textContent = '.tw-ov,#mkPlan,.auth-ov{display:none!important} html,body{overflow:auto!important} main,.wrap{filter:none!important;pointer-events:auto!important}';
  document.head.appendChild(st);
  document.body.classList.remove('tw-on');
  for (const e of document.querySelectorAll('body *')) {
    const cs = getComputedStyle(e);
    if ((cs.position === 'fixed' || cs.position === 'sticky') && e.offsetHeight < 600 &&
        !/M&A|Train free/.test(e.textContent.slice(0, 40))) e.style.display = 'none';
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


def pan(src, out, y0, y1, t, hold=0.6, fps=30, framed=False, wy=None, wh=None, url=None):
    """y0/y1 = top of the visible area in screenshot px. framed: show 1276 px of page (880 px wide window)."""
    from PIL import Image, ImageDraw, ImageFont
    WY_, WH_ = wy or WY, wh or WH
    im = Image.open(src)
    vh = int(WH_ * 1080 / WW) if framed else 1920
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
        for i in range(70):
            a = int(255 * (1 - i / 70) ** 1.6)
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
    a = ap.parse_args()
    if a.cmd == 'shot':
        shot(a.url, a.out, [f"() => {{ {j} }}" for j in a.js])
    elif a.cmd == 'pan':
        pan(a.src, a.out, a.y0, a.y1, a.t, hold=a.hold, framed=a.framed, wy=a.wy, wh=a.wh, url=a.url)
    else:
        find(a.src, 'red' if a.red else 'green')

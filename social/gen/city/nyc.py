# OUR OWN NEW YORK: the cover backdrop, built from zero in code (Bekir, Dec 28, 2026: "make it look better ... insanely cool, but realistic, like a real city like New York",
# "Don't make it a real pic. Made by u with inspiration of real pics"). Free: Blender (pip install bpy numpy pillow), no AI credits, no photo inside.
# Usage: python nyc.py OUT.exr [width] [samples]     then: python grade.py OUT.exr cover.jpg
# Scene: Midtown looking south at dusk. Real street grid (80 m blocks, avenues 274 m apart), Empire State size and setbacks, One World Trade far behind.
# v3 (Bekir: "MAKE BETTER"): camera drops to 235 m so towers cut the sky, sun sits on the horizon, blue north light on the walls against gold in front, lit crowns, ribs on the hero.
# v2 (Bekir: "Keep evolving"): the island narrows to its tip, East River + Hudson + harbor mirror the sky, Brooklyn and Jersey shores, two bridges, Chrysler crown, low sun from the west.
import bpy, sys, math, random
import numpy as np
out = sys.argv[1]; W = int(sys.argv[2]) if len(sys.argv) > 2 else 360; SPP = int(sys.argv[3]) if len(sys.argv) > 3 else 24
R = random.Random(34); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene

# ---------- geometry: every wall is a quad with metres as UV, and 3 numbers packs that tell the shader what kind of building it is ----------
V, F, UV, A, B, C = [], [], [], [], [], []
def quad(p, uv, a, b, c):
    i = len(V); V.extend(p); F.append((i, i+1, i+2, i+3)); UV.extend(uv); A.append(a); B.append(b); C.append(c)
class St:                                      # one building's look
    def __init__(s, kind=None, lit=None, wall=None, flood=0, floodz=(0, 1), ww=None, fh=None):
        s.id = R.random()*97; k = s.kind = kind or R.choice(["stone"]*5 + ["brick"]*3 + ["glass"]*4)
        s.lit = lit if lit is not None else (R.uniform(.22, .5) if k != "glass" else R.uniform(.3, .72))
        s.fh = fh or (R.uniform(3.3, 3.8) if k != "glass" else R.uniform(3.9, 4.3)); s.ww = ww or (R.uniform(1.9, 2.9) if k != "glass" else R.uniform(1.5, 3.1))
        s.gx = R.uniform(.44, .6) if k != "glass" else R.uniform(.88, .94); s.gy = R.uniform(.5, .62) if k != "glass" else R.uniform(.72, .86)
        pal = dict(stone=[(.33, .29, .24), (.27, .25, .22), (.38, .34, .29), (.22, .21, .2)], brick=[(.2, .1, .07), (.24, .14, .1), (.16, .1, .08), (.28, .2, .15)], glass=[(.035, .05, .065), (.03, .035, .045), (.05, .06, .065), (.045, .04, .035)])[k]
        s.wall = wall or R.choice(pal); s.flood = flood; s.fz = floodz; s.warm = R.uniform(.25, 1) if k != "glass" else R.uniform(0, .75)
def box(x0, x1, y0, y1, z0, z1, s):
    P = [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]
    for k, (p, q) in enumerate(P):
        L = math.hypot(q[0]-p[0], q[1]-p[1]); n = max(1, round(L/s.ww)); uw = n*1.0
        h = z1-z0; m = h/s.fh
        a = (s.id+k*7.3, s.lit, s.warm, 1); b = (*s.wall, 1.0 if s.kind == "glass" else 0.0); c = (s.gx, s.gy, s.flood, z0)
        quad([(*p, z0), (*q, z0), (*q, z1), (*p, z1)], [(0, z0/s.fh), (uw, z0/s.fh), (uw, z0/s.fh+m), (0, z0/s.fh+m)], a, b, c)
    quad([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (s.id, 0, 0, 0), (*[w*.6 for w in s.wall], 0), (0, 0, s.flood, 0))
def prism(pts0, pts1, z0, z1, s, cap=True):    # tapered tower between two outlines
    n = len(pts0)
    for k in range(n):
        p, q, p2, q2 = pts0[k], pts0[(k+1) % n], pts1[k], pts1[(k+1) % n]; L = max(math.hypot(q[0]-p[0], q[1]-p[1]), math.hypot(q2[0]-p2[0], q2[1]-p2[1])); u = max(1, round(L/s.ww))
        quad([(*p, z0), (*q, z0), (*q2, z1), (*p2, z1)], [(0, z0/s.fh), (u, z0/s.fh), (u, z1/s.fh), (0, z1/s.fh)], (s.id+k*3.1, s.lit, s.warm, 1), (*s.wall, 1.0 if s.kind == "glass" else 0.0), (s.gx, s.gy, s.flood, z0))
    if cap: c = [(sum(p[0] for p in pts1)/n, sum(p[1] for p in pts1)/n)]; [quad([(*pts1[k], z1), (*pts1[(k+1) % n], z1), (*c[0], z1), (*c[0], z1)], [(0, 0)]*4, (s.id, 0, 0, 0), (*s.wall, 0), (0, 0, s.flood, 0)) for k in range(n)]
def ring(cx, cy, r, n=10, ph=0): return [(cx+r*math.cos(2*math.pi*k/n+ph), cy+r*math.sin(2*math.pi*k/n+ph)) for k in range(n)]
plain = lambda col, flood=0: (lambda s: (setattr(s, "gx", 0), setattr(s, "gy", 0), setattr(s, "lit", 0), s)[-1])(St("stone", 0, col, flood))
lamps = []                                     # small glowing boxes: (x,y,z,size,colour index)
def roofstuff(x0, x1, y0, y1, z, s, near):
    w, d = x1-x0, y1-y0
    if w < 9 or d < 9: return
    bx, by = x0+w*R.uniform(.2, .5), y0+d*R.uniform(.2, .5); g = plain(tuple(c*.7 for c in s.wall)); box(bx, bx+w*R.uniform(.22, .4), by, by+d*R.uniform(.22, .4), z, z+R.uniform(3.5, 8), g)
    if near:
        t = .5; g2 = plain((.09, .09, .1))
        for r in ((x0, x1, y0, y0+t), (x0, x1, y1-t, y1), (x0, x0+t, y0, y1), (x1-t, x1, y0, y1)): box(*r, z, z+1.2, plain(s.wall))
        for _ in range(R.randint(2, 6)): a, b = R.uniform(x0+2, x1-5), R.uniform(y0+2, y1-5); box(a, a+R.uniform(1.5, 4), b, b+R.uniform(1.5, 4), z, z+R.uniform(1, 2.6), g2)
        if s.kind != "glass" and R.random() < .75:      # the New York water tank
            cx, cy = R.uniform(x0+4, x1-4), R.uniform(y0+4, y1-4); r = R.uniform(1.9, 2.6); wd = plain((.11, .065, .04)); prism(ring(cx, cy, r), ring(cx, cy, r*.97), z+4, z+8.6, wd); prism(ring(cx, cy, r*1.08), ring(cx, cy, .1), z+8.6, z+10.4, wd)
            for k in range(4): a = ring(cx, cy, r*.7, 4, .78)[k]; box(a[0]-.14, a[0]+.14, a[1]-.14, a[1]+.14, z, z+4, g2)
        for _ in range(R.choice([0, 1, 1, 2])): lamps.append((R.uniform(x0+2, x1-2), R.uniform(y0+2, y1-2), z+2.4, .32, R.choice([0, 0, 1])))
def tower(x0, x1, y0, y1, h, near=False, s=None):
    s = s or St(); w, d = x1-x0, y1-y0
    if h > 60 and s.kind != "glass":           # 1916 zoning: wedding-cake setbacks
        crown = R.random() < .34 and h > 120; z = 0; a, b, c, e = x0, x1, y0, y1; cuts = sorted(R.uniform(.35, .9) for _ in range(R.randint(2, 4)))+[1]
        for k, f in enumerate(cuts):
            s.flood = .20 if crown and k == len(cuts)-1 and h*f-z < 42 else 0; box(a, b, c, e, z, h*f, s)
            if near: roofstuff(a, b, c, e, h*f, s, k == len(cuts)-1)
            z = h*f; i = R.uniform(.05, .13); 
            if k == len(cuts)-1: break
            a, b, c, e = a+w*i, b-w*i*R.uniform(.5, 1), c+d*i, e-d*i*R.uniform(.5, 1)
        if h > 150 and R.random() < .55 and y0 > 420: m = ((a+b)/2, (c+e)/2); q = min(b-a, e-c)/2; prism([(m[0]-q, m[1]-q), (m[0]+q, m[1]-q), (m[0]+q, m[1]+q), (m[0]-q, m[1]+q)], ring(*m, .6, 4, -2.356), h, h+q*R.uniform(1.2, 2.4), plain((.07, .17, .14) if R.random() < .6 else tuple(c*.7 for c in s.wall), 0))
        elif not near: roofstuff(a, b, c, e, h, s, False)
    elif h > 90:
        p = R.uniform(10, 26); box(x0, x1, y0, y1, 0, p, s); i = R.uniform(.02, .16); a, b, c, e = x0+w*i, x1-w*i, y0+d*i, y1-d*i; box(a, b, c, e, p, h, s); g = plain((.05, .05, .055)); box(a+2, b-2, c+2, e-2, h, h+R.uniform(4, 9), g)
        if near: roofstuff(a, b, c, e, h, s, True)
        if R.random() < .3 and y0 > 620: m = ((a+b)/2, (c+e)/2); prism(ring(*m, 1.1, 6), ring(*m, .3, 6), h, h+R.uniform(20, 55), plain((.12, .12, .13))); 
        if h > 170: lamps.append(((a+b)/2, (c+e)/2, h+10, .42 if y0 < 620 else .9, 2))
    else: box(x0, x1, y0, y1, 0, h, s); roofstuff(x0, x1, y0, y1, h, s, near)

CAM = (4, 0, 235); FOV, SHIFT = 56, .114; ESB = (46, 905); YAW = math.atan((ESB[0]-CAM[0])/ESB[1])     # the camera hangs over Fifth Avenue and looks at the Empire State
AVES = [-1190, -940, -690, -460, -320, -180, -34, 240, 514, 788, 1062, 1240]   # avenue centre lines (x). -34 = Fifth: the Empire State stands right on it, like in real life
AW, SW = 30, 18
CHR = (-138, 742); BOA = (196, 742); KEEP = [(*CHR, 24), (*BOA, 26)]                    # Chrysler and the glass spire tower get their own lots (moved into frame)
EL = [(-600, -1240), (2600, -1240), (3900, -1180), (4900, -900), (5700, -560), (6350, -120)]; WR = [(-600, 1240), (2500, 1240), (3500, 1010), (4500, 820), (5400, 690), (6100, 480), (6350, 260)]   # east shore (left) and west shore (right)
edge = lambda T, y: float(np.interp(y, [a for a, _ in T], [b for _, b in T]))
inside = lambda x, y, m=0: edge(EL, y)+m < x < edge(WR, y)-m and y < 6340
def hgt(x, y):                                 # how tall Midtown is, block by block
    mid = math.exp(-((x-40)/620)**2)
    if y < 560: base = 56+92*mid
    elif y < 1300: base = 50+82*mid
    elif y < 2300: base = 38+46*mid
    elif y < 4300: base = 24+26*mid
    else: base = 30+185*math.exp(-((x-160)/420)**2)*math.exp(-((y-5450)/700)**2)
    return base*math.exp(R.gauss(0, .5))
y = -120
while y < 6500:
    y0, y1 = y+SW/2, y+80-SW/2
    for i in range(len(AVES)-1):
        bx0, bx1 = AVES[i]+AW/2, AVES[i+1]-AW/2; half = abs(math.atan2(max(0, min(abs(bx0-CAM[0]), abs(bx1-CAM[0]))), max(y0, 30))) 
        if (bx0-CAM[0])*(bx1-CAM[0]) > 0 and half > .62: continue
        x = bx0
        while x < bx1-9:
            w = R.uniform(15, 34) if y < 4300 else R.uniform(24, 48)
            if R.random() < .16: w = R.uniform(42, 66)
            if bx1-(x+w) < 13: w = bx1-x
            for (c, e) in ([(y0, y1)] if w > 40 or R.random() < .35 else [(y0, (y0+y1)/2-.4), ((y0+y1)/2+.4, y1)]):
                if abs(x+w/2-ESB[0]) < 85+w/2 and abs((c+e)/2-ESB[1]) < 62: continue
                if not inside(x+w/2, (c+e)/2, 45+w/2): continue
                if any(abs(x+w/2-a) < q+w/2 and abs((c+e)/2-b) < q+20 for a, b, q in KEEP): continue
                h = hgt(x+w/2, c)
                if math.hypot(x+w/2-CAM[0], c-CAM[1]) < 330: h = min(h, 128)
                if abs(x+w/2-CAM[0]) < 50 and c < 240: h = min(h, 88)
                if abs(x+w/2-ESB[0]) < 120 and 330 < c < ESB[1]: h = min(h, 112)     # keep the hero clear
                if c > 330 and abs(math.atan2(x+w/2-CAM[0], c)-math.atan2(ESB[0]-CAM[0], ESB[1])) < math.radians(3.9) and c < 4300: h = min(h, 105 if c < 1500 else 150)     # nothing tall touches the hero's outline
                if -24 < x+w/2 < 60 and c < 850: h = min(h, 46 if x < 6 else 84)
                h = min(h, 262 if c < 2300 else 330)
                for (a, b, q) in ((*CHR, 3.1), (*BOA, 3.0)):     # landmarks keep their outline
                    if abs(math.atan2(x+w/2-CAM[0], c)-math.atan2(a-CAM[0], b)) < math.radians(q): h = min(h, 118 if c < b else 176)
                st = R.getstate(); R.seed(int(x*31)*7919+int(c*17)); tower(x+.3, x+w-.3, c, e, max(12, h), near=c < 620); R.setstate(st)     # each building has its own seed: change one, the rest stay
            x += w
    y += 80

# ---------- hero: Empire State size (381 m roof, 443 m tip), white floodlit crown (Bekir: "Fix the weird green top": never a colored crown again) ----------
ex, ey = ESB; es = lambda fl=0: (lambda s: (setattr(s, "id", 5.2), setattr(s, "gx", .5), setattr(s, "gy", .6), s)[-1])(St("stone", .5, (.55, .50, .43), fl, ww=2.35, fh=3.75))
def eb(w, d, z0, z1, fl=0): st = es(fl); st.lit = .22 if fl else .5; box(ex-w/2, ex+w/2, ey-d/2, ey+d/2, z0, z1, st)
def ribs(w, d, z0, z1, fl=0, step=4.75):
    st = plain((.60, .55, .47), fl); n = round(w/step); m = round(d/step)
    for k in range(n+1): x = ex-w/2+k*w/n; box(x-.55, x+.55, ey-d/2-.75, ey-d/2+.1, z0, z1+1.2, st)
    for k in range(m+1): y = ey-d/2+k*d/m; [box(ex+q*(w/2)-.1 if q > 0 else ex-w/2-.75, ex+w/2+.75 if q > 0 else ex-w/2+.1, y-.55, y+.55, z0, z1+1.2, st) for q in (-1, 1)]
eb(128, 57, 0, 26); eb(104, 52, 26, 78); eb(88, 48, 78, 98); eb(76, 44, 98, 118)
eb(57, 41, 118, 272); eb(41, 46, 118, 252); eb(50, 37, 272, 304, .30); eb(40, 43.4, 252, 292, .30); eb(42, 33, 304, 320, .34); eb(34, 36, 292, 320, .34)
ribs(57, 41, 118, 272); ribs(41, 46, 118, 252); ribs(76, 44, 98, 118); ribs(88, 48, 78, 98); ribs(104, 52, 26, 78); ribs(50, 37, 272, 304, .42); ribs(40, 43.4, 252, 292, .42); ribs(42, 33, 304, 320, .52); ribs(34, 36, 292, 320, .52)
g = plain((.5, .48, .44), .30); box(ex-13, ex+13, ey-13, ey+13, 320, 326, g); box(ex-10.5, ex+10.5, ey-10.5, ey+10.5, 326, 331, g)
mast = plain((.42, .42, .42), .20); prism(ring(ex, ey, 5.6, 16), ring(ex, ey, 5.2, 16), 331, 363, mast)
for k in range(8):                             # lit glass strips up the mast
    a = 2*math.pi*(k+.5)/8; px, py = ex+5.75*math.cos(a), ey+5.75*math.sin(a); strip = plain((.5, .5, .5), 1.35); box(px-.55, px+.55, py-.55, py+.55, 334, 361, strip)
for a, h in ((-8.6, 10), (-7.0, 19), (7.0, 19), (8.6, 10)): box(ex+a-.8, ex+a+.8, ey-1.2, ey+1.2, 331, 331+h, mast); box(ex-1.2, ex+1.2, ey+a-.8, ey+a+.8, 331, 331+h, mast)
prism(ring(ex, ey, 5.9, 16), ring(ex, ey, 5.9, 16), 363, 365.5, plain((.5, .5, .5), 1.1)); prism(ring(ex, ey, 5.0, 16), ring(ex, ey, 4.6, 16), 365.5, 370, plain((.5, .5, .5), .5)); prism(ring(ex, ey, 4.6, 16), ring(ex, ey, 3.2, 16), 370, 375, mast); prism(ring(ex, ey, 3.2, 16), ring(ex, ey, 1.2, 16), 375, 381, mast)
prism(ring(ex, ey, 1.15, 8), ring(ex, ey, .9, 8), 381, 408, plain((.4, .4, .4), .22)); prism(ring(ex, ey, .75, 8), ring(ex, ey, .25, 8), 408, 443, plain((.4, .4, .4), .16)); lamps.append((ex, ey, 444, 1.0, 2)); lamps.append((ex, ey, 409, .7, 2))
# Chrysler: brick shaft, steel crown, seven rows of triangle windows on every face, needle
tris = []                                      # glowing triangles: 3 points, colour index
hx, hy = CHR; cs = lambda: (lambda s: (setattr(s, "id", 8.4), setattr(s, "gx", .46), s)[-1])(St("stone", .5, (.46, .44, .41), 0, ww=2.3, fh=3.7))
def cb(w, z0, z1): box(hx-w/2, hx+w/2, hy-w/2, hy+w/2, z0, z1, cs())
cb(46, 0, 70); cb(41, 70, 112); cb(33, 112, 208)
CP = [(208, 16.5), (217, 16.2), (226, 14.9), (235, 12.7), (244, 9.9), (253, 6.8), (262, 4.1), (271, 2.2), (284, 1.0)]; half = lambda z: float(np.interp(z, [a for a, _ in CP], [b for _, b in CP]))
sq4 = lambda q: [(hx-q, hy-q), (hx+q, hy-q), (hx+q, hy+q), (hx-q, hy+q)]
for (z0, q0), (z1, q1) in zip(CP, CP[1:]): prism(sq4(q0), sq4(q1), z0, z1, plain((.19, .19, .2), .05))
prism(ring(hx, hy, .9, 6), ring(hx, hy, .15, 6), 284, 321, plain((.7, .7, .7), 0))
for k in range(7):
    zc, rr, m = 210+k*8.2, 14.2*(1-k/7.4), max(3, 10-k)
    for j in range(m):
        th = math.pi*(j+.5)/m; w2 = min(.95, rr*1.0/m)
        def pt(rad, da): return rad*math.cos(th+da), zc+rad*1.12*math.sin(th+da)
        a, b, c = pt(rr-1.2, -w2/max(rr, 2)), pt(rr-1.2, w2/max(rr, 2)), pt(rr+1.9, 0)
        for f in range(4):
            def wp(u, z): d = half(z)+.35; return [(hx+u, hy-d, z), (hx+d, hy+u, z), (hx-u, hy+d, z), (hx-d, hy-u, z)][f]
            tris.append(([wp(*a), wp(*b), wp(*c)], 5))
# glass tower with a cut crystal top and a lit spire (Bryant Park side)
bx, by = BOA; gb = St("glass", .5, (.05, .065, .075), ww=1.55, fh=4.2); gb.warm = .55; box(bx-22, bx+22, by-22, by+22, 0, 60, gb); lo = [(bx-22, by-22), (bx+22, by-22), (bx+22, by+22), (bx-22, by+22)]
prism(lo, [(bx-19, by-18), (bx+15, by-20), (bx+19, by+17), (bx-15, by+20)], 60, 235, gb); prism([(bx-19, by-18), (bx+15, by-20), (bx+19, by+17), (bx-15, by+20)], [(bx-14, by-9), (bx+4, by-15), (bx+14, by+9), (bx-4, by+15)], 235, 284, gb)
prism(ring(bx-9, by, 1.7, 8), ring(bx-9, by, .3, 8), 262, 366, plain((.5, .5, .5), .3)); lamps.append((bx-9, by, 367, 1.0, 2))
# One World Trade: square base twisting to a turned square roof, then the spire
ox, oy = 520, 5300; q = 31.5; gs = St("glass", .62, (.04, .06, .08), ww=3, fh=4.1); sq = [(ox-q, oy-q), (ox, oy-q), (ox+q, oy-q), (ox+q, oy), (ox+q, oy+q), (ox, oy+q), (ox-q, oy+q), (ox-q, oy)]; r2 = q; tp = [((a+c)/2, (b+e)/2) for (a, b), (c, e) in zip(sq, sq[1:]+sq[:1])]
box(ox-q, ox+q, oy-q, oy+q, 0, 57, gs); prism(sq, [(ox, oy-q)]*1+[(ox, oy-q)]+[(ox+q, oy)]*2+[(ox, oy+q)]*2+[(ox-q, oy)]*2, 57, 417, gs); prism(ring(ox, oy, 3.4, 8), ring(ox, oy, .8, 8), 417, 541, plain((.7, .8, .95), 1.3)); lamps.append((ox, oy, 543, 3, 1))
for (x, yy, w, h, k) in [(232, 470, 36, 262, "glass"), (-268, 980, 46, 214, "stone"), (150, 1330, 28, 226, "glass"), (-110, 1720, 34, 215, "glass")]:   # a few named-size neighbours for a real skyline line
    tower(x-w/2, x+w/2, yy-w/2, yy+w/2, h, True, St(k, R.uniform(.45, .7)))

# ---------- across the water: Brooklyn (left), Jersey City (right), both real directions when you look south ----------
BK = [(3000, -2050), (4600, -1760), (5700, -1500), (6500, -1330), (7600, -1500), (9200, -1250), (12000, -900)]; NJ = [(3000, 2100), (5200, 1800), (6400, 1700), (7400, 1900), (8600, 2350), (12000, 3100)]
def shore(T, sg, y0, y1, hub, big):
    y = y0
    while y < y1:
        x0 = edge(T, y); dx = 30
        while dx < min(3400, y*.36):
            x = x0+sg*dx; w = R.uniform(18, 46); d2 = math.hypot((x-hub[0])/420, (y-hub[1])/620); h = R.uniform(9, 22)*math.exp(R.gauss(0, .25))+(big*math.exp(-d2*d2)*R.uniform(.25, 1) if R.random() < .2 else 0)
            if abs(x)/y < .33 and R.random() < .86: box(x-w/2, x+w/2, y, y+R.uniform(24, 50), 0, h, St(None, R.uniform(.25, .6)))
            if abs(x)/y < .33 and R.random() < .34: lamps.append((x+w/2+5, y, 9, .5, 0 if R.random() < .8 else 1))
            dx += w+R.uniform(6, 26)
        y += 74 if y < 8000 else 110
shore(BK, -1, 4700, 11200, (-1900, 6700), 210); shore(NJ, 1, 5600, 11200, (1930, 6950), 215)
def bridge(p, q, tw, deck, n, tint):            # suspension bridge: towers, deck, cables with bulbs
    L = math.hypot(q[0]-p[0], q[1]-p[1]); at = lambda f, z: (p[0]+(q[0]-p[0])*f, p[1]+(q[1]-p[1])*f, z); a, b = .27, .73; st = plain((.3, .24, .19), .18)
    for f in (a, b):
        x, y0, _ = at(f, 0); [box(x-3.5, x+3.5, y0+o-4, y0+o+4, 0, tw, st) for o in (-13, 13)]; box(x-3.5, x+3.5, y0-17, y0+17, tw-9, tw, st); lamps.append((x, y0, tw+3, 1.0, 2))
    for k in range(n*2): (x0, y0, _), (x1, y1, _) = at(k/n/2, 0), at((k+1)/n/2, 0); quad([(x0, y0-9, deck), (x1, y1-9, deck), (x1, y1-9, deck+5), (x0, y0-9, deck+5)], [(0, 0)]*4, (1, 0, 0, 0), (.1, .1, .1, 0), (0, 0, .1, deck))
    for k in range(n*3+1):
        f = k/(n*3); g = (f-a)/(b-a) if a <= f <= b else (f/a if f < a else (1-f)/(1-b)); z = deck+4+(tw-deck-6)*((2*g-1)**2 if a <= f <= b else g**1.7); lamps.append((*at(f, z), .62, tint))
        if k % 2 == 0: lamps.append((*at(f, deck+7), .5, 0))
bridge((-470, 5560), (-1700, 6130), 84, 41, 26, 1); bridge((-860, 4960), (-1860, 5420), 102, 45, 24, 1)
lx, ly = 1180, 8300; box(lx-60, lx+60, ly-50, ly+50, 0, 5, plain((.05, .06, .05))); prism(ring(lx, ly, 14, 8), ring(lx, ly, 9, 8), 5, 47, plain((.5, .45, .38), .5)); prism(ring(lx, ly, 6, 8), ring(lx, ly, 3, 8), 47, 88, plain((.2, .5, .42), .6)); lamps.append((lx+3, ly, 93, .9, 0))
for _ in range(16):                            # ferries and tugs
    y0 = R.uniform(6500, 9800); x0 = R.uniform(-900, 1500)
    for o in range(R.randint(2, 6)): lamps.append((x0+o*7, y0, 4, .5, R.choice([0, 0, 1])))

# ---------- streets: light trails like a long exposure on Fifth, cars elsewhere, lamps ----------
trails = []                                    # x, y0, y1, width, z, colour index
for k in range(6):                             # white coming, red going
    lane, red = -34-10.5+k*4.2, k > 2
    for s in (-.8, .8):
        for _ in range(3):
            y, o, z = 40, R.uniform(-.5, .5), R.uniform(.6, 1.3)
            while y < 5000:
                L = R.uniform(40, 260); trails.append((lane+s+o, y, y+L, R.uniform(.10, .26), z, 1 if red else 0)); y += L+R.expovariate(1/70)
def cars(x, y0, y1, step, toward):
    y = y0
    while y < y1:
        y += R.expovariate(1/step)
        if not inside(x, y, 20): continue
        for s in (-.75, .75): lamps.append((x+s, y, .8, .34, 3 if toward else 4))
for ax in AVES:
    if abs(ax) > 1000: continue
    one = R.random() < .5
    for k in range(5): cars(ax-9.5+k*4.6, 60, 5200, 60 if ax == -34 else 13 if abs(ax) < 420 else 26, one if abs(ax+34) > 1 else k < 3)
    y = 40
    while y < 3600:
        if inside(ax, y, 20): [lamps.append((ax+s, y+R.uniform(-2, 2), 9.2, .55, 0 if R.random() < .75 else 1)) for s in (-12.5, 12.5)]
        y += 27
y = -120
while y < 2600:
    x = -900
    while x < 900:
        x += 32; lamps.append((x, y+7, 8.6, .5, 0))
        if R.random() < .5: lamps.append((x+R.uniform(0, 20), y+R.uniform(-3, 3), .8, .4, R.choice([3, 4])))
    y += 80

def mesh(name, V, F):
    m = bpy.data.meshes.new(name); m.from_pydata(V, [], F); o = bpy.data.objects.new(name, m); sc.collection.objects.link(o); return m
m = mesh("city", V, F); ul = m.uv_layers.new(name="uv"); ul.data.foreach_set("uv", np.array(UV, dtype=np.float32).ravel())
for n, d in (("A", A), ("B", B), ("C", C)): at = m.attributes.new(n, "FLOAT_COLOR", "FACE"); at.data.foreach_set("color", np.array(d, dtype=np.float32).ravel())
LV, LF, LC = [], [], []
for (x, y, z, s, c) in lamps:
    s *= max(1, math.hypot(x-CAM[0], y-CAM[1])/900)**.8; i = len(LV); s /= 2
    LV += [(x-s, y-s, z-s), (x+s, y-s, z-s), (x+s, y+s, z-s), (x-s, y+s, z-s), (x-s, y-s, z+s), (x+s, y-s, z+s), (x+s, y+s, z+s), (x-s, y+s, z+s)]
    LF += [(i, i+1, i+5, i+4), (i+1, i+2, i+6, i+5), (i+2, i+3, i+7, i+6), (i+3, i, i+4, i+7), (i+4, i+5, i+6, i+7)]; LC += [[(1, .56, .22, 26), (.86, .93, 1, 26), (1, .05, .03, 24), (1, .84, .62, 15), (1, .04, .02, 17)][c]]*5
for x, y0, y1, w, z, c in trails:
    n = max(1, round((y1-y0)/80))
    for k in range(n): a, b = y0+(y1-y0)*k/n, y0+(y1-y0)*(k+1)/n; f = max(1, a/700); i = len(LV); LV += [(x-w*f, a, z), (x+w*f, a, z), (x+w*f, b, z), (x-w*f, b, z)]; LF.append((i, i+1, i+2, i+3)); LC.append([(1, .80, .52, 4.2/f**.5), (1, .055, .02, 7.0/f**.5)][c])
for p, c in tris: i = len(LV); LV += p; LF.append((i, i+1, i+2)); LC.append((1, .82, .55, 3.6))
lm = mesh("lamps", LV, LF); at = lm.attributes.new("A", "FLOAT_COLOR", "FACE"); at.data.foreach_set("color", np.array(LC, dtype=np.float32).ravel())
print("quads", len(F), "lamps", len(lamps))

# ---------- shaders ----------
class Nd:
    def __init__(s, t, o): s.t, s.o = t, o
    def _m(s, op, *a): n = s.t.nodes.new("ShaderNodeMath"); n.operation = op; [s.t.links.new(v.o, n.inputs[i]) if isinstance(v, Nd) else setattr(n.inputs[i], "default_value", v) for i, v in enumerate((s,)+a)]; return Nd(s.t, n.outputs[0])
    def __add__(s, b): return s._m("ADD", b)
    def __mul__(s, b): return s._m("MULTIPLY", b)
    def __sub__(s, b): return s._m("SUBTRACT", b)
    def rsub(s, b): return (s*-1.0)+b
    def lt(s, b): return s._m("LESS_THAN", b)
    def gt(s, b): return s._m("GREATER_THAN", b)
    def pw(s, b): return s._m("POWER", b)
    def fl(s): return s._m("FLOOR")
    def fr(s): return s._m("FRACT")
    def ab(s): return s._m("ABSOLUTE")
    def cl(s, a, b): return s._m("MAXIMUM", a)._m("MINIMUM", b)
def mat(name): m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); return m, t
def attr(t, n): a = t.nodes.new("ShaderNodeAttribute"); a.attribute_name = n; s = t.nodes.new("ShaderNodeSeparateColor"); t.links.new(a.outputs["Color"], s.inputs[0]); return a, [Nd(t, s.outputs[k]) for k in range(3)]+[Nd(t, a.outputs["Alpha"])]
def comb(t, *v): n = t.nodes.new("ShaderNodeCombineXYZ"); [t.links.new(x.o, n.inputs[i]) if isinstance(x, Nd) else setattr(n.inputs[i], "default_value", x) for i, x in enumerate(v)]; return n.outputs[0]
def rnd(t, *v): n = t.nodes.new("ShaderNodeTexWhiteNoise"); n.noise_dimensions = "3D"; t.links.new(comb(t, *v), n.inputs["Vector"]); return Nd(t, n.outputs["Value"])
def mixc(t, f, a, b):
    n = t.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"; i = [x for x in n.inputs if x.type == "RGBA"]
    t.links.new(f.o, n.inputs[0]) if isinstance(f, Nd) else setattr(n.inputs[0], "default_value", f)
    for s, v in zip(i, (a, b)): t.links.new(v, s) if not isinstance(v, tuple) else setattr(s, "default_value", (*v, 1))
    return [x for x in n.outputs if x.type == "RGBA"][0]
def scale(t, col, k): n = t.nodes.new("ShaderNodeVectorMath"); n.operation = "SCALE"; t.links.new(col, n.inputs[0]); t.links.new(k.o, n.inputs["Scale"]); return n.outputs[0]
def addv(t, a, b): n = t.nodes.new("ShaderNodeVectorMath"); n.operation = "ADD"; t.links.new(a, n.inputs[0]); t.links.new(b, n.inputs[1]); return n.outputs[0]
def geo(t): g = t.nodes.new("ShaderNodeNewGeometry"); s = t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(g.outputs["Position"], s.inputs[0]); n = t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(g.outputs["Normal"], n.inputs[0]); return [Nd(t, o) for o in s.outputs], [Nd(t, o) for o in n.outputs]

M, t = mat("facade"); m.materials.append(M); u = t.nodes.new("ShaderNodeUVMap"); u.uv_map = "uv"; su = t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(u.outputs[0], su.inputs[0]); U, Vv = Nd(t, su.outputs[0]), Nd(t, su.outputs[1])
_, (bid, lit, warm, side) = attr(t, "A"); bn, (_, _, _, glass) = attr(t, "B"); _, (gx, gy, flood, tier) = attr(t, "C"); P, Nn = geo(t)
cx, cy, fx, fy = U.fl(), Vv.fl(), U.fr(), Vv.fr()
win = ((fx-.5).ab()).lt(gx*.5)*((fy-.52).ab()).lt(gy*.5)*side
bay = rnd(t, (cx*.25).fl(), cy, bid+3.7); one = rnd(t, cx, cy, bid); flo = rnd(t, 1.5, cy, bid+9.1)       # offices light up in bays and whole floors, not random pixels
on = (one*.42+bay*.33+flo*.25).lt((lit*.6)+.13); tone = rnd(t, cx, cy, bid+21.0); br = rnd(t, cx, cy, bid+33.0); br = (br*br*br*1.7+.16)*(glass*.1+.9)
room = rnd(t, (U*5.0).fl(), (Vv*7.0).fl(), bid+71.0); desk = fy.lt(room*.34+.24)*.62; ceil = (fy.gt(.66))*((U*2.0).fr().gt(.32))*.75; mul = (((U*2.0).fr()-.5).ab().gt(.455))*glass*-.8+1.0; grad = (fy*.45+.42+ceil-desk*.6).cl(.05, 2)*mul*(room*.35+.8); blind = fy.lt(rnd(t, cx, cy, bid+51.0)*.9+.35)*.72+.28
shop = P[2].lt(7.5)*side*(rnd(t, (U*.4).fl(), 2.0, bid)*1.6+.3)
wc = mixc(t, (tone*.4+warm*.4+.38).cl(0, 1), (.80, .88, 1.0), (1.0, .55, .20)); em = scale(t, wc, win*on*br*grad*blind*(glass*-.32+1.0)*1.45+shop*.6)
nz = t.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .05; nz.inputs["Detail"].default_value = 8; g = t.nodes.new("ShaderNodeNewGeometry"); t.links.new(g.outputs["Position"], nz.inputs["Vector"])
wall = scale(t, bn.outputs["Color"], Nd(t, nz.outputs[0])*.9+.5); pier = ((fx-.5).ab()).lt(gx*.5)*side; deco = rnd(t, bid, 4.0, 4.0).gt(.45); wall = scale(t, wall, pier*(deco*-.30-.38)+1.0)
base = mixc(t, win, wall, (.018, .024, .032))
fl_c = mixc(t, ((P[2]-290.0)*(1/60.0)).cl(0, 1), (1.0, .84, .68), (1.0, .88, .74)); up = ((P[2]-tier)*(-1/15.0)); fg = flood*(up._m("EXPONENT")*1.25+.16); emf = scale(t, scale(t, fl_c, fg*(win*-.93+1.0)), Nd(t, nz.outputs[0])*.8+.55)
b = t.nodes.new("ShaderNodeBsdfPrincipled"); t.links.new(base, b.inputs["Base Color"]); t.links.new((win*-.78+.84).o, b.inputs["Roughness"]); t.links.new((win*glass*.45+win*.1).o, b.inputs["Metallic"]) ; b.inputs["Specular IOR Level"].default_value = .7
street = scale(t, scale(t, wall, (win*-.8+1.0)*side*((P[2]*(-1/17.0))._m("EXPONENT")*1.9+(P[2]*(-1/70.0))._m("EXPONENT")*.16)), rnd(t, bid, 1.0, 2.0)*.7+.65); mv = t.nodes.new("ShaderNodeVectorMath"); mv.operation = "MULTIPLY"; t.links.new(street, mv.inputs[0]); mv.inputs[1].default_value = (1, .60, .28)
t.links.new(addv(t, addv(t, em, emf), mv.outputs[0]), b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1; o = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(b.outputs[0], o.inputs[0]); M.cycles.emission_sampling = "NONE"
L, t = mat("lamp"); lm.materials.append(L); a, (_, _, _, k) = attr(t, "A"); e = t.nodes.new("ShaderNodeEmission"); t.links.new(a.outputs["Color"], e.inputs[0]); t.links.new(k.o, e.inputs[1]); o = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(e.outputs[0], o.inputs[0]); L.cycles.emission_sampling = "NONE"
# ground: wet asphalt on the island, dark land on the far shores, and water that mirrors the sky
def flat(name, pts, z): return mesh(name, [(x, y, z) for x, y in pts], [tuple(range(len(pts)))])
isl_pts = [(x, y) for y, x in WR]+[(x, y) for y, x in EL[::-1]]; gm = flat("island", isl_pts, .3); G, t = mat("ground"); gm.materials.append(G); P, _ = geo(t)
pool = rnd(t, (P[0]*.1).fl(), (P[1]*(1/13.0)).fl(), 1.0)*.35+.75; b = t.nodes.new("ShaderNodeBsdfPrincipled"); b.inputs["Base Color"].default_value = (.02, .022, .026, 1); b.inputs["Roughness"].default_value = .22
t.links.new(scale(t, mixc(t, 0.0, (1, .55, .23), (1, .55, .23)), pool*.13), b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1; o = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(b.outputs[0], o.inputs[0]); G.cycles.emission_sampling = "NONE"
LD, t = mat("land"); b = t.nodes.new("ShaderNodeBsdfPrincipled"); b.inputs["Base Color"].default_value = (.03, .03, .032, 1); b.inputs["Roughness"].default_value = .9; b.inputs["Emission Color"].default_value = (1, .5, .2, 1); b.inputs["Emission Strength"].default_value = .06; o = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(b.outputs[0], o.inputs[0]); LD.cycles.emission_sampling = "NONE"
for n, pts in (("bk", [(x, y) for y, x in BK]+[(-9000, 12000), (-9000, 3000)]), ("nj", [(x, y) for y, x in NJ]+[(9000, 12000), (9000, 3000)]), ("gov", [(-700, 7300), (-330, 7200), (-250, 7650), (-560, 7900)]), ("si", [(-600, 13200), (900, 12800), (2600, 12600), (9000, 13000), (9000, 24000), (-600, 24000)])): flat(n, pts, .3).materials.append(LD)
wm = flat("water", [(-20000, -900), (20000, -900), (20000, 36000), (-20000, 36000)], 0); WT, t = mat("water"); wm.materials.append(WT); b = t.nodes.new("ShaderNodeBsdfPrincipled"); b.inputs["Base Color"].default_value = (.006, .012, .02, 1); b.inputs["Roughness"].default_value = .13; b.inputs["Specular IOR Level"].default_value = .9
g = t.nodes.new("ShaderNodeNewGeometry"); n1 = t.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = .035; n1.inputs["Detail"].default_value = 6; mp = t.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.45, 1, 1); t.links.new(g.outputs["Position"], mp.inputs[0]); t.links.new(mp.outputs[0], n1.inputs["Vector"]); bp = t.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .22; bp.inputs["Distance"].default_value = 2.2; t.links.new(n1.outputs[0], bp.inputs["Height"]); t.links.new(bp.outputs[0], b.inputs["Normal"]); o = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(b.outputs[0], o.inputs[0])

# ---------- dusk sky with thin clouds lit from under (the eye sees it at .8; roofs and walls get a bit more fill) ----------
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); tc = t.nodes.new("ShaderNodeTexCoord"); s = t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(tc.outputs["Generated"], s.inputs[0]); X, Y, Z = [Nd(t, q) for q in s.outputs]
r = t.nodes.new("ShaderNodeValToRGB"); t.links.new(Z.cl(0, 1).o, r.inputs[0]); cr = r.color_ramp; stops = [(0, (.62, .20, .075)), (.03, (.56, .20, .095)), (.075, (.34, .175, .15)), (.14, (.145, .145, .215)), (.24, (.060, .105, .20)), (.40, (.022, .050, .115)), (.65, (.010, .024, .066)), (1, (.006, .014, .045))]
for i, (p, c) in enumerate(stops): e = cr.elements[i] if i < 2 else cr.elements.new(p); e.position = p; e.color = (*c, 1)
d = Z.cl(.02, 1)+.06; n = t.nodes.new("ShaderNodeTexNoise"); n.inputs["Detail"].default_value = 12; n.inputs["Roughness"].default_value = .62; n.inputs["Scale"].default_value = 1.0; n.inputs["Distortion"].default_value = .25
t.links.new(comb(t, X*d.pw(-1.0)*.62, Y*d.pw(-1.0)*.62, 7.9), n.inputs["Vector"]); cf = ((Nd(t, n.outputs[0])-.445)*7.6).cl(0, 1)*((Z*-1.6)+1.0).cl(0, 1)*((Z-.018)*18.0).cl(0, 1)
cc = t.nodes.new("ShaderNodeValToRGB"); t.links.new(Z.cl(0, 1).o, cc.inputs[0]); 
for i, (p, c) in enumerate([(0, (.85, .29, .12)), (.10, (.66, .24, .17)), (.22, (.25, .15, .18)), (.5, (.035, .048, .085))]): e = cc.color_ramp.elements[i] if i < 2 else cc.color_ramp.elements.new(p); e.position = p; e.color = (*c, 1)
bg = t.nodes.new("ShaderNodeBackground"); az = (X*1.75+.5).cl(0, 1); tint = mixc(t, az, (.66, .74, 1.10), (1.34, 1.02, .80)); mv = t.nodes.new("ShaderNodeVectorMath"); mv.operation = "MULTIPLY"; tint = mixc(t, (Z*2.4).cl(0, 1), tint, (.96, 1.0, 1.06)); t.links.new(mixc(t, cf*.9, r.outputs[0], cc.outputs[0]), mv.inputs[0]); t.links.new(tint, mv.inputs[1]); back = (Y*-1.4+.55).cl(0, 1); north = mixc(t, (Z*1.6).cl(0, 1), (.15, .20, .36), (.022, .055, .15)); skyc = mixc(t, back, mv.outputs[0], north)
sa, se = math.radians(11.5), math.radians(.9); dt = (X*(math.sin(sa)*math.cos(se))+Y*(math.cos(sa)*math.cos(se))+Z*math.sin(se)).cl(0, 1); glow = dt.pw(26.0)*.16+dt.pw(200.0)*.55+dt.pw(3000.0)*1.5+dt.pw(60000.0)*9.0
gc = scale(t, mixc(t, 0.0, (1, .50, .17), (1, .50, .17)), glow); t.links.new(addv(t, skyc, gc), bg.inputs[0]); lp = t.nodes.new("ShaderNodeLightPath"); t.links.new((Nd(t, lp.outputs["Is Camera Ray"])*-1.75+2.55).o, bg.inputs[1]); o = t.nodes.new("ShaderNodeOutputWorld"); t.links.new(bg.outputs[0], o.inputs[0])

# last sun, low in the west: only the tops and the west walls catch it
sl = bpy.data.lights.new("sun", "SUN"); so = bpy.data.objects.new("sun", sl); sc.collection.objects.link(so); sl.color = (1, .40, .16); sl.energy = 1.5; sl.angle = math.radians(2.5)
from mathutils import Vector
za, ze = math.radians(48), math.radians(6); so.rotation_euler = Vector((-math.sin(za)*math.cos(ze), -math.cos(za)*math.cos(ze), -math.sin(ze))).to_track_quat("-Z", "Y").to_euler()

# ---------- camera + render ----------
c = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", c); sc.collection.objects.link(co); sc.camera = co; co.location = CAM; co.rotation_euler = (math.radians(90), 0, -YAW); c.clip_end = 40000; c.sensor_fit = "VERTICAL"; c.angle = math.radians(FOV); c.shift_y = SHIFT      # the spire tip sits just under the title
sc.render.engine = "CYCLES"; cy = sc.cycles; cy.device = "CPU"; cy.samples = SPP; cy.use_adaptive_sampling = False; cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.max_bounces = 5; cy.sample_clamp_indirect = 4; cy.pixel_filter_type = "BLACKMAN_HARRIS"
sc.render.resolution_x = W; sc.render.resolution_y = W*16//9; sc.render.resolution_percentage = 100; vl = sc.view_layers[0]; vl.use_pass_z = True; sc.view_settings.view_transform = "Raw"
sc.render.image_settings.media_type = "MULTI_LAYER_IMAGE"; sc.render.image_settings.file_format = "OPEN_EXR_MULTILAYER"; sc.render.image_settings.color_depth = "32"; sc.render.filepath = out
import json; json.dump(dict(cam=CAM[2], fov=FOV, shift=SHIFT), open(out+".json", "w")); bpy.ops.render.render(write_still=True); print("saved", out)

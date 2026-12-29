# OUR OWN NEW YORK: the cover backdrop, built from zero in code (Bekir, Dec 28, 2026: "make it look better ... insanely cool, but realistic, like a real city like New York",
# "Don't make it a real pic. Made by u with inspiration of real pics"). Free: Blender (pip install bpy numpy pillow), no AI credits, no photo inside.
# Usage: python nyc.py OUT.exr [width] [samples]     then: python grade.py OUT.exr cover.jpg
# Scene: Midtown looking south at dusk. Real street grid (80 m blocks, avenues 274 m apart), Empire State size and setbacks, One World Trade far behind.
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
        a = (s.id+k*7.3, s.lit, s.warm, 1); b = (*s.wall, 1.0 if s.kind == "glass" else 0.0); c = (s.gx, s.gy, s.flood, 0)
        quad([(*p, z0), (*q, z0), (*q, z1), (*p, z1)], [(0, z0/s.fh), (uw, z0/s.fh), (uw, z0/s.fh+m), (0, z0/s.fh+m)], a, b, c)
    quad([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (s.id, 0, 0, 0), (*[w*.6 for w in s.wall], 0), (0, 0, s.flood, 0))
def prism(pts0, pts1, z0, z1, s, cap=True):    # tapered tower between two outlines
    n = len(pts0)
    for k in range(n):
        p, q, p2, q2 = pts0[k], pts0[(k+1) % n], pts1[k], pts1[(k+1) % n]; L = max(math.hypot(q[0]-p[0], q[1]-p[1]), math.hypot(q2[0]-p2[0], q2[1]-p2[1])); u = max(1, round(L/s.ww))
        quad([(*p, z0), (*q, z0), (*q2, z1), (*p2, z1)], [(0, z0/s.fh), (u, z0/s.fh), (u, z1/s.fh), (0, z1/s.fh)], (s.id+k*3.1, s.lit, s.warm, 1), (*s.wall, 1.0 if s.kind == "glass" else 0.0), (s.gx, s.gy, s.flood, 0))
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
        z = 0; a, b, c, e = x0, x1, y0, y1; cuts = sorted(R.uniform(.35, .9) for _ in range(R.randint(2, 4)))+[1]
        for k, f in enumerate(cuts):
            box(a, b, c, e, z, h*f, s)
            if near: roofstuff(a, b, c, e, h*f, s, k == len(cuts)-1)
            z = h*f; i = R.uniform(.05, .13); 
            if k == len(cuts)-1: break
            a, b, c, e = a+w*i, b-w*i*R.uniform(.5, 1), c+d*i, e-d*i*R.uniform(.5, 1)
        if h > 150 and R.random() < .55 and y0 > 420: m = ((a+b)/2, (c+e)/2); q = min(b-a, e-c)/2; prism([(m[0]-q, m[1]-q), (m[0]+q, m[1]-q), (m[0]+q, m[1]+q), (m[0]-q, m[1]+q)], ring(*m, .6, 4, -2.356), h, h+q*R.uniform(1.2, 2.4), plain((.07, .17, .14) if R.random() < .6 else tuple(c*.7 for c in s.wall), 0))
        elif not near: roofstuff(a, b, c, e, h, s, False)
    elif h > 90:
        p = R.uniform(10, 26); box(x0, x1, y0, y1, 0, p, s); i = R.uniform(.02, .16); a, b, c, e = x0+w*i, x1-w*i, y0+d*i, y1-d*i; box(a, b, c, e, p, h, s); g = plain((.05, .05, .055)); box(a+2, b-2, c+2, e-2, h, h+R.uniform(4, 9), g)
        if near: roofstuff(a, b, c, e, h, s, True)
        if R.random() < .3: m = ((a+b)/2, (c+e)/2); prism(ring(*m, 1.1, 6), ring(*m, .3, 6), h, h+R.uniform(20, 55), plain((.3, .3, .32))); 
        if h > 170: lamps.append(((a+b)/2, (c+e)/2, h+10, .9, 2))
    else: box(x0, x1, y0, y1, 0, h, s); roofstuff(x0, x1, y0, y1, h, s, near)

CAM = (28, 0, 318); ESB = (46, 905)
AVES = [-1190, -916, -642, -368, -94, 124, 262, 400, 674, 948, 1222]   # avenue centre lines (x); Fifth is at 124? view runs down the one at -94
AW, SW = 30, 18
def hgt(x, y):                                 # how tall Midtown is, block by block
    mid = math.exp(-((x-40)/620)**2)
    if y < 560: base = 62+128*mid
    elif y < 1250: base = 34+52*mid
    elif y < 4300: base = 22+22*mid
    else: base = 30+185*math.exp(-((x-160)/420)**2)*math.exp(-((y-5450)/700)**2)
    return base*math.exp(R.gauss(0, .42))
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
                h = hgt(x+w/2, c)
                if math.hypot(x+w/2-CAM[0], c-CAM[1]) < 330: h = min(h, 175)
                if abs(x+w/2-CAM[0]) < 50 and c < 240: h = min(h, 120)
                if abs(x+w/2-ESB[0]) < 120 and 330 < c < ESB[1]: h = min(h, 150)     # keep the hero clear
                if c > 330 and abs(math.atan2(x+w/2-CAM[0], c)-math.atan2(ESB[0]-CAM[0], ESB[1])) < math.radians(6.2) and c < 3200: h = min(h, 105)     # nothing tall touches the hero's outline
                st = R.getstate(); R.seed(int(x*31)*7919+int(c*17)); tower(x+.3, x+w-.3, c, e, max(12, h), near=c < 620); R.setstate(st)     # each building has its own seed: change one, the rest stay
            x += w
    y += 80

# ---------- hero: Empire State size (381 m roof, 443 m tip), floodlit crown ----------
ex, ey = ESB; es = lambda fl=0: (lambda s: (setattr(s, "id", 5.2), setattr(s, "gx", .5), setattr(s, "gy", .6), s)[-1])(St("stone", .5, (.42, .38, .32), fl, ww=2.35, fh=3.75))
def eb(w, d, z0, z1, fl=0): box(ex-w/2, ex+w/2, ey-d/2, ey+d/2, z0, z1, es(fl))
eb(128, 57, 0, 26); eb(104, 52, 26, 78); eb(88, 48, 78, 98); eb(76, 44, 98, 118)
eb(57, 41, 118, 272); eb(41, 46, 118, 252); eb(50, 37, 272, 304, .5); eb(40, 41, 252, 292, .5); eb(42, 33, 304, 320, 1); eb(34, 36, 292, 320, 1)
g = plain((.5, .48, .44), .8); box(ex-13, ex+13, ey-13, ey+13, 320, 332, g); prism(ring(ex, ey, 9.5, 16), ring(ex, ey, 7.4, 16), 332, 366, plain((.55, .55, .55), .95)); prism(ring(ex, ey, 7.9, 16), ring(ex, ey, 5.5, 16), 366, 374, plain((.6, .6, .6), 1.2)); prism(ring(ex, ey, 5.5, 16), ring(ex, ey, 2, 16), 374, 382, plain((.6, .6, .6), 1.0)); prism(ring(ex, ey, 1.5, 8), ring(ex, ey, .35, 8), 382, 443, plain((.6, .6, .6), .6)); lamps.append((ex, ey, 444, 1.1, 2))
# One World Trade: square base twisting to a turned square roof, then the spire
ox, oy = 415, 5300; q = 31.5; gs = St("glass", .62, (.04, .06, .08), ww=3, fh=4.1); sq = [(ox-q, oy-q), (ox, oy-q), (ox+q, oy-q), (ox+q, oy), (ox+q, oy+q), (ox, oy+q), (ox-q, oy+q), (ox-q, oy)]; r2 = q; tp = [((a+c)/2, (b+e)/2) for (a, b), (c, e) in zip(sq, sq[1:]+sq[:1])]
box(ox-q, ox+q, oy-q, oy+q, 0, 57, gs); prism(sq, [(ox, oy-q)]*1+[(ox, oy-q)]+[(ox+q, oy)]*2+[(ox, oy+q)]*2+[(ox-q, oy)]*2, 57, 417, gs); prism(ring(ox, oy, 3.4, 8), ring(ox, oy, .8, 8), 417, 541, plain((.7, .8, .95), 1.3)); lamps.append((ox, oy, 543, 3, 1))
for (x, yy, w, h, k) in [(-150, 640, 40, 236, "glass"), (232, 470, 36, 262, "glass"), (318, 760, 30, 300, "glass"), (-268, 980, 46, 214, "stone"), (208, 1330, 28, 226, "glass"), (-190, 1720, 34, 205, "glass")]:   # a few named-size neighbours for a real skyline line
    tower(x-w/2, x+w/2, yy-w/2, yy+w/2, h, True, St(k, R.uniform(.45, .7)))

# ---------- streets: cars, lamps ----------
def cars(x, y0, y1, step, toward):
    y = y0
    while y < y1:
        y += R.expovariate(1/step)
        for s in (-.75, .75): lamps.append((x+s, y, .8, .34, 3 if toward else 4))
for ax in AVES:
    if abs(ax) > 1000: continue
    one = R.random() < .5
    for k in range(5): cars(ax-9.5+k*4.6, 60, 5200, 13 if abs(ax) < 420 else 26, one if abs(ax+94) > 1 else k < 3)
    y = 40
    while y < 3600:
        for s in (-12.5, 12.5): lamps.append((ax+s, y+R.uniform(-2, 2), 9.2, .55, 0 if R.random() < .75 else 1))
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
_, (bid, lit, warm, side) = attr(t, "A"); bn, (_, _, _, glass) = attr(t, "B"); _, (gx, gy, flood, _) = attr(t, "C"); P, Nn = geo(t)
cx, cy, fx, fy = U.fl(), Vv.fl(), U.fr(), Vv.fr()
win = ((fx-.5).ab()).lt(gx*.5)*((fy-.52).ab()).lt(gy*.5)*side
bay = rnd(t, (cx*.25).fl(), cy, bid+3.7); one = rnd(t, cx, cy, bid); flo = rnd(t, 1.5, cy, bid+9.1)       # offices light up in bays and whole floors, not random pixels
on = (one*.42+bay*.33+flo*.25).lt((lit*.6)+.13); tone = rnd(t, cx, cy, bid+21.0); br = rnd(t, cx, cy, bid+33.0); br = (br*br*br*1.7+.16)*(glass*.1+.9)
room = rnd(t, (U*5.0).fl(), (Vv*7.0).fl(), bid+71.0); desk = fy.lt(room*.34+.24)*.62; ceil = (fy.gt(.66))*((U*2.0).fr().gt(.32))*.75; mul = (((U*2.0).fr()-.5).ab().gt(.455))*glass*-.8+1.0; grad = (fy*.45+.42+ceil-desk*.6).cl(.05, 2)*mul*(room*.35+.8); blind = fy.lt(rnd(t, cx, cy, bid+51.0)*.9+.35)*.72+.28
shop = P[2].lt(7.5)*side*(rnd(t, (U*.4).fl(), 2.0, bid)*1.6+.3)
wc = mixc(t, (tone*.4+warm*.4+.38).cl(0, 1), (.80, .88, 1.0), (1.0, .55, .20)); em = scale(t, wc, win*on*br*grad*blind*(glass*-.32+1.0)*1.45+shop*.6)
nz = t.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .05; nz.inputs["Detail"].default_value = 8; g = t.nodes.new("ShaderNodeNewGeometry"); t.links.new(g.outputs["Position"], nz.inputs["Vector"])
wall = scale(t, bn.outputs["Color"], Nd(t, nz.outputs[0])*.9+.5); pier = ((fx-.5).ab()).lt(gx*.5)*side; wall = scale(t, wall, pier*-.38+1.0)
base = mixc(t, win, wall, (.018, .024, .032))
fl_c = mixc(t, (P[2]-300.0)*(1/60.0), (1.0, .70, .36), (.045, .80, .20)); fg = flood*((fy*-.5)+1.05); emf = scale(t, scale(t, fl_c, fg*(win*-.75+1.0)), Nd(t, nz.outputs[0])*.8+.55)
b = t.nodes.new("ShaderNodeBsdfPrincipled"); t.links.new(base, b.inputs["Base Color"]); t.links.new((win*-.78+.84).o, b.inputs["Roughness"]); t.links.new((win*glass*.45+win*.1).o, b.inputs["Metallic"]) ; b.inputs["Specular IOR Level"].default_value = .7
t.links.new(addv(t, em, emf), b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1; o = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(b.outputs[0], o.inputs[0]); M.cycles.emission_sampling = "NONE"
L, t = mat("lamp"); lm.materials.append(L); a, (_, _, _, k) = attr(t, "A"); e = t.nodes.new("ShaderNodeEmission"); t.links.new(a.outputs["Color"], e.inputs[0]); t.links.new(k.o, e.inputs[1]); o = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(e.outputs[0], o.inputs[0]); L.cycles.emission_sampling = "NONE"
# ground: wet asphalt with pools of street light on the avenues; past the island, dark river with far lights
gm = mesh("ground", [(-9000, -600, 0), (9000, -600, 0), (9000, 24000, 0), (-9000, 24000, 0)], [(0, 1, 2, 3)]); G, t = mat("ground"); gm.materials.append(G); P, _ = geo(t)
isl = (P[0].ab()).lt(1240.0)*P[1].lt(6500.0); sp = rnd(t, (P[0]*(1/26.0)).fl(), (P[1]*(1/60.0)).fl(), 3.0); far = (isl.rsub(1.0))*(sp.gt(.9))*(((P[0].ab()).gt(2100.0)+P[1].gt(9500.0)).cl(0, 1))*P[1].lt(15000.0)
pool = (rnd(t, (P[0]*.1).fl(), (P[1]*(1/13.0)).fl(), 1.0)*.35+.75)*isl; b = t.nodes.new("ShaderNodeBsdfPrincipled"); b.inputs["Base Color"].default_value = (.02, .022, .026, 1); b.inputs["Roughness"].default_value = .22
t.links.new(addv(t, scale(t, mixc(t, 0.0, (1, .55, .23), (1, .55, .23)), pool*.42), scale(t, mixc(t, sp.gt(.97), (1, .62, .3), (.8, .9, 1)), far*2.2)), b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1; o = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(b.outputs[0], o.inputs[0]); G.cycles.emission_sampling = "NONE"

# ---------- dusk sky with thin clouds lit from under (the eye sees it at .8; roofs and walls get a bit more fill) ----------
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); tc = t.nodes.new("ShaderNodeTexCoord"); s = t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(tc.outputs["Generated"], s.inputs[0]); X, Y, Z = [Nd(t, q) for q in s.outputs]
r = t.nodes.new("ShaderNodeValToRGB"); t.links.new(Z.cl(0, 1).o, r.inputs[0]); cr = r.color_ramp; stops = [(0, (.62, .20, .075)), (.03, (.56, .20, .095)), (.075, (.34, .175, .15)), (.14, (.145, .145, .215)), (.24, (.060, .105, .20)), (.40, (.022, .050, .115)), (.65, (.010, .024, .066)), (1, (.006, .014, .045))]
for i, (p, c) in enumerate(stops): e = cr.elements[i] if i < 2 else cr.elements.new(p); e.position = p; e.color = (*c, 1)
d = Z.cl(.02, 1)+.06; n = t.nodes.new("ShaderNodeTexNoise"); n.inputs["Detail"].default_value = 9; n.inputs["Roughness"].default_value = .58; n.inputs["Scale"].default_value = 1.0; n.inputs["Distortion"].default_value = .25
t.links.new(comb(t, X*d.pw(-1.0)*.62, Y*d.pw(-1.0)*.62, 7.9), n.inputs["Vector"]); cf = ((Nd(t, n.outputs[0])-.46)*5.4).cl(0, 1)*((Z*-1.7)+1.0).cl(0, 1)
cc = t.nodes.new("ShaderNodeValToRGB"); t.links.new(Z.cl(0, 1).o, cc.inputs[0]); 
for i, (p, c) in enumerate([(0, (.85, .29, .12)), (.10, (.66, .24, .17)), (.22, (.25, .15, .18)), (.5, (.035, .048, .085))]): e = cc.color_ramp.elements[i] if i < 2 else cc.color_ramp.elements.new(p); e.position = p; e.color = (*c, 1)
bg = t.nodes.new("ShaderNodeBackground"); t.links.new(mixc(t, cf*.8, r.outputs[0], cc.outputs[0]), bg.inputs[0]); lp = t.nodes.new("ShaderNodeLightPath"); t.links.new((Nd(t, lp.outputs["Is Camera Ray"])*-1.1+1.9).o, bg.inputs[1]); o = t.nodes.new("ShaderNodeOutputWorld"); t.links.new(bg.outputs[0], o.inputs[0])

# ---------- camera + render ----------
c = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", c); sc.collection.objects.link(co); sc.camera = co; co.location = CAM; co.rotation_euler = (math.radians(90), 0, math.radians(-1.0)); c.clip_end = 40000; c.sensor_fit = "VERTICAL"; c.angle = math.radians(56); c.shift_y = -.03
sc.render.engine = "CYCLES"; cy = sc.cycles; cy.device = "CPU"; cy.samples = SPP; cy.use_adaptive_sampling = False; cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.max_bounces = 5; cy.sample_clamp_indirect = 4; cy.pixel_filter_type = "BLACKMAN_HARRIS"
sc.render.resolution_x = W; sc.render.resolution_y = W*16//9; sc.render.resolution_percentage = 100; vl = sc.view_layers[0]; vl.use_pass_z = True; sc.view_settings.view_transform = "Raw"
sc.render.image_settings.media_type = "MULTI_LAYER_IMAGE"; sc.render.image_settings.file_format = "OPEN_EXR_MULTILAYER"; sc.render.image_settings.color_depth = "32"; sc.render.filepath = out
bpy.ops.render.render(write_still=True); print("saved", out)

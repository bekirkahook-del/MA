# Darkroom for nyc.py: haze by distance, light glow, film curve, grain. Usage: python grade.py OUT.exr cover.jpg [final height, default 1920]
import sys, numpy as np, OpenEXR
from scipy.ndimage import gaussian_filter
from PIL import Image
f = OpenEXR.File(sys.argv[1]); ch = {}
for part in f.parts:
    for k, c in part.channels.items(): ch[k] = np.asarray(c.pixels, dtype=np.float32)
pick = lambda e: next(v for k, v in ch.items() if k.endswith(e))
rgb = next((v for k, v in ch.items() if "Combined" in k and v.ndim == 3), None)
rgb = rgb[..., :3].copy() if rgb is not None else np.stack([pick("Combined."+c) for c in "RGB"], -1)
z = next(v for k, v in ch.items() if "Depth" in k); z = z if z.ndim == 2 else z[..., 0]
H, W = z.shape; yy = np.linspace(0, 1, H)[:, None]; xx = np.linspace(-1, 1, W)[None]
sky = z > 39000; d = np.where(sky, 0, z)
# far air melts into the real sky colour at the horizon
hor = int(np.where(sky.mean(1) > .5)[0].max()); band = rgb[max(0, hor-int(H*.012)):hor+1]; bm = sky[max(0, hor-int(H*.012)):hor+1]
hz = 1-np.exp(-(np.maximum(d-200, 0)/4300.)**1.2)                                         # city air
warm = band[bm].mean(0); cool = np.array([.055, .075, .125])*.8; k = np.clip((d-1500)/11000., 0, 1)[..., None]**.6; air = cool*(1-k)+warm*k
img = rgb*(1-hz[..., None])+air*hz[..., None]
s = H/1920; hot = np.minimum(np.maximum(img-.75, 0), 14)                            # glow around bright lights, like a real lens
glow = sum(w*np.stack([gaussian_filter(hot[..., c], r*s) for c in range(3)], -1) for r, w in ((2.2, .30), (7, .16), (22, .09), (70, .05)))
img = np.maximum(img+glow, 0)*1.55
a, b, c, dd, e = 2.51, .03, 2.43, .59, .14; img = np.clip(img*(a*img+b)/(img*(c*img+dd)+e), 0, 1)       # film curve
img = np.power(img, 1/2.2); l = img.mean(-1, keepdims=True); img = np.clip(l+(img-l)*1.12, 0, 1)
img *= 1-.22*np.clip((xx**2*.6+((yy-.6)*1.6)**2), 0, 1)[..., None]                # edges fall off
g = np.random.default_rng(3).normal(0, 1, (H, W)); img = np.clip(img+.007*gaussian_filter(g, .6)[..., None]*1.6, 0, 1)
o = Image.fromarray((img*255+.5).astype(np.uint8)); fh = int(sys.argv[3]) if len(sys.argv) > 3 else 1920
if H != fh: o = o.resize((round(W*fh/H), fh), Image.LANCZOS)
o.save(sys.argv[2], quality=95, subsampling=0); print(sys.argv[2], o.size)

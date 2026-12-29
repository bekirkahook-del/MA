# Darkroom for nyc.py: haze by distance, light glow, film curve, grain. Usage: python grade.py OUT.exr cover.jpg [final height, default 1920]
import sys, numpy as np, OpenEXR
from scipy.ndimage import gaussian_filter, gaussian_filter1d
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
import json; J = json.load(open(sys.argv[1]+".json")); hor = int((.5+J["shift"])*H);     # the true horizon row
band = rgb[max(0, hor-int(H*.012)):hor+1]; bm = sky[max(0, hor-int(H*.012)):hor+1]
# street light caught in the low air between the towers
slope = (.5-yy+J["shift"])*2*np.tan(np.radians(J["fov"]/2)); zw = np.maximum(J["cam"]+slope*d, 0); fh_ = 38.; dz = np.where(np.abs(J["cam"]-zw) < 1, 1, J["cam"]-zw)
thick = d*fh_/dz*(np.exp(-zw/fh_)-np.exp(-J["cam"]/fh_)); low = np.where(sky, 0, 1-np.exp(-np.clip(thick, 0, None)/2600.))[..., None]; rgb = rgb*(1-low*.5)+np.array([.44, .26, .17])*low*.5
hz = 1-np.exp(-(np.maximum(d-300, 0)/5600.)**1.25)                                         # city air
num = gaussian_filter1d((band*bm[..., None]).sum(0), W*.05, axis=0, mode="nearest"); den = gaussian_filter1d(bm.sum(0).astype(np.float32), W*.05, mode="nearest"); warm = (num/np.maximum(den, .01)[:, None])[None];     # column by column: the west is warmer than the east
cool = np.array([.060, .080, .150])*.9; k = np.clip((d-1800)/10000., 0, 1)[..., None]**.8; air = cool*(1-k)+warm*k
img = rgb*(1-hz[..., None])+air*hz[..., None]
soft = np.stack([gaussian_filter1d(img[..., c], H*.006, axis=0) for c in range(3)], -1); w = np.clip(1-np.abs(np.arange(H)-hor)/(H*.013), 0, 1)[:, None]*(sky | (d > 14000)); img = img*(1-w[..., None])+soft*w[..., None]     # no hard line where water meets sky
s = H/1920; hot = np.minimum(np.maximum(img-.75, 0), 14)                            # glow around bright lights, like a real lens
glow = sum(w*np.stack([gaussian_filter(hot[..., c], r*s) for c in range(3)], -1) for r, w in ((2.2, .30), (7, .16), (22, .09), (70, .05)))
img = np.maximum(img+glow, 0)*1.55
a, b, c, dd, e = 2.51, .03, 2.43, .59, .14; img = np.clip(img*(a*img+b)/(img*(c*img+dd)+e), 0, 1)       # film curve
img = np.power(img, 1/2.2); l = img.mean(-1, keepdims=True); img = np.clip(l+(img-l)*1.12, 0, 1)
img *= 1-.22*np.clip((xx**2*.6+((yy-.6)*1.6)**2), 0, 1)[..., None]                # edges fall off
g = np.random.default_rng(3).normal(0, 1, (H, W)); img = np.clip(img+.007*gaussian_filter(g, .6)[..., None]*1.6, 0, 1)
o = Image.fromarray((img*255+.5).astype(np.uint8)); fh = int(sys.argv[3]) if len(sys.argv) > 3 else 1920
if H != fh: o = o.resize((round(W*fh/H), fh), Image.LANCZOS)
from PIL import ImageFilter
o = o.filter(ImageFilter.UnsharpMask(radius=1.1, percent=55, threshold=2))
o.save(sys.argv[2], quality=95, subsampling=0); print(sys.argv[2], o.size)

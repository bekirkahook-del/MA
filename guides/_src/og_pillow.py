#!/usr/bin/env python3
"""Pillow fallback for og.js (same 1200x630 look) for machines without Playwright.
Usage: python guides/_src/og_pillow.py slug [slug ...]   (writes img/og/<slug>.jpg from the guide's <h1>)
"""
import html, pathlib, re, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
FONTS = pathlib.Path("C:/Windows/Fonts") if pathlib.Path("C:/Windows/Fonts").exists() else pathlib.Path("/usr/share/fonts/truetype/msttcorefonts")
BOLD, BLACK, REG = FONTS / "arialbd.ttf", FONTS / "ariblk.ttf", FONTS / "arial.ttf"


def wrap(draw, text, font, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + [cur]


def make(slug):
    s = (ROOT / "guides" / slug / "index.html").read_text(encoding="utf-8")
    title = html.unescape(re.sub(r"<[^>]+>", "", re.search(r"<h1>(.*?)</h1>", s, re.S).group(1)))
    W, H = 1200, 630
    base = Image.new("RGB", (W, H), "#13203B")
    for box, color, alpha in (((W - 400, -120, W + 400, 400), "#2448D8", 89), ((820 - 190 + 190, H - 200 - 190 + 190, 820 + 380, H + 180), "#A97A1E", 64)):
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(layer).ellipse(box, fill=Image.new("RGB", (1, 1), color).getpixel((0, 0)) + (alpha,))
        base = Image.alpha_composite(base.convert("RGBA"), layer)
    d = ImageDraw.Draw(base)
    brand = ImageFont.truetype(str(BLACK), 44)
    d.text((72, 64), "M", font=brand, fill="#FFFFFF")
    x = 72 + d.textlength("M", font=brand)
    d.text((x, 64), "&", font=brand, fill="#6E8BFF")
    d.text((x + d.textlength("&", font=brand), 64), "A Prep", font=brand, fill="#FFFFFF")
    d.text((72, 190), "F R E E   G U I D E", font=ImageFont.truetype(str(BOLD), 22), fill="#E0B85A")
    size = 60 if len(title) > 70 else 70 if len(title) > 45 else 82
    f = ImageFont.truetype(str(BOLD), size)
    y = 190 + 22 + 22
    for line in wrap(d, title, f, W - 72 - 140):
        d.text((72, y), line, font=f, fill="#FFFFFF")
        y += int(size * 1.1)
    d.text((72, H - 56 - 26), "mnaprep.com/guides", font=ImageFont.truetype(str(REG), 26), fill="#C9D3EA")
    base.convert("RGB").save(ROOT / "img" / "og" / f"{slug}.jpg", quality=82)


if __name__ == "__main__":
    for a in sys.argv[1:]:
        make(a)
    print(f"{len(sys.argv) - 1} og images")

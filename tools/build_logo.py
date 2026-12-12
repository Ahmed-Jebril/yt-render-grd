"""Rebuilds assets/brand/GamesReviewDone_profile.png (the GRD logo used top-right in every Short).
Same drawing as the project's claude/toolkit/pfp.py, but with the bundled fonts. WORKSPACE-ONLY: the runner uses the PNG.
Usage: python3 tools/build_logo.py
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANTON = os.path.join(ROOT, "assets/fonts/Anton-Regular.ttf")
INTER = os.path.join(ROOT, "assets/fonts/Inter-Black.otf")
S = 1600
PINK = (255, 60, 172); CYAN = (40, 230, 255); YEL = (255, 225, 80)
yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
r = np.sqrt((xx - S / 2) ** 2 + (yy - S / 2) ** 2) / (S / 2)
top = np.array([70, 15, 110]); bot = np.array([12, 3, 30])
t = np.clip(r, 0, 1)[..., None]
img = Image.fromarray((top * (1 - t) + bot * t).astype(np.uint8)).convert("RGBA")


def glowdraw(fn, color, blur=28, times=2):
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0)); fn(ImageDraw.Draw(lay), color)
    g = lay.filter(ImageFilter.GaussianBlur(blur))
    for _ in range(times): img.alpha_composite(g)
    img.alpha_composite(lay)


glowdraw(lambda d, c: d.ellipse([110, 110, S - 110, S - 110], outline=c + (255,), width=26), PINK, 30)
cx, cy = S // 2, 640


def body(d, c, fill=None, w=30):
    d.rounded_rectangle([cx - 470, cy - 200, cx + 470, cy + 170], radius=170, fill=fill, outline=c + (255,), width=w)
    d.ellipse([cx - 500, cy - 60, cx - 200, cy + 330], fill=fill, outline=c + (255,), width=w)
    d.ellipse([cx + 200, cy - 60, cx + 500, cy + 330], fill=fill, outline=c + (255,), width=w)


lay = Image.new("RGBA", (S, S), (0, 0, 0, 0)); body(ImageDraw.Draw(lay), CYAN, fill=(25, 8, 50, 255), w=0)
outline = lay.getchannel("A").filter(ImageFilter.MaxFilter(31))
ol = Image.new("RGBA", (S, S), CYAN + (255,)); ol.putalpha(outline)
gl = ol.filter(ImageFilter.GaussianBlur(30))
img.alpha_composite(gl); img.alpha_composite(gl); img.alpha_composite(ol); img.alpha_composite(lay)


def dpad(d, c):
    x, y = cx - 270, cy - 10; a, b = 48, 140
    d.rounded_rectangle([x - a, y - b, x + a, y + b], radius=18, fill=c + (255,))
    d.rounded_rectangle([x - b, y - a, x + b, y + a], radius=18, fill=c + (255,))


glowdraw(dpad, PINK, 18)


def check(d, c):
    pts = [(cx + 120, cy - 10), (cx + 225, cy + 100), (cx + 420, cy - 150)]
    d.line(pts, fill=c + (255,), width=80, joint="curve")
    for p in pts: d.ellipse([p[0] - 40, p[1] - 40, p[0] + 40, p[1] + 40], fill=c + (255,))


glowdraw(check, YEL, 22)
f = ImageFont.truetype(ANTON, 330)


def txt(d, c):
    w = d.textlength("GRD", font=f); d.text((S / 2 - w / 2, 895), "GRD", font=f, fill=c + (255,))


glowdraw(txt, PINK, 26)
lay = Image.new("RGBA", (S, S), (0, 0, 0, 0)); txt(ImageDraw.Draw(lay), (255, 255, 255)); img.alpha_composite(lay)
f2 = ImageFont.truetype(INTER, 50); s = "GAMES REVIEW DONE"; tr = 10
ws = [f2.getlength(ch) for ch in s]; tw = sum(ws) + tr * (len(s) - 1)


def tag(d, c):
    x = S / 2 - tw / 2
    for ch, wc in zip(s, ws): d.text((x, 1280), ch, font=f2, fill=c + (255,)); x += wc + tr


glowdraw(tag, CYAN, 10, 1)
lay = Image.new("RGBA", (S, S), (0, 0, 0, 0)); tag(ImageDraw.Draw(lay), (255, 255, 255)); img.alpha_composite(lay)
out = os.path.join(ROOT, "assets/brand/GamesReviewDone_profile.png")
img.convert("RGB").resize((800, 800), Image.LANCZOS).save(out)
print("wrote", out)

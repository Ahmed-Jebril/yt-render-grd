"""GRD drawing helpers shared by every skin.
Ported 1:1 from the creative-side toolkit (claude/toolkit/render.py, day3.py, day4.py, kit6.py, day9.py) so a skin
ported here draws exactly what the original dayN.py drew. Only the font paths changed (bundled in assets/fonts).
Needs: Pillow, numpy.
"""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(ROOT, "assets", "fonts")
ANTON = os.path.join(FONTS, "Anton-Regular.ttf")
INTER_BL = os.path.join(FONTS, "Inter-Black.otf")
INTER_B = os.path.join(FONTS, "Inter-Bold.otf")
EMOJI = os.path.join(FONTS, "NotoColorEmoji.ttf")
LOGO_PNG = os.path.join(ROOT, "assets", "brand", "GamesReviewDone_profile.png")

SW, SH, FPS = 1080, 1920, 30
WHITE = (255, 255, 255); PINK = (255, 60, 172); CYAN = (40, 230, 255); INK = (20, 20, 30)


# ---------------- timing ----------------
def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def fade(t, dur, a_in=0.0, d_in=0.5, d_out=0.45):
    fi = ease((t - a_in) / d_in)
    fo = 1 - ease((t - (dur - d_out)) / d_out)
    return max(0, min(fi, fo))


def seq(t, intro, step, n):
    """-> ('intro', None, t) | ('q', i, local t) | ('out', None, local t)"""
    if t < intro:
        return "intro", None, t
    if t < intro + step * n:
        i = int((t - intro) // step)
        return "q", i, (t - intro) - i * step
    return "out", None, t - intro - step * n


def qphase(lt, t0, t1):
    return min(1, max(0, (lt - t0) / (t1 - t0)))


# ---------------- text ----------------
_fcache = {}
def font(p, s):
    k = (p, s)
    if k not in _fcache:
        _fcache[k] = ImageFont.truetype(p, s)
    return _fcache[k]


_cache = {}
def text_el(txt, fpath, size, color=WHITE, glow=PINK, glow_r=18, stroke=0, track=0, shadow=True):
    key = (txt, fpath, size, color, glow, glow_r, stroke, track, shadow)
    if key in _cache:
        return _cache[key]
    f = font(fpath, size)
    if track:
        widths = [f.getlength(c) for c in txt]
        tw = int(sum(widths) + track * (len(txt) - 1))
    else:
        tw = int(f.getlength(txt))
    asc, desc = f.getmetrics()
    th = asc + desc
    pad = glow_r * 3 + 10
    lay = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)

    def draw(dd, fill):
        if track:
            x = pad
            for c, wdt in zip(txt, widths):
                dd.text((x, pad), c, font=f, fill=fill)
                x += wdt + track
        else:
            dd.text((pad, pad), txt, font=f, fill=fill)
    if glow:
        g = Image.new("RGBA", lay.size, (0, 0, 0, 0) if shadow else glow + (0,))   # tinted base keeps light glows clean
        draw(ImageDraw.Draw(g), glow + (255,))
        g = g.filter(ImageFilter.GaussianBlur(glow_r))
        lay.alpha_composite(g)
        lay.alpha_composite(g)
    if shadow:          # skins on light backgrounds pass shadow=False (SHADOW in _quiz4)
        sh = Image.new("RGBA", lay.size, (0, 0, 0, 0))
        draw(ImageDraw.Draw(sh), (0, 0, 0, 160))
        sh = sh.filter(ImageFilter.GaussianBlur(6))
        lay.alpha_composite(sh, (0, 4))
    draw(d, color + (255,))
    _cache[key] = (lay, pad)
    return lay, pad


def putv(img, el, cx, cy, alpha=1.0, scale=1.0):
    lay, pad = el
    if alpha <= 0.001:
        return
    if scale != 1.0:
        lay = lay.resize((max(1, int(lay.width * scale)), max(1, int(lay.height * scale))), Image.BILINEAR)
    if alpha < 0.999:
        lay = lay.copy(); lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha)))
    tmp = Image.new("RGBA", img.size, (0, 0, 0, 0))
    tmp.paste(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)), lay)
    img.alpha_composite(tmp)


def fit(txt, fp, size, maxw, **kw):
    while size > 20 and font(fp, size).getlength(txt) > maxw:
        size -= 2
    return text_el(txt, fp, size, **kw)


def mfit(img, txt, cx, cy, a, size, maxw, lh=1.2, fp=INTER_BL, **kw):
    ls = txt.split("\n"); s = size
    for l in ls:
        while s > 20 and font(fp, s).getlength(l) > maxw:
            s -= 2
    for i, l in enumerate(ls):
        putv(img, text_el(l, fp, s, **kw), cx, cy + (i - (len(ls) - 1) / 2) * s * lh, a)


_ecache = {}
def emoji_img(ch, size):
    k = (ch, size)
    if k not in _ecache:
        im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((10, 10), ch, font=font(EMOJI, 109), embedded_color=True)
        _ecache[k] = im.crop(im.getbbox()).resize((size, size), Image.LANCZOS)
    return _ecache[k]


def paste_c(img, im, cx, cy, alpha=1.0, scale=1.0):
    if alpha <= 0:
        return
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    if alpha < 0.999:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    tmp = Image.new("RGBA", img.size, (0, 0, 0, 0))
    tmp.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), im)
    img.alpha_composite(tmp)


# ---------------- shapes ----------------
def layer():
    lay = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    return lay, ImageDraw.Draw(lay)


def card(img, box, fill, alpha=1.0, outline=INK, w=8, r=40, shadow=True):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if shadow:
        d.rounded_rectangle([box[0] + 14, box[1] + 14, box[2] + 14, box[3] + 14], radius=r, fill=INK + (int(255 * alpha),))
    d.rounded_rectangle(box, radius=r, fill=fill + (int(255 * alpha),), outline=outline + (int(255 * alpha),), width=w)
    img.alpha_composite(lay)


def radial(c0, c1, cy=0.45, k=1.3):
    yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
    r = np.sqrt(((xx - SW / 2) / SW) ** 2 + ((yy - SH * cy) / SH) ** 2)
    t = np.clip(r * k, 0, 1)[..., None]
    return np.array(c0, np.float32) * (1 - t) + np.array(c1, np.float32) * t


def toimg(a):
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA")


def blackout(img, t, total, d=0.4):
    if t > total - d:
        img.alpha_composite(Image.new("RGBA", img.size, (0, 0, 0, int(255 * min(1, (t - (total - d)) / d)))))


# ---------------- brand (constant on every GRD video) ----------------
_logo = None
def brand(img):
    global _logo
    if _logo is None:
        lg = Image.open(LOGO_PNG).convert("RGBA").resize((120, 120), Image.LANCZOS)
        m = Image.new("L", (120, 120), 0); ImageDraw.Draw(m).ellipse([0, 0, 119, 119], fill=255); lg.putalpha(m)
        _logo = lg
    img.alpha_composite(_logo, (SW - 160, 110))


# ---------------- subtitles (new for the runner toolkit) ----------------
def subtitle(img, text, lt, dur, accent, y=1560, fill=(18, 18, 26)):
    """Bold pill above the Shorts UI zone. Anton white text, dark pill with the skin's accent outline.
    lt = time since this chunk appeared, dur = chunk length."""
    a = fade(lt, dur, 0.0, 0.08, 0.1)
    if a <= 0:
        return
    pop = 1.0 + 0.10 * (1 - ease(lt / 0.15))
    size = 66
    while size > 34 and font(ANTON, size).getlength(text) > 860:
        size -= 2
    tw = font(ANTON, size).getlength(text)
    w = (tw + 80) * pop; h = (size * 1.5) * pop
    lay, d = layer(); al = int(255 * a)
    d.rounded_rectangle([SW / 2 - w / 2 + 8, y - h / 2 + 10, SW / 2 + w / 2 + 8, y + h / 2 + 10], radius=int(h / 2), fill=(0, 0, 0, int(110 * a)))
    d.rounded_rectangle([SW / 2 - w / 2, y - h / 2, SW / 2 + w / 2, y + h / 2], radius=int(h / 2), fill=fill + (int(235 * a),),
                        outline=accent + (al,), width=6)
    img.alpha_composite(lay)
    putv(img, text_el(text, ANTON, size, color=WHITE, glow=None), SW / 2, y, a, pop)

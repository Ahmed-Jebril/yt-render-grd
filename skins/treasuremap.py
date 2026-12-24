"""Skin "treasuremap": pirate map quiz (first used: Thu 7 Jan 2027, Fortnite quiz).
Parchment chart on a wooden table with an original island, compass and sea; answers on 4 torn paper notes held by wax seals;
a dotted trail walks to the red X = timer; the right note gets a gold stamp + TREASURE FOUND! Music: shanty. Content: skins/_quiz4.py."""
from core import *
from skins._quiz4 import Quiz4, validate  # noqa: F401
NAME = "treasuremap"; MUSIC = "shanty"; ACCENT = (200, 60, 40); SUB_Y = 1590
INKB = (70, 40, 20); _BG = None


def _bg():
    global _BG
    if _BG is None:
        img = Image.new("RGBA", (SW, SH), (92, 56, 34, 255)); d = ImageDraw.Draw(img)
        for x in range(0, SW, 180): d.rectangle([x, 0, x + 174, SH], fill=(104, 64, 38, 255))
        par = toimg(radial((246, 224, 172), (206, 168, 108), 0.5, 1.1)); m = Image.new("L", (SW, SH), 0); r = np.random.default_rng(5)
        pts = [(28 + r.uniform(-8, 8), y) for y in range(60, 1860, 40)] + [(x, 1860 + r.uniform(-8, 8)) for x in range(28, 1052, 40)] + [(1052 + r.uniform(-8, 8), y) for y in range(1860, 60, -40)] + [(x, 60 + r.uniform(-8, 8)) for x in range(1052, 28, -40)]
        ImageDraw.Draw(m).polygon(pts, fill=255); img.paste(par, (0, 0), m); d = ImageDraw.Draw(img)
        for k in range(26):
            x, y = r.uniform(80, 960), r.uniform(100, 1800); d.arc([x, y, x + 40, y + 24], 200, 340, fill=(170, 130, 80, 255), width=4); d.arc([x + 36, y, x + 76, y + 24], 200, 340, fill=(170, 130, 80, 255), width=4)
        d.ellipse([110, 1660, 230, 1780], outline=INKB + (255,), width=6)
        for a in range(8):
            an = a * math.pi / 4; q = 78 if a % 2 == 0 else 44; d.polygon([(170 + q * math.cos(an), 1720 + q * math.sin(an)), (170 + 12 * math.cos(an + 1.57), 1720 + 12 * math.sin(an + 1.57)), (170 - 12 * math.cos(an + 1.57), 1720 - 12 * math.sin(an + 1.57))], fill=((190, 50, 40) if a % 2 == 0 else INKB) + (255,))
        _BG = img
    return _BG


class Skin(Quiz4):
    SHADOW = False; C1 = INKB; C2 = (190, 45, 35); GLOW = (250, 230, 180); TXT = INKB; WHY_Y = 1510
    BOXES = [[80, 800, 525, 1090], [555, 830, 1000, 1120], [80, 1130, 525, 1420], [555, 1160, 1000, 1450]]

    def bg(self, t): return _bg().copy()

    def option(self, img, k, b, txt, a, state, rp, t):
        im = Image.new("RGBA", (int(b[2] - b[0]) + 40, int(b[3] - b[1]) + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im); W, H = im.size; r = np.random.default_rng(k + 30)
        pts = [(x, 40 + r.uniform(-7, 7)) for x in range(16, W - 16, 24)] + [(W - 18 + r.uniform(-6, 6), y) for y in range(40, H - 16, 24)] + [(x, H - 18 + r.uniform(-7, 7)) for x in range(W - 18, 16, -24)] + [(18 + r.uniform(-6, 6), y) for y in range(H - 18, 40, -24)]
        d.polygon([(x + 8, y + 10) for x, y in pts], fill=(60, 34, 14, 120)); d.polygon(pts, fill=(255, 246, 214, 255) if state != 1 else (255, 214, 90, 255)); d.line(pts + [pts[0]], fill=INKB + (255,), width=5)
        d.ellipse([W / 2 - 30, 8, W / 2 + 30, 68], fill=((190, 45, 35) if state != 1 else (40, 140, 60)) + (255,), outline=(110, 20, 16, 255), width=5)
        mfit(im, txt, W / 2, H / 2 + 26, 1, 84, W - 90, fp=ANTON, color=INKB, glow=None); im = im.rotate((-2.5, 2, 1.6, -2)[k], resample=Image.BICUBIC)
        paste_c(img, im, (b[0] + b[2]) / 2, (b[1] + b[3]) / 2, a * (1 - 0.68 * rp if state == 2 else 1), 1 + (0.07 * rp if state == 1 else 0))

    def timer(self, img, p, a, lt):
        lay, d = layer(); al = int(255 * a); f = lambda u: (120 + 800 * u, 690 + 34 * math.sin(u * 9)); n = 24
        for j in range(n):
            x, y = f(j / n); on = j / n <= p; d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=((190, 45, 35) if on else (190, 150, 96)) + (al,))
        x, y = f(1.0); d.line([(x - 26, y - 26), (x + 26, y + 26)], fill=(200, 30, 24, al), width=15); d.line([(x - 26, y + 26), (x + 26, y - 26)], fill=(200, 30, 24, al), width=15)
        img.alpha_composite(lay); x, y = f(min(1, p) * 0.97); paste_c(img, emoji_img("👣", 62), x, y - 38 + 5 * math.sin(lt * 12), a)

    def reveal_fx(self, img, lt, b, ra):
        putv(img, text_el("TREASURE FOUND!", ANTON, 84, color=(200, 40, 30), glow=(255, 240, 200), shadow=False, glow_r=14), SW / 2, 730, ra, 1.4 - 0.4 * ease(lt / 0.2))

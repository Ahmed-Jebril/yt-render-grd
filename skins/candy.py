"""Skin "candy": sweet-shop quiz (first used: Sat 9 Jan 2027, Roblox quiz).
Pink sky with candy hills, lollipops and drifting sprinkles; answers on 4 stacked glossy jelly bars; an 8-square chocolate bar gets
eaten = timer; wrong jellies melt flat, the right one shines + SWEET! Music: hyperpop. Content: skins/_quiz4.py."""
from core import *
from skins._quiz4 import Quiz4, validate  # noqa: F401
NAME = "candy"; MUSIC = "hyperpop"; ACCENT = (255, 90, 160); SUB_Y = 1600
JEL = [(255, 86, 120), (255, 160, 40), (60, 200, 120), (110, 120, 255)]; SP = [(255, 90, 160), (90, 200, 255), (255, 220, 80), (150, 110, 255), (120, 230, 150)]; _BG = None


def _bg():
    global _BG
    if _BG is None:
        yy = np.linspace(0, 1, SH, dtype=np.float32)[:, None, None]; img = toimg(np.repeat(np.array((255, 176, 214), np.float32) * (1 - yy) + np.array((255, 236, 214), np.float32) * yy, SW, 1)); d = ImageDraw.Draw(img)
        for x, y, r, c in ((100, 1500, 90, (255, 90, 130)), (985, 1470, 104, (110, 170, 255)), (880, 1590, 62, (255, 190, 70))):
            d.rectangle([x - 9, y, x + 9, 1900], fill=(255, 255, 255, 255)); d.ellipse([x - r, y - r, x + r, y + r], fill=c + (255,), outline=(255, 255, 255, 255), width=7)
            for j in range(1, 4): d.arc([x - r + j * 20, y - r + j * 20, x + r - j * 20, y + r - j * 20], j * 70, j * 70 + 260, fill=(255, 255, 255, 255), width=9)
        d.ellipse([-300, 1640, 700, 2300], fill=(150, 226, 190, 255)); d.ellipse([420, 1690, 1500, 2300], fill=(188, 150, 240, 255)); _BG = img
    return _BG


class Skin(Quiz4):
    SHADOW = False; C1 = (120, 30, 90); C2 = (235, 40, 120); GLOW = (255, 255, 255); TXT = (100, 24, 80); WHY_Y = 1525
    BOXES = [[100, 770, 980, 915], [100, 945, 980, 1090], [100, 1120, 980, 1265], [100, 1295, 980, 1440]]

    def bg(self, t):
        img = _bg().copy(); d = ImageDraw.Draw(img); r = np.random.default_rng(3)
        for k in range(34):
            x = r.uniform(0, SW); y = (r.uniform(0, 1700) + t * r.uniform(30, 80)) % 1700; an = r.uniform(0, 3.14) + t * 0.6; q = 15
            d.line([(x - q * math.cos(an), y - q * math.sin(an)), (x + q * math.cos(an), y + q * math.sin(an))], fill=SP[k % 5] + (255,), width=10)
        return img

    def option(self, img, k, b, txt, a, state, rp, t):
        if txt == "?": b = [100, 850 + k * 165, 980, 990 + k * 165]
        lay, d = layer(); al = int(255 * a * (1 - 0.6 * rp if state == 2 else 1)); wob = 5 * math.sin(t * 4 + k * 1.4); c = JEL[k]; x0, y0, x1, y1 = b[0] - wob, b[1] + abs(wob) * 0.4, b[2] + wob, b[3]
        if state == 2: y0 += 52 * rp; c = tuple(int(v * (1 - rp * 0.5) + 170 * rp * 0.5) for v in c)
        d.rounded_rectangle([x0, y0 + 12, x1, y1 + 14], radius=56, fill=tuple(int(v * 0.62) for v in c) + (al,)); d.rounded_rectangle([x0, y0, x1, y1], radius=56, fill=c + (al,), outline=(255, 255, 255, al), width=10 if state == 1 else 5)
        d.rounded_rectangle([x0 + 44, y0 + 14, x1 - 44, y0 + 34], radius=10, fill=(255, 255, 255, int(al * 0.45))); img.alpha_composite(lay)
        putv(img, text_el("ABCD"[k], ANTON, 70, glow=None), b[0] + 75, (y0 + y1) / 2, al / 255)
        putv(img, fit(txt.replace("\n", " "), ANTON, 76, 660, glow=(90, 20, 60), glow_r=6), 560, (y0 + y1) / 2 - 2, al / 255)

    def timer(self, img, p, a, lt):
        lay, d = layer(); al = int(255 * a); left = 8 - int(p * 8) if p < 1 else 0
        for j in range(8):
            x = 232 + j * 78
            if j < left: d.rounded_rectangle([x, 640, x + 72, 708], radius=10, fill=(120, 66, 40, al), outline=(82, 42, 24, al), width=5); d.rounded_rectangle([x + 14, 653, x + 58, 694], radius=6, outline=(156, 96, 62, al), width=4)
            else: d.ellipse([x + 30, 690, x + 40, 700], fill=(120, 66, 40, al))
        img.alpha_composite(lay)

    def reveal_fx(self, img, lt, b, ra):
        for k in range(14):
            an = k * 6.283 / 14; q = 90 + 420 * ease(lt / 0.7); paste_c(img, emoji_img("🍬", 58), SW / 2 + q * math.cos(an), (b[1] + b[3]) / 2 + q * 0.45 * math.sin(an), ra * max(0, 1 - lt / 0.9))
        putv(img, text_el("SWEET!", ANTON, 110, color=(235, 40, 120), glow=(255, 255, 255), shadow=False, glow_r=14), SW / 2, 672, ra, 1.4 - 0.4 * ease(lt / 0.2))

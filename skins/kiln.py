"""Skin "kiln": blacksmith furnaces A-or-B (first used: Wed 6 Jan 2027, Minecraft This or That).
Warm stone-brick smithy (original art), two furnaces with flickering fires show the choices, a bar of iron heats from grey to
white-hot between them = timer, SMELTED! with sparks on the lock. Music: tavernhop. Content: see skins/_versus.py."""
from core import *
from skins._versus import Versus, validate  # noqa: F401
NAME = "kiln"; MUSIC = "tavernhop"; ACCENT = (255, 140, 40); SUB_Y = 1580
_BG = None


def _bg():
    global _BG
    if _BG is None:
        img = toimg(radial((95, 66, 50), (28, 20, 22), 0.55, 1.2)); d = ImageDraw.Draw(img); r = np.random.default_rng(3)
        for j, y in enumerate(range(0, 1500, 75)):
            for x in range(-100 + (j % 2) * 75, SW, 150):
                v = int(r.integers(-14, 14)); d.rounded_rectangle([x + 4, y + 4, x + 146, y + 71], radius=8, fill=(92 + v, 78 + v, 74 + v, 90), outline=(30, 24, 24, 160), width=4)
        for x in range(0, SW, 135): d.rectangle([x, 1500, x + 131, SH], fill=(96 + (x // 135 % 2) * 12, 62, 38, 255))
        d.rectangle([0, 1488, SW, 1504], fill=(40, 24, 16, 255)); _BG = img.convert("RGB").convert("RGBA")
    return _BG


class Skin(Versus):
    COLS = [(215, 90, 30), (60, 130, 170)]; C2 = (255, 190, 70); GLOW = (60, 20, 0); LOCK_WORD = "SMELTED!"; LOCK_Y = 1480
    BOXES = [[50, 560, 515, 1300], [565, 560, 1030, 1300]]; EMO = 180

    def bg(self, t):
        img = _bg().copy(); lay, d = layer(); r = np.random.default_rng(8)
        for k in range(24):
            x, sp, ph = r.uniform(0, SW), r.uniform(80, 190), r.uniform(0, 20); y = 1500 - ((t + ph) * sp) % 1500
            d.ellipse([x + 14 * math.sin(t * 2 + k) - 4, y - 4, x + 14 * math.sin(t * 2 + k) + 4, y + 4], fill=(255, 170, 60, int(200 * y / 1500)))
        img.alpha_composite(lay); return img

    def slot(self, k, lt):
        b = self.BOXES[k]; dy = (1 - ease(lt / 0.35)) * 900; return [b[0], b[1] + dy, b[2], b[3] + dy]

    def panel(self, img, k, b, a, lock, lt, t):
        lay, d = layer(); al = int(255 * a); x0, y0, x1, y1 = b
        d.rounded_rectangle([x0, y0, x1, y1], radius=18, fill=(74, 74, 82, al), outline=(34, 34, 40, al), width=12)
        d.rounded_rectangle([x0 + 34, y0 + 60, x1 - 34, y1 - 200], radius=14, fill=(36, 32, 36, al), outline=(110, 110, 120, al), width=6)
        d.pieslice([x0 + 70, y1 - 180, x1 - 70, y1 + 130], 180, 360, fill=(20, 12, 10, al))
        base = y1 - 26; n = 7; w = (x1 - x0 - 170) / n
        for j in range(n):
            h = (60 + 45 * math.sin(t * 9 + j * 1.9 + k) + (45 if lock else 0)) * (1 - abs(j - 3) * 0.12); x = x0 + 85 + j * w
            cols = ((255, 90, 20), (255, 200, 60)) if k == 0 else ((40, 120, 255), (150, 230, 255))
            for cc, s in zip(cols, (1, 0.55)): d.polygon([(x, base), (x + w * 0.5, base - h * s), (x + w, base)], fill=cc + (al,))
        d.rectangle([x0 + 24, y1 - 26, x1 - 24, y1 - 12], fill=(34, 34, 40, al)); img.alpha_composite(lay)

    def fill(self, img, k, b, item, a, lock, t):
        super().fill(img, k, [b[0] + 10, b[1] + 20, b[2] - 10, b[3] - 160], item, a, lock, t)

    def timer(self, img, p, a, lt):
        lay, d = layer(); al = int(255 * a); x0, x1, y = 130, 950, 1385
        d.rounded_rectangle([x0 - 12, y - 32, x1 + 12, y + 32], radius=10, fill=(24, 20, 22, al), outline=(130, 130, 140, al), width=5)
        n = 20; w = (x1 - x0) / n
        for j in range(n):
            h = max(0, min(1, p * 1.25 - j / n * 0.25 if False else p * n - j)); c = tuple(int(120 + (u - 120) * h) for u in ((255, 235, 170) if j > 14 else (255, 150, 40)))
            d.rectangle([x0 + j * w + 1, y - 20, x0 + (j + 1) * w - 1, y + 20], fill=c + (al,))
        img.alpha_composite(lay)

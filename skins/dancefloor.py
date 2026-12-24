"""Skin "dancefloor": disco A-or-B (first used: Tue 12 Jan 2027, Roblox This or That).
Purple club with mirror ball, light beams and a perspective LED floor that flashes on the beat, choices on two glowing speaker
stacks, equaliser bars drop to zero = timer, DROP IT! on the lock. Music: disco. Content: see skins/_versus.py."""
from core import *
from skins._versus import Versus, validate  # noqa: F401
NAME = "dancefloor"; MUSIC = "disco"; ACCENT = (255, 80, 220); SUB_Y = 1590
_BG = None; FL = [(255, 60, 150), (60, 220, 255), (255, 220, 60), (150, 90, 255), (70, 255, 150)]


def _bg():
    global _BG
    if _BG is None: _BG = toimg(radial((92, 26, 120), (16, 6, 34), 0.3, 1.1))
    return _BG


class Skin(Versus):
    COLS = [(255, 60, 150), (40, 170, 255)]; C2 = (255, 230, 80); GLOW = (110, 0, 110); LOCK_WORD = "DROP IT!"; LOCK_Y = 1460
    BOXES = [[60, 600, 515, 1250], [565, 600, 1020, 1250]]

    def bg(self, t):
        img = _bg().copy(); lay, d = layer(); beat = int(t * 118 / 60)
        for k in range(5):
            an = math.pi / 2 + 0.75 * math.sin(t * 0.7 + k * 1.3); x = 540 + 1700 * math.cos(an); d.polygon([(540, 110), (x - 90, 1500), (x + 90, 1500)], fill=FL[k] + (30,))
        rows = [1300 + (SH - 1300) * (j / 7) ** 1.7 for j in range(8)]
        for j in range(7):
            f = lambda c, y: 540 + (c - 4) * (120 + (y - 1300) * 0.42)
            for c in range(8):
                v = (c * 7 + j * 5 + beat * 3) % 5; on = (c + j + beat) % 2 == 0
                d.polygon([(f(c, rows[j]), rows[j]), (f(c + 1, rows[j]), rows[j]), (f(c + 1, rows[j + 1]), rows[j + 1]), (f(c, rows[j + 1]), rows[j + 1])], fill=FL[v] + (150 if on else 45,), outline=(20, 8, 40, 255))
        d.line([(540, 0), (540, 60)], fill=(200, 200, 220, 255), width=5); d.ellipse([465, 50, 615, 200], fill=(150, 150, 190, 255))
        for yy in range(-3, 4):
            w = math.sqrt(max(0, 75 ** 2 - (yy * 20) ** 2))
            for k in range(-4, 5):
                x = 540 + w * math.sin(k / 4 * 1.4 + (t * 0.8 % 0.35)); y = 125 + yy * 20
                if abs(x - 540) < w - 6: d.rectangle([x - 6, y - 7, x + 6, y + 7], fill=(255, 255, 255, 60 + 190 * ((k * 3 + yy * 5 + beat) % 4 == 0)))
        img.alpha_composite(lay); return img

    def panel(self, img, k, b, a, lock, lt, t):
        lay, d = layer(); al = int(255 * a); x0, y0, x1, y1 = b; c = self.COLS[k]; g = 1 if (lock and int(t * 6) % 2 == k) else 0
        d.rounded_rectangle([x0 - 8, y0 - 8, x1 + 8, y1 + 8], radius=40, outline=c + (int(110 * a),), width=20)
        d.rounded_rectangle([x0, y0, x1, y1], radius=34, fill=(26, 14, 44, int(240 * a)), outline=((255, 255, 255) if g else c) + (al,), width=9)
        pu = 6 * abs(math.sin(t * math.pi * 118 / 60))
        for x in (x0 + 95, x1 - 95):
            r = 58 + pu; d.ellipse([x - r, y1 - 95 - r, x + r, y1 - 95 + r], fill=(50, 40, 70, al), outline=c + (al,), width=7); d.ellipse([x - 22, y1 - 117, x + 22, y1 - 73], fill=c + (al,))
        img.alpha_composite(lay)

    def fill(self, img, k, b, item, a, lock, t): super().fill(img, k, [b[0], b[1], b[2], b[3] - 130], item, a, lock, t)

    def timer(self, img, p, a, lt):
        lay, d = layer(); al = int(255 * a)
        for j in range(16):
            h = (1 - p) * 110 * (0.45 + 0.55 * abs(math.sin(lt * 7 + j * 1.3))); x = 175 + j * 46
            for y in range(0, int(h), 16): d.rectangle([x, 1385 - y - 11, x + 34, 1385 - y], fill=((90, 255, 150) if y < 48 else (255, 220, 60) if y < 80 else (255, 70, 90)) + (al,))
            d.rectangle([x, 1388, x + 34, 1394], fill=(255, 255, 255, al))
        img.alpha_composite(lay)

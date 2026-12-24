"""Skin "portals": cave of two portals A-or-B (first used: Thu 14 Jan 2027, Minecraft Would You Rather).
Dark crystal cave, choices float inside two big spinning portals (green top, violet bottom), 12 rune stones around the middle
light up one by one = timer, NO WAY BACK! on the lock. Music: trance. Content: see skins/_versus.py."""
from core import *
from skins._versus import Versus, validate  # noqa: F401
NAME = "portals"; MUSIC = "trance"; ACCENT = (150, 110, 255); SUB_Y = 1610
_BG = None


def _bg():
    global _BG
    if _BG is None:
        img = toimg(radial((40, 36, 74), (7, 7, 18), 0.48, 1.25)); d = ImageDraw.Draw(img); r = np.random.default_rng(12)
        for _ in range(26):
            x = r.uniform(0, SW); h = r.uniform(80, 300); w = r.uniform(24, 60)
            d.polygon([(x - w, 0), (x + w, 0), (x, h)], fill=(20, 19, 38, 255)); d.polygon([(x - w, SH), (x + w, SH), (x, SH - h)], fill=(20, 19, 38, 255))
        for _ in range(16):
            x, y, s = r.choice([r.uniform(0, 90), r.uniform(990, 1080)]), r.uniform(300, 1750), r.uniform(18, 46); c = ((90, 255, 190), (180, 120, 255))[int(r.integers(0, 2))]
            d.polygon([(x, y - s * 2), (x + s * 0.7, y), (x, y + s * 0.6), (x - s * 0.7, y)], fill=c + (255,), outline=(255, 255, 255, 255))
        _BG = img
    return _BG


class Skin(Versus):
    COLS = [(20, 170, 110), (130, 60, 230)]; C2 = (190, 255, 220); GLOW = (30, 0, 90); LOCK_WORD = "NO WAY BACK!"; LOCK_Y = 1010
    BOXES = [[290, 500, 790, 960], [290, 1060, 790, 1520]]; EMO = 170; TSIZE = 80; HEAD_Y = 270; PROMPT_Y = 385

    def bg(self, t): return _bg().copy()

    def slot(self, k, lt): return self.BOXES[k]

    def panel(self, img, k, b, a, lock, lt, t):
        lay, d = layer(); cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2; R = 262 * (0.2 + 0.8 * ease(lt / 0.4)) * (1 + (0.03 * math.sin(t * 12 + k * 3.14) if lock else 0)); c = self.COLS[k]; al = int(255 * a)
        d.ellipse([cx - R * 1.45, cy - R, cx + R * 1.45, cy + R], fill=tuple(int(v * 0.35) for v in c) + (int(235 * a),))
        for j in range(9):
            q = R * (1 - j * 0.085); st = t * (90 + 22 * j) * (1 if k == 0 else -1) + j * 40; cc = tuple(min(255, int(v * (0.7 + 0.1 * j))) for v in c)
            for h in range(3): d.arc([cx - q * 1.45, cy - q, cx + q * 1.45, cy + q], st + h * 120, st + h * 120 + 70, fill=cc + (int(al * (1 - j * 0.09)),), width=9)
        d.ellipse([cx - R * 1.45, cy - R, cx + R * 1.45, cy + R], outline=(235, 235, 255, al), width=7); img.alpha_composite(lay)

    def fill(self, img, k, b, item, a, lock, t): super().fill(img, k, [b[0] - 60, b[1] + 25, b[2] + 60, b[3] + 25], item, a, lock, t)

    def badge(self, img, k, b, a): super().badge(img, k, [b[0] - 110, b[1] + 60, 0, 0], a)

    def timer(self, img, p, a, lt):
        if p >= 1: return
        lay, d = layer(); al = int(255 * a)
        for j in range(12):
            x = 540 + (j - 5.5) * 78; y = 1010 + 8 * math.sin(lt * 3 + j); on = j < p * 12
            d.polygon([(x, y - 34), (x + 24, y), (x, y + 34), (x - 24, y)], fill=((255, 235, 120) if on else (50, 46, 84)) + (al,), outline=(230, 230, 255, al))
            d.line([(x - 8, y - 6), (x + 8, y + 8)], fill=((120, 80, 0) if on else (120, 116, 160)) + (al,), width=4)
        img.alpha_composite(lay)

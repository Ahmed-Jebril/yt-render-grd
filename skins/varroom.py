"""Skin "varroom": video-review room A-or-B (first used: Fri 8 Jan 2027, EA FC Would You Rather).
Dark control room, the two choices on big stacked monitors with scan lines, small side screens showing pitch diagrams,
REVIEW IN PROGRESS bar = timer, DECISION TIME! whistle flash on the lock. Music: acidhouse. Content: see skins/_versus.py."""
from core import *
from skins._versus import Versus, validate  # noqa: F401
NAME = "varroom"; MUSIC = "acidhouse"; ACCENT = (60, 240, 150); SUB_Y = 1590
_BG = None


def _bg():
    global _BG
    if _BG is None:
        img = toimg(radial((26, 44, 58), (5, 8, 14), 0.45, 1.2)); d = ImageDraw.Draw(img)
        for i, x in enumerate((20, 285, 550, 815)):
            d.rounded_rectangle([x, 40, x + 245, 190], radius=10, fill=(16, 70, 44, 255), outline=(60, 70, 84, 255), width=8)
            d.rectangle([x + 22, 60, x + 223, 170], outline=(150, 220, 180, 255), width=3); d.line([(x + 122, 60), (x + 122, 170)], fill=(150, 220, 180, 255), width=3)
            d.ellipse([x + 96, 90, x + 148, 142], outline=(150, 220, 180, 255), width=3)
        d.rectangle([0, 1500, SW, SH], fill=(22, 26, 34, 255)); r = np.random.default_rng(2)
        for y in range(1650, SH, 60):
            for x in range(30, SW, 72): d.ellipse([x, y, x + 34, y + 34], fill=tuple(int(v) for v in ((200, 60, 60), (60, 180, 90), (220, 180, 60), (70, 80, 96))[r.integers(0, 4)]) + (255,))
        _BG = img
    return _BG


class Skin(Versus):
    COLS = [(20, 150, 95), (120, 60, 200)]; C2 = (90, 255, 170); GLOW = (0, 40, 30); LOCK_WORD = "DECISION TIME!"; LOCK_Y = 960
    BOXES = [[60, 520, 1020, 880], [60, 1040, 1020, 1400]]; WIDE = True; EMO = 220; TSIZE = 100; HEAD_Y = 270; PROMPT_Y = 400

    def bg(self, t):
        img = _bg().copy(); d = ImageDraw.Draw(img)
        for i, x in enumerate((20, 285, 550, 815)):   # moving player dots on side screens
            for k in range(5):
                px = x + 122 + 85 * math.sin(t * 0.8 + k * 1.7 + i); py = 115 + 42 * math.cos(t * 1.1 + k * 2.3 + i)
                d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=((255, 90, 90) if k % 2 else (255, 255, 255)) + (255,))
        if int(t * 2) % 2 == 0: d.ellipse([50, 215, 80, 245], fill=(255, 50, 50, 255))
        return img

    def panel(self, img, k, b, a, lock, lt, t):
        lay, d = layer(); al = int(255 * a); x0, y0, x1, y1 = b; c = self.COLS[k]
        d.rounded_rectangle([x0 - 10, y0 - 10, x1 + 10, y1 + 10], radius=26, fill=(38, 42, 52, al), outline=(90, 98, 112, al), width=5)
        d.rounded_rectangle([x0 + 12, y0 + 12, x1 - 12, y1 - 12], radius=16, fill=tuple(int(v * 0.55) for v in c) + (al,), outline=((255, 230, 80) if lock and int(t * 6) % 2 == k else c) + (al,), width=8)
        for y in range(int(y0) + 20, int(y1) - 16, 8): d.line([(x0 + 20, y), (x1 - 20, y)], fill=(0, 0, 0, int(46 * a)), width=2)
        sy = y0 + 20 + ((t * 170) % (y1 - y0 - 40)); d.rectangle([x0 + 20, sy, x1 - 20, sy + 8], fill=(255, 255, 255, int(38 * a))); img.alpha_composite(lay)

    def timer(self, img, p, a, lt):
        if p >= 1: return
        lay, d = layer(); al = int(255 * a)
        d.rounded_rectangle([110, 915, 970, 1005], radius=16, fill=(12, 16, 24, al), outline=(90, 255, 170, al), width=5)
        d.rectangle([126, 978, 126 + 828 * p, 992], fill=(90, 255, 170, al)); img.alpha_composite(lay)
        putv(img, text_el("REVIEW IN PROGRESS" + "." * (int(lt * 3) % 4), INTER_BL, 38, color=(210, 255, 230), glow=None), 540, 945, a)

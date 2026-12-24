"""Skin "graffiti": street wall A-or-B (first used: Sun 10 Jan 2027, Fortnite This or That).
Painted brick wall with drips and stickers, each choice sprayed inside a paint splat (one top-left, one bottom-right),
a spray can empties between them = timer, TAGGED! stencil on the lock. Music: oldskool. Content: see skins/_versus.py."""
from core import *
from skins._versus import Versus, validate  # noqa: F401
NAME = "graffiti"; MUSIC = "oldskool"; ACCENT = (255, 70, 180); SUB_Y = 1590
_BG = None; _SP = {}


def _bg():
    global _BG
    if _BG is None:
        img = Image.new("RGBA", (SW, SH), (196, 190, 180, 255)); d = ImageDraw.Draw(img); r = np.random.default_rng(6)
        for j, y in enumerate(range(0, 1640, 60)):
            for x in range(-120 + (j % 2) * 70, SW, 140):
                v = int(r.integers(-14, 14)); d.rectangle([x + 3, y + 3, x + 137, y + 57], fill=(150 + v, 74 + v, 62 + v, 255))
        for c, x, y, s in (((90, 220, 255), 150, 1480, 150), ((255, 220, 60), 900, 230, 170), ((140, 90, 255), 80, 330, 130)):
            for _ in range(60):
                a, q = r.uniform(0, 6.28), abs(r.normal(0, 0.5)); rr = r.uniform(4, 26); px, py = x + s * q * math.cos(a), y + s * q * math.sin(a)
                d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=c + (255,))
        d.rectangle([0, 1640, SW, SH], fill=(70, 72, 78, 255)); d.rectangle([0, 1640, SW, 1656], fill=(150, 152, 158, 255)); _BG = img
    return _BG


def splat(col, w, h, seed):
    k = (col, w, h, seed)
    if k not in _SP:
        im = Image.new("RGBA", (w + 160, h + 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = np.random.default_rng(seed); cx, cy = im.width / 2, h / 2 + 80
        for pad, c in ((14, (255, 255, 255)), (0, col)):
            rr = np.random.default_rng(seed)
            d.rounded_rectangle([80 - pad, 80 - pad, 80 + w + pad, 80 + h + pad], radius=110, fill=c + (255,))
            for _ in range(34):
                an = rr.uniform(0, 6.28); q = rr.uniform(20, 52) + pad; d.ellipse([cx + w * 0.5 * math.cos(an) - q, cy + h * 0.5 * math.sin(an) - q, cx + w * 0.5 * math.cos(an) + q, cy + h * 0.5 * math.sin(an) + q], fill=c + (255,))
            for x in rr.uniform(150, w, 6):
                L = rr.uniform(30, 130); d.rounded_rectangle([x - 8 - pad / 2, cy + h * 0.4, x + 8 + pad / 2, cy + h * 0.5 + L + pad], radius=8, fill=c + (255,))
        _SP[k] = im
    return _SP[k]


class Skin(Versus):
    COLS = [(240, 60, 150), (30, 150, 235)]; C2 = (255, 235, 70); GLOW = (30, 10, 40); LOCK_WORD = "TAGGED!"; LOCK_Y = 960
    BOXES = [[60, 540, 880, 850], [200, 1090, 1020, 1400]]; WIDE = True; EMO = 200; TSIZE = 96; TGLOW = (40, 0, 40)

    def bg(self, t): return _bg().copy()

    def slot(self, k, lt): return self.BOXES[k]

    def panel(self, img, k, b, a, lock, lt, t):
        s = 0.3 + 0.7 * ease((lt - 0.05) / 0.3); im = splat(self.COLS[k], int(b[2] - b[0]), int(b[3] - b[1]), 20 + k)
        paste_c(img, im, (b[0] + b[2]) / 2, (b[1] + b[3]) / 2 + 50 * s, a, s * (1 + (0.02 * math.sin(t * 11 + k * 3.14) if lock else 0)))

    def timer(self, img, p, a, lt):
        lay, d = layer(); al = int(255 * a); x0, x1, y = 250, 800, 975
        if p >= 1: return
        d.rounded_rectangle([x0, y - 48, x1, y + 48], radius=22, fill=(235, 238, 242, al), outline=(40, 40, 50, al), width=7)
        d.rounded_rectangle([x0 + 14, y - 34, x0 + 14 + (x1 - x0 - 28) * (1 - p), y + 34], radius=14, fill=(255, 150, 30, al))
        d.rectangle([x1, y - 30, x1 + 34, y + 30], fill=(170, 174, 182, al)); d.rounded_rectangle([x1 + 34, y - 18, x1 + 66, y + 18], radius=6, fill=(40, 40, 50, al))
        r = np.random.default_rng(int(lt * 15))
        for _ in range(26): q = r.uniform(0, 150); yy = y + r.normal(0, 0.16) * q; d.ellipse([x1 + 70 + q - 4, yy - 4, x1 + 70 + q + 4, yy + 4], fill=(255, 150, 30, int(al * (1 - q / 170))))
        img.alpha_composite(lay); putv(img, text_el("PAINT LEFT", INTER_BL, 38, color=(40, 30, 40), glow=None), 520, 975, a)

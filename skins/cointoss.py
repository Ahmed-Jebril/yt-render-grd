"""Skin "cointoss": kick-off coin toss A-or-B (first used: Sun 17 Jan 2027, EA FC This or That).
Sunny striped pitch seen from above with the centre circle, two team pennants hold the choices, a big gold coin spins in the
middle and slows down = timer, YOUR CALL! on the lock. Music: samba. Content: see skins/_versus.py."""
from core import *
from skins._versus import Versus, validate  # noqa: F401
NAME = "cointoss"; MUSIC = "samba"; ACCENT = (255, 215, 60); SUB_Y = 1600
_BG = None


def _bg():
    global _BG
    if _BG is None:
        img = Image.new("RGBA", (SW, SH), (0, 0, 0, 255)); d = ImageDraw.Draw(img)
        for j in range(12): d.rectangle([0, j * 160, SW, j * 160 + 160], fill=((58, 160, 70) if j % 2 else (74, 180, 84)) + (255,))
        W = (240, 255, 240, 255); d.line([(0, 1290), (SW, 1290)], fill=W, width=10); d.ellipse([190, 940, 890, 1640], outline=W, width=10)
        d.rectangle([24, 24, SW - 24, SH - 24], outline=W, width=10); d.rectangle([260, 24, 820, 215], outline=W, width=8); _BG = img
    return _BG


class Skin(Versus):
    COLS = [(215, 40, 50), (30, 70, 190)]; C2 = (255, 225, 70); GLOW = (0, 50, 10); LOCK_WORD = "YOUR CALL!"; LOCK_Y = 1480
    BOXES = [[50, 560, 510, 1200], [570, 560, 1030, 1200]]; EMO = 180; TGLOW = (0, 0, 40)

    def bg(self, t): return _bg().copy()

    def slot(self, k, lt):
        b = self.BOXES[k]; dy = -(1 - ease(lt / 0.4)) * 1200; return [b[0], b[1] + dy, b[2], b[3] + dy]

    def panel(self, img, k, b, a, lock, lt, t):
        lay, d = layer(); al = int(255 * a); x0, y0, x1, y1 = b; sw = 10 * math.sin(t * 2.2 + k * 2); c = self.COLS[k]; g = lock and int(t * 6) % 2 == k
        d.rounded_rectangle([x0 - 10, y0 - 26, x1 + 10, y0 + 6], radius=14, fill=(130, 90, 50, al))
        pts = [(x0 + 8, y0), (x1 - 8, y0), (x1 - 8 + sw, y1 - 120), ((x0 + x1) / 2 + sw, y1 + 20), (x0 + 8 + sw, y1 - 120)]
        d.polygon(pts, fill=c + (al,)); d.line(pts + [pts[0]], fill=((255, 255, 255) if g else (255, 215, 70)) + (al,), width=12, joint="curve"); img.alpha_composite(lay)

    def fill(self, img, k, b, item, a, lock, t): super().fill(img, k, [b[0], b[1] - 10, b[2], b[3] - 40], item, a, lock, t)

    def timer(self, img, p, a, lt):
        lay, d = layer(); al = int(255 * a); ang = 26 * (p - p * p / 2); w = 105 * (abs(math.cos(ang)) if p < 1 else 1); w = max(w, 8); cx, cy = 540, 1330
        d.ellipse([cx - 95, cy + 92, cx + 95, cy + 116], fill=(0, 40, 0, int(110 * a)))
        d.ellipse([cx - w - 6, cy - 105, cx + w + 6, cy + 105], fill=(170, 120, 20, al)); d.ellipse([cx - w, cy - 100, cx + w, cy + 100], fill=(255, 210, 60, al)); d.ellipse([cx - w * 0.8, cy - 80, cx + w * 0.8, cy + 80], outline=(190, 135, 20, al), width=6)
        img.alpha_composite(lay)
        if w > 50: putv(img, text_el("A" if math.cos(ang) > 0 else "B", ANTON, 96, color=(150, 100, 10), glow=None), cx, cy - 6, a * (1 if p < 1 else 0))
        if p >= 1: putv(img, text_el("?", ANTON, 120, color=(150, 100, 10), glow=None), cx, cy - 6, a)

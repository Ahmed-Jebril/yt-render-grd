"""Skin "themepark": sunny funfair A-or-B (first used: Tue 5 Jan 2027, Roblox Would You Rather).
Blue sky, rolling hills, slowly turning Ferris wheel, two striped ticket booths hold the choices, a coaster train runs along
a track to the station = timer, ALL ABOARD! on the lock. Music: surfrock. Content: see skins/_versus.py."""
from core import *
from skins._versus import Versus, validate  # noqa: F401
NAME = "themepark"; MUSIC = "surfrock"; ACCENT = (255, 90, 70); SUB_Y = 1580
_BG = None
CAB = [(255, 90, 90), (255, 200, 60), (90, 200, 120), (90, 160, 255), (220, 120, 255), (255, 150, 60)]


def _bg():
    global _BG
    if _BG is None:
        yy = np.linspace(0, 1, SH, dtype=np.float32)[:, None, None]
        img = toimg(np.repeat(np.array((60, 165, 245), np.float32) * (1 - yy) + np.array((200, 235, 255), np.float32) * yy, SW, 1)); d = ImageDraw.Draw(img)
        for x, y, s in ((170, 190, 1.0), (640, 150, 0.8), (930, 560, 0.9)):
            for dx, dy, r in ((-60, 10, 40), (0, -10, 58), (60, 10, 44)): d.ellipse([x + dx * s - r * s, y + dy * s - r * s, x + dx * s + r * s, y + dy * s + r * s], fill=(255, 255, 255, 255))
        d.ellipse([-500, 1330, 900, 2500], fill=(110, 200, 90, 255)); d.ellipse([300, 1380, 1700, 2500], fill=(80, 175, 75, 255))
        _BG = img
    return _BG


class Skin(Versus):
    COLS = [(235, 60, 70), (40, 110, 225)]; C2 = (255, 225, 60); GLOW = (10, 50, 120); LOCK_WORD = "ALL ABOARD!"; LOCK_Y = 1470
    TXT = [(40, 25, 40)] * 2; TGLOW = None; BOXES = [[60, 620, 520, 1270], [560, 620, 1020, 1270]]

    def bg(self, t):
        img = _bg().copy(); d = ImageDraw.Draw(img); cx, cy, R = 540, 900, 430
        for k in range(12):
            an = t * 0.25 + k * math.pi / 6; x, y = cx + R * math.cos(an), cy + R * math.sin(an)
            d.line([(cx, cy), (x, y)], fill=(235, 240, 250, 255), width=8)
        d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=(255, 255, 255, 255), width=14)
        for k in range(12):
            an = t * 0.25 + k * math.pi / 6; x, y = cx + R * math.cos(an), cy + R * math.sin(an)
            d.rounded_rectangle([x - 34, y, x + 34, y + 58], radius=14, fill=CAB[k % 6] + (255,), outline=(255, 255, 255, 255), width=4)
        return img

    def panel(self, img, k, b, a, lock, lt, t):
        lay, d = layer(); al = int(255 * a); x0, y0, x1, y1 = b; col = self.COLS[k]
        d.rectangle([x0 + 12, y0 + 90, x1 - 12, y1], fill=(255, 250, 235, al), outline=col + (al,), width=12)
        d.rectangle([x0 + 12, y1 - 70, x1 - 12, y1], fill=col + (al,))
        n = 8; w = (x1 - x0) / n
        for j in range(n):
            c = col if j % 2 == 0 else (255, 255, 255)
            d.rectangle([x0 + j * w, y0, x0 + (j + 1) * w, y0 + 80], fill=c + (al,)); d.pieslice([x0 + j * w, y0 + 50, x0 + (j + 1) * w, y0 + 110], 0, 180, fill=c + (al,))
        if lock and int(t * 6) % 2 == k: d.rectangle([x0 + 2, y0 - 8, x1 - 2, y1 + 8], outline=(255, 225, 60, al), width=10)
        img.alpha_composite(lay)

    def timer(self, img, p, a, lt):
        lay, d = layer(); al = int(255 * a); f = lambda u: (70 + 940 * u, 1370 - 45 * math.sin(u * math.pi * 3))
        pts = [f(u / 60) for u in range(61)]
        for x, y in pts[::4]: d.line([(x, y), (x, 1450)], fill=(255, 255, 255, al), width=6)
        d.line(pts, fill=(60, 60, 80, al), width=16); d.line(pts, fill=(250, 90, 80, al), width=8)
        for j in range(3):
            x, y = f(max(0, min(1, p) - j * 0.055)); d.rounded_rectangle([x - 26, y - 46, x + 26, y - 4], radius=10, fill=CAB[j] + (al,), outline=(255, 255, 255, al), width=4)
        d.rectangle([985, 1290, 993, 1370], fill=(60, 60, 80, al)); d.polygon([(993, 1290), (1045, 1308), (993, 1326)], fill=(40, 200, 90, al))
        img.alpha_composite(lay)

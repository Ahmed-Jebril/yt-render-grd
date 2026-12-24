"""Skin "lab": chemistry quiz (first used: Wed 13 Jan 2027, Pokemon type quiz).
Clean white-and-mint laboratory with shelves and tiles, answers inside 4 round flasks of bubbling coloured liquid, a tall
thermometer on the right climbs to red = timer, wrong flasks drain, the right one boils over + REACTION! Music: synthpop. Content: skins/_quiz4.py."""
from core import *
from skins._quiz4 import Quiz4, validate  # noqa: F401
NAME = "lab"; MUSIC = "synthpop"; ACCENT = (40, 190, 170); SUB_Y = 1640
LIQ = [(255, 96, 90), (60, 150, 250), (250, 190, 40), (160, 90, 230)]; _BG = None


def _bg():
    global _BG
    if _BG is None:
        img = Image.new("RGBA", (SW, SH), (226, 244, 240, 255)); d = ImageDraw.Draw(img)
        for y in range(0, 1480, 120):
            for x in range(0, SW, 120): d.rectangle([x + 2, y + 2, x + 118, y + 118], fill=(236, 250, 247, 255))
        d.rectangle([0, 60, 820, 84], fill=(120, 200, 190, 255))
        for k, x in enumerate(range(40, 760, 90)): c = LIQ[k % 4]; d.rounded_rectangle([x, 0, x + 46, 60], radius=8, fill=c + (255,), outline=(60, 90, 100, 255), width=4)
        d.rectangle([0, 1490, SW, SH], fill=(96, 176, 168, 255)); d.rectangle([0, 1490, SW, 1514], fill=(60, 130, 126, 255)); _BG = img
    return _BG


class Skin(Quiz4):
    SHADOW = False; C1 = (24, 60, 76); C2 = (0, 150, 135); GLOW = (255, 255, 255); TXT = (20, 50, 66); WHY_Y = 660
    BOXES = [[60, 730, 470, 1090], [490, 730, 900, 1090], [60, 1120, 470, 1480], [490, 1120, 900, 1480]]

    def bg(self, t): return _bg().copy()

    def option(self, img, k, b, txt, a, state, rp, t):
        cx = (b[0] + b[2]) / 2; R = 142; cy = min(b[3], b[1] + 360) - R - 6; lay, d = layer(); al = int(255 * a); c = LIQ[k]; dim = 0.45 if state == 2 else 1
        d.rounded_rectangle([cx - 44, b[1], cx + 44, cy - R + 40], radius=8, fill=(255, 255, 255, int(200 * a)), outline=(50, 84, 96, al), width=7); d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(255, 255, 255, al))
        lv = 0.72 - 0.62 * (rp if state == 2 else 0) + 0.24 * (rp if state == 1 else 0); top = cy + R - 2 * R * lv; th = math.degrees(math.asin(max(-1, min(1, (top - cy) / R))))
        d.chord([cx - R + 9, cy - R + 9, cx + R - 9, cy + R - 9], th, 180 - th, fill=c + (al,)); r = np.random.default_rng(k)
        for _ in range(9 if state != 1 else 26):
            x = cx + r.uniform(-90, 90); sp = r.uniform(50, 140); y = cy + 110 - ((t * sp + r.uniform(0, 300)) % 200)
            if y > top + 10: q = r.uniform(4, 11); d.ellipse([x - q, y - q, x + q, y + q], fill=(255, 255, 255, int(130 * a)))
        d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=((30, 180, 90) if state == 1 else (50, 84, 96)) + (al,), width=14 if state == 1 else 8); img.alpha_composite(lay)
        mfit(img, txt, cx, cy + 12, a * dim, 74, 236, fp=ANTON, glow=(20, 30, 50), glow_r=7)

    def timer(self, img, p, a, lt):
        lay, d = layer(); al = int(255 * a); x, y0, y1 = 985, 760, 1370; p = min(1, p); c = (int(60 + 190 * p), int(190 - 130 * p), int(160 - 100 * p))
        d.rounded_rectangle([x - 34, y0 - 34, x + 34, y1 + 30], radius=34, fill=(255, 255, 255, al), outline=(50, 84, 96, al), width=7); d.ellipse([x - 60, y1 - 10, x + 60, y1 + 110], fill=c + (al,), outline=(50, 84, 96, al), width=7)
        d.rectangle([x - 15, y1 - (y1 - y0) * p, x + 15, y1 + 40], fill=c + (al,))
        for j in range(6): d.line([(x - 34, y0 + j * 110), (x - 14, y0 + j * 110)], fill=(50, 84, 96, al), width=5)
        img.alpha_composite(lay); putv(img, text_el(str(max(0, 5 - int(p * 5))), ANTON, 66, glow=None), x, y1 + 46, a)

    def reveal_fx(self, img, lt, b, ra):
        cx = (b[0] + b[2]) / 2; lay, d = layer(); r = np.random.default_rng(1)
        for _ in range(24): an = r.uniform(-2.6, -0.5); q = 330 * ease(lt / 0.8) * r.uniform(0.4, 1); s = r.uniform(8, 20); x, y = cx + q * math.cos(an), b[1] + 20 + q * 0.7 * math.sin(an); d.ellipse([x - s, y - s, x + s, y + s], fill=(120, 230, 160, int(220 * ra * max(0, 1 - lt))))
        img.alpha_composite(lay); putv(img, text_el("REACTION!", ANTON, 92, color=(255, 255, 255), glow=(0, 90, 80), glow_r=12), 480, 1560, ra, 1.4 - 0.4 * ease(lt / 0.2))

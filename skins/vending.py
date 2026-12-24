"""Skin "vending": night-street vending machine quiz (first used: Fri 15 Jan 2027, Fortnite loot quiz).
Rainy neon street, one tall machine: question on its lit header, answers in 4 product windows with spiral racks, the keypad LED
counts down = timer, the right window lights up and drops a capsule + DISPENSED! Music: jerseyclub. Content: skins/_quiz4.py."""
from core import *
from skins._quiz4 import Quiz4, validate  # noqa: F401
NAME = "vending"; MUSIC = "jerseyclub"; ACCENT = (80, 230, 255); SUB_Y = 1700
_BG = None; CAPS = [(255, 90, 110), (90, 200, 255), (255, 205, 70), (150, 240, 130)]


def _bg():
    global _BG
    if _BG is None:
        img = toimg(radial((44, 30, 84), (8, 8, 24), 0.4, 1.1)); d = ImageDraw.Draw(img)
        d.rectangle([0, 1720, SW, SH], fill=(18, 18, 36, 255))
        for x, c in ((8, (255, 60, 150)), (1044, (60, 220, 255))): d.rounded_rectangle([x, 330, x + 28, 1300], radius=14, fill=c + (255,))
        d.rounded_rectangle([50, 235, 1030, 1745], radius=44, fill=(196, 34, 62, 255), outline=(255, 120, 140, 255), width=8)
        d.rounded_rectangle([80, 265, 1000, 610], radius=24, fill=(250, 250, 255, 255), outline=(120, 16, 36, 255), width=8)
        d.rounded_rectangle([80, 720, 1000, 1430], radius=20, fill=(26, 30, 52, 255), outline=(120, 16, 36, 255), width=8)
        d.rounded_rectangle([150, 1570, 930, 1710], radius=20, fill=(20, 12, 20, 255), outline=(120, 16, 36, 255), width=8); _BG = img
    return _BG


class Skin(Quiz4):
    SHADOW = False; C1 = (30, 24, 60); C2 = (215, 30, 70); GLOW = (255, 255, 255); TXT = (30, 24, 60); WHY_Y = 1500
    BOXES = [[110, 745, 530, 1060], [550, 745, 970, 1060], [110, 1085, 530, 1400], [550, 1085, 970, 1400]]

    def bg(self, t):
        img = _bg().copy(); lay, d = layer(); r = np.random.default_rng(7)
        for _ in range(60): x = r.uniform(0, SW); y = (r.uniform(0, SH) + t * 1500) % SH; d.line([(x, y), (x - 6, y + 46)], fill=(170, 190, 255, 70), width=3)
        img.alpha_composite(lay); return img

    def question(self, img, q, a, i, lab, lt):
        card(img, [110, 285, 640, 350], self.LEVEL_COL[lab], a, outline=(30, 24, 60), w=4, r=12, shadow=False)
        putv(img, text_el(f"SLOT {i + 1}/{self.n}  •  {lab}", INTER_BL, 38, glow=None), 375, 317, a); mfit(img, q, SW / 2, 480, a, 64, 860, fp=INTER_BL, color=self.TXT, glow=None)

    def intro_deco(self, img, t): card(img, [80, 265, 1000, 810], (250, 250, 255), 1, outline=(120, 16, 36), w=8, r=24, shadow=False)

    def outro_deco(self, img, lt): card(img, [80, 265, 1000, 1080], (250, 250, 255), 1, outline=(120, 16, 36), w=8, r=24, shadow=False)

    def option(self, img, k, b, txt, a, state, rp, t):
        if txt == "?": x = (110, 550)[k % 2]; y = (835, 1120)[k // 2]; b = [x, y, x + 420, y + 270]
        lay, d = layer(); al = int(255 * a); on = state == 1; x0, y0, x1, y1 = b
        d.rounded_rectangle(b, radius=16, fill=((255, 244, 200) if on else (52, 60, 96)) + (int(al * (0.45 if state == 2 else 1)),), outline=((90, 255, 150) if on else (110, 124, 180)) + (al,), width=11 if on else 5)
        for j in range(7): x = x0 + 34 + j * 52; d.arc([x, y1 - 88, x + 62, y1 - 34], 0, 330, fill=(170, 180, 210, al), width=6)
        off = 160 * rp * rp if on else 0
        d.ellipse([x0 + 160, y1 - 128 + off * 0.3, x0 + 250, y1 - 38 + off * 0.3], fill=CAPS[k] + (al,), outline=(255, 255, 255, al), width=5); d.rectangle([x0 + 14, y0 + 14, x0 + 74, y0 + 66], fill=(215, 30, 70, al)); img.alpha_composite(lay)
        putv(img, text_el(("A1", "A2", "B1", "B2")[k], INTER_BL, 34, glow=None), x0 + 44, y0 + 38, a)
        mfit(img, txt, (x0 + x1) / 2, y0 + (118 if txt != "?" else 82), a * (0.45 if state == 2 else 1), 76, x1 - x0 - 50, lh=1.1, fp=ANTON, color=(30, 24, 60) if on else (255, 255, 255), glow=None if on else (0, 0, 20), glow_r=6)

    def timer(self, img, p, a, lt):
        lay, d = layer(); al = int(255 * a); d.rounded_rectangle([200, 630, 880, 705], radius=12, fill=(14, 14, 24, al), outline=(120, 16, 36, al), width=6)
        n = 14
        for j in range(n): d.rectangle([400 + j * 33, 650, 424 + j * 33, 686], fill=((90, 255, 190) if j / n >= p else (40, 50, 60)) + (al,))
        img.alpha_composite(lay); putv(img, text_el(f"0:0{max(0, 5 - int(p * 5)) if p < 1 else 0}", ANTON, 54, color=(90, 255, 190), glow=None), 300, 665, a)

    def reveal_fx(self, img, lt, b, ra):
        y = 1470 + 160 * ease(lt / 0.5) - 26 * abs(math.sin(min(lt, 0.9) * 9)) * max(0, 1 - lt); paste_c(img, emoji_img("🎁", 100), 250, y, ra)
        putv(img, text_el("DISPENSED!", ANTON, 84, color=(90, 255, 190), glow=(0, 0, 0), glow_r=8), 600, 1636, ra, 1.3 - 0.3 * ease(lt / 0.2))

"""Skin "newsroom": breaking-news quiz (first used: Sat 16 Jan 2027, Roblox headline quiz).
Blue TV studio with a rotating wire globe and light walls, the question is a BREAKING headline card, answers are 4 lower-third
rows, an ON AIR clock bar = timer, a scrolling ticker runs below, CONFIRMED! on the reveal. Music: newsbeat. Content: skins/_quiz4.py."""
from core import *
from skins._quiz4 import Quiz4, validate  # noqa: F401
NAME = "newsroom"; MUSIC = "newsbeat"; ACCENT = (230, 40, 50); SUB_Y = 1640
_BG = None; RED = (214, 28, 44)
TICK = "WHICH GAME IS IT?   •   COMMENT YOUR SCORE   •   GAMES REVIEW DONE   •   NEW QUIZ EVERY WEEK   •   "


def _bg():
    global _BG
    if _BG is None:
        img = toimg(radial((30, 96, 190), (6, 18, 54), 0.35, 1.2)); d = ImageDraw.Draw(img)
        for x in range(-400, SW, 150): d.polygon([(x, 0), (x + 46, 0), (x + 446, 1500), (x + 400, 1500)], fill=(26, 78, 160, 255))
        d.polygon([(0, 1720), (SW, 1680), (SW, SH), (0, SH)], fill=(10, 22, 56, 255)); _BG = img
    return _BG


class Skin(Quiz4):
    C2 = (255, 222, 70); GLOW = (4, 14, 50); WHY_Y = 1500
    BOXES = [[60, 840, 1020, 975], [60, 995, 1020, 1130], [60, 1150, 1020, 1285], [60, 1305, 1020, 1440]]

    def bg(self, t):
        img = _bg().copy(); lay, d = layer(); cx, cy, R = 540, 560, 420
        for k in range(8): w = R * math.cos((t * 0.35 + k * math.pi / 8) % math.pi); d.ellipse([cx - abs(w), cy - R, cx + abs(w), cy + R], outline=(140, 200, 255, 90), width=4)
        for k in range(-3, 4): y = cy + k * 105; w = math.sqrt(max(0, R * R - (k * 105) ** 2)); d.line([(cx - w, y), (cx + w, y)], fill=(140, 200, 255, 90), width=4)
        d.rectangle([0, 1740, SW, 1820], fill=(255, 255, 255, 255)); img.alpha_composite(lay)
        im = text_el(TICK * 2, INTER_BL, 44, color=(20, 30, 70), glow=None)[0]; half = (im.width - 92) / 2; x = int((t * 170) % half) + 46; img.alpha_composite(im.crop((x, 0, x + SW, im.height)), (0, int(1780 - im.height / 2)))
        return img

    def question(self, img, q, a, i, lab, lt):
        card(img, [50, 270, 470, 350], RED, a, outline=(255, 255, 255), w=5, r=8, shadow=False); putv(img, text_el("BREAKING NEWS", ANTON, 52, glow=None), 260, 306, a * (1 if int(lt * 3) % 2 == 0 else 0.75))
        card(img, [480, 270, 860, 350], self.LEVEL_COL[lab], a, outline=(255, 255, 255), w=5, r=8, shadow=False); putv(img, text_el(f"{i + 1}/{self.n}  •  {lab}", INTER_BL, 38, glow=None), 670, 309, a)
        x = -1000 * (1 - ease(lt / 0.35)); card(img, [50 + x, 362, 1030 + x, 660], (250, 250, 255), a, outline=RED, w=8, r=10); mfit(img, q, SW / 2 + x, 508, a, 74, 880, lh=1.18, fp=ANTON, color=(16, 24, 60), glow=None)

    def option(self, img, k, b, txt, a, state, rp, t):
        if txt == "?": b = self.BOXES[k]
        lay, d = layer(); al = int(255 * a * (0.42 if state == 2 else 1)); c = (24, 60, 150) if state != 1 else (24, 160, 84)
        d.polygon([(b[0], b[1]), (b[2] - 40, b[1]), (b[2], b[3]), (b[0], b[3])], fill=c + (al,)); d.polygon([(b[0], b[1]), (b[0] + 130, b[1]), (b[0] + 165, b[3]), (b[0], b[3])], fill=((255, 222, 70) if state != 1 else (255, 255, 255)) + (al,))
        d.line([(b[0], b[3]), (b[2], b[3])], fill=(255, 255, 255, al), width=6); img.alpha_composite(lay); y = (b[1] + b[3]) / 2 - 2
        putv(img, text_el("ABCD"[k], ANTON, 82, color=(16, 24, 60), glow=None), b[0] + 70, y, al / 255); putv(img, fit(txt.replace("\n", " "), ANTON, 74, 700, glow=(4, 14, 50), glow_r=6), 600, y, al / 255)

    def timer(self, img, p, a, lt):
        lay, d = layer(); al = int(255 * a); d.rounded_rectangle([60, 715, 1020, 795], radius=12, fill=(8, 14, 40, al), outline=(255, 255, 255, al), width=4); d.rectangle([420, 742, 420 + 570 * (1 - min(1, p)), 768], fill=(255, 222, 70, al))
        if int(lt * 2) % 2 == 0 or p >= 1: d.ellipse([84, 740, 114, 770], fill=(255, 50, 60, al))
        img.alpha_composite(lay); putv(img, text_el(f"ON AIR 0:0{max(0, 5 - int(p * 5)) if p < 1 else 0}", ANTON, 46, glow=None), 260, 753, a)

    def reveal_fx(self, img, lt, b, ra):
        putv(img, text_el("CONFIRMED!", ANTON, 76, color=(90, 255, 150), glow=(0, 30, 20), glow_r=10), 780, 753, ra, 1.3 - 0.3 * ease(lt / 0.2))

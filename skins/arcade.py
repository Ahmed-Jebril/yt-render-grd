"""Skin "arcade": retro arcade cabinet quiz (first used: Sun 3 Jan 2027, Call of Duty quiz).
Dark arcade room with a neon perspective grid floor, the question on a CRT screen with scanlines, answers on 4 big
arcade buttons (red, blue, green, yellow), timer = 5 coins draining from a CREDITS slot with a blinking INSERT COIN,
the right button lights up with "+1000 HIGH SCORE!", the rest go grey. Music: dnb. Content: see skins/_quiz4.py."""
import math
import numpy as np
from PIL import ImageDraw
from core import *
from skins._quiz4 import Quiz4, validate  # noqa: F401

NAME = "arcade"
MUSIC = "dnb"
ACCENT = (255, 60, 200)
SUB_Y = 1560
NEON = (255, 60, 200); CY = (40, 230, 255)
BTN = [(230, 50, 60), (50, 110, 240), (40, 190, 90), (240, 200, 40)]
_BG = None


def room_bg():
    global _BG
    if _BG is None:
        img = toimg(radial((40, 10, 60), (5, 2, 12), 0.35, 1.2)); d = ImageDraw.Draw(img)
        hy = 1450
        for k in range(-12, 13):
            d.line([(SW / 2 + k * 40, hy), (SW / 2 + k * 260, SH)], fill=NEON + (255,), width=3)
        for j in range(10):
            y = hy + (SH - hy) * (j / 9) ** 1.8; d.line([(0, y), (SW, y)], fill=NEON + (255,), width=3)
        d.rectangle([0, hy - 6, SW, hy], fill=CY + (255,))
        # CRT screen frame
        d.rounded_rectangle([40, 250, 1040, 720], radius=40, fill=(25, 25, 35, 255), outline=(80, 80, 100, 255), width=10)
        d.rounded_rectangle([70, 280, 1010, 690], radius=30, fill=(10, 30, 25, 255))
        for y in range(282, 690, 6): d.line([(72, y), (1008, y)], fill=(0, 0, 0, 90), width=2)
        _BG = img
    return _BG


class Skin(Quiz4):
    C1 = (255, 255, 255); C2 = CY; GLOW = NEON
    BOXES = [[80, 790, 525, 1080], [555, 790, 1000, 1080], [80, 1120, 525, 1410], [555, 1120, 1000, 1410]]

    def bg(self, t):
        return room_bg().copy()

    def question(self, img, q, a, i, lab, lt):
        putv(img, text_el(f"LEVEL {i + 1}-{self.n}  •  {lab}", INTER_BL, 38, color=self.LEVEL_COL[lab], glow=None), 330, 330, a)
        mfit(img, q, SW / 2, 500, a, 62, 880, fp=INTER_BL, color=(120, 255, 170), glow=(0, 80, 40), glow_r=8)

    def option(self, img, k, b, txt, a, state, rp, t):
        col = BTN[k] if state != 2 else (90, 90, 100)
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        lay, d = layer(); al = int(255 * a)
        push = 8 if state == 1 and int(t * 6) % 2 == 0 else 0
        d.rounded_rectangle([b[0], b[1] + 20, b[2], b[3]], radius=40, fill=tuple(int(v * 0.5) for v in col) + (al,))
        d.rounded_rectangle([b[0], b[1] + push, b[2], b[3] - 20 + push], radius=40, fill=col + (al,), outline=(255, 255, 255, int(al * (1 if state == 1 else 0.3))), width=8 if state == 1 else 3)
        d.ellipse([b[0] + 30, b[1] + 25 + push, b[0] + 90, b[1] + 55 + push], fill=(255, 255, 255, int(90 * a)))
        img.alpha_composite(lay)
        mfit(img, txt, cx, cy - 10 + push, a * (0.5 if state == 2 else 1), 60, b[2] - b[0] - 60, fp=ANTON, color=(255, 255, 255), glow=(0, 0, 0), glow_r=6)

    def timer(self, img, p, a, lt):
        left = 5 - min(5, int(p * 5)) if p < 1 else 0
        lay, d = layer(); al = int(255 * a)
        for k in range(5):
            x = 760 + k * 50; y = 745
            if k < left: d.ellipse([x - 20, y - 20, x + 20, y + 20], fill=(255, 200, 40, al), outline=(160, 110, 0, al), width=4)
            else: d.ellipse([x - 20, y - 20, x + 20, y + 20], outline=(120, 120, 140, int(al * 0.6)), width=3)
        img.alpha_composite(lay)
        blink = 1.0 if int(lt * 3) % 2 == 0 else 0.35
        putv(img, text_el("INSERT COIN", INTER_BL, 38, color=CY, glow=None), 330, 745, a * blink)

    def reveal_fx(self, img, lt, b, ra):
        cx = (b[0] + b[2]) / 2
        putv(img, text_el("+1000 HIGH SCORE!", ANTON, 66, color=(255, 230, 60), glow=NEON, glow_r=12), SW / 2, 1465 - 20 * ease(lt / 0.4), ra, 1.3 - 0.3 * ease(lt / 0.2))

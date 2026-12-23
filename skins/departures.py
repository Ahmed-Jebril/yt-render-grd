"""Skin "departures": train-station departure board quiz (first used: Mon 4 Jan 2027, EA FC quiz).
Station hall with a black split-flap board: the question flips in letter by letter in yellow, answers are 4 PLATFORM rows,
timer = "DEPARTS IN 0:05" clock with a sweeping station clock, the right row turns green BOARDING, the others red CANCELLED.
Music: funk. Content: see skins/_quiz4.py."""
import math
import numpy as np
from PIL import ImageDraw
from core import *
from skins._quiz4 import Quiz4, validate  # noqa: F401

NAME = "departures"
MUSIC = "funk"
ACCENT = (255, 200, 0)
SUB_Y = 1560
AMB = (255, 200, 0); OKG = (60, 210, 100); BAD = (230, 60, 60)
_BG = None


def hall_bg():
    global _BG
    if _BG is None:
        yy = np.linspace(0, 1, SH, dtype=np.float32)[:, None, None]
        a = np.array((70, 80, 95), np.float32) * (1 - yy) + np.array((35, 38, 48), np.float32) * yy
        img = toimg(np.repeat(a, SW, 1)); d = ImageDraw.Draw(img)
        for x in range(-200, SW + 200, 180): d.arc([x, -300, x + 360, 300], 0, 180, fill=(110, 120, 135, 255), width=10)   # roof arches
        d.rounded_rectangle([30, 240, 1050, 1450], radius=24, fill=(15, 15, 18, 255), outline=(90, 90, 100, 255), width=10)
        d.rectangle([0, 1470, SW, SH], fill=(60, 60, 66, 255))
        d.rectangle([0, 1470, SW, 1490], fill=AMB + (255,))
        _BG = img
    return _BG


def flap_text(img, txt, cx, cy, a, size, maxw, p, color=AMB):
    """split-flap reveal: letters after position p*len show a flipping glyph"""
    n = max(1, len(txt)); k = int(p * n)
    shown = txt[:k] + "".join("-" if ch not in " \n" else ch for ch in txt[k:k + 2]) + "".join(" " if ch != "\n" else "\n" for ch in txt[k + 2:])
    mfit(img, shown, cx, cy, a, size, maxw, fp=ANTON, color=color, glow=None)


class Skin(Quiz4):
    C1 = (255, 255, 255); C2 = AMB; GLOW = (0, 0, 0)
    BOXES = [[60, 760, 1020, 905], [60, 925, 1020, 1070], [60, 1090, 1020, 1235], [60, 1255, 1020, 1400]]

    def bg(self, t):
        return hall_bg().copy()

    def question(self, img, q, a, i, lab, lt):
        putv(img, text_el(f"SERVICE {i + 1}/{self.n}  •  {lab}", INTER_BL, 36, color=self.LEVEL_COL[lab], glow=None), 330, 300, a)
        flap_text(img, q.upper(), SW / 2, 470, a, 66, 900, min(1, lt / 0.8))

    def option(self, img, k, b, txt, a, state, rp, t):
        lay, d = layer(); al = int(255 * a)
        d.rectangle(b, fill=(28, 28, 32, al))
        for x in range(b[0] + 10, b[2], 52): d.line([(x, b[1] + 6), (x, b[3] - 6)], fill=(10, 10, 12, al), width=2)
        d.line([(b[0], (b[1] + b[3]) / 2), (b[2], (b[1] + b[3]) / 2)], fill=(0, 0, 0, al), width=3)
        img.alpha_composite(lay)
        putv(img, text_el(f"PLATFORM {k + 1}", INTER_BL, 30, color=(170, 170, 180), glow=None), b[0] + 120, (b[1] + b[3]) / 2, a)
        col = OKG if state == 1 else (BAD if state == 2 else AMB)
        putv(img, fit(txt.replace("\n", " ").upper(), ANTON, 64, 520, color=col, glow=None), b[0] + 520, (b[1] + b[3]) / 2, a * (0.55 if state == 2 else 1))
        if state:
            tag = "BOARDING" if state == 1 else "CANCELLED"
            putv(img, text_el(tag, INTER_BL, 34, color=col, glow=None), b[2] - 110, (b[1] + b[3]) / 2, a * min(1, rp * 2))

    def timer(self, img, p, a, lt):
        s = max(0, 5 - int(p * 5)) if p < 1 else 0
        putv(img, text_el(f"DEPARTS IN 0:0{s}", ANTON, 46, color=AMB, glow=None), 820, 680, a)
        lay, d = layer(); al = int(255 * a); cx, cy, r = 160, 680, 42   # small station clock, hand sweeps once per round
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(245, 245, 240, al), outline=(20, 20, 20, al), width=5)
        an = -math.pi / 2 + 2 * math.pi * p
        d.line([(cx, cy), (cx + 32 * math.cos(an), cy + 32 * math.sin(an))], fill=(200, 30, 30, al), width=5)
        img.alpha_composite(lay)

    def reveal_fx(self, img, lt, b, ra):
        lay, d = layer()
        d.rectangle([b[0] - 6, b[1] - 6, b[2] + 6, b[3] + 6], outline=OKG + (int(255 * ra),), width=6)
        img.alpha_composite(lay)

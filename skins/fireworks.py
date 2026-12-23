"""Skin "fireworks": New Year's Eve rooftop quiz (first used: Fri 1 Jan 2027, GTA New Year quiz).
Night city skyline with lit windows, fireworks bursting over it, answers on 4 gold-framed marquee panels,
a glowing ball drops down a pole on the right = timer ("COUNTDOWN 5..0"), the right panel lights gold with a firework burst
behind it, wrong panels go dark. Music: trap. Content: see skins/_quiz4.py ("answer" = right option)."""
import math
import numpy as np
from PIL import ImageDraw
from core import *
from skins._quiz4 import Quiz4, validate  # noqa: F401

NAME = "fireworks"
MUSIC = "trap"
ACCENT = (255, 200, 60)
SUB_Y = 1560
GOLD = (255, 200, 60); NAVY = (10, 14, 40)
FW_COLS = [(255, 80, 120), (80, 200, 255), (255, 210, 80), (160, 255, 120), (200, 120, 255)]
_BG = None


def sky_bg():
    global _BG
    if _BG is None:
        yy = np.linspace(0, 1, SH, dtype=np.float32)[:, None, None]
        a = np.array((8, 10, 35), np.float32) * (1 - yy) + np.array((60, 25, 80), np.float32) * yy
        a = np.repeat(a, SW, 1)
        img = toimg(a); d = ImageDraw.Draw(img)
        rng = np.random.default_rng(11)
        for _ in range(140):
            x, y = rng.integers(0, SW), rng.integers(0, 900); r = rng.integers(1, 3)
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, int(rng.integers(90, 220))))
        x = 0
        while x < SW:
            w = int(rng.integers(90, 190)); h = int(rng.integers(250, 620)); top = 1920 - 300 - h + 300
            d.rectangle([x, top, x + w, SH], fill=(14, 16, 34, 255))
            for wy in range(top + 25, SH - 40, 42):
                for wx in range(x + 15, x + w - 20, 34):
                    if rng.random() < 0.45: d.rectangle([wx, wy, wx + 14, wy + 20], fill=(255, 220, 140, int(rng.integers(120, 230))))
            x += w + int(rng.integers(4, 20))
        d.rectangle([0, 1480, SW, SH], fill=(10, 10, 24, 255))
        d.rectangle([0, 1470, SW, 1490], fill=(40, 40, 70, 255))
        _BG = img
    return _BG


def burst(img, cx, cy, p, col, n=18, rad=160, a=1.0):
    if p <= 0 or p >= 1: return
    lay, d = layer(); al = int(255 * a * (1 - p) ** 0.7)
    for k in range(n):
        an = 2 * math.pi * k / n; r = rad * ease(p)
        x, y = cx + r * math.cos(an), cy + r * math.sin(an) + 60 * p * p
        x2, y2 = cx + r * 0.75 * math.cos(an), cy + r * 0.75 * math.sin(an) + 60 * p * p
        d.line([(x2, y2), (x, y)], fill=col + (al,), width=5)
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(255, 255, 255, al))
    img.alpha_composite(lay)


class Skin(Quiz4):
    C1 = (255, 255, 255); C2 = GOLD; GLOW = (120, 40, 140)

    def question(self, img, q, a, i, lab, lt):
        col = self.LEVEL_COL[lab]
        card(img, [80, 270, 640, 340], col, a, outline=(20, 20, 30), w=4, r=12, shadow=False)
        putv(img, text_el(f"ROUND {i + 1}/{self.n}  •  {lab}", INTER_BL, 38, glow=None), 360, 305, a, 1.2 - 0.2 * ease(lt / 0.3))
        mfit(img, q, 480, 480, a, 64, 780, fp=INTER_BL, color=self.TXT, glow=self.GLOW, glow_r=8)

    def bg(self, t):
        img = sky_bg().copy()
        for k in range(6):   # background fireworks, 2.2 s cycle, staggered
            ph = (t + k * 0.37) / 2.2; cyc = int(ph); p = ph - cyc
            rng = np.random.default_rng(cyc * 7 + k)
            burst(img, int(rng.integers(120, 960)), int(rng.integers(150, 900)), p, FW_COLS[(cyc + k) % 5], 16, int(rng.integers(90, 170)), 0.55)
        return img

    def option(self, img, k, b, txt, a, state, rp, t):
        lay, d = layer(); al = int(255 * a)
        on = state == 1; off = state == 2
        fill = (70, 50, 10) if on else ((25, 25, 40) if off else (30, 20, 60))
        d.rounded_rectangle([b[0] - 8, b[1] - 8, b[2] + 8, b[3] + 8], radius=26, fill=(GOLD if not off else (90, 80, 60)) + (al,))
        d.rounded_rectangle(b, radius=20, fill=fill + (al,))
        for j in range(12):   # marquee bulbs
            bx = b[0] + 20 + j * (b[2] - b[0] - 40) / 11
            lit = (int(t * 8) + j) % 2 == 0 or on
            for by in (b[1] + 16, b[3] - 16):
                d.ellipse([bx - 6, by - 6, bx + 6, by + 6], fill=((255, 240, 180) if lit and not off else (90, 80, 60)) + (al,))
        img.alpha_composite(lay)
        mfit(img, txt, (b[0] + b[2]) / 2, (b[1] + b[3]) / 2, a * (0.45 if off else 1), 60, b[2] - b[0] - 60, fp=ANTON,
             color=GOLD if on else (255, 255, 255), glow=None)

    def timer(self, img, p, a, lt):
        lay, d = layer(); al = int(255 * a); x = 1010
        d.rectangle([x - 5, 260, x + 5, 600], fill=(180, 180, 200, al))
        y = 280 + 300 * p
        d.ellipse([x - 26, y - 26, x + 26, y + 26], fill=(255, 230, 150, al), outline=(255, 255, 255, al), width=4)
        img.alpha_composite(lay)
        n = max(0, 5 - int(p * 5)) if p < 1 else 0
        putv(img, text_el(str(n), ANTON, 64, color=GOLD, glow=(0, 0, 0), glow_r=8), x - 70, y, a)

    def reveal_fx(self, img, lt, b, ra):
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        for j, col in enumerate(FW_COLS[:3]):
            burst(img, cx + (j - 1) * 140, b[1] - 30, (lt - j * 0.12) / 1.0, col, 20, 170, ra)
        putv(img, text_el("HAPPY NEW YEAR!", ANTON, 70, color=GOLD, glow=(120, 40, 140), glow_r=10), SW / 2, 1460, ra, 1.3 - 0.3 * ease(lt / 0.2))

    def outro_deco(self, img, lt):
        for j in range(4):
            burst(img, 200 + j * 230, 280 + (j % 2) * 100, ((lt - j * 0.3) % 1.6) / 1.6, FW_COLS[j], 22, 180, 0.9)

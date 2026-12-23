"""Skin "reef": underwater quiz (first used: Sat 2 Jan 2027, Minecraft quiz).
Deep-blue water with light rays, sandy floor, swaying kelp and rising bubbles; answers float in 4 big air bubbles;
timer = air bar of 10 bubbles that pop one by one ("AIR"); wrong bubbles pop on the reveal, the right one glows green.
Music: chip. Content: see skins/_quiz4.py."""
import math
import numpy as np
from PIL import ImageDraw
from core import *
from skins._quiz4 import Quiz4, validate  # noqa: F401

NAME = "reef"
MUSIC = "chip"
ACCENT = (80, 220, 255)
SUB_Y = 1560
AQUA = (80, 220, 255); GREEN = (90, 230, 120)
_BG = None


def sea_bg():
    global _BG
    if _BG is None:
        yy = np.linspace(0, 1, SH, dtype=np.float32)[:, None, None]
        a = np.array((30, 150, 200), np.float32) * (1 - yy) + np.array((5, 25, 70), np.float32) * yy
        img = toimg(np.repeat(a, SW, 1))
        lay, d = layer()
        for k in range(6):   # light rays
            x = 80 + k * 190
            d.polygon([(x, 0), (x + 70, 0), (x + 260, 1500), (x + 120, 1500)], fill=(255, 255, 255, 18))
        img.alpha_composite(lay); d = ImageDraw.Draw(img)
        d.ellipse([-200, 1450, SW + 200, 2300], fill=(194, 170, 110, 255))
        rng = np.random.default_rng(4)
        for _ in range(60):
            x, y = rng.integers(0, SW), rng.integers(1520, SH); d.ellipse([x - 4, y - 3, x + 4, y + 3], fill=(160, 140, 90, 255))
        _BG = img
    return _BG


class Skin(Quiz4):
    C1 = (255, 255, 255); C2 = (255, 225, 90); GLOW = (0, 40, 80)

    def bg(self, t):
        img = sea_bg().copy(); lay, d = layer()
        for k, x in enumerate((60, 150, 930, 1020)):   # kelp
            pts = [(x + 25 * math.sin(t * 1.3 + k + y / 120), 1900 - y) for y in range(0, 640, 40)]
            d.line(pts, fill=(40, 140, 70, 255), width=22)
        rng = np.random.default_rng(9)
        for k in range(26):   # rising bubbles
            x0 = rng.integers(20, SW - 20); sp = rng.uniform(90, 200); ph = rng.uniform(0, 30)
            y = 1900 - ((t + ph) * sp) % 2000; x = x0 + 12 * math.sin(t * 2 + k); r = rng.integers(5, 14)
            d.ellipse([x - r, y - r, x + r, y + r], outline=(220, 250, 255, 170), width=3)
        img.alpha_composite(lay)
        return img

    def option(self, img, k, b, txt, a, state, rp, t):
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2 + 10 * math.sin(t * 2.2 + k * 1.7)
        r = 175 if txt != "?" else 140
        if state == 2:
            r *= 1 + 0.25 * rp; a *= 1 - rp
            if a <= 0.01: return
        lay, d = layer(); al = int(255 * a)
        fill = (40, 140, 80) if state == 1 else (60, 170, 220)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill + (int(150 * a),), outline=((GREEN if state == 1 else (230, 250, 255)) + (al,)), width=8)
        d.ellipse([cx - r * 0.6, cy - r * 0.75, cx - r * 0.2, cy - r * 0.45], fill=(255, 255, 255, int(150 * a)))
        img.alpha_composite(lay)
        mfit(img, txt, cx, cy, a, 58, 2 * r - 60, fp=ANTON, color=(255, 255, 255), glow=(0, 40, 80), glow_r=6)

    def timer(self, img, p, a, lt):
        left = 10 - min(10, int(p * 10)) if p < 1 else 0
        putv(img, text_el("AIR", INTER_BL, 34, color=(255, 255, 255), glow=None), 735, 305, a)
        lay, d = layer(); al = int(255 * a)
        for k in range(10):
            x = 800 + k * 24; y = 305
            if k < left: d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=(200, 240, 255, al), outline=(255, 255, 255, al), width=2)
            else: d.ellipse([x - 4, y - 4, x + 4, y + 4], outline=(200, 240, 255, int(al * 0.4)), width=2)
        img.alpha_composite(lay)

    def reveal_fx(self, img, lt, b, ra):
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        lay, d = layer()
        for k in range(14):
            an = 2 * math.pi * k / 14; r = 190 + 120 * ease(lt / 0.8)
            x, y = cx + r * math.cos(an), cy + r * math.sin(an) - 80 * lt
            d.ellipse([x - 9, y - 9, x + 9, y + 9], outline=(255, 255, 255, int(255 * ra * max(0, 1 - lt / 1.0))), width=3)
        img.alpha_composite(lay)
        putv(img, text_el("CORRECT!", ANTON, 76, color=GREEN, glow=(0, 40, 20), glow_r=10), cx, cy - 210 if cy > 1100 else cy + 215, ra, 1.3 - 0.3 * ease(lt / 0.2))

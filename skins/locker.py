"""Skin "locker": ODD ONE OUT in a school hallway (first used: Mon 14 Dec 2026, Roblox Odd One Out).
Ported 1:1 from claude/toolkit/day14.py. 2x2 blue lockers with label plates, wall clock hand sweeps = timer,
odd locker turns red and swings open (ODD ONE!), the rest get green ticks. Music: poppunk.

content = {
  "game": "ROBLOX",                       # big red word in the intro
  "title": "ODD ONE OUT",                 # big blue line in the intro
  "tagline": "Spot it before the bell! 5/5?",
  "rounds": [ {"level": "EASY|MEDIUM|HARD|INSANE", "question": "line1\\nline2",
               "options": ["A", "B", "C", "D"], "odd": 0-3, "why": "one short line"} ],   # 3 to 5 rounds
  "outro": {"line1": "HOW MANY", "line2": "DID YOU SPOT?", "comment": "Comment your score _/5",
            "subscribe": "SUBSCRIBE FOR PART 2"}
}
Timeline marks (for voice "at"): intro, r1..rN (round start), r1.on (clock starts), r1.rev (reveal), out, end.
"""
import math
from PIL import ImageDraw
from core import *

NAME = "locker"
MUSIC = "poppunk"
ACCENT = (60, 110, 190)      # subtitle pill outline (locker blue)
SUB_Y = 1560
LEVELS = ("EASY", "MEDIUM", "HARD", "INSANE")

WALL = (235, 225, 200); FLOOR = (170, 120, 80); LBLU = (60, 110, 190); LBLD = (35, 70, 130); OK = (60, 190, 90); BAD = (225, 50, 50)
L_INTRO, L_STEP, L_OUT = 2.4, 7.6, 4.6
L_ON, L_REV = 1.0, 6.4
LB = [[90, 600, 525, 1120], [555, 600, 990, 1120], [90, 1150, 525, 1670], [555, 1150, 990, 1670]]

_BG = None
def hall_bg():
    global _BG
    if _BG is None:
        a = radial((245, 238, 215), (200, 185, 150), 0.4, 1.2)
        img = toimg(a); d = ImageDraw.Draw(img)
        d.rectangle([0, 0, SW, 120], fill=(250, 248, 240, 255))
        for x in range(60, SW, 330): d.rectangle([x, 30, x + 220, 80], fill=(255, 255, 235, 255))   # ceiling lights
        d.rectangle([0, 1700, SW, SH], fill=FLOOR + (255,))
        for x in range(0, SW, 120): d.line([(x, 1700), (x - 80, SH)], fill=(150, 100, 65, 255), width=3)
        d.rectangle([0, 1680, SW, 1700], fill=(120, 80, 50, 255))
        _BG = img
    return _BG


def locker(img, b, label, a, state=0, op=0.0):
    """state 0 normal, 1 correct-belongs (green tick), 2 odd (red, door open by op)"""
    lay, d = layer(); al = int(255 * a)
    x0, y0, x1, y1 = b
    d.rectangle([x0 - 6, y0 - 6, x1 + 6, y1 + 6], fill=(60, 60, 70, al))
    d.rectangle([x0, y0, x1, y1], fill=(25, 25, 35, al))
    col = BAD if state == 2 else LBLU; dk = (140, 30, 30) if state == 2 else LBLD
    w = (x1 - x0) * (1 - 0.75 * op)
    d.rectangle([x0, y0, x0 + w, y1], fill=col + (al,), outline=dk + (al,), width=6)
    if w > 120:
        for k in range(4): d.rectangle([x0 + 40, y0 + 30 + k * 22, x0 + w - 40, y0 + 40 + k * 22], fill=dk + (al,))
        d.rounded_rectangle([x0 + w - 50, (y0 + y1) / 2 - 40, x0 + w - 30, (y0 + y1) / 2 + 40], radius=8, fill=(200, 200, 210, al))
        d.rounded_rectangle([x0 + 30, y0 + 160, x0 + w - 30, y0 + 360], radius=12, fill=(250, 248, 235, al), outline=(40, 40, 50, al), width=4)
    img.alpha_composite(lay)
    if w > 120:
        mfit(img, label, x0 + w / 2, y0 + 260, a, 56, w - 90, fp=ANTON, color=(30, 30, 40), glow=None)
    else:
        mfit(img, label, (x0 + x1) / 2 + 40, (y0 + y1) / 2, a, 50, (x1 - x0) * 0.7, fp=ANTON, color=(255, 230, 120), glow=None)
    if state == 1:
        putv(img, text_el("✓", INTER_BL, 120, color=OK, glow=(255, 255, 255), glow_r=6), x0 + w / 2, y1 - 110, a)


def clock(img, p, a, cx=880, cy=440):
    lay, d = layer(); al = int(255 * a)
    d.ellipse([cx - 95, cy - 95, cx + 95, cy + 95], fill=(255, 255, 255, al), outline=(30, 30, 40, al), width=10)
    d.pieslice([cx - 80, cy - 80, cx + 80, cy + 80], -90, -90 + 360 * p, fill=(255, 120, 100, int(150 * a)))
    for k in range(12):
        an = k * math.pi / 6
        d.line([(cx + 70 * math.cos(an), cy + 70 * math.sin(an)), (cx + 82 * math.cos(an), cy + 82 * math.sin(an))], fill=(30, 30, 40, al), width=4)
    an = -math.pi / 2 + 2 * math.pi * p; d.line([(cx, cy), (cx + 70 * math.cos(an), cy + 70 * math.sin(an))], fill=(200, 30, 30, al), width=8)
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(30, 30, 40, al))
    img.alpha_composite(lay)


def validate(c):
    err = []
    for k in ("game", "title", "tagline", "rounds", "outro"):
        if k not in c: err.append(f"content.{k} missing")
    rs = c.get("rounds", [])
    if not 3 <= len(rs) <= 5: err.append("content.rounds: need 3 to 5 rounds")
    for i, r in enumerate(rs):
        if r.get("level") not in LEVELS: err.append(f"round {i + 1}: level must be one of {LEVELS}")
        if len(r.get("options", [])) != 4: err.append(f"round {i + 1}: need exactly 4 options")
        if r.get("odd") not in (0, 1, 2, 3): err.append(f"round {i + 1}: odd must be 0-3")
        for k in ("question", "why"):
            if not r.get(k): err.append(f"round {i + 1}: {k} missing")
    for k in ("line1", "line2", "comment", "subscribe"):
        if k not in c.get("outro", {}): err.append(f"content.outro.{k} missing")
    return err


class Skin:
    def __init__(self, c):
        self.c = c; self.n = len(c["rounds"])
        self.duration = round(L_INTRO + L_STEP * self.n + L_OUT, 3)
        self.st = [L_INTRO + i * L_STEP for i in range(self.n)]

    def marks(self):
        m = {"intro": 0.0, "out": self.duration - L_OUT, "end": self.duration}
        for i, s in enumerate(self.st):
            m[f"r{i + 1}"] = s; m[f"r{i + 1}.on"] = s + L_ON; m[f"r{i + 1}.rev"] = s + L_REV
        return m

    def cues(self):
        st = self.st
        return {"whoosh": st, "tick": [s + L_ON + k * (L_REV - L_ON) / 5 for s in st for k in range(5)],
                "hit": [s + L_REV for s in st], "big": [st[-1] + L_REV], "end": [self.duration - L_OUT]}

    def preview_times(self):
        return [1.0, self.st[0] + 3.0, self.st[1] + 6.8, self.st[-1] + 6.8, self.duration - 2.0]

    def draw(self, t):
        c = self.c; o = c["outro"]
        img = hall_bg().copy()
        ph, i, lt = seq(t, L_INTRO, L_STEP, self.n)
        if ph == "intro":
            putv(img, text_el(c["game"], ANTON, 190, color=BAD, glow=None), SW / 2, 380, fade(t, L_INTRO, 0, 0.1, 0.3), 1.15 - 0.15 * ease(t / 0.3))
            putv(img, text_el(c["title"], ANTON, 160, color=LBLD, glow=None), SW / 2, 580, fade(t, L_INTRO, 0.1, 0.12, 0.3), 1.2 - 0.2 * ease((t - 0.1) / 0.3))
            putv(img, text_el(c["tagline"], INTER_BL, 54, color=(40, 40, 50), glow=None), SW / 2, 740, fade(t, L_INTRO, 0.5, 0.2, 0.3))
            for k in range(4):
                b = LB[k]
                locker(img, [b[0], b[1] + 350, b[2], b[3] + 350] if k >= 2 else [b[0], b[1] + 300, b[2], b[3] + 300], "?", fade(t, L_INTRO, 0.3 + k * 0.08, 0.15, 0.3))
        elif ph == "q":
            r = c["rounds"][i]; lab, q, opts, odd, why = r["level"], r["question"], r["options"], r["odd"], r["why"]
            a = fade(lt, L_STEP, 0, 0.15, 0.25)
            p = qphase(lt, L_ON, L_REV); rev = lt >= L_REV
            col = {"EASY": OK, "MEDIUM": (230, 160, 20), "HARD": (240, 110, 30), "INSANE": BAD}[lab]
            card(img, [80, 170, 700, 250], col, a, outline=(30, 30, 40), w=5, r=12, shadow=False)
            putv(img, text_el(f"ROUND {i + 1}/{self.n}  •  {lab}", INTER_BL, 42, glow=None), 390, 210, a, 1.2 - 0.2 * ease(lt / 0.3))
            mfit(img, q, 400, 420, a, 60, 600, fp=INTER_BL, color=(30, 30, 40), glow=None)
            clock(img, p if not rev else 1, a)
            for k, opt in enumerate(opts):
                oa = fade(lt, L_STEP, 0.5 + k * 0.08, 0.15, 0.25)
                if oa <= 0: continue
                st = 0 if not rev else (2 if k == odd else 1)
                op = ease(min(1, (lt - L_REV) / 0.4)) if (rev and k == odd) else 0
                locker(img, LB[k], opt, oa, st, op)
            if rev:
                ra = fade(lt, L_STEP, L_REV, 0.1, 0.25); b = LB[odd]
                putv(img, text_el("ODD ONE!", ANTON, 100, color=BAD, glow=(255, 255, 255), glow_r=8), (b[0] + b[2]) / 2 + 40, b[1] + 90, ra, 1.4 - 0.4 * ease((lt - L_REV) / 0.2))
                card(img, [70, 520, 1010, 590], (30, 30, 40), ra, outline=BAD, w=4, r=14, shadow=False)
                putv(img, fit(why, INTER_BL, 38, 900, glow=None), SW / 2, 555, ra)
        else:
            putv(img, text_el(o["line1"], ANTON, 170, color=LBLD, glow=None), SW / 2, 480, fade(lt, L_OUT, 0, 0.25, 0.6))
            putv(img, text_el(o["line2"], ANTON, 150, color=BAD, glow=None), SW / 2, 660, fade(lt, L_OUT, 0.2, 0.25, 0.6))
            putv(img, text_el(o["comment"], INTER_BL, 52, color=(40, 40, 50), glow=None), SW / 2, 810, fade(lt, L_OUT, 0.5, 0.25, 0.6))
            sa = fade(lt, L_OUT, 0.9, 0.25, 0.6)
            card(img, [170, 910, 910, 1030], BAD, sa, outline=(30, 30, 40), w=6, r=16)
            putv(img, text_el(o["subscribe"], INTER_BL, 50, glow=None), SW / 2, 970, sa)
        brand(img)
        return img

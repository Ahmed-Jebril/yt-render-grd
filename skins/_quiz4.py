"""Shared base for 4-answer quiz skins (fireworks, reef, arcade, departures; first used Jan 2027).
Same timeline as locker: 2.4 s intro, 7.6 s per round (timer 1.0-6.4 s, reveal at 6.4 s), 4.6 s outro -> 5 rounds = 45.0 s.
The intro card is fully drawn from frame 1 (the challenge is on screen at once, no fade-in).

content = {
  "game": "GTA",                          # big accent word in the intro
  "title": "NEW YEAR QUIZ",               # second intro line
  "tagline": "Only real fans get 5/5!",
  "rounds": [ {"level": "EASY|MEDIUM|HARD|INSANE", "question": "line1\\nline2",
               "options": ["A", "B", "C", "D"], "answer": 0-3, "why": "one short line"} ],   # 3 to 5 rounds
  "outro": {"line1": "HOW MANY", "line2": "DID YOU GET?", "comment": "Comment your score _/5",
            "subscribe": "SUBSCRIBE FOR PART 2"}
}
Timeline marks (for voice "at"): intro, r1..rN (round start), r1.on (timer starts), r1.rev (reveal), out, end.
A skin subclass draws: bg(t), intro_deco(img, t), question(img, q, a, i, lab), option(img, k, box, txt, a, state, rp, t),
timer(img, p, a, lt), reveal_fx(img, lt, box, ra), outro_deco(img, lt).  state: 0 open, 1 right, 2 wrong. rp = reveal progress.
"""
from core import *

LEVELS = ("EASY", "MEDIUM", "HARD", "INSANE")
Q_INTRO, Q_STEP, Q_OUT = 2.4, 7.6, 4.6
Q_ON, Q_REV = 1.0, 6.4


def validate(c):
    err = []
    for k in ("game", "title", "tagline", "rounds", "outro"):
        if k not in c: err.append(f"content.{k} missing")
    rs = c.get("rounds", [])
    if not 3 <= len(rs) <= 5: err.append("content.rounds: need 3 to 5 rounds")
    for i, r in enumerate(rs):
        if r.get("level") not in LEVELS: err.append(f"round {i + 1}: level must be one of {LEVELS}")
        if len(r.get("options", [])) != 4: err.append(f"round {i + 1}: need exactly 4 options")
        if r.get("answer") not in (0, 1, 2, 3): err.append(f"round {i + 1}: answer must be 0-3")
        for k in ("question", "why"):
            if not r.get(k): err.append(f"round {i + 1}: {k} missing")
    for k in ("line1", "line2", "comment", "subscribe"):
        if k not in c.get("outro", {}): err.append(f"content.outro.{k} missing")
    return err


class Quiz4:
    BOXES = [[80, 760, 525, 1060], [555, 760, 1000, 1060], [80, 1110, 525, 1410], [555, 1110, 1000, 1410]]
    SHADOW = True              # False on light backgrounds: no dark blur behind headline text
    WHY_Y = 675                # centre of the one-line explanation bar shown on the reveal
    C1 = (255, 255, 255); C2 = (255, 200, 60); TXT = (255, 255, 255); GLOW = (0, 0, 0)
    LEVEL_COL = {"EASY": (60, 190, 90), "MEDIUM": (230, 170, 20), "HARD": (240, 110, 30), "INSANE": (225, 50, 50)}

    def __init__(self, c):
        self.c = c; self.n = len(c["rounds"])
        self.duration = round(Q_INTRO + Q_STEP * self.n + Q_OUT, 3)
        self.st = [Q_INTRO + i * Q_STEP for i in range(self.n)]

    def marks(self):
        m = {"intro": 0.0, "out": self.duration - Q_OUT, "end": self.duration}
        for i, s in enumerate(self.st):
            m[f"r{i + 1}"] = s; m[f"r{i + 1}.on"] = s + Q_ON; m[f"r{i + 1}.rev"] = s + Q_REV
        return m

    def cues(self):
        st = self.st
        return {"whoosh": st, "tick": [s + Q_ON + k * (Q_REV - Q_ON) / 5 for s in st for k in range(5)],
                "hit": [s + Q_REV for s in st], "big": [st[-1] + Q_REV], "end": [self.duration - Q_OUT]}

    def preview_times(self):
        return [0.0, self.st[0] + 3.0, self.st[1] + 6.9, self.st[-1] + 6.9, self.duration - 2.0]

    # ---- hooks (override) ----
    def bg(self, t): raise NotImplementedError
    def intro_deco(self, img, t): pass
    def option(self, img, k, b, txt, a, state, rp, t): raise NotImplementedError
    def timer(self, img, p, a, lt): pass
    def reveal_fx(self, img, lt, b, ra): pass
    def outro_deco(self, img, lt): pass
    def question(self, img, q, a, i, lab, lt):
        col = self.LEVEL_COL[lab]
        card(img, [80, 270, 640, 340], col, a, outline=(20, 20, 30), w=4, r=12, shadow=False)
        putv(img, text_el(f"ROUND {i + 1}/{self.n}  •  {lab}", INTER_BL, 38, glow=None), 360, 305, a, 1.2 - 0.2 * ease(lt / 0.3))
        mfit(img, q, SW / 2, 470, a, 64, 940, fp=INTER_BL, color=self.TXT, glow=self.GLOW, shadow=self.SHADOW, glow_r=8)

    def draw(self, t):
        c = self.c; o = c["outro"]
        img = self.bg(t)
        ph, i, lt = seq(t, Q_INTRO, Q_STEP, self.n)
        if ph == "intro":
            ti = max(t, 1.0)
            self.intro_deco(img, t)
            putv(img, text_el(c["game"], ANTON, 200, color=self.C2, glow=self.GLOW, shadow=self.SHADOW, glow_r=18), SW / 2, 420, fade(ti, Q_INTRO, 0, 0.1, 0.3))
            putv(img, fit(c["title"], ANTON, 150, 980, color=self.C1, glow=self.GLOW, shadow=self.SHADOW, glow_r=14), SW / 2, 610, fade(ti, Q_INTRO, 0.1, 0.12, 0.3))
            putv(img, fit(c["tagline"], INTER_BL, 54, 960, color=self.C1, glow=self.GLOW, shadow=self.SHADOW, glow_r=8), SW / 2, 760, fade(ti, Q_INTRO, 0.4, 0.2, 0.3))
            for k in range(4):
                b = self.BOXES[k]
                self.option(img, k, [b[0], b[1] + 140, b[2], b[3] + 80], "?", fade(ti, Q_INTRO, 0.3 + k * 0.08, 0.12, 0.3), 0, 0, t)
        elif ph == "q":
            r = c["rounds"][i]
            a = fade(lt, Q_STEP, 0, 0.15, 0.25); p = qphase(lt, Q_ON, Q_REV); rev = lt >= Q_REV
            rp = ease(min(1, (lt - Q_REV) / 0.5)) if rev else 0.0
            self.question(img, r["question"], a, i, r["level"], lt)
            self.timer(img, p if not rev else 1.0, a, lt)
            for k, opt in enumerate(r["options"]):
                oa = fade(lt, Q_STEP, 0.4 + k * 0.08, 0.12, 0.25)
                if oa <= 0: continue
                st = 0 if not rev else (1 if k == r["answer"] else 2)
                self.option(img, k, self.BOXES[k], opt, oa, st, rp, t)
            if rev:
                ra = fade(lt, Q_STEP, Q_REV, 0.1, 0.25)
                self.reveal_fx(img, lt - Q_REV, self.BOXES[r["answer"]], ra)
                card(img, [70, self.WHY_Y - 35, 1010, self.WHY_Y + 35], (20, 20, 30), ra, outline=self.C2, w=4, r=14, shadow=False)
                putv(img, fit(r["why"], INTER_BL, 38, 900, glow=None), SW / 2, self.WHY_Y, ra)
        else:
            self.outro_deco(img, lt)
            putv(img, text_el(o["line1"], ANTON, 170, color=self.C1, glow=self.GLOW, shadow=self.SHADOW, glow_r=14), SW / 2, 480, fade(lt, Q_OUT, 0, 0.25, 0.6))
            putv(img, fit(o["line2"], ANTON, 150, 980, color=self.C2, glow=self.GLOW, shadow=self.SHADOW, glow_r=16), SW / 2, 660, fade(lt, Q_OUT, 0.2, 0.25, 0.6))
            putv(img, fit(o["comment"], INTER_BL, 52, 960, color=self.C1, glow=self.GLOW, shadow=self.SHADOW, glow_r=8), SW / 2, 810, fade(lt, Q_OUT, 0.5, 0.25, 0.6))
            sa = fade(lt, Q_OUT, 0.9, 0.25, 0.6)
            card(img, [170, 910, 910, 1030], (225, 40, 40), sa, outline=(20, 20, 30), w=6, r=16)
            putv(img, text_el(o["subscribe"], INTER_BL, 50, glow=None), SW / 2, 970, sa)
        brand(img)
        return img

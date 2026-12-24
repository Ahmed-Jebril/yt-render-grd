"""Shared base for A-or-B skins (Would You Rather / This or That; first used Jan 2027).
Timeline: 2.2 s intro, 6.3 s per round (timer 0.9-5.0 s, lock at 5.0 s), 5.0 s outro -> 6 rounds = 45.0 s.
Frame 1 is a real choice (the last round's two options) plus the headline question, no title card and no fade-in.

content = {
  "question": "WOULD YOU\\nRATHER?",            # headline on frame 1 and small header in each round
  "tagline": "6 picks. No skipping!",
  "rounds": [ {"level": "PICK 1", "prompt": "You can only keep one", "a": ["emoji", "TEXT\\nTEXT"], "b": ["emoji", "TEXT"]} ],   # 5 or 6
  "outro": {"a_type": "MOSTLY A?", "a_text": "THE TYCOON", "b_type": "MOSTLY B?", "b_text": "THE EXPLORER",
            "comment": "Comment your 6 picks", "subscribe": "SUBSCRIBE FOR PART 2"}
}
Marks (for voice "at"): intro, r1..rN (round start), r1.on (timer starts), r1.rev (lock), out, end.
A skin draws: bg(t), panel(img, k, box, a, lock, lt, t) for k = 0 (A) / 1 (B), timer(img, p, a, lt), lock_fx(img, lt, ra).
"""
from core import *

V_INTRO, V_STEP, V_OUT, V_ON, V_LOCK = 2.2, 6.3, 5.0, 0.9, 5.0


def validate(c):
    err = [f"content.{k} missing" for k in ("question", "tagline", "rounds", "outro") if k not in c]
    if not 5 <= len(c.get("rounds", [])) <= 6: err.append("content.rounds: need 5 or 6 rounds")
    for i, r in enumerate(c.get("rounds", [])):
        for k in ("a", "b"):
            if not (isinstance(r.get(k), list) and len(r[k]) == 2): err.append(f"round {i + 1}: {k} must be [emoji, text]")
        if not r.get("prompt"): err.append(f"round {i + 1}: prompt missing")
    for k in ("a_type", "a_text", "b_type", "b_text", "comment", "subscribe"):
        if k not in c.get("outro", {}): err.append(f"content.outro.{k} missing")
    return err


class Versus:
    BOXES = [[60, 640, 520, 1300], [560, 640, 1020, 1300]]
    COLS = [(230, 60, 60), (50, 120, 240)]
    TXT = [(255, 255, 255), (255, 255, 255)]; TGLOW = (0, 0, 0)
    C1 = (255, 255, 255); C2 = (255, 210, 60); GLOW = (0, 0, 0)
    HEAD_Y = 300; PROMPT_Y = 420; HEAD_FP = ANTON
    EMO = 190; TSIZE = 78; WIDE = False      # WIDE: emoji left, text right (full-width panels)
    LOCK_WORD = "LOCKED IN!"; LOCK_Y = 1420

    def __init__(self, c):
        self.c = c; self.n = len(c["rounds"]); self.duration = round(V_INTRO + V_STEP * self.n + V_OUT, 3)
        self.st = [V_INTRO + i * V_STEP for i in range(self.n)]

    def marks(self):
        m = {"intro": 0.0, "out": self.duration - V_OUT, "end": self.duration}
        for i, s in enumerate(self.st): m[f"r{i + 1}"] = s; m[f"r{i + 1}.on"] = s + V_ON; m[f"r{i + 1}.rev"] = s + V_LOCK
        return m

    def cues(self):
        return {"whoosh": self.st, "pop": [s + 0.35 for s in self.st], "tick": [s + V_ON + k * (V_LOCK - V_ON) / 4 for s in self.st for k in range(4)],
                "hit": [s + V_LOCK for s in self.st], "big": [self.st[-1] + V_LOCK], "end": [self.duration - V_OUT]}

    def preview_times(self): return [0.0, self.st[0] + 3.0, self.st[2] + 5.4, self.st[4] + 2.0, self.duration - 2.0]

    def bg(self, t): raise NotImplementedError
    def panel(self, img, k, b, a, lock, lt, t): raise NotImplementedError
    def timer(self, img, p, a, lt): pass
    def lock_fx(self, img, lt, ra):
        putv(img, text_el(self.LOCK_WORD, ANTON, 92, color=self.C2, glow=self.GLOW, glow_r=12), SW / 2, self.LOCK_Y, ra, 1.3 - 0.3 * ease(lt / 0.2))
    def extras(self, img, t): pass

    def slot(self, k, lt):
        """panel box for this moment (slide-in); skins may override"""
        b = self.BOXES[k]; dx = (1 - ease(lt / 0.35)) * (-700 if k == 0 else 700)
        return [b[0] + dx, b[1], b[2] + dx, b[3]]

    def fill(self, img, k, b, item, a, lock, t):
        em, txt = item; cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        pul = 1 + (0.05 * math.sin(t * 11 + k * math.pi) if lock else 0)
        if self.WIDE:
            paste_c(img, emoji_img(em, self.EMO), b[0] + self.EMO / 2 + 70, cy, a, pul)
            mfit(img, txt, b[0] + self.EMO + 100 + (b[2] - b[0] - self.EMO - 140) / 2, cy, a, self.TSIZE, b[2] - b[0] - self.EMO - 150, lh=1.12, fp=ANTON, color=self.TXT[k], glow=self.TGLOW, glow_r=6)
        else:
            paste_c(img, emoji_img(em, self.EMO), cx, cy - 120, a, pul)
            mfit(img, txt, cx, cy + 110, a, self.TSIZE, b[2] - b[0] - 60, lh=1.12, fp=ANTON, color=self.TXT[k], glow=self.TGLOW, glow_r=6)

    def badge(self, img, k, b, a):
        x, y = (b[0] + 20, b[1] + 10)
        card(img, [x - 45, y - 45, x + 45, y + 45], self.COLS[k], a, outline=(255, 255, 255), w=6, r=45, shadow=False)
        putv(img, text_el("AB"[k], ANTON, 56, glow=None), x, y - 4, a)

    def draw(self, t):
        c = self.c; o = c["outro"]; img = self.bg(t); ph, i, lt = seq(t, V_INTRO, V_STEP, self.n)
        if ph == "intro":
            r = c["rounds"][-1]; a = 1 - ease((lt - (V_INTRO - 0.25)) / 0.25)
            for k, it in enumerate((r["a"], r["b"])):
                b = self.BOXES[k]; self.panel(img, k, b, a, False, 9, t); self.fill(img, k, b, it, a, False, t); self.badge(img, k, b, a)
            top = self.BOXES[0][1]; ty = min(540, top - 72)
            mfit(img, c["question"], SW / 2, ty - 160, a, 112, 740, lh=1.08, fp=ANTON, color=self.C2, glow=self.GLOW, glow_r=14)
            putv(img, fit(c["tagline"], INTER_BL, 52, 960, color=self.C1, glow=self.GLOW, glow_r=8), SW / 2, ty, a)
            self.timer(img, 0, a, lt)
        elif ph == "q":
            r = c["rounds"][i]; a = fade(lt, V_STEP, 0, 0.12, 0.2); lock = lt >= V_LOCK; p = qphase(lt, V_ON, V_LOCK)
            card(img, [SW / 2 - 190, self.HEAD_Y - 42, SW / 2 + 190, self.HEAD_Y + 42], (20, 20, 30), a, outline=self.C2, w=4, r=42, shadow=False)
            putv(img, text_el(f"ROUND {i + 1}/{self.n}", INTER_BL, 44, color=self.C2, glow=None), SW / 2, self.HEAD_Y, a, 1.2 - 0.2 * ease(lt / 0.25))
            mfit(img, r["prompt"], SW / 2, self.PROMPT_Y, a, 62, 940, fp=INTER_BL, color=self.C1, glow=self.GLOW, glow_r=9)
            for k, it in enumerate((r["a"], r["b"])):
                b = self.slot(k, lt - 0.12 * k); self.panel(img, k, b, a, lock, lt, t); self.fill(img, k, b, it, a, lock, t); self.badge(img, k, b, a)
            self.timer(img, p if not lock else 1.0, a, lt)
            if lock: self.lock_fx(img, lt - V_LOCK, fade(lt, V_STEP, V_LOCK, 0.08, 0.2))
        else:
            for k, (ty, tx) in enumerate(((o["a_type"], o["a_text"]), (o["b_type"], o["b_text"]))):
                y = 420 + k * 330; a = fade(lt, V_OUT, 0.1 + 0.35 * k, 0.2, 0.5)
                card(img, [80, y - 130, 1000, y + 150], self.COLS[k], a, outline=(255, 255, 255), w=7, r=36)
                putv(img, text_el(ty, INTER_BL, 52, glow=None), SW / 2, y - 70, a)
                putv(img, fit("YOU'RE " + tx, ANTON, 112, 860, color=(255, 255, 255), glow=(0, 0, 0), glow_r=8), SW / 2, y + 45, a, 1.15 - 0.15 * ease((lt - 0.1 - 0.35 * k) / 0.25))
            putv(img, fit(o["comment"], INTER_BL, 56, 960, color=self.C1, glow=self.GLOW, glow_r=10), SW / 2, 1010, fade(lt, V_OUT, 0.9, 0.2, 0.5))
            sa = fade(lt, V_OUT, 1.2, 0.2, 0.5); card(img, [150, 1100, 930, 1220], (225, 40, 40), sa, outline=(255, 255, 255), w=6, r=20)
            putv(img, fit(o["subscribe"], INTER_BL, 52, 720, glow=None), SW / 2, 1160, sa)
        self.extras(img, t); brand(img)
        return img

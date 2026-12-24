"""Table-driven groove engine for music.py (added 24 Dec 2026). Each row is a full music style: tempo, swing, 16-step drum patterns,
bass line, chord progression + comping instrument, lead instrument + melody, and its own SFX flavour. No samples.
Step strings are 16 characters per bar ('x' = hit, 'o' = soft hit, '.' = rest)."""
import numpy as np

SR = 44100
MAJ, MIN, DOM, SUS, M7, m7 = (0, 4, 7), (0, 3, 7), (0, 4, 7, 10), (0, 5, 7), (0, 4, 7, 11), (0, 3, 7, 10)


def _hits(p):
    return [(i, 1.0 if c == "x" else 0.55) for i, c in enumerate(p) if c in "xo"]


def play(S, m, d, g, t0, inst):
    """one note of a synthesised instrument at midi note m"""
    if d <= 0: return
    t = S.tt(d); f = S.mf(m); w = 2 * np.pi * f
    if inst == "pluck": s = sum(np.sin(w * k * t) * np.exp(-t * (5 + 3 * k)) / k for k in range(1, 7))
    elif inst == "surf":   # spring-reverb style tremolo guitar
        s = sum(np.sin(w * k * t) * np.exp(-t * (3 + 2 * k)) / k for k in range(1, 6)) * (1 + 0.35 * np.sin(2 * np.pi * 9 * t))
    elif inst == "bell": s = (np.sin(w * t) + 0.5 * np.sin(w * 2.76 * t) * np.exp(-t * 6) + 0.25 * np.sin(w * 5.4 * t) * np.exp(-t * 12)) * np.exp(-t * 3.5)
    elif inst == "marimba": s = (np.sin(w * t) + 0.4 * np.sin(w * 4 * t) * np.exp(-t * 20)) * np.exp(-t * 9)
    elif inst == "flute": s = np.sin(w * t + 0.25 * np.sin(2 * np.pi * 5.3 * t)) * np.minimum(1, t / 0.04) * np.minimum(1, (d - t) / 0.05) + 0.12 * np.sin(2 * w * t)
    elif inst == "accord": s = sum(np.sign(np.sin(w * x * t)) for x in (1, 1.006, 2.003)) / 3 * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.04); s = S.lp(s, 2600)
    elif inst == "brass": s = S.lp(sum(2 * ((t * f * x) % 1) - 1 for x in (0.997, 1.0, 1.004)) / 3, 2400) * np.minimum(1, t / 0.03) * np.exp(-t * 2.2)
    elif inst == "saw": s = S.lp(sum(2 * ((t * f * x) % 1) - 1 for x in (0.992, 1.0, 1.008)) / 3, 4200) * np.exp(-t * 3)
    elif inst == "square": s = np.where((t * f) % 1 < 0.3, 1.0, -1.0) * np.exp(-t * 5) * 0.7
    elif inst == "organ": s = (np.sin(w * t) + 0.6 * np.sin(2 * w * t) + 0.35 * np.sin(3 * w * t)) * np.minimum(1, t / 0.01) * np.minimum(1, (d - t) / 0.03) * 0.6
    elif inst == "strings": s = S.lp(sum(2 * ((t * f * x) % 1) - 1 for x in (0.995, 1.005)) / 2, 1800) * np.minimum(1, t / 0.15) * np.minimum(1, (d - t) / 0.12)
    elif inst == "ep": s = np.sin(w * t + 1.2 * np.exp(-t * 6) * np.sin(w * t)) * np.exp(-t * 2.5)
    elif inst == "sub": s = np.sin(w * t) * np.minimum(1, t / 0.005) * np.minimum(1, (d - t) / 0.03)
    elif inst == "acid": s = S.lp(np.sign(np.sin(w * t)), 700 + 1500 * abs(np.sin(t0 * 0.9))) * np.exp(-t * 5)
    elif inst == "upright": s = (np.sin(w * t) + 0.5 * np.sin(2 * w * t) * np.exp(-t * 8)) * np.exp(-t * 5)
    else: s = np.sin(w * t) * np.exp(-t * 4)
    S.add((s * np.minimum(1, t / 0.003)).astype(np.float32), t0, g)


def perc(S, kind, t0, g):
    if kind == "clap":
        for k in range(3):
            t = S.tt(0.12); S.add(S.hp(S.lp(S.noise(0.12), 5000), 900) * np.exp(-t * 45), t0 + k * 0.011, g * 0.8)
    elif kind == "shaker": t = S.tt(0.07); S.add(S.hp(S.noise(0.07), 6000) * np.sin(np.pi * t / 0.07), t0, g * 0.35)
    elif kind == "rim": t = S.tt(0.05); S.add(np.sin(2 * np.pi * 1700 * t) * np.exp(-t * 90), t0, g * 0.5)
    elif kind == "cowbell": t = S.tt(0.16); S.add((np.sign(np.sin(2 * np.pi * 560 * t)) + np.sign(np.sin(2 * np.pi * 845 * t))) * np.exp(-t * 22), t0, g * 0.12)
    elif kind == "conga": t = S.tt(0.18); S.add(np.sin(2 * np.pi * (210 + 60 * np.exp(-t * 50)) * t) * np.exp(-t * 18), t0, g * 0.6)
    elif kind == "surdo": t = S.tt(0.4); S.add(np.sin(2 * np.pi * (62 + 25 * np.exp(-t * 20)) * t) * np.exp(-t * 7), t0, g)
    elif kind == "stomp": t = S.tt(0.2); S.add(S.lp(S.noise(0.2), 260) * np.exp(-t * 18), t0, g * 3)
    elif kind == "tamb": t = S.tt(0.12); S.add(S.hp(S.noise(0.12), 7000) * np.exp(-t * 28), t0, g * 0.3)
    elif kind == "gate": t = S.tt(0.22); S.add(S.lp(S.noise(0.22), 4200) * (t < 0.17), t0, g * 0.45)


def groove(S, cue, c):
    b = 60 / c["bpm"]; st = b / 4; bar = 16 * st; sw = c.get("swing", 0) * st
    prog = c["prog"]; mel = c.get("mel", []); nb = int(S.DUR / bar) + 1
    at = lambda i, s: i * bar + s * st + (sw if s % 2 else 0)
    for i in range(nb):
        root, ch = prog[i % len(prog)]
        fill = i % 4 == 3
        for s, v in _hits(c.get("kick", "")): S.kick(at(i, s), 0.55 * v, *c.get("ktone", (50, 120)))
        for s, v in _hits(c.get("snare", "")): S.snare(at(i, s), 0.38 * v, c.get("scut", 6000))
        for s, v in _hits(c.get("hat", "")): S.hat(at(i, s), 0.10 * v)
        for kind, pat, g in c.get("perc", []):
            for s, v in _hits(pat): perc(S, kind, at(i, s), g * v)
        if fill:
            for s in c.get("fill", (13, 14, 15)): S.snare(at(i, s), 0.22, 7000)
        bi, bg, bl = c["bass"]
        for s, off, ln in bl: play(S, root + off, ln * st, bg * 0.7, at(i, s), bi)
        ci, cg, cp, cl = c["chords"]
        if cp == "arp":
            tones = [root + 24 + x for x in ch] + [root + 36]
            for s in range(0, 16, cl): play(S, tones[(s // cl) % len(tones)], cl * st * 1.5, cg * 2.4, at(i, s), ci)
        else:
            for s, v in _hits(cp):
                for x in ch: play(S, root + 24 + x, cl * st, cg * 2.4 * v, at(i, s), ci)
        if mel and i >= 1:
            li, lg = c["lead"]
            for s, x, ln in mel[(i - 1) % len(mel)]: play(S, x, ln * st, lg * 2.0, at(i, s), li)
    sfx(S, cue, **c.get("sfx", {}))


def sfx(S, cue, tick=("sin", 1500), hit=(84, 88, 91), hinst="bell", hstep=0.05, wh=3000, big=(48, 60, 64, 67), noise_hit=0.0):
    for c in cue("tick"):
        t = S.tt(0.06)
        s = {"sin": lambda: np.sin(2 * np.pi * tick[1] * t), "sq": lambda: 0.5 * np.sign(np.sin(2 * np.pi * tick[1] * t)),
             "wood": lambda: np.sin(2 * np.pi * tick[1] * t) + 0.5 * np.sin(2 * np.pi * tick[1] * 2.4 * t),
             "air": lambda: S.lp(S.noise(0.06), tick[1])}[tick[0]]()
        S.add(s * np.exp(-t * 60), c, 0.11)
    for c in cue("whoosh"): S.whoosh(c, 0.22, wh)
    for c in cue("pop"): play(S, 88, 0.2, 0.08, c, "marimba"); play(S, 93, 0.2, 0.07, c + 0.05, "marimba")
    for c in cue("riser"): S.riser(c)
    for c in cue("hit"):
        for k, m in enumerate(hit): play(S, m, 0.7, 0.13, c + k * hstep, hinst)
        if noise_hit:
            t = S.tt(0.4); S.add(S.hp(S.noise(0.4), 2500) * np.exp(-t * 11), c, noise_hit)
    for c in cue("big"):
        t = S.tt(1.4); S.add(np.sin(2 * np.pi * (40 + 70 * np.exp(-t * 8)) * t) * np.exp(-t * 2.2), c, 0.55)
        for m in big: play(S, m, 1.4, 0.07, c, "brass")


E8 = [(s, 0, 1.7) for s in range(0, 16, 2)]
TABLE = {
    # ---- Shorts 5-17 Jan 2027 ----
    "surfrock": dict(bpm=164, kick="x.....x.x.......", snare="....x.x.....x...", hat="x.x.x.x.x.x.x.x.", scut=5200,
        bass=("upright", 0.34, [(0, 0, 2), (2, 0, 2), (4, 7, 2), (6, 7, 2), (8, 12, 2), (10, 7, 2), (12, 4, 2), (14, 7, 2)]),
        prog=[(40, MIN), (40, MIN), (45, MIN), (47, DOM)], chords=("surf", 0.04, "..x...x...x...x.", 1.5),
        lead=("surf", 0.12), mel=[[(0, 64, 2), (2, 67, 2), (4, 71, 2), (6, 70, 2), (8, 71, 4), (12, 67, 4)], [(0, 76, 2), (2, 74, 2), (4, 71, 2), (6, 69, 2), (8, 67, 6)]],
        sfx=dict(tick=("wood", 900), hit=(76, 80, 83, 88), hinst="organ")),
    "tavernhop": dict(bpm=92, swing=0.35, kick="x......x..x.....", snare="....x.......x...", hat="x.xxx.x.x.xxx.x.", scut=3800,
        perc=[("tamb", "..x...x...x...x.", 0.5)], bass=("upright", 0.38, [(0, 0, 3), (3, 0, 1), (7, 7, 2), (10, 0, 3), (14, 5, 2)]),
        prog=[(43, MIN), (41, MAJ), (46, MAJ), (41, MAJ)], chords=("pluck", 0.09, "arp", 2), lead=("flute", 0.09),
        mel=[[(0, 74, 2), (2, 75, 1), (3, 74, 1), (4, 70, 4), (8, 72, 2), (10, 74, 2), (12, 67, 4)], [(0, 77, 3), (4, 75, 2), (6, 74, 2), (8, 72, 2), (10, 70, 2), (12, 69, 4)]],
        sfx=dict(tick=("air", 1400), hit=(79, 82, 86), noise_hit=0.12)),
    "shanty": dict(bpm=132, kick="x.......x.......", snare="", hat="", perc=[("stomp", "x.......x.......", 0.55), ("clap", "....x.......x...", 0.5), ("tamb", "..x...x...x...x.", 0.6)],
        bass=("upright", 0.36, [(0, 0, 3), (4, 7, 3), (8, 0, 3), (12, 7, 3)]), prog=[(45, MIN), (45, MIN), (43, MAJ), (40, MIN)],
        chords=("accord", 0.05, "..x...x...x...x.", 1.5), lead=("accord", 0.075), fill=(),
        mel=[[(0, 69, 2), (2, 69, 1), (3, 69, 1), (4, 69, 2), (6, 72, 2), (8, 76, 4), (12, 74, 4)], [(0, 67, 2), (2, 67, 1), (3, 67, 1), (4, 71, 2), (6, 74, 2), (8, 72, 2), (10, 71, 2), (12, 69, 4)]],
        sfx=dict(tick=("wood", 600), hit=(72, 76, 79, 84), hinst="bell", wh=1500)),
    "acidhouse": dict(bpm=124, kick="x...x...x...x...", hat="..x...x...x...x.", perc=[("clap", "....x.......x...", 0.45), ("shaker", "xxxxxxxxxxxxxxxx", 0.35)], fill=(),
        bass=("acid", 0.22, [(0, 0, 1), (2, 12, 1), (3, 0, 1), (5, 3, 1), (6, 0, 1), (8, 10, 1), (10, 0, 1), (11, 12, 1), (13, 7, 1), (15, 0, 1)]),
        prog=[(33, m7), (33, m7), (36, m7), (31, m7)], chords=("organ", 0.03, "...x..x....x..x.", 1.2), ktone=(48, 130),
        sfx=dict(tick=("sin", 880), hit=(81, 81, 88), hinst="organ", hstep=0.09)),
    "hyperpop": dict(bpm=158, kick="x...x..xx...x...", snare="....x.......x..o", hat="xxx.xxx.xxx.xxxx", scut=8000,
        bass=("saw", 0.2, [(0, 0, 3), (3, 0, 3), (6, 0, 2), (8, 0, 3), (11, 7, 3), (14, 12, 2)]), prog=[(41, MAJ), (43, MAJ), (45, MIN), (48, MAJ)],
        chords=("square", 0.03, "arp", 1), lead=("bell", 0.11),
        mel=[[(0, 84, 2), (3, 81, 2), (6, 79, 2), (8, 77, 2), (10, 79, 2), (12, 81, 4)], [(0, 84, 1), (1, 84, 1), (3, 86, 2), (6, 88, 2), (8, 84, 4), (12, 79, 4)]],
        sfx=dict(tick=("sq", 2100), hit=(84, 88, 91, 96, 100), hinst="square", hstep=0.04)),
    "oldskool": dict(bpm=106, swing=0.2, kick="x.x....x..x.....", snare="....x..o.o..x...", hat="x.x.x.x.x.x.x.x.", scut=4500, perc=[("cowbell", "x..x..x...x.x...", 0.6)],
        bass=("sub", 0.4, [(0, 0, 2), (3, 0, 1), (6, 3, 1), (7, 0, 2), (10, -2, 2), (13, 0, 2)]), prog=[(38, m7), (38, m7), (43, m7), (36, DOM)],
        chords=("brass", 0.045, "x.........x.....", 1.5), sfx=dict(tick=("air", 5000), hit=(62, 65, 69, 74), hinst="brass", hstep=0.0, noise_hit=0.2)),
    "folktronica": dict(bpm=112, kick="x...x...x...x...", hat="..x...x...x..xx.", perc=[("clap", "....x.......x...", 0.35), ("shaker", "x.xxx.xxx.xxx.xx", 0.4)], ktone=(48, 70),
        bass=("sub", 0.3, [(0, 0, 3), (6, 0, 2), (8, 7, 3), (14, 5, 2)]), prog=[(43, MAJ), (50, MAJ), (40, MIN), (48, MAJ)], fill=(),
        chords=("pluck", 0.12, "arp", 1), lead=("flute", 0.08), mel=[[(0, 79, 4), (4, 83, 4), (8, 81, 6)], [(0, 78, 4), (4, 76, 2), (6, 74, 2), (8, 71, 6)]],
        sfx=dict(tick=("wood", 1200), hit=(79, 83, 86, 91), hinst="marimba")),
    "disco": dict(bpm=118, kick="x...x...x...x...", snare="....x.......x...", hat="..x...x...x...x.", perc=[("tamb", "xxxxxxxxxxxxxxxx", 0.35), ("conga", "...x..x....x..x.", 0.35)],
        bass=("saw", 0.2, [(0, 0, 1.5), (2, 12, 1.5), (4, 0, 1.5), (6, 12, 1.5), (8, 0, 1.5), (10, 12, 1.5), (12, 0, 1.5), (14, 12, 1.5)]),
        prog=[(45, m7), (38, m7), (43, DOM), (48, M7)], chords=("ep", 0.05, "..x..x....x..x..", 1.2), lead=("strings", 0.09),
        mel=[[(0, 76, 8), (8, 79, 4), (12, 81, 4)], [(0, 79, 6), (6, 77, 2), (8, 76, 8)]], sfx=dict(tick=("sin", 1900), hit=(72, 76, 79, 84), hinst="strings", hstep=0.03, noise_hit=0.08)),
    "synthpop": dict(bpm=128, kick="x...x...x...x..x", perc=[("gate", "....x.......x...", 0.8), ("shaker", "x.x.x.x.x.x.x.x.", 0.4)], hat="",
        bass=("square", 0.2, E8), prog=[(38, MIN), (46, MAJ), (41, MAJ), (48, MAJ)], chords=("strings", 0.035, "x...............", 15), lead=("saw", 0.09),
        mel=[[(0, 74, 3), (3, 77, 3), (6, 81, 4), (10, 79, 2), (12, 77, 4)], [(0, 74, 2), (2, 74, 2), (4, 72, 4), (8, 69, 8)]], sfx=dict(tick=("sin", 1300), hit=(74, 81, 86), hinst="saw", hstep=0.06)),
    "trance": dict(bpm=138, kick="x...x...x...x...", hat="..x...x...x...x.", perc=[("clap", "....x.......x...", 0.35)], ktone=(47, 140),
        bass=("saw", 0.17, [(s, 0, 1) for s in range(16) if s % 4]), prog=[(40, MIN), (36, MAJ), (43, MAJ), (38, MAJ)], chords=("saw", 0.045, "arp", 1),
        lead=("strings", 0.06), mel=[[(0, 76, 8), (8, 79, 8)], [(0, 78, 6), (6, 74, 10)]], sfx=dict(tick=("sin", 700), hit=(64, 71, 76, 83), hinst="saw", hstep=0.07, wh=5000)),
    "jerseyclub": dict(bpm=140, kick="x...x...x..x..x.", hat="..x...x...x...x.", perc=[("clap", "....x..x....x...", 0.4), ("rim", "x..x..x..x..x..x", 0.5)], fill=(8, 10, 12, 13, 14, 15),
        bass=("sub", 0.42, [(0, 0, 3), (4, 0, 3), (8, 0, 2), (11, 3, 2), (14, 5, 2)]), prog=[(41, m7), (39, M7), (44, M7), (43, m7)], chords=("ep", 0.055, "x..x..x...x..x..", 2),
        lead=("square", 0.05), mel=[[(0, 80, 1), (2, 80, 1), (3, 84, 1), (6, 82, 2), (10, 80, 2)], [(0, 77, 1), (3, 77, 1), (6, 80, 2), (11, 75, 2)]], sfx=dict(tick=("sq", 1250), hit=(68, 72, 75, 80), hinst="ep", noise_hit=0.15)),
    "newsbeat": dict(bpm=120, kick="x.....x.x.....x.", snare="", hat="x.xxx.xxx.xxx.xx", perc=[("rim", "x...x...x...x...", 0.8), ("surdo", "x.......x...x...", 0.5)], fill=(),
        bass=("strings", 0.3, [(0, 0, 2), (2, 0, 2), (4, 0, 2), (6, 0, 2), (8, 0, 2), (10, 0, 2), (12, 0, 2), (14, 1, 2)]), prog=[(38, MIN), (34, MAJ), (41, MAJ), (33, MAJ)],
        chords=("brass", 0.05, "x..x..x.........", 2), lead=("brass", 0.08), mel=[[(0, 74, 2), (3, 74, 2), (6, 77, 2), (8, 81, 6)], [(8, 79, 2), (10, 77, 2), (12, 76, 4)]],
        sfx=dict(tick=("sin", 1000), hit=(74, 74, 81), hinst="brass", hstep=0.12)),
    "samba": dict(bpm=104, kick="x..xx..xx..xx..x", ktone=(55, 40), hat="", perc=[("surdo", "....x.......x..o", 0.75), ("shaker", "xoxxxoxxxoxxxoxx", 0.8), ("conga", "x.x..x.x.x..x.x.", 0.6), ("cowbell", "x.xx.x.x.xx.x.x.", 0.4)], fill=(12, 13, 14, 15),
        bass=("upright", 0.36, [(0, 0, 3), (3, 0, 1), (4, 7, 3), (8, 0, 3), (11, 7, 1), (12, 7, 3)]), prog=[(50, MAJ), (47, m7), (40, m7), (45, DOM)],
        chords=("pluck", 0.09, "x.x..x.x..x.x..x", 1), lead=("flute", 0.09), mel=[[(0, 78, 2), (2, 81, 2), (5, 83, 3), (8, 81, 2), (10, 78, 2), (13, 76, 3)], [(0, 74, 3), (4, 76, 2), (7, 78, 5), (12, 73, 4)]],
        sfx=dict(tick=("sin", 2400), hit=(78, 81, 86, 90), hinst="flute", hstep=0.07, noise_hit=0.06)),
}
def _style(name):
    def f(S, cue): groove(S, cue, TABLE[name])
    f.__doc__ = f"{name} (groove.py table)"
    return f


STYLES = {k: _style(k) for k in TABLE}

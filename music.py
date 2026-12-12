"""GRD music bed + timed SFX, synthesised on the runner (no samples, no copyrighted audio).
Ported from claude/toolkit/music2.py: same maths, same random seed (5), so a style here renders the same bed
as the creative-side toolkit. SFX are placed from the skin's cue times (whoosh / tick / hit / big / riser / type / pop).
Needs: numpy, scipy.   Usage (debug): python3 music.py <style> <seconds> out.wav [cues.json]
To add a style: write a function below and register it in STYLES (see SKINS.md).
"""
import json, sys, wave
import numpy as np
from scipy.signal import lfilter

SR = 44100


class Synth:
    def __init__(self, dur):
        self.DUR = dur; self.N = int(SR * dur); self.mix = np.zeros(self.N, np.float32)
        self.rng = np.random.default_rng(5)

    # ---- primitives (identical to music2.py) ----
    def lp(self, x, c):
        a = np.exp(-2 * np.pi * c / SR); return lfilter([1 - a], [1, -a], x).astype(np.float32)

    def hp(self, x, c): return x - self.lp(x, c)

    def add(self, s, t, g=1.0):
        i = int(t * SR)
        if i < 0: s = s[-i:]; i = 0
        if i >= self.N or len(s) == 0: return
        s = s[:self.N - i]; self.mix[i:i + len(s)] += s * g

    @staticmethod
    def mf(m): return 440 * 2 ** ((m - 69) / 12)

    @staticmethod
    def tt(d): return np.arange(int(d * SR)) / SR

    def noise(self, d): return self.rng.standard_normal(int(d * SR)).astype(np.float32)

    def kick(self, t0, g=0.8, f0=50, f1=120):
        t = self.tt(0.3); f = f0 + f1 * np.exp(-t * 40); self.add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 10), t0, g)

    def snare(self, t0, g=0.4, c=6000):
        t = self.tt(0.2); self.add(self.lp(self.noise(0.2), c) * np.exp(-t * 22), t0, g)

    def hat(self, t0, g=0.08):
        t = self.tt(0.04); self.add(self.hp(self.noise(0.04), 8000) * np.exp(-t * 100), t0, g)

    def tone(self, m, d, g, t0, dec=4, harm=(1,), wav="sin"):
        t = self.tt(d); f = self.mf(m); s = np.zeros_like(t)
        for k, h in enumerate(harm): s += np.sin(2 * np.pi * f * (k + 1) * t) * h
        if wav == "saw": s = 2 * ((t * f) % 1) - 1
        if wav == "sq": s = np.sign(np.sin(2 * np.pi * f * t))
        self.add(s * np.exp(-t * dec), t0, g)

    def whoosh(self, t0, g=0.25, c=3000, d=0.5):
        t = self.tt(d); self.add(self.lp(self.noise(d), c) * np.sin(np.pi * t / d), t0 - d * 0.3, g)

    def riser(self, t0, d=1.6, g=0.3):
        t = self.tt(d); f = 200 + 1200 * (t / d) ** 2
        self.add(np.sin(2 * np.pi * np.cumsum(f) / SR) * (t / d) * 0.5 + self.lp(self.noise(d), 4000) * (t / d) * 0.3, t0, g)

    def finish(self):
        t = np.arange(self.N) / SR
        self.mix *= np.minimum(1, t / 0.5) * np.clip((self.DUR - t) / 2.0, 0, 1)
        self.mix /= np.abs(self.mix).max() + 1e-9; self.mix *= 0.85
        return self.mix


# ---------------- styles ----------------
def poppunk(S, cue):
    """pop-punk 172 bpm: palm-muted power chords, fast kick-snare, crash, bass (Roblox lockers, 14 Dec)"""
    np_, tt, mf, add, lp, hp, noise = np, S.tt, S.mf, S.add, S.lp, S.hp, S.noise
    bpm = 172; b = 60 / bpm; bar = 4 * b; roots = [45, 41, 48, 43]   # A F C G

    def pchord(r, d, g, t0, mute):
        t = tt(d); s = sum(2 * ((t * mf(m)) % 1) - 1 for m in (r, r + 7, r + 12))
        add(lp(np_.tanh(s * 3), 2200 if not mute else 900) * np_.exp(-t * (14 if mute else 2.5)), t0, g)
    for i in range(int(S.DUR / bar) + 1):
        t0 = i * bar; r = roots[i % 4]
        for e in range(8): pchord(r, b / 2 * 0.95, 0.07, t0 + e * b / 2, e not in (0, 3, 6))
        for q in range(4):
            S.kick(t0 + q * b, 0.6, 55, 110); S.snare(t0 + q * b + b / 2, 0.3, 6500); S.hat(t0 + q * b + b / 4, 0.05)
            S.tone(r - 12, b * 0.9, 0.2, t0 + q * b, 3, (1, 0.5))
        if i % 4 == 0: t = tt(1.2); add(hp(noise(1.2), 5000) * np_.exp(-t * 3), t0, 0.08)
    for c in cue("tick"): t = tt(0.04); add(np_.sin(2 * np_.pi * 1500 * t) * np_.exp(-t * 80), c, 0.08)   # clock tick
    for c in cue("whoosh"): t = tt(0.25); add(lp(noise(0.25), 2000) * np_.sin(np_.pi * t / 0.25), c - 0.05, 0.2)   # locker slam air
    for c in cue("hit"):   # school bell + locker clang
        t = tt(0.7); add((np_.sign(np_.sin(2 * np_.pi * 1200 * t)) * 0.3 + np_.sin(2 * np_.pi * 2400 * t)) * np_.exp(-t * 4) * (0.6 + 0.4 * np_.sign(np_.sin(2 * np_.pi * 30 * t))), c, 0.05)
        t = tt(0.4); add(np_.sin(2 * np_.pi * 310 * t) * np_.exp(-t * 9) + np_.sin(2 * np_.pi * 730 * t) * np_.exp(-t * 12), c + 0.05, 0.2)
    for c in cue("big"):
        for m in (57, 64, 69, 73): S.tone(m, 1.5, 0.06, c, 1.5, wav="saw")


STYLES = {"poppunk": poppunk}


def make_music(style, dur, cues, out):
    if style not in STYLES:
        raise KeyError(f"unknown music style '{style}'. Available: {', '.join(sorted(STYLES))}")
    S = Synth(dur)
    STYLES[style](S, lambda k: cues.get(k, []))
    mix = S.finish()
    pcm = (np.stack([mix, mix], 1) * 32767).astype(np.int16)
    with wave.open(out, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    return out


if __name__ == "__main__":
    st, d, o = sys.argv[1], float(sys.argv[2]), sys.argv[3]
    make_music(st, d, json.load(open(sys.argv[4])) if len(sys.argv) > 4 else {}, o)
    print("ok", o)

"""Skin "farm": sunrise field quiz (first used: Mon 11 Jan 2027, Minecraft farming quiz).
Chunky original countryside: square sun, layered hills, wooden fence, answers on 4 wooden signs; a row of crops grows through
8 stages = timer; the right sign turns green + HARVESTED! Music: folktronica. Content: skins/_quiz4.py."""
from core import *
from skins._quiz4 import Quiz4, validate  # noqa: F401
NAME = "farm"; MUSIC = "folktronica"; ACCENT = (255, 190, 60); SUB_Y = 1690
_BG = None


def _bg():
    global _BG
    if _BG is None:
        yy = np.linspace(0, 1, SH, dtype=np.float32)[:, None, None]; img = toimg(np.repeat(np.array((255, 150, 96), np.float32) * (1 - yy) + np.array((255, 226, 150), np.float32) * yy, SW, 1)); d = ImageDraw.Draw(img)
        d.rectangle([90, 90, 260, 260], fill=(255, 246, 190, 255)); r = np.random.default_rng(4)
        for base, amp, c in ((820, 120, (214, 132, 110)), (980, 110, (150, 150, 100)), (1130, 90, (104, 150, 74))):
            h = base
            for x in range(0, SW, 60): h = max(base - amp, min(base + amp, h + r.integers(-1, 2) * 40)); d.rectangle([x, h, x + 60, SH], fill=c + (255,))
        for y in range(1440, SH, 60):
            for x in range(0, SW, 60): v = int(r.integers(-10, 10)); d.rectangle([x, y, x + 59, y + 59], fill=(112 + v, 74 + v, 46 + v, 255))
        _BG = img
    return _BG


class Skin(Quiz4):
    C2 = (255, 240, 120); GLOW = (110, 40, 10); WHY_Y = 675
    BOXES = [[70, 760, 520, 1010], [560, 760, 1010, 1010], [70, 1070, 520, 1320], [560, 1070, 1010, 1320]]

    def bg(self, t):
        img = _bg().copy(); d = ImageDraw.Draw(img)
        for k, (y, s, sp) in enumerate(((330, 1.0, 22), (610, 0.7, 34))):
            x = (t * sp + k * 500) % 1500 - 250; d.rectangle([x, y, x + 220 * s, y + 44 * s], fill=(255, 244, 226, 255)); d.rectangle([x + 40 * s, y - 34 * s, x + 170 * s, y], fill=(255, 244, 226, 255))
        return img

    def option(self, img, k, b, txt, a, state, rp, t):
        lay, d = layer(); al = int(255 * a * (1 - 0.6 * rp if state == 2 else 1)); c = (176, 120, 66) if state != 1 else (76, 176, 76); dy = -14 * math.sin(rp * math.pi) if state == 1 else 0; y0, y1 = b[1] + dy, b[3] + dy
        for x in (b[0] + 80, b[2] - 110): d.rectangle([x, y1, x + 30, y1 + 46], fill=(104, 66, 36, al))
        d.rectangle([b[0], y0, b[2], y1], fill=c + (al,), outline=tuple(int(v * 0.55) for v in c) + (al,), width=12)
        for j in range(1, 4): yy = y0 + (y1 - y0) * j / 4; d.line([(b[0] + 12, yy), (b[2] - 12, yy)], fill=tuple(int(v * 0.8) for v in c) + (al,), width=5)
        img.alpha_composite(lay); mfit(img, txt, (b[0] + b[2]) / 2, (y0 + y1) / 2, al / 255, 84, b[2] - b[0] - 60, fp=ANTON, glow=(60, 30, 10), glow_r=7)

    def timer(self, img, p, a, lt):
        lay, d = layer(); al = int(255 * a); stg = min(7, int(p * 8)); h = 18 + stg * 17
        for j in range(17):
            x = 34 + j * 62; sw = 5 * math.sin(lt * 3 + j * 0.6) * stg / 7; c = (90, 176, 60) if stg < 5 else (178, 178, 60) if stg < 7 else (242, 200, 64)
            for q in (0, 16, 32): d.rectangle([x + q + sw * 0.4, 1530 - h, x + q + 9 + sw * 0.4, 1532], fill=c + (al,))
            if stg >= 5:
                for q in (0, 16, 32): d.rectangle([x + q - 4 + sw, 1530 - h - 22, x + q + 13 + sw, 1530 - h + 16], fill=c + (al,), outline=(150, 110, 30, al), width=2)
        d.rectangle([60, 1555, 1020, 1580], fill=(60, 36, 20, al)); d.rectangle([66, 1561, 66 + 948 * min(1, p), 1574], fill=(120, 230, 90, al)); img.alpha_composite(lay)

    def reveal_fx(self, img, lt, b, ra):
        putv(img, text_el("HARVESTED!", ANTON, 92, color=(255, 240, 120), glow=(110, 40, 10), glow_r=12), SW / 2, 1420, ra, 1.4 - 0.4 * ease(lt / 0.2))

#!/usr/bin/env python3
"""CREATIVE SIDE (Claude workspace) — the runner never runs this.
script.json  ->  voice.wav (full video length, lines placed on the skin timeline) + manifest.json (+ script.md for humans)

Each line is synthesised with Kokoro am_michael at speed 1.05 (the GRD channel voice), cleaned and levelled exactly like
the old mix_voice.sh prep (trim silence, high-pass 80 Hz, loudnorm -14 LUFS), then placed at its "at" time:
  "at": 0.3            seconds from the start
  "at": "r5+1.2"       1.2 s after round 5 starts (marks come from the skin: intro, r1..rN, r1.on, r1.rev, out, end)
  "at": "out+0.4"
Subtitle chunks (split at sentence ends when a line is long) get times inside each line in proportion to their length.

Setup (once):  pip install --break-system-packages kokoro-onnx soundfile
               model files in tools/kok/ or ../kok/: kokoro-v1.0.onnx, voices-v1.0.bin
               (https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0)
Usage:  python3 tools/make_voice.py jobs/<job>
"""
import json, os, re, subprocess, sys, tempfile
import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import skins  # noqa: E402

VOICE, SPEED, LANG, SR = "am_michael", 1.05, "en-us", 24000
PREP = ("silenceremove=start_periods=1:start_threshold=-40dB:start_silence=0.05,areverse,"
        "silenceremove=start_periods=1:start_threshold=-40dB:start_silence=0.1,areverse,highpass=f=80,loudnorm=I=-14:TP=-1.5:LRA=7")
TAIL_GUARD = 0.45     # keep speech out of the final fade to black
SUB_HOLD = 0.25       # subtitle stays a moment after the words end
MAX_CHUNK = 22        # characters before a line is split into two subtitle chunks


def model_dir():
    for d in (os.path.join(ROOT, "tools", "kok"), os.path.join(os.path.dirname(ROOT), "kok"), "kok"):
        if os.path.isfile(os.path.join(d, "kokoro-v1.0.onnx")): return d
    sys.exit("Kokoro model files not found (tools/kok/ or ../kok/). See the header of this file.")


def resolve(at, marks):
    if isinstance(at, (int, float)): return float(at)
    mm = re.fullmatch(r"\s*([a-z0-9.]+)\s*([+-]\s*[\d.]+)?\s*", str(at))
    if not mm or mm.group(1) not in marks:
        sys.exit(f'bad "at": {at!r}. Marks for this skin: {", ".join(marks)}')
    return marks[mm.group(1)] + (float(mm.group(2).replace(" ", "")) if mm.group(2) else 0.0)


def chunks(text):
    if len(text) <= MAX_CHUNK: return [text]
    parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", text) if p.strip()]
    if len(parts) == 1:                      # no sentence break: split near the middle word
        w = text.split(); h = len(w) // 2; parts = [" ".join(w[:h]), " ".join(w[h:])]
    return parts


def main(job):
    sp = os.path.join(job, "script.json")
    s = json.load(open(sp, encoding="utf-8"))
    sk = skins.get(s["skin"]); errs = sk.validate(s["content"])
    if errs: sys.exit("content errors:\n - " + "\n - ".join(errs))
    skin = sk.Skin(s["content"]); dur = skin.duration; marks = skin.marks()
    from kokoro_onnx import Kokoro
    md = model_dir(); kk = Kokoro(os.path.join(md, "kokoro-v1.0.onnx"), os.path.join(md, "voices-v1.0.bin"))
    track = np.zeros(int(round(dur * SR)), np.float32)
    lines, subs, prev_end = [], [], 0.0
    with tempfile.TemporaryDirectory() as td:
        for ln in s["lines"]:
            say = ln.get("say", ln["text"])
            a, sr = kk.create(say, voice=VOICE, speed=SPEED, lang=LANG)
            raw, prep = os.path.join(td, "raw.wav"), os.path.join(td, "prep.wav")
            sf.write(raw, a, sr)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", PREP, "-ar", str(SR), "-ac", "1", prep], check=True)
            x, _ = sf.read(prep, dtype="float32")
            st = round(resolve(ln["at"], marks), 3); en = round(st + len(x) / SR, 3)
            if st < prev_end: sys.exit(f"line {ln['id']} starts at {st}s but the previous line ends at {prev_end}s")
            if en > dur - TAIL_GUARD: sys.exit(f"line {ln['id']} ends at {en}s, too close to the end ({dur}s)")
            i = int(round(st * SR)); track[i:i + len(x)] += x[:len(track) - i]
            lines.append({"id": ln["id"], "text": ln["text"], **({"say": ln["say"]} if "say" in ln else {}), "at": ln["at"], "start": st, "end": en})
            prev_end = en
            print(f"{ln['id']:>5}  {st:6.2f} -> {en:6.2f}s  {ln['text']}")
    # subtitles
    for k, ln in enumerate(lines):
        cs = chunks(ln["text"]); total = sum(len(c) for c in cs); t = ln["start"]
        nxt = lines[k + 1]["start"] if k + 1 < len(lines) else dur - TAIL_GUARD
        for j, c in enumerate(cs):
            e = ln["start"] + (ln["end"] - ln["start"]) * sum(len(x) for x in cs[:j + 1]) / total
            if j == len(cs) - 1: e = min(ln["end"] + SUB_HOLD, nxt)
            subs.append({"start": round(t, 3), "end": round(e, 3), "text": c, "line": ln["id"]}); t = e
    sf.write(os.path.join(job, "voice.wav"), np.clip(track, -1, 1), SR, subtype="PCM_16")
    m = {k: v for k, v in s.items() if k != "lines"}
    m.update({"voice_file": "voice.wav", "output_file": s.get("output_file", s["job_id"] + ".mp4"), "duration": dur,
              "voice": {"engine": "Kokoro-82M v1.0 (kokoro-onnx, CPU)", "voice": VOICE, "speed": SPEED, "lang": LANG,
                        "sample_rate": SR, "file": "voice.wav", "prep": "trim silence, highpass 80 Hz, loudnorm I=-14 per line"},
              "music": s.get("music", {"style": sk.MUSIC}), "voice_lines": lines, "subtitles": subs})
    order = ["format_version", "channel", "job_id", "video_type", "slot", "related_video", "title", "description", "tags", "pinned_comment",
             "made_for_kids", "skin", "music", "content", "voice", "voice_file", "output_file", "duration", "voice_lines", "subtitles"]
    m = {k: m[k] for k in order if k in m} | {k: v for k, v in m.items() if k not in order}
    json.dump(m, open(os.path.join(job, "manifest.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    with open(os.path.join(job, "script.md"), "w", encoding="utf-8") as f:
        f.write(f"# {m['job_id']}  ({m['slot']['date']} {m['slot']['time']})\n\n**{m['title']}**\n\nSkin: {m['skin']} · music: {m['music']['style']} · {dur}s\n\n## Voice\n")
        f.writelines(f"- {l['id']} @ {l['start']:.2f}s: {l['text']}\n" for l in lines)
        f.write("\n## Rounds\n")
        for i, r in enumerate(m["content"].get("rounds", []), 1):
            f.write(f"{i}. [{r.get('level')}] {r.get('question', '').replace(chr(10), ' ')} → {r.get('options', ['?'] * 4)[r.get('odd', r.get('answer', 0))]} ({r.get('why', '')})\n")
    print(f"wrote {job}/voice.wav ({dur}s), manifest.json, script.md")


if __name__ == "__main__":
    main(sys.argv[1])

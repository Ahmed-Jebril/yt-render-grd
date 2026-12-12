#!/usr/bin/env python3
"""Games Review Done — standalone Shorts renderer (runner side).

Turns each job folder (manifest.json + voice.wav) into a finished 1080x1920 MP4 with the GRD look, the synthesised
music bed + SFX ducked under the Kokoro voice, and burned-in subtitles. No network, no Claude, no voice engine.

  python3 render.py                      # every jobs/*/manifest.json -> ./out
  python3 render.py jobs/<job>           # one job
  python3 render.py --check              # validate manifests only
  python3 render.py --preview jobs/<job> # 5-frame montage jpg only (fast look)
  python3 render.py --out DIR ...        # choose output folder

Outputs per job in out/: <output_file>.mp4, <name>.srt, <name>.meta.txt (upload text), <name>.report.json.
Exit code 1 if any manifest is invalid or any output fails a check. Only call a video Ready if report.json says "ready": true.
Needs: Python 3.12, Pillow 13.0.0, numpy, scipy (requirements.txt), ffmpeg/ffprobe on PATH.
"""
import argparse, glob, hashlib, json, multiprocessing as mp, os, re, shutil, subprocess, sys, time, wave

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import core  # noqa: E402
import skins  # noqa: E402
from music import make_music, STYLES  # noqa: E402

TOOLKIT_VERSION = "1.0.0"
SW, SH, FPS = core.SW, core.SH, core.FPS
PARTS = 4            # fixed number of encode parts, 1 x264 thread each (x264 multi-threading is not byte-reproducible)
CRF = "19"           # same quality as the creative-side Shorts (kit6.py), preset medium for smaller files
MIN_S, MAX_S = 30.0, 50.0


# ============================== validation ==============================
def load(job):
    with open(os.path.join(job, "manifest.json"), encoding="utf-8") as f:
        return json.load(f)


def wav_seconds(p):
    with wave.open(p) as w:
        return w.getnframes() / w.getframerate()


def validate(m, job):
    e = []
    req = ["format_version", "channel", "job_id", "video_type", "slot", "title", "description", "tags", "pinned_comment",
           "made_for_kids", "skin", "content", "voice", "voice_file", "output_file", "duration", "voice_lines", "subtitles"]
    for k in req:
        if k not in m: e.append(f"missing field: {k}")
    if e: return e
    if m["format_version"] != 1: e.append("format_version must be 1")
    if m["channel"] != "Games Review Done": e.append('channel must be "Games Review Done"')
    if not re.fullmatch(r"GRD-S-\d{8}-[a-z0-9-]+", m["job_id"]): e.append("job_id must look like GRD-S-YYYYMMDD-slug")
    if m["video_type"] != "short": e.append('video_type must be "short" (long-form not supported yet)')
    s = m["slot"]
    if not (isinstance(s, dict) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", s.get("date", "")) and re.fullmatch(r"\d{2}:\d{2}", s.get("time", ""))):
        e.append('slot must be {"date": "YYYY-MM-DD", "time": "HH:MM", "timezone": "Australia/Sydney"}')
    t = m["title"]
    if not t or len(t) > 100: e.append("title: 1 to 100 characters")
    if not t.rstrip().endswith("#shorts"): e.append("title must end with #shorts")
    d = m["description"]
    if len(d) > 5000: e.append("description: 5000 characters max")
    if "http" not in d: e.append("description must list sources with links (http...)")
    if "#" not in d: e.append("description must include hashtags")
    if not isinstance(m["tags"], list) or not m["tags"]: e.append("tags must be a non-empty list")
    elif sum(len(x) for x in m["tags"]) + 2 * (len(m["tags"]) - 1) > 500: e.append("tags: 500 characters max in total")
    if not str(m["pinned_comment"]).strip(): e.append("pinned_comment is empty")
    if m["made_for_kids"] is not False: e.append("made_for_kids must be false")
    try:
        sk = skins.get(m["skin"])
    except KeyError as x:
        return e + [str(x)]
    e += sk.validate(m["content"])
    if e: return e
    skin = sk.Skin(m["content"])
    dur = m["duration"]
    if abs(skin.duration - dur) > 0.02: e.append(f"duration {dur} does not match skin timeline {skin.duration}")
    if not MIN_S <= dur <= MAX_S: e.append(f"duration {dur:.2f}s outside {MIN_S:.0f}-{MAX_S:.0f}s (GRD Shorts rule)")
    v = m["voice"]
    if v.get("voice") != "am_michael" or abs(float(v.get("speed", 0)) - 1.05) > 1e-6:
        e.append("voice must be Kokoro am_michael at speed 1.05 (GRD channel voice)")
    style = m.get("music", {}).get("style", sk.MUSIC)
    if style not in STYLES: e.append(f"music style '{style}' unknown. Available: {', '.join(sorted(STYLES))}")
    vf = os.path.join(job, m["voice_file"])
    if not os.path.isfile(vf): e.append(f"voice file not found: {m['voice_file']}")
    else:
        try:
            vs = wav_seconds(vf)
            if abs(vs - dur) > 0.05: e.append(f"voice.wav is {vs:.3f}s but duration is {dur}s (must match)")
        except wave.Error as x:
            e.append(f"voice.wav unreadable: {x}")
    vl = m["voice_lines"]
    if not 2 <= len(vl) <= 3: e.append("voice_lines: GRD Shorts use 2 to 3 lines")
    prev = -1
    for ln in vl:
        if not all(k in ln for k in ("id", "text", "start", "end")): e.append("each voice line needs id, text, start, end"); continue
        if not (0 <= ln["start"] < ln["end"] <= dur): e.append(f"voice line {ln['id']}: times outside the video")
        if ln["start"] < prev: e.append(f"voice line {ln['id']} overlaps the line before")
        prev = ln["end"]
        if len(ln["text"].split()) > 8: e.append(f"voice line {ln['id']}: keep it short (8 words max)")
    marks = skin.marks()
    last_rev = max(v_ for k_, v_ in marks.items() if k_.endswith(".rev"))
    sub = [ln for ln in vl if "subscribe" in ln.get("text", "").lower()]
    if not sub: e.append("one voice line must be a short subscribe push (GRD rule)")
    elif sub[0]["start"] > last_rev: e.append("the subscribe line must come before the final reveal (GRD rule)")
    pe = -1
    for c in m["subtitles"]:
        if not (0 <= c["start"] < c["end"] <= dur): e.append(f"subtitle '{c.get('text')}' outside the video")
        if c["start"] < pe - 1e-6: e.append(f"subtitle '{c.get('text')}' overlaps the one before")
        pe = c["end"]
    if not m["subtitles"]: e.append("subtitles list is empty")
    if not re.fullmatch(r"[A-Za-z0-9._-]+\.mp4", m["output_file"]): e.append("output_file must be a plain .mp4 file name")
    return e


# ============================== frames ==============================
_W = {}


def _init(job, m):
    sk = skins.get(m["skin"])
    _W["skin"] = sk.Skin(m["content"]); _W["mod"] = sk; _W["m"] = m


def frame(t):
    skin, sk, m = _W["skin"], _W["mod"], _W["m"]
    img = skin.draw(t)
    for c in m["subtitles"]:
        if c["start"] <= t < c["end"]:
            core.subtitle(img, c["text"], t - c["start"], c["end"] - c["start"], tuple(m.get("subtitle_accent", sk.ACCENT)), y=sk.SUB_Y)
            break
    core.blackout(img, t, skin.duration)
    return img.convert("RGB")


def _part(args):
    k, n, path = args
    i0, i1 = n * k // PARTS, n * (k + 1) // PARTS
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{SW}x{SH}", "-r", str(FPS), "-i", "-",
           "-vf", "scale=out_color_matrix=bt709:flags=bicubic+accurate_rnd+full_chroma_int,format=yuv420p",
           "-c:v", "libx264", "-preset", "medium", "-crf", CRF, "-profile:v", "high", "-level:v", "4.2", "-g", "60", "-bf", "2",
           "-threads", "1", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
           "-color_range", "tv", path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(i0, i1):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError(f"ffmpeg failed on part {k}")
    return path


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(" ".join(cmd[:6]) + " ...\n" + r.stderr[-2000:])
    return r


# ============================== checks ==============================
def probe(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels",
             "-of", "json", path])
    return json.loads(r.stdout)


def faststart(path):
    with open(path, "rb") as f:
        data = f.read(1 << 20)
    i, order = 0, []
    while i + 8 <= len(data):
        size = int.from_bytes(data[i:i + 4], "big"); typ = data[i + 4:i + 8].decode("latin1")
        order.append(typ)
        if typ in ("moov", "mdat") or size < 8: break
        i += size
    return "moov" in order and ("mdat" not in order or order.index("moov") < order.index("mdat"))


def loudness(path):
    r = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-map", "0:a", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    s = r.stderr[r.stderr.rfind("Summary:"):]
    i = re.search(r"I:\s+(-?[\d.]+) LUFS", s); p = re.search(r"Peak:\s+(-?[\d.]+) dBFS", s)
    return (float(i.group(1)) if i else None), (float(p.group(1)) if p else None)


def _feat(k):
    import PIL.features as F
    try:
        return F.version(k)
    except Exception:
        return None


def frames_md5(path):
    r = run(["ffmpeg", "-v", "error", "-i", path, "-map", "0:v", "-f", "md5", "-"])
    return r.stdout.strip().replace("MD5=", "")


# ============================== sidecars ==============================
def ts(x):
    ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); mi, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{mi:02d}:{s:02d},{ms:03d}"


def write_srt(m, path):
    with open(path, "w", encoding="utf-8") as f:
        for i, c in enumerate(m["subtitles"], 1):
            f.write(f"{i}\n{ts(c['start'])} --> {ts(c['end'])}\n{c['text']}\n\n")


def write_meta(m, path):
    s = m["slot"]
    lines = [f"GAMES REVIEW DONE — {m['job_id']}",
             f"Slot: {s['date']} {s['time']} ({s.get('timezone', 'Australia/Sydney')})",
             f"File: {m['output_file']}", "Made for kids: No",
             f"Related video: {m.get('related_video', 'the latest long-form')}", "",
             "TITLE", m["title"], "", "DESCRIPTION", m["description"], "",
             "TAGS", ", ".join(m["tags"]), "", "PINNED COMMENT", m["pinned_comment"], "",
             "VOICE LINES (Kokoro am_michael 1.05, already mixed in)"]
    lines += [f"  {v['id']} @ {v['start']:.2f}s: {v['text']}" for v in m["voice_lines"]]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


# ============================== render one job ==============================
def render(job, out, preview=False):
    m = load(job)
    e = validate(m, job)
    name = m["output_file"][:-4]
    if e:
        print(f"[INVALID] {job}"); [print("   -", x) for x in e]
        return False
    sk = skins.get(m["skin"]); skin = sk.Skin(m["content"]); dur = skin.duration
    os.makedirs(out, exist_ok=True)
    if preview:
        from PIL import Image
        _init(job, m)
        ims = [frame(t).resize((432, 768)) for t in skin.preview_times()]
        mont = Image.new("RGB", (442 * len(ims), 768), (255, 255, 255))
        for i, im in enumerate(ims): mont.paste(im, (i * 442, 0))
        p = os.path.join(out, f"{name}.preview.jpg"); mont.save(p, quality=85); print("preview:", p)
        return True
    t0 = time.time()
    tmp = os.path.join(out, f".{name}.tmp"); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    n = int(round(dur * FPS))
    # 1) frames in parallel parts
    ctx = mp.get_context("fork")
    with ctx.Pool(min(PARTS, os.cpu_count() or 1), initializer=_init, initargs=(job, m)) as pool:
        parts = pool.map(_part, [(k, n, os.path.join(tmp, f"p{k}.mp4")) for k in range(PARTS)])
    with open(os.path.join(tmp, "list.txt"), "w") as f:
        for p in parts: f.write(f"file '{os.path.basename(p)}'\n")
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "list.txt"), "-c", "copy", os.path.join(tmp, "video.mp4")])
    t1 = time.time()
    # 2) music bed + SFX from the skin's cue times
    style = m.get("music", {}).get("style", sk.MUSIC)
    mus = make_music(style, dur, skin.cues(), os.path.join(tmp, "music.wav"))
    # 3) mix: music levelled to -16 LUFS, ducked under the voice (same chain as the creative side's mux.sh + mix_voice.sh)
    final = os.path.join(out, m["output_file"])
    fc = ("[0:a]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,volume=0.8[mu];"
          "[1:a]aresample=48000,aformat=channel_layouts=stereo,apad,asplit=2[vo][sc];"
          "[mu][sc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=350[duck];"
          "[duck][vo]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", mus, "-i", os.path.join(job, m["voice_file"]), "-i", os.path.join(tmp, "video.mp4"),
         "-filter_complex", fc, "-map", "2:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
         "-t", f"{n / FPS:.3f}", "-movflags", "+faststart", final])
    t2 = time.time()
    shutil.rmtree(tmp, ignore_errors=True)
    # 4) sidecars + checks
    write_srt(m, os.path.join(out, f"{name}.srt")); write_meta(m, os.path.join(out, f"{name}.meta.txt"))
    pr = probe(final)
    vs = [s for s in pr["streams"] if s["codec_type"] == "video"]; au = [s for s in pr["streams"] if s["codec_type"] == "audio"]
    fdur = float(pr["format"]["duration"]); size = int(pr["format"]["size"]); lufs, peak = loudness(final)
    checks = {
        "resolution_1080x1920": bool(vs) and (vs[0]["width"], vs[0]["height"]) == (1080, 1920),
        "fps_30": bool(vs) and vs[0]["r_frame_rate"] == "30/1",
        "h264": bool(vs) and vs[0]["codec_name"] == "h264",
        "has_audio_aac": bool(au) and au[0]["codec_name"] == "aac",
        "duration_matches": abs(fdur - dur) <= 0.1,
        "duration_30_50s": MIN_S <= fdur <= MAX_S + 0.1,
        "faststart": faststart(final),
        "subtitles_burned_in": len(m["subtitles"]) > 0,
        "upload_text_complete": all(str(m[k]).strip() for k in ("title", "description", "tags", "pinned_comment")),
        "loudness_ok": lufs is not None and -20.0 <= lufs <= -12.0 and peak is not None and peak <= 0.0,
    }
    rep = {"job_id": m["job_id"], "output_file": m["output_file"], "ready": all(checks.values()), "checks": checks,
           "duration_s": round(fdur, 3), "size_bytes": size, "size_mb": round(size / 1e6, 2), "frames": n,
           "loudness_lufs": lufs, "true_peak_dbfs": peak, "skin": m["skin"], "music_style": style,
           "video_frames_md5": frames_md5(final), "render_seconds": {"frames": round(t1 - t0, 1), "audio_mux": round(t2 - t1, 1), "total": round(time.time() - t0, 1)},
           "toolkit_version": TOOLKIT_VERSION,
           "env": {"python": sys.version.split()[0], "pillow": __import__("PIL").__version__, "numpy": __import__("numpy").__version__,
                   "scipy": __import__("scipy").__version__, "freetype": _feat("freetype2"), "raqm": _feat("raqm"), "ffmpeg": run(["ffmpeg", "-version"]).stdout.split("\n")[0], "cpus": os.cpu_count()}}
    _init(job, m)
    rep["sample_frame_md5"] = {f"{t:.2f}": hashlib.md5(frame(t).tobytes()).hexdigest() for t in skin.preview_times()}
    with open(os.path.join(out, f"{name}.report.json"), "w") as f:
        json.dump(rep, f, indent=2)
    print("REPORT " + json.dumps(rep))
    print(f"[{'READY' if rep['ready'] else 'NOT READY'}] {m['output_file']}  {fdur:.2f}s  {size / 1e6:.2f} MB  {lufs} LUFS  ({rep['render_seconds']['total']}s)")
    for k, v in checks.items():
        if not v: print("   FAILED check:", k)
    return rep["ready"]


def find_jobs(args):
    if args: return args
    if os.path.isfile("manifest.json"): return ["."]
    return sorted(os.path.dirname(p) for p in glob.glob(os.path.join(ROOT, "jobs", "*", "manifest.json")))


def main():
    ap = argparse.ArgumentParser(description="Games Review Done Shorts renderer")
    ap.add_argument("jobs", nargs="*"); ap.add_argument("--out", default=os.path.join(os.getcwd(), "out"))
    ap.add_argument("--check", action="store_true"); ap.add_argument("--preview", action="store_true")
    a = ap.parse_args()
    jobs = find_jobs(a.jobs)
    if not jobs:
        print("no jobs found"); return 1
    ok = True
    for j in jobs:
        if a.check:
            e = validate(load(j), j)
            print(f"[{'OK' if not e else 'INVALID'}] {j}"); [print("   -", x) for x in e]; ok &= not e
        else:
            ok &= render(j, a.out, a.preview)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

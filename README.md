# Games Review Done — render toolkit (`yt-render-grd`)

Standalone renderer for **Games Review Done** (@GamesReviewDone) Shorts. It is separate from every other channel's toolkit
and shares no files or styles with them.

* **Claude (creative side)** picks the topic and skin, verifies the facts, and writes `script.json` (quiz content, voice
  lines, title, full description with sources, tags, pinned comment). `tools/make_voice.py` makes `voice.wav` (Kokoro
  `am_michael`, speed 1.05) and `manifest.json`. Claude pushes the job folder to `jobs/`.
* **GitHub Actions (render side)** runs `python3 render.py`. It draws every frame, synthesises the music bed and SFX,
  ducks them under the voice, burns in subtitles, and writes the MP4 and upload text. It needs no network, no Claude and no voice engine.
* **Brain** downloads the artifact, puts the MP4 in Drive (`Brain YT Backup/Games Review Done`) and the PC folder, marks it
  Ready, and does all uploading and scheduling. Nothing here touches YouTube or Drive.

```
render.py            runner: validate -> frames (4 parallel parts) -> music -> mix -> checks -> report
core.py              GRD drawing helpers (ported 1:1 from the creative toolkit) + subtitle pill + logo
music.py             music styles + SFX (numpy/scipy synth, no samples)
groove.py            table-driven music styles (one row per style), loaded by music.py
skins/               one module per look (locker.py = 14 Dec Roblox Odd One Out). See SKINS.md
assets/fonts/        Anton, Inter Black/Bold, Noto Color Emoji (OFL / Apache-2.0 licences included)
assets/brand/        GamesReviewDone_profile.png (top-right logo on every video)
jobs/<date>_short-<slug>/   script.json (source) · manifest.json · voice.wav · script.md
tools/               CREATIVE SIDE ONLY: make_voice.py, build_logo.py (the runner never runs these)
.github/workflows/render.yml
```

## Running it

```bash
sudo apt-get install -y ffmpeg libfribidi0     # ffmpeg 6.1.1; fribidi = Raqm text layout (already on GitHub runners)
python3 -m pip install -r requirements.txt     # Pillow 13.0.0, numpy, scipy
python3 render.py                              # every jobs/*/manifest.json -> ./out
python3 render.py jobs/<job>                   # one job
python3 render.py --check                      # validate only
python3 render.py --preview jobs/<job>         # 5-frame montage jpg (seconds, for a quick look)
```

On GitHub: every push that touches `jobs/**` (or the renderer) triggers **Actions → render-games-review-done**. It can also be
started by hand (*Run workflow*, optionally with one job folder). Results are in the run's artifact `grd-renders-<n>` (kept 30 days),
and a one-line summary per video is on the run page.

Per job, `out/` gets:

| file | what |
|---|---|
| `<output_file>.mp4` | finished Short |
| `<name>.meta.txt` | slot, title, full description, tags, pinned comment, Made for kids: No, related video, voice lines |
| `<name>.srt` | the same subtitles as a sidecar |
| `<name>.report.json` | checks, duration, size, loudness, `video_frames_md5`, `"ready": true/false` |

Exit code 1 if a manifest is invalid or an output fails a check. **Only mark a video Ready when `report.json` says `"ready": true`.**

## Output spec

| | |
|---|---|
| Video | 1080x1920, 30 fps CFR, H.264 High@4.2, CRF 19, preset medium, GOP 60, yuv420p, BT.709 tags, `+faststart` |
| Audio | music bed levelled to −16 LUFS ×0.8, sidechain-ducked under the voice (threshold 0.03, ratio 8, 20/350 ms), limiter 0.95; AAC 192 kb/s 48 kHz stereo. Same chain as the creative side's `mux.sh` + `mix_voice.sh`, so it lands about −17.6 LUFS like the existing Shorts |
| Length | 30–50 s (set by the skin timeline; validated) |
| Subtitles | burned in, Anton white on a dark pill with the skin's accent outline, centred at y≈1560 (above the Shorts UI zone), only while a line is spoken |
| Determinism | drawn frames are pixel-identical on any machine with the pinned versions (`sample_frame_md5` in report.json). The H.264 bytes are reproducible on the same CPU type (4 parts × 1 x264 thread) but differ slightly between CPU types (x264 SIMD float paths), so compare `sample_frame_md5`, not file hashes |

## GRD rules the renderer enforces

* Channel voice: Kokoro `am_michael` at speed 1.05; 2–3 short lines (≤8 words); **one line is a subscribe push before the final reveal**.
* Title ≤100 characters and ends with `#shorts`; description has source links (`http…`) and hashtags; tags ≤500 characters; pinned comment present; `made_for_kids: false`.
* Duration 30–50 s; `voice.wav` length = video length.

Rules the creative side must follow (not machine-checked): every video looks and sounds different (new skin or a clearly
re-themed one, new music style); no game logos, official art, characters, screenshots, trailer footage or real game audio; every fact
verified by web search in that run with sources in the description; quiz questions have one clearly correct answer; first 2 s put the challenge on screen.

## Making a new job (creative side)

1. Copy a job folder, rename it `jobs/YYYY-MM-DD_short-<slug>/`, edit `script.json` (see MANIFEST.md).
2. `python3 tools/make_voice.py jobs/<job>` → `voice.wav`, `manifest.json`, `script.md`.
3. `python3 render.py --check jobs/<job>` and `python3 render.py --preview jobs/<job>` (look at the montage).
4. Commit `jobs/<job>/` and push. Actions renders it.

A new look = a new skin (SKINS.md). The test job reproduces the 14 Dec Roblox Odd One Out Short.

## Licences

Anton and Noto Color Emoji: SIL OFL 1.1. Inter: SIL OFL 1.1 (Debian packaging notes Apache-2.0 for build files). Licence texts in `assets/fonts/`.
Kokoro-82M voice: Apache-2.0 weights. Logo, skins and music: made for this channel. Pillow: MIT-CMU. ffmpeg: Ubuntu package, external tool.

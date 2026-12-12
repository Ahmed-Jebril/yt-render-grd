# Voice (Games Review Done)

The voice is made on the creative side and shipped in each job as `voice.wav`. The runner only mixes it.

| | |
|---|---|
| Model | Kokoro-82M v1.0 via `kokoro-onnx` on CPU (Apache-2.0 weights, offline, free) |
| Model files | `kokoro-v1.0.onnx` sha256 `7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5`, `voices-v1.0.bin` sha256 `bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d` — https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0 |
| **Channel voice** | **`am_michael`, speed 1.05, en-us** (same as every GRD Short since 6 Dec) — render.py rejects any other |
| Per-line prep | trim leading/trailing silence (−40 dB), high-pass 80 Hz, loudnorm I=−14 / TP=−1.5 / LRA=7 (the old `mix_voice.sh` prep) |
| Track | 24 kHz mono 16-bit, exactly the video length, each line placed at its `at` time, silence between |
| Lines | 2–3 per Short, ≤7 words ideal (8 max): hook at the start, **subscribe push before the final reveal**, comment ask in the outro |

Setup and use:
```bash
pip install --break-system-packages kokoro-onnx soundfile
mkdir -p tools/kok && cd tools/kok
curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
cd ../.. && python3 tools/make_voice.py jobs/<job>
```
Tips: write numbers as words in `say` ("twenty eleven"); write capitals without dots ("GTA", not "G.T.A.").

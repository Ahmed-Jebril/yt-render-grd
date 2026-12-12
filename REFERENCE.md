# Reference renders — job `jobs/2026-12-14_short-roblox-odd-one-out`, toolkit 1.0.0

| | Claude workspace (13 Dec) | GitHub Actions run #2 (49025457457) |
|---|---|---|
| env | Python 3.13, 2 CPUs | Python 3.12.16, 4 CPUs (ubuntu-24.04) |
| Pillow / numpy / scipy / FreeType / Raqm | 13.0.0 / 2.5.3 / 1.18.1 / 2.14.3 / 0.11.0 | same |
| ffmpeg | 6.1.1-3ubuntu5 | same |
| ready | true (10/10 checks) | true (10/10 checks) |
| duration / frames | 45.000 s / 1350 | 45.000 s / 1350 |
| loudness | −17.6 LUFS | −17.6 LUFS, true peak −4.0 dBFS |
| size | 5,563,319 bytes | 4,873,017 bytes |
| render time | ~65 s | 42.3 s (frames 34.4 s) |
| **sample_frame_md5** (drawn frames, before encoding) | 1.00 `cbe8ef0b…5bc5` · 5.40 `905101ee…8efd` · 16.80 `04e0d8d9…87eb` · 39.60 `9318d60b…cd69` · 43.00 `eadec0e8…6841` | **identical** |
| video_frames_md5 (decoded H.264) | `2a5aba3483ff0be01c0dc3c664235aca` | `2c0d1073faacb729caa460b941a9a867` (differs) |

Meaning: the picture the runner draws is pixel-for-pixel what Claude draws. Only the H.264 compression differs, because x264's
float/SIMD paths differ between CPU types. Same quality setting (CRF 19), same audio. Two renders on the same machine are byte-identical.

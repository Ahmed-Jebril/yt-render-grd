# Reference render (Claude workspace, 13 Dec 2026)

Job `jobs/2026-12-14_short-roblox-odd-one-out`, toolkit 1.0.0. Environment: Python 3.13, Pillow 13.0.0, numpy 2.5.3, scipy 1.18.1, ffmpeg 6.1.1-3ubuntu5, 2 CPUs.

| | |
|---|---|
| file | GRD_Mon14_0700_Roblox_Odd_One_Out_RUNNERTEST.mp4 |
| duration | 45.000 s, 1350 frames, 1080x1920, 30 fps |
| size | 5,563,319 bytes (5.56 MB) |
| loudness | -17.6 LUFS (the original 14 Dec Short: -17.6 LUFS) |
| video_frames_md5 | `2a5aba3483ff0be01c0dc3c664235aca` |
| render time | about 65 s on 2 cores |

Two renders in a row gave byte-identical MP4s. On the runner, compare `video_frames_md5` in report.json: if Pillow/numpy/scipy/ffmpeg
versions match it should be identical; Python 3.12 vs 3.13 doesn't change the drawing.

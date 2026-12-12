# Job package format (format_version 1)

A job is one folder in `jobs/`, named `YYYY-MM-DD_short-<slug>`:

| file | who writes it | runner needs it? |
|---|---|---|
| `script.json` | Claude (by hand) | no (source) |
| `voice.wav` | `tools/make_voice.py` | **yes** |
| `manifest.json` | `tools/make_voice.py` (= script.json + resolved voice times + subtitles + duration) | **yes** |
| `script.md` | `tools/make_voice.py` | no (for humans) |

So for a new topic Claude only sends **script.json + voice.wav + manifest.json**.

## script.json

```json
{
  "format_version": 1,
  "channel": "Games Review Done",
  "job_id": "GRD-S-20261214-roblox-odd-one-out",          // GRD-S-YYYYMMDD-slug
  "video_type": "short",
  "slot": {"date": "2026-12-14", "time": "07:00", "timezone": "Australia/Sydney"},
  "related_video": "latest long-form title",              // reminder for Brain (Related video field)
  "title": "Roblox ODD ONE OUT: Can You Spot All 5? 🔍 #shorts",   // ≤100 chars, ends with #shorts
  "description": "… hashtags … Sources: https://…",        // FULL description, links + hashtags required
  "tags": ["roblox", "…"],                                 // ≤500 chars total
  "pinned_comment": "…",
  "made_for_kids": false,
  "skin": "locker",                                        // a module in skins/
  "music": {"style": "poppunk"},                           // a style in music.py (default = the skin's)
  "output_file": "GRD_Mon14_0700_Roblox_Odd_One_Out.mp4",  // GRD_<Ddd><DD>_<HHMM>_<Slug>.mp4
  "content": { … skin-specific, see the skin's docstring … },
  "lines": [
    {"id": "RB1", "text": "Roblox odd one out. Spot it!", "at": "intro+0.3"},
    {"id": "RB2", "text": "Subscribe if you spot this one!", "at": "r5+1.2"},
    {"id": "RB3", "text": "How many did you spot? Comment!", "at": "out+0.4", "say": "optional pronunciation"}
  ]
}
```

`at` is seconds or a skin timeline mark ± seconds. Marks (locker and every quiz-style skin): `intro`, `r1`…`rN` (round start),
`rN.on` (timer starts), `rN.rev` (reveal), `out` (outro), `end`.

## Fields make_voice.py adds for manifest.json

| field | meaning |
|---|---|
| `duration` | video length in seconds (from the skin timeline); `voice.wav` has exactly this length |
| `voice` | engine, `am_michael`, speed 1.05, en-us, 24 kHz mono, prep notes |
| `voice_file` | `voice.wav` |
| `voice_lines[]` | `{id, text, say?, at, start, end}`, with start/end in seconds |
| `subtitles[]` | `{start, end, text, line}`: one chunk at a time (lines over 22 chars split at sentence ends) |

Optional: `subtitle_accent: [r,g,b]` overrides the skin's pill outline colour.

## locker skin content

```json
{"game": "ROBLOX", "title": "ODD ONE OUT", "tagline": "Spot it before the bell! 5/5?",
 "rounds": [{"level": "EASY", "question": "Which one is NOT\na Roblox thing?",
             "options": ["ROBUX", "ROBLOX\nSTUDIO", "V-BUCKS", "ADOPT ME!"], "odd": 2, "why": "V-Bucks is Fortnite's currency"}],
 "outro": {"line1": "HOW MANY", "line2": "DID YOU SPOT?", "comment": "Comment your score _/5", "subscribe": "SUBSCRIBE FOR PART 2"}}
```
3–5 rounds; levels EASY / MEDIUM / HARD / INSANE (ramp up); `\n` breaks lines. Timeline: 2.4 s intro, 7.6 s per round
(timer 1.0–6.4 s, then reveal), 4.6 s outro → 5 rounds = 45.0 s.

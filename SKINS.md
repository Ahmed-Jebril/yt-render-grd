# Skins (GRD looks)

GRD's hard rule: **every video must look and sound different.** So unlike a one-skin channel, this toolkit keeps a library of
skins. A skin = background scene + layout + timer gimmick + colours + reveal effect, with a default music style. The manifest
picks one, and the content (questions, answers, texts) comes from the manifest.

| skin | look | default music | first used |
|---|---|---|---|
| `locker` | school hallway, 2x2 blue lockers with label plates, wall-clock timer, odd locker turns red and swings open (ODD ONE!), green ticks | `poppunk` | Mon 14 Dec 2026 (Roblox Odd One Out) |
| `fireworks` | New Year's Eve: night skyline, fireworks, 4 gold marquee panels, ball-drop countdown pole = timer, right panel lights gold + bursts | `trap` | Fri 1 Jan 2027 (GTA New Year quiz) |
| `reef` | underwater: light rays, kelp, rising bubbles, answers in 4 air bubbles, AIR bar of 10 bubbles = timer, wrong bubbles pop, CORRECT! | `chip` | Sat 2 Jan 2027 (Minecraft quiz) |
| `arcade` | retro arcade: neon grid floor, CRT screen with scanlines, 4 arcade buttons (red/blue/green/yellow), 5 coins drain + INSERT COIN = timer, +1000 HIGH SCORE! | `dnb` | Sun 3 Jan 2027 (CoD quiz) |
| `departures` | station departure board: split-flap question, 4 PLATFORM rows, DEPARTS IN 0:05 + station clock = timer, BOARDING (green) / CANCELLED (red) | `funk` | Mon 4 Jan 2027 (EA FC quiz) |

Before each batch, check the playbook style table and use a skin + music style that hasn't run recently. Re-using a skin is
only OK with a clearly different theme (change colours, scene props and music); otherwise build a new one.

The four 2027 skins share `skins/_quiz4.py` (4-answer quiz, same timeline as locker, content key `answer` = right option, intro drawn fully from frame 1).

## Adding a skin (creative side)

1. Copy `skins/locker.py` to `skins/<name>.py`. Most existing looks in the project's `claude/toolkit/dayN.py` port almost line
   for line: replace their constants and frame function, read texts from `self.c` (content) instead of module lists, and keep
   `brand(img)` at the end of `draw()`. Don't call `blackout()` (render.py does it after the subtitles).
2. Provide: `NAME`, `MUSIC`, `ACCENT` (subtitle outline colour), `SUB_Y` (pill centre; keep it ≤1600 and clear of key text),
   `validate(content)`, and `Skin(content)` with `.duration`, `.marks()`, `.cues()` (SFX times: whoosh / tick / hit / big / riser / type / pop),
   `.preview_times()`, `.draw(t)`.
3. Register it in `skins/__init__.py`.
4. New music style: port it from `claude/toolkit/music2.py` into `music.py` as a function `style(S, cue)` (use `S.kick`, `S.tone`,
   `S.noise`, … instead of the globals) and add it to `STYLES`. Keep the shared seed so beds stay reproducible.
5. `python3 render.py --preview jobs/<job>`, check the montage, then render once.

Helpers in `core.py`: `text_el`, `putv`, `fit`, `mfit`, `card`, `layer`, `radial`, `toimg`, `emoji_img`, `paste_c`, `seq`, `fade`, `ease`, `qphase`,
fonts `ANTON`, `INTER_BL`, `INTER_B`, `EMOJI`. No game logos, official art, characters or screenshots in any skin.

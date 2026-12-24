"""Skin registry. Each skin module provides NAME, MUSIC (default music style), ACCENT, SUB_Y,
validate(content) -> [errors], and Skin(content) with .duration, .marks(), .cues(), .preview_times(), .draw(t) -> RGBA.
To add a skin: copy skins/locker.py, change the look, add it to SKINS below. See SKINS.md."""
from skins import locker, fireworks, reef, arcade, departures
from skins import themepark, kiln, treasuremap, varroom, candy, graffiti, farm, dancefloor, lab, portals, vending, newsroom, cointoss

SKINS = {m.NAME: m for m in (locker, fireworks, reef, arcade, departures,
                          themepark, kiln, treasuremap, varroom, candy, graffiti, farm, dancefloor, lab, portals, vending, newsroom, cointoss)}


def get(name):
    if name not in SKINS:
        raise KeyError(f"unknown skin '{name}'. Available: {', '.join(sorted(SKINS))}")
    return SKINS[name]

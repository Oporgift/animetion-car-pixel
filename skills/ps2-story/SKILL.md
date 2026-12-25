---
name: ps2-story
description: Makes a full multi-scene PlayStation-2-era story reel (9:16, 15 to 90 s) synced to a voiceover with Thai or English captions, Thai/English PS2 HUD, custom logos/props, and procedural console SFX. Use when the user wants a multi-scene PS2-style narrative video, ad, or voiceover reel beyond the single-shot /ps2 chase.
---

# /ps2-story

Multi-scene PS2-era 3D story engine built on the `/ps2` Three.js style kit (`Stage`, wet reflections, painted low-res textures, per-vertex lamps, neon, fog, motion ghosting, CRT scanlines) paired with a fast Playwright + ffmpeg renderer and procedural console SFX mixer.

## Project structure

Each story lives in its own folder (e.g. `projects/<slug>/`):
- `project.json`: metadata, duration, voiceover path (`assets/voice.mp3`), and timed `sfx` array (`[{"t": 2.0, "sfx": "chime", "vol": 0.5}]`)
- `index.html`: Three.js PS2 Style Kit + multi-scene timeline exposing `window.DURATION`, `window.ready`, and `window.renderAt(t)`
- `assets/`: voiceover audio, brand logos, or textures

## Build commands

1. **Preview snapshots** (fast, ~1s per frame + Instagram safe-area sheet):
```bash
python3 skills/ps2-story/build.py projects/<slug> --stills 2,12,17,25,35,46,56,62,69
```
2. **Full render** (1080x1920, 30 fps, mixed voiceover + SFX, contact sheet):
```bash
python3 skills/ps2-story/build.py projects/<slug>
```

## Available procedural SFX (`sfx.py`)
`chime`, `press`, `whoosh`, `negative`, `tick`, `download`, `stamp`, `star`, `powerup`, `mission_passed`, `gasp_alert`, `cta_chime`.

## Key rules
- Keep all HUD elements and captions inside Instagram's safe zone (`x: 100..980`, `y: 220..1500` on 1080×1920).
- Set `ghost = 0` for ~0.06s right after any hard scene cut so the PS2 motion-ghost never bleeds the previous scene into the new one.
- Every frame must be a pure function of `t` (no accumulated state) so snapshots and video render deterministically.

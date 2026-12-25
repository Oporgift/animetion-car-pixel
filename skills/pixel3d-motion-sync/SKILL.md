---
name: pixel3d-motion-sync
description: The owner's approved video style for ANY object or mechanism (not only engines). Makes vertical 9:16 3D pixel-art explainer clips synced to a Thai voiceover, with textured brushed metal, dark pixel outlines, Bayer dither reveals, cutaways, exploded views, a Thai pixel HUD and machine sound that follows the picture (Three.js in installed Chrome, Python and FFmpeg). Use when the user gives a voiceover file or topic about how something works, asks for a clip in their usual style, or wants an existing clip of this kind changed. A flat toon / low-poly look is available on request.
---

# Pixel-3D Motion & Audio-Sync

Read `MY_STYLE.md` first and look at `examples/pen_click/contact_sheet.png`. That click-pen clip is the look the owner approved for every topic. `MY_STYLE.md` holds the look, the on-screen text, the clip length, the delivery folder and the step-by-step workflow. If anything here disagrees with it, `MY_STYLE.md` wins.

Ask the owner before guessing about a mechanism, a part name or a word in the voiceover, because a wrong mechanism ruins the clip. Otherwise go ahead without waiting for approval, unless they asked to see preview frames first.

## Pick the look

- **Textured metal (default):** brushed metal, studio reflections, dark outlines, dithered gas, sparks and dust. `scripts/new_clip.sh` starts from the approved pen clip. Recipes are in `references/texture_and_particles_guide.md`, and `templates/textured_fx_template.html` shows them in one scene.
- **Flat toon / low-poly (only when the user asks for it):** `templates/scene_template.html`, with `MeshToonMaterial`, a 3-step `NearestFilter` gradient map and inverted-hull outlines.

## Tools that work on this machine

- **Start and render:** `scripts/new_clip.sh <name>`, then `scripts/render_clip.sh <name> preview <times>` and `scripts/render_clip.sh <name> full "<title>"`.
- **Capture:** `render_clip.sh` calls `scripts/capture_chrome.mjs`, which uses the installed Chrome. `scripts/capture_frames.mjs`, `scripts/render_frames.sh` and `templates/terminal_templates.sh` are for computers that have Playwright, which this one does not.
- **Text:** draw all on-screen text after capture with `scripts/hud_thai.py`, because browser fonts blur Thai and misplace its marks. Run it with `<repo-root>/.venv/bin/python` (which has `pillow`, `numpy`, `uharfbuzz`, `freetype-py`).
- **Audio:** `pixel_engine/audio.py` and `machine_audio.py` (see the `pixel-engine` skill). Take hit times from the same motion that drives the picture. Compute an on-screen spectrum from the real audio.

## Rendering

- Render at 360×640 with `antialias: false`, then scale 3× to 1080×1920 with nearest neighbor, so the pixels stay crisp. For a chunkier retro look use 270×480 and 4×.
- Reveal the inside of an object with the 4×4 Bayer dither shader, not an alpha fade, because a fade looks blurry at this size.
- Pick one palette from `references/color_palettes.json` and give each part its own color.
- Use a perspective camera for the hook, orbit and exploded view, and an orthographic one for cutaways.

## Time and motion

- Drive animation, HUD, particles and camera from one function of `t = frameIndex / fps`, so every frame can be captured on its own. Use `seededRand(i)` in place of `Math.random()` and `Date.now()`.
- For slow motion, integrate speed over time (`revs(t)`, `machineTime(t)`). `t * speed` makes parts jump when the speed changes.
- The page exposes `window.seekTo(seconds)` and `window.getMeta()` (`{ width, height, duration, fps, bpm }`) for the capture script.

## Story

Fit the scenes to the voiceover and follow the story order in `MY_STYLE.md`. For a machine, `references/storyboard_template.json` and `references/examples_timelines.json` offer a longer 6-beat outline to borrow from: hook, slow-motion reveal, hero orbit, cutaway, exploded view, real-time finish. Skip beats the voiceover does not cover.

## More examples

- `examples/pen_click/`: complete approved reference (scene, HUD, audio, build script, and preview contact sheet).
- `references/shader_and_fx_guide.md`: shader code for dither, outlines and effects.

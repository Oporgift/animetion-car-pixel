---
name: 8bit-engineering-explainer
description: Create vertical 8-bit pixel-art engineering explainer videos like @8bitengineering - low-poly 3D (Three.js) + Bayer dither/pixelation postprocess + Remotion HUD, labels, timers. Use for "how X works" missile/engine/helicopter/rocket animations.
---

# 8bit Engineering Explainer

## Stack (do not use AI video model)
- Remotion 1080x1920, 30fps, 25-35s for composition/HUD/render
- @remotion/three + three + @react-three/fiber for low-poly 3D scene
- Postprocess: render at 270x480, upscale nearest-neighbor, Bayer 4x4 dither, color quantize 24-32 colors, slight CRT scanline. Reference: hwanhuh/three.js-pixel-art-shader, niccolofanton/dithering-shader
- Font: Press Start 2P / VT323. HUD box: navy #0A1028, white 2px border, white line1, cyan #38D6F5 line2, orange #FF8A2A for title keyword.

## Visual Grammar
- Dark navy night -> sunrise gradient -> daylight terrain. Speed lines = thin white streaks rushing past camera.
- Subject: simple primitives only. Cylinder body, cone nose, box wings/fins. Flat MeshStandardMaterial, no textures.
- Camera: orbit / chase / top-down, always moving, easeInOut between beats. Never static >1s.
- Labels: small navy tag + 1px leader line + dot on part (WINGS, TAIL FINS, AIR SCOOP, FAN, FUEL BURNS, AIR IN)
- Top-left telemetry: `T+0:00:15  3 KM` yellow numbers, fast-forward icon during timelapse.
- Particles: square pixels only. Blue = air in, orange/yellow = fuel/exhaust, grey cubes = debris, soft low-poly spheres = smoke/fireball.

## Beat Sheet Template (Tomahawk example, swap subject)
1. 0-4s HOOK: Title card HOW A [X] WORKS, vertical launch, booster flame + smoke column, tilt to horizontal.
2. 4-8s TRANSFORM: "THE ROCKET DROPS OFF. / WINGS SNAP OUT." booster falls, wings/fins/air-scoop deploy, label each.
3. 8-12s CUTAWAY: "A TINY JET ENGINE / TAKES OVER" body transparent, particle flow AIR IN -> FAN -> FUEL BURNS -> exhaust.
4. 12-16s TIMELAPSE: "IT FLIES LOW / FOR NEARLY 2 HOURS" telemetry races 3KM->1,597KM, ocean->sunrise->forest, speed lines intensify.
5. 16-21s SENSOR 1: "IT MATCHES THE HILLS / TO A STORED MAP" top-down, cyan radar beam down, bottom HUD graph RADAR vs MAP SEARCHING -> MATCH (green).
6. 21-26s SENSOR 2: "NEAR THE TARGET, A CAMERA / MATCHES A PHOTO" wireframe boxes scan buildings, PHOTO MATCH green badge.
7. 26-30s CLIMAX: "THEN IT POPS UP / AND DIVES" silhouette vs sunset, dive to X target, white flash.
8. 30-34s PAYOFF: low-poly fireball expands to smoke mushroom, square debris, end card.

## Rules
- One idea per beat, max 6 words on screen. Typewriter reveal HUD text.
- Explain mechanism, not specs. Show cause -> effect with particles/labels.
- Terrain: instanced cone trees, checkerboard fields, flat boxes for buildings. No realistic assets.
- Sound: chiptune loop + whoosh on transitions, beep on MATCH. (optional ElevenLabs)

## Prompt to run
"Use 8bit-engineering-explainer skill. Make 30s vertical Remotion+Three.js video: HOW A [SUBJECT] WORKS. Beats: [list 6-8 mechanisms]. Pixel dither postprocess, navy/cyan/orange HUD, telemetry top-left, labels with leader lines, square particles. Render MP4 and check frames at each beat."

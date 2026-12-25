# Texture, light and particle guide
Working code for all of this: the FX KIT block in `templates/textured_fx_template.html`.

## What the reference clip does (rotary engine, 35 s, 30 fps)
- Low-resolution render with hard pixels, but **real metal**: brush marks, lathe rings, reflections. Not flat colour.
- Dark grey studio, one warm key light, strong vignette. The machine is the only bright thing.
- Colour lives in the gas only: blue-grey intake, yellow-white ignition, orange-red burn, brown exhaust. The metal stays grey.
- Gas is a dithered fill plus many small lit balls that crowd together as the chamber shrinks.
- Ignition throws warm light on the nearby metal. Exhaust pipes glow red as the engine works harder.
- Scenes change by Bayer dither, not by fade.
- HUD: caption card with an orange bar (white line, then orange line), a speed scale 1/32 to 1X with a sliding marker, an RPM bar, numbered chapter badges, a big sound word on the bang.
- Pacing: hook at full speed, then slow to 1/32 to explain, then double the speed step by step back to 1X.
Copy the technique only. Never reuse its name, footage, text or car.

## Textures (drawn in code, no image files)
| Helper | Use for |
|---|---|
| `T.brushed(r)` | housings, pistons, pipes |
| `T.turned(radius)` | gears, discs, bearings (rings centred on the part) |
| `T.cast(r)` | castings, walls, floor, rubber |
- `metal(color, map, roughness)` uses the same map for colour and bump, so scratches catch light.
- Extruded shapes take texture coordinates from world units: use a repeat of about 0.3-1.
- Metal needs `scene.environment` (`studioEnv()`). Without it metal renders black. Faces that look at the camera reflect the box behind the camera; raise that box if they go dark.

## Particles (position = function of index and time only)
`swarm(scene, geometry, material, n)` returns an update function; return `null` for a hidden particle.
- **Gas balls:** move with the machine angle, stay between piston crown and roof, enter and leave with the valves.
- **Sparks:** born at the exact ignition angle (`timeAt(...)`), then age in seconds. Clip them at the walls.
- **Smoke:** dithered puffs that grow and darken; stronger at high speed.
- **Dust:** tiny warm specks drifting in front of the machine; keep it faint.
- Set `depthWrite:false` on every particle and on dithered gas, or the ink pass draws black rings and darkens the gas. Draw order: gas `renderOrder` 1, particles 2.

## Final pass
`present(scene, camera)`: tone map, dark ink line where depth breaks, vignette, then 22 colour steps with a 4x4 Bayer pattern. Change `levels` (fewer = more retro) and `ink` (lower = more lines).

## Check before the full render
Look at single frames of: ignition (gas orange, not blown out to white), the darkest scene (gear still readable), the widest shot (HUD does not cover the machine), and one frame of every caption.

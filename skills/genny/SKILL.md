---
name: genny
description: Generate game sounds and music as .wav files with the genny CLI from a free-form request, e.g. "/genny 10 notification sounds", "/genny bell + hit", "/genny a 4 bar bossa nova loop", "/genny cat meows and is thrown in a blender". Use whenever the user wants sound effects, UI sounds, jingles, stingers, music loops in any style, drums, instrument samples, short spoken words/letters/numbers, or any audio for a game or app.
---

# genny — make sounds from a one-line request

`genny` synthesizes sounds, music and speech offline into WAV files from JSON specs. You are the sound designer: turn the request into specs, render them, verify them, report the files. Do not ask clarifying questions; make reasonable choices and say what you chose.

**This skill names no instruments, drums, sfx or effects on purpose: the installed tool knows what it has, so always ask it** (step 1). That way new voices are usable the moment they exist, and nothing here goes stale.

## 0. Check the tool

```
genny --version
genny manual
```
If `genny` is missing: `git clone https://github.com/ogomez92/genny`, then `python install.py --tool` in that folder (installs the command with uv and refreshes this skill). If `genny manual` is an unknown command, the install is old: `git pull` in the clone and run `python install.py --tool` again. If uv fails with `os error 448` ("untrusted mount point") on a managed Python, add `--python "C:\Program Files\Python314\python.exe"` to use the system Python.

## 1. Learn the format and the catalog (once per session)

```
genny manual               # spec format, notation, tempo, mixing and design rules (read it all; ~13 KB)
genny catalog              # every instrument family, drum, sfx, effect, music style, scale and chord, by name
```
Then look up only what the request needs:

```
genny list instruments|drums|sfx|fx|speech <filter>   # description, register (range), params and defaults; e.g. `genny list sfx door`
genny manual <topic>                                   # music, speech, nature, foley, pinball, vehicle, loops (listed at the end of `genny manual`)
genny styles [name]                                    # music: list the styles, then print the nearest one's worked loop
genny list --json                                      # everything, when you need exact params
```
Never write a voice, drum, sfx, effect or param name you have not seen in these outputs. Unknown names are rejected with the allowed list: fix them from that list.

## 2. Interpret the request

**Realism first.** Unless the request is for music, or the thing really is a bell, chime, ding or musical tone (doorbell, microwave, elevator, jingle, instrument sample), build the sound as foley: what the object or action physically sounds like (clicks, taps, latches, thuds, rustles, slides, scrapes, pops, whooshes, splashes, mechanical parts). Find the pieces with `genny list sfx <word>` and `genny list drums <word>` (search for the material or action: `wood`, `metal`, `paper`, `water`, `click`, `door`...), shape them with filters and a short room reverb from `genny list fx`. A pickup, confirm, menu move or notification gets a physical sound (a card slide, a soft latch, a pouch rustle, a coin on a table) rather than a ding. Tonal voices only when the request names them, asks for music/jingles/stingers or a retro/arcade/chiptune style, or the project's existing sounds are clearly tonal. When unsure, render the realistic version first and offer a tonal variant.

- **"N <category> sounds"** → N distinct sounds; vary voice, pitch, contour (rising/falling), length and effects; no near-duplicates. Default 1 for a singular request, 5 for a plural one without a number.
- **"A + B"** → one sound layering A and B on one timeline; 2–3 variations unless told otherwise.
- **Descriptive requests** ("cat meows and is thrown in a blender", "haunted elevator ding") → split the scene into stages, find each stage's generator with `genny list sfx <word>` (animals, nature, household, weapons, vehicles, machines, crowds, sci-fi, footsteps...) and `genny manual <topic>` for its recipe; spoken words go in a `speech` layer (`genny list speech`, `genny manual speech`; `genny say "text" --show` shows the phonemes). Place stages with `at` so the story reads left to right; 1–4 s total.
- **Music** (loop, theme, stinger, jingle) → `genny manual music`, then `genny styles <nearest style>` and write your own notes in that style's instrumentation and groove: change key, progression and melody. Set `"bpm"` (times in beats), `"beats"` for the length, `"loop": "fold"` when it will loop. Default 4 bars (8 for slow styles).
- **Style words** ("retro", "cinematic", "lo-fi", "spooky", "warm", a country or region...) → the style table in `genny manual music` maps them to voices; confirm each name in `genny catalog`.

## 3. Write a batch and render it

One batch file per category under `sounds/<slug>/` in the working directory (or where the user said), descriptive file names:

```json
{"out_dir": "sounds/notifications", "sounds": [
  {"out": "latch_soft.wav", "layers": [{"type": "sfx", "kind": "<from genny list sfx>", "params": {}}],
   "fx": [{"type": "<from genny list fx>", "mix": 0.15}]}]}
```
```
genny render sounds/notifications/batch.json --quiet
```
Read the final `N rendered, M failed` line; fix every `ERROR in spec #i` (usually a name or param: check `genny list <what> <filter>`) and re-render. Keep the batch JSON next to the WAVs so the user can tweak and re-run.

## 4. Verify and report

- `genny info <files>`: durations and peaks as intended; for anything tonal `sharp` ≤ ~2.0 and `above5k` ≤ 3 %. Above that it bites (the user hears it as piercing): lower the register or `vel`, use the voice's brightness param (`genny list instruments <name>`), add a lowpass, or swap the voice, and re-render.
- Report the files with one short phrase each (what it is, which param varies it). Mention `genny play <file>` and re-running `genny render <batch.json>` after edits. Keep it short.

## Quality rules

- UI/notifications 0.05–0.6 s; stingers 1–4 s; never over ~6 s unless asked (loops: as many bars as asked). Normalize around -1 to -3 dB.
- **Never piercing**: write each instrument inside its `range` (shown by `genny list instruments`), keep hats/cymbals/shakers at `gain` 0.25–0.4, avoid raw oscillators with high cutoffs and treble boosts unless harshness is the point, never disable `max_loudness`.
- Layer 2–4 things (body + transient + tail) rather than one raw oscillator. Small reverb on anything melodic; UI clicks dry; foley gets a small room only when it should sit in a space.
- Pitch: frequency params are Hz (`"freq": 55` = 55 Hz); in notes/steps a bare integer is a MIDI note, so write Hz as `"110hz"`.
- Render first, then offer variations.

## Sounds for games (runtime cues)

When the sounds feed a game engine that loops or positions them (the user's audio games):
- **Loops that mark a place pulse fast**: ≤ ~0.5 s between onsets; a player cannot steer toward something heard every 1.5 s.
- **Several of one kind overlap**: plan per-instance pitch offsets (variants a few semitones apart, or pitch at runtime) so they do not merge.
- **Positional cues**: mono (stereo effects make stereo files: end with the mono effect), with a bright component above ~2 kHz so binaural panning can place them.
- **The player's own continuous bed** (engine, wind, wheels) keeps nothing above ~2.5 kHz; raspy timbre reads as "too loud" long before level does.
- **Per-pitch sample sets** (the game re-pitches them): one spec per reference pitch, identical apart from the note, no tremolo/vibrato/detune baked in (`genny manual music`).
- **Objects sound like the object** (a fuel can = metal tonk + slosh + glug, not a drone): foley from shaped noise, tones only for abstract signals.
- **Informational speech** (scores, countdowns, menus) usually belongs to the game's screen reader; render speech only for voices that come from somewhere in the world.

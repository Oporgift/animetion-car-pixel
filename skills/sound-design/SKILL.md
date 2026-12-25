---
name: sound-design
description: >-
  Procedural sound design, rhythmic beats, zoom-reactive engine/machinery SFX,
  cinematic transitions (whoosh, riser, impact, tapestop), and BS.1770 (-14 LUFS)
  mastering powered by the GitHub `whaleyxbt/claude-motion` `sfx/` engine integrated
  with `egn01/pixel_engine`. Use whenever creating, upgrading, or syncing music,
  beats, engine rhythm, or sound effects for any video clip in `egn01`.
---

# Sound Design & Zoom-Reactive Engine Rhythm (`egn01`)

Installed from **[whaleyxbt/claude-motion](https://github.com/whaleyxbt/claude-motion)** (`MIT License`, original upstream skill saved in `SKILL_upstream.md` and rocket-engine reference in `references/engine_sound_example.py`), integrated directly into `egn01/sfx/` and `egn01/pixel_engine/audio.py`.

## Architecture

| Module | Role |
|---|---|
| `sfx/synth.py` | Pure-Python 48 kHz generators: `click`, `key`, `blip`, `pop`, `chime`, `whoosh`, `riser`, `impact`, `scratch`, `pad`, `envelope`, `bandnoise` |
| `sfx/dsp.py` | PolyBLEP oscillators (`saw`, `pulse`, `sine`), time-varying filters (`svf`, `biquad`, `lp`, `hp`, `bp`, `sweep`), `reverb`, `pingpong`, `crush` (8-bit), `stutter`, `tapestop`, `compress` |
| `sfx/loudness.py` | ITU-R BS.1770-4 / EBU R128 integrated LUFS + 4x true-peak metering |
| `sfx/mix.py` | Standalone stereo `Mix` with automatic `-14 LUFS` mastering (`python -m sfx --list`) |
| `pixel_engine/audio.py` | `AudioTrack` — bridges `sfx/` directly into `egn01` clip scripts with `add_zoom_engine_rhythm`, `add_rhythm_beat`, `add_whoosh`, `add_riser_impact`, `add_tapestop`, `add_pad_bed`, `mix_voiceover`, and `export_wav(..., target_lufs=-14.0)` |

---

## Mandatory Sound Design Blueprint for `egn01` Clips

Every mechanical/engineering reel should feel **alive, tactile, and rhythmically exciting** — especially when the camera zooms into the machine!

### 1. Zoom-Reactive Engine & Machinery Rhythm (`add_zoom_engine_rhythm`)
Whenever the camera zooms into an engine, gear train, turbine, lock, watch, or mechanism, drive the audio directly from the **same `zoom_fn(t)` and `rpm_fn(t)`** used by the animation:

```python
audio.add_zoom_engine_rhythm(
    t_start=0.0,
    t_end=DURATION,
    zoom_fn=lambda t: camera_zoom(t),   # 1.0 = wide, 2.0–3.0 = close-up inside machine
    rpm_fn=lambda t: machine_rpm(t),    # real-time speed / slow-mo speed / x2 ramp
    cylinders=4,                        # pulses per revolution (e.g., 4, 5, 6, or gear teeth)
    base_hz=58.0,                       # fundamental low rumble pitch
    gain=0.26,
    mechanical_clicks=True,
)
```
What this automatically creates as you zoom in:
- **Filter Opening (SVF Low-Pass Sweep)**: Sound moves from muffled outside (`~260 Hz`) to crisp, punchy close-up inside the mechanism (`~2,200 Hz`).
- **Rhythmic Firing Pulses**: Every stroke/cylinder/gear tooth fires a tight sub-thump + metallic click that swells in presence and stereo punch as `zoom` increases.
- **Mechanical Whir / Harmonic Presence**: Speed-proportional harmonic whine appears cleanly during close-up cutaway views.

### 2. Driving Musical Beat & Energy Arc (`add_rhythm_beat` + `add_chiptune_groove` + `add_pad_bed`)
Don't leave the background flat! Build a clear musical arc across the reel (≤ 60 s):
- **Hook (0–5 s)**: Energetic beat (`bpm=124`, `energy=0.85`) + engine at real speed.
- **Slow-Mo Drop**: Trigger `audio.add_tapestop(t_slow, dur=0.35)` + `audio.add_whoosh(t_slow, dur=0.45, f0=2200, f1=260)` — drop the drums down (`energy=0.45` or warm `add_pad_bed` in one musical key) while slow, heavy rhythmic engine thumps take center stage!
- **Close-Up Zoom Reveal**: Place `audio.add_riser_impact(t_zoom_land, riser_dur=0.9)` landing on the exact frame the zoom locks onto the cutaway, then let `add_zoom_engine_rhythm` pulse!
- **Speed-Up (`x2` → Full Speed Climax)**: Ramp BPM / `energy=1.0` with full kick + snare + 16th hi-hats + chiptune arpeggio + roaring engine pulses.
- **Outro Payoff**: Resolve cleanly with `audio.add_chime(t_end, [523.25, 659.25, 783.99])` in the clip's musical key.

### 3. Visual Event → SFX Mapping (from `whaleyxbt/claude-motion`)

| On-screen Event | Method | Notes |
|---|---|---|
| Camera zoom in / cutaway reveal | `add_whoosh()` + `add_zoom_engine_rhythm()` | Low→High sweep (`320 → 2600 Hz`) on zoom-in |
| Real-speed → Slow-mo drop | `add_tapestop()` + downward `add_whoosh()` | High→Low sweep (`2400 → 260 Hz`) |
| Big reveal / climax moment | `add_riser_impact(t_hit)` | End riser on exact frame of hit (1–2 per clip) |
| Callout label / badge pops in | `add_pop()` or `add_ui_blip()` | Raise pitch gently across sequential steps; pan with X position |
| Piston fire / lock click / snap | `add_engine_bang()` or `add_sfx(t, sfx_synth.click())` | Sync strictly to simulation timestamp `t`, never guessed |
| Success / resolution / outro | `add_chime()` | Chord in the same musical key as the groove/pad |
| Continuous harmonic glue | `add_pad_bed()` | Soft stereo bed (`gain=0.06–0.09`), prevents dry silence |

### 4. Gain Hierarchy, Voiceover Clarity & `-14 LUFS` Mastering
- **Voiceover is king**: Always call `audio.mix_voiceover(VO_PATH, vo_gain=0.96, duck_db=-9.0, bed_scale=0.72)` LAST (after adding all music, engine rhythm, and SFX) so the bed ducks cleanly under every Thai spoken word and swells back up naturally during pauses and visual zooms!
- **Gain hierarchy (before voiceover mix)**:
  - Hero impacts & key mechanical hits: `0.28–0.42`
  - Zoom-reactive engine rhythm & driving beat: `0.18–0.28`
  - Supporting UI pops, clicks, whooshes: `0.10–0.20`
  - Ambient pad / subtle chiptune bed: `0.06–0.12`
- **Stereo space**: Pan callouts/mechanisms `-0.4` to `+0.4` matching on-screen left/right position; keep kick, bass, engine sub-thump, and voiceover centered (`pan=0.0`).
- **Broadcast Mastering**: Export with `audio.export_wav(wav_path, target_lufs=-14.0)` so BS.1770 loudness hits `-14 LUFS` with true peak ≤ `-1.5 dBTP` (no distortion after AAC encoding for Reels/TikTok/Shorts).

---

## Quick Verification Command

```bash
cd <repo-root>
source .venv/bin/activate
python -m sfx --list
```

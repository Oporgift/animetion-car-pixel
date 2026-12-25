---
name: pixel-engine
description: >-
  Build crisp 9:16 pixel-art engineering, mechanical, and science explainer reels
  purely in Python (270x480 logical canvas -> 4x nearest-neighbor 1080x1920)
  with exact kinematics, particle physics, retro HUD, and RPM-synced procedural audio.
---

# Python Pixel Engine (`egn01/pixel_engine`)

Use this local Python engine when creating crisp, procedural pixel-art explainer reels (inspired by `#howitworks #pixelart #engineering #satisfyingsounds`).

## Core Architecture
- **Logical Canvas**: `270 × 480` RGB (`PixelCanvas`), scaled **4× nearest-neighbor** via FFmpeg (`-vf scale=1080:1920:flags=neighbor`) to `1080 × 1920` at `30 fps`.
- **Zero Anti-Aliasing**: All primitives, Bayer 4×4 dithered gradients, 5×7 bitmap pixel fonts, HUD cards, and callout lines stay razor-sharp on the logical grid.
- **Deterministic Simulation**: Every frame is driven purely by mathematical state `f(t)` (e.g., crank angle $\theta(t)$, piston kinematics, valve lift curves, particle chamber phases).
- **Procedural Audio Sync**: `AudioTrack` synthesizes 48 kHz stereo chiptune arpeggios, pitch sweeps, UI blips, and mechanical combustion bangs aligned to exact simulation timestamps.
- **Pyxel Ready**: `pyxel` is also installed in `.venv` for interactive retro previews, sprite sheets, tilemaps, or 4-channel chiptune prototyping.

## Environment & Commands
Always activate the project virtualenv at the repository root:
```bash
cd <repo-root>
source .venv/bin/activate

# Engine A: Deterministic Pillow + NumPy + SciPy + FFmpeg
python examples/radial_engine_demo.py

# Engine B: Pyxel 3.x Retro Engine (Headless MP4 or Live Window)
python examples/pyxel_radial_app.py --render
python examples/pyxel_radial_app.py
```
Use `pixel_engine.pyxel_bridge` (`pyxel_image_to_canvas`, `add_pyxel_sfx_to_track`, `ENG_PYXEL_PALETTE`) whenever combining Pyxel sprites/tilemaps/4-channel sound chip with `VideoExporter` (`1080×1920` MP4).

## Standard Production Workflow
Always follow this exact 3-step pipeline for every new video:
1. **อัปเสียง (Input Audio)**: Place or check the project root (or `input/`) for the voiceover file (`.mp3` / `.wav` / `.m4a`).
   - **[IMPORTANT — ความยาวคลิปและการเร่งเสียง]**: **ความยาวคลิปสุดท้ายห้ามเกิน 60 วินาที (≤ 1 นาที) เด็ดขาด** หากเสียงพากย์ต้นฉบับยาวเกิน **40 วินาที** (หรือเกิน 60 วินาที) ให้สามารถ **เร่งความเร็วเสียงพากย์ตามความเหมาะสม** ได้เลย (เช่น `ffmpeg -i input.mp3 -filter:a "atempo=<1.05..1.25>" output_fast.wav` เพื่อให้คงโทนเสียงธรรมชาติ) **ก่อน** จับ timestamp และซิงก์ภาพทุกฉาก เพื่อให้จังหวะคลิปกระชับและจบไม่เกิน 1 นาทีเสมอ
2. **AI Agent เรียนรู้เสียง + สร้างภาพให้สอดคล้องกัน**:
   - Listen to the voiceover directly (`read_file`) AND extract exact speech/pause timestamps (`ffprobe` + `ffmpeg silencedetect`).
   - **Code Storage Path**: Save generated clip code and helper files (`.py` scripts, `*_vo_cues.json` cue files, `*_script.md` notes) inside `<repo-root>/clips/` (kept separate from the core engine modules).
   - In every new `.py` script inside `clips/`, set paths like this so imports, cue files, voiceovers, and `output/` all resolve cleanly:
     ```python
     CODE_DIR = Path(__file__).resolve().parent  # <repo-root>/clips
     ROOT = CODE_DIR.parent                      # <repo-root>
     sys.path.insert(0, str(ROOT))
     sys.path.insert(0, str(CODE_DIR))
     ```
     Read `*_vo_cues.json` from `CODE_DIR`, read voiceovers from `ROOT`, and write rendered outputs to `ROOT / "output"`.
   - Design custom procedural pixel-art scenes (`270×480` → `1080×1920`), exact physics/kinematics locked to every spoken phrase, crisp 1-bit Thai pixel typography (`thai-pixel-font` skill), and rich **zoom-reactive engine rhythm + driving beat + cinematic SFX + `-14 LUFS` mastering** (`sound-design` skill — `add_zoom_engine_rhythm`, `add_rhythm_beat`, `add_whoosh`, `add_tapestop`, `add_riser_impact`, `mix_voiceover`, `export_wav(..., target_lufs=-14.0)`).
   - Visually inspect rendered preview keyframes across every scene before finalizing.
3. **ส่งออกวิดีโอ + เซฟไฟล์พร้อมส่งอัตโนมัติ**:
   - Render finished MP4 into `<repo-root>/output/<name>.mp4`.
   - Pass `final_copy_name="<name>.mp4"` to `VideoExporter` to also copy the final MP4 into `FINAL_EXPORT_DIR` (defaults to `<repo-root>/output/final/`, or set the `FINAL_EXPORT_DIR` environment variable to any custom delivery folder).

## Zoom-Reactive Machine Sound (use in every new machine clip)
When the camera zooms into a machine, the viewer must hear its rhythm grow. Use `pixel_engine/machine_audio.py`, before `audio.mix_voiceover(...)`:
- `hits_from_angle(times, angles, per_rev, accent_every)`: hit times from the SAME angle that drives the picture. Never use a loose loop; sound and motion must match.
- `add_machine_rhythm(audio, hits, close_at, kind)`: `close_at(t)` = `closeness(zoom_at(t), wide, close)`, from the clip's real zoom curve. Kinds: `engine`, `heavy` (press/lift/slow-mo), `metal` (sewing/lock/slide), `tick` (watch).
- `add_zoom_hit(audio, t0, t1)`: whoosh through the zoom, impact when it lands. Main zooms only (2-4 per clip).
- `add_drum_groove(audio, t0, t1, bpm, level_at)`: same `t0`/`bpm` as `add_chiptune_groove`; derive bpm from the machine speed and start on an accented hit.
- Check the voice stays clearly above the bed (aim for a median of 10 dB or more in 300-4000 Hz while speaking).
- Working example: see `examples/radial_engine_thai_demo.py` and `pixel_engine/machine_audio.py`.
- Richer textures and music: the `genny` CLI/skill (`genny sfx car_engine -p rpm=3000 -o x.wav`, `genny styles`). Load WAVs with `load_audio_file_mono` and mix with `audio._add_mono` before the voiceover. Keep `hits_from_angle` as the rhythm so sound still matches the picture. genny's repo states no license: tell the user if a clip uses it.

## Story & Visual Rules (Decoded from Reference)
1. **Mute-Friendly Visual Storytelling**: Use short punchy HUD cards (3–7 words), live gauges (`RPM`, `SLOW-MO 1/84`, `x2`), and callout leader lines instead of dense paragraphs.
2. **Color-Code States**: Give each physical state an unmistakable palette (e.g. Cyan = Intake/Suck, Teal-Green = Compression/Squeeze, Bright Orange/Gold = Ignition/Bang, Purple-Grey = Exhaust/Blow).
3. **Speed Ramping**: Hook at full speed → bullet-time slow-mo cutaway → close-up single-unit breakdown → progressive `x2` speed-up → full-speed roar → seamless loop back to frame 0.
4. **Always Verify Visually**: Render sample keyframes or inspect the final MP4 to check text legibility, HUD safe zones, and animation smoothness before delivering.

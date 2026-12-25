"""
Pyxel Radial Engine App — Dual Mode!
  1) Interactive Live Window:  python examples/pyxel_radial_app.py
       - UP / DOWN : throttle RPM (28.6 <-> 2400 RPM)
       - Z         : toggle Cylinder #1 close-up zoom
       - SPACE     : pause / resume
       - Q / ESC   : quit
  2) Headless 1080x1920 MP4:   python examples/pyxel_radial_app.py --render
       Renders a 6-second Pyxel-native pixel video + Pyxel sound-chip audio
       straight into output/pyxel_radial_demo.mp4!
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import pyxel

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pixel_engine.audio import AudioTrack
from pixel_engine.exporter import VideoExporter
from pixel_engine.pyxel_bridge import (
    ENG_PYXEL_PALETTE,
    add_pyxel_sfx_to_track,
    pyxel_image_to_canvas,
)

W, H = 270, 480
FPS = 30
N_CYL = 9
FIRING_ORDER = [1, 3, 5, 7, 9, 2, 4, 6, 8]


def cyl_angle(i: int) -> float:
    return -math.pi / 2.0 - i * (2.0 * math.pi / N_CYL)


def firing_offset(i: int) -> float:
    return FIRING_ORDER.index(i + 1) * (4.0 * math.pi / N_CYL)


def get_stroke(theta: float, i: int) -> tuple[int, float]:
    cyc = (theta + math.pi / 2.0 - firing_offset(i) + 2.0 * math.pi) % (4.0 * math.pi)
    return int(cyc // math.pi) % 4, (cyc % math.pi) / math.pi


def draw_scene_to_surface(surf, theta: float, rpm: float, zoom_top: bool, frame: int) -> None:
    """Draw the 9-cylinder radial engine onto either `pyxel` screen or a headless `pyxel.Image`."""
    surf.cls(1)

    # Subtle dithered horizon band using Pyxel's native dither()
    surf.dither(0.5)
    surf.rect(0, 260, W, 220, 2)
    surf.dither(1.0)

    # Drifting retro clouds
    for c_i in range(4):
        cx = int((c_i * 85 - frame * 0.4) % (W + 70)) - 35
        cy = 430 + (c_i % 2) * 14
        surf.rect(cx, cy, 42, 9, 3)
        surf.rect(cx + 8, cy - 3, 24, 4, 3)

    scale = 1.65 if zoom_top else 1.0
    ox = W * 0.5
    oy = H * (0.76 if zoom_top else 0.57)

    # Crankcase circle
    surf.circ(int(ox), int(oy), int(40 * scale), 3)
    surf.circb(int(ox), int(oy), int(40 * scale), 0)

    crank_r = 15.0 * scale
    rod_l = 52.0 * scale
    cx = ox + crank_r * math.cos(theta)
    cy = oy + crank_r * math.sin(theta)

    # Draw 9 cylinders
    wrists = []
    for i in range(N_CYL):
        ang = cyl_angle(i)
        ux, uy = math.cos(ang), math.sin(ang)
        tx, ty = -uy, ux

        # Simple exact slider-crank projection
        dx, dy = cx - ox, cy - oy
        proj = dx * ux + dy * uy
        perp = -dx * uy + dy * ux
        r_p = proj + math.sqrt(max(4.0, rod_l * rod_l - perp * perp))
        wx, wy = ox + r_p * ux, oy + r_p * uy
        wrists.append((wx, wy))

        st, pr = get_stroke(theta, i)
        phase_col = [12, 11, 8, 13][st]
        if st == 2 and pr < 0.25:
            phase_col = 10  # bright flash

        # Cylinder barrel outline & gas chamber (drawn with 2 triangles = quad)
        r_in = 38.0 * scale
        r_out = 82.0 * scale
        hw = 11.5 * scale

        def pt(r: float, s: float) -> tuple[int, int]:
            return int(ox + r * ux + s * tx), int(oy + r * uy + s * ty)

        # Outer wall
        p0, p1, p2, p3 = pt(r_in, -hw - 2), pt(r_out + 4, -hw - 2), pt(r_out + 4, hw + 2), pt(r_in, hw + 2)
        surf.tri(*p0, *p1, *p2, 6)
        surf.tri(*p0, *p2, *p3, 6)
        surf.line(*p0, *p1, 0)
        surf.line(*p1, *p2, 0)
        surf.line(*p2, *p3, 0)

        # Bore black background
        b0, b1, b2, b3 = pt(r_in, -hw), pt(r_out, -hw), pt(r_out, hw), pt(r_in, hw)
        surf.tri(*b0, *b1, *b2, 0)
        surf.tri(*b0, *b2, *b3, 0)

        # Gas fill above piston
        p_top = r_p + 6.0 * scale
        g0, g1, g2, g3 = pt(p_top, -hw + 1), pt(r_out, -hw + 1), pt(r_out, hw - 1), pt(p_top, hw - 1)
        surf.tri(*g0, *g1, *g2, phase_col)
        surf.tri(*g0, *g2, *g3, phase_col)

        # Valves (cyan intake / pink exhaust) & spark plug
        iv = pt(r_out + 8 * scale, -5 * scale)
        iv_tip = pt(r_out - (3.5 * scale if st == 0 else 0.0), -4 * scale)
        surf.line(*iv, *iv_tip, 15)

        ev = pt(r_out + 8 * scale, 5 * scale)
        ev_tip = pt(r_out - (3.5 * scale if st == 3 else 0.0), 4 * scale)
        surf.line(*ev, *ev_tip, 14)

        sp0, sp1 = pt(r_out + 7 * scale, 0), pt(r_out - 1, 0)
        surf.line(*sp0, *sp1, 10)
        if st == 2 and pr < 0.25:
            sx, sy = pt(r_out - 3 * scale, 0)
            surf.circ(sx, sy, int(3.5 * scale), 7)

        # Piston block
        q0, q1, q2, q3 = pt(r_p - 6 * scale, -hw + 1), pt(p_top, -hw + 1), pt(p_top, hw - 1), pt(r_p - 6 * scale, hw - 1)
        surf.tri(*q0, *q1, *q2, 7)
        surf.tri(*q0, *q2, *q3, 7)

    # Link rods & Master rod
    for i in range(1, N_CYL):
        wx, wy = wrists[i]
        surf.line(int(cx), int(cy), int(wx), int(wy), 5)
        surf.circ(int(wx), int(wy), int(2.2 * scale), 7)

    # Master rod (gold)
    w0x, w0y = wrists[0]
    for dx in (-1, 0, 1):
        surf.line(int(cx) + dx, int(cy), int(w0x) + dx, int(w0y), 10)
    surf.circ(int(cx), int(cy), int(11 * scale), 10)
    surf.circb(int(cx), int(cy), int(11 * scale), 0)
    surf.circ(int(cx), int(cy), int(5 * scale), 7)

    # Top HUD (Pyxel built-in 4x6 crisp retro font)
    surf.rect(0, 38, 92, 13, 0)
    surf.rectb(0, 38, 92, 13, 7)
    mode_txt = "PYXEL LIVE" if rpm < 500 else "> REAL SPEED"
    surf.text(5, 42, mode_txt, 15 if rpm < 500 else 10)

    surf.rect(W - 82, 38, 82, 13, 0)
    surf.rectb(W - 82, 38, 82, 13, 7)
    surf.text(W - 76, 42, f"{rpm:6.1f} RPM" if rpm < 100 else f"{rpm:6.0f} RPM", 10)

    # Center title card
    surf.rect(36, 62, W - 72, 24, 0)
    surf.rectb(36, 62, W - 72, 24, 7)
    surf.text(54, 67, "PYXEL ENGINE: 9-CYL RADIAL", 10)
    surf.text(50, 76, "4-CHANNEL SOUND + 270X480 GRID", 7)


def render_headless_mp4(duration: float = 6.0) -> None:
    """Headless render using Pyxel Image + Pyxel Sound Chip -> 1080x1920 MP4."""
    out_dir = ROOT / "output"
    out_dir.mkdir(exist_ok=True)
    wav_path = str(out_dir / "pyxel_radial_demo.wav")
    mp4_path = str(out_dir / "pyxel_radial_demo.mp4")

    total_frames = int(duration * FPS)
    audio = AudioTrack(duration)

    # Add authentic Pyxel 4-channel retro arpeggio + bassline
    for beat in range(int(duration * 2)):
        t_b = beat * 0.5
        add_pyxel_sfx_to_track(audio, t_b, "a2c3e3a3", tones="p", volumes="4", effects="f", speed=7, gain=0.45)
        if beat % 2 == 0:
            add_pyxel_sfx_to_track(audio, t_b, "a1a1e1a1", tones="t", volumes="5", effects="n", speed=14, gain=0.55)

    surf = pyxel.Image(W, H)
    theta = -math.pi / 2.0
    prev_st = [get_stroke(theta, i)[0] for i in range(N_CYL)]
    thetas = []
    rpms = []

    for f in range(total_frames):
        t = f / FPS
        if t < 3.0:
            rpm = 57.1
            omega = 2.0 * math.pi * 0.7
        else:
            u = min(1.0, (t - 3.0) / 2.5)
            rpm = 57.1 + (2400.0 - 57.1) * (u * u)
            omega = 2.0 * math.pi * (0.7 + 4.5 * u * u)

        thetas.append(theta)
        rpms.append(rpm)
        theta += omega / FPS

        for i in range(N_CYL):
            st, _ = get_stroke(theta, i)
            if prev_st[i] != 2 and st == 2:
                # Pyxel noise/pulse ignition SFX synced to cylinder fire!
                add_pyxel_sfx_to_track(audio, t, "c2g1", tones="n", volumes="6", effects="f", speed=3, gain=0.45)
            prev_st[i] = st

    audio.export_wav(wav_path)

    with VideoExporter(mp4_path, width=W, height=H, scale=4, fps=FPS, audio_path=wav_path) as exp:
        for f in range(total_frames):
            t = f / FPS
            zoom_top = 1.5 <= t < 3.2
            draw_scene_to_surface(surf, thetas[f], rpms[f], zoom_top=zoom_top, frame=f)
            canvas = pyxel_image_to_canvas(surf, ENG_PYXEL_PALETTE)
            if f in (20, 65, 165):
                canvas.save_upscaled(str(out_dir / f"pyxel_preview_f{f:03d}.png"), scale=4)
            exp.write(canvas)

    print(f"Rendered Pyxel headless MP4 -> {mp4_path}")


class InteractivePyxelApp:
    """Live interactive desktop window built with Pyxel."""

    def __init__(self) -> None:
        pyxel.init(W, H, title="egn01 — Pyxel Radial Engine", fps=FPS)
        pyxel.colors.from_list(ENG_PYXEL_PALETTE)
        # Define 2 retro sound effects on Pyxel's sound chip
        pyxel.sounds[0].set("c2g1", "n", "6", "f", 3)          # ignition pop
        pyxel.sounds[1].set("a2c3e3a3e3c3", "p", "3", "f", 8)  # chiptune loop
        pyxel.play(1, 1, loop=True)

        self.theta = -math.pi / 2.0
        self.rpm = 57.1
        self.paused = False
        self.zoom_top = False
        self.frame = 0
        self.prev_st = [get_stroke(self.theta, i)[0] for i in range(N_CYL)]
        pyxel.run(self.update, self.draw)

    def update(self) -> None:
        if pyxel.btnp(pyxel.KEY_Q) or pyxel.btnp(pyxel.KEY_ESCAPE):
            pyxel.quit()
        if pyxel.btnp(pyxel.KEY_SPACE):
            self.paused = not self.paused
        if pyxel.btnp(pyxel.KEY_Z):
            self.zoom_top = not self.zoom_top
        if pyxel.btn(pyxel.KEY_UP):
            self.rpm = min(2400.0, self.rpm * 1.04 + 2.0)
        if pyxel.btn(pyxel.KEY_DOWN):
            self.rpm = max(20.0, self.rpm * 0.96 - 1.0)

        if not self.paused:
            omega = 2.0 * math.pi * (0.4 + (self.rpm / 2400.0) * 5.0)
            self.theta += omega / FPS
            self.frame += 1
            for i in range(N_CYL):
                st, _ = get_stroke(self.theta, i)
                if self.prev_st[i] != 2 and st == 2:
                    pyxel.play(0, 0)
                self.prev_st[i] = st

    def draw(self) -> None:
        draw_scene_to_surface(pyxel, self.theta, self.rpm, self.zoom_top, self.frame)
        pyxel.text(10, H - 14, "[UP/DN] RPM  [Z] ZOOM  [SPC] PAUSE", 6)


def main() -> None:
    parser = argparse.ArgumentParser(description="Pyxel Radial Engine Demo")
    parser.add_argument("--render", action="store_true", help="Render headless 1080x1920 MP4")
    args = parser.parse_args()
    if args.render:
        render_headless_mp4(duration=6.0)
    else:
        InteractivePyxelApp()


if __name__ == "__main__":
    main()

"""
Radial Engine 9-Cylinder Pixel Demo (12s, 270x480 -> 1080x1920 @ 30fps)
Demonstrates the Python Pixel Engine: exact radial kinematics, 4-stroke gas
particles, retro HUD, camera zoom, firing-order star trace, and RPM-synced audio.
"""

from __future__ import annotations

import math
import os
import sys
from pathlib import Path
from typing import List, Tuple

import numpy as np

# Ensure project root is importable
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pixel_engine import (
    AudioTrack,
    Camera2D,
    PALETTE,
    PixelCanvas,
    VideoExporter,
    clamp,
    draw_callout,
    draw_rpm_gauge,
    draw_sequence_strip,
    draw_speed_badge,
    draw_stroke_tabs,
    draw_text,
    draw_title_card,
    ease_in_out_cubic,
    lerp,
)

FPS = 30
DURATION = 12.0
TOTAL_FRAMES = int(FPS * DURATION)
N_CYL = 9
FIRING_ORDER = [1, 3, 5, 7, 9, 2, 4, 6, 8]  # 1-indexed cylinder labels

# Geometric constants in world space (centered at 0,0)
CRANK_R = 16.0
MASTER_ROD_L = 56.0
KNUCKLE_R = 12.0
LINK_ROD_L = 44.5
CYL_INNER_R = 38.0
CYL_OUTER_R = 86.0
BORE_W = 22.0
PISTON_H = 14.0


def cylinder_angle(idx: int) -> float:
    """Angle in radians for cylinder idx (0..8), cylinder 0 at top (-pi/2), CCW."""
    return -math.pi / 2.0 - idx * (2.0 * math.pi / N_CYL)


def firing_phase_offset(idx: int) -> float:
    """Each cylinder fires 4*pi/9 rad apart so odd cylinders fire on rev 1, even on rev 2."""
    # Cylinder label is idx+1. Order in FIRING_ORDER determines phase offset over 4*pi (720 deg).
    order_pos = FIRING_ORDER.index(idx + 1)
    return order_pos * (4.0 * math.pi / N_CYL)


def solve_piston_and_rod(theta: float, cyl_idx: int) -> Tuple[Tuple[float, float], Tuple[float, float], float]:
    """
    Exact 2D kinematics for master rod (cyl 0) and 8 articulated link rods.
    Returns (pin_xy, wrist_xy, piston_r) in world coordinates.
    """
    # Crankpin position
    cx = CRANK_R * math.cos(theta)
    cy = CRANK_R * math.sin(theta)

    # Master cylinder axis (top, angle = -pi/2)
    a0 = cylinder_angle(0)
    ux0, uy0 = math.cos(a0), math.sin(a0)
    # Project crankpin onto master axis
    proj0 = cx * ux0 + cy * uy0
    perp0 = -cx * uy0 + cy * ux0
    rad0 = max(1.0, MASTER_ROD_L * MASTER_ROD_L - perp0 * perp0)
    r_master = proj0 + math.sqrt(rad0)
    w0x, w0y = r_master * ux0, r_master * uy0

    # Master rod orientation angle from crankpin to master wrist pin
    master_angle = math.atan2(w0y - cy, w0x - cx)

    if cyl_idx == 0:
        return ((cx, cy), (w0x, w0y), r_master)

    # Link rod knuckle pin mounted rigidly on master rod hub
    a_i = cylinder_angle(cyl_idx)
    rel_ang = a_i - a0
    kx = cx + KNUCKLE_R * math.cos(master_angle + rel_ang)
    ky = cy + KNUCKLE_R * math.sin(master_angle + rel_ang)

    uxi, uyi = math.cos(a_i), math.sin(a_i)
    proj = kx * uxi + ky * uyi
    perp = -kx * uyi + ky * uxi
    rad = max(1.0, LINK_ROD_L * LINK_ROD_L - perp * perp)
    r_piston = proj + math.sqrt(rad)
    wix, wiy = r_piston * uxi, r_piston * uyi
    return ((kx, ky), (wix, wiy), r_piston)


def stroke_state(theta: float, cyl_idx: int) -> Tuple[int, float]:
    """
    Return (stroke_index 0..3, local_progress 0..1) for cylinder cyl_idx.
    0 = SUCK (Intake), 1 = SQUEEZE (Compression), 2 = BANG (Power), 3 = BLOW (Exhaust).
    """
    # Align cylinder 0 TDC ignition to theta_cycle = 2*pi (start of BANG)
    # At theta = -pi/2, crankpin is at TDC for cylinder 0.
    cycle = (theta + math.pi / 2.0 - firing_phase_offset(cyl_idx) + 2.0 * math.pi) % (4.0 * math.pi)
    stroke = int(cycle // math.pi) % 4
    prog = (cycle % math.pi) / math.pi
    return stroke, prog


def draw_cylinder(
    canvas: PixelCanvas,
    cam: Camera2D,
    cyl_idx: int,
    piston_r: float,
    stroke: int,
    prog: float,
    frame_idx: int,
    show_number: bool = False,
    highlight_fire: bool = False,
) -> Tuple[float, float]:
    """Draw one finned cylinder, gas particles, valves, spark plug, and piston."""
    ang = cylinder_angle(cyl_idx)
    ux, uy = math.cos(ang), math.sin(ang)
    tx, ty = -uy, ux  # tangent unit vector

    def pt(r: float, s: float) -> Tuple[float, float]:
        return cam.world_to_screen(r * ux + s * tx, r * uy + s * ty)

    # 1. Cooling fins along outer cylinder barrel
    fin_color = PALETTE["fin_tan"] if not highlight_fire else PALETTE["gold"]
    for i in range(6):
        fr = CYL_INNER_R + 6 + i * 7.2
        fw = BORE_W * 0.5 + 8.5 - (1.5 if i == 0 else 0.0)
        pts = [pt(fr - 1.8, -fw), pt(fr + 1.8, -fw), pt(fr + 1.8, fw), pt(fr - 1.8, fw)]
        canvas.polygon(pts, fill=fin_color, outline=PALETTE["ink"])

    # 2. Outer cylinder wall / head casing
    wall_hw = BORE_W * 0.5 + 3.0
    head_pts = [
        pt(CYL_INNER_R, -wall_hw),
        pt(CYL_OUTER_R + 5, -wall_hw - 1),
        pt(CYL_OUTER_R + 9, -wall_hw + 5),
        pt(CYL_OUTER_R + 9, wall_hw - 5),
        pt(CYL_OUTER_R + 5, wall_hw + 1),
        pt(CYL_INNER_R, wall_hw),
    ]
    canvas.polygon(head_pts, fill=PALETTE["metal_mid"], outline=PALETTE["ink"])

    # 3. Inner combustion chamber bore
    bore_hw = BORE_W * 0.5
    piston_top = piston_r + PISTON_H * 0.5
    chamber_pts = [
        pt(CYL_INNER_R, -bore_hw),
        pt(CYL_OUTER_R, -bore_hw),
        pt(CYL_OUTER_R, bore_hw),
        pt(CYL_INNER_R, bore_hw),
    ]
    canvas.polygon(chamber_pts, fill=PALETTE["ink"])

    # Phase gas fill above piston crown
    gas_colors = [
        (PALETTE["suck_bg"], PALETTE["suck_hi"]),
        (PALETTE["squeeze_bg"], PALETTE["squeeze_hi"]),
        (PALETTE["bang_bg"], PALETTE["bang_hi"]),
        (PALETTE["blow_bg"], PALETTE["blow_hi"]),
    ]
    g_bg, g_hi = gas_colors[stroke]
    if stroke == 2 and prog < 0.25:
        g_bg = PALETTE["bang_hi"]
        g_hi = PALETTE["white"]

    gas_pts = [
        pt(piston_top, -bore_hw + 0.8),
        pt(CYL_OUTER_R, -bore_hw + 0.8),
        pt(CYL_OUTER_R, bore_hw - 0.8),
        pt(piston_top, bore_hw - 0.8),
    ]
    canvas.polygon(gas_pts, fill=g_bg)

    # Animated gas particles inside chamber
    rng = np.random.default_rng(1000 + cyl_idx * 97 + (frame_idx // 2))
    chamber_len = max(3.0, CYL_OUTER_R - piston_top)
    n_dots = 22 if stroke in (0, 1, 2) else 14
    dot_r = max(1, int(round(cam.scale(0.85))))
    for _ in range(n_dots):
        pr = piston_top + 1.5 + float(rng.random()) * max(1.0, chamber_len - 3.0)
        ps = (float(rng.random()) * 2.0 - 1.0) * (bore_hw - 2.5)
        sx, sy = pt(pr, ps)
        col = g_hi if rng.random() > 0.35 else PALETTE["white"]
        canvas.rect(int(sx), int(sy), dot_r, dot_r, fill=col)

    # 4. Intake (cyan, left) & Exhaust (pink, right) valves
    intake_lift = 4.2 * math.sin(prog * math.pi) if stroke == 0 else 0.0
    exhaust_lift = 4.2 * math.sin(prog * math.pi) if stroke == 3 else 0.0

    # Intake valve
    iv_base = CYL_OUTER_R - intake_lift
    iv_stem0 = pt(CYL_OUTER_R + 13, -7.5)
    iv_stem1 = pt(iv_base, -5.0)
    canvas.line(*iv_stem0, *iv_stem1, PALETTE["intake_valve"], thickness=max(1, int(round(cam.scale(1.6)))))
    iv_head = [pt(iv_base, -8.5), pt(iv_base, -1.5), pt(iv_base + 2.2, -5.0)]
    canvas.polygon(iv_head, fill=PALETTE["intake_valve"], outline=PALETTE["ink"])

    # Exhaust valve
    ev_base = CYL_OUTER_R - exhaust_lift
    ev_stem0 = pt(CYL_OUTER_R + 13, 7.5)
    ev_stem1 = pt(ev_base, 5.0)
    canvas.line(*ev_stem0, *ev_stem1, PALETTE["exhaust_valve"], thickness=max(1, int(round(cam.scale(1.6)))))
    ev_head = [pt(ev_base, 1.5), pt(ev_base, 8.5), pt(ev_base + 2.2, 5.0)]
    canvas.polygon(ev_head, fill=PALETTE["exhaust_valve"], outline=PALETTE["ink"])

    # 5. Spark plug at center top
    sp0 = pt(CYL_OUTER_R + 11, 0)
    sp1 = pt(CYL_OUTER_R - 1, 0)
    canvas.line(*sp0, *sp1, PALETTE["gold"], thickness=max(1, int(round(cam.scale(1.8)))))
    if stroke == 2 and prog < 0.22:
        sx, sy = pt(CYL_OUTER_R - 2.5, 0)
        canvas.circle(sx, sy, cam.scale(4.5), fill=PALETTE["white"], outline=PALETTE["gold"])

    # 6. Piston body + compression rings + wrist pin
    p_bot = piston_r - PISTON_H * 0.5
    piston_pts = [
        pt(p_bot, -bore_hw + 0.6),
        pt(piston_top, -bore_hw + 0.6),
        pt(piston_top, bore_hw - 0.6),
        pt(p_bot, bore_hw - 0.6),
    ]
    canvas.polygon(piston_pts, fill=PALETTE["metal_light"], outline=PALETTE["ink"])
    # Two piston rings near crown
    for ring_off in (2.2, 4.4):
        r0 = pt(piston_top - ring_off, -bore_hw + 1.2)
        r1 = pt(piston_top - ring_off, bore_hw - 1.2)
        canvas.line(*r0, *r1, PALETTE["metal_dark"], thickness=1)

    # Optional cylinder number badge
    head_tip = pt(CYL_OUTER_R + 17, 0)
    if show_number:
        bx, by = int(head_tip[0]) - 5, int(head_tip[1]) - 5
        bg = PALETTE["gold"] if highlight_fire else PALETTE["hud_bg"]
        fg = PALETTE["ink"] if highlight_fire else PALETTE["white"]
        canvas.rect(bx, by, 10, 11, fill=bg, outline=PALETTE["hud_border"])
        draw_text(canvas, str(cyl_idx + 1), bx + 5, by + 2, color=fg, scale=1, align="center")

    return pt(CYL_OUTER_R - 4, 0)


def build_timeline_and_audio() -> Tuple[List[float], List[float], AudioTrack]:
    """
    Integrate crank angle theta(t) smoothly across RPM profile and synthesize
    exact RPM-locked combustion bangs + chiptune groove.
    """
    thetas: List[float] = []
    rpms: List[float] = []
    audio = AudioTrack(DURATION)

    # Chiptune groove across entire reel
    audio.add_chiptune_groove(0.0, 3.5, bpm=116.0, gain=0.14)
    audio.add_chiptune_groove(3.5, 7.5, bpm=116.0, gain=0.11)
    audio.add_chiptune_groove(7.5, 12.0, bpm=132.0, gain=0.17)
    audio.add_ui_blip(3.5, freq=880.0)
    audio.add_ui_blip(7.5, freq=1040.0)
    audio.add_pitch_sweep(9.6, 11.4, f_start=120.0, f_end=460.0, gain=0.16)

    # Sub-step integration (10 substeps per frame) so firing events are exact!
    theta = -math.pi / 2.0  # Cylinder 0 starts at TDC
    prev_strokes = [stroke_state(theta, i)[0] for i in range(N_CYL)]
    dt_frame = 1.0 / FPS
    sub = 10
    dt_sub = dt_frame / sub

    for f in range(TOTAL_FRAMES):
        t = f * dt_frame
        # Visual RPM (slow-mo scaled so motion is readable on screen)
        if t < 3.5:
            display_rpm = 28.6
            omega = 2.0 * math.pi * 0.48  # smooth slow-mo
        elif t < 7.5:
            # Exactly 2 full revolutions (4*pi) across 4.0s -> 1s per stroke!
            display_rpm = 28.6
            omega = math.pi  # 1 stroke (pi rad) per second
        elif t < 9.5:
            display_rpm = 114.0
            omega = 2.0 * math.pi * 1.15
        else:
            u = ease_in_out_cubic((t - 9.5) / 2.2)
            display_rpm = lerp(114.0, 2400.0, u)
            omega = 2.0 * math.pi * lerp(1.15, 7.2, u)

        thetas.append(theta)
        rpms.append(display_rpm)

        for s in range(sub):
            t_sub = t + s * dt_sub
            theta += omega * dt_sub
            for i in range(N_CYL):
                st, _ = stroke_state(theta, i)
                if prev_strokes[i] != 2 and st == 2:
                    # Cylinder i just fired!
                    ang = cylinder_angle(i)
                    pan = math.cos(ang) * 0.4
                    if 3.5 <= t_sub < 7.5:
                        # Emphasize cylinder 1 during close-up
                        if i == 0:
                            audio.add_engine_bang(t_sub, intensity=1.15, pitch=0.95, pan=0.0)
                    else:
                        inten = 0.65 if display_rpm < 300 else 0.42
                        pitch = lerp(0.95, 1.35, clamp((display_rpm - 28.6) / 2400.0))
                        audio.add_engine_bang(t_sub, intensity=inten, pitch=pitch, pan=pan)
                prev_strokes[i] = st

    return thetas, rpms, audio


def main() -> None:
    out_dir = ROOT / "output"
    out_dir.mkdir(exist_ok=True)
    wav_path = str(out_dir / "radial_engine_demo.wav")
    mp4_path = str(out_dir / "radial_engine_demo.mp4")

    print("1/3 Integrating radial kinematics & synthesizing audio...")
    thetas, rpms, audio = build_timeline_and_audio()
    audio.export_wav(wav_path)

    print(f"2/3 Rendering {TOTAL_FRAMES} frames (270x480 -> 1080x1920 @ {FPS}fps)...")
    canvas = PixelCanvas(270, 480)
    prev_hub_arr = None
    fire_trail: List[Tuple[float, float]] = []
    last_fired_order_idx = 0

    with VideoExporter(mp4_path, width=270, height=480, scale=4, fps=FPS, audio_path=wav_path) as exporter:
        for f in range(TOTAL_FRAMES):
            t = f / FPS
            theta = thetas[f]
            rpm = rpms[f]

            # Camera keyframing
            cam = Camera2D(screen_w=270, screen_h=480, anchor_x=0.5, anchor_y=0.57)
            if t < 3.0:
                cam.cx, cam.cy, cam.zoom = 0.0, 0.0, 1.08
            elif t < 3.6:
                u = ease_in_out_cubic((t - 3.0) / 0.6)
                cam.cx = 0.0
                cam.cy = lerp(0.0, -48.0, u)
                cam.zoom = lerp(1.08, 1.88, u)
            elif t < 7.2:
                cam.cx, cam.cy, cam.zoom = 0.0, -48.0, 1.88
            elif t < 7.8:
                u = ease_in_out_cubic((t - 7.2) / 0.6)
                cam.cx = 0.0
                cam.cy = lerp(-48.0, 0.0, u)
                cam.zoom = lerp(1.88, 1.06, u)
            else:
                cam.cx, cam.cy, cam.zoom = 0.0, 0.0, 1.06

            # 1. Background sky + slow clouds
            canvas.dither_gradient(
                [(0.0, PALETTE["night_top"]), (0.55, PALETTE["night_mid"]), (1.0, PALETTE["night_bot"])]
            )
            canvas.draw_pixel_clouds(t, y_base=40, color=PALETTE["night_cloud"], highlight=PALETTE["night_cloud_hi"], speed=5.0, seed=7, count=3)
            canvas.draw_pixel_clouds(t, y_base=435, color=PALETTE["night_cloud"], highlight=None, speed=11.0, seed=19, count=6)

            # 2. Central crankcase ring
            ox, oy = cam.world_to_screen(0, 0)
            canvas.circle(ox, oy, cam.scale(42.0), fill=(36, 40, 68), outline=PALETTE["ink"])
            canvas.circle(ox, oy, cam.scale(37.0), fill=(26, 28, 52))

            # 3. Solve all 9 cylinders
            rods = [solve_piston_and_rod(theta, i) for i in range(N_CYL)]
            strokes = [stroke_state(theta, i) for i in range(N_CYL)]

            # Detect active firing cylinder for HUD sequence strip & star trace
            firing_cyl = -1
            for i in range(N_CYL):
                st, pr = strokes[i]
                if st == 2 and pr < 0.25:
                    firing_cyl = i
                    order_idx = FIRING_ORDER.index(i + 1)
                    if order_idx != last_fired_order_idx:
                        last_fired_order_idx = order_idx
                        if t >= 7.5:
                            ang = cylinder_angle(i)
                            fire_trail.append((76.0 * math.cos(ang), 76.0 * math.sin(ang)))
                            if len(fire_trail) > 9:
                                fire_trail.pop(0)

            # 4. Draw all 9 cylinders
            show_nums = t >= 7.6
            for i in range(N_CYL):
                _, _, p_r = rods[i]
                st, pr = strokes[i]
                draw_cylinder(
                    canvas,
                    cam,
                    i,
                    p_r,
                    st,
                    pr,
                    f,
                    show_number=show_nums,
                    highlight_fire=(t >= 7.6 and i == firing_cyl),
                )

            # 5. Draw 8 Link Rods first, then Master Rod + Crankpin on top
            for i in range(1, N_CYL):
                (kx, ky), (wx, wy), _ = rods[i]
                skx, sky = cam.world_to_screen(kx, ky)
                swx, swy = cam.world_to_screen(wx, wy)
                canvas.capsule(skx, sky, swx, swy, cam.scale(3.1), fill=PALETTE["link_rod"], outline=PALETTE["ink"])
                canvas.circle(swx, swy, cam.scale(2.4), fill=PALETTE["white"], outline=PALETTE["ink"])

            # Master rod (cylinder 0)
            (cx, cy), (w0x, w0y), _ = rods[0]
            scx, scy = cam.world_to_screen(cx, cy)
            sw0x, sw0y = cam.world_to_screen(w0x, w0y)
            canvas.capsule(scx, scy, sw0x, sw0y, cam.scale(4.2), fill=PALETTE["gold"], outline=PALETTE["ink"])
            canvas.circle(scx, scy, cam.scale(15.5), fill=PALETTE["gold"], outline=PALETTE["ink"])
            canvas.circle(scx, scy, cam.scale(7.2), fill=PALETTE["white"], outline=PALETTE["ink"])
            canvas.circle(scx, scy, cam.scale(2.5), fill=PALETTE["gold_dark"])
            canvas.circle(sw0x, sw0y, cam.scale(2.8), fill=PALETTE["white"], outline=PALETTE["ink"])

            # Knuckle pin rivets around master hub
            for i in range(1, N_CYL):
                (kx, ky), _, _ = rods[i]
                skx, sky = cam.world_to_screen(kx, ky)
                canvas.circle(skx, sky, cam.scale(2.2), fill=PALETTE["white"], outline=PALETTE["ink"])

            # Subtle motion-blur trail when throttling up (>400 RPM)
            if rpm > 400 and prev_hub_arr is not None:
                blur_alpha = clamp((rpm - 400.0) / 2400.0) * 0.45
                prev_hub_arr = canvas.blend_with(prev_hub_arr, blur_alpha)
            else:
                prev_hub_arr = canvas.to_numpy()

            # 6. Firing-order golden star trace (t >= 7.6)
            if t >= 7.6 and len(fire_trail) >= 2 and rpm < 900:
                pts_s = [cam.world_to_screen(px, py) for px, py in fire_trail]
                for a, b in zip(pts_s[:-1], pts_s[1:]):
                    canvas.line(a[0], a[1], b[0], b[1], PALETTE["ink"], thickness=3)
                    canvas.line(a[0], a[1], b[0], b[1], PALETTE["gold"], thickness=1)

            # 7. HUD Layer (always crisp on top of motion blur)
            if t < 7.5:
                draw_speed_badge(canvas, "SLOW-MO 1/84", pips=1, accent=PALETTE["suck_hi"])
            elif t < 9.5:
                draw_speed_badge(canvas, "SLOW-MO 1/21", pips=3, accent=PALETTE["suck_hi"], multiplier="X2")
            else:
                pips = int(round(lerp(3, 6, clamp((rpm - 114.0) / 2286.0))))
                lbl = "▶ REAL SPEED" if rpm > 1600 else "THROTTLE UP"
                draw_speed_badge(canvas, lbl, pips=pips, accent=PALETTE["gold"])

            draw_rpm_gauge(canvas, rpm, max_rpm=2400.0)

            # Scene-specific titles & callouts
            if t < 3.3:
                draw_title_card(canvas, ["ALL 9 PISTONS PUSH", "ONE CRANKPIN"], y=68, title_color=PALETTE["gold"])
                if t > 0.6:
                    rev = clamp((t - 0.6) / 0.45)
                    draw_callout(canvas, (sw0x, (scy + sw0y) * 0.5), (12, 162), "MASTER ROD", accent=PALETTE["gold"], reveal=rev)
                if t > 1.3:
                    rev = clamp((t - 1.3) / 0.45)
                    draw_callout(canvas, (scx, scy), (174, 342), "CRANKPIN", accent=PALETTE["white"], reveal=rev)
                if t > 2.0:
                    rev = clamp((t - 2.0) / 0.45)
                    (kx4, ky4), (wx4, wy4), _ = rods[3]
                    lx, ly = cam.world_to_screen((kx4 + wx4) * 0.5, (ky4 + wy4) * 0.5)
                    draw_callout(canvas, (lx, ly), (12, 348), "8 LINK RODS", accent=PALETTE["link_rod_hi"], reveal=rev)

            elif 3.5 <= t < 7.4:
                st0, pr0 = strokes[0]
                titles = [
                    (["1 SUCK"], "FUEL + AIR IN", PALETTE["suck_hi"]),
                    (["2 SQUEEZE"], "BOTH VALVES SHUT", PALETTE["squeeze_hi"]),
                    (["3 BANG!"], "FIRE SHOVES THE PISTON", PALETTE["bang_hi"]),
                    (["4 BLOW"], "EXHAUST OUT", PALETTE["blow_hi"]),
                ]
                t_lines, sub, col = titles[st0]
                draw_title_card(canvas, t_lines, subtitle=sub, y=68, title_color=col)
                draw_stroke_tabs(
                    canvas,
                    ["SUCK", "SQUEEZE", "BANG", "BLOW"],
                    active_idx=st0,
                    colors=[PALETTE["suck_hi"], PALETTE["gold"], PALETTE["amber"], PALETTE["blow_hi"]],
                    y=108,
                )
                if st0 == 0:
                    iv_pos = cam.world_to_screen(-6.0, -(CYL_OUTER_R - 2))
                    draw_callout(canvas, iv_pos, (14, 152), "INTAKE VALVE OPEN", accent=PALETTE["intake_valve"], reveal=clamp(pr0 * 3.0))
                elif st0 == 1:
                    sp_pos = cam.world_to_screen(0.0, -(CYL_OUTER_R + 7))
                    draw_callout(canvas, sp_pos, (156, 152), "SPARK PLUG", accent=PALETTE["gold"], reveal=clamp(pr0 * 3.0))
                elif st0 == 2:
                    if pr0 < 0.55:
                        bx, by = cam.world_to_screen(0.0, -(CYL_OUTER_R - 14))
                        draw_text(canvas, "BANG!", int(bx), int(by) - 8, color=PALETTE["bang_hi"], scale=2, align="center", outline=PALETTE["ink"])
                    draw_callout(canvas, (scx, scy), (12, 336), "THIS TURNS THE CRANK", accent=PALETTE["gold"], reveal=clamp(pr0 * 2.4))
                elif st0 == 3:
                    ev_pos = cam.world_to_screen(6.0, -(CYL_OUTER_R - 2))
                    draw_callout(canvas, ev_pos, (124, 152), "EXHAUST VALVE OPEN", accent=PALETTE["exhaust_valve"], reveal=clamp(pr0 * 3.0))

            elif t >= 7.6:
                if t < 9.5:
                    draw_title_card(canvas, ["FIRING ORDER:", "EVERY OTHER CYLINDER"], y=68, title_color=PALETTE["gold"])
                elif t < 10.7:
                    draw_title_card(canvas, ["THROTTLE UP!"], y=68, title_color=PALETTE["gold"], scale=2)
                else:
                    draw_title_card(canvas, ["9 PISTONS. ONE ROAR."], subtitle="180 BANGS A SECOND", y=68, title_color=PALETTE["gold"])
                draw_sequence_strip(
                    canvas,
                    [str(x) for x in FIRING_ORDER],
                    active_idx=last_fired_order_idx,
                    y=108 if t < 10.7 else 110,
                )

            # Save a couple of crisp preview keyframes for quick inspection
            if f in (60, 175, 260, 345):
                canvas.save_upscaled(str(out_dir / f"preview_f{f:03d}.png"), scale=4)

            exporter.write(canvas)

    print(f"3/3 Done! Rendered -> {mp4_path}")


if __name__ == "__main__":
    main()

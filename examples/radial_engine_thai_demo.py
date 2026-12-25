"""
Radial Engine 9-Cylinder — Thai Pixel Edition (12s, 270x480 -> 1080x1920 @ 30fps)
Full Thai HUD, Thai 4-stroke cycle (ดูด / อัด / ระเบิด / คาย), Thai technical
callouts, HarfBuzz 1-bit pixel typography (Chakra Petch Bold + SyDiUme 12px),
and RPM-synced procedural audio.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import List, Tuple

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from examples.radial_engine_demo import (
    CYL_OUTER_R,
    FIRING_ORDER,
    FPS,
    N_CYL,
    TOTAL_FRAMES,
    build_timeline_and_audio,
    cylinder_angle,
    draw_cylinder,
    solve_piston_and_rod,
    stroke_state,
)
from pixel_engine import (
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


def main() -> None:
    out_dir = ROOT / "output"
    out_dir.mkdir(exist_ok=True)
    wav_path = str(out_dir / "radial_engine_thai_demo.wav")
    mp4_path = str(out_dir / "radial_engine_thai_demo.mp4")

    print("1/3 Integrating radial kinematics & synthesizing audio...")
    thetas, rpms, audio = build_timeline_and_audio()
    audio.export_wav(wav_path)

    print(f"2/3 Rendering {TOTAL_FRAMES} Thai pixel frames (270x480 -> 1080x1920 @ {FPS}fps)...")
    canvas = PixelCanvas(270, 480)
    prev_hub_arr = None
    fire_trail: List[Tuple[float, float]] = []
    last_fired_order_idx = 0

    with VideoExporter(mp4_path, width=270, height=480, scale=4, fps=FPS, audio_path=wav_path) as exporter:
        for f in range(TOTAL_FRAMES):
            t = f / FPS
            theta = thetas[f]
            rpm = rpms[f]

            # Camera keyframing (identical smooth movement)
            cam = Camera2D(screen_w=270, screen_h=480, anchor_x=0.5, anchor_y=0.58)
            if t < 3.0:
                cam.cx, cam.cy, cam.zoom = 0.0, 0.0, 1.06
            elif t < 3.6:
                u = ease_in_out_cubic((t - 3.0) / 0.6)
                cam.cx = 0.0
                cam.cy = lerp(0.0, -48.0, u)
                cam.zoom = lerp(1.06, 1.85, u)
            elif t < 7.2:
                cam.cx, cam.cy, cam.zoom = 0.0, -48.0, 1.85
            elif t < 7.8:
                u = ease_in_out_cubic((t - 7.2) / 0.6)
                cam.cx = 0.0
                cam.cy = lerp(-48.0, 0.0, u)
                cam.zoom = lerp(1.85, 1.04, u)
            else:
                cam.cx, cam.cy, cam.zoom = 0.0, 0.0, 1.04

            # 1. Night sky + clouds
            canvas.dither_gradient(
                [(0.0, PALETTE["night_top"]), (0.55, PALETTE["night_mid"]), (1.0, PALETTE["night_bot"])]
            )
            canvas.draw_pixel_clouds(t, y_base=40, color=PALETTE["night_cloud"], highlight=PALETTE["night_cloud_hi"], speed=5.0, seed=7, count=3)
            canvas.draw_pixel_clouds(t, y_base=438, color=PALETTE["night_cloud"], highlight=None, speed=11.0, seed=19, count=6)

            # 2. Central crankcase ring
            ox, oy = cam.world_to_screen(0, 0)
            canvas.circle(ox, oy, cam.scale(42.0), fill=(36, 40, 68), outline=PALETTE["ink"])
            canvas.circle(ox, oy, cam.scale(37.0), fill=(26, 28, 52))

            # 3. Solve kinematics
            rods = [solve_piston_and_rod(theta, i) for i in range(N_CYL)]
            strokes = [stroke_state(theta, i) for i in range(N_CYL)]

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

            # 4. Draw 9 cylinders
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

            # 5. Rods + Crankpin
            for i in range(1, N_CYL):
                (kx, ky), (wx, wy), _ = rods[i]
                skx, sky = cam.world_to_screen(kx, ky)
                swx, swy = cam.world_to_screen(wx, wy)
                canvas.capsule(skx, sky, swx, swy, cam.scale(3.1), fill=PALETTE["link_rod"], outline=PALETTE["ink"])
                canvas.circle(swx, swy, cam.scale(2.4), fill=PALETTE["white"], outline=PALETTE["ink"])

            (cx, cy), (w0x, w0y), _ = rods[0]
            scx, scy = cam.world_to_screen(cx, cy)
            sw0x, sw0y = cam.world_to_screen(w0x, w0y)
            canvas.capsule(scx, scy, sw0x, sw0y, cam.scale(4.2), fill=PALETTE["gold"], outline=PALETTE["ink"])
            canvas.circle(scx, scy, cam.scale(15.5), fill=PALETTE["gold"], outline=PALETTE["ink"])
            canvas.circle(scx, scy, cam.scale(7.2), fill=PALETTE["white"], outline=PALETTE["ink"])
            canvas.circle(scx, scy, cam.scale(2.5), fill=PALETTE["gold_dark"])
            canvas.circle(sw0x, sw0y, cam.scale(2.8), fill=PALETTE["white"], outline=PALETTE["ink"])

            for i in range(1, N_CYL):
                (kx, ky), _, _ = rods[i]
                skx, sky = cam.world_to_screen(kx, ky)
                canvas.circle(skx, sky, cam.scale(2.2), fill=PALETTE["white"], outline=PALETTE["ink"])

            if rpm > 400 and prev_hub_arr is not None:
                blur_alpha = clamp((rpm - 400.0) / 2400.0) * 0.45
                prev_hub_arr = canvas.blend_with(prev_hub_arr, blur_alpha)
            else:
                prev_hub_arr = canvas.to_numpy()

            # 6. Golden firing star trace
            if t >= 7.6 and len(fire_trail) >= 2 and rpm < 900:
                pts_s = [cam.world_to_screen(px, py) for px, py in fire_trail]
                for a, b in zip(pts_s[:-1], pts_s[1:]):
                    canvas.line(a[0], a[1], b[0], b[1], PALETTE["ink"], thickness=3)
                    canvas.line(a[0], a[1], b[0], b[1], PALETTE["gold"], thickness=1)

            # 7. Thai + Telemetry HUD Layer
            if t < 7.5:
                draw_speed_badge(canvas, "สโลว์โมชัน 1/84", pips=1, accent=PALETTE["suck_hi"], y=36, font_name="sydi")
            elif t < 9.5:
                draw_speed_badge(canvas, "สโลว์โมชัน 1/21", pips=3, accent=PALETTE["suck_hi"], multiplier="X2", y=36, font_name="sydi")
            else:
                pips = int(round(lerp(3, 6, clamp((rpm - 114.0) / 2286.0))))
                lbl = "ความเร็วจริง" if rpm > 1600 else "เร่งรอบเครื่อง"
                draw_speed_badge(canvas, lbl, pips=pips, accent=PALETTE["gold"], y=36, font_name="sydi")

            draw_rpm_gauge(canvas, rpm, max_rpm=2400.0, unit="RPM", y=36)

            # Scene-specific Thai titles & callouts
            if t < 3.3:
                draw_title_card(
                    canvas,
                    ["ลูกสูบทั้ง 9 ตัว ดันเพลาเดียวกัน"],
                    subtitle="เครื่องยนต์สูบดาว (RADIAL ENGINE)",
                    y=66,
                    title_color=PALETTE["gold"],
                    font_name="chakra",
                    sub_font_name="sydi",
                )
                if t > 0.6:
                    rev = clamp((t - 0.6) / 0.45)
                    draw_callout(canvas, (sw0x, (scy + sw0y) * 0.5), (10, 156), "ก้านสูบหลัก", accent=PALETTE["gold"], reveal=rev, font_name="sydi")
                if t > 1.3:
                    rev = clamp((t - 1.3) / 0.45)
                    draw_callout(canvas, (scx, scy), (170, 344), "ข้อเหวี่ยงหลัก", accent=PALETTE["white"], reveal=rev, font_name="sydi")
                if t > 2.0:
                    rev = clamp((t - 2.0) / 0.45)
                    (kx4, ky4), (wx4, wy4), _ = rods[3]
                    lx, ly = cam.world_to_screen((kx4 + wx4) * 0.5, (ky4 + wy4) * 0.5)
                    draw_callout(canvas, (lx, ly), (10, 346), "ก้านสูบรอง 8 ก้าน", accent=PALETTE["link_rod_hi"], reveal=rev, font_name="sydi")

            elif 3.5 <= t < 7.4:
                st0, pr0 = strokes[0]
                titles = [
                    (["1 ดูด (SUCK)"], "ดูดน้ำมัน + อากาศเข้ากระบอกสูบ", PALETTE["suck_hi"]),
                    (["2 อัด (SQUEEZE)"], "ปิดวาล์วทั้งคู่แล้วอัดจนแน่น", PALETTE["squeeze_hi"]),
                    (["3 ระเบิด (BANG!)"], "ไฟจุดระเบิดดันลูกสูบลงเต็มแรง", PALETTE["bang_hi"]),
                    (["4 คาย (BLOW)"], "เปิดวาล์วดันควันไอเสียออก", PALETTE["blow_hi"]),
                ]
                t_lines, sub, col = titles[st0]
                bottom_y = draw_title_card(
                    canvas,
                    t_lines,
                    subtitle=sub,
                    y=64,
                    title_color=col,
                    font_name="chakra",
                    sub_font_name="sydi",
                )
                draw_stroke_tabs(
                    canvas,
                    ["ดูด", "อัด", "ระเบิด", "คาย"],
                    active_idx=st0,
                    colors=[PALETTE["suck_hi"], PALETTE["gold"], PALETTE["amber"], PALETTE["blow_hi"]],
                    y=bottom_y + 4,
                    font_name="chakra",
                )
                if st0 == 0:
                    iv_pos = cam.world_to_screen(-6.0, -(CYL_OUTER_R - 2))
                    draw_callout(canvas, iv_pos, (10, 154), "เปิดวาล์วไอดี", accent=PALETTE["intake_valve"], reveal=clamp(pr0 * 3.0), font_name="sydi")
                elif st0 == 1:
                    sp_pos = cam.world_to_screen(0.0, -(CYL_OUTER_R + 7))
                    draw_callout(canvas, sp_pos, (168, 154), "หัวเทียน", accent=PALETTE["gold"], reveal=clamp(pr0 * 3.0), font_name="sydi")
                elif st0 == 2:
                    if pr0 < 0.55:
                        bx, by = cam.world_to_screen(0.0, -(CYL_OUTER_R - 14))
                        draw_text(canvas, "ตู้ม!", int(bx), int(by) - 14, color=PALETTE["bang_hi"], scale=2, align="center", outline=PALETTE["ink"], font_name="chakra")
                    draw_callout(canvas, (scx, scy), (10, 340), "แรงนี้ดันเพลาให้หมุน", accent=PALETTE["gold"], reveal=clamp(pr0 * 2.4), font_name="sydi")
                elif st0 == 3:
                    ev_pos = cam.world_to_screen(6.0, -(CYL_OUTER_R - 2))
                    draw_callout(canvas, ev_pos, (152, 154), "เปิดวาล์วไอเสีย", accent=PALETTE["exhaust_valve"], reveal=clamp(pr0 * 3.0), font_name="sydi")

            elif t >= 7.6:
                if t < 9.5:
                    bot = draw_title_card(
                        canvas,
                        ["ลำดับการจุดระเบิด: ข้ามทีละสูบ"],
                        subtitle="สูบเลขคี่ทำให้จังหวะนิ่งสมดุล",
                        y=64,
                        title_color=PALETTE["gold"],
                        font_name="chakra",
                        sub_font_name="sydi",
                    )
                elif t < 10.7:
                    bot = draw_title_card(
                        canvas,
                        ["เร่งเครื่องเต็มพิกัด!"],
                        y=66,
                        title_color=PALETTE["gold"],
                        font_name="chakra",
                    )
                else:
                    bot = draw_title_card(
                        canvas,
                        ["9 ลูกสูบ พลังเดียวสุดดุดัน"],
                        subtitle="180 การจุดระเบิด / วินาที",
                        y=64,
                        title_color=PALETTE["gold"],
                        font_name="chakra",
                        sub_font_name="sydi",
                    )
                draw_sequence_strip(
                    canvas,
                    [str(x) for x in FIRING_ORDER],
                    active_idx=last_fired_order_idx,
                    y=bot + 5,
                )

            if f in (60, 145, 175, 260, 345):
                canvas.save_upscaled(str(out_dir / f"thai_preview_f{f:03d}.png"), scale=4)

            exporter.write(canvas)

    print(f"3/3 Done! Rendered Thai demo -> {mp4_path}")


if __name__ == "__main__":
    main()

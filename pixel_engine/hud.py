"""Retro engineering HUD widgets supporting both crisp ASCII and Thai pixel fonts."""

from __future__ import annotations

from typing import Optional, Sequence, Tuple

from .canvas import Color, PixelCanvas
from .font import draw_text, has_thai, measure_text
from .palette import PALETTE


def draw_speed_badge(
    canvas: PixelCanvas,
    label: str,
    pips: int = 6,
    total_pips: int = 6,
    accent: Color = PALETTE["gold"],
    multiplier: Optional[str] = None,
    x: int = 0,
    y: int = 44,
    font_name: Optional[str] = None,
) -> None:
    """Top-left speed indicator (auto-sizes height for ASCII or Thai pixel text)."""
    tw, th = measure_text(label, scale=1, font_name=font_name)
    pad_y = 2 if (font_name or has_thai(label)) else 3
    box_w = max(72, tw + 10)
    box_h = max(13, th + pad_y * 2)
    canvas.rect(x, y, box_w, box_h, fill=PALETTE["hud_bg"], outline=PALETTE["hud_border"])
    draw_text(canvas, label, x + 5, y + pad_y, color=accent, scale=1, font_name=font_name)

    py = y + box_h + 2
    for i in range(total_pips):
        px = x + 4 + i * 7
        fill = accent if i < pips else PALETTE["metal_dark"]
        canvas.rect(px, py, 5, 4, fill=fill, outline=PALETTE["ink"])

    if multiplier:
        draw_text(
            canvas,
            multiplier,
            x + box_w + 5,
            y + 2,
            color=PALETTE["gold"],
            scale=2,
            outline=PALETTE["ink"],
        )


def draw_rpm_gauge(
    canvas: PixelCanvas,
    rpm: float,
    max_rpm: float = 2400.0,
    unit: str = "RPM",
    y: int = 44,
    font_name: Optional[str] = None,
) -> None:
    """Top-right numeric telemetry & segmented green->yellow->red RPM bar."""
    if rpm >= 1000:
        val_str = f"{rpm:,.0f} {unit}"
    elif rpm >= 100:
        val_str = f"{rpm:.0f} {unit}"
    else:
        val_str = f"{rpm:.1f} {unit}"

    tw, th = measure_text(val_str, scale=1, font_name=font_name)
    box_w = max(78, tw + 10)
    top_pad = 2 if (font_name or has_thai(val_str)) else 3
    bar_y = y + top_pad + th + 2
    box_h = (bar_y - y) + 7
    x = canvas.width - box_w
    canvas.rect(x, y, box_w, box_h, fill=PALETTE["hud_bg"], outline=PALETTE["hud_border"])
    draw_text(canvas, val_str, x + box_w - 5, y + top_pad, color=PALETTE["gold"], scale=1, align="right", font_name=font_name)

    segs = 12
    ratio = max(0.0, min(1.0, rpm / max(1.0, max_rpm)))
    lit = int(round(ratio * segs))
    bar_x = x + box_w - 5 - segs * 6 + 2
    for i in range(segs):
        sx = bar_x + i * 6
        if i < lit:
            if i < 6:
                col = PALETTE["rpm_green"]
            elif i < 10:
                col = PALETTE["rpm_yellow"]
            else:
                col = PALETTE["rpm_red"]
        else:
            col = (34, 38, 56)
        canvas.rect(sx, bar_y, 4, 4, fill=col)


def draw_title_card(
    canvas: PixelCanvas,
    lines: Sequence[str],
    subtitle: Optional[str] = None,
    y: int = 72,
    title_color: Color = PALETTE["gold"],
    scale: int = 1,
    font_name: Optional[str] = None,
    sub_font_name: Optional[str] = None,
) -> int:
    """Centered crisp black pixel card with white border + optional subtitle strip."""
    dims = [measure_text(ln, scale=scale, font_name=font_name) for ln in lines]
    max_w = max((w for w, _ in dims), default=40)
    line_heights = [h for _, h in dims]
    gap = 2
    pad_x = 8
    pad_y = 4 if (font_name or any(has_thai(ln) for ln in lines)) else 5
    box_w = min(canvas.width - 8, max_w + pad_x * 2)
    box_h = sum(line_heights) + gap * max(0, len(lines) - 1) + pad_y * 2
    bx = (canvas.width - box_w) // 2

    canvas.rect(bx, y, box_w, box_h, fill=PALETTE["hud_bg"], outline=PALETTE["hud_border"])
    cy = y + pad_y
    for ln, lh in zip(lines, line_heights):
        draw_text(canvas, ln, canvas.width // 2, cy, color=title_color, scale=scale, align="center", font_name=font_name)
        cy += lh + gap

    bottom_y = y + box_h
    if subtitle:
        sf = sub_font_name if sub_font_name is not None else font_name
        sw, sh = measure_text(subtitle, scale=1, font_name=sf)
        s_pad = 2 if (sf or has_thai(subtitle)) else 3
        sb_w = min(canvas.width - 8, sw + 10)
        sb_h = sh + s_pad * 2
        sb_x = (canvas.width - sb_w) // 2
        sb_y = bottom_y + 3
        canvas.rect(sb_x, sb_y, sb_w, sb_h, fill=PALETTE["hud_bg"], outline=PALETTE["hud_border"])
        draw_text(canvas, subtitle, canvas.width // 2, sb_y + s_pad, color=PALETTE["gold"], scale=1, align="center", font_name=sf)
        bottom_y = sb_y + sb_h
    return bottom_y


def draw_stroke_tabs(
    canvas: PixelCanvas,
    labels: Sequence[str],
    active_idx: int,
    colors: Sequence[Color],
    y: int = 104,
    font_name: Optional[str] = None,
) -> None:
    """Row of 4-stroke style highlight tabs (auto-sizes for Thai or ASCII labels)."""
    pad_x = 5
    gap = 3
    dims = [measure_text(lb, scale=1, font_name=font_name) for lb in labels]
    widths = [w + pad_x * 2 for w, _ in dims]
    max_h = max((h for _, h in dims), default=7)
    pad_y = 2 if (font_name or any(has_thai(lb) for lb in labels)) else 3
    box_h = max(13, max_h + pad_y * 2)
    total_w = sum(widths) + gap * max(0, len(labels) - 1)
    cx = (canvas.width - total_w) // 2
    for i, (lb, w) in enumerate(zip(labels, widths)):
        is_act = i == active_idx
        bg = colors[i] if is_act else PALETTE["hud_bg"]
        fg = PALETTE["ink"] if is_act else PALETTE["metal_dark"]
        border = PALETTE["white"] if is_act else PALETTE["metal_dark"]
        canvas.rect(cx, y, w, box_h, fill=bg, outline=border)
        draw_text(canvas, lb, cx + w // 2, y + pad_y, color=fg, scale=1, align="center", font_name=font_name)
        cx += w + gap


def draw_sequence_strip(
    canvas: PixelCanvas,
    items: Sequence[str],
    active_idx: int,
    y: int = 104,
) -> None:
    """Sequence tracker strip (e.g. firing order '1 3 5 7 9 2 4 6 8')."""
    cell_w = 13
    cell_h = 13
    total_w = len(items) * cell_w + 4
    bx = (canvas.width - total_w) // 2
    canvas.rect(bx, y, total_w, cell_h + 2, fill=PALETTE["hud_bg"], outline=PALETTE["hud_border"])
    for i, item in enumerate(items):
        cx = bx + 2 + i * cell_w
        is_act = i == active_idx
        if is_act:
            canvas.rect(cx, y + 1, cell_w - 1, cell_h, fill=PALETTE["gold"])
            fg = PALETTE["ink"]
        else:
            fg = PALETTE["metal_light"]
        draw_text(canvas, item, cx + (cell_w - 1) // 2, y + 4, color=fg, scale=1, align="center")


def draw_callout(
    canvas: PixelCanvas,
    target_xy: Tuple[float, float],
    box_xy: Tuple[int, int],
    text: str,
    accent: Color = PALETTE["gold"],
    reveal: float = 1.0,
    font_name: Optional[str] = None,
) -> None:
    """Draw a pixel-art technical callout with leader line, dot anchor, and black box."""
    if reveal <= 0.01:
        return
    tw, th = measure_text(text, scale=1, font_name=font_name)
    pad_y = 2 if (font_name or has_thai(text)) else 3
    bw = tw + 8
    bh = max(13, th + pad_y * 2)
    bx = max(2, min(canvas.width - bw - 2, int(box_xy[0])))
    by = max(2, min(canvas.height - bh - 2, int(box_xy[1])))
    tx, ty = int(round(target_xy[0])), int(round(target_xy[1]))

    anchor_x = bx + bw // 2
    anchor_y = by + bh if ty > by + bh // 2 else by
    canvas.line(anchor_x, anchor_y, anchor_x, ty, PALETTE["ink"], thickness=3)
    canvas.line(anchor_x, ty, tx, ty, PALETTE["ink"], thickness=3)
    canvas.line(anchor_x, anchor_y, anchor_x, ty, accent, thickness=1)
    canvas.line(anchor_x, ty, tx, ty, accent, thickness=1)
    canvas.circle(tx, ty, 2, fill=accent, outline=PALETTE["ink"])

    canvas.rect(bx, by, bw, bh, fill=PALETTE["hud_bg"], outline=PALETTE["hud_border"])
    draw_text(canvas, text, bx + 4, by + pad_y, color=accent, scale=1, reveal=reveal, font_name=font_name)

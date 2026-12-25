"""Crisp logical-pixel canvas with Bayer dithering and un-antialiased primitives."""

from __future__ import annotations

import math
from typing import Iterable, Optional, Sequence, Tuple

import numpy as np
from PIL import Image, ImageDraw

Color = Tuple[int, int, int]

# Classic 4x4 Bayer ordered dithering matrix normalized to [0, 1)
_BAYER4 = (
    np.array(
        [
            [0, 8, 2, 10],
            [12, 4, 14, 6],
            [3, 11, 1, 9],
            [15, 7, 13, 5],
        ],
        dtype=np.float32,
    )
    + 0.5
) / 16.0


class PixelCanvas:
    """Logical pixel-art frame buffer (default 270x480 for 4x -> 1080x1920)."""

    def __init__(self, width: int = 270, height: int = 480, bg: Color = (16, 16, 40)):
        self.width = width
        self.height = height
        self.img = Image.new("RGB", (width, height), bg)
        self.draw = ImageDraw.Draw(self.img)

    def clear(self, color: Color) -> None:
        self.draw.rectangle([0, 0, self.width - 1, self.height - 1], fill=color)

    def pixel(self, x: int, y: int, color: Color) -> None:
        if 0 <= x < self.width and 0 <= y < self.height:
            self.img.putpixel((int(x), int(y)), color)

    def rect(
        self,
        x: int,
        y: int,
        w: int,
        h: int,
        fill: Optional[Color] = None,
        outline: Optional[Color] = None,
        width: int = 1,
    ) -> None:
        x0, y0 = int(round(x)), int(round(y))
        x1, y1 = int(round(x + w - 1)), int(round(y + h - 1))
        if x1 < x0 or y1 < y0:
            return
        self.draw.rectangle([x0, y0, x1, y1], fill=fill, outline=outline, width=width)

    def line(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        color: Color,
        thickness: int = 1,
    ) -> None:
        self.draw.line(
            [int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))],
            fill=color,
            width=max(1, int(round(thickness))),
        )

    def circle(
        self,
        cx: float,
        cy: float,
        r: float,
        fill: Optional[Color] = None,
        outline: Optional[Color] = None,
        width: int = 1,
    ) -> None:
        ri = int(round(r))
        if ri <= 0:
            if fill is not None:
                self.pixel(int(round(cx)), int(round(cy)), fill)
            return
        x0 = int(round(cx - ri))
        y0 = int(round(cy - ri))
        x1 = int(round(cx + ri))
        y1 = int(round(cy + ri))
        self.draw.ellipse([x0, y0, x1, y1], fill=fill, outline=outline, width=width)

    def polygon(
        self,
        points: Sequence[Tuple[float, float]],
        fill: Optional[Color] = None,
        outline: Optional[Color] = None,
    ) -> None:
        pts = [(int(round(px)), int(round(py))) for px, py in points]
        if len(pts) < 3:
            return
        self.draw.polygon(pts, fill=fill, outline=outline)

    def rotated_rect(
        self,
        cx: float,
        cy: float,
        w: float,
        h: float,
        angle_rad: float,
        fill: Optional[Color] = None,
        outline: Optional[Color] = None,
    ) -> None:
        hw, hh = w * 0.5, h * 0.5
        ca, sa = math.cos(angle_rad), math.sin(angle_rad)
        corners = [(-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)]
        pts = [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in corners]
        self.polygon(pts, fill=fill, outline=outline)

    def capsule(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        radius: float,
        fill: Color,
        outline: Optional[Color] = None,
    ) -> None:
        """Draw a thick rounded mechanical bar/rod between two points."""
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy)
        if length < 1e-4:
            self.circle(x0, y0, radius, fill=fill, outline=outline)
            return
        nx, ny = -dy / length * radius, dx / length * radius
        if outline is not None:
            r_out = radius + 1
            onx, ony = -dy / length * r_out, dx / length * r_out
            self.circle(x0, y0, r_out, fill=outline)
            self.circle(x1, y1, r_out, fill=outline)
            self.polygon(
                [
                    (x0 + onx, y0 + ony),
                    (x1 + onx, y1 + ony),
                    (x1 - onx, y1 - ony),
                    (x0 - onx, y0 - ony),
                ],
                fill=outline,
            )
        self.circle(x0, y0, radius, fill=fill)
        self.circle(x1, y1, radius, fill=fill)
        self.polygon(
            [
                (x0 + nx, y0 + ny),
                (x1 + nx, y1 + ny),
                (x1 - nx, y1 - ny),
                (x0 - nx, y0 - ny),
            ],
            fill=fill,
        )

    def dither_gradient(
        self,
        stops: Sequence[Tuple[float, Color]],
        y_start: int = 0,
        y_end: Optional[int] = None,
    ) -> None:
        """Fill a vertical pixel-art gradient using 4x4 Bayer ordered dithering."""
        if y_end is None:
            y_end = self.height
        y_start = max(0, int(y_start))
        y_end = min(self.height, int(y_end))
        h = y_end - y_start
        if h <= 0 or len(stops) < 2:
            return

        arr = np.array(self.img, dtype=np.uint8)
        bayer = np.tile(_BAYER4, (h // 4 + 2, self.width // 4 + 2))[:h, : self.width]
        t_row = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]

        # Resolve piecewise stops
        out = np.zeros((h, self.width, 3), dtype=np.uint8)
        for i in range(len(stops) - 1):
            t0, c0 = stops[i]
            t1, c1 = stops[i + 1]
            mask = (t_row >= t0) & (t_row <= t1 if i == len(stops) - 2 else t_row < t1)
            if not np.any(mask):
                continue
            local_t = np.clip((t_row - t0) / max(1e-6, (t1 - t0)), 0.0, 1.0)
            choose_next = (local_t > bayer) & mask
            choose_prev = (~(local_t > bayer)) & mask
            for ch in range(3):
                out[:, :, ch] = np.where(choose_prev, c0[ch], out[:, :, ch])
                out[:, :, ch] = np.where(choose_next, c1[ch], out[:, :, ch])

        arr[y_start:y_end, :, :] = out
        self.img = Image.fromarray(arr, mode="RGB")
        self.draw = ImageDraw.Draw(self.img)

    def draw_pixel_clouds(
        self,
        t: float,
        y_base: int,
        color: Color,
        highlight: Optional[Color] = None,
        speed: float = 8.0,
        seed: int = 42,
        count: int = 6,
    ) -> None:
        """Draw looping stylized horizontal pixel clouds."""
        rng = np.random.default_rng(seed)
        span = self.width + 120
        for _ in range(count):
            base_x = float(rng.integers(0, span))
            cy = y_base + int(rng.integers(-16, 18))
            w = int(rng.integers(26, 56))
            h = int(rng.integers(7, 13))
            cx = ((base_x - t * speed) % span) - 60
            if highlight is not None:
                self.rect(cx + 3, cy - h // 2 - 1, w - 6, 2, fill=highlight)
            self.rect(cx, cy - h // 2, w, h, fill=color)
            self.rect(cx + 5, cy - h // 2 - 3, w - 12, 4, fill=color)
            self.rect(cx - 4, cy - 1, w + 8, h // 2 + 2, fill=color)

    def blend_with(self, prev_arr: np.ndarray, alpha: float) -> np.ndarray:
        """Blend current canvas with a previous RGB array (for motion trails)."""
        cur = np.array(self.img, dtype=np.float32)
        blended = np.clip(cur * (1.0 - alpha) + prev_arr.astype(np.float32) * alpha, 0, 255).astype(np.uint8)
        self.img = Image.fromarray(blended, mode="RGB")
        self.draw = ImageDraw.Draw(self.img)
        return blended

    def to_numpy(self) -> np.ndarray:
        return np.array(self.img, dtype=np.uint8)

    def to_rgb_bytes(self) -> bytes:
        return self.img.tobytes()

    def save_upscaled(self, path: str, scale: int = 4) -> None:
        up = self.img.resize((self.width * scale, self.height * scale), Image.Resampling.NEAREST)
        up.save(path)

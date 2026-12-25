"""Virtual 2D camera and easing helpers for smooth pan/zoom on pixel grids."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def smoothstep(t: float) -> float:
    t = clamp(t)
    return t * t * (3.0 - 2.0 * t)


def ease_out_cubic(t: float) -> float:
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_out_cubic(t: float) -> float:
    t = clamp(t)
    return 4.0 * t * t * t if t < 0.5 else 1.0 - ((-2.0 * t + 2.0) ** 3) / 2.0


@dataclass
class Camera2D:
    """Maps world coordinates into logical screen coordinates (270x480)."""

    cx: float = 0.0
    cy: float = 0.0
    zoom: float = 1.0
    screen_w: int = 270
    screen_h: int = 480
    anchor_x: float = 0.5
    anchor_y: float = 0.56

    def world_to_screen(self, wx: float, wy: float) -> Tuple[float, float]:
        sx = self.screen_w * self.anchor_x + (wx - self.cx) * self.zoom
        sy = self.screen_h * self.anchor_y + (wy - self.cy) * self.zoom
        return (sx, sy)

    def scale(self, world_len: float) -> float:
        return world_len * self.zoom

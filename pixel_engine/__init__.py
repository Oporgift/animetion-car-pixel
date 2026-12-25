"""
Python Pixel Engine — Deterministic 270x480 -> 1080x1920 pixel-art video engine
designed for mechanical, engineering, and science explainer reels.
"""

from .palette import PALETTE
from .canvas import PixelCanvas
from .font import draw_text, measure_text
from .camera import Camera2D, lerp, clamp, smoothstep, ease_in_out_cubic, ease_out_cubic
from .hud import (
    draw_speed_badge,
    draw_rpm_gauge,
    draw_title_card,
    draw_stroke_tabs,
    draw_sequence_strip,
    draw_callout,
)
from .audio import AudioTrack
from .exporter import VideoExporter
from .pyxel_bridge import (
    ENG_PYXEL_PALETTE,
    pyxel_image_to_canvas,
    render_pyxel_sound_to_array,
    add_pyxel_sfx_to_track,
)

__all__ = [
    "PALETTE",
    "PixelCanvas",
    "draw_text",
    "measure_text",
    "Camera2D",
    "lerp",
    "clamp",
    "smoothstep",
    "ease_in_out_cubic",
    "ease_out_cubic",
    "draw_speed_badge",
    "draw_rpm_gauge",
    "draw_title_card",
    "draw_stroke_tabs",
    "draw_sequence_strip",
    "draw_callout",
    "AudioTrack",
    "VideoExporter",
    "ENG_PYXEL_PALETTE",
    "pyxel_image_to_canvas",
    "render_pyxel_sound_to_array",
    "add_pyxel_sfx_to_track",
]

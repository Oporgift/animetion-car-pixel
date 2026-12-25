"""
Crisp pixel-art font engine supporting:
1. Built-in 5x7 ASCII bitmap pixel font (for pure English/numbers HUD)
2. True 1-bit monochrome Thai + Latin pixel font rendering powered by
   HarfBuzz (uharfbuzz) OpenType shaping + FreeType FT_LOAD_TARGET_MONO,
   so Thai vowels & tone marks stack cleanly with ZERO anti-aliasing blur.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np

from .canvas import Color, PixelCanvas

try:
    import freetype
    import uharfbuzz as hb

    _HAS_HB = True
except ImportError:
    _HAS_HB = False

FONTS_DIR = Path(__file__).resolve().parent.parent / "fonts"

# Built-in font presets (name -> (filename, native_px_size))
FONT_PRESETS: Dict[str, Tuple[str, int]] = {
    "sydi": ("SyDiUme72x12.ttf", 12),        # Native 12px Thai pixel font (Aseprite)
    "chakra": ("ChakraPetch-Bold.ttf", 13),  # Bold angular mecha/engineering Thai font
    "chakra_sm": ("ChakraPetch-SemiBold.ttf", 11),
}

# 5x7 ASCII bitmap glyphs (5 bits wide, 7 rows tall)
_GLYPHS_5X7 = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01111", "10000", "10000", "10111", "10001", "10001", "01110"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "J": ("00111", "00010", "00010", "00010", "10010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10011", "10101", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "11110", "10001", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "00110", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    ":": ("00000", "00100", "00100", "00000", "00100", "00100", "00000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    ">": ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    "▶": ("10000", "11000", "11100", "11110", "11100", "11000", "10000"),
}

# Thai combining characters (above/below vowels & tone marks) for cluster-aware typewriter
_THAI_COMBINING = set(
    "\u0e31\u0e34\u0e35\u0e36\u0e37\u0e38\u0e39\u0e3a"
    "\u0e47\u0e48\u0e49\u0e4a\u0e4b\u0e4c\u0e4d\u0e4e"
)


def has_thai(text: str) -> bool:
    return any("\u0e00" <= ch <= "\u0e7f" for ch in text)


def split_clusters(text: str) -> List[str]:
    """Group Thai combining marks with their base consonant so typewriter reveal never splits marks."""
    clusters: List[str] = []
    for ch in text:
        if ch in _THAI_COMBINING and clusters:
            clusters[-1] += ch
        else:
            clusters.append(ch)
    return clusters


def _resolve_font_path(font_name: Optional[str]) -> Tuple[Path, int]:
    key = font_name or "sydi"
    if key in FONT_PRESETS:
        fname, native_sz = FONT_PRESETS[key]
        return FONTS_DIR / fname, native_sz
    p = Path(key)
    if p.exists():
        return p, 12
    p2 = FONTS_DIR / key
    if p2.exists():
        return p2, 12
    return FONTS_DIR / "SyDiUme72x12.ttf", 12


@lru_cache(maxsize=16)
def _load_hb_and_ft(font_path_str: str, px_size: int):
    font_bytes = Path(font_path_str).read_bytes()
    hb_face = hb.Face(font_bytes)
    hb_font = hb.Font(hb_face)
    hb_font.scale = (px_size * 64, px_size * 64)

    ft_face = freetype.Face(font_path_str)
    ft_face.set_pixel_sizes(0, px_size)
    return hb_font, ft_face


def _unpack_mono_bitmap(bmp) -> np.ndarray:
    """Convert FreeType 1-bit monochrome bitmap into a 2D bool mask (rows, width)."""
    rows, width, pitch = bmp.rows, bmp.width, bmp.pitch
    if rows == 0 or width == 0:
        return np.zeros((0, 0), dtype=bool)
    buf = np.frombuffer(bytes(bmp.buffer), dtype=np.uint8)
    mask = np.zeros((rows, width), dtype=bool)
    for r in range(rows):
        row_bytes = buf[r * pitch : (r + 1) * pitch]
        bits = np.unpackbits(row_bytes)[:width]
        mask[r, :] = bits.astype(bool)
    return mask


@lru_cache(maxsize=512)
def _rasterize_shaped_mask(
    text: str,
    font_path_str: str,
    px_size: int,
    pixel_scale: int = 1,
) -> Tuple[np.ndarray, int]:
    """
    Shape `text` with HarfBuzz (Thai + Latin OpenType GPOS/GSUB) and rasterize
    every glyph in crisp 1-bit monochrome with FreeType.
    Returns (bool_mask[H, W], baseline_y_from_top).
    """
    hb_font, ft_face = _load_hb_and_ft(font_path_str, px_size)

    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(hb_font, buf)

    infos = buf.glyph_infos
    positions = buf.glyph_positions

    glyph_draws = []
    pen_x = 0.0
    pen_y = 0.0
    min_x, max_x = 0, 0
    min_y, max_y = 0, 0

    for info, pos in zip(infos, positions):
        gid = info.codepoint
        x_off = pos.x_offset / 64.0
        y_off = pos.y_offset / 64.0
        x_adv = pos.x_advance / 64.0
        y_adv = pos.y_advance / 64.0

        ft_face.load_glyph(gid, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_TARGET_MONO)
        slot = ft_face.glyph
        mask = _unpack_mono_bitmap(slot.bitmap)
        gx = int(round(pen_x + x_off + slot.bitmap_left))
        gy = int(round(pen_y - y_off - slot.bitmap_top))  # y downwards from baseline
        if mask.size > 0:
            glyph_draws.append((gx, gy, mask))
            min_x = min(min_x, gx)
            max_x = max(max_x, gx + mask.shape[1])
            min_y = min(min_y, gy)
            max_y = max(max_y, gy + mask.shape[0])
        pen_x += x_adv
        pen_y -= y_adv

    total_w = max(1, max(int(round(pen_x)), max_x) - min(0, min_x))
    # Use consistent vertical box height across lines so Thai marks never jump vertically
    asc = max(int(round(ft_face.size.ascender / 64.0)) + 2, -min_y)
    desc = max(int(round(-ft_face.size.descender / 64.0)) + 1, max_y)
    total_h = max(1, asc + desc)

    out = np.zeros((total_h, total_w), dtype=bool)
    x_shift = -min(0, min_x)
    for gx, gy, mask in glyph_draws:
        x0 = gx + x_shift
        y0 = gy + asc
        mh, mw = mask.shape
        if 0 <= y0 and y0 + mh <= total_h and 0 <= x0 and x0 + mw <= total_w:
            out[y0 : y0 + mh, x0 : x0 + mw] |= mask
        else:
            # Safe clipped blit
            sy0, sx0 = max(0, -y0), max(0, -x0)
            dy0, dx0 = max(0, y0), max(0, x0)
            ch = min(mh - sy0, total_h - dy0)
            cw = min(mw - sx0, total_w - dx0)
            if ch > 0 and cw > 0:
                out[dy0 : dy0 + ch, dx0 : dx0 + cw] |= mask[sy0 : sy0 + ch, sx0 : sx0 + cw]

    if pixel_scale > 1:
        out = np.repeat(np.repeat(out, pixel_scale, axis=0), pixel_scale, axis=1)
        asc *= pixel_scale
    return out, asc


def _use_ttf(text: str, font_name: Optional[str]) -> bool:
    if not _HAS_HB:
        return False
    if font_name is not None:
        return True
    return has_thai(text)


def measure_text(
    text: str,
    scale: int = 1,
    spacing: int = 1,
    font_name: Optional[str] = None,
    px_size: Optional[int] = None,
) -> Tuple[int, int]:
    """Return (width, height) in logical pixels for a single line of ASCII or Thai pixel text."""
    if not text:
        return (0, (14 if font_name else 7) * scale)
    if _use_ttf(text, font_name):
        fpath, native_sz = _resolve_font_path(font_name)
        sz = px_size if px_size is not None else native_sz
        mask, _ = _rasterize_shaped_mask(text, str(fpath), sz, pixel_scale=scale)
        return (int(mask.shape[1]), int(mask.shape[0]))
    w = len(text) * (5 * scale) + max(0, len(text) - 1) * (spacing * scale)
    return (w, 7 * scale)


def _blit_mask(canvas: PixelCanvas, mask: np.ndarray, ox: int, oy: int, color: Color) -> None:
    mh, mw = mask.shape
    if mh == 0 or mw == 0:
        return
    arr = np.array(canvas.img, dtype=np.uint8)
    sy0, sx0 = max(0, -oy), max(0, -ox)
    dy0, dx0 = max(0, oy), max(0, ox)
    ch = min(mh - sy0, canvas.height - dy0)
    cw = min(mw - sx0, canvas.width - dx0)
    if ch <= 0 or cw <= 0:
        return
    sub = mask[sy0 : sy0 + ch, sx0 : sx0 + cw]
    arr[dy0 : dy0 + ch, dx0 : dx0 + cw][sub] = color
    from PIL import Image, ImageDraw

    canvas.img = Image.fromarray(arr, mode="RGB")
    canvas.draw = ImageDraw.Draw(canvas.img)


def draw_text(
    canvas: PixelCanvas,
    text: str,
    x: int,
    y: int,
    color: Color = (248, 248, 248),
    scale: int = 1,
    spacing: int = 1,
    align: str = "left",
    shadow: Optional[Color] = None,
    outline: Optional[Color] = None,
    reveal: float = 1.0,
    font_name: Optional[str] = None,
    px_size: Optional[int] = None,
) -> None:
    """
    Draw crisp pixel text (auto-switches to HarfBuzz + FreeType 1-bit Thai pixel
    rendering whenever text contains Thai or `font_name` is specified).
    """
    if not text:
        return

    if _use_ttf(text, font_name):
        fpath, native_sz = _resolve_font_path(font_name)
        sz = px_size if px_size is not None else native_sz
        full_mask, _ = _rasterize_shaped_mask(text, str(fpath), sz, pixel_scale=scale)
        total_w = int(full_mask.shape[1])

        if reveal < 1.0:
            clusters = split_clusters(text)
            n = max(0, int(round(len(clusters) * max(0.0, reveal))))
            sub_text = "".join(clusters[:n])
            if not sub_text:
                return
            mask, _ = _rasterize_shaped_mask(sub_text, str(fpath), sz, pixel_scale=scale)
        else:
            mask = full_mask

        if align == "center":
            ox = int(round(x - total_w / 2))
        elif align == "right":
            ox = int(round(x - total_w))
        else:
            ox = int(round(x))
        oy = int(round(y))

        if outline is not None:
            for odx, ody in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                _blit_mask(canvas, mask, ox + odx, oy + ody, outline)
        if shadow is not None:
            _blit_mask(canvas, mask, ox + scale, oy + scale, shadow)
        _blit_mask(canvas, mask, ox, oy, color)
        return

    # Pure ASCII 5x7 bitmap renderer
    s = text.upper()
    if reveal < 1.0:
        n = max(0, int(round(len(s) * max(0.0, reveal))))
        s_draw = s[:n]
    else:
        s_draw = s

    total_w, _ = measure_text(s, scale=scale, spacing=spacing)
    if align == "center":
        ox = int(round(x - total_w / 2))
    elif align == "right":
        ox = int(round(x - total_w))
    else:
        ox = int(round(x))
    oy = int(round(y))

    def _blit(dx: int, dy: int, col: Color) -> None:
        cx = ox + dx
        step = (5 + spacing) * scale
        for ch in s_draw:
            glyph = _GLYPHS_5X7.get(ch, _GLYPHS_5X7[" "])
            for row_i, row in enumerate(glyph):
                for col_i, bit in enumerate(row):
                    if bit == "1":
                        canvas.rect(
                            cx + col_i * scale,
                            oy + dy + row_i * scale,
                            scale,
                            scale,
                            fill=col,
                        )
            cx += step

    if outline is not None:
        for odx, ody in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            _blit(odx, ody, outline)
    if shadow is not None:
        _blit(scale, scale, shadow)
    _blit(0, 0, color)

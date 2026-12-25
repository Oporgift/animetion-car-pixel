"""
Bridge between Pyxel 3.x (retro pixel graphics & 4-channel sound chip)
and PixelCanvas / VideoExporter / AudioTrack for headless 1080x1920 MP4 rendering.
"""

from __future__ import annotations

import os
import tempfile
import wave
from typing import List, Optional, Sequence, Tuple

import numpy as np
import pyxel
from PIL import Image, ImageDraw

from .audio import AudioTrack
from .canvas import Color, PixelCanvas

# 16-color Retro Engineering palette for Pyxel (0xRRGGBB)
ENG_PYXEL_PALETTE: List[int] = [
    0x080814,  # 0  ink / black
    0x101028,  # 1  night sky dark
    0x201844,  # 2  night sky mid
    0x2C2052,  # 3  night cloud
    0x4E5674,  # 4  metal dark
    0x7E8EBC,  # 5  link rod blue-grey
    0x98A2BC,  # 6  metal mid
    0xF8F8F8,  # 7  white
    0xD85424,  # 8  bang orange-red
    0xF89038,  # 9  amber / fire
    0xF8C858,  # 10 gold / master rod
    0x208470,  # 11 squeeze teal-green
    0x1C747C,  # 12 suck cyan dark
    0x483E72,  # 13 blow exhaust purple
    0xF47CA8,  # 14 exhaust valve pink
    0x70ECF0,  # 15 intake valve / bright cyan
]


def hex_palette_to_rgb(hex_colors: Sequence[int]) -> np.ndarray:
    """Convert list of 0xRRGGBB ints into an (N, 3) uint8 RGB lookup table."""
    lut = np.zeros((256, 3), dtype=np.uint8)
    for i, val in enumerate(hex_colors[:256]):
        lut[i, 0] = (val >> 16) & 0xFF
        lut[i, 1] = (val >> 8) & 0xFF
        lut[i, 2] = val & 0xFF
    return lut


def pyxel_image_to_canvas(
    px_img: pyxel.Image,
    hex_colors: Sequence[int] = ENG_PYXEL_PALETTE,
) -> PixelCanvas:
    """Convert a Pyxel indexed-color Image directly into an RGB PixelCanvas."""
    w, h = px_img.width, px_img.height
    raw = bytes(px_img.data_ptr())
    idx = np.frombuffer(raw, dtype=np.uint8).reshape((h, w))
    lut = hex_palette_to_rgb(hex_colors)
    rgb = lut[idx]

    canvas = PixelCanvas(w, h)
    canvas.img = Image.fromarray(rgb, mode="RGB")
    canvas.draw = ImageDraw.Draw(canvas.img)
    return canvas


def render_pyxel_sound_to_array(
    notes: str,
    tones: str = "p",
    volumes: str = "6",
    effects: str = "n",
    speed: int = 12,
    duration_sec: Optional[float] = None,
    target_sr: int = 48000,
) -> np.ndarray:
    """Synthesize a Pyxel Sound chip clip headlessly and return float32 mono array at target_sr."""
    snd = pyxel.Sound()
    snd.set(notes, tones, volumes, effects, speed)
    dur = duration_sec if duration_sec is not None else max(0.05, float(snd.total_sec()))

    fd, tmp_wav = tempfile.mkstemp(suffix=".wav")
    os.close(fd)
    try:
        snd.save(tmp_wav, dur)
        with wave.open(tmp_wav, "rb") as wf:
            src_sr = wf.getframerate()
            n_ch = wf.getnchannels()
            raw = wf.readframes(wf.getnframes())
        data = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
        if n_ch > 1:
            data = data.reshape(-1, n_ch).mean(axis=1)
        if src_sr != target_sr and len(data) > 1:
            new_len = int(round(len(data) * target_sr / src_sr))
            x_old = np.linspace(0.0, 1.0, len(data), dtype=np.float64)
            x_new = np.linspace(0.0, 1.0, new_len, dtype=np.float64)
            data = np.interp(x_new, x_old, data).astype(np.float32)
        return data
    finally:
        if os.path.exists(tmp_wav):
            os.remove(tmp_wav)


def add_pyxel_sfx_to_track(
    track: AudioTrack,
    start_sec: float,
    notes: str,
    tones: str = "p",
    volumes: str = "6",
    effects: str = "f",
    speed: int = 8,
    pan: float = 0.0,
    gain: float = 0.6,
) -> None:
    """Mix a Pyxel 4-channel retro sound effect directly into an AudioTrack."""
    mono = render_pyxel_sound_to_array(
        notes=notes,
        tones=tones,
        volumes=volumes,
        effects=effects,
        speed=speed,
        target_sr=track.sr,
    )
    track._add_mono(start_sec, mono, pan=pan, gain=gain)

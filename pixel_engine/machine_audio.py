"""Zoom-reactive machine sound: the closer the camera, the louder and brighter the machine.

All functions add to an AudioTrack. Call them BEFORE audio.mix_voiceover(...) so the
voice still ducks them. Everything is synthesized (no samples, no copyright).
"""

from __future__ import annotations

import math
from typing import Callable, List, Sequence, Tuple

import numpy as np

from .audio import AudioTrack

Hit = Tuple[float, float]  # (time in seconds, strength 0..1)


def _noise(n: int, seed: int) -> np.ndarray:
    return np.random.default_rng(seed).standard_normal(n).astype(np.float32)


def _smooth(x: np.ndarray, k: int) -> np.ndarray:
    return np.convolve(x, np.ones(k, dtype=np.float32) / k, mode="same")


def closeness(zoom: float, wide: float, close: float) -> float:
    """0 at the wide shot, 1 at the close-up."""
    return max(0.0, min(1.0, (zoom - wide) / max(1e-6, close - wide)))


def hits_from_angle(times: Sequence[float], angles: Sequence[float], per_rev: float,
                    accent_every: int = 0) -> List[Hit]:
    """Exact hit times from the crank angle that drives the picture (radians, increasing)."""
    steps = np.asarray(angles, dtype=np.float64) * per_rev / (2.0 * math.pi)
    ks = np.arange(math.ceil(steps[0]), math.floor(steps[-1]) + 1)
    ts = np.interp(ks, steps, np.asarray(times, dtype=np.float64))
    return [(float(t), 1.0 if accent_every and int(k) % accent_every == 0 else 0.55)
            for k, t in zip(ks, ts)]


def _hit(sr: int, kind: str, bright: float, seed: int) -> np.ndarray:
    # kind: (body Hz, body decay, metal partials Hz, metal decay, noise decay)
    body, bd, partials, md, nd = {
        "engine": (62.0, 26.0, (410.0, 730.0), 70.0, 90.0),
        "heavy": (46.0, 12.0, (190.0, 317.0, 533.0), 16.0, 45.0),
        "metal": (120.0, 45.0, (820.0, 1370.0, 2210.0), 32.0, 150.0),
        "tick": (240.0, 90.0, (2400.0, 3900.0), 120.0, 320.0),
    }[kind]
    n = int(sr * (0.32 if kind == "heavy" else 0.13))
    tt = np.arange(n, dtype=np.float32) / sr
    f = body * (1.0 + 1.6 * np.exp(-tt * 55.0))
    low = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt * bd)
    metal = sum(np.sin(2 * np.pi * p * tt) for p in partials) / len(partials) * np.exp(-tt * md)
    raw = _noise(n, seed)
    crack = (bright * raw + (1.0 - bright) * 2.5 * _smooth(raw, 24)) * np.exp(-tt * nd)
    fade = np.minimum(1.0, (n - np.arange(n)) / (0.01 * sr))
    return ((0.8 * low + (0.10 + 0.40 * bright) * metal
             + (0.10 + 0.25 * bright) * crack) * fade).astype(np.float32)


def add_machine_rhythm(audio: AudioTrack, hits: Sequence[Hit], close_at: Callable[[float], float],
                       kind: str = "engine", gain: float = 0.30, far_level: float = 0.25) -> None:
    """Play every hit; close_at(t) in 0..1 (see closeness) drives loudness and brightness."""
    bank = {}
    for i, (t, strength) in enumerate(hits):
        c = max(0.0, min(1.0, close_at(t)))
        key = (round(c * 5), i % 4)
        if key not in bank:
            bank[key] = _hit(audio.sr, kind, key[0] / 5.0, 100 + key[1])
        audio._add_mono(t, bank[key], pan=0.18 * (-1) ** i * c,
                        gain=gain * strength * (far_level + (1.0 - far_level) * c))


def add_zoom_hit(audio: AudioTrack, t0: float, t1: float, gain: float = 0.35) -> None:
    """Whoosh that rises during the zoom (t0..t1), then a deep impact exactly at t1."""
    n = max(64, int(audio.sr * (t1 - t0)))
    u = np.linspace(0.0, 1.0, n, dtype=np.float32)
    raw = _noise(n, 7)
    dark, light = _smooth(raw, 40) * 4.0, _smooth(raw, 6) * 1.6
    air = (dark * (1.0 - u) + light * u) * u ** 2.2
    air *= np.minimum(1.0, (n - np.arange(n)) / (0.012 * audio.sr))
    audio._add_mono(t0, air.astype(np.float32), gain=gain * 0.45)
    m = int(audio.sr * 0.7)
    tt = np.arange(m, dtype=np.float32) / audio.sr
    boom = np.sin(2 * np.pi * np.cumsum(38.0 + 75.0 * np.exp(-tt * 22.0)) / audio.sr) * np.exp(-tt * 6.0)
    audio._add_mono(t1, boom.astype(np.float32), gain=gain)


def add_drum_groove(audio: AudioTrack, t0: float, t1: float, bpm: float,
                    level_at: Callable[[float], float] = lambda t: 1.0, gain: float = 0.22) -> None:
    """Kick on 1/3, clank on 2/4, hats on 8ths. Use the same t0 and bpm as the chiptune."""
    sr, step = audio.sr, 30.0 / bpm
    tt = np.arange(int(sr * 0.16), dtype=np.float32) / sr
    kick = (np.sin(2 * np.pi * np.cumsum(48.0 + 110.0 * np.exp(-tt * 40.0)) / sr)
            * np.exp(-tt * 20.0)).astype(np.float32)
    clank = _hit(sr, "metal", 0.6, 21)
    raw = _noise(int(sr * 0.04), 22)
    hat = (raw - _smooth(raw, 5)) * np.exp(-np.arange(len(raw)) / sr * 130.0)
    for k in range(max(0, math.ceil((t1 - t0) / step - 1e-6))):
        t = t0 + k * step
        g = gain * level_at(t)
        if k % 4 == 0:
            audio._add_mono(t, kick, gain=g)
        elif k % 4 == 2:
            audio._add_mono(t, clank, gain=g * 0.55)
        audio._add_mono(t, hat.astype(np.float32), pan=0.2, gain=g * 0.16)

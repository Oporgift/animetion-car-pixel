"""Procedural 48 kHz stereo synthesizer for chiptune, rhythmic beats, & zoom-reactive mechanical SFX.

Integrates with the local `sfx/` procedural DSP/synth/loudness engine
(installed from whaleyxbt/claude-motion, MIT License) for broadcast-grade
zoom-reactive machinery soundscapes, cinematic transitions, and BS.1770 mastering.
"""

from __future__ import annotations

import math
import subprocess
import wave
from typing import Callable, Optional, Sequence, Tuple

import numpy as np

try:
    from sfx import dsp as sfx_dsp
    from sfx import loudness as sfx_loudness
    from sfx import synth as sfx_synth
except ImportError:  # pragma: no cover - graceful fallback if sfx/ is absent
    sfx_dsp = None
    sfx_loudness = None
    sfx_synth = None


def load_audio_file_mono(path: str, target_sr: int = 48000) -> np.ndarray:
    """Decode any audio file (mp3/wav/m4a) via ffmpeg into float32 mono array at target_sr."""
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-i",
        str(path),
        "-f",
        "f32le",
        "-acodec",
        "pcm_f32le",
        "-ac",
        "1",
        "-ar",
        str(target_sr),
        "-",
    ]
    res = subprocess.run(cmd, capture_output=True, check=True)
    return np.frombuffer(res.stdout, dtype=np.float32).copy()


class AudioTrack:
    """Mixes procedural chiptune arpeggios, mechanical combustion bangs, and UI clicks."""

    def __init__(self, duration_sec: float, sample_rate: int = 48000):
        self.duration_sec = duration_sec
        self.sr = sample_rate
        self.n_samples = int(round(duration_sec * sample_rate))
        self.buf = np.zeros((self.n_samples, 2), dtype=np.float32)

    def _add_mono(self, start_sec: float, mono: np.ndarray, pan: float = 0.0, gain: float = 1.0) -> None:
        i0 = int(round(start_sec * self.sr))
        if i0 >= self.n_samples:
            return
        i1 = min(self.n_samples, i0 + len(mono))
        if i1 <= 0:
            return
        src0 = max(0, -i0)
        dst0 = max(0, i0)
        chunk = mono[src0 : src0 + (i1 - dst0)] * gain
        pan_clamped = max(-1.0, min(1.0, pan))
        gl = math.sqrt(0.5 * (1.0 - pan_clamped))
        gr = math.sqrt(0.5 * (1.0 + pan_clamped))
        self.buf[dst0:i1, 0] += chunk * gl
        self.buf[dst0:i1, 1] += chunk * gr

    def _add_stereo(
        self,
        start_sec: float,
        left: np.ndarray,
        right: np.ndarray,
        gain: float = 1.0,
    ) -> None:
        i0 = int(round(start_sec * self.sr))
        if i0 >= self.n_samples:
            return
        length = min(len(left), len(right))
        i1 = min(self.n_samples, i0 + length)
        if i1 <= 0:
            return
        src0 = max(0, -i0)
        dst0 = max(0, i0)
        span = i1 - dst0
        self.buf[dst0:i1, 0] += np.asarray(left[src0 : src0 + span], dtype=np.float32) * gain
        self.buf[dst0:i1, 1] += np.asarray(right[src0 : src0 + span], dtype=np.float32) * gain

    def add_sfx(self, t: float, samples: Sequence[float], gain: float = 1.0, pan: float = 0.0) -> None:
        """Mix any mono sample sequence (e.g. from sfx.synth or sfx.dsp) into the track."""
        arr = np.asarray(samples, dtype=np.float32)
        if arr.size > 0:
            self._add_mono(t, arr, pan=pan, gain=gain)

    def add_sfx_stereo(
        self,
        t: float,
        left: Sequence[float],
        right: Sequence[float],
        gain: float = 1.0,
    ) -> None:
        """Mix any stereo pair (e.g. from sfx.synth.pad or sfx.dsp.pingpong) into the track."""
        arr_l = np.asarray(left, dtype=np.float32)
        arr_r = np.asarray(right, dtype=np.float32)
        if arr_l.size > 0 and arr_r.size > 0:
            self._add_stereo(t, arr_l, arr_r, gain=gain)

    def add_whoosh(
        self,
        t: float,
        dur: float = 0.45,
        f0: float = 320.0,
        f1: float = 2600.0,
        peak: float = 0.55,
        q: float = 0.9,
        gain: float = 0.18,
        pan: float = 0.0,
    ) -> None:
        """Airy bandpass-swept whoosh (via sfx.synth.whoosh) for camera zooms & cutaways."""
        if sfx_synth is not None:
            sig = sfx_synth.whoosh(dur, f0, f1, peak=peak, q=q)
            self.add_sfx(t, sig, gain=gain, pan=pan)
        else:
            self.add_wind_whoosh(t, t + dur, gain=gain)

    def add_pop(
        self,
        t: float,
        f0: float = 680.0,
        f1: float = 420.0,
        dur: float = 0.14,
        gain: float = 0.18,
        pan: float = 0.0,
    ) -> None:
        """Pitched callout/badge pop (via sfx.synth.pop)."""
        if sfx_synth is not None:
            self.add_sfx(t, sfx_synth.pop(f0, f1, dur=dur), gain=gain, pan=pan)
        else:
            self.add_ui_blip(t, freq=f0, dur=min(0.06, dur), gain=gain)

    def add_chime(
        self,
        t: float,
        freqs: Sequence[float] = (523.25, 659.25, 783.99),
        dur: float = 1.4,
        tau: float = 0.55,
        gain: float = 0.16,
        pan: float = 0.0,
    ) -> None:
        """In-key harmonic bell chord for payoffs and outro resolution."""
        if sfx_synth is not None:
            self.add_sfx(t, sfx_synth.chime(list(freqs), dur=dur, tau=tau), gain=gain, pan=pan)
        else:
            for i, f in enumerate(freqs):
                self.add_ui_blip(t + i * 0.04, freq=f, dur=0.12, gain=gain * 0.5)

    def add_riser_impact(
        self,
        t_hit: float,
        riser_dur: float = 1.0,
        riser_gain: float = 0.20,
        impact_gain: float = 0.36,
    ) -> None:
        """Tension riser ending right on t_hit followed by a punchy low sub impact."""
        t0 = max(0.0, t_hit - riser_dur)
        actual_dur = max(0.08, t_hit - t0)
        if sfx_synth is not None:
            self.add_sfx(t0, sfx_synth.riser(actual_dur), gain=riser_gain, pan=0.0)
            self.add_sfx(t_hit, sfx_synth.impact(dur=1.1), gain=impact_gain, pan=0.0)
        else:
            self.add_pitch_sweep(t0, t_hit, 220.0, 2600.0, gain=riser_gain)
            self.add_engine_bang(t_hit, intensity=min(1.0, impact_gain * 2.5), pitch=0.75)

    def add_tapestop(
        self,
        t_start: float,
        dur: float = 0.36,
        f_start: float = 420.0,
        gain: float = 0.22,
    ) -> None:
        """Iconic bullet-time / slow-mo pitch-drop tape-stop effect."""
        n = max(64, int(self.sr * dur))
        if sfx_dsp is not None:
            tone = sfx_dsp.saw(f_start, n)
            sub = sfx_dsp.sine(f_start * 0.5, n)
            raw = [0.55 * a + 0.45 * b for a, b in zip(tone, sub)]
            sfx_dsp.tapestop(raw, 0, n, curve=1.8)
            stopped = sfx_dsp.biquad(raw, sfx_dsp.lp(2400.0))
            stopped = sfx_dsp.fade(stopped, fin=int(0.008 * self.sr), fout=int(0.04 * self.sr))
            self.add_sfx(t_start, stopped, gain=gain, pan=0.0)
        else:
            self.add_pitch_sweep(t_start, t_start + dur, f_start, 55.0, gain=gain)

    def add_pad_bed(
        self,
        t_start: float,
        t_end: float,
        chords: Sequence[Tuple[float, Sequence[float]]],
        gain: float = 0.07,
        detune: float = 0.6,
        tremolo: float = 0.23,
    ) -> None:
        """Warm stereo harmonic pad bed (via sfx.synth.pad) so there is never dry dead air."""
        dur = max(0.1, t_end - t_start)
        if sfx_synth is not None:
            rel_chords = [(max(0.0, t - t_start), list(fs)) for t, fs in chords if t < t_end]
            if not rel_chords:
                return
            if rel_chords[0][0] > 0.0:
                rel_chords[0] = (0.0, rel_chords[0][1])
            left, right = sfx_synth.pad(dur, rel_chords, detune=detune, tremolo=tremolo)
            fade_n = min(len(left) // 4, int(0.25 * self.sr))
            if fade_n > 1:
                ramp_in = np.linspace(0.0, 1.0, fade_n, dtype=np.float32)
                ramp_out = np.linspace(1.0, 0.0, fade_n, dtype=np.float32)
                l_arr = np.asarray(left, dtype=np.float32)
                r_arr = np.asarray(right, dtype=np.float32)
                l_arr[:fade_n] *= ramp_in
                r_arr[:fade_n] *= ramp_in
                l_arr[-fade_n:] *= ramp_out
                r_arr[-fade_n:] *= ramp_out
                self._add_stereo(t_start, l_arr, r_arr, gain=gain)
            else:
                self.add_sfx_stereo(t_start, left, right, gain=gain)

    def add_rhythm_beat(
        self,
        t_start: float,
        t_end: float,
        bpm: float = 124.0,
        gain: float = 0.18,
        energy: float = 1.0,
        root_hz: float = 55.0,
        fill_at_end: bool = True,
    ) -> None:
        """
        Procedural driving beat: tight punchy kick, crisp snare/clap, 16th-note
        metallic hi-hats, and offbeat sub-bass pulse locked to BPM.
        energy in [0.0..1.0]: low (~0.4) = pulse kick + soft hats for slow-mo;
        high (~1.0) = full kick + snare + driving 16th hats + end-of-section fill.
        """
        dur = t_end - t_start
        if dur <= 0.05:
            return
        step = 60.0 / bpm / 4.0  # 16th note
        n_steps = int(dur / step)
        rng = np.random.default_rng(int(bpm * 100 + t_start * 1000) & 0xFFFFFFFF)

        # Pre-synthesize crisp one-shots once per call
        # 1) Punchy electronic/engineering kick (150 Hz -> 46 Hz)
        kn = int(self.sr * 0.14)
        kt = np.arange(kn, dtype=np.float32) / self.sr
        k_freq = 46.0 + 108.0 * np.exp(-kt * 44.0)
        k_phase = 2.0 * np.pi * np.cumsum(k_freq) / self.sr
        kick = (
            np.sin(k_phase) * np.exp(-kt * 16.0)
            + 0.25 * np.sin(2.0 * np.pi * 1200.0 * kt) * np.exp(-kt * 140.0)
        ).astype(np.float32)

        # 2) Tight snappy snare
        sn = int(self.sr * 0.11)
        st = np.arange(sn, dtype=np.float32) / self.sr
        sn_noise = rng.standard_normal(sn).astype(np.float32)
        sn_hp = sn_noise - np.convolve(sn_noise, np.ones(6, dtype=np.float32) / 6.0, mode="same")
        snare = (
            0.72 * sn_hp * np.exp(-st * 28.0)
            + 0.45 * np.sin(2.0 * np.pi * (185.0 + 70.0 * np.exp(-st * 55.0)) * st) * np.exp(-st * 30.0)
        ).astype(np.float32)

        # 3) Crisp closed hi-hat
        hn = int(self.sr * 0.045)
        ht = np.arange(hn, dtype=np.float32) / self.sr
        h_raw = rng.standard_normal(hn).astype(np.float32)
        h_hp = h_raw - np.convolve(h_raw, np.ones(4, dtype=np.float32) / 4.0, mode="same")
        hat = (h_hp * np.exp(-ht * 95.0)).astype(np.float32)

        # 4) Tight driving bass pulse
        bn = int(self.sr * min(0.16, step * 1.6))
        bt = np.arange(bn, dtype=np.float32) / self.sr
        bass_wave = (
            0.70 * np.sin(2.0 * np.pi * root_hz * bt)
            + 0.30 * np.tanh(1.8 * np.sin(2.0 * np.pi * root_hz * 2.0 * bt))
        ) * np.exp(-bt * 11.0) * np.minimum(1.0, bt / 0.004)
        bass = bass_wave.astype(np.float32)

        for idx in range(n_steps):
            t = t_start + idx * step
            pos = idx % 16
            is_fill = fill_at_end and energy >= 0.7 and idx >= max(0, n_steps - 4)

            # Kick pattern: four-on-the-floor with syncopated push
            if pos in (0, 4, 8, 12) or (energy >= 0.85 and pos == 14):
                k_amp = 1.0 if pos in (0, 8) else (0.82 if pos in (4, 12) else 0.55)
                self._add_mono(t, kick, pan=0.0, gain=gain * k_amp)

            # Snare on 2 & 4 (steps 4, 12) + pre-transition fill
            if (energy >= 0.55 and pos in (4, 12)) or is_fill:
                s_amp = 0.78 if not is_fill else (0.45 + 0.14 * (idx - (n_steps - 4)))
                self._add_mono(t, snare, pan=0.0, gain=gain * s_amp * min(1.0, energy + 0.15))

            # 16th-note hi-hats with groove accents & subtle stereo swing
            if energy >= 0.35:
                if pos % 2 == 0 or energy >= 0.65:
                    h_vel = 0.36 if pos % 4 == 2 else (0.24 if pos % 2 == 0 else 0.14)
                    pan = -0.18 if (idx % 2 == 0) else 0.18
                    self._add_mono(t, hat, pan=pan, gain=gain * h_vel * energy)

            # Offbeat driving sub-bass pulse
            if energy >= 0.5 and pos in (2, 6, 10, 14):
                self._add_mono(t, bass, pan=0.0, gain=gain * 0.42 * energy)

    def add_zoom_engine_rhythm(
        self,
        t_start: float,
        t_end: float,
        zoom_fn: Callable[[float], float],
        rpm_fn: Callable[[float], float],
        cylinders: int = 4,
        base_hz: float = 56.0,
        gain: float = 0.26,
        mechanical_clicks: bool = True,
    ) -> None:
        """
        Zoom-reactive mechanical/engine rhythm synced directly to camera zoom and RPM!

        As `zoom_fn(t)` increases (e.g. 1.0 wide -> 2.4 close-up inside the machine):
        - Continuous engine roar opens its low-pass filter from muffled (~260 Hz) to
          bright & visceral (~2,200 Hz) while swelling smoothly in presence.
        - Discrete cylinder/gear firing pulses track `rpm_fn(t)` phase accurately,
          delivering tactile sub-thumps + crisp metallic clicks whose intensity and
          brightness surge right as you zoom into the mechanism.
        - Subtle speed-proportional harmonic mechanical whir rises during close-ups.
        """
        dur = t_end - t_start
        if dur <= 0.05:
            return
        n = int(round(dur * self.sr))
        t_grid = t_start + np.arange(n, dtype=np.float64) / self.sr

        # Evaluate zoom & RPM at control rate (every 64 samples) and interpolate
        ctrl = 64
        t_ctrl = t_start + np.arange(0, n, ctrl, dtype=np.float64) / self.sr
        z_ctrl = np.array([float(zoom_fn(float(tc))) for tc in t_ctrl], dtype=np.float64)
        rpm_ctrl = np.array([max(0.0, float(rpm_fn(float(tc)))) for tc in t_ctrl], dtype=np.float64)

        # Normalize zoom into 0.0 (wide, zoom <= 1.05) -> 1.0 (deep close-up, zoom >= 2.2)
        z_norm_ctrl = np.clip((z_ctrl - 1.0) / 1.2, 0.0, 1.0)
        z_norm = np.interp(t_grid, t_ctrl, z_norm_ctrl).astype(np.float32)
        rpm_arr = np.interp(t_grid, t_ctrl, rpm_ctrl).astype(np.float32)

        # Smooth edge fade to avoid clicks at t_start / t_end
        fade_n = min(n // 8, int(0.08 * self.sr))
        edge_env = np.ones(n, dtype=np.float32)
        if fade_n > 1:
            edge_env[:fade_n] = np.linspace(0.0, 1.0, fade_n, dtype=np.float32)
            edge_env[-fade_n:] = np.linspace(1.0, 0.0, fade_n, dtype=np.float32)

        # --- Layer 1: Zoom-reactive continuous engine rumble & roar ---
        # Firing frequency in Hz (cylinders per 2 revs for 4-stroke, clamped for musical rumble)
        fire_hz = np.clip((rpm_arr / 60.0) * (cylinders * 0.5), 4.0, 180.0)
        # Fundamental harmonic buzz follows speed
        rumble_hz = np.clip(base_hz * (0.65 + 0.95 * np.sqrt(rpm_arr / 1200.0)), 32.0, 185.0)
        phase_r = 2.0 * np.pi * np.cumsum(rumble_hz, dtype=np.float64) / self.sr
        rumble = (
            0.60 * np.sin(phase_r)
            + 0.30 * np.sin(2.0 * phase_r + 0.4)
            + 0.16 * np.sin(3.0 * phase_r + 1.1)
        ).astype(np.float32)

        # Textured air/combustion brown noise filtered via sfx.dsp.svf with zoom-linked cutoff!
        rng = np.random.default_rng(int(t_start * 1000 + cylinders * 97) & 0xFFFFFFFF)
        white = rng.standard_normal(n).astype(np.float32)
        # Fast leaky integrator for warm brown noise
        brown = np.empty(n, dtype=np.float32)
        acc = 0.0
        for i in range(n):
            acc = 0.992 * acc + 0.08 * float(white[i])
            brown[i] = acc
        b_peak = float(np.max(np.abs(brown))) or 1.0
        brown /= b_peak

        if sfx_dsp is not None:
            def _roar_fc(s: int) -> float:
                idx_c = min(len(z_norm_ctrl) - 1, s // ctrl)
                return 260.0 + 1950.0 * float(z_norm_ctrl[idx_c])

            roar_filt = np.asarray(
                sfx_dsp.svf(brown.tolist(), _roar_fc, q=0.75, mode="lp", ctrl=ctrl),
                dtype=np.float32,
            )
            rf_peak = float(np.max(np.abs(roar_filt))) or 1.0
            roar_filt /= rf_peak
        else:
            roar_filt = brown

        # Speed activity gate so stopped machine (rpm == 0) stays quiet
        rpm_active = np.clip(rpm_arr / 35.0, 0.0, 1.0)
        # Zoom presence curve: audible quietly in wide shot (0.28), surges strongly on zoom (1.0)
        zoom_presence = 0.28 + 0.72 * (z_norm ** 0.85)
        bed = (0.55 * rumble + 0.55 * roar_filt) * rpm_active * zoom_presence * edge_env

        # --- Layer 2: Mechanical turbo/gear harmonic whir emerging on close-up zoom ---
        whir_hz = np.clip(280.0 + 0.45 * rpm_arr, 180.0, 2200.0)
        whir_phase = 2.0 * np.pi * np.cumsum(whir_hz, dtype=np.float64) / self.sr
        whir = (
            (np.sin(whir_phase) + 0.25 * np.sin(2.01 * whir_phase))
            * (z_norm ** 1.35)
            * rpm_active
            * edge_env
            * 0.14
        ).astype(np.float32)

        self._add_mono(t_start, (bed + whir).astype(np.float32), pan=0.0, gain=gain * 0.58)

        # --- Layer 3: Rhythmic cylinder/gear firing pulses locked to exact RPM phase ---
        # Integrate firing phase across control steps to fire discrete punches cleanly
        dt_ctrl = ctrl / self.sr
        cyl_phase = 0.0
        fire_idx = 0
        last_fire_t = -1.0
        for ci, tc in enumerate(t_ctrl):
            rpm_v = float(rpm_ctrl[ci])
            if rpm_v < 2.0:
                continue
            rate_hz = (rpm_v / 60.0) * (cylinders * 0.5)
            # Cap discrete pulse cadence at 24 Hz so ultra-high RPM blends smoothly into Layer 1
            eff_rate = min(rate_hz, 24.0)
            prev_phase = cyl_phase
            cyl_phase += eff_rate * dt_ctrl
            if int(cyl_phase) > int(prev_phase) and (float(tc) - last_fire_t) >= 0.036:
                last_fire_t = float(tc)
                z_v = float(z_norm_ctrl[ci])
                # Intensity & brightness surge dramatically as camera zooms into machine!
                pulse_intensity = (0.28 + 0.72 * z_v) * min(1.0, gain / 0.24)
                # Pitch tracks speed slightly, alternating subtle stereo width on close-up
                pitch = 0.72 + 0.52 * min(1.0, rpm_v / 1800.0)
                pan = (0.16 if (fire_idx % 2 == 0) else -0.16) * z_v
                self.add_engine_bang(float(tc), intensity=pulse_intensity, pitch=pitch, pan=pan)
                if mechanical_clicks and z_v > 0.25 and sfx_synth is not None:
                    clk_freq = 1400.0 + 900.0 * z_v + 180.0 * (fire_idx % 3)
                    self.add_sfx(
                        float(tc),
                        sfx_synth.click(freq=clk_freq, dur=0.025),
                        gain=gain * 0.24 * z_v,
                        pan=-pan,
                    )
                fire_idx += 1

    def add_engine_bang(
        self,
        t: float,
        intensity: float = 0.7,
        pitch: float = 1.0,
        pan: float = 0.0,
    ) -> None:
        """Crisp mechanical combustion pop + punchy sub-thump synced to cylinder firing."""
        dur = 0.075
        n = int(self.sr * dur)
        tt = np.arange(n, dtype=np.float32) / self.sr

        # Low mechanical thump (pitch drops 150 Hz -> 52 Hz)
        freq = (52.0 + 98.0 * np.exp(-tt * 48.0)) * pitch
        phase = 2.0 * np.pi * np.cumsum(freq) / self.sr
        thump = np.sin(phase) * np.exp(-tt * 34.0)

        # Crisp valve/ignition transient click
        rng = np.random.default_rng(int(t * 10000) & 0xFFFFFFFF)
        noise = rng.standard_normal(n).astype(np.float32) * np.exp(-tt * 140.0)
        click = np.sin(2.0 * np.pi * 620.0 * pitch * tt) * np.exp(-tt * 90.0)

        sig = 0.75 * thump + 0.35 * noise + 0.25 * click
        self._add_mono(t, sig, pan=pan, gain=intensity * 0.45)

    def add_pitch_sweep(
        self,
        t0: float,
        t1: float,
        f_start: float,
        f_end: float,
        gain: float = 0.22,
    ) -> None:
        """Retro synth frequency sweep for slow-mo drop or throttle-up."""
        dur = max(0.02, t1 - t0)
        n = int(self.sr * dur)
        tt = np.linspace(0.0, 1.0, n, dtype=np.float32)
        freqs = f_start * ((f_end / max(1.0, f_start)) ** tt)
        phase = 2.0 * np.pi * np.cumsum(freqs) / self.sr
        wave_sq = np.sign(np.sin(phase)) * 0.5 + np.sin(phase * 0.5) * 0.5
        env = np.maximum(0.0, np.sin(np.pi * tt)) ** 0.5
        self._add_mono(t0, (wave_sq * env).astype(np.float32), gain=gain)

    def add_ui_blip(self, t: float, freq: float = 980.0, dur: float = 0.035, gain: float = 0.14) -> None:
        """Short retro UI tick for callouts and phase tabs."""
        n = int(self.sr * dur)
        tt = np.arange(n, dtype=np.float32) / self.sr
        sig = np.sign(np.sin(2.0 * np.pi * freq * tt)) * np.exp(-tt * 65.0)
        self._add_mono(t, sig.astype(np.float32), gain=gain)

    def add_chiptune_groove(
        self,
        t_start: float,
        t_end: float,
        bpm: float = 128.0,
        notes_hz: Sequence[float] = (220.0, 261.63, 329.63, 392.0, 440.0, 392.0, 329.63, 261.63),
        gain: float = 0.15,
    ) -> None:
        """Add a pulsing 16th-note chiptune arpeggio + warm triangle bassline."""
        step = 60.0 / bpm / 4.0  # 16th note
        t = t_start
        idx = 0
        while t < t_end - 0.01:
            f = notes_hz[idx % len(notes_hz)]
            note_dur = min(step * 0.78, t_end - t)
            n = int(self.sr * note_dur)
            if n > 8:
                tt = np.arange(n, dtype=np.float32) / self.sr
                # 25% duty pulse wave for authentic retro shimmer
                ph = (f * tt) % 1.0
                pulse = np.where(ph < 0.25, 1.0, -1.0).astype(np.float32)
                env = np.exp(-tt * 14.0) * np.minimum(1.0, tt / 0.004)
                pan = -0.25 if (idx % 2 == 0) else 0.25
                self._add_mono(t, pulse * env, pan=pan, gain=gain * 0.55)

                # Triangle bass every 4 steps
                if idx % 4 == 0:
                    bf = f * 0.25
                    b_dur = min(step * 3.5, t_end - t)
                    bn = int(self.sr * b_dur)
                    btt = np.arange(bn, dtype=np.float32) / self.sr
                    tri = (2.0 * np.abs(2.0 * ((bf * btt) % 1.0) - 1.0) - 1.0).astype(np.float32)
                    benv = np.exp(-btt * 4.5)
                    self._add_mono(t, tri * benv, pan=0.0, gain=gain * 0.85)
            t += step
            idx += 1

    def add_wind_whoosh(
        self,
        t0: float,
        t1: float,
        gain: float = 0.09,
    ) -> None:
        """Soft filtered breeze noise for air-cooling fin sequence."""
        dur = max(0.1, t1 - t0)
        n = int(self.sr * dur)
        rng = np.random.default_rng(7711)
        noise = rng.standard_normal(n).astype(np.float32)
        # Simple 2-pass moving-average lowpass for silky wind texture
        k = 28
        kernel = np.ones(k, dtype=np.float32) / k
        smooth = np.convolve(noise, kernel, mode="same")
        smooth = np.convolve(smooth, kernel, mode="same")
        # Gentle swell envelope
        tt = np.linspace(0.0, 1.0, n, dtype=np.float32)
        env = np.minimum(1.0, tt / 0.15) * np.minimum(1.0, (1.0 - tt) / 0.15)
        mod = 0.78 + 0.22 * np.sin(2.0 * np.pi * 1.4 * tt * dur)
        sig = (smooth / max(1e-5, float(np.max(np.abs(smooth))))) * env * mod
        self._add_mono(t0, sig.astype(np.float32), pan=0.0, gain=gain)

    def mix_voiceover(
        self,
        vo_path: str,
        vo_gain: float = 0.96,
        duck_db: float = -7.5,
        bed_scale: float = 0.72,
    ) -> None:
        """
        Mix a voiceover file cleanly on top of the synthesized SFX/music bed,
        automatically ducking the bed whenever speech is present so every word
        stays crystal clear.
        """
        vo = load_audio_file_mono(vo_path, target_sr=self.sr)
        if len(vo) < self.n_samples:
            vo = np.pad(vo, (0, self.n_samples - len(vo)))
        else:
            vo = vo[: self.n_samples]

        # Normalize voiceover peak to ~0.88
        vo_peak = float(np.max(np.abs(vo)))
        if vo_peak > 1e-4:
            vo = vo * (0.88 / vo_peak)

        # Smooth speech envelope (~120 ms window) for natural auto-ducking
        win = max(1, int(self.sr * 0.12))
        env = np.convolve(np.abs(vo), np.ones(win, dtype=np.float32) / win, mode="same")
        speech_mask = np.clip((env - 0.015) / 0.06, 0.0, 1.0)
        duck_linear = 10.0 ** (duck_db / 20.0)
        bed_gain = bed_scale * (1.0 - speech_mask * (1.0 - duck_linear))

        self.buf[:, 0] = self.buf[:, 0] * bed_gain + vo * vo_gain
        self.buf[:, 1] = self.buf[:, 1] * bed_gain + vo * vo_gain

    def measure_lufs(self, buf: Optional[np.ndarray] = None) -> float:
        """Compute ITU-R BS.1770-4 integrated loudness (LUFS) for 48 kHz stereo audio."""
        arr = self.buf if buf is None else buf
        if arr.size == 0 or self.sr != 48000:
            return float("-inf")
        try:
            from scipy.signal import lfilter

            b_shelf = np.array([1.53512485958697, -2.69169618940638, 1.19839281085285], dtype=np.float64)
            a_shelf = np.array([1.0, -1.69065929318241, 0.73248077421585], dtype=np.float64)
            b_hp = np.array([1.0, -2.0, 1.0], dtype=np.float64)
            a_hp = np.array([1.0, -1.99004745483398, 0.99007225036621], dtype=np.float64)

            kl = lfilter(b_hp, a_hp, lfilter(b_shelf, a_shelf, arr[:, 0].astype(np.float64)))
            kr = lfilter(b_hp, a_hp, lfilter(b_shelf, a_shelf, arr[:, 1].astype(np.float64)))
            power_sum = kl * kl + kr * kr
            cs = np.concatenate(([0.0], np.cumsum(power_sum)))
            block, hop = int(0.4 * self.sr), int(0.1 * self.sr)
            if len(kl) < block:
                mean_p = float(np.mean(power_sum))
                return -0.691 + 10.0 * math.log10(mean_p) if mean_p > 1e-12 else float("-inf")
            starts = np.arange(0, len(kl) - block + 1, hop)
            z = (cs[starts + block] - cs[starts]) / block
            lufs_vals = np.where(z > 0.0, -0.691 + 10.0 * np.log10(np.maximum(z, 1e-15)), -999.0)
            above_abs = z[lufs_vals > -70.0]
            if above_abs.size == 0:
                return float("-inf")
            rel_thresh = -0.691 + 10.0 * math.log10(float(np.mean(above_abs))) - 10.0
            gated = above_abs[(-0.691 + 10.0 * np.log10(above_abs)) > rel_thresh]
            if gated.size == 0:
                return float("-inf")
            return -0.691 + 10.0 * math.log10(float(np.mean(gated)))
        except ImportError:
            if sfx_loudness is not None:
                return float(sfx_loudness.integrated_lufs(arr[:, 0].tolist(), arr[:, 1].tolist(), sr=self.sr))
            return float("-inf")

    def master_lufs(
        self,
        target_lufs: float = -14.0,
        ceiling_db: float = -1.8,
        fade_out: float = 0.20,
    ) -> dict:
        """
        Broadcast-grade soft-clip mastering targeting BS.1770 LUFS (-14 LUFS default)
        while respecting peak ceiling (<= -1.8 dBFS so AAC encoding stays under -1 dBTP).
        """
        audio = self.buf.astype(np.float64, copy=True)
        peak = float(np.max(np.abs(audio)))
        if peak < 1e-6:
            return {"lufs": float("-inf"), "peak_db": float("-inf"), "drive": 1.0}

        fade_n = min(len(audio) // 4, int(round(fade_out * self.sr)))
        if fade_n > 1:
            audio[-fade_n:, :] *= np.linspace(1.0, 0.0, fade_n, dtype=np.float64)[:, None]

        ceiling = 10.0 ** (ceiling_db / 20.0)
        best = None
        for drive in (1.05, 1.25, 1.5, 1.8, 2.2, 2.6, 3.2):
            norm_d = math.tanh(drive)
            shaped = np.tanh(drive * audio / peak) / norm_d
            cur_lufs = self.measure_lufs(shaped)
            if not math.isfinite(cur_lufs):
                continue
            needed_gain = 10.0 ** ((target_lufs - cur_lufs) / 20.0)
            cur_peak = float(np.max(np.abs(shaped))) or 1.0
            fit_gain = min(needed_gain, ceiling / cur_peak)
            ratio = fit_gain / max(1e-9, needed_gain)
            if best is None or ratio > best[0]:
                best = (ratio, drive, shaped, fit_gain, cur_peak)
            if needed_gain * cur_peak <= ceiling:
                break

        if best is not None:
            _, drive, shaped, fit_gain, cur_peak = best
            out = shaped * fit_gain
            self.buf = out.astype(np.float32)
            final_lufs = self.measure_lufs(self.buf)
            final_peak_db = 20.0 * math.log10(max(1e-9, fit_gain * cur_peak))
            return {"lufs": final_lufs, "peak_db": final_peak_db, "drive": drive}
        return {"lufs": self.measure_lufs(self.buf), "peak_db": 20.0 * math.log10(peak), "drive": 1.0}

    def export_wav(self, path: str, target_lufs: Optional[float] = None) -> None:
        """Apply optional BS.1770 LUFS mastering (or gentle soft-limiter) and write 16-bit stereo WAV."""
        if target_lufs is not None:
            self.master_lufs(target_lufs=target_lufs)
            audio = self.buf
        else:
            peak = float(np.max(np.abs(self.buf)))
            audio = self.buf.copy()
            if peak > 0.92:
                audio = np.tanh(audio / peak * 1.15) * 0.92
        pcm = np.clip(audio * 32767.0, -32768, 32767).astype(np.int16)
        with wave.open(path, "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(self.sr)
            wf.writeframes(pcm.tobytes())

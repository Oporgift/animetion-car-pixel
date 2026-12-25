#!/usr/bin/env python3
"""Procedural PS2 console SFX synthesizer and ffmpeg voiceover mixer (stdlib only + ffmpeg)."""
import json
import math
import random
import struct
import subprocess
import sys
import wave
from pathlib import Path

SR = 44100


def clamp(x, a=-1.0, b=1.0):
    return a if x < a else (b if x > b else x)


def env_ad(t, dur, a=0.006, d_pow=1.8):
    if t < 0 or t >= dur:
        return 0.0
    if t < a:
        return t / max(a, 1e-6)
    u = (t - a) / max(dur - a, 1e-6)
    return max(0.0, (1.0 - u) ** d_pow)


def synth_note(freq, dur, wave_type='sine', vol=0.5, a=0.008, d_pow=2.0, slide=0.0):
    n = int(dur * SR)
    out = [0.0] * n
    ph = 0.0
    for i in range(n):
        t = i / SR
        f = freq * (1.0 + slide * (t / max(dur, 1e-6)))
        ph += 2.0 * math.pi * max(20.0, f) / SR
        if wave_type == 'sine':
            s = math.sin(ph)
        elif wave_type == 'tri':
            s = (2.0 / math.pi) * math.asin(math.sin(ph))
        elif wave_type == 'sq':
            s = 0.65 * (1.0 if math.sin(ph) >= 0 else -1.0) + 0.35 * math.sin(ph)
        elif wave_type == 'saw':
            s = 2.0 * ((ph / (2.0 * math.pi)) % 1.0) - 1.0
        elif wave_type == 'warm':
            s = 0.6 * math.sin(ph) + 0.28 * math.sin(2 * ph) + 0.12 * math.sin(3 * ph)
        else:
            s = math.sin(ph)
        out[i] = s * env_ad(t, dur, a, d_pow) * vol
    return out


def mix_into(buf, start_sec, samples, gain=1.0):
    idx = int(start_sec * SR)
    n = len(buf)
    for i, s in enumerate(samples):
        j = idx + i
        if 0 <= j < n:
            buf[j] += s * gain


def make_sfx(kind):
    rng = random.Random(2001)
    if kind == 'chime':
        # Clean PS2 menu / HUD notification blip
        b = [0.0] * int(0.45 * SR)
        mix_into(b, 0.0, synth_note(659.25, 0.14, 'warm', 0.42, 0.004, 2.4))
        mix_into(b, 0.06, synth_note(987.77, 0.34, 'warm', 0.48, 0.005, 2.2))
        return b
    if kind == 'press':
        # PlayStation X confirm chime (crystalline two-tone)
        b = [0.0] * int(0.35 * SR)
        mix_into(b, 0.0, synth_note(523.25, 0.12, 'tri', 0.45, 0.003, 2.5))
        mix_into(b, 0.045, synth_note(1046.5, 0.28, 'warm', 0.55, 0.004, 2.2))
        return b
    if kind == 'whoosh':
        # Soft filtered air sweep for scene cuts
        dur = 0.38
        n = int(dur * SR)
        b = [0.0] * n
        lp = 0.0
        for i in range(n):
            t = i / SR
            u = t / dur
            env = math.sin(math.pi * u) ** 1.4
            alpha = 0.04 + 0.22 * math.sin(math.pi * u)
            lp = lp + alpha * ((rng.random() * 2 - 1) - lp)
            b[i] = lp * env * 0.42
        return b
    if kind == 'negative':
        # Low solemn game drop (poor environment / 0% knowledge)
        b = [0.0] * int(0.65 * SR)
        mix_into(b, 0.0, synth_note(220.0, 0.24, 'warm', 0.45, 0.01, 1.8, slide=-0.12))
        mix_into(b, 0.18, synth_note(155.56, 0.45, 'warm', 0.50, 0.01, 1.9, slide=-0.14))
        return b
    if kind == 'tick':
        # Crisp countdown clock tick
        b = [0.0] * int(0.12 * SR)
        mix_into(b, 0.0, synth_note(1400.0, 0.05, 'tri', 0.35, 0.001, 4.0, slide=-0.3))
        return b
    if kind == 'download':
        # Ascending digital chimes + ready ding
        b = [0.0] * int(0.95 * SR)
        notes = [440, 554.37, 659.25, 880, 1108.73]
        for k, f in enumerate(notes):
            mix_into(b, k * 0.09, synth_note(f, 0.22 if k < 4 else 0.48, 'warm', 0.36 + k * 0.03, 0.004, 2.3))
        return b
    if kind == 'stamp':
        # Heavy punch + bright sparkle (FREE 100%!)
        b = [0.0] * int(0.75 * SR)
        mix_into(b, 0.0, synth_note(140.0, 0.25, 'sine', 0.72, 0.002, 2.8, slide=-0.62))
        mix_into(b, 0.01, synth_note(523.25, 0.45, 'warm', 0.38, 0.004, 2.0))
        mix_into(b, 0.05, synth_note(659.25, 0.48, 'warm', 0.38, 0.004, 2.0))
        mix_into(b, 0.09, synth_note(783.99, 0.55, 'warm', 0.42, 0.004, 2.0))
        mix_into(b, 0.13, synth_note(1046.5, 0.60, 'warm', 0.46, 0.004, 2.0))
        return b
    if kind == 'star':
        # Star pop ping
        b = [0.0] * int(0.32 * SR)
        mix_into(b, 0.0, synth_note(880.0, 0.10, 'tri', 0.32, 0.002, 2.8))
        mix_into(b, 0.04, synth_note(1318.5, 0.26, 'warm', 0.38, 0.003, 2.4))
        return b
    if kind == 'powerup':
        # Energetic level-up chord sweep
        b = [0.0] * int(0.85 * SR)
        for k, f in enumerate([392.0, 493.88, 587.33, 783.99, 987.77]):
            mix_into(b, k * 0.075, synth_note(f, 0.38, 'warm', 0.34, 0.005, 2.1))
        return b
    if kind == 'mission_passed':
        # Classic warm nostalgic PS2 Mission Passed synth-brass chord progression
        b = [0.0] * int(2.6 * SR)
        # Warm Cmaj9 -> Fmaj7 -> G6 -> Cmaj9 cadence
        chords = [
            (0.00, 0.42, [261.63, 329.63, 392.00, 493.88]),
            (0.34, 0.42, [293.66, 369.99, 440.00, 587.33]),
            (0.68, 1.80, [261.63, 392.00, 523.25, 659.25, 783.99]),
        ]
        for t0, dur, freqs in chords:
            for f in freqs:
                mix_into(b, t0, synth_note(f, dur, 'warm', 0.22, 0.025, 1.6))
                mix_into(b, t0, synth_note(f * 0.5, dur, 'sine', 0.16, 0.03, 1.7))
        mix_into(b, 0.68, synth_note(130.81, 0.55, 'sine', 0.45, 0.005, 2.4, slide=-0.1))
        return b
    if kind == 'gasp_alert':
        # Classic stealth "!" alert sting + comical pitch drop
        b = [0.0] * int(0.85 * SR)
        mix_into(b, 0.00, synth_note(1174.66, 0.14, 'sq', 0.36, 0.002, 2.5))
        mix_into(b, 0.02, synth_note(1760.00, 0.22, 'sq', 0.32, 0.002, 2.8))
        mix_into(b, 0.14, synth_note(520.0, 0.48, 'saw', 0.26, 0.008, 1.8, slide=-0.72))
        return b
    if kind == 'cta_chime':
        # Bright clean finale chord
        b = [0.0] * int(1.4 * SR)
        for k, f in enumerate([523.25, 659.25, 783.99, 1046.50]):
            mix_into(b, k * 0.055, synth_note(f, 1.1, 'warm', 0.24, 0.01, 2.0))
        return b
    return []


def render_sfx_track(events, duration, out_wav):
    total = int(math.ceil(duration * SR))
    buf = [0.0] * total
    cache = {}
    for ev in events:
        k = ev['sfx']
        if k not in cache:
            cache[k] = make_sfx(k)
        mix_into(buf, float(ev['t']), cache[k], float(ev.get('vol', 0.5)))

    # Soft limiter so SFX never clips
    data = bytearray()
    for s in buf:
        y = math.tanh(s * 0.9)
        data += struct.pack('<h', int(clamp(y) * 32767))

    out_wav = Path(out_wav)
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_wav), 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(data)


def mix_audio(voice_path, sfx_wav, duration, out_m4a):
    """Mixes voiceover (crystal clear) + SFX track (tastefully tucked under voice)."""
    cmd = [
        'ffmpeg', '-y', '-v', 'error',
        '-i', str(voice_path),
        '-i', str(sfx_wav),
        '-filter_complex',
        f'[0:a]aresample={SR},apad=whole_dur={duration:.3f},volume=1.05[v];'
        f'[1:a]aresample={SR},volume=0.38[s];'
        f'[v][s]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,alimiter=limit=0.95[out]',
        '-map', '[out]',
        '-c:a', 'aac', '-b:a', '192k',
        '-t', f'{duration:.3f}',
        str(out_m4a),
    ]
    subprocess.run(cmd, check=True)


if __name__ == '__main__':
    if len(sys.argv) < 5:
        sys.exit('usage: sfx.py <events.json> <voice.mp3> <duration> <out.m4a>')
    events = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    voice = Path(sys.argv[2])
    dur = float(sys.argv[3])
    out = Path(sys.argv[4])
    tmp_wav = out.with_suffix('.sfx.wav')
    render_sfx_track(events, dur, tmp_wav)
    mix_audio(voice, tmp_wav, dur, out)
    print(f'mixed audio -> {out}')

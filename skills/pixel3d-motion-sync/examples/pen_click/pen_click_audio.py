"""Sound for the click-pen clip, timed from the same click list as the picture. python pen_click_audio.py clicks.json out.wav"""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT))
from pixel_engine.audio import AudioTrack
from pixel_engine.machine_audio import _hit, _noise, _smooth, add_drum_groove, add_zoom_hit
CL = json.load(open(sys.argv[1])); A = 1.12; au = AudioTrack(40.0); sr = au.sr; T = lambda v: v / A

def clack(v, g, bright=1.0, seed=1):
    """Pen click: hard plastic tick, small metal ring, short body."""
    n = int(.09 * sr); t = np.arange(n) / sr; x = _noise(n, seed)
    s = (x - _smooth(x, 7)) * np.exp(-t * 420) * .8 * bright + np.sin(2*np.pi*2650*t) * np.exp(-t * 95) * .28 + np.sin(2*np.pi*(310 + 260*np.exp(-t*90))*t) * np.exp(-t * 60) * .7
    au._add_mono(T(v), s.astype(np.float32), gain=g)

def twang(v, g, up=True):
    n = int(.42 * sr); t = np.arange(n) / sr; f = 210 * (1 + (.55 if up else -.25) * np.minimum(1, t / .14)) * (1 + .03 * np.sin(2*np.pi*26*t))
    ph = 2*np.pi*np.cumsum(f) / sr; au._add_mono(T(v), ((np.sin(ph) + .5*np.sin(2.76*ph) + .25*np.sin(5.4*ph)) * np.exp(-t * 9)).astype(np.float32), gain=g)

def squeeze(v0, v1, g):
    """Spring being pressed: soft ratchet ticks that get closer and higher."""
    for i, u in enumerate(np.linspace(0, 1, 13) ** .8): au._add_mono(T(v0 + (v1 - v0) * u), _hit(sr, "tick", .4 + .5*u, 30 + i % 3), gain=g * (.4 + .6*u))

for i, c in enumerate(CL):
    slow = c["q"] - c["a"] > 2; g = .8 if slow else .62
    clack(c["d"], g * .7, .7, 3); clack(c["q"], g, 1, 4)
    if slow:
        squeeze(c["a"], c["b"], .22); twang(c["q"] - (.35 if i == 5 else .2), .2)
        au._add_mono(T(c["d"]), _hit(sr, "metal", .8, 8), gain=.4); au._add_mono(T(c["r"]), _hit(sr, "metal", .5, 9), gain=.3); au._add_mono(T(c["q"]), _hit(sr, "heavy", .7, 10), gain=.5)
squeeze(12.6, 14.0, .16); squeeze(15.8, 17.1, .12)
au.add_tapestop(T(5.3), .9, gain=.16); add_zoom_hit(au, T(5.4), T(7.0), .32); add_zoom_hit(au, T(11.0), T(12.35), .22)
for v in (6.9, 11.1, 14.55, 19.39): au.add_ui_blip(T(v), 880)
for v in (23.35, 28.75, 32.6): au.add_whoosh(T(v), .6, gain=.18)
for v in (23.6, 24.25): au.add_pop(T(v), 300, 180, gain=.2)
for j in range(6): au.add_pop(T(29.5 + .18*j), 480 + 70*j, gain=.14)
au.add_riser_impact(T(37.38 + .11), .7, .1, .25)
arp = (220, 261.63, 329.63, 392, 440, 392, 329.63, 261.63)
for a, b, g in ((0, 5.3, .10), (7, 23.2, .055), (23.3, 32.6, .09), (32.64, 36.6, .11), (38.0, 43.6, .09)):
    au.add_chiptune_groove(T(a), T(b), 120, arp, g); add_drum_groove(au, T(a), T(b), 120, lambda t, g=g: g * 8, .2)
# ball rolling on paper, louder where the pen moves faster
n = int(T(4.6) * sr); x = _noise(n, 5); x = _smooth(x, 6) - _smooth(x, 60); t = np.arange(n) / n
au._add_mono(T(38.38), (x * (.35 + .65*np.abs(np.sin(26*2*np.pi*t*.985))) * np.minimum(1, 40*np.minimum(t, 1-t))).astype(np.float32), gain=.13)
bed = au.buf.copy(); au.mix_voiceover(str(ROOT / "output/ปากกาลูกลื่น_vo_x112.wav"), duck_db=-6.0, bed_scale=1.5)
vo = AudioTrack(40.0); vo.mix_voiceover(str(ROOT / "output/ปากกาลูกลื่น_vo_x112.wav")); v = vo.buf[:, 0]; b = au.buf[:, 0] - v
def band(x): F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1/sr); F[(f < 300) | (f > 4000)] = 0; return np.fft.irfft(F, len(x))
k = sr // 10; e = lambda x: np.sqrt((band(x)[:len(x)//k*k].reshape(-1, k) ** 2).mean(1)) + 1e-6
ev, eb = e(v), e(b); m = ev > .03; r = 20*np.log10(ev[m] / eb[m]); print("voice over bed dB: median %.1f, 10th pct %.1f" % (np.median(r), np.percentile(r, 10)))
q = int(.4 * sr); au.buf[-q:] *= np.linspace(1, 0, q)[:, None]; au.export_wav(sys.argv[2], target_lufs=-14.0)

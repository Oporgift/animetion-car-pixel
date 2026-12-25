#!/usr/bin/env python3
"""Mix SFX onto a finished video at given times, ducking nothing and leaving the picture untouched.

Usage:
  mix_sfx.py INPUT.mp4 CUES.json OUTPUT.mp4 [--library DIR] [--sfx-gain 0.5]

CUES.json: [{"t": 1.60, "sfx": "pop"}, {"t": 7.32, "sfx": "whoosh", "gain": 0.6}, ...]
  t     seconds from the start of INPUT
  sfx   a name from the library (pop, click, ding, cash, boom, fail, tick, whoosh, swish, riser)
        or a path to any audio file
  gain  optional per-cue volume (multiplies --sfx-gain)
"""
import argparse, json, os, subprocess, sys

ap = argparse.ArgumentParser()
ap.add_argument("input"); ap.add_argument("cues"); ap.add_argument("output")
ap.add_argument("--library", default=os.path.expanduser("~/.claude/skills/sound-effects/library"))
ap.add_argument("--sfx-gain", type=float, default=0.5)
a = ap.parse_args()

cues = json.load(open(a.cues))
if not cues:
    sys.exit("no cues")
cmd = ["ffmpeg", "-v", "error", "-y", "-i", a.input]
parts = []
for i, c in enumerate(cues, start=1):
    p = c["sfx"] if os.path.sep in c["sfx"] else os.path.join(a.library, c["sfx"] + ".wav")
    if not os.path.exists(p):
        sys.exit(f"missing sfx: {p} (run make_sfx.sh first)")
    cmd += ["-i", p]
    ms = max(0, int(round(c["t"] * 1000)))
    g = a.sfx_gain * c.get("gain", 1.0)
    parts.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,volume={g:.3f},adelay={ms}|{ms}[s{i}]")
labels = "".join(f"[s{i}]" for i in range(1, len(cues) + 1))
fg = ";".join(parts) + (f";[0:a]aresample=48000,aformat=channel_layouts=stereo[v];[v]{labels}"
                        f"amix=inputs={len(cues)+1}:duration=first:normalize=0,alimiter=limit=0.95[a]")
cmd += ["-filter_complex", fg, "-map", "0:v", "-map", "[a]", "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.output]
subprocess.run(cmd, check=True)
print("wrote", a.output)

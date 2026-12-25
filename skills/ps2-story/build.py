#!/usr/bin/env python3
"""/ps2-story builder: renders a multi-scene PS2 voiceover reel (1080x1920, 30 fps) with procedural SFX and contact sheet.

Usage:
    python3 skills/ps2-story/build.py <project_dir> --stills 2,12,17,25,35,46,56,62,69
    python3 skills/ps2-story/build.py <project_dir> [--fps 30] [--out output.mp4]
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parents[1] / 'kit'
sys.path.insert(0, str(KIT))
import anim  # noqa: E402
import sfx as sfx_mod  # noqa: E402


def main():
    p = argparse.ArgumentParser()
    p.add_argument('project_dir', help='Folder containing index.html and project.json')
    p.add_argument('--stills', help='Comma-separated timestamps for quick preview PNGs')
    p.add_argument('--fps', type=int, default=30)
    p.add_argument('--out', help='Output mp4 path (defaults to <project_dir>/<name>.mp4)')
    args = p.parse_args()

    proj = Path(args.project_dir).resolve()
    cfg = json.loads((proj / 'project.json').read_text(encoding='utf-8'))
    name = cfg.get('name', proj.name)
    dur = float(cfg['duration'])

    if args.stills:
        snaps_dir = proj / 'snaps'
        subprocess.run(['node', str(HERE / 'render.mjs'), 'stills', str(proj), args.stills, str(snaps_dir)], check=True)
        # Also stitch a preview contact sheet of the stills with Instagram safe area marked
        shots = sorted(snaps_dir.glob('t_*.png'))
        if shots:
            cols = min(len(shots), 5)
            rows = (len(shots) + cols - 1) // cols
            tw, th = 270, 480
            k = tw / 1080
            draw = f'drawbox=x={100*k:.0f}:y={220*k:.0f}:w={880*k:.0f}:h={1280*k:.0f}:color=red@0.8:t=2'
            inp = []
            for s in shots:
                inp += ['-i', str(s)]
            fc = ''.join(f'[{i}:v]scale={tw}:{th},{draw}[v{i}];' for i in range(len(shots)))
            fc += ''.join(f'[v{i}]' for i in range(len(shots)))
            fc += f'xstack=inputs={len(shots)}:layout=' + '|'.join(
                f'{(i % cols) * tw}_{(i // cols) * th}' for i in range(len(shots))
            ) + ':fill=black'
            sheet_out = proj / 'snaps_sheet.jpg'
            subprocess.run(['ffmpeg', '-y', '-v', 'error', *inp, '-filter_complex', fc, '-frames:v', '1', str(sheet_out)], check=True)
            print(f'preview sheet -> {sheet_out}')
        return

    out_mp4 = Path(args.out).resolve() if args.out else (proj / f'{name}.mp4')
    work = proj / '.work'
    work.mkdir(exist_ok=True)
    raw_mp4 = work / f'{name}.silent.mp4'

    # 1. Render silent video frames via Playwright -> ffmpeg
    subprocess.run(['node', str(HERE / 'render.mjs'), 'video', str(proj), str(raw_mp4), str(args.fps), '0', str(dur)], check=True)

    # 2. Mix voiceover + procedural SFX (if voice provided)
    voice_rel = cfg.get('voice')
    if voice_rel:
        voice_path = (proj / voice_rel).resolve()
        events = cfg.get('sfx', [])
        sfx_wav = work / f'{name}.sfx.wav'
        mixed_m4a = work / f'{name}.audio.m4a'
        sfx_mod.render_sfx_track(events, dur, sfx_wav)
        sfx_mod.mix_audio(voice_path, sfx_wav, dur, mixed_m4a)
        subprocess.run([
            'ffmpeg', '-y', '-v', 'error',
            '-i', str(raw_mp4), '-i', str(mixed_m4a),
            '-c:v', 'copy', '-c:a', 'copy',
            '-shortest', '-movflags', '+faststart',
            str(out_mp4),
        ], check=True)
    else:
        raw_mp4.replace(out_mp4)

    # 3. Contact sheet across full reel (9 frames)
    sheet_path = out_mp4.with_suffix('.sheet.jpg')
    anim.sheet(out_mp4, sheet_path, n=9)
    print(f'done:  {out_mp4}')
    print(f'sheet: {sheet_path}')


if __name__ == '__main__':
    main()

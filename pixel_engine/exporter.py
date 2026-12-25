"""Zero-temp-frame FFmpeg pipe exporter with exact nearest-neighbor pixel upscaling."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path
from typing import Optional

from .canvas import PixelCanvas

FINAL_EXPORT_DIR = Path(
    os.environ.get(
        "FINAL_EXPORT_DIR",
        str(Path(__file__).resolve().parent.parent / "output" / "final"),
    )
)


class VideoExporter:
    """Streams raw logical RGB frames into FFmpeg and upscales with -sws_flags neighbor."""

    def __init__(
        self,
        output_path: str,
        width: int = 270,
        height: int = 480,
        scale: int = 4,
        fps: int = 30,
        audio_path: Optional[str] = None,
        crf: int = 16,
        final_copy_name: Optional[str] = None,
        final_dir: Optional[Path] = FINAL_EXPORT_DIR,
    ):
        self.output_path = output_path
        self.width = width
        self.height = height
        self.scale = scale
        self.fps = fps
        self.audio_path = audio_path
        self.crf = crf
        self.final_copy_name = final_copy_name
        self.final_dir = final_dir
        self._proc: Optional[subprocess.Popen] = None
        self.frames_written = 0

    def __enter__(self) -> "VideoExporter":
        out_w = self.width * self.scale
        out_h = self.height * self.scale
        cmd = [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-f",
            "rawvideo",
            "-vcodec",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            f"{self.width}x{self.height}",
            "-r",
            str(self.fps),
            "-i",
            "-",
        ]
        if self.audio_path:
            cmd += ["-i", self.audio_path]

        cmd += [
            "-vf",
            f"scale={out_w}:{out_h}:flags=neighbor",
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            str(self.crf),
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
        ]
        if self.audio_path:
            cmd += ["-c:a", "aac", "-b:a", "192k", "-shortest"]

        cmd.append(self.output_path)
        self._proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        return self

    def write(self, canvas: PixelCanvas) -> None:
        if self._proc is None or self._proc.stdin is None:
            raise RuntimeError("VideoExporter must be used inside a 'with' block.")
        self._proc.stdin.write(canvas.to_rgb_bytes())
        self.frames_written += 1

    def __exit__(self, exc_type, exc, tb) -> None:
        if self._proc is None:
            return
        if self._proc.stdin:
            self._proc.stdin.close()
        stderr = self._proc.stderr.read().decode("utf-8", errors="replace") if self._proc.stderr else ""
        ret = self._proc.wait()
        if exc_type is None and ret != 0:
            raise RuntimeError(f"FFmpeg failed (code {ret}): {stderr}")
        if exc_type is None and self.final_copy_name and self.final_dir is not None:
            self.final_dir.mkdir(parents=True, exist_ok=True)
            dst = self.final_dir / self.final_copy_name
            shutil.copy2(self.output_path, dst)

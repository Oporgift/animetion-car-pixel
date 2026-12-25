#!/usr/bin/env bash
set -euo pipefail

# Usage: ./render_frames.sh [frames_dir] [output_mp4] [optional_audio]
FRAMES_DIR="${1:-frames}"
OUTPUT_MP4="${2:-output_pixel3d.mp4}"
AUDIO_FILE="${3:-}"
FPS=30

if [ ! -d "$FRAMES_DIR" ]; then
  echo "Error: frames directory '$FRAMES_DIR' not found."
  exit 1
fi

if [ -n "$AUDIO_FILE" ] && [ -f "$AUDIO_FILE" ]; then
  ffmpeg -y -framerate "$FPS" -i "${FRAMES_DIR}/frame_%04d.png" -i "$AUDIO_FILE" \
    -vf "scale=1080:1920:flags=neighbor" \
    -c:v libx264 -pix_fmt yuv420p -crf 18 \
    -c:a aac -b:a 192k -shortest "$OUTPUT_MP4"
else
  ffmpeg -y -framerate "$FPS" -i "${FRAMES_DIR}/frame_%04d.png" \
    -vf "scale=1080:1920:flags=neighbor" \
    -c:v libx264 -pix_fmt yuv420p -crf 18 \
    "$OUTPUT_MP4"
fi

echo "Done! Exported $OUTPUT_MP4 (1080x1920 @ ${FPS}fps, nearest-neighbor)."

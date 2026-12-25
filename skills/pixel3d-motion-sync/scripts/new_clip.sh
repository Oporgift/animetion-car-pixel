#!/usr/bin/env bash
# Start a new clip from the approved pen example: scripts/new_clip.sh <name_in_english>
set -euo pipefail
S="$(cd "$(dirname "$0")/.." && pwd)"
R="$S"
while [ "$R" != "/" ] && [ ! -d "$R/pixel_engine" ]; do R="$(dirname "$R")"; done
[ -d "$R/pixel_engine" ] || R="$(pwd)"
CODE="${CLIP_DIR:-$R/clips}"
mkdir -p "$CODE"
N="$1"
[[ "$N" =~ ^[a-z0-9_]+$ ]] || { echo "name: a-z 0-9 _ only"; exit 1; }
for f in scene.js build.py hud.py audio.py; do
  [ -e "$CODE/${N}_$f" ] && { echo "already exists: ${N}_$f"; exit 1; }
  sed "s/pen_click/$N/g" "$S/examples/pen_click/pen_click_$f" > "$CODE/${N}_$f"
done
echo "Created ${N}_scene.js, ${N}_build.py, ${N}_hud.py, ${N}_audio.py in $CODE"

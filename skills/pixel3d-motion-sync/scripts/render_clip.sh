#!/usr/bin/env bash
# Preview: scripts/render_clip.sh <name> preview 0.5,3,8.2     -> output/<name>_preview.png (times = seconds in the finished clip)
# Full:    scripts/render_clip.sh <name> full <output title>   -> output/<output title>.mp4
set -euo pipefail
S="$(cd "$(dirname "$0")/.." && pwd)"
R="$S"
while [ "$R" != "/" ] && [ ! -d "$R/pixel_engine" ]; do R="$(dirname "$R")"; done
[ -d "$R/pixel_engine" ] || R="$(pwd)"
CODE="${CLIP_DIR:-$R/clips}"
PY="$R/.venv/bin/python"; [ -x "$PY" ] || PY="$(command -v python3)"
mkdir -p "$R/output"
N="$1"; MODE="$2"; ARG="$3"; W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
CAP="$S/scripts/capture_chrome.mjs"; "$PY" "$CODE/${N}_build.py"
if [ "$MODE" = preview ]; then
  node "$CAP" "$CODE/$N.html" "$W/f" "0,$ARG"
  "$PY" "$CODE/${N}_hud.py" "$W/f" "$W/h"
  ffmpeg -v error -y -start_number 2 -i "$W/h/frame_%04d.png" -vf "tile=5x$(( ($(tr ',' '\n' <<<"$ARG" | grep -c .) + 4) / 5 ))" -frames:v 1 "$R/output/${N}_preview.png"
  echo "$R/output/${N}_preview.png"; exit
fi
D=$(grep -oE 'DUR=[0-9.]+' "$CODE/${N}_scene.js" | head -1 | cut -d= -f2)
times(){ node -e "const n=Math.round($D*30),h=n>>1;console.log(Array.from({length:$1?n-h:h},(_,i)=>(i+($1?h:0))/30).join(','))"; }
node "$CAP" "$CODE/$N.html" "$W/a" "$(times 0)" & A=$!; node "$CAP" "$CODE/$N.html" "$W/b" "$(times 1)" & B=$!; wait $A; wait $B
mkdir "$W/f"; "$PY" - "$W" <<'P'
import json, os, sys
w = sys.argv[1]; s = []
for d in "ab":
    x = json.load(open(f"{w}/{d}/states.json")); o = len(s); s += x
    for i in range(len(x)): os.rename(f"{w}/{d}/frame_{i+1:04d}.png", f"{w}/f/frame_{o+i+1:04d}.png")
json.dump(s, open(f"{w}/f/states.json", "w")); json.dump(s[0]["cl"], open(f"{w}/clicks.json", "w"))
P
"$PY" "$CODE/${N}_audio.py" "$W/clicks.json" "$W/a.wav" & P=("$!")
for k in 0 1 2 3; do "$PY" "$CODE/${N}_hud.py" "$W/f" "$W/h" 4 $k & P+=("$!"); done; for p in "${P[@]}"; do wait "$p"; done
ffmpeg -v error -y -framerate 30 -i "$W/h/frame_%04d.png" -i "$W/a.wav" -vf "scale=1080:1920:flags=neighbor" -af "alimiter=limit=0.8:level=false" \
  -c:v libx264 -crf 21 -preset fast -pix_fmt yuv420p -c:a aac -b:a 192k -t "$D" -movflags +faststart "$R/output/$ARG.mp4"
echo "$R/output/$ARG.mp4"

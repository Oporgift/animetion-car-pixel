#!/usr/bin/env bash
# Animation Skills Pack Installer
# Links all 30 animation skills into Antigravity (~/.gemini/config/skills),
# Claude Code (~/.claude/skills), and shared Agents (~/.agents/skills).
#
# Usage:
#   ./install.sh                # Link skills into all detected/default agent dirs
#   ./install.sh --full         # Link skills + create Python .venv + setup kit/ (Three.js & Playwright)
#   ./install.sh --antigravity  # Link only into ~/.gemini/config/skills
#   ./install.sh --claude       # Link only into ~/.claude/skills
#   ./install.sh --agents       # Link only into ~/.agents/skills
#   ./install.sh --python       # Also create .venv and install requirements.txt
#   ./install.sh --kit          # Also run kit/setup.sh (Three.js + Playwright)
#   ./install.sh --remotion     # Also run npm install inside skills/animation-styles
#   ./install.sh --dry-run      # Preview actions without modifying anything

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

DO_GEMINI=0
DO_CLAUDE=0
DO_AGENTS=0
DO_PYTHON=0
DO_KIT=0
DO_REMOTION=0
DRY_RUN=0
EXPLICIT_TARGET=0

for arg in "$@"; do
  case "$arg" in
    --antigravity|--gemini) DO_GEMINI=1; EXPLICIT_TARGET=1 ;;
    --claude)               DO_CLAUDE=1; EXPLICIT_TARGET=1 ;;
    --agents)               DO_AGENTS=1; EXPLICIT_TARGET=1 ;;
    --all)                  DO_GEMINI=1; DO_CLAUDE=1; DO_AGENTS=1; EXPLICIT_TARGET=1 ;;
    --python)               DO_PYTHON=1 ;;
    --kit)                  DO_KIT=1 ;;
    --remotion)             DO_REMOTION=1 ;;
    --full)                 DO_PYTHON=1; DO_KIT=1 ;;
    --dry-run)              DRY_RUN=1 ;;
    -h|--help)
      sed -n '2,16p' "$0"
      exit 0
      ;;
    *)
      echo "Unknown option: $arg (use --help)" >&2
      exit 1
      ;;
  esac
done

if [ "$EXPLICIT_TARGET" -eq 0 ]; then
  DO_GEMINI=1
  DO_CLAUDE=1
  DO_AGENTS=1
fi

link_into() {
  local dest="$1"
  local label="$2"
  echo "==> Linking skills into $label ($dest)"
  if [ "$DRY_RUN" -eq 0 ]; then
    mkdir -p "$dest"
  fi
  local count=0
  for d in "$ROOT"/skills/*/; do
    local name
    name="$(basename "$d")"
    local target="${d%/}"
    if [ -e "$dest/$name" ] && [ ! -L "$dest/$name" ]; then
      echo "  [skip] $name (already exists as a real directory)"
      continue
    fi
    if [ "$DRY_RUN" -eq 1 ]; then
      echo "  [dry-run] ln -sfn $target $dest/$name"
    else
      ln -sfn "$target" "$dest/$name"
    fi
    count=$((count + 1))
  done
  echo "  Done: $count skills processed for $label."
}

[ "$DO_GEMINI" -eq 1 ] && link_into "${GEMINI_SKILLS_DIR:-$HOME/.gemini/config/skills}" "Antigravity / Gemini"
[ "$DO_CLAUDE" -eq 1 ] && link_into "${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}" "Claude Code"
[ "$DO_AGENTS" -eq 1 ] && link_into "${AGENTS_SKILLS_DIR:-$HOME/.agents/skills}" "Shared Agents"

if [ "$DO_PYTHON" -eq 1 ]; then
  echo "==> Setting up Python virtualenv ($ROOT/.venv)"
  if [ "$DRY_RUN" -eq 1 ]; then
    echo "  [dry-run] python3 -m venv $ROOT/.venv && $ROOT/.venv/bin/pip install -r $ROOT/requirements.txt"
  else
    python3 -m venv "$ROOT/.venv"
    "$ROOT/.venv/bin/pip" install --upgrade pip
    "$ROOT/.venv/bin/pip" install -r "$ROOT/requirements.txt"
  fi
fi

if [ "$DO_KIT" -eq 1 ]; then
  echo "==> Running kit/setup.sh (Three.js + Playwright)"
  if [ "$DRY_RUN" -eq 1 ]; then
    echo "  [dry-run] bash $ROOT/kit/setup.sh"
  else
    bash "$ROOT/kit/setup.sh"
  fi
fi

if [ "$DO_REMOTION" -eq 1 ]; then
  echo "==> Installing Remotion packages in skills/animation-styles"
  if [ "$DRY_RUN" -eq 1 ]; then
    echo "  [dry-run] (cd $ROOT/skills/animation-styles && npm install)"
  else
    (cd "$ROOT/skills/animation-styles" && npm install)
  fi
fi

echo ""
echo "Installation complete! Restart or start your AI agent and prompt any animation style."

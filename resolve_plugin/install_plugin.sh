#!/bin/bash
# Installs the WaveLock plugin into DaVinci Resolve (macOS).
# - creates a Python environment with numpy/scipy in ~/Library/Application Support/WaveLock
# - copies the WaveLock engine there
# - copies WaveLock.py into Resolve's Scripts > Utility menu
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
DATA="$HOME/Library/Application Support/WaveLock"
SCRIPTS="$HOME/Library/Application Support/Blackmagic Design/DaVinci Resolve/Fusion/Scripts/Utility"
PKG="$HERE/wavelock"; [ -d "$PKG" ] || PKG="$HERE/../wavelock"

command -v python3 >/dev/null || { echo "python3 not found – install Python 3 first (python.org or Homebrew)."; exit 1; }
command -v ffmpeg >/dev/null || [ -x /opt/homebrew/bin/ffmpeg ] || [ -x /usr/local/bin/ffmpeg ] || \
  echo "Warning: ffmpeg not found – install it with: brew install ffmpeg"

mkdir -p "$DATA/src" "$SCRIPTS"
[ -x "$DATA/venv/bin/python" ] || python3 -m venv "$DATA/venv"
"$DATA/venv/bin/python" -m pip install -q --upgrade pip numpy scipy
rm -rf "$DATA/src/wavelock" && cp -R "$PKG" "$DATA/src/wavelock"
cp "$HERE/WaveLock.py" "$SCRIPTS/WaveLock.py"
echo "Done. In DaVinci Resolve: Workspace > Scripts > WaveLock"

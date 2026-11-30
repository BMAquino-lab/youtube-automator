#!/usr/bin/env bash
# Idempotent environment & font bootstrapper for the capybluh-roblox-shorts skill.
# Usage: bash setup_env.sh [work_dir]
set -euo pipefail

WORK_DIR="${1:-$(pwd)}"
mkdir -p "$WORK_DIR"/{studio,assets/textures,assets/fonts,assets/audio,scenes,renders,outputs,qa}

echo "[1/4] Checking system packages (blender, ffmpeg, xvfb, fonts)..."
MISSING=()
command -v blender  >/dev/null 2>&1 || MISSING+=(blender)
command -v ffmpeg   >/dev/null 2>&1 || MISSING+=(ffmpeg)
command -v xvfb-run >/dev/null 2>&1 || MISSING+=(xvfb)
[ -f /usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf ] || MISSING+=(fonts-dejavu-core)

if [ ${#MISSING[@]} -gt 0 ]; then
    echo "Installing missing apt packages: ${MISSING[*]}"
    sudo apt-get update -qq
    sudo apt-get install -y -qq "${MISSING[@]}" libegl1 libgl1-mesa-dri
else
    echo "All system packages already installed."
fi

echo "[2/4] Checking Python packages (pillow, numpy, scipy)..."
python3 -c "import PIL, numpy, scipy" 2>/dev/null || pip install -q pillow numpy scipy

echo "[3/4] Checking Capybluh-style display & watermark fonts..."
ARCHIVO="$WORK_DIR/assets/fonts/ArchivoBlack-Regular.ttf"
FREDOKA="$WORK_DIR/assets/fonts/Fredoka-Bold.ttf"

if [ ! -s "$ARCHIVO" ] || [ "$(stat -c%s "$ARCHIVO")" -lt 5000 ]; then
    curl -fsSL "https://github.com/google/fonts/raw/main/ofl/archivoblack/ArchivoBlack-Regular.ttf" -o "$ARCHIVO" || true
fi

if [ ! -s "$FREDOKA" ] || [ "$(stat -c%s "$FREDOKA")" -lt 5000 ]; then
    FREDOKA_URL=$(curl -fsSL -H "User-Agent: Mozilla/4.0" "https://fonts.googleapis.com/css2?family=Fredoka:wght@700&display=swap" | grep -oE 'https://fonts\.gstatic\.com/[^)]+\.ttf' | head -n 1 || true)
    if [ -n "$FREDOKA_URL" ]; then
        curl -fsSL "$FREDOKA_URL" -o "$FREDOKA" || true
    fi
fi

echo "[4/4] Generating 2K living room & snack textures..."
CAPYBLUH_WORKDIR="$WORK_DIR" python3 "$(dirname "$0")/gen_textures.py"

echo "READY! Workspace initialized at: $WORK_DIR"

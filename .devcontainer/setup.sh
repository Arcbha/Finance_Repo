#!/usr/bin/env bash
# Runs once when the codespace is created. Installs everything the pipeline needs.
set -e
echo "── Installing FFmpeg + the libraries Remotion's headless Chrome needs"
sudo apt-get update -y
sudo apt-get install -y --no-install-recommends ffmpeg git-lfs \
  libnss3 libdbus-1-3 libatk1.0-0 libgbm-dev libasound2 libxrandr2 libxkbcommon-dev \
  libxfixes3 libxcomposite1 libxdamage1 libpango-1.0-0 libcairo2 libcups2 libatk-bridge2.0-0
echo "── Installing project packages"
npm install
echo "── Installing OpenCode"
npm install -g opencode-ai
echo "── Installing Claude Code"
npm install -g @anthropic-ai/claude-code
echo "── Downloading Remotion's render browser"
npx remotion browser ensure || echo "(will download on first render instead)"
echo "── Studio engine: Python packages, Chromium for Playwright, background-removal model"
git lfs install
sudo apt-get install -y --no-install-recommends python3-pip python3-venv
pip3 install --break-system-packages -r requirements-studio.txt
python3 -m playwright install --with-deps chromium
python3 -c "from rembg import new_session; new_session('isnet-general-use')" || echo "(rembg model will download on first cutout)"
echo "✓ Setup done. OpenCode opens on the forwarded port 4096 (Ports tab)."

#!/usr/bin/env bash
# Runs every time the codespace starts: launch OpenCode's web UI in the background on port 4096.
# The port is PRIVATE by default — only your GitHub login can open it. Never make it public.
cd "$(dirname "$0")/.."
if ! pgrep -f "opencode web" >/dev/null 2>&1; then
  # setsid detaches it from this script so it survives when postStartCommand exits (E-018).
  setsid nohup opencode web --port 4096 > /tmp/opencode-web.log 2>&1 < /dev/null &
fi
echo "OpenCode web → Ports tab → 4096 (globe icon)."

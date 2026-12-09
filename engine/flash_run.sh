#!/usr/bin/env bash
# engine/flash_run.sh <prompt file> <log file> [max turns] — one small job on DeepSeek Flash (engine/flash_agent.py) with the key
# held by engine/deepseek_proxy.py. Used by Market Now's Top 5 (editor 2026-12-09: "Market Now should lead to Deepseek flash").
# Exit 0 done · 2 Flash unavailable (no key, relay or API down) · 1 failed. The caller falls back to Sol on any non-zero exit.
set -uo pipefail
prompt=${1:?prompt file} log=${2:?log file} turns=${3:-40}
[ -n "${DEEPSEEK_API_KEY:-}" ] || { echo "DeepSeek is not configured." | tee "$log"; exit 2; }
port=${RM_FLASH_PORT:-8787}; tmp=$(mktemp -d "${RUNNER_TEMP:-/tmp}/flash.XXXXXX")
env -u GH_TOKEN DEEPSEEK_API_KEY="$DEEPSEEK_API_KEY" python3 engine/deepseek_proxy.py "$port" "$tmp/usage.json" &
relay=$!; trap 'kill $relay 2>/dev/null || true' EXIT
unset DEEPSEEK_API_KEY
for _ in $(seq 1 25); do curl -s -o /dev/null "http://127.0.0.1:$port/" && break; sleep 0.2; done
rc=0
RM_FLASH_RELAY="http://127.0.0.1:$port" env -u GH_TOKEN python3 engine/flash_agent.py --stage job --prompt-file "$prompt" \
  --max-turns "$turns" --out "$log" || rc=$?
echo "Flash usage: $(cat "$tmp/usage.json" 2>/dev/null)"
exit "$rc"

#!/usr/bin/env bash
# engine/studio_run.sh — the build-now "Studio build" step (editor 2026-12-09: "lets do flash do build and keep claude only for words").
# studio/model-routing.json `primary` = DeepSeek Flash → engine/deepseek_studio_run.sh coordinates, Claude writes only the words.
# If Flash can't start or stops partway, Sol (engine/codex_studio_run.sh) continues from the files on disk; if Sol is at its limit,
# the workflow's Claude Sonnet fallback step takes over as before.
set -uo pipefail
primary=$(python3 -c 'import json;print((json.load(open("studio/model-routing.json")).get("primary") or {}).get("provider",""))')
if [ "$primary" = deepseek ]; then
  rc=0; bash engine/deepseek_studio_run.sh || rc=$?
  [ "$rc" -eq 0 ] && exit 0
  echo "::warning::DeepSeek Flash stopped (exit $rc: $(tr '\n' ' ' < /tmp/claude.txt 2>/dev/null | cut -c1-200)) — Sol continues from the files on disk."
  export RM_KEEP_FLASH_USAGE=1
fi
exec bash engine/codex_studio_run.sh

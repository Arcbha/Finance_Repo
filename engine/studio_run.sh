#!/usr/bin/env bash
# engine/studio_run.sh — the build-now "Studio build" step.
# editor 2026-12-09: "Claude/Codex should delegate jobs to Deepseek … sonnet doing minimal actual code reading … passes intention and
# plan with very well worded instructions to DS who actually does all the work … if sonnet is full > Sol can work and vice versa".
#   primary.mode "planner" → engine/planner_studio_run.sh: Sonnet (or Sol) plans, DeepSeek Flash works stage by stage.
#   exit 75 (every planner limited) → parked; the retry time is in /tmp/codex_studio_reset and the Claude fallback step stays out.
#   exit 3 (Flash unavailable) or 1 (failed) → the old Sol coordinator (engine/codex_studio_run.sh) continues from the files on disk;
#   Sol at its limit → the workflow's Claude Sonnet fallback step, as before.
set -uo pipefail
mode=$(python3 -c 'import json;print((json.load(open("studio/model-routing.json")).get("primary") or {}).get("mode",""))')
if [ "$mode" = planner ]; then
  rc=0; bash engine/planner_studio_run.sh || rc=$?
  [ "$rc" -eq 0 ] && exit 0
  [ "$rc" -eq 75 ] && exit 1
  echo "::warning::Planner + Flash stopped (exit $rc: $(tr '\n' ' ' < /tmp/claude.txt 2>/dev/null | cut -c1-200)) — Sol continues from the files on disk."
  export RM_KEEP_FLASH_USAGE=1
fi
exec bash engine/codex_studio_run.sh

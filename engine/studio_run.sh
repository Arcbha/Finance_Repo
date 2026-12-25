#!/usr/bin/env bash
# engine/studio_run.sh — the build-now "Studio build" step.
# editor 2026-12-09: "Claude/Codex should delegate jobs to Deepseek … sonnet doing minimal actual code reading … passes intention and
# plan with very well worded instructions to DS who actually does all the work … if sonnet is full > Sol can work and vice versa".
#   primary.mode "planner" → engine/planner_studio_run.sh: Sonnet (or Sol) plans, DeepSeek Flash works stage by stage.
#   exit 75 (every planner limited) → parked; the retry time is in /tmp/codex_studio_reset and the Claude fallback step stays out.
#   exit 3 (Flash unavailable) → the old Sol coordinator; exit 1 (failed) → the run fails with the reason, nothing re-runs it from scratch;
#   (old: exit 1 also went to) the old Sol coordinator (engine/codex_studio_run.sh) continues from the files on disk;
#   Sol at its limit → the workflow's Claude Sonnet fallback step, as before.
set -uo pipefail
# 2026-12-23: a date nobody added to the switch lists ran the old planner path; it takes the last post's settings instead. Every run
# of the post does this again, so the change is never saved to main (build-now.yml, Save to main)
# S2 (25 Dec): a carousel edition that could not be enrolled (exit 2) is retried once and then stopped, never left to the old planner
# path; anything else goes on with the lists as they are
erc=0; python3 engine/enrol.py "${SLUG:-none}" || erc=$?
if [ "$erc" -eq 2 ]; then sleep "${ENROL_RETRY_S:-5}"; erc=0; python3 engine/enrol.py "${SLUG:-none}" || erc=$?; fi
if [ "$erc" -eq 2 ]; then
  echo "::error::engine/enrol.py failed twice for ${SLUG:-none}: stopped rather than run the old planner path. Fix studio/model-routing.json and press Retry"
  exit 1
fi
[ "$erc" -eq 0 ] || echo "::warning::engine/enrol.py failed: the switch lists are used as they are"
# P0-B (2026-12-21): market data before any model — exit 75 parks the request until the next rung (16:00/16:30/17:30/19:00 IST
# for post-market), exit 1 blocks it; zero model calls either way (engine/market_gate.py)
# 2026-12-22: the 06:45 readiness cron fired at 13:00 IST (GitHub delayed it 6 h), after the post — the report is also written here,
# before any model, so every pre/post-market build has its own (zero model calls; never stops the build)
case "${KIND:-}" in premarket|postmarket)
  python3 engine/readiness.py --slug "$SLUG" --kind "$KIND" --write > /dev/null 2>&1 || echo "::warning::readiness report not written";;
esac
grc=0; python3 engine/market_gate.py gate "${KIND:-}" "${SLUG:-}" || grc=$?
[ "$grc" -eq 0 ] || exit 1
# 25 Dec (Account 2, URGENT-1): a marked test build of an edition whose slug misses a validation switch list stops here, before
# anything is bought, rather than run the old planner path (premarket-2026-12-28-v2 was in none)
python3 engine/validation_gate.py "${SLUG:-none}" || exit 1
mode=$(python3 -c 'import json;print((json.load(open("studio/model-routing.json")).get("primary") or {}).get("mode",""))')
if [ "$mode" = planner ]; then
  rc=0; bash engine/planner_studio_run.sh || rc=$?
  [ "$rc" -eq 0 ] && exit 0
  [ "$rc" -eq 75 ] && exit 1
  # P0-B (2026-12-21): a trial post waiting for its provider is not migrated to Sol / Claude (engine/provider_ready.py)
  if [ "$rc" -eq 76 ]; then echo "::warning::Waiting for the provider: $(tr '\n' ' ' < /tmp/claude.txt 2>/dev/null | cut -c1-300)"; exit 1; fi
  # a planner that ran and failed (a blocked stage, an audit gate) is not handed to a second full coordinator: on 2026-12-10 that
  # re-ran Sol → the Claude Sonnet coordinator from scratch on a post already 8 slides in (19 % of a session). The job stays open
  # with its reason; Retry in Studio, or the next queued run, continues it with the planner.
  if [ "$rc" -ne 3 ]; then echo "::error::Planner + Flash stopped (exit $rc): $(tr '\n' ' ' < /tmp/claude.txt 2>/dev/null | cut -c1-300)"; exit 1; fi
  echo "::warning::Planner + Flash stopped (exit $rc: $(tr '\n' ' ' < /tmp/claude.txt 2>/dev/null | cut -c1-200)) — Sol continues from the files on disk."
  export RM_KEEP_FLASH_USAGE=1
fi
exec bash engine/codex_studio_run.sh

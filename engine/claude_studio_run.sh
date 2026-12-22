#!/usr/bin/env bash
# engine/claude_studio_run.sh — the Sol → Claude Sonnet fallback (editor 2026-12-07: "Codex Sol gets rate limited → the work allocated
# to Sol shifts to Claude Sonnet models … the Claude account with more weekly limit first; if that is also rate limited, the one with
# less weekly limit left").
#
# Runs after the "Studio build (Sol …)" step of .github/workflows/build-now.yml, only when that step left /tmp/codex_studio_reset
# (Sol's usage limit; codex_studio_run.sh also writes it up front when Sol's quota is already spent). The SAME prompt
# (engine/studio_prompt.py … claude) runs on a Claude Sonnet coordinator through engine/claude_run.sh with ACCOUNT_POLICY=weekly-left:
# the account with the most weekly usage left first, the next most after it, one that hits its limit is skipped for the next.
# Sol's named roles are native Claude subagents (their .claude/agents files say `model: sonnet`); Opus roles (poster-artist,
# colorist), DeepSeek and Seedream still go through the role server (engine/studio_role.py), started here exactly as for Sol.
#
# Outcomes (the workflow reads steps.fallback.outputs.used; build_now.py finish reads /tmp/codex_studio_reset):
#   no limit from Sol            → used=false, exit 0, nothing happens
#   Sonnet finished              → used=true, /tmp/codex_studio_reset removed, /tmp/coordinator_used says who did the work
#   every Claude account limited → used=true, /tmp/codex_studio_reset = the earliest time Sol OR any Claude account is free again
#   Sonnet failed (not a limit)  → used=true, reset removed, the request is recorded as failed with the reason
set -uo pipefail
: "${RUNNER_TEMP:?GitHub runner temporary directory is missing}"
out() { [ -z "${GITHUB_OUTPUT:-}" ] || echo "$1" >> "$GITHUB_OUTPUT"; }
reset=/tmp/codex_studio_reset
if [ ! -f "$reset" ]; then echo "Sol did not hit a usage limit — no fallback needed."; out used=false; exit 0; fi
# the planner run already tried Claude Sonnet and Sol and parked the build (engine/planner_studio_run.sh): nothing to retry here
if [ -f /tmp/planner_parked ]; then echo "Planners are parked until $(cat "$reset") — no fallback."; out used=false; exit 0; fi
# a post on the code controller waits for Sol too: only its own stage runs again (2026-12-23), no coordinator takes the post over
if python3 engine/produce_end.py takes "${SLUG:-}" "${REQ:-}"; then echo "Controller post: parked until $(cat "$reset") — no fallback."; out used=false; exit 0; fi
out used=true
sol_reset=$(cat "$reset")
# editor 2026-12-17 (option 3: "never fall back to the Claude coordinator when DeepSeek has no balance"): the 17 Dec premarket took
# 31M Claude tokens this way. Parked until Sol resets; a DeepSeek top-up before then lets the retry run on the planner + Flash.
if [ -f /tmp/flash_no_balance ]; then
  echo "DeepSeek has no balance and Sol is at its limit — parked until $sol_reset (top up DeepSeek to build on Flash); the Claude coordinator is not used." | tee /tmp/claude.txt
  exit 75
fi
# the whole job stops at 150 min; the fallback needs time to work, so a late handover is parked instead (retry in 15 min)
started=$(date -d "${RM_RUN_START:-now}" +%s 2>/dev/null || date +%s)
left=$(( started + 140*60 - $(date +%s) ))
if [ "$left" -lt 1200 ]; then
  date -u -d "+15 minutes" +%Y-%m-%dT%H:%M:%S+00:00 > "$reset"
  echo "Sol is at its limit and this run has only $((left/60)) min left — parked, the next run continues on Claude Sonnet." | tee /tmp/claude.txt
  exit 75
fi
model=$(python3 -c 'import json;print(json.load(open("studio/model-routing.json")).get("coordinator_fallback",{}).get("model","sonnet"))')
tmp="$RUNNER_TEMP/claude-coordinator"; mkdir -p "$tmp"
role_server=
cleanup() {
  [ -z "$role_server" ] || kill "$role_server" 2>/dev/null || true
  [ -z "${RM_STUDIO_ROLE_SOCKET:-}" ] || rm -f -- "$RM_STUDIO_ROLE_SOCKET"
}
trap cleanup EXIT
echo "Sol is at its usage limit until $sol_reset — continuing on Claude $model (accounts: most weekly usage left first)."
python3 -c "import yaml" 2>/dev/null || python3 -m pip install --quiet PyYAML
# the role server holds the Seedream / DeepSeek keys and runs the Opus roles; the coordinator never sees those keys
export RM_STUDIO_ROLE_SOCKET="$RUNNER_TEMP/studio-roles.sock"
rm -f -- "$RM_STUDIO_ROLE_SOCKET"
env -u GH_TOKEN python3 engine/studio_role.py serve "$RM_STUDIO_ROLE_SOCKET" "$SLUG" "studio/schedule/build/$REQ.json" &
role_server=$!
unset DEEPSEEK_API_KEY SEEDANCE_API_KEYS CODEX_AUTH_JSON GH_TOKEN
for _ in $(seq 1 30); do
  [ ! -S "$RM_STUDIO_ROLE_SOCKET" ] || break
  kill -0 "$role_server" 2>/dev/null || break
  sleep 0.2
done
if [ ! -S "$RM_STUDIO_ROLE_SOCKET" ]; then
  echo 'Role server could not start.' | tee /tmp/claude.txt; rm -f "$reset"; exit 1
fi
python3 engine/studio_models.py "$tmp/unused" > "$RUNNER_TEMP/studio-agent-models.json"
python3 engine/studio_prompt.py "$tmp/prompt.md" "$RUNNER_TEMP/studio-agent-models.json" claude
(
  while sleep 40; do bash engine/live_push.sh "$REQ"; done
) &
live=$!
trap 'kill "$live" 2>/dev/null || true; cleanup' EXIT

budget=$(( left - 300 )); [ "$budget" -gt 7800 ] && budget=7800
rc=0
ACCOUNT_POLICY=weekly-left CLAUDE_MODEL="$model" CLAUDE_RUN_TMP="$tmp" CLAUDE_COST="$tmp/cost.json" \
CLAUDE_RUN_BUDGET_S="$budget" \
CLAUDE_RUN_CHECK="python3 engine/build_now.py check $REQ || python3 engine/build_now.py checkpoint $SLUG" \
  bash engine/claude_run.sh "$tmp/prompt.md" "$tmp/result.txt" \
    Read Write Edit Glob Grep WebFetch WebSearch Agent Task Skill Bash || rc=$?
cp "$tmp/claude_account" /tmp/claude_account 2>/dev/null || true

# the coordinator's usage joins the run's cost record (the Opus roles already write theirs to /tmp/claude_cost.json)
python3 - "$tmp/cost.json" <<'PY' || echo 'Could not record the coordinator usage.'
import json, sys
from pathlib import Path
sys.path.insert(0, "engine")
from claude_cost import COST, close, rj
current = rj(Path(sys.argv[1]))
if current:
    for attempt in current["attempts"]:
        attempt["role"] = "coordinator"
    previous = rj(COST)
    if previous:
        current["started"] = previous["started"]
        current["attempts"] = previous["attempts"] + current["attempts"]
    failovers = current["failovers"] + (previous or {}).get("failovers", 0)
    COST.write_text(json.dumps(current) + "\n")
    total = close()
    COST.write_text(json.dumps({**total, "failovers": failovers}) + "\n")
PY
tail -c 400 "$tmp/claude_attempt.txt" > /tmp/claude.txt 2>/dev/null || true

if [ "$rc" -eq 0 ]; then            # Sol's art rule still holds: new pictures come from Seedream, with provenance
  if ! python3 - "$RUNNER_TEMP" <<'PY'
import json, os, sys
from pathlib import Path
sys.path.insert(0, "engine")
from seedream import ImageError, verify_build
request = json.loads(Path("studio/schedule/build", os.environ["REQ"] + ".json").read_text())
try:
    verify_build(Path.cwd(), request, Path(sys.argv[1]))
except (OSError, ValueError, KeyError, TypeError) as exc:
    detail = str(exc) if isinstance(exc, ImageError) else "Seedream artwork or its provenance is missing."
    Path("/tmp/claude.txt").write_text(detail)
    raise SystemExit(detail)
PY
  then rc=1; fi
fi

acct=$(cat "$tmp/claude_account" 2>/dev/null || echo "?")
if [ "$rc" -eq 0 ]; then
  rm -f "$reset"
  echo "Claude $model (account $acct) finished the work Sol started." | tee /tmp/coordinator_used
  exit 0
fi
if [ "$rc" -eq 75 ]; then
  claude_free=$(python3 engine/accounts.py retry_at)
  python3 -c "
import sys
from datetime import datetime
a, b = (datetime.fromisoformat(x) for x in sys.argv[1:3])
print(min(a, b).isoformat())" "$sol_reset" "$claude_free" > "$reset"
  echo "Sol and every Claude account are at their usage limits; the earliest to return is $(cat "$reset")." | tee /tmp/coordinator_limits
  exit 75
fi
rm -f "$reset"                       # a real failure, not a limit: report it as failed
why=$(cat /tmp/claude.txt 2>/dev/null)
echo "Claude $model fallback failed: $why" | tee /tmp/claude.txt
exit 1

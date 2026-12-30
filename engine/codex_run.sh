#!/usr/bin/env bash
# engine/codex_run.sh <prompt file> <log file> [effort] — run one headless Codex turn on Sol (editor 2026-12-04: Claude limit is
# only for Opus creative choices, so the chat and the Top 5 brief run here). The final message goes to <log file>.
# Exit 0 done · 75 usage limit reached (reset time in /tmp/codex_studio_reset) · 1 failed. Needs CODEX_AUTH_JSON, a Codex login.
set -uo pipefail
prompt=${1:?prompt file} log=${2:?log file} effort=${3:-medium}
: "${CODEX_AUTH_JSON:?Codex login secret is missing}"
model=$(python3 -c 'import json;print(json.load(open("studio/model-routing.json"))["coordinator"])')
home=$(mktemp -d "${RUNNER_TEMP:-/tmp}/rm-codex.XXXXXX")
work=
source engine/codex_auth.sh
trap 'codex_auth_keep "$home"; rm -f -- "${RUNNER_TEMP:-/tmp}/codex-live-home"; rm -rf -- "$home"; if [ -n "$work" ]; then rm -rf -- "$work"; fi' EXIT
umask 077
codex_auth_write "$home"            # a login refreshed earlier in this job, else the secret (engine/codex_auth.sh)
printf '%s\n' 'cli_auth_credentials_store = "file"' > "$home/config.toml"
export CODEX_HOME="$home"
# 2026-12-22: the role server (started before the planner) finds the live login here for the Sol coordinator call
printf '%s\n' "$home" > "${RUNNER_TEMP:-/tmp}/codex-live-home"
unset CODEX_AUTH_JSON OAUTH_SECRET KEY_SECRET CLAUDE_TOKEN_A CLAUDE_TOKEN_B
command -v codex >/dev/null || npm install --global @openai/codex >/dev/null
if [ "${RUNNER_ENVIRONMENT:-}" = github-hosted ]; then      # the hosted runner can block the user namespaces Codex's sandbox needs
  [ "$(sysctl -n kernel.unprivileged_userns_clone 2>/dev/null || echo 1)" = 1 ] || sudo sysctl -w kernel.unprivileged_userns_clone=1
  [ "$(sysctl -n kernel.apparmor_restrict_unprivileged_userns 2>/dev/null || echo 0)" = 0 ] || sudo sysctl -w kernel.apparmor_restrict_unprivileged_userns=0
fi
work=$(mktemp -d "${RUNNER_TEMP:-/tmp}/codex-run.XXXXXX")
rm -f /tmp/codex_studio_reset
env -u GH_TOKEN python3 engine/provider_usage.py codex "$work/codex-before.json" >/dev/null 2>&1 || true
rc=0
# a guarded trial (engine/spend_guard.py): approved before it leaves, again for the second try
approve() { held=-; { [ -f studio/spend-guard.json ] || [ -n "${RM_SPEND_GUARD:-}" ]; } || return 0
            held="$(python3 engine/spend_guard.py before sol 2> "$work/guard.txt")" || { tee -a "$log" < "$work/guard.txt" >&2; exit 1; }; }
settled() { [ "$held" = - ] || python3 engine/spend_guard.py after "$held" "$work/codex-studio-events.jsonl" || true; }
approve
if [ "${CODEX_RUN_BARE:-}" = 1 ]; then
  # Phase 7 P1 (the editorial coordinator): one structured answer from an empty folder — no AGENTS.md, no web, no writes
  bare=$(mktemp -d "${RUNNER_TEMP:-/tmp}/codex-bare.XXXXXX")
  lean=()
  # Archit's plan of 2026-12-24, step 5: no built-in instructions, tools or context blocks for a JSON-only call (engine/codex_lean.py)
  [ "${CODEX_RUN_LEAN:-}" = 1 ] && mapfile -t lean < <(python3 engine/codex_lean.py)
  env -u GH_TOKEN codex -a never exec --model "$model" -c "model_reasoning_effort=\"$effort\"" --sandbox read-only \
    --skip-git-repo-check -C "$bare" -c 'web_search="disabled"' -c 'agents.enabled=false' "${lean[@]}" \
    --json --output-last-message "$log" - < "$prompt" > "$work/codex-studio-events.jsonl" 2> "$work/err.txt" || rc=$?
  if [ "$rc" != 0 ] && [ "${#lean[@]}" -gt 0 ] && ! grep -qiE 'usage.limit.reached|rate.limit.(exceeded|reached)|hit your usage limit|out of credits' \
      "$work/codex-studio-events.jsonl" "$work/err.txt"; then
    echo "lean Sol call failed (exit $rc); once more without the lean settings" >&2
    rc=0
    settled; approve
    env -u GH_TOKEN codex -a never exec --model "$model" -c "model_reasoning_effort=\"$effort\"" --sandbox read-only \
      --skip-git-repo-check -C "$bare" -c 'web_search="disabled"' -c 'agents.enabled=false' \
      --json --output-last-message "$log" - < "$prompt" > "$work/codex-studio-events.jsonl" 2> "$work/err.txt" || rc=$?
  fi
else
  env -u GH_TOKEN codex -a never exec --model "$model" -c "model_reasoning_effort=\"$effort\"" --sandbox workspace-write \
    -c 'sandbox_workspace_write.network_access=true' -c 'web_search="live"' -c 'agents.enabled=false' \
    --json --output-last-message "$log" - < "$prompt" > "$work/codex-studio-events.jsonl" 2> "$work/err.txt" || rc=$?
fi
settled
env -u GH_TOKEN python3 engine/provider_usage.py codex "$work/codex-studio-usage.json" >/dev/null 2>&1 || true
if [ -s "$work/codex-studio-usage.json" ] && [ -n "${GH_TOKEN:-}" ]; then
  python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); sys.exit(not (d.get("windows") or d.get("reason") == "login"))' "$work/codex-studio-usage.json" &&
    bash engine/usage_push.sh "$work/codex-studio-usage.json" usage-codex || true
fi
if [ -n "${RM_CODEX_USAGE_LOG:-}" ]; then
  python3 - "$work" "$home" "$model" "$rc" "$RM_CODEX_USAGE_LOG" <<'PYCODE' || echo 'Could not log model usage.'
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
sys.path.insert(0, "engine")
from carousel_usage import capture_codex

work, home, model, code, log = sys.argv[1:]
row = {"at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
       "outcome": "completed" if code == "0" else "failed",
       "measurements": capture_codex(Path(work), Path(home), model)}
role = os.environ.get("RM_CODEX_ROLE")
for m in row["measurements"]:
    if role and m["model"] != "codex-account":
        m.setdefault("role", role)
with Path(log).open("a") as stream:
    stream.write(json.dumps(row) + "\n")
PYCODE
fi
if [ "$rc" != 0 ]; then
  if grep -qiE 'usage.limit.reached|rate.limit.(exceeded|reached)|hit your usage limit|out of credits' "$work/codex-studio-events.jsonl" "$work/err.txt"; then
    python3 - "$work/codex-studio-usage.json" > /tmp/codex_studio_reset <<'PY' || true
import json, sys
sys.path.insert(0, "engine")
from studio_models import codex_retry_at
try:
    print(codex_retry_at(json.load(open(sys.argv[1]))))
except (OSError, ValueError):
    print(codex_retry_at({}))
PY
    echo "Codex usage limit reached." >> "$log"
    exit 75
  fi
  if grep -qiE '401|invalid_grant|refresh_token_(expired|reused|invalidated)|not logged in|could not authenticate' "$work/codex-studio-events.jsonl" "$work/err.txt"; then
    echo 1 > /tmp/codex_auth_failed      # build_now.py finish / RM Inbox say "Codex login expired", not a usage limit
    echo "Codex could not authenticate with the stored login (renew CODEX_AUTH_JSON)." >> "$log"
  fi
  tail -c 600 "$work/err.txt" >> "$log" 2>/dev/null || true
  exit 1
fi
[ -s "$log" ] || { echo "Codex returned no message." > "$log"; exit 1; }
exit 0

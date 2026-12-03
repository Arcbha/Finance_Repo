#!/usr/bin/env bash
# Run the normal studio queue prompt with the configured Group B agents.
set -euo pipefail
: "${RUNNER_TEMP:?GitHub runner temporary directory is missing}"
if [ "${RUNNER_ENVIRONMENT:-}" = self-hosted ]; then
  auth_home="$HOME/.rm-inbox-codex"
  mkdir -p "$auth_home"
else
  auth_home=$(mktemp -d "$RUNNER_TEMP/rm-codex.XXXXXX")
fi
umask 077
rm -f /tmp/codex_studio_reset /tmp/claude.txt
if [ ! -s "$auth_home/auth.json" ]; then
  : "${CODEX_AUTH_JSON:?Codex login secret is missing}"
  printf '%s' "$CODEX_AUTH_JSON" > "$auth_home/auth.json"
fi
unset CODEX_AUTH_JSON
if [ ! -f "$auth_home/config.toml" ]; then
  printf '%s\n' 'cli_auth_credentials_store = "file"' > "$auth_home/config.toml"
fi
export CODEX_HOME="$auth_home"
npm install --global @openai/codex >/dev/null
python3 -c "import yaml" 2>/dev/null || python3 -m pip install --quiet PyYAML
# The hosted Ubuntu runner can block the user namespaces Codex's sandbox needs.
# Match the official Codex Action setup on the disposable runner only.
if [ "${RUNNER_ENVIRONMENT:-}" = github-hosted ]; then
  userns=$(sysctl -n kernel.unprivileged_userns_clone 2>/dev/null || true)
  if [ -n "$userns" ] && [ "$userns" != 1 ]; then
    sudo sysctl -w kernel.unprivileged_userns_clone=1
  fi
  apparmor=$(sysctl -n kernel.apparmor_restrict_unprivileged_userns 2>/dev/null || true)
  if [ -n "$apparmor" ] && [ "$apparmor" != 0 ]; then
    sudo sysctl -w kernel.apparmor_restrict_unprivileged_userns=0
  fi
fi
if ! env -u GH_TOKEN codex sandbox -- /bin/true; then
  echo 'Codex workspace sandbox could not start on this runner.' | tee /tmp/claude.txt
  exit 1
fi
python3 engine/studio_models.py "$CODEX_HOME" > "$RUNNER_TEMP/studio-agent-models.json"
coordinator=$(python3 -c 'import json;print(json.load(open("studio/model-routing.json"))["groups"]["B"]["coordinator"])')

python3 - "$RUNNER_TEMP/codex-build-prompt.md" "$RUNNER_TEMP/studio-agent-models.json" <<'PY'
import os
from pathlib import Path
import sys

prompt = Path("engine/prompts/build-now.md").read_text()
for key in ("SLUG", "KIND", "NOTE", "ITEM", "REQ"):
    prompt = prompt.replace("{{" + key + "}}", os.environ.get(key, ""))
matrix = Path(sys.argv[2]).read_text()
prefix = """Run as the Group B Codex coordinator. The following studio instructions use
Claude Code terminology for the existing playbooks. Execute the same studio
workflow using Codex. For each named agent that a stage requires, spawn the
matching registered custom agent type from the model map and wait for it.
Use that role's assigned model across retries. Do not use the coordinator or
a generic agent in place of a mandatory named role. Read command and skill
files from .claude when referenced. Use the usual studio render, audit, and
job ledger checkpoints. For revisions, run the roles required by the change
and the mandated reviews. When a cover selection is requested, end at the
Studio cover-options checkpoint.

"""
Path(sys.argv[1]).write_text(prefix + matrix + "\n\n" + prompt)
PY

(
  while sleep 40; do bash engine/live_push.sh "$REQ"; done
) &
live=$!
cleanup() {
  kill "$live" 2>/dev/null || true
  if [ "${RUNNER_ENVIRONMENT:-}" != self-hosted ]; then
    rm -rf -- "$auth_home"
  fi
}
trap cleanup EXIT

rc=0
env -u GH_TOKEN codex -a never exec --model "$coordinator" --sandbox workspace-write \
  -c 'agents.enabled=true' -c 'sandbox_workspace_write.network_access=true' -c 'web_search="live"' \
  --json --output-last-message "$RUNNER_TEMP/codex-studio-result.md" \
  - < "$RUNNER_TEMP/codex-build-prompt.md" > "$RUNNER_TEMP/codex-studio-events.jsonl" 2> "$RUNNER_TEMP/codex-studio.err" || rc=$?
env -u GH_TOKEN python3 engine/provider_usage.py codex "$RUNNER_TEMP/codex-studio-usage.json"
if python3 -c 'import json,sys; sys.exit(not json.load(open(sys.argv[1])).get("windows"))' "$RUNNER_TEMP/codex-studio-usage.json"; then
  bash engine/usage_push.sh "$RUNNER_TEMP/codex-studio-usage.json" usage-codex ||
    echo 'Could not publish the Codex quota snapshot.'
fi
python3 engine/studio_models.py "$CODEX_HOME" --result "$RUNNER_TEMP" "$rc"
exit "$rc"

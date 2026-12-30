#!/usr/bin/env bash
# Run the studio queue prompt: Sol coordinates; Opus (poster-artist, colorist) and DeepSeek roles go through the role server.
set -euo pipefail
: "${RUNNER_TEMP:?GitHub runner temporary directory is missing}"
if [ -f studio/spend-guard.json ] || [ -n "${RM_SPEND_GUARD:-}" ]; then      # one open-ended agent run can't be priced before it leaves (engine/spend_guard.py)
  echo "The old Sol coordinator is not started in a guarded trial." | tee /tmp/claude.txt; exit 1
fi
if [ "${RUNNER_ENVIRONMENT:-}" = self-hosted ]; then
  auth_home="$HOME/.rm-inbox-codex"
  mkdir -p "$auth_home"
else
  auth_home=$(mktemp -d "$RUNNER_TEMP/rm-codex.XXXXXX")
fi
umask 077
rm -f /tmp/codex_studio_reset /tmp/codex_auth_failed /tmp/claude.txt "$RUNNER_TEMP/studio-roles-result.json" \
  "$RUNNER_TEMP/codex-before.json" "$RUNNER_TEMP/codex-studio-usage.json" "$RUNNER_TEMP/codex-measurements.json" \
  "$RUNNER_TEMP/codex-studio-events.jsonl" \
  "$RUNNER_TEMP/codex-usage-turns.jsonl"
# after a Flash run that stopped (engine/studio_run.sh), its DeepSeek and Seedream usage stays in this run's record
[ -n "${RM_KEEP_FLASH_USAGE:-}" ] || rm -f "$RUNNER_TEMP/deepseek-measurements.jsonl" "$RUNNER_TEMP/seedream-measurements.jsonl"
live=
role_server=
cleanup() {
  [ -z "$live" ] || kill "$live" 2>/dev/null || true
  [ -z "$role_server" ] || kill "$role_server" 2>/dev/null || true
  if [ "${RUNNER_ENVIRONMENT:-}" != self-hosted ]; then
    type codex_auth_keep >/dev/null 2>&1 && codex_auth_keep "$auth_home"
    rm -rf -- "$auth_home"
  fi
  if [ -n "${RM_STUDIO_ROLE_SOCKET:-}" ]; then
    rm -f -- "$RM_STUDIO_ROLE_SOCKET"
  fi
}
trap cleanup EXIT
source engine/codex_auth.sh
if [ ! -s "$auth_home/auth.json" ] || [ "${RUNNER_ENVIRONMENT:-}" != self-hosted ]; then
  codex_auth_write "$auth_home"     # a login refreshed earlier in this job, else the secret (engine/codex_auth.sh)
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
export RM_STUDIO_ROLE_SOCKET="$RUNNER_TEMP/studio-roles.sock"
rm -f -- "$RM_STUDIO_ROLE_SOCKET"
env -u GH_TOKEN python3 engine/studio_role.py serve "$RM_STUDIO_ROLE_SOCKET" "$SLUG" \
  "studio/schedule/build/$REQ.json" &
role_server=$!
unset OAUTH_SECRET KEY_SECRET CLAUDE_TOKEN_A CLAUDE_TOKEN_B DEEPSEEK_API_KEY SEEDANCE_API_KEYS
for _ in $(seq 1 30); do
  [ ! -S "$RM_STUDIO_ROLE_SOCKET" ] || break
  if ! kill -0 "$role_server" 2>/dev/null; then break; fi
  sleep 0.2
done
if [ ! -S "$RM_STUDIO_ROLE_SOCKET" ]; then
  echo 'Role server could not start.' | tee /tmp/claude.txt
  exit 1
fi
probe=(python3 engine/studio_role.py ping)
if ! env -u GH_TOKEN codex -c 'sandbox_mode="workspace-write"' -c 'sandbox_workspace_write.network_access=true' sandbox -- "${probe[@]}"; then
  echo 'Codex workspace sandbox could not start on this runner.' | tee /tmp/claude.txt
  exit 1
fi
python3 engine/studio_models.py "$CODEX_HOME" > "$RUNNER_TEMP/studio-agent-models.json"
coordinator=$(python3 -c 'import json;print(json.load(open("studio/model-routing.json"))["coordinator"])')

python3 engine/studio_prompt.py "$RUNNER_TEMP/codex-build-prompt.md" "$RUNNER_TEMP/studio-agent-models.json" codex

(
  while sleep 40; do bash engine/live_push.sh "$REQ"; done
) &
live=$!
publish_quota() {
  if python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); sys.exit(not (d.get("windows") or d.get("reason") == "login"))' "$1"; then
    bash engine/usage_push.sh "$1" usage-codex || echo 'Could not publish the Codex quota snapshot.'
  fi
}
env -u GH_TOKEN python3 engine/provider_usage.py codex "$RUNNER_TEMP/codex-before.json"
publish_quota "$RUNNER_TEMP/codex-before.json"
# Sol's quota is already spent: don't start a turn that can only fail — record the reset and let the workflow's Claude Sonnet
# fallback step (engine/claude_studio_run.sh) take the request now (editor 2026-12-07)
if reset=$(python3 engine/studio_models.py "$CODEX_HOME" --codex-exhausted "$RUNNER_TEMP/codex-before.json"); then
  printf '%s' "$reset" > /tmp/codex_studio_reset
  echo "Sol is at its usage limit until $reset — handing the build to the Claude Sonnet fallback." | tee /tmp/claude.txt
  exit 1
fi
rc=0
env -u GH_TOKEN codex -a never exec --model "$coordinator" --sandbox workspace-write \
  -c 'agents.enabled=true' -c 'sandbox_workspace_write.network_access=true' -c 'web_search="live"' \
  --json --output-last-message "$RUNNER_TEMP/codex-studio-result.md" \
  - < "$RUNNER_TEMP/codex-build-prompt.md" > "$RUNNER_TEMP/codex-studio-events.jsonl" 2> "$RUNNER_TEMP/codex-studio.err" || rc=$?
env -u GH_TOKEN python3 engine/provider_usage.py codex "$RUNNER_TEMP/codex-studio-usage.json"
publish_quota "$RUNNER_TEMP/codex-studio-usage.json"
python3 engine/carousel_usage.py "$RUNNER_TEMP" "$CODEX_HOME" "$coordinator" ||
  echo 'Could not collect Codex build analytics.'
python3 engine/studio_models.py "$CODEX_HOME" --result "$RUNNER_TEMP" "$rc"
if [ "$rc" = 0 ]; then
  python3 engine/studio_models.py "$CODEX_HOME" --verify-roles "$RUNNER_TEMP" "$REQ" "$KIND" || rc=1
fi
exit "$rc"

#!/usr/bin/env bash
# Run the studio queue prompt: Sol coordinates; Opus (poster-artist, colorist) and DeepSeek roles go through the role server.
set -euo pipefail
: "${RUNNER_TEMP:?GitHub runner temporary directory is missing}"
if [ "${RUNNER_ENVIRONMENT:-}" = self-hosted ]; then
  auth_home="$HOME/.rm-inbox-codex"
  mkdir -p "$auth_home"
else
  auth_home=$(mktemp -d "$RUNNER_TEMP/rm-codex.XXXXXX")
fi
umask 077
rm -f /tmp/codex_studio_reset /tmp/claude.txt "$RUNNER_TEMP/studio-roles-result.json" \
  "$RUNNER_TEMP/codex-before.json" "$RUNNER_TEMP/codex-studio-usage.json" "$RUNNER_TEMP/codex-measurements.json" \
  "$RUNNER_TEMP/codex-studio-events.jsonl" \
  "$RUNNER_TEMP/codex-usage-turns.jsonl" "$RUNNER_TEMP/deepseek-measurements.jsonl" "$RUNNER_TEMP/seedream-measurements.jsonl"
live=
role_server=
cleanup() {
  [ -z "$live" ] || kill "$live" 2>/dev/null || true
  [ -z "$role_server" ] || kill "$role_server" 2>/dev/null || true
  if [ "${RUNNER_ENVIRONMENT:-}" != self-hosted ]; then
    rm -rf -- "$auth_home"
  fi
  if [ -n "${RM_STUDIO_ROLE_SOCKET:-}" ]; then
    rm -f -- "$RM_STUDIO_ROLE_SOCKET"
  fi
}
trap cleanup EXIT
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

python3 - "$RUNNER_TEMP/codex-build-prompt.md" "$RUNNER_TEMP/studio-agent-models.json" <<'PY'
import json
import os
from pathlib import Path
import sys

prompt = Path("engine/prompts/build-now.md").read_text()
for key in ("SLUG", "KIND", "NOTE", "ITEM", "REQ"):
    prompt = prompt.replace("{{" + key + "}}", os.environ.get(key, ""))
request = json.loads(Path("studio/schedule/build", os.environ["REQ"] + ".json").read_text())
if request.get("origin_thread") and request.get("origin_request"):
    message = Path("studio/chat", request["origin_thread"], request["origin_request"] + ".json")
    if message.is_file():
        original = json.loads(message.read_text())
        prompt += "\n\nOriginal editor message (preserve the exact instructions):\n" + json.dumps({
            "text": original["text"],
            "attachments": [str(message.parent / name) for name in original.get("images", [])],
        }, ensure_ascii=False)
if request.get("cover_only"):
    prompt += """\n\nCOVER-ONLY REVISION. This scope overrides the full build and Fix instructions above.
Call the routed poster-artist with the full saved request and editor message. Read the existing cover
and its approved palette. Generate the artwork with Seedream using the artist’s brief and COVER-PLAYBOOK §7c. Review each named
face on the rendered poster. Run engine/poster.py render <cover-poster> --no-preview until it
passes, then run engine/carousel.py <slug> --publish-cover to deliver the revised still as slide 1.
Use only the cover-specific commands. Leave slides 2 onward, their assets and captions untouched.
If the existing carousel is waiting for a choice, revise the cover options and keep the job blocked
for the editor instead. Report success only after the revised cover is rendered and reviewed.
"""
matrix = Path(sys.argv[2]).read_text()
prefix = """Run as the Sol coordinator. The following studio instructions use
Claude Code terminology for the existing playbooks. Execute the same studio
workflow using Codex. For each named agent that a stage requires, use the matching registered
custom agent type from the model map, or the external runner specified below,
and wait for it.
Use that role's assigned model across retries. Do not use the coordinator or
a generic agent in place of a mandatory named role. Read command and skill
files from .claude when referenced. Use the usual studio render, audit, and
job ledger checkpoints. For revisions, run the roles required by the change
and the mandated reviews. When a cover selection is requested, end at the
Studio cover-options checkpoint.

"""
if True:
    sys.path.insert(0, "engine")
    from studio_models import role_definitions, role_matrix
    routes = role_matrix(role_definitions())
    for name, route in routes.items():
        if route["provider"] != "codex":
            prefix += (
                f"For the {name} role ({route['provider']} {route['model']}), use "
                f"`python3 engine/studio_role.py run {name} --brief '<the exact stage brief>'` "
                "as one shell command and wait on its session if it is still running. "
                "Preserve the slug, relevant paths and earlier decisions in the brief. "
                "Stop with the returned error if the assigned provider cannot run.\n"
            )
    prefix += (
        "The role server handles the artist's Astra fallback automatically if the Claude account pool is rate-limited. "
        "For a carousel, Opus directs both cover options, the shared palette and each downstream slide in cover-strategy.md. "
        "Include bookmark selection in that call. Reuse the strategy and approved assets on resumes and cover selects. "
        "Sol requests all new artwork from Seedream, finishes the cover and its loop, and lays out the slides. "
        "DeepSeek Flash's builder tools are reel-scoped, so Sol handles carousels. "
        "Use approved palette tokens for carousel fixes and apply literal editor-supplied colours verbatim. "
        "Standalone posters and reels use their existing role assignments. "
        "Have the appropriate reviewer inspect the builder's rendered stills before delivery.\n\n"
    )
    matrix = json.dumps(routes, indent=2)
image_rules = Path("engine/prompts/seedream-art.md").read_text()
art_direction = Path("engine/prompts/art-direction.md").read_text()
Path(sys.argv[1]).write_text(prefix + matrix + "\n\n" + prompt + "\n\n" + image_rules + "\n\n" + art_direction)
PY

(
  while sleep 40; do bash engine/live_push.sh "$REQ"; done
) &
live=$!
publish_quota() {
  if python3 -c 'import json,sys; sys.exit(not json.load(open(sys.argv[1])).get("windows"))' "$1"; then
    bash engine/usage_push.sh "$1" usage-codex || echo 'Could not publish the Codex quota snapshot.'
  fi
}
env -u GH_TOKEN python3 engine/provider_usage.py codex "$RUNNER_TEMP/codex-before.json"
publish_quota "$RUNNER_TEMP/codex-before.json"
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

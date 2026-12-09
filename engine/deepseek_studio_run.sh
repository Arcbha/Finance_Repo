#!/usr/bin/env bash
# engine/deepseek_studio_run.sh — the DeepSeek Flash coordinator (editor 2026-12-09: "lets do flash do build and keep claude only
# for words. Lets see how much we end up using claude").
#
# Claude Code runs headless as the coordinator, but its model calls go to DeepSeek Flash through engine/deepseek_proxy.py (a local
# relay that holds the key and counts tokens). Every `model: sonnet` subagent it spawns runs on Flash too. The role server
# (engine/studio_role.py) still runs the Claude roles: Opus for poster-artist + colorist, Claude Sonnet for the WORDS roles
# (storyteller, pop-wit, voice-coach — studio/model-routing.json `words`), plus Seedream / Seedance.
#
# Exit 0 = Flash finished · 3 = Flash could not start (no key, relay or API down) · anything else = Flash failed partway.
# engine/studio_run.sh hands any non-zero exit to Sol, which continues from the files on disk.
set -uo pipefail
: "${RUNNER_TEMP:?GitHub runner temporary directory is missing}"
[ -n "${DEEPSEEK_API_KEY:-}" ] || { echo "DeepSeek is not configured — Sol coordinates this run."; exit 3; }
tmp="$RUNNER_TEMP/deepseek-coordinator"; mkdir -p "$tmp"; umask 077
model=$(python3 -c 'import json;print(json.load(open("studio/model-routing.json"))["primary"]["model"])')
port=8787
role_server=; relay=; live=; snap=
cleanup() {
  for p in "$live" "$relay" "$role_server" "$snap"; do [ -z "$p" ] || kill "$p" 2>/dev/null || true; done
  [ -z "${RM_STUDIO_ROLE_SOCKET:-}" ] || rm -f -- "$RM_STUDIO_ROLE_SOCKET"
}
trap cleanup EXIT
python3 -c "import yaml" 2>/dev/null || python3 -m pip install --quiet PyYAML
rm -f /tmp/codex_studio_reset /tmp/claude.txt "$RUNNER_TEMP/studio-roles-result.json"

# DeepSeek balance before; the after-snapshot waits in a helper that keeps the key (the coordinator never gets it)
python3 engine/provider_usage.py deepseek "$tmp/before.json" >/dev/null 2>&1 || echo '{}' > "$tmp/before.json"
( k="$DEEPSEEK_API_KEY"; while [ ! -f "$tmp/done" ]; do sleep 2; done
  DEEPSEEK_API_KEY="$k" python3 engine/provider_usage.py deepseek "$tmp/after.json" >/dev/null 2>&1; touch "$tmp/after.done" ) &
snap=$!

export RM_STUDIO_ROLE_SOCKET="$RUNNER_TEMP/studio-roles.sock"
rm -f -- "$RM_STUDIO_ROLE_SOCKET"
env -u GH_TOKEN python3 engine/studio_role.py serve "$RM_STUDIO_ROLE_SOCKET" "$SLUG" "studio/schedule/build/$REQ.json" &
role_server=$!
env -u GH_TOKEN DEEPSEEK_API_KEY="$DEEPSEEK_API_KEY" python3 engine/deepseek_proxy.py "$port" "$tmp/usage.json" &
relay=$!
unset OAUTH_SECRET KEY_SECRET CLAUDE_TOKEN_A CLAUDE_TOKEN_B DEEPSEEK_API_KEY SEEDANCE_API_KEYS CODEX_AUTH_JSON \
      CLAUDE_CODE_OAUTH_TOKEN ANTHROPIC_API_KEY
for _ in $(seq 1 30); do [ -S "$RM_STUDIO_ROLE_SOCKET" ] && break; sleep 0.2; done
[ -S "$RM_STUDIO_ROLE_SOCKET" ] || { echo 'Role server could not start.' | tee /tmp/claude.txt; exit 3; }

# preflight: one tiny message through the relay — if DeepSeek won't answer, Sol takes the run at once
ok=
for _ in 1 2 3 4 5; do
  code=$(curl -s -o "$tmp/preflight.json" -w '%{http_code}' -X POST "http://127.0.0.1:$port/v1/messages" \
    -H 'content-type: application/json' -H 'anthropic-version: 2023-06-01' \
    -d "{\"model\":\"$model\",\"max_tokens\":8,\"messages\":[{\"role\":\"user\",\"content\":\"ok\"}]}" || true)
  [ "$code" = 200 ] && ok=1 && break; sleep 2
done
[ -n "$ok" ] || { echo "DeepSeek Flash did not answer (HTTP ${code:-none}) — Sol coordinates this run." | tee /tmp/claude.txt; exit 3; }

python3 engine/studio_prompt.py "$tmp/prompt.md" /dev/null deepseek
( while sleep 40; do bash engine/live_push.sh "$REQ"; done ) &
live=$!

started=$(date -d "${RM_RUN_START:-now}" +%s 2>/dev/null || date +%s)
budget=$(( started + 125*60 - $(date +%s) )); [ "$budget" -lt 600 ] && budget=600
rc=0
# every model alias (the coordinator, sonnet/haiku subagents, background helpers) → Flash; the relay rewrites the model anyway
ANTHROPIC_BASE_URL="http://127.0.0.1:$port" ANTHROPIC_AUTH_TOKEN=relay ANTHROPIC_MODEL="$model" \
ANTHROPIC_DEFAULT_SONNET_MODEL="$model" ANTHROPIC_DEFAULT_OPUS_MODEL="$model" ANTHROPIC_DEFAULT_HAIKU_MODEL="$model" \
ANTHROPIC_SMALL_FAST_MODEL="$model" CLAUDE_CODE_SUBAGENT_MODEL="$model" CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1 \
CLAUDE_CODE_AUTO_COMPACT_WINDOW=150000 CLAUDE_AUTOCOMPACT_PCT_OVERRIDE=70 \
  timeout --kill-after=30 "$budget" claude -p "$(cat "$tmp/prompt.md")" --permission-mode acceptEdits --output-format json \
    --allowedTools Read Write Edit Glob Grep WebFetch Agent Task Skill Bash \
    > "$tmp/out.json" 2> "$tmp/err.txt" || rc=$?
python3 -c "import json,sys;print((json.load(open(sys.argv[1])).get('result') or '')[-400:])" "$tmp/out.json" > /tmp/claude.txt 2>/dev/null \
  || tail -c 400 "$tmp/err.txt" > /tmp/claude.txt

# the coordinator's usage → deepseek-measurements.jsonl (carousel_usage.py puts it in the run's analytics, role "coordinator")
touch "$tmp/done"; for _ in $(seq 1 20); do [ -f "$tmp/after.done" ] && break; sleep 1; done
python3 - "$tmp" "$RUNNER_TEMP/deepseek-measurements.jsonl" <<'PY' || echo 'Could not record the Flash coordinator usage.'
import json, sys
from pathlib import Path
sys.path.insert(0, "engine")
from carousel_usage import deepseek_measurement
tmp = Path(sys.argv[1])
read = lambda n: json.loads((tmp / n).read_text()) if (tmp / n).is_file() else {}
u = read("usage.json")
row = {**deepseek_measurement(read("before.json"), read("after.json"),
                              sum(int(u.get(k) or 0) for k in ("input", "output", "cache_read", "cache_write")) or None),
       "role": "coordinator", "requests": u.get("requests"),
       "detail": {k: u.get(k) for k in ("input", "output", "cache_read", "cache_write")}}
with open(sys.argv[2], "a") as f:
    f.write(json.dumps(row) + "\n")
print(f"Flash coordinator: {row['tokens']} tokens over {row['requests']} calls, spend {row['spend']} {row['currency'] or ''}")
PY

if [ "$rc" -eq 0 ]; then
  python3 engine/studio_models.py /tmp --verify-roles "$RUNNER_TEMP" "$REQ" "$KIND" || rc=1
fi
[ "$rc" -eq 0 ] && echo "DeepSeek Flash coordinated the run (words by Claude)." | tee /tmp/coordinator_used_flash
exit "$rc"

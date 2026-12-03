#!/usr/bin/env bash
# Run the normal Build now prompt and built-in studio agents using DeepSeek.
# Codex supplies the editorial brief on the first post-market run.
set -euo pipefail
: "${DEEPSEEK_API_KEY:?DeepSeek key is missing}"
: "${RUNNER_TEMP:?GitHub runner temporary directory is missing}"
brief="studio/carousels/$SLUG/codex-editorial-brief.md"
python3 - "$RUNNER_TEMP/build-prompt.md" <<'PY'
import os
from pathlib import Path
import sys

prompt = Path("engine/prompts/build-now.md").read_text()
for key in ("SLUG", "KIND", "NOTE", "ITEM", "REQ"):
    prompt = prompt.replace("{{" + key + "}}", os.environ.get(key, ""))
Path(sys.argv[1]).write_text(prompt)
PY
if [ "$KIND" = postmarket ] && [ ! -s "$brief" ]; then
  : "${CODEX_AUTH_JSON:?Codex login secret is missing}"
  npm install --global @openai/codex >/dev/null
  auth_home=$(mktemp -d "$RUNNER_TEMP/rm-codex.XXXXXX")
  umask 077
  printf '%s' "$CODEX_AUTH_JSON" > "$auth_home/auth.json"
  printf '%s\n' 'cli_auth_credentials_store = "file"' > "$auth_home/config.toml"
  unset CODEX_AUTH_JSON
  market_date=${SLUG#postmarket-}
  timeout 150 python3 engine/morning.py gather --date "$market_date" --session post > "$RUNNER_TEMP/market-gather.log" 2>&1 || true
  mkdir -p "$(dirname "$brief")"
  {
    printf 'Write an editorial decision brief for The Rupee Magazine on the %s Indian post-market carousel.\n' "$market_date"
    cat <<'PROMPT'
Use the attached candidate digest as leads. Flag stale, conflicting, or
intraday figures. Propose a verifying-source checklist, a defensible story
angle, and two cover ideas. Use no tools. The post-market and carousel
rules, sourcing, artwork gates, and approving agents still apply.
Return concise Markdown. Keep publication facts separate from hypotheses.
PROMPT
    candidate="news/morning/$market_date/post-candidates.md"
    if [ -s "$candidate" ]; then tail -c 16000 "$candidate"; fi
  } > "$RUNNER_TEMP/codex-postmarket-prompt.md"
  env -u GH_TOKEN -u DEEPSEEK_API_KEY CODEX_HOME="$auth_home" \
    python3 engine/provider_usage.py codex "$RUNNER_TEMP/codex-before.json"
  if ! env -u GH_TOKEN -u DEEPSEEK_API_KEY CODEX_HOME="$auth_home" \
    timeout 180 codex exec --model gpt-6.2-sol -c model_reasoning_effort=low --ephemeral \
    --sandbox read-only --output-last-message "$RUNNER_TEMP/codex-editorial-brief.md" \
    - < "$RUNNER_TEMP/codex-postmarket-prompt.md" > "$RUNNER_TEMP/codex-postmarket.log" 2>&1 ||
    [ ! -s "$RUNNER_TEMP/codex-editorial-brief.md" ]; then
    echo 'Codex Sol could not complete the editorial brief.' | tee /tmp/claude.txt
    exit 1
  fi
  cp "$RUNNER_TEMP/codex-editorial-brief.md" "$brief"
  env -u GH_TOKEN -u DEEPSEEK_API_KEY CODEX_HOME="$auth_home" \
    python3 engine/provider_usage.py codex "$RUNNER_TEMP/codex-after.json"
  if python3 -c 'import json,sys; sys.exit(not json.load(open(sys.argv[1])).get("windows"))' "$RUNNER_TEMP/codex-after.json"; then
    bash engine/usage_push.sh "$RUNNER_TEMP/codex-after.json" usage-codex ||
      echo 'Could not publish the Codex quota snapshot.'
  fi
fi
unset CODEX_AUTH_JSON

printf '\nProvider trial: read %s for Codex Sol editorial input when present. Use it as leads only. Follow the normal job, cover-choice, artwork, audit and review rules.\n' "$brief" >> "$RUNNER_TEMP/build-prompt.md"
(
  while sleep 40; do bash engine/live_push.sh "$REQ"; done
) &
live=$!
trap 'kill "$live" 2>/dev/null || true' EXIT

python3 engine/provider_usage.py deepseek "$RUNNER_TEMP/legacy-deepseek-before.json"
export ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic
export ANTHROPIC_AUTH_TOKEN="$DEEPSEEK_API_KEY"
export ANTHROPIC_MODEL='deepseek-flash[1m]'
export ANTHROPIC_DEFAULT_OPUS_MODEL='deepseek-flash[1m]'
export ANTHROPIC_DEFAULT_SONNET_MODEL='deepseek-flash[1m]'
export ANTHROPIC_DEFAULT_HAIKU_MODEL=deepseek-flash
export CLAUDE_CODE_SUBAGENT_MODEL=deepseek-flash
export CLAUDE_CODE_EFFORT_LEVEL=medium
export CLAUDE_CODE_AUTO_COMPACT_WINDOW=786432
export DISABLE_NONESSENTIAL_MODEL_CALLS=1
unset DEEPSEEK_API_KEY ANTHROPIC_API_KEY CLAUDE_CODE_OAUTH_TOKEN

env -u GH_TOKEN claude -p "$(cat "$RUNNER_TEMP/build-prompt.md")" \
  --permission-mode acceptEdits --output-format json \
  --allowedTools Read Write Edit Glob Grep WebFetch WebSearch Agent Skill TodoWrite \
  "Bash(python3:*)" "Bash(python:*)" "Bash(node:*)" "Bash(npm run:*)" "Bash(ffmpeg:*)" "Bash(ffprobe:*)" \
  "Bash(ls:*)" "Bash(cat:*)" "Bash(head:*)" "Bash(tail:*)" "Bash(wc:*)" "Bash(mkdir:*)" "Bash(cp:*)" "Bash(mv:*)" \
  "Bash(rm:*)" "Bash(find:*)" "Bash(grep:*)" "Bash(curl:*)" "Bash(git status:*)" "Bash(git add:*)" "Bash(git commit:*)" \
  > "$RUNNER_TEMP/deepseek-build.json" 2> "$RUNNER_TEMP/deepseek-build.err" || rc=$?
DEEPSEEK_API_KEY="$ANTHROPIC_AUTH_TOKEN" python3 engine/provider_usage.py deepseek "$RUNNER_TEMP/legacy-deepseek-after.json"
python3 engine/claude_cost.py text "$RUNNER_TEMP/deepseek-build.json" > /tmp/claude.txt
if [ "${rc:-0}" -ne 0 ]; then
  tail -c 400 "$RUNNER_TEMP/deepseek-build.err" >> /tmp/claude.txt
fi
exit "${rc:-0}"

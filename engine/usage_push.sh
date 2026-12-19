#!/usr/bin/env bash
# engine/usage_push.sh — force-push studio/usage.json (engine/claude_usage.py) as the single commit of the `usage` branch, so
# RM Inbox can show each Claude account's usage left without adding commits to main. Needs GH_TOKEN and GITHUB_REPOSITORY.
set -u
FILE=${1:-studio/usage.json}
BRANCH=${2:-usage}
case "$BRANCH" in usage|usage-codex|usage-deepseek|usage-byteplus) ;; *) exit 2 ;; esac
[ -f "$FILE" ] || exit 0
D=$(mktemp -d)
git -C "$D" init -q && git -C "$D" checkout -q --orphan "$BRANCH"
git -C "$D" config user.name "rm-studio[bot]"; git -C "$D" config user.email "rm-studio-bot@users.noreply.github.com"
cp "$FILE" "$D/usage.json"
git -C "$D" add usage.json && git -C "$D" commit -q -m "usage"
git -C "$D" push -q -f "https://x-access-token:${GH_TOKEN}@github.com/${GITHUB_REPOSITORY}" "$BRANCH:$BRANCH" 2>/dev/null
STATUS=$?
rm -rf "$D"
if [ "$BRANCH" = usage ]; then exit 0; fi
exit "$STATUS"

#!/usr/bin/env bash
# engine/live_push.sh <request id> — write studio/live.json (engine/build_now.py live) and force-push it as the single commit
# of the `live` branch, so RM Inbox's live bar can poll it without adding commits to main (editor 2026-11-26: "a simple
# ongoing rendering bar … what agents are working and what they are building"). Needs GH_TOKEN and GITHUB_REPOSITORY.
set -u
python3 engine/build_now.py live "${1:-}" >/dev/null 2>&1 || exit 0
D=/tmp/livegit
if [ ! -d "$D/.git" ]; then
  mkdir -p "$D" && git -C "$D" init -q && git -C "$D" checkout -q --orphan live
  git -C "$D" config user.name "rm-studio[bot]"; git -C "$D" config user.email "rm-studio-bot@users.noreply.github.com"
fi
cp studio/live.json "$D/live.json"
git -C "$D" add live.json
git -C "$D" commit -q --amend -m "live" 2>/dev/null || git -C "$D" commit -q -m "live"
git -C "$D" push -q -f "https://x-access-token:${GH_TOKEN}@github.com/${GITHUB_REPOSITORY}" live:live 2>/dev/null || true

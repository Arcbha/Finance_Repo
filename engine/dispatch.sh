#!/usr/bin/env bash
# Start a workflow and never give up on the first GitHub error (E-088, 2026-12-02: build-now's dispatch got HTTP 500 at
# 08:53 IST, nothing retried, and the editor's fix sat in the queue for 90 min).
#   bash engine/dispatch.sh <workflow.yml> [why]     needs GH_TOKEN (workflow token with actions: write) + GITHUB_REPOSITORY
# Tries 6 times over ~3 min. Never fails the calling job: a request it can't start is picked up by the next watchdog
# (every automerge / schedule / chat / build-now run re-checks the queues with `more`).
wf="$1"; why="${2:-}"
repo="${GITHUB_REPOSITORY:-Arcbha/Finance_Repo}"
for d in 0 5 10 20 40 80; do
  sleep "$d"
  if out=$(gh workflow run "$wf" --ref main -R "$repo" 2>&1); then
    echo "started $wf${why:+ — $why}"
    [ -n "$GITHUB_STEP_SUMMARY" ] && echo "### $wf started${why:+ — $why}" >> "$GITHUB_STEP_SUMMARY"
    exit 0
  fi
  echo "could not start $wf: $out — retrying"
done
echo "::warning::could not start $wf after 6 tries — the next watchdog run will"
[ -n "$GITHUB_STEP_SUMMARY" ] && echo "### $wf NOT started (GitHub kept refusing) — the next watchdog run retries" >> "$GITHUB_STEP_SUMMARY"
exit 0

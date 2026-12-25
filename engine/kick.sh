#!/usr/bin/env bash
# engine/kick.sh — the second clock for scheduled posts (E-057, editor 2026-11-27: "it's a simple instruction").
# GitHub drops most cron events of .github/workflows/schedule.yml (27 Nov: 2 runs out of ~20; the 07:00 and 15:20 timers
# never fired), so claude.ai scheduled tasks (RM kick · 07:02 / 15:22 / 18:32 / 19:32 IST Mon–Fri, 11:32 / 12:32 IST every day — ids in studio/schedule/scheduler.json) run
# this too. It does exactly what schedule.yml does — queue every due run for build-now — and lands it on a claude/ branch
# whose commit starts "schedule: kick"; the automerge Action merges that into main and starts build-now.
# Safe to run any time and any number of times: a run already queued has studio/schedule/runs/<date>-<id>.json.
set -euo pipefail
main() {   # whole body parsed before the checkout below can rewrite this file
cd "$(git rev-parse --show-toplevel)"
export TZ=Asia/Kolkata
branch=$(git rev-parse --abbrev-ref HEAD)
case "$branch" in claude/*) ;; *) branch="claude/kick-$(date +%Y%m%d-%H%M)";; esac
git fetch -q origin main
git checkout -q -B "$branch" FETCH_HEAD
python3 engine/schedule.py ingest
out=$(python3 engine/schedule.py github-queue)
echo "$out"
n=$(sed -n 's/^QUEUED //p' <<<"$out")
python3 engine/schedule.py missed || true
# chat runs that stopped (usage limit, closed chat) → a build-now "continue" request each (editor 2026-11-28)
python3 engine/jobs.py reap 2>/dev/null || true   # stale dated jobs (> 3 days) die: never retried (E-115)
# E-330: a failed branch scan exits 3 with an ::error:: line; the kick goes on with the due runs and its last line (the RM kick's
# reply) says no stopped chat was checked, instead of stopping here or reading the failure as "nothing stopped"
scan=""
c=$(python3 engine/jobs.py autoqueue | tee /dev/stderr | sed -n 's/^QUEUED //p') || { c=0; scan=" · ✗ stopped chats NOT checked (branch scan failed)"; }
n=$(( ${n:-0} + ${c:-0} ))
# requests parked at a usage limit whose reset has passed, or pending ones whose start was lost: nudge the oldest so the
# commit below lands on main and automerge starts build-now (smart switching, editor 2026-11-27)
w=$(python3 -c "import sys,json;sys.path.insert(0,'engine');import build_now as b;from datetime import datetime;w=b.waiting()
if w:
    j=json.loads(w[0].read_text());j['kicked_at']=datetime.now().astimezone().isoformat(timespec='seconds');w[0].write_text(json.dumps(j,indent=2)+'\\n');print(w[0].stem)")
[ -n "$w" ] && echo "KICK nudged $w" && n=$(( ${n:-0} + 1 ))
# the day's top 20 Coolors trending palettes → studio/palettes/library.json, once a day (editor 2026-11-29: "everyday it should
# go on coolers website … download top 20 trending palettes and save it"). This cloud session reaches Coolors; GitHub runners time out.
pal=$(timeout 240 python3 engine/palette_seeds.py daily 2>/dev/null | tail -1 || true)
echo "${pal:-✗ palettes daily · no answer}"
# every 3 days: sources working, fresh palettes arriving, no source over/under its share (editor 2026-11-29); skips in between
aud=$(timeout 120 python3 engine/palette_seeds.py audit 2>/dev/null | tail -1 || true)
echo "${aud:-✗ palette audit · no answer}"
p=0; [ -n "$(git status --porcelain studio/palettes)" ] && p=1
if { [ "${n:-0}" = "0" ] || [ -z "$(git status --porcelain studio/schedule studio/artwork news/deepdive studio/jobs)" ]; } && [ "$p" = "0" ]; then
  echo "KICK nothing due${scan}"; exit 0
fi
git add -A studio/schedule studio/artwork news/deepdive studio/palettes studio/jobs
if [ "${n:-0}" = "0" ]; then git commit -q -m "schedule: kick — palettes $(date +%F)"
else git commit -q -m "schedule: kick — ${n} run(s) queued for build-now"; fi
ok=""
for i in 1 2 3 4; do git push -q -u origin "HEAD:$branch" && ok=1 && break; sleep $((i*4)); done
if [ -z "$ok" ]; then branch="claude/kick-$(date +%Y%m%d-%H%M%S)"; git push -q -u origin "HEAD:$branch"; fi
if [ "${n:-0}" = "0" ]; then echo "KICK palettes saved on $branch — automerge lands it on main${scan}"
else echo "KICK queued ${n} on $branch — automerge lands it on main and starts build-now${scan}"; fi
}
main "$@"; exit

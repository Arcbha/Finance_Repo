#!/usr/bin/env bash
# Queue every cover auto-pick / stall retry that fell due (jobs.py pickdue) and push it to main. Prints QUEUED <n>.
#   bash engine/pickdue_push.sh        needs GH_TOKEN (contents: write) + GITHUB_REPOSITORY; used by build-now's gate and cover-timer
n=$(python3 engine/jobs.py pickdue | tee /dev/stderr | sed -n 's/^QUEUED //p')
echo "QUEUED ${n:-0}"
[ "${n:-0}" -gt 0 ] || exit 0
git config user.name  "rm-scheduler[bot]"; git config user.email "rm-scheduler-bot@users.noreply.github.com"
git add -A studio/schedule/build studio/jobs
git diff --cached --quiet && exit 0
git commit -q -m "schedule: ${n} cover pick / stall retry queued for build-now"
url="https://x-access-token:${GH_TOKEN}@github.com/${GITHUB_REPOSITORY:-Arcbha/Finance_Repo}"
for i in 1 2 3 4; do
  git push -q "$url" HEAD:main && exit 0
  git pull -q --rebase "$url" main; sleep $((i*3))
done
exit 1

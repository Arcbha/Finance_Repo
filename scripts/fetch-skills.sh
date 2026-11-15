#!/usr/bin/env bash
# Official Remotion agent skills (github.com/remotion-dev/skills) for the Remotion line (src/ds, reels/<slug>/Reel.tsx).
# The repo has no licence file, so it is fetched per machine, not committed: .claude/skills/remotion-* is git-ignored.
# Use: npm run skills:remotion   (re-run to update)
set -euo pipefail
cd "$(dirname "$0")/.."
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
git clone -q --depth 1 https://github.com/remotion-dev/skills.git "$tmp/skills"
for s in remotion-best-practices; do   # the router skill — it carries every other Remotion skill inside it
  [ -d "$tmp/skills/skills/$s" ] || continue
  rm -rf ".claude/skills/$s"; cp -r "$tmp/skills/skills/$s" ".claude/skills/$s"; echo "✓ .claude/skills/$s"
done

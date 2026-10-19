---
description: Studio weekly — learner re-reads the journal, merges PLAYBOOK rules, recalibrates audit targets from exemplars, ranks engine requests
---
Weekly maintenance. This is the only command that reads the whole journal.

1. Run the **learner** agent: "/consolidate".
2. Show:
   - The PLAYBOOK changes: rules firmed, demoted and new, one line each with their evidence counts. Also the line count, which must be ≤ 150.
   - The audit targets, old → new. If there are fewer than 3 exemplars, say "unchanged (n exemplars)".
   - The top 3 engine requests from `studio/requests.md`, with evidence counts. These are Claude Code jobs; offer to build the first one.
   - The tokens used.
3. `npm run save -- "consolidate <date>"`.

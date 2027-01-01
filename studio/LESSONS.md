# Lessons from failed audits — read before you build

Written by `engine/audit_learn.py review` after every audit (editor 2026-12-08). Each lesson is a check that failed in
≥ 3 of the last 10 posts. Before the first render, check your post against each one, and when it fails
try the fix that cleared it before. A lesson retires by itself after it stops failing. Generated: never hand-edit;
the editor's rules stay in PLAYBOOK / AGENTS.md.

## Loop gates — failed in 3 of the last 10 posts
- **Needs:** every ✓ line of poster.py loop
- **Last seen:** evening-2027-01-01-v5 — loop.json ok=false
- **Cleared before** on evening-2026-12-27-v3-cover by changing: `motion.free` → True
- **Cleared before** on evening-2027-01-01-v5-cover by changing: `motion.cut`; `motion.free` → True; `motion.refusals[0]`

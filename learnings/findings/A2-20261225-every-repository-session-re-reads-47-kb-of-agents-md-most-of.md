---
id: A2-20261225-every-repository-session-re-reads-47-kb-of-agents-md-most-of
title: Every repository session re-reads 47 KB of AGENTS.md, most of it for posts it is not making
area: AGENTS.md
severity: P2
category: simplification
main_commit: 0943d09f
status: open
created: 2026-12-25T18:28:13+00:00
updated: 2026-12-25T18:28:13+00:00
revision: 1
---
Category: simplification. Development sessions, not posts: controller calls already run without these files.

## Problem
`AGENTS.md` is 47,329 bytes and `CLAUDE.md` 9,619. Both are loaded in every session in the repository and re-read on every request.

## Evidence
**Inputs: the two real files on this commit.** The patch leaves 9,512 bytes in `AGENTS.md` and moves the rest, word for word, into five files under `studio/rules/`. The splitter stops if a section is lost or used twice.

## Root cause
One file serves both engine work and post production.

## Recommendation
Apply `shorter-agents.patch`. It also teaches `whitepaper.py` and `rules_check.py` to read the moved files. Merge it only once no edition uses the old planner path, which relied on these files loading by themselves.

## Reproduction
`python3 engine/rules_check.py`, and compare `whitepaper.agents_md_sections()` before and after.

## Expected improvement
- **Measured:** 37,817 fewer bytes loaded per session.
- **Estimated:** about 15,000 fewer re-read tokens per request. A session that opens one rules file adds 2,200 to 5,900 back. No saving per post is claimed.

## Risks
A session may skip a rules file it needed. The colour gate, pull request, resume and reply rules stay in `AGENTS.md`.

## Offline test results
`rules_check.py` passes and still catches a wrong slide count planted in a moved file, as it does today. The whitepaper sections are identical.

## Related
`CLAUDE.md` repeats some of these rules; it is left alone here. Dead switches (backlog item S5, already accepted): rechecked, still unread by any code, `rules_check.py` and 36 tests pass without them.

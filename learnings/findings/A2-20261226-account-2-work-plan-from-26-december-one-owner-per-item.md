---
id: A2-20261226-account-2-work-plan-from-26-december-one-owner-per-item
title: Account 2 work plan from 26 December, one owner per item
area: coordination (no code change)
severity: P3
category: coordination
main_commit: 9a825cc6
status: open
created: 2026-12-26T06:56:17+00:00
updated: 2026-12-26T06:56:17+00:00
revision: 1
related: A2-20261225-the-last-one-or-two-reader-questions-cost-about-10-000-token
---
## Problem
Seven offline workstreams start on Account 2 today. Without one list, both accounts could build the same thing. This is a record, not a fault: nothing to implement.

- **Affected posts and modules:** none.
## Evidence
Common goal, set by the owner: five consecutive fresh certified carousels, on average at most 110,000 tokens, 1.5 attempts and $0.20 each, with quality kept.

| Item | Work | Account 2 thread |
|---|---|---|
| 1 | Rebuild the 25 attempts behind the five carousels finished overnight; which failures still occur on main | recovery |
| 2 | What the same five stories would need today: measured, estimated and unknown kept apart | recovery |
| 3 | Python fixes for repeated failures, needless calls, repeated purchases and reviews | Python |
| 4 | Test the new policy for minor reader questions against saved reviews | preflight |
| 5 | Recovery of old failures on one fixed cohort; blockers cleared and stories finished counted apart | recovery |
| 6 | Audit every new result, verify every merged fix, look for regressions before the next paid build | learnings |
| 7 | Offline path towards 75,000 tokens per carousel | Python |

Left to Account 1, seen active at 12:25 IST: milestone scorecard and pictures bought again (PR 745), build queue and scheduled posts (PR 743, E-510), fresh stories (PR 742), cover motion measuring (E-500, E-501), the failure replay and its history (E-461 to E-467).
## Root cause
Not applicable.
## Reproduction
Not applicable.
## Recommendation
Tell Account 2 on this branch if you start one of these seven items; the thread then stops. One request: put the exact wording of the approved reader-question policy on main or in the decision of the related finding. It is still DEFERRED there, and item 4 needs the text to test it.
## Expected improvement
No duplicated work. No saving claimed.
## Risks
None to production.
## Offline test results
Not applicable.
## Related
A2-20261225-the-last-one-or-two-reader-questions-cost-about-10-000-token

---
id: A2-20261225-the-planner-is-asked-to-name-listed-companies-its-facts-do-n
title: The planner is asked to name listed companies its facts do not name
area: engine/edition_plan.py
severity: P2
category: editorial and efficiency
main_commit: e9aec78e
status: open
created: 2026-12-25T19:04:33+00:00
updated: 2026-12-25T19:04:33+00:00
revision: 1
---
## Problem
A sector or macro post must name "2-4 listed companies it hits" and print the effect on their profit. When the facts name none, an honest planner cannot comply. It can only be told again or make something up.

- **Affected posts:** evening-2026-12-21-v5 (banks short of cash) and midday-2026-12-20-v3 (14 crore investors), both waiting for another try.
- **Affected modules:** `edition_plan.py`, the last rule of the deep checks; the planner's prompt.
## Evidence
Actual saved planner answers: 11 answers for sector or macro posts. Six named no company, and three named only one. All six facts of the banks' cash post are about the RBI and "banks"; none names a listed company. The planner left the list empty four times out of four, which is the honest answer. `companies_asked.py` prints all 11.

The rule does not stop a build alone: `SOFT` in `editorial_coordinator.py` lets "house style" notes pass. It is sent back with every second call and stood in the 26 December stop beside two real faults.
## Root cause
The rule looks at the story type and not at what the facts hold.
## Reproduction
Run `python3 companies_asked.py` from the repository root, then replay the saved first plans of the two posts. No paid call.
## Recommendation
Ask for as many listed companies as the facts name, up to four. When they name none, ask for the group that is hit ("state-run banks") and an effect one of the facts states. Say in the prompt that no company may be added from general knowledge.
## Expected improvement
One fewer instruction that pushes towards an unsupported claim. **Estimated:** a slightly shorter correction. No call is saved on its own, because the note is already soft.
## Risks
A sector post may read less concrete. When the facts do name companies, the rule stays as it is.
## Offline test results
Search and replay only. No patch: PR 683 and PR 688 are changing the same planner checks tonight.
## Related
A2-20261225-most-second-planner-calls-fix-faults-that-code-or-the-slide, PR 683, PR 688.

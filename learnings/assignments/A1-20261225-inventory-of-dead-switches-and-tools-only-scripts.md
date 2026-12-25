---
id: A1-20261225-inventory-of-dead-switches-and-tools-only-scripts
title: Inventory of dead switches and tools-only scripts
area: studio/model-routing.json
severity: P3
main_commit: 0e16b149
status: open
created: 2026-12-25T18:16:44+00:00
---
## Problem
studio/model-routing.json carries switches that no longer decide anything (0_budget, 1_repair_engine, the empty 2_slide_build list, and possibly others), and engine/ mixes production modules with one-off tools. Each dead switch is read and reasoned about on every change.

## Context
Switches are read through post_budget.phase_on and the budget block (`phases`, `phase_slugs`). RM Inbox also reads this file. A planned simplification moves editions to one settings profile later; this item is only the inventory.

## Acceptance
A list of every switch with: where it is read in code, whether any path still depends on it, and safe-to-delete yes or no with evidence. A list of engine/ scripts no production path imports or runs (from workflows, build_now, produce, kick.sh). A proposed patch removing only those proven dead, with the full test suite passing.

## Limits
Nothing live changes behaviour. Keep anything RM Inbox reads until its reader is confirmed. Don't touch the validation lists.

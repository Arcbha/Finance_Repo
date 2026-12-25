---
id: A1-20261225-step-rows-miss-model-calls-that-the-receipts-count
title: Step rows miss model calls that the receipts count
area: engine/run_report.py
severity: P2
main_commit: 0e16b149
status: open
created: 2026-12-25T18:16:39+00:00
---
## Problem
Per-stage token figures come from step rows (steps.jsonl); per-post totals come from receipts (studio/model-usage/*.json). They disagree: some calls are in the receipts but not in any step row, so stage breakdowns understate where tokens went.

## Context
midday-2026-12-21-v2: receipts 662,840 tokens against 542,875 in step rows. Missing: DeepSeek facts and slide-words calls absent from rows; three Sonnet review runs short by about 23K, 13K and 17K. Receipts are the source of truth for totals (engine/token_ledger.py). Fixtures: engine/fixtures/tokens.

## Acceptance
A reconciliation report (free, from saved files) that lists, per build, each receipt measurement with no matching step row and why, plus a fix so new builds write a row for every metered call. On the fixture post the unexplained gap is zero or each remaining token is named. engine/test_token_ledger.py and engine/test_post_cost.py still pass.

## Limits
Receipts stay the only source for totals and dollars; nothing is counted twice. No change to how builds call models.

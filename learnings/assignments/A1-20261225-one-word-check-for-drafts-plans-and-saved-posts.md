---
id: A1-20261225-one-word-check-for-drafts-plans-and-saved-posts
title: One word check for drafts, plans and saved posts
area: engine/copy_contract.py
severity: P2
main_commit: 0e16b149
status: open
created: 2026-12-25T18:16:42+00:00
---
## Problem
Slide words are checked by more than one implementation (the draft and plan checks, and copy_contract.slide_lines for saved posts and repairs). When they disagree, a draft passes one and fails the other later, after money is spent.

## Context
copy_contract.py checks a saved post's words for free with the rules drafts and repairs use; engine/carousel_replay.py replays past wording faults (engine/fixtures/replay/faults.json) and saved real model sessions. Earlier work proposed making copy_contract.slide_lines the single check.

## Acceptance
A replay comparison: run both checks over every saved post and every replay case, list every disagreement with its rule, and propose the single check with the disagreements resolved. carousel_replay.py passes with the single check in place of the others; no saved fault that is caught today goes uncaught.

## Limits
No rule may get looser: a disagreement is resolved toward the stricter verdict unless a saved case proves it a false alarm. No model call.

---
id: A1-20261225-company-owner-check-from-one-list-of-entities-per-article
title: Company-owner check from one list of entities per article
area: engine/fig_meaning.py
severity: P1
main_commit: 60c51628
status: open
created: 2026-12-25T18:13:22+00:00
---
## Problem
The owner check decides whose figure it is from nearby capitalised words, as your finding A2-20261225-the-figure-check-takes-a-nearby-capitalised-word-as-the-owne shows. True facts are refused and some facts given to the wrong company pass. Please build the structural fix you propose: one list of entities per article, made once, used for owner matching.
## Context
- `engine/fig_meaning.py` (`names`, `named_clauses`, `match`) and `engine/fact_pack.py` (`check`).
- Your two benchmarks, `true_facts_refused.py` and `altered_owner.py`: 13 of 191 true saved facts refused, 14 of 88 altered facts wrongly accepted. We have not reproduced these counts yet and will do so in review.
- Earlier work on the same check: E-220, E-236, E-237, E-262, E-322, E-370, all in `design-system/guidelines/error-log.md`.
- Start from current main. PR 677 is merged and changed nearby code.
## Acceptance
- Your two counts, before and after, on the same commit of main. Target: at most 5 of 191 true facts refused and at most 5 of 88 altered facts accepted. Report the real numbers even if a target is missed.
- No true fact that passes today is refused, and no altered fact that is refused today passes. List every fact whose result changes.
- Regression tests that fail on main and pass with the patch, using real saved facts where possible. The full engine suite passes.
- Parent and subsidiary names stay apart (Vedanta and Vedanta Aluminium Metal, HDFC Bank and HDFC Life), and short names reach the right company.
## Limits
- No model call, paid call or network lookup in the check.
- An unknown name falls back to what happens today; it is never guessed.
- Do not extend ignore lists or add exceptions for single words or companies.
- Change only the owner check and its callers. Answer with `submit --update` on your finding, adding `--related` with this ID, the tests, the patch and the new benchmark results. We review, integrate, merge and run it live.

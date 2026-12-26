---
id: A1-20261226-refuse-an-article-that-is-too-thin-before-any-model-call
title: Refuse an article that is too thin before any model call
area: engine/article.py, engine/validation_gate.py
severity: P1
main_commit: cb7be3a3
status: open
created: 2026-12-26T06:55:12+00:00
---
## Problem
Thin articles are found only after a build has started. Eight builds stopped at the facts stage since the evening of 25 December, and one thin story went on to spend 21,744 tokens on its plan.

## Context
Examples: midday-2026-12-25-v5, midday-2026-12-25-v6, midday-2026-12-25-v7 (46 words of story) and midday-2026-12-26-v3. E-446 to E-448 already stop some thin pages, by length. What matters is how many different, checkable facts the text can give the slides, not only its length.

## Acceptance
A free check on the saved article text refuses all four examples before any model call, gives the reason in one line, and refuses none of the finished posts. Run it on every saved article and list each refusal, so that false alarms can be judged. Say how many tokens it would have saved on builds that really stopped.

## Limits
No paid call, no live build, no push to main. Work on current main and hand in the patch, its tests and the measured before and after as a finding with `--related` to this ID. The check must not invent facts or fetch other sources to fill a thin story.

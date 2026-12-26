---
id: A2-20261226-two-false-refusals-bought-a-second-cover-call-a-comma-after
title: Two false refusals bought a second cover call, a comma after a figure and a filing read as no event
area: engine/creative_director.py, engine/cover_build.py, engine/poster.py
severity: P1
main_commit: 5d914cf6
status: open
created: 2026-12-26T07:11:13+00:00
updated: 2026-12-26T07:11:27+00:00
revision: 2
related: A1-20261226-split-the-opus-cover-request-and-measure-a-smaller-one
---
## Problem
Three of the last builds bought a second Opus request of about 9,000 to 9,600 tokens. Two of those three requests answered a false refusal. The third, a font weight, is already settled on main.

## Evidence
- midday-2026-12-24-v2 (Bosch): "rebounds to ₹3,000, still down over 6%" was refused as "₹3,000, match no confirmed fact". Its fact holds ₹3,000. The code had read the comma of the sentence as part of the figure.
- midday-2026-12-24-v3 (Scripbox): "Scripbox Wealth Managers privately files to go public" was refused as telling no event, because filing is not in the list of event words.
- midday-2026-12-26-v2 (PSU dividends): only a dek weight of 600; its saved first answer passes on current main without any change.

## Reproduction
`python3 creative_replay.py` in a copy of the repository. It sends every saved first cover answer through today's checks. No calls, nothing written.

## Root cause
`FIG` in cover_build.py, and its twin `NUM` in poster.py, let a figure end in a comma. `CHANGE` in creative_director.py is a closed list without filing, agreeing, appointing, reversing or going public.

## Recommendation
Apply cover-events-and-commas.patch. A figure ends in a digit, in both files, which a test keeps in step. A second short list holds verb forms only, so "keeps a file on every loan" still tells no event.

## Expected improvement
Measured offline: saved first answers that need no second request go from 20 to 22 of 26. The four still refused are "looks beyond car parts", "lends against a moving gold price", a question that names nobody, and one direction conflict.
Estimate, not measured in a paid build: about 9,000 tokens on a post that meets either fault. It does nothing for the others.

## Risks
A weak headline built on one of the new verbs would now pass this check. The naming, figure and direction checks and the Sonnet review still apply. "₹3,00," and "₹30,000," against a fact of ₹3,000 stay refused (tested).

## Offline test results
Inputs: 26 actual saved Opus answers and the actual saved facts. The tests use synthetic lines. Full suite in a partial copy: the same 10 failures with and without the patch, all from files missing in the copy or the known "basis points" case.

## Related
Answers part of A1-20261226-split-the-opus-cover-request-and-measure-a-smaller-one: what the second request was for.

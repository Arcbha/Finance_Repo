---
id: A2-20261226-a-financial-year-written-in-full-loses-its-capitals-on-the-s
title: A financial year written in full loses its capitals on the slide
area: engine/carousel.py (CAPS_OK), engine/preflight.py
severity: P2
category: copy-quality
main_commit: 022ffb36
status: open
created: 2026-12-26T01:02:20+00:00
updated: 2026-12-26T01:02:20+00:00
revision: 1
---
## Problem
Slide 4 of midday-2026-12-19-v3, the Pay Commission post, prints "around 0.5% of GDP over fy2028-29". It looks like a typo, and it passed the audit and three paid looks.

- **Affected post:** midday-2026-12-19-v3, slide 4. No other saved `carousel.json` has it.
- **Affected modules:** `preflight._decap`, which sets shouted words small, and `carousel.CAPS_OK`, its list of allowed capitals.
## Evidence
Actual saved files. The writer model's answer at 05:38 IST on 26 December says "over FY2028-29". The first paid look quotes the line as "over fy2028-29", so code changed it between the two. The finished slide still prints it.
## Root cause
`CAPS_OK` knows "FY" with two digits only. "FY28" stays; "FY2028", "FY 2028-29" and "CY2026" are taken for shouted words and set small.
## Reproduction
`preflight._decap("over FY2028-29.", [])` gives "over fy2028-29.". The new test fails on main.
## Recommendation
Let `CAPS_OK` accept FY and CY alone, with two digits or with a full year. One line, attached. Slide 4 of the saved post needs the same correction before anyone publishes it.
## Expected improvement
One visible fault removed. No token saving claimed.
## Risks
Very small: the change only allows more capitals, and only for these two abbreviations.
## Offline test results
Two new tests, failing before and passing after. Whole suite in a copy of main 022ffb36: 1,994 passed, 3 failed. Two of the three need git history, which my copy lacks, and the third is a cover-spacing test that also fails in my copies without this change.
## Related
E-434 ("Starnmeer BV" printed as "Starnmeer bv") is the same step with another word.

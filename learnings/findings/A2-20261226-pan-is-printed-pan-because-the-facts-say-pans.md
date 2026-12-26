---
id: A2-20261226-pan-is-printed-pan-because-the-facts-say-pans
title: "PAN" is printed "pan" because the facts say "PANs"
area: engine/preflight.py (notes_acronyms)
severity: P2
category: copy-quality
main_commit: 3cad880a186d00527e67cc53defb2c098926f009
status: open
created: 2026-12-26T10:36:47+00:00
updated: 2026-12-26T11:18:12+00:00
revision: 2
---
## Problem
Slide 4 of midday-2026-12-25-v2 (Sebi's trading freeze) prints "people whose pan is flagged" and "A pan is flagged". The post is not finished, so it can still be put right.

- **Affected posts:** midday-2026-12-25-v2.
- **Affected modules:** `preflight.notes_acronyms`, used by `preflight._decap`.
## Evidence
Actual saved files. The writer's saved answer says "people whose PAN is flagged"; carousel.json says "pan".
## Reproduction
`python3 plural_caps.py engine .` lists the words in capitals that the facts print and the slides would set small.
## Root cause
`_decap` keeps capitals that the facts use. The fact says "freezing of PANs", and the pattern only takes a word that ends at its last capital.
## Recommendation
Apply plural-capitals.patch (one pattern), and correct the two lines of this post by hand.
## Expected improvement
Measured: of all saved posts, this one leaves the list. Two older ones stay: HIGHER, a shouted word that is right to go small, and FIIDII. No token saving claimed.
## Risks
Very small: only words the post's own facts print in capitals.
## Offline test results
One new test on the actual fact and line fails without the patch and passes with it. In a full checkout the whole suite passes with it: 2,341 passed, 3 skipped, 0 failed, measured in the combined set of twelve.
## Related
E-454, A2-20261226-a-financial-year-written-in-full-loses-its-capitals-on-the-s

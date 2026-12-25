---
id: A2-20261225-the-bond-explanation-contradicts-the-bond-it-explains
title: The bond explanation contradicts the bond it explains
area: engine/edition.py
severity: P2
category: editorial
main_commit: 288d2650
status: open
created: 2026-12-25T18:04:41+00:00
updated: 2026-12-25T18:04:41+00:00
revision: 1
---
## Problem
Code adds "(loans to a government or company)" after the first unexplained "bonds". After "government bonds" or "corporate bonds" the bracket contradicts the line.

- **Affected posts:** seen in the third-story validation post, postmarket-2026-12-16-v2, slide 4. Any later line that says "government bonds" can meet it.
- **Affected modules:** `edition.PLAIN`, `edition.explain`.
## Evidence
Seen in the actual post above. The test lines are synthetic: "Overseas funds sold government bonds on Tuesday." becomes "government bonds (loans to a government or company)".
## Root cause
One fixed text per term, whatever word comes before it.
## Reproduction
Copy the test into `engine/` and run `python3 -m pytest engine/test_a2_bond_gloss.py`. Three of four cases fail. No paid call.
## Recommendation
Choose the bracket from the word before the term: government, sovereign, treasury or state gives "loans to the government"; corporate or company gives "loans to companies"; otherwise keep today's text. The patch does this.
## Expected improvement
No self-contradicting bracket. No token saving claimed.
## Risks
Low. All three texts still satisfy the check for an explained term.
## Offline test results
3 of 4 cases fail before, all 4 pass after. The edition test files pass with it (122 passed, 2 skipped). The full suite was not run for this patch.
## Related
E-198.

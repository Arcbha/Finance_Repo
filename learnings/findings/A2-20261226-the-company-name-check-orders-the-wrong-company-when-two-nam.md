---
id: A2-20261226-the-company-name-check-orders-the-wrong-company-when-two-nam
title: The company-name check orders the wrong company when two names begin with the same word
area: engine/carousel.py (alone, short_names), engine/slide_build.py (SHARED)
severity: P1
category: financial-accuracy
main_commit: 89bb182b
status: open
created: 2026-12-26T04:10:39+00:00
updated: 2026-12-26T04:10:39+00:00
revision: 1
---
## Problem
The PSU dividends post (midday-2026-12-26-v2) stopped at its plan at 09:25 IST on 26 December. Two correct lines were refused: "Indian Oil Corporation closes at ₹146.70" and "Indian Oil Corporation buyers paid that …". The check told the planner to write "Indian Railway" instead. Following it would have put another company's name beside Indian Oil's price.

- **Affected post:** midday-2026-12-26-v2. Any post naming two companies with the same first word is exposed: Tata Motors and Tata Steel, Bajaj Finance and Bajaj Auto, State Bank and State Street.
- **Affected modules:** `carousel.alone`, `carousel.short_names`, and its callers in `edition_plan`, `slide_build`, `repair_round` and the audit.
## Evidence
Actual production ledger, build-20261226-082612: two planner calls, 11,241 and 11,897 tokens, both ending with the same two refusals. The second call could not pass without a false name. The refused plan itself was not saved.
## Root cause
The check looks for the first word of each company's name without its second word. The full name behind IRCTC also begins with "Indian", so every "Indian Oil" reads as "Indian Railway" cut short. The check also refuses ordinary uses such as "Indian shareholders". `slide_build.whole_names` already leaves such first words alone (its list SHARED); the check does not.
## Reproduction
`carousel.short_names(["Indian Oil Corporation", "Indian Railway Catering and Tourism Corporation"], [(4, "Indian Oil Corporation closes at ₹146.70")], "")` returns "write 'Indian Railway'". `["Tata Motors", "Tata Steel"]` with "Tata Steel rose" returns "write 'Tata Motors'".
## Recommendation
Patch attached. (1) Another company of the same post, said in full, is never a short name. (2) After a shared first word (Tata, Bajaj, Indian, State), a following capitalised word makes another name. (3) After an everyday word (Indian, State, National), a small letter means ordinary English. SHARED moves to `carousel.py`, so check and repair use one list. The audit and `slide_build` pass all companies at once. "Tata fell 4%", "Belrise margin" and "Kalyan sells" are still refused.
## Expected improvement
Measured on the saved refusal: both lines pass, so this plan would not have stopped on them. Estimate, not measured: 11,897 tokens for the second call, plus a whole plan of about 11,000 when the build is queued again.
## Risks
"State" for State Bank of India or "National" for National Stock Exchange, followed by a small letter, is no longer caught. A sister company the post does not list ("Tata Steel" in a Tata Motors post) is accepted as a name; whether the facts name it stays with the fact checks.
## Offline test results
Actual inputs: all 37 saved posts with company names give the same 16 refusals before and after, none added, none lost. Three new tests with the production lines and synthetic controls: two fail before, all pass after. Whole suite in a copy of main da8966ae with this and the other patch of this hour: 2,045 passed, 3 failed; two need git history, which the copy lacks, and the third, a cover-spacing test, fails there without the patches too.
## Related
E-168, E-225, E-267 and E-297 are earlier exceptions to the same check. None covers a shared first word.

---
id: A2-20261226-two-checks-refused-every-repair-of-one-slide-and-siemens-end
title: Two checks refused every repair of one slide and Siemens ended needing repair
area: engine/repair_round.py, engine/claims.py, engine/settle_words.py
severity: P1
category: paid-stop-preventable
main_commit: b67dd8f635a8f87138292cf7c81c0809a1cea9be
status: open
created: 2026-12-26T08:29:54+00:00
updated: 2026-12-26T08:29:54+00:00
revision: 1
---
## Problem
midday-2026-12-17-v3 (Siemens) finished at 13:31 IST on 26 December as needs-repair after 73,390 tokens. Four of its open points are one slide, slide 3. The desk wrote new lines for it and two repair calls did too, and all three were refused.

## Evidence
Actual saved answers.

| Answer | On main | With the patch |
|---|---|---|
| The desk's lines | ₹26,300 crore "given to another name" | refused for ending on "that" |
| First repair call | the same, and ₹45,000 crore told twice | accepted |
| Second repair call | ₹45,000 crore told twice | not needed; accepted on its own too |

## Reproduction
Put the saved repair answers for slide 3 (.paid-calls.json) through repair_round.one_answer on the saved carousel.json.

## Root cause
1. claims.owner gives a line that opens with "Its" to the heading's company, even when the line names the business its fact names: "Its Mobility business accounted for ₹26,300 crore" against "₹26,300 crore came from its Mobility business".
2. The heading prints ₹45,000 crore and the list has to date it. Every writer dates it by saying the figure again, which is refused, and the slide's other corrected lines go with it.

## Recommendation
Apply siemens-repairs.patch.
1. A line that names the very owner its fact names is right.
2. In a list, code turns "As of March 2026, the order book was ₹45,000 crore." into "The order book figure is as of March 2026." when the heading has that figure.

## Expected improvement
On this post all four points of slide 3 have an accepted answer at no further call. A recheck is still needed, about 10,700 tokens. Whether the reader accepts the lines is unknown. One post so far, so no rate is claimed.

## Risks
The new sentence is plain but dry. The owner check loosens only when the line contains the name the fact gives the figure to.

## Offline test results
Of 797 saved slide lines, one changes: the Mobility line, now accepted. A wrong owner is still refused and three other sentence forms stay as they were in the new tests. Full engine suite: 2,164 passed, 1 failed (test_filing_is_an_event, which fails on main too and has its own finding).

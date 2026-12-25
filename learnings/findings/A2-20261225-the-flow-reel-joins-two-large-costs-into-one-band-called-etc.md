---
id: A2-20261225-the-flow-reel-joins-two-large-costs-into-one-band-called-etc
title: The flow reel joins two large costs into one band called etc
area: engine/flow_build.py
severity: P3
category: editorial, reels
main_commit: 66458eb9
status: open
created: 2026-12-25T19:05:34+00:00
updated: 2026-12-25T19:05:34+00:00
revision: 1
---
## Problem
On a loss-making, indebted company, the reel's largest band is labelled "Depreciation, interest, etc." It joins two costs that are each nearly half of sales. The viewer cannot see that interest alone takes ₹45 of every ₹100, which is the reason for the loss.

- **Affected posts:** flow-2026-12-25-v3 (Vodafone Idea). Adani Enterprises (flow-2026-12-25) has the same joined band, at a smaller size.
- **Affected modules:** `flow_build.py`, where "wear" is depreciation plus finance costs.
## Evidence
Actual saved filing figures for the September 2026 quarter, ₹ crore: revenue 11,884, depreciation 5,505, finance costs 5,351. That is ₹46.3 and ₹45.0 of every ₹100. The reel shows one ₹92.2 band. It is larger than staff (₹5.1) and other running costs (₹53), which do have bands of their own.

The current-quarter bands of this reel were recomputed and add up to ₹150.3. Vodafone Idea and Asian Paints each passed their only paid look; the three looks of 25 December used 4,117 to 4,390 Sonnet tokens.

A smaller point in the same reel: the year-ago loss of ₹48.7 is per ₹100 of sales plus other income (11,195 + 140). This quarter's other income is negative, so ₹50.3 is per ₹100 of sales alone. The headline's "comes in" covers both, but the reel labels the ₹100 "Sales". Per ₹100 of sales, last year's loss was ₹49.3, so the rise is 1.0 and not 1.6.
## Root cause
The two lines are added before the size of each is looked at. The rule that joins thin bands is a separate, later step.
## Reproduction
Read `filing.json` and `flow.json` of flow-2026-12-25-v3 and divide each line by revenue.
## Recommendation
Keep depreciation and finance costs as two lines. Join them only when one is too thin to draw, as the other bands already do. A small remainder such as tax then joins its neighbour without turning a large band into "etc."
## Expected improvement
The reel names the actual cause of the loss. No token change.
## Risks
One more band needs room for its label. The year-ago comparison should use sales in both periods when the reel's inflow is labelled "Sales"; that changes a printed figure, so it needs its own test.
## Offline test results
Arithmetic on saved figures only. No patch.

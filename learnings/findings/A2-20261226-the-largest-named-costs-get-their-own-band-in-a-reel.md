---
id: A2-20261226-the-largest-named-costs-get-their-own-band-in-a-reel
title: The largest named costs get their own band in a reel
area: engine/flow_build.py, engine/flow_filing.py
severity: P2
category: quality
main_commit: ceb7d5185672b05d2c08330085e7eb61beb2a059
status: open
created: 2026-12-26T08:21:32+00:00
updated: 2026-12-26T08:21:32+00:00
revision: 1
related: A1-20261226-show-the-named-costs-inside-a-reel-s-other-running-costs
---
## Problem
IndiGo's "Other running costs" were ₹78 of every ₹100 and hid the fuel. This answers the assignment on named costs.

## Evidence
Actual filings, quarter to September 2026. The named lines add up to Screener's "Other Expenses": IndiGo 19,035.7 against 19,036, Eternal 7,638 against 7,638.

| Company | Before | After, of every ₹100 that comes in |
|---|---|---|
| IndiGo | Other running costs 78.3 | Fuel 41, Aircraft rent & upkeep 14.7, Other 22.6 |
| Eternal | Other running costs 31.2 | Delivery 14.6, Other 16.6 |
| Swiggy | one band | Delivery and Advertising shown, rest as Other |

**One departure from the acceptance.** Swiggy changes too. Any rule that opens Eternal's band also opens Swiggy's, and its lines add up. The other 19 confirmed companies draw the same bands as before.

## Reproduction
Apply flow-filings.patch from the related finding first, then flow-costs.patch, and run `python3 -m pytest engine/test_flow_costs.py`.

## Root cause
The reader kept only the lines Screener also has, so the names inside "Other Expenses" were dropped.

## Recommendation
Apply the patch. A band opens only when other running costs are ₹30 or more of ₹100 of sales. It shows at most two named costs, each ₹10 or more. The lines must add up to Screener's figure within ₹2 crore, else the band stays whole. Look B keeps its four bands.

## Expected improvement
Quality only: the viewer sees what the money went on. No saving is claimed.

## Risks
Each named figure has one source, the company's own filing. Screener confirms only their sum. If the two-source rule has to hold for each printed figure, keep the band whole. "Aircraft rent & upkeep" is my wording for "Supplementary rentals and aircraft repair and maintenance".

## Offline test results
Four new tests, one for lines that don't add up and one for a year-ago column that doesn't. test_flow_build.py passes. Charts for IndiGo and Eternal were drawn and looked at, and the layout check finds no problem.

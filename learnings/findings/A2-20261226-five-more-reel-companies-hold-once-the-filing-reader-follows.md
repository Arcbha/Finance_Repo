---
id: A2-20261226-five-more-reel-companies-hold-once-the-filing-reader-follows
title: Five more reel companies hold once the filing reader follows their tables
area: engine/flow_filing.py, studio/flowviz/filings.json
severity: P2
category: reliability
main_commit: ceb7d5185672b05d2c08330085e7eb61beb2a059
status: open
created: 2026-12-26T08:21:28+00:00
updated: 2026-12-26T08:21:28+00:00
revision: 1
related: A1-20261226-find-results-filings-for-eleven-more-reel-companies
---
## Problem
The daily reel's list of companies with a confirmed results filing runs out in the first half of January. This answers the assignment on eleven more companies.

## Evidence
Actual inputs: public filings for the quarter to September 2026, and Screener's saved figures. Before: none of the eleven holds. After: Titan (page 10), Reliance (page 10), Bharti Airtel (page 2, a scan in millions), Varun Beverages (page 2) and Pidilite (page 13) print "holds". The 17 companies that held before still hold, and Bajaj Auto, ITC and Ola Electric are still refused as before.

| Still refused | Cause | Kind |
|---|---|---|
| Paytm | Total costs 2,531 against 2,534: Screener counts a ₹3 crore loss of associates as a cost | the sources differ |
| PVR INOX | Right filing, but the scan misreads digits of finance costs, also at 400 dpi | scan quality |
| Infosys | Its own site answers 403; the exchange copies found are newspaper extracts | no document |
| Bata, Jubilant | Only newspaper advertisements, a press release and an update were found | wrong document |
| Maruti | Only a standalone presentation was found | wrong document |

## Reproduction
Apply flow-filings.patch, then `python3 engine/flow_filing.py probe TITAN` and the same for RELIANCE, BHARTIARTL, VBL and PIDILITIND.

## Root cause
Four table layouts the reader could not follow: revenue printed only as parts under a heading, excise duty inside both revenue and costs, an operating-cost line without a label, and a text layer that disagrees with the scan about the total.

## Recommendation
Apply the patch. Every confirmed figure must still equal Screener's within the same tolerance. When the two readings of the total disagree, the sum of the cost lines decides, and only if every cost line is printed.

## Expected improvement
Five more companies, so about five more reel days. No token saving is claimed.

## Risks
Titan's quarter holds two unusual items that a viewer should not read as normal: a fair-value change of ₹671 crore inside other income and a customs duty benefit of ₹490 crore. Hold Titan back or say so in the reel.

## Offline test results
Four new tests in test_flow_layouts.py; each also shows that a changed figure is still refused. The full engine suite passes with the patch except test_filing_is_an_event, which also fails on main without it.

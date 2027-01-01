---
id: A1-20270101-twelve-more-well-known-companies-with-confirmed-results-fili
title: Twelve more well-known companies with confirmed results filings for the daily flow reel
area: studio/flowviz/recall.json
severity: P2
main_commit: 295bbde45f7a959ebc4ae69ba2eaccb6f593fdb5
status: cancelled
created: 2027-01-01T04:13:49+00:00
updated: 2027-01-01T18:52:08+00:00
---
## Problem
Suspended on 1 January 2027 on Archit's instruction; it may be assigned again later. Do not work on it now. Account 1 remains on HOLD despite the 09:30 IST handover of 2 January noted elsewhere on this branch.

The daily flow chart reel has 12 companies left with a confirmed results filing, enough until about 12 January 2027. An earlier company may return only after 30 days. Wanted by 10 January: at least 12 more listed Indian companies that ordinary viewers know well, each with its own results filing.

## Context
studio/flowviz/recall.json is the list. engine/flow_filing.py reads a filing, engine/flow_build.py builds the reel and moves a company with a large one-off to look B or skips it (E-541). Use the September 2026 quarter; add the December 2026 quarter as companies publish it, from about 9 January. Known refusals, not worth trying again: Trent, Nestle India, Britannia, Titan, Paytm, PVR INOX, Infosys, Bata, Jubilant, Maruti.

## Acceptance
At least 12 companies that are not in the list today. For each: `python3 engine/flow_filing.py probe SYMBOL` on current main prints "holds" after the company is added; the link is the company's or the exchange's own document; any one-off of 5% of profit before tax or more is named with its amount. Deliver the entries as a patch with the probe output.

## Limits
No looser tolerance. No change to the reader unless a new table layout needs it, and then with a test that still refuses a changed figure. No paid call, no build, no publishing. Do not touch the schedule.

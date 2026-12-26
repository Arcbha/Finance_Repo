---
id: A1-20261226-show-the-named-costs-inside-a-reel-s-other-running-costs
title: Show the named costs inside a reel's other running costs
area: engine/flow_filing.py, engine/flow_build.py
severity: P2
main_commit: cb7be3a3
status: open
created: 2026-12-26T06:55:25+00:00
---
## Problem
On the flow reel, "Other running costs" can be too big to say anything. For IndiGo (quarter to September 2026) it is ₹78.3 of every ₹100, and hides fuel and aircraft costs.

## Context
Files: engine/flow_filing.py (ROWS, column, confirm) and engine/flow_build.py (items, split, bands). The filing link is under INDIGO in studio/flowviz/filings.json. Screener prints only the total.

## Acceptance
The filing's own largest named cost lines inside that band are shown separately. Together with the rest they add up to Screener's "Other Expenses" within ₹2 crore, or the band stays whole. IndiGo and Eternal each show at least one named line. No other linked company's figures change. engine/test_flow_build.py passes, and new tests cover a sum that doesn't add up.

## Limits
No paid call, no live build, no push to main. Work on current main and hand in the patch, its tests and the measured before and after as a finding with `--related` to this ID. Only free public pages (bseindia.com, screener.in). No tolerance gets looser.

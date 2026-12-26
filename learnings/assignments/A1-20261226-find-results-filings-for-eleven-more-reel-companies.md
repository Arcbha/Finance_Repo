---
id: A1-20261226-find-results-filings-for-eleven-more-reel-companies
title: Find results filings for eleven more reel companies
area: studio/flowviz/filings.json, engine/flow_filing.py
severity: P2
main_commit: cb7be3a3
status: open
created: 2026-12-26T06:55:28+00:00
---
## Problem
The list of companies with a confirmed filing runs out in the first half of January, so the daily reel would have no company left.

## Context
Missing for the quarter to September 2026: Titan, Maruti, Reliance, Bharti Airtel, Infosys, Paytm, Jubilant, Varun Beverages, PVR INOX, Pidilite and Bata. Each needs the company's own consolidated results filing on bseindia.com; the hits tried so far were presentations, call transcripts or newspaper advertisements. Check a link with `python3 engine/flow_filing.py probe SYMBOL` after adding it to filings.json.

## Acceptance
At least five more companies print "holds". For every refusal, give the cause, so that a parser gap can be told from a wrong document.

## Limits
No paid call, no live build, no push to main. Work on current main and hand in the patch, its tests and the measured before and after as a finding with `--related` to this ID. Only free public pages. No tolerance gets looser, and no figure is typed by hand.

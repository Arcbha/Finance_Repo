---
id: A1-20261226-offer-the-editor-s-saved-artwork-to-covers-built-by-the-cont
title: Offer the editor's saved artwork to covers built by the controller
area: engine/schedule.py, engine/poster.py, the controller's cover call
severity: P2
main_commit: cb7be3a3
status: open
created: 2026-12-26T06:55:23+00:00
---
## Problem
The editor's saved artwork never reaches posts built by the controller, although the house rule wants a saved picture as the cover's base in 60% of the last 10 posts.

## Context
Files: engine/schedule.py (art taste, choose, use), the controller's cover call and engine/poster.py. Example: midday-2026-12-24-v3. The rules are in studio/COVER-PLAYBOOK.md, sections 7e and 7g. E-401 and E-415 changed how the share is counted.

## Acceptance
A free rehearsal shows that the cover call is offered the taste sheet, that a picked picture is used in keep or reimagine mode, and that the check "Editor art kept" passes. No extra model call. State how much the cover call's input grows, because it already takes 21,000 to 32,000 tokens; propose the smallest form of the offer that works.

## Limits
No paid call, no live build, no push to main. Work on current main and hand in the patch, its tests and the measured before and after as a finding with `--related` to this ID. Don't publish, copy or describe the editor's private bookmarks in your finding; name pictures by their ID only.

---
id: A2-20261226-main-s-test-for-a-file-is-no-event-fails-since-two-fixes-met
title: Main's test for "a file is no event" fails since two fixes met
area: engine/creative_director.py
severity: P2
category: regression
main_commit: ceb7d5185672b05d2c08330085e7eb61beb2a059
status: open
created: 2026-12-26T08:21:41+00:00
updated: 2026-12-26T08:21:41+00:00
revision: 1
---
## Problem
E-423 made "files", "filed" and "filing" tell an event, but not the noun "file". Another fix of the same hour added "file" to the general list of change words. Together, a cover claim such as "Bank keeps a file on every loan" counts as an event.

## Evidence
`python3 -m pytest engine/test_cover_false_refusals.py` on main: test_filing_is_an_event fails, 2 others pass.

## Reproduction
Run that command on main.

## Root cause
"file" stands in the word list CHANGE as well as in EVENT_VERB.

## Recommendation
Apply file-noun.patch: take "file" out of CHANGE. EVENT_VERB already covers the verb.

## Expected improvement
A green suite, so that the next real failure is seen. No post is known to be affected.

## Risks
"Two companies file for listing" has to pass on another word, as E-423 decided.

## Offline test results
With the patch all tests of the three files that use this check pass.

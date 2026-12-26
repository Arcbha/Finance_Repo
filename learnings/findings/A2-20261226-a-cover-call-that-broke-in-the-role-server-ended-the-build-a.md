---
id: A2-20261226-a-cover-call-that-broke-in-the-role-server-ended-the-build-a
title: A cover call that broke in the role server ended the build as an unreadable answer
area: engine/studio_role.py (handle, call_role_server)
severity: P1
category: reliability
main_commit: d90107383b02995d72b005fb41fec989b1f70558
status: open
created: 2026-12-26T10:07:23+00:00
updated: 2026-12-26T10:07:23+00:00
revision: 1
---
## Problem
midday-2026-12-26-v7 (Karur Vysya Bank) passed five stages with 28,493 tokens. Its cover call then failed after 5 seconds with "JSONDecodeError: Expecting value: line 1 column 1 (char 0)". The build counts as a failed attempt and nobody can see why.

## Evidence
Actual receipts: .paid-calls.json has the creative call as "sent" at 09:03:52 UTC, and .produce-creative.json the error at 09:03:57. The reviews of two other posts, about ten minutes later, met "Both Claude accounts are unavailable" and were parked properly.

## Reproduction
The new test: an exception inside `run_role` closes the connection without a line, and the stage reads an empty string.

## Root cause
Proven: an exception that `run_creative_call` does not catch (it catches RoleFailure only; the review and coordinator calls catch more) leaves `handle` before it writes an answer. `json.loads("")` gives exactly this message.
Not known: which exception it was. The time suggests the Claude limit, but the receipt does not say so.

## Recommendation
Apply role-server.patch. `handle` turns any exception into an error with its kind and engine line, never its message. The client turns a closed connection into a plain error.
If the next receipt shows a limit, give that branch its retry time, so the build parks instead of failing.
Before the retry, check that the call saved as "sent" does not block it.

## Expected improvement
The next such stop names its cause. No token saving is claimed by the patch itself. If the cause is the limit, parking saves one attempt each time.

## Risks
Low. An error without a retry time still stops the build, as now.

## Offline test results
Two new synthetic tests pass, with the 32 existing tests of the role server, Seedream and Seedance.

## Related
E-138

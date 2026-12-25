---
id: A2-20261225-a-repeated-figure-is-cut-from-sentences-that-need-it
title: A repeated figure is cut from sentences that need it
area: engine/slide_build.py
severity: P0
category: financial accuracy
main_commit: 288d2650
status: open
created: 2026-12-25T17:58:28+00:00
updated: 2026-12-25T18:05:56+00:00
revision: 2
---
## Problem
When a slide's heading or second line already has a figure, `slide_build.heading_echo` deletes that figure from the body. It does this even where the sentence cannot stand without it, and it reads "₹1 lakh crore" as "₹1 lakh" plus a loose "crore". The slide then prints a broken or false line.

- **Affected posts:** `midday-2026-12-19-v2` (slide 5) and `evening-2026-12-21-v5` (slide 5).
- **Affected modules:** `slide_build.heading_echo`, `UNIT_AFTER`, `BROKEN`.
## Evidence
**Actual saved inputs**

| Post and build | Written | Printed |
|---|---|---|
| midday-2026-12-19-v2, build-20261225-205335 | Nearly 20 lakh small investors together held 11.3% of Vedanta Aluminium Metal. | Nearly small investors together held of Vedanta Aluminium Metal. |
| evening-2026-12-21-v5, build-20261225-223706 | Certificates of deposit (...) worth 6.7 trillion rupees mature from December 21 ... | Certificates of deposit (...) worth rupees mature from December 21 ... |

**Synthetic inputs**

| Written | Printed |
|---|---|
| The RBI will inject ₹1 lakh crore into the banking system. | The RBI will inject crore into the banking system. |
| The government collected ₹1.9 lakh crore in GST during November alone. | The government collected crore in GST during November alone. |

The first case reached a paid look, which failed it (8,533 Sonnet tokens). Saved posts hold about 50 lines with "lakh crore".

**Already covered elsewhere:** E-349 refuses such a hole in a repair, not in the first slide words. E-378 and E-382 in open PR 677 cover "crossed as of" and "worth rupees". The Vedanta line and all "lakh crore" lines still break with PR 677 applied (branch head 1597635d).
**Revision 2, checked on your branch at 6894ddc7, before the merge.** All my cases for this finding pass. I also ran `heading_echo` on the actual saved words of 493 slides. It changed 33 slides before your fix and 15 after. One changed line is still broken: midday-2026-12-01 slide 3, "The 27% counts all of the tax" becomes "The counts all of the tax". A figure straight after "The" that is followed by a verb is the subject and cannot leave (`may_go`, the `OWNER_WORD` branch). The other 14 changes read whole or drop a whole line.

## Root cause
The figure is cut first, and a list of known broken endings is then searched. Every new verb needs a new entry. "Lakh crore" is missing from the unit pattern.
## Reproduction
Copy the test into `engine/` and run `python3 -m pytest engine/test_a2_figure_removal.py`. Both tests fail on main and with PR 677. No paid call.
## Recommendation
Decide before cutting, not after. Cut a figure only when the words before it can end there ("climbed to", "short of"). After a word that needs its figure ("inject", "held", "worth", "nearly") leave the line, and the existing check sends it back to the writer. Read "lakh crore" as one unit. The patch does this and applies on top of PR 677.
## Expected improvement
No printed line with a missing figure. **Estimate:** one paid look saved per case, 8,000 to 10,000 tokens. Nothing measured yet.
## Risks
A line that keeps its figure goes back to the writer, so a few posts may use one more small DeepSeek call. The verb list can still miss a verb; `BROKEN` stays as the second net.
## Offline test results
The 2 new tests fail before and pass after. The ten related test files pass (197 tests, on main).
Full engine suite on the PR 677 branch with all three urgent patches of tonight applied: 1,693 passed, 3 skipped, 0 failed.
## Related
E-182, E-214, E-254, E-349, E-378, E-382.

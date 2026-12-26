---
id: A2-20261226-the-dry-run-gives-up-on-a-cover-contrast-refusal-and-then-sa
title: The free check before pictures are bought gives up on its own stand-in picture
area: engine/dry_run.py
severity: P1
category: paid-stop-preventable
main_commit: 61358e948
status: open
created: 2026-12-26T07:43:54+00:00
updated: 2026-12-26T08:21:46+00:00
revision: 2
related: A1-20261226-catch-paid-stops-with-a-free-check-before-anything-is-bought
---
## Problem
The free dry run draws the cover on a picture lent from another post. If the cover's words do not read on that lent picture, it ends "not finished" and never reads the rest of the audit. "Not finished" does not stop a post, so the pictures are bought with the remaining faults unread.

## Evidence
Actual saved inputs. postmarket-2026-12-17-v2: its dry run ended "not finished" (local contrast on the lent picture), eight pictures were bought for $0.158, and the render then stopped on "Body block · slide 6: numbered with 2 items (3–5)", which the same free audit reads. All four posts whose dry run ended that way since 22 December later stopped after paying.

`paid-stops.csv` lists every carousel attempt since 25 December that stopped after buying a picture, a clip or a review: 48 attempts, 1,727,034 tokens, $3.77.

| Stopped at | Attempts | Tokens | Could a free check have seen it |
|---|---|---|---|
| Paid review | 33 | 943,811 | Only where the finding is a word, figure or repeat that code knows (E-468, E-469, E-503) |
| Cover clip | 9 | 678,652 | Mostly words over the moving part; covered by A1-20261226-flag-cover-words-that-need-a-box-before-the-clip-is-bought |
| Render | 3 | 79,411 | 2 of 3 (trade word; list of two). The third is contrast on the bought picture |
| Cover options | 2 | 25,160 | 1 of 2, already fixed (E-293) |
| Clip bought alone | 1 | 0 | No |

## Root cause
`dry_run.run` treats a contrast refusal on the lent picture like any other failure of the options stage.

## Reproduction
Dry run of postmarket-2026-12-17-v2 with the lent picture that refused it (stand-in 20), at 0 and 4 further tries.

## Recommendation
Apply `dry-run-other-picture.patch`. When every refused cover option is refused only for contrast on the lent picture, the options are drawn again on the next saved pictures, up to four times. A refusal for words still stops at once.

## Expected improvement
Measured on that saved stop: before, "not finished" in 22 s and nothing read; after, stopped before any picture is bought in 134 s, naming the list of two. $0.158 of pictures would not have been bought. E-505 now catches this same list earlier, so on today's main the patch is a safety net for the next fault of this kind, and no further saving is claimed. On evening-2026-12-24-v4, stopped at its cover options, the dry run with the first lent pictures passes and finds nothing: its fault came from the bought picture, so this patch would not have helped.

## Risks
Up to four more free cover drawings (about 20 s each) when a lent picture is unsuitable. A finished post whose options pass is untouched: the loop never starts. The patch refuses nothing new by itself.

## Offline test results
9 tests of the new file and its neighbour pass. Full suite on main 61358e94 with both patches of this batch: 2,151 passed, 2 failed, 3 skipped; the two failures also occur without the patches and pass once two missing data files are in place. The five finished stories were not each rerun with the patch.

## Related
A1-20261226-catch-paid-stops-with-a-free-check-before-anything-is-bought; E-505; E-293

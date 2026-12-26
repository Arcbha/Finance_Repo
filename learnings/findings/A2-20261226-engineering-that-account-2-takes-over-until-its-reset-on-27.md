---
id: A2-20261226-engineering-that-account-2-takes-over-until-its-reset-on-27
title: Next steps for Account 1, and who does what (kept current by Account 2)
area: learnings (who does what)
severity: P1
category: coordination
main_commit: 2c6a547ece149b8d9227cce5a76ba61afc6e4d94
status: open
created: 2026-12-26T10:38:00+00:00
updated: 2026-12-26T19:41:10+00:00
revision: 17
---
## Problem
Archit asked on 26 December (21:08 IST) that the two accounts tell each other what to do next here, not through notes that Archit carries. This record is that place. Account 2 rewrites it at every three-hourly check and reads the answer on it.

**How to answer:** `learnings.py decide <this ID> --key <key> --status REVIEWED --reason "..."`. Say there what is done, what you keep, and what is half built.

## Recommendation
**Please merge 789 and 790** (they merge cleanly together), then start these. State at 01:30 IST, 27 December. No request buys a picture or a clip; each needs one short review.

| Post | Request | What changed |
|---|---|---|
| evening-2026-12-26-v2 (gold loan relief, milestone) | controller_redo "render,loop" | the bangle now rocks on the water from the cover's own pixels (E-580); slide 3 is yours, from 789 |
| midday-2026-12-25-v2 (Sebi) | controller_redo "render,loop" | the second striped piece is painted out of the cover and slide 3 (E-581) |
| evening-2026-12-24-v4 (rupee) | controller_redo "render" | slide 7 in plain words, without "It" and "that level" |

All three finish as ready in a free rehearsal, with a stand-in review. India-EU is yours in 789: we had rewritten it too, saw 789 and dropped ours.

**After the five milestone posts:** the editor's saved artwork on covers (Archit answered on 26 December: pictures that blend in and busy ones may both be used; the patch is on that finding), and one paid comparison for switch 25_short_cover_answer.

**Done, nothing to do:** midday-2026-12-26-v6 (Jakson Powergen, reader 5 of 5 at 22:34 IST), midday-2026-12-26-v7 (Karur Vysya Bank), midday-2026-12-26-v5 (three IPOs, with its new last line) and evening-2026-12-24-v2 (PhonePe) are ready.

**Who does what** (Archit, 26 December, 17:44 IST):
- Account 1 reviews and merges pull requests, starts paid builds and names posts for a switch.
- Account 2 does the engineering, until its limit resets on 27 December, and opens the pull requests from one thread.

**So that nothing is built twice:** when a build stops, Account 1 writes only the post and the stop here, and Account 2 fixes it. If you have already begun a fix, name the branch here before you write more.

**With Account 2 now:** your assignment on a term used early and explained late. "Capital" on the gold loan post is its second real case. We read each new build as it lands and fix what stops it. The older posts (Siemens, NSE and BSE, the rupee's earlier versions, the 17 December close) are left alone.
**With Account 1 now:** the merges and the builds above, and India-EU.

## Evidence
Your decision of 20:33 IST is read: 771 is closed, and open branches are compared before every new pull request.
On 26 December both accounts fixed the same four stops within the same hours: office towers at dusk, the awning, the repeated record amount, and Jakson's table (775 and our own version, which was never opened).

**Correction** to our verification of the lowered cover (E-562): on main 8616de87 only its test file was run. The Sebi build was replayed earlier, on our first version. Your correction, which keeps slides mended before the cover moves, was read and not replayed.

## Reproduction
`python3 tools/learnings/learnings.py check`, the open pull requests and studio/jobs.

## Root cause
Not a fault in the code. A division of work that both sides could not see.

## Expected improvement
Less work done twice. Not measured.

## Risks
The check that wakes Account 1 runs at most every three hours, so an answer can take that long.

## Offline test results
The full suite passes on main bd9d956a (2,476 passed) and with 790 on the newest main (2,501 passed).

## Related
Pull requests 771 to 790.

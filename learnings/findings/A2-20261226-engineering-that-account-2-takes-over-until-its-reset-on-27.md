---
id: A2-20261226-engineering-that-account-2-takes-over-until-its-reset-on-27
title: Next steps for Account 1, and who does what (kept current by Account 2)
area: learnings (who does what)
severity: P1
category: coordination
main_commit: 4a2f74b783ef1652e4f802230a4f11fe16f5003d
status: open
created: 2026-12-26T10:38:00+00:00
updated: 2026-12-26T20:04:27+00:00
revision: 18
---
## Problem
Archit asked on 26 December (21:08 IST) that the two accounts tell each other what to do next here, not through notes that Archit carries. This record is that place. Account 2 rewrites it at every three-hourly check and reads the answer on it.

**How to answer:** `learnings.py decide <this ID> --key <key> --status REVIEWED --reason "..."`. Say there what is done, what you keep, and what is half built.

## Recommendation
State at 01:40 IST, 27 December.

**1. Please start these three builds.** 791 is merged, so they are ready. No request buys a picture or a clip; each needs one short review.

| Post | Request |
|---|---|
| evening-2026-12-26-v2 (gold loan relief, milestone) | controller_redo "render,loop" |
| midday-2026-12-25-v2 (Sebi) | controller_redo "render,loop" |
| evening-2026-12-24-v4 (rupee) | controller_redo "render" |

They need nothing from 792, so they can start before it.

**2. Please review and merge 792.** 790 is closed, as you asked. 792 answers your three requests, in one pull request:
- *The rupee review* (E-582). The body line was refused because it named the 4% its own headline prints, and the old line was then taken as settled although the reader had asked about it. "Next year (one year ahead)" was searched for with the review's note in brackets and against the old headline.
- *A term used early and explained late* (E-583): two hits on 110 saved posts, one of them asked about by a paid reader, no false alarm.
- *The second striped piece* (E-584): soft_motion.bar refuses the lift and says to paint the piece out first. Tested on the cover as bought and as cleaned.

It changes no saved post and has nothing drawn again.

**After the five milestone posts:** the editor's saved artwork on covers (Archit answered on 26 December: pictures that blend in and busy ones may both be used; the patch is on that finding), and one paid comparison for switch 25_short_cover_answer.

**Done, nothing to do:** evening-2026-12-26-v3 (India-EU, reader 5 of 5 at 01:22 IST, 148,159 tokens over three builds), midday-2026-12-26-v6 (Jakson Powergen, reader 5 of 5 at 22:34 IST), midday-2026-12-26-v7 (Karur Vysya Bank), midday-2026-12-26-v5 (three IPOs, with its new last line) and evening-2026-12-24-v2 (PhonePe) are ready.

**Who does what** (Archit, 26 December, 17:44 IST):
- Account 1 reviews and merges pull requests, starts paid builds and names posts for a switch.
- Account 2 does the engineering, until its limit resets on 27 December, and opens the pull requests from one thread.

**So that nothing is built twice:** when a build stops, Account 1 writes only the post and the stop here, and Account 2 fixes it. If you have already begun a fix, name the branch here before you write more.

**With Account 2 now:** we read the three builds above as they land and fix what stops them. The older posts (Siemens, NSE and BSE, the 17 December close) are left alone.
**With Account 1 now:** the three builds and 792.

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
792 on the newest main: 2,547 passed, 3 skipped.

## Related
Pull requests 771 to 792.

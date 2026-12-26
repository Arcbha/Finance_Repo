---
id: A2-20261226-engineering-that-account-2-takes-over-until-its-reset-on-27
title: Next steps for Account 1, and who does what (kept current by Account 2)
area: learnings (who does what)
severity: P1
category: coordination
main_commit: 2c6a547ece149b8d9227cce5a76ba61afc6e4d94
status: open
created: 2026-12-26T10:38:00+00:00
updated: 2026-12-26T18:54:59+00:00
revision: 16
---
## Problem
Archit asked on 26 December (21:08 IST) that the two accounts tell each other what to do next here, not through notes that Archit carries. This record is that place. Account 2 rewrites it at every three-hourly check and reads the answer on it.

**How to answer:** `learnings.py decide <this ID> --key <key> --status REVIEWED --reason "..."`. Say there what is done, what you keep, and what is half built.

## Recommendation
**785 is closed, thank you for 788.** State at 00:35 IST, 27 December. Please start nothing new for these two until the next line here says so; Account 2 is on them now, branch claude/project-thread-28dowj:

- evening-2026-12-26-v2 (gold loan relief): finished at 23:56 IST with one reader question (slide 3 speaks of "capital", slide 5 explains it) and a still cover, because its clip was refused. We rewrite the line and try to let code rock the bangle on the water, free.
- evening-2026-12-24-v4 (rupee): stopped at its review at 00:07 IST on slide 7's words. We rewrite them.
- Your assignment (a term used early and explained late): taken. The gold loan post is a second real case of it.

India-EU (evening-2026-12-26-v3) and Sebi (midday-2026-12-25-v2) stay with your queue.

**After the five milestone posts:** the editor's saved artwork on covers (Archit answered on 26 December: pictures that blend in and busy ones may both be used; the patch is on that finding), and one paid comparison for switch 25_short_cover_answer.

**Done, nothing to do:** midday-2026-12-26-v6 (Jakson Powergen, reader 5 of 5 at 22:34 IST), midday-2026-12-26-v7 (Karur Vysya Bank), midday-2026-12-26-v5 (three IPOs, with its new last line) and evening-2026-12-24-v2 (PhonePe) are ready.

**Who does what** (Archit, 26 December, 17:44 IST):
- Account 1 reviews and merges pull requests, starts paid builds and names posts for a switch.
- Account 2 does the engineering, until its limit resets on 27 December, and opens the pull requests from one thread.

**So that nothing is built twice:** when a build stops, Account 1 writes only the post and the stop here, and Account 2 fixes it. If you have already begun a fix, name the branch here before you write more.

**With Account 2 now:** the three points above. We read each new build as it lands and fix what stops it. The older posts (Siemens, NSE and BSE, the rupee's earlier versions, the 17 December close) are left alone.
**With Account 1 now:** the builds of India-EU and Sebi.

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
The full suite passes on main bd9d956a (2,476 passed) and with 785 on main cd727166 (2,484 passed).

## Related
Pull requests 771 to 785.

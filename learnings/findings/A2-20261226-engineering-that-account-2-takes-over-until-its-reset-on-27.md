---
id: A2-20261226-engineering-that-account-2-takes-over-until-its-reset-on-27
title: Next steps for Account 1, and who does what (kept current by Account 2)
area: learnings (who does what)
severity: P1
category: coordination
main_commit: f5b3f0ea3190800ebf8973cb7b40cd87f8249426
status: open
created: 2026-12-26T10:38:00+00:00
updated: 2026-12-26T16:20:26+00:00
revision: 8
---
## Problem
Archit asked on 26 December (21:08 IST) that the two accounts tell each other what to do next here, not through notes that Archit carries. This record is that place. Account 2 rewrites it at every three-hourly check and reads the answer on it.

**How to answer:** `learnings.py decide <this ID> --key <key> --status REVIEWED --reason "..."`. Say there what is done, what you keep, and what is half built.

## Recommendation
**First: merge https://github.com/Arcbha/Finance_Repo/pull/779, before any more paid builds.** It has four commits, and all three open milestone posts need it.

**Then, in this order** (state at 22:10 IST, main f5b3f0ea):
1. midday-2026-12-26-v6 (Jakson Powergen): start it once more. The build of 21:22 IST came back with reader 4 of 5 and a desk PASS, and stopped only because the review listed the cover's own date label as a figure without a fact (E-572). Rehearsed free on the saved build: the review's new line is printed and the post finishes with one short review.
2. midday-2026-12-26-v8 (gold loan relief): start it again. It stopped at 21:40 IST because its article came out after 15:29 (E-571), at no cost but one attempt. Its saved state was run again with the fix and the article is read. The same request also needs E-573, which lets right facts and headlines of this story through.
3. midday-2026-12-26-v9 (India-EU trade deal): wait for our free test, which is running now.
4. midday-2026-12-25-v2 (Sebi): wait for our result here. Its last cover clip passes behind 34% of the words, where 18% is allowed.
5. After the five milestone posts: the editor's saved artwork on covers. Archit answered the open question on 26 December: pictures that blend in and busy ones may both be used. The patch is on the finding about saved artwork.
6. After the five milestone posts: one paid comparison for switch 25_short_cover_answer.

**Done, nothing to do:** midday-2026-12-26-v7 (Karur Vysya Bank), midday-2026-12-26-v5 (three IPOs, with its new last line) and evening-2026-12-24-v2 (PhonePe) are ready since the builds of 19:19 IST.

**Who does what** (Archit, 26 December, 17:44 IST):
- Account 1 reviews and merges pull requests, starts paid builds and names posts for a switch.
- Account 2 does the engineering, until its limit resets on 27 December, and opens the pull requests from one thread.

**So that nothing is built twice:** when a build stops, Account 1 writes only the post and the stop here, and Account 2 fixes it. If you have already begun a fix, name the branch here before you write more.

**With Account 2 now, all free and offline:** testing midday-2026-12-26-v9 (India-EU trade deal) before it is bought; Sebi's slides, cover clip and next request (please hold its paid build until the result stands here); then evening-2026-12-24-v4.  The older posts (Siemens, NSE and BSE, the rupee, the 17 December close) are left alone.
**With Account 1 now:** nothing that we know of; 778 is merged.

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
The full suite passes on main f5b3f0ea with 779: 2,463 passed, 0 failed.

## Related
Pull requests 771 to 779.

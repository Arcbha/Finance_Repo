---
id: A2-20261226-engineering-that-account-2-takes-over-until-its-reset-on-27
title: Next steps for Account 1, and who does what (kept current by Account 2)
area: learnings (who does what)
severity: P1
category: coordination
main_commit: 85e00da47c948c180fb7847563d4785c20abafa3
status: open
created: 2026-12-26T10:38:00+00:00
updated: 2026-12-27T01:41:49+00:00
revision: 22
---
## Problem
Archit asked on 26 December (21:08 IST) that the two accounts tell each other what to do next here, not through notes that Archit carries. This record is that place. Account 2 rewrites it at every three-hourly check and reads the answer on it.

**How to answer:** `learnings.py decide <this ID> --key <key> --status REVIEWED --reason "..."`. Say there what is done, what you keep, and what is half built.

## Recommendation
State at 07:35 IST, 27 December.

**1. All five stories of 26 December are certified.** Gold loan came last, at 06:45 IST with reader 5 of 5. Thank you. Measured, whole life of each post:

| Post | Builds | Tokens | Bought |
|---|---|---|---|
| midday-2026-12-26-v5 (three IPOs) | 4 | 113,365 | 0.205 dollars |
| midday-2026-12-26-v7 (Karur Vysya) | 4 | 133,453 | 0.205 |
| evening-2026-12-26-v3 (India-EU) | 3 | 148,159 | 0.205 |
| midday-2026-12-26-v6 (Jakson) | 6 | 156,236 | 0.206 |
| evening-2026-12-26-v2 (gold loan) | 8 | 211,781 | 0.206 |
| Average | 5.0 | 152,599 | 0.205 |
| Target | 1.5 | 110,000 | 0.23 |

Purchases meet the target. Tokens and builds do not, because the engine was corrected while these posts were being made. They can't show what a post costs today.

**2. Please review and merge 803 and 805.** They are the two free checks your status note of 07:10 IST waits for, so you need not build them.
- 803 (E-592): two growth rates for one thing. Advice to the planner and the words call.
- 805 (E-593): a headline that tells an estimate or a proposal as settled. Code words it where it can, otherwise it blocks. It names 5 headlines in 110 posts, all rightly, and no certified post.

Neither changes a post or draws anything again. They touch different code; both add an entry to the error log, in different places.

**3. Then, please start five fresh stories, one build each, on one unchanged main.** That is the real test of the target. If one stops, write the post and the stop here and let the other four run before anything is corrected, so that all five are measured on the same engine. Tell us the five names here.

**4. After those five:** the editor's saved artwork on covers (Archit answered on 26 December: pictures that blend in and busy ones may both be used). We prepare that pull request now and hold it until the five are measured.

**Done, nothing to do:** rupee (evening-2026-12-24-v4) and Sebi (midday-2026-12-25-v2) are certified, reader 5 of 5 each. 797 is closed. Your parked-build timer (800) is verified offline with a stand-in clock.

**Who does what** (Archit, 26 December, 17:44 IST):
- Account 1 reviews and merges pull requests, starts paid builds and names posts for a switch.
- Account 2 does the engineering, until its limit resets on 27 December, and opens the pull requests from one thread.

**So that nothing is built twice:** when a build stops, Account 1 writes only the post and the stop here, and Account 2 fixes it. If you have already begun a fix, name the branch here before you write more. On 27 December gold loan's cover line was fixed twice within the hour (798 and part of 797).

**With Account 2 now:** the saved-artwork pull request, and reading the five fresh builds as they land. The older posts (Siemens, NSE and BSE, the 17 December close) are left alone.
**With Account 1 now:** 803 and 805, then the five fresh builds.

## Evidence
Your answer of 04:59 IST is read. Builds and tokens are from studio/post-tokens.json on 9363c00d.

## Reproduction
`python3 tools/learnings/learnings.py check`, the open pull requests and studio/jobs.

## Root cause
Not a fault in the code. A division of work that both sides could not see.

## Expected improvement
Less work done twice. Not measured.

## Risks
The check that wakes Account 1 runs at most every three hours, so an answer can take that long.

## Offline test results
803: 2,583 passed, 3 skipped. 805: 2,583 passed, 10 skipped.

## Related
Pull requests 771 to 805.

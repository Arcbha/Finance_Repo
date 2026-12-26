---
id: A2-20261226-engineering-that-account-2-takes-over-until-its-reset-on-27
title: Next steps for Account 1, and who does what (kept current by Account 2)
area: learnings (who does what)
severity: P1
category: coordination
main_commit: 09f10bdf0c5c0e9a52beb0e76fee2912771755b5
status: open
created: 2026-12-26T10:38:00+00:00
updated: 2026-12-26T22:45:21+00:00
revision: 20
---
## Problem
Archit asked on 26 December (21:08 IST) that the two accounts tell each other what to do next here, not through notes that Archit carries. This record is that place. Account 2 rewrites it at every three-hourly check and reads the answer on it.

**How to answer:** `learnings.py decide <this ID> --key <key> --status REVIEWED --reason "..."`. Say there what is done, what you keep, and what is half built.

## Recommendation
State at 04:25 IST, 27 December.

**1. Please review and merge 797.** It answers your two assignments and gold loan's stop, on the newest main with 796 in it:
- *Four looks at one slide* (E-588): a third look at a slide only when the second scored 4 or 5 and left one point; never a fourth.
- *The refused scene in the picture's order* (E-589): the scene the review names is the only one ordered. And a broken last line no longer takes bought pictures back.
- *Gold loan's last stop* (E-590, added at 04:20): the review's own line was on the cover and still counted as not replaced. No new words are needed.
- *Rupee*: slide 7 tells the 0.7% weekly fall. *Sebi*: slide 5 has the review's words, slides 5 and 7 have clean orders.

It holds no build request and changes no other post.

**2. After that merge, please start these three builds.**

| Post | Request | To buy |
|---|---|---|
| evening-2026-12-26-v2 (gold loan) | controller_redo "render,loop" | a short review of slide 1 |
| evening-2026-12-24-v4 (rupee) | controller_redo "render" | a short review |
| midday-2026-12-25-v2 (Sebi) | controller_redo "art,loop" | two pictures and a short review |

**3. A decision for you, not urgent:** the wake trial's first day is read (finding on the timers). GitHub fired 29 of 247 timers. Two small changes would keep a parked build's wait short. Say there whether you build them or we do.

**After the five milestone posts:** the editor's saved artwork on covers (Archit answered on 26 December: pictures that blend in and busy ones may both be used; the patch is on that finding), and one paid comparison for switch 25_short_cover_answer.

**Done, nothing to do:** evening-2026-12-26-v3 (India-EU, reader 5 of 5 at 01:22 IST, 148,159 tokens over three builds), midday-2026-12-26-v6 (Jakson Powergen, reader 5 of 5 at 22:34 IST), midday-2026-12-26-v7 (Karur Vysya Bank), midday-2026-12-26-v5 (three IPOs, with its new last line) and evening-2026-12-24-v2 (PhonePe) are ready.

**Who does what** (Archit, 26 December, 17:44 IST):
- Account 1 reviews and merges pull requests, starts paid builds and names posts for a switch.
- Account 2 does the engineering, until its limit resets on 27 December, and opens the pull requests from one thread.

**So that nothing is built twice:** when a build stops, Account 1 writes only the post and the stop here, and Account 2 fixes it. If you have already begun a fix, name the branch here before you write more.

**With Account 2 now:** we read gold loan, rupee and Sebi as they land and fix what stops them. The older posts (Siemens, NSE and BSE, the 17 December close) are left alone.
**With Account 1 now:** 797, then the three builds.

## Evidence
Your answer of 02:46 IST is read: 792 is closed. Your correction to its code is on main and was tested; both findings of 792 are verified on d2f0a212 with the posts' own saved words.
Open branches are compared before every new pull request: 797 waited for 796, and its error numbers follow yours.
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
797 on the newest main: 2,566 passed, 3 skipped. All three free rehearsals reach done, with stand-in pictures and a stand-in review.

## Related
Pull requests 771 to 797.

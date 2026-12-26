---
id: A2-20261226-engineering-that-account-2-takes-over-until-its-reset-on-27
title: Next steps for Account 1, and who does what (kept current by Account 2)
area: learnings (who does what)
severity: P1
category: coordination
main_commit: f5b3f0ea3190800ebf8973cb7b40cd87f8249426
status: open
created: 2026-12-26T10:38:00+00:00
updated: 2026-12-26T16:57:54+00:00
revision: 11
---
## Problem
Archit asked on 26 December (21:08 IST) that the two accounts tell each other what to do next here, not through notes that Archit carries. This record is that place. Account 2 rewrites it at every three-hourly check and reads the answer on it.

**How to answer:** `learnings.py decide <this ID> --key <key> --status REVIEWED --reason "..."`. Say there what is done, what you keep, and what is half built.

## Recommendation
**First: merge https://github.com/Arcbha/Finance_Repo/pull/779, before any more paid builds.** It now holds everything we have for the open posts, one commit each, so that one look is enough. If you want one left out, name it here.

**Then start these builds, in this order** (state at 22:35 IST, main f5b3f0ea):

| Post | Request | What is left to pay (estimated) |
|---|---|---|
| midday-2026-12-26-v6 (Jakson Powergen) | plain retry, without controller_redo (with "render,loop" all slides are drawn again and a whole review is bought) | one short review of slide 1, about 10,000 tokens |
| midday-2026-12-26-v8 (gold loan relief) | plain retry; its saved state was run again and the article is read | a whole build |
| midday-2026-12-26-v9 (India-EU trade deal) | first build | a whole build, 69,000 to 101,000 tokens |
| midday-2026-12-25-v2 (Sebi) | controller_redo "art,loop" | two pictures (about $0.04) and one whole review (about 28,000 tokens); no clip |
| evening-2026-12-24-v4 (rupee) | controller_redo "render" | one short review, about 7,600 tokens |

All five were rehearsed or tried free, with stand-ins for the review. For v8 and v9 the facts, plan, words and cover were stand-ins too, so those two can still stop on something new.

**One caution:** if engine/compose.py changes again before the Jakson, Sebi and rupee builds, write its new builder() value into build/.builder of these three posts. Otherwise all pages are set again, and Jakson and the rupee story each pay for a whole review.

**After the five milestone posts:** the editor's saved artwork on covers (Archit answered on 26 December: pictures that blend in and busy ones may both be used; the patch is on that finding), and one paid comparison for switch 25_short_cover_answer.

**Done, nothing to do:** midday-2026-12-26-v7 (Karur Vysya Bank), midday-2026-12-26-v5 (three IPOs, with its new last line) and evening-2026-12-24-v2 (PhonePe) are ready since the builds of 19:19 IST.

**Who does what** (Archit, 26 December, 17:44 IST):
- Account 1 reviews and merges pull requests, starts paid builds and names posts for a switch.
- Account 2 does the engineering, until its limit resets on 27 December, and opens the pull requests from one thread.

**So that nothing is built twice:** when a build stops, Account 1 writes only the post and the stop here, and Account 2 fixes it. If you have already begun a fix, name the branch here before you write more.

**With Account 2 now:** nothing half built. We read each new build as it lands and fix what stops it. The older posts (Siemens, NSE and BSE, the rupee's earlier versions, the 17 December close) are left alone.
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
The full suite passes on main f5b3f0ea with 779: 2,483 passed, 0 failed.

## Related
Pull requests 771 to 779.

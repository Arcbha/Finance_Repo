---
id: A2-20261225-saved-slides-that-a-newer-rule-refuses-never-get-the-free-co
title: Saved slides that a newer rule refuses never get the free code repairs
area: engine/slide_build.py
severity: P1
category: reliability and cost
main_commit: c7e3bbcf
status: open
created: 2026-12-25T18:52:59+00:00
updated: 2026-12-25T18:52:59+00:00
revision: 1
---
## Problem
A new answer from the slide writer goes through a chain of free repairs: a figure told twice, P/E in plain words, a false "so", a promise the article does not make, a wrong time span, a few words too many. Slides that are already in the post do not. When a newer rule refuses such a slide, one of three things happens:

1. The copy stage stops the post.
2. A retry pays the writer for the slide again.
3. The picture stage answers "no picture while its words fail".

- **Affected posts:** 11 failed builds of six posts: premarket-2026-12-23, premarket-2026-12-23-v9, premarket-2026-12-24, premarket-2026-12-18-v2, midday-2026-12-19-v2, and part of midday-2026-12-20-v2 and premarket-2026-12-22.
- **Affected modules:** `slide_build.py`: `main` ("check"), `plan` (nothing open, and "written before are refused now"), `art`.
## Evidence
Inputs: the **actual saved** slide words of every failed build that stopped at or after the copy stage (69 builds in `studio/benchmarks/failed-builds.json`). Pictures, clip and passing review in the whole-post replays are **stand-ins**, so no post here is claimed ready to publish.

| | Before | After |
|---|---|---|
| Saved slide sets that pass the word check | 30 of 69 | 41 of 69 |
| Refused slides in those sets | 58 | 36 |
| Sets that passed and are now refused | | 0 |

Whole-post replay of the 11 sets that newly pass:

| Build | Before | After |
|---|---|---|
| 20261224-200152 midday-2026-12-19-v2 | stops at pictures, "words fail" | runs to done |
| 20261224-025147 and 031716 premarket-2026-12-23 | stop at copy | reach the saved paid review |
| 20261223-215142 premarket-2026-12-23-v9 | stops at copy | reaches the stand-in clip, which has no fair result |
| 20261225-090143 and 094500 midday-2026-12-19-v2 | stop at copy | pass copy and dry run, stop on a saved cover line |
| the other five | | no change in where they stop |

The count of builds whose original stop is cleared does not change. Every changed line is in `before-after.json`.
## Root cause
The repairs sit inside the loop that handles the writer's answer. The check, the retry and the picture stage each call `check_all` on the saved words and act on the refusal directly.
## Reproduction
In a disposable checkout of main with the commits of `failed-builds.json` fetched: `python3 saved_words_check.py <checkout> before.json`, apply the patch, run it again. About 90 seconds each, no paid call.
## Recommendation
One function, `put_right`, runs the existing repairs on refused saved slides, and the three places call it before they act. It adds no new wording rule.

- A slide that passes is never touched.
- A repair stays only when it opens no new finding.
- It loosens no check. A figure its sentence needs still stops the slide.
## Expected improvement
**Measured:** 22 fewer refused slides of 58, and one more saved post that runs to the end offline.
**Estimated:** a retry on those posts pays for fewer slides. The saving in tokens is not measured.
## Risks
- `shorten` may drop a useful sentence: premarket-2026-12-22 slide 2 loses the reason for the fall to fit the room. That is today's rule for new answers as well.
- Words change after the cover is bought. Cover words are not touched.
- The check takes one to three seconds longer when a slide is refused.
## Offline test results
Six new tests in `test_saved_words.py`, on saved slides with a figure that must stay among them. They fail on main and pass with the patch. The full suite on c7e3bbcf with the patch: 1,825 passed, 3 skipped.
The patch applies cleanly on main c7e3bbcf and on the open pull request 683.
## Related
A2-20261225-a-repeated-figure-is-cut-from-sentences-that-need-it. Its fix is needed first and is on main: without it this patch would have printed broken lines.
Tried and dropped: moving the group inside dek openings such as "For shareholders, …" by code. Only 7 of 96 saved openings can be moved without changing the sense, so the planner has to word them.

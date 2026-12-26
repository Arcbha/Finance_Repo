---
id: A2-20261226-the-recheck-sends-every-fact-and-slide-though-one-slide-chan
title: The recheck sends every fact and slide though one slide changed
area: engine/recheck.py
severity: P2
category: token-efficiency
main_commit: b5375ae328c06517743018e7e5acffe2b20db330
status: open
created: 2026-12-26T12:03:24+00:00
updated: 2026-12-26T12:03:24+00:00
revision: 1
---
## Problem
A look after one changed slide sends a median 7,733 tokens and writes 1,998. The desk gets every fact and every slide again.

- **Affected posts:** every post with a one-slide recheck; 29 saved receipts.
- **Affected modules:** `recheck`, new `short_recheck`, switch 26_short_recheck (off, names no post).

## Evidence
**What a one-slide second look is made of.** Median of 29 saved receipts: 7,733 tokens sent, 1,998 written. Counted for midday-2026-12-26-v7 slide 2 (8,587 tokens on the last look) from the engine's own request, and from the exact request Claude Code sends, captured with a local stand-in server (no model called). Text counts at 2.7 characters a token, the rate that makes the count agree with the receipts.

| Part | About | Can code cut it? |
|---|---|---|
| Blind reading: rules and the other slides' words | 1,080 | No, see below |
| Changed slide at reading size | 945 | No |
| Desk rules | 1,780 | About 300: rules for other slides |
| Desk pack: facts and planned words of all slides | 1,340 (post median about 1,840) | About half |
| The same slide again, small | 250 | Yes, when its picture is not new |
| Command line's own words, twice, and the reading handed on | 1,340 | No |
| Answer | 530 | No |
| Written but not in the answer, most likely thinking | 1,340 | Not in this patch |

The effort is already medium: the captured request says so.

## Reproduction
compare.py (47 saved looks) and every_slide.py (790 saved slides). No calls.

## Root cause
The second look reuses the desk pack of the first.

## Recommendation
Apply after-combined-set.patch after the combined set, or short-recheck.patch on main b5375ae3. Then name one post and run trial.py.

**Change.** Only the desk's message is cut. It keeps the changed slide, the ones before and after it, every fact these cite, every fact that shares a figure with the changed slide, the market data, the open questions, and a line with the figures the other slides print. A look at the cover, or at a slide that cites no fact, keeps every fact.

**Kept on purpose.** The blind reading is unchanged, against the request to send only the neighbours' words. In 50 readable saved looks it named 17 repeats, and 4 of them stood on a slide that is not beside the changed one (evening-2026-12-18-v2 twice, midday-2026-12-19-v3, midday-2026-12-20-v2). Cutting those words would have lost them.

**Comparison with saved looks (actual saved posts and answers).** `compare.py`, 47 looks: no fact the reviewer named and no figure in its proposed words is missing from the short pack. The first version missed two, both on a cover; that is why the cover keeps every fact. `every_slide.py`, 790 slides of all saved posts: none loses a fact that holds one of its figures. The posts are read as they stand today, because the state at each look was not saved.

**Not proven.** Whether Sonnet judges the same with less in front of it. The saved answers show that what it used is still there, not that it would answer the same.

## Expected improvement
**Expected saving.** Calculated: median 1,219 tokens on a one-slide look (about 12 to 14 percent), 1,320 over all 47. At 3.75 looks a post that is about 4,600 to 5,000 tokens. Measured: none.

## Risks
**Paid comparison.** Name one post under 26_short_recheck, then run `trial.py <slug>`. Limits were set beforehand: each one-slide look at least 700 tokens under the present request for the same post, at most 2,600 written, a desk verdict, and no figure reported without a fact when a left-out fact holds it. Then one check by hand: a wrong figure, date or name that a look passed takes the switch off. On five posts with the present look, the trial fails as it should.

## Offline test results
**Tests.** 5 new; full suite on main b5375ae3 with this patch: 2,232 passed, 10 skipped, none failed.

**Two patches, same change.** `short-recheck.patch` for main as it is; `after-combined-set.patch` once the shared learnings set is in, because that set rewrites the same lines. A look at the clip alone (from the set) is left as it is. after-combined-set.patch also applies to the newest version of the set.

## Related
21_small_review, review-sends-twice, review-thinking.

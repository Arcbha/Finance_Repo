---
id: A2-20261225-the-length-correction-strips-the-explanations-that-the-first
title: The length correction strips the explanations that the first draft had
area: engine/slide_build.py
severity: P1
category: repeated expenditure and editorial quality
main_commit: 7d4a8fda
status: open
created: 2026-12-25T20:01:06+00:00
updated: 2026-12-25T20:17:32+00:00
revision: 2
---
## Problem
The slide writer's first answer is often clear but a little too long. The correction asks for fewer words, and the answer comes back much shorter than needed, without the names, periods and explanations. Every free check then passes. The paid review refuses the slides for what the first answer had said.

- **Affected posts:** evening-2026-12-21-v5 (banks short of cash), refused at its first review on 26 December at 01:21 IST after 27,211 Sonnet tokens. Losses of the same kind: midday-2026-12-17-v2.
- **Affected modules:** the round loop in `slide_build.py`; `heading_echo` for table rows; `clear_copy.unexplained`, which only advises.
## Evidence
**Inputs: actual saved writer answers, slides and review.** Nothing synthetic. The two answers of evening-2026-12-21-v5:

| Slide | First answer | Limit broken | After the correction | The review said |
|---|---|---|---|---|
| 2 | "Certificates of deposit, 6.7 trillion rupees, maturing Dec 21–Mar 31" | 57 words, limit 50 | "Certificates, maturing" and "Paying, bank treasuries" | never says these are certificates of deposit; the row reads like a fragment |
| 4 | "over the past two weeks"; "variable-rate repo (VRR) operations, short loans priced by auction" | 70 words, limit 50 | "Repo loans ran 14 and 28 days." | no period; repo is never explained |
| 5 | "Banks have asked the RBI for more VRR cash and some expect it to run two to three months, longer than …" | 28 words, limit 25 | "Past VRR operations ran 14 and 28 days." | VRR unexplained; repeats slide 4 |
| 7 | "certificates of deposit are redeemed"; "other liquidity tools" | 43 words, limit 38 | "other tools as deposits mature" | the other tools are never named |

At least 6 of the 15 review points name something the first answer had. On slide 4 the body went from 46 words to 18.

Slide 2 lost its last sense to code: the corrected table had a "Total, 6.7 trillion rupees" row, and `heading_echo` removed it because the heading holds that figure. Two rows without an amount were left.

The free check did see "VRR is an abbreviation nobody explains" on slide 5 of the final words. It is advice, so the pictures and the review were bought.

The planner lost the period first. Its first heading for slide 4 was "RBI lends nearly ₹5 trillion over two weeks"; its second answer changed that to "RBI lends nearly 5 trillion rupees". The first writer answer put the period back, and the correction took it out again.

Over all saved answers: 16 builds had a correction that changed 47 slides. 16 of the 47 bodies were cut by a third or more. Five slides, in two builds, lost a spelled-out abbreviation or their only stated period (`second_round_losses.py`).
## Root cause
The correction names the limit and not what must stay. The second answer is judged alone, never against the first. And an unexplained abbreviation is only advice at the one point where it is cheap to fix.
## Reproduction
Run `python3 second_round_losses.py` from the repository root. For the case: read the two "slides" answers of 25 December 19:40 UTC in the post's `.paid-calls.json` and run `check_all` and `clear_copy.read` on each.
## Recommendation
1. Compare the two answers by code. When the second drops a spelled-out abbreviation, the only period or the full name of the thing told, name that loss in the correction, or put the short explanation back by code where the limit allows. Slide 4 had 12 words to spare.
2. Say in the length correction which words must stay, and how many words to cut, not only the limit.
3. Before pictures are bought, let an abbreviation that nobody explains stop the words stage, as other word faults do.
4. In `heading_echo`, keep a row when removing it leaves no row with an amount, or make the block a line of text, as `rows_or_line` already does.
## Expected improvement
**Measured:** the losses above. **Estimated:** one failed review (about 27,000 tokens) avoided when explanations are the reason. I cannot say that this review would have passed: repeated points and two jumps between slides would remain.
## Risks
A stop for every unknown abbreviation could cost another writer call. On 68 saved December posts, my search found only two abbreviations that the post's own facts spell out and the slides never do, so it should be rare. The search is rough and may miss some.
## Offline test results
Search and replay only. No patch. Point 4 has its own finding with a tested patch.
## Related
E-153, E-182, E-317. A2-20261225-the-draft-word-check-misses-faults-the-saved-post-check-refu reads the same drafts for other rules.

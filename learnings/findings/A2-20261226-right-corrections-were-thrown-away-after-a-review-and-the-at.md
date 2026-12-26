---
id: A2-20261226-right-corrections-were-thrown-away-after-a-review-and-the-at
title: Right corrections were thrown away after a review, and the attempt ended
area: engine/repair_round.py
severity: P1
category: repeated-spend
main_commit: bb96dd6f97e37be2ec7f320abd03e3ddffaf8cce
status: open
created: 2026-12-26T11:18:02+00:00
updated: 2026-12-26T11:18:02+00:00
revision: 1
related: A2-20261226-two-checks-refused-every-repair-of-one-slide-and-siemens-end
---
## Problem
On 26 December four review rounds stopped a post because its correction was refused on form, after the review had been paid for. Two of the four still stop on newest main and are fixed here. Each such stop costs a new attempt.
**Affected posts:** evening-2026-12-21-v5 (slide 7), evening-2026-12-24-v2 (cover). **Module:** `repair_round.one_answer`, `repair_round.cover_patch`.

## Evidence
Actual saved slides, reviews and writer answers, replayed on today's engine (`benchmarks/replay_refused.py`).

| Post, UTC time | Correction refused for | On newest main | With this patch |
|---|---|---|---|
| evening-2026-12-21-v5 slide 7, 10:17 | the desk's "will prioritise" where the source says "plans to prioritise"; then three writer answers of 40 and 41 words against 38 | still stops | the desk's own three lines go in, no writer call |
| evening-2026-12-24-v2 cover, 09:47 | new dek has 73 letters on a line of 36 | still stops, both answers | goes in: "The profit covers April–September 2026. It lost ₹1,684 crore a year earlier." |
| midday-2026-12-17-v3 slide 3, 08:00 | figure told twice; owner of ₹26,300 crore | still stops | not touched: the Siemens repairs finding answers it |
| midday-2026-12-24-v2 slide 6, 06:18 | desk's two sentences for a one-paragraph slide | fixed already (E-393) | same |

## Root cause
1. `meaning_words.as_planned` puts the source's "plans to" in place of "will", but only in a first draft. The review's own line is refused before it gets there.
2. A cover dek could not gain or lose any figure. When a review asks which months a profit covers, no answer can pass.
3. The writer keeps the old dek's thoughts beside the new one. Nothing removes what the seat can't hold.

## Reproduction
From the repository root with full history: `python3 list_refused.py` writes refused.json, then `python3 replay_refused.py`. Run once without and once with the patch.

## Recommendation
Apply patch/desk-words-kept.patch.
- `as_planned` runs on every repaired field, before the checks. A promise the source can't replace is still refused.
- A cover dek may gain a period only when a slide on the same fact prints those months. It may lose a figure only then, and only one another slide prints.
- A dek too long for its seat loses the amount the headline already prints, then its last thoughts. The new part always stays.

## Expected improvement
**Measured:** 2 of the 3 rounds that still stop on newest main now go on to their recheck in the same attempt. The RBI case also needs 0 writer calls instead of 3.
**Unknown:** whether the recheck then passes. A recheck of these posts cost 9,000 to 10,700 tokens. On the PhonePe cover the desk asked to keep the IPO date, and the seat has no room for it, so the desk may ask again.

## Risks
- The dek drops a thought the desk may have wanted. Slides 2 to 7 still tell it, because only a figure printed there can go.
- `as_planned` changes the desk's words. It uses only "plans to", "could", "may" and the like, taken from the slide's own fact.

## Also tried and dropped
- **Can a free check foresee the two new questions on the RBI slide?** No. One was about a word defined on slide 4, the other about "these loan terms". A check for "The / That / These + a noun not told before" finds 8 of 152 saved questions and flags 11 of 267 sentences in posts a reader passed.
- **A line a reader asked about earlier that still stands.** The RBI headline was one: it was questioned on 25 December and stood unchanged. In all, 12 of 303 saved questions repeat an earlier one on the same line. But many such lines were later accepted once the words beside them explained them, so blocking on it would send good slides back.

## Offline test results
- In the combined set of twelve on main ad6eb8c49cc41298870f62f57aa59d4c780345df: full suite 2,341 passed, 3 skipped, 0 failed; recorded cases 248 of 248.
- Newest main bb96dd6f with both drafts applied: full suite 2,217 passed, 0 failed, 10 skipped.
- Replay of saved sessions on main 01be52a2 with both drafts: 271 passed, 1 failed. The failure, postmarket-2026-12-21-v2, was already failing on main earlier the same day (E-505).
- Together with the open Siemens repairs patch it applies cleanly, and all three slides' saved answers go in (RBI, PhonePe, Siemens). 223 tests of the touched areas pass.
- The new unit tests use synthetic slides modelled on the saved ones; the table above uses the saved ones.
No paid call was made.

## Related
Siemens repairs; E-393; E-406; review-sentence-cut; clip-only look on evening-2026-12-24-v2.

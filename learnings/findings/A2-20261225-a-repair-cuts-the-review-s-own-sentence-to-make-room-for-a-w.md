---
id: A2-20261225-a-repair-cuts-the-review-s-own-sentence-to-make-room-for-a-w
title: A repair cuts the review's own sentence to make room for a word's meaning
area: engine/repair_round.py
severity: P1
category: repeated-spend
main_commit: 70e5b1b8
status: open
created: 2026-12-25T22:17:12+00:00
updated: 2026-12-25T22:17:12+00:00
revision: 1
---
## Problem
When a review's new line drops the explanation of a word, `with_meaning` puts the explanation back. If the result is over the slide's word limit, it prints a shorter version that leaves out the review's last sentence. That sentence can be the one that answers the reader.

- **Affected posts:** postmarket-2026-12-16-v2, slide 4. No other saved post is known to have met it.
- **Affected modules:** `repair_round.with_meaning`, `repair_round.one_answer` (added with E-399 on 25 December).
## Evidence
Actual saved inputs.

- The post's locked copy holds: "This bond is a loan to India's government, repaid in 2036. Higher yields mean lower prices."
- The slide printed: "This bond is a loan to India's government, repaid in 2036; its yield is the return."
- The headline says bondholders lose value as the yield rises. The paid review at 21:12 UTC on 25 December wrote: "The next line says the yield is the return, so I could not see why a higher return makes holders lose value." It added that the slide never says prices fall when yields rise.
- The post finished with that open defect. That review used 10,631 tokens.
- The word check of PR 693 says nothing on this slide, before or after. Each sentence is true and the fault is the missing link, so no word rule should be expected to find it.
## Root cause
The full version is 52 words and the limit is 50. The next version tried is the line without its last sentence, and every check passes it. Nothing compares it with what the review asked for.
## Reproduction
Run `benchmarks/replay_slide4.py` from the repository root. It takes the slide as saved before the last repair and gives it the line held in the locked copy. The raw answer of that review is not in the saved call file, so the line is read from the locked copy. Without the patch it prints exactly the line that was published.
## Recommendation
`patch/review-sentence-cut.diff`:

- `with_meaning` no longer offers a version without one of the review's sentences.
- If the full version is only too long, the existing `slide_build.shorten` cuts the body, and no figure may be lost.
- A two-word term ("Bond yields") is now read from the "explain … at first use" message.

With the patch the slide reads: "This bond is a loan to India's government, repaid in 2036; its yield is the return. Higher yields mean lower prices." The body keeps "The yield rose about 0.02 percentage points to 7.2115% on 16 December."
## Expected improvement
- **Measured:** 1 of 1 known case prints the full line, with no writer call.
- **Estimated:** one review of about 10,000 tokens saved each time this happens. Whether the reader then accepts the slide is not known without a paid look.
## Risks
The body lost "Oil and US bond yields rebounded, ending recent bond gains." The same review could not follow that sentence, but an earlier desk note had asked for the cause, so the desk may ask again. E-402 was added on the same day so that a point the desk asked for is not dropped for the reader; this patch's cut of the body is a new way to drop it. Before merging, let the cut spare a line that `asked_before` protects, or cut the definition instead (added by the publishing thread, not tested). If the body cannot be cut, the answer is refused and a writer call follows, where the shorter line was printed before.
## Offline test results
On 70e5b1b8 with the patch: 1,896 engine tests passed, 174 replays passed, 0 external calls. The 11 saved sessions make the same number of requests as without it. The new test fails without the patch.
## Related
E-399, which this corrects. E-404 already fixes the other late review, evening-2026-12-19-v2 slide 6 ("What matters to shareholders").

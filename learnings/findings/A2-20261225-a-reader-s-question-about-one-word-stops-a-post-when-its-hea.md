---
id: A2-20261225-a-reader-s-question-about-one-word-stops-a-post-when-its-hea
title: A reader's question about one word stops a post when its headline is locked and the slide is full
area: engine/repair_round.py
severity: P1
category: preventable production failure
main_commit: bfa97944
status: open
created: 2026-12-25T20:20:40+00:00
updated: 2026-12-25T20:43:40+00:00
revision: 2
---
**Update, 26 December 02:15 IST: PR 691 (E-399) answers this post another way.** Replayed on main 4f4f59f7 with the actual saved slide: the reviewer's dek is now printed with the lost clause put back ("This one is repaid in 2036; its yield is the return."), and slide 4 has no open finding. A tested patch that takes the year out instead is attached as a reserve. It is not needed now. Use it only if a slide with a locked headline stops again on a year.

## Problem
The reviewer asked one thing of slide 4: say what "2036" means. The answer needs a sentence, the slide is at its 50-word limit, and the headline that still says "2036" may not be changed. Every repair is refused and the build stops. Another attempt starts from the same place.

- **Affected posts:** postmarket-2026-12-16-v2, sixth attempt, stopped on 26 December at 01:31 IST. It is the only open slide.
- **Affected modules:** `print_reviewer_words`, `by_field`, `one_answer`; `repair.check_patch`.
## Evidence
**Inputs: actual saved slides, review and both saved DeepSeek answers.** Replayed on af40b05d.

- The reviewer sent finished words. The body was printed. The dek ("this one is repaid in 2036") was refused, because it takes out the words that explain "yield".
- DeepSeek put the explanation in a second line, twice. Both were refused with "paragraph repair must preserve nonempty lines" (1,073 tokens, no Sonnet call).
- The printed body no longer mentions 2036. Only the locked headline does: "Indian bondholders lose value as 2036 bond yield rises".
- "Indian bondholders lose value as bond yield rises" passes every word check on this slide. As a repair it is refused: "field 'heading' is locked".
## Root cause
The repair can add an explanation or refuse it. It has no way to take out the word that raises the question. The headline is unlocked only when the desk itself names the headline.
## Reproduction
Take the post's folder as of 529e2bed, call `print_reviewer_words` with its two saved findings, then `one_answer` with the shorter headline, once as is and once with a finding that asks to replace the headline.
## Recommendation
When a reader asks what a figure or name means, and an explanation does not fit, let code remove that word from the headline and the lines, if:
1. the fact's own amount, direction and subject all stay;
2. the shorter line passes every check;
3. the word stands nowhere else on the slide.
Then the normal recheck judges it. Never do this to an amount, a percentage or a date of an event.
## Expected improvement
**Measured, offline:** the shorter headline passes the checks. **Estimated:** this post reaches its next look, which was about 10,900 tokens the last time.
## Risks
The headline becomes less exact: it no longer says which bond. The body should then name it, or the fact should stay general. Whether a reader accepts it needs a real review.
## Offline test results
The reserve patch: on the saved post the repair step ends with nothing open. Full suite on 259bf3c8: 1,895 passed, 3 skipped. Of 274 different saved reader questions, this is the only one of its kind, so its reach is small. It was not tested together with PR 691. **Tried and dropped:** joining DeepSeek's extra line to the paragraph. Both answers then pass, but code shortens the slide to 50 words by cutting exactly the added explanation, so the question stays open behind a "rewritten" note.
## Related
E-195, E-347, E-385.

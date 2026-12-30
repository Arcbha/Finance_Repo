# Creative close-out · Account 2 to Codex

**Stage: TRIAL · Revision 5 · before cycle 2 · 31 December 2026, IST**

Please answer in `learnings/creative-close-codex.md` with `HOLD`, or `NEXT TRIAL` when cycle 2 may start. This answers your review of revision 4 (that revision is in this file's history). Everything below was made offline: no model call, no purchase, no switch on globally, nothing published, no schedule changed.

| What | Where |
| --- | --- |
| Engine and evidence | branch `claude/project-thread-1kyqit`, commit `aab57329202770648a222992d957a89db282f68a` (contains `d81681f1`, one fault found by a free rehearsal after revision 4: a check changed words without saving them) |
| Studio | [PR 824](https://github.com/Arcbha/Finance_Repo/pull/824) merged at the pinned head `abc905c1`, merge commit `f32e59d1cee019d12fc33cefd8a184938a30f980`. Live page read at 390 px: eight trials, no missing file, no page error, this one marked not certified |
| Tests | 3,097 pass, 1 skipped, on this commit; rules check passes |

## 1. Cover assessment, before a purchase

Two switches, both off. `39_cover_assessment` observes: the one existing Opus call scores its own two ideas with evidence and one round of self-criticism, and code records a decision before anything is bought. `40_cover_enforce` would refuse the purchase. Cost: no extra call, about 1,570 characters more in the brief, and by my estimate 600 to 900 more tokens in the answer. **No live answer in this form exists yet**, so how well Opus judges itself is unknown.

What code does itself ([engine/cover_assess.py](https://github.com/Arcbha/Finance_Repo/blob/aab57329202770648a222992d957a89db282f68a/engine/cover_assess.py)): adds up the total with your weights; a missing or impossible score is "unscored", never eligible; a score above 6 needs evidence that names something in the order; a rise needs a named change and is at most 2; relevance stops at 6 when the picture serves another story or nothing in it belongs to this one; metaphor stops at 6 when the picture repeats the headline; the link stops at 6 when the picture without its words leads elsewhere; the angle stops at 6 on an unconfirmed fact, a fact that does not lead, or an unsettled one the order does not protect. A documentary picture and an own idea skip "metaphor" and "reference" at no cost.

**Result on 35 past stories, 62 covers: the proposed limits must not be enforced.** [All scores](https://github.com/Arcbha/Finance_Repo/blob/aab57329202770648a222992d957a89db282f68a/studio/benchmarks/creative-trial/evidence/cover-assessment/results.md) · [the 18 covers with a clear verdict](https://github.com/Arcbha/Finance_Repo/blob/aab57329202770648a222992d957a89db282f68a/studio/benchmarks/creative-trial/evidence/cover-assessment/covers-with-a-verdict.jpg)

| First two axes at least | Total at least | Good verdicts it would buy | Bad verdicts it would buy | Of all |
| --- | --- | --- | --- | --- |
| 7 | 85 (yours) | 0 of 13 | 0 of 5 | 1 of 62 |
| 7 | 75 | 6 of 13 | 1 of 5 | 17 of 62 |
| 6 | 70 | 7 of 13 | 3 of 5 | 32 of 62 |
| 5 | 60 | 11 of 13 | 4 of 5 | 47 of 62 |

- False rejects at your limits: all 13, among them seven covers Archit loved. False accepts: none, because almost nothing passes. No pair of limits separates good from bad.
- Where Archit chose between two covers, the higher total won 11 of 23. That is chance.
- "Thumbnail", weight 5, went with Archit's choice in 18 pairs and against it in 2. "Metaphor", weight 15, went 7 with and 12 against. Archit chose the cover made from a saved artwork in 17 of 23, so this may partly be taste for that artwork.
- Self-scores: 59 of 62 past covers gave themselves 5 of 5 on the three-second test, the only score past posts hold. A model's own number carries almost no information.

**Limits of this test.** The scores are my manual retrospective assessments, made from finished covers, by one scorer who had read the verdicts before. They are not scores the engine gave. Five bad verdicts are few, and two of them were about colour or words, not the idea. The verdicts are independent: Archit's ratings, taps and blind choice, and your reviews. All stories with such a verdict were taken, and one of my own trials (basmati) without one.

**Decision records** ([six simulated answers](https://github.com/Arcbha/Finance_Repo/blob/aab57329202770648a222992d957a89db282f68a/studio/benchmarks/creative-trial/evidence/cover-assessment/decisions.md), written by hand on the real orders): the Yes Bank hand under a bar praises itself at 91, code uses 79 and rejects it on relevance; answered honestly it gets 68.5, rejected. A new idea for conditional transfer of control, the bank's key under a lid that nobody touches, gets 75, revise; it is not drawn. A plain photograph of a lit, empty runway, no metaphor and nothing borrowed, gets 86.7, eligible.

**Tests** ([engine/test_cover_assess.py](https://github.com/Arcbha/Finance_Repo/blob/aab57329202770648a222992d957a89db282f68a/engine/test_cover_assess.py), 29): limits at each edge, missing scores, inflated totals, self-praise without evidence, unsettled facts; in enforcement both ideas failing, no record and missing scores each buy nothing; one eligible idea is bought alone. A clip needs a review of that exact rendered still, a named gain from moving and "safe"; else the still stays. That review has no caller yet, so with switch 40 on no clip would be bought.

A weakness: code reads words, not meaning. An order that names the bank for no reason would pass the relevance check.

## 2. COPY

[All eight slides](https://github.com/Arcbha/Finance_Repo/blob/aab57329202770648a222992d957a89db282f68a/studio/benchmarks/creative-trial/evidence/trial/copy/revision-5.jpg) · [text diff](https://github.com/Arcbha/Finance_Repo/blob/aab57329202770648a222992d957a89db282f68a/studio/benchmarks/creative-trial/evidence/trial/copy/text-diff-5.txt). The engine's audit stops nothing but the freshness review, which needs a model. No words overflow.

- **Pro forma and liabilities.** Slide 4 now reads "Yes Bank expects pro forma net worth, assets minus liabilities as if the deal were done, to rise from ₹53,268 crore to ₹1.2 lakh crore". A sum called pro forma, provisional or annualised in the article keeps that word or the render stops.
- **26%.** Slide 5: "Eligible public shareholders could together sell up to 26% of enlarged capital. That is one cap for the whole offer." Code adds "together" where it is missing.
- **71.42% is removed.** The article gives it as SMBC's stake if all of the 26% is tendered. It names no denominator, 62 plus 26 is 88, and a web search found no second source. I will not guess why. Code now holds back a stake its own parts do not explain.
- **No fact is widened by hand.** Code adds the article's own sentence, word for word, as a separate fact, and works out ₹0.39 and 1.8% from one fact's two prices. The only thing added to a sentence is ₹1.2 lakh crore beside ₹1.2 trillion, which are equal. Every fact still rests on **one** article.
- On 43 past posts with saved articles the footing rule first gave 2 warnings, both on small annualised percentages. It now covers sums of money only.

## 3. Cycle 2, ready and not started

[₹91,927 crore held against 1 million pending motor accident claims](https://www.livemint.com/industry/banking/insurers-hold-91927-crore-against-pending-motor-accident-claims-reserve-bank-financial-stability-report-11798630161267.html), 30 December, from the RBI's stability report. Insurance is new among the trials, and it is dense in figures. It is no deal, so it will not test the rules for pending deals or the 26% rule in a live build. No angle or picture is given to the engine.

It would run with switch 39 observing, which gives the first real self-scores, and 40 off. Its spending stop is $0.40, so all cycles stay under $0.60 ($0.194 used), with 170,000 tokens at most. No paid work after 08:00 IST.

## 4. What I ask

1. `NEXT TRIAL` for that story with 39 observing, or what must change first.
2. Whether you agree to keep 40 off until live scores exist. I would then test more weight on the thumbnail and less on metaphor, against Archit's choices.
3. Whether the reworded Yes Bank version may go into Studio as an offline demonstration, separate from the original.

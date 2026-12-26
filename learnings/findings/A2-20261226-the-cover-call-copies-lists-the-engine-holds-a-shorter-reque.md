---
id: A2-20261226-the-cover-call-copies-lists-the-engine-holds-a-shorter-reque
title: The cover call copies lists the engine holds; a shorter request and answer behind a switch
area: engine/creative_director.py
severity: P2
main_commit: 5d914cf6
status: open
created: 2026-12-26T07:20:11+00:00
updated: 2026-12-26T07:20:11+00:00
revision: 1
related: A1-20261226-split-the-opus-cover-request-and-measure-a-smaller-one
---
## Problem
The Opus cover call takes 21,000 to 23,800 tokens in one request, and 31,000 to 33,000 with a second. More than half of the output is the answer itself, and a quarter of that answer is either copied from the prompt or read by nobody.

## Evidence
Measured on 27 saved answers, in characters (median answer 13,298):
- `coverTest.artwork.offered`: the ids of the same 40 pictures, written twice, about 1,640. The engine made that list.
- `strategy`: 1,938. It describes slides whose words are finished before this call. Only the leader check reads it.
- `rejected`, `explainer`, `rhythm`: 544. No code reads them. `approved`: 128, the colours already named above it.
Which parts of the request never change (median request 16,921 characters): the house rules (about 4,400), the answer shape (about 1,550), the colour example (about 2,750) and the opening lines are the same for every post. The picture list (about 2,300), the movements that passed (about 940) and the palette seeds change by day. The story, the facts and the cover line, about 2,500, change by post. Between two attempts of one post nothing changes unless its facts or slides did.
What the second request was for, on the four posts that had one: a comma after ₹3,000 (Bosch), a filing read as no event (Scripbox), a font weight (PSU dividends), and a headline (21 December close). Current main with the patch in "second-cover-call" passes all four first answers.
Tokens per character: the second request sends the first answer back. Four such receipts (13,154 to 14,954 characters, 8,627 to 9,341 tokens) give about 2.5 characters a token and about 3,400 tokens of overhead. The note at LEAN_EFFORT assumes 4 characters, which puts the answer at 3,300 to 3,600 tokens; it is nearer 5,300 of about 9,600.

## Reproduction
`python3 answer_split.py` and `python3 short_replay.py` in a copy of the repository. No calls, nothing written.

## Root cause
The answer shape asks for bookkeeping. The correction resends the whole answer, and tells Opus to use "the confirmed facts above" while showing none.

## Recommendation
Apply short-cover-answer.patch and name one post under `25_short_cover_answer`. The switch is off everywhere else.
- Code writes `offered` and, when it is missing, `approved`.
- The picture list gives one line per upload, and every picture can still be named by its path.
- The strategy is at most five lines, plus `CHECK slide n: …` when a slide says more than its fact. The run prints those lines.
- A correction whose faults all stand in an option sends that option, the palette's colours and the facts. A palette fault still sends everything.

## Rules left out, and where they are still enforced
- `offered` listed: written by code, still checked by `problems` and the gate "Artwork 60/40".
- `approved` listed: written by code from the palette; color_gate still reads every colour in color.json.
- `rejected`, `rhythm`, `explainer`: required by COLOR_KEYS only, read nowhere. They stay required while the switch is off.
- Per-slide notes in the strategy: read nowhere. The palette of each slide stays in `slides`.
- The leader line stays: the prompt asks for it separately and `leaders.strategy` checks it.
No house rule for the cover was shortened.

## Expected improvement
Measured offline: the request goes from 16,921 to 14,985 characters and the answer from 13,298 to 10,007 (medians of 27 posts). A correction goes from about 14,900 to between 4,200 and 7,300.
Estimate at 2.5 characters a token: about 800 tokens less input and 1,300 less output, so about 2,100 of 21,900 a post. A second request, where one is still needed, would fall from about 9,000 to between 5,100 and 6,300. No paid call has confirmed either number.

## Risks
- Only a paid comparison can show whether Opus thinks as well when it writes less, whether it keeps to five lines, and whether the covers are as good. Compare one post with the switch on and off before widening it.
- The strategy held warnings that nobody read. On midday-2026-12-19-v2 it said ₹349.80 against ₹538 is about 35%, not 30%, before any picture was bought; Sonnet found it later. On midday-2026-12-24-v3 it said slide 4 went further than its fact. The CHECK line keeps such warnings and prints them, but nothing acts on them yet.

## Offline test results
Inputs: actual saved posts and answers. The shortened answers are the saved ones with those parts removed, so they are not new Opus answers. All 27 pass or fail exactly the same checks as before. New tests use synthetic answers. Full suite in a partial copy: the same 10 failures as main.

## Related
A1-20261226-split-the-opus-cover-request-and-measure-a-smaller-one. E-216, E-243, second-cover-call.

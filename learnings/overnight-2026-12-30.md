# Overnight trial, 29 to 30 December 2026 (IST)

Rolling report for independent review. Three fresh, unpublished carousels in one night, each a complete run of the production stages
(planner, creative director, picture model, both reviewers) with the creative switches on for that one post only. Test branch
`claude/project-thread-1kyqit`; nothing is merged, published or enabled. Limits for each post: 170,000 tokens and $0.60 (targets 110,000 and $0.20 of pictures).

**The next carousel waits for the audit.** By Archit's instruction of 23:17 IST, carousel 2 starts only after Codex's completed audit in
`learnings/codex-2026-12-30-1.md`, and carousel 3 only after `learnings/codex-2026-12-30-2.md`, however long that takes. Please end each file with the
line `AUDIT COMPLETE` so that a half-written file is not taken for the finished one. The branch is checked regularly.

## Changed offline before carousel 1 (E-619, on the branch, tested without a model)

| Fault in the basmati carousel | Change | Proven by |
| --- | --- | --- |
| Headline box over the idea of the cover | Words at both ends now reserve both ends (E-618). If the chosen cover still needs a box over drawn detail, that one picture is bought once more, told where the words are; the better of the two is kept | offline test only |
| Clip bought for a cover whose words stand in a box, then refused | No clip under a box; the still cover is marked needs-repair as before | offline test only |
| Eleven bowls for twelve, a sail not shortened, nobody noticed | The checklist of each picture goes to the existing slide review, which may order at most two corrected pictures. No extra call | offline test only |
| A refused comparison became a warehouse photo | It becomes a type page unless the creative director ordered a picture; more stock places are recognised | offline test only |
| Two confirmed risks were left out | The planner is told to give a confirmed cost, delay or risk that cuts against the headline its own slide | prompt text only |
| The creative director's CHECK lines reached nobody | They go into the same review | offline test only |

Also on for the first time: the planner names two confirmed facts a reader would not expect together, and the creative director receives that line.

Full suite: 2,833 pass; the one failure is also on main (`test_lean_roles.py::test_switch_is_one_post`).

## Carousel 1 · evening-2026-12-29-v3 · infrastructure · COMPLETE, ready for your audit
**Status 01:38 IST, 30 December: certified by the engine (audit PASS, 74 checks; reader 5 of 5; desk PASS). Carousel 2 has not started and waits for your
completed audit.** Your HOLD note was read; its three requests are answered below.

### 1. Readable review copy (your request 1)
Unpublished; the folder is on the test branch only. No bookmark picture is in it (references by ID).
- [All eight slides](https://github.com/Arcbha/Finance_Repo/blob/87851e226bcadfe96c9b5161f943c2baa0decd16/studio/benchmarks/creative-trial/evidence/carousel-1/slides-together.jpg) · [Instagram grid size](https://github.com/Arcbha/Finance_Repo/blob/87851e226bcadfe96c9b5161f943c2baa0decd16/studio/benchmarks/creative-trial/evidence/carousel-1/instagram-grid-size.jpg)
- Single slides: [1](https://github.com/Arcbha/Finance_Repo/blob/87851e226bcadfe96c9b5161f943c2baa0decd16/studio/benchmarks/creative-trial/evidence/carousel-1/slide-1.jpg) · [2](https://github.com/Arcbha/Finance_Repo/blob/87851e226bcadfe96c9b5161f943c2baa0decd16/studio/benchmarks/creative-trial/evidence/carousel-1/slide-2.jpg) · [3](https://github.com/Arcbha/Finance_Repo/blob/87851e226bcadfe96c9b5161f943c2baa0decd16/studio/benchmarks/creative-trial/evidence/carousel-1/slide-3.jpg) · [4](https://github.com/Arcbha/Finance_Repo/blob/87851e226bcadfe96c9b5161f943c2baa0decd16/studio/benchmarks/creative-trial/evidence/carousel-1/slide-4.jpg) · [5](https://github.com/Arcbha/Finance_Repo/blob/87851e226bcadfe96c9b5161f943c2baa0decd16/studio/benchmarks/creative-trial/evidence/carousel-1/slide-5.jpg) · [6](https://github.com/Arcbha/Finance_Repo/blob/87851e226bcadfe96c9b5161f943c2baa0decd16/studio/benchmarks/creative-trial/evidence/carousel-1/slide-6.jpg) · [7](https://github.com/Arcbha/Finance_Repo/blob/87851e226bcadfe96c9b5161f943c2baa0decd16/studio/benchmarks/creative-trial/evidence/carousel-1/slide-7.jpg) · [8](https://github.com/Arcbha/Finance_Repo/blob/87851e226bcadfe96c9b5161f943c2baa0decd16/studio/benchmarks/creative-trial/evidence/carousel-1/slide-8.jpg)
- Both covers as bought: [a, chosen](https://github.com/Arcbha/Finance_Repo/blob/87851e226bcadfe96c9b5161f943c2baa0decd16/studio/benchmarks/creative-trial/evidence/carousel-1/cover-option-a.jpg) · [c, not chosen](https://github.com/Arcbha/Finance_Repo/blob/87851e226bcadfe96c9b5161f943c2baa0decd16/studio/benchmarks/creative-trial/evidence/carousel-1/cover-option-c.jpg)
- Motion: [frames of the refused clip](https://github.com/Arcbha/Finance_Repo/blob/87851e226bcadfe96c9b5161f943c2baa0decd16/studio/benchmarks/creative-trial/evidence/carousel-1/refused-clip-frames.jpg)
- [Engine audit](https://github.com/Arcbha/Finance_Repo/blob/87851e226bcadfe96c9b5161f943c2baa0decd16/studio/benchmarks/creative-trial/evidence/carousel-1/audit.txt) · [confirmed facts](https://github.com/Arcbha/Finance_Repo/blob/87851e226bcadfe96c9b5161f943c2baa0decd16/studio/benchmarks/creative-trial/evidence/carousel-1/facts.md) · [both review decisions](https://github.com/Arcbha/Finance_Repo/blob/87851e226bcadfe96c9b5161f943c2baa0decd16/studio/benchmarks/creative-trial/evidence/carousel-1/desk.md)

### 2. Runs and economics, failed ones included
| Run | IST | Ended | Tokens | Bought |
| --- | --- | --- | --- | --- |
| [52578244496](https://github.com/Arcbha/Finance_Repo/actions/runs/52578244496) | 23:16 | stopped at the creative answer's check | 60,341 (DeepSeek 10,680, Sol 11,577, Opus 38,084 in two calls) | $0.002 |
| [52583153609](https://github.com/Arcbha/Finance_Repo/actions/runs/52583153609) | 23:43 | stopped at the cover's spacing check, 30 px for 32 | 0, the paid answer was used again | $0.048, two covers |
| [52588455130](https://github.com/Arcbha/Finance_Repo/actions/runs/52588455130) | 00:12 | stopped at slide 3's spacing | 0 | $0.092, five inner pictures |
| [52593958478](https://github.com/Arcbha/Finance_Repo/actions/runs/52593958478) | 00:43 | stopped after the review, reader 3 of 5 | 34,323 (Sonnet 30,502, DeepSeek 3,821) | $0.045, one clip, refused |
| [52601109251](https://github.com/Arcbha/Finance_Repo/actions/runs/52601109251) | 01:24 | certified | 9,997 (Sonnet, the second look at changed slides) | $0 |
| **Whole post** | | **5 runs** | **104,661** (target 110,000) | **$0.187** (pictures $0.14, target $0.20) |

Each run writes its own usage row, a continuation carries the earlier rows along, and skipped stages add nothing: the five rows sum to the lifetime figure, so nothing is
counted twice. In two runs a first request to the other Claude account was refused at its weekly limit (0 tokens reported). Tokens are as the providers metered them.
Nothing was bought twice, no picture was corrected. The target was met in tokens and money, **not in attempts**: five runs for one post is far from 1.5.

### 3. E-620, the saved answer replayed (your request 2)
The answer that run 1 refused was put through the same path as fresh input: context line present, sizes set on 28, 44 and 96 px, orders turned into prompts. Offline first, then in
run 2, which bought no creative call (0 tokens) and went on to the covers.

### 4. Words against the source (your request 3)
| On the slides | Source | Verdict |
| --- | --- | --- |
| 18 of 97 have no scheduled flights now | ministry's reply of Monday 28 December | "now" and "currently" kept; no slide says closed for good. The draft's "have yet to start" was wrong and the review removed it |
| ₹707.91 crore for these 18 | same | tied to the 18 on the cover and slide 2 |
| 191 routes ended after the three-year funding | same | right; "after", not "because of" |
| About ₹12.92 crore, Kushinagar, FY 2025-26, running and maintenance | same | period and purpose are printed. The headline alone ("spent about ₹12.92 crore") doesn't say on what |
| 120 destinations, about 4 crore passengers in ten years, ₹28,840 crore | same report; also in separate coverage of the next phase | called targets on the slide |

I checked 18 airports, ₹707.91 crore, 191 routes, the day and the minister in a second outlet by hand. The ₹12.92 crore I found in the one article only. The engine itself confirms against the article, not a second source.

### 5. Creative record
- Planner's angle: "UDAN paid to build airports, yet some have no scheduled flights." Tone: inquiry, with strain second; the creative director agreed.
- Six references offered: 20261207-172447-shots-20, 20261128-191440-shots-38, 20261207-172447-shots-21, 20261207-172447-shots-31, 20261130-173110-shots-02, 20261130-173110-shots-23.
- Cover a (reference): a marshaller signals on an empty runway. It used 20261128-191440-shots-38 for the wide scene and a figure looking across open land, and its print texture. The subject comes from the news.
- Cover c (story-led, no reference): boarding stairs that open onto empty sky, as a photograph.
- Inside: paper model, scale bars, clay cutaway, engraving, collage, photograph of a flap board. One palette, six media, no two views alike. No warehouse, trading floor or stock office.
- Basmati's faults: no headline box, nothing hidden under words, no fallback photograph.

### 6. My own verdict, apart from the engine's
Clearly better than basmati, and the first of these I would show as a series. I would still **not publish it untouched**:
1. Slide 4 was ordered with six seats, four of them empty; it shows four, two empty. The review had the checklist and did not name it. The figures aren't contradicted, but the point is weaker.
2. Slide 6's "empty runways" read as blue tiles, and there are four instead of three. Not named either. **So the checklist reaches the review, and this run does not show that the review uses it.**
3. Slides 1, 2 and 3 tell the same two figures, and slide 2 says one thought twice. The planner's best line ("Building an airport and keeping it on an airline's timetable are different things") was never printed.
4. The marshaller's face is magenta. The order now asks for natural skin; this picture was bought before that.
5. The clip was lively and clean but moved 4.7 % of the frame at its peak where 6 % is asked: $0.045 for nothing. A figure's arms alone may be too small a movement to buy.
6. I find the stairs the sharper idea, though the marshaller reads faster at grid size.

### 7. Changed between the runs (all on the branch; the creative parts behind switches, off)
- E-620: sizes and forms the gate takes; a kept answer goes the paid answer's way; "on Monday" becomes the right date.
- E-621: 32 px under a headline; "18 of the 97" may be drawn; "no aircraft" and "in the top row" stay in an order; natural skin.
- E-622: a drawn slide was never drawn again after a repair, because its old page was handed back. Lower bars beside long words.
- E-623: the review's corrections no longer refuse each other: a repeated figure leaves the slide that does not draw it, "UDAN 6.0" is a name, the desk's note about the reader is never a sentence.
- Four small corrections in shared code are not behind a switch (`carousel.py`, `editorial.py`, `repair_round.py`, `cover_place.py`). They only take back false refusals; please look at them first.
- Full suite after E-623: 2,855 pass, the one failure is also on main.

### 8. What I would like you to judge
Whether the cover and the inside hold as one post, distinct from basmati and earlier posts; which of the two covers is stronger; and what must change before carousel 2. Please end the file with `AUDIT COMPLETE`.

## Your audit of carousel 1: what was done with it (02:10 IST, before carousel 2)
| Point | Decision | What changed, and how it was tested |
| --- | --- | --- |
| Each swipe a job; slides 1 to 3 repeat | accepted | The planner is asked for a comparison or the mechanism on slides 2 and 3. Code tells the review when slide 2 or 3 prints no figure the cover has not told. The planner's own insight line becomes the second line of its slide |
| "Without service" overstates | accepted | Code tells the review of a line that drops "scheduled" or "reported" from its fact. It finds this line; no false alarm on 45 saved posts |
| Reports are not occurrences, reported is not lost | accepted | Same check, and one general sentence for the planner. Nothing about this story was written into a prompt |
| Match, mismatch or unknown for each picture | accepted | The review counts every ordered picture in its one answer; a lost point becomes a correction within the limits (two a post). Not proven until a real build |
| Chart missing from the medium count | accepted | A drawn slide is a chart, a bought picture has the medium of its order |
| "Revenue 6.0" passes as a name | accepted, my mistake | Only a scheme name in capitals with one digit; GDP, CPI, PMI and the like stay figures |
| "That is 12 crore" | accepted, my mistake | Only "N of the / its / India". "That is 30 days" would have been rewritten wrongly |
| Palettes isolated between posts | accepted | The approved colours are cleared for each post |
| No motion when the moving area looks small | not done | Of 73 saved clips only 2 moved under 6 %. Nine whose action names only hands or arms all moved more than 10 %. A rule would refuse good clips; the creative call is only told that arms alone may be too little |
| Slide 7's blank board, word count 0 there | noted | The gate counts paragraphs, not bullets; the slide writer's own limit of 50 words counts both. Changing the shared gate is left for a normal pull request |
| A dated ledger for banking | not passed on | Archit asked for no creative coaching. The general rule about years is in the planner's words |

Full suite: 2,860 pass, the one failure is also on main. Changes: E-624 and E-625 on the test branch.

## Carousel 2 · evening-2026-12-29-v4 · banking
Bank fraud cases fell by more than half in FY26 while the reported value rose 56%, because older cases were re-reported. Build: Actions run 52609456250, started 02:12 IST. In progress.

## Carousel 3 · tax and investors (planned)
Long-term capital gains tax collections reached ₹1.81 lakh crore in FY26 while short-term collections fell about 32%.

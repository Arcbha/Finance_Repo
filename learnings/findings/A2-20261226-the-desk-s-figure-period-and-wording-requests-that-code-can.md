---
id: A2-20261226-the-desk-s-figure-period-and-wording-requests-that-code-can
title: The desk's figure, period and wording requests that code can see before pictures are bought
area: engine/slide_build.py, engine/desk_asks.py (new)
severity: P2
category: editorial
main_commit: d90107383b02995d72b005fb41fec989b1f70558
status: open
created: 2026-12-26T10:01:52+00:00
updated: 2026-12-26T10:01:52+00:00
revision: 1
related: A1-20261226-find-before-the-first-look-what-the-desk-will-ask-to-change
---
## Problem
A desk change request was open on 38 looks bought from 24 December to 07:00 UTC on 26 December (593,648 tokens). The assignment asks which of them code could have found free, before pictures.
Short answer: few. Most requests are wording, pictures or causes that need a reader. Asked as P1; filed as P2 because the measured saving is small.
**Affected posts:** evening-2026-12-21-v3, evening-2026-12-24-v4, midday-2026-12-19-v2, midday-2026-12-20-v3, midday-2026-12-24-v3, postmarket-2026-12-16-v2. **Modules:** slide_build.problems, clear_copy.figs, fact_pack background lines.

## Evidence
benchmarks/looks.md lists all 38 looks with the desk's request, its kind, whether the slide's words were saved as they stood, and whether it is found. Actual saved inputs; the kinds were sorted by hand by one reader.

| Found by | Looks with at least one request found | Tokens of those looks |
|---|---|---|
| Today's engine | 3 | 54,899 |
| This patch, on the actual saved slide | 5 | 73,142 |
| This patch, slide words reconstructed (founding year 2012; only the corrected slide was saved) | 1 | 7,738 |
| Not found | 29 | 457,869 |

The slide's words as they stood are saved for 25 of the 38 looks; the other 13 can't be replayed.
These are looks where one request is found, not looks avoided. See Expected improvement.

## Root cause
1. The figure check reads digits only, so "six to eight months" passes.
2. `clear_copy.carry` drops a background line that brings a new figure, but `figs` skips years and numbers in words. "Founded in 2012" and "six to eight months" stay in the background, the writer uses them, and the desk refuses them as having no confirmed fact.
3. Nothing looks at an EBITDA margin called "profit margin", "first drop" for "first time below 4%", a sentence whose figures were cut out, or people who "finish below the open".

## Reproduction
`python3 benchmarks/saved_slides.py` and `python3 benchmarks/unseen_posts.py` from the repository root with the patch applied. `python3 benchmarks/table.py benchmarks/looks.json` rebuilds the table.

## Recommendation
Apply patch/desk-asks.patch: one new module of about 70 lines, called from `slide_build.problems`. The years and lengths of time are the general part. The other four rules each come from one or two real cases, so treat them as regression guards, not as broad detectors.
Leave these to the desk, after looking at them:
- **Causes that stand only in a fact's `why`** (9 looks name a cause or claim). Desks refused some and accepted others, so a code rule would refuse right lines. A clear house rule on whether a `why` may be printed would help more than code.
- **Full company names** (9 looks). A gate exists; it doesn't know the longer name the desk wants when the facts never give it.
- **Pictures** (9 looks). Words don't show them.
- A first try that trimmed such years from background lines when facts are saved was dropped: it broke sentences and lost useful definitions.

## Expected improvement
**Measured on actual looks: none proven avoided.** All six looks had other findings open. The nearest is midday-2026-12-19-v2 on 25 December, 16:48 UTC (8,920 tokens): two of its three other lines come from the broken sentence, but 11.3% told twice would have stayed.
**Estimate:** at most that one look, 8,920 of 593,648 tokens (1.5%). The real gain is fewer open requests per look. A refusal costs one more free-check round of the slide writer; that cost was not measured.

## Risks
- On 596 different saved slide versions of posts not kept aside: 11 slide versions refused, all real on reading against today's saved facts. For the two premarket-2026-12-22 versions the facts may have been saved differently at the time.
- One slide in the current copy of a post is refused: midday-2026-12-25-v3 slide 6 prints "May 2022", which only a background line holds. That post has no review; a -v4 replaced it.
- A length of time or a year in a `compare` line is allowed, because desks accepted it on midday-2026-12-20-v2 and postmarket-2026-12-16-v2.
- One saved session, evening-2026-12-21-v3, now ends with slide 6 open, for the EBITDA margin the desk itself sent back. Its saved answers hold no corrected line. The replay therefore shows one more failure than main; it needs a fresh answer or an updated expectation.

## Offline test results
- Unseen posts, rule frozen first: midday-2026-12-17-v3, evening-2026-12-18-v2, midday-2026-12-26-v2. **0 of their 5 saved desk requests found**, 0 false alarms on 27 slide versions. The rule does not reach beyond the kinds it was built on. After that run only the matching of time units was corrected (four weeks is no longer excused by four months); the result stayed the same.
- With the earlier patches direction-and-certainty and price-without-base also applied, Siemens slide 4 is refused for "will make" while the plant is still being set up: the same slide and cause as the desk's request, another line.
- 16 new tests pass. Full suite: 2,145 passed, 1 failed. The failure, test_filing_is_an_event, also fails on main without the patch and is already filed.
- carousel_replay: 255 passed, 2 failed: the session named under Risks, and postmarket-2026-12-21-v2, which main already fails since E-505.
- The unit tests use synthetic lines modelled on saved ones. No paid call was made.

## Related
A1-20261226-find-before-the-first-look-what-the-desk-will-ask-to-change; direction-and-certainty; price-without-base; tables-and-times-told-twice (lengths of time on two slides).

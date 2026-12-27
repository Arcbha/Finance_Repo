---
id: A1-20261227-slides-point-at-things-they-never-name-or-give-dividend-paye
title: Slides point at things they never name or give (dividend payers, evening-2026-12-27-v4)
area: engine/clear_copy.py, engine/slide_build.py, engine/fact_pack.py
severity: P1
main_commit: 8c5a483acd0e5423c272fda4bbd35b3b66e8e2c7
status: open
created: 2026-12-27T05:06:44+00:00
---
## Problem
The review read twelve unclear lines and gave 2 of 5. Most point at something the slide does not have. 75,758 tokens, the most of the five.

## Context
Read cold-read.json and the slides in studio/carousels/evening-2026-12-27-v4 (commit above, and the slides as they were at the first review in its history). By kind:
- *A pointer with nothing behind it*: "That range is the amount each share received" on a slide without a range; "This cash reward"; "The price fell while …" with no fall told.
- *A company the reader has not met*: "a refiner", "the refiner", for the company of the next slide.
- *A line about the post instead of the story*: "shows this next", "The amount starts with what each share receives".
- *A name spoiled on the way*: "Star rating agency crisil" from "star rating agency CRISIL".
- *A market day in house words*: "the last finished session before the market shut".
- *Slides beside the story*: slides 6 and 7 tell one-day closes of Infosys and ITC in a story about ten years of dividends. Look at the facts chosen: did the pack hold their payouts?
The new cover clip was refused as well; say why, from its saved record. The dateline fault of slide 1 (too like recent posts) is part of this too, if code could have seen it before the review.

## Acceptance
- A free check, on the words stage, names each of the first five kinds with the slide and the line, and code corrects those it can correct surely (the name's capitals, the company's name for "the refiner" when only one fits).
- "That range" or "the band" with a range on the same slide passes, and so does "the lender" after its name.
- Slides 6 and 7: a cause and a fix at the plan or fact stage, or the reason why there is none.
- Measured on all saved posts: how many lines it names, how many a paid reader had asked about, false alarms, and what it says about certified posts (reader 5).
- Regression tests from this post's own lines.

## Limits
Offline only, no model calls and no paid builds. Extend the checks that exist. Not blocking unless the measurement shows no false alarm on certified posts.

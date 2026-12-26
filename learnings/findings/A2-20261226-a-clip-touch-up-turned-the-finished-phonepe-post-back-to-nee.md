---
id: A2-20261226-a-clip-touch-up-turned-the-finished-phonepe-post-back-to-nee
title: A clip touch-up turned the finished PhonePe post back to needs-repair over words that had passed
area: engine/recheck.py, engine/repair_round.py, engine/previews.py
severity: P1
category: repeated-spend
main_commit: d90107383b02995d72b005fb41fec989b1f70558
status: open
created: 2026-12-26T10:07:26+00:00
updated: 2026-12-26T10:07:26+00:00
revision: 1
---
## Problem
evening-2026-12-24-v2 was ready at 12:45 IST on 26 December. A build at 15:13 IST only had to set the paid clip again, because a dark rim stood round the date label (E-506). It ended needs-repair, over the cover's words, which had not changed.

## Evidence
Actual saved reviews of both builds (cold-read.json at 9e5484a72 and 624df12ba). Slide 1 reads the same in both: "PhonePe swings to a ₹201 crore net profit | It lost ₹1,684 crore a year earlier. An IPO could follow in early 2027."

| | 12:45 IST | 15:17 IST |
|---|---|---|
| Reader score | 5 | 4 |
| Question about slide 1 | none | which period the profit covers |
| Desk | no fix | one fix: say April to September 2026 |

Two rewrites were then refused for length: 75 and 73 characters where 72 fit. The post now stands at 8 attempts and 204,898 tokens.

## Reproduction
`git show 9e5484a72:studio/carousels/evening-2026-12-24-v2/cold-read.json` beside the same file at 624df12ba.

## Root cause
1. The second look takes slide 1 as changed because its picture file changed, and asks again about its words.
2. The result of a touch-up replaces the finished version, also when it is worse.

## Recommendation
1. When a slide's printed words equal those of the last review that passed them, a new question about the words is saved as advice. It blocks only when it says that a figure, name or date is wrong. The picture and the clip are judged as now.
2. A touch-up of a ready post that ends worse keeps the ready version in the preview, and records the attempt beside it.
No patch yet: both parts need the coordinator's choice on what a second look may reopen. The period is a fair point for the next cover: a profit figure on a cover could name its period.

## Expected improvement
Measured: this post would have stayed ready. Estimate: one look and two small rewrites less for each such touch-up. How often it happens is unknown; one case seen.

## Risks
A real fault that the first look missed would only be advice. Figures, names and dates keep blocking.

## Offline test results
None; evidence only, from actual reviews.

## Related
E-503, E-506, E-211

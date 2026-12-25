---
id: A2-20261225-code-can-leave-a-table-without-an-amount-and-nothing-sees-a
title: Code can leave a table without an amount, and nothing sees a length of time told twice
area: engine/slide_build.py
severity: P2
category: editorial and visual
main_commit: af40b05d
status: open
created: 2026-12-25T20:17:29+00:00
updated: 2026-12-25T20:17:29+00:00
revision: 1
related: A2-20261225-the-length-correction-strips-the-explanations-that-the-first
---
## Problem
evening-2026-12-21-v5 passed every free word check and failed its first paid review with 15 points. Two causes in that review are plain enough for code.

1. `heading_echo` took out the row "Total · 6.7 trillion rupees ($72.6 billion)", because the heading holds 6.7 trillion. "Certificates · maturing" and "Paying · bank treasuries" were printed alone.
2. "14 and 28 days" and "two- or three-month" stood on slides 4 and 5. The figure rules skip small counts.

- **Affected posts:** evening-2026-12-21-v5. Tables without an amount: also evening-2026-12-21-v3 slide 2 and midday-2026-12-19-v2 slide 2.
- **Affected modules:** `slide_build.heading_echo`, `slide_build.rows_or_line`, `clear_copy.read`, `clear_copy.told_once`.
## Evidence
All inputs are actual saved ones.

**Tables.** Rows taken by `heading_echo`, and tables with no amount afterwards:

| Source | Tables | Row taken | No amount left | Both |
|---|---|---|---|---|
| Writers' raw answers | 21 | 2 | 3 | 1 |
| Replay sessions | 18 | 1 | 0 | 0 |
| Saved posts, run through it again | 49 | 4 | 5 | 1 |

So code emptied a table once in a real build. In one older post it would also take the first of three loan steps ("Up to ₹2.5 lakh · 85%").

More often the plan itself orders a table of words. That happened in 3 of the 16 saved builds with a plan. The reviewer raised a row or cell of all three ("Can change under the agreement", "Trigger Shares in index", "Paying / bank treasuries"). Every other plan table that had rows held at least one amount.

**Times told twice.** 3 of 91 saved posts, and all of them do repeat the point: this one, midday-2026-12-02 (three months) and midday-2026-12-18 (one year). Bond names such as "10-year" are left out. The last two posts are older and were not raised by a reader.

**The 15 points of the review:**

| Points | Could free code see it before the pictures? |
|---|---|
| Slide 2: the "Paying" row | Yes, with this patch |
| Slides 4 and 5: 14 and 28 days, two or three months, and the desk's line on it (3 points) | Yes, with this patch |
| Slide 5: "VRR" unexplained | Already seen by `clear_copy`, as advice that stops nothing |
| Slide 4: no period for the 5 trillion; "repo" unexplained. Slide 2: "Certificates" unnamed. Slide 7: "VRRs" unexplained | Partly. The first draft had the period and the names; see the finding on the length correction |
| Desk lines on slides 2 and 4 (2 points) | They repeat the points above |
| Slide 6: tax outflows again | Tried, not proposed. A check on phrases from a fact's cause fired twice on 89 posts, once wrongly |
| Slide 4: "why banks are asking for more time". Slide 7: loans favoured over what; "bulk deposits" as a new name for certificates (3 points) | No. These need a reader |
## Root cause
`heading_echo` looks at one row, not at what the table still says. `rows_or_line` protects any table the plan wrote. A fact's `compare` line told slide 5 to use the lengths that slide 4's own fact gives.
## Reproduction
`tables_without_amount.py`, `times_told_twice.py` (needs the patch) and `phrases_twice.py`, each with `<repo>`. No paid call.
## Recommendation
Apply `patch/tables-and-times.diff`:

1. A row with a second figure keeps that figure ("$72.6 billion"). The last amount of a table and a step of a scale are never taken; the existing check then asks the writer.
2. A plan's table of words and dates becomes a sentence before the writer is asked, when the fact has no two further figures to show.
3. A length of time gets one home: the slide whose own fact gives it. The other slide is told once, as advice. It never fails the stage.
4. A comparison is not offered to a slide when another slide's fact already gives that length.
## Expected improvement
**Measured, offline:** no table is emptied by code any more (1 before, in the raw answers). The three plan tables above become sentences. The 11 saved sessions need the same number of requests. **Estimated:** four of the 15 points gone. Only a real review can show that.
## Risks
Point 2 reverses a small decision of E-260, under which such a table could stand in when the writer kept failing. I changed that test: a plan table with an amount still stands in. A sentence has no such stand-in. Point 3 can bring a finished slide into the second request.
## Offline test results
On af40b05d with the patch: 1,803 engine tests pass, 6 of them new. All 11 sessions, 17 faults and 131 cases pass, no outside call.
## Related
E-182, E-259, E-260, E-267, E-387, and the finding on the length correction.

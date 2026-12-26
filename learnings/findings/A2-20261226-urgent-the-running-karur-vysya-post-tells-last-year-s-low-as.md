---
id: A2-20261226-urgent-the-running-karur-vysya-post-tells-last-year-s-low-as
title: Urgent - the running Karur Vysya post tells last year's low as this week's
area: engine/slide_build.py, engine/meaning_words.py
severity: P0
category: financial-accuracy
main_commit: 16273a7bc593b67b801a1c93dcf6680422adb5e0
status: open
created: 2026-12-26T10:43:49+00:00
updated: 2026-12-26T10:43:49+00:00
revision: 1
---
## Problem
midday-2026-12-26-v7, now in its second paid attempt, slide 5: "Karur Vysya Bank shares hit their December low. On 24 December, people buying Karur Vysya Bank shares could pay as little as ₹247.62." The fact says 24 December **2025**. Slide 2 gives the close of Thursday, 24 December 2026 as ₹308.40. A reader is told the share fell to ₹247.62 this week.

- **Affected posts:** midday-2026-12-26-v7, slide 5. The saved words of the first attempt are reused.
- **Affected modules:** the slide words and their date checks.
## Evidence
Actual saved files: carousel.json slide 5, facts.json F06, sources/S01.md ("52-week low level of ₹247.62 per share on December 24, 2025"; up 23.37% in one year). Nothing stopped it before the cover call.
Also on this post, lesser: slide 2 "That close compares with the previous session" tells nothing, because the article gives 0.61% without a direction. Slide 4 "Customers needed other ways to bank during the pause" is in neither article.
## Reproduction
Read slide 5 beside F06.
## Root cause
The slide leaves the year out. No free check asks for it when a fact's date lies in another year than the post. Which step dropped it is being traced; a tested check follows as an update.
## Recommendation
Correct slide 5 before this post is called ready, whatever the paid review says. A line that fits: heading "Karur Vysya Bank's low was a year ago", dek "On 24 December 2025, the share touched its 52-week low of ₹247.62."
## Expected improvement
One wrong date kept out of a post. No token saving claimed.
## Risks
None for the correction of the words. If the review has already passed the slide, it needs one short look again.
## Offline test results
None yet; read by hand by two of us.
## Related
A2-20261226-a-cover-call-that-broke-in-the-role-server-ended-the-build-a

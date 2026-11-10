# ig-DevFnZxlCQO

Source: https://www.instagram.com/p/DevFnZxlCQO/?img_index=2&cplk=N25hcTZlMndqMGJm · tags: Learn how to structure a short form script
carousel · 8 slides (6 image, 2 video) · 4:5
Files: `sheet.jpg` (every slide in swipe order; video slides as 3 frames) · `thumb.jpg` · `clip.mp4` (5 s from slide 01 at 0.0s) · `metrics.json` · slides in `references/inbox/ig-DevFnZxlCQO/`

## Slides (mechanical — ingest v1)
Light = mean luminance 0–100 · Busy = edge pixels (text/graphic density) · Empty = negative space around the dominant colour.

| # | Type | Size | Aspect | Palette (top 3) | Light | Busy | Empty | Video |
|---|---|---|---|---|---|---|---|---|
| 01 | video | 720×900 | 4:5 | — | — | — | — | 5.0s · motion 1.36 · pan 0.0% · cuts 0 · events 3.4/s |
| 02 | image | 1080×1350 | 4:5 | `#000000` 31% `#0b0705` 26% `#030101` 25% | 7.1 | 3.7% | 66.9% | — |
| 03 | image | 1080×1350 | 4:5 | `#060504` 36% `#000000` 32% `#020101` 20% | 4.9 | 4.0% | 85.4% | — |
| 04 | image | 1080×1350 | 4:5 | `#000000` 31% `#080504` 25% `#2f2824` 24% | 5.2 | 3.0% | 70.4% | — |
| 05 | image | 1080×1350 | 4:5 | `#000000` 32% `#090604` 27% `#030101` 19% | 5.5 | 3.8% | 73.3% | — |
| 06 | video | 720×900 | 4:5 | — | — | — | — | 5.0s · motion 0.15 · pan 0.0% · cuts 0 · events 1.0/s |
| 07 | image | 1080×1350 | 4:5 | `#000000` 31% `#060504` 28% `#36261e` 18% | 5.1 | 3.7% | 76.8% | — |
| 08 | image | 1080×1350 | 4:5 | `#000000` 31% `#090706` 23% `#040404` 22% | 4.6 | 2.2% | 85.2% | — |

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · slide n (and timestamp for a video slide) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. For still slides read: the slide-1 hook, layout grid, type scale and weight, colour, the one data form, how slide n hands off to n+1, the last slide. Then set "studied": true in references/index.json. -->
- **Whole-script map as one UI card** · slide 2 · engine: StatCard/EntityCard listing 8 rows (label + bar of varying length, loop rows with a ring icon), rows stagger in 0.15 s on the spoken beat names · T20 supports
- **Named step, one idea, one line** · slides 3-7 · engine: LinkLine header (small "STEP n" chip, 70 px display title, 2-line body with one accent phrase) repeated as a chapter card; same grid each time so the swipe reads as rhythm · T15 supports
- **Retention curve as the data form** · slides 3, 6 @ 1.2-3.8s · engine: REQUEST: line-chart shot with a drawn dip-then-plateau curve and a dashed anchor marker; loop version redraws two bumps (draw ~1.2 s) with beat bars underneath · T8 supports
- **Quote chips as open-loop examples** · slide 5 · engine: three stacked rounded plates (ring icon + a spoken-style line), pop in 0.2 s apart; maps to on-screen caption lines that end a block unresolved · T20 supports
- **Tripled CTA funnel then keyword gift** · slides 7-8 · engine: NumberStack-like three plates narrowing (everyone saw / stayed / warmest) then EndBrand with one big keyword in quotes, 96 px accent · T15 supports

Fit: script-structure explainer for hook, structure and end beats; its 8-beat map suits a how-it-works beat inside a market-explainer reel, and its keyword CTA suits the end card.

## Script lessons
- **Hook line**: "This is the perfect structure for short-form content" (slide 1) then "Every viral short follows the same 8 beats" (slide 2): a superlative promise plus a countable number, inside the first 5 s.
- **Structure**: fixed 8-beat spine (hook, lead, body 1, open loop, body 2, open loop, body 3, CTA); one step per slide, each with a one-line job: hook breaks the pattern, lead carries to 10 s, body gives value first, loops re-hook.
- **Turn**: slide 3 to 4 "Once they're anchored, they're not scrolling off" flips from grabbing attention to earning trust ("value first, so they trust the rest").
- **Re-hook**: open loops written as unresolved lines ("Yet, that's not the craziest part...", "And funnily enough...") placed at the end of each block; repeat twice in a reel, no more.
- **CTA / last line**: "Want this as a fill-in-the-blank template? Comment CONTENT and I'll send my full template": question, keyword, named deliverable. Preceded by a funnel line (hook-viewers, finishers, warmest viewers) that justifies the ask.


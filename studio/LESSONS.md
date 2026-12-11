# Lessons from failed audits — read before you build

Written by `engine/audit_learn.py review` after every audit (editor 2026-12-08). Each lesson is a check that failed in
≥ 3 of the last 10 posts. Before the first render, check your post against each one, and when it fails
try the fix that cleared it before. A lesson retires by itself after it stops failing. Generated: never hand-edit;
the editor's rules stay in PLAYBOOK / AGENTS.md.

## Header contrast (pixels) — failed in 9 of the last 10 posts
- **Needs:** every colour in the wordmark / count / footer ≥ 3:1 against the pixels behind it (10th percentile)
- **Last seen:** midday-2026-12-11 — 3 “The Rupee Magazi” rgb(238, 241, 246) 1.5:1
- **Cleared before** on midday-2026-12-11 by changing: `slides[0].chromeColors.brand` → #EEF1F6; `slides[0].chromeColors.swipe` → #EEF1F6; `slides[0].chromeColors.wm` → #EEF1F6; `slides[1].copy[1]` → Kalyan Jewellers' share price is down more than 6% since Thursday's close, P.C. 
- **Cleared before** on midday-2026-12-11 by changing: `(no spec change: assets, page or engine)`

## Script rulebook — failed in 9 of the last 10 posts
- **Needs:** studio/SCRIPT-RULEBOOK.md structure
- **Last seen:** midday-2026-12-11 — rulebook: the `REHOOK 1` sentence isn't in the narration word for word: “Cheaper tomorrow. Costlier today.”; rulebook: the `REHOOK 2` sentence isn't in the narration word for word: “Three things to watch.”
- **Cleared before** on evening-2026-12-10 by changing: `slides[2].copy[3]` → Its own investors are split.; `slides[3].copy[3]` → And one holder cannot even sit in the room.
- **Cleared before** on midday-2026-12-11 by changing: `slides[4].copy[0]` → Cheaper tomorrow. Costlier today.; `slides[4].copy[1]` → New gold costs the shop less today.; `slides[4].copy[2]` → The gold already on the shelf is worth less today.; `slides[4].copy[3]` → Same metal. Same hour. Both true.

## Cover moves — failed in 9 of the last 10 posts
- **Needs:** slide 1 is the cover loop (`poster.py loop`, clip on slide 1) and ≥ 6% of the frame moves at the peak, ≥ 2.5% on average
- **Last seen:** midday-2026-12-11 — slide 1 is a still
- **Cleared before** on postmarket-2026-12-10 by changing: `slides[0].clip.from` → 0; `slides[0].clip.src` → studio/posters/postmarket-2026-12-10-cover/loop.mp4; `slides[0].clip.to` → 4
- **Cleared before** on evening-2026-12-10 by changing: `slides[0].clip.from` → 0; `slides[0].clip.src` → studio/posters/evening-2026-12-10-cover/loop.mp4; `slides[0].clip.to` → 4

## Spacing — failed in 9 of the last 10 posts
- **Needs:** no text blocks overlap; each role pair keeps its minimum (kicker→heading 28, heading→figure 32, figure→caption 12, caption→body 24, list items 16 …) and the same gap on every slide (engine/spacing.py, the spacer agent)
- **Last seen:** midday-2026-12-11 — slide 3: tag→heading gap 22 px < 28 — “11 December · Midday” → “Buyers wait for cheaper ”
- **Cleared before** on midday-2026-12-11 by changing: `slides[2].copy[2]` → Follow The Rupee Magazine for the next shelf check.; `slides[2].follow` → Follow The Rupee Magazine for the next shelf check.; `slides[2].kicker` → 11 December · Midday; `slides[3].heading` → A fall marks down
the shelf's stock.
- **Cleared before** on midday-2026-12-11 by changing: `(no spec change: assets, page or engine)`

## Sameness review — failed in 9 of the last 10 posts
- **Needs:** the freshness agent (blind: pictures only) names the elements; the engine maps names to canonical elements; nothing resting comes back
- **Last seen:** midday-2026-12-11 — no sameness.md (freshness agent: review <slug>); no elements recorded (sameness.py record)
- **Cleared before** on postmarket-2026-12-10 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on midday-2026-12-11 by changing: `slides[3].copy[2]` → Buyers wait a month for a lower price. The shop keeps holding gold it already pa; `slides[5].seedreamAssets[0]`; `slides[6].copy[3]` → Q3 inventory days: how long the shop's money sits as stock.

## Text contrast — failed in 8 of the last 10 posts
- **Needs:** WCAG AA
- **Last seen:** midday-2026-12-11 — 5 “The Rupee Magazine” 1.3:1; 6 “The Rupee Magazine” 1.3:1; 7 “The Rupee Magazine” 1.3:1
- **Cleared before** on evening-2026-12-10 by changing: `slides[3].chromeInk` → dark; `slides[5].chromeInk` → dark
- **Cleared before** on midday-2026-12-11 by changing: `slides[4].chromeInk` → dark; `slides[5].chromeInk` → dark; `slides[6].chromeInk` → dark

## Say what happened — failed in 8 of the last 10 posts
- **Needs:** headlines, sub-headlines, rehooks and closers say what happened, never what didn't (editor 2026-11-25, E-048)
- **Last seen:** midday-2026-12-11 — slide 4: 'A 5% fall takes ₹5 lakh off ₹1 crore of stoc'
- **Cleared before** on evening-2026-12-10 by changing: `slides[1].chromeInk` → dark; `slides[1].palette.accent` → #8A1F6B; `slides[1].palette.ground` → #FAF7FD; `slides[2].chromeInk` → dark
- **Cleared before** on midday-2026-12-11 by changing: `slides[0].chromeColors.brand` → #EEF1F6; `slides[0].chromeColors.swipe` → #EEF1F6; `slides[0].chromeColors.wm` → #EEF1F6; `slides[1].copy[1]` → Kalyan Jewellers' share price is down more than 6% since Thursday's close, P.C. 

## Type ladder — failed in 7 of the last 10 posts
- **Needs:** only tag 28 / body 44 / heading 96 px + ONE hero size ≥ 118 per slide, measured inside the video slides too (engine/CAROUSEL.md)
- **Last seen:** midday-2026-12-11 — slide 1: 22px '11 DECEMBER · MIDDAY', 20px 'And the till is the bigg'
- **Cleared before** on evening-2026-12-10 by changing: `slides[0].chromeInk` → dark; `slides[2].followCarrier` → a small paper ticket stub tied to the courier's plum ribbon; `slides[2].followPointer` → the courier's returned scroll, its plum ribbon pointing toward the footer ticket
- **Cleared before** on midday-2026-12-11 by changing: `slides[0].chromeColors.brand` → #B3261E; `slides[0].chromeColors.swipe` → #4A5670; `slides[0].chromeColors.wm` → #0E1E3F; `slides[0].motif` → object

## Plain English — failed in 7 of the last 10 posts
- **Needs:** explainer, proof, data and receipt slides speak in full, specific sentences (studio/SCRIPT-RULEBOOK.md §10)
- **Last seen:** midday-2026-12-11 — slide 2: % of what? 'Since Thursday's close, Kalyan Jewellers' | slide 4: not a full sentence: 'A fall marks down the gold on the shelf' | slide 6: % of what? 'P.C. Jeweller: about 6% below Thursday's'; % of what? 'Titan: ₹4,813.70 close, a
- **Cleared before** on postmarket-2026-12-10 by changing: `acronyms[0]` → VIX; `acronyms[1]` → SAIL; `acronyms[2]` → IT; `acronyms[3]` → PSU
- **Cleared before** on midday-2026-12-11 by changing: `slides[0].chromeColors.brand` → #EEF1F6; `slides[0].chromeColors.swipe` → #EEF1F6; `slides[0].chromeColors.wm` → #EEF1F6; `slides[1].copy[1]` → Kalyan Jewellers' share price is down more than 6% since Thursday's close, P.C. 

## Picture resolution — failed in 6 of the last 10 posts
- **Last seen:** midday-2026-12-11 — option-a2.png 1280×1600 shown 1080×1350 (×1.69)  → a small picture is never shown soft: find the high-res original or upscale (python3 engine/upscale.py <file> --min-short <px>) to ≥ its shown size × scale — COVER-PLAYBOOK §7f; data-lowres-
- **Cleared before** on evening-2026-12-10-cover by changing: `concepts[0].from` → story; `concepts[0].id` → a; `concepts[0].idea` → Storybook sky: private walled garden on a cloud, lantern town far below, a magpi; `concepts[0].kind` → same-art
- **Cleared before** on midday-2026-12-11-cover by changing: `coverTest.base` → assets/seedream/option-a2-x2.png

## Words per slide — failed in 6 of the last 10 posts
- **Needs:** ≤ 38 a slide (≤ 50 on explainer, data, proof, slide-3 signature-follow, signature-return and body slides), burnt-in copy included; headings ≤ 12
- **Last seen:** midday-2026-12-11 — 4:51>50 · words/limit per slide 1:38/38 2:40/50 3:40/50 4:51/50 5:27/38 6:29/50 7:50/50 8:22/38
- **Cleared before** on midday-2026-12-11 by changing: `slides[0].chromeColors.brand` → #EEF1F6; `slides[0].chromeColors.swipe` → #EEF1F6; `slides[0].chromeColors.wm` → #EEF1F6; `slides[1].copy[1]` → Kalyan Jewellers' share price is down more than 6% since Thursday's close, P.C. 
- **Cleared before** on midday-2026-12-11 by changing: `slides[3].copy[2]` → Buyers wait a month. The shop keeps holding gold it already paid for.

## Type case — failed in 6 of the last 10 posts
- **Needs:** no ALL-CAPS words (acronyms/tickers ok), no letter-spacing, no uppercase (engine/CAROUSEL.md)
- **Last seen:** midday-2026-12-11 — 2: 'Kalyan Jewellers down more than 6%. PC J'; 6: 'PC Jeweller: about 6% lower.'
- **Cleared before** on postmarket-2026-12-10 by changing: `acronyms[0]` → VIX; `acronyms[1]` → SAIL; `acronyms[2]` → IT; `acronyms[3]` → PSU
- **Cleared before** on midday-2026-12-11 by changing: `slides[0].chromeColors.brand` → #B3261E; `slides[0].chromeColors.swipe` → #4A5670; `slides[0].chromeColors.wm` → #0E1E3F; `slides[0].motif` → object

## Colour plan followed — failed in 6 of the last 10 posts
- **Needs:** build exactly the colorist's color.json slides plan; a change goes back to the colorist (approve), never straight into the slide
- **Last seen:** midday-2026-12-11 — slide 2: no palette.ground; slide 2: no palette.accent; slide 3: no palette.ground; slide 3: no palette.accent; slide 4: no palette.ground; slide 4: no palette.accent; slide 5: no palette.ground; slide 5: no palette.accent; slide 6: no pale
- **Cleared before** on evening-2026-12-10 by changing: `slides[1].chromeInk` → dark; `slides[1].palette.accent` → #8A1F6B; `slides[1].palette.ground` → #FAF7FD; `slides[2].chromeInk` → dark
- **Cleared before** on midday-2026-12-11 by changing: `slides[0].chromeColors.brand` → #B3261E; `slides[0].chromeColors.swipe` → #4A5670; `slides[0].chromeColors.wm` → #0E1E3F; `slides[0].motif` → object

## Same artist — failed in 5 of the last 10 posts
- **Needs:** a cover on the editor's artwork makes the post ONE artist's series: every slide 2…n−1 `medium: editor-art` in that art's material, light and finish (data made from the material, never a flat chart/riso/CG slide beside it); judged by eye in the review against the art (COVER-PLAYBOOK §7g, editor 2026-12-01)
- **Last seen:** midday-2026-12-11 — slide(s) 2:chart, 3:photo, 4:photo, 5:photo, 6:photo, 7:photo leave the cover art's medium (photograph)
- **Cleared before** on postmarket-2026-12-10 by changing: `fonts.body` → Inter; `fonts.head` → Archivo; `slides[0].chromeColors.brand` → #A8352A; `slides[0].chromeColors.swipe` → #E6F0E4
- **Cleared before** on midday-2026-12-11 by changing: `slides[0].chromeColors.brand` → #B3261E; `slides[0].chromeColors.swipe` → #4A5670; `slides[0].chromeColors.wm` → #0E1E3F; `slides[0].motif` → object

## Carousel chrome zones — failed in 4 of the last 10 posts
- **Last seen:** midday-2026-12-11 — own chrome: The Rupee Magazine, Swipe →; text in the bar/footer zone: The Rupee Magazine, 11 DECEMBER · MIDDAY, Swipe →  → the carousel overlays the wordmark (top 110 px) and Swipe → (bottom 92 px): no data-t=chrome, nothing in those bands
- **Cleared before** on postmarket-2026-12-10-cover by changing: `coverTest.base` → assets/option-a-plate.jpg
- **Cleared before** on midday-2026-12-11-cover by changing: `coverTest.base` → assets/seedream/option-a2.png

## Editor art kept — failed in 4 of the last 10 posts
- **Last seen:** midday-2026-12-11 — coverTest.base (the editor's picture, upscaled with engine/upscale.py) is not a visible <img> in the poster — no code redraw of editor art, photo OR drawing (E-086)  → COVER-PLAYBOOK §7g: keep (the picture + our words) or reimagine (same me
- **Cleared before** on evening-2026-12-10-cover by changing: `concepts[0].from` → story; `concepts[0].id` → a; `concepts[0].idea` → Storybook sky: private walled garden on a cloud, lantern town far below, a magpi; `concepts[0].kind` → same-art
- **Cleared before** on midday-2026-12-11-cover by changing: `coverTest.base` → assets/seedream/option-a2.png

## Follow slide — failed in 4 of the last 10 posts
- **Needs:** the last slide is a solo `end` slide: from 2026-11-30 its own head + sub tied to THIS story, no echo of the last 15 posts' follow lines or the library (engine/follow.py check; lines.json is inspiration only), "Follow The Rupee Magazine", no figures, ≤ 24 words (studio/follow/README.md)
- **Last seen:** midday-2026-12-11 — 25 words (≤ 24: one line + the follow)
- **Cleared before** on premarket-2026-12-10 by changing: `slides[7].copy[1]` → The hike is already in the price.; `slides[7].copy[2]` → Follow The Rupee Magazine for tonight's 7 pm inflation read.; `slides[7].cta` → Follow The Rupee Magazine for tonight's 7 pm inflation read.; `slides[7].heading` → The hike is already in the price.
- **Cleared before** on midday-2026-12-11 by changing: `slides[0].chromeColors.brand` → #B3261E; `slides[0].chromeColors.swipe` → #4A5670; `slides[0].chromeColors.wm` → #0E1E3F; `slides[0].motif` → object

## No earth / noir — failed in 4 of the last 10 posts
- **Needs:** no earth ground (warm black, espresso, brown, umber, tan, stone) and no noir ground (black, graphite, charcoal) on any slide — editor 2026-12-01: 'remove Earthy Noir bullshit from everywhere'
- **Last seen:** midday-2026-12-10 — earth grounds (warm black/espresso/brown/umber/tan/stone) on slides [2, 3, 4, 5, 6, 7, 8]
- **Cleared before** on evening-2026-12-09 by changing: `acronyms[2]` → JSW; `slides[0].chromeColors.brand` → #A8362A; `slides[0].chromeColors.swipe` → #1F2418; `slides[0].chromeColors.wm` → #1F2418
- **Cleared before** on midday-2026-12-10 by changing: `slides[1].palette.ground` → #FCEEEA; `slides[2].palette.ground` → #F8E5E0; `slides[3].palette.ground` → #FCEEEA; `slides[4].art` → The chart on paper #FFF7F5: one teal line from ₹68.92 up to ₹181.34 with a mint 

## Loop clip matches plate — failed in 4 of the last 10 posts
- **Last seen:** premarket-2026-12-10 — Δ 12.5
- **Cleared before** on premarket-2026-12-10-cover by changing: `motion.review` → pass: the six strip frames run the same thing — the jade ribbons on the right cl

## Cover motion honest — failed in 4 of the last 10 posts
- **Needs:** `poster.py loop` passed with a named physical action (poster.json motion.action), no cut-out window and no band of the picture sliding as one piece — Seedance first, code only for separate cut-outs (E-090, SHAPES §5)
- **Last seen:** premarket-2026-12-10 — seedance · action: The jade ribbons on the right of the marble rotunda climb steadily upward, sliding past the level oxblood ribbon, then settle back to the same height, two even cycles. The picture keeps its exact brightness and exposure —
- **Cleared before** on postmarket-2026-12-09 by changing: `slides[0].clip.from`; `slides[0].clip.src`; `slides[0].clip.to`
- **Cleared before** on premarket-2026-12-10 by changing: `slides[1].copy[0]` → Nifty closed 36.65 points under 26,000.; `slides[1].copy[1]` → Sensex closed at 84,512.45. Wall Street was flat, with the S&P 500 at 7,258.07. ; `slides[1].copy[2]`; `slides[1].heading` → Nifty closed 36.65 points under 26,000.

## Audit read every slide — failed in 4 of the last 10 posts
- **Needs:** a gate that reads nothing fails instead of passing (E-060)
- **Last seen:** evening-2026-12-10 — slide 2: copy[] but no text measured on its page; slide 3: copy[] but no text measured on its page; slide 4: copy[] but no text measured on its page; slide 5: copy[] but no text measured on its page; slide 6: copy[] but no text measured on 
- **Cleared before** on postmarket-2026-12-10 by changing: `slides[0].chromeColors.swipe` → #E6F0E4; `slides[0].palette.accent`; `slides[0].palette.ground`; `slides[7].copy[0]`
- **Cleared before** on evening-2026-12-10 by changing: `slides[4].openLine` → So how would it actually list?

## Follow on slide 3 — failed in 4 of the last 10 posts
- **Needs:** slide 3 = `signature-follow`: its story text over a second signature art, "Follow The Rupee Magazine" + the post's own follow line (from 2026-11-30, no echo of the last 15 posts), `textOn`, `art`; no arrow from 2026-11-28 (studio/follow/README.md)
- **Last seen:** midday-2026-12-11 — slide 3 has no `art` (the signature background: what it shows and how it complements the slide's text); slide 3 has no `followCarrier` (the object the "Follow The Rupee Magazine" line sits on or in — a tag, a stamp, a ticket; a plain senten
- **Cleared before** on evening-2026-12-10 by changing: `slides[0].chromeColors.brand` → #8A1F6B; `slides[0].chromeColors.swipe` → #5D5470; `slides[0].chromeColors.wm` → #231A33; `slides[2].followPointer`
- **Cleared before** on midday-2026-12-11 by changing: `slides[0].chromeColors.brand` → #B3261E; `slides[0].chromeColors.swipe` → #4A5670; `slides[0].chromeColors.wm` → #0E1E3F; `slides[0].motif` → object

## Cover typography — failed in 3 of the last 10 posts
- **Last seen:** evening-2026-12-09 — headline occupies over 32% of the cover height; tighten the copy or type block
- **Cleared before** on evening-2026-12-09-cover by changing: `concepts[0].from` → story; `concepts[0].id` → a; `concepts[0].idea` → The quay is built to exactly the halfway mark in open water: finished cream ston; `concepts[0].title` → Half a quay
- **Cleared before** on evening-2026-12-09-cover by changing: `(no spec change: assets, page or engine)`

## Poster cover — failed in 3 of the last 10 posts
- **Needs:** python3 engine/poster.py render <poster> until it passes (for: carousel-cover); put its credits in the caption
- **Last seen:** postmarket-2026-12-10 — ✗ No box behind Swipe: 1 panel(s) behind the Swipe → footer  → never a plate/box/pill under 'Swipe →': keep the picture's bottom-right calm in the Seedream prompt and pick a legible approved ink (carousel.json slide 1 chromeColors.swipe, co
- **Cleared before** on premarket-2026-12-10 by changing: `slides[0].coverTest.artwork.chose` → 20261128-191440-shots-24; `slides[0].coverTest.artwork.looked` → 20261128-191440-shots-24, 20261128-191440-shots-26, 20261130-173110-shots-01; `slides[0].coverTest.artwork.offered` → 103; `slides[0].coverTest.artwork.taste.from[0]` → 20261128-191440-shots-24
- **Cleared before** on postmarket-2026-12-10 by changing: `(no spec change: assets, page or engine)`

## Body ≤ 25 words — failed in 3 of the last 10 posts
- **Needs:** under the heading, ≤ 25 words a slide — read at arm's length on a phone (SHAPES §6)
- **Last seen:** midday-2026-12-10 — slide 2: 30, slide 4: 28
- **Cleared before** on evening-2026-12-09 by changing: `slides[3].copy[0]` → Adani Ports, JSW Infrastructure: private.; `slides[3].copy[1]` → Container Corporation of India (CONCOR) hauls boxes inland.; `slides[3].copy[3]` → Now the scale check.; `slides[3].openLine` → Now the scale check.
- **Cleared before** on midday-2026-12-10 by changing: `slides[0].chromeColors.swipe` → #FFF7F5; `slides[1].chromeColors.wmBg` → #FCEEEA; `slides[1].copy[0]` → ₹1 lakh at ₹68.92 on 1 January bought about 1,450 shares.; `slides[1].copy[1]` → Each 10 held add 1 new-company (HCSL) share: 145 more.

## Follow accent — failed in 3 of the last 10 posts
- **Needs:** "Follow The Rupee Magazine" on slide 3 is a subtle footer (tag size ≤ 48 px, bottom quarter) in the post's contrasting accent, ≥ 3:1 — a nudge, not a CTA (editor 2026-11-27)
- **Last seen:** midday-2026-12-11 — slide 3: "Follow The Rupee Magazine" not found on the render
- **Cleared before** on evening-2026-12-10 by changing: `slides[0].chromeInk` → dark; `slides[2].followCarrier` → a small paper ticket stub tied to the courier's plum ribbon; `slides[2].followPointer` → the courier's returned scroll, its plum ribbon pointing toward the footer ticket
- **Cleared before** on midday-2026-12-11 by changing: `slides[2].chromeColors.brand` → #B3261E; `slides[2].chromeColors.swipe` → #4A5670; `slides[2].chromeColors.wm` → #0E1E3F; `slides[2].chromeInk` → dark

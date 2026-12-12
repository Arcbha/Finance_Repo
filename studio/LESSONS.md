# Lessons from failed audits — read before you build

Written by `engine/audit_learn.py review` after every audit (editor 2026-12-08). Each lesson is a check that failed in
≥ 3 of the last 10 posts. Before the first render, check your post against each one, and when it fails
try the fix that cleared it before. A lesson retires by itself after it stops failing. Generated: never hand-edit;
the editor's rules stay in PLAYBOOK / AGENTS.md.

## Header contrast (pixels) — failed in 10 of the last 10 posts
- **Needs:** every colour in the wordmark / count / footer ≥ 3:1 against the pixels behind it (10th percentile)
- **Last seen:** midday-2026-12-12 — 6 “The Rupee Magazi” rgb(178, 63, 12) 3.0:1
- **Cleared before** on midday-2026-12-12 by changing: `slides[3].chromeColors.brand` → #13284A; `slides[3].chromeColors.swipe` → #13284A; `slides[3].chromeColors.wm` → #13284A; `slides[3].chromeInk` → dark
- **Cleared before** on midday-2026-12-12 by changing: `slides[5].chromeColors.brand` → #13284A; `slides[5].chromeColors.swipe` → #13284A

## Script rulebook — failed in 10 of the last 10 posts
- **Needs:** studio/SCRIPT-RULEBOOK.md structure
- **Last seen:** midday-2026-12-12 — rulebook: the `REHOOK 1` sentence isn't in the narration word for word: “By the time you can bid, the book is public.”
- **Cleared before** on midday-2026-12-11 by changing: `slides[4].copy[0]` → Cheaper tomorrow. Costlier today.; `slides[4].copy[1]` → New gold costs the shop less today.; `slides[4].copy[2]` → The gold already on the shelf is worth less today.; `slides[4].copy[3]` → Same metal. Same hour. Both true.
- **Cleared before** on midday-2026-12-12 by changing: `slides[0].chromeInk` → dark; `slides[1].copy[1]` → So the floor is 8.8% below the ₹162.25 close (calculated).; `slides[4].copy[1]` → By the time you can bid, the book is public.

## Say what happened — failed in 10 of the last 10 posts
- **Needs:** headlines, sub-headlines, rehooks and closers say what happened, never what didn't (editor 2026-11-25, E-048)
- **Last seen:** midday-2026-12-12 — slide 4: 'The floor is a reserve: the seller won't tak'; slide 7: 'A reserve fixes the seller's price, not your'
- **Cleared before** on midday-2026-12-11 by changing: `slides[0].chromeColors.brand` → #EEF1F6; `slides[0].chromeColors.swipe` → #EEF1F6; `slides[0].chromeColors.wm` → #EEF1F6; `slides[1].copy[1]` → Kalyan Jewellers' share price is down more than 6% since Thursday's close, P.C. 
- **Cleared before** on midday-2026-12-12 by changing: `acronyms[0]` → IST; `acronyms[1]` → NSE; `acronyms[2]` → OFS; `acronyms[3]` → SAIL

## Cover moves — failed in 10 of the last 10 posts
- **Needs:** slide 1 is the cover loop (`poster.py loop`, clip on slide 1) and ≥ 6% of the frame moves at the peak, ≥ 2.5% on average
- **Last seen:** midday-2026-12-12 — slide 1 is a still
- **Cleared before** on evening-2026-12-10 by changing: `slides[0].clip.from` → 0; `slides[0].clip.src` → studio/posters/evening-2026-12-10-cover/loop.mp4; `slides[0].clip.to` → 4
- **Cleared before** on midday-2026-12-11 by changing: `slides[0].clip.src` → studio/posters/midday-2026-12-11-cover/loop.mp4

## Spacing — failed in 10 of the last 10 posts
- **Needs:** no text blocks overlap; each role pair keeps its minimum (kicker→heading 28, heading→figure 32, figure→caption 12, caption→body 24, list items 16 …) and the same gap on every slide (engine/spacing.py, the spacer agent)
- **Last seen:** midday-2026-12-12 — slide 5: tag→figure gap 20 px < 28 — “What the book says” → “6.74x”
- **Cleared before** on midday-2026-12-11 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on midday-2026-12-12 by changing: `slides[1].copy[0]` → SAIL set its share-sale floor at ₹148 a share.; `slides[1].copy[1]` → The floor is 8.8% below Wednesday's close of ₹162.25 (calculated).

## Sameness review — failed in 10 of the last 10 posts
- **Needs:** the freshness agent (blind: pictures only) names the elements; the engine maps names to canonical elements; nothing resting comes back
- **Last seen:** midday-2026-12-12 — review verdict is not PASS; measured close to midday-2026-12-11 (top-3 0.726) but the review names nothing they share — look again at slide 06 vs midday-2026-12-11 07
- **Cleared before** on midday-2026-12-11 by changing: `slides[5].copy[0]` → Kalyan Jewellers' share price: down more than 6%, from ₹710.60 on Thursday to a ; `slides[5].copy[2]` → Titan Company's share price: ₹4,813.70 close, about ₹4,749 now, about 1% lower.; `slides[6].copy[4]` → Gold's fall is a discount at the counter and a markdown in the vault.
- **Cleared before** on midday-2026-12-12 by changing: `slides[2].chromeColors.brand` → #FDF4EF; `slides[2].chromeColors.swipe` → #FDF4EF; `slides[2].chromeColors.wm` → #FDF4EF; `slides[2].chromeInk`

## Text contrast — failed in 8 of the last 10 posts
- **Needs:** WCAG AA
- **Last seen:** midday-2026-12-12 — 1 “The Rupee Magazine” 1.4:1; 1 “Swipe →” 1.4:1
- **Cleared before** on midday-2026-12-11 by changing: `slides[4].chromeInk` → dark; `slides[5].chromeInk` → dark; `slides[6].chromeInk` → dark
- **Cleared before** on midday-2026-12-12 by changing: `slides[0].chromeInk` → dark; `slides[1].copy[1]` → So the floor is 8.8% below the ₹162.25 close (calculated).; `slides[4].copy[1]` → By the time you can bid, the book is public.

## Type ladder — failed in 8 of the last 10 posts
- **Needs:** only tag 28 / body 44 / heading 96 px + ONE hero size ≥ 118 per slide, measured inside the video slides too (engine/CAROUSEL.md)
- **Last seen:** midday-2026-12-12 — slide 1: 112px 'The seller set a ₹148 fl', 34px 'A reserve price, not a s'
- **Cleared before** on midday-2026-12-11 by changing: `slides[0].chromeColors.brand` → #B3261E; `slides[0].chromeColors.swipe` → #4A5670; `slides[0].chromeColors.wm` → #0E1E3F; `slides[0].motif` → object
- **Cleared before** on midday-2026-12-12 by changing: `acronyms[0]` → IST; `acronyms[1]` → NSE; `acronyms[2]` → OFS; `acronyms[3]` → SAIL

## Plain English — failed in 8 of the last 10 posts
- **Needs:** explainer, proof, data and receipt slides speak in full, specific sentences (studio/SCRIPT-RULEBOOK.md §10)
- **Last seen:** midday-2026-12-12 — slide 6: % of what? 'Thursday's close was ₹158.74, so the flo'; % of what? 'Wednesday's close was ₹162.25, so the pr'
- **Cleared before** on midday-2026-12-12 by changing: `slides[1].copy[0]` → SAIL set its share-sale floor at ₹148 a share.; `slides[1].copy[1]` → The floor is 8.8% below Wednesday's close of ₹162.25 (calculated).
- **Cleared before** on midday-2026-12-12 by changing: `slides[2].copy[1]` → They bid 6.74 times the first slice of shares.; `slides[2].copy[2]` → The extra 3.5% was sold too: up to 7% of SAIL, about ₹4,279 crore at ₹148.; `slides[3].chromeColors.brand` → #FDF4EF; `slides[3].chromeColors.swipe` → #FDF4EF

## Type case — failed in 7 of the last 10 posts
- **Needs:** no ALL-CAPS words (acronyms/tickers ok), no letter-spacing, no uppercase (engine/CAROUSEL.md)
- **Last seen:** midday-2026-12-12 — 1: 'The government sold SAIL cheap. Big fund'; 2: 'SAIL's floor: ₹148 a share. Wednesday cl'; 7: 'Watch where SAIL trades against ₹148 aft'
- **Cleared before** on midday-2026-12-11 by changing: `slides[0].chromeColors.brand` → #B3261E; `slides[0].chromeColors.swipe` → #4A5670; `slides[0].chromeColors.wm` → #0E1E3F; `slides[0].motif` → object
- **Cleared before** on midday-2026-12-12 by changing: `acronyms[0]` → IST; `acronyms[1]` → NSE; `acronyms[2]` → OFS; `acronyms[3]` → SAIL

## Colour plan followed — failed in 7 of the last 10 posts
- **Needs:** build exactly the colorist's color.json slides plan; a change goes back to the colorist (approve), never straight into the slide
- **Last seen:** evening-2026-12-11 — slide 3 ground #FBF0CF ≠ plan #F3E1AC; slide 6 ground #FBF0CF ≠ plan #F3E1AC; slide 6 accent #8B1A1E ≠ plan #3F6283
- **Cleared before** on evening-2026-12-10 by changing: `slides[1].chromeInk` → dark; `slides[1].palette.accent` → #8A1F6B; `slides[1].palette.ground` → #FAF7FD; `slides[2].chromeInk` → dark
- **Cleared before** on midday-2026-12-11 by changing: `slides[0].chromeColors.brand` → #B3261E; `slides[0].chromeColors.swipe` → #4A5670; `slides[0].chromeColors.wm` → #0E1E3F; `slides[0].motif` → object

## Picture resolution — failed in 6 of the last 10 posts
- **Last seen:** evening-2026-12-11 — option-a.png 1280×1600 shown 1080×1035 (×1.69)  → a small picture is never shown soft: find the high-res original or upscale (python3 engine/upscale.py <file> --min-short <px>) to ≥ its shown size × scale — COVER-PLAYBOOK §7f; data-lowres-o
- **Cleared before** on midday-2026-12-11-cover by changing: `coverTest.base` → assets/seedream/option-a2-x2.png
- **Cleared before** on evening-2026-12-11-cover by changing: `coverTest.base` → studio/posters/evening-2026-12-11-cover/assets/seedream/option-a-x1.71875.png; `coverTest.language.medium` → cel-shaded painted manga illustration

## Words per slide — failed in 6 of the last 10 posts
- **Needs:** ≤ 38 a slide (≤ 50 on explainer, data, proof, slide-3 signature-follow, signature-return and body slides), burnt-in copy included; headings ≤ 12
- **Last seen:** midday-2026-12-12 — 3:57>50 · words/limit per slide 1:7/38 2:20/50 3:57/50 4:40/50 5:30/38 6:39/50 7:34/50 8:24/50
- **Cleared before** on midday-2026-12-12 by changing: `slides[0].chromeColors.brand` → #13284A; `slides[0].title` → Seller set a ₹148 floor. Big funds piled in.; `slides[1].copy[1]` → So the floor is 8.8% below Wednesday's close (calculated).; `slides[2].copy[1]` → They bid 6.74 times the shares in the base sale.
- **Cleared before** on midday-2026-12-12 by changing: `slides[2].copy[1]` → They bid 6.74 times the first slice of shares.; `slides[2].copy[2]` → The extra 3.5% was sold too: up to 7% of SAIL, about ₹4,279 crore at ₹148.; `slides[3].chromeColors.brand` → #FDF4EF; `slides[3].chromeColors.swipe` → #FDF4EF

## Follow on slide 3 — failed in 6 of the last 10 posts
- **Needs:** slide 3 = `signature-follow`: its story text over a second signature art, "Follow The Rupee Magazine" + the post's own follow line (from 2026-11-30, no echo of the last 15 posts), `textOn`, `art`; no arrow from 2026-11-28 (studio/follow/README.md)
- **Last seen:** midday-2026-12-12 — slide 3 `followStyle: accent-rule` repeats midday-2026-12-11 — invent a new follow form for this post; slide 3's follow carrier "a thin burnt-orange rule under the story text, the" echoes midday-2026-12-11 ("a thin red rule on the mist grou
- **Cleared before** on midday-2026-12-11 by changing: `slides[0].chromeColors.brand` → #B3261E; `slides[0].chromeColors.swipe` → #4A5670; `slides[0].chromeColors.wm` → #0E1E3F; `slides[0].motif` → object
- **Cleared before** on midday-2026-12-12 by changing: `slides[0].chromeColors.brand` → #13284A; `slides[0].title` → Seller set a ₹148 floor. Big funds piled in.; `slides[1].copy[1]` → So the floor is 8.8% below Wednesday's close (calculated).; `slides[2].copy[1]` → They bid 6.74 times the shares in the base sale.

## Carousel chrome zones — failed in 5 of the last 10 posts
- **Last seen:** midday-2026-12-12 — text in the bar/footer zone: The seller set a ₹14  → the carousel overlays the wordmark (top 110 px) and Swipe → (bottom 92 px): no data-t=chrome, nothing in those bands
- **Cleared before** on evening-2026-12-11-cover by changing: `coverTest.base` → studio/posters/evening-2026-12-11-cover/assets/seedream/option-a-x1.71875.png; `coverTest.language.medium` → cel-shaded painted manga illustration
- **Cleared before** on midday-2026-12-12-cover by changing: `(no spec change: assets, page or engine)`

## Editor art kept — failed in 5 of the last 10 posts
- **Last seen:** midday-2026-12-12 — coverTest.base (the editor's picture, upscaled with engine/upscale.py) is not a visible <img> in the poster — no code redraw of editor art, photo OR drawing (E-086); reimagine of a photo: the photo must reach the poster as an <img> (coverTe
- **Cleared before** on evening-2026-12-11-cover by changing: `coverTest.base` → assets/seedream/option-a-x1.71875.png
- **Cleared before** on midday-2026-12-12-cover by changing: `facts[0].cite` → ET + Mint sale notice: floor ₹148 (notes.md fact 1, sources B/C); `facts[0].label`; `facts[0].sources[0]`; `facts[0].sources[1]`

## No earth / noir — failed in 4 of the last 10 posts
- **Needs:** no earth ground (warm black, espresso, brown, umber, tan, stone) and no noir ground (black, graphite, charcoal) on any slide — editor 2026-12-01: 'remove Earthy Noir bullshit from everywhere'
- **Last seen:** evening-2026-12-11 — earth grounds (warm black/espresso/brown/umber/tan/stone) on slides [2, 3, 4, 5, 6, 7, 8]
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

## Same artist — failed in 4 of the last 10 posts
- **Needs:** a cover on the editor's artwork makes the post ONE artist's series: every slide 2…n−1 `medium: editor-art` in that art's material, light and finish (data made from the material, never a flat chart/riso/CG slide beside it); judged by eye in the review against the art (COVER-PLAYBOOK §7g, editor 2026-12-01)
- **Last seen:** midday-2026-12-11 — slide(s) 2:chart, 3:photo, 4:photo, 5:photo, 6:photo, 7:photo leave the cover art's medium (photograph)
- **Cleared before** on postmarket-2026-12-10 by changing: `fonts.body` → Inter; `fonts.head` → Archivo; `slides[0].chromeColors.brand` → #A8352A; `slides[0].chromeColors.swipe` → #E6F0E4
- **Cleared before** on midday-2026-12-11 by changing: `slides[0].chromeColors.brand` → #B3261E; `slides[0].chromeColors.swipe` → #4A5670; `slides[0].chromeColors.wm` → #0E1E3F; `slides[0].motif` → object

## Audit read every slide — failed in 4 of the last 10 posts
- **Needs:** a gate that reads nothing fails instead of passing (E-060)
- **Last seen:** evening-2026-12-10 — slide 2: copy[] but no text measured on its page; slide 3: copy[] but no text measured on its page; slide 4: copy[] but no text measured on its page; slide 5: copy[] but no text measured on its page; slide 6: copy[] but no text measured on 
- **Cleared before** on postmarket-2026-12-10 by changing: `slides[0].chromeColors.swipe` → #E6F0E4; `slides[0].palette.accent`; `slides[0].palette.ground`; `slides[7].copy[0]`
- **Cleared before** on evening-2026-12-10 by changing: `slides[4].openLine` → So how would it actually list?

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

## Cover typography — failed in 3 of the last 10 posts
- **Last seen:** evening-2026-12-11 — headline ink needs at least 54 px on each side for the grid crop
- **Cleared before** on evening-2026-12-09-cover by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on evening-2026-12-11-cover by changing: `caption` → India paid 7.21% for ten years. Who blinks next?; `concepts[0].from` → story; `concepts[0].id` → a; `coverTest.artMedium` → cel-shaded painted manga illustration

## Follow slide — failed in 3 of the last 10 posts
- **Needs:** the last slide is a solo `end` slide: from 2026-11-30 its own head + sub tied to THIS story, no echo of the last 15 posts' follow lines or the library (engine/follow.py check; lines.json is inspiration only), "Follow The Rupee Magazine", no figures, ≤ 24 words (studio/follow/README.md)
- **Last seen:** midday-2026-12-11 — 25 words (≤ 24: one line + the follow)
- **Cleared before** on premarket-2026-12-10 by changing: `slides[7].copy[1]` → The hike is already in the price.; `slides[7].copy[2]` → Follow The Rupee Magazine for tonight's 7 pm inflation read.; `slides[7].cta` → Follow The Rupee Magazine for tonight's 7 pm inflation read.; `slides[7].heading` → The hike is already in the price.
- **Cleared before** on midday-2026-12-11 by changing: `slides[0].chromeColors.brand` → #B3261E; `slides[0].chromeColors.swipe` → #4A5670; `slides[0].chromeColors.wm` → #0E1E3F; `slides[0].motif` → object

## Poster cover — failed in 3 of the last 10 posts
- **Needs:** python3 engine/poster.py render <poster> until it passes (for: carousel-cover); put its credits in the caption
- **Last seen:** midday-2026-12-12 — ✗ Carousel chrome zones: text in the bar/footer zone: The seller set a ₹14  → the carousel overlays the wordmark (top 110 px) and Swipe → (bottom 92 px): no data-t=chrome, nothing in those bands
- **Cleared before** on postmarket-2026-12-10 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on midday-2026-12-12 by changing: `slides[0].chromeColors.brand` → #13284A; `slides[0].title` → Seller set a ₹148 floor. Big funds piled in.; `slides[1].copy[1]` → So the floor is 8.8% below Wednesday's close (calculated).; `slides[2].copy[1]` → They bid 6.74 times the shares in the base sale.

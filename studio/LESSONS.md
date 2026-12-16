# Lessons from failed audits — read before you build

Written by `engine/audit_learn.py review` after every audit (editor 2026-12-08). Each lesson is a check that failed in
≥ 3 of the last 10 posts. Before the first render, check your post against each one, and when it fails
try the fix that cleared it before. A lesson retires by itself after it stops failing. Generated: never hand-edit;
the editor's rules stay in PLAYBOOK / AGENTS.md.

## Editor art kept — failed in 9 of the last 10 posts
- **Last seen:** evening-2026-12-16 — coverTest.base (the editor's picture, upscaled with engine/upscale.py) is not a visible <img> in the poster — no code redraw of editor art, photo OR drawing (E-086)  → COVER-PLAYBOOK §7g: keep (the picture + our words) or reimagine (same me
- **Cleared before** on evening-2026-12-16-cover by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on midday-2026-12-16-cover by changing: `coverTest.base` → assets/seedream/option-a-x2.10938.png

## Picture resolution — failed in 8 of the last 10 posts
- **Last seen:** evening-2026-12-16 — a-art.png 1280×1600 shown 1080×1350 (×1.69)  → a small picture is never shown soft: find the high-res original or upscale (python3 engine/upscale.py <file> --min-short <px>) to ≥ its shown size × scale — COVER-PLAYBOOK §7f; data-lowres-ok o
- **Cleared before** on evening-2026-12-16-cover by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on midday-2026-12-16-cover by changing: `artifacts.art.marks` → Seedream option-a.png 1280×1600 upscaled with engine/upscale.py --min-short 2700; `artifacts.art.source` → assets/seedream/option-a.png; `artifacts.art.src` → assets/seedream/option-a-x2.10938.png; `coverTest.base` → studio/posters/midday-2026-12-16-cover/assets/seedream/option-a-x2.10938.png

## Header contrast (pixels) — failed in 8 of the last 10 posts
- **Needs:** every colour in the wordmark / count / footer ≥ 3:1 against the pixels behind it (10th percentile)
- **Last seen:** midday-2026-12-16 — 1 “The Rupee Magazi” rgb(255, 255, 255) 1.2:1; 2 “The Rupee Magazi” rgb(255, 255, 255) 1.4:1; 3 “The Rupee Magazi” rgb(255, 255, 255) 1.4:1; 4 “The Rupee Magazi” rgb(255, 255, 255) 1.1:1; 5 “The Rupee Magazi” rgb(255, 255, 255) 1.3:1; 6 “Th
- **Cleared before** on evening-2026-12-11 by changing: `slides[0].chromeColors.brand` → #8B1A1E; `slides[0].chromeColors.wm` → #1F1A1C; `slides[0].chromeInk` → dark
- **Cleared before** on premarket-2026-12-16 by changing: `(no spec change: assets, page or engine)`

## Script rulebook — failed in 8 of the last 10 posts
- **Needs:** studio/SCRIPT-RULEBOOK.md structure
- **Last seen:** midday-2026-12-16 — rulebook: no `## Structure` map above ## Narration (studio/SCRIPT-RULEBOOK.md §9); carousel.json has no `structure` map {component: slide}
- **Cleared before** on premarket-2026-12-11 by changing: `slides[1].copy[1]` → The Dow lost 3.13% of its value, to 49,148.59.; `slides[1].copy[4]` → Nifty 50 lost 0.94% of its value, to 25,719.45.; `slides[2].copy[2]` → Gold lost about 4% of its price, near $3,683.; `slides[5].copy[0]` → Cheap AI caps what India charges.
- **Cleared before** on premarket-2026-12-16 by changing: `slides[2].copy[0]` → Overnight, the AI trade let go — again.; `slides[2].copy[1]` → US investors sold technology after inflation data revived rate fears at the Fed,; `slides[2].copy[2]` → Follow The Rupee Magazine — one page each morning, before the open.; `slides[2].textOn` → plate

## Cover moves — failed in 8 of the last 10 posts
- **Needs:** slide 1 is the cover loop (`poster.py loop`, clip on slide 1) and ≥ 6% of the frame moves at the peak, ≥ 2.5% on average
- **Last seen:** midday-2026-12-16 — slide 1 is a still
- **Cleared before** on evening-2026-12-11 by changing: `slides[0].clip.from` → 0; `slides[0].clip.src` → studio/posters/evening-2026-12-11-cover/loop.mp4; `slides[0].clip.to` → 4; `slides[0].swipe` → False
- **Cleared before** on premarket-2026-12-16 by changing: `slides[0].clip.src` → studio/posters/premarket-2026-12-16-cover/loop.mp4

## Sameness review — failed in 8 of the last 10 posts
- **Needs:** the freshness agent (blind: pictures only) names the elements; the engine maps names to canonical elements; nothing resting comes back
- **Last seen:** midday-2026-12-16 — no sameness.md (freshness agent: review <slug>); no elements recorded (sameness.py record)
- **Cleared before** on premarket-2026-12-11 by changing: `slides[2].copy[2]` → Gold lost about 4% of its price.; `slides[2].copy[4]` → DeepSeek's reported IPO may cut what clients pay Indian IT: our read.; `slides[3].copy[1]` → Tata Sons, the group's parent company, owes the RBI a listing plan today.; `slides[3].copy[2]` → The rule: list within 180 days of shareholder approval.
- **Cleared before** on premarket-2026-12-16 by changing: `(no spec change: assets, page or engine)`

## Text contrast — failed in 7 of the last 10 posts
- **Needs:** WCAG AA
- **Last seen:** midday-2026-12-16 — 7 “The Rupee Magazine” 2.4:1; 8 “The Rupee Magazine” 2.4:1; 8 “The Rupee Magazine” 2.4:1
- **Cleared before** on evening-2026-12-11 by changing: `slides[0].chromeColors.brand` → #8B1A1E; `slides[0].chromeColors.wm` → #1F1A1C; `slides[0].chromeInk` → dark
- **Cleared before** on premarket-2026-12-11 by changing: `slides[1].component` → data; `slides[1].copy[5]` → GIFT Nifty, the pre-open signal for Nifty, points lower.; `slides[1].layout` → centered-poster; `slides[1].medium` → photo

## Say what happened — failed in 7 of the last 10 posts
- **Needs:** headlines, sub-headlines, rehooks and closers say what happened, never what didn't (editor 2026-11-25, E-048)
- **Last seen:** midday-2026-12-16 — slide 4: 'Air freight is sending a part by plane, not '
- **Cleared before** on postmarket-2026-12-11 by changing: `slides[1].chromeInk` → dark; `slides[1].copy[1]` → That is up 0.87% from yesterday's close.; `slides[1].copy[2]` → Nifty Bank closed 64,599.55.; `slides[1].copy[3]` → That is up 1.14% from yesterday's close.
- **Cleared before** on premarket-2026-12-16 by changing: `coverTest.claim` → Trade deal signed. The chip is cooling.; `slides[0].kicker` → Pre-market; `slides[0].sub` → The trade deal is on paper — and chips sold off again overnight.; `slides[0].title` → Trade deal signed. The chip is cooling.

## Plain English — failed in 7 of the last 10 posts
- **Needs:** explainer, proof, data and receipt slides speak in full, specific sentences (studio/SCRIPT-RULEBOOK.md §10)
- **Last seen:** premarket-2026-12-16 — slide 3: % of what? 'US investors sold tech after inflation d'
- **Cleared before** on premarket-2026-12-11 by changing: `slides[1].copy[1]` → The Dow lost 3.13% of its value, to 49,148.59.; `slides[1].copy[4]` → Nifty 50 lost 0.94% of its value, to 25,719.45.; `slides[2].copy[2]` → Gold lost about 4% of its price, near $3,683.; `slides[5].copy[0]` → Cheap AI caps what India charges.
- **Cleared before** on premarket-2026-12-16 by changing: `slides[2].copy[1]` → US investors sold tech after inflation data revived rate fears at the Fed, the U; `slides[2].dek` → US investors sold tech after inflation data revived rate fears at the Fed, the U; `slides[2].fact` → S&P 500 −1.3% to 6,893.46 and the Nasdaq 100 −0.86% to 25,728.48 on 15 Dec; the ; `slides[6].dek` → The open is 9:15 am; US retail sales and the Brussels signing set what retail in

## Colour plan followed — failed in 7 of the last 10 posts
- **Needs:** build exactly the colorist's color.json slides plan; a change goes back to the colorist (approve), never straight into the slide
- **Last seen:** midday-2026-12-16 — slide 2: no palette.ground; slide 2: no palette.accent; slide 3: no palette.ground; slide 3: no palette.accent; slide 4: no palette.ground; slide 4: no palette.accent; slide 5: no palette.ground; slide 5: no palette.accent; slide 6: no pale
- **Cleared before** on premarket-2026-12-16 by changing: `slides[1].chromeInk` → dark; `slides[1].component` → data; `slides[1].layout` → data; `slides[1].look` → 2
- **Cleared before** on premarket-2026-12-16 by changing: `slides[0].palette.accent` → #B3260A; `slides[0].palette.ground` → #3546D6; `slides[1].palette.ground` → #E4F3F7; `slides[2].art` → a thermal open hand palm-up on a cold server-rack aisle, fingers relaxing as the

## Words per slide — failed in 7 of the last 10 posts
- **Needs:** ≤ 38 a slide (≤ 50 on explainer, data, proof, slide-3 signature-follow, signature-return and body slides), burnt-in copy included; headings ≤ 12
- **Last seen:** midday-2026-12-16 — 8:line 17w · words/limit per slide 1:24/38 2:0/50 3:15/50 4:39/50 5:0/50 6:0/50 7:21/38 8:31/38
- **Cleared before** on premarket-2026-12-11 by changing: `slides[1].copy[1]` → The Dow lost 3.13% of its value, to 49,148.59.; `slides[1].copy[4]` → Nifty 50 lost 0.94% of its value, to 25,719.45.; `slides[2].copy[2]` → Gold lost about 4% of its price, near $3,683.; `slides[5].copy[0]` → Cheap AI caps what India charges.
- **Cleared before** on premarket-2026-12-11 by changing: `slides[5].copy[1]` → An AI trade is money betting on chipmakers. The Nasdaq lost about 3% of its valu; `slides[6].copy[1]` → If the Tata deadline passes with no listing plan, TCS, Tata Motors and Titan may

## Carousel chrome zones — failed in 6 of the last 10 posts
- **Last seen:** evening-2026-12-16 — text in the bar/footer zone: A $1 million round t  → the carousel overlays the wordmark (top 124 px) and Swipe → (bottom 92 px): no data-t=chrome, nothing in those bands
- **Cleared before** on midday-2026-12-16-cover by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on evening-2026-12-16-cover by changing: `coverTest.language.medium` → illustration

## Type case — failed in 6 of the last 10 posts
- **Needs:** no ALL-CAPS words (acronyms/tickers ok), no letter-spacing, no uppercase (engine/CAROUSEL.md)
- **Last seen:** premarket-2026-12-16 — 1: 'PRE-MARKET'
- **Cleared before** on premarket-2026-12-11 by changing: `slides[0].chromeInk` → dark; `slides[1].chromeInk` → dark; `slides[1].copy[1]` → The Dow fell 3.13% on the day, to 49,148.59.; `slides[1].copy[2]` → The S&P 500 fell 2.91% on the day, to 7,046.57.
- **Cleared before** on premarket-2026-12-16 by changing: `coverTest.claim` → Trade deal signed. The chip is cooling.; `slides[0].kicker` → Pre-market; `slides[0].sub` → The trade deal is on paper — and chips sold off again overnight.; `slides[0].title` → Trade deal signed. The chip is cooling.

## Spacing — failed in 6 of the last 10 posts
- **Needs:** no text blocks overlap; each role pair keeps its minimum (kicker→heading 28, heading→figure 32, figure→caption 12, caption→body 24, list items 16 …) and the same gap on every slide (engine/spacing.py, the spacer agent)
- **Last seen:** premarket-2026-12-16 — slide 1: tag→hero gap 0 px < 28 — “A tariff pact is on pape” → “Trade deal signed.”; slide 2: tag→body gap 18 px < 24 — “The set-up” → “The set-up in numbers: a”; slide 2: body→tag gap 16 px < 32 — “The set-up in numbers: a” → “The Nifty 50
- **Cleared before** on premarket-2026-12-11 by changing: `slides[0].swipe` → False; `slides[1].copy[1]` → The Dow lost 3.13% of its value on the day, to 49,148.59.; `slides[1].copy[2]` → The S&P 500 lost 2.91% of its value, to 7,046.57.; `slides[1].copy[3]` → The Nasdaq lost 3.03% of its value, to 23,334.34.
- **Cleared before** on premarket-2026-12-16 by changing: `(no spec change: assets, page or engine)`

## Follow accent — failed in 6 of the last 10 posts
- **Needs:** "Follow The Rupee Magazine" on slide 3 is a subtle footer (tag size ≤ 48 px, bottom quarter) in the post's contrasting accent, ≥ 3:1 — a nudge, not a CTA (editor 2026-11-27)
- **Last seen:** midday-2026-12-16 — slide 3: "Follow The Rupee Magazine" not found on the render
- **Cleared before** on evening-2026-12-11 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on premarket-2026-12-16 by changing: `slides[1].frame` → 0; `slides[1].image`; `slides[1].src` → studio/carousels/premarket-2026-12-16/build/slide-2.png; `slides[1].type` → clip

## Follow on slide 3 — failed in 6 of the last 10 posts
- **Needs:** slide 3 = `signature-follow`: its story text over a second signature art, "Follow The Rupee Magazine" + the post's own follow line (from 2026-11-30, no echo of the last 15 posts), `textOn`, `art`; no arrow from 2026-11-28 (studio/follow/README.md)
- **Last seen:** premarket-2026-12-16 — no "Follow The Rupee Magazine" on slide 3
- **Cleared before** on evening-2026-12-11 by changing: `slides[0].chromeColors.brand` → #FFFDF6; `slides[0].chromeColors.wm` → #FFFDF6; `slides[0].chromeInk` → light; `slides[0].palette.ground` → #FDF0B8
- **Cleared before** on premarket-2026-12-16 by changing: `slides[2].copy[0]` → Overnight, the AI trade let go — again.; `slides[2].copy[1]` → US investors sold technology after inflation data revived rate fears at the Fed,; `slides[2].copy[2]` → Follow The Rupee Magazine — one page each morning, before the open.; `slides[2].textOn` → plate

## Type ladder — failed in 5 of the last 10 posts
- **Needs:** only tag 28 / body 44 / heading 96 px + ONE hero size ≥ 118 per slide, measured inside the video slides too (engine/CAROUSEL.md)
- **Last seen:** midday-2026-12-16 — slide 1: 32px 'Rico Auto posted a ₹26.3'
- **Cleared before** on evening-2026-12-11 by changing: `slides[0].chromeColors.brand` → #FFFDF6; `slides[0].chromeColors.wm` → #FFFDF6; `slides[0].chromeInk` → light; `slides[0].palette.ground` → #FDF0B8
- **Cleared before** on premarket-2026-12-16 by changing: `coverTest.claim` → Trade deal signed. The chip is cooling.; `slides[0].kicker` → Pre-market; `slides[0].sub` → The trade deal is on paper — and chips sold off again overnight.; `slides[0].title` → Trade deal signed. The chip is cooling.

## Same artist — failed in 5 of the last 10 posts
- **Needs:** a cover on the editor's artwork makes the post ONE artist's series: every slide 2…n−1 `medium: editor-art` in that art's material, light and finish (data made from the material, never a flat chart/riso/CG slide beside it); judged by eye in the review against the art (COVER-PLAYBOOK §7g, editor 2026-12-01)
- **Last seen:** premarket-2026-12-16 — slide(s) 2:thermal, 3:thermal, 4:thermal, 5:thermal, 6:thermal, 7:thermal leave the cover art's medium (photo)
- **Cleared before** on premarket-2026-12-11 by changing: `slides[1].component` → data; `slides[1].copy[5]` → GIFT Nifty, the pre-open signal for Nifty, points lower.; `slides[1].layout` → centered-poster; `slides[1].medium` → photo
- **Cleared before** on premarket-2026-12-16 by changing: `slides[1].image` → studio/carousels/premarket-2026-12-16/build/slide-2.png; `slides[1].kicker` → The set-up; `slides[1].leaderFace` → none; `slides[1].medium` → photo

## Cover typography — failed in 5 of the last 10 posts
- **Last seen:** evening-2026-12-16 — headline occupies over 32% of the cover height; tighten the copy or type block
- **Cleared before** on premarket-2026-12-16-cover by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on evening-2026-12-16-cover by changing: `(no spec change: assets, page or engine)`

## Audit read every slide — failed in 5 of the last 10 posts
- **Needs:** a gate that reads nothing fails instead of passing (E-060)
- **Last seen:** midday-2026-12-16 — slide 3: copy[] but no text measured on its page; slide 4: copy[] but no text measured on its page
- **Cleared before** on premarket-2026-12-11 by changing: `slides[1].component` → data; `slides[1].copy[5]` → GIFT Nifty, the pre-open signal for Nifty, points lower.; `slides[1].layout` → centered-poster; `slides[1].medium` → photo
- **Cleared before** on premarket-2026-12-16 by changing: `slides[1].frame` → 0; `slides[1].image`; `slides[1].src` → studio/carousels/premarket-2026-12-16/build/slide-2.png; `slides[1].type` → clip

## Follow slide — failed in 4 of the last 10 posts
- **Needs:** the last slide is a solo `end` slide: from 2026-11-30 its own head + sub tied to THIS story, no echo of the last 15 posts' follow lines or the library (engine/follow.py check; lines.json is inspiration only), "Follow The Rupee Magazine", no figures, ≤ 24 words (studio/follow/README.md)
- **Last seen:** midday-2026-12-16 — slide 3's follow line repeats the last slide's sub — two different calls; figures on the follow slide (it is solo: the numbers stay in the story slides); 31 words (≤ 24: one line + the follow)
- **Cleared before** on premarket-2026-12-16 by changing: `slides[2].dek` → US investors sold technology after inflation data revived rate fears at the Fed,; `slides[3].palette.ground` → #E4F3F7; `slides[5].palette.ground` → #E4F3F7; `slides[6].bullets[0]` → The open: the Nifty last closed at 25,900.60; GIFT Nifty sat near 25,885 at 6:35
- **Cleared before** on premarket-2026-12-16 by changing: `slides[2].copy[2]` → Follow The Rupee Magazine — the tariff list and the chip unwind, priced every mo; `slides[7].followStrict`

## Follow visible — failed in 4 of the last 10 posts
- **Needs:** "Follow The Rupee Magazine" ("Rupee Mechanics" on posts before 2026-11-30) readable on the rendered follow slides (OCR), not only in carousel.json
- **Last seen:** midday-2026-12-16 — slide 3: "Follow The Rupee Magazine" not visible on the render
- **Cleared before** on evening-2026-12-11 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on premarket-2026-12-16 by changing: `slides[1].frame` → 0; `slides[1].image`; `slides[1].src` → studio/carousels/premarket-2026-12-16/build/slide-2.png; `slides[1].type` → clip

## Figures cited — failed in 4 of the last 10 posts
- **Last seen:** evening-2026-12-16 — no source: $550, $1  → data-cite on the element, or a facts[] entry {text, cite} (two sources, as in notes.md)
- **Cleared before** on midday-2026-12-16-cover by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on evening-2026-12-16-cover by changing: `coverTest.artMedium` → illustration; `coverTest.base` → assets/a-art.png; `coverTest.language.fresh` → recast as a toll gate: striped boom shuts across the road, red meter-sun behind,; `coverTest.language.kept` → the editor's paper-print texture, cobalt/butter/cream palette and hand-cut shape

## No earth / noir — failed in 3 of the last 10 posts
- **Needs:** no earth ground (warm black, espresso, brown, umber, tan, stone) and no noir ground (black, graphite, charcoal) on any slide — editor 2026-12-01: 'remove Earthy Noir bullshit from everywhere'
- **Last seen:** premarket-2026-12-16 — earth grounds (warm black/espresso/brown/umber/tan/stone) on slides [4, 6, 8]
- **Cleared before** on premarket-2026-12-16 by changing: `slides[1].image` → studio/carousels/premarket-2026-12-16/build/slide-2.png; `slides[1].kicker` → The set-up; `slides[1].leaderFace` → none; `slides[1].medium` → photo
- **Cleared before** on premarket-2026-12-16 by changing: `slides[2].dek` → US investors sold technology after inflation data revived rate fears at the Fed,; `slides[3].palette.ground` → #E4F3F7; `slides[5].palette.ground` → #E4F3F7; `slides[6].bullets[0]` → The open: the Nifty last closed at 25,900.60; GIFT Nifty sat near 25,885 at 6:35

## Grid crop — failed in 3 of the last 10 posts
- **Last seen:** evening-2026-12-16 — 'India's $550 toll ' 56–1036  → the profile grid crops 34 px a side: keep cover text ≥ 54 px (aim 72) from the left/right edges
- **Cleared before** on midday-2026-12-16-cover by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on evening-2026-12-16-cover by changing: `(no spec change: assets, page or engine)`

## Edition copy — failed in 3 of the last 10 posts
- **Needs:** studio/SLIDE-GRAMMAR.md
- **Last seen:** midday-2026-12-16 — slide 3: numbers outside fact ['3']
- **Cleared before** on premarket-2026-12-16 by changing: `slides[6].dek` → The open is 9:15 am. US retail sales and the Brussels signing set what Indian in
- **Cleared before** on premarket-2026-12-16 by changing: `slides[1].dek` → On 15 Dec Nifty closed 25,900.60, Sensex 84,459.91 — flat. Indian investors: GIF

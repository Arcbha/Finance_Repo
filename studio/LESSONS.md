# Lessons from failed audits — read before you build

Written by `engine/audit_learn.py review` after every audit (editor 2026-12-08). Each lesson is a check that failed in
≥ 3 of the last 10 posts. Before the first render, check your post against each one, and when it fails
try the fix that cleared it before. A lesson retires by itself after it stops failing. Generated: never hand-edit;
the editor's rules stay in PLAYBOOK / AGENTS.md.

## Header contrast (pixels) — failed in 5 of the last 10 posts
- **Needs:** every colour in the wordmark / count / footer ≥ 3:1 against the pixels behind it (10th percentile)
- **Last seen:** premarket-2026-12-10 — 1 “Swipe →” rgb(27, 22, 64) 1.3:1
- **Cleared before** on evening-2026-12-09 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on premarket-2026-12-10 by changing: `slides[0].chromeColors.swipe` → #F3E3E0; `slides[0].clip.src` → studio/posters/premarket-2026-12-10-cover/loop.mp4

## Script rulebook — failed in 5 of the last 10 posts
- **Needs:** studio/SCRIPT-RULEBOOK.md structure
- **Last seen:** premarket-2026-12-10 — rulebook: the `REHOOK 1` sentence isn't in the narration word for word: “The other deadline in this market is oil.”; rulebook: the `REHOOK 2` sentence isn't in the narration word for word: “Two floors price the open.”
- **Cleared before** on premarket-2026-12-10 by changing: `structure.BODY 1[0]` → 3; `structure.BODY 2[0]` → 5; `structure.BODY 3[0]` → 7; `structure.CLOSING` → 7
- **Cleared before** on premarket-2026-12-10 by changing: `slides[1].copy[0]` → Nifty closed 36.65 points under 26,000.; `slides[1].copy[1]` → Sensex closed at 84,512.45. Wall Street was flat, with the S&P 500 at 7,258.07. ; `slides[1].copy[2]`; `slides[1].heading` → Nifty closed 36.65 points under 26,000.

## Cover moves — failed in 5 of the last 10 posts
- **Needs:** slide 1 is the cover loop (`poster.py loop`, clip on slide 1) and ≥ 6% of the frame moves at the peak, ≥ 2.5% on average
- **Last seen:** premarket-2026-12-10 — slide 1 is a still
- **Cleared before** on evening-2026-12-09 by changing: `slides[0].clip.from` → 0; `slides[0].clip.src` → studio/posters/evening-2026-12-09-cover/loop.mp4; `slides[0].clip.to` → 4
- **Cleared before** on premarket-2026-12-10 by changing: `slides[0].chromeColors.swipe` → #F3E3E0; `slides[0].clip.src` → studio/posters/premarket-2026-12-10-cover/loop.mp4

## Spacing — failed in 5 of the last 10 posts
- **Needs:** no text blocks overlap; each role pair keeps its minimum (kicker→heading 28, heading→figure 32, figure→caption 12, caption→body 24, list items 16 …) and the same gap on every slide (engine/spacing.py, the spacer agent)
- **Last seen:** premarket-2026-12-10 — slide 5: lines overlap (-26 px) “Indian Oil Corporation, ” / “Oil and Natural Gas Corp”; slide 8: blocks overlap (-49 px) — “The hike is priced in. T” / “Follow The Rupee Magazin”
- **Cleared before** on premarket-2026-12-10 by changing: `slides[1].copy[0]` → Nifty closed 36.65 points under 26,000.; `slides[1].copy[1]` → Sensex closed at 84,512.45. Wall Street was flat, with the S&P 500 at 7,258.07. ; `slides[1].copy[2]`; `slides[1].heading` → Nifty closed 36.65 points under 26,000.
- **Cleared before** on premarket-2026-12-10 by changing: `slides[7].copy[1]` → The hike is already in the price.; `slides[7].copy[2]` → Follow The Rupee Magazine for tonight's 7 pm inflation read.; `slides[7].cta` → Follow The Rupee Magazine for tonight's 7 pm inflation read.; `slides[7].heading` → The hike is already in the price.

## Sameness review — failed in 5 of the last 10 posts
- **Needs:** the freshness agent (blind: pictures only) names the elements; the engine maps names to canonical elements; nothing resting comes back
- **Last seen:** premarket-2026-12-10 — review is older than the latest render — review again
- **Cleared before** on premarket-2026-12-10 by changing: `slides[2].copy[2]` → Two more quarter-point Fed rises, half a percentage point in all, are pencilled ; `slides[2].label` → Two more quarter-point Fed rises, half a percentage point in all, are pencilled 
- **Cleared before** on premarket-2026-12-10 by changing: `(no spec change: assets, page or engine)`

## Picture resolution — failed in 4 of the last 10 posts
- **Last seen:** premarket-2026-12-10 — option-a.png 1280×1600 shown 1080×1350 (×1.69)  → a small picture is never shown soft: find the high-res original or upscale (python3 engine/upscale.py <file> --min-short <px>) to ≥ its shown size × scale — COVER-PLAYBOOK §7f; data-lowres-o
- **Cleared before** on postmarket-2026-12-09-cover by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on premarket-2026-12-10-cover by changing: `seedreamAsset` → studio/posters/premarket-2026-12-10-cover/assets/seedream/option-a-x1.71875.png

## Text contrast — failed in 4 of the last 10 posts
- **Needs:** WCAG AA
- **Last seen:** premarket-2026-12-10 — 1 “Swipe →” 1.1:1
- **Cleared before** on premarket-2026-12-10 by changing: `slides[0].chromeInk` → dark; `slides[2].chromeInk` → dark; `slides[2].copy[0]` → Here is the bill for the tone.; `slides[2].copy[2]` → The Fed has pencilled in two more quarter-point rises for 2027.
- **Cleared before** on premarket-2026-12-10 by changing: `slides[0].chromeColors.swipeBg` → #17463B

## Plain English — failed in 4 of the last 10 posts
- **Needs:** explainer, proof, data and receipt slides speak in full, specific sentences (studio/SCRIPT-RULEBOOK.md §10)
- **Last seen:** premarket-2026-12-10 — slide 2: not a full sentence: 'Nifty 50 · 9 December close'; not a full sentence: 'Nifty closed 36.65 points under 26,000'; % of what? 'Sensex 84,512.45. Wall Street flat: S&P ' | slide 4: not a full sentence: 'Tata Sons answers the RBI on 
- **Cleared before** on premarket-2026-12-10 by changing: `slides[1].layout` → stack-top-left; `slides[2].copy[3]` → The Fed's rate band is now 4.00-4.25 per cent. The US 10-year yield closed at 4.; `slides[2].note` → The Fed's rate band is now 4.00-4.25 per cent. The US 10-year yield closed at 4.
- **Cleared before** on premarket-2026-12-10 by changing: `slides[1].copy[0]` → Nifty closed 36.65 points under 26,000.; `slides[1].copy[1]` → Sensex closed at 84,512.45. Wall Street was flat, with the S&P 500 at 7,258.07. ; `slides[1].copy[2]`; `slides[1].heading` → Nifty closed 36.65 points under 26,000.

## Say what happened — failed in 4 of the last 10 posts
- **Needs:** headlines, sub-headlines, rehooks and closers say what happened, never what didn't (editor 2026-11-25, E-048)
- **Last seen:** premarket-2026-12-10 — slide 8: 'The hike is priced in. Tonight's number is n'; slide 8: 'The hike is priced in. Tonight's number is n'
- **Cleared before** on premarket-2026-12-10 by changing: `slides[2].copy[2]` → Two more quarter-point Fed rises are pencilled in for 2027.; `slides[2].copy[3]` → Follow The Rupee Magazine; `slides[2].copy[4]`; `slides[2].label` → Two more quarter-point Fed rises are pencilled in for 2027.
- **Cleared before** on premarket-2026-12-10 by changing: `slides[7].copy[1]` → The hike is already in the price.; `slides[7].copy[2]` → Follow The Rupee Magazine for tonight's 7 pm inflation read.; `slides[7].cta` → Follow The Rupee Magazine for tonight's 7 pm inflation read.; `slides[7].heading` → The hike is already in the price.

## Type case — failed in 4 of the last 10 posts
- **Needs:** no ALL-CAPS words (acronyms/tickers ok), no letter-spacing, no uppercase (engine/CAROUSEL.md)
- **Last seen:** premarket-2026-12-10 — 6: '3% of the company; Coal India a letter o'; 7: '7.30 am the Mphasis order book closes; 9'; 7: '7.30 am the Mphasis order book closes; 9'
- **Cleared before** on evening-2026-12-09 by changing: `acronyms[2]` → JSW; `slides[0].chromeColors.brand` → #A8362A; `slides[0].chromeColors.swipe` → #1F2418; `slides[0].chromeColors.wm` → #1F2418
- **Cleared before** on premarket-2026-12-10 by changing: `acronyms[0]` → JSW; `acronyms[1]` → SAIL; `slides[4].art` → An engraved copperplate plate seen straight down onto the Strait of Hormuz: two ; `slides[4].copy[0]` → Strait of Hormuz

## Loop clip matches plate — failed in 4 of the last 10 posts
- **Last seen:** premarket-2026-12-10 — Δ 12.5
- **Cleared before** on premarket-2026-12-10-cover by changing: `motion.review` → pass: the six strip frames run the same thing — the jade ribbons on the right cl

## Cover motion honest — failed in 4 of the last 10 posts
- **Needs:** `poster.py loop` passed with a named physical action (poster.json motion.action), no cut-out window and no band of the picture sliding as one piece — Seedance first, code only for separate cut-outs (E-090, SHAPES §5)
- **Last seen:** premarket-2026-12-10 — seedance · action: The jade ribbons on the right of the marble rotunda climb steadily upward, sliding past the level oxblood ribbon, then settle back to the same height, two even cycles. The picture keeps its exact brightness and exposure —
- **Cleared before** on postmarket-2026-12-09 by changing: `slides[0].clip.from`; `slides[0].clip.src`; `slides[0].clip.to`
- **Cleared before** on premarket-2026-12-10 by changing: `slides[1].copy[0]` → Nifty closed 36.65 points under 26,000.; `slides[1].copy[1]` → Sensex closed at 84,512.45. Wall Street was flat, with the S&P 500 at 7,258.07. ; `slides[1].copy[2]`; `slides[1].heading` → Nifty closed 36.65 points under 26,000.

## Words per slide — failed in 3 of the last 10 posts
- **Needs:** ≤ 38 a slide (≤ 50 on explainer, data, proof, slide-3 signature-follow, signature-return and body slides), burnt-in copy included; headings ≤ 12
- **Last seen:** premarket-2026-12-10 — 3:label 16w · words/limit per slide 1:16/38 2:35/50 3:29/50 4:40/50 5:36/38 6:48/50 7:37/50 8:0/38
- **Cleared before** on premarket-2026-12-10 by changing: `slides[5].right.note` → The government sells 3% in an offer for sale, an exchange stake sale, at a ₹148 
- **Cleared before** on premarket-2026-12-10 by changing: `slides[2].copy[0]` → Half a point more, pencilled in by the Fed.; `slides[2].copy[2]` → Two more quarter-point Fed rises are pencilled in for 2027.; `slides[2].kicker` → Half a point more, pencilled in by the Fed.; `slides[2].label` → Two more quarter-point Fed rises are pencilled in for 2027.

## Type ladder — failed in 3 of the last 10 posts
- **Needs:** only tag 28 / body 44 / heading 96 px + ONE hero size ≥ 118 per slide, measured inside the video slides too (engine/CAROUSEL.md)
- **Last seen:** premarket-2026-12-10 — slide 2: 76px 'Nifty closes 36.65 point', 56px '25,963.35', 56px '84,512.45'; slide 4: 92px 'Tata Sons must tell the '; slide 6: 76px 'Two floors price the ope', 104px '₹2,390', 34px 'Blackstone sells up to 1', 104px '₹148'; slide 7: 76px '
- **Cleared before** on midday-2026-12-09 by changing: `artShelf.bookmark` → 20261128-191440-shots-46; `caption` → Swiggy Limited touched a record intraday low of ₹169 on 9 Dec, then bounced up t; `coverTest.claim` → Swiggy Limited hit a record low, then rallied 10%; `coverTest.world.headline` → Swiggy Limited hit a record low, then rallied 10%
- **Cleared before** on premarket-2026-12-10 by changing: `slides[1].art` → Four jade lacquer columns on a marble plinth, heights to scale for the Asia gain; `slides[1].chromeInk` → dark; `slides[1].copy[0]` → Nifty 50 · 9 December close; `slides[1].copy[1]` → Nifty closed 36.65 points under 26,000

## Follow slide — failed in 3 of the last 10 posts
- **Needs:** the last slide is a solo `end` slide: from 2026-11-30 its own head + sub tied to THIS story, no echo of the last 15 posts' follow lines or the library (engine/follow.py check; lines.json is inspiration only), "Follow The Rupee Magazine", no figures, ≤ 24 words (studio/follow/README.md)
- **Last seen:** premarket-2026-12-10 — 27 words (≤ 24: one line + the follow)
- **Cleared before** on postmarket-2026-12-09 by changing: `slides[4].copy[4]` → upper circuit: max daily rise; `slides[5].copy[3]` → Quick Heal share up *^about 15%* after Microsoft warning.; `slides[5].copy[4]` → Ola Electric share up *^8.2%* on Mukul Agrawal's 1%+ stake.; `slides[5].copy[6]` → Sky Gold share down *_2.3%_* on ₹1,701 Cr sale.
- **Cleared before** on premarket-2026-12-10 by changing: `slides[7].copy[1]` → The hike is already in the price.; `slides[7].copy[2]` → Follow The Rupee Magazine for tonight's 7 pm inflation read.; `slides[7].cta` → Follow The Rupee Magazine for tonight's 7 pm inflation read.; `slides[7].heading` → The hike is already in the price.

## No earth / noir — failed in 3 of the last 10 posts
- **Needs:** no earth ground (warm black, espresso, brown, umber, tan, stone) and no noir ground (black, graphite, charcoal) on any slide — editor 2026-12-01: 'remove Earthy Noir bullshit from everywhere'
- **Last seen:** evening-2026-12-09 — earth grounds (warm black/espresso/brown/umber/tan/stone) on slides [3]
- **Cleared before** on midday-2026-12-09 by changing: `slides[0].chromeInk` → dark; `slides[0].kicker` → NSE: SWIGGY Limited; `slides[1].chromeInk` → dark; `slides[2].chromeInk` → dark
- **Cleared before** on evening-2026-12-09 by changing: `acronyms[2]` → JSW; `slides[0].chromeColors.brand` → #A8362A; `slides[0].chromeColors.swipe` → #1F2418; `slides[0].chromeColors.wm` → #1F2418

## Cover typography — failed in 3 of the last 10 posts
- **Last seen:** evening-2026-12-09 — headline occupies over 32% of the cover height; tighten the copy or type block
- **Cleared before** on evening-2026-12-09-cover by changing: `concepts[0].from` → story; `concepts[0].id` → a; `concepts[0].idea` → The quay is built to exactly the halfway mark in open water: finished cream ston; `concepts[0].title` → Half a quay
- **Cleared before** on evening-2026-12-09-cover by changing: `(no spec change: assets, page or engine)`

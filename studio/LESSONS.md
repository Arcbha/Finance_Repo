# Lessons from failed audits — read before you build

Written by `engine/audit_learn.py review` after every audit (editor 2026-12-08). Each lesson is a check that failed in
≥ 3 of the last 10 posts. Before the first render, check your post against each one, and when it fails
try the fix that cleared it before. A lesson retires by itself after it stops failing. Generated: never hand-edit;
the editor's rules stay in PLAYBOOK / AGENTS.md.

## Header contrast (pixels) — failed in 5 of the last 10 posts
- **Needs:** every colour in the wordmark / count / footer ≥ 3:1 against the pixels behind it (10th percentile)
- **Last seen:** premarket-2026-12-10 — 1 “Swipe →” rgb(27, 22, 64) 1.3:1
- **Cleared before** on evening-2026-12-09 by changing: `slides[3].copy[3]` → Now the number that makes ₹887 crore small.; `slides[4].chromeColors.brand` → #FF8A70; `slides[4].chromeColors.swipe` → #F6EEDC; `slides[4].chromeColors.wm` → #F6EEDC
- **Cleared before** on evening-2026-12-09 by changing: `(no spec change: assets, page or engine)`

## Script rulebook — failed in 5 of the last 10 posts
- **Needs:** studio/SCRIPT-RULEBOOK.md structure
- **Last seen:** premarket-2026-12-10 — carousel.json has no `structure` map {component: slide}
- **Cleared before** on evening-2026-12-09 by changing: `slides[3].copy[3]` → Now the number that makes ₹887 crore small.; `slides[4].chromeColors.brand` → #FF8A70; `slides[4].chromeColors.swipe` → #F6EEDC; `slides[4].chromeColors.wm` → #F6EEDC
- **Cleared before** on premarket-2026-12-10 by changing: `structure.BODY 1[0]` → 3; `structure.BODY 2[0]` → 5; `structure.BODY 3[0]` → 7; `structure.CLOSING` → 7

## Cover moves — failed in 5 of the last 10 posts
- **Needs:** slide 1 is the cover loop (`poster.py loop`, clip on slide 1) and ≥ 6% of the frame moves at the peak, ≥ 2.5% on average
- **Last seen:** premarket-2026-12-10 — slide 1 is a still
- **Cleared before** on postmarket-2026-12-09 by changing: `slides[0].clip.frame`; `slides[0].clip.from` → 0; `slides[0].clip.to` → 4
- **Cleared before** on evening-2026-12-09 by changing: `slides[0].clip.from` → 0; `slides[0].clip.src` → studio/posters/evening-2026-12-09-cover/loop.mp4; `slides[0].clip.to` → 4

## Spacing — failed in 5 of the last 10 posts
- **Needs:** no text blocks overlap; each role pair keeps its minimum (kicker→heading 28, heading→figure 32, figure→caption 12, caption→body 24, list items 16 …) and the same gap on every slide (engine/spacing.py, the spacer agent)
- **Last seen:** premarket-2026-12-10 — slide 1: lines overlap (-6 px) “Asia bought” / “anyway.”
- **Cleared before** on evening-2026-12-09 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on premarket-2026-12-10 by changing: `(no spec change: assets, page or engine)`

## Sameness review — failed in 5 of the last 10 posts
- **Needs:** the freshness agent (blind: pictures only) names the elements; the engine maps names to canonical elements; nothing resting comes back
- **Last seen:** premarket-2026-12-10 — review is older than the latest render — review again
- **Cleared before** on evening-2026-12-09 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on premarket-2026-12-10 by changing: `slides[3].note` → Two people familiar report that plan, so it is not a done deal. Tata Sons is unl; `slides[5].cite` → F13, F14; `slides[5].left.note` → Blackstone sells up to 1.74 crore Mphasis shares in a block deal, about ₹4,159 c; `slides[5].left.tone`

## Cover motion honest — failed in 4 of the last 10 posts
- **Needs:** `poster.py loop` passed with a named physical action (poster.json motion.action), no cut-out window and no band of the picture sliding as one piece — Seedance first, code only for separate cut-outs (E-090, SHAPES §5)
- **Last seen:** evening-2026-12-09 — seedance · action: Static tripod shot of this exact painting, identical framing and identical colours in every frame. The only motion: the water surface gently swells with soft ripples and shimmering reflections, and the crane's hanging loa
- **Cleared before** on midday-2026-12-09 by changing: `slides[0].clip.src`
- **Cleared before** on postmarket-2026-12-09 by changing: `slides[0].clip.from`; `slides[0].clip.src`; `slides[0].clip.to`

## Picture resolution — failed in 4 of the last 10 posts
- **Last seen:** premarket-2026-12-10 — option-a.png 1280×1600 shown 1080×1350 (×1.69)  → a small picture is never shown soft: find the high-res original or upscale (python3 engine/upscale.py <file> --min-short <px>) to ≥ its shown size × scale — COVER-PLAYBOOK §7f; data-lowres-o
- **Cleared before** on postmarket-2026-12-09-cover by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on premarket-2026-12-10-cover by changing: `seedreamAsset` → studio/posters/premarket-2026-12-10-cover/assets/seedream/option-a-x1.71875.png

## Text contrast — failed in 4 of the last 10 posts
- **Needs:** WCAG AA
- **Last seen:** premarket-2026-12-10 — 1 “The Rupee Magazine” 2.3:1; 1 “Swipe →” 2.3:1; 3 “The Rupee Magazine” 2.3:1; 5 “The Rupee Magazine” 2.3:1
- **Cleared before** on evening-2026-12-09 by changing: `slides[3].copy[3]` → Now the number that makes ₹887 crore small.; `slides[4].chromeColors.brand` → #FF8A70; `slides[4].chromeColors.swipe` → #F6EEDC; `slides[4].chromeColors.wm` → #F6EEDC
- **Cleared before** on premarket-2026-12-10 by changing: `slides[0].chromeInk` → dark; `slides[2].chromeInk` → dark; `slides[2].copy[0]` → Here is the bill for the tone.; `slides[2].copy[2]` → The Fed has pencilled in two more quarter-point rises for 2027.

## Plain English — failed in 4 of the last 10 posts
- **Needs:** explainer, proof, data and receipt slides speak in full, specific sentences (studio/SCRIPT-RULEBOOK.md §10)
- **Last seen:** premarket-2026-12-10 — slide 3: % of what? 'The new rate band is 4.00-4.25%. The US '
- **Cleared before** on postmarket-2026-12-09 by changing: `acronyms[15]` → NIIT; `acronyms[16]` → NIITMTS; `slides[2].copy[3]` → Nifty IT and PSU Bank share prices rose 1.41% and 1.36%; Realty and FMCG fell 1.; `slides[5].copy[2]` → Eternal share up *^6.05%*, top Nifty gainer.
- **Cleared before** on premarket-2026-12-10 by changing: `slides[1].layout` → stack-top-left; `slides[2].copy[3]` → The Fed's rate band is now 4.00-4.25 per cent. The US 10-year yield closed at 4.; `slides[2].note` → The Fed's rate band is now 4.00-4.25 per cent. The US 10-year yield closed at 4.

## Type case — failed in 4 of the last 10 posts
- **Needs:** no ALL-CAPS words (acronyms/tickers ok), no letter-spacing, no uppercase (engine/CAROUSEL.md)
- **Last seen:** premarket-2026-12-10 — 6: '3% of the company; Coal India a letter o'; 7: '7.30 am the Mphasis order book closes; 9'; 7: '7.30 am the Mphasis order book closes; 9'
- **Cleared before** on evening-2026-12-09 by changing: `acronyms[2]` → JSW; `slides[0].chromeColors.brand` → #A8362A; `slides[0].chromeColors.swipe` → #1F2418; `slides[0].chromeColors.wm` → #1F2418
- **Cleared before** on premarket-2026-12-10 by changing: `acronyms[0]` → JSW; `acronyms[1]` → SAIL; `slides[4].art` → An engraved copperplate plate seen straight down onto the Strait of Hormuz: two ; `slides[4].copy[0]` → Strait of Hormuz

## Words per slide — failed in 3 of the last 10 posts
- **Needs:** ≤ 38 a slide (≤ 50 on explainer, data, proof, slide-3 signature-follow, signature-return and body slides), burnt-in copy included; headings ≤ 12
- **Last seen:** premarket-2026-12-10 — 6:52>50 · words/limit per slide 1:16/38 2:44/50 3:50/50 4:40/50 5:37/38 6:52/50 7:41/50 8:17/38
- **Cleared before** on postmarket-2026-12-09 by changing: `slides[4].copy[4]` → upper circuit: max daily rise; `slides[5].copy[3]` → Quick Heal share up *^about 15%* after Microsoft warning.; `slides[5].copy[4]` → Ola Electric share up *^8.2%* on Mukul Agrawal's 1%+ stake.; `slides[5].copy[6]` → Sky Gold share down *_2.3%_* on ₹1,701 Cr sale.
- **Cleared before** on premarket-2026-12-10 by changing: `slides[5].right.note` → The government sells 3% in an offer for sale, an exchange stake sale, at a ₹148 

## Type ladder — failed in 3 of the last 10 posts
- **Needs:** only tag 28 / body 44 / heading 96 px + ONE hero size ≥ 118 per slide, measured inside the video slides too (engine/CAROUSEL.md)
- **Last seen:** premarket-2026-12-10 — slide 2: 76px 'Nifty closes 36.65 point', 56px '25,963.35', 56px '84,512.45'; slide 4: 92px 'Tata Sons must tell the '; slide 6: 76px 'Two floors price the ope', 104px '₹2,390', 34px 'Blackstone sells up to 1', 104px '₹148'; slide 7: 76px '
- **Cleared before** on premarket-2026-12-09 by changing: `slides[0].chromeColors.swipe` → #10201E; `slides[1].chromeColors.brand` → #10201E; `slides[1].chromeColors.swipe` → #10201E; `slides[1].copy[0]` → Tuesday’s flows set up the open.
- **Cleared before** on midday-2026-12-09 by changing: `artShelf.bookmark` → 20261128-191440-shots-46; `caption` → Swiggy Limited touched a record intraday low of ₹169 on 9 Dec, then bounced up t; `coverTest.claim` → Swiggy Limited hit a record low, then rallied 10%; `coverTest.world.headline` → Swiggy Limited hit a record low, then rallied 10%

## No earth / noir — failed in 3 of the last 10 posts
- **Needs:** no earth ground (warm black, espresso, brown, umber, tan, stone) and no noir ground (black, graphite, charcoal) on any slide — editor 2026-12-01: 'remove Earthy Noir bullshit from everywhere'
- **Last seen:** evening-2026-12-09 — earth grounds (warm black/espresso/brown/umber/tan/stone) on slides [3]
- **Cleared before** on midday-2026-12-09 by changing: `slides[0].chromeInk` → dark; `slides[0].kicker` → NSE: SWIGGY Limited; `slides[1].chromeInk` → dark; `slides[2].chromeInk` → dark
- **Cleared before** on evening-2026-12-09 by changing: `acronyms[2]` → JSW; `slides[0].chromeColors.brand` → #A8362A; `slides[0].chromeColors.swipe` → #1F2418; `slides[0].chromeColors.wm` → #1F2418

## Cover typography — failed in 3 of the last 10 posts
- **Last seen:** evening-2026-12-09 — headline occupies over 32% of the cover height; tighten the copy or type block
- **Cleared before** on evening-2026-12-09-cover by changing: `concepts[0].from` → story; `concepts[0].id` → a; `concepts[0].idea` → The quay is built to exactly the halfway mark in open water: finished cream ston; `concepts[0].title` → Half a quay
- **Cleared before** on evening-2026-12-09-cover by changing: `(no spec change: assets, page or engine)`

## Say what happened — failed in 3 of the last 10 posts
- **Needs:** headlines, sub-headlines, rehooks and closers say what happened, never what didn't (editor 2026-11-25, E-048)
- **Last seen:** evening-2026-12-09 — slide 6: 'Our arithmetic, not a forecast.'; slide 7: 'The money is not the plan.'
- **Cleared before** on postmarket-2026-12-09 by changing: `fourS` → 4S: subject ✓ · stakes ✓ · simple ✓ · superclear ✓; `slides[0].component` → HOOK; `slides[0].medium` → editor-art; `slides[0].motif` → scale
- **Cleared before** on evening-2026-12-09 by changing: `slides[1].copy[0]` → Cabinet cleared ₹8,872.85 crore for Sagarmala 2.0 on 9 December 2026.; `slides[1].palette.accent` → #A8362A; `slides[2].heading` → Centre pays up to half, only to a winner.; `slides[3].copy[1]` → Both sit outside. Container Corporation of India (CONCOR) hauls boxes inland.

## Loop clip matches plate — failed in 3 of the last 10 posts
- **Last seen:** evening-2026-12-09 — Δ 15.1

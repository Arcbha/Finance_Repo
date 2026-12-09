# Lessons from failed audits — read before you build

Written by `engine/audit_learn.py review` after every audit (editor 2026-12-08). Each lesson is a check that failed in
≥ 3 of the last 10 posts. Before the first render, check your post against each one, and when it fails
try the fix that cleared it before. A lesson retires by itself after it stops failing. Generated: never hand-edit;
the editor's rules stay in PLAYBOOK / AGENTS.md.

## Cover motion honest — failed in 4 of the last 10 posts
- **Needs:** `poster.py loop` passed with a named physical action (poster.json motion.action), no cut-out window and no band of the picture sliding as one piece — Seedance first, code only for separate cut-outs (E-090, SHAPES §5)
- **Last seen:** postmarket-2026-12-09 — seedance · action: Camera completely locked, framing, colours, lighting and type unchanged. Only the two satin ribbon bundles ripple gently along their length in a slow steady wave, jade one lifting and raspberry one falling, and both pans 
- **Cleared before** on midday-2026-12-09 by changing: `slides[0].clip.src`
- **Cleared before** on postmarket-2026-12-09 by changing: `slides[0].clip.from`; `slides[0].clip.src`; `slides[0].clip.to`

## Header contrast (pixels) — failed in 4 of the last 10 posts
- **Needs:** every colour in the wordmark / count / footer ≥ 3:1 against the pixels behind it (10th percentile)
- **Last seen:** evening-2026-12-09 — 1 “The Rupee Magazi” rgb(31, 36, 24) 2.6:1; 5 “The Rupee Magazi” rgb(31, 36, 24) 1.1:1
- **Cleared before** on postmarket-2026-12-09 by changing: `acronyms[0]` → IST; `acronyms[10]` → GQG; `acronyms[11]` → IPO; `acronyms[12]` → SEBI
- **Cleared before** on evening-2026-12-09 by changing: `slides[3].copy[3]` → Now the number that makes ₹887 crore small.; `slides[4].chromeColors.brand` → #FF8A70; `slides[4].chromeColors.swipe` → #F6EEDC; `slides[4].chromeColors.wm` → #F6EEDC

## Script rulebook — failed in 4 of the last 10 posts
- **Needs:** studio/SCRIPT-RULEBOOK.md structure
- **Last seen:** evening-2026-12-09 — rulebook: the `REHOOK 1` sentence isn't in the narration word for word: “Now the number that makes ₹887 crore small.”; rulebook: the `REHOOK 2` sentence isn't in the narration word for word: “That is the grant. Multiply it by the cap.”
- **Cleared before** on postmarket-2026-12-09 by changing: `fourS` → 4S: subject ✓ · stakes ✓ · simple ✓ · superclear ✓; `slides[0].component` → HOOK; `slides[0].medium` → editor-art; `slides[0].motif` → scale
- **Cleared before** on evening-2026-12-09 by changing: `slides[3].copy[3]` → Now the number that makes ₹887 crore small.; `slides[4].chromeColors.brand` → #FF8A70; `slides[4].chromeColors.swipe` → #F6EEDC; `slides[4].chromeColors.wm` → #F6EEDC

## Cover moves — failed in 4 of the last 10 posts
- **Needs:** slide 1 is the cover loop (`poster.py loop`, clip on slide 1) and ≥ 6% of the frame moves at the peak, ≥ 2.5% on average
- **Last seen:** evening-2026-12-09 — slide 1 is a still
- **Cleared before** on midday-2026-12-09 by changing: `slides[0].clip.src` → studio/posters/midday-2026-12-09-cover/loop.mp4
- **Cleared before** on postmarket-2026-12-09 by changing: `slides[0].clip.frame`; `slides[0].clip.from` → 0; `slides[0].clip.to` → 4

## Spacing — failed in 4 of the last 10 posts
- **Needs:** no text blocks overlap; each role pair keeps its minimum (kicker→heading 28, heading→figure 32, figure→caption 12, caption→body 24, list items 16 …) and the same gap on every slide (engine/spacing.py, the spacer agent)
- **Last seen:** evening-2026-12-09 — slide 1: heading→hero gap 0 px < 32 — “but states must” → “win it”
- **Cleared before** on postmarket-2026-12-09 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on postmarket-2026-12-09 by changing: `slides[4].copy[4]` → upper circuit: max daily rise; `slides[5].copy[3]` → Quick Heal share up *^about 15%* after Microsoft warning.; `slides[5].copy[4]` → Ola Electric share up *^8.2%* on Mukul Agrawal's 1%+ stake.; `slides[5].copy[6]` → Sky Gold share down *_2.3%_* on ₹1,701 Cr sale.

## Sameness review — failed in 4 of the last 10 posts
- **Needs:** the freshness agent (blind: pictures only) names the elements; the engine maps names to canonical elements; nothing resting comes back
- **Last seen:** evening-2026-12-09 — no sameness.md (freshness agent: review <slug>)
- **Cleared before** on midday-2026-12-09 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on postmarket-2026-12-09 by changing: `slides[2].copy[1]` → Money split before the Fed.; `slides[2].copy[2]` → The Fed decides 12:30 AM IST Thursday; markets expect a quarter-point rate hike.; `slides[5].copy[1]` → Five moves.; `slides[6].copy[3]` → ₹10,153 Cr of it: US fund GQG sold one block of Adani Power shares.

## Picture resolution — failed in 3 of the last 10 posts
- **Last seen:** postmarket-2026-12-09 — option-a2.png 1280×1600 shown 1080×1350 (×1.69)  → a small picture is never shown soft: find the high-res original or upscale (python3 engine/upscale.py <file> --min-short <px>) to ≥ its shown size × scale — COVER-PLAYBOOK §7f; data-lowres-
- **Cleared before** on midday-2026-12-09-cover by changing: `coverTest.base` → studio/posters/midday-2026-12-09-cover/assets/seedream/option-a-v2-up.png; `notes` → Artwork reference: editor bookmark 20261128-191440-shots-46 (506×390 photo of a 
- **Cleared before** on postmarket-2026-12-09-cover by changing: `(no spec change: assets, page or engine)`

## Text contrast — failed in 3 of the last 10 posts
- **Needs:** WCAG AA
- **Last seen:** evening-2026-12-09 — 5 “The Rupee Magazine” 1.1:1
- **Cleared before** on evening-2026-12-09 by changing: `slides[4].chromeColors.brand` → #FF8A70; `slides[4].chromeColors.swipe` → #F6EEDC; `slides[4].chromeColors.wm` → #F6EEDC
- **Cleared before** on evening-2026-12-09 by changing: `slides[3].copy[3]` → Now the number that makes ₹887 crore small.; `slides[4].chromeColors.brand` → #FF8A70; `slides[4].chromeColors.swipe` → #F6EEDC; `slides[4].chromeColors.wm` → #F6EEDC

## Plain English — failed in 3 of the last 10 posts
- **Needs:** explainer, proof, data and receipt slides speak in full, specific sentences (studio/SCRIPT-RULEBOOK.md §10)
- **Last seen:** postmarket-2026-12-09 — slide 3: % of what? 'Nifty IT rose 1.41% and PSU banks 1.36%;' | slide 6: % of what? 'Aurionpro rose about 2% on a ₹150 Cr Nag'; % of what? 'Eternal rose 6.05%, the top Nifty gainer'; % of what? 'HUDCO rose about 2% on a ₹5,000 Cr Dhara'
- **Cleared before** on midday-2026-12-09 by changing: `artShelf.bookmark` → 20261128-191440-shots-46; `caption` → Swiggy Limited touched a record intraday low of ₹169 on 9 Dec, then bounced up t; `coverTest.claim` → Swiggy Limited hit a record low, then rallied 10%; `coverTest.world.headline` → Swiggy Limited hit a record low, then rallied 10%
- **Cleared before** on postmarket-2026-12-09 by changing: `acronyms[15]` → NIIT; `acronyms[16]` → NIITMTS; `slides[2].copy[3]` → Nifty IT and PSU Bank share prices rose 1.41% and 1.36%; Realty and FMCG fell 1.; `slides[5].copy[2]` → Eternal share up *^6.05%*, top Nifty gainer.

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

## Type case — failed in 3 of the last 10 posts
- **Needs:** no ALL-CAPS words (acronyms/tickers ok), no letter-spacing, no uppercase (engine/CAROUSEL.md)
- **Last seen:** evening-2026-12-09 — 4: 'Adani Ports, JSW Infrastructure: private'
- **Cleared before** on postmarket-2026-12-09 by changing: `acronyms[15]` → NIIT; `acronyms[16]` → NIITMTS; `slides[2].copy[3]` → Nifty IT and PSU Bank share prices rose 1.41% and 1.36%; Realty and FMCG fell 1.; `slides[5].copy[2]` → Eternal share up *^6.05%*, top Nifty gainer.
- **Cleared before** on evening-2026-12-09 by changing: `acronyms[2]` → JSW; `slides[0].chromeColors.brand` → #A8362A; `slides[0].chromeColors.swipe` → #1F2418; `slides[0].chromeColors.wm` → #1F2418

# Lessons from failed audits — read before you build

Written by `engine/audit_learn.py review` after every audit (editor 2026-12-08). Each lesson is a check that failed in
≥ 3 of the last 10 posts. Before the first render, check your post against each one, and when it fails
try the fix that cleared it before. A lesson retires by itself after it stops failing. Generated: never hand-edit;
the editor's rules stay in PLAYBOOK / AGENTS.md.

## Header contrast (pixels) — failed in 8 of the last 10 posts
- **Needs:** every colour in the wordmark / count / footer ≥ 3:1 against the pixels behind it (10th percentile)
- **Last seen:** evening-2026-12-10 — 1 “The Rupee Magazi” rgb(74, 59, 224) 2.7:1
- **Cleared before** on postmarket-2026-12-10 by changing: `slides[0].chromeColors.swipe` → #E6F0E4; `slides[0].palette.accent`; `slides[0].palette.ground`; `slides[7].copy[0]`
- **Cleared before** on evening-2026-12-10 by changing: `slides[0].chromeColors.brand` → #8A1F6B; `slides[0].chromeColors.swipe` → #5D5470; `slides[0].chromeColors.wm` → #231A33; `slides[2].followPointer`

## Script rulebook — failed in 8 of the last 10 posts
- **Needs:** studio/SCRIPT-RULEBOOK.md structure
- **Last seen:** evening-2026-12-10 — rulebook: the `REHOOK 1` sentence isn't in the narration word for word: “Its own investors are split.”; rulebook: the `REHOOK 2` sentence isn't in the narration word for word: “And one holder cannot even sit in the room.”
- **Cleared before** on postmarket-2026-12-10 by changing: `fonts.body` → Inter; `fonts.head` → Archivo; `slides[0].chromeColors.brand` → #A8352A; `slides[0].chromeColors.swipe` → #E6F0E4
- **Cleared before** on evening-2026-12-10 by changing: `slides[2].copy[3]` → Its own investors are split.; `slides[3].copy[3]` → And one holder cannot even sit in the room.

## Cover moves — failed in 8 of the last 10 posts
- **Needs:** slide 1 is the cover loop (`poster.py loop`, clip on slide 1) and ≥ 6% of the frame moves at the peak, ≥ 2.5% on average
- **Last seen:** evening-2026-12-10 — slide 1 is a still
- **Cleared before** on premarket-2026-12-10 by changing: `slides[0].chromeColors.swipe` → #F3E3E0; `slides[0].clip.src` → studio/posters/premarket-2026-12-10-cover/loop.mp4
- **Cleared before** on postmarket-2026-12-10 by changing: `slides[0].clip.from` → 0; `slides[0].clip.src` → studio/posters/postmarket-2026-12-10-cover/loop.mp4; `slides[0].clip.to` → 4

## Spacing — failed in 8 of the last 10 posts
- **Needs:** no text blocks overlap; each role pair keeps its minimum (kicker→heading 28, heading→figure 32, figure→caption 12, caption→body 24, list items 16 …) and the same gap on every slide (engine/spacing.py, the spacer agent)
- **Last seen:** evening-2026-12-10 — spacing couldn't be measured: FileNotFoundError [Errno 2] No such file or directory: '/home/runner/work/Finance_Repo/Finance_Repo/studio/carousels/evening-2026-12-10/bu
- **Cleared before** on postmarket-2026-12-10 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on evening-2026-12-10 by changing: `slides[0].chromeInk` → dark; `slides[2].followCarrier` → a small paper ticket stub tied to the courier's plum ribbon; `slides[2].followPointer` → the courier's returned scroll, its plum ribbon pointing toward the footer ticket

## Sameness review — failed in 8 of the last 10 posts
- **Needs:** the freshness agent (blind: pictures only) names the elements; the engine maps names to canonical elements; nothing resting comes back
- **Last seen:** evening-2026-12-10 — no sameness.md (freshness agent: review <slug>); no elements recorded (sameness.py record)
- **Cleared before** on postmarket-2026-12-10 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on postmarket-2026-12-10 by changing: `(no spec change: assets, page or engine)`

## Text contrast — failed in 7 of the last 10 posts
- **Needs:** WCAG AA
- **Last seen:** evening-2026-12-10 — 1 “The Rupee Magazine” 2.5:1; 1 “Swipe →” 2.5:1
- **Cleared before** on postmarket-2026-12-10 by changing: `slides[0].chromeColors.swipe` → #1C2E26; `slides[0].chromeInk` → dark
- **Cleared before** on evening-2026-12-10 by changing: `slides[0].chromeInk` → dark; `slides[2].followCarrier` → a small paper ticket stub tied to the courier's plum ribbon; `slides[2].followPointer` → the courier's returned scroll, its plum ribbon pointing toward the footer ticket

## Say what happened — failed in 7 of the last 10 posts
- **Needs:** headlines, sub-headlines, rehooks and closers say what happened, never what didn't (editor 2026-11-25, E-048)
- **Last seen:** evening-2026-12-10 — slide 5: 'So no one can stall the vote from that side.'
- **Cleared before** on postmarket-2026-12-10 by changing: `fonts.body` → Inter; `fonts.head` → Archivo; `slides[0].chromeColors.brand` → #A8352A; `slides[0].chromeColors.swipe` → #E6F0E4
- **Cleared before** on evening-2026-12-10 by changing: `slides[1].chromeInk` → dark; `slides[1].palette.accent` → #8A1F6B; `slides[1].palette.ground` → #FAF7FD; `slides[2].chromeInk` → dark

## Type ladder — failed in 6 of the last 10 posts
- **Needs:** only tag 28 / body 44 / heading 96 px + ONE hero size ≥ 118 per slide, measured inside the video slides too (engine/CAROUSEL.md)
- **Last seen:** evening-2026-12-10 — slide 1: 38px 'Deadline 11 December'
- **Cleared before** on postmarket-2026-12-10 by changing: `fonts.body` → Inter; `fonts.head` → Archivo; `slides[0].chromeColors.brand` → #A8352A; `slides[0].chromeColors.swipe` → #E6F0E4
- **Cleared before** on evening-2026-12-10 by changing: `slides[0].chromeInk` → dark; `slides[2].followCarrier` → a small paper ticket stub tied to the courier's plum ribbon; `slides[2].followPointer` → the courier's returned scroll, its plum ribbon pointing toward the footer ticket

## Plain English — failed in 6 of the last 10 posts
- **Needs:** explainer, proof, data and receipt slides speak in full, specific sentences (studio/SCRIPT-RULEBOOK.md §10)
- **Last seen:** postmarket-2026-12-10 — slide 3: % of what? 'From Wednesday's close, Nifty IT fell 1.' | slide 4: % of what? 'IT fell 1.85% and metal 1.62% from Wedne' | slide 5: % of what? 'SAIL closed ₹158.74, down 2.16% from ₹16'; % of what? 'That is 9% under Wednesday's close
- **Cleared before** on premarket-2026-12-10 by changing: `slides[1].copy[0]` → Nifty closed 36.65 points under 26,000.; `slides[1].copy[1]` → Sensex closed at 84,512.45. Wall Street was flat, with the S&P 500 at 7,258.07. ; `slides[1].copy[2]`; `slides[1].heading` → Nifty closed 36.65 points under 26,000.
- **Cleared before** on postmarket-2026-12-10 by changing: `acronyms[0]` → VIX; `acronyms[1]` → SAIL; `acronyms[2]` → IT; `acronyms[3]` → PSU

## Picture resolution — failed in 5 of the last 10 posts
- **Last seen:** evening-2026-12-10 — a.png 1280×1600 shown 1080×1350 (×1.69)  → a small picture is never shown soft: find the high-res original or upscale (python3 engine/upscale.py <file> --min-short <px>) to ≥ its shown size × scale — COVER-PLAYBOOK §7f; data-lowres-ok only 
- **Cleared before** on premarket-2026-12-10-cover by changing: `seedreamAsset` → studio/posters/premarket-2026-12-10-cover/assets/seedream/option-a-x1.71875.png
- **Cleared before** on evening-2026-12-10-cover by changing: `concepts[0].from` → story; `concepts[0].id` → a; `concepts[0].idea` → Storybook sky: private walled garden on a cloud, lantern town far below, a magpi; `concepts[0].kind` → same-art

## Words per slide — failed in 5 of the last 10 posts
- **Needs:** ≤ 38 a slide (≤ 50 on explainer, data, proof, slide-3 signature-follow, signature-return and body slides), burnt-in copy included; headings ≤ 12
- **Last seen:** postmarket-2026-12-10 — 3:55>50 · words/limit per slide 1:12/38 2:47/50 3:55/50 4:34/50 5:48/50 6:48/50 7:47/50 8:21/38
- **Cleared before** on postmarket-2026-12-10 by changing: `acronyms[0]` → VIX; `acronyms[1]` → SAIL; `acronyms[2]` → IT; `acronyms[3]` → PSU
- **Cleared before** on postmarket-2026-12-10 by changing: `slides[2].copy[2]` → Each dot is an official's forecast for US rates.; `slides[2].copy[3]` → Higher dots keep US rates high and pressure money flowing into India.; `slides[2].copy[4]` → IT lost 1.85% of its value; Metal, 1.62%.

## Type case — failed in 5 of the last 10 posts
- **Needs:** no ALL-CAPS words (acronyms/tickers ok), no letter-spacing, no uppercase (engine/CAROUSEL.md)
- **Last seen:** postmarket-2026-12-10 — 2: 'India VIX'; 2: 'India VIX 14.52: the market's worry mete'; 5: '10 December · SAIL'; 5: 'The government offered up to 7% of SAIL '; 5: 'SAIL closed ₹158.74, down 2.16% from ₹16'
- **Cleared before** on premarket-2026-12-10 by changing: `acronyms[0]` → JSW; `acronyms[1]` → SAIL; `slides[4].art` → An engraved copperplate plate seen straight down onto the Strait of Hormuz: two ; `slides[4].copy[0]` → Strait of Hormuz
- **Cleared before** on postmarket-2026-12-10 by changing: `acronyms[0]` → VIX; `acronyms[1]` → SAIL; `acronyms[2]` → IT; `acronyms[3]` → PSU

## Colour plan followed — failed in 5 of the last 10 posts
- **Needs:** build exactly the colorist's color.json slides plan; a change goes back to the colorist (approve), never straight into the slide
- **Last seen:** evening-2026-12-10 — slide 2: no palette.ground; slide 2: no palette.accent; slide 3: no palette.ground; slide 3: no palette.accent; slide 4: no palette.ground; slide 4: no palette.accent; slide 5: no palette.ground; slide 5: no palette.accent; slide 6: no pale
- **Cleared before** on postmarket-2026-12-10 by changing: `fonts.body` → Inter; `fonts.head` → Archivo; `slides[0].chromeColors.brand` → #A8352A; `slides[0].chromeColors.swipe` → #E6F0E4
- **Cleared before** on evening-2026-12-10 by changing: `slides[1].chromeInk` → dark; `slides[1].palette.accent` → #8A1F6B; `slides[1].palette.ground` → #FAF7FD; `slides[2].chromeInk` → dark

## No earth / noir — failed in 4 of the last 10 posts
- **Needs:** no earth ground (warm black, espresso, brown, umber, tan, stone) and no noir ground (black, graphite, charcoal) on any slide — editor 2026-12-01: 'remove Earthy Noir bullshit from everywhere'
- **Last seen:** midday-2026-12-10 — earth grounds (warm black/espresso/brown/umber/tan/stone) on slides [2, 3, 4, 5, 6, 7, 8]
- **Cleared before** on evening-2026-12-09 by changing: `acronyms[2]` → JSW; `slides[0].chromeColors.brand` → #A8362A; `slides[0].chromeColors.swipe` → #1F2418; `slides[0].chromeColors.wm` → #1F2418
- **Cleared before** on midday-2026-12-10 by changing: `slides[1].palette.ground` → #FCEEEA; `slides[2].palette.ground` → #F8E5E0; `slides[3].palette.ground` → #FCEEEA; `slides[4].art` → The chart on paper #FFF7F5: one teal line from ₹68.92 up to ₹181.34 with a mint 

## Same artist — failed in 4 of the last 10 posts
- **Needs:** a cover on the editor's artwork makes the post ONE artist's series: every slide 2…n−1 `medium: editor-art` in that art's material, light and finish (data made from the material, never a flat chart/riso/CG slide beside it); judged by eye in the review against the art (COVER-PLAYBOOK §7g, editor 2026-12-01)
- **Last seen:** postmarket-2026-12-10 — slide(s) 2:chart, 3:photo, 4:chart, 5:engraving, 6:document leave the cover art's medium (folk gouache illustration on paper)
- **Cleared before** on postmarket-2026-12-09 by changing: `fourS` → 4S: subject ✓ · stakes ✓ · simple ✓ · superclear ✓; `slides[0].component` → HOOK; `slides[0].medium` → editor-art; `slides[0].motif` → scale
- **Cleared before** on postmarket-2026-12-10 by changing: `fonts.body` → Inter; `fonts.head` → Archivo; `slides[0].chromeColors.brand` → #A8352A; `slides[0].chromeColors.swipe` → #E6F0E4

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

## Carousel chrome zones — failed in 3 of the last 10 posts
- **Last seen:** postmarket-2026-12-10 — text in the bar/footer zone: −0.94%  → the carousel overlays the wordmark (top 110 px) and Swipe → (bottom 92 px): no data-t=chrome, nothing in those bands
- **Cleared before** on midday-2026-12-10-cover by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on postmarket-2026-12-10-cover by changing: `coverTest.base` → assets/option-a-plate.jpg

## Editor art kept — failed in 3 of the last 10 posts
- **Last seen:** evening-2026-12-10 — coverTest.base (the editor's picture, upscaled with engine/upscale.py) is not a visible <img> in the poster — no code redraw of editor art, photo OR drawing (E-086); reimagine changed the medium (gouache/riso children's-book illustration → 
- **Cleared before** on postmarket-2026-12-10-cover by changing: `coverTest.base` → assets/option-a-plate.jpg
- **Cleared before** on evening-2026-12-10-cover by changing: `concepts[0].from` → story; `concepts[0].id` → a; `concepts[0].idea` → Storybook sky: private walled garden on a cloud, lantern town far below, a magpi; `concepts[0].kind` → same-art

## Follow slide — failed in 3 of the last 10 posts
- **Needs:** the last slide is a solo `end` slide: from 2026-11-30 its own head + sub tied to THIS story, no echo of the last 15 posts' follow lines or the library (engine/follow.py check; lines.json is inspiration only), "Follow The Rupee Magazine", no figures, ≤ 24 words (studio/follow/README.md)
- **Last seen:** premarket-2026-12-10 — 27 words (≤ 24: one line + the follow)
- **Cleared before** on postmarket-2026-12-09 by changing: `slides[4].copy[4]` → upper circuit: max daily rise; `slides[5].copy[3]` → Quick Heal share up *^about 15%* after Microsoft warning.; `slides[5].copy[4]` → Ola Electric share up *^8.2%* on Mukul Agrawal's 1%+ stake.; `slides[5].copy[6]` → Sky Gold share down *_2.3%_* on ₹1,701 Cr sale.
- **Cleared before** on premarket-2026-12-10 by changing: `slides[7].copy[1]` → The hike is already in the price.; `slides[7].copy[2]` → Follow The Rupee Magazine for tonight's 7 pm inflation read.; `slides[7].cta` → Follow The Rupee Magazine for tonight's 7 pm inflation read.; `slides[7].heading` → The hike is already in the price.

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

## Follow on slide 3 — failed in 3 of the last 10 posts
- **Needs:** slide 3 = `signature-follow`: its story text over a second signature art, "Follow The Rupee Magazine" + the post's own follow line (from 2026-11-30, no echo of the last 15 posts), `textOn`, `art`; no arrow from 2026-11-28 (studio/follow/README.md)
- **Last seen:** evening-2026-12-10 — slide 3 draws an arrow/pointer to Instagram's Follow — retired 2026-11-28 (editor: 'stop showing arrow in 3rd slide'): remove followPointer and the drawn arrow; the accent follow line alone
- **Cleared before** on midday-2026-12-10 by changing: `artShelf.bookmark` → 20261128-191440-shots-48; `artShelf.why` → the shelf pick the cover took (bm-20261128-191440-shots-48-any-2026-12-10): folk; `slides[0].motif` → object; `slides[0].source` → Seedream editorial illustration
- **Cleared before** on evening-2026-12-10 by changing: `slides[0].chromeColors.brand` → #8A1F6B; `slides[0].chromeColors.swipe` → #5D5470; `slides[0].chromeColors.wm` → #231A33; `slides[2].followPointer`

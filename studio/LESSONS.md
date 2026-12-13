# Lessons from failed audits — read before you build

Written by `engine/audit_learn.py review` after every audit (editor 2026-12-08). Each lesson is a check that failed in
≥ 3 of the last 10 posts. Before the first render, check your post against each one, and when it fails
try the fix that cleared it before. A lesson retires by itself after it stops failing. Generated: never hand-edit;
the editor's rules stay in PLAYBOOK / AGENTS.md.

## Header contrast (pixels) — failed in 10 of the last 10 posts
- **Needs:** every colour in the wordmark / count / footer ≥ 3:1 against the pixels behind it (10th percentile)
- **Last seen:** premarket-2026-12-11 — 1 “The Rupee Magazi” rgb(27, 22, 64) 2.5:1
- **Cleared before** on midday-2026-12-12 by changing: `slides[5].chromeColors.brand` → #13284A; `slides[5].chromeColors.swipe` → #13284A
- **Cleared before** on evening-2026-12-11 by changing: `slides[0].chromeColors.brand` → #8B1A1E; `slides[0].chromeColors.wm` → #1F1A1C; `slides[0].chromeInk` → dark

## Script rulebook — failed in 10 of the last 10 posts
- **Needs:** studio/SCRIPT-RULEBOOK.md structure
- **Last seen:** premarket-2026-12-11 — rulebook: the `REHOOK 1` sentence isn't in the narration word for word: “A dearer dollar taxes every import (slide 5)”
- **Cleared before** on evening-2026-12-11 by changing: `slides[0].chromeColors.brand` → #8B1A1E; `slides[0].chromeColors.wm` → #1F1A1C; `slides[0].chromeInk` → dark
- **Cleared before** on premarket-2026-12-11 by changing: `slides[1].copy[1]` → The Dow lost 3.13% of its value, to 49,148.59.; `slides[1].copy[4]` → Nifty 50 lost 0.94% of its value, to 25,719.45.; `slides[2].copy[2]` → Gold lost about 4% of its price, near $3,683.; `slides[5].copy[0]` → Cheap AI caps what India charges.

## Cover moves — failed in 10 of the last 10 posts
- **Needs:** slide 1 is the cover loop (`poster.py loop`, clip on slide 1) and ≥ 6% of the frame moves at the peak, ≥ 2.5% on average
- **Last seen:** premarket-2026-12-11 — slide 1 is a still
- **Cleared before** on midday-2026-12-12 by changing: `slides[0].clip.src` → studio/posters/midday-2026-12-12-cover/loop.mp4
- **Cleared before** on evening-2026-12-11 by changing: `slides[0].clip.from` → 0; `slides[0].clip.src` → studio/posters/evening-2026-12-11-cover/loop.mp4; `slides[0].clip.to` → 4; `slides[0].swipe` → False

## Spacing — failed in 10 of the last 10 posts
- **Needs:** no text blocks overlap; each role pair keeps its minimum (kicker→heading 28, heading→figure 32, figure→caption 12, caption→body 24, list items 16 …) and the same gap on every slide (engine/spacing.py, the spacer agent)
- **Last seen:** premarket-2026-12-11 — slide 4: heading→tag gap 16 px < 24 — “One Tata clock runs out ” → “Tata Sons' listing plan ”; slide 5: heading→tag gap 22 px < 24 — “A dearer dollar taxes ev” → “The rupee trades near 92”; slide 6: heading→tag gap 22 px < 24 — “Cheap AI ca
- **Cleared before** on evening-2026-12-11 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on premarket-2026-12-11 by changing: `slides[0].swipe` → False; `slides[1].copy[1]` → The Dow lost 3.13% of its value on the day, to 49,148.59.; `slides[1].copy[2]` → The S&P 500 lost 2.91% of its value, to 7,046.57.; `slides[1].copy[3]` → The Nasdaq lost 3.03% of its value, to 23,334.34.

## Sameness review — failed in 10 of the last 10 posts
- **Needs:** the freshness agent (blind: pictures only) names the elements; the engine maps names to canonical elements; nothing resting comes back
- **Last seen:** premarket-2026-12-11 — review is older than the latest render — review again
- **Cleared before** on evening-2026-12-11 by changing: `slides[1].heading` → India's new 10-year bond stopped at 7.21%; `slides[5].artFact` → ₹15.99 lakh crore of the Centre's borrowing is bought by the same lenders who fu; `slides[5].cite` → notes.md (₹15.99 lakh crore the Centre's borrowing)
- **Cleared before** on premarket-2026-12-11 by changing: `slides[2].copy[2]` → Gold lost about 4% of its price.; `slides[2].copy[4]` → DeepSeek's reported IPO may cut what clients pay Indian IT: our read.; `slides[3].copy[1]` → Tata Sons, the group's parent company, owes the RBI a listing plan today.; `slides[3].copy[2]` → The rule: list within 180 days of shareholder approval.

## Text contrast — failed in 10 of the last 10 posts
- **Needs:** WCAG AA
- **Last seen:** premarket-2026-12-11 — 5 “THE RUPEE” 3.9:1; 6 “THE AI TRADE” 3.9:1; 7 “WATCH” 3.9:1
- **Cleared before** on evening-2026-12-11 by changing: `slides[0].chromeColors.brand` → #8B1A1E; `slides[0].chromeColors.wm` → #1F1A1C; `slides[0].chromeInk` → dark
- **Cleared before** on premarket-2026-12-11 by changing: `slides[1].component` → data; `slides[1].copy[5]` → GIFT Nifty, the pre-open signal for Nifty, points lower.; `slides[1].layout` → centered-poster; `slides[1].medium` → photo

## Say what happened — failed in 9 of the last 10 posts
- **Needs:** headlines, sub-headlines, rehooks and closers say what happened, never what didn't (editor 2026-11-25, E-048)
- **Last seen:** postmarket-2026-12-11 — slide 3: 'Cheap oil helps India. Costlier money does n'
- **Cleared before** on evening-2026-12-11 by changing: `slides[0].palette.accent` → #8B1A1E; `slides[0].palette.ground` → #FBF0CF; `slides[1].copy[0]` → Bond buyers had priced the ten-year yield near 7.22%.; `slides[1].palette.ground` → #FFFAEA
- **Cleared before** on postmarket-2026-12-11 by changing: `slides[1].chromeInk` → dark; `slides[1].copy[1]` → That is up 0.87% from yesterday's close.; `slides[1].copy[2]` → Nifty Bank closed 64,599.55.; `slides[1].copy[3]` → That is up 1.14% from yesterday's close.

## Colour plan followed — failed in 9 of the last 10 posts
- **Needs:** build exactly the colorist's color.json slides plan; a change goes back to the colorist (approve), never straight into the slide
- **Last seen:** premarket-2026-12-11 — slide 2 ground #FAF6C8 ≠ plan #E3F0F5; slide 2 accent #E23A2E ≠ plan #B3261E; slide 3 ground #F3EC7A ≠ plan #FAF6C8; slide 3 accent #E23A2E ≠ plan #155E87; slide 4 ground #FAF6C8 ≠ plan #FBFBF6; slide 5: no palette.ground; slide 5: no palet
- **Cleared before** on postmarket-2026-12-11 by changing: `leaderFace.photo` → assets/sriharsha-majety-upscaled.jpg; `slides[2].followCarrier` → a hairline gold rule printed on the oxblood ground, the follow line set directly; `slides[2].textOn` → scrim
- **Cleared before** on premarket-2026-12-11 by changing: `slides[1].component` → data; `slides[1].copy[5]` → GIFT Nifty, the pre-open signal for Nifty, points lower.; `slides[1].layout` → centered-poster; `slides[1].medium` → photo

## Plain English — failed in 8 of the last 10 posts
- **Needs:** explainer, proof, data and receipt slides speak in full, specific sentences (studio/SCRIPT-RULEBOOK.md §10)
- **Last seen:** premarket-2026-12-11 — slide 6: % of what? 'An AI trade is money betting on chipmake'; not a full sentence: 'Cheap AI caps what India charges'
- **Cleared before** on postmarket-2026-12-11 by changing: `acronyms[0]` → OYO; `acronyms[1]` → AU; `slides[1].copy[1]` → That is a rise of 0.87% from yesterday's close.; `slides[1].copy[3]` → That is a rise of 1.14% from yesterday's close.
- **Cleared before** on premarket-2026-12-11 by changing: `slides[1].copy[1]` → The Dow lost 3.13% of its value, to 49,148.59.; `slides[1].copy[4]` → Nifty 50 lost 0.94% of its value, to 25,719.45.; `slides[2].copy[2]` → Gold lost about 4% of its price, near $3,683.; `slides[5].copy[0]` → Cheap AI caps what India charges.

## Words per slide — failed in 8 of the last 10 posts
- **Needs:** ≤ 38 a slide (≤ 50 on explainer, data, proof, slide-3 signature-follow, signature-return and body slides), burnt-in copy included; headings ≤ 12
- **Last seen:** premarket-2026-12-11 — 6:51>50, 7:40>38 · words/limit per slide 1:7/38 2:47/50 3:50/50 4:45/50 5:30/38 6:51/50 7:40/38 8:13/38
- **Cleared before** on premarket-2026-12-11 by changing: `slides[1].copy[1]` → The Dow lost 3.13% of its value, to 49,148.59.; `slides[1].copy[4]` → Nifty 50 lost 0.94% of its value, to 25,719.45.; `slides[2].copy[2]` → Gold lost about 4% of its price, near $3,683.; `slides[5].copy[0]` → Cheap AI caps what India charges.
- **Cleared before** on premarket-2026-12-11 by changing: `slides[5].copy[1]` → An AI trade is money betting on chipmakers. The Nasdaq lost about 3% of its valu; `slides[6].copy[1]` → If the Tata deadline passes with no listing plan, TCS, Tata Motors and Titan may

## Type case — failed in 7 of the last 10 posts
- **Needs:** no ALL-CAPS words (acronyms/tickers ok), no letter-spacing, no uppercase (engine/CAROUSEL.md)
- **Last seen:** premarket-2026-12-11 — 2: 'GIFT Nifty, the pre-open signal for Nift'; 3: 'THE FED'; 4: 'TATA SONS'
- **Cleared before** on postmarket-2026-12-11 by changing: `acronyms[0]` → OYO; `acronyms[1]` → AU; `slides[1].copy[1]` → That is a rise of 0.87% from yesterday's close.; `slides[1].copy[3]` → That is a rise of 1.14% from yesterday's close.
- **Cleared before** on premarket-2026-12-11 by changing: `slides[0].chromeInk` → dark; `slides[1].chromeInk` → dark; `slides[1].copy[1]` → The Dow fell 3.13% on the day, to 49,148.59.; `slides[1].copy[2]` → The S&P 500 fell 2.91% on the day, to 7,046.57.

## Type ladder — failed in 7 of the last 10 posts
- **Needs:** only tag 28 / body 44 / heading 96 px + ONE hero size ≥ 118 per slide, measured inside the video slides too (engine/CAROUSEL.md)
- **Last seen:** midday-2026-12-12 — slide 1: 112px 'The seller set a ₹148 fl', 34px 'A reserve price, not a s'
- **Cleared before** on midday-2026-12-12 by changing: `acronyms[0]` → IST; `acronyms[1]` → NSE; `acronyms[2]` → OFS; `acronyms[3]` → SAIL
- **Cleared before** on evening-2026-12-11 by changing: `slides[0].chromeColors.brand` → #FFFDF6; `slides[0].chromeColors.wm` → #FFFDF6; `slides[0].chromeInk` → light; `slides[0].palette.ground` → #FDF0B8

## Follow on slide 3 — failed in 7 of the last 10 posts
- **Needs:** slide 3 = `signature-follow`: its story text over a second signature art, "Follow The Rupee Magazine" + the post's own follow line (from 2026-11-30, no echo of the last 15 posts), `textOn`, `art`; no arrow from 2026-11-28 (studio/follow/README.md)
- **Last seen:** postmarket-2026-12-11 — slide 3's follow carrier "a hairline gold rule printed on the oxblood ground" echoes premarket-2026-12-10 ("a hairline oxblood rule printed on the porcelain b") — make one of this post's own world
- **Cleared before** on midday-2026-12-12 by changing: `slides[0].chromeColors.brand` → #13284A; `slides[0].title` → Seller set a ₹148 floor. Big funds piled in.; `slides[1].copy[1]` → So the floor is 8.8% below Wednesday's close (calculated).; `slides[2].copy[1]` → They bid 6.74 times the shares in the base sale.
- **Cleared before** on evening-2026-12-11 by changing: `slides[0].chromeColors.brand` → #FFFDF6; `slides[0].chromeColors.wm` → #FFFDF6; `slides[0].chromeInk` → light; `slides[0].palette.ground` → #FDF0B8

## Editor art kept — failed in 7 of the last 10 posts
- **Last seen:** premarket-2026-12-11 — coverTest.base (the editor's picture, upscaled with engine/upscale.py) is not a visible <img> in the poster — no code redraw of editor art, photo OR drawing (E-086); coverTest.mode missing: "keep" (the picture itself + our words) or "reimag
- **Cleared before** on postmarket-2026-12-11-cover by changing: `coverTest.base` → studio/posters/postmarket-2026-12-11-cover/assets/seedream/postmarket-2026-12-11; `coverTest.claim` → Banks said no to the Fed.; `coverTest.focal` → bank facade in the main spotlight; `coverTest.gap` → headline sits on dark house above arch, clear of beams
- **Cleared before** on premarket-2026-12-11-cover by changing: `coverTest.artMedium` → photo; `coverTest.language.fresh` → the words sit above the head on still lemon, two lines, the break word in signal; `coverTest.language.kept` → the editor's cracked-visor photograph: same lemon ground, same shallow focus, sa; `coverTest.language.medium` → photo

## Audit read every slide — failed in 6 of the last 10 posts
- **Needs:** a gate that reads nothing fails instead of passing (E-060)
- **Last seen:** premarket-2026-12-11 — slide 8: copy[] but no text measured on its page
- **Cleared before** on evening-2026-12-10 by changing: `slides[4].openLine` → So how would it actually list?
- **Cleared before** on premarket-2026-12-11 by changing: `slides[1].component` → data; `slides[1].copy[5]` → GIFT Nifty, the pre-open signal for Nifty, points lower.; `slides[1].layout` → centered-poster; `slides[1].medium` → photo

## Picture resolution — failed in 6 of the last 10 posts
- **Last seen:** premarket-2026-12-11 — a.png 1280×1600 shown 1080×1350 (×1.69)  → a small picture is never shown soft: find the high-res original or upscale (python3 engine/upscale.py <file> --min-short <px>) to ≥ its shown size × scale — COVER-PLAYBOOK §7f; data-lowres-ok only 
- **Cleared before** on postmarket-2026-12-11-cover by changing: `coverTest.base` → studio/posters/postmarket-2026-12-11-cover/assets/seedream/postmarket-2026-12-11; `coverTest.claim` → Banks said no to the Fed.; `coverTest.focal` → bank facade in the main spotlight; `coverTest.gap` → headline sits on dark house above arch, clear of beams
- **Cleared before** on premarket-2026-12-11-cover by changing: `concepts[0].from` → art/a-2x.png; `coverTest.base` → art/a-2x.png

## Carousel chrome zones — failed in 5 of the last 10 posts
- **Last seen:** midday-2026-12-12 — text in the bar/footer zone: The seller set a ₹14  → the carousel overlays the wordmark (top 110 px) and Swipe → (bottom 92 px): no data-t=chrome, nothing in those bands
- **Cleared before** on midday-2026-12-12-cover by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on evening-2026-12-11-cover by changing: `(no spec change: assets, page or engine)`

## Same artist — failed in 5 of the last 10 posts
- **Needs:** a cover on the editor's artwork makes the post ONE artist's series: every slide 2…n−1 `medium: editor-art` in that art's material, light and finish (data made from the material, never a flat chart/riso/CG slide beside it); judged by eye in the review against the art (COVER-PLAYBOOK §7g, editor 2026-12-01)
- **Last seen:** premarket-2026-12-11 — slide(s) 2:photograph of matte-black stone slabs frozen into an ice sheet, 3:photograph: a figure in a visor, in profile, head bowed over a small gold bar, 4:photograph of a cream paper file folder open on a lemon desk, 5:None, 6:None, 7:No
- **Cleared before** on midday-2026-12-11 by changing: `slides[0].chromeColors.brand` → #B3261E; `slides[0].chromeColors.swipe` → #4A5670; `slides[0].chromeColors.wm` → #0E1E3F; `slides[0].motif` → object
- **Cleared before** on premarket-2026-12-11 by changing: `slides[1].component` → data; `slides[1].copy[5]` → GIFT Nifty, the pre-open signal for Nifty, points lower.; `slides[1].layout` → centered-poster; `slides[1].medium` → photo

## Cover typography — failed in 4 of the last 10 posts
- **Last seen:** premarket-2026-12-11 — headline ink needs at least 54 px on each side for the grid crop
- **Cleared before** on postmarket-2026-12-11-cover by changing: `coverTest.base` → studio/posters/postmarket-2026-12-11-cover/assets/seedream/postmarket-2026-12-11; `coverTest.claim` → Banks said no to the Fed.; `coverTest.focal` → bank facade in the main spotlight; `coverTest.gap` → headline sits on dark house above arch, clear of beams
- **Cleared before** on premarket-2026-12-11-cover by changing: `coverTest.artMedium` → photo; `coverTest.language.fresh` → the words sit above the head on still lemon, two lines, the break word in signal; `coverTest.language.kept` → the editor's cracked-visor photograph: same lemon ground, same shallow focus, sa; `coverTest.language.medium` → photo

## No earth / noir — failed in 4 of the last 10 posts
- **Needs:** no earth ground (warm black, espresso, brown, umber, tan, stone) and no noir ground (black, graphite, charcoal) on any slide — editor 2026-12-01: 'remove Earthy Noir bullshit from everywhere'
- **Last seen:** postmarket-2026-12-11 — earth grounds (warm black/espresso/brown/umber/tan/stone) on slides [2, 3, 4, 5, 6, 7, 8]
- **Cleared before** on midday-2026-12-10 by changing: `slides[1].palette.ground` → #FCEEEA; `slides[2].palette.ground` → #F8E5E0; `slides[3].palette.ground` → #FCEEEA; `slides[4].art` → The chart on paper #FFF7F5: one teal line from ₹68.92 up to ₹181.34 with a mint 
- **Cleared before** on evening-2026-12-11 by changing: `slides[0].chromeColors.brand` → #FFFDF6; `slides[0].chromeColors.wm` → #FFFDF6; `slides[0].chromeInk` → light; `slides[0].palette.ground` → #FDF0B8

## Poster cover — failed in 4 of the last 10 posts
- **Needs:** python3 engine/poster.py render <poster> until it passes (for: carousel-cover); put its credits in the caption
- **Last seen:** midday-2026-12-12 — ✗ Carousel chrome zones: text in the bar/footer zone: The seller set a ₹14  → the carousel overlays the wordmark (top 110 px) and Swipe → (bottom 92 px): no data-t=chrome, nothing in those bands
- **Cleared before** on midday-2026-12-12 by changing: `slides[0].chromeColors.brand` → #13284A; `slides[0].title` → Seller set a ₹148 floor. Big funds piled in.; `slides[1].copy[1]` → So the floor is 8.8% below Wednesday's close (calculated).; `slides[2].copy[1]` → They bid 6.74 times the shares in the base sale.
- **Cleared before** on evening-2026-12-11 by changing: `slides[0].chromeColors.brand` → #8B1A1E; `slides[0].chromeColors.wm` → #1F1A1C; `slides[0].chromeInk` → dark

## Follow accent — failed in 4 of the last 10 posts
- **Needs:** "Follow The Rupee Magazine" on slide 3 is a subtle footer (tag size ≤ 48 px, bottom quarter) in the post's contrasting accent, ≥ 3:1 — a nudge, not a CTA (editor 2026-11-27)
- **Last seen:** postmarket-2026-12-11 — slide 3: "Follow The Rupee Magazine" not found on the render
- **Cleared before** on midday-2026-12-11 by changing: `slides[2].chromeColors.brand` → #B3261E; `slides[2].chromeColors.swipe` → #4A5670; `slides[2].chromeColors.wm` → #0E1E3F; `slides[2].chromeInk` → dark
- **Cleared before** on evening-2026-12-11 by changing: `(no spec change: assets, page or engine)`

## Cover motion honest — failed in 3 of the last 10 posts
- **Needs:** `poster.py loop` passed with a named physical action (poster.json motion.action), no cut-out window and no band of the picture sliding as one piece — Seedance first, code only for separate cut-outs (E-090, SHAPES §5)
- **Last seen:** midday-2026-12-12 — seedance · action: The teal paper forklift keeps lifting its steel coil up and lowering it down in one continuous smooth rhythm with no pause, the coil swaying slightly on the forks the whole time, while the small paper price tag on the coi
- **Cleared before** on postmarket-2026-12-09 by changing: `slides[0].clip.from`; `slides[0].clip.src`; `slides[0].clip.to`
- **Cleared before** on premarket-2026-12-10 by changing: `slides[1].copy[0]` → Nifty closed 36.65 points under 26,000.; `slides[1].copy[1]` → Sensex closed at 84,512.45. Wall Street was flat, with the S&P 500 at 7,258.07. ; `slides[1].copy[2]`; `slides[1].heading` → Nifty closed 36.65 points under 26,000.

## No follow arrow — failed in 3 of the last 10 posts
- **Needs:** no drawn arrow or pointer on slide 3 from 2026-11-28 (editor: 'stop showing arrow in 3rd slide now onwards')
- **Last seen:** evening-2026-12-11 — slide 3 declares followPointer
- **Cleared before** on evening-2026-12-10 by changing: `slides[0].chromeColors.brand` → #8A1F6B; `slides[0].chromeColors.swipe` → #5D5470; `slides[0].chromeColors.wm` → #231A33; `slides[2].followPointer`
- **Cleared before** on evening-2026-12-11 by changing: `slides[2].followPointer`

## Follow visible — failed in 3 of the last 10 posts
- **Needs:** "Follow The Rupee Magazine" ("Rupee Mechanics" on posts before 2026-11-30) readable on the rendered follow slides (OCR), not only in carousel.json
- **Last seen:** evening-2026-12-11 — slide 3: "Follow The Rupee Magazine" not visible on the render
- **Cleared before** on evening-2026-12-10 by changing: `slides[0].chromeInk` → dark; `slides[2].followCarrier` → a small paper ticket stub tied to the courier's plum ribbon; `slides[2].followPointer` → the courier's returned scroll, its plum ribbon pointing toward the footer ticket
- **Cleared before** on evening-2026-12-11 by changing: `(no spec change: assets, page or engine)`

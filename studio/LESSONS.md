# Lessons from failed audits — read before you build

Written by `engine/audit_learn.py review` after every audit (editor 2026-12-08). Each lesson is a check that failed in
≥ 3 of the last 10 posts. Before the first render, check your post against each one, and when it fails
try the fix that cleared it before. A lesson retires by itself after it stops failing. Generated: never hand-edit;
the editor's rules stay in PLAYBOOK / AGENTS.md.

## Script rulebook — failed in 10 of the last 10 posts
- **Needs:** studio/SCRIPT-RULEBOOK.md structure
- **Last seen:** midday-2026-12-18 — rulebook: structure map has no `CTA:` line (§1 — hook, lock-in, two body blocks, a rehook, a CTA); rulebook: name the lock-in type — `LOCK-IN (<type>): …`, type one of contrast, double-down, magic-box, objection, proof, transformation (§4);
- **Cleared before** on premarket-2026-12-18 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on premarket-2026-12-18 by changing: `slides[0].title` → Chips surged. Nifty may rise.; `slides[1].dek` → For retail investors: GIFT Nifty, Nifty futures traded abroad, signals a higher ; `slides[2].fact` → Nvidia +11% on 17 Dec (Mint/Reuters); chip stocks extended 2 days of gains.; `slides[3].dek` → For holders of memory-chip stocks and Indian tech investors, Micron's weak outlo

## Cover moves — failed in 10 of the last 10 posts
- **Needs:** slide 1 is the cover loop (`poster.py loop`, clip on slide 1) and ≥ 6% of the frame moves at the peak, ≥ 2.5% on average
- **Last seen:** midday-2026-12-18 — slide 1 is a still
- **Cleared before** on premarket-2026-12-18 by changing: `slides[0].clip.src` → studio/posters/premarket-2026-12-18-cover/loop.mp4; `slides[3].dek` → For memory-chip stock holders, Micron's weak outlook cooled the rally after the ; `slides[6].fact` → Rupee near 92.3 per US dollar on 17 Dec; India-EU FTA signed 16 Dec. Rupee 0.2% 
- **Cleared before** on midday-2026-12-18 by changing: `slides[0].clip.from` → 0; `slides[0].clip.src` → studio/posters/midday-2026-12-18-cover/loop.mp4; `slides[0].clip.to` → 4

## Spacing — failed in 10 of the last 10 posts
- **Needs:** no text blocks overlap; each role pair keeps its minimum (kicker→heading 28, heading→figure 32, figure→caption 12, caption→body 24, list items 16 …) and the same gap on every slide (engine/spacing.py, the spacer agent)
- **Last seen:** midday-2026-12-18 — slide 1: blocks overlap (-6 px) — “18 December 2026 · expla” / “Kotak can buy”
- **Cleared before** on premarket-2026-12-18 by changing: `slides[0].title` → Chips surged. GIFT Nifty is up.; `slides[1].dek` → For retail investors: GIFT Nifty, the Nifty futures traded abroad, signals a hig; `slides[1].fact` → GIFT Nifty 25,781, +0.29% vs previous close 25,706.5 on 18 Dec; Nasdaq 24,353.43; `slides[1].rows[0].name` → GIFT Nifty vs previous close 25,706.5
- **Cleared before** on premarket-2026-12-18 by changing: `slides[2].fact` → Nvidia +11% on 17 Dec (Mint/Reuters); 11% gain, chip stocks extended 2 days of g; `slides[3].who` → memory-chip stock holders; `slides[6].who` → importers and travellers

## Sameness review — failed in 10 of the last 10 posts
- **Needs:** the freshness agent (blind: pictures only) names the elements; the engine maps names to canonical elements; nothing resting comes back
- **Last seen:** midday-2026-12-18 — no sameness.md (freshness agent: review <slug>); no elements recorded (sameness.py record)
- **Cleared before** on midday-2026-12-17 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on midday-2026-12-17 by changing: `(no spec change: assets, page or engine)`

## Header contrast (pixels) — failed in 10 of the last 10 posts
- **Needs:** every colour in the wordmark / count / footer ≥ 3:1 against the pixels behind it (10th percentile)
- **Last seen:** midday-2026-12-18 — 1 “The Rupee Magazi” rgb(255, 255, 255) 1.1:1; 1 “Swipe →” rgb(255, 255, 255) 1.1:1
- **Cleared before** on premarket-2026-12-18 by changing: `slides[0].chromeColors.brand` → #17191E; `slides[0].chromeColors.swipe` → #17191E; `slides[0].chromeColors.wm` → #17191E
- **Cleared before** on midday-2026-12-18 by changing: `slides[0].chromeColors.brand` → #000000; `slides[0].chromeColors.swipe` → #000000; `slides[0].chromeColors.swipeBg` → #FBE3D2; `slides[0].chromeColors.wm` → #000000

## Edition copy — failed in 10 of the last 10 posts
- **Needs:** studio/SLIDE-GRAMMAR.md
- **Last seen:** midday-2026-12-18 — slide 1: name the subject in a short headline; slide 7: name the subject in a short headline; slide 7: missing explanation on render
- **Cleared before** on midday-2026-12-17 by changing: `slides[4].dek` → A bigger share of gold backs each loan when gold falls, so lenders' cushion thin
- **Cleared before** on premarket-2026-12-18 by changing: `slides[0].clip.src` → studio/posters/premarket-2026-12-18-cover/loop.mp4; `slides[3].dek` → For memory-chip stock holders, Micron's weak outlook cooled the rally after the ; `slides[6].fact` → Rupee near 92.3 per US dollar on 17 Dec; India-EU FTA signed 16 Dec. Rupee 0.2% 

## Editor art kept — failed in 9 of the last 10 posts
- **Last seen:** midday-2026-12-18 — coverTest.base (the editor's picture, upscaled with engine/upscale.py) is not a visible <img> in the poster — no code redraw of editor art, photo OR drawing (E-086)  → COVER-PLAYBOOK §7g: keep (the picture + our words) or reimagine (same me
- **Cleared before** on evening-2026-12-17-cover by changing: `html` → poster.html
- **Cleared before** on midday-2026-12-18-cover by changing: `coverTest.base` → /studio/posters/midday-2026-12-18-cover/assets/seedream/midday-2026-12-18-cover-

## Follow on slide 3 — failed in 9 of the last 10 posts
- **Needs:** slide 3 = `signature-follow`: its story text over a second signature art, "Follow The Rupee Magazine" + the post's own follow line (from 2026-11-30, no echo of the last 15 posts), `textOn`, `art`; no arrow from 2026-11-28 (studio/follow/README.md)
- **Last seen:** midday-2026-12-18 — no "Follow The Rupee Magazine" on slide 3; slide 3 has no `art` (the signature background: what it shows and how it complements the slide's text); slide 3 has no `coverEcho` {element, cover, s3, context}: the cover's character / signature o
- **Cleared before** on midday-2026-12-17 by changing: `artShelf.bookmark` → editor-pick:bm-20261207-172447-shots-14; `artShelf.why` → the Rinpa gold-leaf painting whose line is "Gold is a neutral": gold leaf is the; `slides[1].palette.accent` → #7E5B0C; `slides[1].palette.ground` → #F6F5F0
- **Cleared before** on premarket-2026-12-18 by changing: `slides[0].sub` → Micron warned, yet the chip rally runs; the two sounds of one tape.; `slides[1].fact` → GIFT Nifty 25,781, +0.29% vs previous close 25,706.5 (indicative, 18 Dec 6:33 IS; `slides[1].marketMoves.GIFT Nifty.cite`; `slides[1].marketMoves.GIFT Nifty.label`

## Headline + dek — failed in 9 of the last 10 posts
- **Needs:** every headline followed by its dek: 1–2 sentences, ≤ 26 words, ≤ 16 a sentence, a child could repeat it (§2)
- **Last seen:** premarket-2026-12-18 — slide 2: a dek sentence of 19 words (≤ 16: a child reads it in one breath)
- **Cleared before** on premarket-2026-12-18 by changing: `slides[0].chromeColors.brand` → #17191E; `slides[0].chromeColors.swipe` → #17191E; `slides[0].chromeColors.wm` → #17191E
- **Cleared before** on premarket-2026-12-18 by changing: `slides[0].title` → Chips surged. Nifty may rise.; `slides[1].dek` → For retail investors: GIFT Nifty, Nifty futures traded abroad, signals a higher ; `slides[2].fact` → Nvidia +11% on 17 Dec (Mint/Reuters); chip stocks extended 2 days of gains.; `slides[3].dek` → For holders of memory-chip stocks and Indian tech investors, Micron's weak outlo

## Type case — failed in 8 of the last 10 posts
- **Needs:** no ALL-CAPS words (acronyms/tickers ok), no letter-spacing, no uppercase (engine/CAROUSEL.md)
- **Last seen:** premarket-2026-12-18 — 1: 'Chips surged. GIFT Nifty is up.'
- **Cleared before** on premarket-2026-12-18 by changing: `slides[0].dek` → Micron's own outlook fell short after the close, even as chips ran.; `slides[0].sub` → Micron's outlook fell short after the close; the AI trade has two voices.; `slides[1].picture.medium` → glossy 3D product render; `slides[1].rows[0].name` → GIFT Nifty 25,781 vs previous close
- **Cleared before** on premarket-2026-12-18 by changing: `slides[0].title` → Chips surged. Nifty may rise.; `slides[1].dek` → For retail investors: GIFT Nifty, Nifty futures traded abroad, signals a higher ; `slides[2].fact` → Nvidia +11% on 17 Dec (Mint/Reuters); chip stocks extended 2 days of gains.; `slides[3].dek` → For holders of memory-chip stocks and Indian tech investors, Micron's weak outlo

## Type ladder — failed in 8 of the last 10 posts
- **Needs:** only tag 28 / body 44 / heading 96 px + ONE hero size ≥ 118 per slide, measured inside the video slides too (engine/CAROUSEL.md)
- **Last seen:** midday-2026-12-18 — slide 1: 112px 'Kotak can buy 9.99% of I', 34px 'RBI let Kotak Mahindra B'
- **Cleared before** on midday-2026-12-17 by changing: `slides[1].chromeInk` → dark; `slides[2].chromeInk` → dark; `slides[3].chromeInk` → dark; `slides[4].chromeInk` → dark
- **Cleared before** on premarket-2026-12-18 by changing: `slides[0].chromeColors.brand` → #17191E; `slides[0].chromeColors.swipe` → #17191E; `slides[0].chromeColors.wm` → #17191E

## Follow accent — failed in 8 of the last 10 posts
- **Needs:** "Follow The Rupee Magazine" on slide 3 is a subtle footer (tag size ≤ 48 px, bottom quarter) in the post's contrasting accent, ≥ 3:1 — a nudge, not a CTA (editor 2026-11-27)
- **Last seen:** midday-2026-12-18 — slide 3: "Follow The Rupee Magazine" not found on the render
- **Cleared before** on premarket-2026-12-18 by changing: `slides[0].dek` → Micron's own outlook fell short after the close, even as chips ran.; `slides[0].sub` → Micron's outlook fell short after the close; the AI trade has two voices.; `slides[1].picture.medium` → glossy 3D product render; `slides[1].rows[0].name` → GIFT Nifty 25,781 vs previous close
- **Cleared before** on midday-2026-12-18 by changing: `slides[1].palette.accent` → #B83A0E; `slides[1].palette.ground` → #F2F1EC; `slides[2].chromeColors.brand` → #1A3FB0; `slides[2].chromeColors.swipeBg` → #DCE6FA

## Colour plan followed — failed in 8 of the last 10 posts
- **Needs:** build exactly the colorist's color.json slides plan; a change goes back to the colorist (approve), never straight into the slide
- **Last seen:** midday-2026-12-18 — slide 2: no palette.ground; slide 2: no palette.accent; slide 3: no palette.ground; slide 3: no palette.accent; slide 4: no palette.ground; slide 4: no palette.accent; slide 5: no palette.ground; slide 5: no palette.accent; slide 6: no pale
- **Cleared before** on premarket-2026-12-18 by changing: `slides[1].chromeColors.brand` → #A8231A; `slides[1].chromeColors.swipe` → #17191E; `slides[1].chromeColors.swipeBg` → #EDEDE9; `slides[1].chromeColors.wm` → #17191E
- **Cleared before** on midday-2026-12-18 by changing: `slides[1].palette.accent` → #B83A0E; `slides[1].palette.ground` → #F2F1EC; `slides[2].chromeColors.brand` → #1A3FB0; `slides[2].chromeColors.swipeBg` → #DCE6FA

## Carousel chrome zones — failed in 7 of the last 10 posts
- **Last seen:** midday-2026-12-18 — text in the bar/footer zone: RBI let Kotak Mahind  → the carousel overlays the wordmark (top 124 px) and Swipe → (bottom 92 px): no data-t=chrome, nothing in those bands
- **Cleared before** on premarket-2026-12-18-cover by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on midday-2026-12-18-cover by changing: `(no spec change: assets, page or engine)`

## Picture resolution — failed in 7 of the last 10 posts
- **Last seen:** evening-2026-12-17 — option-a.png 1280×1600 shown 1080×1350 (×1.69)  → a small picture is never shown soft: find the high-res original or upscale (python3 engine/upscale.py <file> --min-short <px>) to ≥ its shown size × scale — COVER-PLAYBOOK §7f; data-lowres-o
- **Cleared before** on postmarket-2026-12-17-cover by changing: `coverTest.base` → assets/seedream/option-a-up.png (Seedream 5.5 i2i on the ×4 upscale of the reser; `coverTest.dek` → Two down days, then a flat close; the price worries stayed.; `dek` → Two down days, then a flat close; the price worries stayed.
- **Cleared before** on evening-2026-12-17-cover by changing: `html` → poster.html

## Follow visible — failed in 7 of the last 10 posts
- **Needs:** "Follow The Rupee Magazine" ("Rupee Mechanics" on posts before 2026-11-30) readable on the rendered follow slides (OCR), not only in carousel.json
- **Last seen:** midday-2026-12-18 — slide 3: "Follow The Rupee Magazine" not visible on the render
- **Cleared before** on premarket-2026-12-18 by changing: `slides[1].chromeColors.brand` → #A8231A; `slides[1].chromeColors.swipe` → #17191E; `slides[1].chromeColors.swipeBg` → #EDEDE9; `slides[1].chromeColors.wm` → #17191E
- **Cleared before** on midday-2026-12-18 by changing: `slides[1].palette.accent` → #B83A0E; `slides[1].palette.ground` → #F2F1EC; `slides[2].chromeColors.brand` → #1A3FB0; `slides[2].chromeColors.swipeBg` → #DCE6FA

## Follow slide — failed in 7 of the last 10 posts
- **Needs:** the last slide is a solo `end` slide: from 2026-11-30 its own head + sub tied to THIS story, no echo of the last 15 posts' follow lines or the library (engine/follow.py check; lines.json is inspiration only), "Follow The Rupee Magazine", no figures, ≤ 24 words (studio/follow/README.md)
- **Last seen:** midday-2026-12-18 — figures on the follow slide (it is solo: the numbers stay in the story slides)
- **Cleared before** on postmarket-2026-12-17 by changing: `slides[2].fact` → November CPI inflation was 6.17%, above the RBI's 6% upper tolerance and the 13t; `slides[7].follow` → Follow The Rupee Magazine for the rupee's next move after this close.; `slides[7].line` → Follow The Rupee Magazine for the rupee's next move after this close.
- **Cleared before** on midday-2026-12-17 by changing: `slides[3].items[0]` → Gold worth ₹100 backs a ₹75 loan (illustration).; `slides[3].items[2]` → The loan is now 83% of the gold's value, above its cap.; `slides[4].dek` → A gold fall leaves each loan lenders hold with less backing against the cap.; `slides[6].copy[0]` → Each loan lenders hold rests on the gold pledged for it.

## Plain English — failed in 7 of the last 10 posts
- **Needs:** explainer, proof, data and receipt slides speak in full, specific sentences (studio/SCRIPT-RULEBOOK.md §10)
- **Last seen:** premarket-2026-12-18 — slide 3: not a full sentence: '*Follow The Rupee Magazine for the morni'
- **Cleared before** on postmarket-2026-12-17 by changing: `slides[1].chromeColors.swipeBg` → #F8FAFB; `slides[1].chromeColors.wmBg` → #F8FAFB; `slides[1].dek` → For investors, two falling sessions came first; the index ended near where it be; `slides[1].palette.ground` → #F8FAFB
- **Cleared before** on premarket-2026-12-18 by changing: `slides[2].copy[1]` → Follow The Rupee Magazine for the morning read before the bell.; `slides[7].fact`

## Script words only — failed in 7 of the last 10 posts
- **Needs:** every word on a slide comes from its public fields; briefs (art, artFact, look, motif, note, followCarrier …) never reach the picture (§7)
- **Last seen:** midday-2026-12-18 — slide 3: “Follow The Rupee Magazine — what RBI” is not in the slide's script (heading/dek/kicker/copy/rows/figures/foot) — briefs never reach the picture
- **Cleared before** on midday-2026-12-17 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on midday-2026-12-18 by changing: `slides[2].follow3` → Follow The Rupee Magazine

## Cover typography — failed in 6 of the last 10 posts
- **Last seen:** premarket-2026-12-18 — headline occupies over 32% of the cover height; tighten the copy or type block
- **Cleared before** on premarket-2026-12-18-cover by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on premarket-2026-12-18-cover by changing: `coverTest.claim` → Chips surged. India's up.; `coverTest.world.headline` → Chips surged. India's up.; `title` → Chips surged. India's up.

## Say what happened — failed in 6 of the last 10 posts
- **Needs:** headlines, sub-headlines, rehooks and closers say what happened, never what didn't (editor 2026-11-25, E-048)
- **Last seen:** midday-2026-12-18 — slide 3: 'A filing records a permission, not a purchas'; slide 4: 'Nothing in the letter commits Kotak to buy f'; slide 7: 'For IndusInd Bank shareholders, the next che'
- **Cleared before** on premarket-2026-12-17 by changing: `slides[1].copy[5]` → Indian investors face a lower open.; `slides[2].copy[1]` → US investors saw AMD's share price rise 9.30%, Micron's 7.87%. A report says US ; `slides[2].dek` → US investors saw AMD's share price rise 9.30%, Micron's 7.87%. A report says US ; `slides[4].copy[0]` → Tankers reportedly hit near Hormuz; Brent rises.
- **Cleared before** on evening-2026-12-17 by changing: `slides[0].chromeInk` → dark; `slides[1].chromeInk` → dark; `slides[1].palette.ground` → #E7F0EA; `slides[2].art` → the bull from the cover looking back over its shoulder at a ringed calendar page

## Text on clear ground — failed in 6 of the last 10 posts
- **Needs:** every line ≥ 4.5:1 (headings ≥ 3.0:1) against the pixels behind it, and no busy picture under body text — art never runs under the words (§4)
- **Last seen:** evening-2026-12-17 — slide 5: “exports in 1,850+ catego” 1.71:1 over the picture (≥ 4.5)
- **Cleared before** on midday-2026-12-17 by changing: `slides[0].palette.accent` → #A8301A; `slides[0].palette.ground` → #F6F5F0; `slides[2].followCarrier` → a small outlined azurite tag on the mint ground; `structure.BODY 1` → 3
- **Cleared before** on midday-2026-12-17 by changing: `slides[1].dek` → Gold-loan borrowers depend on gold's price. Gold is 92% of Muthoot's loan book a; `slides[2].dek` → Gold-loan borrowers get a lower cap as the loan grows. RBI caps the loan at a sh

## Grid crop — failed in 6 of the last 10 posts
- **Last seen:** evening-2026-12-17 — 'India's 3 trade de' 56–1036  → the profile grid crops 34 px a side: keep cover text ≥ 54 px (aim 72) from the left/right edges
- **Cleared before** on evening-2026-12-17-cover by changing: `html` → poster.html
- **Cleared before** on midday-2026-12-17-cover by changing: `(no spec change: assets, page or engine)`

## Words per slide — failed in 6 of the last 10 posts
- **Needs:** ≤ 38 a slide (≤ 50 on explainer, data, proof, slide-3 signature-follow, signature-return and body slides), burnt-in copy included; headings ≤ 12
- **Last seen:** premarket-2026-12-18 — 8:line 13w · words/limit per slide 1:12/38 2:0/50 3:19/50 4:0/50 5:0/38 6:0/50 7:0/50 8:23/38
- **Cleared before** on premarket-2026-12-17 by changing: `slides[1].copy[5]` → Indian investors face a lower open.; `slides[2].copy[1]` → US investors saw AMD's share price rise 9.30%, Micron's 7.87%. A report says US ; `slides[2].dek` → US investors saw AMD's share price rise 9.30%, Micron's 7.87%. A report says US ; `slides[4].copy[0]` → Tankers reportedly hit near Hormuz; Brent rises.
- **Cleared before** on postmarket-2026-12-17 by changing: `slides[2].fact` → November CPI inflation was 6.17%, above the RBI's 6% upper tolerance and the 13t; `slides[7].follow` → Follow The Rupee Magazine for the rupee and the next inflation print.; `slides[7].line` → Follow The Rupee Magazine for the rupee and the next inflation print.

## Text contrast — failed in 6 of the last 10 posts
- **Needs:** WCAG AA
- **Last seen:** premarket-2026-12-18 — 1 “The Rupee Magazine” 1.2:1; 1 “Swipe →” 1.2:1
- **Cleared before** on midday-2026-12-17 by changing: `slides[0].chromeColors.swipeBg` → #D4A72C; `slides[0].chromeColors.wmBg` → #F6F5F0
- **Cleared before** on premarket-2026-12-18 by changing: `slides[1].chromeColors.brand` → #A8231A; `slides[1].chromeColors.swipe` → #17191E; `slides[1].chromeColors.swipeBg` → #EDEDE9; `slides[1].chromeColors.wm` → #17191E

## Same artist — failed in 5 of the last 10 posts
- **Needs:** a cover on the editor's artwork makes the post ONE artist's series: every slide 2…n−1 `medium: editor-art` in that art's material, light and finish (data made from the material, never a flat chart/riso/CG slide beside it); judged by eye in the review against the art (COVER-PLAYBOOK §7g, editor 2026-12-01)
- **Last seen:** midday-2026-12-18 — slide(s) 6:photo leave the cover art's medium (stipple ink on stamp paper)
- **Cleared before** on premarket-2026-12-18 by changing: `slides[0].sub` → Micron warned, yet the chip rally runs; the two sounds of one tape.; `slides[1].fact` → GIFT Nifty 25,781, +0.29% vs previous close 25,706.5 (indicative, 18 Dec 6:33 IS; `slides[1].marketMoves.GIFT Nifty.cite`; `slides[1].marketMoves.GIFT Nifty.label`
- **Cleared before** on midday-2026-12-18 by changing: `slides[5].medium` → editor-art; `slides[5].picture.medium` → editor-art

## No earth / noir — failed in 5 of the last 10 posts
- **Needs:** no earth ground (warm black, espresso, brown, umber, tan, stone) and no noir ground (black, graphite, charcoal) on any slide — editor 2026-12-01: 'remove Earthy Noir bullshit from everywhere'
- **Last seen:** midday-2026-12-18 — earth grounds (warm black/espresso/brown/umber/tan/stone) on slides [4, 7]
- **Cleared before** on evening-2026-12-17 by changing: `slides[0].chromeInk` → dark; `slides[1].chromeInk` → dark; `slides[1].palette.ground` → #E7F0EA; `slides[2].art` → the bull from the cover looking back over its shoulder at a ringed calendar page
- **Cleared before** on midday-2026-12-18 by changing: `slides[3].chromeColors.swipeBg` → #F2F1EC; `slides[3].chromeColors.wmBg` → #F2F1EC; `slides[3].palette.ground` → #F2F1EC; `slides[6].chromeColors.swipeBg` → #F2F1EC

## Artwork shelf — failed in 5 of the last 10 posts
- **Needs:** the cover considered the editor's artwork shelf (RM Inbox bookmarks): the one it took, or none and why (COVER-PLAYBOOK §7e)
- **Last seen:** midday-2026-12-18 — no artShelf {bookmark|none, why}: run `schedule.py art auto <date> --slot <edition>` and let the poster-artist choose by fit
- **Cleared before** on evening-2026-12-17 by changing: `artShelf.bookmark` → 20261207-172447-shots-30
- **Cleared before** on midday-2026-12-17 by changing: `artShelf.bookmark` → editor-pick:bm-20261207-172447-shots-14; `artShelf.why` → the Rinpa gold-leaf painting whose line is "Gold is a neutral": gold leaf is the; `slides[1].palette.accent` → #7E5B0C; `slides[1].palette.ground` → #F6F5F0

## Body ≤ 25 words — failed in 4 of the last 10 posts
- **Needs:** under the heading, ≤ 25 words a slide — read at arm's length on a phone (SHAPES §6)
- **Last seen:** midday-2026-12-18 — slide 3: 35, slide 4: 33
- **Cleared before** on evening-2026-12-16 by changing: `slides[2].copy[0]` → After April's tax hike, India's toll is the world's highest.; `slides[2].copy[1]` → STT is the securities transaction tax.
- **Cleared before** on evening-2026-12-17 by changing: `slides[0].chromeInk` → dark; `slides[1].chromeInk` → dark; `slides[1].palette.ground` → #E7F0EA; `slides[2].art` → the bull from the cover looking back over its shoulder at a ringed calendar page

## Cover readability — failed in 4 of the last 10 posts
- **Last seen:** midday-2026-12-18 — local contrast below 4.5:1 on ‘RBI let Kotak Mahindra Bank build the stak’ — move the text off the artwork
- **Cleared before** on midday-2026-12-18-cover by changing: `coverTest.artwork.chose` → bm-20261207-172447-shots-29; `coverTest.artwork.looked` → bm-20261207-172447-shots-29; `coverTest.focal` → the torn top stamp row lifting off the sheet under the red postmark; `coverTest.language.fresh` → the top row of stamps tears off the sheet against the postmark; the headline set
- **Cleared before** on midday-2026-12-18-cover by changing: `(no spec change: assets, page or engine)`

## Paragraphs — failed in 4 of the last 10 posts
- **Needs:** no paragraph past 3 lines: facts go into rows · numbered · bullets (§3)
- **Last seen:** midday-2026-12-18 — slide 3: a 4-line paragraph “Kotak Mahindra Bank applied; I…” (≤ 3: rows · numbered · bullets); slide 7: a 4-line paragraph “A permission becomes a stake o…” (≤ 3: rows · numbered · bullets)
- **Cleared before** on premarket-2026-12-17 by changing: `slides[1].copy[5]` → Indian investors face a lower open.; `slides[2].copy[1]` → US investors saw AMD's share price rise 9.30%, Micron's 7.87%. A report says US ; `slides[2].dek` → US investors saw AMD's share price rise 9.30%, Micron's 7.87%. A report says US ; `slides[4].copy[0]` → Tankers reportedly hit near Hormuz; Brent rises.
- **Cleared before** on premarket-2026-12-18 by changing: `slides[0].chromeColors.brand` → #17191E; `slides[0].chromeColors.swipe` → #17191E; `slides[0].chromeColors.wm` → #17191E

## Writing — failed in 4 of the last 10 posts
- **Needs:** every headline holds a name or a number (no mood metaphors), a figure lives on one slide, 'this/that' points at a named thing, a term is explained by what it did here, never as an '<X> is the …' sentence (editor 2026-12-16, studio/COPY-LESSONS.md, E-105)
- **Last seen:** midday-2026-12-18 — named, one home, no gloss · slide 3: 9.99 % already said on slide 2 — give it one home and say something new; slide 4: 9.99 % already said on slide 2 — give it one home and say something new
- **Cleared before** on midday-2026-12-17 by changing: `slides[3].items[0]` → Gold worth ₹100 backs a ₹75 loan (illustration).; `slides[3].items[2]` → The loan is now 83% of the gold's value, above its cap.; `slides[4].dek` → A gold fall leaves each loan lenders hold with less backing against the cap.; `slides[6].copy[0]` → Each loan lenders hold rests on the gold pledged for it.
- **Cleared before** on premarket-2026-12-18 by changing: `slides[2].fact` → Nvidia +11% on 17 Dec (Mint; ET at least 8.5%); Philadelphia semis index rose ag; `slides[2].rows[1].name` → Philadelphia semis index, second day; `slides[2].rows[1].value` → Up again

## Date label — failed in 3 of the last 10 posts
- **Needs:** pre-market posts show '<D Month> · Open', post-market '<D Month> · Close', on the cover (editor 2026-11-27)
- **Last seen:** premarket-2026-12-18 — cover: no render to read
- **Cleared before** on premarket-2026-12-16 by changing: `slides[1].image` → studio/carousels/premarket-2026-12-16/build/slide-2.png; `slides[1].kicker` → The set-up; `slides[1].leaderFace` → none; `slides[1].medium` → photo
- **Cleared before** on premarket-2026-12-18 by changing: `slides[1].chromeColors.brand` → #A8231A; `slides[1].chromeColors.swipe` → #17191E; `slides[1].chromeColors.swipeBg` → #EDEDE9; `slides[1].chromeColors.wm` → #17191E

## Loop type clear — failed in 3 of the last 10 posts
- **Last seen:** midday-2026-12-18 — type over motion 0.166
- **Cleared before** on premarket-2026-12-16-cover by changing: `motion.review` → pass: right hand opens under the chip, chip tilts, a heat-vapour wisp curls up, 
- **Cleared before** on evening-2026-12-17-cover by changing: `(no spec change: assets, page or engine)`

## Figures cited — failed in 3 of the last 10 posts
- **Last seen:** midday-2026-12-18 — no source: 9.99%  → data-cite on the element, or a facts[] entry {text, cite} (two sources, as in notes.md)
- **Cleared before** on evening-2026-12-16-cover by changing: `coverTest.artMedium` → illustration; `coverTest.base` → assets/a-art.png; `coverTest.language.fresh` → recast as a toll gate: striped boom shuts across the road, red meter-sun behind,; `coverTest.language.kept` → the editor's paper-print texture, cobalt/butter/cream palette and hand-cut shape
- **Cleared before** on midday-2026-12-18-cover by changing: `coverTest.base` → assets/seedream/midday-2026-12-18-cover-a.png; `facts[0].cite` → Business Standard https://www.business-standard.com/companies/news/rbi-allows-ko; `facts[0].text` → RBI letter dated 18 Dec 2026 lets Kotak Mahindra Bank hold up to 9.99% of IndusI

## Business face — failed in 3 of the last 10 posts
- **Needs:** the story names a famous business with public-facing leaders (studio/leaders.json): show a real leader's photo (cover or a slide, from the story's context, any web source, upscaled) — or `leaderFace.none` with a real reason. Never a stand-in scene (cows, a garden keeper) for a story whose leaders are the face (editor 2026-12-11)
- **Last seen:** midday-2026-12-18 — Mahindra, Kotak: photo file or source missing for Uday Kotak
- **Cleared before** on postmarket-2026-12-16 by changing: `acronyms[0]` → EU; `acronyms[1]` → NSE; `acronyms[2]` → BSE; `acronyms[3]` → PSU
- **Cleared before** on postmarket-2026-12-17 by changing: `leaderFace.photo` → assets/leaders/ramdev-x4.png; `slides[0].chromeColors.swipeBg` → #F4BC1C; `slides[0].chromeColors.wmBg` → #F4BC1C; `slides[1].chromeColors.swipeBg` → #FAF1DE

## Reader clarity — failed in 3 of the last 10 posts
- **Needs:** state the event, keep each figure in one place and label the comparison base
- **Last seen:** premarket-2026-12-18 — slide 2: GIFT Nifty: show 25781 and +0.29% vs previous close together
- **Cleared before** on premarket-2026-12-17 by changing: `slides[0].cite` → F1; `slides[0].motif` → signpost; `slides[0].palette.accent` → #F4B223; `slides[0].palette.ground` → #0F5285
- **Cleared before** on premarket-2026-12-17 by changing: `slides[1].copy[5]` → Indian investors face a lower open.; `slides[2].copy[1]` → US investors saw AMD's share price rise 9.30%, Micron's 7.87%. A report says US ; `slides[2].dek` → US investors saw AMD's share price rise 9.30%, Micron's 7.87%. A report says US ; `slides[4].copy[0]` → Tankers reportedly hit near Hormuz; Brent rises.

# Lessons from failed audits — read before you build

Written by `engine/audit_learn.py review` after every audit (editor 2026-12-08). Each lesson is a check that failed in
≥ 3 of the last 10 posts. Before the first render, check your post against each one, and when it fails
try the fix that cleared it before. A lesson retires by itself after it stops failing. Generated: never hand-edit;
the editor's rules stay in PLAYBOOK / AGENTS.md.

## Edition copy — failed in 10 of the last 10 posts
- **Needs:** studio/SLIDE-GRAMMAR.md
- **Last seen:** premarket-2026-12-22 — slide 1: missing explanation on render
- **Cleared before** on premarket-2026-12-22 by changing: `slides[0].chromeColors.brand` → #10242B; `slides[0].chromeColors.swipe` → #10242B; `slides[0].chromeColors.swipeBg` → #BDEBF2; `slides[0].chromeColors.wm` → #10242B
- **Cleared before** on premarket-2026-12-22 by changing: `caption` → India has added to its foreign exchange reserves, while gold is trading near rec; `picks[0].why` → India's foreign exchange reserves indicate how much support is available for the; `picks[1].why` → Global gold prices matter to Indian gold buyers and gold-backed lenders.; `picks[2].why` → Capri's exposure to gold loans makes gold prices relevant to its lending busines

## Sameness review — failed in 10 of the last 10 posts
- **Needs:** the freshness agent (blind: pictures only) names the elements; the engine maps names to canonical elements; nothing resting comes back
- **Last seen:** premarket-2026-12-22 — no sameness.md (freshness agent: review <slug>); measured close to evening-2026-12-11 (top-3 0.754) but the review names nothing they share — look again at slide 03 vs evening-2026-12-11 06
- **Cleared before** on evening-2026-12-21 by changing: `slides[1].copy[0]` → Aercal’s annual sales rose 21.5% in 2025 compared with 2024.; `slides[1].dek` → Aercal’s annual sales rose 21.5% in 2025 compared with 2024.; `slides[1].fact` → 2024 €25.74m and 2025 €31.27m turnover; 21.5% year-on-year growth; `slides[2].copy[0]` → Belrise shares rose against the previous close on 21 December after the deal ann
- **Cleared before** on premarket-2026-12-22 by changing: `leaderFace.person` → Anil Agarwal; `leaderFace.photo` → assets/leader-anil-agarwal.org&utm_campaign=api&utm_content=original; `leaderFace.slide` → 4; `leaderFace.source` → https://en.wikipedia.org/wiki/Anil_Agarwal_(industrialist)

## Type ladder — failed in 9 of the last 10 posts
- **Last seen:** premarket-2026-12-22 — 80px 'Gold slips'; 80px 'abroad,'; 80px 'rupee matters'; 80px 'at home'  → only 28 / 44 / 96 px and ONE hero size ≥ 118 on the cover (the carousel audit fails slide 1 otherwise)
- **Cleared before** on evening-2026-12-21 by changing: `artShelf.bookmark` → 20261207-172447-shots-22; `artShelf.why` → The saved lone-object storm-field photograph anchors the selected reimagined air; `slides[0].chromeColors.brand` → #FF8A4C; `slides[0].chromeColors.swipe` → #F4F2EE
- **Cleared before** on premarket-2026-12-22-cover by changing: `(no spec change: assets, page or engine)`

## Cover moves — failed in 9 of the last 10 posts
- **Needs:** slide 1 is the cover loop (`poster.py loop`, clip on slide 1) and ≥ 6% of the frame moves at the peak, ≥ 2.5% on average
- **Last seen:** evening-2026-12-21 — slide 1 is a still
- **Cleared before** on postmarket-2026-12-18 by changing: `slides[0].clip.from` → 0; `slides[0].clip.src` → studio/posters/postmarket-2026-12-18-cover/loop.mp4; `slides[0].clip.to` → 4
- **Cleared before** on midday-2026-12-19 by changing: `slides[0].clip.src` → studio/posters/midday-2026-12-19-cover/loop.mp4

## Spacing — failed in 9 of the last 10 posts
- **Last seen:** premarket-2026-12-22 — slide 1: tag→heading gap 26 px < 28 — “22 December · Open” → “Gold slips”  → the carousel's Spacing gate on slide 1: no overlaps, tag→heading 28, heading→body 32, hero→body 28, 72 px sides
- **Cleared before** on evening-2026-12-21 by changing: `artShelf.bookmark` → 20261207-172447-shots-22; `artShelf.why` → The saved lone-object storm-field photograph anchors the selected reimagined air; `slides[0].chromeColors.brand` → #FF8A4C; `slides[0].chromeColors.swipe` → #F4F2EE
- **Cleared before** on premarket-2026-12-22-cover by changing: `(no spec change: assets, page or engine)`

## Follow accent — failed in 9 of the last 10 posts
- **Needs:** "Follow The Rupee Magazine" on slide 3 is a subtle footer (tag size ≤ 48 px, bottom quarter) in the post's contrasting accent, ≥ 3:1 — a nudge, not a CTA (editor 2026-11-27)
- **Last seen:** premarket-2026-12-22 — slide 3: "Follow The Rupee Magazine" is in the body colour (ink (142, 31, 122) vs body (90, 31, 102), ΔE 20 < 25) — set it in the post's contrasting accent
- **Cleared before** on midday-2026-12-19 by changing: `slides[0].chromeColors.swipe` → #EEF0F1; `slides[2].follow3` → Follow The Rupee Magazine for how index changes move real stocks.
- **Cleared before** on premarket-2026-12-22 by changing: `(no spec change: assets, page or engine)`

## Follow visible — failed in 9 of the last 10 posts
- **Needs:** "Follow The Rupee Magazine" ("Rupee Mechanics" on posts before 2026-11-30) readable on the rendered follow slides (OCR), not only in carousel.json
- **Last seen:** premarket-2026-12-22 — slide 3: no render to read; slide 8: no render to read
- **Cleared before** on premarket-2026-12-22 by changing: `slides[0].chromeColors.brand` → #10242B; `slides[0].chromeColors.swipe` → #10242B; `slides[0].chromeColors.swipeBg` → #BDEBF2; `slides[0].chromeColors.wm` → #10242B
- **Cleared before** on premarket-2026-12-22 by changing: `(no spec change: assets, page or engine)`

## Header contrast (pixels) — failed in 8 of the last 10 posts
- **Needs:** every colour in the wordmark / count / footer ≥ 3:1 against the pixels behind it (10th percentile)
- **Last seen:** evening-2026-12-21 — 1 “Swipe →” rgb(232, 89, 12) 1.9:1
- **Cleared before** on premarket-2026-12-21 by changing: `slides[0].chromeColors.brand` → #000000; `slides[0].chromeColors.swipe` → #FFFFFF; `slides[0].chromeColors.swipeBg` → #3F6B3A; `slides[0].chromeColors.wm` → #000000
- **Cleared before** on evening-2026-12-21 by changing: `artShelf.bookmark` → 20261207-172447-shots-22; `artShelf.why` → The saved lone-object storm-field photograph anchors the selected reimagined air; `slides[0].chromeColors.brand` → #FF8A4C; `slides[0].chromeColors.swipe` → #F4F2EE

## Follow on slide 3 — failed in 8 of the last 10 posts
- **Needs:** slide 3 = `signature-follow`: its story text over a second signature art, "Follow The Rupee Magazine" + the post's own follow line (from 2026-11-30, no echo of the last 15 posts), `textOn`, `art`; no arrow from 2026-11-28 (studio/follow/README.md)
- **Last seen:** evening-2026-12-21 — slide 3 has no `followCarrier` (the object the "Follow The Rupee Magazine" line sits on or in — a tag, a stamp, a ticket; a plain sentence footer is V-01)
- **Cleared before** on evening-2026-12-19 by changing: `acronyms[0]` → JNPA; `acronyms[1]` → TEU; `acronyms[2]` → DMIC; `acronyms[3]` → IITGNL
- **Cleared before** on evening-2026-12-21 by changing: `artShelf.bookmark` → 20261207-172447-shots-22; `artShelf.why` → The saved lone-object storm-field photograph anchors the selected reimagined air; `slides[0].chromeColors.brand` → #FF8A4C; `slides[0].chromeColors.swipe` → #F4F2EE

## Colour plan followed — failed in 8 of the last 10 posts
- **Needs:** build exactly the colorist's color.json slides plan; a change goes back to the colorist (approve), never straight into the slide
- **Last seen:** premarket-2026-12-22 — slide 2 accent #B3261E ≠ plan #0B6B4F; slide 7 accent #8E1F7A ≠ plan #0B6B4F
- **Cleared before** on premarket-2026-12-21 by changing: `slides[1].dek` → For Nifty investors, technology shares outpaced the broad index.; `slides[1].palette.ground` → #EAF0F2; `slides[1].palette.type` → #0E2433; `slides[2].follow3[0]` → Follow The Rupee Magazine for the next US close and the open it sets.
- **Cleared before** on premarket-2026-12-22 by changing: `slides[1].chromeColors.brand` → #0B6B4F; `slides[1].palette.accent` → #0B6B4F; `slides[3].copy[0]` → Loans backed by gold account for approximately 46–48% of Capri's total loan book; `slides[6].chromeColors.brand` → #0B6B4F

## Headline + dek — failed in 8 of the last 10 posts
- **Needs:** every headline followed by its dek: 1–2 sentences, ≤ 26 words, ≤ 16 a sentence, a child could repeat it (§2)
- **Last seen:** premarket-2026-12-22 — slide 1: the dek “For rupee watchers, India's currency buf” is not on the slide
- **Cleared before** on premarket-2026-12-22 by changing: `slides[0].chromeColors.brand` → #10242B; `slides[0].chromeColors.swipe` → #10242B; `slides[0].chromeColors.swipeBg` → #BDEBF2; `slides[0].chromeColors.wm` → #10242B
- **Cleared before** on premarket-2026-12-22 by changing: `caption` → India has added to its foreign exchange reserves, while gold is trading near rec; `picks[0].why` → India's foreign exchange reserves indicate how much support is available for the; `picks[1].why` → Global gold prices matter to Indian gold buyers and gold-backed lenders.; `picks[2].why` → Capri's exposure to gold loans makes gold prices relevant to its lending busines

## Script rulebook — failed in 7 of the last 10 posts
- **Needs:** studio/SCRIPT-RULEBOOK.md structure
- **Last seen:** evening-2026-12-21 — rulebook: no `## Structure` map above ## Narration (studio/SCRIPT-RULEBOOK.md §9); carousel.json has no `structure` map {component: slide}
- **Cleared before** on evening-2026-12-19 by changing: `acronyms[0]` → JNPA; `acronyms[1]` → TEU; `acronyms[2]` → DMIC; `acronyms[3]` → IITGNL
- **Cleared before** on evening-2026-12-21 by changing: `artShelf.bookmark` → 20261207-172447-shots-22; `artShelf.why` → The saved lone-object storm-field photograph anchors the selected reimagined air; `slides[0].chromeColors.brand` → #FF8A4C; `slides[0].chromeColors.swipe` → #F4F2EE

## Same artist — failed in 6 of the last 10 posts
- **Needs:** a cover on the editor's artwork makes the post ONE artist's series: every slide 2…n−1 `medium: editor-art` in that art's material, light and finish (data made from the material, never a flat chart/riso/CG slide beside it); judged by eye in the review against the art (COVER-PLAYBOOK §7g, editor 2026-12-01)
- **Last seen:** evening-2026-12-21 — slide(s) 2:chart, 5:collage, 6:document leave the cover art's medium (photo)
- **Cleared before** on midday-2026-12-21 by changing: `caption` → 3.7 crore shares become eligible for sale today — and no, that is not a sell ord; `slides[0].medium` → editor-art; `slides[2].chromeColors.brand` → #F2A93B; `slides[2].chromeColors.swipe` → #EEF1DE
- **Cleared before** on evening-2026-12-21 by changing: `artShelf.bookmark` → 20261207-172447-shots-22; `artShelf.why` → The saved lone-object storm-field photograph anchors the selected reimagined air; `slides[0].chromeColors.brand` → #FF8A4C; `slides[0].chromeColors.swipe` → #F4F2EE

## Editor art kept — failed in 6 of the last 10 posts
- **Last seen:** evening-2026-12-21 — coverTest.base (the editor's picture, upscaled with engine/upscale.py) is not a visible <img> in the poster — no code redraw of editor art, photo OR drawing (E-086); reimagine of a photo: the photo must reach the poster as an <img> (coverTe
- **Cleared before** on midday-2026-12-21-cover by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on evening-2026-12-21-cover by changing: `chosenOption` → a; `concepts[0].artworkReference` → studio/editor-assets/evening-2026-12-21/cover-bm-20261207-172447-shots-22-evenin; `concepts[0].beats` → Reimagines the isolated bus in the field as an aircraft fuselage; `concepts[0].coverTest.artMedium` → photo

## Body block — failed in 6 of the last 10 posts
- **Needs:** each body slide declares one block (rows · numbered · bullets · para) with its items; data slides with ≥ 2 figures use rows (§3)
- **Last seen:** premarket-2026-12-22 — slide 4: bullets with 2 items (3–5)
- **Cleared before** on midday-2026-12-21 by changing: `slides[1].seedreamAssets[0]` → studio/carousels/midday-2026-12-21/assets/seedream/slide-2.png; `slides[1].seedreamModel` → dola-seedream-5-5-261028; `slides[1].seedreamReceipt` → studio/carousels/midday-2026-12-21/assets/seedream/slide-2.seedream.json; `slides[1].seedreamRef` → studio/posters/midday-2026-12-21-cover/poster.png
- **Cleared before** on premarket-2026-12-22 by changing: `caption` → India has added to its foreign exchange reserves, while gold is trading near rec; `picks[0].why` → India's foreign exchange reserves indicate how much support is available for the; `picks[1].why` → Global gold prices matter to Indian gold buyers and gold-backed lenders.; `picks[2].why` → Capri's exposure to gold loans makes gold prices relevant to its lending busines

## Words per slide — failed in 5 of the last 10 posts
- **Needs:** ≤ 38 a slide (≤ 50 on explainer, data, proof, slide-3 signature-follow, signature-return and body slides), burnt-in copy included; headings ≤ 12
- **Last seen:** premarket-2026-12-22 — 3:line 13w · words/limit per slide 1:18/38 2:16/38 3:22/50 4:8/38 5:18/50 6:24/50 7:6/38 8:18/38
- **Cleared before** on premarket-2026-12-22 by changing: `slides[2].line` → Follow The Rupee Magazine for more on gold prices.
- **Cleared before** on premarket-2026-12-22 by changing: `caption` → Gold gets cheaper abroad, but what happens to the Indian companies lending money; `picks[0].why` → Weak global gold prices could affect Indian gold holdings and lenders.; `picks[1].why` → Foreign exchange reserves matter for the rupee and domestic gold prices.; `picks[2].why` → Capri Global's gold-loan exposure makes gold prices relevant to its shareholders

## Reader clarity — failed in 5 of the last 10 posts
- **Needs:** state the event, keep each figure in one place and label the comparison base
- **Last seen:** premarket-2026-12-22 — slide 2: GIFT Nifty: supply a cited marketMoves row
- **Cleared before** on midday-2026-12-19 by changing: `artShelf.bookmark` → 20261128-191440-shots-34; `artShelf.why` → editor's note on it: a CEO caricature for a news item; Vedanta has a public-faci; `slides[1].palette.accent` → #A3140E; `slides[1].palette.ground` → #CDD3D8
- **Cleared before** on premarket-2026-12-22 by changing: `caption` → What connects cheaper gold, a lending company and your morning market watch? Ind; `picks[0].key` → F11; `picks[0].why` → Foreign currency reserves matter for the rupee and companies buying goods from a; `picks[1].key` → F12

## Writing — failed in 5 of the last 10 posts
- **Needs:** every headline holds a name or a number (no mood metaphors), a figure lives on one slide, 'this/that' points at a named thing, a term is explained by what it did here, never as an '<X> is the …' sentence (editor 2026-12-16, studio/COPY-LESSONS.md, E-105)
- **Last seen:** premarket-2026-12-22 — named, one home, no gloss · slide 4: ‘Gold loans are loans where customers pledge gold as sec’ is a standalone definition — explain gold loan by what it did in this story, or write the plain words instead
- **Cleared before** on premarket-2026-12-22 by changing: `caption` → What connects cheaper gold, a lending company and your morning market watch? Ind; `picks[0].key` → F11; `picks[0].why` → Foreign currency reserves matter for the rupee and companies buying goods from a; `picks[1].key` → F12
- **Cleared before** on premarket-2026-12-22 by changing: `slides[3].copy[0]` → Gold loans account for approximately 46–48% of Capri's total loan book.

## Say what happened — failed in 5 of the last 10 posts
- **Needs:** headlines, sub-headlines, rehooks and closers say what happened, never what didn't (editor 2026-11-25, E-048)
- **Last seen:** midday-2026-12-21 — slide 3: 'Founders and employees of newly listed firms'; slide 5: 'Market watchers estimated $94bn in eligible '
- **Cleared before** on midday-2026-12-19 by changing: `slides[0].dek` → Index-fund weight is not a view on price. Nuvama sees $320 million of buying.; `slides[1].dek` → It listed on 15 June; the fall is measured from a 31 December 2025 reference pri; `slides[4].bullets[2]` → Vedanta's own buyback, with its board meeting on 22 December, is a separate even; `slides[6].copy[2]` → Also ahead: the FTSE Russell inclusion date.
- **Cleared before** on evening-2026-12-19 by changing: `slides[0].dek` → Dmic iitgnl awarded Essar Ports its first inland hub — 769 acres at Dadri, Great; `slides[0].sub` → Dmic iitgnl awarded Essar Ports its first inland hub — 769 acres at Dadri, Great; `slides[0].title` → Essar Ports won the Dadri hub contract; `slides[1].copy[0]` → Essar Ports links the Dadri hub by rail to the jnpa, Mundra, Kandla and Pipavav 

## Cover readability — failed in 4 of the last 10 posts
- **Last seen:** premarket-2026-12-21 — local contrast below 4.5:1 on ‘their rally on Friday.’ — move the text off the artwork
- **Cleared before** on evening-2026-12-19-cover by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on premarket-2026-12-21-cover by changing: `(no spec change: assets, page or engine)`

## Carousel chrome zones — failed in 4 of the last 10 posts
- **Last seen:** evening-2026-12-19 — text in the bar/footer zone: Essar Ports gets a l  → the carousel overlays the wordmark (top 124 px) and Swipe → (bottom 92 px): no data-t=chrome, nothing in those bands
- **Cleared before** on midday-2026-12-19-cover by changing: `dek` → Index-fund weight is not a view on price. Nuvama sees $320 million of buying.; `facts[0].cite` → NSE market data 2026; story notes.md; `facts[0].text` → 33%; `facts[1].cite` → Nuvama estimate; story notes.md
- **Cleared before** on evening-2026-12-19-cover by changing: `(no spec change: assets, page or engine)`

## Text contrast — failed in 4 of the last 10 posts
- **Needs:** WCAG AA
- **Last seen:** midday-2026-12-21 — 8 “The Rupee Magazine” 1.3:1
- **Cleared before** on midday-2026-12-19 by changing: `slides[0].chromeColors.swipe` → #111214; `slides[2].bullets[2]` → **Since listing:** the stock is down, and an index fund must still buy it.; `slides[5].copy[1]` → The 35% is the fall from the 52-week high of ₹537 to Friday's close.
- **Cleared before** on evening-2026-12-19 by changing: `slides[0].chromeColors.brand` → #000000; `slides[0].chromeColors.swipe` → #000000; `slides[0].chromeColors.swipeBg` → #F3EEE2; `slides[0].chromeColors.wm` → #000000

## Slide size — failed in 4 of the last 10 posts
- **Needs:** every slide the cover's size: 1080×1350 portrait 4:5 (editor 2026-11-27)
- **Last seen:** premarket-2026-12-22 — slide 1: no render; slide 2: no render; slide 3: no render; slide 4: no render; slide 5: no render; slide 6: no render; slide 7: no render; slide 8: no render
- **Cleared before** on evening-2026-12-19 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on premarket-2026-12-22 by changing: `(no spec change: assets, page or engine)`

## Plain English — failed in 4 of the last 10 posts
- **Needs:** explainer, proof, data and receipt slides speak in full, specific sentences (studio/SCRIPT-RULEBOOK.md §10)
- **Last seen:** premarket-2026-12-22 — slide 2: % of what? 'Gift Nifty was at 25,494.00, +0.02% vs p'
- **Cleared before** on midday-2026-12-19 by changing: `slides[0].chromeColors.swipe` → #111214; `slides[2].bullets[2]` → **Since listing:** the stock is down, and an index fund must still buy it.; `slides[5].copy[1]` → The 35% is the fall from the 52-week high of ₹537 to Friday's close.
- **Cleared before** on premarket-2026-12-22 by changing: `caption` → India has added to its foreign exchange reserves, while gold is trading near rec; `picks[0].why` → India's foreign exchange reserves indicate how much support is available for the; `picks[1].why` → Global gold prices matter to Indian gold buyers and gold-backed lenders.; `picks[2].why` → Capri's exposure to gold loans makes gold prices relevant to its lending busines

## Poster cover — failed in 4 of the last 10 posts
- **Needs:** python3 engine/poster.py render <poster> until it passes (for: carousel-cover); put its credits in the caption
- **Last seen:** midday-2026-12-21 — credit not in the caption: art; type
- **Cleared before** on premarket-2026-12-18 by changing: `slides[0].title` → Chips surged. India's up.
- **Cleared before** on postmarket-2026-12-18 by changing: `(no spec change: assets, page or engine)`

## Body ≤ 25 words — failed in 4 of the last 10 posts
- **Needs:** under the heading, ≤ 25 words a slide — read at arm's length on a phone (SHAPES §6)
- **Last seen:** midday-2026-12-21 — slide 5: 34
- **Cleared before** on midday-2026-12-19 by changing: `artShelf.bookmark` → 20261128-191440-shots-34; `artShelf.why` → editor's note on it: a CEO caricature for a news item; Vedanta has a public-faci; `slides[1].palette.accent` → #A3140E; `slides[1].palette.ground` → #CDD3D8
- **Cleared before** on midday-2026-12-21 by changing: `caption` → 3.7 crore shares become eligible for sale today — and no, that is not a sell ord; `slides[0].medium` → editor-art; `slides[2].chromeColors.brand` → #F2A93B; `slides[2].chromeColors.swipe` → #EEF1DE

## Artwork shelf — failed in 4 of the last 10 posts
- **Needs:** the cover considered the editor's artwork shelf (RM Inbox bookmarks): the one it took, or none and why (COVER-PLAYBOOK §7e)
- **Last seen:** evening-2026-12-21 — no artShelf {bookmark|none, why}: run `schedule.py art auto <date> --slot <edition>` and let the poster-artist choose by fit
- **Cleared before** on midday-2026-12-19 by changing: `artShelf.bookmark` → 20261128-191440-shots-34; `artShelf.why` → editor's note on it: a CEO caricature for a news item; Vedanta has a public-faci; `slides[1].palette.accent` → #A3140E; `slides[1].palette.ground` → #CDD3D8
- **Cleared before** on evening-2026-12-21 by changing: `artShelf.bookmark` → 20261207-172447-shots-22; `artShelf.why` → The saved lone-object storm-field photograph anchors the selected reimagined air; `slides[0].chromeColors.brand` → #FF8A4C; `slides[0].chromeColors.swipe` → #F4F2EE

## Follow slide — failed in 4 of the last 10 posts
- **Needs:** the last slide is a solo `end` slide: from 2026-11-30 its own head + sub tied to THIS story, no echo of the last 15 posts' follow lines or the library (engine/follow.py check; lines.json is inspiration only), "Follow The Rupee Magazine", no figures, ≤ 24 words (studio/follow/README.md)
- **Last seen:** midday-2026-12-21 — figures on the follow slide (it is solo: the numbers stay in the story slides)
- **Cleared before** on evening-2026-12-19 by changing: `acronyms[0]` → JNPA; `acronyms[1]` → TEU; `acronyms[2]` → DMIC; `acronyms[3]` → IITGNL
- **Cleared before** on midday-2026-12-21 by changing: `slides[7].line` → Follow The Rupee Magazine — dates first, rumours never.

## Type case — failed in 3 of the last 10 posts
- **Needs:** no ALL-CAPS words (acronyms/tickers ok), no letter-spacing, no uppercase (engine/CAROUSEL.md)
- **Last seen:** midday-2026-12-19 — 8: 'Vedanta Aluminium joins a FTSE Russell i'; 7: 'Also ahead: the FTSE Russell inclusion d'; 8: 'Vedanta Aluminium joins a FTSE Russell i'
- **Cleared before** on premarket-2026-12-18 by changing: `slides[0].dek` → Micron's own outlook fell short after the close, even as chips ran.; `slides[0].sub` → Micron's outlook fell short after the close; the AI trade has two voices.; `slides[1].picture.medium` → glossy 3D product render; `slides[1].rows[0].name` → GIFT Nifty 25,781 vs previous close
- **Cleared before** on premarket-2026-12-18 by changing: `slides[0].title` → Chips surged. Nifty may rise.; `slides[1].dek` → For retail investors: GIFT Nifty, Nifty futures traded abroad, signals a higher ; `slides[2].fact` → Nvidia +11% on 17 Dec (Mint/Reuters); chip stocks extended 2 days of gains.; `slides[3].dek` → For holders of memory-chip stocks and Indian tech investors, Micron's weak outlo

## Paragraphs — failed in 3 of the last 10 posts
- **Needs:** no paragraph past 3 lines: facts go into rows · numbered · bullets (§3)
- **Last seen:** midday-2026-12-19 — slide 1: a 4-line paragraph “Index-fund weight is not a vie…” (≤ 3: rows · numbered · bullets)
- **Cleared before** on midday-2026-12-19 by changing: `artShelf.bookmark` → 20261128-191440-shots-34; `artShelf.why` → editor's note on it: a CEO caricature for a news item; Vedanta has a public-faci; `slides[1].palette.accent` → #A3140E; `slides[1].palette.ground` → #CDD3D8
- **Cleared before** on midday-2026-12-19 by changing: `slides[0].dek` → Index-fund weight is not a view on price. Nuvama sees $320 million of buying.; `slides[1].dek` → It listed on 15 June; the fall is measured from a 31 December 2025 reference pri; `slides[4].bullets[2]` → Vedanta's own buyback, with its board meeting on 22 December, is a separate even; `slides[6].copy[2]` → Also ahead: the FTSE Russell inclusion date.

## Date label — failed in 3 of the last 10 posts
- **Needs:** pre-market posts show '<D Month> · Open', post-market '<D Month> · Close', on the cover (editor 2026-11-27)
- **Last seen:** premarket-2026-12-22 — cover: no render to read
- **Cleared before** on postmarket-2026-12-18 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on premarket-2026-12-22 by changing: `(no spec change: assets, page or engine)`

## Figures cited — failed in 3 of the last 10 posts
- **Last seen:** midday-2026-12-19 — no source: 33%, $320  → data-cite on the element, or a facts[] entry {text, cite} (two sources, as in notes.md)
- **Cleared before** on postmarket-2026-12-18-cover by changing: `facts[0].cite[0]` → https://nsearchives.nseindia.com/content/indices/ind_close_all_18122026.csv; `facts[0].cite[1]` → https://query1.finance.yahoo.com/v8/finance/chart/%5ENSEI; `facts[0].text` → Nifty 50 +0.27% on Friday (25,728.55); `facts[1].cite[0]` → https://nsearchives.nseindia.com/content/indices/ind_close_all_18122026.csv
- **Cleared before** on midday-2026-12-19-cover by changing: `dek` → Index-fund weight is not a view on price. Nuvama sees $320 million of buying.; `facts[0].cite` → NSE market data 2026; story notes.md; `facts[0].text` → 33%; `facts[1].cite` → Nuvama estimate; story notes.md

## Business face — failed in 3 of the last 10 posts
- **Needs:** the story names a famous business with public-facing leaders (studio/leaders.json): show a real leader's photo (cover or a slide, from the story's context, any web source, upscaled) — or `leaderFace.none` with a real reason. Never a stand-in scene (cows, a garden keeper) for a story whose leaders are the face (editor 2026-12-11)
- **Last seen:** premarket-2026-12-22 — Vedanta: leaderFace {person, slide, photo (file in the post's assets/), source URL} — or a list / {people: [...]} for several faces — missing
- **Cleared before** on postmarket-2026-12-18 by changing: `leaderFace.none` → Market wrap: the story is Friday's close across Nifty, Sensex and Bank Nifty, no; `slides[1].medium` → editor-art; `slides[3].medium` → editor-art; `slides[4].medium` → editor-art
- **Cleared before** on premarket-2026-12-22 by changing: `leaderFace.person` → Anil Agarwal; `leaderFace.photo` → assets/leader-anil-agarwal.org&utm_campaign=api&utm_content=original; `leaderFace.slide` → 4; `leaderFace.source` → https://en.wikipedia.org/wiki/Anil_Agarwal_(industrialist)

## No earth / noir — failed in 3 of the last 10 posts
- **Needs:** no earth ground (warm black, espresso, brown, umber, tan, stone) and no noir ground (black, graphite, charcoal) on any slide — editor 2026-12-01: 'remove Earthy Noir bullshit from everywhere'
- **Last seen:** evening-2026-12-21 — noir grounds (black/graphite/charcoal) on slides [3, 5, 8]
- **Cleared before** on midday-2026-12-18 by changing: `slides[3].chromeColors.swipeBg` → #F2F1EC; `slides[3].chromeColors.wmBg` → #F2F1EC; `slides[3].palette.ground` → #F2F1EC; `slides[6].chromeColors.swipeBg` → #F2F1EC
- **Cleared before** on evening-2026-12-19 by changing: `slides[0].palette.accent` → #9E2F22; `slides[0].palette.ground` → #DDE7E9; `slides[1].textOn`; `slides[2].textOn`

## Picture plan — failed in 3 of the last 10 posts
- **Needs:** every slide 2…n−1 declares picture {subject, kind, why}; metaphors only on the cover, slide 3 and the wild; no subject twice (§5)
- **Last seen:** premarket-2026-12-22 — slide 3: `picture` {subject, kind (document|leader|literal|market|metaphor|place|product), why} missing; slide 5: a metaphor picture on a body slide — body slides show the real thing (the market, the company, the place, the leader); slide 6
- **Cleared before** on premarket-2026-12-21 by changing: `slides[1].dek` → For Nifty investors, technology shares outpaced the broad index.; `slides[1].palette.ground` → #EAF0F2; `slides[1].palette.type` → #0E2433; `slides[2].follow3[0]` → Follow The Rupee Magazine for the next US close and the open it sets.
- **Cleared before** on premarket-2026-12-22 by changing: `caption` → Gold gets cheaper abroad, but what happens to the Indian companies lending money; `picks[0].why` → Weak global gold prices could affect Indian gold holdings and lenders.; `picks[1].why` → Foreign exchange reserves matter for the rupee and domestic gold prices.; `picks[2].why` → Capri Global's gold-loan exposure makes gold prices relevant to its shareholders

## Audit read every slide — failed in 3 of the last 10 posts
- **Needs:** a gate that reads nothing fails instead of passing (E-060)
- **Last seen:** premarket-2026-12-22 — slide 2: copy[] but no text measured on its page; slide 3: copy[] but no text measured on its page; slide 4: copy[] but no text measured on its page; slide 5: copy[] but no text measured on its page; slide 6: copy[] but no text measured on 
- **Cleared before** on midday-2026-12-21 by changing: `caption` → 3.7 crore shares become eligible for sale today — and no, that is not a sell ord; `slides[0].medium` → editor-art; `slides[2].chromeColors.brand` → #F2A93B; `slides[2].chromeColors.swipe` → #EEF1DE
- **Cleared before** on premarket-2026-12-22 by changing: `slides[1].art` → A single gold bar resting on two paper currency notes, one crisp and flat, one g; `slides[1].blockFixed` → True; `slides[1].builtBy` → slide_build; `slides[1].chromeBy` → engine-pixels

## Artwork 60/40 — failed in 3 of the last 10 posts
- **Needs:** ≥ 60 % of the last 10 posts take the editor's artwork; the rest are our own but inspired by it; coverTest.artwork {offered, chose, why, taste} (COVER-PLAYBOOK §7e)
- **Last seen:** premarket-2026-12-22 — our own cover must still draw on the editor's taste: coverTest.artwork.taste {from: [1–3 bookmark ids], took: what you took}
- **Cleared before** on evening-2026-12-19 by changing: `editorOverrides.coverCopy` → Editor-expanded repair (2026-12-20, build-20261220-000148): dek names the award ; `slides[0].copy[0]` → Essar Ports gets a letter of award from DMIC IITGNL, Greater Noida's developer. ; `slides[0].coverTest.artwork.chose` → bm-20261128-191440-shots-16-evening-2026-12-19; `slides[0].coverTest.artwork.offered` → 78
- **Cleared before** on premarket-2026-12-22 by changing: `caption` → What connects cheaper gold, a lending company and your morning market watch? Ind; `picks[0].key` → F11; `picks[0].why` → Foreign currency reserves matter for the rupee and companies buying goods from a; `picks[1].key` → F12

## Picture resolution — failed in 3 of the last 10 posts
- **Last seen:** evening-2026-12-21 — option-a.png 1280×1600 shown 1080×1350 (×1.69)  → a small picture is never shown soft: find the high-res original or upscale (python3 engine/upscale.py <file> --min-short <px>) to ≥ its shown size × scale — COVER-PLAYBOOK §7f; data-lowres-o
- **Cleared before** on midday-2026-12-21-cover by changing: `coverTest.base` → studio/posters/midday-2026-12-21-cover/assets/option-a-base.png; `seedreamAsset` → studio/posters/midday-2026-12-21-cover/assets/option-a-base.png
- **Cleared before** on evening-2026-12-21-cover by changing: `chosenOption` → a; `concepts[0].artworkReference` → studio/editor-assets/evening-2026-12-21/cover-bm-20261207-172447-shots-22-evenin; `concepts[0].beats` → Reimagines the isolated bus in the field as an aircraft fuselage; `concepts[0].coverTest.artMedium` → photo

## Closes on the follow slide — failed in 3 of the last 10 posts
- **Needs:** the last slide is the solo follow slide (`end` + `follow`); the closing slide is second-last
- **Last seen:** premarket-2026-12-22 — end
- **Cleared before** on evening-2026-12-19 by changing: `slides[1].chromeColors.swipeBg` → #DDE7E9; `slides[1].chromeColors.wmBg` → #DDE7E9; `slides[1].palette.ground` → #DDE7E9; `slides[2].chromeColors.swipeBg` → #DDE7E9
- **Cleared before** on premarket-2026-12-22 by changing: `caption` → Gold gets cheaper abroad, but what happens to the Indian companies lending money; `picks[0].why` → Weak global gold prices could affect Indian gold holdings and lenders.; `picks[1].why` → Foreign exchange reserves matter for the rupee and domestic gold prices.; `picks[2].why` → Capri Global's gold-loan exposure makes gold prices relevant to its shareholders

# Lessons from failed audits — read before you build

Written by `engine/audit_learn.py review` after every audit (editor 2026-12-08). Each lesson is a check that failed in
≥ 3 of the last 10 posts. Before the first render, check your post against each one, and when it fails
try the fix that cleared it before. A lesson retires by itself after it stops failing. Generated: never hand-edit;
the editor's rules stay in PLAYBOOK / AGENTS.md.

## Script rulebook — failed in 10 of the last 10 posts
- **Needs:** studio/SCRIPT-RULEBOOK.md structure
- **Last seen:** midday-2026-12-19 — rulebook: the `REHOOK 1` sentence isn't in the narration word for word: “Nuvama's $320 million is an estimate, not a disclosed number”; rulebook: the `REHOOK 2` sentence isn't in the narration word for word: “The stock sits 35% below its Ju
- **Cleared before** on premarket-2026-12-18 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on premarket-2026-12-18 by changing: `slides[0].title` → Chips surged. Nifty may rise.; `slides[1].dek` → For retail investors: GIFT Nifty, Nifty futures traded abroad, signals a higher ; `slides[2].fact` → Nvidia +11% on 17 Dec (Mint/Reuters); chip stocks extended 2 days of gains.; `slides[3].dek` → For holders of memory-chip stocks and Indian tech investors, Micron's weak outlo

## Cover moves — failed in 10 of the last 10 posts
- **Needs:** slide 1 is the cover loop (`poster.py loop`, clip on slide 1) and ≥ 6% of the frame moves at the peak, ≥ 2.5% on average
- **Last seen:** midday-2026-12-19 — slide 1 is a still
- **Cleared before** on postmarket-2026-12-18 by changing: `slides[0].clip.from` → 0; `slides[0].clip.src` → studio/posters/postmarket-2026-12-18-cover/loop.mp4; `slides[0].clip.to` → 4
- **Cleared before** on midday-2026-12-19 by changing: `slides[0].clip.src` → studio/posters/midday-2026-12-19-cover/loop.mp4

## Edition copy — failed in 10 of the last 10 posts
- **Needs:** studio/SLIDE-GRAMMAR.md
- **Last seen:** midday-2026-12-19 — slide 2: numbers outside fact ['15', '2025', '31']; slide 2: comparison labels or bar widths differ from rows; slide 3: name the affected group (who) in the headline, dek or copy; slide 4: name the affected group (who) in the headline, dek 
- **Cleared before** on midday-2026-12-17 by changing: `slides[4].dek` → A bigger share of gold backs each loan when gold falls, so lenders' cushion thin
- **Cleared before** on premarket-2026-12-18 by changing: `slides[0].clip.src` → studio/posters/premarket-2026-12-18-cover/loop.mp4; `slides[3].dek` → For memory-chip stock holders, Micron's weak outlook cooled the rally after the ; `slides[6].fact` → Rupee near 92.3 per US dollar on 17 Dec; India-EU FTA signed 16 Dec. Rupee 0.2% 

## Follow on slide 3 — failed in 10 of the last 10 posts
- **Needs:** slide 3 = `signature-follow`: its story text over a second signature art, "Follow The Rupee Magazine" + the post's own follow line (from 2026-11-30, no echo of the last 15 posts), `textOn`, `art`; no arrow from 2026-11-28 (studio/follow/README.md)
- **Last seen:** midday-2026-12-19 — slide 3 has no `followCarrier` (the object the "Follow The Rupee Magazine" line sits on or in — a tag, a stamp, a ticket; a plain sentence footer is V-01)
- **Cleared before** on premarket-2026-12-18 by changing: `slides[0].sub` → Micron warned, yet the chip rally runs; the two sounds of one tape.; `slides[1].fact` → GIFT Nifty 25,781, +0.29% vs previous close 25,706.5 (indicative, 18 Dec 6:33 IS; `slides[1].marketMoves.GIFT Nifty.cite`; `slides[1].marketMoves.GIFT Nifty.label`
- **Cleared before** on postmarket-2026-12-18 by changing: `slides[2].dek` → If you hold IT stocks: the IT sector ended a six-day slide and helped the Nifty ; `slides[2].line` → Follow The Rupee Magazine to see which sector turns next after a week like this.

## Sameness review — failed in 10 of the last 10 posts
- **Needs:** the freshness agent (blind: pictures only) names the elements; the engine maps names to canonical elements; nothing resting comes back
- **Last seen:** midday-2026-12-19 — review is older than the latest render — review again
- **Cleared before** on midday-2026-12-17 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on postmarket-2026-12-18 by changing: `slides[1].heading` → Indian stock investors: Nifty 50 and Nifty Bank rose Friday; `slides[1].marketMoves.Sensex.cite`; `slides[1].marketMoves.Sensex.open`; `slides[1].marketMoves.Sensex.value`

## Header contrast (pixels) — failed in 9 of the last 10 posts
- **Needs:** every colour in the wordmark / count / footer ≥ 3:1 against the pixels behind it (10th percentile)
- **Last seen:** midday-2026-12-19 — 1 “Swipe →” rgb(29, 80, 120) 1.1:1
- **Cleared before** on midday-2026-12-19 by changing: `slides[0].chromeColors.brand` → #000000; `slides[0].chromeColors.swipe` → #000000; `slides[0].chromeColors.swipeBg` → #CDD3D8; `slides[0].chromeColors.wm` → #000000
- **Cleared before** on midday-2026-12-19 by changing: `(no spec change: assets, page or engine)`

## Spacing — failed in 9 of the last 10 posts
- **Needs:** no text blocks overlap; each role pair keeps its minimum (kicker→heading 28, heading→figure 32, figure→caption 12, caption→body 24, list items 16 …) and the same gap on every slide (engine/spacing.py, the spacer agent)
- **Last seen:** midday-2026-12-19 — slide 1: text outside the safe area (72–1020 px of 1080) — “Vedanta fell 33%.”: rewrap or shorten
- **Cleared before** on postmarket-2026-12-18 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on postmarket-2026-12-18 by changing: `(no spec change: assets, page or engine)`

## Headline + dek — failed in 9 of the last 10 posts
- **Needs:** every headline followed by its dek: 1–2 sentences, ≤ 26 words, ≤ 16 a sentence, a child could repeat it (§2)
- **Last seen:** midday-2026-12-19 — slide 1: the dek “FTSE Russell is adding it to a global in” is not on the slide
- **Cleared before** on postmarket-2026-12-18 by changing: `slides[2].dek` → If you hold IT stocks: the sector ended a six-day slide and lifted the Nifty 50.; `slides[2].heading` → Nifty IT stocks rose for the first time in seven sessions; `slides[4].dek` → Investors who bought at the ₹127 IPO price saw ₹178.07 at day one's close.
- **Cleared before** on midday-2026-12-19 by changing: `slides[0].dek` → Index-fund weight is not a view on price. Nuvama sees $320 million of buying.; `slides[1].dek` → It listed on 15 June; the fall is measured from a 31 December 2025 reference pri; `slides[4].bullets[2]` → Vedanta's own buyback, with its board meeting on 22 December, is a separate even; `slides[6].copy[2]` → Also ahead: the FTSE Russell inclusion date.

## Follow accent — failed in 8 of the last 10 posts
- **Needs:** "Follow The Rupee Magazine" on slide 3 is a subtle footer (tag size ≤ 48 px, bottom quarter) in the post's contrasting accent, ≥ 3:1 — a nudge, not a CTA (editor 2026-11-27)
- **Last seen:** midday-2026-12-19 — slide 3: "Follow The Rupee Magazine" not found on the render
- **Cleared before** on postmarket-2026-12-18 by changing: `slides[3].chromeColors.brand` → #0F6E5C; `slides[3].chromeColors.swipeBg` → #E2F2EE; `slides[3].chromeColors.wmBg` → #E2F2EE; `slides[4].chromeColors.brand` → #0F6E5C
- **Cleared before** on midday-2026-12-19 by changing: `slides[0].chromeColors.swipe` → #EEF0F1; `slides[2].follow3` → Follow The Rupee Magazine for how index changes move real stocks.

## Colour plan followed — failed in 8 of the last 10 posts
- **Needs:** build exactly the colorist's color.json slides plan; a change goes back to the colorist (approve), never straight into the slide
- **Last seen:** midday-2026-12-19 — slide 2: no palette.ground; slide 2: no palette.accent; slide 3: no palette.ground; slide 3: no palette.accent; slide 4: no palette.ground; slide 4: no palette.accent; slide 5: no palette.ground; slide 5: no palette.accent; slide 6: no pale
- **Cleared before** on postmarket-2026-12-18 by changing: `slides[1].palette.accent` → #AE3426; `slides[1].palette.ground` → #F9FAFC; `slides[2].palette.accent` → #0F6E5C; `slides[2].palette.ground` → #EEE8F6
- **Cleared before** on midday-2026-12-19 by changing: `artShelf.bookmark` → 20261128-191440-shots-34; `artShelf.why` → editor's note on it: a CEO caricature for a news item; Vedanta has a public-faci; `slides[1].palette.accent` → #A3140E; `slides[1].palette.ground` → #CDD3D8

## Editor art kept — failed in 7 of the last 10 posts
- **Last seen:** midday-2026-12-19 — coverTest.base (the editor's picture, upscaled with engine/upscale.py) is not a visible <img> in the poster — no code redraw of editor art, photo OR drawing (E-086)  → COVER-PLAYBOOK §7g: keep (the picture + our words) or reimagine (same me
- **Cleared before** on midday-2026-12-18-cover by changing: `coverTest.base` → /studio/posters/midday-2026-12-18-cover/assets/seedream/midday-2026-12-18-cover-
- **Cleared before** on midday-2026-12-19-cover by changing: `created` → 2026-11-30; `motion.still` → type block and mill floor

## Type case — failed in 7 of the last 10 posts
- **Needs:** no ALL-CAPS words (acronyms/tickers ok), no letter-spacing, no uppercase (engine/CAROUSEL.md)
- **Last seen:** midday-2026-12-19 — 8: 'Vedanta Aluminium joins a FTSE Russell i'; 7: 'Also ahead: the FTSE Russell inclusion d'; 8: 'Vedanta Aluminium joins a FTSE Russell i'
- **Cleared before** on premarket-2026-12-18 by changing: `slides[0].dek` → Micron's own outlook fell short after the close, even as chips ran.; `slides[0].sub` → Micron's outlook fell short after the close; the AI trade has two voices.; `slides[1].picture.medium` → glossy 3D product render; `slides[1].rows[0].name` → GIFT Nifty 25,781 vs previous close
- **Cleared before** on premarket-2026-12-18 by changing: `slides[0].title` → Chips surged. Nifty may rise.; `slides[1].dek` → For retail investors: GIFT Nifty, Nifty futures traded abroad, signals a higher ; `slides[2].fact` → Nvidia +11% on 17 Dec (Mint/Reuters); chip stocks extended 2 days of gains.; `slides[3].dek` → For holders of memory-chip stocks and Indian tech investors, Micron's weak outlo

## Follow visible — failed in 7 of the last 10 posts
- **Needs:** "Follow The Rupee Magazine" ("Rupee Mechanics" on posts before 2026-11-30) readable on the rendered follow slides (OCR), not only in carousel.json
- **Last seen:** midday-2026-12-19 — slide 3: "Follow The Rupee Magazine" not visible on the render
- **Cleared before** on postmarket-2026-12-18 by changing: `slides[3].chromeColors.brand` → #0F6E5C; `slides[3].chromeColors.swipeBg` → #E2F2EE; `slides[3].chromeColors.wmBg` → #E2F2EE; `slides[4].chromeColors.brand` → #0F6E5C
- **Cleared before** on midday-2026-12-19 by changing: `slides[0].chromeColors.swipe` → #EEF0F1; `slides[2].follow3` → Follow The Rupee Magazine for how index changes move real stocks.

## Type ladder — failed in 7 of the last 10 posts
- **Needs:** only tag 28 / body 44 / heading 96 px + ONE hero size ≥ 118 per slide, measured inside the video slides too (engine/CAROUSEL.md)
- **Last seen:** midday-2026-12-19 — slide 1: 116px 'Vedanta fell 33%. Index ', 34px 'Index-fund weight is not'
- **Cleared before** on midday-2026-12-17 by changing: `slides[1].chromeInk` → dark; `slides[2].chromeInk` → dark; `slides[3].chromeInk` → dark; `slides[4].chromeInk` → dark
- **Cleared before** on premarket-2026-12-18 by changing: `slides[0].chromeColors.brand` → #17191E; `slides[0].chromeColors.swipe` → #17191E; `slides[0].chromeColors.wm` → #17191E

## Words per slide — failed in 6 of the last 10 posts
- **Needs:** ≤ 38 a slide (≤ 50 on explainer, data, proof, slide-3 signature-follow, signature-return and body slides), burnt-in copy included; headings ≤ 12
- **Last seen:** evening-2026-12-18 — 4:45>38 · words/limit per slide 1:0/38 2:0/50 3:20/38 4:45/38 5:0/38 6:24/38 7:0/38 8:0/38
- **Cleared before** on postmarket-2026-12-18 by changing: `slides[2].line` → Follow The Rupee Magazine
- **Cleared before** on evening-2026-12-18 by changing: `slides[0].dek` → Five members backed a 50 bps repo hike to 6%. One asked for 25 bps, one kept a n; `slides[0].kind` → cover; `slides[0].title` → Governor Malhotra wanted a sharper hike; one member said stop; `slides[1].chartArea` → 0.58

## Say what happened — failed in 6 of the last 10 posts
- **Needs:** headlines, sub-headlines, rehooks and closers say what happened, never what didn't (editor 2026-11-25, E-048)
- **Last seen:** midday-2026-12-19 — slide 7: 'The FTSE Russell inclusion date is not confi'
- **Cleared before** on midday-2026-12-19 by changing: `slides[1].rows[0].name` → 2026 fall; `slides[1].rows[1].name` → 3-month fall; `slides[1].rows[2].name` → 1-week fall; `slides[2].heading` → Vedanta Aluminium Metal listed 15 June after demerger.
- **Cleared before** on midday-2026-12-19 by changing: `slides[0].dek` → Index-fund weight is not a view on price. Nuvama sees $320 million of buying.; `slides[1].dek` → It listed on 15 June; the fall is measured from a 31 December 2025 reference pri; `slides[4].bullets[2]` → Vedanta's own buyback, with its board meeting on 22 December, is a separate even; `slides[6].copy[2]` → Also ahead: the FTSE Russell inclusion date.

## Text contrast — failed in 6 of the last 10 posts
- **Needs:** WCAG AA
- **Last seen:** midday-2026-12-19 — 1 “Swipe →” 1.3:1
- **Cleared before** on midday-2026-12-19 by changing: `slides[0].chromeColors.brand` → #000000; `slides[0].chromeColors.swipe` → #000000; `slides[0].chromeColors.swipeBg` → #CDD3D8; `slides[0].chromeColors.wm` → #000000
- **Cleared before** on midday-2026-12-19 by changing: `slides[0].chromeColors.swipe` → #111214; `slides[2].bullets[2]` → **Since listing:** the stock is down, and an index fund must still buy it.; `slides[5].copy[1]` → The 35% is the fall from the 52-week high of ₹537 to Friday's close.

## Writing — failed in 6 of the last 10 posts
- **Needs:** every headline holds a name or a number (no mood metaphors), a figure lives on one slide, 'this/that' points at a named thing, a term is explained by what it did here, never as an '<X> is the …' sentence (editor 2026-12-16, studio/COPY-LESSONS.md, E-105)
- **Last seen:** evening-2026-12-18 — named, one home, no gloss · slide 5: 6 % already said on slide 2 — give it one home and say something new; slide 6: 50 bps already said on slide 2 — give it one home and say something new
- **Cleared before** on premarket-2026-12-18 by changing: `slides[2].fact` → Nvidia +11% on 17 Dec (Mint; ET at least 8.5%); Philadelphia semis index rose ag; `slides[2].rows[1].name` → Philadelphia semis index, second day; `slides[2].rows[1].value` → Up again
- **Cleared before** on postmarket-2026-12-18 by changing: `slides[2].dek` → If you hold IT stocks: the sector ended a six-day slide and lifted the Nifty 50.; `slides[2].heading` → Nifty IT stocks rose for the first time in seven sessions; `slides[4].dek` → Investors who bought at the ₹127 IPO price saw ₹178.07 at day one's close.

## Carousel chrome zones — failed in 5 of the last 10 posts
- **Last seen:** midday-2026-12-19 — own chrome: 19 December · Midday, Swipe →; text in the bar/footer zone: 19 December · Midday, Swipe →  → the carousel overlays the wordmark (top 124 px) and Swipe → (bottom 92 px): no data-t=chrome, nothing in those bands
- **Cleared before** on midday-2026-12-18-cover by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on midday-2026-12-19-cover by changing: `dek` → Index-fund weight is not a view on price. Nuvama sees $320 million of buying.; `facts[0].cite` → NSE market data 2026; story notes.md; `facts[0].text` → 33%; `facts[1].cite` → Nuvama estimate; story notes.md

## Grid crop — failed in 5 of the last 10 posts
- **Last seen:** postmarket-2026-12-18 — '18 December · Clos' 44–388  → the profile grid crops 34 px a side: keep cover text ≥ 54 px (aim 72) from the left/right edges
- **Cleared before** on midday-2026-12-17-cover by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on postmarket-2026-12-18-cover by changing: `(no spec change: assets, page or engine)`

## Plain English — failed in 5 of the last 10 posts
- **Needs:** explainer, proof, data and receipt slides speak in full, specific sentences (studio/SCRIPT-RULEBOOK.md §10)
- **Last seen:** midday-2026-12-19 — slide 6: % of what? 'The 35% is the fall from the 52-week hig'
- **Cleared before** on premarket-2026-12-18 by changing: `slides[2].copy[1]` → Follow The Rupee Magazine for the morning read before the bell.; `slides[7].fact`
- **Cleared before** on midday-2026-12-19 by changing: `slides[0].chromeColors.swipe` → #111214; `slides[2].bullets[2]` → **Since listing:** the stock is down, and an index fund must still buy it.; `slides[5].copy[1]` → The 35% is the fall from the 52-week high of ₹537 to Friday's close.

## Body ≤ 25 words — failed in 5 of the last 10 posts
- **Needs:** under the heading, ≤ 25 words a slide — read at arm's length on a phone (SHAPES §6)
- **Last seen:** midday-2026-12-19 — slide 3: 30
- **Cleared before** on evening-2026-12-18 by changing: `slides[0].dek` → Five members backed a 50 bps repo hike to 6%. One asked for 25 bps, one kept a n; `slides[0].kind` → cover; `slides[0].title` → Governor Malhotra wanted a sharper hike; one member said stop; `slides[1].chartArea` → 0.58
- **Cleared before** on midday-2026-12-19 by changing: `artShelf.bookmark` → 20261128-191440-shots-34; `artShelf.why` → editor's note on it: a CEO caricature for a news item; Vedanta has a public-faci; `slides[1].palette.accent` → #A3140E; `slides[1].palette.ground` → #CDD3D8

## Artwork shelf — failed in 5 of the last 10 posts
- **Needs:** the cover considered the editor's artwork shelf (RM Inbox bookmarks): the one it took, or none and why (COVER-PLAYBOOK §7e)
- **Last seen:** midday-2026-12-19 — no artShelf {bookmark|none, why}: run `schedule.py art auto <date> --slot <edition>` and let the poster-artist choose by fit
- **Cleared before** on midday-2026-12-17 by changing: `artShelf.bookmark` → editor-pick:bm-20261207-172447-shots-14; `artShelf.why` → the Rinpa gold-leaf painting whose line is "Gold is a neutral": gold leaf is the; `slides[1].palette.accent` → #7E5B0C; `slides[1].palette.ground` → #F6F5F0
- **Cleared before** on midday-2026-12-19 by changing: `artShelf.bookmark` → 20261128-191440-shots-34; `artShelf.why` → editor's note on it: a CEO caricature for a news item; Vedanta has a public-faci; `slides[1].palette.accent` → #A3140E; `slides[1].palette.ground` → #CDD3D8

## Follow slide — failed in 5 of the last 10 posts
- **Needs:** the last slide is a solo `end` slide: from 2026-11-30 its own head + sub tied to THIS story, no echo of the last 15 posts' follow lines or the library (engine/follow.py check; lines.json is inspiration only), "Follow The Rupee Magazine", no figures, ≤ 24 words (studio/follow/README.md)
- **Last seen:** postmarket-2026-12-18 — the follow head/sub share no word with this post's slides (cards, close, read, week's) — tie it to THIS subject
- **Cleared before** on midday-2026-12-17 by changing: `slides[3].items[0]` → Gold worth ₹100 backs a ₹75 loan (illustration).; `slides[3].items[2]` → The loan is now 83% of the gold's value, above its cap.; `slides[4].dek` → A gold fall leaves each loan lenders hold with less backing against the cap.; `slides[6].copy[0]` → Each loan lenders hold rests on the gold pledged for it.
- **Cleared before** on postmarket-2026-12-18 by changing: `slides[1].palette.accent` → #AE3426; `slides[1].palette.ground` → #F9FAFC; `slides[2].palette.accent` → #0F6E5C; `slides[2].palette.ground` → #EEE8F6

## Script words only — failed in 5 of the last 10 posts
- **Needs:** every word on a slide comes from its public fields; briefs (art, artFact, look, motif, note, followCarrier …) never reach the picture (§7)
- **Last seen:** midday-2026-12-18 — slide 3: “Follow The Rupee Magazine — what RBI” is not in the slide's script (heading/dek/kicker/copy/rows/figures/foot) — briefs never reach the picture
- **Cleared before** on midday-2026-12-17 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on midday-2026-12-18 by changing: `slides[2].follow3` → Follow The Rupee Magazine

## Paragraphs — failed in 5 of the last 10 posts
- **Needs:** no paragraph past 3 lines: facts go into rows · numbered · bullets (§3)
- **Last seen:** midday-2026-12-19 — slide 1: a 4-line paragraph “Index-fund weight is not a vie…” (≤ 3: rows · numbered · bullets)
- **Cleared before** on midday-2026-12-19 by changing: `artShelf.bookmark` → 20261128-191440-shots-34; `artShelf.why` → editor's note on it: a CEO caricature for a news item; Vedanta has a public-faci; `slides[1].palette.accent` → #A3140E; `slides[1].palette.ground` → #CDD3D8
- **Cleared before** on midday-2026-12-19 by changing: `slides[0].dek` → Index-fund weight is not a view on price. Nuvama sees $320 million of buying.; `slides[1].dek` → It listed on 15 June; the fall is measured from a 31 December 2025 reference pri; `slides[4].bullets[2]` → Vedanta's own buyback, with its board meeting on 22 December, is a separate even; `slides[6].copy[2]` → Also ahead: the FTSE Russell inclusion date.

## Reader clarity — failed in 5 of the last 10 posts
- **Needs:** state the event, keep each figure in one place and label the comparison base
- **Last seen:** midday-2026-12-19 — slide 6: 537  appears in both ‘52-week high ₹537 (June), low ₹334 (October)’ and ‘The stock fell 35% from that ₹537 high to Fr’
- **Cleared before** on premarket-2026-12-17 by changing: `slides[1].copy[5]` → Indian investors face a lower open.; `slides[2].copy[1]` → US investors saw AMD's share price rise 9.30%, Micron's 7.87%. A report says US ; `slides[2].dek` → US investors saw AMD's share price rise 9.30%, Micron's 7.87%. A report says US ; `slides[4].copy[0]` → Tankers reportedly hit near Hormuz; Brent rises.
- **Cleared before** on midday-2026-12-19 by changing: `artShelf.bookmark` → 20261128-191440-shots-34; `artShelf.why` → editor's note on it: a CEO caricature for a news item; Vedanta has a public-faci; `slides[1].palette.accent` → #A3140E; `slides[1].palette.ground` → #CDD3D8

## Same artist — failed in 5 of the last 10 posts
- **Needs:** a cover on the editor's artwork makes the post ONE artist's series: every slide 2…n−1 `medium: editor-art` in that art's material, light and finish (data made from the material, never a flat chart/riso/CG slide beside it); judged by eye in the review against the art (COVER-PLAYBOOK §7g, editor 2026-12-01)
- **Last seen:** postmarket-2026-12-18 — slide(s) 2:photo, 4:photo, 5:photo, 6:collage leave the cover art's medium (comic-book splash, inked + flat cel colour + halftone)
- **Cleared before** on midday-2026-12-18 by changing: `slides[5].medium` → editor-art; `slides[5].picture.medium` → editor-art
- **Cleared before** on postmarket-2026-12-18 by changing: `leaderFace.none` → Market wrap: the story is Friday's close across Nifty, Sensex and Bank Nifty, no; `slides[1].medium` → editor-art; `slides[3].medium` → editor-art; `slides[4].medium` → editor-art

## Figures cited — failed in 4 of the last 10 posts
- **Last seen:** midday-2026-12-19 — no source: 33%, $320  → data-cite on the element, or a facts[] entry {text, cite} (two sources, as in notes.md)
- **Cleared before** on postmarket-2026-12-18-cover by changing: `facts[0].cite[0]` → https://nsearchives.nseindia.com/content/indices/ind_close_all_18122026.csv; `facts[0].cite[1]` → https://query1.finance.yahoo.com/v8/finance/chart/%5ENSEI; `facts[0].text` → Nifty 50 +0.27% on Friday (25,728.55); `facts[1].cite[0]` → https://nsearchives.nseindia.com/content/indices/ind_close_all_18122026.csv
- **Cleared before** on midday-2026-12-19-cover by changing: `dek` → Index-fund weight is not a view on price. Nuvama sees $320 million of buying.; `facts[0].cite` → NSE market data 2026; story notes.md; `facts[0].text` → 33%; `facts[1].cite` → Nuvama estimate; story notes.md

## Cover typography — failed in 4 of the last 10 posts
- **Last seen:** premarket-2026-12-18 — headline occupies over 32% of the cover height; tighten the copy or type block
- **Cleared before** on premarket-2026-12-18-cover by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on premarket-2026-12-18-cover by changing: `coverTest.claim` → Chips surged. India's up.; `coverTest.world.headline` → Chips surged. India's up.; `title` → Chips surged. India's up.

## Picture resolution — failed in 4 of the last 10 posts
- **Last seen:** evening-2026-12-17 — option-a.png 1280×1600 shown 1080×1350 (×1.69)  → a small picture is never shown soft: find the high-res original or upscale (python3 engine/upscale.py <file> --min-short <px>) to ≥ its shown size × scale — COVER-PLAYBOOK §7f; data-lowres-o
- **Cleared before** on postmarket-2026-12-17-cover by changing: `coverTest.base` → assets/seedream/option-a-up.png (Seedream 5.5 i2i on the ×4 upscale of the reser; `coverTest.dek` → Two down days, then a flat close; the price worries stayed.; `dek` → Two down days, then a flat close; the price worries stayed.
- **Cleared before** on evening-2026-12-17-cover by changing: `html` → poster.html

## No earth / noir — failed in 4 of the last 10 posts
- **Needs:** no earth ground (warm black, espresso, brown, umber, tan, stone) and no noir ground (black, graphite, charcoal) on any slide — editor 2026-12-01: 'remove Earthy Noir bullshit from everywhere'
- **Last seen:** midday-2026-12-18 — earth grounds (warm black/espresso/brown/umber/tan/stone) on slides [4, 7]
- **Cleared before** on evening-2026-12-17 by changing: `slides[0].chromeInk` → dark; `slides[1].chromeInk` → dark; `slides[1].palette.ground` → #E7F0EA; `slides[2].art` → the bull from the cover looking back over its shoulder at a ringed calendar page
- **Cleared before** on midday-2026-12-18 by changing: `slides[3].chromeColors.swipeBg` → #F2F1EC; `slides[3].chromeColors.wmBg` → #F2F1EC; `slides[3].palette.ground` → #F2F1EC; `slides[6].chromeColors.swipeBg` → #F2F1EC

## Text on clear ground — failed in 3 of the last 10 posts
- **Needs:** every line ≥ 4.5:1 (headings ≥ 3.0:1) against the pixels behind it, and no busy picture under body text — art never runs under the words (§4)
- **Last seen:** evening-2026-12-17 — slide 5: “exports in 1,850+ catego” 1.71:1 over the picture (≥ 4.5)
- **Cleared before** on midday-2026-12-17 by changing: `slides[0].palette.accent` → #A8301A; `slides[0].palette.ground` → #F6F5F0; `slides[2].followCarrier` → a small outlined azurite tag on the mint ground; `structure.BODY 1` → 3
- **Cleared before** on midday-2026-12-17 by changing: `slides[1].dek` → Gold-loan borrowers depend on gold's price. Gold is 92% of Muthoot's loan book a; `slides[2].dek` → Gold-loan borrowers get a lower cap as the loan grows. RBI caps the loan at a sh

## Body block — failed in 3 of the last 10 posts
- **Needs:** each body slide declares one block (rows · numbered · bullets · para) with its items; data slides with ≥ 2 figures use rows (§3)
- **Last seen:** midday-2026-12-19 — slide 3: bullets with 2 items (3–5)
- **Cleared before** on premarket-2026-12-17 by changing: `slides[2].bullets[0]` → The Fed, the US central bank, raised rates a quarter-point last week; more hikes; `slides[2].bullets[2]` → Wall Street snapped a losing streak.
- **Cleared before** on midday-2026-12-19 by changing: `slides[0].chromeColors.swipe` → #111214; `slides[2].bullets[2]` → **Since listing:** the stock is down, and an index fund must still buy it.; `slides[5].copy[1]` → The 35% is the fall from the 52-week high of ₹537 to Friday's close.

## Poster cover — failed in 3 of the last 10 posts
- **Needs:** python3 engine/poster.py render <poster> until it passes (for: carousel-cover); put its credits in the caption
- **Last seen:** postmarket-2026-12-18 — ✗ Grid crop: '18 December · Clos' 44–388  → the profile grid crops 34 px a side: keep cover text ≥ 54 px (aim 72) from the left/right edges
- **Cleared before** on premarket-2026-12-18 by changing: `slides[0].title` → Chips surged. India's up.
- **Cleared before** on postmarket-2026-12-18 by changing: `(no spec change: assets, page or engine)`

## Loop visible — failed in 3 of the last 10 posts
- **Last seen:** midday-2026-12-19 — peak 0.059 mean 0.038
- **Cleared before** on evening-2026-12-17-cover by changing: `motion.action` → the long manes of the moose and the eagle on the two unmarked stamps whip and st
- **Cleared before** on midday-2026-12-19-cover by changing: `motion.action` → The chairman slowly rocks his shoulders and head side to side without pause whil

## Date label — failed in 3 of the last 10 posts
- **Needs:** pre-market posts show '<D Month> · Open', post-market '<D Month> · Close', on the cover (editor 2026-11-27)
- **Last seen:** postmarket-2026-12-18 — cover (slide 1): no "18 December · Close" on the render
- **Cleared before** on postmarket-2026-12-18 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on postmarket-2026-12-18 by changing: `(no spec change: assets, page or engine)`

## Business face — failed in 3 of the last 10 posts
- **Needs:** the story names a famous business with public-facing leaders (studio/leaders.json): show a real leader's photo (cover or a slide, from the story's context, any web source, upscaled) — or `leaderFace.none` with a real reason. Never a stand-in scene (cows, a garden keeper) for a story whose leaders are the face (editor 2026-12-11)
- **Last seen:** postmarket-2026-12-18 — Mahindra, Kotak, Vedanta: leaderFace {person, slide, photo (file in the post's assets/), source URL} — or a list / {people: [...]} for several faces — missing
- **Cleared before** on postmarket-2026-12-17 by changing: `leaderFace.photo` → assets/leaders/ramdev-x4.png; `slides[0].chromeColors.swipeBg` → #F4BC1C; `slides[0].chromeColors.wmBg` → #F4BC1C; `slides[1].chromeColors.swipeBg` → #FAF1DE
- **Cleared before** on postmarket-2026-12-18 by changing: `leaderFace.none` → Market wrap: the story is Friday's close across Nifty, Sensex and Bank Nifty, no; `slides[1].medium` → editor-art; `slides[3].medium` → editor-art; `slides[4].medium` → editor-art

## Cover readability — failed in 3 of the last 10 posts
- **Last seen:** midday-2026-12-18 — local contrast below 4.5:1 on ‘RBI let Kotak Mahindra Bank build the stak’ — move the text off the artwork
- **Cleared before** on midday-2026-12-18-cover by changing: `coverTest.artwork.chose` → bm-20261207-172447-shots-29; `coverTest.artwork.looked` → bm-20261207-172447-shots-29; `coverTest.focal` → the torn top stamp row lifting off the sheet under the red postmark; `coverTest.language.fresh` → the top row of stamps tears off the sheet against the postmark; the headline set
- **Cleared before** on midday-2026-12-18-cover by changing: `(no spec change: assets, page or engine)`

## Loop type clear — failed in 3 of the last 10 posts
- **Last seen:** postmarket-2026-12-18 — type over motion 0.288
- **Cleared before** on premarket-2026-12-16-cover by changing: `motion.review` → pass: right hand opens under the chip, chip tilts, a heat-vapour wisp curls up, 
- **Cleared before** on evening-2026-12-17-cover by changing: `(no spec change: assets, page or engine)`

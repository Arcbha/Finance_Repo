# Lessons from failed audits — read before you build

Written by `engine/audit_learn.py review` after every audit (editor 2026-12-08). Each lesson is a check that failed in
≥ 3 of the last 10 posts. Before the first render, check your post against each one, and when it fails
try the fix that cleared it before. A lesson retires by itself after it stops failing. Generated: never hand-edit;
the editor's rules stay in PLAYBOOK / AGENTS.md.

## Editor art kept — failed in 9 of the last 10 posts
- **Last seen:** evening-2026-12-17 — coverTest.base (the editor's picture, upscaled with engine/upscale.py) is not a visible <img> in the poster — no code redraw of editor art, photo OR drawing (E-086)  → COVER-PLAYBOOK §7g: keep (the picture + our words) or reimagine (same me
- **Cleared before** on postmarket-2026-12-17-cover by changing: `coverTest.base` → assets/seedream/option-a-up.png; `coverTest.baseNote` → Seedream 5.5 i2i on the ×4 upscale of the reserved bookmark
- **Cleared before** on evening-2026-12-17-cover by changing: `html` → poster.html

## Header contrast (pixels) — failed in 9 of the last 10 posts
- **Needs:** every colour in the wordmark / count / footer ≥ 3:1 against the pixels behind it (10th percentile)
- **Last seen:** evening-2026-12-17 — 1 “The Rupee Magazi” rgb(255, 255, 255) 1.2:1; 1 “Swipe →” rgb(255, 255, 255) 1.1:1; 2 “The Rupee Magazi” rgb(255, 255, 255) 1.1:1; 3 “The Rupee Magazi” rgb(255, 255, 255) 1.2:1; 4 “The Rupee Magazi” rgb(255, 255, 255) 1.1:1; 5 “The Rupee M
- **Cleared before** on postmarket-2026-12-17 by changing: `caption` → Nifty ended flat after two down days, and inflation was still the thing investor; `leaderFace.photo` → studio/carousels/postmarket-2026-12-17/assets/leaders/ramdev-x4.png; `leaderFace.source` → https://upload.wikimedia.org/wikipedia/commons/f/fb/Swami_Ramdev_in_2016.jpg; `leaderFace.todo`
- **Cleared before** on evening-2026-12-17 by changing: `slides[0].chromeInk` → dark; `slides[1].chromeInk` → dark; `slides[1].palette.ground` → #E7F0EA; `slides[2].art` → the bull from the cover looking back over its shoulder at a ringed calendar page

## Script rulebook — failed in 9 of the last 10 posts
- **Needs:** studio/SCRIPT-RULEBOOK.md structure
- **Last seen:** evening-2026-12-17 — rulebook: name the lock-in type — `LOCK-IN (<type>): …`, type one of contrast, double-down, magic-box, objection, proof, transformation (§4); rulebook: BODY 3 needs a `REHOOK 2:` before it (§1); rulebook: the `REHOOK 1` sentence isn't in th
- **Cleared before** on postmarket-2026-12-17 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on postmarket-2026-12-17 by changing: `slides[2].fact` → November CPI inflation was 6.17%, above the RBI's 6% upper tolerance and the 13t; `slides[7].follow` → Follow The Rupee Magazine for the rupee and the next inflation print.; `slides[7].line` → Follow The Rupee Magazine for the rupee and the next inflation print.

## Cover moves — failed in 9 of the last 10 posts
- **Needs:** slide 1 is the cover loop (`poster.py loop`, clip on slide 1) and ≥ 6% of the frame moves at the peak, ≥ 2.5% on average
- **Last seen:** evening-2026-12-17 — slide 1 is a still
- **Cleared before** on evening-2026-12-16 by changing: `slides[0].clip.src` → studio/posters/evening-2026-12-16-cover/loop.mp4
- **Cleared before** on postmarket-2026-12-17 by changing: `slides[0].clip.from` → 0; `slides[0].clip.src` → studio/posters/postmarket-2026-12-17-cover/loop.mp4; `slides[0].clip.to` → 4; `slides[0].clip.y` → 0

## Sameness review — failed in 9 of the last 10 posts
- **Needs:** the freshness agent (blind: pictures only) names the elements; the engine maps names to canonical elements; nothing resting comes back
- **Last seen:** evening-2026-12-17 — no sameness.md (freshness agent: review <slug>); no elements recorded (sameness.py record)
- **Cleared before** on evening-2026-12-16 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on premarket-2026-12-17 by changing: `(no spec change: assets, page or engine)`

## Picture resolution — failed in 8 of the last 10 posts
- **Last seen:** evening-2026-12-17 — option-a.png 1280×1600 shown 1080×1350 (×1.69)  → a small picture is never shown soft: find the high-res original or upscale (python3 engine/upscale.py <file> --min-short <px>) to ≥ its shown size × scale — COVER-PLAYBOOK §7f; data-lowres-o
- **Cleared before** on postmarket-2026-12-17-cover by changing: `coverTest.base` → assets/seedream/option-a-up.png (Seedream 5.5 i2i on the ×4 upscale of the reser; `coverTest.dek` → Two down days, then a flat close; the price worries stayed.; `dek` → Two down days, then a flat close; the price worries stayed.
- **Cleared before** on evening-2026-12-17-cover by changing: `html` → poster.html

## Type case — failed in 8 of the last 10 posts
- **Needs:** no ALL-CAPS words (acronyms/tickers ok), no letter-spacing, no uppercase (engine/CAROUSEL.md)
- **Last seen:** evening-2026-12-17 — 6: 'The EU pact names textiles, apparel, mar'
- **Cleared before** on premarket-2026-12-17 by changing: `acronyms[1]` → AMD; `slides[1].copy[1]` → Indian investors face a lower open.; `slides[2].bullets[1]` → More hikes are feared.; `slides[2].bullets[2]` → Higher rates weigh on tech.
- **Cleared before** on evening-2026-12-17 by changing: `slides[0].chromeInk` → dark; `slides[1].chromeInk` → dark; `slides[1].palette.ground` → #E7F0EA; `slides[2].art` → the bull from the cover looking back over its shoulder at a ringed calendar page

## Plain English — failed in 8 of the last 10 posts
- **Needs:** explainer, proof, data and receipt slides speak in full, specific sentences (studio/SCRIPT-RULEBOOK.md §10)
- **Last seen:** postmarket-2026-12-17 — slide 3: % of what? 'The next slide splits the 6.17% into foo'
- **Cleared before** on premarket-2026-12-17 by changing: `slides[2].bullets[0]` → The Fed, the US central bank, raised rates a quarter-point last week.; `slides[2].bullets[1]` → More Fed hikes are feared, and that weighs on tech.; `slides[2].copy[1]` → AMD's share price rose 9.30% and Micron's 7.87%. The report of chip cooperation ; `slides[2].copy[2]` → The Fed, the US central bank, raised rates a quarter-point last week.
- **Cleared before** on postmarket-2026-12-17 by changing: `slides[1].chromeColors.swipeBg` → #F8FAFB; `slides[1].chromeColors.wmBg` → #F8FAFB; `slides[1].dek` → For investors, two falling sessions came first; the index ended near where it be; `slides[1].palette.ground` → #F8FAFB

## Spacing — failed in 8 of the last 10 posts
- **Needs:** no text blocks overlap; each role pair keeps its minimum (kicker→heading 28, heading→figure 32, figure→caption 12, caption→body 24, list items 16 …) and the same gap on every slide (engine/spacing.py, the spacer agent)
- **Last seen:** evening-2026-12-17 — slide 1: tag→hero gap 14 px < 28 — “17 December 2026 · expla” → “India's 3 trade”; slide 1: lines overlap (-16 px) “deals in 6 days:” / “one signed”
- **Cleared before** on postmarket-2026-12-16 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on postmarket-2026-12-17 by changing: `slides[2].dek` → For households, November prices were 6.17% above a year earlier, past the RBI's ; `slides[3].dek` → For investors and importers, this is early-trade data, so the day's close may di; `slides[4].dek` → Shareholders saw a buyback at up to ₹400 a share, yet the stock fell to ₹300.; `slides[4].fact` → Patanjali Foods about 9% lower intraday to ₹300 (BSE) vs ₹330 on 16 December; bu

## Edition copy — failed in 8 of the last 10 posts
- **Needs:** studio/SLIDE-GRAMMAR.md
- **Last seen:** evening-2026-12-17 — slide 1: missing explanation on render
- **Cleared before** on postmarket-2026-12-17 by changing: `slides[2].dek` → For households, November prices were 6.17% above a year earlier, past the RBI's ; `slides[3].dek` → For investors and importers, this is early-trade data, so the day's close may di; `slides[4].dek` → Shareholders saw a buyback at up to ₹400 a share, yet the stock fell to ₹300.; `slides[4].fact` → Patanjali Foods about 9% lower intraday to ₹300 (BSE) vs ₹330 on 16 December; bu
- **Cleared before** on postmarket-2026-12-17 by changing: `slides[2].fact` → November CPI inflation was 6.17%, above the RBI's 6% upper tolerance and the 13t; `slides[7].follow` → Follow The Rupee Magazine for the rupee's next move after this close.; `slides[7].line` → Follow The Rupee Magazine for the rupee's next move after this close.

## Words per slide — failed in 7 of the last 10 posts
- **Needs:** ≤ 38 a slide (≤ 50 on explainer, data, proof, slide-3 signature-follow, signature-return and body slides), burnt-in copy included; headings ≤ 12
- **Last seen:** postmarket-2026-12-17 — 8:line 14w · words/limit per slide 1:23/38 2:11/50 3:26/50 4:0/50 5:0/38 6:0/50 7:0/50 8:22/38
- **Cleared before** on premarket-2026-12-17 by changing: `slides[1].copy[5]` → Indian investors face a lower open.; `slides[2].copy[1]` → US investors saw AMD's share price rise 9.30%, Micron's 7.87%. A report says US ; `slides[2].dek` → US investors saw AMD's share price rise 9.30%, Micron's 7.87%. A report says US ; `slides[4].copy[0]` → Tankers reportedly hit near Hormuz; Brent rises.
- **Cleared before** on postmarket-2026-12-17 by changing: `slides[2].fact` → November CPI inflation was 6.17%, above the RBI's 6% upper tolerance and the 13t; `slides[7].follow` → Follow The Rupee Magazine for the rupee and the next inflation print.; `slides[7].line` → Follow The Rupee Magazine for the rupee and the next inflation print.

## Colour plan followed — failed in 7 of the last 10 posts
- **Needs:** build exactly the colorist's color.json slides plan; a change goes back to the colorist (approve), never straight into the slide
- **Last seen:** evening-2026-12-17 — slide 2: no palette.ground; slide 2: no palette.accent; slide 3: no palette.ground; slide 3: no palette.accent; slide 4: no palette.ground; slide 4: no palette.accent; slide 5: no palette.ground; slide 5: no palette.accent; slide 6: no pale
- **Cleared before** on postmarket-2026-12-17 by changing: `caption` → Nifty ended flat after two down days, and inflation was still the thing investor; `leaderFace.photo` → studio/carousels/postmarket-2026-12-17/assets/leaders/ramdev-x4.png; `leaderFace.source` → https://upload.wikimedia.org/wikipedia/commons/f/fb/Swami_Ramdev_in_2016.jpg; `leaderFace.todo`
- **Cleared before** on evening-2026-12-17 by changing: `slides[1].palette.accent` → #A8401F; `slides[1].palette.ground` → #F5F1E4; `slides[2].palette.accent` → #A8401F; `slides[2].palette.ground` → #F3E8F0

## Follow accent — failed in 7 of the last 10 posts
- **Needs:** "Follow The Rupee Magazine" on slide 3 is a subtle footer (tag size ≤ 48 px, bottom quarter) in the post's contrasting accent, ≥ 3:1 — a nudge, not a CTA (editor 2026-11-27)
- **Last seen:** evening-2026-12-17 — slide 3: the follow line sits at y 870 — put it in the footer (bottom quarter of the slide)
- **Cleared before** on premarket-2026-12-17 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on evening-2026-12-17 by changing: `slides[1].palette.accent` → #A8401F; `slides[1].palette.ground` → #F5F1E4; `slides[2].palette.accent` → #A8401F; `slides[2].palette.ground` → #F3E8F0

## Follow on slide 3 — failed in 7 of the last 10 posts
- **Needs:** slide 3 = `signature-follow`: its story text over a second signature art, "Follow The Rupee Magazine" + the post's own follow line (from 2026-11-30, no echo of the last 15 posts), `textOn`, `art`; no arrow from 2026-11-28 (studio/follow/README.md)
- **Last seen:** evening-2026-12-17 — no "Follow The Rupee Magazine" on slide 3
- **Cleared before** on postmarket-2026-12-17 by changing: `leaderFace.photo` → assets/leaders/ramdev-x4.png; `slides[0].chromeColors.swipeBg` → #F4BC1C; `slides[0].chromeColors.wmBg` → #F4BC1C; `slides[1].chromeColors.swipeBg` → #FAF1DE
- **Cleared before** on evening-2026-12-17 by changing: `slides[2].cta` → Follow The Rupee Magazine to see which duty cut lands first.

## Headline + dek — failed in 7 of the last 10 posts
- **Needs:** every headline followed by its dek: 1–2 sentences, ≤ 26 words, ≤ 16 a sentence, a child could repeat it (§2)
- **Last seen:** evening-2026-12-17 — slide 1: the dek “India closed talks with Canada, the US a” is not on the slide
- **Cleared before** on premarket-2026-12-17 by changing: `slides[1].copy[1]`; `slides[1].copy[2]`; `slides[1].copy[3]`; `slides[1].copy[4]`
- **Cleared before** on postmarket-2026-12-17 by changing: `(no spec change: assets, page or engine)`

## Cover typography — failed in 6 of the last 10 posts
- **Last seen:** midday-2026-12-17 — headline ink needs at least 54 px on each side for the grid crop
- **Cleared before** on premarket-2026-12-17-cover by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on midday-2026-12-17-cover by changing: `coverTest.base` → assets/a-art.png; `coverTest.inspiration[0].ours` → a falling gold river as the collateral; `coverTest.language.fresh` → a river of gold leaf whose level falls under the lenders boats; three notches on; `coverTest.language.kept` → pigments, gold leaf, flat gofun cloud band, restraint, dense painted foliage at 

## Text contrast — failed in 6 of the last 10 posts
- **Needs:** WCAG AA
- **Last seen:** postmarket-2026-12-17 — 1 “The Rupee Magazine” 1.2:1; 1 “Swipe →” 1.2:1; 2 “The Rupee Magazine” 1.2:1; 3 “The Rupee Magazine” 1.2:1; 4 “The Rupee Magazine” 1.2:1; 5 “The Rupee Magazine” 1.2:1; 6 “The Rupee Magazine” 1.2:1; 7 “The Rupee Magazine” 1.2:1
- **Cleared before** on premarket-2026-12-17 by changing: `acronyms[0]` → GIFT; `slides[0].chromeColors.brand` → #F6F7F2; `slides[0].chromeColors.swipe` → #F6F7F2; `slides[0].chromeColors.wm` → #F6F7F2
- **Cleared before** on postmarket-2026-12-17 by changing: `leaderFace.photo` → assets/leaders/ramdev-x4.png; `slides[0].chromeColors.swipeBg` → #F4BC1C; `slides[0].chromeColors.wmBg` → #F4BC1C; `slides[1].chromeColors.swipeBg` → #FAF1DE

## Say what happened — failed in 6 of the last 10 posts
- **Needs:** headlines, sub-headlines, rehooks and closers say what happened, never what didn't (editor 2026-11-25, E-048)
- **Last seen:** evening-2026-12-17 — slide 4: 'Reports describe the text as concluded, not '; slide 8: 'Watch the approvals, not the signing dates.'
- **Cleared before** on premarket-2026-12-17 by changing: `slides[1].copy[5]` → Indian investors face a lower open.; `slides[2].copy[1]` → US investors saw AMD's share price rise 9.30%, Micron's 7.87%. A report says US ; `slides[2].dek` → US investors saw AMD's share price rise 9.30%, Micron's 7.87%. A report says US ; `slides[4].copy[0]` → Tankers reportedly hit near Hormuz; Brent rises.
- **Cleared before** on evening-2026-12-17 by changing: `slides[0].chromeInk` → dark; `slides[1].chromeInk` → dark; `slides[1].palette.ground` → #E7F0EA; `slides[2].art` → the bull from the cover looking back over its shoulder at a ringed calendar page

## Follow visible — failed in 6 of the last 10 posts
- **Needs:** "Follow The Rupee Magazine" ("Rupee Mechanics" on posts before 2026-11-30) readable on the rendered follow slides (OCR), not only in carousel.json
- **Last seen:** postmarket-2026-12-17 — slide 3: "Follow The Rupee Magazine" not visible on the render
- **Cleared before** on premarket-2026-12-17 by changing: `slides[2].bullets[2]`; `slides[2].foot` → Follow The Rupee Magazine
- **Cleared before** on postmarket-2026-12-17 by changing: `caption` → Nifty ended flat after two down days, and inflation was still the thing investor; `leaderFace.photo` → studio/carousels/postmarket-2026-12-17/assets/leaders/ramdev-x4.png; `leaderFace.source` → https://upload.wikimedia.org/wikipedia/commons/f/fb/Swami_Ramdev_in_2016.jpg; `leaderFace.todo`

## Follow slide — failed in 6 of the last 10 posts
- **Needs:** the last slide is a solo `end` slide: from 2026-11-30 its own head + sub tied to THIS story, no echo of the last 15 posts' follow lines or the library (engine/follow.py check; lines.json is inspiration only), "Follow The Rupee Magazine", no figures, ≤ 24 words (studio/follow/README.md)
- **Last seen:** postmarket-2026-12-17 — head "Follow The Rupee Magazine for the rupee and the next inflati" echoes midday-2026-12-16 sub ("Follow The Rupee Magazine for the next print.": 0.67 word overlap) — write a fresh line from this story; slide 3's follow line repeats the la
- **Cleared before** on postmarket-2026-12-17 by changing: `slides[3].dek` → For investors and importers, a weaker rupee makes imports costlier; this is earl; `slides[5].heading` → Food prices rose 9.04%, the fastest of the three.; `slides[6].bullets[1]` → **Rupee:** whether it recovers Wednesday's level.; `slides[6].heading` → The rupee, inflation and Patanjali: what to watch.
- **Cleared before** on postmarket-2026-12-17 by changing: `slides[2].fact` → November CPI inflation was 6.17%, above the RBI's 6% upper tolerance and the 13t; `slides[7].follow` → Follow The Rupee Magazine for the rupee's next move after this close.; `slides[7].line` → Follow The Rupee Magazine for the rupee's next move after this close.

## Same artist — failed in 5 of the last 10 posts
- **Needs:** a cover on the editor's artwork makes the post ONE artist's series: every slide 2…n−1 `medium: editor-art` in that art's material, light and finish (data made from the material, never a flat chart/riso/CG slide beside it); judged by eye in the review against the art (COVER-PLAYBOOK §7g, editor 2026-12-01)
- **Last seen:** postmarket-2026-12-17 — slide(s) 3:two-ink screen-print poster illustration, 4:two-ink screen-print poster illustration, 5:riso, 6:two-ink screen-print poster illustration, 7:two-ink screen-print poster illustration leave the cover art's medium (two-ink screen-pri
- **Cleared before** on premarket-2026-12-16 by changing: `slides[1].image` → studio/carousels/premarket-2026-12-16/build/slide-2.png; `slides[1].kicker` → The set-up; `slides[1].leaderFace` → none; `slides[1].medium` → photo
- **Cleared before** on postmarket-2026-12-17 by changing: `leaderFace.photo` → assets/leaders/ramdev-x4.png; `slides[0].chromeColors.swipeBg` → #F4BC1C; `slides[0].chromeColors.wmBg` → #F4BC1C; `slides[1].chromeColors.swipeBg` → #FAF1DE

## Text on clear ground — failed in 5 of the last 10 posts
- **Needs:** every line ≥ 4.5:1 (headings ≥ 3.0:1) against the pixels behind it, and no busy picture under body text — art never runs under the words (§4)
- **Last seen:** premarket-2026-12-17 — slide 3: “Follow The Rupee Magazin” 4.38:1 over the picture (≥ 4.5)
- **Cleared before** on postmarket-2026-12-16 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on premarket-2026-12-17 by changing: `(no spec change: assets, page or engine)`

## Carousel chrome zones — failed in 5 of the last 10 posts
- **Last seen:** postmarket-2026-12-17 — text in the bar/footer zone: Two down days, then   → the carousel overlays the wordmark (top 124 px) and Swipe → (bottom 92 px): no data-t=chrome, nothing in those bands
- **Cleared before** on postmarket-2026-12-17-cover by changing: `coverTest.base` → assets/seedream/option-a-up.png (Seedream 5.5 i2i on the ×4 upscale of the reser; `coverTest.dek` → Two down days, then a flat close; the price worries stayed.; `dek` → Two down days, then a flat close; the price worries stayed.
- **Cleared before** on postmarket-2026-12-17-cover by changing: `(no spec change: assets, page or engine)`

## Type ladder — failed in 5 of the last 10 posts
- **Needs:** only tag 28 / body 44 / heading 96 px + ONE hero size ≥ 118 per slide, measured inside the video slides too (engine/CAROUSEL.md)
- **Last seen:** evening-2026-12-17 — slide 1: 112px 'India's 3 trade deals in'
- **Cleared before** on postmarket-2026-12-16 by changing: `acronyms[0]` → EU; `acronyms[1]` → NSE; `acronyms[2]` → BSE; `acronyms[3]` → PSU
- **Cleared before** on postmarket-2026-12-17 by changing: `(no spec change: assets, page or engine)`

## Grid crop — failed in 5 of the last 10 posts
- **Last seen:** evening-2026-12-17 — 'India's 3 trade de' 56–1036  → the profile grid crops 34 px a side: keep cover text ≥ 54 px (aim 72) from the left/right edges
- **Cleared before** on postmarket-2026-12-17-cover by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on evening-2026-12-17-cover by changing: `html` → poster.html

## Audit read every slide — failed in 4 of the last 10 posts
- **Needs:** a gate that reads nothing fails instead of passing (E-060)
- **Last seen:** midday-2026-12-16 — slide 3: copy[] but no text measured on its page; slide 4: copy[] but no text measured on its page
- **Cleared before** on midday-2026-12-16 by changing: `artShelf.bookmark` → bm-20261128-191440-shots-13-midday-2026-12-16; `artShelf.why` → cover-strategy.md Artwork decision (60/40): the 60% cover of this stock lens tak; `slides[0].chromeColors.brand` → #14171F; `slides[0].chromeColors.date` → #3F434E
- **Cleared before** on midday-2026-12-16 by changing: `slides[1].src` → studio/carousels/midday-2026-12-16/build/slide-2.png; `slides[2].src` → studio/carousels/midday-2026-12-16/build/slide-3.png; `slides[3].src` → studio/carousels/midday-2026-12-16/build/slide-4.png; `slides[4].src` → studio/carousels/midday-2026-12-16/build/slide-5.png

## No earth / noir — failed in 4 of the last 10 posts
- **Needs:** no earth ground (warm black, espresso, brown, umber, tan, stone) and no noir ground (black, graphite, charcoal) on any slide — editor 2026-12-01: 'remove Earthy Noir bullshit from everywhere'
- **Last seen:** evening-2026-12-17 — earth grounds (warm black/espresso/brown/umber/tan/stone) on slides [2, 4, 6, 8]
- **Cleared before** on postmarket-2026-12-17 by changing: `slides[1].chromeColors.swipeBg` → #F8FAFB; `slides[1].chromeColors.wmBg` → #F8FAFB; `slides[1].dek` → For investors, two falling sessions came first; the index ended near where it be; `slides[1].palette.ground` → #F8FAFB
- **Cleared before** on evening-2026-12-17 by changing: `slides[0].chromeInk` → dark; `slides[1].chromeInk` → dark; `slides[1].palette.ground` → #E7F0EA; `slides[2].art` → the bull from the cover looking back over its shoulder at a ringed calendar page

## Script words only — failed in 4 of the last 10 posts
- **Needs:** every word on a slide comes from its public fields; briefs (art, artFact, look, motif, note, followCarrier …) never reach the picture (§7)
- **Last seen:** postmarket-2026-12-17 — slide 2: “Yahoo and Mint both put Nifty's open” is not in the slide's script (heading/dek/kicker/copy/rows/figures/foot) — briefs never reach the picture; slide 3: “Next: where it came from.” is not in the slide's script (heading/dek/kicker
- **Cleared before** on evening-2026-12-16 by changing: `slides[2].bullets[2]` → The toll counts fees, taxes and levies, and skips brokerage.; `slides[2].copy[3]` → The toll counts fees, taxes and levies, and skips brokerage.; `slides[2].dek` → India's index-futures traders pay the world's highest toll. April's tax hike did
- **Cleared before** on postmarket-2026-12-17 by changing: `(no spec change: assets, page or engine)`

## Jargon explained — failed in 3 of the last 10 posts
- **Needs:** a trade word (studio/glossary.json) is explained in the sentence that first uses it, so a 12-year-old could repeat the point (editor 2026-11-29, SCRIPT-RULEBOOK §12)
- **Last seen:** postmarket-2026-12-16 — slide 3: 'yields' unexplained ('US 10-year yields back above 4.85%.')
- **Cleared before** on midday-2026-12-16 by changing: `slides[2].bullets[0]` → The bill: about ₹46 crore.; `slides[2].bullets[1]` → About ₹30 crore was temporary.; `slides[2].bullets[2]` → Carmakers cannot wait; parts fly.; `slides[2].copy[1]` → Rico Auto Industries Ltd flew parts as ocean transit stretched.
- **Cleared before** on postmarket-2026-12-16 by changing: `acronyms[0]` → EU; `acronyms[1]` → NSE; `acronyms[2]` → BSE; `acronyms[3]` → PSU

## Figures cited — failed in 3 of the last 10 posts
- **Last seen:** evening-2026-12-16 — no source: $550, $1  → data-cite on the element, or a facts[] entry {text, cite} (two sources, as in notes.md)
- **Cleared before** on midday-2026-12-16-cover by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on evening-2026-12-16-cover by changing: `coverTest.artMedium` → illustration; `coverTest.base` → assets/a-art.png; `coverTest.language.fresh` → recast as a toll gate: striped boom shuts across the road, red meter-sun behind,; `coverTest.language.kept` → the editor's paper-print texture, cobalt/butter/cream palette and hand-cut shape

## Body ≤ 25 words — failed in 3 of the last 10 posts
- **Needs:** under the heading, ≤ 25 words a slide — read at arm's length on a phone (SHAPES §6)
- **Last seen:** evening-2026-12-17 — slide 6: 33
- **Cleared before** on evening-2026-12-16 by changing: `slides[2].copy[0]` → After April's tax hike, India's toll is the world's highest.; `slides[2].copy[1]` → STT is the securities transaction tax.
- **Cleared before** on evening-2026-12-17 by changing: `slides[0].chromeInk` → dark; `slides[1].chromeInk` → dark; `slides[1].palette.ground` → #E7F0EA; `slides[2].art` → the bull from the cover looking back over its shoulder at a ringed calendar page

## Artwork shelf — failed in 3 of the last 10 posts
- **Needs:** the cover considered the editor's artwork shelf (RM Inbox bookmarks): the one it took, or none and why (COVER-PLAYBOOK §7e)
- **Last seen:** evening-2026-12-17 — no artShelf {bookmark|none, why}: run `schedule.py art auto <date> --slot <edition>` and let the poster-artist choose by fit
- **Cleared before** on midday-2026-12-16 by changing: `artShelf.bookmark` → 20261128-191440-shots-13; `artShelf.why` → COVER-PLAYBOOK §7e / cover-strategy.md Artwork decision: the painted speed scene; `slides[2].bullets[0]` → The bill was about ₹46 crore.; `slides[2].bullets[1]` → About ₹30 crore was temporary air freight.
- **Cleared before** on evening-2026-12-16 by changing: `acronyms[0]` → STT; `artShelf.bookmark` → 20261130-173110-shots-09; `artShelf.why` → the cover reimagines the editor's psychedelic gateway poster as a toll gate.; `slides[0].chromeInk` → dark

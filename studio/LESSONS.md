# Lessons from failed audits — read before you build

Written by `engine/audit_learn.py review` after every audit (editor 2026-12-08). Each lesson is a check that failed in
≥ 3 of the last 10 posts. Before the first render, check your post against each one, and when it fails
try the fix that cleared it before. A lesson retires by itself after it stops failing. Generated: never hand-edit;
the editor's rules stay in PLAYBOOK / AGENTS.md.

## Editor art kept — failed in 9 of the last 10 posts
- **Last seen:** evening-2026-12-16 — coverTest.base (the editor's picture, upscaled with engine/upscale.py) is not a visible <img> in the poster — no code redraw of editor art, photo OR drawing (E-086)  → COVER-PLAYBOOK §7g: keep (the picture + our words) or reimagine (same me
- **Cleared before** on evening-2026-12-16-cover by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on midday-2026-12-16-cover by changing: `coverTest.base` → assets/seedream/option-a-x2.10938.png

## Header contrast (pixels) — failed in 9 of the last 10 posts
- **Needs:** every colour in the wordmark / count / footer ≥ 3:1 against the pixels behind it (10th percentile)
- **Last seen:** evening-2026-12-16 — 3 “The Rupee Magazi” rgb(255, 255, 255) 1.5:1
- **Cleared before** on midday-2026-12-16 by changing: `slides[0].chromeColors.ground`; `slides[1].chromeColors.ground`; `slides[2].chromeColors.ground`; `slides[3].chromeColors.ground`
- **Cleared before** on evening-2026-12-16 by changing: `slides[2].bullets[1]` → In April 2026 India raised it on derivatives.; `slides[2].chromeColors.brand` → #14161F; `slides[2].chromeColors.swipe` → #14161F; `slides[2].chromeColors.swipeBg` → #FDE6EA

## Script rulebook — failed in 9 of the last 10 posts
- **Needs:** studio/SCRIPT-RULEBOOK.md structure
- **Last seen:** evening-2026-12-16 — rulebook: the `REHOOK 1` sentence isn't in the narration word for word: “The toll is a ticket you can't skip.”
- **Cleared before** on midday-2026-12-16 by changing: `slides[1].copy[0]` → A loss on the books, a gain on the screen.; `slides[1].copy[1]` → For Rico Auto Industries, close was ₹103.24, up 4.75% from ₹98.56, on a ₹26.3 cr; `slides[1].copy[2]` → Close, 16 Dec ₹103.24; `slides[1].copy[3]` → Prior day, 15 Dec ₹98.56
- **Cleared before** on evening-2026-12-16 by changing: `slides[3].copy[0]` → The toll is a ticket you can't skip.; `slides[3].copy[1]` → A round-trip is one buy and one sell of the same contract.; `slides[3].copy[2]` → So each $1 million round-trip costs the desk about $550.

## Cover moves — failed in 9 of the last 10 posts
- **Needs:** slide 1 is the cover loop (`poster.py loop`, clip on slide 1) and ≥ 6% of the frame moves at the peak, ≥ 2.5% on average
- **Last seen:** evening-2026-12-16 — slide 1 is a still
- **Cleared before** on premarket-2026-12-16 by changing: `slides[0].clip.src` → studio/posters/premarket-2026-12-16-cover/loop.mp4
- **Cleared before** on midday-2026-12-16 by changing: `slides[0].clip.from` → 0; `slides[0].clip.src` → studio/posters/midday-2026-12-16-cover/loop.mp4; `slides[0].clip.to` → 4

## Plain English — failed in 9 of the last 10 posts
- **Needs:** explainer, proof, data and receipt slides speak in full, specific sentences (studio/SCRIPT-RULEBOOK.md §10)
- **Last seen:** evening-2026-12-16 — slide 3: not a full sentence: 'April 2026 — India raised STT on derivat'; not a full sentence: 'STT, the securities transaction tax — a '; not a full sentence: 'The toll — counted from exchange and cle'
- **Cleared before** on midday-2026-12-16 by changing: `slides[1].copy[1]` → Rico Auto Industries Ltd closed at ₹103.24 on 16 December, up from ₹98.56 the da; `slides[1].dek` → Rico Auto Industries Ltd closed at ₹103.24 on 16 December, up from ₹98.56 the da
- **Cleared before** on evening-2026-12-16 by changing: `acronyms[0]` → STT; `artShelf.bookmark` → 20261130-173110-shots-09; `artShelf.why` → the cover reimagines the editor's psychedelic gateway poster as a toll gate.; `slides[0].chromeInk` → dark

## Sameness review — failed in 9 of the last 10 posts
- **Needs:** the freshness agent (blind: pictures only) names the elements; the engine maps names to canonical elements; nothing resting comes back
- **Last seen:** evening-2026-12-16 — no sameness.md (freshness agent: review <slug>); no elements recorded (sameness.py record)
- **Cleared before** on midday-2026-12-16 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on midday-2026-12-16 by changing: `(no spec change: assets, page or engine)`

## Picture resolution — failed in 8 of the last 10 posts
- **Last seen:** evening-2026-12-16 — a-art.png 1280×1600 shown 1080×1350 (×1.69)  → a small picture is never shown soft: find the high-res original or upscale (python3 engine/upscale.py <file> --min-short <px>) to ≥ its shown size × scale — COVER-PLAYBOOK §7f; data-lowres-ok o
- **Cleared before** on evening-2026-12-16-cover by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on midday-2026-12-16-cover by changing: `artifacts.art.marks` → Seedream option-a.png 1280×1600 upscaled with engine/upscale.py --min-short 2700; `artifacts.art.source` → assets/seedream/option-a.png; `artifacts.art.src` → assets/seedream/option-a-x2.10938.png; `coverTest.base` → studio/posters/midday-2026-12-16-cover/assets/seedream/option-a-x2.10938.png

## Text contrast — failed in 8 of the last 10 posts
- **Needs:** WCAG AA
- **Last seen:** evening-2026-12-16 — 1 “Swipe →” 1.1:1
- **Cleared before** on midday-2026-12-16 by changing: `slides[0].chromeColors.swipeBg` → #ECE6F4; `slides[0].chromeColors.wmBg` → #ECE6F4; `slides[1].chromeColors.swipeBg` → #ECE6F4; `slides[1].chromeColors.wmBg` → #ECE6F4
- **Cleared before** on evening-2026-12-16 by changing: `slides[0].chromeColors.swipe` → #14161F; `slides[2].bullets[1]` → In April 2026 India raised it to cool a retail boom.; `slides[2].bullets[2]` → The toll covers exchange fees, taxes and levies.; `slides[2].chromeInk`

## Type case — failed in 8 of the last 10 posts
- **Needs:** no ALL-CAPS words (acronyms/tickers ok), no letter-spacing, no uppercase (engine/CAROUSEL.md)
- **Last seen:** evening-2026-12-16 — 3: 'STT, the securities transaction tax — a '; 3: 'April 2026 — India raised STT on derivat'; 5: '"Equity futures market is essentially de'
- **Cleared before** on midday-2026-12-16 by changing: `slides[1].copy[1]` → Rico Auto Industries Ltd closed at ₹103.24, up 4.75% from ₹98.56, on a ₹26.3 cro; `slides[1].copy[2]` → Close, 16 Dec: ₹103.24.; `slides[1].copy[3]` → Prior day, 15 Dec: ₹98.56.; `slides[1].copy[4]` → Quarter, Q2 FY27: ₹26.3 crore loss.
- **Cleared before** on evening-2026-12-16 by changing: `acronyms[0]` → STT; `artShelf.bookmark` → 20261130-173110-shots-09; `artShelf.why` → the cover reimagines the editor's psychedelic gateway poster as a toll gate.; `slides[0].chromeInk` → dark

## Say what happened — failed in 8 of the last 10 posts
- **Needs:** headlines, sub-headlines, rehooks and closers say what happened, never what didn't (editor 2026-11-25, E-048)
- **Last seen:** evening-2026-12-16 — slide 4: 'The toll is a ticket you can't skip.'
- **Cleared before** on evening-2026-12-16 by changing: `slides[2].bullets[2]` → The toll covers exchange fees, taxes and levies.; `slides[2].copy[3]` → The toll covers exchange fees, taxes and levies.; `structure.REHOOK 1`
- **Cleared before** on evening-2026-12-16 by changing: `slides[3].copy[0]` → A round-trip is one buy and one sell of the same contract.; `slides[3].copy[1]` → So each $1 million round-trip costs the desk about $550.; `slides[3].copy[2]`; `slides[4].copy[0]` → "India's equity futures market is essentially dead," Zerodha's Nithin Kamath sai

## Spacing — failed in 8 of the last 10 posts
- **Needs:** no text blocks overlap; each role pair keeps its minimum (kicker→heading 28, heading→figure 32, figure→caption 12, caption→body 24, list items 16 …) and the same gap on every slide (engine/spacing.py, the spacer agent)
- **Last seen:** evening-2026-12-16 — slide 1: tag→hero gap 5 px < 28 — “16 December 2026 · expla” → “India's $550 toll on one”
- **Cleared before** on midday-2026-12-16 by changing: `slides[0].title` → Rico Auto Industries Ltd lost money. Its stock rose.; `slides[3].dek` → At Rico Auto Industries the ₹46 crore landed in operating cost. EBITDA — profit 
- **Cleared before** on evening-2026-12-16 by changing: `slides[0].chromeColors.swipe` → #14161F; `slides[2].bullets[1]` → In April 2026 India raised it to cool a retail boom.; `slides[2].bullets[2]` → The toll covers exchange fees, taxes and levies.; `slides[2].chromeInk`

## Words per slide — failed in 8 of the last 10 posts
- **Needs:** ≤ 38 a slide (≤ 50 on explainer, data, proof, slide-3 signature-follow, signature-return and body slides), burnt-in copy included; headings ≤ 12
- **Last seen:** evening-2026-12-16 — 3:52>50 · words/limit per slide 1:22/38 2:32/50 3:52/50 4:22/50 5:24/38 6:31/50 7:7/38 8:16/38
- **Cleared before** on evening-2026-12-16 by changing: `slides[0].chromeColors.wmBg` → #1B44C2; `slides[2].bullets[2]` → The toll counts fees, taxes and levies, not brokerage.; `slides[2].copy[3]` → The toll counts fees, taxes and levies, not brokerage.; `slides[2].dek` → India's index-futures traders pay the world's highest toll after April's tax hik
- **Cleared before** on evening-2026-12-16 by changing: `slides[0].chromeColors.swipe` → #14161F; `slides[2].bullets[1]` → In April 2026 India raised it to cool a retail boom.; `slides[2].bullets[2]` → The toll covers exchange fees, taxes and levies.; `slides[2].chromeInk`

## Follow on slide 3 — failed in 7 of the last 10 posts
- **Needs:** slide 3 = `signature-follow`: its story text over a second signature art, "Follow The Rupee Magazine" + the post's own follow line (from 2026-11-30, no echo of the last 15 posts), `textOn`, `art`; no arrow from 2026-11-28 (studio/follow/README.md)
- **Last seen:** evening-2026-12-16 — slide 3 has no `followCarrier` (the object the "Follow The Rupee Magazine" line sits on or in — a tag, a stamp, a ticket; a plain sentence footer is V-01)
- **Cleared before** on premarket-2026-12-16 by changing: `slides[2].copy[0]` → Overnight, the AI trade let go — again.; `slides[2].copy[1]` → US investors sold technology after inflation data revived rate fears at the Fed,; `slides[2].copy[2]` → Follow The Rupee Magazine — one page each morning, before the open.; `slides[2].textOn` → plate
- **Cleared before** on evening-2026-12-16 by changing: `slides[2].followCarrier` → a paper toll ticket printed with the follow line, held up at the foot of the sli; `slides[2].followStyle` → ticket

## Colour plan followed — failed in 7 of the last 10 posts
- **Needs:** build exactly the colorist's color.json slides plan; a change goes back to the colorist (approve), never straight into the slide
- **Last seen:** midday-2026-12-16 — slide 2: no palette.ground; slide 2: no palette.accent; slide 3: no palette.ground; slide 3: no palette.accent; slide 4: no palette.ground; slide 4: no palette.accent; slide 5: no palette.ground; slide 5: no palette.accent; slide 6: no pale
- **Cleared before** on premarket-2026-12-16 by changing: `slides[0].palette.accent` → #B3260A; `slides[0].palette.ground` → #3546D6; `slides[1].palette.ground` → #E4F3F7; `slides[2].art` → a thermal open hand palm-up on a cold server-rack aisle, fingers relaxing as the
- **Cleared before** on midday-2026-12-16 by changing: `artShelf.bookmark` → bm-20261128-191440-shots-13-midday-2026-12-16; `artShelf.why` → cover-strategy.md Artwork decision (60/40): the 60% cover of this stock lens tak; `slides[0].chromeColors.brand` → #14171F; `slides[0].chromeColors.date` → #3F434E

## Carousel chrome zones — failed in 6 of the last 10 posts
- **Last seen:** evening-2026-12-16 — text in the bar/footer zone: A $1 million round t  → the carousel overlays the wordmark (top 124 px) and Swipe → (bottom 92 px): no data-t=chrome, nothing in those bands
- **Cleared before** on midday-2026-12-16-cover by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on evening-2026-12-16-cover by changing: `coverTest.language.medium` → illustration

## Follow accent — failed in 6 of the last 10 posts
- **Needs:** "Follow The Rupee Magazine" on slide 3 is a subtle footer (tag size ≤ 48 px, bottom quarter) in the post's contrasting accent, ≥ 3:1 — a nudge, not a CTA (editor 2026-11-27)
- **Last seen:** midday-2026-12-16 — slide 3: "Follow The Rupee Magazine" not found on the render
- **Cleared before** on midday-2026-12-16 by changing: `slides[0].chromeColors.ground`; `slides[1].chromeColors.ground`; `slides[2].chromeColors.ground`; `slides[3].chromeColors.ground`
- **Cleared before** on midday-2026-12-16 by changing: `slides[2].copy[1]` → Ocean transit stretched.; `slides[2].dek` → Ocean transit stretched.

## Cover typography — failed in 6 of the last 10 posts
- **Last seen:** evening-2026-12-16 — headline occupies over 32% of the cover height; tighten the copy or type block
- **Cleared before** on midday-2026-12-16-cover by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on midday-2026-12-16-cover by changing: `(no spec change: assets, page or engine)`

## Type ladder — failed in 5 of the last 10 posts
- **Needs:** only tag 28 / body 44 / heading 96 px + ONE hero size ≥ 118 per slide, measured inside the video slides too (engine/CAROUSEL.md)
- **Last seen:** midday-2026-12-16 — slide 1: 32px 'Rico Auto posted a ₹26.3'
- **Cleared before** on premarket-2026-12-16 by changing: `coverTest.claim` → Trade deal signed. The chip is cooling.; `slides[0].kicker` → Pre-market; `slides[0].sub` → The trade deal is on paper — and chips sold off again overnight.; `slides[0].title` → Trade deal signed. The chip is cooling.
- **Cleared before** on midday-2026-12-16 by changing: `artShelf.bookmark` → bm-20261128-191440-shots-13-midday-2026-12-16; `artShelf.why` → cover-strategy.md Artwork decision (60/40): the 60% cover of this stock lens tak; `slides[0].chromeColors.brand` → #14171F; `slides[0].chromeColors.date` → #3F434E

## Follow slide — failed in 5 of the last 10 posts
- **Needs:** the last slide is a solo `end` slide: from 2026-11-30 its own head + sub tied to THIS story, no echo of the last 15 posts' follow lines or the library (engine/follow.py check; lines.json is inspiration only), "Follow The Rupee Magazine", no figures, ≤ 24 words (studio/follow/README.md)
- **Last seen:** evening-2026-12-16 — figures on the follow slide (it is solo: the numbers stay in the story slides)
- **Cleared before** on midday-2026-12-16 by changing: `slides[2].copy[1]` → Rico Auto Industries Ltd flew parts as ocean transit stretched to ten weeks: abo; `slides[2].dek` → Rico Auto Industries Ltd flew parts as ocean transit stretched to ten weeks: abo; `slides[3].copy[0]` → Rico Auto Industries paid for air freight. Its margin paid the bill.; `slides[3].copy[1]` → The ₹46 crore landed in operating cost. EBITDA — profit before interest, tax and
- **Cleared before** on evening-2026-12-16 by changing: `acronyms[0]` → STT; `artShelf.bookmark` → 20261130-173110-shots-09; `artShelf.why` → the cover reimagines the editor's psychedelic gateway poster as a toll gate.; `slides[0].chromeInk` → dark

## Same artist — failed in 5 of the last 10 posts
- **Needs:** a cover on the editor's artwork makes the post ONE artist's series: every slide 2…n−1 `medium: editor-art` in that art's material, light and finish (data made from the material, never a flat chart/riso/CG slide beside it); judged by eye in the review against the art (COVER-PLAYBOOK §7g, editor 2026-12-01)
- **Last seen:** premarket-2026-12-16 — slide(s) 2:thermal, 3:thermal, 4:thermal, 5:thermal, 6:thermal, 7:thermal leave the cover art's medium (photo)
- **Cleared before** on premarket-2026-12-11 by changing: `slides[1].component` → data; `slides[1].copy[5]` → GIFT Nifty, the pre-open signal for Nifty, points lower.; `slides[1].layout` → centered-poster; `slides[1].medium` → photo
- **Cleared before** on premarket-2026-12-16 by changing: `slides[1].image` → studio/carousels/premarket-2026-12-16/build/slide-2.png; `slides[1].kicker` → The set-up; `slides[1].leaderFace` → none; `slides[1].medium` → photo

## Audit read every slide — failed in 5 of the last 10 posts
- **Needs:** a gate that reads nothing fails instead of passing (E-060)
- **Last seen:** midday-2026-12-16 — slide 3: copy[] but no text measured on its page; slide 4: copy[] but no text measured on its page
- **Cleared before** on midday-2026-12-16 by changing: `artShelf.bookmark` → bm-20261128-191440-shots-13-midday-2026-12-16; `artShelf.why` → cover-strategy.md Artwork decision (60/40): the 60% cover of this stock lens tak; `slides[0].chromeColors.brand` → #14171F; `slides[0].chromeColors.date` → #3F434E
- **Cleared before** on midday-2026-12-16 by changing: `slides[1].src` → studio/carousels/midday-2026-12-16/build/slide-2.png; `slides[2].src` → studio/carousels/midday-2026-12-16/build/slide-3.png; `slides[3].src` → studio/carousels/midday-2026-12-16/build/slide-4.png; `slides[4].src` → studio/carousels/midday-2026-12-16/build/slide-5.png

## No earth / noir — failed in 4 of the last 10 posts
- **Needs:** no earth ground (warm black, espresso, brown, umber, tan, stone) and no noir ground (black, graphite, charcoal) on any slide — editor 2026-12-01: 'remove Earthy Noir bullshit from everywhere'
- **Last seen:** evening-2026-12-16 — earth grounds (warm black/espresso/brown/umber/tan/stone) on slides [2, 4, 6, 8]
- **Cleared before** on premarket-2026-12-16 by changing: `slides[2].dek` → US investors sold technology after inflation data revived rate fears at the Fed,; `slides[3].palette.ground` → #E4F3F7; `slides[5].palette.ground` → #E4F3F7; `slides[6].bullets[0]` → The open: the Nifty last closed at 25,900.60; GIFT Nifty sat near 25,885 at 6:35
- **Cleared before** on evening-2026-12-16 by changing: `acronyms[0]` → STT; `artShelf.bookmark` → 20261130-173110-shots-09; `artShelf.why` → the cover reimagines the editor's psychedelic gateway poster as a toll gate.; `slides[0].chromeInk` → dark

## Follow visible — failed in 4 of the last 10 posts
- **Needs:** "Follow The Rupee Magazine" ("Rupee Mechanics" on posts before 2026-11-30) readable on the rendered follow slides (OCR), not only in carousel.json
- **Last seen:** midday-2026-12-16 — slide 3: "Follow The Rupee Magazine" not visible on the render
- **Cleared before** on premarket-2026-12-16 by changing: `slides[1].frame` → 0; `slides[1].image`; `slides[1].src` → studio/carousels/premarket-2026-12-16/build/slide-2.png; `slides[1].type` → clip
- **Cleared before** on midday-2026-12-16 by changing: `slides[0].chromeColors.ground`; `slides[1].chromeColors.ground`; `slides[2].chromeColors.ground`; `slides[3].chromeColors.ground`

## Figures cited — failed in 4 of the last 10 posts
- **Last seen:** evening-2026-12-16 — no source: $550, $1  → data-cite on the element, or a facts[] entry {text, cite} (two sources, as in notes.md)
- **Cleared before** on midday-2026-12-16-cover by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on evening-2026-12-16-cover by changing: `coverTest.artMedium` → illustration; `coverTest.base` → assets/a-art.png; `coverTest.language.fresh` → recast as a toll gate: striped boom shuts across the road, red meter-sun behind,; `coverTest.language.kept` → the editor's paper-print texture, cobalt/butter/cream palette and hand-cut shape

## Edition copy — failed in 4 of the last 10 posts
- **Needs:** studio/SLIDE-GRAMMAR.md
- **Last seen:** evening-2026-12-16 — slide 5: numbers outside fact ['265']
- **Cleared before** on evening-2026-12-16 by changing: `slides[0].chromeColors.swipe` → #FFFFFF; `slides[0].chromeColors.swipeBg` → #FFF4D6; `slides[2].bullets[2]` → The toll covers exchange fees, taxes and levies, and no brokerage.; `slides[2].copy[3]` → The toll covers exchange fees, taxes and levies, and no brokerage.
- **Cleared before** on evening-2026-12-16 by changing: `slides[4].copy[1]` → India's toll is many times America's.

## Grid crop — failed in 3 of the last 10 posts
- **Last seen:** evening-2026-12-16 — 'India's $550 toll ' 56–1036  → the profile grid crops 34 px a side: keep cover text ≥ 54 px (aim 72) from the left/right edges
- **Cleared before** on midday-2026-12-16-cover by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on evening-2026-12-16-cover by changing: `(no spec change: assets, page or engine)`

## Jargon explained — failed in 3 of the last 10 posts
- **Needs:** a trade word (studio/glossary.json) is explained in the sentence that first uses it, so a 12-year-old could repeat the point (editor 2026-11-29, SCRIPT-RULEBOOK §12)
- **Last seen:** midday-2026-12-16 — slide 4: 'margin' unexplained ('Its margin paid the bill.')
- **Cleared before** on premarket-2026-12-11 by changing: `slides[0].swipe` → False; `slides[1].copy[1]` → The Dow lost 3.13% of its value on the day, to 49,148.59.; `slides[1].copy[2]` → The S&P 500 lost 2.91% of its value, to 7,046.57.; `slides[1].copy[3]` → The Nasdaq lost 3.03% of its value, to 23,334.34.
- **Cleared before** on midday-2026-12-16 by changing: `slides[2].bullets[0]` → The bill: about ₹46 crore.; `slides[2].bullets[1]` → About ₹30 crore was temporary.; `slides[2].bullets[2]` → Carmakers cannot wait; parts fly.; `slides[2].copy[1]` → Rico Auto Industries Ltd flew parts as ocean transit stretched.

## Text on clear ground — failed in 3 of the last 10 posts
- **Needs:** every line ≥ 4.5:1 (headings ≥ 3.0:1) against the pixels behind it, and no busy picture under body text — art never runs under the words (§4)
- **Last seen:** midday-2026-12-16 — slide 1: “Rico Auto Industries Ltd” 4.49:1 over the picture (≥ 4.5)
- **Cleared before** on midday-2026-12-16 by changing: `slides[1].copy[0]` → A loss on the books, a gain on the screen.; `slides[1].copy[1]` → For Rico Auto Industries, close was ₹103.24, up 4.75% from ₹98.56, on a ₹26.3 cr; `slides[1].copy[2]` → Close, 16 Dec ₹103.24; `slides[1].copy[3]` → Prior day, 15 Dec ₹98.56
- **Cleared before** on midday-2026-12-16 by changing: `slides[1].copy[1]` → Rico Auto Industries Ltd closed at ₹103.24 on 16 December, up 4.75% from ₹98.56,; `slides[1].dek` → Rico Auto Industries Ltd closed at ₹103.24 on 16 December, up 4.75% from ₹98.56,; `slides[3].copy[0]` → Freight ate the profit.; `slides[3].copy[1]` → Rico Auto Industries Ltd paid this in operating cost. EBITDA — profit before int

## Headline + dek — failed in 3 of the last 10 posts
- **Needs:** every headline followed by its dek: 1–2 sentences, ≤ 26 words, ≤ 16 a sentence, a child could repeat it (§2)
- **Last seen:** evening-2026-12-16 — slide 3: the dek “India's index-futures toll is now the wo” is not on the slide
- **Cleared before** on midday-2026-12-16 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on evening-2026-12-16 by changing: `slides[2].bullets[2]` → The toll counts fees, taxes and levies, and skips brokerage.; `slides[2].copy[3]` → The toll counts fees, taxes and levies, and skips brokerage.; `slides[2].dek` → India's index-futures traders pay the world's highest toll. April's tax hike did

## Script words only — failed in 3 of the last 10 posts
- **Needs:** every word on a slide comes from its public fields; briefs (art, artFact, look, motif, note, followCarrier …) never reach the picture (§7)
- **Last seen:** evening-2026-12-16 — slide 3: “*STT, the securities transaction tax” is not in the slide's script (heading/dek/kicker/copy/rows/figures/foot) — briefs never reach the picture; slide 3: “*The toll* — counted from exchange a” is not in the slide's script (heading
- **Cleared before** on midday-2026-12-16 by changing: `slides[1].src` → studio/carousels/midday-2026-12-16/assets/seedream/slide-2.png; `slides[1].srcSeedream`; `slides[2].src` → studio/carousels/midday-2026-12-16/assets/seedream/slide-3.png; `slides[2].srcSeedream`
- **Cleared before** on evening-2026-12-16 by changing: `slides[2].bullets[2]` → The toll counts fees, taxes and levies, and skips brokerage.; `slides[2].copy[3]` → The toll counts fees, taxes and levies, and skips brokerage.; `slides[2].dek` → India's index-futures traders pay the world's highest toll. April's tax hike did

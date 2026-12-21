# Lessons from failed audits — read before you build

Written by `engine/audit_learn.py review` after every audit (editor 2026-12-08). Each lesson is a check that failed in
≥ 3 of the last 10 posts. Before the first render, check your post against each one, and when it fails
try the fix that cleared it before. A lesson retires by itself after it stops failing. Generated: never hand-edit;
the editor's rules stay in PLAYBOOK / AGENTS.md.

## Cover moves — failed in 10 of the last 10 posts
- **Needs:** slide 1 is the cover loop (`poster.py loop`, clip on slide 1) and ≥ 6% of the frame moves at the peak, ≥ 2.5% on average
- **Last seen:** premarket-2026-12-21 — slide 1 is a still
- **Cleared before** on postmarket-2026-12-18 by changing: `slides[0].clip.from` → 0; `slides[0].clip.src` → studio/posters/postmarket-2026-12-18-cover/loop.mp4; `slides[0].clip.to` → 4
- **Cleared before** on midday-2026-12-19 by changing: `slides[0].clip.src` → studio/posters/midday-2026-12-19-cover/loop.mp4

## Edition copy — failed in 10 of the last 10 posts
- **Needs:** studio/SLIDE-GRAMMAR.md
- **Last seen:** premarket-2026-12-21 — slide 2: a dek sentence of 17 words (≤ 16: a child reads it in one breath); slide 2: name the affected group (who) in the headline, dek or copy
- **Cleared before** on evening-2026-12-19 by changing: `editorOverrides.coverCopy` → Editor-expanded repair (2026-12-20, build-20261220-000148): dek names the award ; `slides[0].copy[0]` → Essar Ports gets a letter of award from DMIC IITGNL, Greater Noida's developer. ; `slides[0].coverTest.artwork.chose` → bm-20261128-191440-shots-16-evening-2026-12-19; `slides[0].coverTest.artwork.offered` → 78
- **Cleared before** on premarket-2026-12-21 by changing: `slides[1].dek` → For Nifty investors, technology shares accounted for much of Friday's gains.

## Colour plan followed — failed in 10 of the last 10 posts
- **Needs:** build exactly the colorist's color.json slides plan; a change goes back to the colorist (approve), never straight into the slide
- **Last seen:** premarket-2026-12-21 — slide 2: no palette.ground; slide 3: no palette.ground; slide 4: no palette.ground; slide 5: no palette.ground; slide 6: no palette.ground; slide 7: no palette.ground; slide 8: no palette.ground
- **Cleared before** on evening-2026-12-19 by changing: `slides[0].palette.accent` → #9E2F22; `slides[0].palette.ground` → #DDE7E9; `slides[1].textOn`; `slides[2].textOn`
- **Cleared before** on premarket-2026-12-21 by changing: `slides[1].dek` → For Nifty investors, technology shares outpaced the broad index.; `slides[1].palette.ground` → #EAF0F2; `slides[1].palette.type` → #0E2433; `slides[2].follow3[0]` → Follow The Rupee Magazine for the next US close and the open it sets.

## Sameness review — failed in 10 of the last 10 posts
- **Needs:** the freshness agent (blind: pictures only) names the elements; the engine maps names to canonical elements; nothing resting comes back
- **Last seen:** premarket-2026-12-21 — no sameness.md (freshness agent: review <slug>); no elements recorded (sameness.py record)
- **Cleared before** on postmarket-2026-12-18 by changing: `slides[1].heading` → Indian stock investors: Nifty 50 and Nifty Bank rose Friday; `slides[1].marketMoves.Sensex.cite`; `slides[1].marketMoves.Sensex.open`; `slides[1].marketMoves.Sensex.value`
- **Cleared before** on premarket-2026-12-21 by changing: `(no spec change: assets, page or engine)`

## Header contrast (pixels) — failed in 9 of the last 10 posts
- **Needs:** every colour in the wordmark / count / footer ≥ 3:1 against the pixels behind it (10th percentile)
- **Last seen:** premarket-2026-12-21 — 1 “The Rupee Magazi” rgb(255, 255, 255) 2.4:1
- **Cleared before** on evening-2026-12-19 by changing: `acronyms[0]` → JNPA; `acronyms[1]` → TEU; `acronyms[2]` → DMIC; `acronyms[3]` → IITGNL
- **Cleared before** on premarket-2026-12-21 by changing: `slides[0].chromeColors.brand` → #000000; `slides[0].chromeColors.swipe` → #FFFFFF; `slides[0].chromeColors.swipeBg` → #3F6B3A; `slides[0].chromeColors.wm` → #000000

## Script rulebook — failed in 9 of the last 10 posts
- **Needs:** studio/SCRIPT-RULEBOOK.md structure
- **Last seen:** evening-2026-12-19 — rulebook: the `HOOK` sentence isn't in the narration word for word: “Essar Ports wins its first inland hub at Dadri”
- **Cleared before** on premarket-2026-12-18 by changing: `slides[0].title` → Chips surged. Nifty may rise.; `slides[1].dek` → For retail investors: GIFT Nifty, Nifty futures traded abroad, signals a higher ; `slides[2].fact` → Nvidia +11% on 17 Dec (Mint/Reuters); chip stocks extended 2 days of gains.; `slides[3].dek` → For holders of memory-chip stocks and Indian tech investors, Micron's weak outlo
- **Cleared before** on evening-2026-12-19 by changing: `acronyms[0]` → JNPA; `acronyms[1]` → TEU; `acronyms[2]` → DMIC; `acronyms[3]` → IITGNL

## Type ladder — failed in 9 of the last 10 posts
- **Needs:** only tag 28 / body 44 / heading 96 px + ONE hero size ≥ 118 per slide, measured inside the video slides too (engine/CAROUSEL.md)
- **Last seen:** premarket-2026-12-21 — slide 1: 100px 'The Nasdaq', 100px 'rose 1.92%', 100px 'for a third', 100px 'straight day.'
- **Cleared before** on midday-2026-12-17 by changing: `slides[1].chromeInk` → dark; `slides[2].chromeInk` → dark; `slides[3].chromeInk` → dark; `slides[4].chromeInk` → dark
- **Cleared before** on premarket-2026-12-18 by changing: `slides[0].chromeColors.brand` → #17191E; `slides[0].chromeColors.swipe` → #17191E; `slides[0].chromeColors.wm` → #17191E

## Spacing — failed in 9 of the last 10 posts
- **Needs:** no text blocks overlap; each role pair keeps its minimum (kicker→heading 28, heading→figure 32, figure→caption 12, caption→body 24, list items 16 …) and the same gap on every slide (engine/spacing.py, the spacer agent)
- **Last seen:** premarket-2026-12-21 — slide 1: lines overlap (-12 px) “The Nasdaq” / “rose 1.92%”; slide 1: lines overlap (-12 px) “rose 1.92%” / “for a third”; slide 1: heading→body gap 18 px < 32 — “straight day.” → “US shares extended”; tag→body gaps differ across the split-
- **Cleared before** on postmarket-2026-12-18 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on postmarket-2026-12-18 by changing: `(no spec change: assets, page or engine)`

## Follow on slide 3 — failed in 9 of the last 10 posts
- **Needs:** slide 3 = `signature-follow`: its story text over a second signature art, "Follow The Rupee Magazine" + the post's own follow line (from 2026-11-30, no echo of the last 15 posts), `textOn`, `art`; no arrow from 2026-11-28 (studio/follow/README.md)
- **Last seen:** evening-2026-12-19 — no "Follow The Rupee Magazine" on slide 3
- **Cleared before** on postmarket-2026-12-18 by changing: `slides[2].dek` → If you hold IT stocks: the IT sector ended a six-day slide and helped the Nifty ; `slides[2].line` → Follow The Rupee Magazine to see which sector turns next after a week like this.
- **Cleared before** on evening-2026-12-19 by changing: `acronyms[0]` → JNPA; `acronyms[1]` → TEU; `acronyms[2]` → DMIC; `acronyms[3]` → IITGNL

## Headline + dek — failed in 9 of the last 10 posts
- **Needs:** every headline followed by its dek: 1–2 sentences, ≤ 26 words, ≤ 16 a sentence, a child could repeat it (§2)
- **Last seen:** premarket-2026-12-21 — slide 2: a dek sentence of 17 words (≤ 16: a child reads it in one breath)
- **Cleared before** on evening-2026-12-19 by changing: `editorOverrides.coverCopy` → Editor-expanded repair (2026-12-20, build-20261220-000148): dek names the award ; `slides[0].copy[0]` → Essar Ports gets a letter of award from DMIC IITGNL, Greater Noida's developer. ; `slides[0].coverTest.artwork.chose` → bm-20261128-191440-shots-16-evening-2026-12-19; `slides[0].coverTest.artwork.offered` → 78
- **Cleared before** on premarket-2026-12-21 by changing: `slides[1].dek` → For Nifty investors, technology shares accounted for much of Friday's gains.

## Follow accent — failed in 9 of the last 10 posts
- **Needs:** "Follow The Rupee Magazine" on slide 3 is a subtle footer (tag size ≤ 48 px, bottom quarter) in the post's contrasting accent, ≥ 3:1 — a nudge, not a CTA (editor 2026-11-27)
- **Last seen:** premarket-2026-12-21 — slide 3: "Follow The Rupee Magazine" not found on the render
- **Cleared before** on postmarket-2026-12-18 by changing: `slides[3].chromeColors.brand` → #0F6E5C; `slides[3].chromeColors.swipeBg` → #E2F2EE; `slides[3].chromeColors.wmBg` → #E2F2EE; `slides[4].chromeColors.brand` → #0F6E5C
- **Cleared before** on midday-2026-12-19 by changing: `slides[0].chromeColors.swipe` → #EEF0F1; `slides[2].follow3` → Follow The Rupee Magazine for how index changes move real stocks.

## Follow visible — failed in 8 of the last 10 posts
- **Needs:** "Follow The Rupee Magazine" ("Rupee Mechanics" on posts before 2026-11-30) readable on the rendered follow slides (OCR), not only in carousel.json
- **Last seen:** premarket-2026-12-21 — slide 3: "Follow The Rupee Magazine" not visible on the render
- **Cleared before** on evening-2026-12-19 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on premarket-2026-12-21 by changing: `slides[1].dek` → For Nifty investors, technology shares outpaced the broad index.; `slides[1].palette.ground` → #EAF0F2; `slides[1].palette.type` → #0E2433; `slides[2].follow3[0]` → Follow The Rupee Magazine for the next US close and the open it sets.

## Editor art kept — failed in 7 of the last 10 posts
- **Last seen:** premarket-2026-12-21 — coverTest.mode missing: "keep" (the picture itself + our words) or "reimagine" (same visual language, fresh angle)  → COVER-PLAYBOOK §7g: keep (the picture + our words) or reimagine (same medium and language, a fresh angle) — never a photo 
- **Cleared before** on evening-2026-12-19-cover by changing: `acronyms[0]` → JNPA; `acronyms[1]` → TEU; `acronyms[2]` → DMIC; `acronyms[3]` → IITGNL
- **Cleared before** on premarket-2026-12-21-cover by changing: `coverTest.mode` → reimagine

## Writing — failed in 6 of the last 10 posts
- **Needs:** every headline holds a name or a number (no mood metaphors), a figure lives on one slide, 'this/that' points at a named thing, a term is explained by what it did here, never as an '<X> is the …' sentence (editor 2026-12-16, studio/COPY-LESSONS.md, E-105)
- **Last seen:** evening-2026-12-18 — named, one home, no gloss · slide 5: 6 % already said on slide 2 — give it one home and say something new; slide 6: 50 bps already said on slide 2 — give it one home and say something new
- **Cleared before** on premarket-2026-12-18 by changing: `slides[2].fact` → Nvidia +11% on 17 Dec (Mint; ET at least 8.5%); Philadelphia semis index rose ag; `slides[2].rows[1].name` → Philadelphia semis index, second day; `slides[2].rows[1].value` → Up again
- **Cleared before** on postmarket-2026-12-18 by changing: `slides[2].dek` → If you hold IT stocks: the sector ended a six-day slide and lifted the Nifty 50.; `slides[2].heading` → Nifty IT stocks rose for the first time in seven sessions; `slides[4].dek` → Investors who bought at the ₹127 IPO price saw ₹178.07 at day one's close.

## Text contrast — failed in 5 of the last 10 posts
- **Needs:** WCAG AA
- **Last seen:** evening-2026-12-19 — 1 “Swipe →” 3.5:1
- **Cleared before** on midday-2026-12-19 by changing: `slides[0].chromeColors.swipe` → #111214; `slides[2].bullets[2]` → **Since listing:** the stock is down, and an index fund must still buy it.; `slides[5].copy[1]` → The 35% is the fall from the 52-week high of ₹537 to Friday's close.
- **Cleared before** on evening-2026-12-19 by changing: `slides[0].chromeColors.brand` → #000000; `slides[0].chromeColors.swipe` → #000000; `slides[0].chromeColors.swipeBg` → #F3EEE2; `slides[0].chromeColors.wm` → #000000

## Type case — failed in 5 of the last 10 posts
- **Needs:** no ALL-CAPS words (acronyms/tickers ok), no letter-spacing, no uppercase (engine/CAROUSEL.md)
- **Last seen:** midday-2026-12-19 — 8: 'Vedanta Aluminium joins a FTSE Russell i'; 7: 'Also ahead: the FTSE Russell inclusion d'; 8: 'Vedanta Aluminium joins a FTSE Russell i'
- **Cleared before** on premarket-2026-12-18 by changing: `slides[0].dek` → Micron's own outlook fell short after the close, even as chips ran.; `slides[0].sub` → Micron's outlook fell short after the close; the AI trade has two voices.; `slides[1].picture.medium` → glossy 3D product render; `slides[1].rows[0].name` → GIFT Nifty 25,781 vs previous close
- **Cleared before** on premarket-2026-12-18 by changing: `slides[0].title` → Chips surged. Nifty may rise.; `slides[1].dek` → For retail investors: GIFT Nifty, Nifty futures traded abroad, signals a higher ; `slides[2].fact` → Nvidia +11% on 17 Dec (Mint/Reuters); chip stocks extended 2 days of gains.; `slides[3].dek` → For holders of memory-chip stocks and Indian tech investors, Micron's weak outlo

## Follow slide — failed in 5 of the last 10 posts
- **Needs:** the last slide is a solo `end` slide: from 2026-11-30 its own head + sub tied to THIS story, no echo of the last 15 posts' follow lines or the library (engine/follow.py check; lines.json is inspiration only), "Follow The Rupee Magazine", no figures, ≤ 24 words (studio/follow/README.md)
- **Last seen:** evening-2026-12-19 — 29 words (≤ 24: one line + the follow)
- **Cleared before** on evening-2026-12-19 by changing: `slides[0].palette.accent` → #9E2F22; `slides[0].palette.ground` → #DDE7E9; `slides[1].textOn`; `slides[2].textOn`
- **Cleared before** on evening-2026-12-19 by changing: `acronyms[0]` → JNPA; `acronyms[1]` → TEU; `acronyms[2]` → DMIC; `acronyms[3]` → IITGNL

## Carousel chrome zones — failed in 5 of the last 10 posts
- **Last seen:** evening-2026-12-19 — text in the bar/footer zone: Essar Ports gets a l  → the carousel overlays the wordmark (top 124 px) and Swipe → (bottom 92 px): no data-t=chrome, nothing in those bands
- **Cleared before** on midday-2026-12-19-cover by changing: `dek` → Index-fund weight is not a view on price. Nuvama sees $320 million of buying.; `facts[0].cite` → NSE market data 2026; story notes.md; `facts[0].text` → 33%; `facts[1].cite` → Nuvama estimate; story notes.md
- **Cleared before** on evening-2026-12-19-cover by changing: `(no spec change: assets, page or engine)`

## Reader clarity — failed in 5 of the last 10 posts
- **Needs:** state the event, keep each figure in one place and label the comparison base
- **Last seen:** premarket-2026-12-21 — slide 2: GIFT Nifty: supply a cited marketMoves row
- **Cleared before** on premarket-2026-12-17 by changing: `slides[1].copy[5]` → Indian investors face a lower open.; `slides[2].copy[1]` → US investors saw AMD's share price rise 9.30%, Micron's 7.87%. A report says US ; `slides[2].dek` → US investors saw AMD's share price rise 9.30%, Micron's 7.87%. A report says US ; `slides[4].copy[0]` → Tankers reportedly hit near Hormuz; Brent rises.
- **Cleared before** on midday-2026-12-19 by changing: `artShelf.bookmark` → 20261128-191440-shots-34; `artShelf.why` → editor's note on it: a CEO caricature for a news item; Vedanta has a public-faci; `slides[1].palette.accent` → #A3140E; `slides[1].palette.ground` → #CDD3D8

## Same artist — failed in 5 of the last 10 posts
- **Needs:** a cover on the editor's artwork makes the post ONE artist's series: every slide 2…n−1 `medium: editor-art` in that art's material, light and finish (data made from the material, never a flat chart/riso/CG slide beside it); judged by eye in the review against the art (COVER-PLAYBOOK §7g, editor 2026-12-01)
- **Last seen:** premarket-2026-12-21 — slide(s) 2:None, 3:None, 4:None, 5:None, 6:None, 7:None leave the cover art's medium (daylight photograph with chalk doodle and marker overlay)
- **Cleared before** on midday-2026-12-18 by changing: `slides[5].medium` → editor-art; `slides[5].picture.medium` → editor-art
- **Cleared before** on postmarket-2026-12-18 by changing: `leaderFace.none` → Market wrap: the story is Friday's close across Nifty, Sensex and Bank Nifty, no; `slides[1].medium` → editor-art; `slides[3].medium` → editor-art; `slides[4].medium` → editor-art

## Cover readability — failed in 5 of the last 10 posts
- **Last seen:** premarket-2026-12-21 — local contrast below 4.5:1 on ‘their rally on Friday.’ — move the text off the artwork
- **Cleared before** on evening-2026-12-19-cover by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on premarket-2026-12-21-cover by changing: `(no spec change: assets, page or engine)`

## Words per slide — failed in 5 of the last 10 posts
- **Needs:** ≤ 38 a slide (≤ 50 on explainer, data, proof, slide-3 signature-follow, signature-return and body slides), burnt-in copy included; headings ≤ 12
- **Last seen:** evening-2026-12-19 — 2:text 16w, 4:text 15w · words/limit per slide 1:38/38 2:16/38 3:15/50 4:15/38 5:0/50 6:0/50 7:0/38 8:20/38
- **Cleared before** on evening-2026-12-18 by changing: `slides[0].dek` → Five members backed a 50 bps repo hike to 6%. One asked for 25 bps, one kept a n; `slides[0].kind` → cover; `slides[0].title` → Governor Malhotra wanted a sharper hike; one member said stop; `slides[1].chartArea` → 0.58
- **Cleared before** on evening-2026-12-19 by changing: `slides[1].text` → Essar Ports links the Dadri hub by rail to four ports.; `slides[3].text` → Two freight rail corridors meet at the hub.

## Say what happened — failed in 5 of the last 10 posts
- **Needs:** headlines, sub-headlines, rehooks and closers say what happened, never what didn't (editor 2026-11-25, E-048)
- **Last seen:** evening-2026-12-19 — slide 4: 'A freight corridor is a rail line built for '
- **Cleared before** on midday-2026-12-19 by changing: `slides[0].dek` → Index-fund weight is not a view on price. Nuvama sees $320 million of buying.; `slides[1].dek` → It listed on 15 June; the fall is measured from a 31 December 2025 reference pri; `slides[4].bullets[2]` → Vedanta's own buyback, with its board meeting on 22 December, is a separate even; `slides[6].copy[2]` → Also ahead: the FTSE Russell inclusion date.
- **Cleared before** on evening-2026-12-19 by changing: `slides[0].dek` → Dmic iitgnl awarded Essar Ports its first inland hub — 769 acres at Dadri, Great; `slides[0].sub` → Dmic iitgnl awarded Essar Ports its first inland hub — 769 acres at Dadri, Great; `slides[0].title` → Essar Ports won the Dadri hub contract; `slides[1].copy[0]` → Essar Ports links the Dadri hub by rail to the jnpa, Mundra, Kandla and Pipavav 

## Picture resolution — failed in 4 of the last 10 posts
- **Last seen:** evening-2026-12-19 — option-a.png 1280×1600 shown 1080×1350 (×1.69)  → a small picture is never shown soft: find the high-res original or upscale (python3 engine/upscale.py <file> --min-short <px>) to ≥ its shown size × scale — COVER-PLAYBOOK §7f; data-lowres-o
- **Cleared before** on evening-2026-12-17-cover by changing: `html` → poster.html
- **Cleared before** on evening-2026-12-19-cover by changing: `(no spec change: assets, page or engine)`

## Artwork shelf — failed in 4 of the last 10 posts
- **Needs:** the cover considered the editor's artwork shelf (RM Inbox bookmarks): the one it took, or none and why (COVER-PLAYBOOK §7e)
- **Last seen:** midday-2026-12-19 — no artShelf {bookmark|none, why}: run `schedule.py art auto <date> --slot <edition>` and let the poster-artist choose by fit
- **Cleared before** on midday-2026-12-17 by changing: `artShelf.bookmark` → editor-pick:bm-20261207-172447-shots-14; `artShelf.why` → the Rinpa gold-leaf painting whose line is "Gold is a neutral": gold leaf is the; `slides[1].palette.accent` → #7E5B0C; `slides[1].palette.ground` → #F6F5F0
- **Cleared before** on midday-2026-12-19 by changing: `artShelf.bookmark` → 20261128-191440-shots-34; `artShelf.why` → editor's note on it: a CEO caricature for a news item; Vedanta has a public-faci; `slides[1].palette.accent` → #A3140E; `slides[1].palette.ground` → #CDD3D8

## Script words only — failed in 4 of the last 10 posts
- **Needs:** every word on a slide comes from its public fields; briefs (art, artFact, look, motif, note, followCarrier …) never reach the picture (§7)
- **Last seen:** midday-2026-12-18 — slide 3: “Follow The Rupee Magazine — what RBI” is not in the slide's script (heading/dek/kicker/copy/rows/figures/foot) — briefs never reach the picture
- **Cleared before** on midday-2026-12-17 by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on midday-2026-12-18 by changing: `slides[2].follow3` → Follow The Rupee Magazine

## Grid crop — failed in 4 of the last 10 posts
- **Last seen:** postmarket-2026-12-18 — '18 December · Clos' 44–388  → the profile grid crops 34 px a side: keep cover text ≥ 54 px (aim 72) from the left/right edges
- **Cleared before** on midday-2026-12-17-cover by changing: `(no spec change: assets, page or engine)`
- **Cleared before** on postmarket-2026-12-18-cover by changing: `(no spec change: assets, page or engine)`

## Poster cover — failed in 4 of the last 10 posts
- **Needs:** python3 engine/poster.py render <poster> until it passes (for: carousel-cover); put its credits in the caption
- **Last seen:** evening-2026-12-19 — ✗ Editor art kept: coverTest.base (the editor's picture, upscaled with engine/upscale.py) is not a visible <img> in the poster — no code redraw of editor art, photo OR drawing (E-086)  → COVER-PLAYBOOK §7g: keep (the picture + our words) or
- **Cleared before** on premarket-2026-12-18 by changing: `slides[0].title` → Chips surged. India's up.
- **Cleared before** on postmarket-2026-12-18 by changing: `(no spec change: assets, page or engine)`

## No earth / noir — failed in 4 of the last 10 posts
- **Needs:** no earth ground (warm black, espresso, brown, umber, tan, stone) and no noir ground (black, graphite, charcoal) on any slide — editor 2026-12-01: 'remove Earthy Noir bullshit from everywhere'
- **Last seen:** evening-2026-12-19 — earth grounds (warm black/espresso/brown/umber/tan/stone) on slides [8]
- **Cleared before** on midday-2026-12-18 by changing: `slides[3].chromeColors.swipeBg` → #F2F1EC; `slides[3].chromeColors.wmBg` → #F2F1EC; `slides[3].palette.ground` → #F2F1EC; `slides[6].chromeColors.swipeBg` → #F2F1EC
- **Cleared before** on evening-2026-12-19 by changing: `slides[0].palette.accent` → #9E2F22; `slides[0].palette.ground` → #DDE7E9; `slides[1].textOn`; `slides[2].textOn`

## Body ≤ 25 words — failed in 4 of the last 10 posts
- **Needs:** under the heading, ≤ 25 words a slide — read at arm's length on a phone (SHAPES §6)
- **Last seen:** midday-2026-12-19 — slide 3: 30
- **Cleared before** on evening-2026-12-18 by changing: `slides[0].dek` → Five members backed a 50 bps repo hike to 6%. One asked for 25 bps, one kept a n; `slides[0].kind` → cover; `slides[0].title` → Governor Malhotra wanted a sharper hike; one member said stop; `slides[1].chartArea` → 0.58
- **Cleared before** on midday-2026-12-19 by changing: `artShelf.bookmark` → 20261128-191440-shots-34; `artShelf.why` → editor's note on it: a CEO caricature for a news item; Vedanta has a public-faci; `slides[1].palette.accent` → #A3140E; `slides[1].palette.ground` → #CDD3D8

## Body block — failed in 4 of the last 10 posts
- **Needs:** each body slide declares one block (rows · numbered · bullets · para) with its items; data slides with ≥ 2 figures use rows (§3)
- **Last seen:** premarket-2026-12-21 — slide 6: bullets with 2 items (3–5)
- **Cleared before** on premarket-2026-12-17 by changing: `slides[2].bullets[0]` → The Fed, the US central bank, raised rates a quarter-point last week; more hikes; `slides[2].bullets[2]` → Wall Street snapped a losing streak.
- **Cleared before** on midday-2026-12-19 by changing: `slides[0].chromeColors.swipe` → #111214; `slides[2].bullets[2]` → **Since listing:** the stock is down, and an index fund must still buy it.; `slides[5].copy[1]` → The 35% is the fall from the 52-week high of ₹537 to Friday's close.

## Cover typography — failed in 3 of the last 10 posts
- **Last seen:** premarket-2026-12-21 — headline occupies over 32% of the cover height; tighten the copy or type block
- **Cleared before** on premarket-2026-12-18-cover by changing: `coverTest.claim` → Chips surged. India's up.; `coverTest.world.headline` → Chips surged. India's up.; `title` → Chips surged. India's up.
- **Cleared before** on premarket-2026-12-21-cover by changing: `(no spec change: assets, page or engine)`

## Loop visible — failed in 3 of the last 10 posts
- **Last seen:** midday-2026-12-19 — peak 0.059 mean 0.038
- **Cleared before** on evening-2026-12-17-cover by changing: `motion.action` → the long manes of the moose and the eagle on the two unmarked stamps whip and st
- **Cleared before** on midday-2026-12-19-cover by changing: `motion.action` → The chairman slowly rocks his shoulders and head side to side without pause whil

## Plain English — failed in 3 of the last 10 posts
- **Needs:** explainer, proof, data and receipt slides speak in full, specific sentences (studio/SCRIPT-RULEBOOK.md §10)
- **Last seen:** midday-2026-12-19 — slide 6: % of what? 'The 35% is the fall from the 52-week hig'
- **Cleared before** on premarket-2026-12-18 by changing: `slides[2].copy[1]` → Follow The Rupee Magazine for the morning read before the bell.; `slides[7].fact`
- **Cleared before** on midday-2026-12-19 by changing: `slides[0].chromeColors.swipe` → #111214; `slides[2].bullets[2]` → **Since listing:** the stock is down, and an index fund must still buy it.; `slides[5].copy[1]` → The 35% is the fall from the 52-week high of ₹537 to Friday's close.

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

## Picture plan — failed in 3 of the last 10 posts
- **Needs:** every slide 2…n−1 declares picture {subject, kind, why}; metaphors only on the cover, slide 3 and the wild; no subject twice (§5)
- **Last seen:** premarket-2026-12-21 — slide 5: `picture` {subject, kind (document|leader|literal|market|metaphor|place|product), why} missing
- **Cleared before** on evening-2026-12-17 by changing: `slides[0].chromeInk` → dark; `slides[1].chromeInk` → dark; `slides[1].palette.ground` → #E7F0EA; `slides[2].art` → the bull from the cover looking back over its shoulder at a ringed calendar page
- **Cleared before** on premarket-2026-12-21 by changing: `slides[1].dek` → For Nifty investors, technology shares outpaced the broad index.; `slides[1].palette.ground` → #EAF0F2; `slides[1].palette.type` → #0E2433; `slides[2].follow3[0]` → Follow The Rupee Magazine for the next US close and the open it sets.

## Loop type clear — failed in 3 of the last 10 posts
- **Last seen:** postmarket-2026-12-18 — type over motion 0.288
- **Cleared before** on premarket-2026-12-16-cover by changing: `motion.review` → pass: right hand opens under the chip, chip tilts, a heat-vapour wisp curls up, 
- **Cleared before** on evening-2026-12-17-cover by changing: `(no spec change: assets, page or engine)`

## Paragraphs — failed in 3 of the last 10 posts
- **Needs:** no paragraph past 3 lines: facts go into rows · numbered · bullets (§3)
- **Last seen:** midday-2026-12-19 — slide 1: a 4-line paragraph “Index-fund weight is not a vie…” (≤ 3: rows · numbered · bullets)
- **Cleared before** on midday-2026-12-19 by changing: `artShelf.bookmark` → 20261128-191440-shots-34; `artShelf.why` → editor's note on it: a CEO caricature for a news item; Vedanta has a public-faci; `slides[1].palette.accent` → #A3140E; `slides[1].palette.ground` → #CDD3D8
- **Cleared before** on midday-2026-12-19 by changing: `slides[0].dek` → Index-fund weight is not a view on price. Nuvama sees $320 million of buying.; `slides[1].dek` → It listed on 15 June; the fall is measured from a 31 December 2025 reference pri; `slides[4].bullets[2]` → Vedanta's own buyback, with its board meeting on 22 December, is a separate even; `slides[6].copy[2]` → Also ahead: the FTSE Russell inclusion date.

## Slide size — failed in 3 of the last 10 posts
- **Needs:** every slide the cover's size: 1080×1350 portrait 4:5 (editor 2026-11-27)
- **Last seen:** evening-2026-12-19 — slide 1: no render; slide 2: no render; slide 3: no render; slide 4: no render; slide 5: no render; slide 6: no render; slide 7: no render; slide 8: no render
- **Cleared before** on premarket-2026-12-18 by changing: `slides[1].chromeColors.brand` → #A8231A; `slides[1].chromeColors.swipe` → #17191E; `slides[1].chromeColors.swipeBg` → #EDEDE9; `slides[1].chromeColors.wm` → #17191E
- **Cleared before** on evening-2026-12-19 by changing: `(no spec change: assets, page or engine)`

## Figures cited — failed in 3 of the last 10 posts
- **Last seen:** midday-2026-12-19 — no source: 33%, $320  → data-cite on the element, or a facts[] entry {text, cite} (two sources, as in notes.md)
- **Cleared before** on postmarket-2026-12-18-cover by changing: `facts[0].cite[0]` → https://nsearchives.nseindia.com/content/indices/ind_close_all_18122026.csv; `facts[0].cite[1]` → https://query1.finance.yahoo.com/v8/finance/chart/%5ENSEI; `facts[0].text` → Nifty 50 +0.27% on Friday (25,728.55); `facts[1].cite[0]` → https://nsearchives.nseindia.com/content/indices/ind_close_all_18122026.csv
- **Cleared before** on midday-2026-12-19-cover by changing: `dek` → Index-fund weight is not a view on price. Nuvama sees $320 million of buying.; `facts[0].cite` → NSE market data 2026; story notes.md; `facts[0].text` → 33%; `facts[1].cite` → Nuvama estimate; story notes.md

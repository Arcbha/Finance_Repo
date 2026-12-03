# postmarket-2026-12-03-cover — cover options (COVER-PLAYBOOK §11)

**Task:** the three cover options only, for post-market 3 December 2026 (8 slides, 1080×1350). No final build, no loop.
**Claim (verbatim):** "Banks sold off before the RBI spoke." · **Kicker:** "3 December · Close" ·
**Story:** Nifty −0.08% at 25,648.50 (almost flat) while banks were sold before tomorrow's RBI decision (PSU Bank −1.76%, Bank Nifty −0.80%, IT −0.77%) and pharma rose (+0.94%); VIX −4.7% to 15.33; RBI decides 4 Dec at 10:00 IST (repo 5.50%, October CPI 6.09%; consensus 25 bp, SBI Research/Nomura 50).

## Facts (slides 2–3 use rows 1–9, 14–15; both sources per row in the carousel notes)

| # | figure | source 1 | source 2 |
|---|---|---|---|
| 1 | Nifty 25,648.50, −0.08% | Yahoo `^NSEI` 25,648.50 (prev 25,670.00) | ET session wrap + Upstox 3 Dec: 25,648.50, −21.50 |
| 2 | Sensex 83,367.37, −0.31% | Yahoo `^BSESN` 83,367.37 | ET wrap: 263 pts lower (0.31%) at 83,367 |
| 3 | Bank Nifty 63,275.70, −0.80% | Yahoo `^NSEBANK` 63,275.70 | Moneycontrol/Upstox 63,275.70, −509.85 |
| 4 | PSU Bank −1.76% | Yahoo `^CNXPSUBANK` 9,413.80 (prev 9,582.30) | Upstox wrap −1.76% |
| 5 | Nifty IT −0.77% | Yahoo `^CNXIT` 32,296.95 (prev 32,547.25) | Upstox −0.77% |
| 6 | Nifty Pharma +0.94% | Yahoo `^CNXPHARMA` 29,890.80 (prev 29,612.60) | Upstox +0.94% |
| 8 | India VIX 15.33, −4.7% | Upstox 15.33, down 4.73% | Yahoo `^INDIAVIX` 15.3125 (prev 16.10) |
| 9 | breadth 1,767 up / 1,842 down | Upstox advances 1,767, declines 1,842 | DSIJ advances 1,767, declines 1,824 |
| 14 | RBI 4 Dec 10:00 IST; repo 5.50%; CPI 6.09% | Mint 3 Dec (MPC date/time) | ET Now + Hindu BusinessLine preview |
| 15 | 25 bp consensus vs 50 bp (SBI Research, Nomura) | Mint 3 Dec (Reuters poll of 61) | Moneycontrol poll of 14 (evenly split) |

## Art, upscale chain (studio/UPSCALE.md), marks

- Source: `studio/editor-assets/postmarket-2026-12-03/cover-bm-20261128-191440-shots-20-postmarket-2026-12-03.jpg` (524×406, flat two-colour screenprint: black silhouette holding a disc aloft, red halftone field, darker hatched brush strokes). Original untouched.
- Both upscalers made and compared at 100 % as the SOP asks: Real-ESRGAN ×4 (`cover-art-x4.png`, 2096×1624) turned the dot screen into a brick-like texture — rejected; Lanczos ×4 (`assets/cover-art-lanczos-x4.png`, 2096×1624) keeps clean round dots — kept (it is ample: shown at 1080 CSS / 2160 at 2×, up ≤1.03).
- Plate `assets/cover-plate.png` 2160×2700 (`recipes/screenprint_float.py`): art scaled to the frame height, centre crop, flat deep-vermilion panel `#8C1E11` from y 1600, the silhouette cut back out of its own near-black pixels (feathered) so it stands in the ink; press mottle on the panel. No code drawing of the figure.
- Marks: checked the upscaled art and every crop at 100 % — no signature, watermark, licence or credit mark. Nothing needed removing.
- Option b plate `assets/cover-plate-b.png`: a's pixels, value gradient map into color.json `options.b` (ink #07231C → hatch #084F41 → field #0B6B57 → bright #0F8A6E). No redraw, no relayout.

## The wild option's picture

- `assets/nse-building.jpg` — National Stock Exchange of India, Wikimedia Commons, CC BY-SA 4.0: https://commons.wikimedia.org/wiki/File:National_Stock_Exchange.jpg (3840×2560 thumb served at 2400).
- The NSE wordmark is cropped out of every c crop (cover x 0–2048, slide 2 x 200–2248, slide 3 x 300–2348 of 3840); checked the right edges at 100 %, no mark.
- Two-ink map: paper highlights, vermilion building, ink shadows, press grain; the sky is left as unprinted paper (the verdict not printed yet).
- Looked at and set aside: BSE building front/night/tower (`File:BSE - Bombay Stock Exchange Building.jpg`, `File:Bombay stock exchange market.jpg`, `File:Bombay Stock Exchange 2.jpg`), Dalal Street sign (`File:Dalal Street Sign Board.jpg`) and the old RBI tower (`File:RBI-Tower.jpg`) — the first two carry a large third-party mark or a burnt-in date stamp, the others are too small/hazy for a 2× poster. Logged in `assets/library.json`.

## References and what they taught

- The editor's screenprint (the base, §7g `reimagine`): its own ink logic — a flat halftone field, one black silhouette, no second colour, the disc as the raised object.
- Taste sheet (`taste-sheet.jpg`, 96 pictures, 11 used): the art's own bookmark (20261128-191440-shots-20, used) and 20261128-191440-shots-18 ("replace the text on the cover with the headline you want, in the same font") — so the claim is set in the print's own poster voice, a high-contrast serif in cream, not a stock sans. The print-heavy half of the sheet (screenprint / riso / two-ink portraits) confirmed the medium for the wild option.
- No reference card is tagged `poster` in `references/index.json`; the editor's picture is the studied reference here.

## The three concepts (studio/posters/postmarket-2026-12-03-cover/concepts/)

- **a · same-art — "The decision held aloft":** the editor's screenprint kept as its own medium, re-composed for this story: the figure holds the disc (tomorrow's decision) aloft; the flat deep-vermilion panel across the foot is the selling already done; the claim set in cream (150 px, contrast 8.0) with one lime full stop. Covers + slides 2–3.
- **b · new-palette — "The same print, viridian":** exactly a's pages and pixels, gradient-mapped into the colorist's `options.b` (viridian / nectarine). Same composition, colder world.
- **c · wild — "The exchange, left blank":** a real photograph of the NSE printed as a two-ink plate, its sky left unprinted (the verdict is not printed yet); claim in ink on the blank sky; slides as a paper data card laid on the print and the entrance steps fading into the deep ink.
- **Chosen: a.** The cover is on the editor's art, the last cover-option pick was also the same-art option (`studio/cover-picks.jsonl`), and a keeps the artist's hand while doing something new with the story; it clears the floor most strongly (one focal point, 8-word claim, 150 px, 8.0 contrast, 11 words in 2 groups). `lineage.jpg` = the editor's picture | option a.

## Loops (what changed)

1. Upscaler audit: kept Lanczos (AI made bricks); cropped the figure to fill the 4:5 frame; cut the silhouette back over the deep panel.
2. Cover type: 3 lines at 150 px cream on the ink, kicker lifted off the claim and the lime dash given room; the claim's last stop turned lime (one accent).
3. Slide 2 (a/b): the first band used a crop of the art that carried the disc/head — replaced with a CSS halftone screen so no round prop travels to slide 2; the PSU Bank −1.76% moved into a highlighter chip.
4. Slides: chased tight spacing (headline vs tile labels on c-2, headline vs body on c-3) and warmed c-2's card to `#F6EFE4` so it sits on the print.
5. Colour tidy: every colour on the concept pages is a color.json token (alpha only from the approved rgba list; gradients use `transparent`, not a new rgba).

## New move

`silhouette-cut-back-into-ink-panel` — the picture's black silhouette is masked from its own near-black pixels and printed back over a flat ink panel that has replaced the ground beneath it. (Other moves used: deep-ink-claim-panel, halftone-dot-band-as-ground, spot-colour-highlighter-chip, blank-sky-unprinted-verdict.)

## Open doubts

- b's figure sits black-ink-on-deep-viridian, so its lower body is quiet against the panel; readable at 1× but a's separation is stronger.
- c's slide 3 band is the building's top (the entrance sits low); a tighter entrance crop would need a second upscale, deferred until the editor picks c.
- The final render audit (gates "Editor art kept", "Cover budget", "Cover test") runs only after the pick, when poster.html is built from the chosen option.

## Final build — the editor chose option **a** (same-art)

- `poster.html` is concept **a** finished: the upscaled print as the picture (`assets/cover-plate.png`, the editor's own pixels, cut back into the ink panel), the claim set in the print's own poster serif (DM Serif Display), the kicker "3 December · Close" on the deep ink panel, one lime full stop. Options b and c were not built into the post.
- Claim 132 px (fitted, never above 132) at y 872; kicker 44 px at y 796 → kicker→claim 32 px (house tag→hero scale); claim 72–1012 px wide (≥ 68 px clear of the 3:4 grid crop); nothing in the carousel's top 110 / bottom 92 bands. Audit: **PASS** (only taste signal ◦ Cover route).
- Date label fix: set in DM Serif Display 44 px — Satoshi's "3" was read as "5" by the OCR date gate on the red panel; the serif reads "3 December · Close" cleanly in the gate's band pass.
- Upscale/marks unchanged from the concept stage (Lanczos ×4 kept; no signature, watermark or credit mark on the art).

## Taste signals (audit ◦) — why the poster is better without the change

- **Cover route** (metaphor, and the previous two covers were metaphors): the editor's pick *is* this metaphor — the held disc is the pending RBI call — and the picture is the editor's own artwork, so the route is the brief, not a choice left to this run. The next carousel cover should be **direct** to rebalance (noted for the learner).
- (No other ◦ on the poster.)

## Loops in the final build
1. Claim fitted to 132 px (not 150) so the kicker keeps its 32 px gap and the claim stays clear of the Swipe band.
2. Kicker set in the serif at 44 px and the lime dash dropped: the date gate now reads the day.

## Round 2 — the figure printed into the plate (freshness E147)
The plate is rebuilt (`recipes/screenprint_float.py`, `assets/cover-plate.png`): the deep-ink panel now has a torn edge, and the figure is printed INTO the plate — the print's dot screen runs through the body (a rotated 15° lattice in the two reds), the silhouette edge is rough, and a misregistered red pass catches it just outside. No flat pasted cut-out. Claim, kicker, size, palette and type are unchanged; the poster audit still passes (depth 27 % flat / 3.41).

## Cover loop (single shot)
`loop.mp4` — 4.0 s, 25 fps, 100 frames. The print pushes in 6 % and lifts 20 px while a cream light pass crosses it, then returns; the text never moves. Frame 0 vs poster.png Δ 0.5; motion peak 36 % / mean 24 % of the frame (gate ≥ 10 / ≥ 5). Slide 1 clip window: `from: 0, to: 4` (the loop opens and ends on the finished poster).

## Editor override · 3 December cover revision

The falling cut across the SBI storefront shows the sell-off before the reader reaches the headline. The Jhunir branch photograph is printed in the existing inks. The red field visible inside the cut comes from the editor’s screenprint. Slide 3 returns to the branch with a closer proof of its fascia. The printed arrow conveys direction only. [Branch photograph](https://commons.wikimedia.org/wiki/File:State_Bank_of_India,_Jhunir_branch.jpg).

# varmora-granito-q2 — director notes

## Angle · visual idea · signature
- **Angle:** profit up 206% in its first results as a listed company, yet the stock sits below its ₹148 IPO price — the gas shock that shut Morbi still hangs over every tile stock (Kajaria −2.6%, Somany −10.1% since 29 Sep).
- **Visual idea:** the reel is a tile factory floor — a glazed-tile floor background, the hook figure fired onto a tile, peers as showroom samples, and a tiler's laser level at the IPO price that the stock has to reach (never said aloud, T8).
- **Signature (RollerKiln):** a drawn roller kiln in cross-section — gas burners, turning rollers, tiles glowing through the fire zone. 1st (7.5 s, cold): burners gutter out on "shut", tiles stop. Return (12.6 s, relit): burners re-ignite left→right, fired tiles drop onto a pallet stack that climbs past last year's dashed stack as ₹44 Cr lands. ≈5.9 s in all.
- **Signature subtitle (`kiln`):** words leave the kiln — each sense group rolls in from the left along a conveyor of turning roller dots, glowing burnt-orange hot and cooling to ink within ~0.8 s; a heat line under the words is hot at the newest word and cooled behind; the emphasised word stays hot. 10/13 cues (wipe over the two photo cues, serif on the payoff).

## Techniques (cards: x-2112030785037594624 'Subtitle play 1', x-2110086295242625024 'Motion fluidity' — from index.json techniques, no sheets opened)
- Small lead-in + one hot key word → our own `kiln` cue (T10, T12 sense groups, P9).
- Camera punch on THE word, held (CAMERA.md tiers; T11): punch on "too", pull-reveal on the kiln return, whip on Headline→Board. 3 accents, ≥5 s apart.
- Oversized figure / one hero per frame → TileHook's +206% fills the tile (F22, F3).

## Shot plan (estimated timings) — rev 2 after audit (signature adjacency, event gap, kiln layout)
| line | shot |
|---|---|
| Varmora Granito's profit jumped 206% last quarter. | TileHook — +206% lands at end of "percent" (0–3.5) |
| The stock trades below its IPO price. | B-roll pair: Varmora interior @quarter, Varmora bathware @IPO (3.5–7.5) |
| In March, a gas shock shut Morbi's tile plants. | RollerKiln cold (7.5) — burners gutter out on "shut" → B-roll gas cylinders @Morbi's |
| Then they restarted. | B-roll 2nd photo: Morbi loading bay @restarted (over PalletStack's entry) |
| Q2 profit: ₹44 Cr, from ₹14.4 Cr a year ago. | PalletStack — tiles drop onto a pallet past last year's dashed stack (punch on Q2) |
| Thursday, Varmora rose 1.7% | HeadlineProof |
| as the Nifty fell a third day … Kajaria down 3%, Somany 10%. | SampleBoard (whip in); since-listing count runs over "down 11%", settles on its end |
| The line to clear: ₹148. | RollerKiln RETURN (pull reveal): kiln fires again below, laser level at the IPO price, close ₹135.12 under it, gap shades |
| — | EndBrand |
Signature: 7.5–11.1 s + 29.1–31.1 s ≈ 5.6 s, three shot types between. B-roll 21.1%, 4 photos.

## Numbers spoken → source (two each)
- 206% (Q2 PAT YoY, ₹440 mn vs ₹144 mn): company press release (NSE filing 19 Oct) · Mint 22 Oct · univest.in (205.7%) → prices.json figures.Q2_PAT_GROWTH
- ₹44 Cr / ₹14.4 Cr Q2 PAT: press release · Mint · univest (₹43.96 / 14.38 Cr) → figures.Q2_PAT
- 1.7%: VARMORA 21 Oct 132.87 → 22 Oct 135.12 (+1.69%), NSE bhavcopy + Yahoo. Mint/screenshot say 1.60% (intraday/print time); we use closes.
- "third day" Nifty: 16 Oct 23,146.15 → 19 Oct 22,888.95 → 21 Oct 22,811.35 → 22 Oct 22,687.65 (NSE ind_close_all + Yahoo ^NSEI; 20 Oct no session).
- 11%: VARMORA 29 Sep close 152.19 → 22 Oct 135.12 = −11.2% (NSE + Yahoo).
- 3%: KAJARIACER 1,190.50 → 1,159.60 = −2.6% · 10%: SOMANYCERA 613.85 → 551.75 = −10.1% (NSE + Yahoo).
- ₹148 IPO price: press release · 5paisa · Groww (also NSE bhavcopy PREV_CLOSE on listing day = 148).
- Peers by market cap (22 Oct, approx.): Kajaria ≈ ₹18,500 Cr, Somany ≈ ₹2,300 Cr, Asian Granito next (dropped from voice for length). Cera = sanitaryware, excluded.

## Assumptions / open items
- Window = listing-day close 29 Sep → 22 Oct close (22 Oct bhavcopy already final on NSE).
- "last quarter" = Q2 FY27 (Jul–Sep 2026).
- Analyst levels (₹124 / ₹146 / ₹170) and the "500%" H1 figure are single-source (Mint quotes) — not used.
- Gas photo (PTI, 10 Mar 2026, via The Wire) shows LPG/propane cylinders in Gujarat's factory belt; not labelled as Morbi on screen. Loading-bay photo is Al Jazeera's Morbi report (Apr 2026, sanitaryware unit) — no on-screen label either.
- Mint article hero is AI-generated → not used (editor note).

## Assets (sources in assets/sources.json)
- headline.png — livemint.com article (Playwright crop)
- photo-interior.jpg — https://cdn.varmora.com/payload-media/responsive/pigmenta-maroon-3072x2047.webp (Varmora product shot)
- photo-gas.jpg — https://cms.thewire.in/wp-content/uploads/2026/03/PTI03_10_2026_000423B.jpg (PTI)
- photo-bathware.jpg — https://cdn.varmora.com/payload-media/responsive/bathware-product-category-3072x2047.webp (Varmora product shot)
- photo-plant.jpg — https://www.aljazeera.com/wp-content/uploads/2026/04/SUM_8809-1776682488.jpg (Al Jazeera, Morbi)
- No logo: Wikipedia has no page; varmora.com serves no SVG/≥800px mark. Not needed by any shot.
- All four upright on assets/contact.jpg; EXIF orientation 1/none (T14).

## Reel-local code (learner: promote if published)
shots/TileHook.js · shots/RollerKiln.js · shots/PalletStack.js · shots/SampleBoard.js · shots/look.js (background `glaze-floor`, caption `kiln`).

## Script v2 (stakes) — 2026-10-22, editor verdict T15 (old script kept as script-v1.md)
- **Stake type: advice-question, with a fear opening.** "Small caps just lost 9% in six weeks. Time to buy?" The viewer's own small-cap money is the stake; Varmora becomes the *evidence* (one stock that beat the fall), not the headline. Matches the editor's own example for this story and Mint's "Should you buy?" framing, without a call (SEBI: question + attributed view only).
- **Re-hook (≈4.8 s, [context]):** "Thursday, one went the other way." Proof sharpens the question (206% profit, yet below the ₹148 IPO price; tile peers down too); turn = KC Securities' ₹146 resistance (single-source, attributed by name, HOOKS §3); payoff answers the hook honestly ("One green stock isn't a small-cap bottom") and hands back the level.
- **Rejected hooks:** (1) FOMO "A stock up 206% while the market fell. Missed it?" — 206% is profit, not price; the stock is −11% since listing, so the FOMO would mislead. (2) Thriller "₹148. Varmora has to get back above it." — a one-stock countdown, narrower stake than the small-cap question the viewer already has.
- Dropped from v1: the Nifty "third day" line (replaced by the sharper small-cap −1.1% contrast), ₹44 Cr / ₹14.4 Cr (kept on screen-able in figures, not spoken), "since listing −11%" (still in prices.json). ₹170 not spoken (length).
- **Shot list is now stale** (anchors on "jumped", "restarted", "clear", "Nifty" no longer spoken) — re-anchor in Phase B.

### New data (two sources each, in prices.json series + checks)
- 9%: Nifty Smallcap 250, 8 Sep 2026 close 18,527.20 (its 2-year closing high) → 22 Oct 16,856.20 = −9.0% · NSE https://nsearchives.nseindia.com/content/indices/ind_close_all_08092026.csv + ind_close_all_22102026.csv · Yahoo NIFTYSMLCAP250.NS (18,527.199 / 16,856.199). "six weeks" = 8 Sep → 22 Oct.
- 1.1%: Nifty Smallcap 250 21 Oct 17,041.95 → 22 Oct 16,856.20 = −1.09% · NSE ind_close_all_21102026.csv / 22102026.csv (change −185.75, −1.09%) · Yahoo (17,041.949 / 16,856.199).
- ₹146 resistance: KC Securities (Mahesh M Ojha) quoted in Mint 22 Oct — single source, spoken only attributed.
- Context (not spoken): Nifty 50 over the same 8 Sep → 22 Oct window 23,635.10 → 22,687.65 = −4.0% (NSE ind_close_all_08092026 + Yahoo ^NSEI).

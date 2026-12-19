# Desk picks · postmarket-2026-12-18 (Fri session close)

Checked: carousel.json (8 slides, all planned copy), notes.md, pre-build audit digest. No edits made.

## Picks

| # | Slide | Judgement | Scores (useful · fresh · balanced · sourced · safe) |
|---|---|---|---|
| 1 | Cover "Nifty lost the week, PSU banks didn't" | Good: the literal verdict, day vs week split is in the dek | 2 · 2 · 1 · 2 · 2 |
| 2 | Market closes rows | Nifty/Sensex/Bank/VIX right; Sensex weekly −1.12% is single-outlet (Mint) and its weekly base is not in notes.md | 2 · 2 · 1 · 1 · 2 |
| 3 | Tech snap | "six straight falls" / "first rise in seven sessions" agree; picture is a PSU-bank branch for an IT slide | 2 · 2 · 1 · 2 · 2 |
| 4 | Sector leaders/laggards | PSU Bank +3.13%, Pharma +1.48%, Realty −1.83%, Private Bank −0.46% match NSE; the lead sentence is right | 2 · 2 · 2 · 2 · 2 |
| 5 | Atomberg +40.21% | ₹178.07 vs ₹127 and 31% listing premium match notes (BS, Kotak Neo); "above its IPO price" — ₹127 is the band top, label it | 2 · 2 · 1 · 2 · 2 |
| 6 | Stocks in the news | IndusInd +3.02% (RBI nod to Kotak 9.99%), Urban record ₹206.25, Krsnaa +15.39%, Waaree −8.28%, Shriram +2.00% all in notes; Krsnaa as "best of these" is true | 2 · 2 · 2 · 2 · 2 |
| 7 | Flows | FII ₹4,126 cr / DII ₹151 cr provisional (FE, CNBC); "If you trade the open on Monday" is a reasonable, non-predictive hook | 2 · 2 · 2 · 2 · 2 |
| 8 | End card | Clean repeat of the verdict, no new claim | 2 · 2 · 1 · 2 · 2 |

Balance: macro (Nifty, flows, oil, world) + sector (PSU banks, IT) + stock-specific (Atomberg, IndusInd/Kotak, Urban, Krsnaa, Waaree) — format mix filled. Safe: no buy/sell/target, provisional flows labelled. Not a repeat of the last 5 posts (sameness: nothing resting). No calendar hook already past: 21 Dec rejig and 22 Dec Vedanta board are ahead.

## Verdict: 3 changes

1. **Slide 2 — marketMoves is missing.** The slide has `rows`/`figures` but no `marketMoves` object; SLIDE-REVIEW § Market desk requires it on postmarket slide 2. Add `marketMoves` keyed "Nifty 50", "Sensex", "Nifty Bank" with previous close + value + cite (n50cl: 25,666.70→25,728.55; bsncl: previous close not in notes — add it or drop the Sensex move note; nbnk: 63,250.90→63,909.60), signed percentages, baseline labelled "vs previous close". Also: row note "−1.12% on the week" has no weekly base in notes.md — supply the 11 Dec Sensex close with a second source, or state only the 18 Dec close.

2. **Slide 3 — picture and `cite` do not match the slide.** `picture.subject` is a PSU-bank branch wall and `cite` is `psubk`, but slide 3 is the Nifty IT snap (`nit`). Ask the art pipeline for an IT/metaphor picture and set the citation to the Nifty IT key; also the "Weight: IT is a heavy slice of the Nifty 50" bullet is unsourced — add the Nifty 50 sector weight with a second source or drop the bullet.

3. **Slide 5 — "above its IPO price" overstates the base; premium is not labelled SINGLE.** ₹127 is the upper end of the price band in notes.md, and the 31% listing premium is sourced Business Standard + Kotak Neo (fine) — change the heading/dek to "above its ₹127 IPO band / issue price" and the item text to "its ₹127 price band top". Optionally add the leaderFace decision the planner must make: S6 is about Kotak (RBI nod, IndusInd) — COVER-PLAYBOOK §7h wants Uday Kotak if the primary face is required on this post; carousel.json has no `leaderFace` recorded.

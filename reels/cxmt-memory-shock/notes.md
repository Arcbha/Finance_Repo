# CXMT — server DRAM due end-2026; 12 Oct memory sell-off

Source article: screenshots supplied 13 Oct 2026 (Mint, published 12 Oct 2026 09:15 PM IST, A Ksheerasagar)
Reel slug: cxmt-memory-shock · Built: 2026-10-13
Canvas / pattern / side / ticker y / accent / background move → reel.json (the audit reads it from there)
Rotation check: previous reels printed by `npm run new` → none exist; free choice at build

## Stage locks
Script locked: 2026-10-13 · VO measured: yes (37.57s, ElevenLabs one take, hash 3ae214e6e8dc) · Storyboard rows: 5
Script changed after VO? no

## Data cross-check
<!-- The numbers themselves live in prices.json (points + checks). This section is the human-readable trail. -->
Non-Indian listing → Source 1 = home exchange (Nasdaq API), Source 2 = Yahoo Finance chart API. Read 13 Oct 2026.

MU — plotted line, the 12 OCT session (9 Oct close → 12 Oct close)
  Nasdaq historical API, read 13 Oct 2026:  9 Oct close 1,029.00 · 12 Oct close 989.04
  Yahoo Finance chart (MU), same:           1,029.00 · 989.04
  Recomputed: −3.883% → −3.9% — the on-screen hero, matching the locked script's spoken figure
  Corporate actions in window: none (Yahoo adjclose == close on every point)
  Last trade: 12 Oct 2026 (Mon session; news traded) → solid line
  No multi-day change is shown on screen (director's call, 13 Oct): the chart is the 12 Oct session only, so the hero equals the voice. The 2 Oct check row is retained but unused.

^IXIC (Nasdaq Composite, home exchange = Nasdaq) — 12 OCT comparison figure
  Nasdaq historical API (COMP):  9 Oct close 27,366.17 · 12 Oct close 27,245.90
  Yahoo Finance chart (^IXIC):   27,366.17 · 27,245.90
  Recomputed: −0.4395% → −0.4%

NVDA was checked (12 Oct close 226.32, low 224.90, −1.291%) and cut from the script at revision 2 — checks dropped from prices.json, trail kept here only if needed.
Article's intraday prints (−2% NVDA, −5% MU, −0.46% at 27,240) were mid-session snapshots; reel uses closes.

Event markers:
  2026-10-10 — CXMT 4F² reveal, Cao Kanyu, Shanghai industry event — source: technode.com/2026-10-12 + trendforce.com/news/2026-10-12
  2026-10-12 — US chips sell-off session — source: Nasdaq/Yahoo historical (traded session)

Other figures on screen (deal size, headcount…):
  Fifth-generation line (= G5) in mass production September 2026 — source 1: Mint screenshot, "fifth-generation DRAM manufacturing platform, known as G5" · source 2: TrendForce (trendforce.com/news/2026/10/12/news-cxmt-accelerates-4f²-dram-push-eyes-year-end-server-ddr5-rdimm-launch/), "fifth-generation DRAM platform (G5)"
  Smaller memory cell shown Shanghai 10 Oct 2026 · server DRAM landing by end-2026 — source 1: Mint screenshot (assets/) · source 2: https://technode.com/2026/10/12/cxmt-plans-next-generation-ddr5-server-memory-using-denser-dram-architecture/
  Dropped for want of a second source: "300+ patent families", "founded 2016", Brent $108.81, SK Hynix −4.3%, Marvell −4.2%.

## Visual assets
| Asset file | What | Source URL | Treatment |
|---|---|---|---|
| assets/dram-chip.jpg | Micron DRAM die macro (the product) | https://commons.wikimedia.org/wiki/File:Logo_ns50xu_-_MT_48LC4M16A2_-_John_McMaster.jpg | duotone, neutral ink ramp; focus 50% 50%, ≤3% push; credit line "Photo: John McMaster · CC BY 4.0" |
| assets/dram-module.jpg | DDR5 SO-DIMM module — sourced, NOT used | https://commons.wikimedia.org/wiki/File:Ramaxel_16_GB_DDR5-5600_SO-DIMM_memory_module.jpg | rejected: the retail label dominates every crop that fits the frame |
| assets/micron-logo.png | Micron Technology mark (2024) | https://commons.wikimedia.org/wiki/File:Micron_Technology_logo_2024.svg | full colour, small, on a light LogoPlate — mark is black-on-alpha, so it needs the light plate on the ink canvas |
| assets/cxmt-logo.png | ChangXin Memory Technologies mark | https://en.wikipedia.org/wiki/File:CXMT.svg (credit: cxmt.com) | full colour, small, on a light LogoPlate |
Searched but not found: CXMT fab/company photo (nothing on Commons above ~600px) → not asked for; Samsung and SK Hynix marks exist but the so-what row uses typographic name plates, so they were not downloaded.
Third-party marks used: Micron logo (PD-textlogo, trademarked) · CXMT logo (PD, trademarked) · Micron DRAM die photo (CC BY 4.0, John McMaster) — editorial identification only, never beside the wordmark.
Ticker items (all double-checked closes): MU −3.9 · NVDA −1.3 · NASDAQ −0.4.
Rejected: the Mint article's feature image from the supplied screenshot — rights unverifiable, not used as an asset.
Config (reel.json): canvas ink / pattern grid / side dark / ticker y 280 / accent #7d9dff (6.9:1 on the dark caption plate) / backgroundMove = two grid layers drifting on opposing diagonals, 28s cycle. No earlier reels exist, so rotation is free; `npm run new` printed no history.

## Frames — motion audit
| # | Beat | Primary motion | Ambient motion | Breather |
|---|------|----------------|----------------|----------|
| — | (filled at storyboard) | | | |

## Unsourced / omitted
SK Hynix and Marvell moves, oil thread, patent count, founding year — article-only or single-source, kept off screen.
Causation: Mint's standfirst says investors "reacted to" CXMT; single-source, so script says "the same week" — no causal claim.
"Fourth supplier": Mint names Samsung, SK Hynix, Micron as the world's largest memory makers; CXMT entering server DRAM makes four. Count, not a quoted figure.
India angle: skipped — no two-source backing found for an Indian-investor impact line.

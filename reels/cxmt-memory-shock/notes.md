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

MU — 1 MONTH window (14 Sep → 12 Oct 2026), reaction 12 OCT · plotted line
  Nasdaq historical API, read 13 Oct 2026:  14 Sep close 924.03 · 9 Oct close 1,029.00 · 12 Oct close 989.04
  Yahoo Finance chart (MU), same:           924.03 · 1,029.00 · 989.04
  Recomputed: 12 Oct vs 9 Oct −3.883% → −3.9% · 14 Sep → 12 Oct +7.04%
  Corporate actions in window: none (Yahoo adjclose == close on every point)
  Last trade: 12 Oct 2026 (Mon session; news traded) → solid reaction segment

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
| (to source at asset phase) | | | |
Searched but not found: — → asked user: no
Third-party marks used: — (decided at asset phase)

## Frames — motion audit
| # | Beat | Primary motion | Ambient motion | Breather |
|---|------|----------------|----------------|----------|
| — | (filled at storyboard) | | | |

## Unsourced / omitted
SK Hynix and Marvell moves, oil thread, patent count, founding year — article-only or single-source, kept off screen.
Causation: Mint's standfirst says investors "reacted to" CXMT; single-source, so script says "the same week" — no causal claim.
"Fourth supplier": Mint names Samsung, SK Hynix, Micron as the world's largest memory makers; CXMT entering server DRAM makes four. Count, not a quoted figure.
India angle: skipped — no two-source backing found for an Indian-investor impact line.

# flow-2026-12-21 — desk final (look B, Maruti Suzuki India)

Verdict: **PASS** (reader only; no edits, no render)

## Figures, units and denominators (checked against notes.md and flow.json)
- Unit: INR million, consolidated, unaudited; Q2 FY27 (quarter ended 30 Sep 2026) vs Q2 FY26 (quarter ended
  30 Sep 2025). Denominator = consolidated revenue from operations 533,555 / 423,442.
  Basis: 374,885 + 59,410 − 28,392 = 405,903 → 76.07 → **₹76.1**; 23,505 → **₹4.4**;
  58,086 − 1,580 = 56,506 → 10.59 → **₹10.6**.
  Operating earnings (before interest, depreciation, tax; excludes other income and JV/associate share):
  47,641 / 533,555 = 8.93 → **₹8.9**; prior 50,860 / 423,442 = 12.01 → **₹12.0**. Gap −308 bps, as S2 states.
- Printed bands: 76.1 + 4.4 + 10.6 + 8.9 = 100.0 ✓; flow.json links from hub sum to 100.0 ✓.
  Bar geometry (layout.json, design px): mat 197.1 · staff 11.4 · other 27.5 · ebitda 23.1 = 259.1 = hub 259
  (scale 2.59 px/unit) ✓. Still pixels: bar rows at 840×1.5 = 1260 read blue/blue2/yellow/red; nothing in the
  right 12 columns (x ≥ 1068) of the 1080 frame — no clipped label.
- Sources: three URLs in flow.json and notes.md — company PDF p.5, financialfilings.com transcription,
  stocksigma.ai EBITDA/margin. Two per figure; no news source named.

## Still (frame-0060.png), read only
- Headline "For every ₹100 Maruti / sells, only ₹8.9 / is operating earnings", ₹8.9 in the highlight run;
  subtitle defines "₹100 of consolidated revenue · Q2 FY27 (quarter ended 30 Sep 2026) / Operating earnings =
  before interest, depreciation and tax". Before-interest-depreciation-tax, not net profit, not cash, stated.
- Right-hand labels sit below their own bars with ₹ value, name and note. Red band (red bar + red band tint)
  is the focus. Footer: "A year ago it kept ₹12.0 per ₹100 — less room to absorb costs" and source line with
  "(INR mn)". Brand The Rupee Magazine at bottom-right; fixed look B palette only in flow.json.
- Audit: `PASS · flowviz · look B · checks ✓ · colour gate ✓ · layout ✓ · loop ✓`. Loop frames:
  frame-0188 ≡ frame-0000 byte-identical; 0187→0188 step 0.13 (seam ≈ normal).
- Content: no investment advice, no target/price claim, no hype, no forecast; "less room to absorb costs" is
  the stated takeaway; no assertion about share price or margin direction beyond the two quarters shown.

## Watch-items (optional, not blocking; planner may carry or leave)
- Nothing beyond the caption is missing: the still states the two-quarter comparison (₹8.9 now vs ₹12.0 a year
  ago, "less room to absorb costs"), which is the everyday read for a first-time investor. If a car-buyer
  line is ever wanted, keep it in the footer/takeaway and keep the "INR mn" tag.
- Title line 2 could read "sells, only ₹8.9" without changing meaning; the current break is the reference
  look B ladder and reads clearly.

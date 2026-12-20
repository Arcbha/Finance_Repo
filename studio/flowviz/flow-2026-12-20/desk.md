# flow-2026-12-20 — desk final (look C, Reliance)

Verdict: **CHANGES — 1 round** (reader only; no edits made in this stage)

## Verified against sources (notes.md § facts, p.8 of 20 + Finology Q2 tables)
- Q2 FY26: 15,008 · 18,882 · 6,817 · 5,002 · 2,771 = 48,480 ✓ (printed on still: all five left labels
  read `Refining & chemicals 15,008`, `Digital/Jio 18,882`, `Retail 6,817`, `Oil & gas 5,002`, `Others 2,771`).
- Q2 FY27: 25,203 · 22,223 · 6,120 · 4,901 · 2,777 = 61,224 ✓ (all five right labels read correctly).
- O2C YoY 25,203 ÷ 15,008 = 1.6793 → **+67.9%** ✓; Digital 22,223 ÷ 18,882 = +17.7% ✓.
- Rank flip: O2C was 3,874 behind Digital in Q2 FY26 and is 2,980 ahead in Q2 FY27 ✓; title "Reliance's
  oil-to-chemicals overtakes Jio" and footer "O2C earned ₹25,203 cr, up 67.9%, passing Jio's ₹22,223 cr"
  both name which business passed which ✓; units ₹ crore on the subtitle ✓.
- Subtitle "Segment EBITDA, Q2 FY26 vs Q2 FY27 · ₹ crore · Statutory segment results, five reported segments"
  defines the metric and the scope ✓. Footer cites RIL p.8 and Finology segment EBITDA comparison ✓ (no news
  source named; "Finology" is the research publisher, allowed).
- Gates on disk: `audit.txt` = PASS · flowviz · look C · checks ✓ · colour gate ✓ · layout ✓ · loop ✓;
  `stills/loop/` holds frame-0000/0001/0259/0260 + layout.json (loop check ran); `out/flow-2026-12-20.mp4`
  exists; 33 layout text boxes, none overflowing the 1080×1920 frame; no box overlap flagged.

## Mandatory change (one round, storyteller/copy + planner)
1. **Everyday-language meaning of the red band.** The still carries only "Refining & chemicals / Oil & gas"
   labels; nothing on screen says what segment EBITDA is or why the big red band matters to a reader
   (it is operating profit, not net profit, and it rides on refining margins). Add one short footer/closing
   line in plain words, e.g. "Segment EBITDA = operating profit before interest, tax and depreciation; refining
   margins swing with crude and fuel prices." This is the flowviz house rule that the reader gets the
   definition and the investor-exposure link in the copy (notes.md's caption has it; the screen should too).
   No hype, no retail action implied — the current footer is fine on that count.

## Watch-items (not blocking, fix with change 1 or leave)
- Footer is 16 design-px (source text style) — fine for a reel but check it stays legible at phone size.
- "Digital/Jio" label is the RIL *Digital Services* segment (incl. Jio Platforms), not Jio Platforms
  standalone — notes.md is explicit; if room allows, keep "Digital/Jio" as is (it matches notes.md).

## Final desk verdict

PASS — Flash final desk confirmed the corrected on-screen EBITDA definition and fuel-margin context, all ten statutory segment values and the 67.9% refining growth claim. Final audit PASS (spec, colour, layout, loop); 34 text blocks, zero layout problems. Optional: source/footer text is small at phone scale and fuel-margin wording is repeated.

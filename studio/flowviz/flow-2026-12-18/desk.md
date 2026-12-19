# desk — flow-2026-12-18 (Titan, Q2 FY27, look B)

Read: stills/frame-0060.png (60/188, mid-loop), stills/layout.json, flow.json, notes.md, audit.txt
(`PASS · flowviz · look B · checks ✓ · colour gate ✓ · layout ✓ · loop ✓`).

## Verdict: PASS

## Numbers (frame-0060 vs notes.md)

| On screen | notes.md | check |
|---|---|---|
| ₹100 total income, Q2 FY27 / subtitle "₹20,533 cr, excl. bullion/digi-gold" | 20,533 = 17,495 + 1,881 + 281 + 171 + 636 + 69 residual; base 21,204 − 69 | ✓ |
| Jewellery ₹86 (Tanishq, CaratLane, Zoya) | 17,495 ÷ 205.33 = 85.2 → 86, two sources | ✓ |
| Watches ₹9 | 1,881 ÷ 205.33 = 9.2 | ✓ |
| TEAL ₹3 | 636 ÷ 205.33 = 3.1 | ✓ |
| EyeCare ₹1 / Emerging ₹1 | 1.4 and 0.8 | ✓ |
| Takeaway "₹86 of every ₹100 is jewellery — the same as a year ago" | Q2 FY26 14,092 ÷ 164.07 = 85.9 → 86 | ✓ |

Bands sum 86 + 9 + 3 + 1 + 1 = 100; the ₹69 cr corporate residual (0.3 of ₹100) is named in notes.md, not
printed, and does not change any band. Sources in notes.md/flow.json are Titan's own results statement,
InvestyWise, Screener.in — two per figure, no news outlet named on screen; source line carries no link, fine.

## Clarity and labels (measured, layout.json, design px)

- Title fits on one line (ends x = 487 of 720; no clipped or overlapping fragment), the "86" highlighter
  sits inside the line.
- Subtitle 44 → 583.5, inside the frame; takeaway ends x = 592.8; the logo mark starts x = 592.8 at a lower
  baseline and does not collide (clearance ≈ 21 px vertically).
- All five bands sit inside the frame; the rightmost label (Emerging) ends x = 705 of 720, with clear ink
  margin at the right edge (no glyph touches x ≥ 1020 of 1080).
- Smallest type is the band notes (11.2 px design ≈ 17 px at 1080 × 1920) and the source line (10.1 px ≈ 15 px):
  legible on a phone; no hype words, no emoji, no call to action.

## Journalism

- Plain everyday read: "Jewellery is 86 of every ₹100 Titan takes in" — a first-time investor gets the point in
  the title, the "same as a year ago" line is the insight (growth is the jewellery counters). No buy/sell/target,
  no forecast, no rumour — SEBI-safe. No calendar hook named. Titan is high-recall (Tanishq, Titan watches).
- Look B split grammar is used correctly (one input → hub → 5 uses) and the day's topic is a single company.

## Craft notes (not blocking)

1. TEAL and Emerging carry no plain-English gloss on screen (TEAL = Titan's engineering & automation arm;
   Emerging = Taneira, fragrances, bags). A reader outside the industry reads them as two ₹1 slivers — fine for
   the figure, but the note in notes.md already has the gloss: add "TEAL (Engineering)" or a second note line
   on the next Titan flow.
2. Takeaway says "the same as a year ago" — the note's 85.9 vs 85.2 is a rounding tie, not a like-for-like
   repeat; if a future subject's year-ago share is also a tie, say "about the same" to be safe.
3. The subtitle's "excl. bullion/digi-gold" is a real definition and correct; keep it — without it the ₹100
   base would not reconcile with the ₹21,430 cr segment statement.

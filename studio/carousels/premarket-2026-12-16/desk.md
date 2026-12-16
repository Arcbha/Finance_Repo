# Desk review — premarket-2026-12-16 (final)

Read: `out/01–08.png` via `contact.jpg`, `carousel.json`, `notes.md`, `freshness.md`, `caption.txt`, `audit digest`.

## What is right
- Every on-screen number traces to a `notes.md` row with two sources: Nifty 25,900.60 / −30.90 / −0.12% (NSE-IND + MINT-CLOSE),
  Sensex 84,459.91 / −0.17%, GIFT Nifty ~25,885 at 6:35 am IST, rupee 91.99 (+0.2%), S&P 500 −1.3% → 6,893.46,
  Nasdaq 100 −0.86% → 25,728.48 (Yahoo cross-check), Oracle +9.4%, Coastal +11.21% → ₹35.80, tariff 17% / 20% China-Vietnam,
  1,850+ exempt lines ≈ $16 bn.
- Dates and IST times: all 15 Dec close / 15 Dec US session; "today" items on slide 7 are 16 Dec (retail sales, EU signing);
  no IST time invented for US retail sales. Nothing stale or already-passed in copy or CTA (no festival/budget hook).
- The claimed-vs-dropped discipline holds in the copy: PPI is not in the calendar, FII/DII absent, inflation shown as direction only.
- SEBI-safe: no buy/sell/target, no tips, no guaranteed prediction; slide 8 says so explicitly. No outlet named anywhere on screen.
- One thing per slide, plain English; "the Fed is the US central bank" and the 10-year-yield definition are in place.
- Slide 6 names companies by full listed name (Coastal Corporation, Apex Frozen, Avanti Feeds) — carries the named-ticker rule.

## Fixes (3)
1. **The night's two biggest numbers are soft/single-sourced — and one is an analyst trade call.**
   - Slide 3: JPMorgan and Jefferies "cut its end-2027 S&P 500 target" is a sell-side target — a forecast, not a fact, and
     `notes.md` gives both `ET-TARGETS | ET-GLOBAL` from one outlet family. **Cut it** (or, if kept, label it "analysts' 2027
     targets — forecasts, not prices" and say why it matters to an Indian reader).
   - Slide 3: "Oracle +9.4% overnight" rests on ET-ORACLE + ET-GLOBAL; the $42 bn contract figure is not on screen and should
     stay off. Keep the move, **drop the "revenue beat" claim** unless a second source in notes.md says beat (currently
     "revenue outlook").
2. **Two figures the story needs are missing, and one is a stale-level risk.**
   - Slide 2's dek calls the close "flat": a −0.12% close and −0.17% Sensex is flat, fine — but the slide has no day context
     for the reader who arrives mid-scroll. Add "15 Dec" to the heading line, not just row notes.
   - Slide 7 carries GIFT Nifty "sat near 25,885 at 6:35 am" as the lead bullet and the figures tile. By the open it is a
     stale print; state it once and add "the 8:30 am GIFT move is what sets the open" if a live level exists, else cut the
     duplicate tile and let the bullet carry it.
3. **Slide 3's body is three ideas in four bullets** (index moves, October-peak drawdown, bank targets, plus yield + oil) —
   two of them (yield, oil) are single-source in notes.md. Keep the two index moves + the 17%-from-peak line; move "US 10-year
   yield near 4.82% — the return on lending to the US government; US oil below $76 a barrel" off the slide until a second
   source lands (the row is marked "one outlet only" → drop).

## Engine gates still failing (not desk-owned)
- `Cover moves` — slide 1 is a still; needs `poster.py loop` and ≥ 6% frame movement (poster/art).
- `Sameness review` — no `sameness.md` / no recorded elements (freshness agent: `review premarket-2026-12-16`).

## Fixes applied
1. **Targets + Oracle reason.** Slide 3: the JPMorgan/Jefferies end-2027 S&P 500 target bullet and its 7,700 figures tile are gone
   (sell-side forecast, one outlet family). Oracle now reads "+9.4% ... on its revenue outlook" (ET-GLOBAL wording); the
   "revenue beat" claim is cut from slide 6's item 3, its figures note and slide 6 `fact`. $42 bn stays off screen.
2. **Day context + early read.** Slide 2: heading now "The set-up, 15 Dec: a flat close, a soft early read." and the dek states
   the 15 Dec flat close once (Nifty 25,900.60, Sensex 84,459.91) and calls the 6:35 am GIFT Nifty print near 25,885 "the early
   read, not the open". Slide 7: lead bullet is now "The early read: ... the open itself is 9:15 am" and the figures tile is
   labelled "GIFT Nifty, 6:35 am IST early read".
3. **Slide 3 two ideas.** Body is now 3 bullets: the two index moves (S&P 500 −1.3% to 6,893.46; Nasdaq 100 −0.86% to 25,728.48),
   the 17%-below-October-peak line, and the Oracle outlook move. The single-source 4.82% US 10-year yield and the sub-$76 oil
   items are off the slide (and off its `fact`).

Re-rendered: `build/make_slides.py` → `engine/carousel.py premarket-2026-12-16`. `engine/grammar.py` all ✓ (0 failing).
`engine/audit_digest.py` → 2 failing, both not desk-owned: `Cover moves` (slide 1 still) and `Sameness review`
(review older than the latest render). No new figures, palette untouched.

## Verdict
**PASS — all three desk fixes are in carousel.json and the render; the two remaining gates are poster/freshness-owned.**

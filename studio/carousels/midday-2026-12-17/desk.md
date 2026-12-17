# Desk · midday-2026-12-17

## Final
Verdict: HOLD (3 fixes). Fresh read: cold-read.json is not on file, so no PASS is possible (E-105); run `python3 engine/cold_read.py run midday-2026-12-17` after the fixes. Engine audit: Sameness review still fails (no sameness.md).
Cold read: NOT PASS. Slides 5 and 7 lose it (a rule shown as a consequence the sources do not state; "so" links a date to a cause).

Figures vs notes.md: all match. 92% / 53% (C3, I3, computed, 30 Sep 2026), 85/80/75 tiers (F8), ₹75 on ₹100 -> ₹90 -> 83% (75/90 = 83.3%, labelled illustration), ₹1,93,212 cr +46% (C1), ₹65,729 cr +90% (I1), 1 April 2026 (F10). No Mint/Livemint on screen. No calendar hook. Follow rules met (slide 3 accent line, solo follow slide 8, no recap).

Fixes
1. Slide 5 (and 7, 6, 1) copy outruns the sources. F9 holds only the LTV definition and the "holds through the tenor" rule; no verified row says a shortfall means a top-up or an auction. Slide 5 `copy[1]` "A cushion below the cap means a top-up or an auction of the pledged gold." and the dek "lenders must chase top-ups or auction gold, so the risk is theirs" and the heading "must act" cite F9, which does not carry them. Either add a verified RBI row (paragraph number on the shortfall or auction clause, plus a second source) and cite it, or reword: heading "Muthoot and IIFL carry the risk when gold falls." dek "The cap must hold every day, so a gold fall shrinks the cushion behind each loan they hold." and drop the top-up/auction line (also `fact`). Slide 7 dek: delete "so each gold fall reaches lenders' books" (a shared date is not a cause); use "RBI's cap has applied since 1 April 2026 and holds every day." Slide 6 dek: delete "holding more pledged gold" (AUM growth in rupees can come from a higher gold price); use "Both lenders' gold-loan books grew fast in the year to 30 September 2026." Slide 1 headline "Muthoot and IIFL pay" asserts a loss no row supports; use "feel it" (e.g. "When gold falls, Muthoot and IIFL feel it") and change the dek so it does not repeat the phrase.
2. Slide 1: the pale dek plate ends mid-second-line, so "behind every gold loan shrinks." sits half on the plate and half on the teal/gold art (ink over art, hard to read). Extend the plate to clear both lines or move the dek wholly above the art boundary.
3. Slide 4: the picture crops off the right pan, so the banknote side of the scale is not visible and the "loan vs gold" comparison is not shown; slides 4-7 also leave an empty band (about 110 px) under the art. Re-crop/extend the art so both pans show and fill the band.

Non-blocking: slide 3 has 14 body lines (taste signal); slides 4 and 5 share ground/accent with the last post (freshness).

## Ceiling
The cover beats the recent covers on one point: a real Rinpa gold river with moored boats makes the "cushion" idea literal at a glance. It does not yet pay off the "pay" claim.

## Final (re-run)
Verdict: HOLD (3 fixes). Fresh read FAILS: cold-read.json score 3 < 4 (E-105), so no PASS.
Cold read (desk): copy now matches the sources. Fixed and confirmed: slide 1 headline/dek; slide 5 no top-up/auction claim; slide 6 and 7 deks; slide 4 both pans show; slide 1 dek plate clear. Figures match notes.md (92/53 C3,I3; 85/80/75 F8; 83% = 75/90 illustrative; 1,93,212 cr +46% C1; 65,729 cr +90% I1; 1 April 2026 F10). No source name on screen.
Fixes
1. Slide 1 dek: "that cushion" has no referent. Use "Every gold loan is backed by gold. The loan is smaller than the gold, and a gold fall eats into that gap."
2. Slides 5 and 7 repeat each other and slide 3. Slide 5 copy line "The cap must hold every day through the loan's tenor." ("tenor" is jargon) becomes "If gold falls, the gap between loan and gold gets thinner, and that gap is the lender's safety." Slide 7: drop the dek's repeat; use "RBI's cap has applied since 1 April 2026." and keep the two copy lines.
3. Slide 3 dek and slide 8: slide 3 add what the cap is: "RBI caps the loan at a share of the gold's value: ₹75 on ₹100 of gold is 75%." Slide 8 "The loan book is the bet." becomes "The loan book rides on gold's price." Slide 2: label the bars "gold loans as % of loan book" in the dek ("Gold loans are 92% of Muthoot's loan book and 53% of IIFL's").
Then re-run `python3 engine/cold_read.py run midday-2026-12-17`.
Motion 1-8: Not reviewed (loop not shot).

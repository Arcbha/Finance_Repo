# Desk final · postmarket-2026-12-18 (Fri session) — desk-editor, reader pass

**Verdict: 3 fixes.** The journalism holds (the week's loss and Friday's state-bank rebound are on screen, no hype, no advice), but the post cannot be signed off while the fresh reader has not run and the slide-2 table carries a row with no labelled baseline.

## What I checked and what holds
- Week/Friday framing: slide 1 and slide 8 state the week's loss and Friday's rise from the same two facts (Nifty −0.75% week, +0.27% Friday, n50cl/n50wk; state-run banks +3.13%, psubk) — no repetition as a new claim, dates correct (18 December · Close).
- Slide 2 figures: Nifty 50 25,728.55 (+0.27% vs previous close 25,660.25, prevcl), Bank Nifty 63,909.60 (+0.52% vs 63,579.75), India VIX 13.39 −5.44% — all in notes rows, and the previous closes are labelled in the engine's marketMoves. ✓
- Slides 3–7 figures traced to notes.md: Nifty IT +1.35% (nit, first rise in seven sessions), Nifty PSU Bank +3.13% / Nifty Realty −1.83% / Nifty Pharma +1.48% / Nifty Private Bank −0.46% (psubk, realty, pharma, pvtbk); Atomberg ₹178.07 vs ₹127 band, +40.21% (atom/atom2, NSE sec_bhavdata + Business Standard); IndusInd +3.02% after RBI nod to Kotak for up to 9.99% (rbikotak); Urban Company ₹206.25 +7.79% (urban2, "no news trigger" is notes); Krsnaa ₹584.85 +15.39%; Waaree ₹2,119 −8.28%; Shriram 21 December Sensex entry (shriram/trent). No buy/sell language, no targets, no source names on screen, no stale calendar hook (21 December rejig is Monday — ahead).
- Nothing on screen is a single-source ₹ figure except where flagged: Rupee 92.3050 (ET + Yahoo, within 0.01%) ✓.

## Fixes (numbered, for the planner's repair stage — this desk edits no slide)
1. **Slide 2 marketMoves: give the Sensex row a baseline or drop it.** `carousel.json` has `"Sensex": {"open": 83825.4, "value": 83,912.12, "cite": "n50cl"}`. Notes.md has no Sensex open and states "Sensex previous close not sourced" — so the printed +0.10% is against an unlabelled open, the sensex row also cites the Nifty key, and the 83,912.12 close is SINGLE-outlet (bsncl). Either replace it with `previousClose` (must be sourced in notes.md) or remove the Sensex row and keep the headline naming only indices that have a two-source baseline; re-run `compose.py --audit` after the edit.
2. **IT +1.35% (nit) is owed a place.** Notes has a two-source IT move (NSE ind_close_all + CNBC-TV18) and the audit's "Edition copy · slide 3: missing approved fact" reads as NSE ind_close_all/IT missing. Put the IT index move and its baseline on slide 3, and bring Nifty Realty's close 929.70 onto slide 4 beside its −1.83% (it is on screen with a level but the level is not on the slide); then re-run audit.
3. **Brent −1.64% to $88.19 is single-machine (Yahoo BZ=F).** Notes marks it SINGLE. Either keep the line and label it "machine quote", or drop it from slide 7's bullet list and leave Rupee and flows; the oil move is not needed for the week's thesis.

## Open for the planner (not desk fixes)
- **Cold read not run: `engine/cold_read.py run postmarket-2026-12-18`** — `check` returns "no fresh read". Per E-105 a post cannot PASS without it; run after the fixes above and after the next render.
- **Cover is a still and 9 gates fail** (Type ladder 88px heading, Cover moves, Spacing tag→heading 22 < 28, Headline+dek 19/17-word sentences, Edition copy, Script rulebook §9 `## Structure`). Those are build/engine work, not copy — I did not clear them.
- **Leader face**: the post is a market wrap over three indices; no single company leader is the subject, so `leaderFace.none` with the reason recorded is the right call. No change requested.
- **Sameness**: `sameness.md` exists and is recorded (14 elements) but its reviewer did not view pixels; freshness should confirm on contact.jpg.
- Slide 5 dek is 17 words, slide 4 dek two sentences — cosmetic, the headline evidence gate has priority.

## Final
Verdict: 3 fixes (above). Cold read: not run. PASS is withheld until cold_read.json returns PASS on the next export and gates 1–3 are closed; slide-review.json completed against the current export (hash b486a1…).

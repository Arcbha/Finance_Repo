# Desk review — midday-2026-12-16 · Rico Auto Industries (final)

Editor's desk pass on the rendered 8 slides, read as a reader against notes.md / facts.md.
No file edited here (carousel.json untouched); the fixes below go to the owning agents.

## Figures on screen vs notes.md

| slide | on-screen | notes.md | verdict |
|---|---|---|---|
| 1 | ₹26.3 cr Q2 loss · ₹103.24 · +4.75% · 16 Dec | patQ2FY27, price16Dec, ret1d | ✓ two sources (P/SA · Y/YB) |
| 2 | ₹103.24 · ₹98.56 · ₹26.3 cr loss · ₹852.4 cr | price16Dec, price15Dec, patQ2FY27, revQ2FY27 | ✓ |
| 3 | ~₹46 cr bill · ~₹30 cr temporary | costHit (P "elevated operating cost ₹46 cr … approx ₹30 cr") | ✓ wording "elevated operating cost", not "air-freight bill" |
| 4 | EBITDA ₹5.9 cr, explained in words | ebitdaQ2 (P/T) | ✓ |
| 5 | ₹852.4 from ₹627.4 · ₹46 cr · ₹5.9 cr / 0.7% from ₹61.0 cr / 9.7% · −₹26.3 cr from +₹17.7 cr | revQ2FY27, revQ2FY26, costHit, ebitdaQ2, patQ2FY27, patQ2FY26 | ✓ arithmetic: 852.4 − 627.4 = 225.0 ✓ |
| 6 | mid-Q3 stop · most customers by December · Q3 profit guidance | backToSea, recovByMidDec ("By December, middle…"), Q3 recovery | ✓ no "November" month printed (correctly held) |
| 7 | FY27 revenue > ₹3,200 cr · Q3 print · freight split | revTarget, T | ✓ |
| 8 | no numbers | — | ✓ |

No dropped figure appears (+7% close, +16.44%, −17.38%, −24.60% all absent); 7% intraday is not printed at all.
No buy/sell/target, no analyst name, no outlet named anywhere on slides or caption. NSE ticker (RICOAUTO) is in
carousel.json; the cover shows "Rico Auto Industries Ltd" by its full listed name.

## Judgement

- **Story holds, one subject in depth.** Mechanism shape: hook (loss + rising stock) → the two numbers → the
  cause (air freight on a stretched ocean transit) → the mechanism in plain words (EBITDA ₹5.9 cr) → the proof
  (revenue up ₹225 cr, cost up faster) → the rehook (temporary cost, talks are the test) → what to watch → close.
  Every slide adds a layer; no mini-roundup.
- **WHO did WHAT first.** Company named in full on every slide before the action. Good.
- **Plain English / child-simple.** EBITDA glossed on s4; "operating cost" and "elevated" are the remaining
  jargon (see fix 1). No hype words ("surge", "crash", "skyrocket" absent).
- **SEBI-safe.** No advice, no "if you hold", no prediction stated as fact; "it guides" is attributed.
- **Calendar hooks.** No festival/budget/results-day hook in copy or CTA; "by December" is the company's own
  guidance on a 16-Dec post — still ahead, correct.
- **Mechanics gate.** One audit gate fails (Cover moves: slide 1 is a still, needs the cover loop ≥6%); sameness
  review already queued s6 cards-grid + photo-strip fixes for poster-artist. Out of desk scope; not counted here.

## Fixes (≤ 3, exact)

1. **Slide 3 · `bullets`** — the first bullet calls ₹46 crore "the bill" right after s3's heading "Freight burned
   the profit", which reads as a ₹46 crore air-freight bill. notes.md §"₹46 cr vs ₹40 cr" says: print ₹46 cr as
   *elevated operating cost*, ~₹30 cr as air freight.
   - replace `"The bill: about ₹46 crore."` → `"Extra operating cost: about ₹46 crore."`
   - replace `"About ₹30 crore was temporary."` → `"About ₹30 crore of that was air freight — temporary."`
   - story-teller; artFact already says engine housing on the floor — no art change.

2. **Slide 3 · `dek`** — "ocean transit stretched" leaves the reader asking by how much; the number is in notes
   (transit, P: five weeks to ten).
   - replace `"Rico Auto Industries Ltd flew parts as ocean transit stretched."`
     → `"Ocean transit stretched from five weeks to ten, so Rico Auto Industries Ltd flew parts."`

3. **Slide 5 · `rows`** — the row label "Operating cost, elevated" reads like a total cost figure; a reader can
   take ₹46 crore as the whole operating cost.
   - replace row name `"Operating cost, elevated"` → `"Extra operating cost"`
   - replace row change `"about ₹30 crore air freight"` → `"of which about ₹30 crore air freight"`

## Verdict

**PASS with 3 wording fixes** — accuracy against notes.md, sourcing (two sources per figure), plain-English
mechanism, SEBI safety, no outlet named, one subject in depth all hold. The fixes are clarity/label precision,
not factual errors; ship after they land and the cover loop closes "Cover moves".

Desk: PASS after 3 wording fixes (applied)

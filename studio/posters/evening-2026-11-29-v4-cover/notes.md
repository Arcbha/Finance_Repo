# evening-2026-11-29-v4-cover — notes (v4 TEST: cover only)

Brief: editor 2026-11-29 "Re render the kalyan one using the new color palettes … violet blue was v bad … something nice with peacock and diamonds". v3 velvet/navy is V-04; this is a new picture, not a recolour.

## Facts (two sources each, from studio/carousels/evening-2026-11-29/notes.md)
| figure | source 1 | source 2 |
|---|---|---|
| ₹1 lakh in Kalyan Jewellers → about ₹1.86 lakh, +86% (354.8 → 659.5, 27 May → 27 Nov) | Mint (86%) | Yahoo Finance KALYANKJIL.NS closes (+85.9%) — F2, F18 |
| ₹1 lakh in gold → about ₹80,000, −20% | Business Today + Goodreturns (27 May MCX ₹1,57,859) | Mint ₹1,25,350 + The Open Press ₹1,26,000 (27 Nov) — F14–F16, F18 |
No photo; everything drawn in code (SVG in poster.html + recipes/window_daylight.py ground).

## References
- ig-DTuwsd6DuuV (50 styles): flat editorial illustration, one object story, one light.
- v3 cover looked at only to avoid it (bird + train arc + velvet).

## Concepts
A (from story, kept): three quills tied at one knot, lengths to scale (ghost 1.00, gold 0.79 pewter drooping with a coin eye, Kalyan Jewellers 1.86 turquoise with a brilliant-cut diamond eye). B (from story): two ring boxes, area-scaled; weaker gap, no peacock. C (editor suggestion): diamond-strung tail on a full bird; too close to v3.

## World (COVER-PLAYBOOK §10)
place: a jeweller's morning window, each ₹1 lakh a feather · number: feather length = value on 27 Nov · props: marigold thread + tag at the knot, prism glints, window light · headline: the tall diamond-eyed feather vs the short pewter one.

## Loops
1. first render: "gold shrank," broke over two lines (nested block span); diamond had a stray V reflection; gold label far, ₹ coin rotated.
2. inline span, reflection removed, ₹ upright, L0 520 → 500 and Kalyan quill 26° so the vane clears "lakh:"; gold label stacked left.
3. white glint moved to the diamond's upper-left (light from top-left); ground token added to pal (rotation reader).

New move: feather-eye-cut-as-a-brilliant. Display face Bodoni Moda (new to the registry).

## Lessons (proposals for POSTERS.md)
- A peacock feather is a ruler: length = rupees, one knot = "same ₹1 lakh"; the motif carries the chart without a chart.
- The diamond belongs in the eye of the winner, the loser's eye goes matte coin: the gain/loss lives inside one repeated object.
- Light pearl ground + didone claim makes jewellery read premium without velvet.
- Two posters of one post share moves: render the cover first or keep the newMove out of slide 3's moves (registry clash).

Open doubts: the gold feather is small and pale by design; at grid size it may read as a smudge. The ghost quill's dotted line is faint.

## v5 revision (editor 2026-11-29: "This visual direction works")
- Font: Bodoni Moda broke spacing inside words ("Kaly an") → General Sans 700 claim, 500/700 sub, one family across the poster (labels, tag, ₹ on the coin). Zoomed at 2×: every word sets with normal spacing.
- Claim: "A gold stock beat gold itself." (6 words, tension "beat") — the conclusion in one plain sentence, per the editor.
- Sub-heading (44 px, data-sub, editorOverrides.coverSub quotes the editor): "₹1 lakh in Kalyan Jewellers shares became ₹1.86 lakh (+86%). The same ₹1 lakh in gold fell to about ₹80,000 (−20%)." + "27 May → 27 Nov 2026" small; NSE: KALYANKJIL quiet at 26 px.
- Feather labels made consistent with the sub (gold · about ₹80,000 · −20%; Kalyan Jewellers · ₹1.86 lakh · +86%); knot tag now "₹1 lakh each" (dates live in the sub).
- Feather unit 500 → 440 px (all three to the same scale) so the sub-heading column clears the diamond feather and the ghost quill.
- Engine: gate "Cover budget" learns editorOverrides.coverSub — one data-sub copy line ≤ 48 px, ≤ 30 words, outside the 12-word claim count, still a group.
- Loop (coverLoop): Kalyan Jewellers' feather sways ±1.1° from the knot, a glint runs across the diamond table, the main star breathes, the knot's thread tail swings; gold's feather stays still (wilted). No text moves.

## Lessons
- A cover claim states the conclusion a 10-year-old can repeat; the numbers that prove it go in a plain sub-heading, not in a clever fragment ("Same ₹1 lakh:").
- Check display faces at 2× for broken inner-word spacing before shipping (Bodoni Moda variable 'opsz' broke "Kaly an", "borrow s").

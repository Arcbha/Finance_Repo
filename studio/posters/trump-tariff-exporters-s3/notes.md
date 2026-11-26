# trump-tariff-exporters-s3 · learn mode · carousel slide 3 artwork (for: post) · 2026-11-26

## Brief
Slide 3 (BODY 1) of `trump-tariff-exporters`: the editor's "further art, similar continuity" + CAROUSEL.md "Slide 3 artwork".
Follow-on slides lean white. Copy (burnt in): kicker "Textiles" · heading "Towels and shirts feel it *first*." · "Welspun Living
earns about 60% of its revenue in the US." · "Also on the list: Gokaldas Exports, Pearl Global, Indo Count, Trident." · rehook
"Textiles are not alone in the line." Plus the hero figure "60%" and an object label "Made in India".
`for: post` (poster.py knows post | carousel-cover only); size 1080×1350 @2×, chrome bands y < 130 and > 1200 kept clear.

## Facts
| on slide | source A | source B |
|---|---|---|
| 60% / "Welspun Living earns about 60% of its revenue in the US." | R-F14 S15 (carousel notes) | R-F14 S16 |
| Gokaldas, Pearl Global, Indo Count, Trident (watch-list, no figure) | A1 article (SMC Global, attributed) | R-X4 / S11 Annex A (textiles not exempt) |
No network this session: facts reused from studio/carousels/trump-tariff-exporters/notes.md, both sources there.

## Idea
The cover's man turns up the heat; slide 3 shows where it lands first: a stack of four folded towels with a folded shirt on top
(the two goods in the heading), printed in the cover's red ink, standing in front of the cover's sun seal grown into a huge sun
that melts in heat haze. A woven "Made in India" label on the third towel says whose goods these are. Text in an open left column,
art in the right column, rehook across the bottom: art and copy never overlap.

## What continues from the cover
- The two-pass screenprint (mid #E2492D at 15°, deep #4A160E at 75°, pitch 4.6, deep pass mis-registered 0.6/0.4, highlights = paper),
  via the cover's own `recipes/ink_screen_figure.py` (copied; `screen()` imported by the new recipe).
- The sun seal (cover top-right) → now the heat itself, same ink.
- Type: Sofia Sans Extra Condensed 860 heading + hero, Satoshi body; paper grain from `paper_ground.py` (white follow-on token #FBFAF7).

## What is new
- No photo, no face: objects are drawn in code (`recipes/textile_heat.py`: rounded fold shading, terry noise + loop rows, dobby
  border rules; shirt top face with pinstripe, collar ring + points, placket, buttons, pocket; soft paper cast shadow in deep dots).
- **New move `heat-haze-sun`**: a one-ink sun whose lower half is cut by wavy paper bands that thicken downward, whose silhouette
  ripples (x-warp ∝ height) and whose dot rows are warped by a vertical shimmer — heat as a printed effect.
- Hero 60% in the red ink (large display only, per color.json rules); accent "first" in steel blue; violet kicker, rule, label.

## Concepts
- A · the hot stack (chosen): continuity + the slide's exact subject (towels, shirts) + the slide's number.
- B · a towel's care label printed "25%": repeats the cover's number; this slide's number is 60%.
- C · one shirt on a hanger before the sun: loses "towels" (Welspun is home textiles).

## Loops
1. First render: shirt read as a box (hard side walls, huge black neck hole, bracket pocket); haze warp invisible.
2. Shirt rebuilt (pinstripe, soft side folds, collar band + wings, full pocket); warp amp 3.2.
3. Sun silhouette ripples (edge warp 9 px, period 24), neck opening shallower and lighter; label 16 → 18 px. Compare vs cover: same ink, screen, type; ground white vs cream (intended).

## Open doubts
- poster.py has no `carousel-slide` kind; slide built as `for: post` (no cover gates applied; chrome bands kept clear by hand).
- "Made in India" label at 18 px is small on a phone (object print, decorative).

## Lessons (proposals for POSTERS.md)
- A continuation slide keeps the recipe (screen, inks, type) and changes the subject: the cover's person → the story's goods.
- Objects drawn in code read as print once they have one tonal "roll" (light just above the middle, dark rolling under) and a texture at ~1 dot pitch.
- Heat reads when the shimmer moves the silhouette, not only the dots: a warp under one dot pitch is invisible.

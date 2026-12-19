# NVIDIA — "Real Doomsday" (poster post, 4:5, replicate mode)

Brief (editor, 2026-11-24): Jensen Huang in the orange-halftone reference: black silhouette, face lit, "Real Doomsday" behind him in
the same typography (2 lines), the stock's up and down swings on the right. Image only, portrait. Then: "replicate like… the model is
seeing exactly straight, so use a photo accordingly" → replicate mode (AGENTS.md) and a frontal photo.

## Facts (two sources, agree exactly)
| Date | Yahoo (NVDA) | Nasdaq.com | On the poster |
| --- | --- | --- | --- |
| 2026-11-19 | 145.98 | $145.98 | |
| 2026-11-20 (Fri) | 125.53 | $125.53 | −14.0% (−14.01%) |
| 2026-11-23 (Mon) | 165.05 | $165.05 | +31.5% (+31.48%) |
Sources: query1.finance.yahoo.com/v8/finance/chart/NVDA · api.nasdaq.com/api/quote/NVDA/historical (fetched 2026-11-24; Nov 24 intraday excluded).

## Assets
- Photo: "Jensen huang stanford 2026-04-30 011.jpg", Anders Eidesvik, Wikimedia Commons, CC BY 4.0 (credit burnt in + caption):
  https://commons.wikimedia.org/wiki/File:Jensen_huang_stanford_2026-04-30_011.jpg. Chosen from ~50 Commons photos for its straight-to-lens gaze.
- reference.webp: the editor's reference (internal side-by-side only; nothing of its brand, copy or model carried over).

## Measured from the reference (PIL)
ground #F5AD0E–#F9B310 · dots #E49600 (pitch ≈ 4.5 px at 1227 w → 4 CSS px) · glow ink #D64A0C · face highlight (241,181,133), eyes (84,63,49) ·
headline cream (253,248,230) → (252,231,182) at the base · dark card ≈ #6E4D03 · white card radius ≈ 12 % of its width.

## Loops
1. 3/4 photo → replaced by a frontal photo (editor). 2. Lit face read as an oval cut-out, eyes too bright → wider, lower light + eye shade band.
3. Neck lit → chin fade. 4. Face grey → warmer grade (nose 254,179,140 vs ref 241,181,133). 5. Letters too solid → fade to ~40 % at the base;
DOOMSDAY moved to the eyes→lips span. 6. End letters clipped → wider text box (background-clip:text clips at the box).

## Lessons (→ POSTERS.md P1–P13)
Light only the emotion; type behind the subject, readable from its ends; crown overlaps the headline; gaze = the reference's gaze;
printed texture; letters fade to the base; glass data cards; sample colours; pin landmarks; wide boxes for clipped text; UI × 1.5 for phones.

## Rebuild
`python3 engine/poster.py render nvidia-real-doomsday` (layers rebuild from poster.json; the rembg mask is made on first run).

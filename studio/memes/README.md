# Meme library (editor + Claude, 2026-11-17)

Every post carries **one meme** (studio/VISUAL-MATRIX.md, slot `meme`). Everything is allowed. Claude suggests formats per story
(`python3 engine/meme.py suggest <slug>`); the editor grows this library.

## Add a format (one folder per format)
```
studio/memes/<format-id>/
  format.json      ← required (schema below)
  template.jpg     ← the meme's image (or .png/.webp). Missing = the slide renders a "TEMPLATE NEEDED" placeholder and the audit fails
```
`format.json`:
```json
{
 "id": "ek-taraf-aloo-sona",
 "name": "Ek taraf se aloo, doosri taraf se sona",
 "origin": "where it comes from, year",
 "layout": "top-bottom | caption-bar | labels",
 "captions": {"top": "EK TARAF SE {IN} DAALO", "bottom": "DOOSRI TARAF SE {OUT} NIKLEGA"},
 "labels": [{"key": "a", "x": 0.25, "y": 0.4}],
 "font": {"family": "Anton", "case": "upper", "size": 84, "fill": "#FFFFFF", "stroke": "#000000", "stroke_px": 10},
 "use_when": ["how-it-works", "concept"],
 "mood": ["absurd", "wordplay"],
 "find": "where to get the template if template.* is missing",
 "focus": "64% 38%",
 "credit": "source of the template image"
}
```
- **Meme text is ALWAYS in capitals** (editor, 2026-11-18): the one exception to PLAYBOOK P16; the rest of the post stays sentence case. The meme slide's own lines under the picture (rehook, note) follow P16.
- `layout`: **top-bottom** (classic white caps with black stroke on the picture), **caption-bar** (a white bar above the picture
  with black sentence-case text, the modern Twitter/IG format), **labels** (words placed on parts of the picture at x/y as 0–1
  of the template, e.g. distracted boyfriend).
- `use_when` uses the story vocabulary of engine/film_style.py (results, price-move, ipo, deal, macro, commodity, trade-geo,
  how-it-works, rivalry, growth, origin, launch, policy, investigation, concept, comparison, scale, festive).
- The meme keeps its native font and layout (this beats our type system on this slide only). Our words, our story.
- A format rests 6 posts after use (`studio/memes/used.json`, written by `meme.py record`).

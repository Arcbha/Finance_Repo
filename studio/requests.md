# Engine requests

Written by the director (missing objects/shots) and by `/consolidate` (recurring fixes). Claude Code builds them; the director never improvises.
One entry per request. Newest first. Close an entry by moving it to **Done** with the commit hash.

Format:
```
### <date> · <object|shot|engine> · <name>
- Needed by: <slug> (beat, spoken line)
- Stand-in used: PhotoHero with <asset>
- What it should do: <one or two lines>
- Evidence: <count of reels that asked for it>
```

## Open
### 2026-10-19 · shot · SlabWipe transition
- Needed by: none yet (reference technique; F17 currently forbids hard cuts, so the director should only use it if the learner promotes it)
- Stand-in used: focus pull / morph
- What it should do: an inverted black slab slides across the outgoing shot in 2–3 stepped jumps (~0.1s), object colour shifts to the accent, then the next shot is in place.
- Evidence: 1 card (x-2111659324254900224, 0.1s / 4.17–4.37s / 8.22–8.42s)

### 2026-10-19 · object · TornPaperSlot (mask on PhotoHero)
- Needed by: none yet (reference technique)
- Stand-in used: PhotoHero with a plain crop
- What it should do: a ragged torn-edge window that crops a photo or banknote between two lines of headline text.
- Evidence: 1 card (x-2111659324254900224, ~3–4s)

### 2026-10-19 · shot · FlankLabel (centred mark with two flanking labels)
- Needed by: none yet (reference technique)
- Stand-in used: HeroObject with caption
- What it should do: mark alone for ~0.4s, then a right-aligned and a left-aligned text block appear either side of it on the spoken words (~0.15s).
- Evidence: 1 card (x-2111713640881778688, 0.4–0.55s)

### 2026-10-19 · engine · HairlineFrame backdrop
- Needed by: none yet (reference technique)
- Stand-in used: plain dark canvas
- What it should do: ambient hairline rectangle with + corner marks scaling out ~3.5%/s, plus a drifting dot-glyph field and a violet glow rising from the bottom edge.
- Evidence: 1 card (x-2111713640881778688)


## Done
- 2026-10-19 · shot · SplitFigure: built (engine/runtime/shots/SplitFigure.js) — total counts, digits part on the split word, 2–6 share chips above/below, optional settle into rows; `exact: true` checks part × chips = total. Evidence: card x-2110086295242625024
- 2026-10-19 · shot · OpeningFigure `oversize`: built — enters ~140% bleeding off both edges, eases to 300px while the figure is spoken. Evidence: card x-2110086295242625024

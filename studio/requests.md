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
### 2026-10-30 · engine · Asset-count audit (distinct assets, returns, intros per 10s)
- Needed by: none yet (editor note on x-sol-launch-1m: "count of assets introduced, make it a check")
- Stand-in used: asset ledger (per-reel hero only)
- What it should do: style-audit counts distinct asset ids per compiled timeline (photo, logo, UI card, icon, object), new introductions per 10s window and re-entries of an earlier id (same `ref`, may be recoloured/morphed). Reference: ~47 distinct, 11 new/10s in the first 21s falling to 1.4/10s, ~7 returns concentrated after 60% of runtime. Report only; gate thresholds set by /consolidate after more cards.
- Evidence: 1 card (x-sol-launch-1m)

### 2026-10-19 · shot · SplitFigure `chips` up to 12 (a lot that splits into its shares)
- Needed by: jio-ipo-mix (context, "One lot: 12 shares, ₹13,428")
- Stand-in used: NumberStack (LOT + MIN_BID rows)
- What it should do: allow 7–12 chips (a 3×4 or 2×6 grid of small share chips) so ₹13,428 can split into 12 × ₹1,119 with `exact: true`; today compile rejects chips > 6.
- Evidence: 1 reel (jio-ipo-mix); card x-2110086295242625024 "Total splits into share chips"

### 2026-10-19 · object · ThumbRowsCounter
- Needed by: none yet (reference technique)
- Stand-in used: StatCard with a count
- What it should do: a counter pill (label + count-up figure) between two thumbnail rows sliding in opposite directions; count ends on the spoken figure.
- Evidence: 1 card (x-2112030785037594624, 4.2–5.5s)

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
- Needed by: jio-ipo-mix (sowhat, Jio mark flanked by "Anchors · 19 Oct" | "Retail · 21–23 Oct"; stand-in PhotoHero caption + label)
- Stand-in used: HeroObject with caption
- What it should do: mark alone for ~0.4s, then a right-aligned and a left-aligned text block appear either side of it on the spoken words (~0.15s).
- Evidence: 1 card (x-2111713640881778688, 0.4–0.55s) + 1 reel (jio-ipo-mix)

### 2026-10-19 · engine · HairlineFrame backdrop
- Needed by: none yet (reference technique)
- Stand-in used: plain dark canvas
- What it should do: ambient hairline rectangle with + corner marks scaling out ~3.5%/s, plus a drifting dot-glyph field and a violet glow rising from the bottom edge.
- Evidence: 1 card (x-2111713640881778688)


## Done

### 2026-10-19 · engine · Zoom punch-in / pull-out with blur, and warm canvas palette
- Needed by: none yet (reference technique; F17 currently forbids hard cuts, F4 fixes the canvas)
- Stand-in used: push-in (F13) + focus pull; blue-grey canvas
- What it should do: per-shot `zoom` from/to for a punch-in or pull-out with sub-frame blur on the jump; selectable canvas palette (warm cream / espresso / burnt-orange accent) so not every reel is golden blue.
- Evidence: 1 card (x-2112030785037594624)
- **Done 2026-10-19**: stage `moves` punch/whip/pull/push with motion blur (play.js) + `theme` launch/ember/noir/paper (engine/themes.json).


### 2026-10-19 · object · SubtitlePlay (two-tier caption, ghost word, word chips)
- Needed by: none yet (reference technique)
- Stand-in used: standard caption + chip object
- What it should do: caption where lead words are small sans and one emphasised word is large italic serif, each landing on its spoken time (~0.2s blur-in); optional giant translucent ghost word on a colour band behind a cutout subject; optional one chip per spoken word around a framed inset.
- Evidence: 1 card (x-2112030785037594624, 3.0–7.0s)
- **Done 2026-10-19**: `captions.style: play` + `ghosts` (engine/runtime/play.js). Word chips not built.

- 2026-10-19 · shot · SplitFigure: built (engine/runtime/shots/SplitFigure.js) — total counts, digits part on the split word, 2–6 share chips above/below, optional settle into rows; `exact: true` checks part × chips = total. Evidence: card x-2110086295242625024
- 2026-10-19 · shot · OpeningFigure `oversize`: built — enters ~140% bleeding off both edges, eases to 300px while the figure is spoken. Evidence: card x-2110086295242625024

## jio-ipo-netflix · 2026-10-20 · chips caption overlap (engine/runtime/play.js)
- `captions.cues {"1":"chips"}` on "Jio Platforms goes public." (4 words, during an `inset` move): the 4th chip "public." is placed over the 2nd "Platforms" (still at 3.4–3.6 s). Chip scatter needs a non-overlap pass for ≥4 words. Worked around with karaoke on that cue; chips kept on the 3-word cue "Anchors bid today."
- assets.py: live.staticflickr.com answers urllib with HTTP 429 in bursts while curl (browser UA) gets 200 for the same URLs; fetching one --photo-url per run, 45 s apart, got all 7 through in 3 rounds.

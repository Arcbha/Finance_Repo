# Engine requests

Written by the director (missing objects/shots) and by `/consolidate` (recurring fixes). Claude Code builds them; the director never improvises.
One entry per request. Newest first. Close an entry by moving it to **Done** with the commit hash.

Format:
```
### 2026-11-10 · engine · gradient + glow grounds
- Needed by: colorist/director (no reel yet)
- Stand-in used: flat ReelCanvas-style canvas colour
- What it should do: full-bleed two-stop soft gradient ground (hue from palette) and a radial glow blob ground whose centre can move per phrase (~0.4s).
- Evidence: 2 (ig-DfTc6X5qyPJ, ig-De3FtvaIx4u)

### <date> · <object|shot|engine> · <name>
- Needed by: <slug> (beat, spoken line)
- Stand-in used: PhotoHero with <asset>
- What it should do: <one or two lines>
- Evidence: <count of reels that asked for it>
```

## Open
### 2026-11-10 · shot · GlslField (WebGL2 fragment shader driven by a t uniform)
- Needed by: none yet (generative-data and object-film languages; ref ig-DfKaOBqjUr4 link MiniMax-AI/skills shader-dev)
- Stand-in used: FieldFigure / InsideObject 2D-canvas painters
- What it should do: full-frame or boxed `<canvas>` with `webgl2` (`preserveDrawingBuffer: true`), one fullscreen triangle, uniforms `uT` (seconds, from `window.render(t)`), `uR` (resolution), `uK` (beat progress 0-1), palette stops from the theme and a reel-local `.frag` file; draw synchronously inside `render(t)` then `gl.finish()`. Never rAF, never frame feedback (history breaks parallel/resumable renders). Integer hash (pcg) instead of `fract(sin())` so precision is stable across GPUs. Loop budget: march <= 128, volume <= 32, fbm <= 6 octaves. Compile errors surface as pageerror so render.py fails loudly.
- Evidence: probe 2026-11-10 on this engine's Chromium (/opt/pw-browsers chromium-1243): WebGL2 available via ANGLE on SwiftShader (software); same t gave the same PNG hash 3/3; full 1080x1920 5-octave domain-warp + SDF disc = ~0.35 s/frame including the screenshot (no `--enable-unsafe-swiftshader` flag needed today; add it to launch() if a Chromium update drops the software fallback).

### 2026-11-10 · shot · ThreeScene (persistent Three.js world, chapters as data)
- Needed by: none yet (object-film; ref ig-DfKaOBqjUr4 link MengTo/Skills build-threejs-scroll-worlds)
- Stand-in used: HeroObject / InsideObject (2D)
- What it should do: vendor one pinned three.module.js (MIT) into engine/runtime/vendor (served locally, no CDN at render time); one WebGLRenderer (`preserveDrawingBuffer: true`, fixed pixelRatio 1) and one scene per shot run; a beat ledger in the shot list (camera position/target/fov, key/fill/rim, fog, focus objects) lerped by segment(t); `renderer.render()` called inside `window.render(t)`; no THREE.Clock, no AnimationMixer.update(dt) accumulation (set `mixer.setTime(t)` instead), no damping. glTF/textures load before `window.ready` resolves.
- Evidence: 1 card (ig-DfKaOBqjUr4); feasibility follows from the GlslField probe (same WebGL2 path).

### 2026-11-10 · engine · Glyph helpers: E.glyphPoints / E.glyphSDF
- Needed by: none yet (generative-data "particles assemble the number", kinetic-type "SDF type")
- Stand-in used: NumberStack / countUp
- What it should do: `E.glyphPoints(text, font, n, seed)` rasterises real type from engine/runtime/fonts into an offscreen 2D canvas and returns n deterministic ink points (stable order by seed) for particles to land on; `E.glyphSDF(text, font, size)` returns a distance-field texture (distance transform of the same raster) for GlslField to fill, stroke, inflate or melt.
- Evidence: 1 card (ig-DfKaOBqjUr4)

### 2026-11-10 · proposal (for the learner → PLAYBOOK) · Explainer-body diagram rules
- Needed by: none yet (link-learned from ig-DfKaOBqjUr4: diagramdesign.dev / github.com/cathrynlavery/diagram-design, MIT; skills.wondel.ai refactoring-ui, MIT; not installed)
- Proposed rules (evidence 1 card each; the learner decides wording, numbering and counts):
  - Ask first whether the diagram beats one sentence. If it doesn't, cut it to a line plus a figure.
  - Pick the shape by the claim: signed parts from start to end → waterfall; one amount splitting → sankey/SplitFigure (≤ 3 columns); ordered dates → timeline; ownership/holdco → layer stack/nested; self-feeding cycle → loop; shrink per stage → funnel; 2 dates × names → slopegraph.
  - One diagram per shot, ≤ 9 nodes / ≤ 12 connectors / ≤ 8 bars. Over budget means two shots (overview → detail).
  - The accent goes on 1–2 elements, the one the VO line is about. Gain/loss also carries a printed sign or a fill weight, never hue alone.
  - The diagram builds in ≤ 8 ordered steps with ≤ 2 entering at once, landed on the spoken words, and its end frame reads as a complete still. Don't animate routes or labels.
  - A waterfall/sankey must add up exactly (the engine checks the totals, like PriceLine computes the %).
- Engine follow-up: `Waterfall` and `FlowSplit` (3-column sankey) shots/slide types, with a sum check. Stand-in: `steps` / SplitFigure chips.

### 2026-11-10 · shot · KineticHook (splat / letter-build / slam / particle)
- Needed by: none yet (ig-DfEBI1SFOQS; editor wants this level of opening hook before the explainer)
- Stand-in used: OpeningFigure with a single enter
- What it should do: dark-ground type shot with props: comet streak firing into a scale-overshoot word + spray/drip specks; per-letter clip-from-bottom reveal at 0.035-0.05 s/letter; accelerating scale slam (1 to 3.8 in 0.27 s) with blur ending on a 1-frame white fill; particle that draws axis lines and leads the text edge; squash-line or slice-smear exit. Numbers in references/cards/ig-DfEBI1SFOQS/motion/spec.md.
- Evidence: 1 card (ig-DfEBI1SFOQS)
- Note (2026-11-10): build these as separate optional moves in a library (leader / impact / ground / exit), never as one default hook — T43 is grammar, not these moves.

### 2026-11-09 · engine · Per-property easing + distance-scaled durations on shot entrances
- Needed by: none yet (ig-DfWHoQrDbSZ, no note; editor asked its learnings go to pacer/transitioner)
- Stand-in used: single E.eOut entrance for every property
- What it should do: entrance moves take an ease per property (y, opacity, scale: e.g. land / heavy / whip bezier presets), duration scaled by travel distance and weight, exits ~0.6x entrance duration, siblings at uneven offsets after a lead.
- Evidence: 1 card (ig-DfWHoQrDbSZ)
### 2026-11-08 · shot · PosterCard + ReceiptCard (PiP poster card with caps word-replace, gold serif payoff, price strike)
- Needed by: none yet (editor note on ig-DfbUZW6Cw1U: use with the poster styles and cinematic effects for the initial visual hook)
- Stand-in used: OpeningFigure + EntityCard
- What it should do: green rounded card (~40% W, top-left, video/photo inside) whose caps rows swap on spoken words every 0.26-0.53 s (slide 0.27 s) then re-sets as serif italic with a gold payoff word; a cream receipt card overlays it, strike line draws over the figure 0.1 s then a replacement word overprints. Plus CardStack (3 receding cards) and CompareWipe. Spec: `references/cards/ig-DfbUZW6Cw1U/motion/spec.md` beats A and B.
- Evidence: 1 card (ig-DfbUZW6Cw1U)

### 2026-11-04 · engine · SubjectMatte (subject cut-out as a z-layer: flash, orbit-behind, ribbon-wrap, tracking HUD)
- Needed by: none yet (editor note on ig-DfSrDF-Riau: combine these effects with the 3 poster frames as the visual hook)
- Stand-in used: PhotoHero with text under a duotone photo
- What it should do: one alpha cut-out of the subject (engine/assets.py cutout step, shared with PosterHook) usable as (1) flat-fill silhouette flash, 1 frame, white on black/navy, hard cut between grounds; (2) occluder so text and a ribbon path can pass BEHIND the head/torso and in FRONT elsewhere (per-segment z); (3) orbiting words on an ellipse that flip behind the mask; (4) TrackBox: corner brackets + mono readout following a face point. Spec: `references/cards/ig-DfSrDF-Riau/motion/spec.md` beats A and B.
- Evidence: 1 card (ig-DfSrDF-Riau)

### 2026-11-03 · shot · PosterHook (5-style poster opening: bold / minimal / brutalist / cinematic / editorial)
- Needed by: none yet (editor note on ig-DeUeBaQiYEl: use these styles as the opening hook frames)
- Stand-in used: PhotoHero + OpeningFigure
- What it should do: cut-out subject (alpha PNG) on a flat ground; text layer BELOW the subject (headline partly hidden), metadata layer above. Style tokens per card.md bullets: ground hex, type class (grotesk / condensed / serif italic), headline 35-100% poster width, 1.5-3% metadata. Build one new element every ~0.7-1.0 s; colour flip / accent swap ~0.2-0.3 s. Needs a subject-cutout step in engine/assets.py.
- Evidence: 1 card (ig-DeUeBaQiYEl)

### 2026-11-01 · engine · RollWorld (persistent A-roll layer: chapter spine + host bead + fixed headline; shots render into its centre slot)
- Needed by: none yet (editor note on ig-DfKFK7RJdjl: "what we are making is only B-roll; we still lack the A-roll … learn how the structuring should be")
- Stand-in used: independent shots with cuts/morphs between them (no persistent layer)
- What it should do: one layer for the whole reel: grey rail at x 0.04 W with blue progress fill, a host bead (illustrated head, needs a host asset from the editor) at y 0.28 H beside a numbered chip, one headline caption at fixed y 0.15 H. One chapter per story beat (4.5–6 s). Hand-off 0.67 s, no cut: bead drops 0.27 s `E.bez(.5,1,.89,1)`, new node scrolls −0.70 H in 0.40 s `E.bez(.25,.1,.25,1)`, old content exits ease-in 0.33 s `E.bez(.32,0,.67,0)`, then ≈0.7 s empty grid before the first object. Centre slot (y 0.30–0.85 H) hosts existing shots as inserts (≈20 % of runtime). Spec: `references/cards/ig-DfKFK7RJdjl/motion/spec.md` beat (a).
- Evidence: 1 card (ig-DfKFK7RJdjl)

### 2026-11-01 · shot · GrowGraph (hub + N nodes added on spoken names; edge draw, node pop, counter flip)
- Needed by: none yet (beat (c) of ig-DfKFK7RJdjl, 31.1–32.1 s)
- Stand-in used: Dock tiles landing one by one
- What it should do: hub with "n/N" counter chip and dotted orbit; nodes on a pentagon (72° steps from 12 o'clock); per node: edge draws 0.13 s ending 0.14 s before the spoken name, node tile scale 0.6→1.0 + blur 6→0 in ≤0.13 s on the name's frame, counter hard-swaps on the same frame, sub-label chip lands 0.8 s later on the job word; nothing else moves (≥0.8 s still read between adds); counter turns green at N/N. Same shot with a tree layout (bracket draws, 3 folders drop on their names).
- Evidence: 1 card (ig-DfKFK7RJdjl)

### 2026-11-01 · object · KeywordBox (caption emphasis box, sans or serif-italic)
- Needed by: none yet (beat (b) of ig-DfKFK7RJdjl; extends PhraseBuild above)
- Stand-in used: caption accent colour (V9)
- What it should do: emphasis word gets a pale-blue fill + 1 px blue hairline + 4 corner handle dots (selection-box look), lands on the word's own frame, box grows with the word; `*w*` = Inter semibold box, `*~w*` = serif-italic box; plain words grey out 0.07–0.13 s after the next word lands, keywords stay black; caption is one fixed-y line, one word per spoken word (blur-in 0.07–0.13 s), line blanks 0.07 s at clause end. Needs a serif-italic face for the studio (Inter-only rule: editor to decide).
- Evidence: 1 card (ig-DfKFK7RJdjl)

### 2026-11-01 · shot · RecapChecklist (spine collapses into a ticked checklist, bead runs down, loop closes on the hook)
- Needed by: none yet (beat (d) of ig-DfKFK7RJdjl, 69.1–72.5 s)
- Stand-in used: EndBrand without a recap
- What it should do: 0.27 s blur-dissolve of the last insert to a 13-row list (pitch 0.047 H from y 0.262 H); bead runs rows 3→10 in 0.6 s then decelerates, parking on the last row ≈2.3 s after it starts; rows tick 0.12–0.27 s each behind the bead (grey→black semibold label, ring→blue check, rail segment fills); last word triggers a pop (0.55→1.0, ±4° wobble) of the product mock. Headline caption answers the opening promise.
- Evidence: 1 card (ig-DfKFK7RJdjl)

### 2026-10-30 · shot · WordMontage (one pinned word over images cut on a 0.5 s grid)
- Needed by: none yet (editor wants beat (a) of x-sol-launch-1m, 5.07–9.0 s; spec `references/cards/x-sol-launch-1m/motion/spec.md`)
- Stand-in used: PhotoHero + a fixed headline word (cannot cut images on a grid)
- What it should do: one word fixed at centre (never re-centred), N full-bleed images swapped by hard cut on the 15 fps grid (0.533/0.467 s alternating = 0.50 s beat), no push-in; first image settles 1.07→1.0 in 0.13 s; word changes only on an image cut; optional tile-stack image (tiles pop 1 per 0.067 s).
- Evidence: 1 card (x-sol-launch-1m)

### 2026-10-30 · shot · StepDive (zoom drawn at 15 Hz, then a ≥1.2 s still read)
- Needed by: none yet (beat (c), 18.5–20.5 s) and (d) icon swell 36.47–37.1 s
- Stand-in used: Dock + dive (V2) at 30 fps (smooth, no 2-frame holds)
- What it should do: one zoom ×5.35 about a focus point, sampled every 0.067 s (each state held 2 frames), ln-scale `E.bez(.54,0,.44,1)` over 0.81 s, then hold ≥1.2 s with an icon hop (−10 % H, 2 bounces) and a yellow 0.9 s subtitle. Same shot with ln-scale `E.bez(.77,0,.91,1.02)` 0.61 s for an icon swelling to fill the frame.
- Evidence: 1 card (x-sol-launch-1m)

### 2026-10-30 · object · PhraseBuild (centred line built word by word, clutter landings, hand-off cut to subtitle)
- Needed by: none yet (beat (b), 21.0–25.5 s)
- Stand-in used: captions.style play + PhotoHero tiles
- What it should do: words pop on appended at the right while the line glides left (`E.bez(.21,.99,.39,.86)` 1.5 s, then `E.bez(.21,.18,.20,.87)` 0.67 s re-centre after the last word); 6 tilted pieces land from the nearest edge on a 0.333 s metronome (0.40 s, `E.bez(.2,0,0,1)`); ≥0.7 s still; one-frame cut to the bottom subtitle (white → yellow, y 49 % → 90 % H, size ×0.77). Needs a shared `subSize` token.
- Evidence: 1 card (x-sol-launch-1m)

### 2026-10-30 · object · BadgeTick (icon with a counter badge ticking on a 0.4 s grid)
- Needed by: none yet (beat (d), 34.5–37.5 s)
- Stand-in used: NumberStack / StatCard count
- What it should do: icon + red badge, hard digit swaps 7→8→15→36→52→99 at 0.20 s then every 0.40 s, no scale pop, then the icon swells to full-bleed.
- Evidence: 1 card (x-sol-launch-1m)

### 2026-10-30 · engine · WordBurstExit (statement leaves by zoom-blur, per-word split)
- Needed by: none yet (beat (e), 4.5–5.13 s)
- Stand-in used: moves punch + blur on the whole text block
- What it should do: after a 0.4 s read, line scales ln-scale `E.bez(.6,0,1,.5)` ×2.75 in 0.5 s while words split (one up −0.4 ascender, one down +0.5, ±7° tilts), zoom-blur on the last 3 grid steps, then a hard cut to the next beat in one frame.
- Evidence: 1 card (x-sol-launch-1m)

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

## 2026-11-10 · helper · E.spring (analytic damped spring) (engine/runtime motion kit)
- Needed by: none yet (link-learned: emilkowal.ski/skill, LottieFiles motion-design-skill)
- What it should do: `E.spring(p, {duration, bounce})` or `{stiffness, damping, mass}` returning a 0..1(+overshoot) value as a pure function of t (closed-form underdamped solution, no integration state), so a hero can settle with 1-2 decaying overshoots; presets: stiff 400/26, standard 300/20, bouncy 200/12, gentle 120/22. Also `E.follow(t, driver, lag)` for scrub-like trailing smoothing (GSAP `scrub:1`).
- Stand-in used: `E.eBack` / `paper-bounce` bez.
- Evidence: 3 links in card ig-DfKaOBqjUr4.

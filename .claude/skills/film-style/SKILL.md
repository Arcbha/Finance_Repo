---
name: film-style
description: Choose and suggest the right film / animation style for a reel for The Rupee Magazine section from the 99-style Lemo-Opuscar library (studio/film-styles), matched to the story and kept in rotation so no style repeats too often. Use at /reel stage C before the colorist and section directors, at /storyboard for Remotion reels, whenever the editor asks "which style / animation should this reel use", "suggest a style", "use one of the Lemo styles", or names a style for a reel.
---
**The library expands the horizon; it never limits creativity** (editor, 2026-11-10). A style is a grammar to learn, not a template to fill: take its medium, motion signature and logic, then make frames its demo never showed, for this story.

# Film style — choose, adapt, rotate

One section of a reel (usually **S2 explainer** or **S3 set piece**, studio/SECTIONS.md) may be built in a Lemo-Opuscar style. The hook (S1) keeps its own design language (studio/HOOKS.md §0). This skill picks the style; the section director builds it.

Files: `studio/film-styles/STYLES.md` (the 99, by category) · `studio/film-styles/fit.json` (hand-tagged fit for markets reels) · `studio/film-styles/lemo-opuscar/styles/<style>/STYLE.md` (the style prompt) · `engine/film_style.py` (rank, pick, rotation gate) · trail `studio/ledger/film-style.json`.

## 1. Know the story first
Read the reel's `script.md` (or `news/inbox/<slug>/meta.json` before a script exists). Write down, for yourself:
- the **one mechanism** the viewer must understand (e.g. "spreads widen = lenders demand more to take risk"; "sugar → ethanol → PLA plant")
- **which section** carries it: S2 = the facts (price vs reference, the result, a chart); S3 = the industry's own object or process
- the **real data** available (prices.json, two-source figures). A style may only animate figures we have.

## 2. Rank
```
python3 engine/film_style.py suggest <slug> --section S2|S3
```
It infers story and sector tags from the reel's text, scores every style (story fit, sector fit, how naturally it carries markets news, section), subtracts recent use, adds a bonus for never-used styles, blocks anything resting, and prints a top 5 (at most 2 per category) plus one ★ wildcard from a fresh category. If the inferred tags are wrong, re-run with `--story macro,commodity --sector energy` (vocabularies at the top of `engine/film_style.py`). For a story with no folder yet: `--brief "one paragraph"`.

## 3. Look before choosing
Open only the **top 3 + the wildcard**: each `STYLE.md` and `poster.jpg`. Not DEMO.md, not the demo code yet. Judge each against five questions:
1. **Is the style's core move the story's mechanism?** (Map Explainer for a strait, Spreadsheet Film for "the total hides it", Blueprint for "how the plant makes money".) A style that only decorates loses.
2. **Can our real figures drive it?** No style earns an invented number.
3. **Can we build it in our engine within the reel's budget?** `needs` in the suggest output: three.js is fine (engine libs); **generated images** → we don't generate them, so find another route or drop the style; **archive footage** → only real, sourced footage (notes.md), two-source rule for any figure in it.
4. **Does it contrast with the hook?** A different design language on ≥ 2 axes, with ≥ 1 visible thread (T47). Also not a near-copy of the last reels' look (`python3 engine/film_style.py status`).
5. **Does it hold at 9:16, muted, with captions in the band** (≈1320–1450 px) and inside the safe zone?

`none` is a valid answer: if no style serves the story better than the house look, say so. Never pick a style just for novelty.

## 4. Pick (and say why)
```
python3 engine/film_style.py pick <slug> <style|none> --section S2|S3 --why "<one line: why this style IS this story>"
```
Writes `<reel>/film-style.json`. A resting, reserved or sibling-used style is refused. Only the editor can override, and the reason is recorded: `--force "<editor's words>"`.

Report to the editor/orchestrator in ≤ 6 lines: the top 3 with a one-clause verdict each, the pick, the section, the why.

## 5. Adaptation brief (notes.md `## Film style`)
For the section director, ≤ 12 lines:
- **Keep (the grammar, 3–5 items from STYLE.md):** medium and texture, palette logic (not its exact hexes), the motion signature, camera behaviour, type treatment.
- **Change for us:** 9:16 framing; Inter captions via the house caption track; text tiers and one hero per frame; safe zone; the colorist's palette thread (color.json) carried through the style's logic; our real figures as the drivers.
- **Never take:** the demo film's story, characters, layout or shot order; its narration, music or exact palette; the Clawd mascot or any third-party mark (not licensed).
- **Worked example:** the director may open DEMO.md and one demo file (e.g. `demo/film.js`) to see how the move is built. Their demos are HTML/JS, like our engine: port the technique, not the file.

## 6. Gates and memory
- Build (stage D): `python3 engine/film_style.py check <slug>` must PASS (it fails with no decision, or a pick that breaks rotation).
- Section accepted by the editor: `python3 engine/ledger.py record <slug>` records the style in `studio/ledger/film-style.json` (Remotion reels: `python3 engine/film_style.py record <slug>`). A rejected section's style is recorded too, as for hooks, so it rests.

## Rotation rules (engine/film_style.py; overrides in studio/ledger/cooldowns.json → "film-style")
| Rule | Value |
|---|---|
| A style rests after use | 12 reels |
| A category rests after use | 3 reels |
| Reserved: picked by another reel still in production (not yet recorded) | blocked, up to 21 days |
| Versions `<slug>-a/-b…` | never share a style or a category |
| Frequency | −1.5 rank per use in the last 30 reels; −0.5 per category use in the last 8 |
| Explore | +0.75 for a style never used |

## Carousels and two-section pieces
A carousel is its own piece: add `--carousel` to suggest/pick/check/record (folder `studio/carousels/<slug>`, trail key `carousel:<slug>`), so it never collides with the reel of the same story. One piece may carry **two picks** (e.g. S2 explainer slide + S3 set-piece slides), always in **different styles and categories**; picking a section again replaces its pick.

## Versions
When the editor asks for N versions of a section, each version runs this skill separately and must land in a **different style and category**. The sibling rule enforces it.

## Maintenance
Upstream adds styles: re-vendor `studio/film-styles/lemo-opuscar/` (see STYLES.md header), run `python3 engine/film_style.py index`, hand-tag every style it lists as untagged in `fit.json` (`prior` 0–3, `sections`, `story`, `sector`, `idea`), and regenerate STYLES.md. When the editor rates a reel, a style that worked can get its `prior` raised in fit.json, and one that failed gets it lowered, with a note in `idea`.

# Slide grammar — one structure, decided once (editor 2026-12-14, FIRM, E-101)

The editor on the 11 December pre/post-market posts: "The spacing is going wrong in headers. Fix a pattern and location and padding and follow that systematically" · "Make a structure/rules which agent/model can follow. Our frontier models should decide the structure and give directions once, and the models/agents can follow that" · "05/08 is literally a failure slide and wastage of tokens. How do we ensure our lighter models doesn't create such slides".

So the structure of a slide is no longer invented per post. This file is the structure; `engine/runtime/grammar.css` holds its positions and gaps; `engine/grammar.py` measures every rule on the slide's own page and its pixels (gates below, posts dated from 2026-12-15, floor: they block). Layouts still rotate and the art is still new every post: the grammar fixes WHERE things sit and HOW text is built, never the idea.

## Who decides what
- **The planner (frontier model: Claude Sonnet, or Codex Sol when Sonnet is limited)** writes the slide plan ONCE, in carousel.json, before any slide is built: per slide `layout`, `heading`, `dek`, `kicker` (optional), `block` + its items, `picture` {subject, kind, why}, `foot` (optional). This is the "directions once".
- **The builders (DeepSeek Flash workers)** fill the plan into the slide page with `grammar.css` classes. They never change the structure, never add text that is not in the plan, never move text into the header band, never put art under text.
- **A slide that fails a grammar gate twice goes back to the planner**, who rewrites that slide's plan (a different block, a shorter dek, a different picture zone). It never ships as it is, and a builder never "fixes" it by weakening the plan.

## §1 Header band — one pattern, one place
- 0–124 px belongs to the engine's wordmark (58–98 px, left, 72 px margin). Nothing of the slide's own text starts above 124 px. Gate "Header band".
- The text zone starts at **136 px** (`.g-text`, `--g-top`); sides 72 px; the kicker (if any) is its first line, then the headline 24 px below it.
- The cover's date label ("11 December · Close") is the first line of the cover's text column, at 136 px, tag size, left on the 72 px margin, never beside or over the wordmark. Poster pages keep 0–124 px empty (`poster.py` COVER_BAR 124).
- Section names like "Act II · The close" are not kickers unless the plan declares them as `kicker`.

## §2 Headline + dek — every slide, the cover included
- Every headline (cover and slides 2 … n−2) is followed by its **dek**: 1–2 sentences, ≤ 26 words, ≤ 16 words a sentence, written so a 10-year-old could repeat it — who/what, and why it matters to you. No jargon a child would not know, at most one number. Gate "Headline + dek".
- The dek sits 22 px under the headline (`.g-dek`, 30 px type, ≤ 880 px wide). On the cover it is poster.json `dek` (and carousel slide 1 `dek`), one `data-sub` line; it does not count against the cover's 12-word budget.
- Examples. Headline "Banks said no to the Fed." → dek "The US raised interest rates, yet Indian bank shares rose. Cheaper oil helped more than dearer money hurt." Headline "Cheap AI caps what India charges" → dek "If AI tools get cheaper, clients may pay Indian IT firms less for the same work."

## §3 Body — one block per slide, chosen by the planner
Every body slide declares `block` and its items. Gate "Body block"; gate "Paragraphs" (measured: no paragraph past 3 lines).
| block | items | use it for | rule |
|---|---|---|---|
| `rows` | `rows: [{name, value, change}]` | two or more figures: indices, closes, flows | one subject a row: Nifty 50 one row, Nifty Bank the next; never two indices in one sentence |
| `numbered` | `items: [{value, text}]` 3–5 | the day's moves, reasons, stocks in the news | a figure + one plain line each (post-market slide 6, 11 December) |
| `bullets` | `bullets: ["**lead** clause"]` 3–5 | the world, tomorrow, what to watch | a bold lead + one clause each (post-market slide 7, 11 December) |
| `para` | `copy: [...]` ≤ 2 sentences, ≤ 40 words | one idea that needs a sentence | ≤ 3 lines on the slide |
- A data slide with two or more `figures` uses `rows`. The hero figure (if any) sits between the dek and the block, once (gate "One number, one place").
- "Three points" are three bullets or three numbered items, never one paragraph with line breaks.

## §4 Text zone and picture zone never overlap
- Each layout gives the text and the picture each their own zone (`.g-text` + `.g-pic.top|bottom|left|right`). The picture's subject sits wholly inside its zone; nothing of the picture runs under body text.
- A full-bleed picture (`.g-pic.full`) is allowed only with the text on its own solid plate (`.g-plate`, the slide's ground, opaque), never on a see-through scrim over busy art.
- Measured, gate "Text on clear ground": with the text hidden, the pixels behind every line give ≥ 4.5:1 (body, tags, footers) or ≥ 3:1 (headings, hero figures) at the 10th percentile, and a body line never sits on busy picture (≤ 7.5 % strong edges). The bike under the Eicher text (1.1:1) and the Swiggy slide (every line < 2:1) fail it.
- No sandwich: a full-width text plate across the middle that leaves the picture as a strip above and a strip below (the Tata file slide) fails gate "Picture sandwich". Give the picture one whole zone and put the text in the other.

## §5 Pictures — the creative director's plan, one picture per slide
- The planner writes `picture` {subject, kind, why} for every slide 2 … n−1, with `kind` ∈ literal · place · leader · market · product · document · metaphor. Gate "Picture plan".
- **Literal first.** Body slides show the real thing the slide is about: a market slide shows a market (NSE/BSE building, Dalal Street, the Wall Street / NYSE floor, a trading screen, a ticker board — rotate them); a company slide its product, plant, store or leader (studio/leaders.json); a macro slide the thing itself (a tanker for crude, notes for the rupee, a bond certificate for yields). Metaphors only on the cover, slide 3 (signature-follow) and the wild slide.
- **The cover's metaphor is the cover's.** It may come back once, on slide 3 (`coverEcho`, a new pose acting out slide 3's point); it is never the filler picture of other slides (the cracked ice and stone slabs on slides 2, 5 and 6 of 11 December pre-market).
- **One picture, one slide.** No slide shows another slide's picture or a crop or zoom of it, the cover's included (measured by structure + colour match; gate "One picture, one slide"). No subject twice in one post.
- The picture's focal subject is whole and readable at phone size inside its zone; a picture that only fills space is the wrong picture.

## §6 Post-market (Close) — permanent slides 6 and 7
The editor: "6/8 and 7/8 are good. Such type of slides should be permanent in our Close sessions."
- **Slide 6 = `numbered`**: "N reasons / moves" — 3–5 items, each a figure (value) + one plain line; headline left, the list in its own column or band, the picture in its own zone (a row of seats with one prop each, 11 December).
- **Slide 7 = `bullets`**: "the world and tomorrow" — 3–5 bullets, each a bold lead + one clause, on a calm ground, the picture in its own band.
- Gate "Close format" (post-market posts). The rest of the post-market format stays as in `.claude/commands/postmarket.md`.

## §7 Only the script is printed
- Every word on a slide comes from its public fields: heading, dek, kicker, copy, rows, items, bullets, figures (value, label, note), line, cta, follow line, labels, foot. Gate "Script words only".
- Briefs are never printed: `art`, `artFact`, `look`, `motif`, `note` inside `follow`, `followCarrier`, `coverEcho`, `why`, `picture`. ("NOTES — the stage stays open on the numbers" on 11 December slide 3 was a brief; "GOLD POOL · AUTOS" on slide 4 was the art direction.)

## §8 The logo
- The brand mark is the editor's logo (engine/brand.json `logo`: red disc, ₹, a white rule, THE RUPEE / MAGAZINE in serif caps), drawn by the engine (`carousel.py brand_logo`). Never an "RM" monogram or any home-made mark. Gate "Brand logo".

## Gates (engine/grammar.py + engine/carousel.py)
Header band · Headline + dek · Paragraphs · Body block · Text on clear ground · Picture sandwich · Script words only · One picture, one slide · Picture plan · Close format · Brand logo. Run alone: `python3 engine/grammar.py <slug>`.

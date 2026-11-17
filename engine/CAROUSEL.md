# Carousels — spec and copy rules

**The library expands the horizon; it never limits creativity** (editor, 2026-11-10). References, rules and libraries point a direction to grow in, never a fence: learn the grammar, then make something the references never showed, in the right direction (the editor's taste, the story, the house rules). What to send the library: `studio/LIBRARY.md`.

`python3 engine/carousel.py <slug>` renders `studio/carousels/<slug>/carousel.json` into 4:5 slides (1080×1350):
`out/NN.png` (stills) and `out/NN.mp4` (video slides), `contact.jpg`, `audit.txt`, `caption.txt`, and the RM Inbox
preview (Studio tab → Carousels, with a Share / Save button for the full-size files). Exit 1 = an audit gate failed.

## carousel.json
```json
{
  "story": "<news/inbox slug — the source guard reads its meta.json>",
  "title": "<working title>",
  "theme": "launch | ember | noir | paper",
  "facts": "<where the two-source facts live, e.g. studio/reels/<slug>/notes.md>",
  "slides": [ … 3–10 slides … ],
  "caption": "<the Instagram post caption>"
}
```
Text fields take the script emphasis marks: `*accent*`, `*^gain*`, `*_loss*` (one per line).

| type | fields | use |
|---|---|---|
| `cover` | `title` (≤ 9 words), `kicker`, `sub`, optional `figure` + `figureLabel` + `cite` | slide 1, always. The hook: stakes in the viewer's money. |
| `cover` + `clip` | as `cover`, plus `clip` {`src`, `from`, `to`, `y`}: a **video cover** whose copy is burnt into the shot (the fields still feed the audit) | a moving hook (the slide 1 signature shot). Chrome + Swipe → are overlaid. |
| `figure` | `value`, `label`, `note`, `kicker`, `tone` pos/neg, **`cite`** | one hero number and what it means |
| `chart` | `series` {`file`, `key`, `label`} (a prices.json) or {`points`, `label`}, `from`, `to`, `title`, `kicker` | the % is **computed** from the first and last point (never typed); tone follows the sign |
| `steps` | `title`, `items` [2–4 × {`text`, `value`, **`cite`** when `value` is a figure}] | a worked example, a process, a list |
| `compare` | `title`, `left` / `right` {`label`, `value`, `note`, `tone`, **`cite`**}, `vs` | before/after, A vs B |
| `statement` | `text`, `note`, `kicker` | one sentence that turns the story |
| `photo` | `image` (repo path, ≥ 1000 px short side), `title`, `note`, `kicker`, `credit` | a real asset, duotone with a scrim |
| `clip` | `src` (studio reel slug or repo .mp4), `from`, `to` (2–60 s), `y` (0 top … 1 bottom of a 9:16 source), `title`, optional `copy` [strings burnt into the shot, for the audit] | a video slide cut from a reel, cropped to 4:5, chrome burnt in |
| `end` | `line`, `cta` | last slide, always. Brand only, no third-party marks. |

Every slide gets the top bar (wordmark + n/N), the spine line with the progress dot (it runs off the right edge into
the next slide, so the swipe reads as one strip) and the footer (Swipe → on the cover).

## Copy rules (the reel rules, adapted for reading)
- **Golden rulebook first** (`studio/SCRIPT-RULEBOOK.md` §8): one component per slide (cover = hook, slide 2 = lock-in, body 1, rehook as the last line of the slide before body 2, body 2, summary, closing + CTA). carousel.json carries a `structure` map {component: slide number(s)}, and the carousel's notes.md carries the `## Structure` map (§9).
- **Slide 1 stops the thumb**: the viewer's money in ≤ 9 words (T15 stakes-first, T26 arresting frame). Never a topic label.
- **One idea per slide**, ≤ 38 words a slide, headings ≤ 12 words. Each slide ends on a reason to swipe: the next slide answers it (BUT / THEREFORE between slides, never "and then").
- **Plain Indian English** (T31): clauses ≤ 10 words, no slop list (engine/script_check.py), numbers over adjectives, talk to "you".
- **One hero figure per slide, and a figure lives in one place** (V10). Every figure carries `cite` → a notes.md row with two sources; hypotheticals are framed as an example.
- **The last line loops to the cover** (V11) and the CTA grows from it (save / send to a friend). No buy/sell call.
- **Never name or show the news source** (T36) — not on a slide, not in the caption.
- Mix: 6–8 slides is the sweet spot. Use a `clip` when a reel already shows the moment moving (the round trip, a chart drawing); put it mid-carousel, never as slide 1.

## Format learned from references
From `ig-DfWHoQrDbSZ` (8 slides, 4:5: 6 video slides + 2 stills, "how to remove the AI-ness from motion graphics"; card `references/cards/ig-DfWHoQrDbSZ`):
- **One headline, then one proof panel, on every slide.** The headline sits top-left in 2–3 heavy lines; exactly one word is the accent colour (the turn: *replace*, *mine*, *after effects*). Below it, a single proof — a chart, a code diff, a terminal, a side-by-side. Our `figure` / `chart` / `compare` / `steps` follow this; never two proofs on one slide.
- **Before vs after is the spine.** Slide 1 shows both sides at once (theirs vs ours); later slides isolate each side, then show the change that makes the difference, then the after again. For a money story: the naive read vs the real number (dollar gain vs rupee gain).
- **Video slides carry the proof, stills carry the explanation.** The moving slides show the thing working (a chart building, a counter, a result landing); the stills hold the rule the viewer should save (the diff, the list). Mix ≈ 3:1 video:still when a reel already exists to cut from (`clip` slides), and put the "rules" slide as a still so it can be read and screenshotted.
- **The rules slide is a list a viewer can copy** — short imperative lines (≤ 7 words each), 4–6 of them. This is the save-worthy slide; put it two-thirds of the way through.
- **The last slide is the ask in one line** (accent word on the action) over the finished result, not a logo wall. Ours: the end card's `line` + `cta`, with the payoff still visible.

From `ig-DfKaOBqjUr4` (14 slides, 4:5, "Selected design skills, Part 2"; card `references/cards/ig-DfKaOBqjUr4`; learn_for auto, tags: carousel, hook):
- **A catalogue uses one frozen template**: title 56 px + grey subline top-centre, one framed proof mid, one link/source pill bottom-left, "swipe" bottom-right. Only the proof and title change, so the swipe reads as a flip-book; the cover is the only slide that breaks the grid.
- **Cover = giant 3-line heavy sans centred over a graded photo**, small script kicker above and "Part 2" below, micro-labels in the corners.
- **One colour spike inside a dark run** (slide 12 saturated orange among near-black slides), then a quiet 90%-empty close: ask in one line, then a quote slide. Use the spike for the offer/turn, once.

## Audit (audit.txt)
Slide count 3–10 · opens on a cover · closes on the end card · cover headline ≤ 9 words · words per slide · one hero
per slide · text fits its box · safe area (72 px sides) · text contrast (WCAG AA, large ≥ 3:1) · every figure cited ·
one number, one place · source never shown · end card clean · photo resolution.

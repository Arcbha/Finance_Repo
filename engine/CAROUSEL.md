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
| `figure` | `value`, `label`, `note`, `kicker`, `tone` pos/neg, **`cite`** | one hero number and what it means |
| `chart` | `series` {`file`, `key`, `label`} (a prices.json) or {`points`, `label`}, `from`, `to`, `title`, `kicker` | the % is **computed** from the first and last point (never typed); tone follows the sign |
| `steps` | `title`, `items` [2–4 × {`text`, `value`, **`cite`** when `value` is a figure}] | a worked example, a process, a list |
| `compare` | `title`, `left` / `right` {`label`, `value`, `note`, `tone`, **`cite`**}, `vs` | before/after, A vs B |
| `statement` | `text`, `note`, `kicker` | one sentence that turns the story |
| `photo` | `image` (repo path, ≥ 1000 px short side), `title`, `note`, `kicker`, `credit` | a real asset, duotone with a scrim |
| `clip` | `src` (studio reel slug or repo .mp4), `from`, `to` (2–60 s), `y` (0 top … 1 bottom of a 9:16 source), `title` | a video slide cut from a reel, cropped to 4:5, chrome burnt in |
| `end` | `line`, `cta` | last slide, always. Brand only, no third-party marks. |

Every slide gets the top bar (wordmark + n/N), the spine line with the progress dot (it runs off the right edge into
the next slide, so the swipe reads as one strip) and the footer (Swipe → on the cover).

## Copy rules (the reel rules, adapted for reading)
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

## Diagram vocabulary
Learned from links in `ig-DfKaOBqjUr4` (not installed). It points a direction and does not limit you: pick the shape the *claim* needs, then draw it our way.
- **Ask first whether a diagram beats one sentence.** If a 3-row table or one line of copy says the same thing, use `steps` or `statement`. Never draw a one-shape "diagram". — https://diagramdesign.dev
- **Pick by the claim, not the look.** Flow of money through stages → *process/steps*. A start figure becoming an end figure through signed parts (profit walk, NAV bridge, fee drag) → *waterfall*. One amount splitting into shares (where your ₹100 SIP goes, IPO proceeds split) → *sankey* (3 columns at most) or our SplitFigure chips. Before vs after → *compare*, or a *slopegraph* for two dates × several names. Events in order (record date → ex-date → credit) → *timeline*. Layers of who holds what (promoter / FII / DII / retail; holdco → subsidiary) → *layer stack / nested*. Risk vs return or valuation vs growth → *quadrant* (≤ 12 dots). A cycle that feeds itself (buyback → EPS → price) → *loop*. Shrinking at each stage (applications → allotments) → *funnel*. — https://diagramdesign.dev
- **Skip the software-only types** for this studio: ER, UML, sequence, deployment, database schema, medallion, Kanban, Wardley, DP integration and security matrix. — https://diagramdesign.dev
- **Budget: one diagram per slide**, ≤ 9 nodes, ≤ 12 connectors, ≤ 8 bars (a waterfall's 8 includes both totals and at most one subtotal), ≤ 3 sankey columns. Over budget means two slides (overview, then detail). — https://github.com/cathrynlavery/diagram-design (MIT)
- **The accent goes on 1–2 elements**: the node or bar the slide exists for. Everything else uses ink, muted or soft. Four accents means you haven't picked the point yet. — https://github.com/cathrynlavery/diagram-design (MIT)
- **Totals anchor, parts float.** On a waterfall the start and end bars stand on the baseline and are the heaviest marks. Each part spans exactly its running level, a hairline carries the total across every gap, and every part prints its sign (+64 / −38). The walk must add up exactly: drop zero parts, use one unit throughout, never a clipped axis. — https://github.com/cathrynlavery/diagram-design (MIT)
- **Band width is data, and every column sums to the same total** (sankey). Use one px-per-unit scale, fold anything thinner than 4 px into "Other", and draw no arrowheads (the order of the columns gives direction). — https://github.com/cathrynlavery/diagram-design (MIT)
- **Gain and loss also read without colour**: the `pos`/`neg` tier plus a printed sign, or a filled vs hollow bar. Colour alone fails greyscale and colour-blind viewers. — https://github.com/cathrynlavery/diagram-design (MIT) · https://vercel.com/design/guidelines
- **Connectors are orthogonal** (right-angle elbows, r ≈ 8). Labels are ≤ 14 characters on an opaque mask with a 6–10 px gap from the line. No two strokes share a path or an attach point. — https://github.com/cathrynlavery/diagram-design (MIT)
- **On a video slide a diagram may build, never explain itself by moving alone**: the finished frame is complete and readable as a still. Build in ≤ 8 ordered steps with ≤ 2 items entering at once, then hold the end state. Don't animate coordinates, routes or labels. — https://github.com/cathrynlavery/diagram-design (MIT, references/animation.md)
- **Slides are a fixed stage**: author at 1080×1350, scale it whole, never reflow. If the content doesn't fit, split it into a continuation slide; don't shrink the type. — https://github.com/zarazhangrui/frontend-slides (MIT)
- **Match motion to the feeling, one orchestrated entrance per slide** (staggered reveal). Editorial means staggered text plus image/text interplay. Professional means short, quiet moves. Our engine runs these as functions of t (no CSS transitions). — https://github.com/zarazhangrui/frontend-slides (MIT, animation-patterns.md)

## Hierarchy & spacing
- **Squint and greyscale test every slide.** The hero still wins when the slide is blurred and the colour removed. If it doesn't, fix size, weight and spacing before you touch colour. — https://skills.wondel.ai/skills/refactoring-ui/ (MIT)
- **Use one or two emphasis levers, not all three.** Size, weight and tone emphasise; only the single hero gets all three. Labels sit below their values (smaller, lighter, or uppercase-small) and the value is the thing read. — https://skills.wondel.ai/skills/refactoring-ui/ (MIT)
- **Spacing comes from a scale** (multiples of 4/8: 8, 16, 24, 32, 48, 64, 96 at 1080 wide), never 13 or 23. The gap between groups is always larger than the gap inside a group. — https://skills.wondel.ai/skills/refactoring-ui/ (MIT) · https://github.com/cathrynlavery/diagram-design (MIT, 4px grid)
- **Start with too much space, then remove some.** Body text sits in a narrow column (the source gives 45–75 characters for web prose; a slide wants the short end). Full-width text is almost never right. One dominant element beats evenly spread items. — https://skills.wondel.ai/skills/refactoring-ui/ (MIT)
- **Vary the cards.** Never use three identical equal-width cards. Vary widths (e.g. 1.1 : 1 : 0.9) or feature one card and shrink the others. — https://github.com/cathrynlavery/diagram-design (MIT)
- **Get depth on a slide from lightness and hairlines, not drop shadows.** A raised card is a shade lighter (dark theme) or white on paper (light theme), with a 1 px semi-transparent border. Radius stays 6–10 px. Nested radii are concentric (child ≤ parent). — https://github.com/cathrynlavery/diagram-design (MIT) · https://vercel.com/design/guidelines
- **Tint neutrals toward the theme hue.** Pure greys look dead, so borders, muted text and plates lean to the palette, and the darkest ink is near-black, not #000. — https://skills.wondel.ai/skills/refactoring-ui/ (MIT) · https://vercel.com/design/guidelines
- **Left-align multi-line text.** Centre only a short headline or the single figure. — https://skills.wondel.ai/skills/refactoring-ui/ (MIT)
- **Use tabular figures wherever numbers line up** (compare, steps, tables) so digits don't jitter. Keep number and unit together (₹3,600 Cr, 12 %), using a non-breaking space. — https://vercel.com/design/guidelines
- **Charts: a single number is a big number**, not a chart. Two numbers make a compare with the change shown. Use a line for change over time and a bar for a few categories, horizontal when labels are long. — https://skills.wondel.ai/skills/refactoring-ui/ (MIT, references/data-visualization.md)

## Audit (audit.txt)
Slide count 3–10 · opens on a cover · closes on the end card · cover headline ≤ 9 words · words per slide · one hero
per slide · text fits its box · safe area (72 px sides) · text contrast (WCAG AA, large ≥ 3:1) · every figure cited ·
one number, one place · source never shown · end card clean · photo resolution.

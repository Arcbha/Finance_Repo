# Text contrast — a standard, so nobody has to eyeball it

## Why a standard at all

Every reel had the same recurring fix: text that was fine on one canvas went
grey-on-grey when the canvas changed, or a headline dimmed out when a
background animated under it. Judged by eye, per reel, forever.

There is a real standard for this, and it is not the WCAG 2.1 contrast ratio.

**APCA** — the Accessible Perceptual Contrast Algorithm, the candidate method
in the WCAG 3 working draft. It reports **Lc** (lightness contrast) from 0 to
about 106. It replaces the ratio for our purposes because the ratio is
specifically wrong for this work:

- Ratio is **polarity-blind**: it scores white-on-black and black-on-white
  identically, when perceptually they are not the same. Half our canvases are
  dark and half are light, so polarity is the whole problem.
- Ratio **over-rewards huge bold type** and under-rewards thin small type,
  which is backwards for a channel whose display type is 900-weight at 130px
  and whose furniture is 21px tracked-out labels.
- Ratio ignores weight and size entirely. APCA takes both.

## The thresholds

| Lc | Use |
| --- | --- |
| **90+** | Preferred for body text and burned-in captions |
| **75** | Minimum for fluent body text |
| **60** | Minimum for large text (≥36px) and non-fluent labels |
| **45** | Minimum for display headlines (≥72px, weight ≥700) |
| **30** | Absolute floor for any text — furniture only (ticker, axes) |
| **15** | Non-text only — rules, borders, background structure |

Below Lc 15 is invisible, which is correct for the canvas structure and wrong
for everything else. The ticker in a recent reel sat around Lc 12: that is why
it was unreadable.

## How you use it — tiers, not hexes

**Never write a text colour in a scene.** Pick a tier from
`tokens/contrast.css`. Each tier is pre-checked against all six canvases, so
switching canvas can never break legibility.

| Token | Lc | For |
| --- | --- | --- |
| `--text-hero` | ~100+ | The one headline or number the frame is about |
| `--text-primary` | ~95 | Headlines, captions, body |
| `--text-secondary` | ~62 | Supporting labels, dates, units, windows |
| `--text-tertiary` | ~36 | Furniture: ticker tape, chart axes, watermarks |
| `--text-accent` | ~52 | Large accent text only — never body |

One `--text-hero` element per frame. If two things are hero, neither is.

Direction colours (`--canvas-pos` / `--canvas-neg`) are exempt from tiering but
not from the floor: they are tuned per canvas to clear Lc 60 at ≥36px, which is
why the light canvases use a deeper green and red than the dark ones. Never use
a raw `--green-500` / `--red-500` on a light canvas.

## Animated backgrounds — the rule that stops per-reel fixing

A tier guarantees contrast **against the canvas base**. The moment a background
animates under live text — a hook flash, a colour wash, a duotone image pushing
past, a chart fill growing behind a label — that guarantee is void, because the
luminance under the text is now a moving target.

So: **text over any changing luminance must be protected.** Pick one, in order
of preference:

1. **Scrim.** Put `--canvas-scrim` behind the text block. Cheapest, invisible
   on a structured canvas, and it travels with the text.
2. **Plate.** `--canvas-plate` — an opaque panel. Use when the background
   behind the text is photographic or high-contrast.
3. **Tier promotion.** Animate the text's own colour up a tier for the duration
   of the background change, and back down after. Use when a scrim would break
   the composition — e.g. a hero number that must sit directly on the canvas.
4. **Glow.** `--canvas-glow` — a soft same-polarity shadow (dark glow on dark
   canvases, light on light). It is a *supplement*, never the whole answer.

Never let a headline ride an unknown luminance and hope. If you cannot say what
is behind the text at every frame of the animation, protect it.

### Corollary: hooks and flashes

A hook beat that flashes the canvas brighter must move the text **with** it. If
the background lifts, the text tier lifts too — a headline that was
`--text-primary` becomes `--text-hero`, and returns when the flash resolves.
Both changes share the same easing and duration as the background change, so
they read as one event rather than a colour glitch.

## Self-check before delivery

For every text element in every frame:

1. Is its colour a tier token, not a hex?
2. Does its tier clear the threshold for its size and weight?
3. Is there exactly one `--text-hero` in this frame?
4. Does anything animate the luminance behind it? If yes, is it scrimmed,
   plated, promoted or glowed?
5. On the lightest and darkest canvas this reel could use, does it still hold?

Any "no" is a defect. The point of the tier system is that this check is
mechanical — you should never be squinting at a screenshot deciding whether
grey-on-grey is acceptable.

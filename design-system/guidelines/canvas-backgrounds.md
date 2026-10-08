# Canvas backgrounds — structure and colour rotation

## The rule

**Every reel background is a professional canvas colour plus a subtle
geometric structure.** Never a flat fill, never a soft blurry gradient blob,
never a photograph without the duotone treatment. Three layers, always in this
order, all supplied by `ReelCanvas`:

1. **Canvas** — the base colour or near-flat vertical gradient.
2. **Structure** — one geometry: grid, fine grid, dot lattice, isometric mesh,
   concentric rings, column rules, or hatch.
3. **Finish** — centre vignette + print grain.

The structure sits at the edge of visibility: roughly 5–8% contrast against
the canvas. If you can read the pattern before you read the headline, it is
too strong. It exists to make the frame feel measured and engineered, not to
be noticed.

## Why structure at all

A business channel competes with flat-fill AI slop on one side and
over-designed broadcast graphics on the other. A ruled background reads as
*instrument panel* — the same reason engineering drawings, trading terminals
and financial print all sit on grids. It also gives type and charts an implied
baseline to align against, which is why beats on the same canvas feel like one
document rather than six unrelated slides.

## Canvases

Six, all professionally neutral. Pick one per reel and hold it across every
beat — the canvas is the reel's identity, the pattern is its texture.

| `canvas` | Reads as | Use for |
| --- | --- | --- |
| `white` | Clean, factual, print | Explainers, "how it works", neutral analysis |
| `paper` | Editorial, warm, considered | Long-form context, history, profiles |
| `grey` | Institutional, sober | Regulation, policy, dry structural stories |
| `black` | High contrast, urgent | Breaking news, single shocking number |
| `ink` | The channel default | Anything; safest choice for a mixed run |
| `navy` | Markets, authority, night | Results, index moves, macro |

Type, muted type, accent and the positive/negative delta colours all switch
with the canvas. Read them as `var(--canvas-text)`, `var(--canvas-text-muted)`,
`var(--canvas-accent)`, `var(--canvas-pos)`, `var(--canvas-neg)` — never
hardcode a hex in a scene, or the scene stops being portable across themes.

## Patterns

| `pattern` | Geometry | Use for |
| --- | --- | --- |
| `grid` | 72px square rules | Data, comparisons, timelines — the default |
| `grid-fine` | 24px square rules | Dense number scenes; graph-paper feel |
| `dot` | 34px dot lattice | The quietest option; text-forward beats |
| `iso` | 60°/120°/0° mesh | Systems, supply chains, structural explainers |
| `rings` | Concentric circles from centre-top | One company, one epicentre, one number |
| `column` | 120px vertical rules only | Text-heavy explainer; implies newspaper columns |
| `hatch` | 45° fine hatch | Risk, loss, warning, "under pressure" |
| `none` | — | Only behind a full-bleed `DuotoneImage` |

## Rotation

Variability is the point — a channel that always looks identical stops
registering as new. Rules:

- Do not ship more than **two consecutive reels on the same canvas**.
- Across any five reels, use at least **three different canvases**.
- Do not repeat the same **canvas + pattern pair** within five reels.
- Keep light and dark roughly balanced over a month. Dark reads well on feed;
  light reads better in daylight and in bright-mode timelines.
- The story picks the canvas when there is an obvious fit (breaking → `black`,
  macro → `navy`, regulation → `grey`); otherwise rotate deliberately.

Log the pair in each reel's `notes.md` so the rotation is auditable.

## Forbidden

- Two patterns layered on one canvas.
- Pattern above 10% contrast, or a pattern that survives a squint test.
- Changing canvas mid-reel (an intentional one-beat inversion for a single
  shock number is the only exception, and it must return immediately).
- Coloured or gradient patterns. The structure is always `--canvas-line`.

## Implementation note

The `--pattern-*` tokens are written in `currentColor`, so whatever element
paints a pattern must also set `color: var(--canvas-line)`. `ReelCanvas` does
this for you. The reason: a `var()` written inside a custom property resolves
against the element that *declares* it, so a pattern token containing
`var(--canvas-line)` would freeze to the `:root` default and silently ignore
every theme scope — white lines on a white canvas. `currentColor` inside a
gradient resolves per element at paint time, which is what lets one pattern
token serve all six canvases.
- Purple/violet gradient backgrounds in any form.
- Pattern at full strength behind a chart — drop `patternOpacity` to ~0.5.

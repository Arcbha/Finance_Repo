The mandatory background layer for every reel scene — never place scene content on a bare `<div>` with a flat background colour.

```jsx
<ReelCanvas canvas="navy" pattern="iso" style={{width:1080,height:1920}}>
  <HookBeat />
</ReelCanvas>
```

Pick the canvas theme once per reel and keep it across all beats; pick the pattern to suit the story (`grid`/`grid-fine` for data, `iso` for structural or systems stories, `rings` for a single-company focus, `column` for text-heavy explainers, `dot` as the quiet default, `hatch` for risk and loss). Vary the pair between reels — see `guidelines/canvas-backgrounds.md` for the rotation rule and forbidden combinations.

The `--pattern-*` tokens are written in `currentColor` and `ReelCanvas` sets `color: var(--canvas-line)` on the structure layer — so if you ever paint a pattern by hand outside this component, set that `color` too or the lines freeze to the `:root` default.

Read colour from the canvas rather than hardcoding: `var(--canvas-text)`, `var(--canvas-text-muted)`, `var(--canvas-accent)`, `var(--canvas-pos)`, `var(--canvas-neg)`. That is what makes one scene component work on all six themes. Drop `patternOpacity` to ~0.5 behind a dense chart, and use `pattern="none"` only for a full-bleed `DuotoneImage` scene.

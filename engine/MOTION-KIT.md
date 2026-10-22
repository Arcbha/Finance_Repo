# Motion kit — writing a shot for one reel

The shot library (`engine/shots.json`) is a starting point, not a ceiling. When the idea needs something the library
doesn't have, write it: `studio/reels/<slug>/shots/<Type>.js`. It is loaded only for that reel; compile, the style audit
and the critic judge it like any other shot. A reel-local shot the editor rates **published** is promoted into the library.

## Contract
```js
// @shot {"props": ["title", "value"], "anchors": ["in", "land"]}      ← required header (compile validates against it)
'use strict';
E.shot('MyShot', ctx => {
  const { props: p, at, cam, layer } = ctx;            // at.* = resolved anchor times (seconds), arrays for list anchors
  const T = at.in, N = ctx.next ? ctx.next.at.in : T + 3; // own start, next shot's start
  let a, b;
  return {
    win: [T, N + 0.45],                                 // when this scene's layer is visible (overlap the next shot's entry)
    keys: [[T, 478, 860, 1.0], [N, 478, 860, 1.08]],    // camera keys [t, x, y, zoom] — one deliberate move per shot; zoom monotonic (never in then out — studio/CAMERA.md)
    fast: [[T, T + 0.35]],                              // spans rendered with motion blur (fast moves only)
    events: [T, at.land],                               // content events (the audit wants one every ≤ 1.5 s)
    capModes: [[T, N, 'blue']],                         // optional: caption palette while you own a full-bleed colour field
    build() { a = E.el(`<div class="abs" …>`); cam.append(a) },   // DOM once; positions in the 1080×1920 world
    render(t) { /* pure function of t: set styles from E.P(t, a, b) and eases */ },
    always(t) { /* optional: runs every frame even off-window (e.g. E.frame.blue = …) */ },
  };
});
```
Props may reference data: `"value": "figures:KEY"` or `"prices:SYM"` → `{value, unit, currency}` / `{pct, first, last}`;
show it with `E.figAny(v, k)` (k = 0..1 count-up). Never type a number into a shot.

## Toolbox (all on `E`)
- time: `P(t, a, b)` → 0..1 clamp · eases `eOut`, `eIO`, `eExpIn`, `eBack` (one soft overshoot) · `lerp`, `clamp`
- `blurIn(el, t, t0, dur=.32, dy=24)` — the house entry (soft focus → sharp) · `css(el, {…})` · `el(html)` · `esc(s)`
- figures: `figAny`, `fig`, `figText`, `money`, `tone(v)` → 'ink' | 'gain' | 'loss'
- theme tokens (never hex): CSS `var(--ink|--sub|--accent|--accentText|--onAccent|--surf0|--surf1|--gain|--loss|--field0..2|--onField)`,
  `rgba(var(--accentRGB), .3)`; in JS `E.T.<token>`, `E.rgb('inkRGB')` → [r,g,b]. Class `surf` = the house card; `d` = display type.
- assets: `E.asset('assets/x.png')` · fonts: Inter (variable, ≤ 650) for everything; Instrument Serif italic only via captions
- canvas: `<canvas width=1080 height=1920>` in build, draw in render (grids, particles, charts) — deterministic only
- objects: `E.objects.chip.hero(uid)` / `.inside(g, t, {...})`

## Hard rules (compile rejects or the audit fails)
- Every frame is a pure function of `t`: no `Math.random` (use a seeded hash of the index), `Date.now`, CSS
  `transition`/`animation`/`@keyframes`, timers, `fetch`.
- Anchors land on spoken words; figures land at the end of their spoken figure.
- Safe zone: content inside x 70–887, y 250–1500 (captions own 1236–1500 in play mode, ~1320–1450 in plain).
- Figures never scramble; counters/clocks never change inside a `fast` (motion-blurred) window — blur averages sub-frames and doubles the digits (PLAYBOOK T7).
- One hero per frame; text ≥ 20 px; no hard cuts — scenes hand over by focus pull, morph, sweep, wipe or whip.

## The bar (what the critic asks)
Would someone stop scrolling for this frame? Is it a new idea, or the last reel re-skinned? Does the motion carry
meaning (a number that outgrows the frame, a queue that shrinks to one person, a chart that becomes a wall)?
Netflix, not Discovery: a hook in the first second, a pattern break every 3–5 s, an open loop the end pays off.

## Beyond shots — a reel can also invent (same folder, same rules, any file in shots/)
```js
// a background that replaces the canvas gradient for the whole reel (shotlist.json "background": "starfield")
E.background('starfield', { build(el) { /* add a canvas/div into el */ }, render(el, t) { /* pure function of t */ } });
// a texture for full-bleed shots (FieldFigure / InsideObject "texture": "orbits") — same contract as engine/runtime/objects/chip.js
E.object('orbits', { inside(g, t, a) { /* draw on the 1080×1920 canvas g; a = {arrive, sweep, spot, density} */ } });
// a caption style (captions.cues {"3": "telemetry"} or in captions.rotation)
E.capStyle('telemetry', { build(c, i, el) { /* c.words = [{t, at, k}]; build DOM in el; return (t, {mode, col, glow, out}) => { … } */ } });
```
Every reel must add ≥ 1 device the studio has never shown (P13) and declare it in shotlist.json:
`"novelty": [{"id": "orbit-texture", "kind": "texture|background|caption|shot|transition|camera|broll", "what": "one line"}]`.
The audit checks the ledger (studio/novelty.json), records yours, and fails a texture/background reused from the previous reel.

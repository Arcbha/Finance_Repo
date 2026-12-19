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

## Libraries (opt-in per reel: `shotlist.libs`, engine/runtime/libs.js, vendored in engine/runtime/vendor)
Added 2026-11-15 from the editor's "20 GitHub repos" post. Use one when the idea needs it — never as decoration.
Worked example (all three in one shot, rendered and checked): `engine/examples/libs/LibsDemo.js` + `shotlist-snippet.json`.
- **three** (three.js r180 + post) → `const g = E.gl({parent: ctx.layer, camera: [0,0,10], fov: 35, env: true, bloom: {strength, radius, threshold},
  dof: {focus, aperture, maxblur}, grain: .25, rgbShift: .0015, vignette: [1.1, 1.2], pixel: 4})`; build meshes into `g.scene`
  (`THREE`, `THREEX.RoundedBoxGeometry|TextGeometry|SVGLoader|Line2…`), move them from t in render, then `g.draw(t)`.
  Real 3D objects, depth of field, bloom on the one lit thing: the set piece's "real light and depth".
- **gsap** (GSAP 3.13, free licence, every plugin) → `const tl = E.gsapTL(); tl.from(SplitText.create(el, {type: 'chars'}).chars,
  {yPercent: 120, stagger: .04, duration: .6, ease: 'expo.out'}, v.at)` — positions are reel seconds; render: `E.seek(tl, t)`.
  For kinetic type (SplitText), shape morphs (MorphSVGPlugin), line draws (DrawSVGPlugin), paths (MotionPathPlugin), curves
  (`E.ease('land', 'M0,0 C0.22,1 0.36,1 1,1')`, CustomWiggle, CustomBounce). Never `gsap.to/from/fromTo/delayedCall` (compile rejects).
- **lottie** (lottie-web, SVG renderer) → `shotlist.preload {"coin": "assets/coin.json"}`; `const L = E.lottie(el, 'coin')`; render:
  `L.at(t - t0)`. Icons and illustrated loops from LottieFiles; recolour to the reel's tokens; the source URL goes in notes.md.
- always available: `E.spring({stiffness, damping, mass})(seconds)` and `E.springEase(cfg)` → `{ease, dur, overshoot}` (physical springs,
  closed form) · `E.rng(seed)` (seeded random) · `E.emitter({seed, n, from, life, origin, speed, spread, dir, gravity, drag})(t)` →
  live particles at t (sparks, coins, dust; draw them on a canvas or into a THREE.Points).
- `shotlist.preload {key: path}` also takes `.svg` (text, e.g. an anatomy figure → `.claude/skills/anatomy/STUDIO.md`), `.glb`
  models (needs three) and `.typeface.json` fonts for TextGeometry → `E.data[key]`.
- Nothing may depend on the previous frame (no frame-history effects, no simulation stepping): render.py seeks, samples motion
  blur between frames and renders chunks in parallel. Same t → same pixels (checked 2026-11-15: 0 px difference out of order).
- Motion vocabulary — why a move feels right (anticipation, follow-through, stagger, the 1/3 rule, one motion personality):
  `.claude/skills/motion-design/STUDIO.md`. The machine as the explanation (set pieces): `.claude/skills/anatomy/STUDIO.md`.

## Hard rules (compile rejects or the audit fails)
- Every frame is a pure function of `t`: no `Math.random` (use `E.rng(seed)`), `Date.now`, CSS
  `transition`/`animation`/`@keyframes`, timers, `fetch`.
- Anchors land on spoken words; figures land at the end of their spoken figure.
- Safe zone: content inside x 70–887, y 250–1500 (captions own 1236–1500 in play mode, ~1320–1450 in plain).
- Figures never scramble; counters/clocks never change inside a `fast` (motion-blurred) window — blur averages sub-frames and doubles the digits (PLAYBOOK T7).
- One hero per frame; text ≥ 20 px; no hard cuts between beats — scenes hand over by focus pull, morph, sweep, wipe or whip.
  Inside a **kinetic beat** (`props.kinetic: true` on the shot) assets may snap-cut (audit "Hard cuts" ignores cuts there).

## Kinetic beats, assets, type ladder (T27–T29 — reference card x-sol-launch-1m; audit checks all three)
- **Tag every drawn asset** `data-asset="<name>"` on its root element (`<div data-asset="rupee-note">`); `<img>` counts by file
  name. Same name = same asset: a returning asset keeps its name. Specks/glyph-size elements (< 3000 px²) don't count.
- **Asset count (T27):** ≥ 1 distinct asset per 3.5 s of runtime (min 12) and never > 5 s without a new one. Reference:
  ~47 in 104 s, 11 per 10 s in the opening. Assets = photos, logos, drawn objects (a note, a badge, an ATM, a chip), headline crops.
- **Kinetic beat (T28):** one fixed anchor (a pinned word in the heading size, or an object) while 4–8 assets snap beneath it
  on a ~0.5 s metronome (`props.kinetic: true`); end on a 1–3 s still read. Plus **one repeatable asset** that returns ≥ 3×
  and changes state each time (the reference's mail badge ticks 6 → 99; a pile grows; it recolours into the payoff).
  Kinetic = snap + overshoot ease + stagger (E.eBack, offsets of 0.06–0.1 s), never a jittery camera.
- **Type ladder (T29):** ≤ 4 sizes in the whole reel — hero (≈ 180–220 px), heading (≈ 70–90 px), subtitle size (the
  caption's own size), tag (≈ 24–30 px). Reference ratio 5.5 : 2.2 : 1. A statement in the shot is set at the **subtitle size**
  and hands off: the sentence builds word by word in the shot, then the next words continue as the subtitle — never the same
  words in both at once (audit "Type ladder" fails an echo). Type may become the asset (a letter turns into the logo/object).
- **Reference motion (T30, reanimate):** a beat borrowed from a reference is built from `references/cards/<id>/motion/spec.md`
  (durations, stagger, cadence, still read) with its curves as `E.bez(x1, y1, x2, y2)` — a pure cubic-bezier easing
  (`E.bez(.22,1,.36,1)` = easeOutQuint). Declare it in `shotlist.motionRef`; the audit runs `engine/motion_check.py`.
  Workflow and commands: `.claude/skills/reanimate/STUDIO.md`.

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

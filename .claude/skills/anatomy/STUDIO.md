# anatomy in the Rupee Mechanics studio

Vendored from skills.wheresryan.sh/anatomy (MIT, LICENSE kept) on 2026-11-15, from the editor's "20 GitHub repos" post.
Left out: `.github/`, `tests/`, `evals/`, the built example `.html` pages (rebuild with `node examples/<name>/build.mjs`) and
the `*.test.mjs` files.

**Why we have it:** the setpiece-director's job (studio/SECTIONS.md S3) is to turn the story's data into the industry's own
object or process. Anatomy's one rule is the same rule, said better: **the object is the explanation** — a real, well-made
machine whose working *is* the concept, never boxes and arrows. Use it for the S3 set piece and for explainer objects
(a refinery, a loan book as a filing machine, a fund as a vault with valves, a chip fab line, a toll plaza).

## What we use
| anatomy | studio use |
|---|---|
| SKILL.md "The one idea that matters", the concept → object table | ✓ every set-piece concept starts here: one sentence, "what moves and what that motion means" |
| Parts list, craft rules, `references/craft.md` (parts vocabulary) | ✓ but at **Figure** size only (40–80 parts). Hero/Epic are out of budget for a 3–8 s set piece |
| `kit/iso-kit.mjs`, `lathe.mjs`, `tube.mjs` (isometric solids, four-tone shading, painter's order) | ✓ in Node, at build time: write the static drawing to `studio/reels/<slug>/assets/<name>.svg`, one `<g id>` per moving part |
| `references/webgl.md` (fire, water, light inside the drawing) | ✓ through `E.gl` (shotlist.libs ["three"]) or a raw canvas — same isometric camera, values from t |
| `kit/audit.mjs`, `node build.mjs --audit` (nothing passes through anything) | ✓ run it on the static drawing before it goes in the reel |
| Readout ("every number comes from the same model") | ✓ the readout shows `figures:` / `prices:` values only, never a typed number (house data rule) |

## What changes for video (non-negotiable)
Anatomy figures are interactive web pages: a `requestAnimationFrame` loop, pointer and keys, springs sub-stepped per frame,
an idle tour on a wall clock. **None of that runs in the engine** — a frame must be a pure function of t (compile rejects
`requestAnimationFrame`, `performance.now`, clocks).
- **The narration is the tour.** Every target change lands on a word anchor (`v.at`, the shot's anchors); write the model
  as `state(t)`, not `tick(dt)`.
- **Springs** → `E.spring({stiffness, damping})(t - t0)` or `E.springEase(cfg)` (closed form, same overshoot as the
  sub-stepped spring). Exponential easing toward a target → `1 - Math.exp(-(t - t0) / tau)`.
- **No pointer, no keys, no hover, no IntersectionObserver, no reduced-motion branch, no aria slider.** The drawing never waits
  for input.
- **Painter's order:** keep moving parts on paths that don't change depth order, or precompute the order at each keyframe in
  Node and switch it on the anchor. A part sliding through another is a fail (the audit catches it at rest, you catch it in
  the stills).
- **The card, title, hint and theme switch are not used.** The reel's own palette (`color.json`) and type (design language)
  apply; anatomy's five themes are only a starting point for the four tones.
- **Never publish** a figure to the Anatomy community gallery (`scripts/publish.mjs`): reel work stays in this repo.
- **Budget:** a set piece is 3–8 s of a 30–60 s reel. Build a Figure in one pass (≤ 1 hour), check two stills, then stop.

## Workflow inside a reel
```bash
A=.claude/skills/anatomy
node $A/examples/dial-indicator/build.mjs            # read the smallest example first (≈ 300 lines)
# write studio/reels/<slug>/build-figure.mjs: import { iso, pathOf, cameraOf } from "../../../.claude/skills/anatomy/kit/iso-kit.mjs"
#   → writes assets/<name>.svg (static solids, <g id="part-…"> per moving part) and assets/<name>.json (pivots, travel ranges)
node studio/reels/<slug>/build-figure.mjs
```
shotlist: `"preload": {"vault": "assets/vault.svg", "vaultRig": "assets/vault.json"}` → the reel-local shot inserts
`E.data.vault` in build() and sets `transform` on the part groups in render(t). Check with `python3 engine/render.py <slug> stills …`.

# ig-DfKaOBqjUr4

Source: https://www.instagram.com/p/DfKaOBqjUr4/?img_index=4&dlrf=MTQxZWV1YjExa3h3NQ== · tags: Go on the links in the post and judge and use them to connect claude code with those repos and learn and improve
carousel · 14 slides (14 image, 0 video) · 4:5
Files: `sheet.jpg` (every slide in swipe order; video slides as 3 frames) · `thumb.jpg` · `metrics.json` · slides in `references/inbox/ig-DfKaOBqjUr4/`

## Slides (mechanical — ingest v1)
Light = mean luminance 0–100 · Busy = edge pixels (text/graphic density) · Empty = negative space around the dominant colour.

| # | Type | Size | Aspect | Palette (top 3) | Light | Busy | Empty | Video |
|---|---|---|---|---|---|---|---|---|
| 01 | image | 1080×1440 | 4:5 | `#151617` 31% `#697f82` 22% `#393e42` 19% | 39.1 | 4.3% | 26.5% | — |
| 02 | image | 1080×1440 | 4:5 | `#212121` 32% `#adb3a9` 20% `#1b1b1b` 18% | 26.0 | 5.5% | 61.8% | — |
| 03 | image | 1080×1440 | 4:5 | `#fdfdfd` 43% `#212121` 37% `#131516` 16% | 50.8 | 4.8% | 42.2% | — |
| 04 | image | 1080×1440 | 4:5 | `#1e1e1e` 43% `#0f0e10` 31% `#5c6e84` 13% | 16.7 | 4.1% | 74.0% | — |
| 05 | image | 1080×1440 | 4:5 | `#1c1c1e` 42% `#0d1017` 34% `#06090d` 11% | 11.2 | 5.5% | 73.1% | — |
| 06 | image | 1080×1440 | 4:5 | `#1c1d1e` 42% `#0d1017` 31% `#070a0e` 11% | 11.2 | 6.3% | 73.1% | — |
| 07 | image | 1080×1440 | 4:5 | `#0f1118` 33% `#1c1c1d` 26% `#212222` 21% | 11.3 | 6.2% | 70.8% | — |
| 08 | image | 1080×1440 | 4:5 | `#0a0b0c` 24% `#222121` 24% `#1c1c1c` 24% | 11.1 | 5.3% | 57.9% | — |
| 09 | image | 1080×1440 | 4:5 | `#1c1d1e` 46% `#101218` 24% `#070a0e` 11% | 11.4 | 6.4% | 72.6% | — |
| 10 | image | 1080×1440 | 4:5 | `#1b1b1b` 44% `#0a0b0b` 34% `#111111` 9% | 10.2 | 4.4% | 86.3% | — |
| 11 | image | 1080×1440 | 4:5 | `#1c1c1c` 43% `#0a0a0a` 35% `#383838` 9% | 10.6 | 6.4% | 47.8% | — |
| 12 | image | 1080×1440 | 4:5 | `#f3530c` 42% `#0e0f13` 28% `#c7c5b8` 18% | 41.1 | 8.9% | 41.3% | — |
| 13 | image | 1080×1440 | 4:5 | `#2e2c2a` 34% `#302e2c` 33% `#2f2d2b` 19% | 17.8 | 2.9% | 87.6% | — |
| 14 | image | 1080×1440 | 4:5 | `#828282` 27% `#7e7e7e` 24% `#808080` 22% | 46.3 | 2.6% | 90.2% | — |

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · slide n (and timestamp for a video slide) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. For still slides read: the slide-1 hook, layout grid, type scale and weight, colour, the one data form, how slide n hands off to n+1, the last slide. Then set "studied": true in references/index.json. -->
- **One link per slide, a named skill as the headline** · slides 2–11 · engine: a carousel "link card" slide (title, one-line promise, a framed screenshot, a pill with the short URL) · CAROUSEL.md hierarchy rules
- **Screenshot in a device frame as proof** · slides 2–11 · engine: a framed screenshot plate (real UI, never a mock) with a soft inner shadow · craft rule: real materials over defaults
- **Pill URL as the call to act** · slides 2–11 · engine: a rounded pill with a link glyph at a fixed bottom anchor so the eye never searches · supports one-anchor layouts
- **Comment-keyword CTA slide** · slide 13 · engine: a quiet slide with one boxed keyword (SKILLS) and a handwritten promise · script-lab CTA = one keyword + a gift
- **Quote outro on a pale ground** · slide 14 · engine: a typographic closing slide · value flip at the end (COLOR.md light-ground flip)
Fit: carousel structure for a "tools / resources" post; its real value is the linked skills, learned below.
_pending /study_

## Links (editor: "go on the links in the post and judge and use them … learn and improve")
- ✓ https://github.com/LottieFiles/motion-design-skill → reference/timing-easing-tables.md, patterns/entrance-exit.md, patterns/multi-element.md, director/choreography.md (MIT, not installed): duration-by-distance scale, exit = 65-75 % of entrance, stagger budgets (1/3 moving, <0.5 s), material overshoot table, MD3/bounce curves; added 3 curves + 6 rules.
- ✓ https://emilkowal.ski/skill → github.com/emilkowalski/skill skills/emil-design-eng/SKILL.md + skills/animate/SKILL.md (MIT, not installed): strong custom curves .23,1,.32,1 / .77,0,.175,1 / .32,.72,0,1, never scale(0), blur to mask crossfades, spring bounce 0.1-0.3; UI rules (under 300 ms, never ease-in, frequency gate) do NOT transfer to video; added 3 curves + 5 rules + E.spring request.
- ✓ https://gsap.com/scroll → gsap-scroll page (marketing overview only): ScrollTrigger scrub/pin = progress mapped onto a timeline, i.e. already a function of t in our engine; transfers only as grammar (trailing-lag follow, pinned hold); nothing to install, no curves.
- ✓ https://github.com/MiniMax-AI/skills → skills/shader-dev/SKILL.md + techniques/webgl-pitfalls.md, sdf-2d.md, particle-system.md, volumetric-rendering.md, domain-warping.md (MIT, not installed, no code copied): stateless particles (pos = f(id, t)) and closed-form fields are the only kind our pure-function-of-t engine can render out of order; particles assembling a numeral, domain-warped fbm fields, SDF type, raymarched SDF objects and 32-step volumetric light shafts went into design-languages.json techniques (generative-data 8, object-film 7, kinetic-type 1); frame-feedback trails are banned (history-dependent); GlslField + glyph helper requests filed.
- ✓ https://github.com/MengTo/Skills → agent-skills/web-design/build-threejs-scroll-worlds/SKILL.md + references/scroll-conductor.js + web-design/threejs/SKILL.md (MIT, not installed, no code copied): one persistent world whose camera, light, fog and focus are a per-chapter data ledger lerped by segment(progress), the camera authored as cinematography (Catmull-Rom on beat progress, each beat a new spatial relationship); scroll damping is history-dependent, so a reel uses a closed-form ease of t; ThreeScene request filed (vendored three, mixer.setTime(t), no Clock).
- ✓ https://craftwork.design/skill → craftwork.design/SKILL.md (public, free; no open licence stated, so ideas only; asset downloads are Pro-paywalled, MCP not connected): real fonts that are verified to render, one icon set in one style, real files over hand-drawn SVG, five harmony checks (subject, medium, mood, scale, palette), "visual with meaning" reason line + deletion test, at most one live WebGL piece per frame; added as the craft paragraph in studio/HOOKS.md §0 and the last object-film technique.
- ✓ https://diagramdesign.dev → github.com/cathrynlavery/diagram-design skills/diagram-design/SKILL.md + references/{type-waterfall,type-sankey,animation,layout-budget}.md (MIT, not installed, read-only clone): pick the diagram by the claim. About 12 of the 45 types fit finance explainers (waterfall, sankey ≤ 3 columns, timeline, slopegraph, layer stack/nested, quadrant, loop, funnel, process, bar, line, heatmap), the software ones don't. Accent on 1–2 elements, ≤ 9 nodes, totals anchor and parts float, walks must add up, sign shown by more than hue, builds ≤ 8 steps that end on a complete still. Added to CAROUSEL.md "Diagram vocabulary", plus a proposal in requests.md (Waterfall / FlowSplit with a sum check).
- ✓ https://github.com/zarazhangrui/frontend-slides → SKILL.md, animation-patterns.md, viewport-base.css, README.md (MIT, not installed): a fixed stage scaled as a whole, never reflowed. If content overflows, split the slide rather than shrink it. Motion matches the feeling, one staggered entrance per slide. Its CSS-transition code and its "avoid Inter" advice don't transfer (our engine is a function of t, and the house type rules win). Correction: it imports PPTX → HTML and exports PDF. It does not export PPTX.
- ✓ https://skills.wondel.ai → skills/refactoring-ui page + github.com/wondelai/skills refactoring-ui/SKILL.md + references/data-visualization.md (MIT, not installed): the 8-check score (squint, greyscale, white space, labels below values, on-scale spacing, constrained width, contrast, elevation). Use one or two emphasis levers, only the hero gets all three. Gaps between groups are larger than gaps inside a group. Tint the greys. Its shadow scale conflicts with the diagram rule, so slides take depth from lightness and hairlines and the app takes layered shadows. Added to CAROUSEL.md "Hierarchy & spacing" and rm-inbox/GUIDELINES.md.
- ✓ https://vercel.com/design/guidelines → page text + vercel-labs/web-interface-guidelines LICENSE (MIT; repo API not enabled for this session, raw LICENSE read): phone-app checklist written to /home/user/rm-inbox/GUIDELINES.md (44 px targets, 16 px inputs, never block paste, loading labels kept with an anti-flicker delay, optimistic plus Undo, aria-live, redundant status cues, safe areas, tabular-nums, nbsp for units, reduced motion, transform/opacity only). Tabular figures, concentric radii and hue-tinted borders also went into CAROUSEL.md.

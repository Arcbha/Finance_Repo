# MEDIA — how a slide's picture gets made (editor 2026-11-30)

Editor: "Figure out more ways to do this than more SVG. Opus has great capabilities, not sure why we are getting stuck ourselves
with SVG." Every slide that was hand-written SVG fell back on the cheapest primitives (circles, arcs, bar stacks, radial glows),
so posts kept showing suns, coins, dials, skylines and glow blobs (E-077). **From 2026-12-01 SVG illustration is stopped** (editor:
"Can we stop svg illustration totally. Upscale images and use.", E-086, V-06): no slide draws a figure, prop or scene in SVG or 2D
canvas; pictures are pixels (gate "No SVG illustration", floor). Charts stay charts on `medium: chart` slides; every slide declares `medium`.

| medium (`medium`) | what it is | how |
|---|---|---|
| `photo` | a real photo, cropped hard, duotoned or cut out | `engine/assets.py` (named person, logo, press URL) · `engine/library.py search openverse\|commons\|nasa "<words>"` → `get` · poster recipes `duotone`, `cutout`, `silhouette_spotlight`, `halftone_field` |
| `archive` | a historic photo, engraving, print, map or poster, public domain | `engine/library.py search loc\|artic "<words>"` (Library of Congress, Art Institute of Chicago) |
| `editor-art` | built from the editor's bookmark picture | `engine/schedule.py art taste/choose/use` (60/40, COVER-PLAYBOOK §7e) |
| `engraving` | a photo turned into a banknote / share-certificate line engraving | poster recipe `engrave` {photo, colors [ink, paper], spacing, wave, angle, cross} |
| `riso` | a photo as a two-ink risograph print, misregistered, grainy | poster recipe `riso` {photo, colors [paper, ink1, ink2], cell, offset} |
| `collage` | cut-paper collage of photos and archive prints with torn edges and shadows | poster recipe `collage` {ground, items [{photo, cut subject\|torn\|rect, box, rot, tone}]} |
| `3d` | real objects under real light: glTF models, extruded shapes, paper slabs, glass, metal, depth of field | `engine/runtime/stage3d.js` (`Stage3D.create` → `model` / `extrude` / `slab` → `render`) · models and textures: `engine/library.py search models\|textures "<words>"` (Poly Haven, 522 models, 873 textures) |
| `shader` | a GPU-made ground or texture: marbled ink, paper fibre, relief terrain, flow lines, risograph field, linocut | `engine/runtime/shader.js` (`Shader.paint(canvas, 'marble'\|'paper'\|'terrain'\|'flow'\|'riso'\|'linocut', {colors, seed, scale})`) or your own GLSL |
| `texture` | a real material photographed (paper, metal, fabric, concrete) under or around the type | `engine/library.py search textures "<words>"` |
| `type` | typography is the picture (a giant cropped numeral, a word built from the data) | the house type system (engine/CAROUSEL.md); no extra art |
| `document` | a typeset real-world document (policy page, certificate, boarding pass, receipt) | HTML/CSS in the slide page; an `engrave` or `riso` pass on top makes it print |
| `chart` | the data drawn as a chart | the slide page (SVG or canvas) — a data medium, not an illustration |
| `map` | geography as the picture | `shader` terrain or an archive map (`loc`), the route as a thin furniture line |
| ~~`code-illustration` · `isometric`~~ | hand-written SVG drawing — **stopped 2026-12-01 (E-086)**; posts made before keep them | never |
| `video` | a moving slide cut from a reel | engine/CAROUSEL.md `clip` |

Mixing is where it gets good: a `collage` of an archive print and a cut-out photo on a `shader` paper ground; a `3d` glass slab
holding the hero number over an `engraving` of the company's plant; a `riso` portrait beside a typeset `document`.

Every small picture or clip is upscaled and used (SOP `studio/UPSCALE.md`, editor 2026-12-01). Every picture keeps the house rules: colours only from color.json (recipes take the tokens), the source URL logged
(`assets/library.json` is written by library.py), no burnt-in signature or watermark (AGENTS.md), a real person never shown doing
what they didn't. Rendering: slide pages that use `stage3d.js` or `shader.js` are served over http from the repo root (poster.py,
spacing.py and motif.py already do); stage3d needs the importmap line in `<head>` (see its header).

**More libraries the editor can add** (ask the editor; nothing here needs them): a stock photo account with an API key (Getty,
Shutterstock, Adobe Stock: news-grade photos of Indian markets, executives and places), a premium 3D model / texture pack, a
LottieFiles account (motion icons for video slides), and an image-generation key for textures and backgrounds only (never a real
person's likeness; spends credits — ask first).

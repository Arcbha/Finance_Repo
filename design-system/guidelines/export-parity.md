# Render parity — the MP4 must equal the Studio preview

> Rewritten for the Remotion pipeline. The Claude Design version of this file
> fought a DOM *serializer*; Remotion screenshots real Chrome frame by frame, so
> most of those bugs (E-001, E-002, E-009, E-010, E-011) cannot happen the same way.
> What remains is one new class of bug: anything that isn't a function of the frame.

## Why the preview and the render can still differ

Remotion renders each frame independently, often in parallel tabs, in any order.
Anything that depends on wall-clock time, on the previous frame, or on chance
renders differently from what you saw while scrubbing.

## The rules

1. **Every visual value is a pure function of `useCurrentFrame()`.** Use the
   helpers in `src/ds/motion.ts`. No CSS `animation`, `transition` or `@keyframes`
   anywhere in a reel (E-013).
2. **No `Math.random()`, `Date.now()`, `new Date()`** in a scene. Use
   `random('seed')` from remotion (deterministic).
3. **Media through Remotion components**: `Img`, `OffthreadVideo`, `Audio` —
   they block the frame until loaded. Never raw `<img>` / `<video>`.
4. **Assets are local**: `staticFile('assets/…')` inside the reel folder. No
   hotlinks — a slow CDN becomes a blank frame.
5. **Fonts load through `src/ds/fonts.ts`** (delayRender), never a CDN `<link>`.
6. **Longhand font properties, literal font stacks** — kept as cheap insurance
   (the components already comply).
7. `background-clip: text` is now **allowed** (real Chrome paints it) — used by
   `<HeroNumber inkFill>` for the editorial ink-gradient numerals.

## Verify

`npm run render` then `npm run qa` — every QA image is cut from the rendered
MP4, never from the preview. The audit fails if the render is older than the
latest change to Reel.tsx, timings, captions, prices or the master audio.

# Motion continuity — nothing on screen is ever still

## The rule

**Every frame has something in motion at every moment**, with exactly one
permitted exception: the read-breather at the tail of a frame.

A reel is watched at arm's length, muted half the time, with a thumb hovering
over the scroll. A motionless frame reads as a stall, and a stall reads as
"nothing more is coming here" — which is when the thumb moves. Motion is not
decoration; it is the signal that the frame is still speaking.

This is the rule most often broken by accident, not by choice — see the
invalidation rule in `guidelines/pipeline-order.md`. Frames go still because a
script edit changed a beat's length and the animation was never re-derived.

## What counts as motion

Ranked from strongest to quietest. A frame usually runs **one primary plus one
ambient** at a time.

**Primary** — carries the beat, resolves within it:
- A number counting up, down, or ticking to its final value
- A rule, axis or underline drawing across
- A chart series growing, or a marker landing on a date
- Text entering: fade + small scale-up (0.985 → 1) + resolving blur
- A card settling: 2px lift, shadow softening
- A crop pushing slowly across a duotone image (Ken Burns, ≤3% over the frame)

**Ambient** — never resolves, runs under everything, always present:
- The background structure drifting (see below)
- Grain re-seeding
- A breathing ring or a slow pulse on the accent element
- Crosshair ticks brightening in sequence at grid intersections

**Never** the entry direction that was ruled out: elements do not travel
upward into place. Fade with a small scale-up and a resolving blur instead.

## The read-breather — max 1.5s

Numbers need a beat of stillness to be read. So:

> After the **last** text or value animation resolves in a frame, hold for
> **up to 1.5 seconds** before cutting to the next frame.

- **1.5s maximum**, not a target. A short label needs ~0.6s; a six-figure
  rupee value with a delta needs the full 1.5s.
- During the breather the **primary** motion is finished — that is the point.
  **Ambient motion continues.** The background still drifts, grain still
  re-seeds. The frame is readable, not dead.
- The breather sits at the **tail** of the frame, after everything has landed.
  Never in the middle, and never split into two pauses.
- If a frame's VO runs longer than its motion plus 1.5s, you have a design
  gap: add a second primary beat to the frame or split it into two frames.
  Do not stretch the breather to fill the audio.

## Ambient background motion

The canvas structure is always drifting, at a speed you notice only if you
look for it:

- Grid and column patterns: vertical or diagonal drift, **20–40s** per full
  cycle. Offset must be a whole multiple of every layer's cell size at the
  loop seam, or the pattern snaps.
- Dot lattices: the same, slower — 40–60s.
- Rings and arcs: slow rotation or a breathing scale, 12–20s.
- Hatch: drift along the 45° axis only.

Grain re-seeds continuously and independently of the drift.

## Audit

Scrub the reel frame by frame. For each, name the primary motion and the
ambient motion out loud. If you cannot name both, the frame is not finished.
Then check that no breather exceeds 1.5s and none sits mid-frame.

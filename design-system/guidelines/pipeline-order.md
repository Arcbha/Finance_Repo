# Pipeline order — script first, animation last

## The order is fixed

```
1. SCRIPT      →  2. VO  →  3. STORYBOARD  →  4. ANIMATION
   (locked)        (timed)    (framed)          (moved)
```

Each stage consumes the *finished* output of the one before it. Nothing
downstream may start while an upstream stage is still open.

| Stage | Produces | Locked before next stage starts |
| --- | --- | --- |
| 1. Script | `script.md` — final words, `<break>` tags, beat boundaries | Wording, figures, beat count |
| 2. VO | `audio/clips/vo-*.mp3` + measured durations per beat | Real timings — the animation's clock |
| 3. Storyboard | `storyboard.md` — one row per frame: what's on screen, in/out, what moves | Frame inventory |
| 4. Animation | the scene `.jsx` | — |

**Why this order and not another.** Animation timing is derived from VO
duration, so animating before the voice exists means guessing, and every guess
gets thrown away. Storyboarding before VO means framing beats whose length you
don't know. The storyboard sits between them because it is the cheap place to
discover a frame has nothing to do — moving a row in a table costs nothing,
re-timing a built scene costs a session.

## The failure this prevents

Real observed failure: the script got revised late, the scene text was updated
to match — and the animation was not re-derived. Result: frames sitting
motionless while the voice talks over them, and the constant-motion rule
silently broken in a dozen places.

**Hard rule: a script change invalidates everything downstream of it.** If you
touch one word of `script.md` after VO exists, you must, in the same turn:

1. Re-generate the affected VO line(s) and re-measure duration.
2. Re-open `storyboard.md` and fix that frame's row — in/out times and the
   motion column.
3. Re-derive the animation for that frame. Not "check whether it still works" —
   re-derive it from the new duration.
4. Re-run the motion audit below on the affected frames.

The same applies one stage down: a VO re-take with a different length
invalidates that frame's storyboard row and animation.

Never carry a stale timing forward because the difference "looks small". A
300ms drift is exactly how a frame ends up with 1.8s of dead air at its tail.

## Storyboard format

One row per frame. The **Motion** column is not optional and may never read
"static", "hold" or "—".

```markdown
| # | Beat | On screen | In | Dur | Motion (continuous) | Breather |
|---|------|-----------|-----|-----|---------------------|----------|
| 3 | price | MSCI card + red rule | 6.4s | 3.2s | rule draws L→R 0→2.1s, then card lifts 2px & shadow softens | 1.2s tail |
```

If you cannot fill the Motion column for a frame, that frame is not designed
yet. Fill it before you write any JSX.

## Motion audit — run before delivering

Walk every frame and answer:

- Is something changing on screen at **every** moment of this frame, other than
  the permitted read-breather?
- Is the frame's duration equal to the measured VO duration for that beat?
- Does the motion resolve *before* the breather, not during it?
- Does the last element to animate in get its breather before the cut?

Any "no" is a defect, not a preference. See `guidelines/motion-continuity.md`.

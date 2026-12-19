# Camera & subtitle grammar (v2) — where, when, how hard

Editor, 2026-10-22 (crude-oil-sensex-nifty): "Camera zoom in / out … each image keeps getting in and out and gives a
robotic output … develop a pattern / structure of where / when / with what intensity." And: "subtitle occurrence basis
words are spoken … gives a nausea." Turn it on with `"camera": "v2"` in shotlist.json (the audit requires it).

## Why v1 looked robotic
Every layer breathed on its own: phrase steps alternated tight/wide on every cue (in-out-in-out), each push/punch eased
back out ~0.6 s later, B-roll photos snapped from 118% to 100% and then crept back in, and words popped one per
spoken word. Many small reversals with the same ease and the same length = a machine, not an operator.

## The five laws
1. **One direction per shot.** Inside a shot the camera only creeps in (or, for a reveal, only pulls out). It never
   comes back. The reset happens under the next shot change, where the cross-blur hides it.
2. **Every move has a motive.** Drift = alive (always on, felt not seen). Push = tension builds across a line. Punch =
   THE word of a beat. Pull = a reveal (show the whole after the detail). Whip = a transition, only on a shot change.
3. **Ease by job.** Long drifts and pushes: sine in-out over the whole hold (no visible start or stop — a dolly).
   Arrivals (punch, step): decelerate in (ease-out cubic/expo), then HOLD. Departures happen under cuts only.
   Never a spring or overshoot on the camera (that is for UI objects). Never the same short in-out twice in a row.
4. **Intensity tiers** (scale change):
   | tier | move | size | time | how often |
   |---|---|---|---|---|
   | ambient | shot drift / photo Ken Burns | 1–3 % (photos 8–9 %) | whole shot | always |
   | build | push | 3–6 % | 1.2–3 s, then holds | ≤ 1 per shot |
   | phrase | ratchet step | +1.5 % per phrase (0 → 1.5 → 3 → 4.5) | 0.7 s creep | each new phrase in a shot |
   | accent | punch | 6–12 % | 0.22 s in, held to the cut | ≤ 2 per reel |
   | reveal | pull | 10–18 % | arrives tight under the cut, opens over 1–1.5 s | ≤ 1 per reel |
   | transition | whip | ≤ 0.3 | across a shot change only | ≤ 2 per reel |
   Accents (punch / pull / whip) ≤ 4 per reel and ≥ 5 s apart. Counters land BEFORE an accent, never under one (T7).
5. **Photos: one Ken Burns each.** A photo enters by focus pull (blur → sharp, fade), then moves one way for its whole
   hold — photos alternate push-in (100 → 108 %) and pull-out (109 → 100 %) across the reel, with a 20 px drift.
   No scale snap on entry. Reel-local shots follow the same law: a shot's `keys` zoom is monotonic.

## Where
- Hook (0–3 s): a push on the hero figure — the only move that may start at frame 0.
- A figure landing: no camera move during its count; a punch may land just after it settles.
- Photos: Ken Burns only — never stack a stage move on a photo hold.
- The signature: one push across its first appearance; a pull (reveal) on its return.
- End card: still (drift only).

## Subtitle cadence
- Words land in **sense groups**, not one by one: a group breaks at punctuation or after 3 words; a lone word joins the
  group before it; groups < 0.5 s apart merge. Target ≤ 1.6 reveals per second of voice (audit: "Subtitle cadence").
- The emphasised word is the cue's **one beat**: it lands alone, on its own spoken time, with whatever follows it in
  its phrase. One beat per cue, never two.
- A short line (≤ 4 words) appears whole. A cue changes with one calm move (the style's own), never a flicker.
- The signature subtitle style (T10) shapes HOW a group lands; this cadence decides WHEN.

Engine: `compile.py` (`camera: v2` → ratchet steps, holds until the cut, pull-as-reveal, whip on cuts, `chunk_reveal`),
`runtime/play.js` (zoomOf / stepZoom), `runtime/broll.js` (Ken Burns), audit `Camera grammar` + `Subtitle cadence`.

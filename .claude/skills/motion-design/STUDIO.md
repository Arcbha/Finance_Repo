# motion-design in the Rupee Mechanics studio

Vendored from github.com/LottieFiles/motion-design-skill (MIT, LICENSE kept) on 2026-11-15, from the editor's
"20 GitHub repos" post.

**Why we have it:** the craft floor (T32 eased motion, PLAYBOOK) and the transitioner's gate both need a shared vocabulary for
*why* a move feels right. This skill is that vocabulary: Disney's 12 principles, choreography (stagger, the 1/3 rule),
emotion → easing, one motion personality per piece.

## Order of authority
1. `golden/MOTION-SYSTEM.md` and the golden reel · 2. `studio/TRANSITIONS.md` + `studio/easing-library.json` (curves measured
from the editor's references) · 3. `studio/PACING.md` · 4. this skill. When this skill's numbers disagree with ours, ours win —
it was written for UI, we make 9:16 reels read on a phone.

## What we use
| skill file | who reads it | for |
|---|---|---|
| `director/disney-principles.md` | hook-, explainer-, setpiece-director · transitioner | anticipation before a hit, follow-through after a landing, overlapping action, arcs (nothing travels in a straight line it wouldn't take), squash/stretch only on objects, never on type |
| `director/choreography.md`, `patterns/multi-element.md` | directors · transitioner | stagger order and spacing; the 1/3 rule (no more than a third of the frame moving at once, except the hook's one impact) |
| `director/emotion-mapping.md`, `director/motion-personality.md` | colorist · directors | one personality per reel, chosen with the design language: launch/keynote = Premium, shadow-theatre/paper = Playful, data/explainer = Corporate, the hook's impact = Energetic |
| `reference/timing-easing-tables.md` | transitioner | decelerate in, accelerate out, ease-in-out for moves on screen; the bezier values go in as `E.bez(...)` |
| `reference/quality-checklist.md`, `reference/troubleshooting.md` | critic · transitioner | names for what's wrong ("no anticipation", "everything lands at once", "linear drift") |
| `patterns/ambient-continuous.md` | directors | ambient layers (house rule: something always moves) |

## What we don't use
- UI durations under 200 ms (tooltip, button press) — too fast for a phone read. Reel moves follow the measured references
  (golden median 0.43 s, Sol 0.82 s).
- `prefers-reduced-motion`, hover/press states, scroll triggers, CSS/Framer implementations. In the engine every move is a
  pure function of t: `E.bez`, `E.spring` / `E.springEase` (engine/runtime/libs.js), or a paused GSAP timeline (`E.gsapTL`).

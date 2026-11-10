# Pacing 1 — Section 1 (0–11.05 s, estimated timing, structure only)

Verdict: FIX (3 fixes)

| metric | value | reference range |
|---|---|---|
| hits / 10 s | 17.2 | 19–25 (ok, hook is denser) |
| gap median / cv | 0.57 / 0.33 | 0.37–0.47 / 0.35–0.43 |
| metronome share | 0.50 | 0.14–0.29 ✗ |
| longest gap | 1.0 s @10.07 | ≤1.07 ok |
| hook energy / contrast | 1.74 / 3.64 | ok |
| still share | 0.0 | ok |

Strips (0–3 s, 8.5–11.1 s):
- Hook: name and CHINI hit already moving, sugar rain, heap builds. Gaps 0.35 / 0.66 / 0.69 / 1.03 / 0.52 / 0.33 / 0.39 / 0.19: a real build-and-release, the hook is the densest stretch. Good. The 1.03 s gap before the number is the intended pre-number beat.
- LevelRise 6.1–7.8: three near-equal entries (0.84 / 0.78 / 0.90 s) = a metronome, this is where the 0.50 share comes from.
- 9.9–11.05: factory + NOT RUNNING YET sit unchanged for about 1.2 s. Under 1.5 s, so it is a legal read-breather, but only the ticker and grain move; it feels flat after the quick 0.2–0.6 s run before it.

Fixes:
- shot 1 (LevelRise) · anchors.percent → word:percent-0.2 · because PACING: vary a run of equal gaps (0.84 / 0.78 / 0.90 becomes 0.84 / 0.58 / 1.1)
- shot 1 (LevelRise) · anchors.bench → word:year+0.45 · because stagger the benchmark landing so the gap after "year" is not 0.21 s tucked against it (gaps 0.9 / 0.65 / 0.2 becomes 0.9 / 0.65 / ~0.4)
- shot 1 (LevelRise) · moves[k].at → ~9.8 (add a slow 2–3% push on the factory/plant layer to 11.05) · because every frame in motion except a ≤1.5 s breather; the tail should keep drifting into the next beat at 11.17

Word sync is not judged here (estimated timing); re-check after the voice.

# v3 vs reference vs v2 — 2026-11-23 (all seven aesthetic upgrades in)

Measured with engine/pacing_check.py --video, engine/transition_check.py --video and tools/look_metrics.py.

## Motion, pacing, transitions
| metric | reference | v2 | v3 | house gate |
|---|---|---|---|---|
| hits per 10 s | 20.1 | 17.3 | 17.3 | — |
| hook energy | 1.45 | 2.37 | 2.13 | ≥ 0.51 ✓ |
| energy contrast (p80/p20) | 26.0 | 4.15 | 4.00 | 2–15 ✓ (ref is above the house ceiling) |
| still seconds | 29 % | 7 % | 7 % | ≤ 20 % ✓ |
| calm reads | 1 | 2 | 2 (3.8 s, 14.3 s) | ✓ |
| metronome share | 21 % | 26 % | 15 % | ≤ 26 % ✓ (less mechanical) |
| median move | 0.54 s | 0.30 s | 0.30 s | — (still shorter than ref) |
| hard cuts outside kinetic beats | 8 | 1 | 1 (the 1.59 datamosh now reads as a cut) | — |
| linear moves | 0 | 1 | 1 (4.42 datamosh, 3 frames, by design) | — |
| energy arc | front-loaded → still end | front-loaded | front-loaded: 6.3 at frame 0, peaks 11.6 / 19.2 at the turn and the drop, 0.5 at the end | ✓ |

Structure and timing are unchanged from v2 on purpose (the editor asked for aesthetics), so the rhythm numbers hold.

## Look (new this round)
| metric | v2 | v3 | change |
|---|---|---|---|
| footage sharpness (Laplacian variance, footage shots) | 138.4 | 177.5 | +28 % (Real-ESRGAN ×4 on the 9:16 crops) |
| shot-to-shot colour-cast spread (Lab a*b*, 10 shots) | 6.26 | 5.91 | −6 % — the grade unifies, gently |
| shadow-cast spread | 5.54 | 5.27 | −5 % |
| mean shadow cast | a* +1.19 (magenta-warm) | a* −1.74 (mint) | shadows now carry the film's mint |
| loudness | music only | −14.2 LUFS, 25 cues | sound design added |

## Seven upgrades — status
1 grade + halation ✓ · 2 footage clarity ✓ (4K originals are login-only; ×4 super-resolution instead) · 3 three.js charts ✓ ·
4 depth type (magazine cover, parallax) + grid (TOP 300 / BOTTOM 1480) ✓ · 5 motion blur (8 sub-frames, 180° shutter, 7 windows) ✓ ·
6 hero chip end card ✓ · 7 sound design ✓

## Still open
- Grade unification is modest: the keynote arena stays blue (shot-cast spread −6 % only). A stronger pass would pull that shot's blues
  toward the palette (a per-shot pre-grade before the global one).
- Moves are shorter than the reference's (0.30 vs 0.54 s median).
- Listen test (the SFX mix) needs the editor's ears.

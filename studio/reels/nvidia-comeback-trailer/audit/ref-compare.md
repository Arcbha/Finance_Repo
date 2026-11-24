# nvidia-comeback-trailer vs the launch-trailer blueprint and its references — 2026-11-24

## Structure (studio/categories/launch-trailer-vibe blueprint; scenes authored and labelled in audit/labels.json)
| | blueprint, 15 s | category mean (R2–R4) | this cut |
|---|---|---|---|
| scenes | 16–17 | 33 per 30 s | **19 (38 per 30 s)** — News-trailer flavour (R2: 39.5) |
| B-roll | ~8 | 52 % of scenes | **9 (47 %)** |
| A-roll | ~4 | 22 % | **6 (32 %)** — Nvidia's own: keynote, the signed board, Huang ×2, GTC, Grace Hopper |
| kinetic cards | ~2 | 14 % | **2** — "Monday morning." on black · full-frame 31 % |
| other | ~2 | 12 % | **2** — the 3D chart · the end card |
| words on screen | ≥ 13 of 16 | 82 % | **19 of 19** |
| arc | B-roll open → words in the middle → reveal | | number-first cold open → B&W past → black card + silence → drop (chart, him back) → honest kicker → last hit |

## Pacing and transitions (engine/pacing_check.py · transition_check.py, --video)
| | v4 | this cut | house gate |
|---|---|---|---|
| hits per 10 s | 19.3 | 17.3 | — |
| hook energy | 1.91 | 1.63 | ≥ 0.51 ✓ |
| energy contrast | 4.67 | 4.97 | 2–15 ✓ |
| still seconds | 7 % | 7 % | ≤ 20 % ✓ |
| metronome share | 13 % | 15 % (was 31 % with every cut on the beat → two cuts moved to the off-beat) | ≤ 26 % ✓ |
| longest gap | 1.27 s | 1.17 s | ≤ 1.5 s ✓ |
| linear moves | 0 | 0 | ✓ |
| median move | 0.30 s | 0.27 s | references 0.23–0.37 s ✓ |

## Look
| | v4 | this cut |
|---|---|---|
| mean brightness (HSV V, 30 samples) | 41.4 | **73.6** (+78 % — "bright, not dull, pale") |
| footage sharpness (Laplacian variance, footage shots) | 181 | **282** |
| shadow cast spread (Lab) | 5.09 | 2.33 — shadows now neutral-teal, not one muddy tint |

## Music (librosa)
| | trailers R1 · R4 | v4 | this cut |
|---|---|---|---|
| loudness swing (p90–p10) | 15.4 · 18.7 dB | 8.6 dB | **16.8 dB** |
| hits / s | 3.1–5.0 | 2.7 | 2.9 |
| sub < 80 Hz | 8–48 % | 44 % | 45 % |
| arc | quiet → hits → silence → last hit | ✓ | sting · ticking cold open · piano + sub "downer" past · heartbeat · 0.25 s silence · drop · drive · dip · black · last hit |
Loudness −14.0 LUFS (linear gain + true-peak limiter).

## Open
- Voice-over: two of the three references narrate; this cut is captions-only (ElevenLabs is paid — ask first).
- Listen test needs the editor.

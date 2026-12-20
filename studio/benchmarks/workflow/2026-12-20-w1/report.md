# Offline workflow bench · W1 (2026-12-20)

No model call, no purchase: the engine's audit on saved assets, as shipped and with the builder fields refilled by engine/slide_fields.py.

| post | gates | fail as shipped | fail engine-filled | filler faults | fixed by the filler | s |
|---|---|---|---|---|---|---|
| evening-2026-12-19 | 73 | 8 | 8 | — | — | 82 |
| postmarket-2026-12-18 | 80 | 8 | 8 | — | — | 95 |
| premarket-2026-12-17 | 78 | 4 | 4 | — | — | 94 |
| postmarket-2026-12-16 | 76 | 7 | 7 | — | — | 89 |
| midday-2026-12-17 | 80 | 1 | 1 | — | — | 91 |
| evening-2026-12-17 | 82 | 0 | 0 | — | — | 91 |

Verdict: PASS — 0 gate(s) fail only because of the filler.

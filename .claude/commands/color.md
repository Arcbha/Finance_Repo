---
description: Colour — run the colorist on any reel, carousel or page folder (choose · approve · check). Iron gate: nobody else picks colours.
argument-hint: <slug|dir> [choose|approve|check] [brief]
---
Run the **colorist** agent on `$1` with mode `$2` (default `choose`, or `approve` when `color.json` exists and `python3 engine/color_gate.py $1` lists unapproved colours) and the editor's brief `$3` verbatim. If the editor gave a palette (hexes or a named palette), pass it as `editor palette: …`. Then run `python3 engine/color_gate.py $1` and report its line. Never pick or change a colour yourself (AGENTS.md → Colour, E-043).

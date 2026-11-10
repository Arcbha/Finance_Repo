# Transitions 2 (section 1, 0-11.05 s, estimated timing, loop 2 of 2)
Verdict: PASS (0 fixes)
Gates: linear 8% (1 of 14, <=15), cuts outside kinetic 1 (<=3 allowed), duration CV 0.45 (>=0.25), classes ease-in / ease-in-out / ease-out / linear (>=2). Hand-offs 0 (one continuous shot world).
Flagged rows, judged by eye:
- 6.33 s "linear" (0.60 s): the tank level rising under the +52.2% hero. Frames at 30 fps show a steady physical fill with a wave on the surface, no pop and no stop-start. A liquid filling at constant rate reads as physics, not a robotic slide, and it is a single move at 8% share. Not a real problem.
- 8.47 s "cut" (0.07 s): the caption swap "in a year." to "But that plant" (2-frame ghost crossfade visible), not a scene cut. The pink-to-slate drain it triggers is eased: it starts slow at ~8.5 s, accelerates, and settles flat by ~8.9 s, overlapping the new caption. One short swap, inside the <=3 allowance. Not a real problem.
Optional polish (not blocking): on the 6.33 s fill, an ease-out E.bez(0.22,1,0.36,1) over 0.6 s would land the level softer under the hero.
Rows after 11.05 s are placeholders, not judged.

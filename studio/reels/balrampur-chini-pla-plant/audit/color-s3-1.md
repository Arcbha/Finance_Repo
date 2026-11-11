# Colour check S1-S3 · loop 1 · FIX (1 gate, 2 fixes)

Render: renders/balrampur-chini-pla-plant-0-24.96s.mp4

Measured: black point L* 0.0 PASS · contrast 90.6 PASS · accent share 1.4% (neon 0.3%) PASS · novelty PASS · not-a-reference PASS · turn PASS (thread hue 0.619) · set piece PASS (S2->S3 0.264) · **Mids not muddy FAIL 8.7 < 10.3** (S1-S2 was 6.3, so S3 raised it but not enough).

Seen (hook 1.5 s, S2 8 s, S3 12/15/18/22 s):
- Three worlds, one family holds: molasses-brown dark -> glacier-blue light -> cold-steel night. Each ground is a distinct family; the S3 room is a new level of dark, and its steel/ink is the explainer's own ink and slate, so it reads as a sibling of S2.
- Thread: #FF3D8B stays the plastic only (cold bead, PLA, coil glow, strands, pink silo layer, Rs 2,000 Cr fill). One neon accent, not a rainbow. Cream sugar in the silo is the hook's sugar, which closes the loop.
- Why mids fail: S3 is near-black with grey-blue steel hairlines and a large cream silo. That is almost all low-chroma, and S3 holds ~14 of the 25 s. The result is neutral grey mids, not muddy brown, but it is still below the gate.
- Observation: at 18-22 s the steel is still cold slate; the "lights sweep to #DDE9F0" is not visible yet in those frames. Not a colour fault if it lands later on "At full capacity"; confirm in the final timing.

Logo plate top-left in S3: ACCEPTABLE. House rule (AGENTS.md) is LogoPlate in full colour, small, and color.json brand note already says the brand colour lives only in the plate. It is ~1% of the frame, sits off the accent, and the yellow/brown mark is the only warm note in a cold room, which makes it read as a label, not a second accent. Keep it small and do not let it glow or take the setpiece fill.

Fixes:
- color.json · grade_vf eq saturation 1.12 -> 1.24 (full chain: `eq=contrast=1.06:saturation=1.24:gamma=0.99,colorbalance=rs=0.03:gs=-0.01:bs=-0.015:rm=-0.02:bm=0.07:rh=0.015:bh=0.015,vignette=PI/4,noise=alls=5:allf=t`) · because mids need ~+20% chroma; pink and sugar-cream take it fine at 1.24 and bm 0.05 -> 0.07 pushes the steel mids toward a slightly bluer slate, raising chroma without a second hue.
- color.json · setpiece.steel_cold #6F8FA8 -> #5F8FB5 (the steel lines/hairlines in S3 only, director to use it for the cold plant pipes) · because the more saturated slate lifts the dominant S3 mid-tones off neutral grey while staying the same counter hue family; the lit state #DDE9F0 is unchanged. Do not change `counter` or `explainer.*` (S2 is fine).
- Optional if still < 10.3 after re-render: declare S3 a deliberate cold-monochrome night in COLOR.md rather than push saturation further; do not exceed saturation 1.30 (pink hot-spots clip).

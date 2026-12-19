# colour v2 loop 1 — balrampur-chini-pla-plant (section 1) — FIX

Measured: black point, contrast 94.9, accent families, share 0.8%, novelty, reference ΔE all pass. Only "Mids not muddy" fails: mid chroma 3.3 vs ≥10.3.
Palette: #d6dadb 21% #a1a5a6 21% #676869 18% — the explainer is pure neutral grey (bed, grid, vignette falloff).
Seen (2 s / 6 s / 9 s): hook molasses, then lab-white bed with pink filament line and nozzle glow. The turn reads: two grounds (brown-black to white), one visible pink thread (turn.txt PASS, thread hue 0.586). Pink is the only chroma; the rest of the frame is grey, so the bed looks like default UI rather than a graded lab.

Decision: not argued as deliberate monochrome. COLOR.md/color.md record no monochrome intent, and a grey world is a lapse in a graded channel. Give the bed a cool tint so greys carry colour and the pink/slate pair sits in a tinted world.

Fixes (≤3):
- color.json · explainer.ground → ["#DDE9F0", "#C9DBE6"] (cool glacier-blue bed, L*~91 / ~86, chroma ~6-8) · because vignette falloff and mids then carry blue chroma instead of grey; ground_name "cool glacier print bed"
- color.json · explainer.grid → "#A7BFCF" and explainer.hairline → "#8CA7BA", explainer.ink_secondary → "#3A4D5E" · because grid/hairlines/secondary text are the mid-tone pixels the gate samples; tint them toward the slate counter (#6F8FA8) so the mids are deliberately cool (type #141A22 stays ≥ 12:1; slate text #3F5A70 on #DDE9F0 ≈ 5.6:1, keep ≥ 4.5)
- color.json · grade_vf → "eq=contrast=1.06:saturation=1.12:gamma=0.99,colorbalance=rs=0.03:gs=-0.01:bs=-0.015:rm=-0.02:bm=0.05:rh=0.015:bh=0.015,vignette=PI/4,noise=alls=5:allf=t" · because the mid-tone cool push (rm -0.02, bm +0.05) tints the vignetted mids across the explainer while hook shadows keep their warm tint (rs/bs unchanged); sat 1.12 lifts chroma. Pink #FF3D8B stays the thread: unchanged hue, same job (filament/glow). Re-run color_check and turn_check after rebuild; if chroma still <10.3 raise bm to 0.07.

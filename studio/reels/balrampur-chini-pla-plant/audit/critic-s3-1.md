# critic S1–S3 loop 1 · FIX · 4 blockers · 5 fixes
Gates (setpiece.txt, turn.txt) PASS. Judged from frames of the 0–24.96 s render at 10.6, 11.0, 11.4, 12.5, 14, 16, 18, 19.5, 20.4, 20.9, 22, 23.5, 24.3, 24.8.

S3 hardest:
- Industry-specific: yes. Sugar tank, lactide, reactor, pelletiser and silo are only possible in an integrated mill + PLA line, and the data is the silo level (pink on cream, thirds). Good idea.
- SpaceX level: not yet. It reads as a schematic with a bar chart inside a tank. The machine is a small cluster in the left third, and the silo is a flat beige rectangle. From 12.5 to 19.5 s the frames barely differ: the silo's top ~35 % is empty black and nothing big moves. The pink reactor glow and PLA chain are the only life, at about 1/6 of the frame. SpaceX had a hero object with a live readout and camera. This has no camera move, no light event and no scale change inside the 14 s.
- Data drives the object: yes (pink height / cream height, thirds ticks, "a third" lifting). Strongest moment, 20.4–24 s.
- S2→S3 jump: the light-to-dark flip is a real interrupt. But at 11.0–11.4 s the frame is near-black with one pink line, about 0.4 s of nothing to read. Meanwhile the PLA word and the plant arrive at 12.5 s. Acceptable as a beat, but the pink line should already be carrying the tipped print bed.
- Phone legibility: the logo plate (top-left) is ~60 px wide on a 360 px frame, and "Chini Mills Limited" is unreadable. The silo labels (₹2,000 Cr / ₹6,300 Cr) are large and fine. The caption at 19.5 s breaks to two lines, "the company expects about ₹2,000", with "about" greyed, and the same number is already about to land on the silo at 20.64 s (V10, one number one place). Same duplication at ~23 s possible for ₹6,300.
- Bottom ~40 % of the frame is empty black with only the caption. The set piece uses ~55 % of the frame height.
- Every frame moving: yes by ambient (bubbles, rain, rotor); main frame is static for long stretches.
- Rule check: ≤ 6 words on screen OK; no source named (logo plate is the company, OK).

| check | result |
|---|---|
| same material/calm/one subject | calm yes; one subject = silo yes |
| SpaceX-level spectacle | fail |
| caption repeats hero figure | fail |
| logo legibility | fail |
| dead frame at S2→S3 | minor/fail |

## Fixes
1. SHOT: PlantSection · scale the whole section up ~1.25x and anchor the silo to fill the frame's centre-right with a slow single push (≤ 4 % over 12.5–20 s) plus a camera drop that follows the pellets to the silo top at the 19.5 s line. Fill the lower dead band (y>1300) with the floor slab and a foreground conveyor, because T27/SpaceX-level and hero scale.
2. SHOT: PlantSection · empty silo headspace 12.5–19.5 s: add a cutaway of the silo wall (a fill gauge, a rising dashed full-capacity line and a pellet stream with visible impact bursts) so that the top 35 % moves, and add one big event at the 16–18 s mark (e.g. a lit reactor pulse that travels the pipes into the silo) instead of a static hold.
3. captions · cue "the company expects about ₹2,000" (≈19.4–20.6 s) → remove the figure from the caption by aliasing it ("about two thousand crore") or suppress ₹ figures in the subtitle until the silo has landed; keep the cue to 2–5 words on one line, because V10/T23. Same for ₹6,300 at 24.22 s.
4. SHOT: PlantSection · logo plate → double its size (≥ 150 px wide at 1080) and drop the legal-name sub-line, or show just the mark + "Balrampur", because phone legibility.
5. SHOT: PlantSection · entry 11.0–11.4 s: carry the print-bed nozzle line as a bright pink line that already shows the first steel outline of the section (no all-black frame); the section should start building at 11.17 s, not 11.5 s.

Verdict: FIX. S1 not re-judged (template). Rows after 24.96 s are placeholders and were ignored.

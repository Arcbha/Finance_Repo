# Sameness review · midday-2026-12-19

**Reader note:** this stage ran blind with no image viewer — the elements below were read from the rendered
slides' text (tesseract of out/0[1..8].png), the measured echo (`sameness.py echo`) and the recorded picture
plan in carousel.json (read only after the blind pass, as the playbook allows). Pictures were not eyeballed.

## Elements of this post (as recorded, engine-mapped)
- s1 cover: stock exchange index board on a wall, one row lighting up (E915) · duotone photo of a bald man in glasses beside a quote (E923) · centred poster headline over a portrait over a swipe pill (E927) · red vertical speed streaks down the frame (E005)
- s2: aluminium ingot stack as falling bar columns beside a giant numeral (E917) · rows of data beside the numeral
- s3: chairman character, red face, at a factory gate pallet (E922) · split-vertical copy column
- s4: ruling pen hand adding a red tick to a wall ledger of ruled lines (E918) · statement headline
- s5: level balance scale, two identical ingots, steel-blue weight (E919) · card grid
- s6: framed picture card at the top of the slide above the copy (E629, same as evening-2026-12-11 "framed painted illustration card at the top of slides 2, 3, 6") · ingot-ladder card with a red marker (E920) · frame-in-frame
- s7: board room table, empty chair, desk calendar stand (E921) · split-horizontal
- s8: aluminium ingot on bare ground (E916) · centred poster sign-off

## Resting hits
None — `sameness.py resting` returned no element seen in ≥ 2 of the last 5 posts (premarket-12-09, postmarket-12-10,
midday-12-11, evening-12-11, evening-12-16) and no editor flags are active.

## Measurement
- Composition echo ✓ closest evening-2026-12-11 top-3 0.747, best pair s6 ≈ its s6 0.767 (under 0.86; the top-3 is 0.003 under the 0.75 line — the engine flagged this as "names nothing they share", now resolved via E629).
- Fresh build ✓ no slide pages.
- The single shared element with evening-2026-12-11 is E629 (framed illustration card at the top of the slide, used on s6 here and on that post's s2/s3/s6). It is NOT resting (evening-2026-12-11 is one post) but it is the reason the echo is close.

## Fixes (at most 3, one per slide)
1. s6: drop the top framed illustration card (E629) — it is the exact device evening-2026-12-11 used on three slides and what holds the echo at 0.747. Let the ingot ladder fill the frame edge-to-edge (or move it to a side band) so slide 6 no longer echoes that post's card-on-top composition. This also drops the echo under the 0.75 line.
2. s3: the red-faced chairman re-appears as a character (fine on its own) — the cover already carries a real Anil Agarwal photo; keep s3's figure out of a portrait frame so the E629/E018 family is not touched again this week.
3. s1: speed streaks (E005) appear once here, not resting — no change required; just do not carry streaks onto any other slide in this post.

Verdict: PASS

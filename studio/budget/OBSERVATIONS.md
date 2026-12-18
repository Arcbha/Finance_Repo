# DeepSeek budget programme — observations and follow-ups

Editor 2026-12-18: "Continue development and take a note of observations for future action and initiate those later on yourself."
Phases: 0 budget ✓ live · 1 engine repairs ✓ live · 2 structured slides (built, switch off) · 3 fact pack (built, switch off) ·
4 covers (wait) · 5 rollout (wait for live evidence). A phase goes live only after its measured report to the editor.

## Open — check on live posts (owner: Claude Code; a scheduled check-in runs it)

| # | Observation (date) | Action | Trigger |
|---|---|---|---|
| O1 | Per-run DeepSeek bills swing 0.15–1.24× the token estimate even in daytime: the balance updates with a lag, so cost slides between neighbouring runs. Only a day's total is reliable (`post_budget.py reconcile`: day ratios 0.43–0.94). Off-peak (16:30–00:30 UTC) bills ≈ half. (2026-12-18) | Budget enforces at factor ≥ 1.0 (never under-counts). Re-check after 3 live posts: if live posts stop well before $0.20 billed, add an off-peak rate for runs inside the window. | 3 live posts |
| O2 | The ceiling is therefore stricter than the bill (≈ $0.10–0.15 billed at the stop). | Compare budget stops with the day's bill; loosen only with evidence. | 3 live posts |
| O3 | Phases 0–1 not yet proven on a paid live post (the 585 → 1 call comparison used a stand-in DeepSeek on a copy). | Report per post: DeepSeek billed, images, combined, repair calls, fix-stage calls, essential checks, Claude/GPT share. | next 3 posts |
| O4 | A worker fix stage (≤ 40 calls) still exists for `agent` gates (art, cover, reviews). | Count how often it runs and what it fixes; candidates for engine rules. | 3 live posts |
| O5 | The direction check in repair.py judges only sentences with a figure; a figure-less sentence can still say the opposite of the story. | Watch the cold-reader verdicts on repaired slides. | ongoing |
| O6 | carousel.py's palette checks crashed on slide palettes with a ground but no accent (compose-era slides). Fixed 2026-12-18; slides still declare no accent, so "Palette rotation" reads them as missing. | Decide with the colorist whether compose should write the accent token into `palette`. | Phase 2 |
| O7 | The DeepSeek balance floor stays $1 until the ceiling is proven (review 2026-12-18). | Lower to ~one post's budget after O1–O3. | after O3 |
| O8 | Copy benchmark DeepSeek vs Sonnet is due before Phase 2 goes live (editor 2026-12-18). | Blank slides 2–7 of 3 past posts (copies with `replaces`), `slide_build.py plan --force`, compare with the shipped Sonnet/planner copy: `slide_build.py check`, cold-reader verdict, words/limits; cost ≈ 1–3 calls a post. Needs the DeepSeek key → run on GitHub (build-now kind chat) or a workflow. | before Phase 2 live |
| O9 | Phase 2 built (`engine/slide_build.py`, switch `2_slide_build` off): 1 tool-free call for every open slide, re-asks only the invalid ones (≤ 2 rounds), figures locked to the cited fact rows, HOLD facts never on screen, layouts never repeat a neighbour, then Seedream → compose → repair. The shipped premarket-2026-12-18 passes its check 6/6. Untested live: the Seedream step and the planner writing a bare skeleton. | Turn on for one post after O8; the planner prompt (studio_prompt.py) then says "write the skeleton, run slide_build.py run". | after O8 |
| O10 | Phase 3 built (`engine/fact_pack.py`, switch `3_fact_pack` off; `sources` is free, `draft` is one call). Dates, years, times, index names and ordinals no longer count as figures (a "17 Dec" fact was dropped before the fix). Untested on live URLs (`article.py` per source). | Dry run `sources --candidates 8` on a morning list; compare the OK/HOLD split with that day's notes.md. | next premarket |
| O11 | A signed figure states its direction: "+3.86%" lets "rose" stand (repair.py meaning check, 2026-12-18); a direction word may come from the post's other facts on Phase 2 slides ("the chip rally" on the rupee slide). | Watch for a wrong direction slipping through on a slide with two subjects. | ongoing |

## Closed

- 2026-12-18 · price factor 0.57 under-counted daytime posts (premarket-2026-12-18 $0.49 est vs $0.77 billed) → enforcement factor ≥ 1.0, peak/off-peak measured apart.
- 2026-12-18 · repair validator accepted "fell -5%" → "rose +5%" → signed figures, units, currency, direction and negation locked.
- 2026-12-18 · repair.py ignored a crashed audit → AuditFailed, roll-back, exit 1; a fix stage refuses a stale hand-on.

## Final (desk-editor, 2026-11-28, loop 1)

Verdict: 2 FIXES (not yet PASS). Engine audit PASS.

Checked
- One subject in depth: yes. Inflation breaking the 6% ceiling; every slide adds a layer (print, RBI warning, base effect and lender mechanism, market reaction, spread across sub-groups, week-ahead dates). Not a roundup.
- Not a repeat: evening 27 Nov was bank liquidity; postmarket 27 Nov only "inflation fear" in one line; premarket 27 Nov had a single line "October inflation went above 6%". This post is the full explainer with a new angle (flat base, market already paid). Acceptable. Overlap to watch: the 4 Dec RBI date was also in premarket 27 Nov; here it is the payoff, fine.
- Figures match notes.md (6.09, 5.54, 5.93, 8.94, 116, 19 of 43, 4.5, 5.50, 7.35, prices table). Dates and weekdays right (30 Nov Mon, 4 Dec Fri, 14 Dec Mon). No stale calendar hook (festive demand on slide 3 is the ministry's forward-looking risk, not a past festival).
- Source outlet not named; follow on slide 3 in accent; closing + CTA slide 7, solo follow slide 8, no recap slide. No advice language; forecasts attributed (JM Financial, economists).

Fixes
1. Slide 5 (or 4): Nestle India is named with a move (+4.4%) but its P&L effect is not on screen anywhere, only Shriram's is (slide 4). SCRIPT-RULEBOOK section 11 wants the effect statement for each named company beside the cause. Add one plain line attributed to the company, e.g. "Nestle India's chief said in October that sugar and edible oil costs stay high this quarter." (F23, two sources) in the slide 5 sub-line or slide 4; keep slide 5 within its 38-word cap, or drop Nestle from practical.companies and keep it as a sector-index-only slide.
2. Slide 4 carries two ideas (flat base, then fixed-rate lender squeeze). Prefer one: either move the JM Financial / Shriram paragraph with the fixed-vs-reset bars to its own cause-and-effect line, or trim the base-effect lane to one short sentence so the Shriram mechanism is the clear second half. Also slide 7 "nowcast" is unexplained jargon: say "Q2 GDP, Finance Ministry estimate: 7.35% per year."

Not applied by me: this session had no shell permission to run tools/make_json.py, render_slides.py or engine/carousel.py. Fixes to be applied by the caller, then re-run python3 engine/carousel.py evening-2026-11-28.

## Final (desk-editor, 2026-11-28, loop 2)

Verdict: 3 SMALL FIXES (not yet PASS). Engine audit PASS. Loop 1 fixes: Nestle cost line DONE (slide 5, attributed to the chief, matches F23); "nowcast" DONE (gone from screen).

Read as a reader: 1 cover pays off in 2 (6.09% over the 6% line); 3 RBI warning with the investor-in-brace art and the accent follow footer (no arrow); 4 mechanism; 5 stocks twist with named moves; 6 spread; 7 dates + closing + CTA; 8 solo follow. No recap slide, outlet never named, no advice. Figures match notes.md and the Prices table.

Fixes
1. Caption, paragraph 3: "A hike hits fixed-rate lenders first." is our voice next to Shriram -8.0%, which reads as cause (notes: cause of the fall NOT established). Write "JM Financial says a hike hits fixed-rate lenders first." and add "(the fall has no confirmed cause)" or drop the sentence's causal feel.
2. Slide 7, row 1: "est." is clear enough as a word but says nobody. Forecasts must name who. Use "Q2 GDP, ministry est. 7.35% per year." (shorter than the version that ran off) or "Ministry est.: Q2 GDP 7.35%".
3. Slide 4: heading "A flat base made it louder." covers only the top half; the JM Financial / Shriram bars below are a second idea under the wrong heading. Either retitle to cover both ("Two things made it louder.") or move the lender block to the slide's own sub-label "Why Shriram" so the heading is not contradicted. Not a figure issue.

Optional (no re-loop needed): slide 3 "Festive demand may add more." — Diwali is past; the ministry text (F16) also names the wedding season, so "Wedding-season demand may add more." avoids a stale festival hook.

## Final (desk-editor, 2026-11-28, loop 3)

Verdict: 1 FIX (not PASS until done). Engine audit PASS does not catch it.

Checked OK: caption now attributes the lender line to JM Financial; slide 4 heading "Two things made it louder." matches both halves; slide 7 "Q2 GDP, ministry est. 7.35% per year." names who and stays on one line; no other change.

Fixes
1. Slide 3: "Wedding-season demand may add more." wraps to two lines and the sage 6% ceiling line runs straight through the second line ("demand may add more." is struck through). Make it fit on one line above the line (e.g. "Wedding demand may add more.", about the length of the old text) or shorten to "Wedding season may add more." Re-render and re-look.

Minor, no loop needed: slide 7 row 1 ends at about x=1012, 5 px past the CTA button's right edge (1007); trimming to "Q2 GDP, ministry est. 7.35%" would clear it only if "per year" can be spared, otherwise leave.

## Final (desk-editor, 2026-11-28, loop 4)

Verdict: PASS. Slide 3 "Wedding demand may add more." sits on one line clear of the 6% rule; follow footer in accent, no arrow. All earlier fixes verified (caption attribution, slide 4 heading, slide 7 "ministry est."). Engine audit PASS + desk-editor PASS = ready.

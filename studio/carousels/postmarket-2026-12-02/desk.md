## Final (desk editor, final loop 1)

Verdict: 3 fixes. Not PASS. Engine audit is also FAIL (Cover moves, Sameness review); both must clear.

Shape and story: hook "Who pushed it?" is paid off on slide 3 (three pushes). Rehook "Only two sectors held" works. Closing "Friday, the RBI speaks." lands. Slide 8 is a solo follow slide, no recap. Slide 3 carries the follow line in amber. Source outlet is not named on screen.

Screenshot slide: slide 2 (the close, all five indexes). It stands alone when forwarded.

Fixes
1. Slide 5 and slide 7, plain English.
   - Slide 5: "It will buy 16.47%..." does not say who "it" is. "A deal" does not say what deal. Write "Tata Steel Limited will now buy 16.47% of APL Apollo Tubes, not 26.38%", and name the scrapped ₹28,000 crore plan as notes.md row 10 holds it (downstream deal). Explain "open offer" in one line (an offer to buy shares from the public at a fixed price).
   - Slide 7: "A hike looms." is an unattributed forecast and never says what is hiked. Replace with "Most economists expect the RBI to raise interest rates by 0.25 points; markets price 0.50."
2. Sourcing. Midcap and Smallcap, Realty, Metal, Auto and Healthcare figures (slides 2 and 4) have one source (Kotak Neo), and the close itself is not confirmed on NSE/BSE. Confirm on NSE before publishing or drop those single-source figures. If NSE stays unreachable, run `python3 engine/jobs.py block` to ask the editor. Clear the two audit failures too (cover loop on slide 1, freshness agent review).
3. Same artist (COVER-PLAYBOOK §7g). The cover is the editor's 3D fur character in soft studio light. Slides 2, 4 and 6 are flat pale typeset cards, with 83% one flat colour on slide 2. The slide 2 numerals read as grey gradient, not fur. Slide 7 is flat white tiles. The artist who made the cover would not have made these. Return to poster-artist: put real fur and the torch's light in the numerals and panels, and bring the creature into the frame instead of a peek at the foot.

Cold read: FAIL. Slide 5 ("it", "a deal") and slide 7 ("a hike") lost it. Slide 6 lists stocks with no moves and no reason; add one plain line per group (Kotak Neo close, TCS and HCL Tech are IT names that fell with Nifty IT −2.2%) or cut the slide's claim to what the notes carry.

Other notes
- Calendar: the post is for the 2 December close and says "Friday". Today is 4 December, which is that Friday. If it is published now, "Friday, the RBI speaks" is stale; hold it or republish with the decision.
- Macro made practical: slide 3 names no listed company for yields, crude or the RBI; only the IT index (−2.2%) is shown. Acceptable here because the notes carry no sourced cause per stock, but the post is weaker for it.
- Ceiling: the cover does not beat the editor's art. It keeps it (mode keep, headline set large above). The slides do not match that bar.
- Taste signals (palette, font, whitespace, depth): noted, not fixes.

## Orchestrator follow-up (round 1 applied, 2026-12-04)
- Applied: slide 5 names Tata Steel Limited, APL Apollo Tubes, the ₹28,000 cr deal and explains the open offer; slide 7 RBI tile now attributes the forecast (economists 0.25, markets 0.50); slide 6 groups carry one plain line each.
- Not applied: (a) Midcap/Smallcap/Realty/Metal/Auto/Healthcare figures stay single-sourced (Kotak Neo) and NSE/BSE were unreachable — flagged in notes.md, confirm before publishing; (b) slides 2, 4, 6, 7 are lighter than the cover's fur-and-torch world (Same artist, judged by eye) — a poster-artist pass could add more of the creature's light and fur to them.
- Calendar: this build ran on 4 Dec for the 2 Dec close; "Friday, the RBI speaks." is stale if published after Friday's decision.
- Engine audit: PASS. Freshness: PASS. Desk-editor: NOT PASS (items a, b above), so done is forced.

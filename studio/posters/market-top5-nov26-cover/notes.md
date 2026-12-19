# v2: closing wrap (26 Nov, after the 3:30 pm close)
The morning cover (v1) is saved in `morning-v1/` (poster.jpg, poster.json, v1.html, recipes, notes.md, audit).

- Brief: "Finalise the story we made today with closing prices and data." Claim (verbatim, 8 words): "26,000 stopped the Nifty again, 25 points short."
- Kicker: "26 November · close" (28 px). The brief's "Thursday, 26 November · close" plus the claim counts 13 words in the poster audit, because its counter splits 26,000 into two words. Dropping "Thursday" keeps the budget at 12 without weakening the gate.
- Facts (two sources each, studio/carousels/market-top5-nov26/notes.md):

| Fact | Source A | Source B |
|---|---|---|
| high 25,974.95, 25.05 points under 26,000 (K2); Wednesday's high 25,951.65, 48 points short, hence "again" | NSE MA261126.csv | Mint index page |
| IT +3.66%, closed at its high (I1) | NSE | ET |
| Schaeffler's parent sold (B8) | NSE trade record | company filing |
| LG −3.32% (B6) | NSE | ET |
| oil climbing, metals bounce | words only, no figures | |

- Picture (mix):
  - the island is the Nifty;
  - a thin glass ceiling across the frame, marked 26,000, sits right under the title;
  - the flag's mast rises from the fully lit IT tower through the dome apex, and its tip stops just under the glass;
  - an I-beam bracket marked "25 pts" shows the gap;
  - SOLD and SALE tags drift off the dome;
  - an oil drop with an up-arrow and bouncing gold and silver bars hang below.
- New move: `glass-ceiling-stop`. Also new: `flag-tip-under-the-line` and `gap-bracket` (the v2 equivalent of v1's flag on the word).
- Measured: hero group 39.5 %, island alone 38.1 % (measure_hero.py, by difference). Title contrast 9.05 worst / 11.40 median; kicker 12.25. Gold family 1.9 %.
- Loops (v2):
  1. First build: the gap bracket was a stray tick far from its label. The mast now stands on the IT tower, the bracket is an I-beam beside the mast and the 26,000 label sits at the ceiling's left.
  2. The ceiling and bracket were drawn under the last tag's scale transform, which shifted them about 50 px. The transform now resets first.
- Audits: the poster audit passes, including "Cover story". `engine/carousel.py market-top5-nov26 --audit` shows 0 ✗.
- Registry: the entry for this slug now carries v2's moves; v1's `tethered-ballast` lives on in morning-v1/poster.json.
- Lessons:
  - A level is a place: draw the price level as a glass slab across the frame, and stop the hero's tip under it with a labelled gap bracket. The headline's number and the picture then say the same thing.
  - Reset any per-object transform before drawing scene-wide elements in a recipe; a leftover scale shifts them silently.

# market-top5-nov26-cover: notes (poster-artist, 26 Nov 2026)

## Brief
Slide 1 of `market-top5-nov26` (carousel-cover, learn mode). Claim, verbatim: "Five things could stop the Nifty before its record."
The editor's visual language: `studio/editor-assets/market-top5-nov26/cover-inspiration.png` (a flat-vector world of floating island-cities under glass domes in a sunset sky, with a small kicker over one huge light title).
Type: Switzer, as on the previous cover (editor: "clean").
Mid-task, the editor said "make a poster art driving the context of news coming on it", so the five slide topics appear as objects, in slide order.

## Facts (each on two sources, from studio/carousels/market-top5-nov26/notes.md)
| On the cover | Value | Source A | Source B |
|---|---|---|---|
| claim: "before its record" (the Nifty is near its record) | record 26,373.2 (intraday high, 5 Jan 2026) vs a 25,819.25 close on 25 Nov = 2.1 % below | NSE ind_close_all 05012026 + 25112026 | Mint "Nifty recovers Monday's losses…" 25 Nov (N1, N3) |
| stamp print "25%" | US tariff proposal of up to 25 % (17 % with a deal) | Mint "US proposes extra tariffs of up to 25%…" 25 Nov | ET "US to cap India tariff at 17%…" 26 Nov (T1) |
| oil-drop print "$95" | Brent near $95 by 8 am IST Thu 26 Nov ($94.66 / $94.7) | ET "Oil Price Today (November 26)…" | Mint/Reuters "Indian shares set to extend gains…" (C2) |
| kicker "Thursday, 26 November" | the post date | — | — |
Gold/silver bars and SALE tags carry no figure (G1/G4, B1/B4 back them up on the slides).

## Photo
None. The whole image is drawn in code (the `dusk-isle` recipe). No credit line is needed.

## References and what each taught
- Editor's cover-inspiration.png: its grammar was a sky that holds the type, light-weight display type, warm light behind a dark floating mass, and lit cloud bands. Transformed: one island (not three), a downward story (ballast) instead of a utopia, the title in the night band, and a ground that sinks into the slides' aubergine night.
- ig-DTuwsd6DuuV ("50 design styles", COVER-PLAYBOOK's style card): the Synthwave and Vector-Minimalism plates showed one disc of light, one silhouette and a lot of empty sky. Taken here: the sun halo sits behind the island so its rock reads as a silhouette.

## Concepts
- **A Ballast island (chosen).** One island-city (the Nifty) under a glass dome sits just under a gold flag planted on the word "record.". A tariff stamp, a burning oil drop, and a gold bar with a silver bar hang from it on taut ropes, and two SALE tags drift off. "Almost there, held down" reads in one glance. Which weight pulls hardest is the gap.
- B Balloon with sandbags: rejected. It's a toy, it loses the island-city language, and the sandbags need labels.
- C Kite snagged on five objects: rejected. It reads as clutter, and the focal point is weak.

## Colour
`color.json` is a verbatim mirror of the carousel colorist's `color.json` (chosen_by colorist; the caller authorised the mirror). No colour of my own. The silver bar uses neutral greys (#DCDCDC/#B4B4B4/#8C8C8C, free under the gate).
Measured (final): title contrast 8.85 worst / 11.18 median (cream on the violet band), kicker 12.25. The gold family (#FFC46B + #FFD48A) covers 2.0 % of the frame.

## Loops
1. First render: the far bank's fill circle drew a pale hill behind the island, the wisps read as beads and the ropes were too faint. I swapped the body for an ellipse, made the wisps long ovals and drew the ropes at 2.8 px and 0.95 alpha.
2. The objects were too small to read, so I added a per-object scale (1.2–1.3×) and moved the prints to match.
3. Mid clouds left vertical seams. I tried ellipse bodies and drew the centre cloud first.
4. The flag pole overshot the "d" stem by 38 px (now it grows out of the stem). The far bank's body left a rim curve in the gaps, so cloud bodies are now stacked lobe rows.

## Carousel-audit round (coordinator, 26 Nov)
- Cover budget: §6 applies (hero ≥ 35 %). The island was rebuilt about 1.8× wider (deck rx 545, so it just bleeds both side edges; dome 505×380, top kept under the title; rock tip at 1335). The objects moved to the lower corners beside the rock: the stamp and the oil drop on the left, the gold and silver bars on the right, the SALE tags drifting up off the dome's right flank. Hero group **40.2 %** (island alone 38.2 %), measured by the difference of two builds (measure_hero.py, build/hero-mask.png). Title contrast unchanged at 8.85 worst. The gold family fell to 2.0 % (larger violet city).
- Type ladder: kicker 34 → 28 px (tag step).
- Detail fixes: the drop's outline arc no longer crosses the drop; the silver bar hangs below the gold bar, not across it.

## New move
`tethered-ballast`: the story's pressures hang as ballast under the hero on taut ropes, in slide order, pulling against its rise. Also new: `flag-on-the-headline-word` (the record flag grows out of the "d" of "record.", so the destination lives in the claim).

## Open doubts
- Kicker cut to "Thursday, 26 November" (dropped "· five things"). The full kicker plus the 9-word claim makes 14 words, and the cover budget is 12.
- Next to the reference, ours is darker and calmer: the sky is night-violet behind the title for the contrast gate, and the cloud walls are lower. If the editor wants more glow, the colorist can move the violet stop later than 560 px only if the title stays at 7:1 or better.
- Lobe overlaps in the front bank show a few rim arcs. They read as overlapping clouds, but a cleaner cloud could use one hand-drawn outline per bank.
- The silver bar and the bottom of the rock tip sit in the 92 px footer band (art only, no text). Check that Swipe → stays legible over the dark front clouds and the silver bar.

## Lessons (proposals for POSTERS.md; the learner decides)
- A headline word can be a place in the picture. Plant the destination object (a flag) on the word that names it, measured off the glyph (Range rect + capHeight), so the type and the image tell one story.
- Pressures as ballast: when a story is "N things against one", hang the N as small recognisable objects under the single hero, in slide order. Prints go on the objects (data-t=object), so the cover budget holds.
- Flat-vector clouds: build bodies from stacked rows of lobes, never from one big ellipse or rectangle. Big shapes leave straight seams and stray rim curves between clouds.
- Narrow neo-grotesques (Switzer 300) set a 9-word claim in 3 lines at about 123 px across 920 px. Measure the line widths before planning the layout.
- Measure the hero share by difference (build the layer with and without the hero, then count the changed pixels). It is honest for illustrations where a silhouette alpha doesn't exist, and it gives a reusable mask.

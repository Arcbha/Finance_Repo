# evening-2026-11-29-s3 — slide-3 signature art (signature-follow, COVER-PLAYBOOK §9)

- Slide 3's point: buyers came back as gold eased (Titan: from 31 Oct; Kalyan: strong volumes in Q3's first 40 days; Q2 profit +64% to ₹427 crore).
- Art (code, `recipes/make_html.py` → poster.html): the cover's tarnished-brass temple peacock, now small and calm, perched on the end of a jeweller's counter, tail hanging down with two settings lit again, head bent to watch the tiny jeweller (the cover's pale-coat figure) set the cover's sapphire into a necklace on a velvet bust. Three shoppers' silhouettes walk back in through a lit cusped shop door with a brass "Open" plaque. One brass lamp over the counter. A beaded brass threshold rail along the floor (y 1070) carries the follow footer. Upper left dark and open.
- Ground: the cover's recipe `dry-brush-night` (copied into recipes/), slide-3 tokens #12291F → #183526, floor as a flat "hill".
- Slide: text + follow footer set in studio/carousels/evening-2026-11-29/build/slides.html `#s3` over poster.png (as evening-2026-11-28 did); `tools/render_slides.py 3` → build/slide-3.png (2160×2700). Figures with ₹ set in Familjen Grotesk (Satoshi has no ₹).
- Follow: no arrow, no pointer; "Follow Rupee Mechanics" 40 px + "for foresights on the stories that matter." 28 px (line id foresight-risk) in the colorist's follow token #8FA6FF, set into the floor under the beaded threshold rail.
- Facts: F11 (Titan 31 Oct; Kalyan first 40 days), F5 (Q2 profit +64% to ₹427 crore); both sources in studio/carousels/evening-2026-11-29/notes.md.
- Loops: 1) first render: the doorway shopper's head covered the "Open" plaque; head rim-lights floated off the heads; stick legs → doorway shopper smaller (farther), rim arcs on the head circle, thicker legs with feet. 2) slide composed: text ends y≈776, door arch top y≈816, footer y 1107–1190.
- Engine fix: poster.py "Rotation" read only ground_* keys, so any two dry-brush-night posters (sky_* keys) compared as equal ("|||"); it now also reads sky_top/sky_bot/bg.

## Lessons
- §9 echo by scale: the cover's giant comes back small, at human scale, in the place where the slide's news happens; the change of scale itself tells the beat (gold no longer looms).
- Give the follow footer a world object as its carrier (here the shop floor's beaded threshold rail) so the nudge belongs to the scene without a box or an arrow.

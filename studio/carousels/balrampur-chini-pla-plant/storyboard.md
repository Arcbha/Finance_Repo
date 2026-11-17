# Balrampur Chini: "The Sugar Mill's Plastic Bet": carousel storyboard (FINAL v4)

**Format:** Instagram carousel · 4:5 (1080×1350) · 8 slides · **≈ 43 s** watch (7 video slides + 1 read still) · silent-first.
**Status:** slides 1–6 BUILT (`out/01–06`; motion source `studio/reels/balrampur-carousel-motion`; slide 5 = the meme still); slides 7–8 to build. Layout grid pass (editor 2026-11-17: "placing, alignment, spacing very nooby"): one left edge (x 72, optical alignment for big numerals), kicker 150 · heading 214 · lines step 102 on every slide, labels attached to the chart's axes, balanced line breaks, 4+ stop text gradients (engine/CAROUSEL.md → Layout grid).
History: v2 (3–4 explain how PLA is made) · v3 (one closing slide instead of the slop ending) · **v4 (editor 2026-11-17):** a
meme slide (pop-culture channel), slide 3 = the WILD look (CRT dot-matrix × pink phosphor), slide 2 upgraded on a contrast
palette, "one kilo **of plastic**", and the rule that neighbouring slides never share a look (engine/CAROUSEL.md).
Facts: `notes.md` (two sources each; prices refreshed 17 Nov 2026 → +39%). Script: golden rulebook `studio/SCRIPT-RULEBOOK.md`.
Type, margins and pacing: engine/CAROUSEL.md → "Type system" (Archivo 800 at 112 % width for display + Inter; 72 px sides; hero · heading 88 · subtitle 46 · tag 24–26).

## The story in one breath (the Netflix arc)
| Act | Slide | Look (never the same as a neighbour) | Beat | Rulebook | Clock |
|---|---|---|---|---|---|
| Cold open | 1 | `3d-crystal-macro` · dark | A sugar crystal turns into a plastic pellet: *a sugar mill is betting ₹3,080 crore on plastic.* | HOOK | 0–5.0 |
| Inciting incident | 2 | `syrup-chart-light` · light | Up 39% in a year, yet the plant hasn't sold one kilo of plastic. | LOCK-IN (double-down) | 5.0–9.5 |
| The lesson, 1 | 3 | **`crt-phosphor` · WILD** · dark | Step 1: bacteria ferment the sugar into lactic acid (the acid that sours your dahi). | BODY 1 | 9.5–15.0 |
| The lesson, 2 | 4 | `manual-isometric` · paper | Step 2: link the acid into chains, cut pellets, melt them into cups and packs. Worth up to a third more sales. | BODY 1 proof | 15.0–21.0 |
| The punchline | 5 | `meme` · photo | "Ek taraf se chini daalo, doosri taraf se plastic niklega." It's literally the plan. | REHOOK 1 | 21.0–24.5 |
| The twist | 6 | `tender-stamp` · paper | India just banned sugar from fuel for a year. | BODY 2 | 24.5–29.5 |
| The twist, proof | 7 | `circuit-board` · dark green | Sugar had two roads. Balrampur is building a third. | BODY 2 proof → REHOOK 2 | 29.5–35.0 |
| The answer | 8 | `3d-crystal-macro` (the loop) · dark | The mill pays today (₹102 Cr profit). The plastic has cost ₹2,400 Cr and sells nothing before 2027. | CLOSING + CTA | 35.0–43.0 |

**Pattern interruption (rule):** every swipe changes at least two of ground (dark ↔ light), medium (3D · chart · screen · print · photo · board) and scale. Slide 3 is the post's one wild look, registered in `studio/carousels/wild-looks.json` and never used by another post. Slide 8 returns to slide 1's look on purpose (the loop, not a neighbour).
**What stays constant:** the type system and the amber thread (amber = sugar): the crystal's rim light (1) → the deep-amber % and the syrup (2) → the amber sugar dots (3) → the manual's "new part" (4) → the stamp's date band (6) → the current on the copper (7) → the lit sugar half (8). The meme (5) keeps its own native white caption.
**Repeatable asset that transforms:** the sugar crystal (1) → syrup (2) → amber CRT dots of a real sugar bowl turning pink (3) → the manual's pellet, framed by the magnifier at the slide 1 size (4) → the SUGAR source pad (7) → the heap (8).

---

## Slide 1: COLD OPEN · HOOK · `3d-crystal-macro` · video 5.0 s · dark · **BUILT**
**Copy:** kicker `A SUGAR MILL · NSE: BALRAMCHIN` (company logo plate) · **"Balrampur Chini is betting ₹3,080 crore on *plastic*."** · sub "Made from its own sugar." · footer "Swipe →" (chrome).
| t | Frame |
|---|---|
| 0.0 | Macro: one faceted sugar crystal on molasses-black, amber rim light; "Balrampur Chini" already on screen. The lens creeps back and never stops. |
| 0.6 | "is betting" slides in; a glint crosses the crystal's top facet. |
| 1.4 | **"₹3,080 crore"** lands whole (blur → sharp), amber underline draws. |
| 2.2–2.95 | The crystal's facets round off and its frost clears: an amber glass PLA pellet (one mesh, two shapes). |
| 2.9 | "plastic" fills amber as the pellet's highlight blooms (the slide's one impact). |
| 3.3–5.0 | Pull-back: the pellet sits on a heap, crystals left, pellets right. "Made from its own sugar." slides in at 4.0. |
Build: `shots/CrystalPellet.js` (three.js: physical transmission morph, instanced heap, fog into molasses).

## Slide 2: INCITING · LOCK-IN (double-down) · `syrup-chart-light` · video 4.5 s · light · **BUILT**
**Copy:** kicker `THE MARKET NOTICED` · **"The stock is up"** · hero **+39%** (engine-computed, 250 px, deep amber, ≥ 3:1 on cream) · **"in a year."** · chip "Nifty 50 fell in the same year: −2.4%" · last line **"But the plant hasn't sold one kilo of plastic yet."**
| t | Frame |
|---|---|
| 0.0 | Contrast flip: sugar-white paper with a faint crystalline tooth, molasses ink. Kicker + "The stock is up". |
| 0.15–2.05 | A thin caramel syrup stream pours from above; its touch-point draws the year's line (54 checked weekly closes), with a glossy amber pool rising under it. |
| 2.1 | The stream lifts; **+39%** lands whole, huge; the endpoint pulses. "in a year." at 2.3. |
| 2.5 | The Nifty draws as a slate dashed ghost; the chip slides in. |
| 3.1 | The endpoint cools into a grey plant icon. |
| 3.4–4.5 | "But the plant hasn't sold one kilo of plastic yet." word by word; still read. |
Why it isn't a repeat of slide 1: new ground (light), new material (syrup, not a 3D crystal), new medium (chart); same thread (amber).
Build: `shots/SyrupLine.js` (canvas; prices.json; no typed numbers).

## Slide 3: THE LESSON, 1 · BODY 1 · **WILD: `crt-phosphor`** · video 5.5 s · dark · **BUILT**
**The wild look:** a fusion of the editor's two style references (CRT amber dot-matrix × pink-phosphor line scribbles), learned not copied, and registered so no other post may use it.
**Copy:** mono kicker `HOW SUGAR BECOMES PLASTIC // STEP 1 OF 2` · **"Step 1: *ferment* the sugar."** ("ferment" in pink phosphor) · subtitles: "Bacteria eat the sugar and make lactic acid." → "The same acid that makes your dahi sour." · HUD tags `SUGAR ▾` → `LACTIC ACID ▾`.
| t | Frame |
|---|---|
| 0.0–0.34 | CRT power-on: a bright line opens into a rounded screen. |
| 0.35–1.05 | A real photo (sugar pouring from a spoon into a clay katori) resolves as an amber dot-matrix, scanning top → bottom. `SUGAR ▾` over the bowl. |
| 1.3–3.0 | Pink phosphor bacteria (bundles of parallel glowing lines) roam the bowl; every sugar dot they cross turns pink. Subtitle 1. |
| 3.0 | `LACTIC ACID ▾`. The subtitle swaps to the dahi line. |
| 4.4–5.0 | An interference band rolls down the screen. |
| 5.0–5.5 | Still read. |
Type on the wild slide: the Archivo heading stays (the constant); JetBrains Mono only for HUD tags (the style face). Build: `shots/CrtPhosphor.js`.

## Slide 4: THE LESSON, 2 · BODY 1 proof · `manual-isometric` (Claude style: Instruction Manual Art) · video 6.0 s · paper · **BUILT**
**Copy:** cover strip **"Step 2: link it into *plastic*."** · subtitles: "Join the acid into long chains, then cut pellets." → "Melt them into cups, packs and films." · counts `FY26 SALES ₹6,300 CR` (3 white crates) · `≈ ₹2,000 CR / YR` (1 amber crate) · tag "company's estimate".
| t | Frame (off-white paper, true isometric, black line art; only the new part is amber) |
|---|---|
| 0.0 | Step number `2` prints; an acid drum (slide 3's lactic acid, now line art) feeds a ring reactor (the new part, amber). |
| 0.7 | Magnifier: acid beads click together into a long chain (joining = plastic, shown). |
| 2.0 | The strand is cut into pellets; the magnifier frames ONE pellet at the slide 1 size (the loop closes). |
| 2.8 | Pellets → cup, food pack, film roll; ✓ by the sugar sack, ✗ by an oil barrel (from sugar, not crude oil). |
| 3.9 | The worth as the manual's parts count: 1 amber crate ≈ ₹2,000 Cr/yr vs 3 crates FY26 ₹6,300 Cr (a third). |
| 4.9–6.0 | Pull back to the page; still read. |
Build: `shots/ManualSheet.js` (film-style S2, rotation PASS).

## Slide 5: THE PUNCHLINE · REHOOK 1 · `meme` · still · read ≈ 3.5 s · **BUILT** (template: Wikimedia Commons 'Rahul Gandhi speaking.jpg', CC BY-SA 4.0)
**Pop-culture slide (editor 2026-11-17):** the 2017 "ek taraf se aloo daalo, doosri taraf se sona niklega" meme, with our words, in the meme's own format.
**Layout:** the meme's native look, which beats our type system on this slide only. A photo of Rahul Gandhi (a CC-licensed Wikimedia Commons photo, credited in notes.md; no broadcast frame), full-bleed with a dark bottom gradient. The classic meme caption in the meme font (Impact-style; the engine's Anton as the stand-in): white fill, thick black stroke, caps.
- top: **EK TARAF SE CHINI DAALO**
- bottom: **DOOSRI TARAF SE PLASTIC NIKLEGA**
(*chini* = sugar, and the company's own name.) A small `MEME` chip top-left, so it reads as satire, never as a quote.
**Under the meme, in house type:** "Except Balrampur is actually building it." Then the **REHOOK 1** line: **"That's the bet. The strange part is what India just did to sugar."**
Why here: right after the lesson, the meme lands the idea in one laugh (sugar in, plastic out), resets attention at ≈ 21–24.5 s (< 25 s), and swings into the twist.

## Slide 6: THE TWIST · BODY 2 (insight) · `tender-stamp` · video 5.0 s · paper · **BUILT**
**Insight:** *India just shut sugar's fuel road for a year. Sounds bad for a sugar mill. Not so fast.*
**Copy:** title **"India just banned sugar from *fuel* for a year."** · note "Nov 2026 – Oct 2027. Sugar is short, so it stays home." · last line "Sounds bad for a sugar mill. Not so fast."
| t | Frame |
|---|---|
| 0.0 | A clean, typeset tender sheet on paper (our own layout, no logos): "ETHANOL SUPPLY YEAR 2026–27 · ALLOWED FEEDSTOCK", rows MAIZE ✓ · BROKEN RICE ✓ · C-HEAVY MOLASSES ✓ · CANE JUICE · SUGAR SYRUP · B-HEAVY MOLASSES. |
| 1.2 | A red rubber stamp slams across the three sugar rows: **NOT ALLOWED** (one impact, ink spatter). |
| 2.0 | An amber date band stamps `NOV 2026 – OCT 2027`. |
| 2.8 | Title + note slide in. |
| 4.0–5.0 | "Sounds bad for a sugar mill. Not so fast." Still read. |
**Proof:** notes.md "ethanol ban" + "why the ban" rows (The Wire, DT Next, The Week). Our own sheet, no ministry or oil-company marks.

## Slide 7: THE TWIST, proof · BODY 2 → REHOOK 2 · `circuit-board` (Claude style: Circuit Board) · video 5.5 s · dark green · to build
**Copy:** title **"Sugar had two roads. Balrampur is building a *third*."** · silkscreen `SUGAR` · `KITCHEN` · `FUEL ✕ 2026–27` · `PLASTIC · JAN–MAR 2027` · component `PLA · 80,000 T/YR` designator `DNP` · last line (**REHOOK 2**): **"So what is the 39% really paying for?"**
| t | Frame |
|---|---|
| 0.0 | Top-down board. Amber current pulses out of the `SUGAR` pad into two traces: KITCHEN lights; FUEL's fuse (`2026–27`) is already blown (dark). |
| 1.4 | A third trace routes, unlit, to a large outline `PLA · 80,000 T/YR` marked `DNP` (board language for "not populated / not running"). |
| 2.8 | Pull-out: the whole board, three roads. Title plate. |
| 4.2 | REHOOK 2 plots. |
| 4.9–5.5 | One amber spark runs toward PLASTIC and stops short of the DNP part. |
Build: `shots/BoardRoads.js` (film-style S3, rotation PASS).

## Slide 8: THE ANSWER · CLOSING + CTA · `3d-crystal-macro` (returns) · video 8.0 s (last 1.5 s a read hold) · dark · to build
**Copy:** kicker `WHAT THE 39% BUYS` · left (sugar half): `THE MILL` **₹102 Cr profit** · "last quarter (Jul–Sep)" · right (pellet half): `THE PLASTIC` **₹2,400 Cr spent** · "first sales due Jan–Mar 2027" · closing **"The mill pays today. The plastic starts selling in 2027."** · CTA **"Send this to the friend who owns sugar stocks."**
| t | Frame |
|---|---|
| 0.0 | The heap from slide 1, same lens. |
| 0.6–1.4 | The crystal half warms with amber light; **₹102 Cr profit** lands whole. |
| 2.4–3.2 | The pellet half stays glass-cold; **₹2,400 Cr spent** lands; an amber level rises inside it to 78 % (2,400 / 3,080, computed). |
| 3.9 | "first sales due Jan–Mar 2027"; one top pellet holds a faint amber glint (the cliffhanger). |
| 4.8–5.8 | Closing line, then the CTA. |
| 6.5–8.0 | Read hold. |
Build: `shots/HeapAnswer.js` (reuses CrystalPellet's heap, lens and light). Engine request open: `end` with a `clip` background (until then: this clip + a minimal brand end card → 9 slides).

---

## Caption (draft)
Balrampur Chini, a sugar company, is betting ₹3,080 crore on plastic. The stock is up 39% in a year. But the plant hasn't sold a kilo of plastic yet.

Swipe to learn how sugar becomes plastic (hint: the same acid that makes your dahi sour), why India just shut sugar's fuel road, and what you're really paying for today.

Last quarter the mill made ₹102 crore. The plastic plant has cost ₹2,400 crore so far and sells nothing before 2027.

Send this to the friend who owns sugar stocks.

Not investment advice. We explain; you decide.

## Build log
1. ✓ Prices refreshed 2026-11-17: 54 weekly closes, NSE and Yahoo agree on every one → +39% (the article's "over 50%" was its 9 Nov window).
2. ✓ Slides 1–3: `studio/reels/balrampur-carousel-motion` (shots CrystalPellet, SyrupLine, CrtPhosphor; `companionOf` the carousel, so it never shows as a reel) → `out/01–03.mp4` · RM Inbox → Studio → Carousels.
3. ✓ Slides 4–6: `ManualSheet.js`, the meme still (carousel type `meme`, studio/memes/ek-taraf-aloo-sona), `TenderStamp.js`. To build: `BoardRoads.js` (7), `HeapAnswer.js` (8).
4. Gates: `python3 engine/carousel.py balrampur-chini-pla-plant` (rulebook, look rotation, wild slide, figures cited) · `python3 engine/film_style.py check balrampur-chini-pla-plant --carousel`. After the editor accepts: `python3 engine/film_style.py record balrampur-chini-pla-plant --carousel`.

# trump-tariff-exporters-cover · v4 (from scratch, 2026-11-26)

## Brief
Editor rejected v3 (photo-halftone Trump + small violet map): "Donald Trump art more like this … more look like Goku Vegeta Trunks artwork".
Scene: front-facing Trump towering, both hands raised forward and down like a puppeteer on wooden controls, taut strings to a raised India on a
3D globe, 'Tariffs' / % / price tags round the coast, symmetric, dramatic contrast. Code-built (COVER-PLAYBOOK §7b): `coverTest.build: "code"`.

## Facts (two sources each; full table in studio/carousels/trump-tariff-exporters/notes.md)
| on the poster | fact | sources |
|---|---|---|
| "up to 25%" (label), "25%" tag | proposed US rate on Indian goods | R-F2: USTR India Section 301 notice (S11) + Wiley client alert (S2) |
| "17%" tag | rate if a trade deal is signed | R-F3: USTR notice (S11) + S1 + S4 |

## Drawn vs photo
- Photo (likeness only): assets/trump-official-2025.jpg, official White House portrait, Jan 2025, Wikimedia Commons, public domain (US federal work).
  Used for the head, collar and upper suit only; inked by recipes/ink_art.py (5 stepped tones, hatching, drawn lines). No feature moved or warped;
  the drama is light: split light across the face, a shadow band over the brow, the collar falling to shadow.
- Drawn in code (art/props.html tone maps → ink_art): shoulders past the photo edge, raised arms, cuffs, both hands, wooden T-controls, globe +
  graticule, raised India with its edge and cast shadow; in the page: strings, knots, price tags, emblem, paper (recipes/paper_grain.py).
- Map: assets/india-map.svg, @svg-maps/india by MapSVG, CC BY 4.0, official outline incl. all of J&K and Ladakh, unaltered (only scaled).

## References
- cover-inspiration-1.webp (Vegeta/Trunks): one hue per figure, stepped ink with hard shadow shapes, tall condensed 2-line title top-left touched
  by the head, vertical non-Latin column right, thin emblem top-right, tiny rule-separated label stack.
- cover-inspiration-2.webp (Goku): the red figure's density (dark dominates, paper only as highlights); the trio = our 60/30/10 ink mix.
- compare.jpg = Vegeta | Goku | ours.

## Concepts
A puppeteer (chosen: the editor's scene, leverage not a fall) · B giant 25% tag (retail, person shrinks) · C shadow over the coast (threat without control).

## Loops
1. pipeline up: posterised photo + tone-map props; hands read as jar lids → redrew hand (fingers over the rod, thumb inside), raised arms as lit tubes.
2. face blotchy → tone shaped at 0.24 scale, lines from raw detail with a despeckle; India state seams removed (user-space gradient).
3. title switched to League Gothic wdth 85 (tall stack like the reference); head lowered so the crown only touches line 2's foot.
4. vs reference: figure too bright → photo levels darker (deep ink 56 % of the figure), hands darker; tags enlarged; strings re-paired so none cross.

## New move
code-drawn-puppeteer-hands: hands, controls and props drawn as grey tone maps and inked through the same stepped-ink recipe as the photo figure.

## Open doubts
- Face is a posterised photo under ink, not a hand-drawn line illustration; it reads as Trump at phone size but is blotchier than the reference.
- Label stack marked data-t="object" (like the reference's tag furniture), so the cover budget counts title + Devanagari column only.
- The audit's word regex splits Devanagari at vowel signs (the column counts as 7 words): engine fix for the caller.

## Lessons
- Draw props as greyscale tone maps and ink them with the figure's recipe: drawn and photographed parts then share one illustration language.
- Shape photo tone at a coarse scale (≈0.25) and take lines from full detail: clean shadow planes plus drawn creases, no skin blotches.
- Avoid canvas font strings with font-stretch (PK.capTop breaks on a wdth axis); measure caps without the stretch value.

## Fix (coordinator, after v4)
- Column 'डोर ट्रम्प के हाथ' → 'निर्यात की डोर' (the strings of exports): the ट्र rakar caret is correct Mukta shaping but, stacked one word a line, it floated into the next line and read as a stray mark. The new wording has no below-base conjunct.
- Label stack moved up to y 540 and tightened; it now ends ≥ 24 px above the left arm.

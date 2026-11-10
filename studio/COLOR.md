# COLOR — house colour taste (v1, ≤ 80 lines)

**The library expands the horizon; it never limits creativity** (editor, 2026-11-10). References, rules and libraries point a direction to grow in, never a fence: learn the grammar, then make something the references never showed, in the right direction (the editor's taste, the story, the house rules). What to send the library: `studio/LIBRARY.md`.
Learned from 3 references (ig-DfEBI1SFOQS hook, ig-DfTc6X5qyPJ colour-per-beat, ig-De3FtvaIx4u ember glow). Relationships only — never copy their hexes, brands or looks.

## Ground
- Dark grounds are near-neutral, faintly violet-warm blacks (a* +2…+3.5 in shadows, b* ~0), not blue-graphite fills. Black point L* p2 ≤ 4; measured 0.0–1.2. [ig-DfTc6X5qyPJ, ig-De3FtvaIx4u]
- Darkness: 40 % (value-jump reel) to 79 % (hook) of pixels dark; hooks sit ≥ 70 % dark, explainers 50–65 %. Never one flat fill: always a light pool or falloff. [ig-DfEBI1SFOQS, ig-De3FtvaIx4u]
- Light as ground: a mono-hue radial glow (core 1 step hotter and yellower than its rim, e.g. ember red-orange rim to amber core) offset to the bottom edge on near-black; it moves position per phrase (~0.4 s) while hue stays fixed. The glow is the accent. [ig-De3FtvaIx4u]
- Light grounds (pastel, L ≈ 85, low chroma) only as a deliberate value flip: soft two-stop gradient, light pole at the top, hue pole at the bottom. Value contrast, not hue, stops the thumb. [ig-DfTc6X5qyPJ]

## Accent, families, share
- One hue family owns the frame. 91–96 % of accent pixels are one family; a second family ≤ 9–13 %, only as fringe/streak/arc. Gate: ≤ 2 families. [all three]
- Accent share 0.7–5 % of pixels for a neon on dark (hook ~1.5 %); a glow-as-screen reel may reach 16 % because it is light, not fill. Always bloom, never a flat sticker. [ig-DfEBI1SFOQS, ig-De3FtvaIx4u]
- The saturated thing is the object, not the ground: grounds at chroma ≤ 11 (pastel) or near-black, the hero object carries full chroma (~25 % of a light frame). [ig-DfTc6X5qyPJ]
- A single multi-hue moment is allowed once per reel, tied to a data payoff (rainbow arc on a number ticking up), < 1.5 s. [ig-De3FtvaIx4u]
- Dark-to-light flip: dark opener with ≤ 5 % warm accent edge strip, then one hard value jump; at most once, and only as the hook-to-body hand-off. [ig-DfTc6X5qyPJ]

## Split-tone, temperature, saturation
- Shadows lean magenta/warm (a* +3, b* 0 to +2); highlights near-neutral to slightly cool (a* −3, b* +1…+5). Overall b* +12…+16 only when the glow is warm; cool-jade stories keep b* +4…+8. [ig-DfTc6X5qyPJ, ig-De3FtvaIx4u]
- Mid chroma stays ≥ 15 (gate floor 14.8); a flat-grey mid is the failure mode. Contrast (L spread) 78–94. [all three]
- Type: tinted off-white (L 89–91), never #fff; hero word may emit a soft glow in the accent hue. [ig-DfEBI1SFOQS, ig-DfTc6X5qyPJ]
- Captions on near-black need no plate while ground luminance < ~8 %. [ig-DfTc6X5qyPJ]
- Encode chain habits: S-curve with black held at 0, contrast 1.06–1.08, saturation 1.08–1.10, vignette PI/5, temporal noise 6–8. No blur/unsharp.

## Gates (color-profile.json)
black point ≤ 3.6 · contrast ≥ 66.6 · accent families ≤ 2 · accent share 0.7–16 % · mid chroma ≥ 14.8.

## Mood → palette family
- Gain / rally / launch: cool jade or acid green neon on violet-warm black; pool in cool teal-navy. [ig-DfEBI1SFOQS, inference]
- Loss / crash / selloff: ember red-orange glow rising from the bottom edge on near-black, amber core. [ig-De3FtvaIx4u]
- Scandal / tension: magenta-red on cold blue-black, counter only in the loss beat. [inference]
- Product / price reveal, chaptered facts: one pastel hue per fact on the light-canvas variant, hue-matched swatch pills, hero object keeps full chroma. [ig-DfTc6X5qyPJ]
- Neutral explainer / paper: warm bone ground (L ~89, chroma ≤ 5), one ink accent. [ig-DfTc6X5qyPJ]

## Palette library (invented from these lessons)
- Phosphor Room (amd-google-epyc-rally): jade neon, warm-black, teal pool, cool-white type.
- Furnace Floor: near-black, rim ember red, core amber glow low-left; type bone-white; counter a single cold cyan streak ≤ 3 %.
- Sorbet Ledger: three-step pastel run (apricot, sage, lilac), ground gradient light-top, one charcoal type colour, black opener flash; one hue per fact.
- Paper Ink: bone paper, ink-navy type, one signal-orange rule line ≤ 2 %.
- Violet Pit: violet-neutral black, magenta-red accent, cold navy pool; scandal beats.

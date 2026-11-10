# COLOR — house colour taste (v0, first pass, ≤ 40 lines)
Measured, not yet from tagged-reference learning. Source: ig-DfEBI1SFOQS (reference) vs amd-google-epyc-rally section 1 (ours). Relationships only — never copy hexes.

## What the reference does that we don't
- Ground is a dark ROOM, not a fill: 72 % of pixels ≤ L*1 (black point 0.0) yet the rest is a graded falloff (warm umber #2d2924-ish shadows, 16 %). Ours: two flat blue-graphite fills (#121722 53 %, #0d0f17 36 %), no gradient. Rule: ≥ 70 % true black-ish AND a visible light pool/falloff; never one flat fill. [ig-DfEBI1SFOQS]
- Split-tone is deliberate: shadows warm (a* +0.6, b* +0.4, mids chroma 21), highlights cool and yellow-green (a* −7, b* +15); overall temperature b* +12. Ours is flat (temp +0.8, highlights a −7 b +3, shadows b −6). Rule: warm shadows, cool highlights, overall b* +4…+12. [ig-DfEBI1SFOQS]
- Type is tinted and emissive: cool-white (#d1e9e7 family, L 91) never pure #fff; hero words carry colour + glow. Ours: flat #f6fafb. Rule: no flat white; cool-white gradient + soft glow on the hero, warm-white on tags. [ig-DfEBI1SFOQS]
- ONE accent owns ~1.5 % of pixels (neon 0.7 %) with bloom; second family (blue 13 % of accents) only as chromatic fringe. Ours 0.9 % and no bloom, so it reads as a flat sticker. Rule: accent 1–2 % of frame, always blooming, never filled flat. [ig-DfEBI1SFOQS]
- Texture: grain, moiré and screen-glow on every frame; ours is clean vector. Rule: temporal grain noise ≈ 6–8 + vignette PI/5 at encode. [ig-DfEBI1SFOQS]

## Numbers to hold (our own targets)
- Black point L* p2 ≤ 6; darkness 78–90 %; contrast ≥ 75.
- Accent share 1–5 % total (neon ≥ 0.6 %); ≤ 2 families; counter only in the loss beat.
- Grade chain: colorbalance rs +.03 bs −.02 / rh −.03 bh +.05, S-curve with black fixed at 0, contrast ~1.07, sat ~1.10, vignette PI/5, noise 7 (fine, temporal). Keep type crisp: no blur, no unsharp above 0.5.
- Hook ground must differ from the previous reel's accent hue and light-pool position (T44).

## Mood → family (to extend)
- Gain/rally: cool jade or acid green on warm-black. Loss/crash: ember coral on the same ground. Scandal/tension: magenta-red on cold blue-black. [ig-DfEBI1SFOQS, inference]

## Palette library (invented from the lessons)
- Phosphor Room (amd-google-epyc-rally): #35F5A0 on warm-black with #10202A pool; cool-white #E6F4F6 type.

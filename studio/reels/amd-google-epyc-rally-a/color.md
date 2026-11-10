# amd-google-epyc-rally — colour
Idea: a dark room with one cool light pool, warm in the shadows, where only EUV violet glows (the ultraviolet light chips are printed with); ember coral shows up only for the −17% crash.

- Accent #B07CFF (hi #EFE4FF, deep #5A2BD6): "+13.3%", the stake word's emissive fill, caption emphasis. ≤ 5 % of frame, always with bloom.
- Counter #FF5A3C: the −17.3% crash and nothing else; never in the hook.
- Ground: radial light pool #10202A (upper-left third, ~55 % radius) → #0B0D10 → #070504 corners. Real falloff, never flat.
- Type: lavender-white #EEE8FA (lit by the UV lamp) for hero/primary, warm-white #F5EADC for tags and secondary (#8E9AA0 sub). Contrast on ground ≥ 12:1.
- Grade: warm shadows (rs +.03 bs −.02), cool highlights (rh −.03 bh +.05), S-curve with black held at 0, contrast 1.07, sat 1.10, vignette PI/5, temporal grain 7. Blacks stay true (p2 ≤ 6).
- Draws on: relationships measured on ig-DfEBI1SFOQS (79 % darkness, black pt 0, warm shadow / cool highlight, one lime accent ~1.5 % with bloom, 0.7 % neon, grain). Hue, hexes and layout are our own (violet, not lime).
- Differs from previous reels: first colorist-graded reel; no earlier color.md to repeat. Departs from the flat blue-graphite + pure-white-type + mint look of this reel's first render.

## For the director
Ground (CSS, replaces flat fill):
- background: radial-gradient(ellipse 70% 55% at 30% 28%, #10202A 0%, #0B0D10 55%, #070504 100%); add a 2nd faint warm bounce: radial-gradient(ellipse 50% 35% at 80% 90%, rgba(120,70,40,.10), transparent). Slow drift (±2 % position) so the light breathes.
- Hook light pool follows the impact: on each slam, pool brightens #10202A → #17323F for 3 frames.

Hero word (gradient text, emissive):
- background: linear-gradient(180deg, #F2FFF8 0%, #35F5A0 45%, #0E9A68 100%); -webkit-background-clip:text; color:transparent.
- Bloom: filter: drop-shadow(0 0 6px rgba(53,245,160,.85)) drop-shadow(0 0 22px rgba(53,245,160,.55)) drop-shadow(0 0 60px rgba(14,154,104,.45)).
- Neutral hero word ("AMD", "GOOGLE"): linear-gradient(180deg,#FFFFFF 0%,#E6F4F6 55%,#B9D6DC 100%) + drop-shadow(0 0 18px rgba(170,220,235,.35)) (cool glow); tags in #F5EADC (warm) so warm/cool alternate.
- Never pure #FFFFFF flat; never an outline in a third colour.

Impact frames (1–3 frames only):
- Chromatic offset: duplicate the word, red channel copy at translateX(-6px) #FF5A3C mix-blend-mode:screen at .7 opacity, blue copy at translateX(+6px) #3C8CFF at .6; settle to 0 over 4 frames.
- Flash: 1 frame of rgba(201,255,230,.18) over the whole frame on the slam, then back.
- Box/outline lines: 2px #35F5A0 at .9 with the same bloom, not white.

Texture:
- Fine noise/moiré: repeating-linear-gradient(0deg, rgba(255,255,255,.025) 0 1px, transparent 1px 3px) over the ground only (not over type); the encode grain (noise 7) is already in grade_vf, don't add a second grain.
- Crash beat: swap the accent for #FF5A3C with the same bloom recipe (rgba(255,90,60,…)); light pool shifts to #2A1510 for that beat only.

## grade_vf revision (2026-11-10, after learning ig-DfTc6X5qyPJ / ig-De3FtvaIx4u)
Tokens untouched. Grade only: black point 0.12→0.10 knee (0.06 out), shadow cast moved from blue-warm to slight violet-neutral (red curve −0.01 at 0.15, bs −0.01) to match the references' #0e0d12/#110f12 blacks, highlights bh 0.05→0.02 and rh −0.03→−0.01 so type reads near-neutral cool-white rather than blue. Why: both dark references hold near-neutral highlights (a −3…−2.6, b +1…+5) and violet-neutral near-black; jade accent stays untouched.

## Revision v3 (2026-11-10)
Jade measured 0.648 colour similarity to the rejected LithoHook (same story, same mint family). New direction: extend the learned "one emissive accent on a warm-dark room" relationship into violet — a hue no reference and no earlier reel used. Signal: semiconductors are printed with ultraviolet light; JUMPED is that light bursting out of the vitrine. Green-for-gain is carried by the + sign and the word, not the hue.

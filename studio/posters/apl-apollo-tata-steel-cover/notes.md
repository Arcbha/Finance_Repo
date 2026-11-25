# apl-apollo-tata-steel-cover · replicate · carousel-cover (slide 1 of apl-apollo-tata-steel)

## Brief
Editor 2026-11-25: replicate `reference.png` (red-gold ground, red-lit hand from the lower left, index finger tracing a glowing
arrow, faint bars, sentence-case headline top-left with one bold word, small brand mark bottom-centre). One change: the arrow
rises, then turns sharply DOWN (arrowhead down, lower right), the light trail following the whole path. "Same red golden palette
and arrow colour." Big bold text that drives the context. Price against price: ₹2,100 vs the market price at a stated cutoff.

## Reference sampled (PIL, 226×285 px, 4:5; fractions of width W / height H)
| element | measured |
|---|---|
| ground, top-left corner | #9A0008–#A10007 (deep crimson) |
| ground, top-right corner | #E83918 → hot orange-gold glow toward the arrow tip |
| ground, mid-left / bottom-left | #930007 / #7F000B (darkest edge, vignette lower-left) |
| ground, bottom-centre / bottom-right | #B40005 / #D40008 |
| ground behind the headline (x 0.17–0.45 W) | #B50006–#C33E (white on it ≈ 6.5–7:1) |
| arrowhead / tip core | #F5F4F3 (white-hot core) → #EBD083 (pale gold) |
| arrow glow halo, upper right | #F2E6CB core, #ED9C49–#E97832 falloff |
| light trail along the shaft | gold #E9A04A → orange #E8501F fading to red toward the lower left |
| faint bars (right, behind the arrow) | #E9671E–#E97826 on #E84014: ~6 % lighter than the ground, soft-edged |
| hand | lit side #9F0003, shadow side #390005–#550001 (red-keyed, no skin tone), gold rim on the finger edge facing the arrow |
| headline ink | white (anti-aliased to ~#E29B95 at this size), weights ~500 + bold ~700 on "lead" |
| headline box | x 0.168–0.451 W, y 0.123–0.249 H; 3 lines; line pitch ≈ 0.060 W; x-height ≈ 0.035 W |
| type face class | geometric grotesque (Poppins-class), sentence case, normal tracking |
| brand mark | x 0.46–0.56 W, y 0.78–0.85 H, white, ~0.10 W wide |
| arrow path | starts off the left edge ~0.65 H, crosses behind the knuckles, tip at (0.87 W, 0.22 H); arrowhead ≈ 0.10 W, open chevron, stroke ≈ 0.02 W |
| hand | fist with index raised, enters from the lower left, finger axis ≈ 35° right of vertical, fingertip ≈ (0.72 W, 0.28 H), hand spans x 0.30–0.75 W, y 0.40–0.75 H |

## Deliberate deviations from the reference
- Type size: the cover rule needs ≥ 120 px; the reference's line pitch is ≈ 65 px on 1080. Ours: 132 px, 5 lines (editor: "big bold text").
- The ground behind the headline must be darker than the reference's (≈ 6.5:1 there) to reach contrast ≥ 7.
- Brand mark: no image mark exists in the repo (engine/brand.json is a text wordmark), and the carousel already overlays
  "Rupee Mechanics" in the top bar of slide 1 and "Swipe →" in the bottom 92 px. A second wordmark would be own chrome (audit).
  The reference's bottom-centre mark slot stays empty; Swipe → takes its role.

## Facts (two sources each; from studio/carousels/apl-apollo-tata-steel/notes.md)
| on poster | value | source 1 | source 2 |
|---|---|---|---|
| ₹2,100 | Tata Steel's price a share for the promoter's 26.38% | Tube & Pipe India (filing detail) | CNBC 23 Nov · BusinessToday 23 + 25 Nov |
| ₹1,478 | APL Apollo, 12:00 IST Wed 25 Nov | NSE feed, Yahoo APLAPOLLO.NS 1-min ₹1,478.10 | BSE, Yahoo APLAPOLLO.BO 1-min ₹1,478.65 |
| "crashed" | ₹2,121.60 (Fri 20 Nov close) → ₹1,478 = −30.3% | NSE bhavcopy | Yahoo APLAPOLLO.NS |
News source never named or shown.

## Taste (replicate mode: the reference is the one taste source)
- The reference sets layout, light, type and palette. Grammar kept: one light source (the arrow tip), the hand as a red silhouette
  keyed by that light, the type cool and white in the dark corner opposite the glow.

## Concepts (poster.json concepts[])
1. Summit and drop (chosen): the arrow rises under the hand, peaks at the fingertip, snaps down to a down-pointing head at the
   lower right. One change carries the story; the still shows the crash.
2. Finger follows the fall: rejected, changes the hand's pose.
3. Two price tags on the path: rejected, two focal points.

## Headline (as it will read)
```
Tata Steel
pays ₹2,100.
APL Apollo
**crashed to**
**₹1,478.**
NSE, Wed 25 Nov, 12 PM      (small, data-t="credit" + data-cite)
```

## Photo
"Finger-counting to 5 from pointer.png", panel "1" (fist, index raised), Justinkunimune, CC0,
https://commons.wikimedia.org/wiki/File:Finger-counting_to_5_from_pointer.png. Fetched as the 3840 px thumbnail from
thumb.wikimedia.org (upload.wikimedia.org was rate-limiting, 429); panel cropped to assets/hand.png (0,0,730,1108 of 3840×1108),
the printed numeral erased from the mask. Re-lit by recipes/red_key_hand.py: rotated 34° clockwise about the fingertip, zoom 0.98,
own luminance mapped hand_shadow → hand_lit, warm highlights (orange) near the arrow peak, gold rim on the edges facing it, wrist
faded into the ground. Credit travels to the carousel caption (poster.json credits[]).

## Build
Layers: recipes/red_ground.py (gradient + corner/extra glows + faint bars + headline darkening polygon at #A10007) ·
recipes/red_key_hand.py · recipes/light_trail.py (emitted light, mix-blend-mode: screen; dims inside the headline zone).
Type: General Sans 500/700 132 px, line-height 1, cap top 176; stamp Inter 500 30 px, type2, data-t="credit".
Contrast (white on the composite under the glyphs, 9 px dilation): worst 7.01, p99 7.67, median 8.34.

## Loops (side-by-side vs reference.png each time)
1. First pass: text box ran into the top 110 px band → cap top 150 → 176; trail too thin and white → hue-preserving tone map, gold shaft.
2. Ground glows washed the ends of "crashed to" (5.3:1) → darkening applied after every glow, trail light dimmed inside the headline; per-line boxes left a stepped shadow → one blurred polygon.
3. Hand too small, vertical and flat orange → zoom 0.72 → 0.98, rotate 22° → 34° (enters from the lower left like the reference), darker floor away from the light, warm highlight stop; ground brightened bottom-right, bars and streaks raised.
4. The rise cut across the curled fingers → path re-routed 15–25 px above the knuckle line (measured from the hand alpha) and onto a 30° approach to the tip, so the finger and line meet only at the peak.

## Differences left vs the reference (deliberate or open)
- Type is ~3.4× the reference's size and takes the top 60 % (cover rule ≥ 120 px; editor "big bold text"), so the hand sits lower and smaller than the reference's mid-frame hand.
- Headline ground is darker crimson than the reference's (≥ 7:1 needs ≤ #A10007 under the letters); the hot zone lives top-right and around the peak only.
- No forearm: the CC0 photo stops at the wrist; the wrist dissolves into the lower-left shadow instead of a long lit forearm.
- No bottom-centre mark (carousel chrome carries the brand).

## New move
light-trail-arrow that reverses: the light rises along the knuckles to the fingertip, then plunges to a down-pointing head.

## Lessons
- (proposed) White type on a glowing ground: measure contrast on the composite (ground + light layers), under the glyphs only; darken the headline zone AFTER every glow, with one blurred polygon (per-line boxes leave a stepped shadow).
- (proposed) Light layers as emission on black + mix-blend-mode: screen; a hue-preserving tone map keeps gold gold (a per-channel one turns it pink-white).
- (proposed) A line a hand "traces" must clear the knuckles (measure the cutout's top edge) and meet the finger at ≥ 25°, or it reads as drawn on the skin.
- (proposed) Commons 429 on upload.wikimedia.org: the same file at a standard width from thumb.wikimedia.org still downloads.

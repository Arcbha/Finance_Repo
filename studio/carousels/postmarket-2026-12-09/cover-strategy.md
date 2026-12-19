# postmarket-2026-12-09 · cover strategy (poster-artist + colorist, Opus)

**News in one line:** the Nifty closed flat (+0.11%, gave back 26,041.85), but underneath the market had already chosen sides before the Fed: IT and PSU banks up more than 1.3%, realty and FMCG down.

## Cover line (both options)

- **Claim:** `Nifty stood still. Underneath, the money split.` (7 words, 2 groups)
- **Tension word:** `split` (secondary: `still`; the claim's whole idea is the contrast between them)
- **Date label:** exactly `9 December · Close`, kicker size, colour `soft` 5A4A55 (option a on blush; option c on the pale wall), set clear of the headline, at least one cap-height of air between them
- **Type:** display ≥ 120 px cap (aim 150–170 px for `split`), one display face, ≤ 12 words. Top 110 px and bottom 92 px kept empty for the wordmark and `Swipe →`
- **3-second test:** subject (Nifty) ✓ · claim ✓ · tension (still vs split) ✓ · one focal point ✓ · pulls to slide 2 (which split?) ✓ → 5/5
- **Swipe (E-092, no plate):** `chromeColors.swipe` = ink **1B2A26** on option a (blush corner) · blush **FBE7EB** on option c (deep pine water corner). Both bottom-right corners are briefed calm.
- **Not used (freshness):** E218, headline top-left over art at the foot, giant numeral beside the headline, keycaps, dashboard grids, inset document panels, cartoon faces, dawn/dusk/night/sun, midnight clock.

**Studio's pick:** **a** (built on the editor's bookmark, reimagine). c is finished to the same floor.

---

## Option a · same-art · "The level scale" (reimagine of bookmark 20261128-191440-shots-24)

- **Reference:** `bookmarks/20261128-191440-shots-24/01.jpg` (copied as `studio/posters/postmarket-2026-12-09-cover/assets/ref-a-shots-24.jpg` by Sol for the Seedream ref). The editor's note: "Something related to US news item like Fed". Taken, bent: the Fed is tonight's reason, but the hero is the market's response, not the Fed building.
- **Mode:** `reimagine`. **Kept:** the medium (glossy, high-end 3D render), a white sculpted monument shot from a low three-quarter angle as the single hero, thick bevelled extruded ribbon bands bursting from behind it in two colours, satin sheen, deep gaps between bands. **Fresh:** the Capitol and the flag become a white marble beam balance, dead level; the ribbons no longer radiate as one flag, they **split**: a jade bundle sweeps up and away to the upper right, a raspberry bundle plunges down and away to the lower left. No flag, no lettering, no US colours.
- **Subject:** a classical white marble beam balance on a short fluted plaster pedestal, its beam exactly horizontal and both pans level and empty. The level beam is the flat Nifty; the ribbons behind it are the money moving.
- **Framing:** 4:5, balance in the upper-centre (beam at about 36% from top, pedestal foot at about 58%). Jade ribbons exit the frame top-right (staying right of centre, below the 110 px chrome zone); raspberry ribbons exit at mid-left, diving down the left edge only to about 72% height.
- **Camera:** low three-quarter angle, 50 mm feel, slight upward look at the balance, locked off.
- **Light:** soft high-key studio light from the upper left, gentle ambient occlusion, satin highlights on the ribbon bevels, a soft contact shadow under the pedestal. No coloured light shafts, no glow.
- **Texture:** polished marble with faint veining, matte plaster, satin ribbon lacquer, fine film grain.
- **Motifs:** level beam, two empty pans, two ribbon bundles moving in opposite directions. Nothing else.
- **Type:** the claim sits in the **lower third**, left-aligned at x 72, over calm, flat blush ground below the pedestal (about 62–90% height): `Nifty stood still.` in one line, `Underneath, the money split.` in two lines with `split` the largest word. The date label sits **above the balance at top-centre** under the chrome zone (y ≈ 130), centred. The bottom-right corner (last 260 × 160 px) is plain blush for `Swipe →`. The ribbons must not cross the type block or the swipe corner.
- **Calm needed:** about 38% of the frame (the lower third plus the swipe corner) is flat blush with only the pedestal's soft shadow.
- **Better than the obvious:** the obvious cover draws a flat line with two arrows. Here the flat line is a real object (a level balance) and the split is real matter tearing past it in opposite directions: the still/split tension in one picture with no chart.
- **Seedream (paste into `python3 engine/seedream.py cover option-a --prompt "…" --ref studio/posters/postmarket-2026-12-09-cover/assets/ref-a-shots-24.jpg`):**

  > Glossy high-end 3D render in the visual language of the reference: a single white sculpted monument shot from a low three-quarter angle with thick bevelled extruded ribbon bands bursting from behind it. Replace the domed building with a classical white marble beam balance on a short fluted white plaster pedestal; the beam is perfectly horizontal and both empty brass-free white marble pans hang exactly level. Behind the balance the ribbons split into two bundles: thick satin jade-green ribbons (0E8F6A) sweep upward and out of the frame to the upper right, thick satin raspberry ribbons (E2365F) plunge downward and out of the frame along the left edge, in opposite directions. Pale blush-rose seamless background (FBE7EB), soft high-key studio light from the upper left, gentle ambient occlusion, soft contact shadow under the pedestal, faint marble veining, fine film grain. Balance in the upper centre, the lower third of the frame plain calm blush ground, the bottom-right corner empty. Portrait 4:5. No flag, no building, no people, no navy, no violet, no amber, no orange, no sunset, no glow, no lettering, no numbers, no logos.

- **Motion (`poster.json motion`):**
  - `action`: "The two ribbon bundles ripple and undulate along their length in a steady wave, the jade bundle flowing upward and the raspberry bundle flowing downward, like satin banners in a constant breeze, and both pans of the balance sway a hair and settle back to level."
  - `still`: "The background, the pedestal, the beam's pivot and the floor shadow; the camera is locked."
  - `loop`: `cycle`
  - Type block and swipe sit over the still blush lower third, off the ribbons.
- **coverTest draft:** `mode: reimagine` · `artMedium: 3D render` · `base: studio/posters/postmarket-2026-12-09-cover/assets/ref-a-shots-24.jpg` (shown in lineage.jpg) · `language {medium: "glossy 3D white monument + two-colour extruded ribbons", kept: "low hero angle, white sculpted monument, bevelled ribbon bands, satin sheen", fresh: "Capitol → level marble balance; one radiating flag → two bundles splitting apart"}` · `world {place: "a blush studio plinth", number: "+0.11% as a dead-level beam", props: "jade ribbons up (IT, PSU banks), raspberry ribbons down (realty, FMCG)", headline: claim}` · `story.mode: metaphor` · `artwork {offered: 127, looked: "20261128-191440-shots-24, 20261128-191440-shots-01, 20261128-191440-shots-42", chose: "20261128-191440-shots-24", why: "its white monument + two-colour ribbon burst can hold a still object and a split in one frame; shots-01 (two hot sectors) is used; shots-42's dancing figure would read as a party, not a split"}`.

---

## Option c · wild · "Over and under" (split-level underwater photograph)

- **Subject:** a split-level (over-under) photograph through a flat, glassy waterline. Above: a mirror-still surface and a pale blush-plastered harbour wall, nothing moving. Below: clear deep water where two schools of silver fish swim in opposite directions: a bright school rising toward the surface to the upper right, a darker school sinking away to the lower left.
- **Framing:** 4:5, waterline dead level at about 36% from the top, the frame's horizontal axis. Above it the wall fills the top band (calm, for the first line). The rising school sits just under the surface at centre-right (about 40–55% height); the sinking school sits at centre-left, angled down (about 55–72% height).
- **Camera:** dome-port over-under shot at water level, 16–20 mm wide, lens dead level, locked off. Thin meniscus line, real droplets at the edge of the dome (subtle).
- **Light:** soft overcast daylight above; below, natural caustics on the rising school near the surface, the water falling off to deep pine below. No sun disc, no sky.
- **Texture:** real photographic grain, slight lens softness at the corners, scale glints, suspended particles.
- **Motifs:** flat waterline, still wall, two opposite schools. Nothing else.
- **Type:** `Nifty stood still.` set in **ink 1B2A26** on the still blush wall above the waterline (about 14–30% height), left-aligned, with the date label right-aligned on the same wall above it (y ≈ 130). `Underneath, the money split.` set in **blush FBE7EB** below the waterline in the **lower-left** over calm deep pine water (about 76–90% height), with `split` the biggest word. The sinking school must stay above 72% height so the lower band is clear. Bottom-right corner is calm deep water for `Swipe →` in blush.
- **Calm needed:** the wall band above the waterline (about 25% of the frame) and the deep lower band (about 22%).
- **Wild because:** no post has used an over-under photograph, and the claim is literally the photograph: still on top, split underneath. The headline is physically cut by the waterline, and the type reads differently above and below it.
- **Better than the obvious:** the obvious "split market" cover is a cracked chart or a red-green split screen. Here the split is alive (two schools choosing different directions), and the stillness is just as visible (a mirror waterline).
- **Seedream (paste into `python3 engine/seedream.py cover option-c --prompt "…"`, no ref):**

  > Split-level over-under documentary photograph taken with a dome port at water level, the frame divided by a perfectly flat, glassy waterline at about one third from the top. Above the waterline: a mirror-still water surface and a smooth pale blush-rose plastered harbour wall (FBE7EB) in soft overcast daylight, nothing moving, no sky visible. Below the waterline: clear deep water graded from jade green (0E8F6A) just under the surface to deep pine green (0B3A2C) at the bottom, natural caustics near the surface. Two schools of small silver fish swim in opposite directions: one bright school just under the surface at centre-right rising toward the upper right, one darker school at centre-left sinking down toward the lower left with a faint raspberry (E2365F) glint on their scales. The bottom quarter of the frame is calm empty deep water. Real lens, 18 mm, fine grain, suspended particles, subtle droplets on the dome edge. Portrait 4:5. No sun, no sky glow, no blue-violet, no amber, no people, no boats, no lettering, no numbers, no logos.

- **Motion (`poster.json motion`):**
  - `action`: "The two schools of fish swim in place as living shoals, the upper school drifting up and to the right and the lower school drifting down and to the left, then both easing back, while the waterline ripples gently and the caustics shimmer over the upper school."
  - `still`: "The harbour wall, the line of the water's edge on the wall and the empty deep water at the bottom; the camera is locked."
  - `loop`: `pingpong`
  - Type sits on the still wall and in the empty bottom band, off both schools.
- **coverTest draft:** `mode: own` · `artMedium: photograph` · `artwork.taste {from: ["20261128-191440-shots-24", "20261207-172447-shots-12"], took: "shots-24: the composition (one still hero, matter moving away from it in two opposite colours); shots-12 (its FunRun poster panel): a real landscape photograph carrying one bold idea, with heavy type set on the photo's own calm band"}` · `world {place: "a harbour, over and under the waterline", number: "+0.11% as a mirror-flat waterline", props: "the rising school (IT, PSU banks), the sinking school (realty, FMCG)", headline: claim}` · `story.mode: metaphor` · `from: story`.

---

## Palette (colorist, both color.json files written, gate PASS)

`blush-board-jade-raspberry-split` · seeds p0016, p0456, p0541 (reshaped)

| token | hex | role |
|---|---|---|
| blush | FBE7EB | main light ground (cover a, slides 2, 6, 8) |
| blush2 | F3D6DD | second light (slide 3, panels) |
| mint | DDF1E4 | cool light board (slides 4, 7) |
| pine | 0B3A2C | the only dark ground (slide 5), deep water in c |
| ink | 1B2A26 | type on light grounds, swipe on a |
| soft / soft_dark | 5A4A55 / C9B8C0 | secondary type on light / on pine |
| plaster | F7F4F1 | the marble and plaster in the art |
| raspberry / rasp_text / rasp_hi | E2365F / B8234A / FF7A98 | the side that fell (art, big / small on light / on pine) |
| jade / jade_text / jade_hi | 0E8F6A / 0A7356 / 3FD8A6 | the side that rose (art, big / small on light / on pine) |

Rhythm: cover · blush · blush2 picture · mint · **pine** · blush · mint · blush picture follow (no E218 alternation, no solid follow card).

## Downstream series (Sol builds after the editor's pick; one artist, one series)

The chosen option sets the medium for every art slide: **a** → glossy 3D white plaster/marble objects + jade/raspberry satin ribbons on blush; **c** → over-under / underwater photography of the same harbour and fish. Data slides use the house type and the two split colours only.

| # | slot | brief |
|---|---|---|
| 2 | data · the close | Blush board, a calm table layout: Nifty 25,963.35 +0.11%, Sensex 84,512.45 +0.13%, Bank Nifty 64,295.95 +0.22%, VIX 14.43 flat; the intraday high 26,041.85 as the one marker the close gave back. `artFact`: the give-back from 26,041.85. Not the giant numeral beside a headline. |
| 3 | signature-follow · why it moved | The cover's world in a new pose (`coverEcho`). **a:** the same marble balance seen from above at a steep top-down angle, the two ribbon bundles now laid flat on the blush floor running apart from the pedestal like two roads, one labelled by copy as the rate-sensitive buyers, one as the sellers; text on the calm upper half. **c:** the camera dips fully underwater: the rising school seen from below against the bright surface, the sinking school a shadow below; text in the deep calm band. Footer "Follow The Rupee Magazine …" (post's own line, `follow.py check`) in rasp_text (a) / jade_hi (c), no arrow. `artFact`: the market split before the Fed. |
| 4 | data · sectors | Mint board, a diverging bar layout centred on zero: IT +1.41, PSU Bank +1.36 (jade) · Realty −1.24, FMCG −0.83 (raspberry), one line each on the rate logic. Data fills ≥ half the slide. |
| 5 | wild · NIIT Learning +20% | Pine ground, the only dark slide. **a:** a single white plaster stair of 20 steps in raking light with a jade ribbon running up and stopping at a closed plaster gate at the top (the upper circuit; the board only meets 11 Dec). **c:** one fish leaping clean out of the water at the surface, frozen mid-air (the 20% lock), the rest still below. Blush type, +20% in jade_hi. |
| 6 | explainer · stocks in news | Blush, a six-line dispatch list (not slide 2's layout): Eternal +6.05, Quick Heal about +15, Ola Electric +8.2, Aurionpro about +2, HUDCO about +2 (rises in jade_text), Sky Gold −2.3 (rasp_text). One small cut-out art per line is optional; no inset documents. |
| 7 | proof · closing | Mint: the FII −₹10,230 Cr shown as one big block, ≈₹10,153 Cr of it the GQG Adani Power block (art: **a** one marble block nearly the whole stack; **c** one large fish shape among a few small ones), rupee 92.53 flat, Brent just above $90, Fed 12:30 AM IST Thu in soft. |
| 8 | follow | Blush, solo follow slide with its own words, picture art from the cover's world (a: the empty level balance close up; c: the still waterline alone). No solid colour card, no arrow. |

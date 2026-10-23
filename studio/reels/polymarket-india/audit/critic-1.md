# critic 1/2 · polymarket-india · FIX · 5 blockers

Preview on estimated timings (the stamp is ignored). The machine audit is clean: no ✗ in style.txt.

## Per shot (0-based)
| # | shot | time | same material | same calm | one subject |
|---|---|---|---|---|---|
| 0 | PocketMarket | 0–4.0 | ✓ The phone sits on violet haze bokeh. It uses Inter with ember accents. | ✓ The sequence is a tap, then the pay row, then the shutter and lock. | ✓ The phone is the only subject. No hand is shown, so it floats. |
| 1 | HeadlineProof | 4.0–7.2 | ✓ The Mint card sits in the beams. | ✓ | ✓ The caption "withheld in India." is unreadable during the ember-red strike at 5.9 s (blocker 1). |
| 2 | FloodlitBowl · lit | 7.2–10.1 | ✓ It is dark, lit and hazy. | ✓ | ✓ The screen is the only subject, but the drama never lands (blocker 2). |
| 3 | BreakerPanel (+ Wankhede 10.1–13.3) | 13.3–20.9 | ✗ The panel is flat and evenly lit in mid violet-grey for 7.6 s. It does not visibly lose light as the breakers trip. | ✓ The trips land on their words. | ✗ The labels use three type sizes ("Polymarket" small, "Money games" in two big lines, "69A" big), and a row of dashes sits under the caption. |
| 4 | RollerShutters (+ Coplan cameo) | 20.9–28.1 | ✓ | ✗ The whip is followed by a cameo blur over both gates. | ✗ The cameo covers the left-gate beat for its whole length (leftOn 22.13, leftTag 23.43, cameo 21.39–23.78). The twist's proof "India not on its own block list" never reads. |
| 5 | FloodlitBowl · dark | 28.1–31.9 | ✓ | ✓ The pull is a single move. | ✓ The phones-in-the-stands constellation does not read: it shows as a few dim dots in the bottom corners. |
| 6 | EndBrand | 31.9– | ✓ | ✓ | ✓ |

## T17 (NETFLIX.md), row by row
- **Ground ✓:** a violet night world with haze, beams and motes. It is not beige.
- **Light ✗:** BreakerPanel is the evenly lit stretch, 13.3–20.9 s. This is where the 21% of slide seconds comes from.
- **Colour ✓:** violet with ember accents. Δ to ai-credit-spreads is 31, its closest reel.
- **Frame ✓:** the reel moves from a phone close-up to a wide bowl to two gates to a full photo.
- **Signature ✗:** I would not pause on it.
  - The towers die between 9.5 and 10.0 s, and B-roll covers the bowl 0.6 s later.
  - "Bank by bank" reads as one blink.
  - Both appearances centre the same screen card at the same scale.
  - The phones in the stands, which are the people in this story, are invisible.
- **Subtitle ✗:** "sodium" is an Inter semibold line about 48 px tall, with an Instrument Serif italic accent and a hairline rule. That is a plain line with a decoration, and it is the same look as ai-credit-spreads' floorlight caption. The halo, the cast shadow and the filament warm-up are not visible. The ember-red first stage is illegible muted ("withheld in India" at 5.9 s).
- **Story ✓:** stake, then twist ("Kalshi did"), then the question. The payoff is rhetorical: "which Indian rule protects it?" over "LIVE OUTSIDE INDIA". It closes the hook's "offshore" (note, not a blocker).
- **People ✗:** there is one face (Coplan). The Indian users are never seen: no phones in the stands, and the B-roll on "Users slip in" shows a Washington DC bar door.

## T15/T16 · Hook and stakes
- **Frame 0 ✓:** the phone is already drifting at frame 0.
- **Stake by 0.5 s ✓:** a cricket market with Yes/No, "Bet on cricket offshore?", and "Pay with USDC" at 1.3 s.
- **Re-hook ✓:** the shutter and lock at 2.6–3.5 s, then the focus pull to the white headline at 4.03 s, which is a real change of scale and value.
- **Payoff:** closes the question by implication (note).
- **Legal ✓:** "slip in on VPNs" is reportage with no how-to. Nothing tells the viewer to bet or use a VPN. No buy/sell call.

## T9–T14
- **T9 ✓:** FloodlitBowl appears twice for 6.7 s, not adjacent.
- **T10 ✓:** the reel mixes proof, comparison, signature and B-roll. A price/graph is not applicable, since the story is unlisted.
- **T9b:** see Subtitle above.
- **T11 ✓:** punch, punch, whip, pull, plus monotone steps. Nothing zooms in and back out.
- **T12 ✓:** 0.88 reveals/s, in sense groups.
- **T13 ✓:** both players appear, Polymarket and Kalshi.
- **T14 ✓:** all photos are upright.
- **T8 ✗:** the pop-up-bar photo shows an open door on "Users slip in". It illustrates the "slip in" metaphor, and the venue is a US bar, not anything about Indian users (blocker 5).

## Viewer
- **3 s:** yes, the shutter drops.
- **10 s:** yes, the lights go out.
- **Swipe moment:** about 14–20 s, the flat breaker panel after the photo.
- **Stagnation:** the reel is fresh by idea, with no stale cards. The caption, however, looks like the last reel's (blocker 1).

## Fixes
- SHOT: caption-sodium · (a) make it title design: set the key phrase at about 2× the current size, lit by the floodlight colour, with the halo and cast shadow actually visible behind and below it, and layered into the scene (behind the screen or the pitch where it can be); (b) start the strike at amber, not ember red, so every stage is ≥ 4.5:1 on violet and on photos; (c) drop the hairline rule and the serif-accent formula, which repeat ai-credit-spreads · because T17 subtitle row / P13 caption look ≠ previous reel / legible muted
- shot 2 (FloodlitBowl) · hold it dark longer: broll[0].at → "word:bets-0.1", shot 3 (BreakerPanel) anchors.in → "word:bets-0.1", broll[0].out → "word:Since+0.2" · plus SHOT: FloodlitBowl · (a) kill the four banks one by one across "site … went … dark" instead of all at once; (b) make the phones in the stands a readable constellation (hundreds of lit screens, brighter in the dark phase); (c) on the return, the pull must travel through the stands, not just re-centre the same screen card · because T17 signature + people rows (you'd pause on it)
- shot 4 (RollerShutters) · broll[1].out → "word:blocked-0.05", anchors.leftOn → "word:blocked+0.15" (leftTag stays "word:itself") · because the cameo blurs the whole left-gate beat and the twist's proof never reads (one subject). If B-roll share drops under 20%, extend broll[1].at to "word:But+0.1".
- SHOT: BreakerPanel · (a) the room must actually lose light with each trip: by the 4th trip only the pilot lamps and labels are lit, in deep shadow; (b) one label size for every "big" (set "Polymarket" at the same size as "69A"; and set "Money games" on one line at that size); (c) remove the dashed row under the caption band · because T17 light row (evenly lit mid-grey 13.3–20.9 s) / one subject
- DIRECTOR: replace broll[2] (photo-popup.jpg, a Washington DC bar door on "Users slip in on VPNs and USDC") with a real Indian scene: fans' phones lit in a stadium's stands at night (`engine/assets.py --photo "cricket fans phone lights stadium India night"`). It shows the users plainly and sets up the dark-bowl-with-phones return · because T8 (the photo illustrates the "slip in" metaphor) / T17 people row

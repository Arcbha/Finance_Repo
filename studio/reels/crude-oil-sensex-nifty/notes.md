# crude-oil-sensex-nifty — director notes

## Idea (3 lines)
- Angle: India's market is priced 3,000 km away — Brent near $109 through one choked strait, and the next trigger is a US vote (3 Nov); since 31 Aug Brent +23%, Nifty −5%.
- Visual idea: a maritime-traffic world — the reel sits on a nautical chart (sea-chart background), the subtitles ride an AIS ship track (caption-ais), and the story's map is the Strait of Hormuz.
- Signature (shotlist.signature = HormuzStrait, 2 appearances ≈ 2.8 s + 5.9 s): a drawn chart of the strait; an AIS convoy, a red barrier closes the neck and the convoy queues under red heat (on "choked"); it RETURNS on "if Hormuz reopens": the barrier parts, the queue streams out, the heat cools to blue on "cool". Never explained in words (T8).

## Techniques (cards: x-2112030785037594624 "Subtitle play 1", x-2111713640881778688)
- Camera punch / pull per phrase (Subtitle play 1) → captions.camera phrase at low levels + 4 moves (push, whip, punch, pull) — T3, T4, P9.
- Small lead-in + big italic serif word, used once as an accent ("pays") — T3, T10 (house styles only as accents).
- Hairline chart frame with + marks / dot field over glow (isaacedits) → the sea-chart graticule with + marks and isobaths — F1 calm surfaces, P13 new background.

## Line → shot plan (estimate timings)
| Line | Shot | Kind |
|---|---|---|
| Brent: $109 a barrel. | OpeningFigure oversize, figures:BRENT (108.82) | price |
| India pays for every drop. | B-roll full: Indian petrol pump | B-roll |
| A US–Iran standoff has choked Hormuz. | HormuzStrait choke (signature #1) | signature |
| Since August, Brent is up 23%. The Nifty, down 5%. | Scissors (reel-local slope chart, both rebased to 100 on 31 Aug) | price / benchmark comparison |
| Dearer oil hits the rupee, and airline and paint margins. | B-roll pair: rupee notes, airliner | B-roll |
| Next trigger: the US vote on 3 November. | HeadlineProof (Mint headline, "US election" highlight, tags US midterms · 3 Nov) | news |
| JM Financial: if Hormuz reopens, crude could cool. | HormuzStrait open (signature return) | signature |
| Until then, Dalal Street watches the strait. | B-roll full: BSE building → EndBrand | B-roll |
Mix (estimate 32.1 s): B-roll ≈ 8.8 s (27%, 4 photos, none twice) · signature ≈ 8.7 s · price+comparison ≈ 8.5 s · news ≈ 4.3 s.
Captions: caption-ais on all 11 cues (critic 1: no house overrides); variety inside ais — track dotted/dashed/hairline per cue, heavier wake under gain/loss words.

## Data (every spoken number)
- 109 → figures BRENT 108.82: ICE Brent Dec-26 settlement 21 Oct 2026 (ice.com marketId 6018421) = Yahoo BZZ26.NYM 108.82.
- 23 → prices BZ=F (Brent Dec-26) 88.37 (31 Aug) → 108.82 (21 Oct) = +23.14%; ICE and Yahoo agree on both ends.
- 5 → prices ^NSEI 24,080.40 (31 Aug) → 22,811.35 (21 Oct) = −5.27%; Yahoo ^NSEI and NSE archives (ind_close_all_DDMMYYYY.csv) agree exactly.
- 3 November → figures MIDTERMS: Mint + https://en.wikipedia.org/wiki/2026_United_States_elections
- "sharpest monthly decline in September" not spoken as a number (cut for length); Yahoo shows Nifty −6.06% in Sep.
- JM Financial's "$80 Brent" is Mint-only (no second source found) → not spoken; the line says "crude could cool".

## Reel-local code (learner: promote if published)
shots/HormuzStrait.js · shots/Scissors.js · shots/sea-chart.js (E.background) · shots/ais.js (E.capStyle).

## Assets
Headline: Mint article (assets.py --article; the screenshot fallback includes the AI hero image the editor banned — don't use it).
Photos (Flickr, chosen by the director): pump = flickr.com/photos/surajram/3181748892 (queue at a Chennai fuel station, night) · rupee = flickr.com/photos/joegoaukextra3/31731480716 (fanned current-series ₹500 notes) · airline = flickr.com/photos/sri_at72/30738818914 (IndiGo-style A320 head-on at the gate) · bse = flickr.com/photos/mrfriendly/1260301956 (BSE tower, portrait). Sources in assets/sources.json.

## Script v2 (stakes) — 2026-10-22, T15/T16 (v1 kept as script-v1.md)
- Stake: **Fear** (with a thriller turn). The viewer's own money first — "Own a Nifty fund? Down 5% since August." — then the re-hook twist at ≈4.1 s: the pressure sits at a strait, the relief may hang on a *US vote*. Question: what has to happen for my Nifty fund to stop falling? Payoff closes it with SMC Global's attributed view (pressure stays until crude retreats) and hands back one thing to watch: Brent. No buy/sell call.
- Why: most retail viewers don't hold crude, they hold Nifty funds/SIPs; the 5% fall is theirs, and the twist (a foreign vote decides an Indian portfolio) is the surprise that keeps them to 30 s. v1 opened on Brent's price — information, not stake.
- New spoken claims, all attributed, no new numbers: JM Financial "3 November elections could become a decisive catalyst"; "if the Republican Party loses control of Congress … a quicker diplomatic settlement"; SMC Global (Seema Srivastava) "Indian markets could remain under sustained pressure until crude oil prices retreat" — Mint, screenshots 03–04. Numbers unchanged: 5 (^NSEI −5.27%), 23 (Brent Dec-26 +23.14%), $109 (108.82), 3 November — all in prices.json.
- Sectors dropped (airline/paint margins) → no T13 players beat needed; rupee line dropped too (length).
- Rejected hooks: (1) "Your SIP is paying for a war in the Gulf" — strong fear, but HOOKS.md's own example and overclaims (SIP inflows actually *support* the market per SMC). (2) "One US vote could move your portfolio" (thriller-first) — puts the twist before the stake; the 5% loss is the harder, verified fact.
- Visuals: shotlist anchors (pays, choked, Hormuz, cool, strait …) were written for v1 and are not re-derived here; "pays", "rupee", "margins", "cool" no longer exist in the script.

# amd-google-epyc-rally — notes (storyteller, Phase A, 2026-11-10)

Source article: read from the editor's screenshots 01–05 (the outlet's page was not fetched; its URL is not in meta.json and search didn't index it). Every fact below is re-sourced from a primary + an independent source; the outlet is never named or shown (T36).

## Brief
- STAKE: AMD sits inside every Nasdaq 100 fund an Indian investor can buy; Monday's close put it up 13% on one Google decision.
- QUESTION: Google makes its own AI chips, so why did Google's news send AMD up 13%?
- ANGLE: contrast + stakes.
- LENS: "AMD rallies on a Google Cloud deal" (everyone) → the company that builds its own AI chips still needed AMD's CPU to run them, so AMD gets paid whoever's AI chip wins (ours).
- LAST LINE (written first): "Whoever's AI chip wins, AMD wants to be inside the machine." It loops into line 1 ("AMD is in your Nasdaq fund"): inside the machine → inside your fund. The row-1 box closes round the row of machines in the last frame.
- AUDIENCE: a 27-year-old in Pune with a Nasdaq 100 fund-of-fund SIP who thinks "AI chips" means Nvidia.
- CTA: "Did you know your fund owns AMD? Comment yes or no." (a fact question, so no buy/sell call; it echoes line 1).

## Three hooks (kept: A)
- **A, kept:** "AMD is in your Nasdaq fund. It just jumped 13%." AMD is named at 0.35 s (on screen from frame 0) and "your" comes at 0.99 s (the word YOUR is on screen by 0.5 s). The stake word JUMPED takes the one whole-word impact at 2.87 s, and "+13.3%" lands whole at 3.48 s. Every impact is ≤ 3 words: AMD · YOUR · NASDAQ 100 FUND · JUMPED · +13.3%. It works muted and needs no context.
- B: "Google makes its own AI chips. It still paid AMD." The sharpest contrast, but the viewer's money isn't in it, AMD only lands at ~2 s, and "paid" claims more than we know (the deal value isn't public). Used as the second frames instead, re-worded to "picked".
- C: "Own a Nasdaq fund? AMD just made you money." The stake comes fast, but "made you money" depends on each viewer's entry date (we can't verify it), it reads like a pitch, and AMD only arrives at ~1.2 s.

## Hook and second-frames windows (estimated timings, 48.36 s total, voice 0.35–46.16 s)
| window | AV row | script line | est. time | impacts on screen (≤ 3 words each) |
|---|---|---|---|---|
| HOOK 0–~3.5 s | 1 | "AMD is in your Nasdaq fund." | 0.35–2.06 s | "AMD" from frame 0 · "YOUR" on "your" 0.99 s (on screen by 0.5 s) · "NASDAQ 100 FUND" 1.32–2.06 s |
| HOOK | 2 | "It just jumped 13%." | 2.35–4.53 s (beat ends 5.07) | "JUMPED" whole-word impact on "jumped" at 2.87 s · "+13.3%" lands whole at 3.48 s and reads/holds until 5.07 s ("MONDAY CLOSE") |
| SECOND FRAMES ~3.5–9 s | 3 | "Google makes its own AI chips," | 5.19–7.20 s | "GOOGLE" at 5.19 s · "OWN AI CHIPS" on "own" at 6.30 s |
| SECOND FRAMES | 4 | "but it still picked AMD." | 7.57–9.09 s (beat ends 9.70) | "BUT" at 7.57 s · "PICKED AMD" at 8.41 s · tag "GOOGLE CLOUD TPU 8tx" |
Note: all the hook impacts land by 3.48 s. The voice finishes "thirteen percent" at 4.53 s, so 3.5–5.07 s is the number's read and hold, and the second frames' first impact comes at 5.19 s. Row 5 ("That's because chips like Google's…") starts at 9.82 s, after the window.

## Beat chain (BUT / THEREFORE)
1. AMD is in your Nasdaq fund, and it just jumped 13%. **BUT**
2. Google makes its own AI chips, and it still picked AMD. **THEREFORE (because)**
3. Chips like Google's need a regular processor, a CPU, to feed them data. **THEREFORE**
4. AMD says it does that job at more than ten cloud giants and AI labs, whatever chips they use. **BUT**
5. Last Thursday, in a chip sell-off, AMD crashed 17%. **THEREFORE**
6. By Monday's close, all of it was back. **BUT**
7. How much is the deal worth? AMD hasn't put a number on it. **THEREFORE**
8. Whoever's AI chip wins, AMD wants to be inside the machine. (Then the CTA, which loops to line 1.)
"but" turns: 3 spoken, plus 1 "because". Zero "and then".

## Facts — every spoken / on-screen figure, two sources each
| claim (screen / voice) | value | source 1 | source 2 |
|---|---|---|---|
| "+13.3%" / "jumped 13%" — Monday close vs Friday close | 449.04 → 508.58 = +13.26 % (computed) | Nasdaq.com api (historical + info: +13.26%, marketStatus Closed) | Yahoo Finance chart API AMD (449.04 → 508.58) |
| "−17.3%" / "crashed 17%" — Thursday 5 Nov close vs Wed 4 Nov | 488.78 → 404.40 = −17.26 % | Nasdaq.com historical | Yahoo Finance chart API |
| "By Monday's close, it was all back" | Mon close 508.58 ≥ Wed close 488.78 | Nasdaq.com historical | Yahoo Finance chart API |
| "MONDAY CLOSE · $508.58" | 508.58 | Nasdaq.com | Yahoo Finance |
| "in a chip sell-off" (5 Nov) | Qualcomm −~14 %, Arm −~15 % on the day; Nvidia, Intel fell | fxleaders.com 2026-11-05 "Semiconductor stocks plunge as AMD drops 17%…" | 247wallst.com 2026-11-05 "AMD tumbles 13%, NVIDIA slides 7% … chip stocks; Intel sinks 8%" (intraday) |
| "AMD is in your Nasdaq 100 fund" | AMD is a Nasdaq-100 member | Nasdaq.com api quote/AMD/info `isNasdaq100: true` + list-type/nasdaq100 (101 rows, AMD listed) | Motilal Oswal Nasdaq 100 ETF portfolio (fund house site): Advanced Micro Devices Inc, 4.19 % of NAV, 30 Sep 2026; tracks the NASDAQ-100 (weight NOT shown or spoken) |
| "Google makes its own AI chips" (TPUs) | Google Cloud TPU = Google's own accelerator | AMD release 9 Nov 2026 (newsroom.amd.com/news/amd-epyc-expands-leadership-foundation-ai/) | convergedigest.com 9 Nov 2026 ("pairs Google's custom AI accelerators with fifth-generation AMD EPYC host processors") |
| "it still picked AMD" / tag "GOOGLE CLOUD TPU 8tx" | 5th-gen EPYC power the host infrastructure of Google Cloud TPU 8tx | AMD release 9 Nov 2026 | convergedigest.com 9 Nov 2026; also marketscreener.com 9 Nov 10:55 EST; cryptobriefing.com |
| "chips like Google's need a regular processor, a CPU, to feed them data" | EPYC handles workload orchestration, data preparation and communication with the TPUs | AMD release | convergedigest.com ("EPYC hosts handle workload orchestration, data preparation and communications with TPU accelerators") |
| "10+" / "AMD says … more than ten cloud giants and AI labs, whatever chips they use" — AMD's claim, said as "AMD says", tag "AMD'S CLAIM" | "host CPU of choice for more than 10 leading hyperscalers and frontier AI labs", spanning GPUs and custom AI accelerator ASICs | AMD release (primary) | cryptobriefing.com 9 Nov ("preferred CPU host across more than ten hyperscalers and AI labs … even when a customer uses another company's accelerator"); marketscreener.com (attributes "more than 10" to AMD) |
| "AMD hasn't put a number on it" / "DEAL VALUE: ?" | the release discloses no deal value | AMD release (no financial terms) | cryptobriefing.com (financial impact "depends on how widely Google deploys"); marketscreener.com (no figure) |
| Benchmark (unspoken): Nasdaq-100 Monday | 26,989.99 → 27,907.63 = +3.40 % (AMD +13.26 % = a stock move, not just the market) | Nasdaq.com NDX info/historical | Yahoo ^NDX |
| Benchmark (unspoken): Nasdaq-100 Thursday | 28,437.17 → 26,629.81 = −6.36 % | Nasdaq.com | Yahoo ^NDX |
All closes agree to the cent across both sources (NDX 9 Nov: 27,907.62 on Nasdaq historical vs 27,907.63 on info/Yahoo, a 0.00004 % gap). prices.json holds the points, checks and computed figures.

## Reconciling 12 % / 12.5 % / ~5 % / 13.26 % (from the data)
- Friday 6 Nov close $449.04. Monday's open was $473.39 (+5.4 %): that's the "~5 %" the studio's other reel pulled early in the session.
- The source updated at 10:24 PM IST (11:54 ET), when the day's high so far was "$504.80" (+12.4 % vs $449.04, which the source rounds to 12.5 %). Its headline rounds that to 12 %. We couldn't check the $504.80 intraday print (we pulled no intraday bars), and it isn't used.
- Session high $515.18 (+14.7 %, both sources, intraday: not on screen). **Close $508.58 = +13.26 %**: the only Monday figure on screen ("+13.3%", tag MONDAY CLOSE), and it's said as "13%".

## Assets
- `assets/logo-amd.svg` / `.png`: https://upload.wikimedia.org/wikipedia/commons/7/7c/AMD_Logo.svg (Wikimedia Commons, PD-textlogo, trademarked), via engine/assets.py.
- No Google Cloud logo: the script uses the word GOOGLE as kinetic type. The director can fetch it if the shot list wants a mark in row 4 or 8 (no third-party marks on the end card).
- No photos needed for the hook. The source's hero image is AI-generated and is never used.

## Every-time checklist
- [x] LENS written (common → ours)
- [x] Last line written first; shareable alone; loops to line 1 (inside the machine ↔ in your fund; the box framing repeats)
- [x] Beats one per line with BUT / THEREFORE; zero "and then"; 3 "but" turns
- [x] Jagged edge: sentence lengths 6·4·11·14·18·10·7·8·7·11·7·4 — one builder of 18, never 3 alike (script_check ✓)
- [x] Voice-note test: plain Indian English, "you / your", no listicle, no journalese
- [x] Hook names the subject (AMD) and the stake (your Nasdaq fund) in one listen; frame 0 shows AMD going into the fund box
- [x] Full spoken sentences; one ≤ 4-word punch ("It just jumped 13%.")
- [x] Stakes (T15), 3 proof beats (the CPU role · 10+ claim · crash-and-back), two-source facts, AMD's claim attributed, no buy/sell call
- [x] One CTA grown from line 1 (a fact question)

## Self-score
| criterion | 1–5 |
|---|---|
| Hook: would a muted thumb stop in 1 s? | 4 (AMD + YOUR on screen by 1 s; the number lands at 3.5 s) |
| Stake: the viewer's money, said plainly | 4 |
| Specific: every line has this story's noun or number | 5 |
| Flow: each line earns the next | 4 |
| Spoken: voice note to a friend | 4 |
| Dance: BUT / THEREFORE | 5 |
| Rhythm: jagged, one long builder | 4 |
| Lens: a category of one | 5 |
| Last line: shareable alone, loops to line 1 | 4 |
| Slop-free | 4 |
| Payoff closes the QUESTION | 4 (why Google needs AMD is answered in the proof; the payoff turns it into AMD's position, and the open question of what the deal is worth is said honestly) |
| One natural CTA | 4 |

## Assumptions / single-source items
- The voice says "Nasdaq fund" while the caption and screen say "Nasdaq 100" (alias `{Nasdaq 100|Nasdaq}`). This saves ~0.5 s so the hook lands by 3.5 s. Every Nasdaq fund sold in India that tracks the Nasdaq-100 holds AMD; we name no particular fund.
- "AMD crashed 17%" is the close-to-close move (−17.26 %). The sell-off's cause varies by outlet (AI-regulation fears after the midterms, data-centre spending, peers' guidance), so the voice says only "in a chip sell-off".
- "The trigger" (that the Google news drove Monday's move) is implicit in the script: "It just jumped 13%. Google makes its own AI chips, but it still picked AMD." Two outlets tie the move to the announcement (cryptobriefing.com 9 Nov, and the source article itself, notes only), and AMD's +13.26 % vs the Nasdaq-100's +3.40 % backs it. Part of the day was the wider rebound; we don't claim the deal explains all of the 13 %.
- The full AMD release text couldn't be quoted verbatim (globenewswire 403; read via newsroom.amd.com summary). No quote is used in the script.
- LRS / GIFT City access isn't in the script (no figure needed). The stake is carried by the Nasdaq-100 fund holding.

## Director — Phase B, section 1 · VARIANT A "THE CRUCIBLE" (2026-11-10)
Move pool for A: macro-snap · extruded-type · perspective-type · blur-smear · glyph-mask-transition · letter-dropout + never-tried (mechanical press, molten material). Colour: color.json "Sodium furnace" (render.py applies grade_vf).
- ANGLE: your Nasdaq 100 fund holds AMD; AMD just ran hot (+13.3%) because Google, which casts its own AI chips, still put AMD's CPU beside them.
- VISUAL IDEA: a foundry. The fund is a crucible whose wall is cast from the words NASDAQ 100 FUND; AMD is the metal standing in it. The rally is heat: words exist as cold iron and ignite when spoken; JUMPED stands up out of the molten pool; the figure's "+" is the door into Google's cold side of the hall, where AMD's ingot is pressed into the socket beside Google's chip.
- SIGNATURE: `CrucibleHook` (the ring of type round the molten pool). Return planned for rows 15–16: the row of machines as a row of crucibles, each with its own accelerator, AMD's ingot glowing in every one (build after sign-off).

### Three hook concepts (moves declared {leader, impact, ground, exit, type})
1. **THE CRUCIBLE (kept).** leader = macro snap out of AMD's white-hot M, then heat (words ignite from iron; nothing travels) · impact = JUMPED stands up out of the molten pool while its true 3D depth extrudes 0 → 18 layers · ground = furnace hall, amber heat-bloom from the bottom edge, crucible ring of type in perspective · exit = glyph mask through the "+" of +13.3% · type = Anton cast as metal, true z-depth, smear ghosts. Families: macro-snap, extruded-type, perspective-type, blur-smear, glyph-mask-transition (+ molten material, never tried).
2. **THE PRESS** (never-tried: mechanical). leader = a hydraulic ram's shadow descending, words forged flat under it · impact = the ram forges JUMPED out of the AMD billet · ground = forge floor with guide rails · exit = the ram lifts and the plate is the next scene · type = flattened, re-extruded metal. Dropped: a press hitting type reads as the registered `stamp` family (LithoHook's flood stamp), and the composition centres on the ram.
3. **THERMAL** (never-tried: thermal camera). leader = AMD seen through a heat camera, cold to hot as the stock rises · impact = JUMPED saturates the sensor · ground = thermal noise field · exit = sensor wipe · type = flat lettering ramped along a heat scale. Dropped: a heat-scale palette is multi-hue (breaks one accent family / the colorist's palette), and the type stays flat (no depth).

### Build → peak → release (estimated clock)
- 0.00–0.38 macro snap-out (6x motion blur) · 0.35 heat kick on "AMD" · 0.16–0.56 AMD's depth extrudes · 0.55–0.92 crucible lip and molten pool form; ring letters show as dark iron
- 0.99 YOUR smears in top-left (perspective, white-hot → cream) · 1.32 NASDAQ · 1.56 100 · 1.78 FUND ignite on the ring; the ring settles
- 2.35–2.83 BUILD: heat steps at gaps .13/.11/.09/.08/.07, accelerating push, AMD trembles
- 2.83 PEAK: JUMPED stands up from the pool (0.16 s), depth extrudes (0.12 s); AMD thrown top right glowing (ingot state 2); the crucible sinks and the camera follows down
- 3.50 +13.3% lands whole lower right (smears in from the right; no ghost copies, T7) · 3.74 MONDAY CLOSE · 4.07 re-heat on "percent" · slow push centred on the "+"
- 4.77–5.13 EXIT: the "+" opens in ln-space with a powder-blue edge; the hook scales into it
- Second frames: 5.19 GOOGLE stands up (cold powder-blue, smear) · 5.65 TPU slab stands up, GOOGLE re-frames · 6.30/6.56/6.75 OWN · AI · CHIPS smear in (uneven gaps) · 7.53–7.72 the claim's letters drop out at uneven offsets, BUT lands · 8.02 BUT leaves, an empty CPU socket stands up facing the chip · 8.41 PICKED · 8.87 the AMD ingot is pressed into the socket (ingot state 3), heat reaches the chip's facing edge · 9.09 tag GOOGLE CLOUD TPU 8tx
- Layout: never the centred stack. Before the peak the ring of type wraps AMD and YOUR hangs top left; after it AMD (small, hot) is top right, JUMPED leans back from a near left edge, +13.3% sits right-aligned lower right.

### Asset list 0–9.82 s (data-asset)
furnace-hall, amd-ingot (repeatable: cast cream → thrown hot → pressed into the socket), crucible-lip, molten-pool, your-type, nasdaq-type, hundred-type, fund-type, jumped-type, gain-figure, monday-tag, google-type, tpu-chip, own-type, ai-type, chips-type, but-type, cpu-socket, picked-type, tpu-tag. Longest wait for a new one: ~0.6 s.

### Files
shots/furnace.js (world: background `furnace-hall`, caption `caption-ingot` (hidden in section 1; the big type is the subtitle there), heat clock, true-3D type helper, the "+" door geometry) · shots/CrucibleHook.js · shots/SocketPick.js. VitrineHook / GlassPick / room.js were removed from this variant (the originals are still in studio/reels/amd-google-epyc-rally). Rows 5–18 are stand-ins (StatCard ×2 + EndBrand).
- Colour note: the hook novelty gate grades the stills, and the grade pushes saturated amber into orange, which reads like ig-DfEBI1SFOQS's palette. So the warm ramp sits on the yellow side of the accent (#FFC23A / #FFD27A faces, #F0A820 at the base) with #FFB020 kept for the ends. Stills novelty went from 0.601 to 0.515.

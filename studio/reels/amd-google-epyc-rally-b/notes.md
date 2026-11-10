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

## Director — Phase B, section 1 (rebuild 2026-11-10, after the editor rejected LithoHook/TpuPick: "repeat of the neon dot")
- ANGLE: your Nasdaq 100 fund owns AMD, and AMD just jumped 13% because Google, which builds its own AI chips, still picked AMD.
- VISUAL IDEA: THE VITRINE. AMD is on show inside a museum glass case labelled YOUR NASDAQ 100 FUND, in a dark gallery lit by one key lamp. The rally is the case failing to hold it: AMD swells, the glass cracks, the case bursts toward the lens and AMD leaps out. A word exists only once the lamp's light reaches it, so there is no travelling dot, particle or wire anywhere.
- SIGNATURE: `GlassPick`. The burst glass re-forms into an empty vitrine beside Google's glass chip and the AMD mark drops in as it lights up jade. It returns at rows 15–16 as the row of machines, each with its own vitrine (to build after sign-off).
- Hook move set (T44), compared with SplatHook (nvidia) and the rejected LithoHook: leader = a swinging key lamp lights each word into being (was a comet / a pulse) · impact = the vitrine bursts into 26 true-3D pieces, light pours out, JUMPED arrives from in front of the lens with a chromatic split and heat shimmer (was a splat / a flood stamp) · ground = a dark gallery: lamp pool, warm corners, polished floor reflections, depth of field (was halftone / PCB) · exit = a foreground glass-shard wipe, no flash frame (was a 3.8x slam + white flash / a whip + mint flash) · type = Anton lit like metal (cool-white gradient + bloom), the stake word emissive jade, warm-white etched labels (was flat white / a printed hot edge).
- Build → peak → release: calm lit reveal + etching (0–2.35 s) → pressure: AMD swells on an accelerating curve, the camera pushes, cracks at gaps that shrink from 0.105 to 0.032 s (2.35–2.83 s) → PEAK: the burst + JUMPED (2.83–2.95 s) → the figure condenses out of the light (3.50 s) → release: glass drifting through depth, rays turning, a slow 3 % push (3.6–4.8 s).
- Fixes 1–4: BUT lands only after GOOGLE and the line have fully receded (gone by 7.55 s, BUT at 7.565 s), and no strike line · one peak on JUMPED / +13.3% · AMD is 664–692 px wide (61–64 % of the frame), JUMPED ~810 px, +13.3% ~780 px · no chapter chips or subtitles in section 1 (the `lit-glass` caption is hidden until row 5).
- Asset list 0–9.82 s (data-assets): gallery-room, amd-type, glass-case, your-type, nasdaq-type, fund-type, fracture-lines, glass-shards, light-burst, jumped-type, gain-figure, monday-tag, google-type, glass-chip, own-type, ai-type, chips-type, but-type, tpu-tag, picked-type, logo-amd, light-bridge. The longest wait for a new one is ~0.9 s. The repeatable asset is `glass-case`: vitrine (state 1) → burst glass (state 2) → re-formed beside Google's chip with the AMD mark inside, lit jade (state 3). Later rows label it CPU, copy it into a row and close the loop.
- Theme: `ember` as the engine base (ledger: noir was used 2 reels ago); the colours come from color.json through reel-local CSS, and the background is `gallery-pool`.
- Reel-local files: shots/room.js (background, camera, lamp, lit-type helpers, `lit-glass` caption), shots/VitrineHook.js, shots/GlassPick.js. The old LithoHook/TpuPick/board.js are backed up outside the repo.
- Rows 5–18 are stand-ins (StatCard ×2 + EndBrand) until the editor signs off section 1.

## Director — variant B, section 1 (2026-11-10): "Datasheet on bone paper" (colour: color.md)
Old VitrineHook / GlassPick / room.js are retired in this variant (files removed from shots/; the originals live in studio/reels/amd-google-epyc-rally/shots/).

### Three hook concepts (moves declared {leader, impact, ground, exit, type})
1. **POP-UP FACTSHEET — kept.** (paper fold, cut and tear + typographic architecture: both on the never-tried list.) Your fund is a heavy bone-paper factsheet. AMD unfolds flat out of a crease, YOUR opens from a vertical crease, NASDAQ | 100 | FUND opens as an accordion strip, and the cobalt hairline registration crosses become the corners of a box round AMD. On "It just" the camera drops toward the desk: the sheet becomes a pop-up book spread with a standing back page and a gutter, and the box tightens in shrinking steps. On "jumped" the die-cut JUMPED stands up off the page, leaving its letter-shaped hole and casting a real shadow, and cobalt ink wicks up its paper letters. On "thirteen" +13.3% stands up nearer the lens and takes the cobalt (JUMPED dries to ink). Exit: navy ink soaks through the sheet from the figure's foot, a light-to-dark swap, and GOOGLE opens on the navy stock.
   {leader: a crease opens: every word unfolds out of a fold in the sheet · impact: pop-up rise + capillary ink wick · ground: bone paper fibre, hairline spec grid, registration crosses, a standing back page and gutter · exit: ink soak-through, light to dark · type: Anton die-cut paper letters, ink-navy, stake word wicks cobalt}
2. **BLOTTER (ink in water).** AMD is written in clear water on blotting paper and a drop of cobalt finds the letters; JUMPED blooms along the fibres; exit: the blotter lifts and shows a mirror image. Dropped: the bloom impact reads as the forbidden splat-spray / LithoHook flood family, and water-led type can't be read at 0.5 s.
3. **SPEC-SHEET MORPH (morphing letterforms + bbox).** A datasheet measures AMD with a bbox and dimension lines; on "jumped" the letterforms re-cut themselves taller, step by step. Dropped: no glyph outlines to interpolate in DOM (it risks a T7 glitch), and a measured box with no physical event reads as an infographic (T46).
Survivor: 1. No registered move family in any slot (registry: travelling-light, wire-board, stamp, splat-spray, zoom-slam, flash-cut, dot-ground, letter-build, whip, glass, shatter, light-sweep). No reference motif. The composition is depth zig-zag, not the centred stack: AMD lies flat on the far page, JUMPED stands mid-depth across the frame, +13.3% stands nearest at right, and MONDAY CLOSE is a tent card at front left.

### Angle · visual idea · signature (3 lines)
- ANGLE: your Nasdaq 100 fund owns AMD, and AMD just jumped 13% because Google, which builds its own AI chips, still picked AMD.
- VISUAL IDEA: the fund is a paper factsheet. The rally is AMD's page becoming a pop-up: the news literally stands up off the sheet. Google's own-chip story is a navy sheet that tears to show AMD's bone sheet underneath.
- SIGNATURE: `FoldoutHook`, the pop-up spread (back page, gutter, standing die-cut words with holes and shadows). It returns at rows 15–16 as a pop-up row of machines (to build after sign-off).

### Second frames (TornPick, 4.62–9.82 s)
The ink soak (4.62–5.10) leaves navy stock. GOOGLE opens like a card toward the lens (5.19). Hairline grid + bone registration crosses on "makes". The OWN | AI | CHIPS accordion (6.30 / 6.56 / 6.75). A hairline TPU package drawing (package, die, pins, 16 cores) draws in, and the box (the repeatable asset `spec-box`: state 1 = the fund round AMD, state 2 = Google's own chip) snaps round it. On "but" the navy sheet TEARS (a white fibre core shows on the torn edges): the GOOGLE half leaves up, the chip half drops away, and the bone sheet beneath shows BUT in cobalt, the same chip now inked, PICKED (8.41) and the AMD mark (8.87, AMD red: the reel's one proof-mark). The box jumps from the chip to the AMD mark (state 3, "picked"). Tag GOOGLE CLOUD TPU 8tx, then a hairline dimension line from the AMD mark to the chip hands off to row 5 (the CPU feeding the chip).

### Asset list 0–9.82 s (data-asset)
desk, paper-sheet, amd-type, crease, reg-cross ×4, spec-grid, your-type, spec-box, strip-nasdaq, strip-100, strip-fund, back-page, gutter, diecut-jumped, jumped-hole, jumped-popup, popup-shadow, gain-popup, gain-hole, monday-tent, gain-rule, ink-soak, navy-sheet, google-type, own-panel, ai-panel, chips-panel, tpu-drawing, tpu-cores, tear-top, tear-bottom, bone-sheet, but-type, picked-type, logo-amd, tpu-tag, dim-line. That is 30+ in 9.8 s; the longest wait for a new one is under 0.7 s.
Repeatable: `spec-box` (fund box round AMD → tightens and gives way on "jumped" → round Google's chip → jumps onto the AMD mark).

### Pacing / transitions intent
Hook events at uneven gaps (0.04–0.25 s in the build and 0.3–0.5 s in the read), one release hold after +13.3% (3.7–4.6 s) with live shadows, ink drying and a camera creep. The curves: crease opens = expo-out E.bez(.16,1,.3,1) · pop-up rise = E.eBack (the reel's one overshoot) · ink wick = quint-out E.bez(.22,1,.36,1) · tilt = accelerating E.bez(.6,0,1,.5) into the peak · opacity E.bez(.4,0,.2,1) at about half the position time · exits E.bez(.5,0,.8,.4). Linear only for the ambient drift.

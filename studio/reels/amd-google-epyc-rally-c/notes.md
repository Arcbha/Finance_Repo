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

## Director — Phase B, section 1 · VARIANT C "THE FUND BELT" (2026-11-10)
Move pool for this variant: prop-carrier · conveyor-plates · collage-burst · sparkle-sticker · stutter-cut · never-tried (mask reveal through a photo of the story, split-screen collision, scale journeys, UI-as-world). Colour: color.json "Petrol server-hall fog" (#12384A/#0C2431/#07141D ground, #E8F4F1 type, #FF4F9A only on JUMPED / +13.3% / the picked package's heat, #FFD84A held back for the loss later).

### 3 hook concepts (declared moves; families checked against hook-registry.json + hook-motifs.json)
1. **THE FUND BELT (kept).** Your Nasdaq 100 fund is a factory conveyor belt of chip packages in a fogged server hall; AMD is one package on it. Frame 0: the belt is already running, giant AMD across the top, partly hidden behind the belt line. On "AMD" the belt brakes and the AMD package glides into place; YOUR lands on it as a die-cut sticker; NASDAQ 100 · FUND slide along the belt's front rail. "It just" = stutter steps (the belt lurches at shrinking gaps, the package heats pink). "jumped" = the package leaps off the belt and its chiplets erupt as a collage burst of die cards while JUMPED springs whole out of the belt's top edge; "+13.3%" springs out of the same edge, whole; MONDAY CLOSE rides on the hovering package. Exit: the belt surges and carries the hook off; the next item riding in is Google.
   moves {leader: conveyor belt + sticker props (conveyor-plates, prop-carrier, sparkle-sticker) · impact: chiplet collage burst (collage-burst) · ground: petrol server-hall fog (new family) · exit: belt surge, lateral slide (conveyor-plates) · type: Anton hidden behind the belt, sticker props, stutter steps (stutter-cut) · layout: belt low on a tilt, AMD top, package hovers right, figure spans the belt line}.
2. **SPLIT COLLISION.** Two half-frames from frame 0, YOUR FUND above and AMD below, sliding against each other until "jumped" rams AMD up through the seam. Never-tried family, but Google isn't in the hook line (it arrives at 5.2 s), so the top half would carry no story for 3.5 s, and the halves read as two tiles (T43: not a tile). Kept as the second frames' BUT → PICKED move instead.
3. **UI-AS-WORLD: THE HOLDINGS SCREEN.** Frame 0 is a phone's fund-holdings list, giant; we fall into the AMD row, the row tears loose on "jumped". Never-tried family, but a list of rows is an infographic in all but name (T46), and it needs an app chrome the story doesn't own. Dropped.
Kept 1: it is a single physical world (the belt) that carries hook → second frames → later rows (the row of machines in rows 15–16 is the same belt), the repeatable object is real (the AMD EPYC package: on the belt with YOUR → leaps with +13.3% → picked beside Google's TPU), and none of its families is in the registry (travelling-light, splat, zoom-slam, flash, wire-board, dot-ground, letter-build, stamp, whip, glass, shatter, light-sweep are absent).

### Angle · visual idea · signature (3 lines)
- ANGLE: your Nasdaq 100 fund carries AMD, and AMD just jumped 13% because Google, which builds its own AI chips, still picked AMD's CPU.
- VISUAL IDEA: THE FUND BELT. The fund is a conveyor of chip packages in a petrol-fog server hall; the story happens to one package on it (it leaps, it gets picked onto Google's belt).
- SIGNATURE: `PickBelt`: split-screen belts collide on "picked", AMD's package slots in beside Google's TPU, and AMD returns with Lisa Su (holding the chip) seen through its letters. Returns at rows 15–16 as the full belt of machines (after sign-off).

### Section-1 shots (reel-local: shots/belt.js world · BeltHook · PickBelt; VitrineHook / GlassPick / room.js removed from this variant)
| window | shot | what lands (word) |
|---|---|---|
| 0–4.80 | BeltHook | belt running at frame 0, AMD type (company @0) · AMD package glides in ("AMD") · YOUR sticker ("in"/"your") · NASDAQ 100 / FUND rail label ("Nasdaq", "fund") · stutter build ("It just") · leap + chiplet burst + JUMPED ("jumped") · +13.3% whole + MONDAY CLOSE sticker ("thirteen") · release, belt crawls ("percent") |
| 4.80–9.82 | PickBelt | belt surge hand-off · Sundar Pichai plate + GOOGLE ("Google") · TPU packages drop onto the belt on "own"/"AI"/"chips" with OWN AI CHIPS on the rail · split-screen: AMD's belt rolls in below, BUT at the seam ("but", after GOOGLE recedes) · the package is lifted across the seam and slots beside the TPU, halves collide ("picked") · AMD with Lisa Su seen through the letters + GOOGLE CLOUD TPU 8tx tag ("AMD") |
Asset list (data-asset): fog-hall, fund-belt, chip-package (generic holdings), amd-package (repeatable), amd-type, your-sticker, rail-nasdaq, rail-fund, chiplet-card ×7 (burst), jumped-type, gain-figure, monday-sticker, pink-bloom, google-plate (Pichai photo), google-type, tpu-package ×3, rail-own/ai/chips, amd-belt, seam-but, picked-type, photo-type-amd (Lisa Su), tpu-tag. Longest wait for a new asset < 1 s.
No subtitles in section 1 (the big type is the subtitle, T29); the signature subtitle `rail-label` starts at row 5.

### Assets (variant C)
- logo-amd.svg/png: Wikimedia Commons AMD_Logo.svg (PD-textlogo) via engine/assets.py.
- logo-google.svg/png: Wikimedia Commons (PD-textlogo, Google LLC) via engine/assets.py; shown mono pale on the TPU lids.
- photo-lisa-su.jpg: AMD corporate press gallery, https://www.amd.com/content/dam/amd/en/images/photography/corporate/lisa-su/gallery/2321130-lisa-su-holding-chip.jpg (Lisa Su holding a chip; seen through the AMD letters).
- photo-sundar-pichai.jpg: Wikidata Q3503829 P18 "Sundar Pichai - 2023 (cropped).jpg", https://commons.wikimedia.org/wiki/File:Sundar_Pichai_-_2023_(cropped).jpg (assets.py --person; re-runs were rate-limited, the first fetch is the file).
- EPYC press render rejected by assets.py (1200×675 < 1200 px short side); the EPYC and TPU packages are drawn in code instead.
- Rows 5–18 stay StatCard ×2 + EndBrand stand-ins until the editor signs off section 1.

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

## Director — Phase B, section 1, version c (2026-11-10): design language collage-zine
- ANGLE: your Nasdaq-100 fund owns AMD, and AMD just jumped 13% because Google, which makes its own AI chips, still picked AMD.
- VISUAL IDEA: a riso zine paste-up. AMD is in your fund, so the fund is a paper envelope pasted on a teal riso sheet beside Lisa Su's hand-cut riso print. The rally is the sheet tearing: on "jumped" the lower half rips away with the envelope and labels on it, and the word that was underneath shows through. Everything moves in stop-motion on 2s (poses held 2 frames, pieces re-placed by hand every 0.1 s).
- SIGNATURE: `CutArgument`, the collage argument. Google's side (Sundar Pichai's riso cut-out, the Google mark, a pile of teal paper TPUs, "own AI chips") is cut down the gutter and pushed aside. AMD's black paper CPU is slapped on, a ransom-note PICKED and a marker arrow join the two sides, and the hook's AMD scrap returns pasted on the chip. It comes back at rows 15–16 as the row of machines (built after sign-off).

### Three hook concepts (moves {leader, impact, ground, exit, type})
1. **KEPT: Paste-up tear.** leader: scissor-cut pieces hand-pasted in stop-motion (one overshoot and a wiggle; tape pulled on in three poses; nothing travels to a word) · impact: a paper tear (four accelerating steps from the left edge, then the lower half rips away and uncovers the stake word) · ground: a teal riso sheet on newsprint, paper contact shadows, a desk-light falloff · exit: page peel (the paste-up curls off from the corner onto the next spread) · type: lower-case DM Serif stake word in vermilion, wide black Archivo on tape, Instrument Serif italic slips, the figure in DM Serif on a black paper tag. From the never-tried list (paper fold, cut and tear · stop-motion material) and from families no registered hook uses.
2. Riso registration lock: the three ink layers (teal, vermilion, black) start out of register and lock together on the stake word; ink rollers are the exit. Dropped because it reads as a print-production effect, not as the story (nothing in it says "in your fund"), and its registration crosses sit next to the hairline-grid family.
3. Ransom-note envelope: every word cut from a different printed source, slapped on in a burst. Dropped because the burst is the collage-burst family (rejected BeltHook), and a word built glyph by glyph is close to letter-build. The ransom-note idea survives as one word (PICKED) in the second frames.

### Section 1 build
- Fixed words: AMD on screen from frame 0 (vermilion Archivo 125 % on a paper scrap, already mid-slap) · +13.3% computed from prices.json `figures:amd_mon_close_pct` (E.fig of the value, never typed).
- On-screen words, in order: AMD · in your · NASDAQ-100 · fund · jumped · +13.3% · IN A DAY | own AI chips · TPU · PICKED (each declared in opener.texts). At most 6 shot-text words on screen at once. No subtitles in section 1: the cut paper carries the words, and the `scrap-strip` caption starts at row 5.
- Type ladder: hero 210–220 px (AMD, jumped, +13.3%) · heading 86–88 px (slips, tape, ransom glyphs) · tag 28 px (IN A DAY, TPU).
- Clock: AMD/Lisa at 0 · tape at 0.27 and 0.40 · envelope 0.89, "in your" 0.99 · NASDAQ-100 tape pulled on 1.32–1.59 · fund 1.78 · tear steps 2.35/2.49/2.62/2.74 · rip and jumped at 2.87 (Lisa hops) · +13.3% at 3.48, tape 3.62, IN A DAY 3.90, marker loop 4.12 · page peel 4.83–5.12 → spread · Sundar 5.19 · Google scrap 5.30, tape 5.43 · TPU 5.70, 6.56, 6.80 · own AI chips 6.30 · scribble 7.00 · "but" 7.565: gutter cut and Google side pushed left · CPU 8.02, tape 8.15 · PICKED glyphs 8.41–8.71 · arrow 8.45–8.78 · AMD scrap onto the chip at 8.87, tape 8.99 · underline 9.27.
- Repeatable asset: `amd-scrap`. A label on the paste-up (frame 0) → leaves with the peeled page → pasted onto Google's chosen CPU (8.87). Later rows: copied onto every machine.
- Asset list 0–9.82 s (data-asset): zine-spread, newsprint-under, jumped-word, riso-sheet, tear-edge, fund-envelope, your-slip, nasdaq-tape, fund-slip, newsprint-scrap, cut-lisa, amd-scrap, tape-amd-1/2, fig-tag, tape-fig, day-tag, marker-loop, desk-light, page-curl, cut-sundar, google-scrap, tape-google, tpu-chip-1/2/3, own-slip, pile-scribble, gutter-cut, cpu-chip, tape-cpu, ransom-picked, marker-arrow, tape-amd-3, marker-underline (≈ 33).
- Colour: the color.json inks only. Vermilion is kept to the AMD letters, "jumped" and two marker strokes; the print-teal is the riso sheet and the two-ink photos; the kraft is the spread the argument is pasted on. The desk light is neutral grey: an earlier warm multiply pushed the whole hook into the kraft hue of the hook references and failed novelty at 0.57–0.65. Teal flood + newsprint + neutral light passes at 0.516.
- Reel-local files: shots/zine.js (background `kraft-zine`, caption `scrap-strip`, stop-motion helpers), shots/TearHook.js, shots/CutArgument.js. Generated assets: assets/zine-kraft.jpg, zine-ink.jpg (teal riso flood), zine-news.jpg, zine-paper.jpg, cut-lisa.png and cut-sundar.png (hand-cut riso prints made from photo-lisa-su.jpg (amd.com press gallery) and photo-sundar-pichai.jpg (Wikimedia Commons); see assets/sources.json). Generator: a scratch script, deterministic (seeded); rembg isn't installed, so the silhouettes are hand-placed scissor polygons.
- The CPU is a drawn paper chip, not a photo: the chip in Lisa Su's press photo can't be verified as an EPYC, so it is never presented as the CPU Google picked.
- Rows 5–18 are still stand-ins (StatCard ×2 + EndBrand) until the editor signs off section 1. The old VitrineHook/GlassPick/room.js copies were moved out of this folder (they belong to the base version).

### What this version learned from (traced 2026-11-10 by comparing the build with the cards; the director had not recorded it)
Learned from: ig-DEuXgyHgsCO ig-DYSR3Q_oWuy ig-DdEjvN9OvjX ig-DdO_RRLsvZg · rules: T41 T42 T43 T45 T46 T36 HOOKS §0 HOOKS §6 · curves: easing-library (snap-land/land, heavy-stop/heavy)
- ig-DEuXgyHgsCO (inspiration): one story object in front of a big word, and a flood that kills the word → here the object is Lisa Su's cut-out + the AMD scrap, and the word is REVEALED by a tear instead of swallowed by a flood.
- ig-DYSR3Q_oWuy (inspiration + editor note "use logos or faces of CEOs"): CEO faces and logos as the objects → hand-cut riso prints of Lisa Su and Sundar Pichai, AMD/Google marks on taped scraps (not plates on a conveyor).
- ig-DdEjvN9OvjX, ig-DdO_RRLsvZg (inspiration): pieces appear in 2-frame steps, hold, then fire → stop-motion on 2s with hand-pasting; their collage BURST was avoided (a rejected hook's family) and survives only as one ransom-note word, PICKED.
- Not used: ig-DfUO-0zuUTd (arrived after this build).

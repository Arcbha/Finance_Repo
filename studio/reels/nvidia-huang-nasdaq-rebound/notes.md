# nvidia-huang-nasdaq-rebound — storyteller notes (Phase A, v1, 2026-11-09)

## Brief
- ANGLE: contrast (one stock down, its market and its rivals up)
- LENS: common → the CEO's private life + the spy allegation (the gossip everyone runs) · ours → one company's weekend hit one stock, not the basket; the Indian who owns the single stock lost on Monday, the Nasdaq 100 fund's index (which holds Nvidia too) rose.
- LAST LINE (written first): "A fund can absorb one company's bad weekend. A single stock can't." — loops into line 1 "If you own Nvidia from India, Monday hurt."
- CTA: "Stock or fund? Comment below." (grows from the last line; a question, not a call)
- SEBI: no buy/sell call; the payoff states a mechanism (concentration) and hands the choice back.
- Source never named or shown (T36): not in voice, captions, on-screen text, props. The article's AI-generated hero image is never used.

## Timing (free estimate, `npm run vo -- … --studio --estimate`)
50.5 s total, voice ends 48.3 s (the last 2.2 s is the end-card hold) · 111 spoken words · 6 beats · 18 AV rows.
hook 0.00–8.15 · context 8.15–11.94 · proof 11.94–24.47 · turn 24.47–34.80 · sowhat 34.80–41.03 · end 41.03–50.51.

## The first 10 s (the only part rendered now)
| t (est. cues) | AV row | VO | on screen |
|---|---|---|---|
| 0.00–0.35 | 1 (lead-in) | — (silent lead) | frame 0 already moving: Nvidia tile + red "−8.8%" sliding; corner "NVDA · MON 9 NOV · DAY LOW" |
| 0.35–3.49 | 1–2 | "If you own Nvidia from India, Monday hurt." | TEXT HOOK "NVIDIA −8.8%" readable by 0.5 s (company named by 1 s, T41); accent push on "hurt" |
| 3.49–4.90 | 3 | "The Nasdaq rose," | PATTERN INTERRUPT at ≈ 3.5 s (T16 window 2.5–5 s): pull back to the wall of green tiles, "NASDAQ ▲" |
| 4.90–8.27 | 4 | "but Nvidia fell almost 9% at one point." | line $186.64 → $170, hero "−8.8%", tag "DAY LOW" |
| 8.27–10.00 | 5 (first half) | "Even its rivals, AMD and Broadcom…" | AMD tile flips green ▲ on "AMD" (≈ 9.3 s); Broadcom flips on its name (≈ 10.2 s, at the cut) |
- Visual hook: one red Nvidia tile falling through a wall of green Nasdaq tiles (T40 BOLD: huge number, one contrasting colour pair).
- Text hook: "NVIDIA −8.8%" by 0.5 s → "NASDAQ ▲" at the 3.5 s interrupt (T42 purposes: company + figure → tension).
- Cut point: row 5's cue runs 8.27–12.06 s (voice ≈ 11.4 s + 0.6 s beat break), so a hard 10 s cut lands mid-row 5. Clean options: end the preview at 8.3 s + a ≤ 1.5 s breather (rows 1–4), or run it to ≈ 11.5 s so both rival tiles flip.

## Facts — every spoken or on-screen figure, two sources each
| fact (as said / shown) | value | source 1 | source 2 |
|---|---|---|---|
| "almost 9%" / "−8.8%" DAY LOW | 170.24 / 186.64 − 1 = −8.79 % (Mon 9 Nov intraday low vs Fri 6 Nov close) | Nasdaq.com NVDA quote info (High/Low 170.24–179.92, 11:38 AM ET) + historical (6 Nov close $186.64) | Yahoo Finance NVDA chart (regularMarketDayLow 170.24; 6 Nov close 186.64) |
| "$170" | 170.24 | Nasdaq.com | Yahoo Finance |
| "$186.64" Fri close | 186.64 | Nasdaq.com historical 11/06/2026 | Yahoo Finance 2026-11-06 |
| "The Nasdaq rose" / "NASDAQ ▲" / "the index still went up" | Nasdaq 100 day low 27,227.53 > Fri close 26,989.99 (+0.88 % even at the low); Composite low 24,762.57 > 24,579.42 | Nasdaq.com NDX / COMP quote info (Day Range) + historical | Yahoo Finance ^NDX / ^IXIC chart |
| "AMD and Broadcom went up" | AMD low 468.21 > Fri 449.04; AVGO low 304.29 > Fri 293.69 | Nasdaq.com AMD / AVGO quote info + historical | Yahoo Finance AMD / AVGO chart |
| "Nasdaq 100 fund" holds Nvidia ("Nvidia's in it too") | NVDA is a Nasdaq-100 member | Nasdaq.com NVDA info ("isNasdaq100": true) | stockanalysis.com/quote/nse/MON100/holdings (Motilal Oswal Nasdaq 100 ETF lists NVIDIA as a holding) |
| Indians buy US stocks from India (LRS) — said only as "from India"; not on screen as a figure | LRS route | groww.in/blog/liberalised-remittance-scheme | businesstoday.in (2026-10-21, "Investing in US stocks from India: how the ₹10 lakh TCS threshold works") |
| "According to reports, US officials suspect a woman close to its boss, Jensen Huang, of passing information to China" | allegation, attributed to reports | CNBC 9 Nov 2026 (NYT + FT reported US intelligence agencies say Alice Huang, an executive at MegaSpeed, has been passing information to Beijing) | Al Jazeera 9 Nov 2026 (NYT reported US intelligence officials believed she had been recruited by Beijing to gather information); also Reuters via The Globe and Mail; Fox Business ("close relationship with a Chinese businesswoman who allegedly passed information to Beijing") |
| "So on Sunday, the board opened an investigation" (Nvidia's board) / "BOARD INVESTIGATION · SUN 8 NOV" | Sun 8 Nov 2026 | CNBC (board launched an independent investigation, company's Sunday statement) | Fox Business (board statement, Sunday; committee of independent directors + outside counsel); Reuters via Globe and Mail ("On Sunday, Nvidia said its board was probing…") |
| "China denies it" / "CHINA: DENIES" | Foreign Ministry spokesperson Guo Jiakun: "so-called Chinese spy narrative" unsubstantiated | CNBC (citing Reuters) | Al Jazeera; Fox Business ("The so-called Chinese spy allegation is unsubstantiated.") |
| "the board, in its words, has no reason to believe secrets were compromised" / "…NO REASON TO BELIEVE…" | board statement | Fox Business, quoting: "While the Board has no reason to believe that either national security or NVIDIA secrets were compromised…" | Al Jazeera (Nvidia said it had no reason to believe US national security or proprietary information was compromised) |
| "Monday" / "MON 9 NOV" | US session Mon 9 Nov 2026 | Nasdaq.com lastTradeTimestamp "Nov 9, 2026 11:38 AM ET" | Yahoo regularMarketTime 2026-11-09 16:37 UTC |

All closes Oct 29 – Nov 6 for NVDA, NDX, IXIC, AMD, AVGO: Nasdaq.com = Yahoo to the cent (max gap 0.0002 %, IXIC 2 Nov); see prices.json `checks`.

## Deliberate choices
- The article's figures disagree (headline "over 3%" / "9%", caption "over 2%" / "8%"). Neither ships. At the 11:38 AM ET pull the Nasdaq 100 was +2.7 % and the Composite +2.1 %, so "over 3%" is not supported; Nvidia's −9 % is its intraday low (−8.79 %), so the voice says "almost 9% at one point" and the screen says "−8.8% · DAY LOW". No index % is spoken or shown — only the direction, which held at every point of the session so far (each index's day low is above Friday's close).
- The infidelity admission (Huang's Sunday email, "I was unfaithful to my wife…", CNBC + Al Jazeera + Fox) is two-sourced but left OUT of the voice: the story is the market move, and the board investigation is the event investors reacted to. If the editor wants it, the tested line is "On Sunday, he told staff he was unfaithful to his wife." (+11 words ≈ +5 s, over the 50 s ceiling unless something else goes.)
- No adjectives on the allegation, no "spy" label on the person; "a woman close to its boss" follows the reported "close relationship"; no name for her; no implication about Huang beyond what the board said. "China denies it" and the board's "no reason to believe" both ship, so the allegation is never left unanswered.
- "because the other stocks carried it" was cut from the voice for length; row 14's picture shows the green tiles lifting the box (T35 explain in the picture, T8 no decoding).
- Peers (T13): AMD and Broadcom are the two the article names; both two-sourced in prices.json. No %s for them on screen until Monday's close prints.

## Pending / could not verify
- **Monday's closes are not printed yet** (pulled 16:38 UTC, session open; close after 21:00 UTC = 02:30 IST 10 Nov). Before VO lock: re-pull 9 Nov closes for NVDA, NDX, IXIC, AMD, AVGO from Nasdaq.com + Yahoo, add them as points, and confirm NVDA closed below $186.64 and NDX / IXIC / AMD / AVGO closed above Friday. If any flips, "rose" / "went up" must change. The −8.8 % hero stays labelled DAY LOW either way.
- The source article's URL was not found (two web searches); facts were taken from the screenshots and checked against CNBC, Al Jazeera, Fox Business and Reuters (via The Globe and Mail). The Hill and Axios returned HTTP 403.
- Single-source items NOT used: "$2.3 trillion wiped off the Nasdaq 100 on Thursday", "worst week in nearly two years", "seven-month low", Samsung / SK Hynix −16 %, Brent $94, the 80 % hike probability, Amazon / Tesla / Alphabet / Microsoft moves — all article-only.
- "Biggest stock in the Nasdaq 100" not used: the only weights found are dated (Feb 2026 StockAnalysis 8.39 %), not current.
- Nvidia's results date 17 Nov 2026 is two-sourced (Nasdaq.com earnings date + CNBC) but not used in this cut.

## Assets
- `assets/logo-nvidia.svg` — fetched by engine/assets.py (Wikidata P154 / Commons; licence in assets.json run).
- **Not fetched:** AMD and Broadcom logos and the Jensen Huang photo. engine/assets.py stopped with `BrowserType.launch: Executable doesn't exist at /opt/pw-browsers/chromium_headless_shell-1194/…` (installed browser is chromium_headless_shell-1243 — Playwright version mismatch, an engineer fix: `playwright install chromium-headless-shell` or `npm run studio:setup`). A direct Wikipedia API call for Huang's P18 image was rate-limited ("You are making too many requests to the API"). Re-run after the fix: `python3 engine/assets.py nvidia-huang-nasdaq-rebound --logo "Nvidia" --logo "AMD" --logo "Broadcom" --person "Jensen Huang"`. Use only a Commons-licensed photo of Huang; never the article's AI image.

## Every-time checklist
- [x] LENS written: common (gossip) → ours (one stock vs the basket, same Monday)
- [x] Last line written first; shareable alone; loops into line 1 ("can't" → "If you own Nvidia… Monday hurt")
- [x] Beats one per line, 5 BUT + 4 THEREFORE, zero "and then"
- [x] Jagged edge: 8 · 11 · 8 · 19 · 8 · 17 · 6 · 17 · 8 · 4 · 3 · 2 words; one long builder (19); never three alike in a row
- [x] Voice-note test: read aloud as to one friend; no headline-speak ("Monday hurt", "Nvidia's in it too")
- [x] Hook names Nvidia and the viewer's money in one listen; frame 0 shows the red Nvidia tile and "−8.8%"
- [x] Full spoken sentences; one punch fragment ("A single stock can't.") after the builder; the CTA's "Stock or fund?" is the CTA
- [x] Stakes (T15) · 3 proof beats (price split · rivals · reports/board) · quotes in the source's words · two-source facts · no buy/sell call
- [x] One CTA from the last line

## Self-score
| criterion | 1–5 |
|---|---|
| Hook: would a muted thumb stop in 1 s? | 4 |
| Stake: is it the viewer's money, said plainly? | 5 |
| Specific: every line has this story's noun or number | 4 |
| Flow: each line earns the next | 4 |
| Spoken: voice-note-to-a-friend tone | 4 |
| Dance: every beat linked by BUT / THEREFORE | 5 |
| Rhythm: jagged edge, one long builder | 4 |
| Lens: a category of one | 4 |
| Last line: shareable alone, loops to line 1 | 5 |
| Slop-free | 4 |
| Payoff closes the QUESTION | 4 |
| One natural CTA | 4 |

## Director — Phase B (visual, estimated timings, 2026-11-09)
- **Angle:** same Monday, one weekend hit one stock, not its market: the red tile fell while the wall of green around it (Nasdaq, AMD, Broadcom) rose — so the fund that holds the tile went up anyway.
- **Visual idea:** ONE night-time market wall (a heatmap of green tiles that keep re-quoting) with ONE red Nvidia tile as the host; every chapter is a window on that same wall: the tile unfolds into its price panel, gathers case cards, sinks a notch, is boxed into the fund, steps out of it, and finally falls out of its row.
- **Signature (MarketWall, 3×, 6.5 s):** the full-bleed wall with the single red tile — pull-back reveal at 3.49 s, the notch drop on "sold anyway" (31.8 s), the fall-out on "can't" (44.4 s), which answers frame 0 with an empty slot.

### Frame 0 (T26) — three options, picked #1
1. **Picked:** macro on a red Nvidia tile in a dark green wall, "−8.8%" sliding down out from behind it (BOLD poster, text-behind-subject depth). It's arresting because of the contrast, and it shows the stake with no label.
2. A wall of green ▲ tiles with one tile already falling through the frame, motion-blurred: strong, but the company reads late.
3. A cracked red ticker cell "NVDA" on a green board: reads like a diagram, so rejected.

### Hook
- Visual: frame 0 is already moving (the figure is mid-slide, the tile's LED scan sweeps at 0.28 s); the scale jump comes on "The" at 3.49 s, pulling back to the wall, and the green wave runs out on "rose".
- Text (opener.texts): NVDA (company, 0.3 s) → −8.8% (figure, readable by 0.5 s) → DAY LOW · MON (context, 1.3 s) → NASDAQ ▲ (tension, 3.75 s) → 01 MONDAY (context). `hook_check` ✓ (company on screen at 0.3 s).

### Asset list (T27 — data-asset names, first appearance)
nasdaq-wall 0 · nvda-tile 0 · logo-nvidia 0 · poster-figure 0 · poster-ticker 0.2 · poster-meta 1.3 · spine 3.55 · chapter-1…5 3.6 · host-bead 3.7 · nasdaq-pill 3.75 · price-panel 4.9 · fri-close 5.2 · hero-figure 6.1 · mon-low 6.4 · day-low-tag 6.9 · amd-tile 8.9 · avgo-tile 9.1 · logo-amd 9.6 · logo-broadcom 10.4 · card-allegation 12.9 · ceo-tag 16.8 · info-line 19.8 · card-board 23.1 · card-denial 25.0 · quote-line 28.5 · sell-trail 33.4 · fund-box 36.6 · fund-label 36.8 · index-pill 39.2 · recap-fund 41.9 · recap-stock 43.1 · empty-slot 45.7 · cta-stock 46.3 · cta-question 46.7 · cta-fund 46.9 · cta-pill 47.4. Repeatable asset: nvda-tile (poster → wall → panel → cards → notch → fund → recap → fall). Kinetic beat: WallRivals (pinned red tile, 8 eased snaps in 2.4 s, still read 11.5–12.1 s).

### Reel-local code (for the learner if published)
`shots/world.js` (one shared world + background `wall-night`), `shots/quoteflash.js` (captions `quote-flash` / `quote-cite`), shots WallPoster · MarketWall · WallLine · WallRivals · WallCase · WallFund · WallRecap · WallCta (thin windows that lend the world their anchors and camera keys).

### Pending / gaps (director)
- **B-roll: 0 % for now.** The Jensen Huang photo is still blocked (Wikimedia HTTP 429, three times), so its B-roll entry (full, on "Jensen Huang" 16.79–18.06 s, inEase [.2,0,0,1] 0.27 s / outEase [.5,0,.8,.4] 0.18 s) is **left out of shotlist.broll** until the file lands. A-roll keeps the CEO tag on that line. Even with Huang the reel sits at ≈ 2.6 %, under T2's 8 % explainer floor; proposed extra B-roll for the editor to approve (each ≤ 1.4 s, never over a landing figure or an explainer): Nvidia HQ (Santa Clara) on "So on Sunday, the board…" 20.8–22.0 s, before the board card lands at 23.06 s.
- **HeadlineProof (F23) missing:** no primary document found for the board's Sunday statement (searched; no Nvidia newsroom / SEC 8-K URL came up). If the orchestrator finds the statement URL, add a HeadlineProof crop on "in its words" (27.1 s) through `engine/assets.py --article <url>`. Never the news site.
- Even rhythm splits "almost / 9%" across two subtitle lines (cues 3–4). The wording stays unchanged.
- Preview cut: render **0–11.6 s** rather than a hard 10 s, so both rival flips (AMD 9.44, Broadcom 10.23) and the "up" wave (11.27) are in.

## Director — fix round 2026-11-10 (opening rebuilt as kinetic A-roll)
- Editor: "This is again B-roll animations … make a fresh kinetic one … then pull the tiles graphics in." The WallPoster → MarketWall reveal → WallLine → WallRivals opening is replaced by a **split-flap quote board** (shots/kinetic.js + FlapHook · GreenSlam · PriceDrop · RivalSnap). The type is the object: hero board 220 px (−8.8 %), price row 84 px, date flap 46 px, tags 26 px.
- 0–3.49 FlapHook: pinned NVIDIA wordmark, the −8.8 % board folds in cell by cell (2–3-frame flap burst, readable by 0.33 s); NVDA 0.3 · DAY LOW 0.62 · FRI flap on "Nvidia" · ₹ coin turns to $ on "India" · FRI→MON on "Monday" · "hurt": wordmark bleeds red, board drops, three ▼ (lead + 0.21/0.47 s).
- 3.49–4.90 GreenSlam: hook folds into one red chip (whip); on "Nasdaq" a green field bursts behind a giant ▲ slam, six up-ticks at uneven offsets, NASDAQ 100 / COMPOSITE chips (directions only); lift on "rose". Chapter 01 opens on the rail.
- 4.90–8.27 PriceDrop (explain): $186.64 FRI on a dashed level → on "fell" the row falls (accelerating, 0.42 s) counting down to $170.24 while a red candle grows; MON; the board returns as hero on "almost", lands on "9%"; DAY LOW on "one"; ~1 s live still read (marker pulse, 2 % push) = the release.
- 8.27–12.06 RivalSnap: chart clears, the red Nvidia tile lands where the figure stood (pinned to the end), rivals flip green on their names, board returns small under the red tile, green ▲ under the rivals; on "went" the wall's tiles are pulled in from the camera (scale 1.8 → 1, heavy, rippling out with hashed delays), green wave on "up"; camera 1.30 → 1.28 = WallCase's first key.
- world.js: `nv.at.kin` mode (no poster; wall + host tile gated by `wallIn` / `hostIn`; scrim follows ch1). Shots 4+ untouched.
- DOM scan (0–12 s, estimate timings): 26 distinct assets before 10 s, longest wait 1.5 s; swaps/s per beat 1.7 · 3.5 · 2.7 · 2.9; max 5 shot words; type ladder 25 · 46 · 58 · 84 · 222 px; hook_check ✓ (NVDA at 0.4 s). Repeatable asset: flap-figure ×3 (hook figure → hero → tag under the red tile).

## Director — fix round 2026-11-10 b (new hook: SplatHook replaces FlapHook, 0 → 3.49 s)
- Editor on the flap board: "not good creative … I want that level of visual hook in the beginning [ref ig-DfEBI1SFOQS]; the flap board, price drop, rivals, tile wall should come after that." FlapHook is gone (backup in the session scratchpad); kinetic.js keeps its code behind `kx.noFlap` (set by SplatHook), so GreenSlam → RivalSnap are unchanged.
- **Angle:** the stake is a single wound, "Monday hurt" = −8.8 % on a stock you own from India. **Device:** one neon dot (the loss red) on a near-black breathing halftone writes the hook: it lands, draws the price axis, leads NVIDIA letter by letter, then turns into a comet that delivers the −8.8 % splat. **Signature moment of the hook:** the splat, then the slam through the % into a white flash and black, which the green Nasdaq burst opens out of.
- Grammar is the reference's (spec.md beats A/B/C), but the words, colour and layout are ours: Anton poster type (NVIDIA 256 px ≈ 60 % frame width; MONDAY / −8.8 % 236 px, one display size per frame), tags 26 px, coin glyph 46 px.
- Beats: comet in at frame 0 (lands 0.30, ring + ripple) · axis 0.35 (0.20 s, E.bez(.87,0,.13,1)) · tick 0.55 · NVDA tag 0.42 · hop 0.62 · NVIDIA letters 0.80–1.10 (0.045 s/letter, bottom-up clip, cool-white entry frame) · bloom + 5 %/s push · ₹ on "from" 1.52, flips to $ on "India" 1.84 + ripple · squash 2.22–2.35 (E.bez(.32,0,.67,0)) + slash · MON 2.367 (1-frame glitch slice) · DAY 2.433 · comet 2.517–2.767 · flash frame 2.767 · splat 2.80 (0.6→1.02→1 in 0.13 s, E.bez(.34,1.3,.64,1); 14 splash streaks for 2 frames, 18 specks, 5 drips, gone at 3.27) · DAY LOW 3.01 · NVDA tag turns red ▼ 3.16 · slam 3.197–3.467 (×3.8 through the %, blur 50 px, skew −6°) · white flash frame 3.467 · black 3.50 → GreenSlam (black plate in kinetic.js, holds until the green circle covers it, chip pops at 3.65, green from 3.69).
- Assets 0–3.5 s (DOM scan): halftone · comet · red-dot · price-axis · nvda-tag · nvidia-type · inr-usd · slash · monday-type · splat-spray · loss-splat · daylow-tag · slam-flash = 13. Max 6 shot words (MON, DAY, −8.8 %, DAY LOW, NVDA). hook_check ✓ (company at 0.5 s).
- Known tension: NVIDIA and MONDAY repeat words from the headline caption above them (that's how the reference works, and the brief asked for it). The audit's echo check doesn't flag it because the letters are separate spans. If the critic holds T29 strictly, set the hook's caption lines to the quote-flash in a lighter weight; don't drop the poster words.
- Reel-local code for the learner: shots/SplatHook.js (comet / letter-lead / splat / slam toolkit, frame-aligned 1-frame beats via `fr()`).

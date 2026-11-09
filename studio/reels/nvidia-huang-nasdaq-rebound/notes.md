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

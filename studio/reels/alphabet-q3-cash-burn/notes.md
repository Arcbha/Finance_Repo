# alphabet-q3-cash-burn — notes (storyteller, Phase A, 2026-10-29)

## Article
- Mint (livemint.com app), 29 Oct 2026, citing Reuters + LSEG. URL not found: livemint.com refuses our fetcher (search + fetch blocked), and no headline screenshot exists — facts were taken from the six screenshots and re-sourced elsewhere; nothing on screen rests on the screenshots alone. Section heads seen: "Alphabet's AI spending drives free cash flow into negative territory", "Google Cloud offset weaker advertising revenue".

## Facts (each with two independent sources)
| figure / claim | on screen / VO | source 1 | source 2 |
|---|---|---|---|
| Q3 2026 (Jul–Sep) free cash flow −$9.1 billion (−$9,065 m) | H1 hero | Alphabet Q3 2026 release, SEC 8-K ex-99.1, FCF table: (9,065) — sec.gov/Archives/edgar/data/1652044/000165204426000080/googexhibit991q32026.htm | Fortune 2026-10-28 ("negative $9.1 billion"); also AP/CTV, Mint (LSEG) |
| Q2 2026 (Apr–Jun) FCF −$5.9 billion, first negative quarter since listing | row 6 label; VO "last quarter it did" | 8-K ex-99.1 FCF table: (5,855) · Reuters via Mint: "first time … negative in 22 years as a public company" | Axios 2026-07-23 (FactSet): first negative-FCF quarter "since then-Google went public back in 2004" |
| Listed in 2004 (Aug 2004), 22 years | VO "Since it listed in 2004"; row 3 | Yahoo Finance GOOGL meta firstTradeDate = 19 Aug 2004 | Axios/FactSet "went public back in 2004" |
| "deepest hole ever" (H1 sub-label) | row 8 | only two negative FCF quarters ever (above), −9,065 < −5,855 — 8-K | Fortune: −$9.1bn vs −$5.9bn |
| FCF = operating cash − capex (gloss "cash left after paying for everything") | row 4 | 8-K ex-99.1: "net cash provided by operating activities less capital expenditures" | AP/CTV: "a measure called free cash flow, after its purchases of property and equipment topped US$51 billion"; HNGN: "the money left after that investment" |
| Spending to rise significantly in 2027 ("next year") | row 11, VO | HNGN 2026-10-29: 2027 would be "significantly" higher | CNBC 2026-10-28 headline "…expects significant increase in 2027"; Fortune: capex to rise in 2027 |
| No buybacks in 2026 | row 12, VO "stopped buying back shares" | 8-K ex-99.1 cash-flow statement: repurchases of stock Q3 2026 = 0, YTD 2026 = 0 (YTD 2025 = $39,810 m) | HNGN: "Alphabet bought back no stock during the quarter" |
| Selling new shares | row 13, VO | 8-K: proceeds from issuance of common stock $12,371 m in Q3, $42,870 m YTD | HNGN: "$12 billion of new shares"; Fortune: "$84.8 billion in equity in June, including $10 billion from Berkshire Hathaway" |
| Alphabet = about ₹6 of every ₹100 in a Nasdaq 100 fund (5.93%) | H3 hero | stockanalysis.com NSE:MON100 holdings: GOOGL 3.07% + GOOG 2.86% = 5.93% | sharpely.in MON100 portfolio as of 30 Sep 2026: Class A 3.07% + Class C 2.86%; cross-check Invesco QQQ (stockanalysis) 5.69% |
| "Alphabet, the company that owns Google" | row 9–10 | 8-K ex-99.1 (Alphabet; segments Google Services, Google Cloud) | AP/CTV "the company behind Google and YouTube"; Mint "parent company of Google" |
- The 100 in "₹6 of every ₹100" is the per-100 base of the 5.93% weight; 2004 is the listing year above.

## Prices (prices.json)
- GOOGL closes 29 Sep → 28 Oct 2026: Nasdaq.com (api.nasdaq.com historical — the listing exchange) and Yahoo Finance GOOGL agree on all 22 points (max diff 0.0015%, 20 Oct 340.275 vs 340.28). NSE n/a: Alphabet is not NSE-listed; Nasdaq is the exchange source.
- **Did the 13% hold at the close? Not verifiable yet.** At fetch (17:41 UTC = 13:41 ET, Thu 29 Oct) the US market was still open (Nasdaq.com marketStatus "Open"; close is 16:00 ET = 20:00 UTC). Live: −12.9% (Nasdaq $282.95, Yahoo $282.94). Day low $280.36 on both = −13.7% vs the $324.89 Wed close (computed, in figures). AP had it at −12.2% at 10 am ET; CNBC "13% in early trading"; HNGN "about 10% premarket". So the script does not say "13%", "worst day ever" or any closing move: H2 is the intraday low, labelled as the low. After 20:00 UTC re-pull both sources: if the close is worse than the low or the day low moved, update `intraday` + checks (the VO doesn't change — no number is spoken).
- Not used: "worst single-day drop since listing" (conditional on the close — Mint/AP both say "if sustained"/"on track"); the LSEG "close to break-even" expectation (CNBC had −$2.70 bn expected — the two estimates disagree).

## Quote
- Luke Lango, independent tech analyst, note after the results, quoted by Fortune 2026-10-28: "Alphabet is now funding the AI buildout with shareholders' money instead of its own cash." We quote the exact tail ("with shareholders' money instead of its own cash"), attributed by name. **Single source** (Fortune only; a search found no second outlet) — allowed as an attributed view (HOOKS §3), flagged.

## Editor's points V10–V12 — how the script proves each
- **V12 context on first appearance:** Google → "burning cash on AI" + the stake (your Nasdaq fund); free cash flow → glossed in the same sentence ("the cash left after paying for everything") and on screen (cash in − data centres, chips = left over); 2004 → "since it listed"; "last quarter / this quarter" → on-screen "Apr–Jun 2026 / Jul–Sep 2026"; Thursday → "Thu 29 Oct · the day after its results"; Alphabet → "the company that owns Google" in VO and tag; next year → "2027 · spending to 'increase significantly'"; buybacks → "using spare cash to buy its own shares back from the market"; Luke Lango → "independent tech analyst (quoted by Fortune)"; Nasdaq 100 fund → "the 100 biggest Nasdaq companies, sold by Indian fund houses"; why Alphabet matters to an Indian → H3 "₹6 of every ₹100".
- **V11 chain + loop:** every link is BUT or THEREFORE (beat chain in script.md: 3 BUT incl. the hook→context contrast, 4 THEREFORE, zero "and then"); each line answers the one before (never negative → but it did → so the stock fell → but it'll spend more → so it sells shares → so it's shareholders' money → so it's yours). The hook's open loop "your Nasdaq fund may be paying" closes on the last line "you're one of those shareholders", and the visual loop closes too: frame 0 = Google's cash gauge + empty pipe to "YOUR NASDAQ 100 FUND?" + "WHO PAYS?"; final frame = the same gauge and framing, the pipe lit and carrying ₹ from the fund, "WHO PAYS? YOU DO."
- **V10 one number, one place:** the three heroes (−$9.1 billion, −13.7%, ₹6 of every ₹100) are never spoken; each VO line is a full sentence without the figure, so the caption reads as the hero's subtitle. (Tried a caption-empty alias `{|minus nine billion dollars}` first — the estimate put the raw braces in captions.json, so the engine doesn't support an empty left side; the unspoken-hero phrasing replaced it.)

## Every-time checklist
- [x] LENS written: AI-bubble crash → the cash machine now runs on shareholders' money, and you're a shareholder
- [x] Last line written first, shareable alone, loops into line 1 ("may be paying" → "you're one of those shareholders")
- [x] Beats one per line with BUT / THEREFORE; zero "and then"; 3 BUT turns — two spoken ("But last quarter it did", "But Google plans to spend even more") plus the hook→context contrast (burning cash now vs never below zero since 2004) — and 4 SO/THEREFORE
- [x] Jagged edge: sentence lengths 15 · 19 · 13 · 11 · 20 · 15 · 14 · 5 · 4 — one long builder (the buyback line), never three alike
- [x] Voice-note test: "the hole got even deeper", "investors dumped Alphabet" — no press-release words
- [x] Hook names the subject (Google) and the stake (your Nasdaq fund) in one listen; frame 0 shows the gauge going below zero
- [x] Full spoken sentences — the only ≤ 4-word piece is the CTA "Comment yes or no."
- [x] Stakes (T15), 3 proof beats (FCF · price · funding), quote in the source's words, two-source facts, no buy/sell call (the CTA asks an opinion)
- [x] One CTA that grows from the last line (you're a shareholder → would you fund it?)
- T8: the gauge/pipe metaphor is never said in the VO. T13: no sector named, so no players beat.

## Self-score
| criterion | 1–5 |
|---|---|
| Hook: would a muted thumb stop in 1 s? | 4 |
| Stake: is it the viewer's money, said plainly? | 5 |
| Specific: every line has this story's noun or number | 4 |
| Flow: each line earns the next | 5 |
| Spoken: voice-note-to-a-friend tone | 4 |
| Dance: every beat linked by BUT / THEREFORE | 5 |
| Rhythm: jagged edge, one long builder | 4 |
| Lens: a category of one | 5 |
| Last line: shareable alone, loops to line 1 | 5 |
| Slop-free | 4 |
| Payoff closes the QUESTION | 5 |
| One natural CTA | 4 |

## Assumptions / open items
- The 29 Oct close is pending (see Prices); nothing spoken depends on it, H2 is the intraday low.
- Lango quote is single-source (Fortune).
- Nasdaq 100 weight is Motilal Oswal's NSE ETF (MON100) portfolio on 30 Sep 2026; other Indian Nasdaq 100 FoFs track the same index (QQQ 5.69% cross-check) — "about ₹6" holds for both.
- Length runs ~52 s estimated, above the 35–45 s sweet spot but inside 30–60 s; the end beat's tail adds ~2 s.

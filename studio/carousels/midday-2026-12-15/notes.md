# midday-2026-12-15 · notes (midday deep dive: GAIL (India))

Source detail: `news/inbox/midday-2026-12-15/article.md` (Mint, 15 Dec 2026, 10:57 IST) + `news/deepdive/2026-12-15/midday.json` candidate c1.
Never name the outlet on screen. No buy/sell call, no advice, no "target to act on". Two independent sources = number allowed on screen;
one source = listed at the foot as **NOT FOR SCREEN**. Intraday figures are stamped with the time read (12:38 IST, 15 Dec).

## Price check (NSE bhavcopy vs Yahoo, 14 Dec 2026)
| item | NSE `sec_bhavdata_full_14122026.csv` (GAIL, EQ) | Yahoo `GAIL.NS` daily | agree? |
|---|---|---|---|
| close 14 Dec | 200.88 | 200.88 | ✓ 0.00% |
| prev close (11 Dec) | 201.72 | 201.72 (11 Dec close) | ✓ 0.00% |
| open / high / low 14 Dec | 201.50 / 201.70 / 196.28 | 201.50 / 201.70 / 196.28 | ✓ 0.00% |
| 15 Dec intraday (12:38 IST) | (session open — EOD file not yet published) | open 197.30, high 197.30, low 187.52, last 190.06 | intraday only |

## Facts used (two sources each)
| figure | value | source A | source B |
|---|---|---|---|
| Monday 14 Dec close | **₹200.88** | NSE bhavcopy `sec_bhavdata_full_14122026.csv` (GAIL EQ close) | Yahoo `GAIL.NS` daily close 200.88 |
| Friday 11 Dec close (prior level) | ₹201.72 | NSE bhavcopy (PREV_CLOSE 201.72) | Yahoo `GAIL.NS` 11 Dec close 201.72 |
| Monday 14 Dec low (the ₹196 shelf) | ₹196.28 | NSE bhavcopy (LOW_PRICE) | Yahoo `GAIL.NS` 14 Dec low 196.28 |
| Tuesday 15 Dec intraday low | **₹187.55** (BSE, as reported) / ₹187.52 (NSE, Yahoo 12:38 IST) | Mint report 15 Dec (intraday low ₹187.55) | Yahoo `GAIL.NS` 15 Dec intraday low 187.52 |
| Fall from Monday's close to the low | **about 7%** (exactly −6.64% at ₹187.55; −6.91% if rounded to ₹187) | Mint, 15 Dec ("around 7%") | arithmetic on the two-sourced closes above (200.88 → 187.55) |
| Fall at the last quoted price (12:38 IST) | ₹190.06 = −5.4% on the day | — (moving) | Yahoo `GAIL.NS` last 190.06 — NOT FOR SCREEN as a fixed number |
| Support zone | **₹185**: previous swing low + 50-day EMA (article: 50-day EMA ₹185.40) | Mint, 15 Dec (technical analysts: support near ₹185; 50-DEMA ₹185.40) | 50-day EMA computed from Yahoo `GAIL.NS` daily closes to 14 Dec = **₹185.02** |
| 20-day EMA (broken) | ₹192.73 | Mint, 15 Dec | computed from Yahoo closes = ₹192.84 |
| 100-day EMA | ₹179.65 | Mint, 15 Dec | computed from Yahoo closes = ₹179.44 (same zone, method differs slightly) |
| Rejection near ₹203 | high ₹203.00 on 9 Dec, ₹202.90 on 11 Dec, then a sharp down day | Mint, 15 Dec ("rejection near ₹203.55, sharp bearish candle") | Yahoo `GAIL.NS` daily highs 203.00 (9 Dec) / 202.90 (11 Dec) |
| Crude has turned softer | **directional fact only** (see numbers below) | Mint, 15 Dec ("softer crude prices" — the broker's rationale) | Yahoo `BZ=F` Brent: 91.63 (4 Dec) → 84.77 (11 Dec) → 84.78 (14 Dec), −7.5% in six sessions |
| What GAIL does | state gas utility: sells and transmits natural gas, plus petrochemicals and LPG | Mint, 15 Dec (names gas trading, petrochemicals, LPG as the earnings engines at risk) | Wikipedia "GAIL" summary (state-owned; trade + **transmission** of natural gas) |
| The downgrade action | one broker moved GAIL from overweight to **neutral**, arguing limited upside after the rally | Mint, 15 Dec | **single outlet in repo** — see foot |
| Its stated reason 1–3 | softer crude squeezes gas-trading spreads (a part of that business could turn negative by Q4), petchem and LPG profits | Mint, 15 Dec | **single outlet in repo** — see foot |
| Its stated reason 4 | risk to FY28 earnings, so no case for a higher valuation multiple | Mint, 15 Dec | **single outlet in repo** — see foot |
| Why it is not "underweight" | crude volatility could still give a strong December quarter in gas trading; absolute valuation is reasonable on 12-month forward earnings | Mint, 15 Dec | **single outlet in repo** — see foot |

## Arithmetic the writer will need
- ₹210 vs ₹200.88 = **+4.54%** (the broker's ceiling is 4.5% above Monday's close).
- ₹210 vs the ₹187.55 low = **+12.0%**; ₹210 vs ₹190.06 (12:38 IST) = +10.5%.
- ₹187.55 vs ₹200.88 = **−6.64%**; ₹187.00 vs ₹200.88 = −6.91% (the brief's rounded figure).
- 50-DEMA ₹185.02 is **−7.9%** below Monday's close; Monday's low ₹196.28 is **−2.3%** below it.
- Brent 91.63 (4 Dec) → 84.78 (14 Dec) = **−7.5%**.

## NOT FOR SCREEN (one source, or moving)
- **The broker's name, rating change and ₹210 target**: carried by ONE outlet in the repo today (Mint, itself citing "news reports"). The rupee arithmetic above is verified, the call itself is not double-sourced. Planner decision: the two-source rule says drop the call; without it there is no story. If kept, attribute it on screen as "one global broker's note, as reported", never as advice and never as a level to act on.
- The broker's four reasons and its "not underweight" reasons (single outlet, qualitative).
- Brent exact levels ($84.78 etc.): Yahoo only → use the *direction* (crude has fallen), not the price.
- 200-day EMA ₹175.48 (Mint only; Yahoo history fetched starts 29 May 2026, too short to compute a 200-day EMA).
- Analyst entry/target/stop levels (₹220 target, stop-loss ₹184, wait for a breakout above ₹203.55): one analyst's opinion, and targets/stop-losses are off-limits on screen (SEBI).
- ₹187.55 as a *BSE* figure: fine to write "about ₹187"; exchange-level precision is not needed on screen.
- Any segment revenue share/mix for GAIL: no source in the repo — do not invent weights.

## Lens
What "neutral" means: it is not a sell call. A broker saying "neutral" is saying the good news is already in the price — it
stopped recommending the stock because the share price rose to its own ceiling (₹210, only +4.5% above Monday's close). The
cut came with a downgrade of the *earnings engine*: cheaper crude shrinks what GAIL earns on gas trading, petrochemicals and
LPG, so the broker sees little reason for a richer valuation. The market read "ceiling" and sold 7% in a morning.

## Stake (one line)
If you hold GAIL — or a PSU, energy or gas fund that does — the market just repriced the stock on a broker's sentence that
did not say "sell".

## Last line (closing, slide 7)
**Neutral is not a sell. It means the price got there first.**

## Hook options (3)
1. **"GAIL fell 7% on a word that isn't 'sell'."** ← KEEP. 11 words… trimmed below to 9. Subject (GAIL), stakes (7% gone),
   simple (one word), superclear (the twist is in the same sentence). Opening words "gail fell" are unused in the ledger
   (`studio/ledger/storyteller.json`).
2. "One broker wrote 'neutral'. GAIL lost about 7%." — good, but slower; the turn arrives in the second sentence.
3. "The market punished a broker for saying 'not sell'." — clever, but no named company and no number: loses subject and stakes.

Kept hook (≤ 9 words): **"GAIL fell 7% on a word that isn't 'sell'."**

## Structure
Shape: `case-file` (a puzzle that looks wrong — why does a rating that is not "sell" cost 7%? — one clue per slide, reveal by slide 6).
Slots per `studio/schedule/DEEPDIVE.md` §5. No summary slide; no CTA line (slide 8 is the one ask).

```
## Structure
HOOK: GAIL fell 7% on a word that isn't 'sell'.
4S: subject ✓ · stakes ✓ · simple ✓ · superclear ✓
LOCK-IN (magic-box) — slide 2 (`data`/`proof`): the number that makes it matter today — Monday's close ₹200.88, Tuesday's low about ₹187, down 6.6% at the low; the word the market is arguing about is "neutral".
BODY 1 — insight — slide 3 (`signature-follow`, + Follow The Rupee Magazine): the day in one line — a state gas utility was cut from overweight to neutral after a rally, and the price fell to the zone the charts had marked (₹185). Slide 4 (`explainer`): the earnings engine — GAIL sells and pipes natural gas and also runs petrochemicals and LPG; cheaper crude cuts what it earns on gas trading, petchem and LPG, and a broker says that dents FY28 earnings.
REHOOK 1 (end of slide 4): Cheap crude is good news for the country's fuel bill and a smaller cheque for GAIL's trading desk.
BODY 2 — insight — slide 5 (`wild`): the reveal — "neutral" is not "sell": the broker kept the stock because a volatile crude market could still give a strong December quarter; it only said the price has reached its ceiling (₹210 = just 4.5% above Monday's close). Slide 6 (`data`/`proof`): the evidence — the price ladder (₹200.88 close → ₹192.84 20-DEMA broken → ₹185.02 50-DEMA as support), the rejection near ₹203 (9 and 11 Dec highs 203.00 / 202.90), and Brent's slide from $91.63 to $84.78 (−7.5%) in six sessions.
REHOOK 2 (end of slide 6): The chart and the crude contract are saying the same thing.
BODY 3 — insight — slide 7 (`explainer`, what to watch, no CTA): a broker's rating is a view on price versus earnings, not a verdict on the company — watch the December quarter gas-trading margins and whether ₹185 holds; the company's own earnings, not the note, decide the next leg.
CLOSING: Neutral is not a sell. It means the price got there first.
CTA: none on screen (editor 2026-12-01); slide 8 is the solo follow slide, the one ask — written from this story.
```

## Slide-by-slide script cue (for the writer; no final copy)
| # | slot | job | data allowed on screen |
|---|---|---|---|
| 1 | signature | cover claim: 7% off on a non-sell word | ₹200.88, ~₹187, 6.6% |
| 2 | data/proof | lock-in (`magic-box`): "neutral" is the word | ₹200.88 close, ~₹187 low, −6.6% |
| 3 | signature-follow | the day + Follow The Rupee Magazine | ₹200.88 → ₹187.5x; support ₹185 |
| 4 | explainer | the earnings engine + crude link | segments (no weights); Brent direction |
| 5 | wild | what neutral means: not sell; ceiling ₹210 | +4.5% (₹210 vs ₹200.88) — call single-source, see foot |
| 6 | data/proof | the ladder + rejection at ₹203 + Brent | 192.84 / 185.02 / 203.00 / 202.90; 91.63 → 84.78 (−7.5%) |
| 7 | explainer | what to watch + closing line, no CTA | ₹185 support; December quarter |
| 8 | end + follow | solo follow slide, its own head + sub from this story | none |

## House checks for later stages
- No outlet named on screen; the broker is named only if the planner accepts the single-source call ("one global broker's note, as reported" / "JPMorgan" if accepted).
- SEBI: no buy/sell language, no "target means upside", no entry/stop levels from analysts; a broker's rating is reported as its view, with the arithmetic shown as arithmetic.
- Every % says of what: "6.6% below Monday's close", "4.5% above Monday's close", "7.5% off Brent's price".
- Colours from the post's `color.json` only; no drawn figures (picture stage).

## Editor decision, 15 December
Use C (blue flame, option-c2.png). Keep “GAIL fell nearly 7% in hours.” and the exact subheading “JPMorgan cut its rating on GAIL to “neutral”.” The rating is JPMorgan’s reported view (Mint, 15 Dec, standfirst). No definition question, price target or causal claim. Explain softer oil and trading profits in the body. Keep this an intraday story.

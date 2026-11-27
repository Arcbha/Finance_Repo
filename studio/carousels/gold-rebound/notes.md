# gold-rebound: notes (storyteller, facts read 27 Nov 2026, ~12:50 IST)

Status: facts locked · structure map written · no script, no VO, no slide copy (director writes it from the map)
Source rule (editor, this post): ONLY the two articles. Source A = Mint (`news/inbox/gold-rebound/article.md`, published 27 Nov 2026 11:14 IST). Source B = ET live blog (`news/inbox/gold-rebound/article-et.md`, updated 27 Nov 2026 12:46 IST). No other site fetched or searched. A figure in only one of them sits in UNVERIFIED and never goes on a slide. Neither outlet is named or shown on any slide (T36); the agencies they cite (Reuters, Bloomberg) stay off the slides too.
No chart: neither source gives a price series, so there is no prices.json. Every figure is a single print, and the slides call them "Friday's prices" (midday IST readings; the metals trade round the clock).

## Brief
- STAKE: anyone holding gold in India (jewellery, an ETF, MCX futures) saw it bounce on Friday from its lowest price in over a year. A US holiday paused the selling. The expected Fed rate hikes that pushed gold down are still on the calendar.
- QUESTION: is Friday's bounce a turn, or just a pause in a fall?
- ANGLE: reality-check, "a holiday rally vs the Fed's bill". Unused in studio/ledger/storyteller.json (recent angles: contrast, explainer, fear, thriller).
- AUDIENCE: Indian retail investors who own gold in any form, and the ones thinking of buying after a 2% up-day.
- LENS (what the bounce means for a gold holder): look at *why* it bounced and *what* still weighs on it. The lift came from a pause (a US holiday, a break in the AI/tech selloff, easing selling). The weight stays (US growth and inflation running hot → rate hikes expected next month and in early 2027 → holding a metal that pays no interest costs more). Silver bounced hardest, nearly three times gold's gain. What decides the next move, in an analyst's own words: real interest rates, the US dollar and investment flows.
- LAST LINE (loops to the cover's gilded statue in heavy gold chains, "dressed in gold"): **Gold dressed up for a holiday. Markets expect the Fed's bill next month.**
- CTA (save/send, on-topic, no buy/sell): **Save this, and send it to the friend who buys gold every Dhanteras.**
- FOLLOW (slide 9): `commodity-wallet` ("Gold, oil, metals: the moves that reach your wallet." / "Follow Rupee Mechanics for commodity moves, explained."), top of `engine/follow.py suggest gold-rebound`.
- SEBI: no buy/sell/hold call anywhere. The experts' "buy on dips / SIP" advice (source B only) stays off: it is single-source and it is advice.

## Hooks (cover, ≤ 10 words, claim + tension word; the cover art is a gilded classical statue on black in heavy gold chains)
1. **Gold's holiday bounce comes with a Fed bill.** (8 words) **KEPT.** Subject first word; stake is the "bill" (the rate hikes still due); the chains on the statue are that bill made visible, and the closing line pays it off word for word ("the Fed's bill"). Tension word: "bill" (declare it in `coverTest.tension`; it is not in the engine's built-in list).
2. "Gold bounced on a holiday. The Fed still waits." (9): clear, but "waits" is soft and the picture of chains has nothing to land on.
3. "Gold rose 1.6% while Wall Street took a holiday." (9): true and concrete, but no stake for the viewer, it reads as a headline.
Ledger: hook opening "gold s holiday", CTA "save this and send it to the friend who buys gold every dhanteras", last line "gold dressed up" are all unused in studio/ledger/storyteller.json.

## Beat chain (BUT / THEREFORE)
Gold fell to its lowest in over a year on Wednesday → BUT on Friday it bounced 1.6%, about 2% on MCX in India → BUT the bounce came from a pause (US holiday, tech selloff on hold, selling eased) → THEREFORE it says little about the trend; meanwhile silver jumped nearly three times as much → BUT the force that pushed gold down is still there (hot US growth and inflation, Fed hikes expected) → THEREFORE holding gold, which pays no interest, costs more as rates rise → THEREFORE the next move hangs on rates, the dollar and investment flows → closing: dressed up for a holiday, the bill comes next month.

## Structure
HOOK: Gold's holiday bounce comes with a Fed bill.
4S: subject ✓ · stakes ✓ · simple ✓ · superclear ✓
LOCK-IN (proof): On Wednesday, gold touched its lowest price in over a year. On Friday, it rose 1.6% to $3,622.91 an ounce. In India, gold futures on MCX rose about 2%. Gold is up about 2.7% this week.
BODY 1 — insight: the bounce came from a pause, and a pause ends. US markets shut on Thursday for Thanksgiving. The selloff in tech and AI shares paused, and selling of gold eased.
REHOOK 1: Meanwhile, silver rose nearly three times as much as gold.
BODY 2 — insight: the whole metals shelf bounced, and silver led it. Silver rose 4.6% to $43.40 an ounce. Platinum rose 2.6%, and palladium rose 3.3%. All four metals are on track for a weekly gain.
REHOOK 2: The force that pushed gold down is still in place.
BODY 3 — insight: the US economy ran hot, and that is bad news for gold. US growth in July–September beat expectations, and inflation rose faster in October. Markets now expect the US central bank, the Fed, to raise rates next month and again in early 2027. Gold pays its owner zero interest, so higher rates make holding it costlier.
REHOOK 3: So what decides whether this bounce lasts?
BODY 4 — insight: an analyst names the three things to watch, and a holiday is none of them. Ross Maxwell of VT Markets says the timing depends on "real interest rates, the US dollar and investment flows". Real interest rates mean interest rates after inflation. Investors remain cautious.
CLOSING: Gold dressed up for a holiday. Markets expect the Fed's bill next month.
CTA: Save this, and send it to the friend who buys gold every Dhanteras.

Slides: 1 cover (HOOK; kicker "27 November · gold") · 2 lock-in, densest payoff (LOCK-IN: the four numbers, low → bounce → MCX → week) · 3 signature-follow art slide (BODY 1 text over original art, "Follow Rupee Mechanics" footer; ends on REHOOK 1) · 4 silver and the metals (BODY 2; ends on REHOOK 2) · 5 the Fed (BODY 3; ends on REHOOK 3) · 6 what decides it (BODY 4) · 7 closing + CTA (CLOSING + CTA) · 8 receipt (`receipt: true`, the story in one savable frame, second-last) · 9 solo follow (`commodity-wallet`).
`structure` for carousel.json: {"HOOK": 1, "LOCK-IN": 2, "BODY 1": 3, "REHOOK 1": 3, "BODY 2": 4, "REHOOK 2": 4, "BODY 3": 5, "REHOOK 3": 5, "BODY 4": 6, "CLOSING": 7, "CTA": 7}.
Hook, rehook and closing sentences must reach the slides word for word (engine/carousel.py "Script rulebook" check). All of them are ≤ 12 words with no negation word (E-048 "Say what happened"); "zero interest" replaces "no interest" on purpose. Every % on a slide says of what (gold's price, silver's price). Each figure appears on one slide only; the receipt carries the story in words (sentences, ≤ 16 words each).
Wording notes for the director: say "lowest price in over a year" (source A: "15-month low" / "one-year low"; source B: "lowest level since September 2025"; both are over a year). Say "July–September" or "the third quarter" for Q3. Say "MCX, India's commodity exchange" once. The Maxwell phrase in quotes is identical in both sources; keep only those words inside quote marks.

## Facts table (A = Mint, B = ET; both required for a slide)
| id | fact (as it may go on a slide) | Source A — Mint | Source B — ET | slide |
|---|---|---|---|---|
| G1 | Spot gold rose 1.6% to $3,622.91 an ounce on Friday, 27 Nov | standfirst + para 1: "Spot gold jumped 1.6% to $3,622.91 per ounce" | 09:01:51 IST: "rising 1.6% to $3,622.91 per ounce" | 2 |
| G2 | On Wednesday (25 Nov) gold touched its lowest price in over a year | headline "one-year low"; para 1: "recovering from a 15-month low two days ago" (two days before Fri = Wed) | 09:01:51 IST: "lowest level since September 2025 on Wednesday"; headline "multi-month lows" | 2 |
| G3 | Gold is up about 2.7% this week | para 1: "bullion was up about 2.7% so far this week" | 09:02:09 IST: "on track for a weekly gain of around 2.7%" | 2 |
| G4 | US gold futures for December delivery rose 2.6% to $3,621.10 | para 1 | 09:02:17 IST | (spare; keep off unless a slide needs it, one figure per slide) |
| G5 | In India, gold futures on MCX rose about 2% | para 2: "gold futures recovered around 2% … on the Multi Commodity Exchange (MCX)" | synopsis: "gold futures rising 2%" on the MCX | 2 |
| S1 | Spot silver rose 4.6% to $43.40 an ounce | para 2: "spot silver climbed 4.6% to $43.40" | 09:28:07 IST: "Spot silver jumps 4.6% to $43.40 … outperforming gold" | 4 |
| S2 | Silver rose nearly three times as much as gold (derived: 4.6 ÷ 1.6 = 2.9) | from G1 + S1 | from G1 + S1; B also says "outperforming gold" | 3 (rehook) |
| P1 | Platinum rose 2.6% (to $1,323.78) | para 2 | 09:28:21 IST | 4 |
| P2 | Palladium rose 3.3% (to $901.50) | para 2 | 09:28:21 IST | 4 |
| P3 | Silver, platinum and palladium are on track for weekly gains (gold too, G3) | para 2: "all three are also on track for weekly gains" | 09:28:07 + 09:28:21 IST | 4 |
| D1 | US markets were shut on Thursday for Thanksgiving | para 3: "the Thanksgiving holiday market closure" | 09:02:47 IST: "Wall Street closed on Thursday" | 3 |
| D2 | The selloff in tech and AI shares paused | para 3: "a cooling sell-off in technology and artificial intelligence (AI) stocks"; Maxwell: "the selloff in technology stocks and the asset liquidations pause" | 09:02:47 IST: "a pause in technology stock selling"; synopsis: "a pause in AI-related market turbulence" | 3 |
| D3 | Selling pressure on gold eased | Maxwell: "US holidays could limit selling pressure on gold" | 09:02:47 IST: "help ease pressure on bullion"; synopsis: "easing selling pressure" | 3 |
| F1 | US growth in Q3 (July–September) beat expectations | para 4: "faster-than-expected growth in the United States economy, Q3 data" | synopsis + 10:03:00 IST: "stronger-than-expected economic growth in the third quarter" | 5 |
| F2 | US inflation rose faster in October | para 4: "Inflation shot up in October" | synopsis: "faster inflation in October"; 10:03:00 IST "accelerating inflation in October" | 5 |
| F3 | Markets expect the Fed to raise rates next month and again in early 2027 | para 4: "expectations that the US Federal Reserve will raise interest rates next month and again in early 2027" | synopsis: "another Fed rate increase next month, followed by a possible move in early 2027"; 12:42:00 IST | 5 |
| F4 | Higher rates raise the cost of holding gold, which pays no interest | para 5: "Higher interest rates increase the opportunity cost of holding non-yielding bullion" | synopsis: "higher borrowing costs increase the opportunity cost of holding an asset that does not generate interest" | 5 |
| Q1 | Ross Maxwell of VT Markets: the timing depends on "real interest rates, the US dollar and investment flows" | para 3, his words: "the timing of any recovery will depend heavily on the direction of real interest rates, the US dollar and investment flows" (title: chief strategy officer, VT Markets) | 09:02:34 IST: "VT Markets' Ross Maxwell says the direction of real interest rates, the US dollar and investment flows will determine the timing of a sustained rebound" | 6 |
| Q2 | Investors remain cautious | Maxwell, para 3: "investors remain cautious" | 09:02:34 IST headline: "Investors remain cautious despite gold's latest rebound" | 6 |
| X1 | Explainer (general term, no figure): real interest rates = interest rates after inflation | definition, no source needed | — | 6 |

Tag rule: on screen he is "Ross Maxwell of VT Markets" (both sources); "chief strategy officer" is source A only, so it stays off.

## UNVERIFIED (single-source: never on a slide)
- ₹1,24,787 per 10 g (MCX gold futures level), ₹1,25,440 per 10 g bullion, ₹1,53,440 per kg silver: A only.
- City gold/silver rates: A quotes per 10 g (Mumbai 24K ₹1,25,310 etc.), B quotes per 8 g (Mumbai 24K Rs 1,01,240); different units and different sites, kept off.
- Gold has stayed below $4,000 an ounce since 11 November; third monthly loss of more than 6%; record high in January; the fall sped up after the US-Iran war raised energy costs: A only (via Bloomberg).
- Hebe Chen (Vantage Global Prime): $3,450–3,500 support, "the line in the sand", August 2025 breakout: A only.
- The Fed hiked at its September FOMC meeting: A only.
- Q3 data released "on Wednesday": A only (keep the day off; F1 stands without it).
- MCX December silver futures up 5%: B only. (A gives no MCX silver move.)
- Gold ETFs up 2–3% (Angel One, Bandhan 3%; ~19 others 2%), silver ETFs up to 5% (Quant ~5% to Rs 16.37 intraday, Invesco 4%): B only.
- "Oversold" conditions / "technical rebound" (Pallav Agarwal, Bhava Services): B only; A's matching driver is easing selling pressure (D3), which is what the slides say.
- "Buy on dips, avoid chasing the rally" / SIPs (Pallav Agarwal; Manoj Kumar Jain, Prithvi Finmart): B only, and it is investment advice; off for SEBI too.
- "Gold, silver may fall again" (B 12:42 headline): B only as a forecast; the slides keep to the shared fact F3.
- China's net gold imports via Hong Kong up 1.6% m/m in October, highest since April: B only.
- "Sentiment remains fragile" (experts to Bloomberg): A only; Q2 "investors remain cautious" is the two-source version.

## Checklist + self-score
- Hook ≤ 10 words, subject first, tension word, no negation ✓ · lock-in type named (proof) ✓ · four body insights, each a frame then proof ✓ · rehooks end slides 3, 4, 5 and make the swipe necessary ✓ · closing loops to the cover (statue in chains ↔ "dressed up", "bill") ✓ · one CTA, save/send, on-topic ✓ · no buy/sell call ✓ · every slide figure in two sources ✓ · no outlet named or shown ✓ · plain English (Fed, MCX, real rates explained once) ✓.
- Self-score (1–5): stakes 4 · clarity 5 · surprise 4 (silver ×3; "the bounce was a pause") · truth 5 · loop/payoff 5 · SEBI 5. None below 4.

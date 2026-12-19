# critic 1/2 · alphabet-q3-cash-burn · FIX · 5 blockers · 5 fixes

Machine checks: all pass (no gap, pan, figure or font blockers). The blockers below are judgement calls from the muted first-time viewer (V10-V12) and the editor's three questions.

## Verdict on the editor's questions
- **V12 meaning on every label:** one fail. The gauge ("GOOGLE'S SPARE CASH", level falls "BELOW ZERO") says that Google's cash balance went negative. Free cash flow is only defined at ~8 s, so for the first 8 s (and again in the loop) the picture tells a false story: Google holds a very large cash pile, and what went negative is cash flow. Every other term, date and person carries its own gloss: FREE CASH FLOW is built out as in - spent = left over, Aug 2004 is on a timeline, Apr-Jun / Jul-Sep 2026 are named, Alphabet is "the company that owns Google", buybacks are glossed, the fund is "the 100 biggest Nasdaq companies, bought through Indian fund houses". Pass.
- **V11 chain:** pass. never below zero → it did → deeper → dumped → spends more → no buybacks, sells shares → analyst says shareholders' money → you hold it. Each shot adds to the last (headline proof → price → B-roll → ledger → quote → fund).
- **V11 loop:** device returns (same gauge, same pipe, same "WHO PAYS?" line), but (a) the answer "YOU DO." claims more than the evidence: a ₹6-in-₹100 holding is exposure to Alphabet, not proof the fund "pays" for its AI; the spoken last line is the safe one: "you're one of those shareholders". (b) The final frame is the busiest of the reel: gauge + ₹6 hero + fund card + YES/NO pills + caption (4 subjects), and the gauge level never moves, so the "payoff" is two small ₹ coins on a pipe.
- **V10:** pass. No caption repeats a hero figure (-$9.1 billion · -13.7% · ₹6 of every ₹100 are all unspoken, captions "deeper." / "the company that owns Google." / "you're one of those shareholders.").
- **Lango tag:** script.md row 14 and notes say "independent tech analyst"; the screen says "tech-stock analyst · InvestorPlace". The screen is the right one (he writes for InvestorPlace, so "independent" is unsupported). Make the script and notes match the screen.
- **Price beat, no benchmark:** fail. -13.7% on its own can't tell "market day" from "Alphabet day" (golden's price beat shows the benchmark beside the stock). Also the ridge is a straight line between only two endpoints (29 Sep → Wed 28 Oct) although prices.json has 22 two-source closes: the real month went up to ~353 then down to 316.8, and a straight line redraws that as a gentle slide.
- **22 years of quarters:** fail. About 88 equal lamps beside two red bars: the red pair is to scale only with each other, yet the "red bars drawn to scale" note (20 px, 50% opacity) reads as if the green were too. A viewer sees green lamps shorter than the -$9.1 bn bar, which suggests a normal quarter was *smaller* than the hole. The fact being shown ("above zero, every time") is right; the scale implication is not.

## Per shot
| # | shot | same material | same calm | one subject | note |
|---|---|---|---|---|---|
| 1 | CashGauge open @0.4-1.6 | pass | pass | pass | gauge moving at frame 0; "spare cash" label is the V12 problem |
| 2 | FundPipe ask @4.8 | pass | pass | pass | stake lands 2.7-4 s ("YOUR NASDAQ 100 FUND?"), not in the first 2 s; "CASH" collides with the Google plate (minor) |
| 3 | CashTerm @10.3 | pass | pass | pass | best-glossed term in the reel |
| 4 | QuarterWell @14.6-20.7 | pass | pass | pass | hero lands cleanly; scale fault above |
| 5 | HeadlineProof @22.5 | pass | pass | pass | real headline, tag Wed 28 Oct; "$31 billion" is a second figure that is not explained (minor) |
| 6 | PriceCliff @24.6 | pass | pass | pass | no benchmark; two-point ridge |
| 7 | BuybackLedger @34.4 | pass | pass | pass | strike lands, new shares stack; clear |
| 8 | AnalystNote @36.6 | pass | pass | pass | name sits alone at the top for several seconds with ~800 px empty below (minor) |
| 9 | FundPipe fill @44.6 | pass | pass | pass | the loop begins |
| 10 | CashGauge close @47.6-50.9 | pass | fail | fail | four subjects; gauge level static; "YOU DO." over-claim |
| B-roll ×3 | Mayes Co · Council Bluffs · New Albany | pass | pass | pass | 20% share, three different kinds of frame, labels state plain facts |
| 11 | EndBrand | pass | pass | pass | |

v1 failures: no caption plates, no stacked template labels, hero figure arrives within the first second of each proof beat. Mix: signature (gauge ×2) · proof (headline) · price · comparison (ledger) · B-roll. Netflix test: dark ground, lit from below, depth, own subtitle (stencil, serif and wipe accents): all rows on the Netflix side. Novelty (cash-gauge, stencil, boiler-room, price-cliff, quarter-lamps) reads as new against fed-fomc-2027-schedule. Stagnation: 94% own shots, none stale.

Minor notes (not blockers): the stake ("your Nasdaq fund") is not readable muted until ~3 s; "of your fund is in Alphabet · 30 / Sep 2026" wraps with the date split; the "tech - stock" hyphen renders with gaps.

## Fixes
- DIRECTOR: SHOT: CashGauge / FundPipe (shots/CashGauge.js, FundPipe.js) · gauge title "GOOGLE'S SPARE CASH" → "CASH LEFT OVER AFTER SPENDING" (and the zone labels "SPARE" → "LEFT OVER", "BELOW ZERO" → "OVERSPENT"); keep the same text in all four gauge appearances · because V12 (first-time viewer reads "spare cash below zero" as Google being out of cash; FCF is not defined until ~8 s)
- SHOT: CashGauge (mode close) · `answer` ["Who pays?", "You do."] → ["Who pays?", "Shareholders. You're one."] to match the spoken last line; drop the `vote` pills from the gauge frame and keep the CTA as the caption only (so the frame is gauge + ₹6 + fund card); on `word:shareholders` let the red level rise through ZERO to green fed by the ₹ coins, so frame 0's drain is visibly answered · because V11 (loop closes on the evidence, one subject, payoff visible)
- SCRIPT: fetch the Nasdaq 100 (^NDX or QQQ) closes for 29 Sep-28 Oct and its 29 Oct intraday change from two sources into prices.json; then SHOT: PriceCliff · plot all 22 `series` closes as the ridge (not the two endpoints) and add one pale benchmark tag/line "Nasdaq 100, same day: x%" under the hero (no spoken number, so V10 holds) · because price-action rule (stock vs market) and the data rule that prices.json holds the plotted closes
- shot 4 (QuarterWell) · props.note → "one lamp per quarter · green lamps not to scale · red bars to scale with each other" (raise it to 24 px, 70% opacity); ENGINE/SHOT optional upgrade: real quarterly FCF from the SEC filings (two sources) as lamp heights · because T-audit "red bars drawn to scale" misleads against equal-height lamps
- SCRIPT: script.md AV row 14 and notes.md V12 line "independent tech analyst (quoted by Fortune)" → "tech-stock analyst at InvestorPlace (quoted by Fortune)", matching shot 8 `role` "tech-stock analyst · InvestorPlace" · because V12 / quote faithfulness (screen and script must say the same thing about the person)

Loop 2 should check: gauge wording in all four appearances, the new final frame, benchmark and 22-point ridge, the lamp note, and that the final "YOU DO." is gone.

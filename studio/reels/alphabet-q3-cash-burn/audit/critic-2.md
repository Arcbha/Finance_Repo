# critic 2/2 · alphabet-q3-cash-burn · PASS · 0 blockers · 0 fixes

Machine checks: all pass (style.txt PASS; B-roll 20%, one number one place, cadence 0.94/s, signature 2x / 8.8 s). Judged from the fresh render (frames at 1.2, 4, 14.5, 20.6, 25.8, 26.4, 31.3, 46.9, 48.2, 50, 51 s) plus the style sheet. Timing is the estimate preview, so only roughly.

## Loop 1 checks
| Loop 1 blocker | now | evidence |
|---|---|---|
| Gauge wording (V12) in all four appearances | fixed | "CASH LEFT OVER AFTER SPENDING" / LEFT OVER / ZERO / OVERSPENT on the open (1.2 s), the ask (4 s), the fill (sheet 43.9 s) and the close (48 s). A first-time viewer now reads "cash left over, overspent", not "Google is out of cash". |
| Close frame (V11): "YOU DO.", four subjects, static level | fixed | "YOU DO." gone. Line is "WHO PAYS? / SHAREHOLDERS. / YOU'RE ONE.", matching the spoken last line. The vote pills are gone; the frame is gauge, ₹6 hero and fund card, with the caption as the CTA. At 46.9 s the level is still red and ₹6 is blurred in; at 48.2 s it has risen through ZERO to green with ₹ coins on the pipe. Frame 0's drain is answered by the same device. |
| Price beat without benchmark | fixed | The ridge is the real month (rises to the 13 Oct high, slides, small uptick, then the sheer drop to Thu low). "Nasdaq 100, same day: −1.9% at its low" sits pale under the hero and is unspoken, so V10 holds. Two-source NDX is in prices.json and notes. |
| QuarterWell scale implication | fixed | "one lamp per quarter · green lamps not to scale · red bars to scale with each other" is now 24 px and readable at 14.5 and 20.6 s. |
| Lango tag mismatch | fixed | script.md row 14 now says "tech-stock analyst at InvestorPlace", matching the screen. |

## V10-V12 as a muted first-time viewer
- V12: pass. The gauge, term, quarters, Thursday, Alphabet, buybacks, Lango and the fund are each glossed on screen. The ₹6 is tied to "YOUR NASDAQ 100 FUND" and "of your fund is in Alphabet, as of 30 Sep 2026".
- V11 chain: pass. The chain is never below zero, then it did, then deeper, then dumped (vs the Nasdaq 100), then spends more, then buybacks stopped and shares sold, then the analyst's words, then your fund, then "shareholders, you're one". The loop closes with the same device and the payoff visible.
- V10: pass. No caption repeats −$9.1 billion, −13.7% or ₹6.
- Close claim: pass. The screen claims "you're one", exposure rather than proof that the fund pays.

## Per shot (new or changed shots only; the others are unchanged from loop 1 and still pass)
| # | shot | same material | same calm | one subject | note |
|---|---|---|---|---|---|
| 1 | CashGauge open | pass | pass | pass | level draining at frame 0 |
| 2 | FundPipe ask | pass | pass | pass | stake appears at ~3-4 s (minor) |
| 4 | QuarterWell | pass | pass | pass | note readable; hero lands cleanly |
| 6 | PriceCliff | pass | pass | pass | real ridge, pale benchmark line, one hero |
| 9 | FundPipe fill | pass | pass | pass | |
| 10 | CashGauge close | pass | pass | pass | gauge + ₹6 + fund card; "YOU'RE ONE." is staggered right under "SHAREHOLDERS." and reads as a deliberate line |
| B-roll x3 | | pass | pass | pass | 20.4%, three different kinds of frame, labels state plain facts |

Netflix rows (ground, light, colour, frame, signature, subtitle, story, people): all on the Netflix side. Dark boiler-room ground lit from below, a gauge worth pausing on, own stencil, serif and wipe subtitle. Stagnation: 94% own shots, no stale card. Novelty (cash-gauge, stencil, boiler-room, price-cliff, quarter-lamps) reads as new against fed-fomc-2027-schedule.

## Minor notes (2, not blockers)
1. The stake ("YOUR NASDAQ 100 FUND?") is readable only at ~3-4 s, so it is not in the first 2 s muted. The hook check passes (frame 0 moving, re-hook at 2.71 s).
2. At 0-2 s the burned-in title "GOOGLE IS BURNING CASH ON AI" and the caption say the same words, one above the gauge and one below it. Harmless, but the title could carry something the caption does not.

## Before publish (not critique, for the editor)
- The 29 Oct numbers are intraday and the market was open when sourced: the GOOGL low $280.36 (−13.7%) and the NDX low −1.9%. Re-pull both after the 20:00 UTC close. If the close is near the low, swap H2 and the benchmark tag to close vs close, both two-source (notes.md says the same).
- notes.md lines 89 and 92 are stale: "script says independent tech analyst" and "no benchmark comparison". Both were fixed in loop 1; tidy them.
- Carry-over from loop 1: the "$31 billion" in the HeadlineProof is a second figure that is not explained.
- The preview runs on estimated timing. After the paid voice, check that the level rise lands on "shareholders", the strike on "stopped" and the hero on "deeper".

## Fixes
None.

# critic v3 1/2 · alphabet-q3-cash-burn · FIX · 3 blockers · 5 fixes

Judged: fresh render (frames at 0, 0.5, 1, 3, 8, 11, 13.1, 16, 17, 18.5, 20.3, 22, 23.5, 25.4, 28, 33, 35, 37.8, 44.5, 46.5, 49.5, last) + style-sheet.jpg + style.txt (PASS, On-screen words max 5). Timing is the estimate preview, judged roughly.

## Editor's five complaints (v2 rejection)
| complaint | now | evidence |
|---|---|---|
| opening shot not interesting (T26) | PASS, 2 minor notes | Frame 0 alone: a rain-lit street cash machine wearing Google's G, a ₹ bundle on its tray, a blurred ₹ note flying in. Not a diagram, no label, one subject, surprising object. It would stop a muted thumb as "Google ATM + rupees". Minor 1: the frame-0 screen is a blank dark glass, "WHO PAYS?" only lands by 0.5 s, so the still thumbnail has no stake word. Minor 2: in a still the notes on the slot lip read as a payout, not a swallow; the swallow is only legible in motion. |
| don't explain scales (T24) | PASS | No bar, axis, scale note, "not to scale" line anywhere. Price shot has no axis or dates; the NASDAQ 100 −1.4% line is a benchmark, not a scale note. |
| too much text with subtitles (T23) | 2 echoes remain | Counts per frame are ≤ 6 (open 2, years 3+1, hero 2, price 5, shares 2, rupee 6, close 4). But the same words appear twice in one second at 37.8 s and at ~46.5 s (see blockers 2 and 3). |
| explanation from visuals + subtitles (T25) | PASS | No on-screen glosses. Free cash flow is defined by the voice and subtitle; Lango and Alphabet are named by the voice; the machine's direction carries the story. One sentence-ish label remains, see minor 3. |
| hook creativity (T26) | PASS | ATM-swallows-₹ is the reel's most graphic idea, returns at the close, 2 appearances / 8.4 s. Re-hook at 3.7 s (B-roll cut). |

## V10 / V11 / loop
- V10: pass. "DEEPER." caption does not repeat −$9.1 BILLION; the −12.6% and ₹6 captions carry no figure.
- V11 chain: pass. Never below zero → it did → deeper (−$9.1 B on the machine's own glass) → dumped (−12.6%) → spends more → buybacks stopped, shares sold → analyst → your fund (₹6 of ₹100) → "shareholders, you're one".
- Loop: pass with a minor. The final frame is the same machine, same framing, camera pulled back from the 46.5 s close-up to 49.5 s, heading answers frame 0's "WHO PAYS?". Minor 4: the payoff is only the heading text; the notes in the slot are still plain bundles, not the 6% slivers of the ₹100 that the novelty entry and script promise, so frame 0's "where do the notes come from" is answered in words, not in the picture.

## Per shot
| # | shot | same material | same calm | one subject | note |
|---|---|---|---|---|---|
| 1 | AtmNight open | pass | pass | pass | thumbnail-grade; screen blank at 0 s (minor) |
| 2 | AtmYears | pass | pass | pass | year rolls on glass, 2025 payout, −$9.1 BILLION on 'deeper' |
| b1 | B-roll 2004 | pass | pass | pass | caption "THE CASH LEFT" sits on saturated green steel braces, weak contrast |
| b2 | B-roll Mayes aisle | pass | pass | pass | same photo as above (7.4-10.6 s); see blocker 1 |
| b3 | B-roll hall JUL–SEP 2026 | pass | pass | pass | caption "AND THIS QUARTER THE HOLE GOT EVEN" crosses the truss lines, no plate/scrim; blocker 1 |
| 3 | HeadlineProof | pass | pass | pass | Fortune fragment "as cash flow stays deep red" + 28 OCT + FORTUNE = 9 words if the image text is counted; script row 8 promised masthead and date only (minor 3) |
| 4 | PriceCliff | pass | pass | pass | one hero −12.6%, pale NDX, no axis |
| b4 | B-roll New Albany 2027 | pass | pass | pass | caption is a white slanted plate: the v1 "caption plate" look; blocker 3 |
| 5 | AtmShares | pass | pass | pass | NEW SHARES + certificates; strong |
| 6 | QuoteScreen | pass | pass | pass | quote on glass AND "WITH SHAREHOLDERS' MONEY" caption at once; name card gone by then; blocker 2 |
| 7 | RupeeNote | pass | pass | pass | ₹6 hero, YOUR FUND, 6 words max |
| 8 | AtmNight close | pass | pass | pass | heading fades in while the caption still says "you're one of those shareholders"; blocker 4 folded into fix 4 |
| 9 | EndBrand | pass | pass | pass | calm, no third-party marks |

## Netflix or Discovery (T17)
Ground noir kerb: Netflix. Light, colour (lime foil on dark), full-frame set piece: Netflix. Signature a real world with depth: Netflix. Subtitle emboss is title design everywhere except the white plate at ~25 s, which is the only Discovery-side element. Story and people: pass.

## Stagnation / novelty
Novelty is real and visible (ATM set piece, monsoon kerb, emboss subtitle, screen macro, rupee sliver). Not a re-skin of fed-fomc-2027-schedule or vodafone-idea-q2. No stale cards.

## Blockers
1. Caption legibility over the two busiest B-roll photos (about 8 s and 16 s): emboss grey on green braces and on truss lines.
2. QuoteScreen echo (about 37.8 s): "…SHAREHOLDERS' MONEY…" on the glass and "WITH SHAREHOLDERS' MONEY" in the subtitle, the same words twice, T23.
3. White caption plate with slanted tail at about 25 s ("But Google plans…"): the v1 plate failure and a decoration on the subtitle, T17.
(The close-frame echo, about 46.5 s, is fixed together with minor 4, in fixes 4 and 5.)

## Fixes
- broll[1] (photo-mayes-aisle) and broll[2] (photo-council-bluffs-hall) · tone → "duo" · because text contrast over busy photos / T17 (if the builder sees it still reads too busy: ENGINE: add a bottom caption scrim to B-roll)
- shot 6 (QuoteScreen) · anchors.clear → "word:instead-0.05" and anchors.quote → "word:instead+0.05" · because T23 echo: the name card holds through "with shareholders' money" (the subtitle says it), the glass quote lands only as the subtitle moves on to "instead of its own cash"
- captions.cues["10"] → remove the "wipe" entry (the cue falls back to the reel's emboss) · because T17 / v1 caption plate
- SHOT: AtmNight (close) · land the heading "SHAREHOLDERS. YOU'RE ONE." in the 0.8 s pause after the spoken "shareholders", not under the caption "you're one of those shareholders"; the heading and the subtitle must not be on screen with the same words at the same moment · because T23
- SHOT: AtmNight (close) · make the notes in/at the slot during the pull-back the torn ₹100 sliver (ragged edge, Google's four colours) instead of the plain bundle, so the picture answers frame 0 without any added text · because V11

Minor notes (not blocking): (1) frame 0 has a blank screen, so consider the swallow already in motion; (2) HeadlineProof highlight could narrow to "deep red" (props.highlight [650,0,290,92]) to keep the eye on two words; (3) the plain-looking Fortune fragment is acceptable as the news proof, not a gloss.

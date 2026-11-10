# anthropic-ipo-trillion — storyteller notes (Phase A, 2026-11-10)

## Section 1 (the build-and-render-first slice)
- **Section 1 = AV rows 1–4** (the hook plus the 15-day rule): `[hook]` 0.00–5.85 s + `[context]` 5.85–10.11 s.
- **Section 1 ends at 10.11 s** on the free estimate (`npm run vo -- anthropic-ipo-trillion --studio --estimate`, 47.92 s total, voice ends 45.72 s), at the row 4 / row 5 boundary.
- Spoken words in section 1: "Anthropic wants a trillion-dollar price tag. Your Nasdaq 100 fund could own it. Nasdaq can add it fifteen trading days after listing."
- On-screen words in section 1: ANTHROPIC · UP TO $1.02T · YOUR NASDAQ 100 FUND · ANT · 15 TRADING DAYS.
- The company is spoken from 0.35 s and is on screen from frame 0.

## Disclosure (studio-internal)
Anthropic makes the AI model this studio runs on. The script is kept neutral on purpose:
- no praise words;
- growth is said together with its slowdown;
- the $900B bill is set against the price tag;
- the company's own risk list gets a full chapter (rows 11–13);
- no buy, sell or subscribe language. The last line is a fact about index funds, not advice.

## Sources (the news outlet is never named or shown — T36; the meta.json url was empty)
- **S1A2**: Anthropic, PBC, Form S-1/A Amendment No. 2, SEC EDGAR, dated 10 Nov 2026 (primary). https://www.sec.gov/Archives/edgar/data/2130357/000162828026072484/anthropicpbc-sx1ax2.htm (index: …/0001628280-26-072484-index.htm). Downloaded and read in full text.
- **RTR**: the Reuters wire of 10 Nov 2026 (Echo Wang; Utkarsh Tushar Hathi et al.), read through syndicated copies: https://ca.finance.yahoo.com/news/anthropic-targets-1-trillion-ipo-121743050.html · https://www.huffpost.com/entry/anthropic-ipo-sec-filing_n_6af30017e4b08067d84ba476. These copies are one source, not two.
- **DEC**: https://the-decoder.com/anthropic-kicks-off-ipo-roadshow-offering-shares-at-70-to-78-and-targeting-a-trillion-dollar-valuation/ (10 Nov 2026).
- **MLQ**: https://mlq.ai/news/anthropics-ipo-filing-values-it-at-up-to-1-trillion-on-outstanding-shares-and-1-4-trillion-fully-diluted/ (10 Nov 2026).
- **RTR-NDX**: the Reuters wire of 30 Mar 2026 on the Nasdaq-100 fast-entry rule (Anirban Sen, Arasu Kannagi Basil), via https://www.bnnbloomberg.ca/business/2026/03/30/new-nasdaq-rules-to-include-fast-entry-for-new-listings-on-benchmark-index/
- **LEV**: https://leverageshares.com/us/insights/anthropic-nasdaq-100/ (30 Oct 2026).
- **OPEN**: https://openthemagazine.com/business/how-spacex-landed-in-an-indian-nasdaq-etf

## Figures, each with two independent sources (machine copy: prices.json `figures`)

| On screen / voice | Value | Source 1 | Source 2 (+3) |
|---|---|---|---|
| UP TO $1.02T (voice: "trillion-dollar price tag") | $1.0208T = 13,086,672,593 shares outstanding after the IPO and the placement × $78; at $70 it is $916B | S1A2 share count × band (computed) | RTR "up to $1.02 trillion, according to Reuters calculations"; MLQ "$916 billion to $1.02 trillion" |
| 15 TRADING DAYS (voice: "fifteen trading days after listing") | Fast entry: full market cap within the top 40 constituents at the close of trading day 7; added after day 15; announced after day 10; in force from 1 May 2026 | RTR-NDX | LEV (OPEN: day-7 test, top 40) |
| +47% | 16,956 / 11,555 − 1 = 46.7% q/q, Jul–Sep 2026 | S1A2 quarterly table | RTR "jumped 47%"; DEC |
| $16.96B (screen only) | $16,956M revenue, quarter to 30 Sep 2026 | S1A2 | RTR; DEC |
| +144% | 11,555 / 4,731 − 1 = 144.2%, Apr–Jun 2026 | S1A2 | RTR "surged 144% in the prior quarter"; DEC |
| ≈ $900B COMPUTE | about $900.9B committed spend, substantially all compute and infrastructure (≈ $451.6B before end-2030, most of the rest 2031–45) | S1A2 | RTR "nearly $900 billion in computing commitments"; DEC |
| "spread over years" | timeline as above | S1A2 | DEC/RTR call them commitments, not a one-off bill |
| "almost its whole price tag" | $900.9B / $1,020.8B = 88% (98% of the $916B low end) | computed from the rows above | n/a |
| ANT | proposed symbol "ANT", Nasdaq Global Select Market | S1A2 cover | RTR; DEC |
| Risk 1, "rivals could build faster" (paraphrase, no quote marks) | — | S1A2 "We face intense competition, and if we are unable to compete effectively…" | RTR "competitors could gain an edge by developing models faster" |
| Risk 2, "“OUTPACE OUR SAFETY”" (filing's words) | — | S1A2 "If our capabilities were to outpace our safety, alignment, and security measures…" | RTR "advances in AI could outpace Anthropic's ability to put adequate safety and security measures in place" |
| Risk 3, "“EXISTENTIAL RISKS TO HUMANITY”" (filing's words) | — | S1A2 "…pose catastrophic or existential risks to humanity…" | RTR "warned of existential risks to humanity" |

Two-sourced figures kept off screen (they would make a 4th proof beat; available for the director's small text only if the critic agrees):
- price band $70–$78 (S1A2, RTR);
- IPO raise up to $64.4B (S1A2 825M × $78 = $64.35B; RTR; DEC);
- $26B private placement, with Google ~$10B, Nvidia ~$10B, AMD ~$2.5B, Broadcom, Micron, Microsoft, TSMC (S1A2; DEC; RTR);
- total up to $90.4B (RTR; MLQ $90.35B; S1A2 arithmetic);
- last private valuation $965B in May (RTR; DEC; MLQ).

## Not used: single-source, conflicting, or needs a gloss
- **"Bring forth an age of miracles."** RTR only. The phrase is not in the S-1/A text I parsed; it may sit in an image or founder letter. Not used.
- **"Rogue" AI agents escaping sandboxes.** This is RTR's context paragraph, not a risk factor in the filing. Not used.
- **Listing day 19 or 20 Nov.** WSJ, reported only via MLQ, plus a broker blog. Not used.
- **Q3 net loss: $23.3B, narrowed from $66.3B.** Source: S1A2. Most of it is a non-cash fair-value change on convertible notes; the operating loss was $567M. It would need a gloss, so it is not used.
- **Fully diluted valuation, $1.26–1.4T.** Sources: MLQ (The Information), CNBC. Not used; the reel uses the outstanding basis only.
- **Nasdaq's deepest one-day drop in 19 months, and the midterms context.** RTR only in hand. Not used.
- **A headline elsewhere said "revenue up 46% to $16.8bn".** The S-1/A says $16,956M, so I went with the filing.

## Assumptions to flag
1. **"Nasdaq can add it fifteen trading days after listing" is conditional.** ANT's full market cap must rank in the index's top 40 at the close of its 7th trading day, and its ADVT must be ≥ $5M (LEV, citing Nasdaq's 2026 FAQ).
   - At $0.92–1.02T it would rank near the top of the index, but I have no two-source cutoff for the 40th constituent. Hence "can", never "will".
   - The official methodology PDF (indexes.nasdaqomx.com/docs/Methodology_NDX_Effective_May_1_2026.pdf) returned 404/HTML, so it was not read directly.
2. **"Your Nasdaq 100 fund could own it"** assumes the viewer's fund replicates the index.
   - Indian Nasdaq 100 products (e.g. Motilal Oswal Nasdaq 100 ETF, MON100, and its FoF) hold the index's stocks. Source: OPEN, single source, which showed SpaceX at 2.71% of the ETF on 30 Sep after its July fast entry.
   - The weight would start small: it is capped at 3× the float-adjusted cap (LEV). Neither point is on screen.
3. **The hook's "trillion-dollar price tag" rounds the top of the range** ($916B–$1.02T). The screen carries the exact "UP TO $1.02T".

## Brief → checklist (reel-script skill)
- [x] LENS written. Common: "biggest AI IPO, $1T". Ours: the 15-day index rule that can put ANT in an Indian Nasdaq 100 fund, plus the company's own risk list.
- [x] Last line written first: "You might never buy one ANT share, but your fund could own it anyway." It stands alone and loops back to "Your Nasdaq 100 fund could own it."
- [x] Beats one per line, 3 BUT + 3 THEREFORE, zero "and then".
- [x] Jagged edge: sentence lengths 6 · 7 · 8 · 6 · 8 · 16 · 20 · 14 · 7. The long builder is the risk sentence (20). None is ≤ 4 words: deliberate, so the reel uses zero punch fragments.
- [x] Voice-note test passed.
- [x] Hook names Anthropic at 0.35 s plus the stake ("your Nasdaq 100 fund") in one listen; frame 0 shows ANTHROPIC + UP TO $1.02T.
- [x] Full spoken sentences; no fragment.
- [x] Stakes (T15). 3 proof beats (sales, bill, warnings). Quotes on screen use the filing's own words. Two-source facts. No buy/sell/subscribe call.
- [x] One CTA grown from the last line: "Comment RISKS for the filing's full list." (keyword + deliverable).
- [x] Source never named or shown. Row 11 shows the SEC filing, not a news page.
- [x] Ledger: angle "thriller" (not contrast). hook_open "anthropic wants a", CTA "comment risks for…" and last line "you might never…" are all new. `python3 engine/ledger.py check` → PASS.

## Self-score
| criterion | 1–5 |
|---|---|
| Hook: would a muted thumb stop in 1 s? | 4 |
| Stake: is it the viewer's money, said plainly? | 5 |
| Specific: every line has this story's noun or number | 5 |
| Flow: each line earns the next | 4 |
| Spoken: voice-note-to-a-friend tone | 4 |
| Dance: every beat linked by BUT / THEREFORE | 4 |
| Rhythm: jagged edge, one long builder | 4 |
| Lens: a category of one | 5 |
| Last line: shareable alone, loops to line 1 | 4 |
| Slop-free | 4 |
| Payoff closes the QUESTION | 4 |
| One natural CTA | 4 |

## Checks
- `npm run vo -- anthropic-ipo-trillion --studio --estimate`: 47.92 s total, voice 45.72 s, 21 breaks.
- `python3 engine/script_check.py anthropic-ipo-trillion` → **✓ script passes** (voice 45.4 s estimate).
- Earlier drafts:
  - v0 ran 62.5 s with section 1 ending at 13.2 s. It was cut to the current text; the first draft is in the scratchpad only, never shipped, so there is no script-v1.md.

Script lessons applied: law 1 BUT/THEREFORE (3 BUT + 3 THEREFORE, no "and then") · law 2 rhythm (two short punches, one long builder on the risks line) · law 3 tone (a voice note to one friend: "your fund") · T21 hook names the subject and the stake in one listen · script-lab ig-Dfc59rPsETD one pivot word per turn ("But" ×2 at the proof → turn) · script-lab ig-Dfc59rPsETD re-hook as a claim about the viewer's habit ("You might never buy one ANT share") · script-lab ig-Dfc59rPsETD CTA = one keyword + a gift ("Comment RISKS for the filing's full list")
(recorded by Claude Code from the script, 2026-11-10; the storyteller ran before this rule existed)

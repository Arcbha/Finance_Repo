## Current revision — read before historical checkpoints
Active version is the ownership membrane, not the earlier particle field. Video exists and is decoded: 10.10s,303frames,1080×1920,30fps,silent. Current gate evidence is audit/section-summary.json; previous checkpoints below are historical. Colour, transitions, hook, ledger, provenance and source determinism pass. Pacing and video novelty fail. Critic2 remains FIX; no editorial acceptance.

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


## Visual continuation · section 1 · Codex
Three concepts considered: (1) collective valuation sheet reforms into a conditional fund holding and eligibility calendar (chosen: meaning survives the effect); (2) liquid price-tag cavity folds into a fund (rejected: object-film lineage too close to recent lid/reveal); (3) discrete market data nodes orbit a central index (rejected: orbiting leader resembles the neon-dot failure).

Learned from: ig-DfKaOBqjUr4, ig-DfEBI1SFOQS, x-sol-launch-1m · rules: T43, T44, HOOKS §0 · curves: easing-library. The linked shader work changes the build through stateless f(id,t) point positions and numeral-ink sampling; every frame is reproducible without history. Linked motion guidance changes the hand-off: stagger finishes within half a second and exits compress the entry time. The linked diagram guidance changes the second frames: the same material becomes the fund holding and then a bounded fifteen-cell calendar, not an unrelated cutaway.

Beat 1 says a large proposed valuation, so a broad collective field resolves to the exact price-tag figure. Beat 2 says the viewer's fund could own it, so that material contracts into an ANT holding inside a schematic fund (COULD stays explicit). Beat 3 gives a conditional index rule, so the same field becomes fifteen trading-day cells, with IF ELIGIBLE visible. Removing the transformation would remove the causal explanation; a free-floating shader would not pass that deletion test. No relative fund weights are implied by the schematic material.

Frame plan: company present from frame zero; valuation resolves on the end of trillion-dollar (2.448s); hand-off begins with Your (3.517s); conditional ownership settles on own (5.017s); Nasdaq rule reveals at 5.969s; fifteen cells resolve by fifteen (7.798s); final conditional eligibility read at 9.564–10.11s. Audio and SFX are intentionally deferred. Later shots are compiling placeholders and must not be rendered for review.

Known policy conflict, explicitly declared rather than concealed: the saved generative-data palette calls for particles, while hook_check's old global substring ban treats any particle as the rejected travelling neon leader. This build has a collective field without any singled-out travelling leader. Parent review owns resolving that contradiction; no gate has been weakened here.

## Visual checkpoint · 2026-11-10
- Built one original continuous `DataOwnership` shot for 0–10.11s. The section has no audio or SFX. Later timeline shots are explicitly incomplete placeholders.
- Critic iteration 1 fixes applied: near/far projected data sheet with a dense cropped foreground edge; UP TO delayed until 1.7–1.95s; the ANT holding settles into the fifteenth trading-day cell by 9.564s. Unbounded's inherited `ss01` circled numerals are disabled on this reel's text.
- Learning evidence: ig-DfKaOBqjUr4's recorded stateless-particle lesson changed glyph assembly at 1.578–2.448s; out-of-order render check at 2.6, 9.7, 0, 2.6 produced identical 2.6s image hashes (`audit/determinism.json`). Its persistent-world and diagram lessons changed the handoff: the same material becomes ANT around 5.017s and that same ANT lands in the fifteenth cell by 9.564s. Stills show the endpoints; no section video has been rendered, so perceptual continuity is not yet validated.
- Latest graded still novelty: FAIL, closest `amd-google-epyc-rally__vitrine-v3`, similarity 0.550 (colour 0.632, layout 0.458); still gate is 0.55. No threshold changed and no near-pass waiver. Leader-dot detector 0%.
- Hook text/company checks execute, but the overall hook and ledger fail because the collective `particle` declaration is classified as the prior travelling-light motif. This is reported, not hidden by renaming.
- Compile PASS. Learning citation/wiring PASS. Determinism PASS. Full section render, post-render novelty, pacing and transition judgments remain UNRUN because still novelty failed. This prototype is not accepted or production-ready.
- Next useful work: resolve the documented medium-versus-motif policy conflict through explicit editorial/system review; then use the independent critic's final bounded correction on the material hierarchy and fund-to-calendar handoff. Re-run the still gate before spending a section render. Do not chase the numerical threshold through palette-only changes.

## Rendered section preview · user requested
Rendered the saved visual revision on explicit request despite the unresolved novelty/motif findings. `renders/anthropic-ipo-trillion-0-10.11s.mp4`: 303 frames at 30fps, actual duration 10.10s, 1080×1920, silent H.264; estimated timing stamp retained. Phone copy generated at `studio/previews/anthropic-ipo-trillion.mp4`. This is a review artifact, not acceptance or a new aesthetic PASS.

## Ownership membrane revision
User requested the audit learning be incorporated into an actual video, especially motion-graphics taste. The data-field source and prior video are preserved under iterations/data-field. The revised hero is a continuous pearl-lit elastic membrane: aperture opens for valuation; the same boundary contracts around ANT as a possible fund holding; its lower lip unfolds into fifteen trading-day intervals. No particle medium or travelling emitter remains. Choreography transfers ig-DfEBI1SFOQS pressure/commit/read grammar and x-sol-launch-1m continuity/settle grammar without their leader motifs, word content, layout or palette. This is a material and causal staging change, not a score-only recolour. Grade and mechanical thresholds stay unchanged.

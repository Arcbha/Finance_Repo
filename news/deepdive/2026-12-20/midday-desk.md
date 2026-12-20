# Desk verdict — midday menu 2026-12-20 (menu-midday-2026-12-20)

Verdict: **FAIL as written — 2 changes. Pass once made (no re-review needed).**

Mix: sector c1, macro c2/c5, stock c3/c4. Weekend framing sound (NSE closed, closes dated 18 Dec,
week ahead to Thu 24 Dec, holiday Fri 25 Dec, Winter Session 21–30 Dec). No tips; Bernstein targets are
the note's, not the magazine's. Titles 7–9 words, declarative, literal. Exclusions correct (Vedanta 19 Dec
midday, Essar Ports 19 Dec evening chosen, RBI MPC minutes/Kotak 18 Dec, flows rotation 18 Dec evening menu).

## Picks
| pick | lens | scores U/F/B/S/Safe | verdict |
|---|---|---|---|
| c1 Bernstein cuts Waaree, Premier as solar subsidy ends | sector | 2/2/2/2/2 | KEEP as top. Sunday first read before Monday; mechanism (who owns the customer after the scheme) is non-obvious. Overlaps this morning's pre/post only as the day's story, far beyond a slide |
| c2 221 IPOs queue, $37 bn lock-ins expire by Feb | macro | 2/2/2/1/2 | KEEP rank 2 — evidence limitation (change 2) |
| c3 Patanjali Foods pauses Rs 965 crore buyback | stock | 1/0/2/1/2 | **CHANGE 1 — DROP** |
| c4 Lupin sells MedQuímica to Biolab after 11 years | stock | 1/2/2/1/2 | KEEP rank 3 — evidence limitations (change 2) |
| c5 NSE investor base tops 14 crore on 17 Dec | macro | 2/2/2/1/2 | KEEP rank 4 — evidence limitation (change 2) |

## Change 1 — c3 too weak: drop (3 changes on screen, inside the 4–5 kept)
- c3 is the **already-published 19 Dec evening deep dive** (evening-2026-12-19: Essar cover, Patanjali
  build). The menu note says "not chosen" — stale; a second post on the same day reads as a re-run (DEEPDIVE §3).
- Every number is already live in yesterday's issue (Rs 965 cr, Rs 400 cap, Rs 311.40, 2.41 cr sh / 2.22%).
- No weekend signal: NSE is closed, the stock's only fresh anchor is 18 Dec's close, and the 19 Dec board
  statement was already written up on Sat evening.
- **Corrections:** `midday.json` → drop c3 from `candidates`; add to `excluded`: {subject: "Patanjali Foods buyback",
  why: "19 Dec evening chosen subject — already built"}; `top` stays c1; `note` drop "One explicit same-day
  repeat (c3 …)" and give the not-a-repeat basis for c4/c5 against 19 Dec midday (gold lenders, RBI minutes,
  Kotak) and evening (Essar chose 19 Dec evening, not the Patanjali build — recheck which subject was built).
  Optional if 4 reads thin: c3 may stay ONLY if the 19 Dec evening build was Essar and NOT Patanjali (evening.json
  has no `chosen`); then keep it at rank 5 with the repeat disclosed in `note`.

## Change 2 — unsupported figures in c2, c4, c5: remove or relabel
`c2.figures` / `why_today`:
- "$37 billion of pre-listing lock-in expiries by February": ET (Nuvama/Shiv Sehgal) is the **only** carrier;
  Mint's 20 Dec piece is a December IPO calendar (Rs 16,918 cr, eight issues, Carlsberg Rs 3,673 cr, Sagar
  Defence Rs 3,409.5 cr) and does **not** corroborate $37 bn. Notes.md labels it V — wrong, it is single-analyst.
  Window also undated/misdated ("February 2026" in notes.md). Fix: label "analyst estimate (Nuvama), not a
  regulator number, single source"; or drop from figures and title.
- "221 companies / 116 approved / 105 awaiting clearance": SEBI primary page unread (facts worker). One analyst
  so far. Fix: either get SEBI's pipeline page (primary, dated) at build or label "Nuvama's count".
- "2026 fundraising above Rs 1.8 lakh crore": Rs 1.8 lakh cr is ET/Nuvama; Mint only gives December (Rs 16,918 cr)
  — not independent. Relabel as analyst figure; Mint's number supports only the December calendar.
- Title "221 IPOs queue, $37 bn lock-ins expire by Feb": literal event okay only if both numbers are labelled /
  sourced; if $37 bn cannot be second-sourced, retitle on the dated calendar (e.g. "Eight December IPOs raise
  Rs 16,918 crore; more lock-ins due") — 9 words.
- All figures are IST-dated closes/week-to-18 Dec — keep that label on screen.
`c4.figures`:
- "$40 million": Mint + Moneycontrol agree; Lupin's release and BS say value not disclosed. Two reliable outlets,
  primary silent — keep out of title, describe as "reported by two outlets, not in the filing", name BN limits.
- "MedQuímica FY25 net loss BRL 112.1 mn (vs BRL 85.3 mn), revenue BRL 235.1 mn (-6.9% YoY); UBS BB"; — BS only,
  flagged V-1 in notes; **remove from figures until a second read** (MedQuímica filing / second outlet).
  Keep as anchors: 18 Dec definitive agreement, MedQuímica → Biolab Farma Genéricos, CADE approval pending,
  Nanomi BV/LAHSA sellers, in group since 2015 (Lupin PR + BS + Mint) — two corroborated anchors satisfied.
- "after 11 years" in title: BS/Mint carry it, Lupin PR carries "since 2015" — consistent; fine.
`c5.figures`:
- 14 crore unique investors / 28 crore accounts / +1 crore in 8 months: one ET report citing exchange release;
  NSDL/exchange primary page unread. Keep only if build reads the exchange press release; else label "exchange
  release via ET, 19 Dec".
- FII Rs 13,941 cr week to 18 Dec; Nifty 25,728 (-0.8%), Sensex 83,654 (-1.1%): ET only + NSE close to confirm —
  relabel V-1 until NSDL/bhavcopy read.
- DII ~Rs 890 cr provisional: ET only — label provisional or drop.

## Evidence limitations to name separately for the planner (not failures if relabelled)
- MNRE/PM Surya Ghar dashboard (JS-rendered, 403), SEBI primary pages, NSDL FPI, exchange filing PDFs unreadable
  today. Where two reliable outlets carry a number and the primary is silent/unread, the post must say "reported
  by …" or "analyst estimate" — never present it as regulator-confirmed.
- c1: MNRE outlay Rs 75,000.25 cr page not machine-readable; ET carries Rs 75,000 cr + 10 mn target; 6–7 mn
  covered is Bernstein's estimate (attribute). Do not print an all-India install total.

## Ranking after changes
1 c1 (sector) · 2 c2 (macro, labelled) · 3 c4 (stock, $40 mn + loss removed) · 4 c5 (macro, labelled); c3 dropped.
Safe: no buy/sell/target recommendations; Bernstein price targets presented as the broker's, not ours.
